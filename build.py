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
CHECKED = "11 December 2026"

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
    ld = ('{"@context":"https://schema.org","@type":"WebSite","name":"Word Solver","url":"' + BASE + '/",'
          '"potentialAction":{"@type":"SearchAction","target":{"@type":"EntryPoint",'
          '"urlTemplate":"' + BASE + '/unscrambler/?letters={search_term_string}"},'
          '"query-input":"required name=search_term_string"}}')
    robots = ('<meta name="robots" content="noindex, follow">' if noindex else
              '<meta name="robots" content="index, follow, max-image-preview:large">')
    canon = '' if noindex else f'<link rel="canonical" href="{url}">'
    # GA property is created in the launch chain; the gtag block is added then (fleet pattern).
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#33691E">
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
<meta property="og:image" content="{BASE}/og-image.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Word Solver — every word your letters can make">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{BASE}/og-image.png">
<meta name="twitter:image:alt" content="Word Solver — every word your letters can make">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito:wght@700;800;900&family=Source+Sans+3:wght@400;600;700&display=swap">
<link rel="stylesheet" href="/assets/css/style.css?v=rounded18">
<script type="application/ld+json">{ld}</script>
{ld_extra}
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>
<header class="site-head">
  <div class="head-in">
    <a class="brand" href="/"><img class="logo-mark" src="/assets/img/logo.svg" alt="" width="38" height="38">Word<span>Solver</span></a>
    <nav>{''.join(f'<a href="{h}">{t}</a>' for t, h in NAV)}</nav>
  </div>
</header>
<main id="main" tabindex="-1">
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
<script src="/assets/js/ads.js?v=ads16d" defer></script>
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
def _game_select(game="scrabble"):
    return f"""<label class="fld fld-inline">Scoring
  <select data-game>
    <option value="scrabble"{" selected" if game == "scrabble" else ""}>Scrabble</option>
    <option value="wwf"{" selected" if game == "wwf" else ""}>Words With Friends</option>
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


def letters_panel(mode, label, placeholder, hint, with_len=False, with_filters=True, board=False, game="scrabble"):
    filters = _filters(with_len) if with_filters else ""
    board_block = BOARD_BLOCK if board else ""
    twoword_block = TWO_WORD_ROW if mode == "anagram" else ""
    return f"""<div class="tool" data-tool data-mode="{mode}" data-default-game="{game}">
  <form class="tool-form" autocomplete="off">
    <label class="fld fld-big">{label}
      <input type="text" data-letters maxlength="18" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="{placeholder}">
    </label>
    <div class="tool-row">{_game_select(game)}</div>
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


def howto_ld(name, steps):
    data = {"@context": "https://schema.org", "type": "HowTo", "@type": "HowTo", "name": name,
            "step": [{"@type": "HowToStep", "position": i + 1, "name": t, "text": d}
                     for i, (t, d) in enumerate(steps)]}
    del data["type"]
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'


def checker_panel():
    return f"""<div class="tool" data-tool data-mode="checker">
  <form class="tool-form" autocomplete="off">
    <label class="fld fld-big">Word to check
      <input type="text" data-check-input maxlength="220" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="e.g. qi — or several: qi qat za jo">
    </label>
    <div class="tool-row">{_game_select()}</div>
    <p class="tool-hint">One word, or up to 20 separated by spaces or commas. The verdict is against this site's
    {COUNT_FMT}-word dictionary — with both games' scores, anagrams and one-letter hooks for every word that is in.</p>
    {SHARE_ROW}
    <p class="dict-status" role="status"></p>
    <p class="speed-line" data-speed role="status"></p>
    <div data-results class="results"></div>
  </form>
</div>"""


def crossword_panel():
    return f"""<div class="tool" data-tool data-mode="crossword">
  <form class="tool-form" autocomplete="off">
    <label class="fld fld-big">Pattern — known letters in place
      <input type="text" data-pattern-input maxlength="15" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="e.g. .a..e  (dot or ? = unknown square)">
    </label>
    <div class="tool-row">{_game_select()}</div>
    <div class="filters">
      <label class="fld">Must also contain <input type="text" data-contains maxlength="10" autocomplete="off" placeholder="e.g. r"></label>
      <label class="fld">Must not contain <input type="text" data-exclude maxlength="20" autocomplete="off" placeholder="e.g. stoe"></label>
    </div>
    <p class="tool-hint">Type the answer's shape exactly as the grid gives it: a letter where you know it,
    a dot (or ?) where you don't. Every dictionary word that fits appears, best score first.</p>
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


def score_table_html(table, name, level=3):
    by_val = defaultdict(list)
    for ch, v in table.items():
        by_val[v].append(ch.upper())
    rows = ""
    for v in sorted(by_val, reverse=True):
        rows += f'<tr><th>{v} point{"s" if v != 1 else ""}</th><td>{" ".join(by_val[v])}</td></tr>'
    return (f'<h{level} class="h3-size">{name}</h{level}>' if level != 3 else f'<h3>{name}</h3>') + f'<table class="data score-table"><tbody>{rows}</tbody></table>'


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
        out += f'<h2 class="flow-head h3-size">{ch.upper()}</h3><p class="wordflow">{" · ".join(by_first[ch])}</p>'
    return out


PAGES = {}

# ------------------------------------------------------------ homepage
_home_faqs = FAQS + [
    ("What is a word solver?",
     "A word solver takes the letters you have and finds every dictionary word they can make. "
     "This one also scores each word for Scrabble and Words With Friends, filters by board "
     "letters, and runs entirely in your browser — no sign-up and no server search."),
    ("Word unscrambler or Scrabble word finder — which should I use?",
     "Use the word unscrambler to see every word hiding in any set of letters. Use the Scrabble "
     "word finder when you are playing Scrabble: it is preset to Scrabble tile values, handles "
     "blank tiles, and its Board mode ranks plays by the true score including premium squares "
     "and the 50-point bingo."),
]
PAGES["index.html"] = page(
    "Word Solver — Free Word Unscrambler & Scrabble Word Finder",
    f"Free word solver and word unscrambler with a {COUNT_FMT}-word dictionary: unscramble letters, find Scrabble words with true scores, solve anagrams and Wordle — instantly, no sign-up.",
    "/", f"""
<!-- fleet-search 17Dec -->
<div data-fleet-search style="max-width:760px;margin:14px auto;padding:0 14px;font-family:inherit">
<label style="display:block;font-weight:700;font-size:1.05rem;margin:0 0 6px">🔎 Find it fast</label>
<input type="search" data-fs-input placeholder="e.g. unscrambler, Scrabble word, Wordle helper…" autocomplete="off" aria-label="Search this website"
 style="width:100%;min-height:56px;font-size:1.1rem;padding:12px 16px;border:3px solid #111;border-radius:14px;background:#fff;color:#111;box-sizing:border-box">
