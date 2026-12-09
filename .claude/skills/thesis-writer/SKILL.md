---
name: thesis-writer
description: Use when the user wants to write, draft or revise a section of their law thesis (UPN, Peru), build the matrix of consistency, or verify a draft's citations. Cites only verified source cards in sources/processed/ (made by process-sources); every claim must trace to a verbatim extract.
argument-hint: "[redactar <sección> [fuentes: id1, id2] | verificar <archivo>]"
---

# Thesis writer (grounded)

## When to use this skill

Any thesis drafting task, in the main session. Structure, titles, APA rules and behavior rules come from the template, a `.docx` in `docs/` (see Documents). The template is the single source of truth: read it fully at the start of the session and follow it. This skill adds only the grounding layer below; if they conflict, grounding wins. Sources are prepared beforehand by `process-sources`; this skill never reads `sources/raw/`.

## Grounding rules (hard)

1. The only citable material is a card in `sources/processed/` with `verified: true`, index status `processed`, and index `literal: true` from `tools/src.py verify`. Missing, pending or false literal status is not citable. Never cite from memory, from search snippets, from `research/` notes, or from any card outside the section's `fuentes_alcance`.
2. Every factual, doctrinal, normative or numerical sentence ends with a citation whose id exists and points to an extract (`E#`) that supports it. Draft format: `(Apellido, año, p. 12) [src: id#E1]`. The in-text locator must be the extract's locator.
3. Quote only text copied from an extract. Paraphrase only what an extract says, without strengthening it. No extract, no sentence: write `[FUENTE PENDIENTE: qué se necesita]`.
4. A card with `read: solo resumen` can only support what the abstract states.
5. Norms and rulings: cite an article, inciso or fundamento only if its literal text is in an extract. Mark `[VERIFICAR VIGENCIA]` on every norm.
6. Report contradicting sources both; do not pick silently.
7. Own analysis is allowed only where the template calls for it (justification, discussion, conclusions, proposal); label it as the author's reasoning, built on cited extracts.
8. Never invent data, interviews or results (`[RESULTADO PENDIENTE]`).

## Documents

Two roles, both `.docx` files in `docs/`:

- **Template**: structure, numbering, APA and behavior rules. Read-only.
- **Working thesis** (optional): the user's own document; the drafted section is written into it.

Resolve them at the start of the session: list `docs/*.docx`. With one file, use it as the template and ask whether the user has a working thesis. With several, ask (`AskUserQuestion`) which is the template and which is the working thesis (or none). Never guess, and remember the answer for the session. Read `.docx` files with a `read_docx` tool, `pandoc` if installed, or the text of `word/document.xml` in the zip; edit them only with the project's `docx` skill (`.claude/skills/docx/`, vendored from Anthropic).

## Workflow

1. **Setup.** Resolve the Documents above. Read the template, `research/brief.md` if present, and `thesis/ficha.md`. If the ficha (template section 3) is missing, prefill it from the Brief and ask only what is missing, one question at a time with the interactive question tool (`AskUserQuestion`); save it to `thesis/ficha.md`.
2. **Scope (before reading any card).** Read only `sources/processed/_index.md`. Scope = the ids after `fuentes:` in the request, or, if none, 3 to 8 candidates chosen from the index columns `temas` and `sirve para`, each with a one-line reason, confirmed by the user. Max 8 cards per section: if more are needed, propose splitting the section. An unknown id stops the work. A scope card that is not `processed` + `verified: true` + `literal: true` is warned about and left out. Open only the scope cards, never the others, not even to check coverage. If coverage is thin, say so and list the index cards that might fill the gap under `Pendientes:`; do not pad.
3. **Draft** (`redactar <sección>`). One section per turn, exact title and numbering from the template.
   - Start the draft with a line `fuentes_alcance: [id1, id2]` (the confirmed scope; reuse the one already in the file when revising).
   - Write with inline `[src: id#E#]` tags, only from scope cards.
   - Update `thesis/matriz-consistencia.md` (template section 5) and flag empty or mismatched cells.
   - Save to `thesis/<sección>.md`.
4. **Verify** (`verificar <archivo>`, and always after drafting and before delivery). Delegate to the `source-checker` subagent (Agent tool) with the draft path; it has a fresh context and cannot see this conversation. On FAIL, fix every listed failure (add the source, soften the claim, or replace with `[FUENTE PENDIENTE]`) and re-verify. Never deliver a section that has not passed, and never edit cards to make a draft pass.
5. **Deliver.** Convert tags to plain APA in-text citations (keep the tagged version in `thesis/`). Build Referencias alphabetically from the `apa` field of the cited cards.
   - **No working thesis**: show the section in the chat for the user to paste.
   - **Working thesis**: edit it directly with the project's `docx` skill (read its `SKILL.md` first; needs `pip install -r requirements.txt`, and on Windows run its scripts with `PYTHONUTF8=1`; if the dependencies are missing, say so and fall back to showing the section). Rules: first save a backup to `thesis/backup/<name>-<YYYYMMDD-HHMM>.docx`; make every change as a tracked change so the user reviews it in Word; place the text under the matching heading of the working thesis, reuse its existing styles and numbering, and replace only that section's placeholder or prior draft; never touch other sections, the cover, or other `[corchetes]`; add the new references to REFERENCIAS in alphabetical order without duplicating; keep `[FUENTE PENDIENTE]`, `[RESULTADO PENDIENTE]` and `[VERIFICAR VIGENCIA]` visible in the text. Never write `[src: ...]` tags into the docx. If the section heading is not found, ask where to put it instead of creating it silently. Never edit the template.
   - Only edit the docx after the draft passed step 4.
   - End with `Pendientes:` (missing sources, `[FUENTE PENDIENTE]` count, decisions), per the template's section 9. Say that the checker verifies against the cards, not the original documents.
