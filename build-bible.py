import argparse
import json
import re
import subprocess
import urllib.request
from html import unescape
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from PIL import ImageFont
import pyphen

HYPHENATOR = pyphen.Pyphen(lang="de_DE")

BIBEL_URL = "https://leselounge.beroea.ch/wp-json/reader/get/chunks"
BUILD_DIR = Path("build")
AT_DIR = BUILD_DIR / "at"
NT_DIR = BUILD_DIR / "nt"
BIBEL_JSON = BUILD_DIR / "bibel.json"
TOC_JSON = Path("toc.json")
COLBREAKS_JSON = Path("colbreaks.json")
GLOSSAR_JSON = Path("glossar.json")

PSALM_BOOKS = {
    1: "Erstes Buch",
    42: "Zweites Buch",
    73: "Drittes Buch",
    90: "Viertes Buch",
    107: "Fünftes Buch",
}

PSALM_SEP_VERSES = {
    (41, 14),
    (89, 53),
    (106, 48),
}

# Reihenfolge der Dateien (wie bisher)
AT_STEMS = [
    "1.Mo", "2.Mo", "3.Mo", "4.Mo", "5.Mo",
    "Jos", "Ri", "Rt", "1.Sam", "2.Sam",
    "1.Kön", "2.Kön", "1.Chr", "2.Chr",
    "Esra", "Neh", "Est", "Hiob", "Ps",
    "Spr", "Pred", "Hld", "Jes", "Jer",
    "Klgl", "Hes", "Dan", "Hos", "Joel",
    "Amos", "Obad", "Jona", "Mich", "Nah",
    "Hab", "Zeph", "Hag", "Sach", "Mal",
]

NT_STEMS = [
    "Mt", "Mk", "Lk", "Joh", "Apg",
    "Röm", "1.Kor", "2.Kor", "Gal", "Eph",
    "Phil", "Kol", "1.Thes", "2.Thes",
    "1.Tim", "2.Tim", "Tit", "Phlm", "Heb",
    "Jak", "1.Pet", "2.Pet", "1.Joh", "2.Joh",
    "3.Joh", "Jud", "Off",
]

# Deine langen Buchnamen & Abkürzungen (aus namen.json)
BOOK_NAMES = {
    "1.Mo": {"title": "Das erste Buch Mose", "abbr": "1. Mo"},
    "2.Mo": {"title": "Das zweite Buch Mose", "abbr": "2. Mo"},
    "3.Mo": {"title": "Das dritte Buch Mose", "abbr": "3. Mo"},
    "4.Mo": {"title": "Das vierte Buch Mose", "abbr": "4. Mo"},
    "5.Mo": {"title": "Das fünfte Buch Mose", "abbr": "5. Mo"},
    "Jos": {"title": "Das Buch Josua", "abbr": "Jos"},
    "Ri": {"title": "Das Buch der Richter", "abbr": "Ri"},
    "Rt": {"title": "Das Buch Ruth", "abbr": "Rt"},
    "1.Sam": {"title": "Das erste Buch Samuel", "abbr": "1. Sam"},
    "2.Sam": {"title": "Das zweite Buch Samuel", "abbr": "2. Sam"},
    "1.Kön": {"title": "Das erste Buch der Könige", "abbr": "1. Kön"},
    "2.Kön": {"title": "Das zweite Buch der Könige", "abbr": "2. Kön"},
    "1.Chr": {"title": "Das erste Buch der Chronika", "abbr": "1. Chr"},
    "2.Chr": {"title": "Das zweite Buch der Chronika", "abbr": "2. Chr"},
    "Esra": {"title": "Das Buch Esra", "abbr": "Esra"},
    "Neh": {"title": "Nehemia", "abbr": "Neh"},
    "Est": {"title": "Esther", "abbr": "Est"},
    "Hiob": {"title": "Das Buch Hiob", "abbr": "Hiob"},
    "Ps": {"title": "Die Psalmen°", "abbr": "Ps"},
    "Spr": {"title": "Die Sprüche", "abbr": "Spr"},
    "Pred": {"title": "Der Prediger", "abbr": "Pred"},
    "Hld": {"title": "Das Lied der Lieder / Das Hohelied", "abbr": "Hld"},
    "Jes": {"title": "Der Prophet Jesaja", "abbr": "Jes"},
    "Jer": {"title": "Der Prophet Jeremia", "abbr": "Jer"},
    "Klgl": {"title": "Die Klagelieder", "abbr": "Klgl"},
    "Hes": {"title": "Der Prophet Hesekiel", "abbr": "Hes"},
    "Dan": {"title": "Der Prophet Daniel", "abbr": "Dan"},
    "Hos": {"title": "Der Prophet Hosea", "abbr": "Hos"},
    "Joel": {"title": "Der Prophet Joel", "abbr": "Joel"},
    "Amos": {"title": "Der Prophet Amos", "abbr": "Amos"},
    "Obad": {"title": "Der Prophet Obadja", "abbr": "Obad"},
    "Jona": {"title": "Der Prophet Jona", "abbr": "Jona"},
    "Mich": {"title": "Der Prophet Micha", "abbr": "Mich"},
    "Nah": {"title": "Der Prophet Nahum", "abbr": "Nah"},
    "Hab": {"title": "Der Prophet Habakuk", "abbr": "Hab"},
    "Zeph": {"title": "Der Prophet Zephanja", "abbr": "Zeph"},
    "Hag": {"title": "Der Prophet Haggai", "abbr": "Hag"},
    "Sach": {"title": "Der Prophet Sacharja", "abbr": "Sach"},
    "Mal": {"title": "Der Prophet Maleachi", "abbr": "Mal"},
    "Mt": {"title": "Das Evangelium nach Matthäus", "abbr": "Mt"},
    "Mk": {"title": "Das Evangelium nach Markus", "abbr": "Mk"},
    "Lk": {"title": "Das Evangelium nach Lukas", "abbr": "Lk"},
    "Joh": {"title": "Das Evangelium nach Johannes", "abbr": "Joh"},
    "Apg": {"title": "Die Apostelgeschichte", "abbr": "Apg"},
    "Röm": {"title": "Der Brief an die Römer", "abbr": "Röm"},
    "1.Kor": {"title": "Der erste Brief an die Korinther", "abbr": "1. Kor"},
    "2.Kor": {"title": "Der zweite Brief an die Korinther", "abbr": "2. Kor"},
    "Gal": {"title": "Der Brief an die Galater", "abbr": "Gal"},
    "Eph": {"title": "Der Brief an die Epheser", "abbr": "Eph"},
    "Phil": {"title": "Der Brief an die Philipper", "abbr": "Phil"},
    "Kol": {"title": "Der Brief an die Kolosser", "abbr": "Kol"},
    "1.Thes": {"title": "Der erste Brief an die Thessalonicher", "abbr": "1. Thes"},
    "2.Thes": {"title": "Der zweite Brief an die Thessalonicher", "abbr": "2. Thes"},
    "1.Tim": {"title": "Der erste Brief an Timotheus", "abbr": "1. Tim"},
    "2.Tim": {"title": "Der zweite Brief an Timotheus", "abbr": "2. Tim"},
    "Tit": {"title": "Der Brief an Titus", "abbr": "Tit"},
    "Phlm": {"title": "Der Brief an Philemon", "abbr": "Phlm"},
    "Heb": {"title": "Der Brief an die Hebräer", "abbr": "Heb"},
    "Jak": {"title": "Der Brief des Jakobus", "abbr": "Jak"},
    "1.Pet": {"title": "Der erste Brief des Petrus", "abbr": "1. Pet"},
    "2.Pet": {"title": "Der zweite Brief des Petrus", "abbr": "2. Pet"},
    "1.Joh": {"title": "Der erste Brief des Johannes", "abbr": "1. Joh"},
    "2.Joh": {"title": "Der zweite Brief des Johannes", "abbr": "2. Joh"},
    "3.Joh": {"title": "Der dritte Brief des Johannes", "abbr": "3. Joh"},
    "Jud": {"title": "Der Brief des Judas", "abbr": "Jud"},
    "Off": {"title": "Die Offenbarung", "abbr": "Off"},
}