<div data-fs-results role="listbox" style="margin-top:8px"></div>
</div>
<script>
(function(){{var ITEMS=[["Home \u2014 start here", "/"], ["2 Letter Words", "/2-letter-words/"], ["About", "/about/"], ["Anagram Solver", "/anagram-solver/"], ["Best Wordle Starting Words", "/best-wordle-starting-words/"], ["Crossword Solver", "/crossword-solver/"], ["Daily Challenge", "/daily-challenge/"], ["How To Unscramble Words", "/how-to-unscramble-words/"], ["Is Qi A Valid Scrabble Word", "/is-qi-a-valid-scrabble-word/"], ["My Lists", "/my-lists/"], ["Privacy", "/privacy/"], ["Q Words Without U", "/q-words-without-u/"], ["Scrabble Letter Scores", "/scrabble-letter-scores/"], ["Scrabble Word Finder", "/scrabble-word-finder/"], ["Unscrambler", "/unscrambler/"], ["Word Checker", "/word-checker/"], ["Wordle Helper", "/wordle-helper/"], ["Words By Length", "/words-by-length/"], ["Words Ending With A", "/words-ending-with-a/"], ["Words Ending With B", "/words-ending-with-b/"], ["Words Ending With C", "/words-ending-with-c/"], ["Words Ending With D", "/words-ending-with-d/"], ["Words Ending With E", "/words-ending-with-e/"], ["Words Ending With F", "/words-ending-with-f/"], ["Words Ending With G", "/words-ending-with-g/"], ["Words Ending With H", "/words-ending-with-h/"], ["Words Ending With I", "/words-ending-with-i/"], ["Words Ending With J", "/words-ending-with-j/"], ["Words Ending With K", "/words-ending-with-k/"], ["Words Ending With L", "/words-ending-with-l/"], ["Words Ending With M", "/words-ending-with-m/"], ["Words Ending With N", "/words-ending-with-n/"], ["Words Ending With O", "/words-ending-with-o/"], ["Words Ending With P", "/words-ending-with-p/"], ["Words Ending With Q", "/words-ending-with-q/"], ["Words Ending With R", "/words-ending-with-r/"], ["Words Ending With S", "/words-ending-with-s/"], ["Words Ending With T", "/words-ending-with-t/"], ["Words Ending With U", "/words-ending-with-u/"], ["Words Ending With V", "/words-ending-with-v/"], ["Words Ending With W", "/words-ending-with-w/"], ["Words Ending With X", "/words-ending-with-x/"], ["Words Ending With Y", "/words-ending-with-y/"], ["Words Ending With Z", "/words-ending-with-z/"], ["Words Ending With", "/words-ending-with/"], ["Words Starting With A", "/words-starting-with-a/"], ["Words Starting With B", "/words-starting-with-b/"], ["Words Starting With C", "/words-starting-with-c/"], ["Words Starting With D", "/words-starting-with-d/"], ["Words Starting With E", "/words-starting-with-e/"], ["Words Starting With F", "/words-starting-with-f/"], ["Words Starting With G", "/words-starting-with-g/"], ["Words Starting With H", "/words-starting-with-h/"], ["Words Starting With I", "/words-starting-with-i/"], ["Words Starting With J", "/words-starting-with-j/"], ["Words Starting With K", "/words-starting-with-k/"], ["Words Starting With L", "/words-starting-with-l/"], ["Words Starting With M", "/words-starting-with-m/"], ["Words Starting With N", "/words-starting-with-n/"], ["Words Starting With O", "/words-starting-with-o/"], ["Words Starting With P", "/words-starting-with-p/"], ["Words Starting With Q", "/words-starting-with-q/"], ["Words Starting With R", "/words-starting-with-r/"], ["Words Starting With S", "/words-starting-with-s/"], ["Words Starting With T", "/words-starting-with-t/"], ["Words Starting With U", "/words-starting-with-u/"], ["Words Starting With V", "/words-starting-with-v/"], ["Words Starting With W", "/words-starting-with-w/"], ["Words Starting With X", "/words-starting-with-x/"], ["Words Starting With Y", "/words-starting-with-y/"], ["Words Starting With Z", "/words-starting-with-z/"], ["Words Starting With", "/words-starting-with/"], ["Words With 2 Letters", "/words-with-2-letters/"], ["Words With 3 Letters", "/words-with-3-letters/"], ["Words With 4 Letters", "/words-with-4-letters/"], ["Words With 5 Letters", "/words-with-5-letters/"], ["Words With 6 Letters", "/words-with-6-letters/"], ["Words With 7 Letters", "/words-with-7-letters/"], ["Words With 8 Letters", "/words-with-8-letters/"], ["Words With 9 Letters", "/words-with-9-letters/"], ["Words With Friends Helper", "/words-with-friends-helper/"]],SYN={{"bijli": "electricity bill units wapda", "bill": "electricity units", "sona": "gold rate price", "chandi": "silver rate", "roza": "ramadan fasting iftar sehri", "ramzan": "ramadan", "tankhwa": "salary pay tax", "tankhah": "salary", "umar": "age calculator date birth", "tasveer": "photo image picture", "photo": "image picture", "video": "trim cut compress", "awaz": "audio sound voice", "gana": "song music audio", "kitab": "book pdf epub", "parhai": "study exam test quiz", "result": "board marks gazette", "naukri": "job work abroad visa", "visa": "eta esta travel passport", "safar": "travel visa eta", "paisa": "money calculator earnings", "qarz": "loan markup", "zakat": "zakat gold nisab", "mehndi": "henna design", "naam": "name meaning baby", "khana": "food cooking recipe time", "murgi": "chicken cooking", "anda": "egg cooking", "lafz": "word dictionary meaning", "jumla": "sentence text", "likhai": "text writing essay", "rang": "color colour contrast", "barcode": "qr code label", "type": "typing speed wpm keyboard", "gpa": "cgpa grade marks percentage", "marks": "grade percentage aggregate merit", "phone": "mobile pta tax imei", "mobile": "phone pta tax", "ghar": "home rent cost", "bacha": "baby name kids", "shadi": "wedding marriage party", "party": "game questions fun", "sawal": "question quiz test", "jawab": "answer solution", "mushkil": "problem help fix", "chota": "compress smaller resize reduce", "bara": "enlarge resize", "jorna": "merge combine join", "torna": "split separate", "badalna": "convert change", "tarjuma": "translate translation urdu english", "urdu": "translate translation", "english": "translate dictionary grammar", "subtitles": "srt vtt captions", "captions": "subtitles srt", "shorts": "youtube video clip reels", "youtube": "video earnings rpm subscribers", "dog": "dogs eat safe toxic food", "kutta": "dog eat", "planet": "exoplanet space star", "earthquake": "quake seismic", "sticker": "whatsapp figurinha", "figurinha": "sticker whatsapp", "crochet": "stitch pattern yarn hook", "knit": "crochet yarn pattern", "verb": "conjugation spanish french", "japanese": "kana hiragana katakana", "hiragana": "kana japanese", "wheel": "spin picker random name", "wishes": "good morning images greeting dua", "dua": "wishes greeting ramadan eid", "eid": "greeting wishes ramadan", "certificate": "vaccine polio travel document", "attestation": "apostille document chain embassy", "funds": "proof bank statement visa money", "scholarship": "deadline study abroad funding", "deadline": "scholarship date closing", "fine": "fines overstay visa uae penalty", "overstay": "fine visa uae", "gratuity": "settlement end service gulf", "passport": "photo size visa eta", "photo size": "passport id picture dimensions"}};
var box=document.querySelector('[data-fleet-search]');if(!box)return;
var inp=box.querySelector('[data-fs-input]'),res=box.querySelector('[data-fs-results]'),sel=-1,cur=[];
function norm(s){{return s.toLowerCase().replace(/[^a-z0-9 ]/g,' ').replace(/\\s+/g,' ').trim()}}
function expand(q){{var t=norm(q).split(' '),o=t.slice();t.forEach(function(w){{if(SYN[w])o=o.concat(SYN[w].split(' '))}});return o}}
function lev(a,b){{if(Math.abs(a.length-b.length)>2)return 9;var d=[];for(var i=0;i<=b.length;i++)d[i]=[i];for(var j=0;j<=a.length;j++)d[0][j]=j;for(i=1;i<=b.length;i++)for(j=1;j<=a.length;j++)d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[j-1]===b[i-1]?0:1));return d[b.length][a.length]}}
function score(it,toks){{var hay=norm(it[0]+' '+it[1].replace(/[-_/]/g,' ')),words=hay.split(' '),s=0;
 toks.forEach(function(t){{if(!t)return;if(hay.indexOf(t)>-1)s+=10;else if(words.some(function(w){{return lev(w,t)<=1}}))s+=6;else if(words.some(function(w){{return w.indexOf(t.slice(0,4))===0&&t.length>3}}))s+=4}});return s}}
function render(){{var q=inp.value.trim();sel=-1;
 if(q.length<2){{res.innerHTML='';cur=[];return}}
 var toks=expand(q);
 cur=ITEMS.map(function(it){{return[it,score(it,toks)]}}).filter(function(x){{return x[1]>0}}).sort(function(a,b){{return b[1]-a[1]}}).slice(0,8).map(function(x){{return x[0]}});
 if(!cur.length){{res.innerHTML='<p style="padding:12px;font-size:1rem">No match yet — try simpler words, like the thing you want to do.</p>';return}}
 res.innerHTML=cur.map(function(it,i){{return '<a role="option" data-i="'+i+'" href="'+it[1]+'" style="display:block;padding:14px 16px;margin:6px 0;background:#fff;color:#111;border:2px solid #111;border-radius:12px;font-size:1.05rem;font-weight:600;text-decoration:none">'+it[0]+'</a>'}}).join('')}}
inp.addEventListener('input',render);
inp.addEventListener('keydown',function(e){{var links=res.querySelectorAll('a');
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){{e.preventDefault();sel=Math.max(0,Math.min(links.length-1,sel+(e.key==='ArrowDown'?1:-1)));links.forEach(function(a,i){{a.style.outline=i===sel?'4px solid #f59e0b':'none'}})}}
 else if(e.key==='Enter'&&cur.length){{location.href=cur[Math.max(0,sel)][1]}}
 else if(e.key==='Escape'){{inp.value='';render()}}}});
}})();
</script>
<!-- /fleet-search -->
<section class="hero hero-band">
  <h1>Word Solver: every <span>word</span> your letters can make.</h1>
  <p class="lede">One fast page, four tools, {COUNT_FMT} words. Type your rack and the answers appear
  instantly — longest first, with Scrabble and Words With Friends scores on every word. No page
  reloads, no waiting, no account.</p>
  {tiles("solver")}
