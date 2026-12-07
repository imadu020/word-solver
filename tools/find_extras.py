#!/usr/bin/env python3
"""Regenerate tools/extras.json (already committed; rerun only to re-audit).

Reads web2.json + gcide.json (JSON dumps of the `english-words` package data
files web2_alpha_lower / gcide_alpha_lower) and keeps every word that is
(a) alphabetic, length 2-15, (b) not already in ENABLE, and (c) attested in
modern text: wordfreq Zipf frequency >= 1.3 for English.

Requires: the wordfreq package (pip install wordfreq) and enable1.txt.
Usage: python3 tools/find_extras.py enable1.txt web2.json gcide.json
"""
import json, re, sys
from wordfreq import zipf_frequency

ok = lambda w: bool(re.fullmatch(r"[a-z]{2,15}", w))
enable = {w.strip().lower() for w in open(sys.argv[1], encoding="utf-8", errors="ignore")}
enable = {w for w in enable if ok(w)}
pool = set()
for path in sys.argv[2:]:
    pool |= {str(w).strip().lower() for w in json.load(open(path))}
extras = sorted(w for w in pool if ok(w) and w not in enable and zipf_frequency(w, "en") >= 1.3)
json.dump(extras, open("extras.json", "w"))
print("extras:", len(extras))
