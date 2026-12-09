"""Helpers deterministas para el flujo de sources/ (ejecutar con python o python3, requiere pypdf para PDF).

  python tools/src.py fetch <url|alicia:ID_REGISTRO> <nombre>   descarga un PDF a sources/raw/<nombre>.pdf
  python tools/src.py text <archivo> [desde] [hasta]             imprime el texto con marcadores [[p.N]]
  python tools/src.py verify <ficha.md>                          comprueba que cada extracto es literal en el raw de la ficha
"""
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "sources" / "raw"
UA = {"User-Agent": "Mozilla/5.0"}
SKIP = re.compile(r"autoriz|turnitin|acta|similitud|reporte|informe|licen", re.I)
CHARS = str.maketrans({"“": '"', "”": '"', "„": '"', "‘": "'", "’": "'", "‐": "-", "‑": "-", "­": None})


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def alicia_pdf(record):
    page = get(f"https://alicia.concytec.gob.pe/vufind/Record/{record}/Details").decode("utf8", "ignore")
    page = page[page.find("ORIGINAL"):]
    pat = r"([^<>\n]+?\.pdf)\1[^<>\n]*?application/pdf\d+(https?://[^/\s]+)/(?:backend/api/core/)?bitstreams/([0-9a-f-]{36})/"
    for name, host, uuid in re.findall(pat, page):
        if not SKIP.search(name):
            return f"{host}/backend/api/core/bitstreams/{uuid}/content"
    sys.exit(f"FAILED: ALICIA {record} no lista un PDF principal (acceso cerrado o embargado)")


def fetch(src, name):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        sys.exit("FAILED: nombre inválido; usa minúsculas, números y guiones")
    RAW.mkdir(parents=True, exist_ok=True)
    target = RAW / f"{name}.pdf"
    if list(RAW.glob(f"{name}.*")):
        return print(f"exists: {name}")
    url = alicia_pdf(src[7:]) if src.startswith("alicia:") else src
    data = get(url)
    if data[:4] != b"%PDF" or len(data) < 5000:
        sys.exit(f"FAILED {name}: no es un PDF ({len(data)} bytes, empieza {data[:60]!r}); anti-bot, login o acceso cerrado: descargar a mano")
    try:
        with target.open("xb") as output:
            output.write(data)
    except FileExistsError:
        return print(f"exists: {name}")
    print(f"OK {name}.pdf {len(data)} bytes <- {url}")


def pages(path):
    path = Path(path)
    if path.suffix.lower() not in {".pdf", ".txt", ".md"}:
        sys.exit(f"FAILED: formato no verificable: {path.suffix}")
    if path.suffix.lower() != ".pdf":
        return [path.read_text(encoding="utf-8")]
    try:
        from pypdf import PdfReader
    except ImportError:
        sys.exit("falta pypdf: pip install pypdf")
    return [p.extract_text() or "" for p in PdfReader(path).pages]


def text(path, a=1, b=10**9):
    for i, t in enumerate(pages(path), 1):
        if int(a) <= i <= int(b):
            print(f"[[p.{i}]]\n{t}")


def normalize(s):
    s = unicodedata.normalize("NFKC", s).translate(CHARS)
    return re.sub(r"\s+", " ", s).strip()


def verify(card_path):
    card = Path(card_path).read_text(encoding="utf-8")
    raw_match = re.search(r"(?m)^raw:\s*(\S+)", card)
    if not raw_match:
        sys.exit("FAILED: falta raw en la ficha")
    raw_name = Path(raw_match.group(1))
    if raw_name.name != raw_match.group(1) or raw_name.is_absolute():
        sys.exit("FAILED: raw debe ser un nombre de archivo dentro de sources/raw")
    pgs = [normalize(p) for p in pages(RAW / raw_name)]
    extracts = re.search(r"(?ms)^# Extractos\s*\n(.*?)(?=^# |\Z)", card)
    if not extracts:
        sys.exit("FAILED: la ficha no tiene extractos")
    section_body = extracts.group(1)
    headings = list(re.finditer(r"(?m)^## ([^\n]*)$", section_body))
    if not headings:
        sys.exit("FAILED: la ficha no tiene extractos")
    sections = []
    for i, heading in enumerate(headings):
        end = headings[i + 1].start() if i + 1 < len(headings) else len(section_body)
        match = re.fullmatch(r"(E\d+)(?:\s+.*)?", heading.group(1))
        sections.append((match.group(1) if match else heading.group(1), section_body[heading.end():end], bool(match)))
    bad = 0
    for section_id, section_body, valid_heading in sections:
        lines = section_body.splitlines()
        quote_lines = [re.sub(r"^>\s?", "", line) for line in lines if line.startswith(">")]
        first_quote = next((i for i, line in enumerate(lines) if line.startswith(">")), len(lines))
        last_quote = max((i for i, line in enumerate(lines) if line.startswith(">")), default=-1)
        if not valid_heading or not quote_lines or any(line.strip() for line in lines if not line.startswith(">")) or any(not line.strip() for line in lines[first_quote:last_quote + 1]):
            bad += 1
            print(f"{section_id} NO LITERAL (extracto vacío o formato inválido)")
            continue
        quote = "\n".join(quote_lines).strip()
        if len(quote) >= 2 and quote[0] == quote[-1] == '"':
            quote = quote[1:-1]
        needle = normalize(quote)
        hit = [i for i, page in enumerate(pgs, 1) if needle and re.search(rf"(?<!\w){re.escape(needle)}(?!\w)", page)]
        if hit:
            print(f"{section_id} ok (raw p.{hit[0]})")
        else:
            bad += 1
            print(f"{section_id} NO LITERAL (alterado, o cruza un salto de página): {quote[:70]}")
    print(f"{len(sections) - bad}/{len(sections)} ok")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, *a = sys.argv[1:] or ["-h"]
    try:
        if cmd == "fetch" and len(a) == 2:
            fetch(*a)
        elif cmd == "text" and 1 <= len(a) <= 3:
            text(*a)
        elif cmd == "verify" and len(a) == 1:
            verify(*a)
        else:
            sys.exit(__doc__)
    except Exception as e:
        sys.exit(f"FAILED: {type(e).__name__}: {e}")