</section>
<div class="tool-shell" id="solve">
{tools_block()}
</div>
<div class="ad-slot" data-slot="native"></div>
<section class="proof-sec">
  <div class="proof">
    <div class="stat"><span class="num">{COUNT_FMT}</span><span class="lbl">words in the dictionary</span></div>
    <div class="stat"><span class="num">4</span><span class="lbl">tools on one page — unscrambler, anagrams, Wordle, Scrabble</span></div>
    <div class="stat"><span class="num">{len(BY_LEN[2])}</span><span class="lbl">two-letter words, listed in full with scores</span></div>
    <div class="stat"><span class="num">0</span><span class="lbl">letters sent to a server — every search runs on your device, offline after the first load</span></div>
  </div>
</section>
<section class="sec">
  <p class="eyebrow">Pick your tool</p>
  <div class="ad-slot leader-slot" data-slot="page-top"></div>
<h2>Which word solver do you need?</h2>
  <div class="cards">
    <a class="card" href="/unscrambler/"><span class="card-title">Word Unscrambler</span><span class="card-ex">Have a jumble of letters? Unscramble them into every word they can make, longest first, with scores and blank-tile support.</span><span class="card-go">Unscramble letters →</span></a>
    <a class="card" href="/scrabble-word-finder/"><span class="card-title">Scrabble Word Finder</span><span class="card-ex">Playing Scrabble? Enter your rack and get every playable word with true Scrabble scores — Board mode adds premium squares and the 50-point bingo.</span><span class="card-go">Find Scrabble words →</span></a>
    <a class="card" href="/anagram-solver/"><span class="card-title">Anagram Solver</span><span class="card-ex">Need a word that uses every letter exactly once? Find exact anagrams — and two-word splits — from the same dictionary.</span><span class="card-go">Solve anagrams →</span></a>
    <a class="card" href="/wordle-helper/"><span class="card-title">Wordle Helper</span><span class="card-ex">Enter your green, yellow and grey letters and see every five-letter candidate that still fits.</span><span class="card-go">Narrow Wordle down →</span></a>
    <a class="card" href="/crossword-solver/"><span class="card-title">Crossword Solver</span><span class="card-ex">Know where some letters sit but not the word? Fit a pattern like .a..e to every matching word.</span><span class="card-go">Fit the pattern →</span></a>
    <a class="card" href="/word-checker/"><span class="card-title">Word Checker</span><span class="card-ex">Is it a valid word? Check up to 20 words at once for verdicts, scores, anagrams and hooks.</span><span class="card-go">Check a word →</span></a>
  </div>
