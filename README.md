# Agente de investigación académica

One skill plus four subagents for Claude Code (also readable by aXet.code via `.claude`) that support academic and legal-academic research: Socratic scoping, then staged research. They do not write a full thesis.

```
.claude/
  skills/research-socratic-scoping/   Socratic dialogue -> confirmed Research Brief -> delegation
  agents/
    literature-researcher.md          1. Discover and rank papers
    research-assistant.md             2. Screen, extract, cite, flag gaps
    background-researcher.md          3. Parallel adjacent-topic briefings
    review-builder.md                 4. Thematic review and gap analysis
research/                             Agent outputs (git-ignored)
```

## Use

1. Open Claude Code in this folder and run `/research-socratic-scoping <topic>`.
2. Answer the scoping questions (jurisdiction, e.g. Peru-only or worldwide; dates; languages; source types) and confirm the Research Brief.
3. The main session delegates stage by stage; outputs go to `research/`.

Subagents cannot ask you questions, so the dialogue happens in the main session and missing info is relayed back.

## Gemini CLI

`gemini/` is a self-contained port: `cd gemini`, run `gemini`, then use `/research:scope <topic>`, `/research:literature`, `/research:evidence`, `/research:background <question>`, `/research:review`. Context lives in `gemini/GEMINI.md`. Stages run in one session (no subagents); for a parallel background track, open a second terminal in `gemini/`.

## Antigravity CLI

`antigravity/` mirrors the Claude setup: `cd antigravity`, run `agy`, then `/research-socratic-scoping <topic>`. Same skill, same four subagents (`.agents/agents/`, run in parallel via `invoke_subagent`), same `research/` outputs. Context lives in `antigravity/GEMINI.md`. Use `/skills reload` and `/agents` to check they loaded.

## Thesis writer (grounded)

Flow (same in `.claude/` and `antigravity/.agents/`):

1. `/research-socratic-scoping <topic>` finds documents (`research/01-reading-list.md`).
2. You download them into `sources/raw/`.
3. `/process-sources` launches one `source-processor` subagent per file and writes cards to `sources/processed/` (APA reference, verbatim extracts with locators; format in `_TEMPLATE.md`; status in `_index.md`). Scanned PDFs are reported, not carded.
4. `/thesis-writer redactar 1.1` drafts from `document-template/Estructura_Tesis_Derecho_UPN.md`, citing only `verified: true` cards with `[src: id#E#]` tags. The `source-checker` subagent audits every draft before delivery; use `/thesis-writer verificar thesis/1.1.md` to re-check. Drafts go to `thesis/` (git-ignored).

Limit: the checker compares drafts to the cards, not to the original documents. Spot-check extracts yourself for key citations.

## Another PC

Clone the repo and open Claude Code in it. To use everywhere, copy `.claude/skills/*` and `.claude/agents/*` to `~/.claude/`.

## Limits

Sources are verified via web access only (no Westlaw, Lexis or Scopus). For legal topics, check the current validity of authorities with a citator yourself.
