---
name: process-sources
description: Use when the user has put documents in sources/raw/ and wants them turned into citable source cards in sources/processed/. Finds unprocessed files, launches one source-processor subagent per file in parallel, and updates the index.
argument-hint: "[all | <archivo>]"
---

# Process sources

## When to use this skill

After the user downloads documents into `sources/raw/` (step 1 of the flow: research, download, process, write). Run it in the main session.

## How to use this skill

1. List `sources/raw/` and read `sources/processed/_index.md`. Unprocessed = raw files with no index row, or a row with a status other than `processed` that the user wants to retry. With an argument, handle only that file. Skip the rest and say how many were skipped.
2. Supported: PDF, TXT, MD. Anything else (including DOCX, XLSX and HTML): mark `unsupported` in the index without launching an agent.
3. Read `research/brief.md` (or the confirmed Research Brief) and `research/01-reading-list.md` if they exist. If there is no Brief, ask the user for the thesis topic and scope in one short question with the interactive question tool (`AskUserQuestion`).
4. Delegate with the Agent tool, one `source-processor` subagent per raw file, all launched in the same message so they run in parallel (batches of at most 5). Pass each: the raw file path, the full Research Brief, the matching reading-list entry if any (as an unverified hint), and the path of `sources/processed/_TEMPLATE.md`. Subagents cannot see this conversation.
5. Collect each `REPORT:` line and update `sources/processed/_index.md` (one row per raw file: id, temas, sirve para, raw, status, verified, literal, read, note; `temas` = 2-4 keywords and `sirve para` = one line on what the source states or contributes, both taken from the card's `# Resumen fiel`). Set `literal: pending` until verification. Do not edit the cards.
6. For each card with status `processed`, run `python tools/src.py verify sources/processed/<id>.md` from the repo root (`python3` on macOS/Linux). Set `literal: true` only on exit code 0; on any nonzero exit or `NO LITERAL`, set `literal: false`, tell the user, and offer to re-run that file. Never treat missing or pending literal status as a pass.
7. Show the user a table of results. For `needs-ocr`, `unreadable`, `unsupported`, `verified: false` and `literal: false`, say what they must do (supply a text version, confirm metadata, re-run). Only `processed` + `verified: true` + `literal: true` cards are citable by `thesis-writer`.
8. Never write or fix a card yourself, and never fill in extracts from memory. If a subagent fails, report it and offer to re-run it.
