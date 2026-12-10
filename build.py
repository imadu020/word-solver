#!/usr/bin/env python3
"""Word Solver — unscrambler, anagram solver, Wordle helper, Scrabble finder.
Static build, fleet pattern. Colour #33691E (deep board green). Launched 7 December 2026.
The dictionary (assets/data/words.txt) is built by tools/build_dict.py from
public-domain sources — see DICTIONARY.md. All solving runs in the visitor's
browser; nothing is uploaded."""
import json, os, re
from collections import defaultdict

BASE = "https://word-solver-94j.pages.dev"
ROOT = os.path.dirname(os.path.abspath(__file__))
CHECKED = "10 December 2026"

with open(os.path.join(ROOT, "assets", "data", "words.txt"), encoding="utf-8") as _f:
    WORDS = [w.strip() for w in _f if w.strip()]
COUNT = len(WORDS)
COUNT_FMT = f"{COUNT:,}"
BY_LEN = defaultdict(list)
for _w in WORDS:
    BY_LEN[len(_w)].append(_w)

SCRABBLE = {"a": 1, "b": 3, "c": 3, "d": 2, "e": 1, "f": 4, "g": 2, "h": 4, "i": 1, "j": 8,
            "k": 5, "l": 1, "m": 3, "n": 1, "o": 1, "p": 3, "q": 10, "r": 1, "s": 1, "t": 1,
            "u": 1, "v": 4, "w": 4, "x": 8, "y": 4, "z": 10}
WWF = {"a": 1, "b": 4, "c": 4, "d": 2, "e": 1, "f": 4, "g": 3, "h": 3, "i": 1, "j": 10,
       "k": 5, "l": 2, "m": 4, "n": 2, "o": 1, "p": 4, "q": 10, "r": 1, "s": 1, "t": 1,
       "u": 2, "v": 5, "w": 4, "x": 8, "y": 3, "z": 10}

def score(w, table=SCRABBLE):
    return sum(table[c] for c in w)

NAV = [("Unscrambler", "/unscrambler/"), ("Anagram Solver", "/anagram-solver/"),
       ("Wordle Helper", "/wordle-helper/"), ("Scrabble Finder", "/scrabble-word-finder/"),
       ("Daily Challenge", "/daily-challenge/"), ("My Lists", "/my-lists/"),
       ("2-Letter Words", "/2-letter-words/"), ("Letter Scores", "/scrabble-letter-scores/")]

DISCLAIMER = ("Word Solver is a free word-game helper. Its dictionary is built from public-domain "
              "word lists (see the About page) and covers the standard word-game vocabulary, but it is "
              "not the official dictionary of any game — tournament rulings always follow the official "
              "list of the game you are playing.")


def head(title, desc, path, ld_extra="", noindex=False):
    url = BASE + path
    ld = ('{"@context":"https://schema.org","@type":"WebSite","name":"Word Solver","url":"' + BASE + '/"}')
    robots = '<meta name="robots" content="noindex, follow">' if noindex else ''
    canon = '' if noindex else f'<link rel="canonical" href="{url}">'
    # GA property is created in the launch chain; the gtag block is added then (fleet pattern).
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}{canon}
<meta name="google-site-verification" content="4cG-Xgdo_r61ClE7yeh8MrbAPYSqcxFUXi9z2Y-alfo">
<meta name="msvalidate.01" content="1E87C6B7FD19545AFC1FB12AB9DDC39A">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Word Solver">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="16x16" href="/assets/img/favicon-16.png">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
<link rel="icon" type="image/png" sizes="48x48" href="/assets/img/favicon-48.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="/assets/css/style.css">
<script type="application/ld+json">{ld}</script>
{ld_extra}
</head>
<body>
<header class="site-head">
  <div class="head-in">
    <a class="brand" href="/"><img class="logo-mark" src="/assets/img/logo.svg" alt="" width="38" height="38">Word<span>Solver</span></a>
    <nav>{''.join(f'<a href="{h}">{t}</a>' for t, h in NAV)}</nav>
  </div>
</header>
<main>
<div class="ad-slot leader-slot" data-slot="page-top"></div>
"""


SISTERS = [
    ("DraftMint", "D", "#1e63e9", "https://draftmint.pages.dev", "Writing tools & word finder — for when the words go in a sentence"),
    ("Text Tools Hub", "T", "#FF6600", "https://texttoolshub.pages.dev", "Word counter & text tools"),
    ("Playpocket", "P", "#FF1744", "https://playpocket.pages.dev", "200 free browser games — including word games"),
]


def sisters():
    cards = "".join(
        f'<a class="sister-card" style="--sc:{c}" href="{u}">'
        f'<span class="sister-mark">{m}</span><span class="sister-body"><strong>{n}</strong>'
        f'<span>{d}</span></span><span class="sister-go">Open →</span></a>'
        for n, m, c, u, d in SISTERS)
    return f"""<section class="sisters">
  <h2>Related sites</h2>
  <div class="sister-grid">{cards}</div>
