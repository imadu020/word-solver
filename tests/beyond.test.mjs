// Beyond-Winners Tier 1 verification — run: node tests/beyond.test.mjs
// Covers: board-aware premium-square scoring (hand-computed), combined
// filters composing on the real dictionary, share-link round-trips, and
// the honest speed line rendering a measured value.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const WS = require("../assets/js/solver.js");

const text = readFileSync(new URL("../assets/data/words.txt", import.meta.url), "utf8");
WS.loadDictionary(text);

let pass = 0, fail = 0;
function check(name, cond) {
  if (cond) { pass++; console.log("  PASS", name); }
  else { fail++; console.log("  FAIL", name); }
}
const cells = (spec) => {
  const out = [];
  for (const [i, c] of Object.entries(spec)) out[Number(i)] = c;
  return out;
};
const flat = (groups) => groups.flatMap((g) => g.words.map((w) => w.word));

/* ---------- premium-square scoring, hand-computed ----------
   Scrabble: quiz = Q10 U1 I1 Z10 = 22. WWF: quiz = 10+2+1+10 = 23. */
check("plain board: quiz = 22", WS.scorePlay("quiz", [], "quiz", "scrabble") === 22);
check("DW on square 1: quiz = 22 x 2 = 44",
  WS.scorePlay("quiz", cells({ 0: { mult: "DW" } }), "quiz", "scrabble") === 44);
check("DW + TW stack: quiz = 22 x 2 x 3 = 132",
  WS.scorePlay("quiz", cells({ 0: { mult: "DW" }, 3: { mult: "TW" } }), "quiz", "scrabble") === 132);
check("DL under Q: quiz = 20+1+1+10 = 32",
  WS.scorePlay("quiz", cells({ 0: { mult: "DL" } }), "quiz", "scrabble") === 32);
check("TL under Z: quiz = 10+1+1+30 = 42",
  WS.scorePlay("quiz", cells({ 3: { mult: "TL" } }), "quiz", "scrabble") === 42);
check("blank covers Z: quiz from qui? = 10+1+1+0 = 12",
  WS.scorePlay("quiz", [], "qui?", "scrabble") === 12);
check("blank on DW still doubles the word: (10+1+1+0) x 2 = 24",
  WS.scorePlay("quiz", cells({ 0: { mult: "DW" } }), "qui?", "scrabble") === 24);
check("WWF values on the board: quiz = 23, DW = 46",
  WS.scorePlay("quiz", cells({ 0: { mult: "DW" } }), "quiz", "wwf") === 46);
check("unformable word scores null", WS.scorePlay("quiz", [], "qui", "scrabble") === null);

/* A tile already on the board: face value only, no premium, and it does
   not trigger the word premium on its own square (the real rule). */
check("fixed Q on a DW square still scores plain 22",
  WS.scorePlay("quiz", cells({ 0: { letter: "q", mult: "DW" } }), "uiz", "scrabble") === 22);
check("fixed Q + DW under a new tile: 22 x 2 = 44",
  WS.scorePlay("quiz", cells({ 0: { letter: "q" }, 1: { mult: "DW" } }), "uiz", "scrabble") === 44);
check("fixed letter mismatch scores null",
  WS.scorePlay("quiz", cells({ 0: { letter: "x" } }), "quiz", "scrabble") === null);

/* Bingo: all 7 tiles of a 7-tile rack played = +50 after multipliers.
   retains = 1+1+1+1+1+1+1 = 7, so 57 with the bingo. */
check("bingo: retains from a 7-tile rack = 7 + 50 = 57",
  WS.scorePlay("retains", [], "retains", "scrabble") === 57);
check("no bingo for a 6-letter play from the same rack: retina = 6",
  WS.scorePlay("retina", [], "retains", "scrabble") === 6);
check("bingo under DW: retains = 7 x 2 + 50 = 64",
  WS.scorePlay("retains", cells({ 0: { mult: "DW" } }), "retains", "scrabble") === 64);

/* Board search over the real dictionary, ranked by true score. */
let plays = WS.boardSearch("quiz", cells({ 0: { mult: "DW" } }), { game: "scrabble" });
check("board search: quiz is the top play at 44",
  plays.length > 0 && plays[0].word === "quiz" && plays[0].score === 44);
check("board search: results sorted by score, descending",
  plays.every((p, i) => i === 0 || plays[i - 1].score >= p.score));
plays = WS.boardSearch("uiz", cells({ 0: { letter: "q" } }), {});
check("board search with fixed Q: quiz found at 22, every play starts with q",
  plays.some((p) => p.word === "quiz" && p.score === 22) && plays.every((p) => p.word.startsWith("q")));
plays = WS.boardSearch("quiz", cells({ 0: { mult: "TW" } }), { starts: "q" });
check("board search composes with filters: starts-with q only, TW applies (quiz = 66)",
  plays.length > 0 && plays.every((p) => p.word.startsWith("q")) &&
  plays.some((p) => p.word === "quiz" && p.score === 66));

/* ---------- combined filters compose (real dictionary) ---------- */
let r = WS.unscramble("tcaer", { starts: "c", ends: "r", contains: "a", pattern: "c....", length: 5 });
check("all five filters at once: every result obeys every filter",
  flat(r).length > 0 && flat(r).every((w) =>
    w.length === 5 && w.startsWith("c") && w.endsWith("r") && w.includes("a") && WS.patternMatch(w, "c....")));
