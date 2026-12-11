---
name: research-socratic-scoping
description: Use when the user's research topic or question is still vague, exploratory, or unscoped, or before delegating to the research agents. Runs a Socratic dialogue in the main session to produce a confirmed Research Brief (question, jurisdiction/scope, dates, languages, source types).
---

# Research Socratic Scoping

`/research <topic>` runs this skill first and then the rest of the discovery stage. Run this one alone only to scope without searching.

## When to use this skill

Run this in the main session (the user-facing agent) before any literature search. Subagents cannot talk to the user, so the dialogue always happens here, and the confirmed Research Brief is then passed to them.

## How to use this skill

1. Ask one question at a time with the interactive question tool (`ask_question`), offering 2-4 concrete options. Never answer for the user; probe instead. Cycle through these layers, skipping any the user has already settled:
   - Clarification: what exactly is the problem or phenomenon?
   - Assumptions: what are you taking for granted, and what if it were false?
   - Evidence and reasoning: what would count as evidence for or against?
   - Perspectives: who would disagree, and which field or jurisdiction sees it differently?
   - Implications: what changes if you are right? Why does it matter?
2. Always settle scope explicitly: jurisdiction or geography (for example Peru-only, worldwide, comparative), date range, languages, source types (peer-reviewed, theses, legislation, cases, reports), and the research use (exploration, thesis background, narrative review, formal systematic/scoping review).
3. Do not propose research questions unless the user asks. If they do, label the options as AI-generated candidates. Summarize only what the user has said, in their words.
4. If the dialogue stalls after about 8 questions, summarize the user's own stated directions and let them choose how to continue.
5. Finish with a Research Brief and ask the user to confirm it:

```
Research Brief
- Question / problem:
- Sub-questions:
- Scope: jurisdiction, period, languages, populations/sectors
- Source types and exclusions:
- Research use:
- Already-known sources:
- Open assumptions:
```

6. After confirmation, delegate by stage to the subagent of that name (`invoke_subagent` tool), passing the full Research Brief (subagents cannot see this conversation):
   - `literature-researcher` for discovery and ranking.
   - `research-assistant` for screening, extraction, citations, and gaps.
   - `background-researcher` for adjacent questions, in parallel with the primary track.
   - `review-builder` for the thematic review and gap analysis.
   Launch `background-researcher` and `literature-researcher` in the same turn (they run in parallel) when both are needed. If a subagent returns a "Needs clarification" section, ask the user those questions with the question tool and re-delegate.
7. Show the user each stage's output and let them redirect before starting the next stage.
