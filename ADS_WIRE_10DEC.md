# Adsterra wiring — 10 Dec 2026 (CHAIN_OWED step 7, DONE)

Adsterra website **6268044** (word-solver-94j.pages.dev, Approved). Keys wired
into `assets/js/ads.js` `ADS_CONFIG` (full keys in
`~/workspace/adsterra-inventory/ADSTERRA_KEYS_9DEC.md`, site 49):

- `page-top` → Banner 728×90, placement 32774545, bauval.org
- `page-bottom` → Banner 300×250, placement 32774529, bauval.org
- `page-bottom` → Native Banner, placement 32774504, bauval.org
- `results-after` + `page-mid` → the same 300×250 placement (per CHAIN_OWED
  step 7: in-content slots may share the 300×250 key)
- Smartlink, placement 32774507 → `ADS_CONFIG.smartlink` (activates the
  genuine-download hook for the My Lists .txt export) + labelled footer
  "Sponsored" link (build.py `foot()`)

NO Popunder, NO Social Bar (fleet rule). Site rebuilt with `python3 build.py`;
the only page change is the footer Sponsored link.

Tests: ads 28/28 (updated from the pre-wiring placeholder assertions to assert
the wired state — same pattern as sibling sites) · beyond 46/46 ·
correctness 24/24 · engine 27/27 · features 98/98.
