# h3-side-by-side-swap

A write-up for swapping the character in a video, or copying a video's motion and pose onto another character, with MiniMax H3 on a local ComfyUI: the source is pinned in one part of a bigger canvas and H3 draws the new character in the rest. Covers the side-by-side chain for long videos (Geiru Context, Keystone, Keystone Attention against darkening), short pose transfer with the MMH3 UltimateExtend nodes, the two-sided prompt, setup, test results and troubleshooting. Both methods were tested on one machine (RTX 5090 32 GB, Windows 10): method A on the author's 3-piece example (no darkening, 7.5–15 min per piece), method B on one 5 s clip (~2 min). Every claim is tagged with its evidence: measured, read in the workflow or code, or only claimed upstream.

- Source: written from working sessions in November and December 2026, from two r/StableDiffusion posts, their workflows, the node code and test renders. Method A is by u/000TSC000 ([LucianoCirino/h3-side-by-side-chain](https://github.com/LucianoCirino/h3-side-by-side-chain)); chaining nodes by roycho87 ([geiru_context_suite](https://github.com/roycho87/geiru_context_suite), GPL-3.0); method B by bbaudio-2025 ([Comfyui-MMH3-UltimateExtend](https://github.com/bbaudio-2025/Comfyui-MMH3-UltimateExtend), MIT); Pika H3 Flex by Pika. Full credits in `assets/SOURCES.md`.
- No licence chosen yet for this write-up. The three upstream workflows it reads are not included (no licence stated), nor are edited copies of them; `assets/SOURCES.md` has their pinned download URLs and sha256, and the references describe the edits.

## Install

Copy this folder to `~/.claude/skills/h3-side-by-side-swap/`. It appears in a new session. Then download the three workflows into its `assets/` folder with the one-line command in `assets/SOURCES.md`, and install the `comfyui-design-renders` skill too: this skill starts and stops the headless server with its `scripts/comfy_server.py`.

## What it needs

- ComfyUI with MiniMax H3 video support (tested on 0.46), the H3 video models, KJNodes, VideoHelperSuite and rgthree; plus `geiru_context_suite` for method A and `Comfyui-MMH3-UltimateExtend` for method B. `references/setup.md` lists every file with URL, size and sha256.
- A large GPU: one method-A piece is about 105k video tokens. On the 32 GB test card a 192-frame piece took 7.5–9.5 min with the card full; the author measured 10–16 min per piece on a 16 GB card.
- A browser on the machine that runs ComfyUI, once per workflow copy, to convert it to an API prompt for the scripts.
- ffmpeg, and Python with requests (and psutil for the server control script); pytest to run the scripts' tests.
- A source without real people's faces (game footage, animation or your own footage) and an original or game character.

## Files

| File | What |
| --- | --- |
| `SKILL.md` | the method, settings, rules, measured results |
| `references/side-by-side-method.md` | method A: canvas, mask, refs, both workflows node by node |
| `references/chaining-and-drift.md` | chaining pieces and keeping the look steady, with measured chain results |
| `references/prompting.md` | the two-sided prompt, with worked examples |
| `references/spatial-extend-method.md` | method B: UltimateExtend, the pastebin workflow, the tested edits and results |
| `references/setup.md` | models, nodes, downloads, install, test plan and results, API conversion, scripts, joining |
| `references/troubleshooting.md` | failure modes and limits, including the cases seen in the tests |
| `assets/SOURCES.md` | download URLs, hashes, licences and credits of the upstream workflows |
| `scripts/repoint_models.py` | re-points an upstream workflow's model loaders to top-level model files |
| `scripts/run_piece.py` | queues one piece (or any API prompt) on the headless server and logs time, VRAM and console lines |
| `scripts/tests/` | offline tests for both scripts |