</section>
"""


# ------------------------------------------------------------ fleet directory
DIRECTORY = [('Study & Scholarships',
  [('ScholarPath', 'https://web.scholarpath.workers.dev', 'Scholarships for Pakistani students'),
   ('Scholarship Deadline Wire', 'https://scholarship-deadline-wire.pages.dev', 'Verified scholarship deadlines, dated'),
   ('Test Arena', 'https://test-arena-1nz.pages.dev', 'Every type of test, every level — timed mocks'),
   ('Result Hub', 'https://result-hub.pages.dev', 'Board notifications, past papers & study PDFs'),
   ('Meritwala', 'https://meritwala.pages.dev', 'MDCAT merit calculator'),
   ('GradeHisab', 'https://gradehisab.pages.dev', 'GPA & CGPA calculator'),
   ('Typing Test Hub', 'https://typingtesthub.pages.dev', 'Typing speed test & courses'),
   ('FundsProof', 'https://fundsproof.pages.dev', 'Proof-of-funds calculator for visas')]),
 ('Travel & Visas',
  [('ETA Atlas', 'https://eta-atlas.pages.dev', 'ETA, ESTA & ETIAS checker'),
   ('Arrival Atlas', 'https://arrival-atlas.pages.dev', 'Digital arrival forms guide'),
   ('Travel Rules Wire', 'https://travel-rules-wire.pages.dev', 'Travel rules, dated changes'),
   ('Descent Atlas', 'https://citizenship-atlas.pages.dev', 'Citizenship by descent checker'),
   ('Work-Abroad Finder', 'https://work-abroad-finder.pages.dev', 'Work abroad by passport & age'),
   ('UAE Fines Hub', 'https://uae-fines-hub.pages.dev', 'UAE fines & overstay costs'),
   ('Gulf Settlement Wire', 'https://gulf-settlement-wire.pages.dev', 'Gulf gratuity & settlement rights'),
   ('PaperChain', 'https://paperchain.pages.dev', 'Apostille & attestation chain builder'),
   ('CanIPackIt', 'https://canipackit.pages.dev', 'Food & customs packing checker'),
   ('Family Rights Atlas', 'https://family-rights-atlas.pages.dev', 'Spouse & dependant rights abroad')]),
 ('Creator Tools',
  [('CreatorFlow', 'https://creatorsflow-ai.pages.dev', 'Free tools for YouTubers'),
   ('SubtitleFlow', 'https://subtitleflow-ai.pages.dev', 'Subtitle tools & converters'),
   ('Creator Money Wire', 'https://creator-money-wire.pages.dev', 'YouTube pay & policy news'),
   ('YT Earnings', 'https://yt-earnings.pages.dev', 'YouTube money calculator'),
   ('PriceMyDeal', 'https://pricemydeal.pages.dev', 'Brand-deal price calculator'),
   ('CutMint', 'https://cutmint.pages.dev', 'Auto video editor in your browser'),
   ('SoundMint', 'https://soundmint-b7t.pages.dev', 'Beat maker & voice studio'),
   ('ToonMint', 'https://toonmint.pages.dev', 'Cartoon & animation maker'),
   ('PhotoMint', 'https://photomint.pages.dev', 'Photo editor & ID photos'),
   ('GuestMint', 'https://guestmint.pages.dev', 'Record podcast guests remotely'),
   ('ClipMint', 'https://clipmint-580.pages.dev', 'Shorts clipping & captions service')]),
 ('Money & Pakistan Tools',
  [('PakCalc', 'https://pakcalc.pages.dev', 'Pakistan income tax calculator'),
   ('BijliHisab', 'https://bijlihisab.pages.dev', 'Electricity bill calculator'),
   ('PhoneHisab', 'https://phonehisab.pages.dev', 'Mobile PTA tax calculator')]),
 ('Everyday Tools',
  [('Data File Workbench', 'https://datafileworkbench.pages.dev', 'Convert & clean data files'),
   ('PDF Tools Hub', 'https://pdftoolshub.pages.dev', 'PDF tools in your browser'),
   ('Image Tools Hub', 'https://imagetoolshub-38j.pages.dev', 'Image tools in your browser'),
   ('Text Tools Hub', 'https://texttoolshub.pages.dev', 'Word counter & text tools'),
   ('DraftMint', 'https://draftmint.pages.dev', 'Writing tools & word finder'),
   ('Datemint', 'https://datemint.pages.dev', 'Age & date calculators'),
   ('Qraftly', 'https://qraftly.pages.dev', 'QR code maker'),
   ('PehchanPhoto', 'https://pehchanphoto.pages.dev', 'ID photo maker')]),
 ('Fun & Entertainment',
  [('Playpocket', 'https://playpocket.pages.dev', '200 free browser games'),
   ('Dreamland', 'https://dreamlandhd.pages.dev', 'Free legal movies & anime'),
   ('Dreamland Audio', 'https://dreamland-audio.pages.dev', 'Free audiobooks read aloud'),
   ('AniMint', 'https://animint.pages.dev', 'Anime charts, seasons & manga'),
   ('Anime Watch-Order Wire', 'https://anime-watch-order-wire.pages.dev', 'Anime watch orders & filler skips'),
   ('Mehndi Studio', 'https://mehndi-studio-bh9.pages.dev', 'Mehndi designs for every occasion'),
   ('Whirlpop', 'https://whirlpop.pages.dev', 'Spin wheel & name picker'),
   ('PartyMint', 'https://partymint.pages.dev', 'Multiplayer party games on phones')]),
 ('Hub', [('WebMint', 'https://webmintpk.pages.dev', 'All our sites in one hub')])]


def directory():
    def esc(s):
        return s.replace("&", "&amp;")
    groups = ""
    for gname, entries in DIRECTORY:
        links = "".join(
            f'<li><a href="{u}"><strong>{esc(n)}</strong> — {esc(l)}</a></li>'
            for n, u, l in entries)
        groups += f'<div class="fleet-group"><h3>{esc(gname)}</h3><ul>{links}</ul></div>'
    return ('<section class="fleet-dir" id="all-our-websites">\n'
            '  <h2>All our websites</h2>\n'
            '  <p class="small">Every free tool and guide in the WebMint fleet — one family, no sign-ups.</p>\n'
            f'  <div class="fleet-grid">{groups}</div>\n'
            '</section>\n')


def foot():
    # Smartlink (Adsterra website 6268044, placement 32774507): the labelled
    # "Sponsored" footer link (fleet pattern — see assets/js/ads.js config).
    return f"""<div class="ad-slot" data-slot="page-bottom"></div>
</main>
{sisters()}
<footer class="site-foot">
  <div class="site-foot-in">
  <p><strong>Word Solver</strong> — every word your letters can make, found instantly in your browser. Dictionary checked {CHECKED}.</p>
  <p class="foot-note">{DISCLAIMER}</p>
  <p class="small"><a href="/about/">About</a> · <a href="/privacy/">Privacy</a> · <a href="/#all-our-websites">All our websites</a> · <a href="https://araplhn.org/4/98104d3697a93da58edca17336293a6f" target="_blank" rel="sponsored noopener">Sponsored</a></p>
  </div>
</footer>
<script src="/assets/js/ads.js" defer></script>
<script src="/assets/js/solver.js" defer></script>
<script src="/assets/js/extras.js" defer></script>
</body>
</html>
"""


def breadcrumb_ld(title, path):
    label = title.split(" — ")[0].split(" | ")[0]
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Word Solver", "item": BASE + "/"},
                {"@type": "ListItem", "position": 2, "name": label, "item": BASE + path}]}
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'


def page(title, desc, path, body, ld_extra=""):
    if path != "/":
        ld_extra = ld_extra + breadcrumb_ld(title, path)
    return head(title, desc, path, ld_extra) + body + (directory() if path == "/" else "") + foot()


def faq_ld(faqs):
    data = {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'


def faq_html(faqs):
    return "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faqs)


def app_ld(name, path):
    data = {"@context": "https://schema.org", "@type": "WebApplication",
            "name": name, "url": BASE + path, "applicationCategory": "GameApplication",
            "operatingSystem": "Any (browser)", "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'


# ------------------------------------------------------------ tool panels
def _game_select():
    return """<label class="fld fld-inline">Scoring
  <select data-game>
    <option value="scrabble" selected>Scrabble</option>
    <option value="wwf">Words With Friends</option>
  </select>
</label>"""


def _filters(with_len):
    len_sel = ""
    if with_len:
        opts = "".join(f'<option value="{n}">{n} letters</option>' for n in range(2, 16))
        len_sel = f"""<label class="fld">Length
  <select data-lenfilter><option value="any" selected>Any length</option>{opts}</select>
</label>"""
    return f"""<div class="filters">
