# cross-session-handoff

A method for writing a conversation down for the session that owns a project, when the owner asked the question in a different session: add a dated section to the handoff file, copy the research over, and commit only your own files.

- Source: written from one working session in November and December 2026; the numbers are from that session. Used three times there.
- No licence chosen yet.

## Install

Copy this folder to `~/.claude/skills/cross-session-handoff/`. It appears in a new session.

## What it needs

- git, and a project that keeps a handoff file (any name) with a "Start here" section.
- On Windows: `git commit -F <file>` for the message (see the `windows-agent-pitfalls` skill).
