# comfyui-design-renders

A method and a small script set for designing photoreal vehicles and other objects on a local ComfyUI: MiniMax H3 Image composes from up to three reference pictures, Krea 2 refines, and batches run on a headless server in two passes so each model stays loaded. Covers redesigns of real cars, fusions, conversions, original concepts (aircraft, drones), chained rear/side/top views, scenes, Wikimedia Commons reference photos with SAM 3 cut-outs, and delivery.

- Source: written from one working session in November and December 2026; the numbers are from several hundred renders made in that session on an RTX 5090 (32 GB) with ComfyUI 0.46 via Comfy Desktop on Windows 10.
- No licence chosen yet. Credits: MiniMax H3 Image and ComfyUI's MiniMax H3 Image template (Comfy-Org); the Ostris H3 VAE decoder fine-tune (ostris); the Krea 2 shift value from [rakshazi/krea2-prompting](https://github.com/rakshazi/krea2-prompting); reference photos from [Wikimedia Commons](https://commons.wikimedia.org/) under each file's own licence (none are included).

## Install

Copy this folder to `~/.claude/skills/comfyui-design-renders/`. It appears in a new session. Then set the `COMFY_*` environment variables described in `SKILL.md` under "Set up for your machine".

## What it needs

- ComfyUI with the MiniMax H3 Image and Krea 2 models, and SAM 3 for cut-outs. The file names the graph expects are listed in `references/pipeline.md`; rename them to yours where they differ.
- Windows: the server start uses Windows process flags, and the examples are PowerShell.
- A Python with requests, numpy, pillow and psutil (ComfyUI's own environment has them). For the tests also pytest, e.g. `uv run --no-project --with pytest --with requests --with numpy --with pillow --with psutil python -m pytest scripts/tests -q` from this folder. They run offline.
- A GPU with room for H3 and Krea; the timings in the skill are from a 32 GB card shared with desktop apps.

## Files

| File | What |
| --- | --- |
| `SKILL.md` | the method, set-up and rules |
| `references/pipeline.md` | the graph node by node, model files, settings and why, speed, server, script limits |
| `references/prompts.md` | prompt templates that worked, and wording that backfired |
| `references/worked-examples.md` | what was made with it, per route |
| `assets/h3_krea_api.json` | the API graph (H3 + Krea refine) with job texts and the template's long texts as placeholders |
| `scripts/` | server control, two-pass batch runner, view jobs, SAM cut-out, Commons fetcher, sheets; `scripts/tests/` offline tests |