<label class="fld">Starts with <input type="text" data-starts maxlength="10" autocomplete="off" placeholder="e.g. ca"></label>
<label class="fld">Ends with <input type="text" data-ends maxlength="10" autocomplete="off" placeholder="e.g. ing"></label>
<label class="fld">Contains <input type="text" data-contains maxlength="10" autocomplete="off" placeholder="e.g. qu"></label>
<label class="fld">Pattern <input type="text" data-pattern maxlength="15" autocomplete="off" placeholder="e.g. c.t — dot is any letter"></label>
{len_sel}
</div>"""


SHARE_ROW = """<div class="share-row"><button type="button" class="btn ghost share-btn" data-share>Copy link to this search</button><span class="share-note" data-share-note></span></div>"""

BOARD_BLOCK = """<div class="board-block">
<label class="board-toggle"><input type="checkbox" data-board-toggle> Board mode — premium squares (DL / TL / DW / TW)</label>
<div class="board-wrap" data-board-wrap hidden>
<p class="tool-hint">One row of the board, squares 1–15 — your word is laid from square 1. Type a letter in a square when that tile is already on the board: it scores face value and earns no premium, exactly as in the real game. Mark the premium under each square your new tiles will land on, and results are ranked by the true board score — letter premiums, word multipliers stacked, blanks worth 0, and the 50-point bingo when you play all 7 tiles of a 7-tile rack.</p>
<div class="board-row" data-board-row></div>
<button type="button" class="btn ghost board-clear" data-board-clear>Clear board</button>
</div>
</div>"""


TWO_WORD_ROW = """<label class="board-toggle"><input type="checkbox" data-twoword> Two words — split the letters into a pair, like dormitory → dirty room (4–13 letters, no blanks)</label>"""


def letters_panel(mode, label, placeholder, hint, with_len=False, with_filters=True, board=False):
    filters = _filters(with_len) if with_filters else ""
    board_block = BOARD_BLOCK if board else ""
    twoword_block = TWO_WORD_ROW if mode == "anagram" else ""
    return f"""<div class="tool" data-tool data-mode="{mode}">
  <form class="tool-form" autocomplete="off">
    <label class="fld fld-big">{label}
      <input type="text" data-letters maxlength="18" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="{placeholder}">
    </label>
    <div class="tool-row">{_game_select()}</div>
    {filters}
    {board_block}
    {twoword_block}
    <p class="tool-hint">{hint}</p>
    {SHARE_ROW}
    <p class="dict-status" role="status"></p>
    <p class="speed-line" data-speed role="status"></p>
    <div data-results class="results"></div>
  </form>
</div>"""


def wordle_panel():
    boxes = "".join(f'<input type="text" data-pos maxlength="1" autocomplete="off" autocapitalize="characters" aria-label="Letter {i+1}">' for i in range(5))
    return f"""<div class="tool" data-tool data-mode="wordle">
  <form class="tool-form" autocomplete="off">
    <p class="fld-label">Green letters — the pattern you know (leave unknown boxes empty)</p>
    <div class="wordle-boxes">{boxes}</div>
    <div class="filters">
      <label class="fld">Must contain (yellow letters) <input type="text" data-include maxlength="5" autocomplete="off" placeholder="e.g. ar"></label>
      <label class="fld">Not in the word (grey letters) <input type="text" data-exclude maxlength="20" autocomplete="off" placeholder="e.g. stoe"></label>
    </div>
    {_filters(True)}
    <p class="tool-hint">Candidates update as you type. A letter you mark green or yellow is never treated as grey — exactly how Wordle feedback works. The extra filters below narrow the same candidate list further.</p>
    {SHARE_ROW}
    <p class="dict-status" role="status"></p>
    <p class="speed-line" data-speed role="status"></p>
    <div data-results class="results"></div>
  </form>
</div>"""


# ------------------------------------------------------------ shared copy
FAQS = [
    ("How many words can Word Solver find?",
     f"The dictionary holds {COUNT_FMT} words (2 to 15 letters). It is the complete ENABLE word-game "
     "dictionary plus every extra word from two classic public-domain dictionaries that is actually "
     "attested in modern text — we trimmed the never-used tail instead of padding the count."),
    ("Is QI a valid word?",
     "Yes. QI (the circulating life energy in Chinese philosophy, pronounced 'chee') is valid in both "
     "major word-game lists, and its plural QIS is too. Words like QI, QAT, ZA, JO and ZO are exactly "
     "why the 2-letter list on this site is curated by hand — older dictionaries miss them."),
    ("What does the ? mean when I type my letters?",
     "A blank tile. Type ? for each blank you hold (most games give you two). Words that need the blank "
     "are still found, and the letter the blank stands for scores 0 — the score shown already accounts "
     "for that."),
    ("Is this the official Scrabble dictionary?",
     "No — and be suspicious of any site that claims otherwise: the official lists (NASPA's NWL and "
     "Collins' CSW) belong to their publishers and cannot legally be redistributed. Word Solver's "
     "dictionary is built from public-domain sources (ENABLE, Webster's 2nd-edition list and GCIDE) "
     "and covers the standard game vocabulary, including the famous short words. For a tournament "
     "ruling, the official list of your game is the final word."),
    ("Does Word Solver work offline?",
     "Yes. The first time you search, the dictionary loads into your browser (about 1.7 MB of text, "
     "compressed on the way). After that, every search runs on your device — no connection needed, "
     "and your letters are never sent anywhere."),
    ("Is it free? Do I need an account?",
     "Completely free, no account, no sign-up. Type your letters and the words appear as you type."),
]

PANELS = {
    "unscramble": letters_panel("unscramble", "Your letters", "e.g. tcaer? (use ? for a blank tile)",
                                "Every word your letters can make, longest first. Results appear as you type.", with_len=True),
    "anagram": letters_panel("anagram", "Letters to rearrange", "e.g. listen",
                             "Exact anagrams only — every letter used, nothing left over. The filters still apply on top.", with_len=True),
    "wordle": wordle_panel(),
    "scrabble": letters_panel("scrabble", "Your rack", "e.g. aeimrst?",
                              "Built for the board: add the letters already on the board in Starts with / Ends with / Contains to hook your rack onto them — or switch on Board mode above and rank by the true score with premium squares.", with_len=True, board=True),
}

TABS = [("unscramble", "Unscrambler"), ("anagram", "Anagram Solver"),
        ("wordle", "Wordle Helper"), ("scrabble", "Scrabble Finder")]


def tools_block(default="unscramble"):
    tabs = "".join(
        f'<button type="button" class="tab{" active" if k == default else ""}" data-tab="{k}">{label}</button>'
        for k, label in TABS)
    panels = "".join(
        f'<div data-panel="{k}"{" hidden" if k != default else ""}>{PANELS[k]}</div>' for k, _ in TABS)
    return f'<div data-tools><div class="tabs" role="tablist">{tabs}</div>{panels}</div>'


def score_table_html(table, name):
    by_val = defaultdict(list)
    for ch, v in table.items():
        by_val[v].append(ch.upper())
    rows = ""
    for v in sorted(by_val, reverse=True):
        rows += f'<tr><th>{v} point{"s" if v != 1 else ""}</th><td>{" ".join(by_val[v])}</td></tr>'
    return f'<h3>{name}</h3><table class="data score-table"><tbody>{rows}</tbody></table>'


def tiles(word, table=SCRABBLE):
    """Real letter tiles (letter + Scrabble score subscript) spelling a real
    dictionary word — the site's visual system, pure HTML/CSS."""
    return '<div class="tiles" aria-hidden="true">' + "".join(
        f'<span class="tile-lg">{c.upper()}<sub>{table[c]}</sub></span>' for c in word) + "</div>"


