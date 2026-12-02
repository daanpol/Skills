# sceptic-checked-research

A multi-agent research method for "would X work for us?" and "find me the best X": three researchers in parallel, then a sceptic who re-checks the claims the answer rests on and wins every disagreement.

- Source: written from one working session in November and December 2026; the numbers are from that session. Used three times there.
- No licence chosen yet.

## Install

Copy this folder to `~/.claude/skills/sceptic-checked-research/`. It appears in a new session.

## What it needs

- An agent with web search and fetch tools, and a way to run subagents in parallel. `assets/research-workflow.js` assumes a workflow runner with `agent()`, `parallel()`, `phase()`, `log()` and `args`; adapt it to yours.
- Python 3, to extract the output and count the verdicts.
- Time and tokens: three runs took 30 to 44 minutes and about 1.0 to 1.25 million subagent tokens each.

## Files

| File | What |
| --- | --- |
| `SKILL.md` | the method |
| `assets/research-workflow.js` | the orchestration script with placeholders |
| `references/note-template.md` | the shape of the research note kept afterwards |