check("all five filters at once: 'cater' survives", flat(r).includes("cater"));
r = WS.unscramble("crane", { exactLength: true, pattern: "cr_ne" });
check("wildcard pattern: crane found, every result matches cr_ne",
  flat(r).includes("crane") && flat(r).every((w) => WS.patternMatch(w, "cr_ne")));
check("patternMatch: '.' '_' '*' are wildcards, letters are exact",
  WS.patternMatch("crane", "cr_ne") && WS.patternMatch("crane", "c.a.e") &&
  WS.patternMatch("crane", "cr*ne") && !WS.patternMatch("crane", "cr_nx") &&
  !WS.patternMatch("crane", "cr_ne ".trim() + "x") && !WS.patternMatch("cat", "c.t "));
let w = WS.wordleFilter("_____", "a", "", { starts: "c", contains: "r" });
check("wordle + shared filters: all start with c and contain a and r",
  w.length > 0 && w.every((x) => x.startsWith("c") && x.includes("a") && x.includes("r")));
check("wordle + length 4: impossible, returns none", WS.wordleFilter("_____", "", "", { length: 4 }).length === 0);
check("wordle + pattern filter composes",
  WS.wordleFilter("_____", "", "", { pattern: "c...." }).every((x) => x.startsWith("c")));

/* ---------- shareable result links round-trip ---------- */
const state = {
  mode: "scrabble", letters: "aeimrst?", starts: "ca", ends: "ing",
  contains: "qu", pattern: "c....", length: 7, game: "wwf",
  cells: cells({ 0: { letter: "q", mult: "DW" }, 3: { mult: "TL" }, 6: { mult: "TW" } })
};
const qs = WS.buildQuery(state);
const back = WS.parseQuery("?" + qs);
check("round-trip: scalar fields survive",
  back.mode === "scrabble" && back.letters === "aeimrst?" && back.starts === "ca" &&
  back.ends === "ing" && back.contains === "qu" && back.pattern === "c...." &&
  back.length === 7 && back.game === "wwf");
check("round-trip: board cells survive (fixed letter, premiums, alignment)",
  back.cells[0].letter === "q" && back.cells[0].mult === "DW" &&
  back.cells[3].mult === "TL" && back.cells[3].letter === "" &&
  back.cells[6].mult === "TW" && back.cells.length === 7);
check("round-trip: re-encoding the parsed state reproduces the same link",
  WS.buildQuery(back) === qs);
check("empty state encodes to an empty query", WS.buildQuery({}) === "");
check("default game (scrabble) is omitted from the link",
  !WS.buildQuery({ letters: "cat", game: "scrabble" }).includes("game="));
const wq = WS.parseQuery("?" + WS.buildQuery({ mode: "wordle", pos: "cr", include: "a", exclude: "stoe" }));
check("round-trip: wordle clues survive", wq.pos === "cr" && wq.include === "a" && wq.exclude === "stoe");
const wq2 = WS.parseQuery("?" + WS.buildQuery({ mode: "wordle", pos: "..c.." }));
check("round-trip: a lone green keeps its position (..c..)", wq2.pos === "..c..");

/* ---------- honest speed line: a measured value, rendered ---------- */
check("speed line format (whole ms)", WS.speedLine(181319, 12.34) === "Searched 181,319 words in 12 ms on your device");
check("speed line format (sub-10ms keeps a decimal)", WS.speedLine(181319, 3.26) === "Searched 181,319 words in 3.3 ms on your device");
check("dictionary word count is the real 181,319", WS.dictWordCount() === 181319);
const t0 = performance.now();
WS.unscramble("aeinprst?");
const measured = performance.now() - t0;
const line = WS.speedLine(WS.dictWordCount(), measured);
check("speed line renders the value measured around a real search",
  line.startsWith("Searched 181,319 words in ") && line.endsWith(" ms on your device") &&
  line.includes(measured < 10 ? measured.toFixed(1) : String(Math.round(measured))));
const src = readFileSync(new URL("../assets/js/solver.js", import.meta.url), "utf8");
check("UI times the actual search call with performance.now()", (src.match(/performance\.now\(\)/g) || []).length >= 4);
check("UI writes state into the URL (history.replaceState + buildQuery)",
  src.includes("history.replaceState") && src.includes("buildQuery(collectState(root))"));
for (const rel of ["index.html", "unscrambler/index.html", "anagram-solver/index.html",
                   "wordle-helper/index.html", "scrabble-word-finder/index.html"]) {
  const html = readFileSync(new URL("../" + rel, import.meta.url), "utf8");
  check(rel + ": speed line + share button + pattern filter present",
    html.includes("data-speed") && html.includes("data-share") && html.includes("data-pattern"));
}
const finder = readFileSync(new URL("../scrabble-word-finder/index.html", import.meta.url), "utf8");
check("finder page: board mode block present", finder.includes("data-board-toggle") && finder.includes("data-board-row"));
const home = readFileSync(new URL("../index.html", import.meta.url), "utf8");
check("homepage: board mode present in the scrabble panel", home.includes("data-board-toggle"));

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
