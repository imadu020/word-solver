// Daily Challenge + Saved Lists verification — run: node tests/features.test.mjs
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const WS = require("../assets/js/solver.js");
const X = require("../assets/js/extras.js");

const text = readFileSync(new URL("../assets/data/words.txt", import.meta.url), "utf8");
const words = text.split("\n").map((w) => w.trim()).filter(Boolean);
const dictSet = new Set(words);
WS.loadDictionary(text);
const scoreFn = (w) => WS.scoreWord(w, "scrabble");

let pass = 0, fail = 0;
function check(name, cond) {
  if (cond) { pass++; console.log("  PASS", name); }
  else { fail++; console.log("  FAIL", name); }
}
function memStorage() {
  const m = new Map();
  return {
    getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => m.set(k, String(v)),
    removeItem: (k) => m.delete(k),
  };
}
const sortedLetters = (w) => w.split("").sort().join("");
function formable(word, letters) {
  const have = {};
  for (const c of letters) have[c] = (have[c] || 0) + 1;
  for (const c of word) { if (!have[c]) return false; have[c]--; }
  return true;
}

/* ---------- daily puzzle determinism ---------- */
const p1 = X.dailyPuzzle(words, "2026-12-07", scoreFn);
const p2 = X.dailyPuzzle(words, "2026-12-07", scoreFn);
check("same date -> identical puzzle (target, letters, answers)",
  p1.target === p2.target && p1.letters === p2.letters &&
  JSON.stringify(p1.answers) === JSON.stringify(p2.answers));

const dates = ["2026-12-07", "2026-12-08", "2026-12-09", "2027-01-01", "2027-06-15", "2028-02-29"];
const puzzles = dates.map((d) => X.dailyPuzzle(words, d, scoreFn));
const distinct = new Set(puzzles.map((p) => p.target + "|" + p.letters));
check("different dates -> different puzzles (" + distinct.size + " distinct of " + dates.length + ")", distinct.size >= 4);
check("2026-12-07 puzzle differs from 2026-12-08 puzzle",
  puzzles[0].target !== puzzles[1].target || puzzles[0].letters !== puzzles[1].letters);

/* ---------- puzzle validity against the real dictionary ---------- */
for (const p of puzzles) {
  check(p.date + ": target '" + p.target + "' is a 7-letter dictionary word",
    p.target.length === 7 && dictSet.has(p.target));
  check(p.date + ": scrambled letters are a permutation of the target",
    sortedLetters(p.letters) === sortedLetters(p.target));
  check(p.date + ": scrambled letters differ from the target word", p.letters !== p.target);
  check(p.date + ": at least 25 answers", p.answers.length >= 25);
  check(p.date + ": every answer exists in the dictionary",
    p.answers.every((r) => dictSet.has(r.word)));
  check(p.date + ": every answer is formable from the day's letters",
    p.answers.every((r) => formable(r.word, p.letters)));
  check(p.date + ": every answer is 3-7 letters",
    p.answers.every((r) => r.word.length >= 3 && r.word.length <= 7));
  check(p.date + ": the target itself is among the answers",
    p.answers.some((r) => r.word === p.target));
  check(p.date + ": answer scores match the engine's Scrabble scores",
    p.answers.every((r) => r.score === WS.scoreWord(r.word, "scrabble")));
  check(p.date + ": totalScore is the sum of answer scores",
    p.totalScore === p.answers.reduce((s, r) => s + r.score, 0));
  check(p.date + ": no duplicate answers",
    new Set(p.answers.map((r) => r.word)).size === p.answers.length);
}
// Fallback scorer (used only if WordSolver is missing in the browser) must agree with the engine.
const pFallback = X.dailyPuzzle(words, "2026-12-07");
check("fallback scorer agrees with the engine on every answer",
  pFallback.answers.every((r) => r.score === WS.scoreWord(r.word, "scrabble")));