</section>
<section class="sec">
  <p class="eyebrow">New</p>
  <h2>A daily puzzle, and lists that remember your words.</h2>
  <div class="cards">
    <a class="card" href="/daily-challenge/"><span class="card-title">Daily Challenge</span><span class="card-ex">One seeded puzzle a day from the real {COUNT_FMT}-word dictionary — the same 7 letters for everyone. Find every word hiding in them and keep your streak alive.</span><span class="card-go">Play today's puzzle →</span></a>
    <a class="card" href="/word-checker/"><span class="card-title">Word Checker</span><span class="card-ex">Is QI a word? Check up to 20 words at once — verdict, both games' scores, anagrams and hooks.</span><span class="card-go">Check a word →</span></a>
    <a class="card" href="/crossword-solver/"><span class="card-title">Crossword Solver</span><span class="card-ex">Know some letters, not the word? Type the pattern — .a..e — and see every word that fits the grid.</span><span class="card-go">Fit the pattern →</span></a>
    <a class="card" href="/words-with-friends-helper/"><span class="card-title">Words With Friends Helper</span><span class="card-ex">Your tray scored with Words With Friends tile values from the first letter — blanks, hooks and filters included.</span><span class="card-go">Play your tray →</span></a>
    <a class="card" href="/my-lists/"><span class="card-title">My Lists</span><span class="card-ex">Tap the + on any word in the results above to save it to a named list — your Q-words, your bingos, your study set. Lists live in your browser, free, no account, and export as plain text.</span><span class="card-go">Open My Lists →</span></a>
  </div>
</section>
<section class="sec band-tint">
  <p class="eyebrow">Why Word Solver</p>
  <div class="ad-slot" data-slot="results-after"></div>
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
    <a class="card" href="/q-words-without-u/"><span class="card-title">Q Words Without U</span><span class="card-ex">The complete list from the dictionary — QI, QAT, QOPH and every longer escape from a Q with no U.</span><span class="card-go">Save the Q →</span></a>
    <a class="card" href="/how-to-unscramble-words/"><span class="card-title">How to Unscramble Words</span><span class="card-ex">The method behind the tool: endings first, vowel clusters, blank tiles and worked examples with real counts.</span><span class="card-go">Learn the method →</span></a>
    <a class="card" href="/best-wordle-starting-words/"><span class="card-title">Best Wordle Starting Words</span><span class="card-ex">RAISE, TARES or SLATE? Famous openers tested against our full five-letter list — average candidates left, honestly labelled.</span><span class="card-go">Pick your opener →</span></a>
    <a class="card" href="/wordle-helper/"><span class="card-title">Wordle Helper</span><span class="card-ex">Stuck on today's Wordle? Enter the greens, yellows and greys and see every candidate left.</span><span class="card-go">Solve it →</span></a>
  </div>
</section>
<section class="sec band-tint">
  <p class="eyebrow">Honest answers</p>
  <h2>Questions, answered honestly.</h2>
  {faq_html(_home_faqs)}
</section>
<section class="sec band-deep">
  <p class="eyebrow on-deep">Word Solver</p>
  <h2>Every word your letters can make.</h2>
  <p>Type your rack and see every play it holds — longest first, honestly scored, found as you type.</p>
  {tiles_sm("bingo")}
  <p style="margin-top:var(--s4)"><a class="btn on-deep" href="/unscrambler/">Open the unscrambler</a></p>
  <p><a href="/is-qi-a-valid-scrabble-word/">Is QI a valid Scrabble word? Yes — ZA, JO and XI too, with meanings and points.</a></p>
  <p class="fine">Word Solver's dictionary is built from public-domain word lists. It is not the official Scrabble dictionary — tournament rulings always follow the official list of the game you are playing.</p>
</section>""", faq_ld(_home_faqs) + app_ld("Word Solver", "/"))

# ------------------------------------------------------------ tool pages
_unscramble_faqs = FAQS[:4] + [
    ("How do I unscramble letters with a blank tile?",
     "Type ? for each blank you hold, mixed in with your letters — for example tcaer? . The word "
     "unscrambler finds every word the blank can complete, and the letter it stands for scores 0, "
     "so the score shown is the score you would actually get."),
    ("Can a word unscrambler find shorter words too?",
     "Yes — that is the difference from an anagram solver. From the letters tcaer it finds the "
     "five-letter words (cater, crate, react, trace) and every shorter word inside them, grouped "
     "longest first. Use the Length filter when you only want one size."),
]
PAGES["unscrambler/index.html"] = page(
    "Word Unscrambler — Unscramble Letters Instantly, Free",
    "Free word unscrambler: type any letters (use ? for blank tiles) and unscramble them into every word, grouped by length with Scrabble & Words With Friends scores.",
    "/unscrambler/", f"""
<section class="hero">
  <p class="kicker">Word Unscrambler</p>
  <h1>Word Unscrambler</h1>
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
<section>
  <h2>How to unscramble letters, step by step</h2>
  <div class="steps">
    <div class="step"><strong>1 · Type every letter</strong>Order does not matter. Add <strong>?</strong> for each blank tile you hold.</div>
    <div class="step"><strong>2 · Read longest first</strong>Results are grouped by length. For example, <strong>tcaer</strong> unscrambles to cater, crate, react and trace — plus every shorter word inside those letters.</div>
    <div class="step"><strong>3 · Aim at the board</strong>Starts with, Ends with, Contains and Pattern filters narrow the list to words that hook onto letters already played.</div>
    <div class="step"><strong>4 · Pick by score, not just length</strong>Every word shows its Scrabble or Words With Friends score. Playing Scrabble specifically? The <a href="/scrabble-word-finder/">Scrabble word finder</a> adds Board mode with premium squares.</div>
  </div>
  <p>Want the method without the tool? <a href="/how-to-unscramble-words/">How to unscramble words</a>
  teaches endings, vowel clusters and blank-tile strategy with worked examples.</p>
</section>
<section><h2>Not a rack — a pattern or a single word?</h2>
  <p>If you know where some letters sit but not which tiles you hold, the
  <a href="/crossword-solver/">crossword solver</a> fits words to a pattern like .a..e.
  If you only need a verdict on one word, the <a href="/word-checker/">word checker</a> answers
  with scores, anagrams and hooks. And the <a href="/how-to-unscramble-words/">unscrambling guide</a>
  teaches the method the tool automates.</p></section>
<section><h2>Common questions</h2>{faq_html(_unscramble_faqs)}</section>""",
    faq_ld(_unscramble_faqs) + app_ld("Word Unscrambler", "/unscrambler/"))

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
  <p>Choosing an opener first? See <a href="/best-wordle-starting-words/">best Wordle starting words</a> — famous first guesses tested against this site's five-letter list.</p>
  <p class="small">Wordle is a trademark of The New York Times. This helper is an independent tool and is not affiliated with the NYT.</p>
</section>""", app_ld("Wordle Helper", "/wordle-helper/"))


# ------------------------------------------------- best Wordle starting words
from collections import Counter as _Counter
_five = BY_LEN[5]
def _pattern(g, a):
    res = ["0"] * 5; rest = _Counter()
    for i, (x, y) in enumerate(zip(g, a)):
        if x == y: res[i] = "2"
        else: rest[y] += 1
    for i, x in enumerate(g):
        if res[i] == "0" and rest[x] > 0:
            res[i] = "1"; rest[x] -= 1
    return "".join(res)
