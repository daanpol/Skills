# handoff

A method for writing or updating `HANDOFF.md` in the project root at the end of a session, so the next session can carry on with fresh context: goal, current progress, what worked, what didn't, next steps.

- Source: written on 2 December 2026 from the owner's own five-step handoff prompt. Not yet used in a working session.
- For a conversation held in a different session from the one that owns the project, use [cross-session-handoff](../cross-session-handoff/) instead.
- No licence chosen yet.

## Install

Copy this folder to `~/.claude/skills/handoff/`. It appears in a new session.

## What it needs

- A project folder the next session can read. In a git repository it also checks `git status` and the last commits; without git it still works.
