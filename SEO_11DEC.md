# Word Solver — enhancement + SEO/query pass, 11 Dec 2026

Live: https://word-solver-94j.pages.dev · Repo: imadu020/word-solver (main) ·
Halal verdict: clean — a word-game helper, no gambling/betting content; the
Words With Friends page names the "cheat" search honestly and leaves fairness
to the players. Ads: Adsterra website 6268044 settled — `assets/js/ads.js`
byte-untouched in this pass; new tool pages carry the same results-after slot.

## 1. Keyword / query research (evidence)

Searches run 11 Dec 2026 (public web; no GSC query data yet — property still
owed, see Deferrals). The head queries and who answers them:

| Query intent | Evidence (top results seen) | Word Solver before |
|---|---|---|
| word unscrambler / unscramble letters | https://www.linguaholic.com/tools/word-unscrambler/ · https://www.puzzlepage.app/word-unscrambler · https://miniwebtool.com/word-unscrambler/ | `/unscrambler/` ✓ |
| anagram solver | https://xerobit.dev/tools/anagram-solver/ · https://galaxyoftools.com/anagram-solver/ | `/anagram-solver/` ✓ (+ two-word mode) |
| scrabble word finder | https://unscrambleit.net/scrabble-word-finder/ | `/scrabble-word-finder/` ✓ (+ board mode) |
| words with letters / word finder | https://wordlesolver.online/word-finder/ | homepage + unscrambler ✓ |
| words with friends cheat / helper | https://www.vowelkit.com/words-with-friends-cheat · https://crosswordprint.com/words-with-friends-cheat/ · https://www.wordsolveronline.com/words-with-friends-helper.html | **GAP** — WWF was only a scoring toggle |
| word checker / is QI a word | https://wordfinder.yourdictionary.com/blog/the-power-of-qi-a-scrabble-word-thatll-center-your-game/ · https://www.wordunscrambler.net/scrabble-two-letter-words/ | **GAP** — no checker at all |
| crossword solver pattern (c?t, .a..e) | https://www.davemi.com/tools/word-unscrambler (pattern examples) | **GAP** — pattern was only a rack filter |
| q words without u | https://www.merriam-webster.com/wordplay/q-without-u-words · https://notscrambled.com/blog/words-with-q-without-u · https://www.instantwordfinder.com/blog/words-with-q-no-u | Partial — 36 chips on letter-scores page |
| how to unscramble words | https://anywordsolver.com/word-scramble-solver.html · https://ilmhunt.com/word-unscrambler/ | **GAP** — no guide page |

Competitor feature bar (from the pages above): blank tiles scoring 0,
starts/ends/contains/pattern filters, length grouping, both games' scores,
copy results, in-browser dictionary, honest "not the official list" notes.
Word Solver already met or beat that bar (board-mode true scoring, two-word
anagrams, shareable search links, daily challenge, saved lists). The gaps
were query-shaped, not engine-shaped — hence five new pages, each a real
tool or a complete computed list, none thin:

1. **`/words-with-friends-helper/`** — finder preset to WWF tile values,
   worked FRIENDS tray (187 words, computed at build), WWF value table,
   35-point bonus explained honestly (not added to base scores), "cheat"
   query answered straight.
2. **`/word-checker/`** — new engine `checkWord/checkWords`: verdict against
   the 181,319-word dictionary, both scores, exact anagrams, front/back
   hooks; up to 20 words at once; shareable link.
3. **`/crossword-solver/`** — new engine `patternSearch`: pattern with
   `.`/`?` unknowns plus must-contain / must-not-contain; worked `.a..e`
   example (186 fits, computed at build).
4. **`/q-words-without-u/`** — the complete list: all 38 dictionary words
   with Q not followed by U, grouped by length with scores, with the honest
   caveat that FAQ/QCD/QED/IRAQ-type entries are rejected by most game lists
   and the dependable set (QI, QAT, QIS, SUQ, QAID, QOPH, QANAT, TRANQ)
   is the one to memorise.
