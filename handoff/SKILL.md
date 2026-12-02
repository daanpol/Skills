---
name: handoff
description: Write or update HANDOFF.md in the project root so a fresh agent can continue the work. Use when the user asks for a handoff, to wrap up or save progress, or to continue in a new chat.
---

# Handoff

Write or update a handoff document so the next agent, starting with fresh context and no access to this conversation, can pick up the work and continue without repeating anything.

## 1. Find the project root

- **Git repo:** use `git rev-parse --show-toplevel`.
- **Folder on the user's computer connected to this chat:** use that folder (or the project folder inside it that the work is about). Write the file there with the device tools so it stays on their machine.
- **Otherwise:** use the working directory of the project.
- If more than one folder could be the project, ask which one.
- If the work has no lasting folder (for example a chat-only session or a temporary cloud workspace that the next conversation won't see), say so. Then write HANDOFF.md, send it to the user as a file, and tell them to attach it to the new conversation, because a path alone won't reach it there. Or ask for a folder to save it in.

## 2. Check for an existing HANDOFF.md

- If `HANDOFF.md` exists in the project root, **read all of it before changing anything**. It is the prior context.
- When updating:
  - Keep what is still true and correct what has changed.
  - Move finished Next Steps into Current Progress.
  - **Keep every "What Didn't Work" entry** unless it has since been solved. These entries stop the next agent from repeating dead ends.
  - Remove anything that is obsolete. Don't just add this session's notes to the bottom.
- If it doesn't exist, create it.

## 3. Gather the facts before writing

- Go back through the conversation for the goal, the decisions made, what was tried and what the results were.
- Check the real state instead of relying on recall: `git status`, `git log --oneline -10`, uncommitted changes, which files changed, the last build or test result.
- Collect the specifics: file paths, function names, commands, exact error messages, versions and numbers.

## 4. Write the document

Use this structure. The first five sections are required. Include the last two only when they help.

```markdown
# Handoff: <project name>

_Last updated: YYYY-MM-DD HH:MM <timezone>. <One line on where things stand>_

## Goal
What we're trying to accomplish and why. What "done" looks like. Constraints or requirements the user set.

## Current Progress
- Done: <what, with file paths>
- In progress: <exactly where work stopped>
- State: <branch, uncommitted changes, build/test status>

## What Worked
- <Approach>: <why it worked, where it's implemented>

## What Didn't Work
- <Approach tried>: <what happened, with the exact error>. <Why it failed / why not to retry it>

## Next Steps
1. <Concrete action>: <file or command>. <How to check it worked>
2. ...

## Key Files & Commands (optional)
- `<path>`: <what it does>
- Build/run/test: `<command>`

## Open Questions (optional)
- <Decision waiting on the user>
```

Writing rules:
- **Write for a reader with no context.** Never write "as discussed", "the bug" or "that approach". Name the thing.
- **Be specific:** paths, names, commands, exact error text, numbers.
- **Separate fact from guess.** Mark anything unverified as an assumption.
- **Make Next Steps ordered and actionable.** The first step should be something the next agent can start on right away.
- **Keep it tight.** It's a briefing, not a transcript. Aim for under about 150 lines.
- **Never include secrets** (API keys, passwords, tokens). Say where they are kept instead.

## 5. Save and tell the user

- Save the file as `HANDOFF.md` in the project root, replacing the old version with the updated one.
- Don't commit it to git unless the user asks.
- Give the user the **full absolute path** as it exists on their machine (for a connected folder, the path on their computer, not a container path). Add a starter line they can paste into the new conversation, for example:

  > Read `/full/path/to/project/HANDOFF.md` and continue from Next Steps.