def tiles_sm(word, table=SCRABBLE):
    return '<div class="tiles sm" aria-hidden="true">' + "".join(
        f'<span class="tile-lg">{c.upper()}<sub>{table[c]}</sub></span>' for c in word) + "</div>"


def chips(words, table=SCRABBLE):
    return '<div class="chips static">' + "".join(
        f'<span class="chip"><span class="chip-word">{w}</span><span class="chip-score">{score(w, table)}</span></span>'
        for w in words) + "</div>"


def wordflow(words):
    by_first = defaultdict(list)
    for w in words:
        by_first[w[0]].append(w)
    out = ""
    for ch in sorted(by_first):
        out += f'<h3 class="flow-head">{ch.upper()}</h3><p class="wordflow">{" · ".join(by_first[ch])}</p>'
    return out


PAGES = {}

# ------------------------------------------------------------ homepage
PAGES["index.html"] = page(
    "Word Solver — Word Unscrambler, Anagram Solver, Wordle Helper",
    f"Free word solver with a {COUNT_FMT}-word dictionary: unscramble letters, solve anagrams, get Wordle help and find Scrabble words — instantly, in your browser.",
    "/", f"""
<section class="hero hero-band">
  <p class="eyebrow on-deep">Free · No sign-up · Works offline</p>
  <h1>Every <span>word</span> your letters can make.</h1>
  <p class="lede">One fast page, four tools, {COUNT_FMT} words. Type your rack and the answers appear
  instantly — longest first, with Scrabble and Words With Friends scores on every word. No page
  reloads, no waiting, no account.</p>
  {tiles("solver")}
</section>
<div class="tool-shell" id="solve">
{tools_block()}
</div>
<div class="ad-slot" data-slot="results-after"></div>
<section class="proof-sec">
  <div class="proof">
    <div class="stat"><span class="num">{COUNT_FMT}</span><span class="lbl">words in the dictionary</span></div>
    <div class="stat"><span class="num">4</span><span class="lbl">tools on one page — unscrambler, anagrams, Wordle, Scrabble</span></div>
    <div class="stat"><span class="num">{len(BY_LEN[2])}</span><span class="lbl">two-letter words, listed in full with scores</span></div>
    <div class="stat"><span class="num">0</span><span class="lbl">letters sent to a server — every search runs on your device, offline after the first load</span></div>
  </div>
</section>
<section class="sec">
  <p class="eyebrow">New</p>
  <h2>A daily puzzle, and lists that remember your words.</h2>
  <div class="cards">
    <a class="card" href="/daily-challenge/"><span class="card-title">Daily Challenge</span><span class="card-ex">One seeded puzzle a day from the real {COUNT_FMT}-word dictionary — the same 7 letters for everyone. Find every word hiding in them and keep your streak alive.</span><span class="card-go">Play today's puzzle →</span></a>
    <a class="card" href="/my-lists/"><span class="card-title">My Lists</span><span class="card-ex">Tap the + on any word in the results above to save it to a named list — your Q-words, your bingos, your study set. Lists live in your browser, free, no account, and export as plain text.</span><span class="card-go">Open My Lists →</span></a>
  </div>
</section>
<section class="sec band-tint">
  <p class="eyebrow">Why Word Solver</p>
  <h2>Why players switch to this one.</h2>
  <div class="steps">
    <div class="step"><strong>Instant, not submitted</strong>Other unscramblers reload the page on every search. Here the dictionary lives in your browser, so results update with every letter you type.</div>
    <div class="step"><strong>Blanks done honestly</strong>Type ? for a blank tile. Words that spend your blank are found — and the letter it covers scores 0, so the score you see is the score you get.</div>
    <div class="step"><strong>A dictionary with no padding</strong>{COUNT_FMT} words: the complete ENABLE game dictionary plus attested extras. The famous short words — QI, QAT, ZA, JO, ZO — are all here.</div>
    <div class="step"><strong>Private by design</strong>Your letters never leave your device. There is no server search to log them — after the first load it even works offline.</div>
    <div class="step"><strong>Board-aware Scrabble scores</strong>The finder's Board mode marks premium squares (DL/TL/DW/TW) on a board row and ranks plays by the true score — multipliers, blanks and the 50-point bingo included.</div>
    <div class="step"><strong>Every search is a link</strong>Letters, filters and board are written into the URL as you type — copy the link and the exact search opens for whoever you send it to. Under every result you will also see how long the search actually took on your device.</div>
  </div>
</section>
<section class="sec">
  <p class="eyebrow">Word lists</p>
  <h2>Word lists players actually use.</h2>
  <div class="cards">
    <a class="card" href="/2-letter-words/"><span class="card-title">2-Letter Words</span><span class="card-ex">All {len(BY_LEN[2])} two-letter words with scores — the most valuable list in word games.</span><span class="card-go">Open the list →</span></a>
    <a class="card" href="/words-by-length/"><span class="card-title">Words by Length</span><span class="card-ex">Complete lists from 2 to 9 letters, and the finder preset for 10–15.</span><span class="card-go">Browse by length →</span></a>
    <a class="card" href="/words-starting-with/"><span class="card-title">Words Starting With…</span><span class="card-ex">Every starting letter A–Z, with counts and the highest scorers.</span><span class="card-go">Pick a letter →</span></a>
    <a class="card" href="/words-ending-with/"><span class="card-title">Words Ending With…</span><span class="card-ex">Hooks and endings for every letter A–Z — the back-door plays.</span><span class="card-go">Pick a letter →</span></a>
    <a class="card" href="/scrabble-letter-scores/"><span class="card-title">Letter Scores</span><span class="card-ex">Full Scrabble and Words With Friends tile values, plus the highest-scoring short words.</span><span class="card-go">See the scores →</span></a>
    <a class="card" href="/wordle-helper/"><span class="card-title">Wordle Helper</span><span class="card-ex">Stuck on today's Wordle? Enter the greens, yellows and greys and see every candidate left.</span><span class="card-go">Solve it →</span></a>
  </div>
</section>
<section class="sec band-tint">
  <p class="eyebrow">Honest answers</p>
  <h2>Questions, answered honestly.</h2>
  {faq_html(FAQS)}
</section>
<section class="sec band-deep">
  <p class="eyebrow on-deep">Word Solver</p>
  <h2>Every word your letters can make.</h2>
  <p>Type your rack and see every play it holds — longest first, honestly scored, found as you type.</p>
  {tiles_sm("bingo")}
  <p style="margin-top:var(--s4)"><a class="btn on-deep" href="/unscrambler/">Open the unscrambler</a></p>
  <p class="fine">Word Solver's dictionary is built from public-domain word lists. It is not the official Scrabble dictionary — tournament rulings always follow the official list of the game you are playing.</p>
</section>""", faq_ld(FAQS) + app_ld("Word Solver", "/"))

