#!/usr/bin/env python3
"""Build assets/data/words.txt — the Word Solver dictionary.

Recipe (see DICTIONARY.md for the full audit trail):
  1. ENABLE1 in full — the Enhanced North American Benchmark LExicon,
     a complete word-game dictionary placed in the PUBLIC DOMAIN by its
     authors. Mirror used: raw.githubusercontent.com/dolph/dictionary
  2. EXTRAS — extra real words from two public-domain dictionary word lists
     (Webster's New International, 2nd ed. "web2" list, and GCIDE, the GNU
     dictionary built on Webster's 1913), as packaged in the MIT-licensed
     `english-words` project. Only words ATTESTED in modern text are kept:
     tools/find_extras.py keeps a non-ENABLE word only if its wordfreq
     (wordfreq, MIT; data compiled from Wikipedia/OpenSubtitles/etc.)
     Zipf frequency is >= 1.3. The resulting list is committed as
     tools/extras.json so this build needs no network and no wordfreq.
  3. A short published blocklist of profanity is removed (below) so the
     site stays family-clean.

Usage: python3 tools/build_dict.py /path/to/enable1.txt
"""
import json, re, sys, os

BLOCKLIST = set("""anal anus arse arses asshole assholes bastard bastards bitch bitches
bollocks boob boobs bullshit bum bums clit cock cocks crap craps cum cunt cunts
damn damned dick dicks dildo dildos dyke dykes fag fags faggot faggots fart farts
fuck fucked fucker fuckers fucking fucks goddamn hell hells hoe hoes homo homos
jizz kike kikes lesbo lesbos masturbate masturbated masturbates masturbating
masturbation negro negroes nigger niggers nipple nipples orgasm orgasms penis
penises porn porno pornographic pornography prostitute prostitutes pussy pussies
rape raped rapes raping rapist rapists semen sex sexes sexual sexy shit shits
shitty slut sluts slutty sperm sperms spic spics tit tits turd turds twat twats
vagina vaginas whore whores whoring wank wanked wanker wankers wetback wetbacks""".split())

# The two-letter list is curated, not merged: the web2/GCIDE extras pollute
# length 2 with abbreviations (cm, dr, qc...), while ENABLE predates QI and ZA
# becoming official. TWO below is the standard two-letter set as published for
# international word-game play (the CSW two-letter list — a short factual list),
# cross-checked against ENABLE. PATCH adds high-profile modern game words
# ENABLE misses at other lengths (QIS is the plural of QI).
TWO = set("""aa ab ad ae ag ah ai al am an ar as at aw ax ay ba be bi bo by da de di do
ed ef eh el em en er es et ex fa fe fy gi go gu ha he hi hm ho id if in io is it
ja jo ka ki ko ky la li lo ma me mi mm mo mu my na ne no nu ny ob od oe of oh oi
om on oo op or os ou ow ox oy pa pe pi po qi re sh si so st ta te ti to ug uh um
un up ur us ut we wo xi xu ya ye yi yo yu za zo""".split())
PATCH = set("""qi qis za ja zo""".split())

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    enable_path = sys.argv[1]
    words = set()
    with open(enable_path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            w = line.strip().lower()
            if re.fullmatch(r"[a-z]{2,15}", w):
                words.add(w)
    n_enable = len(words)
    with open(os.path.join(HERE, "extras.json"), encoding="utf-8") as f:
        extras = [w for w in json.load(f) if re.fullmatch(r"[a-z]{2,15}", w)]
    words.update(extras)
    n_union = len(words)
    words -= BLOCKLIST
    # Curate length 2 (see TWO note above) and patch known ENABLE gaps.
    words = {w for w in words if len(w) != 2} | TWO | PATCH
    words = sorted(words)
    out = os.path.join(HERE, "..", "assets", "data", "words.txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(words) + "\n")
    from collections import Counter
    c = Counter(len(w) for w in words)
    print(f"ENABLE after filter: {n_enable}")
    print(f"Extras added:        {len(extras)}")
    print(f"Final dictionary:    {len(words)} words (blocked {n_union - len(words)} profanity entries)")
    print("By length:", dict(sorted(c.items())))
    print(f"File size: {os.path.getsize(out)/1024:.0f} KiB -> {out}")

if __name__ == "__main__":
    main()
