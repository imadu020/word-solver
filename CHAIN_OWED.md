# Launch chain owed — Word Solver (built 7 Dec 2026)

STATUS 10 Dec 2026 (queue #34 review, REVIEW_10DEC.md): steps 1–3 are DONE —
repo pushed, site LIVE at https://word-solver-94j.pages.dev (the recorded
URL, no suffix), IndexNow submitted for all 74 sitemap URLs (HTTP 202).
Steps 4–6, 8–9 below still need the owner's signed-in Chrome / fleet accounts.
Step 7 (Adsterra) is DONE 10 Dec 2026 — see ADS_WIRE_10DEC.md.
4. **GSC** — create property, verify (account token meta already in every
   head: `4cG-Xgdo_...`), submit sitemap.
5. **Bing** — add + verify (msvalidate meta already in every head), submit sitemap.
6. **GA4** — create a property in account "Imad's Websites" (417567704),
   then add the gtag block to `head()` in build.py (marked in code), rebuild, push.
7. **Adsterra** — ✅ DONE 10 Dec 2026 (website 6268044; keys wired per
   ADS_WIRE_10DEC.md). Original step text kept below for the record:
   register the site under its real live domain (step 2's
   confirmed URL; adult OFF; NO popunder/social bar) and collect:
   - 728×90 banner invoke key → `page-top` slot
   - 300×250 banner invoke key → `page-bottom` slot
   - Native banner invoke key + container id → `page-bottom` slot
   - 300×250 banner invoke key(s) → the in-content slots added 7 Dec:
     `results-after` (homepage + unscrambler + anagram solver + Wordle
     helper + Scrabble finder, directly below the tool/results area) and
     `page-mid` (daily challenge + my lists). They may share the 300×250
     key above or use their own — either is fine.
   - Smartlink (direct link) URL → paste into the ONE constant
     `ADS_CONFIG.smartlink` in `assets/js/ads.js`, and add the labelled
     footer "Sponsored" link in build.py `foot()` with the same URL.
   Paste the invoke snippets into the matching commented placeholders in
   `assets/js/ads.js` `ADS_CONFIG.slots`, rebuild, push. NEVER invent keys.
   The download pattern needs NO further code: the My Lists .txt export
   already calls `window.noteGenuineDownload()` (assets/js/ads.js), which
   is inert while `ADS_CONFIG.smartlink` is empty and — once the real URL
   is pasted into that one constant — opens the Smartlink once per session
   in a new tab on a genuine export click, never blocking the download.
8. **WebMint hub card** — add Word Solver to webmintpk.pages.dev (colour
   #33691E) and bump the hub service worker version.
9. **Sibling directories** — sibling sites add Word Solver to their fleet
   directories on their next rebuild (its own directory already lists the
   whole fleet, including Test Arena, Result Hub and Mehndi Studio).