# ------------------------------------------------------------ tool pages
PAGES["unscrambler/index.html"] = page(
    "Word Unscrambler — Unscramble Letters Instantly | Word Solver",
    "Unscramble any letters instantly: type them (use ? for blank tiles) and get every word, grouped by length with Scrabble & Words With Friends scores.",
    "/unscrambler/", f"""
<section class="hero">
  <p class="kicker">Word Unscrambler</p>
  <h1>Unscramble your letters</h1>
  <p class="lede">Type the letters in any order — results appear as you type, grouped longest first.
  Use <strong>?</strong> for blank tiles; letters a blank covers score 0, exactly as they should.</p>
</section>
{PANELS["unscramble"]}
<div class="ad-slot" data-slot="results-after"></div>
<section>
  <h2>How to get the most from the unscrambler</h2>
  <div class="steps">
    <div class="step"><strong>Longest is not always best</strong>A shorter word on a bonus square often beats a long word on plain tiles — every word carries its base score so you can judge.</div>
    <div class="step"><strong>Filter by the board</strong>Starts with, Ends with and Contains let you aim at a hook already on the board instead of scrolling everything.</div>
    <div class="step"><strong>Two games, two scorings</strong>Switch between Scrabble and Words With Friends values — they differ (a U is 1 point in Scrabble, 2 in WWF).</div>
    <div class="step"><strong>Keep the short words</strong>The 2- and 3-letter words at the bottom of your results are the ones that win tight games. The full <a href="/2-letter-words/">2-letter list</a> is worth memorising.</div>
  </div>
</section>
<section><h2>Common questions</h2>{faq_html(FAQS[:4])}</section>""",
    faq_ld(FAQS[:4]) + app_ld("Word Unscrambler", "/unscrambler/"))

PAGES["anagram-solver/index.html"] = page(
    "Anagram Solver — Find Every Anagram Instantly | Word Solver",
    "Free anagram solver: enter any word or letters and get every exact anagram from a " + COUNT_FMT + "-word dictionary, instantly in your browser.",
    "/anagram-solver/", f"""
<section class="hero">
  <p class="kicker">Anagram Solver</p>
  <h1>Find every anagram</h1>
  <p class="lede">Exact anagrams only — every letter used, nothing left over, nothing added.
  Perfect for word puzzles, name games and the anagram round of any quiz. Tick <strong>Two words</strong>
  and it splits your letters into a pair instead — the classic dormitory → dirty room trick.</p>
</section>
{PANELS["anagram"]}
<div class="ad-slot" data-slot="results-after"></div>
<section>
  <h2>Unscrambler vs anagram solver — what's the difference?</h2>
  <p>An <a href="/unscrambler/">unscrambler</a> finds every word hiding in your letters, including
  shorter ones (from LISTEN it also finds TIN, LIE, SENT and dozens more). An anagram solver is
  stricter: only words that use <em>all</em> the letters — LISTEN becomes SILENT, ENLIST and INLETS,
  nothing else. Use the anagram solver for puzzles; use the unscrambler for games.</p>
</section>
<section><h2>Common questions</h2>{faq_html([FAQS[0], FAQS[4], FAQS[5]])}</section>""",
    faq_ld([FAQS[0], FAQS[4], FAQS[5]]) + app_ld("Anagram Solver", "/anagram-solver/"))

PAGES["wordle-helper/index.html"] = page(
    "Wordle Helper — Every Candidate From Your Clues | Word Solver",
    "Stuck on Wordle? Enter your green letters, yellow letters and grey letters and see every 5-letter candidate that still fits. Instant and free.",
    "/wordle-helper/", f"""
<section class="hero">
  <p class="kicker">Wordle Helper</p>
  <h1>Narrow Wordle down to the answer</h1>
  <p class="lede">Type the greens where they belong, add the yellows and greys, and watch the
  candidate list shrink — from {len(BY_LEN[5]):,} five-letter words to the handful that still fit.</p>
</section>
{PANELS["wordle"]}
<div class="ad-slot" data-slot="results-after"></div>
<section>
  <h2>How to use it</h2>
  <div class="steps">
    <div class="step"><strong>1 · Greens in place</strong>Put each green letter in its exact box at the top.</div>
    <div class="step"><strong>2 · Yellows in "must contain"</strong>Letters you know are in the word but haven't placed yet.</div>
    <div class="step"><strong>3 · Greys in "not in the word"</strong>Every letter Wordle greyed out. If a letter is both green/yellow and grey (it happens with double letters), the green/yellow wins here — just like the game.</div>
    <div class="step"><strong>4 · Pick your next guess</strong>From the remaining candidates, prefer one that tests the most new letters.</div>
  </div>
  <p class="small">Wordle is a trademark of The New York Times. This helper is an independent tool and is not affiliated with the NYT.</p>
</section>""", app_ld("Wordle Helper", "/wordle-helper/"))

PAGES["scrabble-word-finder/index.html"] = page(
    "Scrabble Word Finder — Best Words From Your Rack | Word Solver",
    "Scrabble word finder: enter your rack (use ? for blanks) and get every playable word with true Scrabble scores — blank-covered letters score 0.",
    "/scrabble-word-finder/", f"""
<section class="hero">
  <p class="kicker">Scrabble Word Finder</p>
  <h1>Your rack, fully played</h1>
  <p class="lede">Every word your rack can make, with honest scores. Add board letters in the
  filters to find the hooks that turn a good rack into a bingo.</p>
</section>
{PANELS["scrabble"]}
<div class="ad-slot" data-slot="results-after"></div>
<section>
  <h2>Three habits this finder rewards</h2>
  <div class="steps">
    <div class="step"><strong>Hunt the hook</strong>Put a board letter in Starts with or Ends with — extending an existing word scores its letters again.</div>
    <div class="step"><strong>Respect the blanks</strong>A blank is worth about 25 points of flexibility. The finder shows what it buys you; spend it on bingos, not 12-point words.</div>
    <div class="step"><strong>Learn the 2-letter words</strong>All {len(BY_LEN[2])} of them are <a href="/2-letter-words/">on one page</a> — they are how tight boards get opened.</div>
    <div class="step"><strong>Check the Q without U</strong>QI, QAT, QAID, QOPH and more are real plays — the <a href="/scrabble-letter-scores/">letter scores page</a> lists the best of them.</div>
    <div class="step"><strong>Play the board, not just the rack</strong>Switch on Board mode in the finder, mark the DL/TL/DW/TW squares your word will cross, and every play is re-ranked by its true board score — a 20-point word on a triple-word square beats a 30-point word on plain tiles.</div>
    <div class="step"><strong>Share the exact search</strong>Every search writes itself into the page link — copy it and whoever opens it sees the same rack, filters and board, restored exactly.</div>
  </div>
  <p class="small">Scrabble is a trademark of Hasbro (US/Canada) and Mattel (elsewhere); Words With Friends is a trademark of Zynga. This is an independent helper, not affiliated with any of them.</p>
</section>
<section><h2>Common questions</h2>{faq_html([FAQS[1], FAQS[2], FAQS[3]])}</section>""",
    faq_ld([FAQS[1], FAQS[2], FAQS[3]]) + app_ld("Scrabble Word Finder", "/scrabble-word-finder/"))


