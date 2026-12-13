# Word Solver


**Live site: [https://word-solver-94j.pages.dev/](https://word-solver-94j.pages.dev/)** — Word Solver — free word unscrambler, anagram solver, Wordle helper and Scrabble/Words With Friends finder, all in your browser.
Free word-game hub: **unscrambler, anagram solver, Wordle helper and
Scrabble / Words With Friends word finder** on one fast page, plus deep
word-list pages (2-letter words, words by length, words starting/ending
with every letter, letter-score tables).

- Colour: **#33691E** (deep board green) on pure white — Word Solver's own fleet colour.
- Dictionary: **181,319 words**, all solving done in the visitor's browser
  (`assets/data/words.txt`, ~1.7 MB plain text, CDN-compressed in transit,
  then cached by a service worker so the site works offline after first load).
  Sources and licences: `DICTIONARY.md`. Rebuild: `tools/build_dict.py`.
- Engine: `assets/js/solver.js` (pure core exported for Node).
  Verify: `node tests/engine.test.mjs` — **27/27 checks pass** (unscramble,
  wildcards with honest blank scoring, anagram exactness, filters, Wordle
  pattern/include/exclude, QI/ZA presence, big-rack speed ~47 ms).
- Build: `python3 build.py` → static pages + sitemap.xml + robots.txt.
- Ads: fleet Adsterra slot pattern (page-top 728×90, page-bottom 300×250 +
  Native, in-content 300×250 `results-after` below the tool/results area on
  the homepage and all four tool pages, `page-mid` on daily challenge + my
  lists, labelled footer Smartlink). Slots are empty placeholders until
  this site's own invoke keys are pasted into `assets/js/ads.js` during the
  launch chain (CHAIN_OWED step 7). The My Lists .txt export calls
  `noteGenuineDownload()` — inert until the real Smartlink URL is pasted
  into the single `ADS_CONFIG.smartlink` constant. Verify:
  `node tests/ads.test.mjs` (after a build). **No popunder, no social bar — ever.**
- Assumed production URL: https://word-solver-94j.pages.dev (confirm at Pages
  creation; if the project name differs, update `BASE` in build.py and rebuild).
- IndexNow key: `053a125ad3d3fe4853c3c191e4d9b3ab` (key file at repo root).

Launch-chain steps still owed: see `CHAIN_OWED.md`.