SINGLE_CHAPTER_BOOKS = {"Obad", "Phlm", "2.Joh", "3.Joh", "Jud"}

FOOTNOTE_RE = re.compile(
    r"<dl>\s*<dt>.*?</dt>\s*<dd>(.*?)</dd>\s*</dl>",
    re.DOTALL | re.IGNORECASE,
)
BR_RE = re.compile(r"<br\s*/?>", re.IGNORECASE)
SMALLCAPS_TAG_RE = re.compile(
    r'<(?:smallcaps|span\s+class=["\']small-caps["\'])>(.*?)</(?:smallcaps|span)>',
    re.DOTALL | re.IGNORECASE,
)
SMALL_TAG_RE = re.compile(
    r"<small>(.*?)</small>",
    re.DOTALL | re.IGNORECASE,
)
ITALIC_TAG_RE = re.compile(
    r"<i>(.*?)</i>",
    re.DOTALL | re.IGNORECASE,
)
HERR_RE = re.compile(r"\bHERR\b")

BOOK_RE = re.compile(r'#book\(\s*"([^"]+)"(?P<rest>[^)]*)\)', re.DOTALL)
ABBR_RE = re.compile(r'abbr\s*:\s*"([^"]+)"')


def escape_typst(text: str) -> str:
    """Maskiert Zeichen, die in Typst eine Sonderbedeutung haben (inkl. |)."""
    for ch in ("\\", "#", "$", "@", "<", ">", "*", "_", "|"):
        text = text.replace(ch, f"\\{ch}")
    return text


def apply_smallcaps_and_escape(text: str) -> str:
    """Wandelt small-caps, <small> und HERR in Typst-Markup um und maskiert den Rest."""
    tokens = []

    def stash(typst_expr: str) -> str:
        idx = len(tokens)
        tokens.append(typst_expr)
        return f"\x00SC{idx}\x00"

    def replace_sc_tag(match):
        raw_inner = re.sub(r"<[^>]+>", "", match.group(1))
        # Führende/abschließende Leerzeichen außerhalb von #smallcaps[...] behalten
        lead = " " if raw_inner.startswith(" ") else ""
        trail = " " if raw_inner.endswith(" ") else ""
        inner = raw_inner.strip()
        return f"{lead}{stash(f'#smallcaps[{escape_typst(inner)}]')}{trail}"

    text = SMALLCAPS_TAG_RE.sub(replace_sc_tag, text)

    def replace_small_tag(match):
        inner = re.sub(r"<[^>]+>", "", match.group(1))
        return stash(f"#text(size: 6pt)[{escape_typst(inner)}]")

    text = SMALL_TAG_RE.sub(replace_small_tag, text)
    
    def replace_italic_tag(match):
        inner = re.sub(r"<[^>]+>", "", match.group(1))
        return stash(f"#emph[{escape_typst(inner)}]")

    text = ITALIC_TAG_RE.sub(replace_italic_tag, text)
    
    text = re.sub(r"<[^>]+>", "", text)
    text = escape_typst(text)
    text = HERR_RE.sub(lambda _: stash("#smallcaps[Herr]"), text)

    for idx, expr in enumerate(tokens):
        text = text.replace(f"\x00SC{idx}\x00", expr)

    return text


