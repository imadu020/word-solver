/* Word Solver — engine + UI. Everything runs in the browser; the dictionary
   (assets/data/words.txt, 181,319 words — see DICTIONARY.md) is fetched once,
   then every search is instant and offline-capable.
   The pure engine (loadDictionary / unscramble / wordleFilter / scoreWord)
   is exported for Node so tests/engine.test.mjs can verify it headlessly. */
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

  /* ---------------- dictionary store ---------------- */
  var DICT = null; // { byLen: {len: [words]}, counts: {len: Uint8Array(words*26)} }

  function loadDictionary(text) {
    var byLen = {}, lines = text.split("\n"), i, w;
    for (i = 0; i < lines.length; i++) {
      w = lines[i].trim();
      if (!w) continue;
      (byLen[w.length] = byLen[w.length] || []).push(w);
    }
    var counts = {};
    Object.keys(byLen).forEach(function (len) {
      var arr = byLen[len], buf = new Uint8Array(arr.length * 26);
      for (var j = 0; j < arr.length; j++) {
        var word = arr[j], base = j * 26;
        for (var k = 0; k < word.length; k++) buf[base + word.charCodeAt(k) - 97]++;
      }
      counts[len] = buf;
    });
    DICT = { byLen: byLen, counts: counts, total: lines.length };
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
     opts: { exactLength:bool, starts, ends, contains, game, limitPerLen }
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
    var starts = (opts.starts || "").toLowerCase(), ends = (opts.ends || "").toLowerCase(),
        contains = (opts.contains || "").toLowerCase();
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
        if (starts && word.indexOf(starts) !== 0) continue;
        if (ends && word.slice(word.length - ends.length) !== ends) continue;
        if (contains && word.indexOf(contains) === -1) continue;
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
     (a letter in pattern/include is never excluded). */
  function wordleFilter(pattern, include, exclude) {
    if (!DICT) throw new Error("dictionary not loaded");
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
      if (okWord) out.push(w);
    }
    return out;
  }

  var api = { SCRABBLE: SCRABBLE, WWF: WWF, scoreWord: scoreWord,
              loadDictionary: loadDictionary, unscramble: unscramble,
              wordleFilter: wordleFilter, getDict: function () { return DICT; } };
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

  function runLetters(root) {
    var lettersEl = $("[data-letters]", root);
    var letters = lettersEl.value || "";
    if (letters.replace(/[^a-zA-Z?]/g, "").length < 2) { $("[data-results]", root).innerHTML = ""; return; }
    ensureDict(function () {
      var opts = {
        game: state.game,
        exactLength: state.mode === "anagram",
        starts: ($("[data-starts]", root) || {}).value || "",
        ends: ($("[data-ends]", root) || {}).value || "",
        contains: ($("[data-contains]", root) || {}).value || ""
      };
      var lenSel = $("[data-lenfilter]", root);
      var groups = unscramble(letters, opts);
      if (lenSel && lenSel.value !== "any") {
        var want = parseInt(lenSel.value, 10);
        groups = groups.filter(function (g) { return g.len === want; });
      }
      renderGroups($("[data-results]", root), groups);
    });
  }

  function runWordle(root) {
    var boxes = $$("[data-pos]", root);
    var pattern = boxes.map(function (b) { return (b.value || "_").toLowerCase(); }).join("");
    var include = ($("[data-include]", root) || {}).value || "";
    var exclude = ($("[data-exclude]", root) || {}).value || "";
    if (pattern === "_____" && !include && !exclude) { $("[data-results]", root).innerHTML = ""; return; }
    ensureDict(function () {
      var words = wordleFilter(pattern, include, exclude);
      var groups = words.length ? [{ len: 5, words: words.map(function (w) { return { word: w, score: scoreWord(w, state.game) }; }) }] : [];
      groups.forEach(function (g) { g.words.sort(function (a, b) { return a.word < b.word ? -1 : 1; }); });
      renderGroups($("[data-results]", root), groups);
    });
  }

  function wireTool(root) {
    var mode = root.getAttribute("data-mode") || "unscramble";
    var lettersEl = $("[data-letters]", root);
    var debounce;
    function schedule() {
      clearTimeout(debounce);
      debounce = setTimeout(function () {
        if (mode === "wordle") runWordle(root); else runLetters(root);
      }, 50);
    }
    if (lettersEl) {
      lettersEl.addEventListener("input", schedule);
      lettersEl.addEventListener("focus", function () { ensureDict(function () {}); }, { once: true });
    }
    $$("input", root).forEach(function (el) { if (el !== lettersEl) el.addEventListener("input", schedule); });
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
    // Deep links: ?letters=, ?starts=, ?ends=, ?contains=, ?len=
    var q = new URLSearchParams(location.search);
    if (q.get("letters") && lettersEl) lettersEl.value = q.get("letters");
    ["starts", "ends", "contains"].forEach(function (k) {
      var el = $("[data-" + k + "]", root);
      if (el && q.get(k)) el.value = q.get(k);
    });
    var lenSel = $("[data-lenfilter]", root);
    if (lenSel && q.get("len")) lenSel.value = q.get("len");
    if (lettersEl && lettersEl.value) schedule();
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
        $$("[data-tool]").forEach(function (root) {
          if (!root.hidden) {
            var mode = root.getAttribute("data-mode") || state.mode;
            if (mode === "wordle") runWordle(root); else runLetters(root);
          }
        });
      });
    });
    // Warm the dictionary on idle so the first search feels instant.
    if ("requestIdleCallback" in window) requestIdleCallback(function () { ensureDict(function () {}); }, { timeout: 4000 });
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(function () {});
  });
})(typeof window !== "undefined" ? window : globalThis);