_openers = []
for _g in "tares rates tales raise arise stare slate later irate alert crane trace adieu audio".split():
    _c = _Counter(_pattern(_g, _a) for _a in _five)
    _avg = sum(v * v for v in _c.values()) / len(_five)
    _openers.append((_g, _avg, len(_c), _c["00000"]))
_openers.sort(key=lambda r: r[1])
_op_rows = "".join(
    f"<tr><td><strong>{g.upper()}</strong></td><td>{avg:.0f}</td><td>{pat}</td><td>{grey:,}</td>"
    f"<td>{''.join(sorted(set(g) & set('aeiou'))).upper()}</td></tr>"
    for g, avg, pat, grey in _openers)
_freq = _Counter("".join(_five)).most_common()
_freq_rows = "".join(f"<tr><td>{ch.upper()}</td><td>{n:,}</td><td>{100*n/(5*len(_five)):.1f}%</td></tr>" for ch, n in _freq[:10])
_best = _openers[0][0].upper(); _raise = [r for r in _openers if r[0] == "raise"][0]
_start_faqs = [
    ("What is the best Wordle starting word?",
     f"Against this site's {len(_five):,}-word five-letter list, {_best} leaves the fewest candidates on average "
     f"({_openers[0][1]:.0f}), with RAISE close behind ({_raise[1]:.0f}). Other sites testing only common answers "
     "often rank RAISE first — the winner depends on the word list, so pick one strong opener and stick with it."),
    ("Is ADIEU or AUDIO a good starting word?",
     "They test four vowels but few common consonants, so in our test they leave far more candidates on average "
     "than RAISE or TARES. Use them only if vowel-hunting is your style, then follow with a consonant-heavy guess."),
    ("Should I use the same starting word every day?",
     "Yes — a fixed opener turns guess two into a known routine. Change only when you want variety; "
     "the maths above shows any of the top openers is close enough that familiarity beats novelty."),
    ("Does this page know today's Wordle answer?",
     "No. It only tests opening guesses against a dictionary. For a game in progress, enter your greens, "
     "yellows and greys in the Wordle Helper and it lists every candidate that still fits."),
]
_op_options = "".join(f'<option value="{g}">{g.upper()}</option>' for g, *_ in _openers)
_op_data = ",".join(f'"{g}":[{avg:.0f},{pat},{grey}]' for g, avg, pat, grey in _openers)
PAGES["best-wordle-starting-words/index.html"] = page(
    "Best Wordle Starting Words — RAISE, TARES & SLATE Tested",
    f"Best Wordle starting words tested against {len(_five):,} five-letter words: average candidates left for RAISE, TARES, SLATE, CRANE, ADIEU and more, with an opener picker.",
    "/best-wordle-starting-words/", f"""
<section class="hero">
  <p class="kicker">Wordle Guide</p>
  <h1>Best Wordle starting words, tested</h1>
  <p class="lede">Answer in 10 seconds: <strong>{_best}</strong> leaves the fewest candidates on average
  ({_openers[0][1]:.0f} of {len(_five):,}) in our test, and <strong>RAISE</strong> ({_raise[1]:.0f}) is the
  familiar favourite close behind. Every famous opener below was played against every five-letter word in
  this site's dictionary — same method, same list, no borrowed numbers.</p>
</section>
<section>
  <h2>Pick your opener</h2>
  <p><label>Starting word <select id="opener">{_op_options}</select></label>
  <button class="btn" id="copy-opener" type="button">Copy opener</button></p>
  <p id="opener-out" aria-live="polite"></p>
  <p class="small">Free · No sign-up · Runs on your device — your pick is saved on this device only.</p>
</section>
<section>
  <h2>The test: famous openers vs {len(_five):,} five-letter words</h2>
  <table><thead><tr><th>Opener</th><th>Avg. candidates left</th><th>Colour patterns</th><th>All-grey leaves</th><th>Vowels tested</th></tr></thead>
  <tbody>{_op_rows}</tbody></table>
  <p>How to read it: for each opener we simulated the green/yellow/grey pattern against every five-letter
  word here and averaged how many candidates would remain. Lower is better. Our list is bigger and rarer
  than the official answer list (it includes plurals and obscure words), so averages run higher than
  sites testing only common answers — compare openers within this table, not across sites. That is also
  why TARES edges out RAISE here while RAISE wins on common-answer lists: both are strong, and we show
  our working instead of copying a ranking.</p>
  <h2>Why these letters win</h2>
  <table><thead><tr><th>Letter</th><th>Appearances in five-letter words</th><th>Share</th></tr></thead>
  <tbody>{_freq_rows}</tbody></table>
  <p>E, A and S dominate five-letter words in this dictionary, which is why every top opener packs them
  with R, T or L and wastes no slot on a repeated letter.</p>
  <h2>After the opener</h2>
  <div class="steps">
    <div class="step"><strong>Greens stay put</strong>Lock green letters into their boxes in the <a href="/wordle-helper/">Wordle Helper</a>.</div>
    <div class="step"><strong>Yellows move</strong>Add yellows as must-contain letters; never replay a yellow in the same spot.</div>
    <div class="step"><strong>Greys go</strong>List grey letters as excluded — unless the same letter also showed green or yellow (double letters).</div>
    <div class="step"><strong>Beware rhyming traps</strong>Endings like -IGHT or -ATCH hide many answers; spend a guess testing several first letters at once.</div>
  </div>
  <p>More five-letter material: <a href="/words-with-5-letters/">all five-letter words</a> ·
  <a href="/words-starting-with/">words starting with each letter</a> ·
  <a href="/word-checker/">check a word</a> ·
  <a href="/is-qi-a-valid-scrabble-word/">is QI a valid Scrabble word?</a></p>
</section>
<section><h2>Common questions</h2>{faq_html(_start_faqs)}</section>
<script>
var DATA={{{_op_data}}};
var sel=document.getElementById('opener'),out=document.getElementById('opener-out');
function show(){{var d=DATA[sel.value];out.textContent=sel.value.toUpperCase()+' leaves about '+d[0]+' candidates on average, can produce '+d[1]+' colour patterns, and even an all-grey result narrows the list to '+d[2].toLocaleString()+'.';try{{localStorage.setItem('ws-opener',sel.value)}}catch(e){{}}}}
try{{var s=localStorage.getItem('ws-opener');if(s&&DATA[s])sel.value=s}}catch(e){{}}
sel.addEventListener('change',show);show();
document.getElementById('copy-opener').addEventListener('click',function(){{if(navigator.clipboard)navigator.clipboard.writeText(sel.value.toUpperCase())}});
</script>""",
    faq_ld(_start_faqs))


