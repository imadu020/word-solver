// Independent correctness battery (added 10 Dec 2026, queue #34 own-result test).
// A brute-force reference implementation — written from the raw wordlist with
// plain per-word multiset maths, sharing NO code with the engine — is compared
// against the engine's full output (membership, scores, group order, in-group
// order) across a battery of racks: blanks, repeated letters, 10+ letter
// inputs, vowel-less inputs, exact-length (anagram) mode, combined filters,
// and the Wordle helper against a reference filter.
// Run: node tests/correctness.test.mjs
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const WS = require("../assets/js/solver.js");

const text = readFileSync(new URL("../assets/data/words.txt", import.meta.url), "utf8");
WS.loadDictionary(text);
const WORDS = text.split("\n").map((s) => s.trim()).filter(Boolean);

let pass = 0, fail = 0;
function check(name, cond, extra) {
  if (cond) { pass++; console.log("  PASS", name); }
  else { fail++; console.log("  FAIL", name, extra ? "— " + extra : ""); }
}

/* ---------- reference implementation (independent) ---------- */
const SCR = { a: 1, b: 3, c: 3, d: 2, e: 1, f: 4, g: 2, h: 4, i: 1, j: 8, k: 5, l: 1, m: 3, n: 1, o: 1, p: 3, q: 10, r: 1, s: 1, t: 1, u: 1, v: 4, w: 4, x: 8, y: 4, z: 10 };
function countsOf(s) { const c = {}; for (const ch of s) c[ch] = (c[ch] || 0) + 1; return c; }
function refUnscramble(letters, opts = {}) {
  const wild = (letters.match(/\?/g) || []).length;
  const rack = countsOf(letters.replace(/\?/g, ""));
  const total = letters.length;
  let maxLen = opts.exactLength ? total : Math.min(15, total);
  let minLen = opts.exactLength ? total : 2;
  if (opts.length) { maxLen = minLen = opts.length; }
  const byLen = new Map();
  for (const w of WORDS) {
    if (w.length < minLen || w.length > maxLen) continue;
    const wc = countsOf(w);
    let deficit = 0, score = 0;
    for (const ch of Object.keys(wc)) {
      const have = rack[ch] || 0;
      if (wc[ch] > have) deficit += wc[ch] - have;
      score += SCR[ch] * Math.min(wc[ch], have);
    }
    if (deficit > wild) continue;
    if (opts.starts && !w.startsWith(opts.starts)) continue;
    if (opts.ends && !w.endsWith(opts.ends)) continue;
    if (opts.contains && !w.includes(opts.contains)) continue;
    if (opts.pattern) {
      const p = opts.pattern;
      if (p.length !== w.length) continue;
      let ok = true;
      for (let i = 0; i < p.length; i++) if (p[i] !== "." && p[i] !== "_" && p[i] !== "*" && p[i] !== w[i]) { ok = false; break; }
      if (!ok) continue;
    }
    if (!byLen.has(w.length)) byLen.set(w.length, []);
    byLen.get(w.length).push({ word: w, score });
  }
  return [...byLen.keys()].sort((a, b) => b - a).map((len) => ({
    len,
    words: byLen.get(len).sort((x, y) => y.score - x.score || (x.word < y.word ? -1 : 1)),
  }));
}
function sameGroups(a, b) {
  const ja = JSON.stringify(a), jb = JSON.stringify(b);
  return ja === jb;
}