# ------------------------------------------------------------ letter scores
_two_sorted = sorted(BY_LEN[2], key=lambda w: (-score(w), w))
_three_sorted = sorted(BY_LEN[3], key=lambda w: (-score(w), w))[:40]
_q_no_u = [w for w in WORDS if "q" in w and "qu" not in w]
_q_no_u.sort(key=lambda w: (len(w), -score(w), w))

PAGES["scrabble-letter-scores/index.html"] = page(
    "Scrabble & Words With Friends Letter Scores — Every Tile Value",
    "Complete letter values for Scrabble and Words With Friends, the highest-scoring 2- and 3-letter words, and every Q-without-U word worth knowing.",
    "/scrabble-letter-scores/", f"""
<section class="hero">
  <p class="kicker">Letter Scores</p>
  <h1>What every tile is worth</h1>
  <p class="lede">The two games score differently — a U is 1 point in Scrabble but 2 in Words With
  Friends, and a Y is 4 against 3. Both full tables are here, with the short words that cash them in.</p>
</section>
<section>
  {score_table_html(SCRABBLE, "Scrabble letter values")}
  {score_table_html(WWF, "Words With Friends letter values")}
  <p class="small">Blank tiles score 0 in both games. Tile values checked {CHECKED}.</p>
</section>
<section>
  <h2>Highest-scoring 2-letter words (Scrabble)</h2>
  <p>QI and ZA top the list at 11 — a Q or Z played with one vowel. The full list of all
  {len(BY_LEN[2])} two-letter words is on the <a href="/2-letter-words/">2-letter words page</a>.</p>
  {chips(_two_sorted[:24])}
  <h2>Highest-scoring 3-letter words (Scrabble)</h2>
  {chips(_three_sorted)}
</section>
<section>
  <h2>Q without U — the words that save your worst racks</h2>
  <p>There are {len(_q_no_u)} words in the dictionary with a Q that is not followed by a U. The short ones
  are the plays that matter:</p>
  {chips([w for w in _q_no_u if len(w) <= 5][:36])}
  <p class="small">Find the rest in the <a href="/unscrambler/?contains=q">unscrambler, filtered to Q words</a>.</p>
</section>""")

# ------------------------------------------------------------ 2-letter words
_two_faqs = [
    ("How many 2-letter words are there?",
     f"This list has {len(BY_LEN[2])} — the standard two-letter set used in international word-game "
     "play, including QI, ZA, JO and ZO. American (NASPA) lists drop a few of the international "
     "entries; if your game rejects one, it is following the shorter list."),
    ("What is the highest-scoring 2-letter word?",
     "QI and ZA, at 11 points each in Scrabble (Q and Z are worth 10, plus 1 for the vowel). "
     "In Words With Friends they also top the list — QI scores 11 there too, ZA scores 11."),
    ("Why do 2-letter words matter so much?",
     "They let you play alongside an existing word, scoring every letter twice and opening tight "
     "boards. Most close games turn on two or three of them."),
]
PAGES["2-letter-words/index.html"] = page(
    "2-Letter Words — The Complete List With Scores | Word Solver",
    f"All {len(BY_LEN[2])} two-letter words with Scrabble scores: AA, QI, ZA, JO, XU and every other short word that wins games. The list serious players memorise.",
    "/2-letter-words/", f"""
<section class="hero">
  <p class="kicker">The list that wins games</p>
  <h1>All {len(BY_LEN[2])} two-letter words</h1>
  <p class="lede">Every two-letter word in the dictionary, with its Scrabble score. Learn these and
  tight boards stop being dead ends — almost any rack can play somewhere.</p>
</section>
<section>{chips(sorted(BY_LEN[2]))}</section>
<section>
  <h2>The ten to learn first</h2>
  <p><strong>QI</strong> (11) and <strong>ZA</strong> (11) cash in the heaviest tiles with a single
  vowel. <strong>JO</strong> (9) does the same for J. <strong>AX, EX, OX</strong> (9 each) make X
  playable anywhere. <strong>XI</strong> and <strong>XU</strong> (8 each) finish the X set.
  <strong>AA</strong> (2) — rough lava — and <strong>OE</strong> (2) rescue vowel-flooded racks,
  and <strong>SH</strong> (5) turns an S into a parallel play.</p>
</section>
<section><h2>Common questions</h2>{faq_html(_two_faqs)}</section>""",
    faq_ld(_two_faqs))

# ------------------------------------------------------------ words by length
_len_rows = "".join(
    f'<tr><th>{n} letters</th><td>{len(BY_LEN[n]):,}</td>'
    + (f'<td><a href="/words-with-{n}-letters/">Full list</a></td>' if n <= 9
       else f'<td><a href="/unscrambler/?len={n}">Open in the finder</a></td>') + "</tr>"
    for n in range(2, 16))
PAGES["words-by-length/index.html"] = page(
    "Words by Length — Complete Word Lists From 2 to 15 Letters",
    f"How many words have each length — and the full list for each: the dictionary holds {COUNT_FMT} words, from {len(BY_LEN[2])} two-letter words to {len(BY_LEN[15]):,} fifteen-letter words.",
    "/words-by-length/", f"""
<section class="hero">
  <p class="kicker">Word Lists</p>
  <h1>Words by length</h1>
  <p class="lede">{COUNT_FMT} words, counted honestly. Full lists are published for 2–9 letters;
  for 10–15 the finder opens preset to that length — the same words, without a page the size of a phone book.</p>
</section>
<section><table class="data"><thead><tr><th>Length</th><th>Words</th><th></th></tr></thead><tbody>{_len_rows}</tbody></table></section>""")