_scrabble_faqs = [
    ("How does the Scrabble word finder work?",
     "Type the seven tiles on your rack — use ? for a blank — and the finder lists every word "
     "those tiles can make with its true Scrabble score, longest and highest-scoring plays first. "
     "Add board letters with the Starts with, Ends with or Contains filters to find hooks, or "
     "switch on Board mode to rank plays by premium squares."),
    ("What is a bingo in Scrabble?",
     "Playing all seven tiles from your rack in one turn. It earns a 50-point bonus on top of the "
     "word score, which is why the finder flags seven-letter plays and Board mode adds the bonus "
     "into the true board score."),
] + [FAQS[1], FAQS[2], FAQS[3]]
PAGES["scrabble-word-finder/index.html"] = page(
    "Scrabble Word Finder — Best Words From Your Rack, Free",
    "Free Scrabble word finder: enter your rack (use ? for blanks) and get every playable word with true Scrabble scores, hooks and 50-point bingos — blank-covered letters score 0.",
    "/scrabble-word-finder/", f"""
<section class="hero">
  <p class="kicker">Scrabble Word Finder</p>
  <h1>Scrabble Word Finder</h1>
  <p class="lede">Every word your rack can make, with honest scores. Add board letters in the
  filters to find the hooks that turn a good rack into a bingo.</p>
</section>
{PANELS["scrabble"]}
<div class="ad-slot" data-slot="results-after"></div>
<section>
  <h2>How to use this Scrabble word finder</h2>
  <div class="steps">
    <div class="step"><strong>1 · Enter your rack</strong>Type your tiles in any order; use <strong>?</strong> for a blank. Every playable word appears as you type, with its Scrabble score.</div>
    <div class="step"><strong>2 · Hook onto the board</strong>Put a board letter in Starts with or Ends with to extend a word already played — its letters score again.</div>
    <div class="step"><strong>3 · Turn on Board mode</strong>Mark the double/triple letter and word squares your play crosses and results re-rank by true board score, including the 50-point bingo for using all seven tiles.</div>
    <div class="step"><strong>4 · Check the short plays</strong>All {len(BY_LEN[2])} <a href="/2-letter-words/">2-letter Scrabble words</a> and the full <a href="/scrabble-letter-scores/">letter scores</a> are one tap away when the board is tight.</div>
  </div>
  <p>Not playing Scrabble? The <a href="/unscrambler/">word unscrambler</a> lists every word in any
  letters, and the <a href="/word-checker/">word checker</a> gives a verdict on a single word.</p>
</section>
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
  <p>Playing the other game? The <a href="/words-with-friends-helper/">Words With Friends helper</a>
  scores with that game's tile values instead, and the <a href="/q-words-without-u/">Q-without-U list</a>
  is the page to bookmark before your next rack with no U in it.</p>
  <p class="small">Scrabble is a trademark of Hasbro (US/Canada) and Mattel (elsewhere); Words With Friends is a trademark of Zynga. This is an independent helper, not affiliated with any of them.</p>
</section>
<section><h2>Common questions</h2>{faq_html(_scrabble_faqs)}</section>""",
    faq_ld(_scrabble_faqs) + app_ld("Scrabble Word Finder", "/scrabble-word-finder/"))


# ------------------------------------------------------------ query-driven pages (11 Dec)
def _subwords(rack):
    wild = rack.count("?")
    have = {c: rack.count(c) for c in set(rack.replace("?", ""))}
    out = []
    for w in WORDS:
        if len(w) > len(rack):
            continue
        deficit = 0
        for c in set(w):
            need = w.count(c) - have.get(c, 0)
            if need > 0:
                deficit += need
                if deficit > wild:
                    break
        if deficit <= wild:
            out.append(w)
    return out


def _pattern_words(pat):
    return [w for w in WORDS if len(w) == len(pat)
            and all(p == "." or p == w[i] for i, p in enumerate(pat))]


_wwf_example = _subwords("friends")
_wwf_top = sorted(_wwf_example, key=lambda w: (-score(w, WWF), w))[:12]
_wwf_faqs = [
    ("Is this a Words With Friends cheat?",
     "People search for a 'cheat', but there are no cheat codes for the game — this is a word finder: "
     "you type your own tiles and it lists the words they can make, scored with Words With Friends values. "
     "Whether outside help is fair is between you and the person you are playing; many players use a finder "
     "to learn, or agree on it before the game."),
    ("Does the score include the 35-point bonus?",
     "No. The score on each word is its tile value only, with blank-covered letters scoring 0. Playing all "
     "seven tiles adds the game's 35-point bonus on top, and board premium squares multiply further — "
     "the finder shows the honest base so you can add what your board gives you."),
    ("How do blank tiles work here?",
     "Type ? for each blank. Every word the blank can complete is found, and the letter it stands for "
     "scores 0, exactly as in the game."),
    ("Is this the official Words With Friends dictionary?",
     "No. The dictionary is built from public-domain word lists (see the About page) and covers the standard "
     "vocabulary, but Zynga's own list is theirs and changes over time. If the game rejects a word, the game is right."),
]
PAGES["words-with-friends-helper/index.html"] = page(
    "Words With Friends Helper — Best Words From Your Tiles",
    "Words With Friends word finder scored with WWF tile values: type your tray (use ? for blanks) and get every playable word, best first. Free, no sign-up.",
    "/words-with-friends-helper/", f"""
<section class="hero">
  <p class="kicker">Words With Friends Helper</p>
  <h1>Your tray, scored the Words With Friends way</h1>
  <p class="lede">Same letters, different game: a J is 10 here (8 in Scrabble), a U is 2 (not 1),
  and playing all seven tiles earns 35 bonus points. This finder is preset to Words With Friends
  values from the first keystroke — type your tray and every word it can make appears, best first.</p>
</section>
{letters_panel("unscramble", "Your tiles", "e.g. friends? (use ? for a blank tile)",
               "Every word your tiles can make, grouped longest first, scored with Words With Friends values. "
               "Use Starts with / Ends with / Contains to hook onto a letter already on the board — include that board letter in your tiles too.",
               with_len=True, game="wwf")}
<div class="ad-slot" data-slot="results-after"></div>
<section>
  <h2>A worked tray: FRIENDS</h2>
  <p>The tray F-R-I-E-N-D-S makes <strong>{len(_wwf_example)} words</strong> in this dictionary, including four
  seven-tile plays. The best base scores are below — remember the 35-point bonus lands on top of any
  word that uses all seven tiles, before board premiums.</p>
  {chips(_wwf_top, WWF)}
  <h2>Words With Friends letter values</h2>
  {score_table_html(WWF, "Tile values")}
  <p>Where the games part company: B, C, M and P are 4 here against 3 in Scrabble; J is 10 against 8;
  L, N and U are 2 against 1; V is 5 against 4. H and Y go the other way — 3 here, 4 in Scrabble.
  The full side-by-side is on the <a href="/scrabble-letter-scores/">letter scores page</a>, and the
  <a href="/scrabble-word-finder/">Scrabble finder</a> adds board-mode premium scoring for that game.</p>
  <p class="small">Words With Friends is a trademark of Zynga. This is an independent helper, not affiliated with Zynga.</p>
</section>
<section><h2>Common questions</h2>{faq_html(_wwf_faqs)}</section>""",
    faq_ld(_wwf_faqs) + app_ld("Words With Friends Helper", "/words-with-friends-helper/"))

