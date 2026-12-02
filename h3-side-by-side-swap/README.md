# h3-side-by-side-swap

A research write-up for swapping the character in a video, or copying a video's motion and pose onto another character, with MiniMax H3 on a local ComfyUI: the source is pinned in one part of a bigger canvas and H3 draws the new character in the rest. Covers the side-by-side chain for long videos (Geiru Context, Keystone, Keystone Attention against darkening), short pose transfer with the MMH3 UltimateExtend nodes, the two-sided prompt, setup, a test plan and troubleshooting. Nothing in it had been rendered when it was written; every claim is tagged with its evidence.

- Source: written from one working session in November and December 2026, from two r/StableDiffusion posts, their workflows and the node code. Method A is by u/000TSC000 ([LucianoCirino/h3-side-by-side-chain](https://github.com/LucianoCirino/h3-side-by-side-chain)); chaining nodes by roycho87 ([geiru_context_suite](https://github.com/roycho87/geiru_context_suite), GPL-3.0); method B by bbaudio-2025 ([Comfyui-MMH3-UltimateExtend](https://github.com/bbaudio-2025/Comfyui-MMH3-UltimateExtend), MIT); Pika H3 Flex by Pika. Full credits in `assets/SOURCES.md`.
- No licence chosen yet for this write-up. The three upstream workflows it reads are not included (no licence stated); `assets/SOURCES.md` has their pinned download URLs and sha256.

## Install

Copy this folder to `~/.claude/skills/h3-side-by-side-swap/`. It appears in a new session. Then download the three workflows into its `assets/` folder with the one-line command in `assets/SOURCES.md`, and install the `comfyui-design-renders` skill too: this skill starts and stops the headless server with its `scripts/comfy_server.py`.

## What it needs

- ComfyUI with MiniMax H3 video support (written against 0.46), the H3 video models, KJNodes, VideoHelperSuite and rgthree; plus `geiru_context_suite` for method A and `Comfyui-MMH3-UltimateExtend` for method B. `references/setup.md` lists every file with URL, size and sha256.
- A large GPU: one method-A piece is about 105k video tokens; the author measured 10–16 min per piece on a 16 GB card.
- ffmpeg, and Python with requests and psutil for the server control script.
- A source without real people's faces (game footage, animation or your own footage) and an original or game character.

## Files

| File | What |
| --- | --- |
| `SKILL.md` | the method, settings, rules |
| `references/side-by-side-method.md` | method A: canvas, mask, refs, both workflows node by node |
| `references/chaining-and-drift.md` | chaining pieces and keeping the look steady |
| `references/prompting.md` | the two-sided prompt, with worked examples |
| `references/spatial-extend-method.md` | method B: UltimateExtend and the pastebin workflow |
| `references/setup.md` | models, nodes, downloads, install steps, test plan |
| `references/troubleshooting.md` | failure modes and limits |
| `assets/SOURCES.md` | download URLs, hashes, licences and credits of the upstream workflows |
