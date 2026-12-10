// Ads track verification — run AFTER `python3 build.py`:
//   node tests/ads.test.mjs
// Covers: ADS_CONFIG carries exactly this site's own registered keys
// (Adsterra website 6268044, wired 10 Dec 2026 — no invented keys, no
// popunder/social bar), the genuine-download Smartlink hook is inert while
// the constant is empty and once-per-session once a URL exists, and the
// in-content slot structures are present in the built pages.
import { readFileSync } from "node:fs";
import vm from "node:vm";

let pass = 0, fail = 0;
function check(name, cond) {
  if (cond) { pass++; console.log("  PASS", name); }
  else { fail++; console.log("  FAIL", name); }
}

const adsSrc = readFileSync(new URL("../assets/js/ads.js", import.meta.url), "utf8");

function memStorage() {
  const m = new Map();
  return {
    getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => m.set(k, String(v)),
    removeItem: (k) => m.delete(k),
  };
}

function loadAds(storage) {
  const opened = [];
  const sandbox = {
    console,
    setTimeout,
    sessionStorage: storage,
    document: {
      readyState: "complete",
      addEventListener: () => {},
      querySelectorAll: () => [],
      createElement: () => ({ appendChild: () => {}, classList: { add: () => {} } }),
    },
    open: (url, target, features) => { opened.push({ url, target, features }); return null; },
  };
  sandbox.window = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(adsSrc, sandbox);
  return { sandbox, opened };
}

/* ---------- config carries exactly the site's registered keys ---------- */
const { sandbox, opened } = loadAds(memStorage());
check("ADS_CONFIG exists", !!sandbox.ADS_CONFIG);
const KEYS = {
  "page-top": "48280d632a2f26c0193c0c3d90f68330",       /* 728x90, placement 32774545 */
  "page-bottom": "dba8680efc7e1675406824cea65133b6",   /* 300x250, placement 32774529 */
  "results-after": "dba8680efc7e1675406824cea65133b6", /* shares the 300x250 placement */
  "page-mid": "dba8680efc7e1675406824cea65133b6",      /* shares the 300x250 placement */
};
const NATIVE_KEY = "8618d4f7c1b49350ec117c579630de78";  /* placement 32774504 */
check("slots are exactly the four wired slots",
  JSON.stringify(Object.keys(sandbox.ADS_CONFIG.slots).sort()) ===
  JSON.stringify(["page-bottom", "page-mid", "page-top", "results-after"]));
check("every slot invokes its own registered key on bauval.org",
  Object.entries(KEYS).every(([slot, key]) =>
    sandbox.ADS_CONFIG.slots[slot].includes(`https://bauval.org/22/${key}/invoke.js`)));
check("page-bottom also carries the Native placement + container",
  sandbox.ADS_CONFIG.slots["page-bottom"].includes(`https://bauval.org/21/${NATIVE_KEY}/invoke.js`) &&
  sandbox.ADS_CONFIG.slots["page-bottom"].includes(`container-${NATIVE_KEY}`));
check("ADS_CONFIG.smartlink is the site's registered Smartlink",
  sandbox.ADS_CONFIG.smartlink === "https://araplhn.org/4/98104d3697a93da58edca17336293a6f");
check("no popunder or social-bar invoke anywhere",
  !/\/1\/[0-9a-f]{16,}\/invoke\.js/.test(adsSrc) && !/\/14\/[0-9a-f]{16,}/.test(adsSrc));

/* ---------- the download hook is inert while the constant is empty ---------- */
check("noteGenuineDownload is defined", typeof sandbox.noteGenuineDownload === "function");
sandbox.ADS_CONFIG.smartlink = "";
check("inert: returns false with empty smartlink", sandbox.noteGenuineDownload() === false);
check("inert: window.open never called", opened.length === 0);

/* ---------- once a URL exists: once per session, new tab, never throws ---------- */
sandbox.ADS_CONFIG.smartlink = "https://example.invalid/smartlink";
check("active: first genuine download returns true", sandbox.noteGenuineDownload() === true);
check("active: Smartlink opened once, in a new tab",
  opened.length === 1 && opened[0].url === "https://example.invalid/smartlink" && opened[0].target === "_blank");
check("active: second download in same session returns false", sandbox.noteGenuineDownload() === false);
check("active: still only one open in the session", opened.length === 1);
const fresh = loadAds(memStorage());
fresh.sandbox.ADS_CONFIG.smartlink = "https://example.invalid/smartlink";
check("active: a new session may open it again", fresh.sandbox.noteGenuineDownload() === true);

/* ---------- slot structures in the built pages ---------- */
const count = (html, slot) => html.split(`data-slot="${slot}"`).length - 1;
const read = (rel) => readFileSync(new URL("../" + rel, import.meta.url), "utf8");

for (const rel of ["index.html", "unscrambler/index.html", "anagram-solver/index.html",
                   "wordle-helper/index.html", "scrabble-word-finder/index.html"]) {
  const html = read(rel);
  check(`${rel}: exactly one results-after slot`, count(html, "results-after") === 1);
  check(`${rel}: page-top and page-bottom slots intact`,
    count(html, "page-top") === 1 && count(html, "page-bottom") === 1);
}
for (const rel of ["daily-challenge/index.html", "my-lists/index.html"]) {
  const html = read(rel);
  check(`${rel}: exactly one page-mid slot`, count(html, "page-mid") === 1);
}
/* the slot sits below the tool/results area, never inside the panel */
const home = read("index.html");
check("homepage: results-after slot comes after the tools block",
  home.indexOf('data-slot="results-after"') > home.indexOf("data-tools"));
const un = read("unscrambler/index.html");
check("unscrambler: results-after slot comes after the results div",
  un.indexOf('data-slot="results-after"') > un.indexOf("data-results"));

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