/* ---------- battery: unscramble vs reference ---------- */
const racks = [
  ["tca", {}], ["listen", {}], ["triangle", {}], ["aeiou", {}],
  ["bcdfg", {}],                       // vowel-less: expect zero results
  ["sstteell", {}],                    // heavy repeats
  ["ca?", {}], ["??", {}], ["a??", {}], ["qu?z", {}], ["zz?", {}],
  ["abcdefghijklmnopqrstuvwxyz".slice(0, 15), {}], // 15-letter input
  ["pneumoultramicroscopicsilicovolcanoconiosis".slice(0, 20), {}], // 20-letter input
  ["stressed", { exactLength: true }],
  ["retinas", { exactLength: true }],
  ["care", { starts: "c" }], ["care", { ends: "e" }],
  ["care", { contains: "ar" }], ["care", { length: 3 }],
  ["stare", { pattern: "s.a.e" }], ["stare", { pattern: "_____ " .trim() }],
  ["trainer", { starts: "tr", contains: "ai", length: 7 }],
  ["jazz", {}], ["qi", {}], ["qat", {}], ["xyz", {}],
  ["eeeer", {}], ["bookkeeper", {}], ["mississippi", {}],
  ["??aeiou", {}], ["a", {}], ["", {}],
];
let allMatch = true, totalWords = 0;
for (const [rack, opts] of racks) {
  const got = WS.unscramble(rack, opts);
  const want = refUnscramble(rack.toLowerCase().replace(/[^a-z?]/g, ""), opts);
  totalWords += want.reduce((n, g) => n + g.words.length, 0);
  if (!sameGroups(got, want)) {
    allMatch = false;
    const gw = new Set(got.flatMap((g) => g.words.map((w) => w.word)));
    const ww = new Set(want.flatMap((g) => g.words.map((w) => w.word)));
    const missing = [...ww].filter((w) => !gw.has(w)).slice(0, 5);
    const extra = [...gw].filter((w) => !ww.has(w)).slice(0, 5);
    console.log(`  MISMATCH rack='${rack}' opts=${JSON.stringify(opts)} missing=${missing} extra=${extra}`);
  }
}
check(`unscramble matches brute-force reference on ${racks.length} rack/filter cases (${totalWords.toLocaleString()} words compared incl. scores + ordering)`, allMatch);

/* no returned word ever uses a letter more times than provided (explicit audit) */
let auditOk = true;
for (const rack of ["sstteell", "eeeer", "mississippi", "aab", "??a"]) {
  const have = countsOf(rack.replace(/\?/g, ""));
  const wild = (rack.match(/\?/g) || []).length;
  for (const g of WS.unscramble(rack)) for (const r of g.words) {
    const wc = countsOf(r.word); let deficit = 0;
    for (const ch of Object.keys(wc)) deficit += Math.max(0, wc[ch] - (have[ch] || 0));
    if (deficit > wild) auditOk = false;
  }
}
check("letter-use audit: no word exceeds the rack (+blanks) on repeat-heavy racks", auditOk);

/* known anagrams spot-check */
const anag = (s) => WS.unscramble(s, { exactLength: true }).flatMap((g) => g.words.map((w) => w.word));
check("'stressed' exact anagrams include 'desserts'", anag("stressed").includes("desserts"));
check("'listen' exact anagrams include 'silent' + 'enlist'", anag("listen").includes("silent") && anag("listen").includes("enlist"));
check("'triangle' exact anagrams include 'integral' + 'altering'", anag("triangle").includes("integral") && anag("triangle").includes("altering"));
check("anagram results are all exact length", anag("bookkeeper").every((w) => w.length === 10));

/* duplicates never appear */
let dupOk = true;
for (const rack of ["trainer", "??aeiou", "sstteell"]) {
  const ws = WS.unscramble(rack).flatMap((g) => g.words.map((w) => w.word));
  if (new Set(ws).size !== ws.length) dupOk = false;
}
check("no duplicate words in any result set", dupOk);