/* ---------- streak / daily state ---------- */
check("prevDayKey handles month boundary", X.prevDayKey("2026-03-01") === "2026-02-28");
check("prevDayKey handles leap year", X.prevDayKey("2028-03-01") === "2028-02-29");
check("prevDayKey handles year boundary", X.prevDayKey("2027-01-01") === "2026-12-31");

const st1 = memStorage();
let s = X.recordPlay(st1, "2026-12-07", { found: ["cat"], score: 5 });
check("first play: streak 1, totalDays 1", s.streak === 1 && s.totalDays === 1);
s = X.recordPlay(st1, "2026-12-07", { found: ["act", "cat"], score: 9 });
check("same-day replay: streak still 1, totalDays still 1, best score updated",
  s.streak === 1 && s.totalDays === 1 && s.bestScore === 9);
check("same-day replay: found words merged without duplicates",
  JSON.stringify(s.history["2026-12-07"].found) === JSON.stringify(["act", "cat"]));
s = X.recordPlay(st1, "2026-12-08", { found: ["dog"], score: 7 });
check("next consecutive day: streak 2", s.streak === 2 && s.totalDays === 2);
s = X.recordPlay(st1, "2026-12-10", { found: ["dog"], score: 7 });
check("gap day: streak resets to 1", s.streak === 1 && s.totalDays === 3);
const reloaded = X.loadDailyState(st1);
check("daily state persists across reload", reloaded.totalDays === 3 && reloaded.lastPlayed === "2026-12-10");
const corrupt = memStorage();
corrupt.setItem(X.DAILY_KEY, "{not json");
check("corrupt daily state falls back to defaults", X.loadDailyState(corrupt).streak === 0);

/* ---------- saved lists: CRUD + persistence + export ---------- */
const ls = memStorage();
const store = X.createListStore(ls);
check("new store has no lists", store.getLists().length === 0);
check("createList rejects an empty name", store.createList("   ") === null);
const l1 = store.createList("Q words");
check("createList returns the list", !!l1 && l1.name === "Q words" && l1.words.length === 0);
const l2 = store.createList("Bingo stems");
check("two lists coexist", store.getLists().length === 2 && l1.id !== l2.id);

store.addWord(l1.id, "QI");
store.addWord(l1.id, "qat");
store.addWord(l1.id, "qi"); // duplicate, different case
check("addWord lowercases and dedupes", JSON.stringify(store.getList(l1.id).words) === JSON.stringify(["qi", "qat"]));
check("addWord rejects non-words", store.addWord(l1.id, "!!") === null && store.addWord(l1.id, "") === null);
check("addWord to a missing list returns null", store.addWord("nope", "cat") === null);
store.addWord(l2.id, "retains");
check("words land in the right list",
  store.getList(l2.id).words.includes("retains") && !store.getList(l1.id).words.includes("retains"));

const renamed = store.renameList(l1.id, "Q & Z words");
check("renameList works", renamed && renamed.name === "Q & Z words" && store.getList(l1.id).name === "Q & Z words");
check("renameList rejects empty name", store.renameList(l1.id, " ") === null);

store.removeWord(l1.id, "qat");
check("removeWord works", JSON.stringify(store.getList(l1.id).words) === JSON.stringify(["qi"]));

const exported = store.exportText(l1.id);
check("export is plain text: name line, then one word per line", exported === "Q & Z words\nqi\n");
check("export of a missing list is null", store.exportText("nope") === null);

// Persistence: a fresh store over the same storage sees the same data.
const store2 = X.createListStore(ls);
check("lists persist across store instances (reload)",
  store2.getLists().length === 2 && store2.getList(l1.id).words.includes("qi"));
check("raw data really lives under the storage key",
  typeof ls.getItem(X.LISTS_KEY) === "string" && ls.getItem(X.LISTS_KEY).includes("retains"));

check("deleteList removes the list", store.deleteList(l2.id) === true && store.getLists().length === 1);
check("deleteList on a missing list returns false", store.deleteList(l2.id) === false);
const corrupt2 = memStorage();
corrupt2.setItem(X.LISTS_KEY, "garbage{");
check("corrupt list storage falls back to empty", X.createListStore(corrupt2).getLists().length === 0);

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