_checker_faqs = [
    ("Is QI a valid word?",
     "Yes — QI is in the dictionary, worth 11 points in both Scrabble and Words With Friends, and its plural "
     "QIS is a word too. It is the only two-letter Q word, which is why it rescues so many racks. "
     "The full escape list is on the Q-without-U page."),
    ("What does 'not in this dictionary' mean?",
     "Exactly that: the word is not among the " + COUNT_FMT + " words this site checks against. It may still be "
     "a real word your game accepts (official lists differ and change), or it may not be a word at all. "
     "For a ruling, your game's official list decides — this checker never pretends to be it."),
    ("What are hooks?",
     "The one-letter extensions that are also words: CAT hooks to SCAT in front and CATA, CATE and CATS at the "
     "back. Hooks are how a word already on the board becomes a second scoring play, so the checker lists "
     "every front and back hook for each word you check."),
    ("Can I check several words at once?",
     "Yes — type up to 20 words separated by spaces or commas and each gets its own verdict, scores, "
     "anagrams and hooks. The whole check is written into the page link, so you can send it to whoever "
     "you are arguing with."),
]
PAGES["word-checker/index.html"] = page(
    "Word Checker — Is It a Word? Scores, Anagrams & Hooks",
    f"Check any word against a {COUNT_FMT}-word dictionary: verdict, Scrabble and Words With Friends scores, anagrams and hooks. Check up to 20 words at once.",
    "/word-checker/", f"""
<section class="hero">
  <p class="kicker">Word Checker</p>
  <h1>Is it a word? <span>Check it properly.</span></h1>
  <p class="lede">Type a word — or up to 20 — and get the verdict against the {COUNT_FMT}-word dictionary,
  both games' scores, every anagram, and the hooks that extend it by one letter. Settling the
  QI argument takes about a second.</p>
</section>
{checker_panel()}
<div class="ad-slot" data-slot="results-after"></div>
<section>
  <h2>Try the famous ones</h2>
  <p><a href="/word-checker/?letters=qi">QI</a> (11 points, and QIS behind it),
  <a href="/word-checker/?letters=za">ZA</a> (also 11), <a href="/word-checker/?letters=jo">JO</a> (9) and
  <a href="/word-checker/?letters=xu">XU</a> (8) are the short words that win tight games — all
  {len(BY_LEN[2])} two-letter words are listed on the <a href="/2-letter-words/">2-letter page</a>.
  Checking a rack instead of a word? The <a href="/unscrambler/">unscrambler</a> finds everything
  your letters can make, and the <a href="/q-words-without-u/">Q-without-U list</a> covers the worst rack of all.</p>
</section>
<section><h2>Common questions</h2>{faq_html(_checker_faqs)}</section>""",
    faq_ld(_checker_faqs) + app_ld("Word Checker", "/word-checker/"))

_cross_example = _pattern_words(".a..e")
_cross_top = sorted(_cross_example, key=lambda w: (-score(w), w))[:18]
_cross_faqs = [
    ("How do I type a crossword pattern?",
     "One character per square: the letter where you know it, a dot or question mark where you don't. "
     "A five-letter answer with A second and E last is .a..e. Results update as you type."),
    ("Can I narrow it further?",
     "Yes. 'Must also contain' forces letters into every result and 'Must not contain' bans letters you "
     "have already ruled out from crossing answers. Combined with the pattern, most grids collapse to a "
     "handful of candidates."),
    ("How is this different from the unscrambler?",
     "The unscrambler starts from tiles you hold and finds words they can spell. The crossword solver "
     "starts from the grid — known letters in known places — and finds words that fit, whatever tiles "
     "that takes. Use the one that matches what you know."),
    ("Why is a word I expected missing?",
     "The dictionary holds " + COUNT_FMT + " words from public-domain lists; very new coinages, proper names "
     "and multi-word answers are not in it. If your grid wants a name or a phrase, no word list will save you — "
     "the crossing clues will."),
]
PAGES["crossword-solver/index.html"] = page(
    "Crossword Solver — Words That Fit Your Pattern",
    f"Crossword pattern solver: type the known letters with dots for unknown squares (.a..e) and get every fitting word from a {COUNT_FMT}-word dictionary.",
    "/crossword-solver/", f"""
<section class="hero">
  <p class="kicker">Crossword Solver</p>
  <h1>Know some letters? <span>Fit the grid.</span></h1>
  <p class="lede">Type the pattern exactly as the crossword gives it — known letters in place, a dot
  for each unknown square — and every dictionary word that fits appears instantly, best score first.</p>
</section>
{crossword_panel()}
<div class="ad-slot" data-slot="results-after"></div>
<section>
  <h2>A worked pattern: .A..E</h2>
  <p>Five letters, A second, E last: <strong>{len(_cross_example)} words</strong> fit, from everyday
  answers to crosswordese. The highest scorers are below; add a 'must not contain' letter or two from
  your crossing answers and the list usually collapses to the one you need. Stuck on a five-letter
  daily instead? The <a href="/wordle-helper/">Wordle helper</a> speaks greens, yellows and greys.</p>
  {chips(_cross_top)}
</section>
<section><h2>Common questions</h2>{faq_html(_cross_faqs)}</section>""",
    faq_ld(_cross_faqs) + app_ld("Crossword Solver", "/crossword-solver/"))

_q_all = [w for w in WORDS if "q" in w and "qu" not in w]
_q_groups = "".join(
    f"<h3>{n} letters ({len([w for w in _q_all if len(w) == n])})</h3>"
    + chips(sorted([w for w in _q_all if len(w) == n], key=lambda w: (-score(w), w)))
    for n in range(2, 16) if any(len(w) == n for w in _q_all))