/* ---------- wordle vs reference ---------- */
function refWordle(pattern, include, exclude) {
  const keep = new Set();
  for (const ch of pattern) if (ch !== "_" && ch !== ".") keep.add(ch);
  for (const ch of include) keep.add(ch);
  const banned = new Set([...exclude].filter((ch) => !keep.has(ch)));
  return WORDS.filter((w) => {
    if (w.length !== 5) return false;
    for (let i = 0; i < 5; i++) {
      if (pattern[i] !== "_" && pattern[i] !== "." && w[i] !== pattern[i]) return false;
      if (banned.has(w[i])) return false;
    }
    for (const ch of include) if (!w.includes(ch)) return false;
    return true;
  });
}
let wordleOk = true;
for (const [p, i, e] of [["_____", "", ""], ["s_a_e", "", ""], ["cr_ne", "a", "tos"], ["_____", "ae", "bcdfg"], ["abide", "", ""], ["__a__", "st", "e"]]) {
  const got = WS.wordleFilter(p, i, e);
  const want = refWordle(p, i, e);
  if (JSON.stringify(got) !== JSON.stringify(want)) { wordleOk = false; console.log("  WORDLE MISMATCH", p, i, e, got.length, want.length); }
}
check("wordleFilter matches reference on 6 clue sets", wordleOk);

/* ---------- scores ---------- */
check("scoreWord('quiz') = 22 Scrabble", WS.scoreWord("quiz", "scrabble") === 22);
check("scoreWord('jazz') = 29 Scrabble", WS.scoreWord("jazz", "scrabble") === 29);
check("scoreWord('jazz') = 31 WWF (J10+A1+Z10+Z10)", WS.scoreWord("jazz", "wwf") === 31);
check("blank-covered letters score 0 (ca? -> cat scores c+a only = 4)", (() => { const r = WS.unscramble("ca?").flatMap((g) => g.words).find((x) => x.word === "cat"); return r && r.score === 4; })());

/* ---------- two-word anagrams ---------- */
const pairs = (s, opts) => WS.twoWordAnagrams(s, opts);
const hasPair = (list, a, b) => list.some((p) => (p.w1 === a && p.w2 === b) || (p.w1 === b && p.w2 === a));
check("two-word: 'dormitory' -> dirty + room", hasPair(pairs("dormitory"), "dirty", "room"));
check("two-word: 'theeyes' -> they + see", hasPair(pairs("theeyes"), "they", "see"));
check("two-word: 'funeral' -> real + fun", hasPair(pairs("funeral"), "real", "fun"));
check("two-word: 'astronomer' -> moon + starer (or another true pair exists)", pairs("astronomer").length > 0);
let pairAudit = true, pairDup = true;
for (const s of ["dormitory", "theeyes", "funeral", "schoolmaster", "listen", "triangle"]) {
  const list = pairs(s);
  const keys = new Set();
  const want = s.split("").sort().join("");
  for (const p of list) {
    if ((p.w1 + p.w2).split("").sort().join("") !== want) pairAudit = false;
    if (!WORDS.includes(p.w1) || !WORDS.includes(p.w2)) pairAudit = false;
    const k = p.w1 + "+" + p.w2;
    if (keys.has(k)) pairDup = false;
    keys.add(k);
    if (p.score !== WS.scoreWord(p.w1, "scrabble") + WS.scoreWord(p.w2, "scrabble")) pairAudit = false;
  }
}
check("two-word audit: every pair uses exactly the input letters, both words real, scores exact", pairAudit);
check("two-word: no duplicate pairs", pairDup);
check("two-word: blanks rejected ('dormitor?' -> [])", pairs("dormitor?").length === 0);
check("two-word: >13 letters rejected", pairs("pneumonoultramic").length === 0);
check("two-word: sorted by combined score desc", (() => { const l = pairs("schoolmaster"); return l.every((p, i) => i === 0 || l[i - 1].score >= p.score); })());

/* ---------- regressions pinned 10 Dec 2026 ---------- */
check("dictionary total counts loaded words exactly (181,319)", WS.getDict().total === 181319);
import { readFileSync as _rf } from "node:fs";
const solverSrc = _rf(new URL("../assets/js/solver.js", import.meta.url), "utf8");
check("UI wiring: selects re-run the search on 'change' (length-filter bug)", solverSrc.includes('$$("select", root)') && solverSrc.includes('addEventListener("change", schedule)'));
check("UI wiring: game change skips hidden panels", solverSrc.includes('closest("[data-panel]")'));

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
