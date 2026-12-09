# Agente de investigación académica

Skills and subagents that support a law thesis (UPN, Peru): Socratic scoping, staged research, source download, source cards and grounded drafting. Works in Claude Code (`.claude/`, also readable by aXet.code) and Antigravity (`.agents/`, run `agy` at the repo root; context in `GEMINI.md`). Keep both copies in sync.

```
.claude/ and .agents/
  skills/
    research-socratic-scoping/   Socratic dialogue -> confirmed Research Brief -> delegation
    fetch-sources/               reading list -> files downloaded to sources/raw/
    process-sources/             raw documents -> source cards
    thesis-writer/               grounded drafting from the cards
    docx/                        vendored Anthropic skill: edits the .docx (tracked changes)
  agents/
    literature-researcher.md     1. Discover and rank sources (records url / file_url)
    research-assistant.md        2. Screen, extract, cite, flag gaps
    background-researcher.md     3. Parallel adjacent-topic briefings
    review-builder.md            4. Thematic review and gap analysis
    source-processor.md          One raw document -> one source card
    source-checker.md            Audits a draft against the cards
tools/src.py                     Deterministic helpers: fetch, text, verify (see Tools)
docs/                            Word thesis template (+ your working thesis, git-ignored)
(The `/sources/` directory is local-only and git-ignored.)
research/, thesis/               Agent outputs and drafts (git-ignored)
```

## Flow

1. `/research-socratic-scoping <topic>`: answer the scoping questions (jurisdiction, dates, languages, source types) and confirm the Research Brief (`research/brief.md`). The main session delegates stage by stage and writes `research/01-reading-list.md`.
2. `/fetch-sources` (default: items scored 4-5; `min-score 3`, `all` or item numbers override): downloads PDFs (or saves web-page texts as `.md`) into `sources/raw/`, validates them and writes `research/02-downloads.md`.
3. Manual step: anything listed as `failed` there (closed access, anti-bot pages) you download by hand into `sources/raw/` with the suggested name.
4. `/process-sources`: one `source-processor` subagent per file writes a card to `sources/processed/` (APA reference, summary, 8-15 verbatim extracts with locators) and updates `_index.md`. It does not convert the whole document to markdown. Scanned PDFs are reported, not carded. The main session then runs `verify` on every card and records `literal: true` in the index; only cards with `processed`, `verified: true` and `literal: true` are citable.
5. `/thesis-writer redactar 1.1`: drafts following the template `.docx` in `docs/` (if several `.docx` exist it asks which is the template and which is your working thesis), citing only `verified: true` + `literal: true` cards with `[src: id#E#]` tags. The `source-checker` subagent audits every draft before delivery; `/thesis-writer verificar thesis/1.1.md` re-checks. If you have a working thesis `.docx` in `docs/`, the verified section is written into it as tracked changes (backup in `thesis/backup/`) with the `docx` skill, in both Claude Code and Antigravity. That skill is Anthropic's official one (Apache 2.0), copied unmodified into `.claude/skills/docx/` and `.agents/skills/docx/`; see its `SOURCE.md`. Its Python dependencies are in `requirements.txt`; LibreOffice and pandoc are optional.

Subagents cannot ask you questions, so dialogue happens in the main session and missing info is relayed back.

## Tools

`tools/src.py` replaces ad hoc scripts. Needs Python 3 and `pip install -r requirements.txt`. Run from the repo root (`python3` on macOS/Linux):

```
python tools/src.py fetch <url|alicia:RECORD_ID> <name>   download a PDF to sources/raw/<name>.pdf (validated, never overwrites)
python tools/src.py text <file> [from] [to]               print text with [[p.N]] page markers
python tools/src.py verify <card.md>                      check each extract is literal in the card's raw file
```

## Status

- `fetch-sources`, `fetch` and `verify` were tested locally. Source documents and processed cards are excluded from version control.
- `thesis-writer` limits each section to up to 8 confirmed source cards, records the scope in the draft, and `source-checker` rejects out-of-scope citations.

## Another PC

Clone the repo and open Claude Code (or `agy`) in it. The skills call `tools/src.py`, so work inside the repo rather than copying skills to `~/.claude/`. Files under `sources/` are intentionally git-ignored and excluded from version control.

## Limits

- Sources are verified via web access only (no Westlaw, Lexis or Scopus). Check the current validity of legal authorities with a citator yourself.
- `fetch` never bypasses anti-bot pages (Anubis, captchas, logins); those files are manual.
- `verify` proves an extract matches normalized text in the raw file, not that it supports your claim. Source documents and cards are local-only and must be supplied before processing or verification. It reports the PDF page, which can differ from the printed one. A quote that crosses a page break fails; use a continuous text copy (`.md`) of that raw file for such norms.
- The checker compares drafts to the cards.