for _n in range(2, 10):
    _ws = BY_LEN[_n]
    if _n <= 3:
        _body_list = chips(sorted(_ws))
    else:
        _body_list = wordflow(sorted(_ws))
    PAGES[f"words-with-{_n}-letters/index.html"] = page(
        f"{_n}-Letter Words — All {len(_ws):,} Words With {_n} Letters | Word Solver",
        f"The complete list of {_n}-letter words ({len(_ws):,} words) from the Word Solver dictionary, with the finder one tap away.",
        f"/words-with-{_n}-letters/", f"""
<section class="hero">
  <p class="kicker">Word Lists</p>
  <h1>All {len(_ws):,} {_n}-letter words</h1>
  <p class="lede">The complete {_n}-letter list. Looking for one your letters can make?
  <a href="/unscrambler/?len={_n}">Open the unscrambler preset to {_n} letters</a>.</p>
</section>
<section>{_body_list}</section>""")

# ------------------------------------------------------------ starting / ending with
def _letter_pages(kind):
    # kind: "starting" (prefix) or "ending" (suffix)
    hub_cards = ""
    pages = {}
    for ch in "abcdefghijklmnopqrstuvwxyz":
        if kind == "starting":
            ws = [w for w in WORDS if w[0] == ch]
            slug, title_word = f"words-starting-with-{ch}", f"Words Starting With {ch.upper()}"
        else:
            ws = [w for w in WORDS if w[-1] == ch]
            slug, title_word = f"words-ending-with-{ch}", f"Words Ending With {ch.upper()}"
        hub_cards += (f'<a class="card letter-card" href="/{slug}/"><span class="card-title">{ch.upper()}</span>'
                      f'<span class="card-ex">{len(ws):,} words</span></a>')
        short = [w for w in ws if len(w) <= 3]
        top = sorted(ws, key=lambda w: (-score(w), len(w), w))[:36]
        if kind == "starting":
            finder = f'/unscrambler/?starts={ch}'
            blurb = f"hook a word onto any word already on the board that starts with {ch.upper()}"
        else:
            finder = f'/unscrambler/?ends={ch}'
            blurb = f"land a word on any board word ending in {ch.upper()}"
        pages[f"{slug}/index.html"] = page(
            f"{title_word} — {len(ws):,} Words | Word Solver",
            f"All words {kind} with the letter {ch.upper()}: {len(ws):,} in the dictionary, the complete short list, and the highest scorers.",
            f"/{slug}/", f"""
<section class="hero">
  <p class="kicker">Word Lists</p>
  <h1>{title_word} — {len(ws):,}</h1>
  <p class="lede">Use these to {blurb}. Short words in full below; for the rest,
  <a href="{finder}">open the finder preset to {kind} with {ch.upper()}</a> and type your rack.</p>
</section>
<section>
  <h2>All {kind} with {ch.upper()} — 2 and 3 letters</h2>
  {chips(sorted(short))}
  <h2>Highest scorers {kind} with {ch.upper()}</h2>
  {chips(top)}
</section>""")
    hub = "words-starting-with" if kind == "starting" else "words-ending-with"
    pages[f"{hub}/index.html"] = page(
        f"Words {kind.capitalize()} With… — Every Letter A–Z | Word Solver",
        f"Word lists by {kind} letter: pick any letter A–Z for its word count, complete short list and highest scorers.",
        f"/{hub}/", f"""
<section class="hero">
  <p class="kicker">Word Lists</p>
  <h1>Words {kind} with…</h1>
  <p class="lede">Pick a letter. Every page carries the full count, the complete 2- and 3-letter
  lists, and the highest-scoring words for that {kind} letter.</p>
</section>
<section><div class="cards letter-grid">{hub_cards}</div></section>""")
    return pages

PAGES.update(_letter_pages("starting"))
PAGES.update(_letter_pages("ending"))

# ------------------------------------------------------------ daily challenge + my lists
_daily_faqs = [
    ("Is the Daily Challenge the same puzzle for everyone?",
     "Yes. The puzzle is generated in your browser from the date and the site's real dictionary "
     f"({COUNT_FMT} words), with a seeded generator — everyone who opens it on the same day gets "
     "the same 7 letters and the same answer set. There is no server picking it."),
    ("How is my streak counted?",
     "Honestly and locally: the streak is the number of consecutive days you have played, stored "
     "only in this browser (localStorage). Play on a different device or clear your site data and "
     "it starts again — nothing is uploaded and there is no account to sync it with."),
    ("What counts as a word in the challenge?",
     "Any dictionary word of 3 or more letters that today's 7 letters can make, scored with the "
     "standard Scrabble letter values. Finding the full 7-letter word is the big one, but every "
     "shorter word adds points too."),
]
PAGES["daily-challenge/index.html"] = page(
    "Daily Word Challenge — One Puzzle a Day | Word Solver",
    "A free daily word puzzle: the same 7 letters for everyone, every dictionary word hiding in them to find, a score and a streak kept in your browser. No sign-up.",
    "/daily-challenge/", f"""
<section class="hero">
  <p class="kicker">Daily Challenge · Free · No sign-up</p>
  <h1>Today's 7 letters — <span>every word hiding in them</span></h1>
  <p class="lede">One puzzle a day, the same for everyone, generated from the real {COUNT_FMT}-word
  dictionary. Find as many words of 3+ letters as you can, chase the full 7-letter word, and keep
  your streak going. Your progress, score and streak are saved only in this browser.</p>
</section>
<div data-daily>
  <p class="small">Puzzle for <strong data-daily-date>today</strong></p>
  <p class="dict-status" data-daily-status role="status"></p>
  <div class="daily-tiles" data-daily-tiles aria-label="Today's letters"></div>
  <form class="daily-form" data-daily-form autocomplete="off">
    <input type="text" data-daily-guess maxlength="7" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="Type a word from these letters" aria-label="Your guess">
    <button class="btn" type="submit">Add word</button>
  </form>
  <p class="daily-msg" data-daily-msg role="status"></p>
  <p class="daily-progress" data-daily-progress></p>
  <div class="chips" data-daily-found></div>
  <p class="daily-streak" data-daily-streak></p>
  <p><button class="btn ghost" type="button" data-daily-reveal>Give up — show the answers</button></p>
  <div data-daily-answers></div>
</div>
<div class="ad-slot" data-slot="page-mid"></div>
<section>
  <h2>How it works</h2>
  <div class="steps">
    <div class="step"><strong>Same letters, everyone</strong>The date seeds the puzzle, so you and a friend across the world face the identical challenge — compare scores fairly.</div>
    <div class="step"><strong>Real dictionary, real answers</strong>Every answer is a word in the same {COUNT_FMT}-word dictionary the solvers use — no invented words, no missing ones.</div>
    <div class="step"><strong>Score as you find</strong>Each word scores its Scrabble letter values. The 7-letter word is worth the most, but the short words add up.</div>
    <div class="step"><strong>Streak, honestly labelled</strong>Your streak counts consecutive days played and lives only in this browser — clear your site data and it resets. We say so up front.</div>
  </div>
</section>
<section><h2>Common questions</h2>{faq_html(_daily_faqs)}</section>""",
    faq_ld(_daily_faqs) + app_ld("Daily Word Challenge", "/daily-challenge/"))