def convert_verse_html(raw_html: str) -> tuple[str, bool]:
    """Wandelt den HTML-Verstext in Typst-Markup um. Gibt (typst_text, ends_with_br) zurück."""
    text = unescape(raw_html)
    ends_with_br = bool(BR_RE.search(text))
    text = BR_RE.sub("", text)

    footnotes = []

    def replace_fn(match):
        fn_raw = match.group(1).strip()
        fn_typst = apply_smallcaps_and_escape(fn_raw)
        # Verhindert, dass "[1. Mose" oder "[2. Kor." als Aufzählung geparst wird
        fn_typst = re.sub(r"^(\d+)\.(?=\s)", r"\1\.", fn_typst)
        idx = len(footnotes)
        footnotes.append(f"#footnote[{fn_typst}]")
        return f"\x00FN{idx}\x00"

    text = FOOTNOTE_RE.sub(replace_fn, text)
    text = apply_smallcaps_and_escape(text).strip()

    for idx, fn in enumerate(footnotes):
        text = text.replace(f"\x00FN{idx}\x00", fn)

    # Sicherstellen, dass kein Leerzeichen vor #footnote[ steht
    text = re.sub(r"[ \t]+(?=#footnote\[)", "", text)
    # Fehlendes Leerzeichen nach Satzzeichen direkt vor einem Großbuchstaben ergänzen
    # (z. B. "Maskil#footnote[...].Glückselig" oder "HERRN.Und")
    text = re.sub(r"([.!?:;])([A-ZÄÖÜ])", r"\1 \2", text)
    return text, ends_with_br


def _strip_footnotes(s: str) -> str:
    """Ersetzt alle #footnote[...] (auch mit verschachtelten [...]) durch '1'."""
    out = []
    i = 0
    while i < len(s):
        if s.startswith("#footnote[", i):
            depth = 1
            j = i + len("#footnote[")
            while j < len(s) and depth > 0:
                if s[j] == "[":
                    depth += 1
                elif s[j] == "]":
                    depth -= 1
                j += 1
            out.append("1")
            i = j
        else:
            out.append(s[i])
            i += 1
    return "".join(out)
    

def _visible_text_for_measure(token: str) -> str:
    """Entfernt Typst-Markup für eine realistische Breitenmessung."""
    t = _strip_footnotes(token)
    # #smallcaps[Herr] -> "Herr" (etwas breiter als normal, daher großzügig)
    t = re.sub(r"#smallcaps\[([^\]]*)\]", lambda m: m.group(1).upper(), t)
    # #text(size: 6pt)[...] -> Text behalten
    t = re.sub(r"#text\([^)]*\)\[([^\]]*)\]", r"\1", t)
    # #emph[...] -> Text behalten
    t = re.sub(r"#emph\[([^\]]*)\]", r"\1", t)
    # Escapes und Versmarken
    t = t.replace("|", "*")
    t = re.sub(r"\\(.)", r"\1", t)
    return t


def _measure_pt(text: str) -> float:
    """Gibt die geschätzte Breite in typografischen Punkten (pt) bei 8pt zurück."""
    text = _strip_footnotes(text)
    
    # Teile in normales Markup und #text(size: 6pt)[...] aufteilen
    parts = re.split(r"(#text\(size:\s*6pt\)\[[^\]]*\])", text)
    total = 0.0
    for part in parts:
        m = re.fullmatch(r"#text\(size:\s*6pt\)\[([^\]]*)\]", part)
        if m:
            vis = _visible_text_for_measure(m.group(1))
            w = MEASURE_FONT.getlength(vis) / _FONT_SCALE if MEASURE_FONT else len(vis) * 3.8
            total += w * 0.75  # 6pt / 8pt
        else:
            vis = _visible_text_for_measure(part)
            total += MEASURE_FONT.getlength(vis) / _FONT_SCALE if MEASURE_FONT else len(vis) * 3.8
    return total
    