_q_faqs = [
    ("What is the shortest Q word without U?",
     "QI — two letters, 11 points, and its plural QIS is a word as well. It is the single most useful "
     "escape from a Q with no U on the rack."),
    ("Are all of these playable in my game?",
     "Not necessarily, and this page does not claim they are. The list is every Q-without-QU word in this "
     "site's dictionary, which includes a few abbreviation and name-derived entries (FAQ, QCD, QED, IRAQ) "
     "that most game lists reject. The dependable plays — QI, QAT, QIS, SUQ, QAID, QOPH, QANAT, TRANQ — "
     "are the ones to learn; check any doubtful word in the word checker and let your game's list rule."),
    ("What if I have the U as well?",
     "Then the Q becomes an asset: QUIZ (22), QUACK (20) and QUARTZ (24) convert it into one of the "
     "best plays on the board. Type the rack into the unscrambler and every option appears, scored."),
]
PAGES["q-words-without-u/index.html"] = page(
    "Q Words Without U — The Complete List With Scores",
    f"Every Q-without-U word in the dictionary ({len(_q_all)} words): QI, QAT, QOPH, QAID, QANAT and the rest, grouped by length with Scrabble scores.",
    "/q-words-without-u/", f"""
<section class="hero">
  <p class="kicker">Q Without U</p>
  <h1>Q, no U, no problem</h1>
  <p class="lede">There are <strong>{len(_q_all)} words</strong> in the {COUNT_FMT}-word dictionary with a Q
  that is not followed by a U. Learn the short ones and the most feared tile in the bag becomes
  11 points waiting for a vowel.</p>
  {tiles_sm("qi")}
</section>
<section>
  <h2>The complete list, by length</h2>
  {_q_groups}
  <p>Scores are Scrabble tile values. A few entries (FAQ, QCD, QED, IRAQ and friends) come from the
  dictionary's public-domain sources as abbreviations or name-derived words — most game lists reject
  those, so treat the short dependable set — <strong>QI, QAT, QIS, SUQ, QAID, QOPH, QANAT, TRANQ</strong> —
  as the plays to memorise, and verify anything else in the <a href="/word-checker/">word checker</a>
  before you stake a turn on it. The <a href="/scrabble-letter-scores/">letter scores page</a> has the
  tile values behind these numbers, and the <a href="/scrabble-word-finder/">Scrabble finder</a> will
  tell you what your actual rack makes.</p>
</section>
<section><h2>Common questions</h2>{faq_html(_q_faqs)}</section>""",
    faq_ld(_q_faqs))

_listen_all = _subwords("listen")
_listen_exact = sorted(w for w in _listen_all if len(w) == 6)
_jumble_all = _subwords("jumbl?")
_guide_steps = [
    ("Type every letter you have", "Order does not matter. Type ? for each blank tile or unknown letter; the letter a blank covers scores 0."),
    ("Read longest first", "Full-length words (the anagrams and bingos) sit at the top, grouped by length with the best score first inside each group."),
    ("Filter to the board or grid", "Starts with, Ends with, Contains and Pattern aim the list at a hook, a crossing letter or a known shape instead of scrolling everything."),
    ("Check before you play", "Tap a word to copy it, save it with the + button, or run it through the word checker for its hooks."),
]
_guide_faqs = [
    ("How do I unscramble a word with a blank tile?",
     "Type ? where the blank sits. JUMBL? finds " + str(len(_jumble_all)) + " words in this dictionary, JUMBLE "
     "among them — and the letter the blank covers scores 0, so the score shown is the score you get."),
    ("What is the difference between unscrambling and anagrams?",
     "An anagram uses every letter exactly once: LISTEN gives " + ", ".join(w.upper() for w in _listen_exact) +
     ". Unscrambling also finds every shorter word inside the letters — " + str(len(_listen_all)) +
     " words from LISTEN in total. Puzzles want anagrams; games want the unscrambler."),
    ("Can I unscramble without a tool?",
     "Yes — the method below is the tool's logic done by hand: strip common endings, cluster the vowels, "
     "keep letter pairs like TH, CH and QU together, and check the short words first. It is slower, "
     "but it is how strong players warm up."),
]
PAGES["how-to-unscramble-words/index.html"] = page(
    "How to Unscramble Words — Method, Blanks & Examples",
    "How to unscramble letters into words: the endings-first method, blank tiles, worked examples with real counts, and the free unscrambler that automates it.",
    "/how-to-unscramble-words/", f"""
<section class="hero">
  <p class="kicker">Guide</p>
  <h1>How to unscramble words</h1>
  <p class="lede">A jumble of letters hides more words than anyone sees at a glance — LISTEN alone
  contains <strong>{len(_listen_all)} words</strong> in this dictionary. Here is the method, with and
  without the tool, and the exact counts to prove it.</p>
</section>
<section>
  <h2>With the unscrambler (ten seconds)</h2>
  <div class="steps">
    <div class="step"><strong>1 · Type every letter</strong>Order does not matter, capitals do not matter. Type <strong>?</strong> for each blank tile or unknown letter.</div>
    <div class="step"><strong>2 · Read longest first</strong>Results group by length, best score first inside each group — the bingo or full anagram is at the top.</div>
    <div class="step"><strong>3 · Filter to the job</strong>Starts with / Ends with / Contains / Pattern aim at a board hook or a grid shape; Length narrows to one size.</div>
    <div class="step"><strong>4 · Copy or save</strong>Tap any word to copy it, or tap + to keep it in <a href="/my-lists/">My Lists</a> for study.</div>
  </div>
  <p><a class="btn" href="/unscrambler/">Open the unscrambler</a></p>
  <h2>Worked example: LISTEN</h2>
  <p>The six letters make {len(_listen_all)} words. The exact anagrams — every letter used — are
  {", ".join(w.upper() for w in _listen_exact)}. Everything shorter (TIN, LIE, SENT, INLET and dozens
  more) is what the <a href="/anagram-solver/">anagram solver</a> hides and the
  <a href="/unscrambler/?letters=listen">unscrambler</a> shows. Add a blank — JUMBL? — and
  {len(_jumble_all)} words appear, JUMBLE included, with the blank's letter scoring 0.</p>
  <h2>By hand, the way strong players do it</h2>
  <div class="steps">
    <div class="step"><strong>Strip the endings first</strong>-ING, -ED, -ER, -EST and -S are the usual suspects. Set those letters aside and unscramble the smaller core that remains.</div>
    <div class="step"><strong>Cluster vowels and consonants</strong>Almost every syllable alternates consonant–vowel. Two piles, then alternate, surfaces candidates fast.</div>
    <div class="step"><strong>Keep pairs together</strong>TH, CH, SH, CK, QU and EE travel as units. Spotting one pair turns a 7-letter scramble into a 6-unit puzzle.</div>
    <div class="step"><strong>Find short words first</strong>Three short finds warm up pattern recognition and often reveal the long word for free. The <a href="/2-letter-words/">2-letter list</a> is the backbone.</div>
    <div class="step"><strong>Mind the heavy tiles</strong>Q without U has its own escape list — <a href="/q-words-without-u/">QI, QAT, QOPH and friends</a>. J, X and Z want a vowel and a premium square.</div>
    <div class="step"><strong>Check the doubtful ones</strong>The <a href="/word-checker/">word checker</a> gives the verdict, both scores and the hooks before you commit the play.</div>
  </div>
</section>
<section><h2>Common questions</h2>{faq_html(_guide_faqs)}</section>""",
    faq_ld(_guide_faqs) + howto_ld("How to unscramble words", _guide_steps))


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
  {score_table_html(SCRABBLE, "Scrabble letter values", level=2)}
  {score_table_html(WWF, "Words With Friends letter values", level=2)}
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
  <p class="small">The <a href="/q-words-without-u/">complete Q-without-U list</a> has all of them by length; or find plays for your rack in the <a href="/unscrambler/?contains=q">unscrambler, filtered to Q words</a>.</p>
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
    if os.path.exists(os.path.join(ROOT, "is-qi-a-valid-scrabble-word", "index.html")):
        urls.append(BASE + "/is-qi-a-valid-scrabble-word/")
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