PAGES["my-lists/index.html"] = page(
    "My Lists — Your Saved Words | Word Solver",
    "Save words from any Word Solver result into named lists in your browser: create, rename, delete and export lists as plain text. Free, no account.",
    "/my-lists/", f"""
<section class="hero">
  <p class="kicker">Saved Words · Free · No sign-up</p>
  <h1>My Lists — <span>the words you found, kept</span></h1>
  <p class="lede">Found a word worth remembering? Tap the <strong>+</strong> button beside any word
  in the solver results and save it here — your Q-without-U set, your bingo stems, your study list.
  Lists are stored only in this browser (localStorage): no account, nothing uploaded, and you can
  export any list as a plain-text file whenever you like.</p>
</section>
<div data-my-lists>
  <form class="list-create-form" data-list-create autocomplete="off">
    <input type="text" data-list-name maxlength="60" placeholder="New list name — e.g. Q words" aria-label="New list name">
    <button class="btn" type="submit">Create list</button>
  </form>
  <p class="small" data-lists-note></p>
  <div data-lists-container></div>
</div>
<div class="ad-slot" data-slot="page-mid"></div>
<section>
  <h2>How saving works</h2>
  <div class="steps">
    <div class="step"><strong>1 · Solve as usual</strong>Run the <a href="/unscrambler/">unscrambler</a>, <a href="/anagram-solver/">anagram solver</a>, <a href="/wordle-helper/">Wordle helper</a> or <a href="/scrabble-word-finder/">Scrabble finder</a> — every result word now carries a + button.</div>
    <div class="step"><strong>2 · Tap + and pick a list</strong>Choose an existing list or create a new one on the spot. The word is saved instantly, in this browser only.</div>
    <div class="step"><strong>3 · Manage them here</strong>Rename or delete lists, remove words one by one, add words by hand, and see each word's Scrabble score.</div>
    <div class="step"><strong>4 · Export as text</strong>One tap downloads the list as a plain .txt file — the list name, then one word per line — for printing, studying or sharing.</div>
  </div>
  <p class="small">Honest limitation: because lists live in your browser's local storage, they do
  not follow you to another device or browser, and clearing this site's data deletes them. Export
  anything you want to keep permanently.</p>
</section>""", app_ld("My Lists — Word Solver", "/my-lists/"))

# ------------------------------------------------------------ about / privacy / 404
PAGES["about/index.html"] = page(
    "About Word Solver — A Dictionary Built From Public-Domain Sources",
    "How Word Solver's 181,319-word dictionary was built from ENABLE and public-domain dictionaries, why the 2-letter list is curated, and what the site is not.",
    "/about/", f"""
<section class="hero"><p class="kicker">About</p><h1>About <span>Word Solver</span></h1></section>
<section>
<p>Word Solver exists because the big unscrambler sites got slow: page reloads on every search,
walls of ads before the answer, and dictionaries padded with words nobody has ever played. This
one keeps the whole dictionary in your browser and answers as you type.</p>
<h2>Where the dictionary comes from</h2>
<ul class="notes">
<li><strong>ENABLE, in full.</strong> The Enhanced North American Benchmark LExicon — a complete word-game dictionary placed in the public domain by its authors — is the spine (168,551 words of length 2–15).</li>
<li><strong>Attested extras.</strong> Two classic public-domain dictionary lists (Webster's New International 2nd-edition list and GCIDE) added 12,969 more words — but only ones attested in modern text (wordfreq Zipf frequency ≥ 1.3). The never-used tail was trimmed, not counted.</li>
<li><strong>A curated 2-letter list.</strong> ENABLE predates QI and ZA becoming official, and the classic lists pollute length 2 with abbreviations, so the {len(BY_LEN[2])} two-letter words are the standard published set, cross-checked by hand.</li>
<li><strong>Family-clean.</strong> A short, published blocklist of profanity (109 entries, listed in the build tools) is removed.</li>
</ul>
<p>Final count: <strong>{COUNT_FMT} words</strong>. The full recipe, with sources and licences, is in
the project's DICTIONARY.md, and the dictionary file itself is a plain text file anyone can inspect.</p>
<h2>What Word Solver is not</h2>
<p>{DISCLAIMER}</p>
<p class="small">Facts checked {CHECKED}.</p>
</section>""")

PAGES["privacy/index.html"] = page(
    "Privacy — Word Solver",
    "Every search runs in your browser. Your letters are never sent to a server, and there is no account.",
    "/privacy/", """
<section class="hero"><p class="kicker">Privacy</p><h1>Privacy</h1></section>
<section>
<p>Every tool on Word Solver runs entirely in your browser: the dictionary is downloaded once as a
plain text file, and your letters are matched on your own device — they are never typed into a
server, logged, or shared. Two features keep data on your device only: saved word lists (My Lists)
and the Daily Challenge streak are stored in your browser's local storage, never sent anywhere,
and are deleted if you clear this site's data. A small service worker caches the dictionary and pages on your device so
the site works offline; you can clear it any time with your browser's site-data controls. There is
no account and we ask for no personal details. This site shows ads served by Adsterra; ad partners
may use cookies to show and measure ads.</p>
</section>""")

PAGES["404.html"] = head("Page not found — Word Solver", "That page is not here.", "/404.html", noindex=True) + """
<section class="hero"><p class="kicker">Page not found</p><h1>404 — <span>no such word</span></h1>
<p class="lede">That page does not exist. The solver does:</p>
<p><a class="btn" href="/">Open Word Solver</a></p></section>""" + foot()


def build():
    _titles = {}
    for _rel, _h in PAGES.items():
        _m = re.search(r"<title>(.*?)</title>", _h)
        _titles[_rel] = _m.group(1) if _m else _rel
    _order = [_r for _r in PAGES if _r not in ("index.html", "404.html")]
    for rel, html in PAGES.items():
        if rel not in ("index.html", "404.html"):
            _idx = _order.index(rel)
            _picks = [_order[(_idx + _k) % len(_order)] for _k in range(1, len(_order))][:5]
            _links = "".join(
                f'<li><a href="/{_pp.replace("index.html", "")}">{_titles[_pp].split(" — ")[0].split(" | ")[0]}</a></li>'
                for _pp in _picks)
            _block = f'<section><h2>Related pages</h2><ul class="notes">{_links}</ul></section>\n'
            html = html.replace('<div class="ad-slot" data-slot="page-bottom"></div>',
                                _block + '<div class="ad-slot" data-slot="page-bottom"></div>', 1)
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
    urls = [BASE + ("/" if rel == "index.html" else "/" + rel.replace("index.html", "")) for rel in PAGES if rel != "404.html"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{u}</loc></url>" for u in sorted(urls)]
    sm.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm) + "\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print(f"Word Solver built: {len(PAGES)} pages (incl. 404), dictionary {COUNT_FMT} words")


if __name__ == "__main__":
    build()
