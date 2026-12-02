# Skills

Skills for Claude Code (and other agents that read `SKILL.md`). Each folder is one skill: copy it to `~/.claude/skills/<name>/`.

| Skill | What it does |
| --- | --- |
| [ub-mode](ub-mode/) | Uncle Bob's reduced engineering principles for every code change, with the crapper, dryer and mutator quality gates. |
| [sceptic-checked-research](sceptic-checked-research/) | Answers "would X work for us?" and "find me the best X" with three parallel researchers and a sceptic who re-checks the deciding claims, then keeps a dated research note. |
| [port-ml-repo-windows](port-ml-repo-windows/) | Ports a Linux-and-CUDA-pinned ML research repository to Windows and a new GPU, proves the port exact, and integrates imperfect models as "experimental". Worked example: LATO on an RTX 5090. |
| [vet-skill-install](vet-skill-install/) | Reviews a third-party skill from GitHub before `npx skills add`, installs it with explicit flags and telemetry off, and proves the installed copy matches the reviewed one. |
| [windows-agent-pitfalls](windows-agent-pitfalls/) | Symptoms, causes and fixes for agent traps on Windows 10: PowerShell 5.1 quoting, git commits that silently fail, Python encoding, paths with spaces, symbolic links, cloud folders. |
| [cross-session-handoff](cross-session-handoff/) | Writes a conversation from another session into the project's handoff file and research folder, then commits only its own files with a "Proof:" line. |
| [3d-printbot](3d-printbot/) | 3D-print assistant for Bambu Lab H2D and H2S printers: a manual from request to 3MF with three approval gates, orientation and splitting lessons, PET-CF and PET-GF practice and settings, a pre-print checklist, FDM design guides and tool traps. The public part of a private skill. |
| [handoff](handoff/) | Writes or updates `HANDOFF.md` in the project root at the end of a session (goal, progress, what worked, what didn't, next steps) so a fresh session can continue the work. |
| [comfyui-design-renders](comfyui-design-renders/) | Designs and renders photoreal vehicles and concepts on a local ComfyUI with MiniMax H3 Image and a Krea 2 refine: Wikimedia Commons reference photos with SAM 3 cut-outs, prompt wording that worked, two-pass batch scripts, chained views and scenes. |
| [h3-side-by-side-swap](h3-side-by-side-swap/) | Swaps the character in a video, or copies a video's motion onto another character, with MiniMax H3 on ComfyUI: the source pinned in part of the canvas, long videos as chained pieces that don't darken. Tested on an RTX 5090 (measured times, VRAM and checks), with evidence tags and two small scripts for headless runs. |
