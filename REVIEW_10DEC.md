# Word Solver — deep review + six-axis build (queue #34), 10 Dec 2026

Live: https://word-solver-94j.pages.dev · Colour #33691E · Halal verdict (7 Dec): clean — a word-game tool, no gambling content (Scrabble/WWF are word games; the helper computes word scores, it is not a betting or casino product).

## 1. Deep review (whole site, as found)
75 pages (74 in sitemap + 404): homepage with 4 tabbed tools (Unscrambler, Anagram Solver, Wordle Helper, Scrabble Finder with board mode), Daily Challenge, My Lists, and the words-by-length / starting-with / ending-with reference library. Dictionary: 181,319 words (ENABLE spine + attested public-domain extras, profanity-filtered — DICTIONARY.md), verified clean before any change: sorted, 0 duplicates, all a–z, lengths 2–15. Ads: slots wired dark (page-top / page-bottom / results-after / page-mid placeholders, smartlink empty, no popunder/social bar) — correct fleet pattern for an unregistered site; nothing invented. Live site was byte-identical to repo HEAD 8422cff at review start.

## 2. Your Own Result test (release-blocking) — PASS
New `tests/correctness.test.mjs`: a brute-force reference implementation (plain per-word multiset maths over the raw wordlist, sharing no code with the engine) compared against the engine's FULL output — membership, scores, group order and in-group order — across 32 rack/filter cases: blanks (`ca?`, `??`, `qu?z`), heavy repeats (`sstteell`, `mississippi`, `bookkeeper`), vowel-less (`bcdfg` → correctly empty), 15- and 20-letter inputs, exact-anagram mode, starts/ends/contains/length/pattern filters and combinations. **18,576 words compared — exact match on every case.** Letter-use audit: no returned word ever uses a letter more times than the rack (+blanks) provides. Known anagrams spot-checked (stressed→desserts, listen→silent/enlist, triangle→integral/altering). Wordle helper matched the reference on 6 clue sets. Scores verified (quiz=22, jazz=29 Scrabble / 31 WWF; blank-covered letters score 0). No duplicates anywhere. One failure during testing was the test's own wrong WWF expectation (31 is correct), not the engine.
**The solver engine needed no correctness fix — it was already exact.**

## 3. Stranger test (PC + mobile) — 1 real bug found and fixed
Round 1 (Playwright, local build): core job works end to end on both (type trinagle → triangle/integral; filters; tap chip copies). Three findings:
- **BUG (fixed): the Length dropdown did nothing on its own.** `wireTool` bound re-runs to `input` events on `<input>` elements only; the Length control is a `<select>` with no listener, so changing only the dropdown left stale results until the next keystroke. The same gap meant a hidden homepage panel could rewrite the shared URL when Scoring changed. Fixes in solver.js: every `<select>` in a tool now re-runs on `change`; the game-change handler skips tools inside hidden panels. Both pinned by regression checks.
- **Touch targets (fixed):** result chips were 30px tall, the save "+" 29×30, share/show-all/board/list buttons 34px. All interactive controls now ≥44px (chips min-height 44, save 44×44, buttons padded to 44) — re-measured on a 390px viewport: zero controls under 40px, no horizontal overflow.
- The one console error seen was the sandbox proxy failing Google Fonts (environment, not the site).

Round 2 (post-fix): 9/9 — length select alone re-runs (458 → exactly the 6 eight-letter words), back to "any" restores all; two-word mode works (below); pair chip copies the phrase; URL carries the state; mobile clean.

## 4. Competitor analysis → gaps closed / judged
Reference set: Linguaholic's unscrambler, WordFind-style finders, PuzzlePage, MyAnagramSolver. Already at or past parity before this pass: blanks with 0-score, combined starts/ends/contains/pattern filters, length grouping, Scrabble + WWF scoring, board-mode true scoring (no competitor in the set has it), shareable result links, save-to-lists, daily challenge, honest measured speed line.
- **CLOSED — two-word anagrams** (Linguaholic's headline extra): new `twoWordAnagrams` engine (sorted-letter signature index, pairs use every letter exactly once, each pair once, best combined score first, cap 300) + a "Two words" toggle on the anagram panels (homepage + /anagram-solver/), 4–13 letters, no blanks (stated plainly in the UI). Verified: dormitory→dirty room, theeyes→they see, funeral→real fun; property-audited (exact letter use, both words real, scores exact, no dup pairs).
- **JUDGED + SKIPPED — tap-a-word definitions:** no compact lawful local definition source exists at a shippable size (GCIDE full text is ~100 MB; the site is a static offline tool), and tap already does the core job (copy). Not worth an external-API dependency.
- **JUDGED + SKIPPED — sort-order toggle / per-length quick chips:** length groups + best-score-first already answer the job; the (now-fixed) Length dropdown covers narrowing. Extra controls = clutter by the Shopkeeper Test.

## 5. Six-axis build
- **Interface:** existing winner-pass design kept (deep-green Pattern A hero, letter tiles); result groups now rise-in with a short stagger (prefers-reduced-motion respected).
- **Animation:** ws-rise on result groups/count/empty states + existing chip/tab transitions.
- **Working:** engine proven exact (above); the Length-select bug and the hidden-panel URL bug fixed; `loadDictionary` total now counts loaded words exactly (181,319, was lines-in-file); service worker bumped ws-v5 → ws-v6 so returning visitors get the new engine/CSS.
- **Mobile:** all controls ≥44px, no overflow at 390px (stranger test round 2).
- **SEO:** titles/descriptions audited across all 75 pages — no duplicates; the 3 over-long titles (79/77/73 chars) and 4 over-long descriptions (166–180) trimmed in build.py; "Facts checked" dates updated to 10 December 2026; sitemap unchanged (74 URLs); **IndexNow: all 74 URLs submitted from the sandbox, HTTP 202** (key 053a125ad3d3fe4853c3c191e4d9b3ab).
- **Ads:** best places already wired (page-top 728×90, results-after 300×250 under the tool, page-bottom 300×250 + Native, page-mid on content pages) and dark with empty keys — the site is not yet registered in Adsterra; no keys invented.

## Tests
222/222 green: engine 27, features 98, beyond 46, ads 27, **correctness 24 (new)**.

## Still owed (owner's Chrome — cannot be done from the sandbox)
From CHAIN_OWED.md (steps 1–3 are DONE: repo exists, Pages live at the recorded URL, IndexNow done 10 Dec):
- **GSC:** create property for https://word-solver-94j.pages.dev, verify (account token meta already in every head), submit sitemap.
- **Bing:** add + verify (msvalidate meta already in every head), submit sitemap.
- **GA4:** create a property in account "Imad's Websites" (417567704), add the gtag block at the marked spot in build.py `head()`, rebuild, push.
- **Adsterra:** register word-solver-94j.pages.dev (adult OFF, no popunder/social bar), collect the 728×90, 300×250 and Native invoke keys + the Smartlink URL, paste into `ADS_CONFIG` in assets/js/ads.js (+ footer "Sponsored" link), rebuild, push.
- **WebMint hub card** (colour #33691E) + sibling-directory listings on their next rebuilds.
