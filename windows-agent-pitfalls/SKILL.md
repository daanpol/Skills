---
name: windows-agent-pitfalls
description: >
  Symptoms, causes and fixes for traps a coding agent hits on Windows 10 with
  PowerShell 5.1, Git Bash, a user folder with a space in its name and a
  project on Google Drive: git commits that silently fail, "Everything
  up-to-date" after nothing was committed, `gh --jq` quoting errors, `2>&1`
  false failures, no `&&`, UnicodeEncodeError and lost euro signs, paths split
  at spaces, `grep -c` printing two lines, wait loops that never end, WinError
  1314 for symbolic links, GPU memory readings, and limits only the owner can
  change. Use before committing and pushing on Windows, or when a command
  behaves oddly in PowerShell or Git Bash. Not for Linux or macOS machines.
---

# Windows agent pitfalls

These come from one working session on Windows 10 (PowerShell 5.1, Git Bash, a user folder with a space, a project on Google Drive). Almost all were hit there; the `2>&1` and `&&` items are PowerShell 5.1's documented behaviour, kept because they sit next to the quoting failures. Each gives the symptom, the cause and the fix.

## Checklist: before you commit and push

1. Write the commit message to a file. Use `git commit -F <file>`, never `-m` with a multi-line here-string.
2. Stage your own files by name.
3. Chain the push on success: `git commit -F msg.txt; if ($?) { git push }` (PowerShell 5.1 has no `&&`).
4. Do not add `2>&1` to git in PowerShell 5.1.
5. Read `git log -1` (and `git status`) before you say it is pushed.
6. "LF will be replaced by CRLF" warnings from `git add` are harmless for ordinary text files (but see "Line endings and patches").

## Git

**A commit message with quotes in a PowerShell 5.1 here-string**
- Symptom: `error: pathspec '...' did not match any file(s)`. Nothing was committed. The `git push` that followed printed "Everything up-to-date", which reads like success.
- Cause: the message contained double quotes, so git received the text after the first quote as a file path.
- Fix: write the message to a file and use `git commit -F <file>`. Chain the push with `if ($?) { git push }`. Read `git log -1` before saying it is pushed.

**Line endings and patches**
- Symptom: a patch stops applying, or a byte-for-byte comparison of checked-out files fails.
- Cause: git on Windows converts LF to CRLF on checkout (`autocrlf=true`).
- Fix: clone with `git -c core.autocrlf=false clone ...` when a patch must apply byte for byte. Mark patch files (or the whole folder, `* -text`) in `.gitattributes` when files are compared by bytes.

## PowerShell 5.1 quoting and redirection

**`gh api ... --jq '...'` with `\( )` and quotes**
- Symptom: `accepts 1 arg(s), received 5`.
- Cause: PowerShell 5.1's quoting of arguments for native programs.
- Fix: run it in Git Bash with single quotes.

**`2>&1` on a native program**
- Symptom: the command reports failure although the program succeeded.
- Cause: PowerShell 5.1 wraps each stderr line as an error record.
- Fix: do not redirect. Stderr is captured anyway.

**No `&&`**
- PowerShell 5.1 has no `&&`.
- Fix: `A; if ($?) { B }`.

## Python encoding

**Printing non-ASCII text**
- Symptom: `UnicodeEncodeError`.
- Cause: stdout uses the Windows code page.
- Fix: set `PYTHONIOENCODING=utf-8`.

**`python -I` (isolated mode) ignores that variable**
- Symptom: output redirected to a file lost its euro signs, and the file was no longer valid UTF-8.
- Cause: isolated mode ignores `PYTHONIOENCODING`, so output fell back to the Windows code page.
- Fix: in isolated mode, write files from Python with `open(..., 'w', encoding='utf-8')`, or pass `-X utf8`.

## Paths

**A space in the user folder name**
- Symptom: paths split in two in a shell `for` loop.
- Fix (Git Bash): read line by line and quote every path:

  ```bash
  while IFS= read -r line; do
    printf '%s\n' "$line"
  done < list.txt
  ```

  The 8.3 short name of the temp folder also works where quoting is impossible.

**The working directory does not carry over**
- Symptom: a command runs in a different folder than the previous one left.
- Cause: the shell's working directory does not always carry over between tool calls.
- Fix: use absolute paths, or `cd` inside the same command.

## Waiting and counting

**`grep -c pattern file || echo 0` printed two lines ("0" and "0")**
- Cause: `grep -c` prints 0 and also exits 1 when nothing matches, so the `echo` runs too.
- Fix (Git Bash):

  ```bash
  c=$(grep -c pattern file; true); c=${c:-0}
  ```

**Waiting on a log for a label that never comes**
- Symptom: a wait loop never ended.
- Cause: result lines in the workflow journal carried no agent label.
- Fix: count result lines instead of waiting for a label. Check one real line of the log before you write the wait condition.

## Symbolic links and cloud folders

**Tools that need symbolic links**
- Symptom: `WinError 1314` (a mutation-testing tool; skill installers that link).
- Cause: creating symbolic links needs Windows Developer Mode.
- Fix: use the copy option where there is one (for example `--copy`). For mutation testing, mutate by hand on a copy in the temp folder, run the tests for each mutant, restore byte for byte, and say that the tool did not run.

**Google Drive as a project folder**
- Keep big clones, build output and model checkpoints on a local disk. Keep only the small source of truth on the Drive.

## GPU memory on Windows

- **`cudaMemGetInfo` mostly sees the calling process only** (WDDM driver model). In the session it reported plenty free while another process held 22 GB. Read free memory with `nvidia-smi`, matched to the device by UUID.
- **The driver spills into shared system memory instead of failing**, so an oversized job crawls rather than stopping. Check memory before the expensive stage and refuse with a clear message.

Details: the `port-ml-repo-windows` skill.

## Limits the owner must change

An agent cannot raise its own permission mode or spending limit, and should not try through the UI. Tell the owner where the switch is and let them do it.

A provider's own usage limit can also refuse a task outright (for example an HTTP 400 that names the date the limit resets), whatever the local cap says.

When a limit stops the work, say which limit, what the message said, and what the owner can do.
