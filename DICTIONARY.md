# The Word Solver dictionary — sources, licences, recipe

`assets/data/words.txt` — **181,319 words**, lengths 2–15, one per line,
lowercase a–z. It is a plain text file; anyone can inspect exactly what the
site can and cannot find. Built by `tools/build_dict.py`.

## Sources

1. **ENABLE1 (the spine, 168,551 words after filtering).**
   ENABLE — the Enhanced North American Benchmark LExicon — is a complete
   word-game dictionary that its authors (Mendel Cooper and others) placed in
   the **public domain**; it is freely redistributable and is the standard
   open word list for word games. Build-time mirror:
   `raw.githubusercontent.com/dolph/dictionary/master/enable1.txt`

2. **Attested extras (12,969 words).** Two classic dictionary word lists
   whose underlying works are public domain:
   - **web2** — the word list of *Webster's New International Dictionary,
     2nd edition* (1934), and
   - **GCIDE** — the GNU Collaborative International Dictionary of English,
     built on *Webster's Revised Unabridged Dictionary* (1913).
   Both were taken as packaged (data files only) in the **MIT-licensed**
   `english-words` Python package. A non-ENABLE word from these lists was
   kept only if it is attested in modern text — **wordfreq** Zipf frequency
   ≥ 1.3 (wordfreq is MIT-licensed; its data is compiled from Wikipedia,
   OpenSubtitles and other public corpora). The ~148,000 remaining
   never-used entries were deliberately trimmed. Selection script:
   `tools/find_extras.py`; result committed as `tools/extras.json`.

3. **Curated two-letter list (122 words).** ENABLE predates QI and ZA
   becoming official game words, and the classic lists pollute length 2
   with abbreviations (cm, dr, qc…). The two-letter set is therefore the
   standard published two-letter list for international word-game play
   (the CSW two-letter words — a short factual list), cross-checked
   against ENABLE. PATCH adds QIS (plural of QI) at length 3.

4. **Profanity blocklist (109 merged entries removed).** A short list of
   profanity, published in full inside `tools/build_dict.py`, is removed
   so the site stays family-clean.

## What this dictionary is not

It is **not** the official dictionary of any game. The official lists —
NASPA Word List (NWL) and Collins Scrabble Words (CSW) — are copyrighted
by their publishers and cannot legally be redistributed, so no honest site
can offer them for download or claim to be them. This dictionary covers
the standard game vocabulary (including the famous short words QI, QAT,
ZA, JO, ZO) from sources that are free to share. Tournament rulings
always follow the official list of the game being played.
