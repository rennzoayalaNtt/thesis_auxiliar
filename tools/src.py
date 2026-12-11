"""Helpers deterministas para el flujo de sources/ (ejecutar con python o python3, requiere ocr_rag para PDF).

  python tools/src.py fetch <url|alicia:ID_REGISTRO> <nombre>   descarga un PDF a sources/raw/<nombre>.pdf
  python tools/src.py text <archivo> [desde] [hasta]             imprime el texto con marcadores [[p.N]]
  python tools/src.py search "<pregunta>" [k]                     indexa sources/raw (OCR si hay modelo) y devuelve pasajes [archivo#pN]
  python tools/src.py verify <borrador.md>                        comprueba cada [src: archivo#pN] y que cada cita textual sea literal en esa página
"""
import re
import sqlite3
import sys
import unicodedata
import urllib.request
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "sources" / "raw"
DB = ROOT / "sources" / "rag.db"
MODELS = ROOT / "models" / "liteparse"
EMB = ROOT / "models" / "multilingual-e5-small"
OCR = (MODELS / "ocria-nano").exists()  # shortcut: without the OCR model only the PDF text layer is read, so scans come back empty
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
        from ocr_rag import parse
    except ImportError:
        sys.exit("falta ocr_rag: pip install -r requirements.txt")
    return [p["text"] for p in parse(path, models_dir=MODELS if OCR else None, plain=True, ocr=OCR)]


def text(path, a=1, b=10**9):
    for i, t in enumerate(pages(path), 1):
        if int(a) <= i <= int(b):
            print(f"[[p.{i}]]\n{t}")


def normalize(s):
    s = unicodedata.normalize("NFKC", s).translate(CHARS)
    return re.sub(r"\s+", " ", s).strip()


def search(question, k=5):
    from ocr_rag import ingest, query

    RAW.mkdir(parents=True, exist_ok=True)
    emb = EMB if EMB.exists() else None
    ingest(RAW, db_path=DB, model_dir=emb, models_dir=MODELS if OCR else None, plain=True, ocr=OCR, prune=True)
    hits = query(question, db_path=DB, k=int(k), model_dir=emb)
    for h in hits:
        print(f"[{h['source']}#p{h['page']}]\n{h['text']}\n")
    if not hits:
        print("sin resultados")
    with closing(sqlite3.connect(DB)) as c:
        empty = [r[0] for r in c.execute("SELECT source FROM files WHERE source NOT IN (SELECT source FROM chunks)")]
    if empty:
        print("SIN TEXTO (escaneado y sin modelo OCR): " + ", ".join(empty))


TAG = re.compile(r"\[src:\s*([^#\]\s]+)#p(\d+)\]")
QUOTE = re.compile(r'["“]([^"“”\n]{20,})["”]\s*(?:\([^)\n]*\)\s*)?\[src:\s*([^#\]\s]+)#p(\d+)\]')


def verify(draft_path):
    draft = Path(draft_path)
    body = draft.read_text(encoding="utf-8")
    cache = {}

    def page(name, n):
        if name not in cache:
            f = RAW / name
            cache[name] = pages(f) if f.parent == RAW and f.is_file() else None
        pgs = cache[name]
        return pgs[n - 1] if pgs and 1 <= n <= len(pgs) else None

    bad, evidence = 0, []
    for name, n in dict.fromkeys(TAG.findall(body)):
        found = page(name, int(n))
        if found is None:
            bad += 1
            print(f"{name}#p{n} NO ENCONTRADO (archivo o página inexistente)")
        else:
            evidence.append(f"## {name}#p{n}\n\n{found}\n")
    quotes = QUOTE.findall(body)
    for quote, name, n in quotes:
        found = page(name, int(n))
        if found is not None and not re.search(rf"(?<!\w){re.escape(normalize(quote))}(?!\w)", normalize(found)):
            bad += 1
            print(f"{name}#p{n} NO LITERAL (alterada, o cruza un salto de página): {quote[:70]}")
    out = draft.with_suffix(".evidence.md")
    out.write_text("\n".join(evidence), encoding="utf-8")
    print(f"{len(evidence)} páginas citadas, {len(quotes)} citas textuales, {bad} fallos; evidencia en {out}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, *a = sys.argv[1:] or ["-h"]
    try:
        if cmd == "fetch" and len(a) == 2:
            fetch(*a)
        elif cmd == "text" and 1 <= len(a) <= 3:
            text(*a)
        elif cmd == "search" and 1 <= len(a) <= 2:
            search(*a)
        elif cmd == "verify" and len(a) == 1:
            verify(*a)
        else:
            sys.exit(__doc__)
    except Exception as e:
        sys.exit(f"FAILED: {type(e).__name__}: {e}")
