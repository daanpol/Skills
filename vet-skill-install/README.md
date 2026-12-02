# vet-skill-install

A checklist for reviewing a third-party agent skill from GitHub before `npx skills add`, then installing it safely on Windows and proving the installed copy matches the reviewed one.

- Source: written from one working session in November and December 2026; the numbers are from that session. Done once there, for a public skill with helper scripts.
- No licence chosen yet.

## Install

Copy this folder to `~/.claude/skills/vet-skill-install/`. It appears in a new session.

## What it needs

- Git Bash (the `--jq` quoting fails in PowerShell 5.1).
- GitHub CLI (`gh`), logged in.
- Node.js with `npm` and `npx`, for the `skills` CLI.
- `tar`, `grep` and `diff` (Git Bash has them).
