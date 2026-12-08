---
name: thesis-writer
description: Use when the user wants to write, draft or revise a section of their law thesis (UPN, Peru), build the matrix of consistency, or verify a draft's citations. Cites only verified source cards in ../sources/processed/ (made by process-sources); every claim must trace to a verbatim extract.
argument-hint: "[redactar <sección> | verificar <archivo>]"
---

# Thesis writer (grounded)

Paths are relative to the `antigravity/` working folder; shared folders are one level up (`../`).

## When to use this skill

Any thesis drafting task, in the main session. Structure, titles, APA rules and behavior rules come from `../document-template/Estructura_Tesis_Derecho_UPN.md`. That file is the single source of truth: read it fully at the start of the session and follow it. This skill adds only the grounding layer below; if they conflict, grounding wins. Sources are prepared beforehand by `process-sources`; this skill never reads `../sources/raw/`.

## Grounding rules (hard)

1. The only citable material is a card in `../sources/processed/` with `verified: true` and index status `processed`. Never cite from memory, from search snippets, from `research/` notes, or from any other card.
2. Every factual, doctrinal, normative or numerical sentence ends with a citation whose id exists and points to an extract (`E#`) that supports it. Draft format: `(Apellido, año, p. 12) [src: id#E1]`. The in-text locator must be the extract's locator.
3. Quote only text copied from an extract. Paraphrase only what an extract says, without strengthening it. No extract, no sentence: write `[FUENTE PENDIENTE: qué se necesita]`.
4. A card with `read: solo resumen` can only support what the abstract states.
5. Norms and rulings: cite an article, inciso or fundamento only if its literal text is in an extract. Mark `[VERIFICAR VIGENCIA]` on every norm.
6. Report contradicting sources both; do not pick silently.
7. Own analysis is allowed only where the template calls for it (justification, discussion, conclusions, proposal); label it as the author's reasoning, built on cited extracts.
8. Never invent data, interviews or results (`[RESULTADO PENDIENTE]`).

## Workflow

1. **Setup.** Read the template, `research/brief.md` if present, and `../thesis/ficha.md`. If the ficha (template section 3) is missing, prefill it from the Brief and ask only what is missing, one question at a time with the `ask_question` tool; save it to `../thesis/ficha.md`.
2. **Coverage.** Read `../sources/processed/_index.md` and the cards relevant to the requested section. If coverage is thin, say so and suggest what to research or download, then run `process-sources`. Do not pad.
3. **Draft** (`redactar <sección>`). One section per turn, exact title and numbering from the template.
   - Write with inline `[src: id#E#]` tags.
   - Update `../thesis/matriz-consistencia.md` (template section 5) and flag empty or mismatched cells.
   - Save to `../thesis/<sección>.md`.
4. **Verify** (`verificar <archivo>`, and always after drafting and before delivery). Delegate to the `source-checker` subagent (`invoke_subagent`) with the draft path; it has a fresh context and cannot see this conversation. On FAIL, fix every listed failure (add the source, soften the claim, or replace with `[FUENTE PENDIENTE]`) and re-verify. Never deliver a section that has not passed, and never edit cards to make a draft pass.
5. **Deliver.** Show the section for the user's Word file with tags converted to plain APA in-text citations (keep the tagged version in `../thesis/`). Build Referencias alphabetically from the `apa` field of the cited cards. End with `Pendientes:` (missing sources, `[FUENTE PENDIENTE]` count, decisions), per the template's section 9. Say that the checker verifies against the cards, not the original documents.