def split_first_two_lines(
    text: str,
    col_width_cm: float = 5.75,
    indent_pt: float = 7.2,
) -> tuple[str, str]:
    """
    Teilt den Anfangstext eines zweistelligen Kapitels exakt nach 2 Zeilen
    an einer Wortgrenze (außerhalb von [...]), gemessen mit Pillow.
    Berücksichtigt auch einen frühen Absatzumbruch (\\n\\n) innerhalb von Zeile 1.
    """
    max_line_pt = (col_width_cm * 28.3465) - indent_pt

    # Frühen Absatzumbruch (z. B. Hiob 36,1 -> 36,2) als harten Umbruch nach Zeile 1 behandeln,
    # anstatt die 2. Zeile ungeschützt in `rest` zu schieben.
    para_break = text.find("\n\n")
    has_early_para = para_break != -1 and para_break < 120

    def _tokenize(s: str) -> list[str]:
        tokens = []
        bracket_depth = 0
        paren_depth = 0
        start = 0
        for i, ch in enumerate(s):
            if ch == "[":
                bracket_depth += 1
            elif ch == "]" and bracket_depth > 0:
                bracket_depth -= 1
            elif ch == "(":
                paren_depth += 1
            elif ch == ")" and paren_depth > 0:
                paren_depth -= 1
            elif ch == " " and bracket_depth == 0 and paren_depth == 0:
                if i > start:
                    tokens.append(s[start:i])
                start = i + 1
        if start < len(s):
            tokens.append(s[start:])
        return tokens

    space_pt = _measure_pt(" ")
    hyphen_w = _measure_pt("-")

    # Sonderfall: Absatzumbruch nach Zeile 1 -> genau die 1. Zeile von Absatz 2 mit in `first` nehmen
    if has_early_para:
        part1 = text[:para_break].rstrip()
        part2 = text[para_break + 2:].lstrip()

        # Prüfen, ob part1 selbst schon mehr als 1 Zeile benötigt
        tokens1 = _tokenize(part1)
        w1 = indent_pt  # Zeile 1 hat #h(0.9em)
        part1_lines = 1
        for tok in tokens1:
            w = _measure_pt(tok)
            needed = w if w1 == indent_pt else space_pt + w
            if w1 + needed <= max_line_pt:
                w1 += needed
            else:
                part1_lines += 1
                w1 = w
                if part1_lines >= 2:
                    break

        # part1 füllt bereits die 2 Zeilen neben der Kapitelzahl (z. B. Hiob 18)
        if part1_lines >= 2:
            return part1, part2

        # part1 passt in 1 Zeile -> genau 1 Zeile aus part2 mit in `first` nehmen
        tokens2 = _tokenize(part2)
        cur_width = 0.0
        split_idx = None
        for idx, tok in enumerate(tokens2):
            w = _measure_pt(tok)
            needed = w #if cur_width == indent_pt else space_pt + w
            if cur_width + needed <= max_line_pt:
                cur_width += needed
            else:
                if "[" not in tok and "#" not in tok and "\\" not in tok and "|" not in tok:
                    for left, right in HYPHENATOR.iterate(tok):
                        part_w = _measure_pt(left) + hyphen_w
                        part_needed = part_w if cur_width == 0.0 else space_pt + part_w
                        if cur_width + part_needed <= max_line_pt:
                            first = f"{part1}\n\n" + " ".join(tokens2[:idx] + [left + "-"]).rstrip()
                            rest = " ".join([right] + tokens2[idx + 1:]).lstrip()
                            return first, rest
                split_idx = idx
                break

        if split_idx is None:
            return text, ""
        first = f"{part1}\n\n" + " ".join(tokens2[:split_idx]).rstrip()
        rest = " ".join(tokens2[split_idx:]).lstrip()
        return first, rest
    
    tokens = _tokenize(text)
    
    if not tokens:
        return text, ""

    space_pt = _measure_pt(" ")
    line = 1
    cur_width = 0.0
    split_idx = None

    hyphen_w = _measure_pt("-")

    for idx, tok in enumerate(tokens):
        w = _measure_pt(tok)
        needed = w if cur_width == 0.0 else space_pt + w

        if cur_width + needed <= max_line_pt:
            cur_width += needed
        else:
            # Versuchen, das Wort sauber zu trennen (nur bei normalen Wörtern ohne Markup)
            best_part = None
            best_rest = None
            if "[" not in tok and "#" not in tok and "\\" not in tok and "|" not in tok:
                # pyphen liefert Paare von (links, rechts) von lang nach kurz
                for left, right in HYPHENATOR.iterate(tok):
                    part_w = _measure_pt(left) + hyphen_w
                    part_needed = part_w if cur_width == 0.0 else space_pt + part_w
                    if cur_width + part_needed <= max_line_pt:
                        best_part = left
                        best_rest = right
                        break

            if line == 1:
                line = 2
                if best_part is not None:
                    cur_width = _measure_pt(best_rest)
                else:
                    cur_width = w
            else:
                if best_part is not None:
                    first = " ".join(tokens[:idx] + [best_part + "-"]).rstrip()
                    rest = " ".join([best_rest] + tokens[idx + 1:]).lstrip()
                    return first, rest
                split_idx = idx
                break

    if split_idx is None:
        return text, ""

    first = " ".join(tokens[:split_idx]).rstrip()
    rest = " ".join(tokens[split_idx:]).lstrip()
    return first, rest

def safe_filename(name_short: str) -> str:
    return name_short.replace(" ", "").strip()


