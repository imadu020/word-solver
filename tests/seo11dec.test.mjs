// 11 Dec SEO/query pass: brute-force verification of the new checker +
// crossword pattern engine, and a site audit (titles, canonicals, schema,
// sitemap exactness, internal links) over the built pages.
// Run AFTER `python3 build.py`: node tests/seo11dec.test.mjs
import { readFileSync, existsSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const WS = require("../assets/js/solver.js");
const text = readFileSync(new URL("../assets/data/words.txt", import.meta.url), "utf8");
WS.loadDictionary(text);
const WORDS = text.split("\n").map((s) => s.trim()).filter(Boolean);
const SET = new Set(WORDS);
let pass = 0, fail = 0;
function check(name, cond, extra) {
  if (cond) { pass++; console.log("  PASS", name); }
  else { fail++; console.log("  FAIL", name, extra ? "— " + extra : ""); }
}
const SCR = { a:1,b:3,c:3,d:2,e:1,f:4,g:2,h:4,i:1,j:8,k:5,l:1,m:3,n:1,o:1,p:3,q:10,r:1,s:1,t:1,u:1,v:4,w:4,x:8,y:4,z:10 };
const WWF = { a:1,b:4,c:4,d:2,e:1,f:4,g:3,h:3,i:1,j:10,k:5,l:2,m:4,n:2,o:1,p:4,q:10,r:1,s:1,t:1,u:2,v:5,w:4,x:8,y:3,z:10 };
const score = (w, t) => [...w].reduce((a, c) => a + t[c], 0);

/* checker vs brute force */
for (const w of ["qi", "cat", "listen", "triangle", "zzqx", "qoph", "friends"]) {
  const r = WS.checkWord(w);
  const refAnagrams = SET.has(w)
    ? WORDS.filter((x) => x !== w && x.length === w.length &&
        [...x].sort().join("") === [...w].sort().join("")).sort() : [];
  const refFront = [..."abcdefghijklmnopqrstuvwxyz"].map((c) => c + w).filter((x) => SET.has(x));
  const refBack = [..."abcdefghijklmnopqrstuvwxyz"].map((c) => w + c).filter((x) => SET.has(x));
  check(`checkWord(${w}) exact`,
    r.valid === SET.has(w) && r.scrabble === score(w, SCR) && r.wwf === score(w, WWF) &&
    JSON.stringify(r.anagrams) === JSON.stringify(refAnagrams) &&
    JSON.stringify(r.frontHooks) === JSON.stringify(refFront) &&
    JSON.stringify(r.backHooks) === JSON.stringify(refBack),
    JSON.stringify(r));
}
check("checkWords caps at 20 and parses separators",
  WS.checkWords(Array(25).fill("qi").join(", ")).length === 20 &&
  WS.checkWords("qi, qat za").map((r) => r.word).join() === "qi,qat,za");

/* pattern search vs brute force */
for (const [pat, opts] of [[".a..e", {}], ["c.t", {}], ["s...e", { exclude: "t" }],
                           ["?a??e", { contains: "r" }], ["..ing", {}], [".....", {}], ["q.", {}]]) {
  const got = WS.patternSearch(pat, opts);
  const p = pat.replace(/\?/g, ".");
  const ref = WORDS.filter((w) => w.length === p.length &&
      [...p].every((c, i) => c === "." || c === w[i]) &&
      [...(opts.contains || "")].every((c) => w.includes(c)) &&
      ![...(opts.exclude || "")].some((c) => w.includes(c)) &&
      /[a-z]/.test(p))
    .map((w) => ({ word: w, score: score(w, SCR) }))
    .sort((a, b) => b.score - a.score || (a.word < b.word ? -1 : 1));
  check(`patternSearch(${pat}) exact (${ref.length} words)`,
    JSON.stringify(got) === JSON.stringify(ref));
}

/* sample racks vs brute force (engine exactness spot battery) */
function refRack(rack) {
  const wild = (rack.match(/\?/g) || []).length;
  const have = {};
  for (const c of rack.replace(/\?/g, "")) have[c] = (have[c] || 0) + 1;
  const out = [];
  for (const w of WORDS) {
    if (w.length > rack.length || w.length < 2) continue;
    const need = {};
    for (const c of w) need[c] = (need[c] || 0) + 1;
    let deficit = 0, sc = 0;
    for (const c of Object.keys(need)) {
      deficit += Math.max(0, need[c] - (have[c] || 0));
      sc += SCR[c] * Math.min(need[c], have[c] || 0);
    }
    if (deficit <= wild) out.push(w + ":" + sc);
  }
  return out.sort();
}
for (const rack of ["listen", "trinagle", "jumbl?", "aeimrst", "qoph?", "sstteell"]) {
  const got = WS.unscramble(rack, {}).flatMap((g) => g.words.map((r) => r.word + ":" + r.score)).sort();
  check(`rack ${rack} exact vs brute force (${got.length} words)`,
    JSON.stringify(got) === JSON.stringify(refRack(rack)));
}

/* site audit over built pages */
const root = new URL("../", import.meta.url).pathname;
const dirs = readdirSync(root, { withFileTypes: true }).filter((d) => d.isDirectory() && !d.name.startsWith(".") && !["assets", "tests", "tools"].includes(d.name)).map((d) => d.name);
const pages = ["index.html", "404.html", ...dirs.filter((d) => existsSync(root + d + "/index.html")).map((d) => d + "/index.html")];
const titles = new Map(), descs = new Map();
let auditFail = [];
for (const pg of pages) {
  const h = readFileSync(root + pg, "utf8");
  const title = (h.match(/<title>(.*?)<\/title>/) || [])[1] || "";
  const desc = (h.match(/name="description" content="(.*?)"/) || [])[1] || "";
  if (titles.has(title)) auditFail.push(pg + " dup title");
  if (descs.has(desc) && pg !== "404.html") auditFail.push(pg + " dup desc");
  titles.set(title, pg); descs.set(desc, pg);
  if (pg !== "404.html") {
    if (title.length > 68) auditFail.push(pg + " title " + title.length);
    if (desc.length < 70 || desc.length > 165) auditFail.push(pg + " desc " + desc.length);
    const path = pg === "index.html" ? "/" : "/" + pg.replace("index.html", "");
    if (!h.includes(`<link rel="canonical" href="https://word-solver-94j.pages.dev${path}">`)) auditFail.push(pg + " canonical");
    if (!h.includes('property="og:image"') || !h.includes('name="twitter:card"')) auditFail.push(pg + " og/twitter");
  }
  if ((h.match(/<h1[ >]/g) || []).length !== 1) auditFail.push(pg + " h1 count");
  for (const m of h.matchAll(/application\/ld\+json">(.*?)<\/script>/gs)) {
    try { JSON.parse(m[1]); } catch { auditFail.push(pg + " bad JSON-LD"); }
  }
  for (const m of h.matchAll(/<img[^>]+>/g)) if (!/alt=/.test(m[0])) auditFail.push(pg + " img no alt");
  for (const m of h.matchAll(/href="(\/[^"#?]*)(?:[?#][^"]*)?"/g)) {
    const href = m[1];
    const target = href === "/" ? root + "index.html"
      : href.endsWith("/") ? root + href.slice(1) + "index.html" : root + href.slice(1);
    if (!existsSync(target)) auditFail.push(pg + " broken " + href);
  }
}
check(`site audit clean across ${pages.length} pages`, auditFail.length === 0, auditFail.slice(0, 8).join("; "));

const sitemap = readFileSync(root + "sitemap.xml", "utf8");
const smUrls = [...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map((m) => m[1]).sort();
const expect = pages.filter((p) => p !== "404.html")
  .map((p) => "https://word-solver-94j.pages.dev" + (p === "index.html" ? "/" : "/" + p.replace("index.html", ""))).sort();
check(`sitemap exact (${smUrls.length} URLs)`, JSON.stringify(smUrls) === JSON.stringify(expect));
check("robots points at sitemap",
  readFileSync(root + "robots.txt", "utf8").includes("Sitemap: https://word-solver-94j.pages.dev/sitemap.xml"));
for (const slug of ["words-with-friends-helper", "word-checker", "crossword-solver", "q-words-without-u", "how-to-unscramble-words"]) {
  check(`new page /${slug}/ in sitemap`, smUrls.includes(`https://word-solver-94j.pages.dev/${slug}/`));
}
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
