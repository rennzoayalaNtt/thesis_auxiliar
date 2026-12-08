# Agente de investigación académica

Skills and subagents that support a law thesis (UPN, Peru): Socratic scoping, staged research, source processing and grounded drafting. Works in Claude Code (`.claude/`, also readable by aXet.code) and Antigravity (`.agents/`, run `agy` at the repo root; context in `GEMINI.md`).

```
.claude/ and .agents/
  skills/
    research-socratic-scoping/   Socratic dialogue -> confirmed Research Brief -> delegation
    process-sources/             raw documents -> source cards
    thesis-writer/               grounded drafting from the cards
  agents/
    literature-researcher.md     1. Discover and rank papers
    research-assistant.md        2. Screen, extract, cite, flag gaps
    background-researcher.md     3. Parallel adjacent-topic briefings
    review-builder.md            4. Thematic review and gap analysis
    source-processor.md          One raw document -> one source card
    source-checker.md            Audits a draft against the cards
document-template/               Thesis structure and Word template
sources/raw/                     Your downloaded documents (git-ignored)
sources/processed/               Source cards (_TEMPLATE.md, _index.md)
research/, thesis/               Agent outputs and drafts (git-ignored)
```

## Flow

1. `/research-socratic-scoping <topic>`: answer the scoping questions (jurisdiction, dates, languages, source types), confirm the Research Brief; the main session delegates stage by stage and writes `research/01-reading-list.md`.
2. Download the documents into `sources/raw/`.
3. `/process-sources`: one `source-processor` subagent per file writes a card to `sources/processed/` (APA reference, verbatim extracts with locators; status in `_index.md`). Scanned PDFs are reported, not carded.
4. `/thesis-writer redactar 1.1`: drafts from `document-template/Estructura_Tesis_Derecho_UPN.md`, citing only `verified: true` cards with `[src: id#E#]` tags. The `source-checker` subagent audits every draft before delivery; `/thesis-writer verificar thesis/1.1.md` re-checks.

Subagents cannot ask you questions, so dialogue happens in the main session and missing info is relayed back.

## Another PC

Clone the repo and open Claude Code (or `agy`) in it. To use Claude everywhere, copy `.claude/skills/*` and `.claude/agents/*` to `~/.claude/`.

## Limits

- Sources are verified via web access only (no Westlaw, Lexis or Scopus). Check the current validity of legal authorities with a citator yourself.
- The checker compares drafts to the cards, not to the original documents. Spot-check extracts for key citations.
