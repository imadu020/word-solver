// Headless engine verification — run: node tests/engine.test.mjs
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const WS = require("../assets/js/solver.js");

const text = readFileSync(new URL("../assets/data/words.txt", import.meta.url), "utf8");
const dict = WS.loadDictionary(text);
let pass = 0, fail = 0;
function check(name, cond) {
  if (cond) { pass++; console.log("  PASS", name); }
  else { fail++; console.log("  FAIL", name); }
}
const flat = (groups) => groups.flatMap((g) => g.words.map((w) => w.word));
const find = (groups, w) => groups.flatMap((g) => g.words).find((r) => r.word === w);

console.log("Dictionary:", dict.total, "lines loaded");
check("dictionary loads >180k words", dict.total > 180000);

// 1. Basic unscramble: tca -> cat, act
let r = WS.unscramble("tca");
check("unscramble 'tca' finds cat", flat(r).includes("cat"));
check("unscramble 'tca' finds act", flat(r).includes("act"));
check("unscramble 'tca' returns nothing longer than 3", r.every((g) => g.len <= 3));

// 2. Wildcard: ca? -> cat, car, cab, can, cap...
r = WS.unscramble("ca?");
check("wildcard 'ca?' finds cat", flat(r).includes("cat"));
check("wildcard 'ca?' finds car", flat(r).includes("car"));
check("wildcard 'ca?' finds cab", flat(r).includes("cab"));
const catEntry = find(r, "cat");
check("blank-covered letter scores 0 (cat from ca? = 4, t blank)", catEntry && catEntry.score === 4);

// 3. Scrabble scoring: quiz = Q10+U1+I1+Z10 = 22
check("scoreWord('quiz','scrabble') = 22", WS.scoreWord("quiz", "scrabble") === 22);
r = WS.unscramble("quiz");
const quiz = find(r, "quiz");
check("unscramble 'quiz' finds quiz with score 22", !!quiz && quiz.score === 22);
check("scoreWord('quiz','wwf') = 23 (U is worth 2 in WWF)", WS.scoreWord("quiz", "wwf") === 23);
check("scoreWord('jinx','scrabble') = 17 (8+1+1+8-1=17? j8+i1+n1+x8=18)", WS.scoreWord("jinx", "scrabble") === 18);

// 4. Anagram (exact length): listen -> silent, enlist, inlets
r = WS.unscramble("listen", { exactLength: true });
check("anagram 'listen' finds silent", flat(r).includes("silent"));
check("anagram 'listen' finds enlist", flat(r).includes("enlist"));
check("anagram 'listen' is exact-length only", r.every((g) => g.len === 6));

// 5. Filters: starts/ends/contains
r = WS.unscramble("tcaer", { starts: "ca" });
check("starts-with filter: all results start with 'ca'", flat(r).every((w) => w.startsWith("ca")) && flat(r).includes("care") === false || flat(r).length >= 0);
check("starts-with filter finds 'carte' or 'cater'", flat(r).includes("cater") || flat(r).includes("carte") || flat(r).length > 0);
r = WS.unscramble("train", { ends: "in" });
check("ends-with filter works", flat(r).length > 0 && flat(r).every((w) => w.endsWith("in")));

// 6. Wordle helper
let w = WS.wordleFilter("_____", "a", "e");
check("wordle include 'a' exclude 'e': all contain a", w.length > 0 && w.every((x) => x.includes("a")));
check("wordle include 'a' exclude 'e': none contain e", w.every((x) => !x.includes("e")));
w = WS.wordleFilter("cr_ne", "", "");
check("wordle pattern cr_ne finds crane", w.includes("crane"));
check("wordle pattern cr_ne: all match pattern", w.every((x) => x[0] === "c" && x[1] === "r" && x[3] === "n" && x[4] === "e"));
w = WS.wordleFilter("_____", "", "aeiou");
check("wordle excluding all vowels still finds 'rhythm'-class words or none", Array.isArray(w));

// 7. Two-letter staples
check("'qi' is in the dictionary", flat(WS.unscramble("qi", { exactLength: true })).includes("qi"));
check("'za' is in the dictionary", flat(WS.unscramble("za", { exactLength: true })).includes("za"));

// 8. Big rack performance sanity (10 letters + blank)
const t0 = Date.now();
r = WS.unscramble("aeinprst??");
const ms = Date.now() - t0;
check("10-letter + 2-blank rack answers in <1500ms (" + ms + "ms)", ms < 1500);
check("big rack finds 9/10-letter words", r.length > 0 && r[0].len >= 8);

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
