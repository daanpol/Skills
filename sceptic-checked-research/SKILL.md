---
name: sceptic-checked-research
description: >
  Answer feasibility and "which is best" questions about a real project with a
  checked multi-agent research run: scout inline, give a labelled first read,
  run three read-only researchers on different angles in parallel, then one
  sceptic who fetches the sources again, recomputes the deciding numbers and
  wins every disagreement. Ends with a verdict-first answer and a dated
  research note with raw data. Use when the owner asks "would X work for us?",
  "is it possible to ...?", "find me the best X", "should we buy ...", or
  whenever a wrong answer costs money or weeks. Not for quick fact look-ups or
  coding work, and not a replacement for a test on real hardware.
---

# Sceptic-checked research

Three researchers in parallel, then one sceptic who re-checks the claims the answer rests on. Used three times in one working session. The sceptic caught a real error every time (see "Why the sceptic pays").

## When to use

- The owner asks "would X work for us?", "is it possible to ...?", "find me the best X".
- A wrong answer costs money (a purchase) or weeks (a build).
- Do not use it for a single fact. One web search is cheaper.

## Cost: tell the owner first

Measured on three runs (not a rule; your run will differ): 4 agents, about 1.0 to 1.25 million subagent tokens, 30 to 44 minutes.

- Tell the owner how long it will take before you start, because they will wait.
- Send a short update if they wait long.

## Steps

### 1. Scout first, inline, before spending agents

Do this yourself, in a few minutes, because a wrong premise wastes the whole run.

- **Find out what the term means.** In one run, one web search showed that the "satellites" the owner asked about belong to a company that owns none. The whole question changed.
- **Find what the project already researched**, so the run builds on it instead of repeating it.
- **Find the owner's binding rules** (budget, weight, "receive-only", and so on).
- **Find the project's levers**: how much error each input causes (for example metres of position error per millisecond of clock error, per metre of height error). The researchers size every effect with these.

### 2. Give a first read straight away

Write a short first answer now. Label it clearly as unchecked. Then start the run. The checked answer follows, because the owner should not wait 40 minutes for a first idea.

### 3. Write one shared context block

Put the same block at the top of every prompt, because each agent starts with no memory of the project. It holds:

- the project in a few lines;
- the owner's question, word for word;
- the binding rules;
- where the earlier research is, with "build on it, don't redo it";
- the house rules:
  - read-only, and **exactly where an agent may write temporary files** (agents wrote temporary copies of fetched files despite a plain read-only rule);
  - no personal details in web searches;
  - today's date;
  - prefer primary sources and give their dates;
  - tag every claim (see below);
  - plain English.

### 4. Write three angle prompts

Three researchers, three different angles, in parallel, read-only. The angles that worked:

1. the facts about the thing itself;
2. the physics or engineering fit with this project, with numbers;
3. the alternatives, the market, or a second way the thing could help.

Name the starting sources and the project files each one should read. Ask for numbers to be shown.

### 5. Run it

Use `assets/research-workflow.js` as the template. Fill in every `<...>` placeholder.

- Researchers return structured output through a JSON schema: summary with a word limit, verdict, claims (text, tag, sources, source dates), open questions, and for build questions the cheapest first tests.
- Put a barrier (`parallel`) before the sceptic, because the sceptic needs all three reports.
- A researcher that fails returns null. Filter the list before you pass it on.

### 6. Extract the output and count the verdicts with a script

- The task output is JSON. Its `result` may itself be a JSON string. Parse twice when needed.
- Count the sceptic's verdicts with a script, never from memory. In one run the orchestrator wrote "10 confirmed, 9 corrected"; the data said 12 and 7.
- Write files from Python with `encoding='utf-8'`, because redirected output on Windows can fall back to the code page (see "Orchestration details").

```python
# Python 3. Check one real task output first: the exact shape depends on your runner.
import json, sys
from collections import Counter

with open(sys.argv[1], encoding='utf-8') as f:
    out = json.load(f)
res = out.get('result', out) if isinstance(out, dict) else out
if isinstance(res, str):
    res = json.loads(res)
with open(sys.argv[2], 'w', encoding='utf-8') as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print(Counter(c['verdict'] for c in res['sceptic']['checks']))
```

### 7. Answer the owner

- **The verdict first**: yes, no, or "yes for A but not for B". Then the reasons, with the deciding numbers.
- The catches, and what is still unproven.
- The cheapest tests, in order, and who does each (the owner or the agent).
- A short source list.
- Say plainly when the conclusion is on paper only.
- When a free test on what the owner already has decides a purchase, say "buy nothing yet" first.

### 8. Keep the result

Make a dated folder `research/YYYY-MM-DD_topic/` with `README.md` and `raw.json` (the full reports and the sceptic's checks). Use `references/note-template.md` for the README.

- **Report problems found in the project's own documents; do not fix them**, because the run is read-only and the documents may belong to another session.

## Claim tags

| Tag | Meaning |
| --- | --- |
| [V] | checked in the primary source |
| [S] | secondary or trade source only |
| [A] | assumed or inferred |
| [C] | computed by the agent, with the numbers shown |

## The sceptic

It receives the three reports as JSON. Its instructions:

1. Pick the 10 to 20 claims the answer rests on.
2. Check each against its source yourself, by fetching it.
3. Recompute the deciding numbers independently and show the arithmetic.
4. Mark each claim confirmed, corrected or unsupported. Default to unsupported when in doubt.
5. List the corrections to the reports.
6. Then give the bottom line in at most 8 bullets.
7. "Be precise and honest, not enthusiastic."

**Where the sceptic disagrees with a report, the sceptic wins.** Say so in the note.

## Why the sceptic pays

What it caught in three runs:

- an overstated generalisation ("every deal is band A" when one source did not name the band);
- a wrong premise in the orchestrator's own prompt (the device was a different model than the prompt said);
- a figure the prompt called "measured by the project" that came from a datasheet;
- prices from a site it could not fetch, marked unchecked;
- a recommended product that was no longer on sale;
- an argument that cut both ways ("no computer on board" also ruled out the existing design);
- a best-case clock figure with no source behind it;
- two inconsistent figures in the project's own documents.

## Orchestration details that cost time

- Workflow scripts could not call `Date.now()` or `new Date()`. Pass the date in as an argument (`args.date`).
- `python -I` (isolated mode) ignores `PYTHONIOENCODING`. Redirected output fell back to the Windows code page and euro signs were lost. Write files from Python with `encoding='utf-8'`, or run with `-X utf8`.

## Limits to state to the owner

- Agents wrote temporary copies of fetched files despite a read-only rule. Say exactly where they may write.
- A fetch tool may be blocked by some sites. Prices and specs from those stay unchecked; say which.
- Three researchers and a sceptic do not replace a test on real hardware.
