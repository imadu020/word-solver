/* Word Solver — engine + UI. Everything runs in the browser; the dictionary
   (assets/data/words.txt, 181,319 words — see DICTIONARY.md) is fetched once,
   then every search is instant and offline-capable.
   The pure engine (loadDictionary / unscramble / wordleFilter / scoreWord /
   boardSearch / scorePlay / buildQuery / parseQuery / speedLine) is exported
   for Node so the tests can verify it headlessly. */
(function (global) {
  "use strict";

  var SCRABBLE = { a: 1, b: 3, c: 3, d: 2, e: 1, f: 4, g: 2, h: 4, i: 1, j: 8, k: 5, l: 1, m: 3, n: 1, o: 1, p: 3, q: 10, r: 1, s: 1, t: 1, u: 1, v: 4, w: 4, x: 8, y: 4, z: 10 };
  var WWF = { a: 1, b: 4, c: 4, d: 2, e: 1, f: 4, g: 3, h: 3, i: 1, j: 10, k: 5, l: 2, m: 4, n: 2, o: 1, p: 4, q: 10, r: 1, s: 1, t: 1, u: 2, v: 5, w: 4, x: 8, y: 3, z: 10 };
  var TABLES = { scrabble: SCRABBLE, wwf: WWF };

  function scoreWord(word, game) {
    var t = TABLES[game] || SCRABBLE, s = 0;
    for (var i = 0; i < word.length; i++) s += t[word[i]] || 0;
    return s;
  }

  /* Pattern with wildcards: '.' '_' '*' each match any single letter, every
     other character must match exactly, and lengths must be equal. */
  function patternMatch(word, pattern) {
    if (!pattern || pattern.length !== word.length) return false;
    for (var i = 0; i < pattern.length; i++) {
      var c = pattern[i];
      if (c === "." || c === "_" || c === "*") continue;
      if (c !== word[i]) return false;
    }
    return true;
  }

  function cleanPattern(p) {
    return (p || "").toLowerCase().replace(/[^a-z._*]/g, "");
  }

  /* The combined filters shared by every solver: length, starts-with,
     ends-with, contains, pattern-with-wildcards. Returns true if the word
     passes every filter that is set. */
  function passesFilters(word, opts) {
    if (!opts) return true;
    if (opts.length && word.length !== opts.length) return false;
    if (opts.starts && word.indexOf(opts.starts) !== 0) return false;
    if (opts.ends && word.slice(word.length - opts.ends.length) !== opts.ends) return false;
    if (opts.contains && word.indexOf(opts.contains) === -1) return false;
    if (opts.pattern && !patternMatch(word, opts.pattern)) return false;
    return true;
  }

  function cleanFilters(opts) {
    opts = opts || {};
    var out = {
      starts: (opts.starts || "").toLowerCase().replace(/[^a-z]/g, ""),
      ends: (opts.ends || "").toLowerCase().replace(/[^a-z]/g, ""),
      contains: (opts.contains || "").toLowerCase().replace(/[^a-z]/g, ""),
      pattern: cleanPattern(opts.pattern),
      length: opts.length ? parseInt(opts.length, 10) || 0 : 0
    };
    return out;
  }

  /* ---------------- dictionary store ---------------- */
  var DICT = null; // { byLen: {len: [words]}, counts: {len: Uint8Array(words*26)} }

  function loadDictionary(text) {
    var byLen = {}, lines = text.split("\n"), i, w;
    for (i = 0; i < lines.length; i++) {
      w = lines[i].trim();
      if (!w) continue;
      (byLen[w.length] = byLen[w.length] || []).push(w);
    }
    var counts = {}, totalWords = 0;
    Object.keys(byLen).forEach(function (len) {
      var arr = byLen[len], buf = new Uint8Array(arr.length * 26);
      totalWords += arr.length;
      for (var j = 0; j < arr.length; j++) {
        var word = arr[j], base = j * 26;
        for (var k = 0; k < word.length; k++) buf[base + word.charCodeAt(k) - 97]++;
      }
      counts[len] = buf;
    });
    DICT = { byLen: byLen, counts: counts, total: totalWords };
    SIG = null; SET = null;
    return DICT;
  }

  function letterCounts(str) {
    var c = new Array(26).fill(0);
    for (var i = 0; i < str.length; i++) {
      var code = str.charCodeAt(i) - 97;
      if (code >= 0 && code < 26) c[code]++;
    }
    return c;
  }

  /* Unscramble / anagram / scrabble-finder core.
     opts: { exactLength:bool, starts, ends, contains, pattern, length, game }
     letters may contain '?' wildcards (blank tiles, worth 0). */
  function unscramble(letters, opts) {
    if (!DICT) throw new Error("dictionary not loaded");
    opts = opts || {};
    var game = opts.game || "scrabble";
    letters = (letters || "").toLowerCase().replace(/[^a-z?]/g, "");
    var wild = 0, rackStr = "";
    for (var i = 0; i < letters.length; i++) {
      if (letters[i] === "?") wild++; else rackStr += letters[i];
    }
    var rack = letterCounts(rackStr);
    var maxLen = opts.exactLength ? rackStr.length + wild : Math.min(15, rackStr.length + wild);
    var minLen = opts.exactLength ? maxLen : 2;
    var filters = cleanFilters(opts);
    if (filters.length) {
      if (filters.length < minLen || filters.length > maxLen) return [];
      maxLen = minLen = filters.length;
    }
    var results = [];
    for (var len = maxLen; len >= minLen; len--) {
      var bucket = DICT.byLen[len];
      if (!bucket) continue;
      var buf = DICT.counts[len], group = [];
      for (var j = 0; j < bucket.length; j++) {
        var base = j * 26, deficit = 0;
        for (var k = 0; k < 26; k++) {
          var need = buf[base + k];
          if (need > rack[k]) { deficit += need - rack[k]; if (deficit > wild) break; }
        }
        if (deficit > wild) continue;
        var word = bucket[j];
        if (!passesFilters(word, filters)) continue;
        // Score: letters covered by blanks score 0 -> value * min(need, have)
        var t = TABLES[game] || SCRABBLE, sc = 0;
        for (var m = 0; m < 26; m++) {
          var nd = buf[base + m];
          if (nd) sc += t[String.fromCharCode(97 + m)] * Math.min(nd, rack[m]);
        }
        group.push({ word: word, score: sc });
      }
      group.sort(function (a, b) { return b.score - a.score || (a.word < b.word ? -1 : 1); });
      if (group.length) results.push({ len: len, words: group });
    }
    return results;
  }

  /* Wordle helper: pattern = 5 chars, '_' or '.' for unknown.
     include = letters that must be present; exclude = letters that must not
     (a letter in pattern/include is never excluded).
     opts carries the shared combined filters (starts/ends/contains/pattern/
     length); a length other than 5 can never match a Wordle word. */
  function wordleFilter(pattern, include, exclude, opts) {
    if (!DICT) throw new Error("dictionary not loaded");
    var filters = cleanFilters(opts);
    if (filters.length && filters.length !== 5) return [];
    pattern = (pattern || "_____").toLowerCase().replace(/[^a-z_.]/g, "").padEnd(5, "_").slice(0, 5);
    include = (include || "").toLowerCase().replace(/[^a-z]/g, "");
    exclude = (exclude || "").toLowerCase().replace(/[^a-z]/g, "");
    var keep = {};
    var i, ch;
    for (i = 0; i < 5; i++) { ch = pattern[i]; if (ch !== "_" && ch !== ".") keep[ch] = true; }
    for (i = 0; i < include.length; i++) keep[include[i]] = true;
    var banned = {};
    for (i = 0; i < exclude.length; i++) if (!keep[exclude[i]]) banned[exclude[i]] = true;
    var out = [], bucket = DICT.byLen[5] || [];
    for (var j = 0; j < bucket.length; j++) {
      var w = bucket[j], okWord = true;
      for (i = 0; i < 5; i++) {
        ch = pattern[i];
        if (ch !== "_" && ch !== "." && w[i] !== ch) { okWord = false; break; }
        if (banned[w[i]]) { okWord = false; break; }
      }
      if (!okWord) continue;
      for (i = 0; i < include.length; i++) if (w.indexOf(include[i]) === -1) { okWord = false; break; }
      if (okWord && !passesFilters(w, filters)) okWord = false;
      if (okWord) out.push(w);
    }
    return out;
  }

  /* ---------------- two-word anagrams ----------------
     Split the letters into a PAIR of words that together use every letter
     exactly once (dormitory -> dirty + room). Built on a lazily-built
     sorted-letter signature index over the whole dictionary. No blanks
     ('?') — a blank could be anything, so pairs would be meaningless —
     and at most 13 letters, where the pair search stays instant. Each
     pair is returned once, best combined score first. */
  var SIG = null;
  var SET = null;
  function sigIndex() {
    if (SIG) return SIG;
    SIG = {};
    Object.keys(DICT.byLen).forEach(function (len) {
      DICT.byLen[len].forEach(function (w) {
        var s = w.split("").sort().join("");
        (SIG[s] = SIG[s] || []).push(w);
      });
    });
    return SIG;
  }

  function twoWordAnagrams(letters, opts) {
    if (!DICT) throw new Error("dictionary not loaded");
    opts = opts || {};
    var game = opts.game || "scrabble";
    letters = (letters || "").toLowerCase().replace(/[^a-z?]/g, "");
    if (letters.indexOf("?") !== -1) return [];
    var n = letters.length;
    if (n < 4 || n > 13) return [];
    var rack = letterCounts(letters);
    var sig = sigIndex();
    var seen = {}, out = [];
    for (var len1 = 2; len1 <= n - 2; len1++) {
      var bucket = DICT.byLen[len1];
      if (!bucket) continue;
      var buf = DICT.counts[len1];
      for (var j = 0; j < bucket.length; j++) {
        var base = j * 26, fits = true, rem = rack.slice();
        for (var k = 0; k < 26; k++) {
          var need = buf[base + k];
          if (need > rack[k]) { fits = false; break; }
          rem[k] -= need;
        }
        if (!fits) continue;
        var remSig = "";
        for (var m = 0; m < 26; m++) for (var q = 0; q < rem[m]; q++) remSig += String.fromCharCode(97 + m);
        var partners = sig[remSig];
        if (!partners) continue;
        var w1 = bucket[j];
        for (var p = 0; p < partners.length; p++) {
          var w2 = partners[p];
          var a = w1 < w2 ? w1 : w2, b = w1 < w2 ? w2 : w1;
          var key = a + "+" + b;
          if (seen[key]) continue;
          seen[key] = true;
          out.push({ w1: a, w2: b, score: scoreWord(a, game) + scoreWord(b, game) });
        }
      }
    }
    out.sort(function (x, y) { return y.score - x.score || (x.w1 < y.w1 ? -1 : x.w1 > y.w1 ? 1 : (x.w2 < y.w2 ? -1 : 1)); });
    return out.slice(0, 300);
  }


  /* ---------------- word checker + crossword pattern search ----------------
     checkWord answers "is this a word?" against THIS dictionary only (never
     an official game list), with both games' scores, exact anagrams, and
     hooks: the one-letter front/back extensions that are also words.
     patternSearch is the crossword job: known letters in place, '.'/'?'/'_'
     for each unknown square; optional contains/exclude letters on top. */
  function dictSet() {
    if (SET) return SET;
    SET = {};
    Object.keys(DICT.byLen).forEach(function (len) {
      DICT.byLen[len].forEach(function (w) { SET[w] = true; });
    });
    return SET;
  }

  function checkWord(word) {
    if (!DICT) throw new Error("dictionary not loaded");
    word = (word || "").toLowerCase().replace(/[^a-z]/g, "");
    if (!word) return null;
    var set = dictSet();
    var valid = !!set[word];
    var anagrams = [];
    if (valid) {
      var sig = word.split("").sort().join("");
      anagrams = (sigIndex()[sig] || []).filter(function (w) { return w !== word; }).slice().sort();
    }
    var front = [], back = [];
    for (var i = 0; i < 26; i++) {
      var c = String.fromCharCode(97 + i);
      if (set[c + word]) front.push(c + word);
      if (set[word + c]) back.push(word + c);
    }
    return { word: word, valid: valid, length: word.length,
             scrabble: scoreWord(word, "scrabble"), wwf: scoreWord(word, "wwf"),
             anagrams: anagrams, frontHooks: front, backHooks: back };
  }

  function checkWords(text) {
    var parts = (text || "").toLowerCase().split(/[^a-z]+/).filter(Boolean).slice(0, 20);
    return parts.map(checkWord);
  }

  function patternSearch(pattern, opts) {
    if (!DICT) throw new Error("dictionary not loaded");
    opts = opts || {};
    var game = opts.game || "scrabble";
    pattern = (pattern || "").toLowerCase().replace(/\?/g, ".").replace(/[^a-z._*]/g, "");
    if (pattern.length < 2 || pattern.length > 15) return [];
    if (!/[a-z]/.test(pattern)) return [];
    var contains = (opts.contains || "").toLowerCase().replace(/[^a-z]/g, "");
    var exclude = (opts.exclude || "").toLowerCase().replace(/[^a-z]/g, "");
    var bucket = DICT.byLen[pattern.length] || [], out = [];
    for (var j = 0; j < bucket.length; j++) {
      var w = bucket[j];
      if (!patternMatch(w, pattern)) continue;
      var ok = true;
      for (var i = 0; i < contains.length; i++) if (w.indexOf(contains[i]) === -1) { ok = false; break; }
      if (!ok) continue;
      for (var k = 0; k < exclude.length; k++) if (w.indexOf(exclude[k]) !== -1) { ok = false; break; }
      if (ok) out.push({ word: w, score: scoreWord(w, game) });
    }
    out.sort(function (a, b) { return b.score - a.score || (a.word < b.word ? -1 : 1); });
    return out;
  }

  /* ---------------- board-aware Scrabble helper ----------------
     A play is a word laid along one row of squares, starting at square 1.
     cells[i] = { letter, mult }: letter is a tile ALREADY on the board at
     that square (scores face value, earns no premium, does not trigger a
     word premium — the real rule); mult is "", "DL", "TL", "DW" or "TW"
     and applies only to a tile newly placed on that square. Blank tiles
     ('?' in the rack) score 0 but still trigger a word premium they land
     on. Playing all 7 tiles of a 7-tile rack adds the 50-point bingo. */
  var PREMIUMS = { DL: { letter: 2, word: 1 }, TL: { letter: 3, word: 1 },
                   DW: { letter: 1, word: 2 }, TW: { letter: 1, word: 3 } };

  function normalizeCells(cells) {
    var out = [];
    for (var i = 0; i < 15; i++) {
      var c = (cells && cells[i]) || {};
      out.push({
        letter: (c.letter || "").toLowerCase().replace(/[^a-z]/g, "").slice(0, 1),
        mult: PREMIUMS[c.mult] ? c.mult : ""
      });
    }
    return out;
  }

  /* True board score of one word, or null if the rack cannot form it
     against the fixed letters. rackLetters may contain '?' blanks. */
  function scorePlay(word, cells, rackLetters, game) {
    var t = TABLES[game] || SCRABBLE;
    var cs = normalizeCells(cells);
    var rackStr = (rackLetters || "").toLowerCase().replace(/[^a-z?]/g, "");
    var wild = 0, rackOnly = "";
    for (var i = 0; i < rackStr.length; i++) {
      if (rackStr[i] === "?") wild++; else rackOnly += rackStr[i];
    }
    var rack = letterCounts(rackOnly);
    var rackTiles = rackStr.length;
    var letterSum = 0, wordMult = 1, used = 0, blanksLeft = wild;
    for (i = 0; i < word.length; i++) {
      var cell = cs[i] || { letter: "", mult: "" };
      var ch = word[i], code = ch.charCodeAt(0) - 97;
      if (cell.letter) {
        if (cell.letter !== ch) return null;
        letterSum += t[ch] || 0;
        continue;
      }
      var prem = PREMIUMS[cell.mult];
      if (rack[code] > 0) {
        rack[code]--;
        letterSum += (t[ch] || 0) * (prem ? prem.letter : 1);
      } else if (blanksLeft > 0) {
        blanksLeft--;
      } else return null;
      if (prem) wordMult *= prem.word;
      used++;
    }
    if (!used) return null;
    var total = letterSum * wordMult;
    if (used === 7 && rackTiles === 7) total += 50;
    return total;
  }

  /* Every play the rack makes along the row, ranked by true score.
     opts carries the shared combined filters plus { game }. */
  function boardSearch(letters, cells, opts) {
    if (!DICT) throw new Error("dictionary not loaded");
    opts = opts || {};
    var game = opts.game || "scrabble";
    var cs = normalizeCells(cells);
    var filters = cleanFilters(opts);
    var lastFixed = -1;
    for (var i = 0; i < 15; i++) if (cs[i].letter) lastFixed = i;
    var maxLen = filters.length || 15;
    var out = [];
    for (var len = 2; len <= maxLen; len++) {
      if (len <= lastFixed) continue;
      var bucket = DICT.byLen[len];
      if (!bucket) continue;
      for (var j = 0; j < bucket.length; j++) {
        var word = bucket[j];
        var fixedOk = true;
        for (var p = 0; p < len; p++) {
          if (cs[p].letter && cs[p].letter !== word[p]) { fixedOk = false; break; }
        }
        if (!fixedOk) continue;
        if (!passesFilters(word, filters)) continue;
        var sc = scorePlay(word, cs, letters, game);
        if (sc !== null) out.push({ word: word, score: sc });
      }
    }
    out.sort(function (a, b) { return b.score - a.score || (a.word < b.word ? -1 : 1); });
    return out;
  }

  /* ---------------- shareable result links ----------------
     State <-> query string. Board cells travel as two aligned strings:
     bpat (fixed letters, '.' = empty square) and bmult ('.' = none,
     '2' = DL, '3' = TL, 'd' = DW, 'w' = TW), trailing empties trimmed. */
  var MULT_TO_CHAR = { DL: "2", TL: "3", DW: "d", TW: "w" };
  var CHAR_TO_MULT = { "2": "DL", "3": "TL", "d": "DW", "w": "TW" };

  function encodeBoard(cells) {
    var cs = normalizeCells(cells), last = -1, i;
    for (i = 0; i < 15; i++) if (cs[i].letter || cs[i].mult) last = i;
    if (last < 0) return null;
    var bpat = "", bmult = "";
    for (i = 0; i <= last; i++) {
      bpat += cs[i].letter || ".";
      bmult += cs[i].mult ? MULT_TO_CHAR[cs[i].mult] : ".";
    }
    return { bpat: bpat, bmult: bmult };
  }

  function decodeBoard(bpat, bmult) {
    var cells = [], n = Math.max((bpat || "").length, (bmult || "").length);
    for (var i = 0; i < n && i < 15; i++) {
      cells.push({
        letter: bpat && /[a-z]/i.test(bpat[i] || "") ? bpat[i].toLowerCase() : "",
        mult: CHAR_TO_MULT[(bmult || "")[i]] || ""
      });
    }
    return cells;
  }

  function buildQuery(state) {
    state = state || {};
    var p = new URLSearchParams();
    ["mode", "letters", "starts", "ends", "contains", "pattern", "include", "exclude", "pos"].forEach(function (k) {
      if (state[k]) p.set(k, state[k]);
    });
    if (state.length) p.set("len", String(state.length));
    if (state.tw) p.set("tw", "1");
    if (state.game && state.game !== "scrabble") p.set("game", state.game);
    if (state.cells) {
      var b = encodeBoard(state.cells);
      if (b) { p.set("bpat", b.bpat); p.set("bmult", b.bmult); }
    }
    return p.toString();
  }

  function parseQuery(search) {
    var p = new URLSearchParams((search || "").replace(/^\?/, ""));
    var state = {};
    ["mode", "letters", "starts", "ends", "contains", "pattern", "include", "exclude", "pos"].forEach(function (k) {
      var v = p.get(k);
      if (v) state[k] = v;
    });
    if (p.get("len")) state.length = parseInt(p.get("len"), 10) || 0;
    if (p.get("tw")) state.tw = true;
    if (p.get("game")) state.game = p.get("game");
    if (p.get("bpat") || p.get("bmult")) state.cells = decodeBoard(p.get("bpat") || "", p.get("bmult") || "");
    return state;
  }

  /* The honest speed line: ms is always a value measured around the real
     search call on the visitor's device — never a typed-in number. */
  function speedLine(total, ms) {
    var shown = ms < 10 ? ms.toFixed(1) : String(Math.round(ms));
    return "Searched " + Number(total).toLocaleString("en-US") + " words in " + shown + " ms on your device";
  }

  function dictWordCount() {
    if (!DICT) return 0;
    var n = 0;
    Object.keys(DICT.byLen).forEach(function (len) { n += DICT.byLen[len].length; });
    return n;
  }

  var api = { SCRABBLE: SCRABBLE, WWF: WWF, PREMIUMS: PREMIUMS, scoreWord: scoreWord,
              loadDictionary: loadDictionary, unscramble: unscramble, twoWordAnagrams: twoWordAnagrams,
              wordleFilter: wordleFilter, patternMatch: patternMatch,
              checkWord: checkWord, checkWords: checkWords, patternSearch: patternSearch,
              passesFilters: passesFilters, scorePlay: scorePlay, boardSearch: boardSearch,
              buildQuery: buildQuery, parseQuery: parseQuery,
              encodeBoard: encodeBoard, decodeBoard: decodeBoard,
              speedLine: speedLine, dictWordCount: dictWordCount,
              getDict: function () { return DICT; } };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.WordSolver = api;

  /* ================= browser UI ================= */
  if (typeof document === "undefined") return;

  var state = { dictReady: false, dictLoading: false, mode: "unscramble", game: "scrabble" };

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  function ensureDict(cb) {
    if (state.dictReady) { cb(); return; }
    if (state.dictLoading) { var t = setInterval(function () { if (state.dictReady) { clearInterval(t); cb(); } }, 60); return; }
    state.dictLoading = true;
    setStatus("Loading the 181,319-word dictionary — one time only…");
    fetch("/assets/data/words.txt").then(function (r) { return r.text(); }).then(function (text) {
      loadDictionary(text);
      state.dictReady = true;
      setStatus("");
      cb();
    }).catch(function () { setStatus("The dictionary could not load — check your connection and type again."); state.dictLoading = false; });
  }

  function setStatus(msg) {
    $$(".dict-status").forEach(function (el) { el.textContent = msg; });
  }

  function renderGroups(container, groups, totalCapNote) {
    container.innerHTML = "";
    var total = 0;
    groups.forEach(function (g) { total += g.words.length; });
    if (!total) {
      container.innerHTML = '<p class="no-results">No words found. Check the letters and try again — blanks are typed as <strong>?</strong>.</p>';
      return;
    }
    var head = document.createElement("p");
    head.className = "result-count";
    head.textContent = total + (total === 1 ? " word" : " words") + " found — longest first, best score first inside each length.";
    container.appendChild(head);
    groups.forEach(function (g) {
      var sec = document.createElement("section");
      sec.className = "word-group";
      var h = document.createElement("h3");
      h.textContent = g.len + "-letter words (" + g.words.length + ")";
      sec.appendChild(h);
      var wrap = document.createElement("div");
      wrap.className = "chips";
      var SHOW = 120;
      g.words.slice(0, SHOW).forEach(function (r) { wrap.appendChild(chip(r)); });
      sec.appendChild(wrap);
      if (g.words.length > SHOW) {
        var btn = document.createElement("button");
        btn.className = "btn ghost show-all";
        btn.textContent = "Show all " + g.words.length + " " + g.len + "-letter words";
        btn.addEventListener("click", function () {
          g.words.slice(SHOW).forEach(function (r) { wrap.appendChild(chip(r)); });
          btn.remove();
        });
        sec.appendChild(btn);
      }
      container.appendChild(sec);
    });
  }

  function chip(r) {
    // The chip itself still copies on tap (unchanged); a small + button beside
    // it lets the visitor save the word to a list (handled in extras.js).
    var wrap = document.createElement("span");
    wrap.className = "chip-wrap";
    var b = document.createElement("button");
    b.className = "chip";
    b.type = "button";
    b.title = "Tap to copy";
    b.innerHTML = "";
    var w = document.createElement("span");
    w.className = "chip-word";
    w.textContent = r.word;
    var s = document.createElement("span");
    s.className = "chip-score";
    s.textContent = r.score;
    b.appendChild(w); b.appendChild(s);
    b.addEventListener("click", function () {
      if (navigator.clipboard) navigator.clipboard.writeText(r.word);
      b.classList.add("copied");
      setTimeout(function () { b.classList.remove("copied"); }, 700);
    });
    var save = document.createElement("button");
    save.className = "chip-save";
    save.type = "button";
    save.textContent = "+";
    save.title = "Save “" + r.word + "” to a list";
    save.setAttribute("aria-label", "Save " + r.word + " to a list");
    save.setAttribute("data-word", r.word);
    wrap.appendChild(b); wrap.appendChild(save);
    return wrap;
  }

  function readFilters(root) {
    var lenSel = $("[data-lenfilter]", root);
    return {
      starts: ($("[data-starts]", root) || {}).value || "",
      ends: ($("[data-ends]", root) || {}).value || "",
      contains: ($("[data-contains]", root) || {}).value || "",
      pattern: ($("[data-pattern]", root) || {}).value || "",
      length: lenSel && lenSel.value !== "any" ? parseInt(lenSel.value, 10) || 0 : 0
    };
  }

  function setSpeed(root, ms) {
    var el = $("[data-speed]", root);
    if (el) el.textContent = speedLine(dictWordCount(), ms);
  }

  /* ---- board row (Scrabble finder) ---- */
  function buildBoardRow(root, schedule) {
    var row = $("[data-board-row]", root);
    if (!row || row.children.length) return;
    for (var i = 0; i < 15; i++) {
      var cell = document.createElement("div");
      cell.className = "board-cell";
      var inp = document.createElement("input");
      inp.type = "text"; inp.maxLength = 1; inp.setAttribute("data-board-letter", "");
      inp.setAttribute("aria-label", "Square " + (i + 1) + " — letter already on the board");
      inp.autocomplete = "off"; inp.spellcheck = false;
      var sel = document.createElement("select");
      sel.setAttribute("data-board-mult", "");
      sel.setAttribute("aria-label", "Square " + (i + 1) + " premium");
      ["", "DL", "TL", "DW", "TW"].forEach(function (m) {
        var o = document.createElement("option");
        o.value = m; o.textContent = m || "—";
        sel.appendChild(o);
      });
      inp.addEventListener("input", function () {
        this.value = (this.value || "").slice(-1).toUpperCase();
        schedule();
      });
      sel.addEventListener("change", function () {
        this.className = this.value ? "mult-" + this.value : "";
        schedule();
      });
      cell.appendChild(inp); cell.appendChild(sel);
      row.appendChild(cell);
    }
    var clear = $("[data-board-clear]", root);
    if (clear) clear.addEventListener("click", function () {
      $$("[data-board-letter]", root).forEach(function (el) { el.value = ""; });
      $$("[data-board-mult]", root).forEach(function (el) { el.value = ""; el.className = ""; });
      schedule();
    });
  }

  function readCells(root) {
    var letters = $$("[data-board-letter]", root), mults = $$("[data-board-mult]", root);
    if (!letters.length) return null;
    var cells = [];
    for (var i = 0; i < letters.length; i++) {
      cells.push({ letter: (letters[i].value || "").toLowerCase(), mult: mults[i] ? mults[i].value : "" });
    }
    return cells;
  }

  function writeCells(root, cells) {
    var letters = $$("[data-board-letter]", root), mults = $$("[data-board-mult]", root);
    (cells || []).forEach(function (c, i) {
      if (letters[i] && c.letter) letters[i].value = c.letter.toUpperCase();
      if (mults[i] && c.mult) { mults[i].value = c.mult; mults[i].className = "mult-" + c.mult; }
    });
  }

  function boardActive(root) {
    var t = $("[data-board-toggle]", root);
    return !!(t && t.checked);
  }

  /* ---- shareable result links: state lives in the URL ---- */
  function collectState(root) {
    var mode = root.getAttribute("data-mode") || state.mode;
    var st = { mode: mode, game: state.game };
    var lettersEl = $("[data-letters]", root);
    if (lettersEl && lettersEl.value) st.letters = lettersEl.value.toLowerCase();
    var checkEl = $("[data-check-input]", root);
    if (checkEl && checkEl.value) st.letters = checkEl.value.toLowerCase();
    var patEl = $("[data-pattern-input]", root);
    if (patEl && patEl.value) st.pattern = patEl.value.toLowerCase();
    var f = readFilters(root);
    if (f.starts) st.starts = f.starts.toLowerCase();
    if (f.ends) st.ends = f.ends.toLowerCase();
    if (f.contains) st.contains = f.contains.toLowerCase();
    if (f.pattern) st.pattern = f.pattern.toLowerCase();
    if (f.length) st.length = f.length;
    var excEl = $("[data-exclude]", root);
    if (excEl && excEl.value && mode !== "wordle") st.exclude = excEl.value.toLowerCase();
    var twEl = $("[data-twoword]", root);
    if (twEl && twEl.checked) st.tw = 1;
    if (mode === "wordle") {
      var boxes = $$("[data-pos]", root);
      var pos = boxes.map(function (b) { return (b.value || ".").toLowerCase(); }).join("");
      if (/[a-z]/.test(pos)) st.pos = pos;
      var inc = ($("[data-include]", root) || {}).value || "";
      var exc = ($("[data-exclude]", root) || {}).value || "";
      if (inc) st.include = inc.toLowerCase();
      if (exc) st.exclude = exc.toLowerCase();
    }
    if (boardActive(root)) {
      var cells = readCells(root);
      if (cells) st.cells = cells;
    }
    return st;
  }

  function syncURL(root) {
    try {
      var qs = buildQuery(collectState(root));
      history.replaceState(null, "", location.pathname + (qs ? "?" + qs : ""));
    } catch (e) { /* history is a nicety, never a blocker */ }
  }

  function renderPlays(container, plays) {
    container.innerHTML = "";
    if (!plays.length) {
      container.innerHTML = '<p class="no-results">No plays fit that rack and board row. Check the fixed letters and premiums and try again — blanks are typed as <strong>?</strong>.</p>';
      return;
    }
    var head = document.createElement("p");
    head.className = "result-count";
    head.textContent = plays.length + (plays.length === 1 ? " play" : " plays") + " — best true board score first, premiums and word multipliers applied.";
    container.appendChild(head);
    var wrap = document.createElement("div");
    wrap.className = "chips";
    var SHOW = 120;
    plays.slice(0, SHOW).forEach(function (r) { wrap.appendChild(chip(r)); });
    container.appendChild(wrap);
    if (plays.length > SHOW) {
      var btn = document.createElement("button");
      btn.className = "btn ghost show-all";
      btn.textContent = "Show all " + plays.length + " plays";
      btn.addEventListener("click", function () {
        plays.slice(SHOW).forEach(function (r) { wrap.appendChild(chip(r)); });
        btn.remove();
      });
      container.appendChild(btn);
    }
  }

  function pairChip(r) {
    var b = document.createElement("button");
    b.className = "chip";
    b.type = "button";
    b.title = "Tap to copy";
    var w = document.createElement("span");
    w.className = "chip-word";
    w.textContent = r.w1 + " " + r.w2;
    var s = document.createElement("span");
    s.className = "chip-score";
    s.textContent = r.score;
    b.appendChild(w); b.appendChild(s);
    b.addEventListener("click", function () {
      if (navigator.clipboard) navigator.clipboard.writeText(r.w1 + " " + r.w2);
      b.classList.add("copied");
      setTimeout(function () { b.classList.remove("copied"); }, 700);
    });
    return b;
  }

  function renderPairs(container, pairs, letters) {
    container.innerHTML = "";
    var clean = (letters || "").replace(/[^a-zA-Z?]/g, "");
    if (clean.indexOf("?") !== -1 || clean.length > 13) {
      container.innerHTML = '<p class="no-results">Two-word mode needs 4–13 letters and no blanks (<strong>?</strong>) — a blank could be any letter, so pairs would not mean much.</p>';
      return;
    }
    if (!pairs.length) {
      container.innerHTML = '<p class="no-results">No two-word split uses all of those letters. Try the ordinary anagram results — untick Two words above.</p>';
      return;
    }
    var head = document.createElement("p");
    head.className = "result-count";
    head.textContent = pairs.length + (pairs.length === 1 ? " pair" : " pairs") + " — every pair uses all your letters exactly once, best score first.";
    container.appendChild(head);
    var wrap = document.createElement("div");
    wrap.className = "chips";
    pairs.forEach(function (r) { wrap.appendChild(pairChip(r)); });
    container.appendChild(wrap);
  }

  function runLetters(root) {
    var lettersEl = $("[data-letters]", root);
    var letters = lettersEl.value || "";
    if (letters.replace(/[^a-zA-Z?]/g, "").length < 2) { $("[data-results]", root).innerHTML = ""; return; }
    ensureDict(function () {
      var mode = root.getAttribute("data-mode") || state.mode;
      var twEl = $("[data-twoword]", root);
      if (mode === "anagram" && twEl && twEl.checked) {
        var t2 = performance.now();
        var pairs = twoWordAnagrams(letters, { game: state.game });
        var ms2 = performance.now() - t2;
        renderPairs($("[data-results]", root), pairs, letters);
        setSpeed(root, ms2);
        syncURL(root);
        return;
      }
      var filters = readFilters(root);
      if (mode === "scrabble" && boardActive(root)) {
        var cells = readCells(root);
        var t0 = performance.now();
        var plays = boardSearch(letters, cells, Object.assign({ game: state.game }, filters));
        var ms = performance.now() - t0;
        renderPlays($("[data-results]", root), plays);
        setSpeed(root, ms);
        syncURL(root);
        return;
      }
      var opts = Object.assign({ game: state.game, exactLength: mode === "anagram" }, filters);
      var t1 = performance.now();
      var groups = unscramble(letters, opts);
      var ms1 = performance.now() - t1;
      renderGroups($("[data-results]", root), groups);
      setSpeed(root, ms1);
      syncURL(root);
    });
  }

  function runWordle(root) {
    var boxes = $$("[data-pos]", root);
    var pattern = boxes.map(function (b) { return (b.value || "_").toLowerCase(); }).join("");
    var include = ($("[data-include]", root) || {}).value || "";
    var exclude = ($("[data-exclude]", root) || {}).value || "";
    var filters = readFilters(root);
    if (pattern === "_____" && !include && !exclude && !filters.starts && !filters.ends && !filters.contains && !filters.pattern) { $("[data-results]", root).innerHTML = ""; return; }
    ensureDict(function () {
      var t0 = performance.now();
      var words = wordleFilter(pattern, include, exclude, filters);
      var ms = performance.now() - t0;
      var groups = words.length ? [{ len: 5, words: words.map(function (w) { return { word: w, score: scoreWord(w, state.game) }; }) }] : [];
      groups.forEach(function (g) { g.words.sort(function (a, b) { return a.word < b.word ? -1 : 1; }); });
      renderGroups($("[data-results]", root), groups);
      setSpeed(root, ms);
      syncURL(root);
    });
  }


  function chipRow(words, game) {
    var wrap = document.createElement("div");
    wrap.className = "chips";
    words.forEach(function (w) { wrap.appendChild(chip({ word: w, score: scoreWord(w, game) })); });
    return wrap;
  }

  function renderCheck(container, results) {
    container.innerHTML = "";
    results.forEach(function (r) {
      var card = document.createElement("section");
      card.className = "check-card" + (r.valid ? " is-word" : " not-word");
      var h = document.createElement("h3");
      h.textContent = r.valid ? "✓ " + r.word.toUpperCase() + " is in the dictionary"
                              : "✗ " + r.word.toUpperCase() + " is not in this dictionary";
      card.appendChild(h);
      var meta = document.createElement("p");
      meta.className = "check-meta";
      meta.textContent = r.length + " letters · Scrabble " + r.scrabble + " points · Words With Friends " +
        r.wwf + " points" + (r.valid ? "" : " (score shown for the letters only — a word your game rejects scores nothing)");
      card.appendChild(meta);
      if (r.anagrams.length) {
        var ah = document.createElement("h4"); ah.textContent = "Anagrams of " + r.word;
        card.appendChild(ah); card.appendChild(chipRow(r.anagrams, state.game));
      }
      if (r.frontHooks.length || r.backHooks.length) {
        var hh = document.createElement("h4"); hh.textContent = "Hooks — add one letter and stay a word";
        card.appendChild(hh);
        if (r.frontHooks.length) {
          var fp = document.createElement("p"); fp.className = "check-meta";
          fp.textContent = "In front: " + r.frontHooks.join(", ").toUpperCase();
          card.appendChild(fp);
        }
        if (r.backHooks.length) {
          var bp = document.createElement("p"); bp.className = "check-meta";
          bp.textContent = "At the back: " + r.backHooks.join(", ").toUpperCase();
          card.appendChild(bp);
        }
      }
      container.appendChild(card);
    });
  }

  function runChecker(root) {
    var input = $("[data-check-input]", root);
    var text = input ? input.value : "";
    if (!/[a-zA-Z]/.test(text)) { $("[data-results]", root).innerHTML = ""; return; }
    ensureDict(function () {
      var t0 = performance.now();
      var results = checkWords(text);
      var ms = performance.now() - t0;
      renderCheck($("[data-results]", root), results);
      setSpeed(root, ms);
      syncURL(root);
    });
  }

  function runCrossword(root) {
    var input = $("[data-pattern-input]", root);
    var pattern = input ? input.value : "";
    if (pattern.replace(/[^a-zA-Z._*?]/g, "").length < 2) { $("[data-results]", root).innerHTML = ""; return; }
    ensureDict(function () {
      var t0 = performance.now();
      var words = patternSearch(pattern, {
        game: state.game,
        contains: ($("[data-contains]", root) || {}).value || "",
        exclude: ($("[data-exclude]", root) || {}).value || ""
      });
      var ms = performance.now() - t0;
      var container = $("[data-results]", root);
      container.innerHTML = "";
      if (!words.length) {
        container.innerHTML = '<p class="no-results">No dictionary word fits that pattern. Check the known letters — use <strong>.</strong> or <strong>?</strong> for each unknown square, and make sure at least one letter is known.</p>';
      } else {
        var head = document.createElement("p");
        head.className = "result-count";
        head.textContent = words.length + (words.length === 1 ? " word fits" : " words fit") + " — best score first.";
        container.appendChild(head);
        var wrap = document.createElement("div"); wrap.className = "chips";
        var SHOW = 240;
        words.slice(0, SHOW).forEach(function (r) { wrap.appendChild(chip(r)); });
        container.appendChild(wrap);
        if (words.length > SHOW) {
          var btn = document.createElement("button");
          btn.className = "btn ghost show-all";
          btn.textContent = "Show all " + words.length + " words";
          btn.addEventListener("click", function () {
            words.slice(SHOW).forEach(function (r) { wrap.appendChild(chip(r)); });
            btn.remove();
          });
          container.appendChild(btn);
        }
      }
      setSpeed(root, ms);
      syncURL(root);
    });
  }

  function runTool(root) {
    var mode = root.getAttribute("data-mode") || state.mode;
    if (mode === "wordle") runWordle(root);
    else if (mode === "checker") runChecker(root);
    else if (mode === "crossword") runCrossword(root);
    else runLetters(root);
  }

  function wireTool(root) {
    var mode = root.getAttribute("data-mode") || "unscramble";
    var lettersEl = $("[data-letters]", root);
    var debounce;
    function schedule() {
      clearTimeout(debounce);
      debounce = setTimeout(function () { runTool(root); }, 50);
    }
    buildBoardRow(root, schedule);
    var boardToggle = $("[data-board-toggle]", root);
    if (boardToggle) boardToggle.addEventListener("change", function () {
      var wrap = $("[data-board-wrap]", root);
      if (wrap) wrap.hidden = !boardToggle.checked;
      schedule();
    });
    var shareBtn = $("[data-share]", root);
    if (shareBtn) shareBtn.addEventListener("click", function () {
      syncURL(root);
      var note = $("[data-share-note]", root);
      function done(ok) { if (note) note.textContent = ok ? "Link copied — it restores this exact search." : location.href; }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(location.href).then(function () { done(true); }, function () { done(false); });
      } else done(false);
    });
    if (lettersEl) {
      lettersEl.addEventListener("input", schedule);
      lettersEl.addEventListener("focus", function () { ensureDict(function () {}); }, { once: true });
    }
    $$("input", root).forEach(function (el) {
      if (el !== lettersEl) el.addEventListener("input", schedule);
      el.addEventListener("focus", function () { ensureDict(function () {}); }, { once: true });
    });
    /* Selects (Length above all) fire no 'input' listener of their own here —
       bind 'change' so changing ONLY a dropdown re-runs the search at once. */
    $$("select", root).forEach(function (el) { el.addEventListener("change", schedule); });
    $$("[data-pos]", root).forEach(function (box, idx, arr) {
      box.addEventListener("input", function () {
        box.value = (box.value || "").slice(-1).toUpperCase();
        if (box.value && idx < arr.length - 1) arr[idx + 1].focus();
        schedule();
      });
      box.addEventListener("keydown", function (e) {
        if (e.key === "Backspace" && !box.value && idx > 0) arr[idx - 1].focus();
      });
    });
    // Shareable result links: opening a link restores the exact search —
    // letters, every filter, the game, the Wordle clues and the board row.
    var q = parseQuery(location.search);
    if (q.letters && lettersEl) lettersEl.value = q.letters;
    ["starts", "ends", "contains", "pattern", "include", "exclude"].forEach(function (k) {
      var el = $("[data-" + k + "]", root);
      if (el && q[k]) el.value = q[k];
    });
    var lenSel = $("[data-lenfilter]", root);
    if (lenSel && q.length) lenSel.value = String(q.length);
    if (q.tw) { var twRestore = $("[data-twoword]", root); if (twRestore) twRestore.checked = true; }
    if (q.game) {
      state.game = q.game;
      $$("[data-game]").forEach(function (sel) { sel.value = q.game; });
    }
    if (q.pos) {
      $$("[data-pos]", root).forEach(function (box, i) {
        var ch = q.pos[i];
        if (ch && /[a-z]/i.test(ch)) box.value = ch.toUpperCase();
      });
    }
    if (q.cells && boardToggle) {
      writeCells(root, q.cells);
      boardToggle.checked = true;
      var bwrap = $("[data-board-wrap]", root);
      if (bwrap) bwrap.hidden = false;
    }
    var defaultGame = root.getAttribute("data-default-game");
    if (defaultGame && !q.game) {
      state.game = defaultGame;
      $$("[data-game]").forEach(function (sel) { sel.value = defaultGame; });
    }
    var checkInput = $("[data-check-input]", root);
    if (checkInput && q.letters) checkInput.value = q.letters;
    var patInput = $("[data-pattern-input]", root);
    if (patInput && q.pattern) patInput.value = q.pattern;
    if ((lettersEl && lettersEl.value) || (checkInput && checkInput.value) || (patInput && patInput.value) || q.pos || q.include || q.exclude || q.starts || q.ends || q.contains || q.pattern || q.tw) schedule();
    var form = $("form", root);
    if (form) form.addEventListener("submit", function (e) { e.preventDefault(); schedule(); });
  }

  function setMode(mode, root) {
    state.mode = mode;
    $$("[data-tab]").forEach(function (tab) {
      tab.classList.toggle("active", tab.getAttribute("data-tab") === mode);
    });
    $$("[data-panel]").forEach(function (p) {
      p.hidden = p.getAttribute("data-panel") !== mode;
    });
    var active = $("[data-panel='" + mode + "']");
    if (active) { var inp = $("[data-letters]", active) || $("[data-pos]", active); if (inp) inp.focus(); }
  }

  document.addEventListener("DOMContentLoaded", function () {
    var multi = $("[data-tools]");
    if (multi) {
      $$("[data-tool]", multi).forEach(wireTool);
      $$("[data-tab]").forEach(function (tab) {
        tab.addEventListener("click", function () { setMode(tab.getAttribute("data-tab")); });
      });
      var q = new URLSearchParams(location.search);
      if (q.get("mode")) setMode(q.get("mode"));
      else if (location.hash) {
        var h = location.hash.replace("#", "");
        if ($("[data-panel='" + h + "']")) setMode(h);
      }
    } else {
      $$("[data-tool]").forEach(wireTool);
      var single = $("[data-tool]");
      if (single) state.mode = single.getAttribute("data-mode") || "unscramble";
    }
    $$("[data-game]").forEach(function (sel) {
      sel.addEventListener("change", function () {
        state.game = sel.value;
        $$("[data-game]").forEach(function (s2) { s2.value = sel.value; });
        $$("[data-tool]").forEach(function (root) {
          /* Only the visible tool re-runs: a hidden homepage panel re-running
             would also rewrite the shared URL from its own (empty) state. */
          var panel = root.closest ? root.closest("[data-panel]") : null;
          if (panel && panel.hidden) return;
          runTool(root);
        });
      });
    });
    // Warm the dictionary on idle so the first search feels instant.
    if ("requestIdleCallback" in window) requestIdleCallback(function () { ensureDict(function () {}); }, { timeout: 4000 });
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(function () {});
  });
})(typeof window !== "undefined" ? window : globalThis);