5. **`/how-to-unscramble-words/`** — method guide (endings first, vowel
   clusters, pairs, short words first) with build-computed worked examples:
   LISTEN = 125 words / 6 exact anagrams; JUMBL? = 211 words. HowTo + FAQ
   schema matching the visible steps.

Internal linking: homepage cards for all five; contextual links from the
unscrambler (crossword/checker/guide), Scrabble finder (WWF/Q list),
letter-scores (full Q list); auto Related-pages block on every page.

### Top how-to queries for the video lane
Plain search-query titles, screen-record the real tool, prove with the result:
1. "how to unscramble words" — type a rack, longest-first results, copy.
2. "how to find words with these letters" — filters to a board hook.
3. "is qi a word" — word checker verdict + QIS hook, then Q-without-U list.
4. "words with friends cheat — how to find the best word" — WWF helper tray.
5. "crossword solver — how to find a word with missing letters" — .a..e pattern.
6. "how to solve anagrams" — LISTEN → SILENT, then two-word DORMITORY → DIRTY ROOM.
7. "scrabble word finder with blank tile" — ? blank scoring 0, board mode premiums.

## 2. On-page SEO audit + fixes

Audited all 75 existing pages programmatically (now 80 incl. 404, 79 in
sitemap): no duplicate titles/descriptions, one H1 each, canonicals exact,
OG/Twitter present, JSON-LD parses, every `<img>` has alt (logo alt is empty
by design — decorative beside the brand text), zero broken internal links,
robots.txt correct, sitemap exact. Fixes applied fleet-wide via `head()`:

- `robots: index, follow, max-image-preview:large` (404 stays noindex).
- `theme-color #33691E`; OG image type/width/height/alt (1200×630 verified);
  Twitter image + alt.
- WebSite schema gains a real `SearchAction` (`/unscrambler/?letters={…}`).
- "Dictionary checked" date → 11 December 2026.
- New pages: unique titles/descriptions within length, canonical, Breadcrumb
  + WebApplication/FAQ/HowTo schema matching visible content.
- Speed/mobile: unchanged pattern — deferred scripts, dictionary lazy-loaded
  on focus/idle then service-worker cached (bumped ws-v6 → ws-v7 for the new
  engine/CSS), 44px touch targets from the 10 Dec pass, viewport + responsive
  grids. Game-select now syncs across panels; WWF page presets its scoring.

## 3. Engine exactness (brute force)

New `tests/seo11dec.test.mjs` (29 checks): `checkWord` (membership, both
scores, anagrams, hooks) and `patternSearch` (7 patterns incl. all-wildcard
rejection) compared against an independent brute-force reference over the raw
wordlist; sample racks listen / trinagle / jumbl? / aeimrst / qoph? /
sstteell compared word-for-word with scores (125–513 words each); site audit
+ sitemap exactness asserted. Full suite: **252/252 green**
(engine 27, features 98, beyond 46, correctness 24, ads 28, seo11dec 29).
No rendered-browser stranger test this pass (no Playwright in the sandbox);
UI wiring follows the existing tested tool pattern — owner-eye check owed.

## 4. IndexNow

All 79 sitemap URLs submitted after deploy — **HTTP 200** from
api.indexnow.org (key `053a125ad3d3fe4853c3c191e4d9b3ab`, key file verified
live at repo root). First attempt dropped the connection; curl retry succeeded.

## Deferrals (parked, not blockers)
- GSC + Bing properties and GA4 still need the owner's signed-in Chrome
  (CHAIN_OWED steps 4–6); until then query data is search-evidence only.
- Tap-a-word definitions: still skipped — no lawful compact local source
  (10 Dec judgement stands).
- Official NWL/CSW/WWF dictionaries cannot be redistributed; every page
  says so plainly instead of implying official status.
