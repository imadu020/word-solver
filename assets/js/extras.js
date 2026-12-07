/* Word Solver — extras: Daily Challenge + Saved Word Lists.
   Pure logic (dailyPuzzle / list store / streak) is exported for Node so
   tests/features.test.mjs can verify it headlessly. Everything is computed
   client-side from the real dictionary file — there is no server. Scores and
   streaks live only in the visitor's own browser (localStorage). */
(function (global) {
  "use strict";

  /* ---------------- deterministic seed ---------------- */
  function hashString(str) {
    // FNV-1a 32-bit
    var h = 0x811c9dc5;
    for (var i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 0x01000193);
    }
    return h >>> 0;
  }

  function mulberry32(seed) {
    var a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /* Scrabble letter values — a read-only copy of solver.js's verified table,
     used only as a fallback when WordSolver.scoreWord is unavailable.
     tests/features.test.mjs asserts these scores match the engine's. */
  var SCRABBLE = { a: 1, b: 3, c: 3, d: 2, e: 1, f: 4, g: 2, h: 4, i: 1, j: 8, k: 5, l: 1, m: 3, n: 1, o: 1, p: 3, q: 10, r: 1, s: 1, t: 1, u: 1, v: 4, w: 4, x: 8, y: 4, z: 10 };
  function fallbackScore(word) {
    var s = 0;
    for (var i = 0; i < word.length; i++) s += SCRABBLE[word[i]] || 0;
    return s;
  }

  /* ---------------- dates ---------------- */
  function pad2(n) { return (n < 10 ? "0" : "") + n; }
  function todayKey(d) {
    d = d || new Date();
    return d.getFullYear() + "-" + pad2(d.getMonth() + 1) + "-" + pad2(d.getDate());
  }
  function prevDayKey(dateStr) {
    var p = dateStr.split("-");
    var d = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2]));
    d.setUTCDate(d.getUTCDate() - 1);
    return d.getUTCFullYear() + "-" + pad2(d.getUTCMonth() + 1) + "-" + pad2(d.getUTCDate());
  }

  /* ---------------- daily puzzle ----------------
     One seeded puzzle per date, built from the real dictionary words:
     a 7-letter target word; the challenge is every dictionary word of
     3+ letters its letters can make. Same date -> same puzzle, always. */
  function signature(word) { return word.split("").sort().join(""); }

  function buildSigMap(words) {
    var map = {};
    for (var i = 0; i < words.length; i++) {
      var w = words[i];
      if (w.length < 3 || w.length > 7) continue;
      var sig = signature(w);
      (map[sig] = map[sig] || []).push(w);
    }
    return map;
  }

  function answersFor(target, sigMap, scoreFn) {
    var letters = target.split(""), seen = {}, answers = [];
    var totalMasks = 1 << letters.length;
    for (var mask = 0; mask < totalMasks; mask++) {
      var bits = 0, m = mask;
      while (m) { bits += m & 1; m >>= 1; }
      if (bits < 3) continue;
      var sub = [];
      for (var i = 0; i < letters.length; i++) if (mask & (1 << i)) sub.push(letters[i]);
      var sig = sub.sort().join("");
      if (seen[sig]) continue;
      seen[sig] = true;
      var found = sigMap[sig];
      if (found) for (var j = 0; j < found.length; j++) answers.push({ word: found[j], score: scoreFn(found[j]) });
    }
    answers.sort(function (a, b) { return b.word.length - a.word.length || b.score - a.score || (a.word < b.word ? -1 : 1); });
    return answers;
  }

  function dailyPuzzle(words, dateStr, scoreFn) {
    scoreFn = scoreFn || fallbackScore;
    var rng = mulberry32(hashString("word-solver-daily:" + dateStr));
    var candidates = [];
    for (var i = 0; i < words.length; i++) if (words[i].length === 7) candidates.push(words[i]);
    if (!candidates.length) return null;
    var sigMap = buildSigMap(words);
    var start = Math.floor(rng() * candidates.length);
    var target = null, answers = null;
    for (var step = 0; step < candidates.length; step++) {
      var cand = candidates[(start + step) % candidates.length];
      var distinct = {};
      for (var k = 0; k < cand.length; k++) distinct[cand[k]] = true;
      if (Object.keys(distinct).length < 5) continue;
      var ans = answersFor(cand, sigMap, scoreFn);
      if (ans.length >= 25) { target = cand; answers = ans; break; }
    }
    if (!target) { target = candidates[start]; answers = answersFor(target, sigMap, scoreFn); }
    // Deterministic scramble: seeded shuffle, never the word itself.
    var letters = target.split("");
    for (var tries = 0; tries < 24; tries++) {
      var arr = letters.slice();
      for (var a = arr.length - 1; a > 0; a--) {
        var b = Math.floor(rng() * (a + 1));
        var tmp = arr[a]; arr[a] = arr[b]; arr[b] = tmp;
      }
      if (arr.join("") !== target) { letters = arr; break; }
    }
    var totalScore = 0;
    answers.forEach(function (r) { totalScore += r.score; });
    return { date: dateStr, target: target, letters: letters.join(""), answers: answers, totalScore: totalScore };
  }

  /* ---------------- daily state + streak (localStorage) ---------------- */
  var DAILY_KEY = "ws-daily-v1";
  function defaultDailyState() { return { streak: 0, lastPlayed: null, totalDays: 0, bestScore: 0, history: {} }; }

  function loadDailyState(storage) {
    try {
      var raw = storage.getItem(DAILY_KEY);
      if (!raw) return defaultDailyState();
      var st = JSON.parse(raw);
      if (!st || typeof st !== "object" || !st.history) return defaultDailyState();
      return st;
    } catch (e) { return defaultDailyState(); }
  }

  /* Record (or update) today's play. play = {found:[words], score:n, completed:bool, revealed:bool}.
     The streak counts consecutive days played, in this browser only. */
  function recordPlay(storage, dateStr, play) {
    var st = loadDailyState(storage);
    var h = st.history[dateStr];
    if (!h) {
      st.streak = (st.lastPlayed === prevDayKey(dateStr)) ? st.streak + 1 : 1;
      st.lastPlayed = dateStr;
      st.totalDays += 1;
      h = st.history[dateStr] = { found: [], score: 0, completed: false, revealed: false };
    }
    if (play) {
      if (play.found) {
        var set = {};
        h.found.forEach(function (w) { set[w] = true; });
        play.found.forEach(function (w) { set[w] = true; });
        h.found = Object.keys(set).sort();
      }
      if (typeof play.score === "number") h.score = play.score;
      if (play.completed) h.completed = true;
      if (play.revealed) h.revealed = true;
    }
    if (h.score > st.bestScore) st.bestScore = h.score;
    try { storage.setItem(DAILY_KEY, JSON.stringify(st)); } catch (e) {}
    return st;
  }

  /* ---------------- saved word lists (localStorage) ---------------- */
  var LISTS_KEY = "ws-lists-v1";
  var idCounter = 0;
  function newId() {
    idCounter++;
    return "l" + Date.now().toString(36) + "-" + idCounter.toString(36) + Math.random().toString(36).slice(2, 6);
  }
  function cleanName(name) { return String(name == null ? "" : name).trim().slice(0, 60); }
  function cleanWord(word) {
    var w = String(word == null ? "" : word).toLowerCase().replace(/[^a-z]/g, "");
    return w.length >= 1 && w.length <= 15 ? w : null;
  }

  function createListStore(storage, key) {
    key = key || LISTS_KEY;
    function load() {
      try {
        var raw = storage.getItem(key);
        if (!raw) return { lists: [] };
        var data = JSON.parse(raw);
        if (!data || !Array.isArray(data.lists)) return { lists: [] };
        return data;
      } catch (e) { return { lists: [] }; }
    }
    function save(data) { try { storage.setItem(key, JSON.stringify(data)); } catch (e) {} }
    function copy(list) { return { id: list.id, name: list.name, words: list.words.slice(), created: list.created }; }
    function find(data, id) {
      for (var i = 0; i < data.lists.length; i++) if (data.lists[i].id === id) return data.lists[i];
      return null;
    }
    return {
      getLists: function () { return load().lists.map(copy); },
      getList: function (id) { var l = find(load(), id); return l ? copy(l) : null; },
      createList: function (name) {
        name = cleanName(name);
        if (!name) return null;
        var data = load();
        var list = { id: newId(), name: name, words: [], created: new Date().toISOString() };
        data.lists.push(list);
        save(data);
        return copy(list);
      },
      renameList: function (id, name) {
        name = cleanName(name);
        if (!name) return null;
        var data = load(), l = find(data, id);
        if (!l) return null;
        l.name = name;
        save(data);
        return copy(l);
      },
      deleteList: function (id) {
        var data = load();
        var before = data.lists.length;
        data.lists = data.lists.filter(function (l) { return l.id !== id; });
        if (data.lists.length === before) return false;
        save(data);
        return true;
      },
      addWord: function (id, word) {
        var w = cleanWord(word);
        if (!w) return null;
        var data = load(), l = find(data, id);
        if (!l) return null;
        if (l.words.indexOf(w) === -1) l.words.push(w);
        save(data);
        return copy(l);
      },
      removeWord: function (id, word) {
        var w = cleanWord(word);
        var data = load(), l = find(data, id);
        if (!l || !w) return null;
        l.words = l.words.filter(function (x) { return x !== w; });
        save(data);
        return copy(l);
      },
      /* Plain-text export: the list name, then one word per line. */
      exportText: function (id) {
        var l = find(load(), id);
        if (!l) return null;
        return [l.name].concat(l.words).join("\n") + "\n";
      }
    };
  }

  var api = {
    hashString: hashString, mulberry32: mulberry32,
    todayKey: todayKey, prevDayKey: prevDayKey,
    dailyPuzzle: dailyPuzzle, buildSigMap: buildSigMap, answersFor: answersFor,
    loadDailyState: loadDailyState, recordPlay: recordPlay, DAILY_KEY: DAILY_KEY,
    createListStore: createListStore, LISTS_KEY: LISTS_KEY
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.WordSolverExtras = api;

  /* ================= browser UI ================= */
  if (typeof document === "undefined") return;

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function scoreOf(word) {
    return (global.WordSolver && global.WordSolver.scoreWord) ? global.WordSolver.scoreWord(word, "scrabble") : fallbackScore(word);
  }
  function getStore() {
    if (!getStore._s) { try { getStore._s = createListStore(global.localStorage); } catch (e) { getStore._s = null; } }
    return getStore._s;
  }

  /* ---------- save-to-list menu (used by the + button on result chips) ---------- */
  var openMenu = null;
  function closeMenu() { if (openMenu) { openMenu.remove(); openMenu = null; } }
  document.addEventListener("click", function (e) { if (openMenu && !openMenu.contains(e.target)) closeMenu(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeMenu(); });

  function showSaveMenu(anchor, word, done) {
    closeMenu();
    var store = getStore();
    if (!store) { done(false, "Saving is unavailable — this browser blocked local storage."); return; }
    var menu = el("div", "save-menu");
    menu.setAttribute("role", "menu");
    var head = el("p", "save-menu-head", "Save “" + word + "” to…");
    menu.appendChild(head);
    function render() {
      $$(".save-menu-item,.save-menu-form", menu).forEach(function (n) { n.remove(); });
      var lists = store.getLists();
      lists.forEach(function (l) {
        var b = el("button", "save-menu-item", l.name + " (" + l.words.length + ")");
        b.type = "button";
        b.addEventListener("click", function () {
          store.addWord(l.id, word);
          closeMenu();
          done(true, "Saved “" + word + "” to “" + l.name + "”.");
        });
        menu.appendChild(b);
      });
      var nb = el("button", "save-menu-item save-menu-new", lists.length ? "＋ New list…" : "＋ Create your first list");
      nb.type = "button";
      nb.addEventListener("click", function () {
        nb.remove();
        var form = el("form", "save-menu-form");
        var inp = document.createElement("input");
        inp.type = "text"; inp.maxLength = 60; inp.placeholder = "List name"; inp.setAttribute("aria-label", "New list name");
        var go = el("button", "btn", "Create & save");
        go.type = "submit";
        form.appendChild(inp); form.appendChild(go);
        form.addEventListener("submit", function (ev) {
          ev.preventDefault();
          var created = store.createList(inp.value);
          if (!created) { inp.focus(); return; }
          store.addWord(created.id, word);
          closeMenu();
          done(true, "Saved “" + word + "” to your new list “" + created.name + "”.");
        });
        menu.appendChild(form);
        inp.focus();
      });
      menu.appendChild(nb);
      var view = el("a", "save-menu-item save-menu-view", "View My Lists →");
      view.href = "/my-lists/";
      menu.appendChild(view);
    }
    render();
    document.body.appendChild(menu);
    var r = anchor.getBoundingClientRect();
    menu.style.top = (r.bottom + global.scrollY + 6) + "px";
    menu.style.left = Math.max(8, Math.min(r.left + global.scrollX, global.innerWidth - 250)) + "px";
    openMenu = menu;
  }

  /* ---------- daily challenge ---------- */
  function initDaily(root) {
    var dateStr = todayKey();
    var dateEl = $("[data-daily-date]", root);
    if (dateEl) dateEl.textContent = dateStr;
    var statusEl = $("[data-daily-status]", root);
    var tilesEl = $("[data-daily-tiles]", root);
    var form = $("[data-daily-form]", root);
    var guessEl = $("[data-daily-guess]", root);
    var msgEl = $("[data-daily-msg]", root);
    var progressEl = $("[data-daily-progress]", root);
    var foundEl = $("[data-daily-found]", root);
    var streakEl = $("[data-daily-streak]", root);
    var revealBtn = $("[data-daily-reveal]", root);
    var answersEl = $("[data-daily-answers]", root);
    var puzzle = null, answerSet = {}, foundSet = {}, finished = false;

    function renderStreak() {
      var st = loadDailyState(global.localStorage);
      var bits = [];
      bits.push("Streak: " + st.streak + (st.streak === 1 ? " day" : " days") + " played in a row");
      bits.push("Days played in total: " + st.totalDays);
      if (st.bestScore) bits.push("Best daily score: " + st.bestScore);
      streakEl.textContent = bits.join(" · ") + " — saved only in this browser.";
    }
    function currentScore() {
      var s = 0;
      Object.keys(foundSet).forEach(function (w) { s += scoreOf(w); });
      return s;
    }
    function renderFound() {
      foundEl.innerHTML = "";
      var words = Object.keys(foundSet).sort(function (a, b) { return b.length - a.length || scoreOf(b) - scoreOf(a) || (a < b ? -1 : 1); });
      words.forEach(function (w) {
        var c = el("span", "chip");
        var cw = el("span", "chip-word", w);
        var cs = el("span", "chip-score", String(scoreOf(w)));
        if (w === puzzle.target) c.classList.add("chip-target");
        c.appendChild(cw); c.appendChild(cs);
        foundEl.appendChild(c);
      });
      var score = currentScore();
      progressEl.textContent = "Found " + words.length + " of " + puzzle.answers.length + " words · Score " + score + " of " + puzzle.totalScore + (foundSet[puzzle.target] ? " · You found the 7-letter word!" : "");
      return score;
    }
    function persist(revealed) {
      var st = recordPlay(global.localStorage, dateStr, {
        found: Object.keys(foundSet),
        score: currentScore(),
        completed: Object.keys(foundSet).length === puzzle.answers.length,
        revealed: !!revealed
      });
      renderStreak();
      return st;
    }
    function setMsg(text, good) {
      msgEl.textContent = text;
      msgEl.className = "daily-msg" + (good ? " good" : "");
    }

    statusEl.textContent = "Loading the 181,319-word dictionary — one time only…";
    fetch("/assets/data/words.txt").then(function (r) { return r.text(); }).then(function (text) {
      var words = text.split("\n").map(function (w) { return w.trim(); }).filter(Boolean);
      puzzle = dailyPuzzle(words, dateStr, scoreOf);
      statusEl.textContent = "";
      tilesEl.innerHTML = "";
      puzzle.letters.split("").forEach(function (ch) { tilesEl.appendChild(el("span", "tile", ch.toUpperCase())); });
      puzzle.answers.forEach(function (r) { answerSet[r.word] = true; });
      var st = loadDailyState(global.localStorage);
      var h = st.history[dateStr];
      if (h) h.found.forEach(function (w) { if (answerSet[w]) foundSet[w] = true; });
      renderFound();
      renderStreak();
      if (h && h.revealed) showAnswers(true);
      if (Object.keys(foundSet).length === puzzle.answers.length) { finished = true; setMsg("Complete — you found every word. Come back tomorrow for a new puzzle.", true); }
      guessEl.focus();
    }).catch(function () { statusEl.textContent = "The dictionary could not load — check your connection and reload the page."; });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!puzzle || finished) return;
      var guess = (guessEl.value || "").toLowerCase().replace(/[^a-z]/g, "");
      guessEl.value = "";
      if (guess.length < 3) { setMsg("Words need at least 3 letters."); return; }
      if (foundSet[guess]) { setMsg("You already found “" + guess + "”."); return; }
      if (!answerSet[guess]) { setMsg("“" + guess + "” is not one of today's words — it either isn't in the dictionary or can't be made from today's letters."); return; }
      foundSet[guess] = true;
      var score = renderFound();
      persist(false);
      if (guess === puzzle.target) setMsg("That's the 7-letter word — " + scoreOf(guess) + " points!", true);
      else setMsg("“" + guess + "” — +" + scoreOf(guess) + " points.", true);
      if (Object.keys(foundSet).length === puzzle.answers.length) {
        finished = true;
        persist(false);
        setMsg("Complete — every word found, score " + score + ". Come back tomorrow for a new puzzle.", true);
      }
    });

    function showAnswers(silent) {
      if (!puzzle) return;
      answersEl.innerHTML = "";
      var rest = puzzle.answers.filter(function (r) { return !foundSet[r.word]; });
      var h = el("h3", null, silent ? "Answers you didn't find" : "All the words you missed");
      answersEl.appendChild(h);
      var wrap = el("div", "chips");
      rest.forEach(function (r) {
        var c = el("span", "chip");
        c.appendChild(el("span", "chip-word", r.word));
        c.appendChild(el("span", "chip-score", String(r.score)));
        wrap.appendChild(c);
      });
      answersEl.appendChild(wrap);
      if (!rest.length) answersEl.appendChild(el("p", null, "None — you found them all."));
    }
    if (revealBtn) revealBtn.addEventListener("click", function () {
      if (!puzzle || finished) return;
      finished = true;
      persist(true);
      showAnswers(false);
      setMsg("Answers revealed — today's score stays as it is. A fresh puzzle arrives tomorrow.");
    });
  }

  /* ---------- my lists page ---------- */
  function initLists(root) {
    var store = getStore();
    var container = $("[data-lists-container]", root);
    var createForm = $("[data-list-create]", root);
    var nameEl = $("[data-list-name]", root);
    var noteEl = $("[data-lists-note]", root);
    if (!store) { noteEl.textContent = "Saving is unavailable — this browser blocked local storage."; return; }

    function render() {
      container.innerHTML = "";
      var lists = store.getLists();
      if (!lists.length) {
        container.appendChild(el("p", "no-results", "No lists yet. Create one above, or tap the + button on any word in the solver results to start one."));
        return;
      }
      lists.forEach(function (list) {
        var card = el("section", "list-card");
        var headRow = el("div", "list-head");
        var title = el("h3", "list-title", list.name);
        var count = el("span", "small", list.words.length + (list.words.length === 1 ? " word" : " words"));
        headRow.appendChild(title); headRow.appendChild(count);
        var actions = el("div", "list-actions");
        var renameBtn = el("button", "btn ghost list-btn", "Rename"); renameBtn.type = "button";
        var exportBtn = el("button", "btn ghost list-btn", "Export .txt"); exportBtn.type = "button";
        var deleteBtn = el("button", "btn ghost list-btn danger", "Delete list"); deleteBtn.type = "button";
        actions.appendChild(renameBtn); actions.appendChild(exportBtn); actions.appendChild(deleteBtn);
        headRow.appendChild(actions);
        card.appendChild(headRow);

        renameBtn.addEventListener("click", function () {
          headRow.innerHTML = "";
          var form = el("form", "list-rename-form");
          var inp = document.createElement("input");
          inp.type = "text"; inp.value = list.name; inp.maxLength = 60; inp.setAttribute("aria-label", "New list name");
          var save = el("button", "btn list-btn", "Save"); save.type = "submit";
          var cancel = el("button", "btn ghost list-btn", "Cancel"); cancel.type = "button";
          cancel.addEventListener("click", render);
          form.appendChild(inp); form.appendChild(save); form.appendChild(cancel);
          form.addEventListener("submit", function (ev) { ev.preventDefault(); if (store.renameList(list.id, inp.value)) render(); });
          headRow.appendChild(form);
          inp.focus(); inp.select();
        });
        exportBtn.addEventListener("click", function () {
          var text = store.exportText(list.id);
          if (text == null) return;
          var blob = new Blob([text], { type: "text/plain" });
          var a = document.createElement("a");
          a.href = URL.createObjectURL(blob);
          a.download = list.name.replace(/[^\w\- ]+/g, "").trim().replace(/\s+/g, "-").toLowerCase() + ".txt";
          document.body.appendChild(a); a.click(); a.remove();
          setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
          /* Genuine download completed — note it for the once-per-session
             Smartlink hook in ads.js (inert until the site's real Smartlink
             URL is pasted into ADS_CONFIG; the download above is untouched). */
          if (typeof window !== "undefined" && window.noteGenuineDownload) window.noteGenuineDownload();
        });
        deleteBtn.addEventListener("click", function () {
          if (deleteBtn.dataset.armed) { store.deleteList(list.id); render(); }
          else { deleteBtn.dataset.armed = "1"; deleteBtn.textContent = "Tap again to confirm delete"; }
        });

        var chipsWrap = el("div", "chips");
        if (!list.words.length) chipsWrap.appendChild(el("p", "small", "Empty — add words from any solver result with its + button, or below."));
        list.words.forEach(function (w) {
          var c = el("span", "chip");
          c.appendChild(el("span", "chip-word", w));
          c.appendChild(el("span", "chip-score", String(scoreOf(w))));
          var x = el("button", "chip-remove", "×");
          x.type = "button"; x.title = "Remove " + w; x.setAttribute("aria-label", "Remove " + w);
          x.addEventListener("click", function () { store.removeWord(list.id, w); render(); });
          c.appendChild(x);
          chipsWrap.appendChild(c);
        });
        card.appendChild(chipsWrap);

        var addForm = el("form", "list-add-form");
        var addInp = document.createElement("input");
        addInp.type = "text"; addInp.maxLength = 15; addInp.placeholder = "Add a word";
        addInp.setAttribute("aria-label", "Add a word to " + list.name);
        addInp.autocapitalize = "none"; addInp.spellcheck = false;
        var addBtn = el("button", "btn ghost list-btn", "Add"); addBtn.type = "submit";
        addForm.appendChild(addInp); addForm.appendChild(addBtn);
        addForm.addEventListener("submit", function (ev) {
          ev.preventDefault();
          if (store.addWord(list.id, addInp.value)) render();
          else { addInp.focus(); }
        });
        card.appendChild(addForm);
        container.appendChild(card);
      });
    }
    createForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var created = store.createList(nameEl.value);
      if (created) { nameEl.value = ""; render(); }
      else nameEl.focus();
    });
    render();
  }

  document.addEventListener("DOMContentLoaded", function () {
    var daily = $("[data-daily]");
    if (daily) initDaily(daily);
    var lists = $("[data-my-lists]");
    if (lists) initLists(lists);
    // Feedback line for chip saves, injected once near the first tool/results area.
    document.addEventListener("click", function (e) {
      var btn = e.target && e.target.closest ? e.target.closest(".chip-save") : null;
      if (!btn) return;
      e.preventDefault(); e.stopPropagation();
      var word = btn.getAttribute("data-word");
      showSaveMenu(btn, word, function (ok, msg) {
        var note = $("[data-save-note]");
        if (!note) {
          note = el("p", "save-note");
          note.setAttribute("data-save-note", "");
          note.setAttribute("role", "status");
          var host = $("[data-results]") || $("main");
          if (host && host.parentNode) host.parentNode.insertBefore(note, host);
        }
        note.textContent = msg;
        if (ok) { btn.textContent = "✓"; setTimeout(function () { btn.textContent = "+"; }, 1200); }
      });
    });
  });
})(typeof window !== "undefined" ? window : globalThis);