def download_bibel_json(force: bool = False) -> Path:
    """Lädt bibel.json nach build/bibel.json herunter, falls nicht vorhanden."""
    BUILD_DIR.mkdir(exist_ok=True)
    if BIBEL_JSON.exists() and not force:
        print(f"Nutze vorhandene {BIBEL_JSON}")
        return BIBEL_JSON

    print(f"Lade {BIBEL_URL} nach {BIBEL_JSON}...")
    try:
        req = urllib.request.Request(
            BIBEL_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            BIBEL_JSON.write_bytes(resp.read())
    except Exception:
        subprocess.run(["curl", "-fsSL", BIBEL_URL, "-o",
                       str(BIBEL_JSON)], check=True)
    return BIBEL_JSON

def load_colbreaks() -> dict[tuple[str, int, int], list[dict]]:
    """Lädt manuelle Spaltenumbrüche aus colbreaks.json."""
    if not COLBREAKS_JSON.exists():
        return {}
    entries = json.loads(COLBREAKS_JSON.read_text(encoding="utf-8"))
    by_verse: dict[tuple[str, int, int], list[dict]] = {}
    for entry in entries:
        if not entry.get("before"):
            continue
        key = (entry["book"], int(entry["chapter"]), int(entry["verse"]))
        by_verse.setdefault(key, []).append(entry)
    return by_verse


def _parse_verse_ref(ref: str) -> tuple[str, int, int] | None:
    """Parst z. B. '1. Mo 4,9' oder 'Mt 4,9' -> ('1.Mo', 4, 9)."""
    ref = ref.strip()
    if not ref:
        return None
    # Erkennt optional führende Zahl mit Punkt ("1. Mo"), Buchnamen, Kapitel, Vers
    m = re.fullmatch(r"((?:\d\.\s*)?[A-Za-zÄÖÜäöü]+)\s+(\d+)[,:](\d+)", ref)
    if not m:
        print(f"  [WARNUNG] Konnte Versreferenz nicht parsen: {ref!r}")
        return None
    book = m.group(1).replace(" ", "")
    return (book, int(m.group(2)), int(m.group(3)))


def _parse_verse_list(raw) -> set[tuple[str, int, int]] | None:
    """Akzeptiert String ('Mt 4,9; Lk 4,7') oder Liste (['Mt 4,9', 'Lk 4,7'])."""
    if not raw:
        return None
    items = raw.split(";") if isinstance(raw, str) else raw
    result = set()
    for item in items:
        parsed = _parse_verse_ref(str(item))
        if parsed:
            result.add(parsed)
    return result


def load_glossar_rules() -> list[dict]:
    """Lädt alle Einträge aus glossar.json mit mark=true als einzelne Regeln."""
    if not GLOSSAR_JSON.exists():
        return []
    entries = json.loads(GLOSSAR_JSON.read_text(encoding="utf-8"))
    rules = []
    for entry in entries:
        if not entry.get("mark") or not entry.get("patterns"):
            continue

        is_regex = bool(entry.get("regex", False))
        if is_regex:
            # Echte Regex-Patterns einzeln kompilieren (z. B. für getrennte Verben)
            compiled = [re.compile(p) for p in entry["patterns"]]
        else:
            # Standardfall: Wortliste wie bisher, längere zuerst
            unique_words = sorted(set(entry["patterns"]), key=len, reverse=True)
            pattern = "|".join(re.escape(w) for w in unique_words)
            compiled = [re.compile(rf"\b({pattern})\b")]

        rules.append({
            "regexes": compiled,
            "is_regex": is_regex,
            "include": _parse_verse_list(entry.get("include_verses")),
            "exclude": _parse_verse_list(entry.get("exclude_verses")),
        })
    return rules


def _mark_word(word: str) -> str:
    """Hängt untrennbar '°' an, falls es noch nicht da steht."""
    return word if word.endswith("\u2060°") else f"{word}\u2060°"


def apply_glossar_marks(
    text: str,
    glossar_rules: list[dict],
    verse_key: tuple[str, int, int],
) -> str:
    """Hängt an Glossarbegriffe untrennbar '°' an, passend zur Versreferenz."""
    if not glossar_rules:
        return text

    # Typst-Befehle schützen, damit in Fußnoten etc. nichts markiert wird
    tokens = []

    def stash(match):
        idx = len(tokens)
        tokens.append(match.group(0))
        return f"\x00GL{idx}\x00"

    protected = re.sub(
        r"#(?:footnote|smallcaps|emph)\[[^\]]*\]|#text\([^)]*\)\[[^\]]*\]",
        stash,
        text,
    )

    for rule in glossar_rules:
        if rule["include"] is not None and verse_key not in rule["include"]:
            continue
        if rule["exclude"] is not None and verse_key in rule["exclude"]:
            continue

        for rx in rule["regexes"]:
            def repl(m, s=protected):
                # Bei getrenntem Verb: 2 Gruppen -> (alles bis zum 'an')(an)
                if m.lastindex == 2:
                    return f"{m.group(1)}{_mark_word(m.group(2))}"
                # Normaler Treffer (ohne Gruppen oder mit 1 Gruppe)
                if s[m.end():m.end() + 2] == "\u2060°":
                    return m.group(0)
                return f"{m.group(0)}\u2060°"

            protected = rx.sub(repl, protected)

    for idx, expr in enumerate(tokens):
        protected = protected.replace(f"\x00GL{idx}\x00", expr)

    return protected
    
    
def load_libertinus_font(size_pt: float = 8.0) -> ImageFont.FreeTypeFont:
    """Lädt Libertinus Serif Regular für exakte Breitenmessungen in Typst-Punkten (pt)."""
    # Gängige Namen/Pfade (Linux, macOS, Windows, lokaler fonts-Ordner)
    candidates = [
        "LibertinusSerif-Regular.otf",
        "LibertinusSerif-Regular.ttf",
        "/usr/share/fonts/opentype/libertinus/LibertinusSerif-Regular.otf",
        "/usr/share/fonts/truetype/libertinus/LibertinusSerif-Regular.ttf",
        "/usr/share/fonts/libertinus/LibertinusSerif-Regular.otf",
        "C:/Windows/Fonts/LibertinusSerif-Regular.otf",
        "C:/Windows/Fonts/LibertinusSerif-Regular.ttf",
    ]
    # Zusätzlich im aktuellen Projektverzeichnis nach *Libertinus*Regular* suchen
    for p in Path(".").rglob("*Libertinus*Regular*"):
        if p.suffix.lower() in (".otf", ".ttf"):
            candidates.insert(0, str(p))

    for path in candidates:
        try:
            # In Pillow entspricht size=pt bei 72 DPI genau 1pt
            return ImageFont.truetype(path, size=int(round(size_pt * 10)))
        except OSError:
            continue

    raise FileNotFoundError(
        "Konnte 'LibertinusSerif-Regular.otf/.ttf' nicht finden. "
        "Bitte Pfad in load_libertinus_font() direkt angeben."
    )

# Einmalig beim Start laden (10x skaliert für höhere Subpixel-Genauigkeit)
_FONT_SCALE = 10.0
try:
    MEASURE_FONT = load_libertinus_font(8.0)
except FileNotFoundError:
    MEASURE_FONT = None
    
    
def convert_json_to_typst(json_path: Path) -> None:
    """Wandelt build/bibel.json in build/at/*.typ und build/nt/*.typ um."""
    AT_DIR.mkdir(parents=True, exist_ok=True)
    NT_DIR.mkdir(parents=True, exist_ok=True)

    colbreaks = load_colbreaks()
    glossar_rules = load_glossar_rules()
    
    data = json.loads(json_path.read_text(encoding="utf-8"))
    data.sort(key=lambda x: (int(x["book_no"]), int(
        x["chapter_no"]), int(x["verse_no"])))

    books: dict[int, list[dict]] = {}
    for item in data:
        b_no = int(item["book_no"])
        books.setdefault(b_no, []).append(item)

    print("Erzeuge Typst-Dateien in build/at/ und build/nt/...")
    for b_no, items in books.items():
        first = items[0]
        raw_short = first["name_short"]
        header_title = first["name_long"]
        stem = safe_filename(raw_short)
        meta = BOOK_NAMES.get(stem, {"title": header_title, "abbr": raw_short})
        title = meta["title"]
        abbr = meta["abbr"]

        out_dir = AT_DIR if b_no < 40 else NT_DIR
        out_file = out_dir / f"{stem}.typ"

        chapters: dict[int, list[dict]] = {}
        for item in items:
            c_no = int(item["chapter_no"])
            chapters.setdefault(c_no, []).append(item)

        is_psalm = stem == "Ps"
        is_single_chapter = stem in SINGLE_CHAPTER_BOOKS

        lines = [
            '#import "../../elberfelder.typ": book, kap, psalm, psalmbook, verse, vp, sep, cb',
            "",
            f'#book("{title}", header-title: "{header_title}", abbr: "{abbr}")',
            "",
        ]

        for c_no, chap_items in chapters.items():
            chap_parts = []
            prev_verse_no = 0
            next_is_paragraph = False

            for idx, item in enumerate(chap_items):
                v_no = int(item["verse_no"])
                text, ends_with_br = convert_verse_html(item["text"])
                text = apply_glossar_marks(text, glossar_rules, (stem, c_no, v_no))

                # Manuelle Spaltenumbrüche aus colbreaks.json anwenden
                prefix_colbreak = ""
                for cb in colbreaks.get((stem, c_no, v_no), []):
                    if cb.get("before") == "^chapter":
                        continue
                    default_cmd = "#cb()#h(.9em)" if (is_psalm or is_single_chapter) else "#cb()"
                    cmd = cb.get("cmd", default_cmd)
                    pattern = cb["before"]

                    if pattern == "^":
                        # Vor dem gesamten Vers (also VOR #vp() / Versnummer) umbrechen
                        prefix_colbreak += cmd if cmd.endswith("\n") else f"{cmd}\n"
                        continue

                    new_text, count = re.subn(
                        f"({pattern})",
                        f"{cmd}\\1",
                        text,
                        count=1,
                    )
                    if count == 0:
                        print(f"  [WARNUNG] colbreak-Muster nicht gefunden in {stem} {c_no},{v_no}: {pattern!r}")
                    text = new_text

                if idx == 0:
                    # Erster Vers: bei Psalmen und ein-kapiteligen Büchern explizit #vp(num: ...)
                    if is_psalm or is_single_chapter or v_no != 1:
                        chap_parts.append(f"{prefix_colbreak}#vp(num: {v_no}) {text}")
                    else:
                        chap_parts.append(f"{prefix_colbreak}{text}")
                else:
                    is_gap = v_no != prev_verse_no + 1
                    is_psalm_sep = is_psalm and (
                        (c_no == 119 and (v_no - 1) % 8 == 0)
                        or (c_no, v_no) in PSALM_SEP_VERSES
                    )

                    if is_psalm_sep:
                        # Psalm 119 (alle 8 Verse) sowie Doxologien -> #sep() + #vp()
                        chap_parts.append(
                            f"\n\n#sep()\n{prefix_colbreak}#vp(num: {v_no}) {text}")
                    elif next_is_paragraph or is_gap:
                        if is_gap:
                            chap_parts.append(f"\n\n{prefix_colbreak}#vp(num: {v_no}) {text}")
                        else:
                            chap_parts.append(f"\n\n{prefix_colbreak}#vp() {text}")
                    else:
                        chap_parts.append(f" {prefix_colbreak}|{text.lstrip()}")

                prev_verse_no = v_no
                next_is_paragraph = ends_with_br
            
            chap_prefix = ""
            # Prüfen, ob vor der gesamten Überschrift (#psalm / #kap) umbrochen werden soll
            for cb in colbreaks.get((stem, c_no, 1), []):
                if cb.get("before") == "^chapter":
                    cmd = cb.get("cmd", "#cb()")
                    chap_prefix += cmd if cmd.endswith("\n") else f"{cmd}\n"

            chap_body = "".join(chap_parts).strip()
            if is_psalm:
                if c_no in PSALM_BOOKS:
                    lines.append(f'{chap_prefix}#psalmbook("{PSALM_BOOKS[c_no]}")')
                    lines.append(f"#psalm({c_no})")
                else:
                    lines.append(f"{chap_prefix}#psalm({c_no})")
                lines.append(chap_body)
            elif is_single_chapter:
                lines.append(f"{chap_prefix}{chap_body}")
            elif c_no >= 10:
                first, rest = split_first_two_lines(chap_body)
                if rest:
                    is_para_end = rest.lstrip().startswith("#vp(")
                    opt = ", justify-last: false" if is_para_end else ""
                    lines.append(f"{chap_prefix}#kap({c_no}, rest: [{rest}]{opt})[{first}]")
                else:
                    lines.append(f"{chap_prefix}#kap({c_no})[{chap_body}]")
            else:
                lines.append(f"{chap_prefix}#kap({c_no})[{chap_body}]")
            lines.append("")

        out_file.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def parse_book_meta(typ_path: Path) -> tuple[str, str | None]:
    content = typ_path.read_text(encoding="utf-8")
    m = BOOK_RE.search(content)
    if not m:
        raise ValueError(f"Kein #book(...) in {typ_path} gefunden!")
    title = m.group(1)
    abbr_match = ABBR_RE.search(m.group("rest"))
    abbr = abbr_match.group(1) if abbr_match else None
    return title, abbr


def compile_typ(
    typ_path: str,
    out_pdf: Path,
    start_page: int | None = None,
    widmung: str = "",
) -> int:
    cmd = ["typst", "compile"]
    if start_page is not None:
        cmd += ["--input", f"start_page={start_page}"]
    if widmung:
        cmd += ["--input", f"widmung={widmung}"]
    cmd += [typ_path, str(out_pdf)]
    subprocess.run(cmd, check=True)
    return len(PdfReader(out_pdf).pages)


def compile_book(typ_path: Path, out_pdf: Path, start_page: int, title: str) -> int:
    wrapper_path = BUILD_DIR / "_render.typ"
    rel_from_build = typ_path.relative_to(BUILD_DIR).as_posix()
    wrapper_content = (
        '#import "../elberfelder.typ": elberfelder\n'
        '#show: elberfelder\n'
        f'#include "{rel_from_build}"\n'
    )
    wrapper_path.write_text(wrapper_content, encoding="utf-8")

    cmd = [
        "typst", "compile",
        "--root", ".",
        "--input", f"start_page={start_page}",
        "--input", f"book_title={title}",
        str(wrapper_path), str(out_pdf),
    ]
    subprocess.run(cmd, check=True)
    return len(PdfReader(out_pdf).pages)


def main():
    parser = argparse.ArgumentParser(
        description="Vollautomatischer Build der Elberfelder Bibel.")
    parser.add_argument("book", nargs="?",
                        help="Optional: Einzelnes Buch (z. B. 1.Mo oder Ps)")
    parser.add_argument("--start-page", type=int, default=1,
                        help="Startseite für den Einzel-Build")
    parser.add_argument("--force-download", action="store_true",
                        help="bibel.json neu herunterladen")
    parser.add_argument("--skip-convert", action="store_true",
                        help="Bestehende build/at & build/nt nutzen")
    parser.add_argument("--widmung", type=str, default="",
                        help="Optionaler Text für eine personalisierte Widmung auf Seite 2 des Vorworts")
    args = parser.parse_args()

    json_path = download_bibel_json(force=args.force_download)
    if not args.skip_convert:
        convert_json_to_typst(json_path)

    at_paths = [AT_DIR / f"{s}.typ" for s in AT_STEMS]
    nt_paths = [NT_DIR / f"{s}.typ" for s in NT_STEMS]

    # --- Einzelnes Buch kompilieren ---
    if args.book:
        all_paths = at_paths + nt_paths
        target = next(
            (p for p in all_paths if p.stem == args.book or p.name ==
             args.book or str(p) == args.book),
            None,
        )
        if not target or not target.exists():
            raise FileNotFoundError(f"Buch '{args.book}' nicht gefunden!")
        title, _ = parse_book_meta(target)
        out_pdf = BUILD_DIR / f"{target.stem}.pdf"
        print(f"Kompiliere Einzelbuch: {
              title} ({target}) ab Seite {args.start_page}...")
        n_pages = compile_book(
            target, out_pdf, start_page=args.start_page, title=title)
        print(f"Fertig! {out_pdf} ({n_pages} Seiten)")
        return

    # --- Komplette Bibel kompilieren ---
    toc_entries = []

    print("Kompiliere vorwort.typ...")
    vorwort_pdf = BUILD_DIR / "vorwort.pdf"
    compile_typ("vorwort.typ", vorwort_pdf, widmung=args.widmung)

    print("Kompiliere at.typ...")
    at_title_pdf = BUILD_DIR / "at.pdf"
    compile_typ("at.typ", at_title_pdf)

    current_page = 1
    at_pdfs = []
    for path in at_paths:
        title, abbr = parse_book_meta(path)
        out_pdf = BUILD_DIR / f"at_{path.stem}.pdf"
        print(f"  [AT] {title} ab Seite {current_page}...")
        n_pages = compile_book(
            path, out_pdf, start_page=current_page, title=title)
        toc_entries.append({"level": 2, "testament": "AT",
                           "title": title.replace("\u2060°", "").replace("°", ""), "abbr": abbr, "page": current_page})
        at_pdfs.append((title, out_pdf))
        current_page += n_pages

    print(f"Kompiliere nt.typ ab Seite {current_page}...")
    nt_title_pdf = BUILD_DIR / "nt.pdf"
    nt_title_pages = compile_typ(
        "nt.typ", nt_title_pdf, start_page=current_page)
    current_page += nt_title_pages

    nt_pdfs = []
    for path in nt_paths:
        title, abbr = parse_book_meta(path)
        out_pdf = BUILD_DIR / f"nt_{path.stem}.pdf"
        print(f"  [NT] {title} ab Seite {current_page}...")
        n_pages = compile_book(
            path, out_pdf, start_page=current_page, title=title)
        toc_entries.append({"level": 2, "testament": "NT",
                           "title": title, "abbr": abbr, "page": current_page})
        nt_pdfs.append((title, out_pdf))
        current_page += n_pages
# --- Anhang kompilieren & Überschriften samt Seitenzahl auslesen ---
    print(f"Kompiliere anhang.typ ab Seite {current_page}...")
    anhang_pdf = BUILD_DIR / "anhang.pdf"
    anhang_pages = compile_typ("anhang.typ", anhang_pdf, start_page=current_page)

    # Überschriften-Positionen per typst query ermitteln
    query_cmd = [
        "typst", "query",
        "--input", f"start_page={current_page}",
        "anhang.typ", "<anhang-entry>",
    ]
    res = subprocess.run(query_cmd, capture_output=True, text=True, check=True)
    anhang_headings = json.loads(res.stdout)

    toc_entries.append({
        "level": 1,
        "testament": "ANHANG",
        "title": "Anhang",
        "abbr": None,
        "page": current_page,
    })

    anhang_bookmarks = []
    for h in anhang_headings:
        title = h["value"]["title"]
        rel_page = int(h["value"]["page"])
        printed_page = current_page + rel_page - 1
        toc_entries.append({
            "level": 2,
            "testament": "ANHANG",
            "title": title,
            "abbr": None,
            "page": printed_page,
        })
        anhang_bookmarks.append((title, rel_page - 1))

    current_page += anhang_pages
    
    TOC_JSON.write_text(json.dumps(
        toc_entries, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Kompiliere toc.typ...")
    toc_pdf = BUILD_DIR / "toc.pdf"
    compile_typ("toc.typ", toc_pdf)

    print("Füge PDFs zusammen...")
    writer = PdfWriter()
    writer.append(str(vorwort_pdf))
    writer.append(str(toc_pdf))

    at_outline = writer.add_outline_item(title="Altes Testament", page_number=len(writer.pages))
    writer.append(str(at_title_pdf))
    for title, pdf_path in at_pdfs:
        idx = len(writer.pages)
        writer.append(str(pdf_path))
        writer.add_outline_item(title=title.replace("\u2060°", "").replace("°", ""), page_number=idx, parent=at_outline)

    nt_idx = len(writer.pages)
    writer.append(str(nt_title_pdf))
    # Wenn eine leere Seite vor "Das Neue Testament" eingefügt wurde (nt_title_pages == 2),
    # soll das Lesezeichen direkt auf die Titelseite zeigen und nicht auf die Leerseite.
    nt_bookmark_offset = 1 if nt_title_pages > 2 else 0
    nt_outline = writer.add_outline_item(
        title="Neues Testament",
        page_number=nt_idx + nt_bookmark_offset,
    )
    for title, pdf_path in nt_pdfs:
        idx = len(writer.pages)
        writer.append(str(pdf_path))
        writer.add_outline_item(title=title, page_number=idx, parent=nt_outline)
        
    anhang_start_idx = len(writer.pages)
    anhang_outline = writer.add_outline_item(title="Anhang", page_number=anhang_start_idx)
    writer.append(str(anhang_pdf))
    for title, rel_idx in anhang_bookmarks:
        writer.add_outline_item(title=title, page_number=anhang_start_idx + rel_idx, parent=anhang_outline)
        
    out_all = "bibel_komplett.pdf"
    with open(out_all, "wb") as f:
        writer.write(f)

    print(f"Fertig! {out_all} hat insgesamt {len(writer.pages)
                                             } Seiten (letzte Bibel-Seite: {current_page - 1}).")


if __name__ == "__main__":
    main()
