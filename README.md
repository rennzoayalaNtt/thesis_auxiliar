# Agente de investigación académica

Skills and subagents that support a law thesis (UPN, Peru): Socratic scoping, staged research, source download and grounded drafting over a local OCR + RAG index. Works in Claude Code (`.claude/`, also readable by aXet.code) and Antigravity (`.agents/`, run `agy` at the repo root; context in `GEMINI.md`). Keep both copies in sync.

```
.claude/ and .agents/
  skills/
    research/                     /research <topic>: scoping -> deep research -> downloads -> key findings
    research-socratic-scoping/    Socratic dialogue -> confirmed Research Brief (used by /research)
    fetch-sources/                reading list -> files in sources/raw/ + sources/LEER-PRIMERO.md for manual ones
    thesis-writer/                grounded drafting, edits your working .docx as tracked changes
    docx/                         vendored Anthropic skill: edits the .docx (tracked changes)
  agents/
    literature-researcher.md      1. Discover and rank sources (records url / file_url)
    research-assistant.md         2. Screen, extract, cite, flag gaps
    background-researcher.md      3. Parallel adjacent-topic briefings
    review-builder.md             4. Thematic review and gap analysis
    source-checker.md             Audits a draft against the pages it cites
tools/src.py                      Deterministic helpers: fetch, text, search, verify (see Tools)
docs/Plantilla_Tesis.docx         Word thesis template (+ your working thesis, git-ignored)
sources/raw/                      Documents (downloaded or saved by hand); sources/rag.db is the generated index
research/, thesis/                Agent outputs and drafts (git-ignored)
```

## Flow

1. `/research <topic>`: answer the scoping questions and confirm the Research Brief (`research/brief.md`). The agent runs the deep research (`research/01-reading-list.md`), downloads what it can into `sources/raw/` (`research/02-downloads.md`), and writes `research/02-key-findings.md` (main points and why each file was fetched). Anything it could not download is listed in `sources/LEER-PRIMERO.md` with the exact file name to save it as.
2. Manual step: download the files listed in `sources/LEER-PRIMERO.md` into `sources/raw/`. No processing step: the first `search` indexes everything (OCR for scans when the model is installed).
3. `/thesis-writer redactar 1.1`: drafts following `docs/Plantilla_Tesis.docx`, retrieving passages with `tools/src.py search` and citing them as `[src: archivo.pdf#pN]`. `tools/src.py verify` checks every tag and quotation against the page, and the `source-checker` subagent audits the draft before delivery. If your working thesis `.docx` is in `docs/`, the verified section is written into it as tracked changes (backup in `thesis/backup/`) with the `docx` skill. That skill is Anthropic's official one (Apache 2.0), copied unmodified; see its `SOURCE.md`.

Subagents cannot ask you questions, so dialogue happens in the main session and missing info is relayed back.

## Tools

`tools/src.py` replaces ad hoc scripts. Needs Python 3.12+ and `pip install -r requirements.txt` (installs the sibling `ocr_rag_agentic_system`). Run from the repo root (`python3` on macOS/Linux):

```
python tools/src.py fetch <url|alicia:RECORD_ID> <name>   download a PDF to sources/raw/<name>.pdf (validated, never overwrites)
python tools/src.py text <file> [from] [to]               print text with [[p.N]] page markers
python tools/src.py search "<question>" [k]               index sources/raw/ (incremental) and print the best passages as [file#pN]
python tools/src.py verify <draft.md>                     check each [src: file#pN] exists and each quotation is literal on that page
```

Optional models (not versioned, in `models/`): OCR for scans (`lit models pull ocria-nano` with `LITEPARSE_MODEL_DIR=models/liteparse`) and an ONNX `multilingual-e5-small` in `models/multilingual-e5-small` for semantic search (otherwise keyword search only).

## Status

- `search` and `verify` were tested on a text-layer PDF; `fetch` was tested earlier. OCR on scanned PDFs and the `/research` command are untested. Source documents are excluded from version control.
- `thesis-writer` limits each section to up to 8 source files, records the scope in the draft, and `source-checker` rejects out-of-scope citations.

## Another PC

Clone the repo and open Claude Code (or `agy`) in it. The skills call `tools/src.py`, so work inside the repo rather than copying skills to `~/.claude/`. Files under `sources/` are intentionally git-ignored and excluded from version control.

## Limits

- Sources are verified via web access only (no Westlaw, Lexis or Scopus). Check the current validity of legal authorities with a citator yourself.
- `fetch` never bypasses anti-bot pages (Anubis, captchas, logins); those files are manual.
- References come from the reading list, which the research agent filled in from web pages; confirm them before they go into the thesis.
- `verify` proves a quotation matches normalized text on the tagged page, not that it supports your claim. For scans it matches the OCR text, not the page image, so spot-check those quotes. It uses PDF pages, which can differ from the printed ones. A quote that crosses a page break fails; use a continuous text copy (`.md`) of that file for such norms.
- The checker compares drafts to the extracted page text.
