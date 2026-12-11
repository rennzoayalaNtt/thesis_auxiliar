---
name: thesis-writer
description: Use when the user wants to write, draft or revise a section of their law thesis (UPN, Peru), build the matrix of consistency, or verify a draft's citations. Cites only passages found in the documents of sources/raw/ through tools/src.py search; every claim must trace to a file and page.
argument-hint: "[redactar <sección> [fuentes: archivo1.pdf, archivo2.pdf] | verificar <archivo>]"
---

# Thesis writer (grounded)

## When to use this skill

Any thesis drafting task, in the main session. Structure, titles, APA rules and behavior rules come from the template, `docs/Plantilla_Tesis.docx` (see Documents). The template is the single source of truth: read it fully at the start of the session and follow it. This skill adds only the grounding layer below; if they conflict, grounding wins. The sources are the documents in `sources/raw/` (downloaded by `research` or saved by hand). Read them only through `python tools/src.py search`, never the whole files.

## Grounding rules (hard)

1. The only citable material is a passage returned by `python tools/src.py search "<question>"` from a file in `sources/raw/`. Never cite from memory, from search snippets of the web, from `research/` notes, or from a file outside the section's `fuentes_alcance`.
2. Every factual, doctrinal, normative or numerical sentence ends with a citation and a tag: `(Apellido, año, p. 12) [src: archivo.pdf#p12]`. The tag page is the PDF page (the `#pN` of the search result). The printed page can differ: use the PDF page in the in-text citation and say so under `Pendientes:`.
3. Quote only text copied from a search result, inside straight or curly quotes, directly followed by its tag. Paraphrase only what the passage says, without strengthening it. No passage, no sentence: write `[FUENTE PENDIENTE: qué se necesita]`.
4. A passage from an abstract can only support what the abstract states. If a search for a claim returns nothing relevant, the claim is `[FUENTE PENDIENTE]`; absence of results never counts as support.
5. Norms and rulings: cite an article, inciso or fundamento only if its literal text is in a returned passage. Mark `[VERIFICAR VIGENCIA]` on every norm.
6. Report contradicting sources both; do not pick silently.
7. Own analysis is allowed only where the template calls for it (justification, discussion, conclusions, proposal); label it as the author's reasoning, built on cited passages.
8. Never invent data, interviews or results (`[RESULTADO PENDIENTE]`).
9. Reference data (authors, year, title, DOI/URL) comes from the entry in `research/01-reading-list.md`, which is not verified against the document. Check it against the first page of the file (`python tools/src.py text <file> 1 1`) when it is visible there, and say under `Pendientes:` which references were not confirmed.

## Documents

Two roles, both `.docx` files in `docs/`:

- **Template**: `docs/Plantilla_Tesis.docx`: structure, numbering, APA and behavior rules. Read-only.
- **Working thesis** (optional): the user's own document; the drafted section is written into it.

Resolve them at the start of the session: list `docs/*.docx`. `Plantilla_Tesis.docx` is the template. If another `.docx` exists, ask (`ask_question`) whether it is the working thesis; if none exists, ask whether the user has one to place in `docs/`. Never guess, and remember the answer for the session. Read `.docx` files with a `read_docx` tool, `pandoc` if installed, or the text of `word/document.xml` in the zip; edit them only with the project's `docx` skill (`.claude/skills/docx/`, vendored from Anthropic).

## Workflow

1. **Setup.** Resolve the Documents above. Read the template, `research/brief.md` if present, and `thesis/ficha.md`. If the ficha (template section 3) is missing, prefill it from the Brief and ask only what is missing, one question at a time with the interactive question tool (`ask_question`); save it to `thesis/ficha.md`.
2. **Scope.** Scope = the files after `fuentes:` in the request, or, if none, 3 to 8 files chosen from `research/02-key-findings.md` (or `research/01-reading-list.md`) that fit the section, each with a one-line reason, confirmed by the user. Max 8 files per section: if more are needed, propose splitting the section. A file that is not in `sources/raw/` stops the work and is added to `Pendientes:`; if `sources/LEER-PRIMERO.md` lists it, remind the user to download it.
3. **Retrieve and draft** (`redactar <sección>`). One section per turn, exact title and numbering from the template.
   - For each point the section needs, run `python tools/src.py search "<question>"` (from the repo root; `python3` on macOS/Linux). The first call indexes `sources/raw/` (OCR if the model is installed), so it may take a while. Use only results whose file is in scope. If the output ends with `SIN TEXTO`, those files are scans without OCR: tell the user and do not cite them.
   - Start the draft with a line `fuentes_alcance: [archivo1.pdf, archivo2.pdf]` (the confirmed scope; reuse the one already in the file when revising).
   - Write with inline `[src: archivo.pdf#pN]` tags, only from passages you retrieved.
   - Update `thesis/matriz-consistencia.md` (template section 5) and flag empty or mismatched cells.
   - Save to `thesis/<sección>.md`.
4. **Verify** (`verificar <archivo>`, and always after drafting and before delivery). First run `python tools/src.py verify thesis/<sección>.md`: it checks that every tag points to an existing file and page, and that every quotation appears literally on the tagged page, and it writes the cited pages to `thesis/<sección>.evidence.md`. Fix every failure it prints. Then delegate to the `source-checker` subagent (`invoke_subagent`) with the draft path; it reads the draft and the evidence file and judges whether each claim is supported. On FAIL, fix every listed failure (add the source, soften the claim, or replace with `[FUENTE PENDIENTE]`) and re-verify. Never deliver a section that has not passed both.
5. **Deliver.** Convert tags to plain APA in-text citations (keep the tagged version in `thesis/`). Build Referencias alphabetically from the reading-list entries of the cited files, and show the list to the user to confirm before it goes anywhere.
   - **No working thesis**: show the section in the chat for the user to paste.
   - **Working thesis**: edit it directly with the project's `docx` skill (read its `SKILL.md` first; needs `pip install -r requirements.txt`, and on Windows run its scripts with `PYTHONUTF8=1`; if the dependencies are missing, say so and fall back to showing the section). Rules: first save a backup to `thesis/backup/<name>-<YYYYMMDD-HHMM>.docx`; make every change as a tracked change so the user reviews it in Word; place the text under the matching heading of the working thesis, reuse its existing styles and numbering, and replace only that section's placeholder or prior draft; never touch other sections, the cover, or other `[corchetes]`; add the new references to REFERENCIAS in alphabetical order without duplicating; keep `[FUENTE PENDIENTE]`, `[RESULTADO PENDIENTE]` and `[VERIFICAR VIGENCIA]` visible in the text. Never write `[src: ...]` tags into the docx. If the section heading is not found, ask where to put it instead of creating it silently. Never edit the template.
   - Only edit the docx after the draft passed step 4.
   - End with `Pendientes:` (missing sources, `[FUENTE PENDIENTE]` count, unconfirmed references, PDF-versus-printed pages, decisions), per the template's section 9. Say that verification checks the draft against the text extracted from the files (OCR text for scans), not against the original page images.
