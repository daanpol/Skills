---
name: cross-session-handoff
description: >
  Write a conversation down for the session that will continue the work, when
  the owner asked a question in a different session from the one that owns the
  project. Look at the project's state first, add one dated section above
  "Start here" without rewriting anything, quote the owner verbatim, give the
  answer with its deciding numbers, next steps with who does each, what waits
  for the owner, and document problems found but not fixed; copy research into
  the project's own conventions; then commit only your own files with a "Proof:"
  line. Use when the owner says "write this to the handoff", "put this in the
  other project", "write handoff.md, commit and push", or "copy this research
  over". Not for handoffs inside the same session or for changing the project's
  code.
---

# Cross-session handoff

The owner asked something in one session, but the project lives in another. Write it down so the owning session can carry on. Used three times in one working session.

## When to use

- The owner says "write handoff.md", "put this in the project", "copy the research over", "commit and push".
- The question and answer happened outside the session that owns the project.

## Steps

### 1. Look before writing

Another session may have committed minutes ago, so check first:

- `git status` and the last few commits (`git log --oneline -5`);
- the handoff file's date and its opening lines, to learn its conventions:
  - who "the owner" is in this file;
  - which section wins when two disagree;
  - where "Start here" is.

### 2. Add, don't rewrite

- Put one **dated section above the current "Start here"**, because the next session reads from the top.
- In its opening lines, say what was asked, in which session, and that **nothing else in the project changed** (no code, no settings), because the reader must know the rest of the file is still current.
- Keep the owner's standing rules. For example, a rule that their words go verbatim into the project's notes first.

### 3. Fill the section

- **The owner's words**, verbatim, in quotation marks, typos included, because the exact words are the requirement.
- **The answer that was given**, verdict first, with the deciding numbers.
- **Where the full note and raw data are**, as relative links.
- **What is on paper only** (nothing tried yet).
- **"Next"**: steps in order, each saying who does it (the owner or the agent) and what it needs.
- **"Waiting for the owner"**: decisions, actions, unconfirmed assumptions.
- **"Points found in the project's documents (not fixed)"**, each with file and line, because the documents belong to the owning session.

See the shape below.

### 4. Check facts before writing them in

- Test that paths in next-step commands exist before you write them. Then write what was and was not checked, for example "paths checked; the build itself not tried".
- Look up each claim about the project's documents at its line (search for the phrase) before you write it into the handoff, because a wrong line number sends the next session on a hunt.

### 5. Copy research into the project's own conventions

- Use its dated research folder, for example `research/YYYY-MM-DD_topic/` with `README.md` and the raw data (`raw.json`).
- Replace references to temporary paths with relative links.

### 6. Scan before committing

Files written by agents can carry personal data. Scan them for email addresses and other personal details before you commit, for example:

```bash
grep -rnE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' research/<new folder> <handoff file>
```

### 7. Stage only your own files

- Stage by name: `git add <handoff file> research/<new folder>`.
- Leave untracked folders that were already there, because they belong to someone else's work.

### 8. Commit

The message:

- **subject**: what and where;
- **body**: why; what changed; **"Proof:"** how it was checked. Write "documentation only, no code changed" when that is true;
- the co-author trailer the session is told to use.

On Windows, write the message to a file and pass it with `git commit -F <file>`, because PowerShell 5.1 breaks multi-line `-m` messages that contain quotes.

### 9. Push only when allowed

- Push only when the owner or the project's own rules allow it.
- Then report: the commit hash, what is in it, and what was left out.
- Read `git log -1` before you say it is pushed.

## Shape of the section

```markdown
## Added <D Month YYYY>: <topic> asked in another session

The owner asked <what> on <date> in a different session, the one doing <other work>. They asked for that chat to be written down here and the research copied into this folder. Nothing else in the project changed: no code, no settings, and the state below is as it was. <Method in one line, e.g. "read-only research: three researchers and a sceptic".>

### Question 1: <short title>

**The owner's words:** "<verbatim, typos included>"

**The answer given: <verdict>.** Full note: [research/<date>_<topic>/README.md](research/<date>_<topic>/README.md), raw reports in `raw.json` next to it.
- <deciding point with its number>
- <deciding point>
- <what is on paper only>

### Next

1. **The owner:** <action>. Needs: <what>.
2. **The agent:** <action>. Needs: <what>. <"Paths checked; the build itself not tried.">

### Waiting for the owner

- <decision or action>
- <assumption not yet confirmed>

### Points in the project's documents found by that research (not fixed)

- **<topic>:** <file> line <n> says <x>; <source> says <y>. One of them is wrong.
```

## Shape of the commit message

```
HANDOFF: <topic> from another session, with the research notes

Why: the owner asked <question> in another session and asked for it to
be written down here for the session that continues the work.

What: a dated section above "Start here" in <handoff file> (the owner's
words, the answer, next steps, waiting for the owner, points found but
not fixed), and research/<date>_<topic>/ (README.md, raw.json).

Proof: documentation only, no code changed. Paths in the next steps
checked to exist; each document line cited was looked up; files scanned
for email addresses.

Co-Authored-By: <the trailer this session is told to use>
```
