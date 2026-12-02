---
name: h3-side-by-side-swap
description: >
  Swap the character in a video, or copy a video's motion and pose onto another character, with MiniMax H3 on a
  local ComfyUI: the source is pinned in part of a bigger canvas and H3 draws the new character in the rest, copying
  motion, timing and camera. Covers long videos as chained pieces (Geiru Context, Keystone, Keystone Attention
  against darkening), short pose transfer with the MMH3 UltimateExtend nodes, the two-sided prompt, refs per piece,
  fixing bad spans, crop and join. Use it when the user says "swap the character in this video", "put my character
  in this clip", "replace the person in this video with this character", "side by side H3", "copy the motion/pose
  from this video", "make this character do what's in this video", "long video character swap", "chain H3 renders"
  or "my H3 chain gets darker", even if ComfyUI isn't named. Not for still images (comfyui-design-renders), not for
  pose-driven replacement in the original scene (ComfyUI's SCAIL-2 template), never for a real person's likeness.
---

# H3 side-by-side character swap

This skill turns a source video plus a picture of a character into a video where that character does exactly what
happens in the source: same motion, timing, camera moves and cuts. No character LoRA, no pose skeleton, no mask
around the person. It was researched on 2 Dec 2026 from two Reddit posts, their workflows and the node code.
**Nothing had been rendered with it when it was written.** Every setting below is the upstream one, and each claim
carries its evidence:

| Tag | Means |
|---|---|
| [wf] | read from the workflow JSON (download it into `assets/` first: `assets/SOURCES.md`) |
| [code] | read in the node or ComfyUI source |
| [setup] | checked on the original setup (ComfyUI 0.46.0 via Comfy Desktop, Windows 10, RTX 5090 32 GB): files, versions, hashes |
| [readme] / [post] | only claimed by the author |
| [untested] | this skill's own proposal, not run anywhere yet |

## Which method

| Goal | Use | Why |
|---|---|---|
| Longer video (8 s and up), camera moves, several shots, game footage | **A. Side-by-side chain**: `assets/H3_side_by_side_ENDLESS.json` (one piece per run) or `..._DEMO_3pieces.json` (3 pieces in one run) | Pieces continue from the real latent, Keystone stops the chain darkening, the source's sound is kept |
| One short clip (~5 s): a dance or pose onto a character with other proportions | **B. Spatial extend**: `assets/pastebin_BUBUJpwK.json` with the UltimateExtend nodes | ~28k tokens per clip, about a quarter of A; no chaining |
| Replace a person inside the original scene, pose-driven with a SAM mask | ComfyUI's SCAIL-2 template (~4 min per 121 frames at 896×512 in the original setup) | Keeps the original scene; needs the sheet cut into separate views |
| A still image | comfyui-design-renders | |

The three workflow files are not included: download them first (`assets/SOURCES.md`, one command, with hashes).
Details: `references/side-by-side-method.md` (A) and `references/spatial-extend-method.md` (B).

## The idea

Put the original video in one part of a bigger canvas, VAE-encode the whole canvas, and give it a noise mask that is
0 over the original (kept exactly at every step) and 1 everywhere else (drawn by H3) [wf]. H3 samples the canvas as
one video. The prompt says the frame is a split screen whose other part shows `<Subject 1>` "performing the same
movements in sync", so H3 copies motion, timing and camera across. At the end only the drawn part is cropped out.
Because H3 sees real footage rather than a pose skeleton, different body proportions hold up [post B]. The price is a
canvas bigger than the result: method A renders 1472×1280 to deliver 1472×832, about 1.5× the tokens [wf, code].

Method A's layout [wf]: the source is scaled into a 788×444 box at the top centre (x 342) of a black 1472×1280 canvas,
with a 4 px white line under it at y 444; the top 448 rows are pinned, H3 draws the bottom 1472×832.

## Set up for your machine

| What | Where / state |
|---|---|
| Desktop ComfyUI | `http://127.0.0.1:8188`, the one the user works in: never stop it, never change its launch settings; only `/free` it |
| Headless server | `http://127.0.0.1:8189`, via `../comfyui-design-renders/scripts/comfy_server.py` (`status`, `start 8189 <out>`, `free`, `stop`, `unload`). It reads `COMFY_ROOT`, `COMFY_PYTHON` and the optional `COMFY_EXTRA_MODEL_PATHS` / `COMFY_INPUT_DIR`, as set up in that skill's `SKILL.md` |
| Python | `$PY` = ComfyUI's environment Python, run with `-I` (the scripts reconfigure stdout to UTF-8) |
| ffmpeg | `$FF` = any ffmpeg. ComfyUI environments often carry one from the imageio-ffmpeg package under `Lib\site-packages\imageio_ffmpeg\binaries\` (in the original setup `ffmpeg-win-x86_64-v7.1.exe` [setup]) |
| Inputs | only via `POST /upload/image` (videos too). In the original setup an agent's writes into the desktop app's input folder were redirected to a copy ComfyUI never saw |
| Needed for both | H3 FL2VA and/or Ref2VA pruned int8, Qwen3-VL 32B H3 text encoder (int8 or nvfp4), H3 video VAE (int8, fp16 or MT), H3 audio VAE, KJNodes with its three H3 patches, VideoHelperSuite, rgthree; sageattention 2.2.0 for the Sage patch |
| Needed for A | `geiru_context_suite` ≥ 1.1.18; Pika Flex **FL2VA** LoRA (1.96 GB). A can also run on Ref2VA + Flex **Ref2VA**, which the author says works [readme] |
| Needed for B | `Comfyui-MMH3-UltimateExtend`; its turbo LoRA and GGUF encoder have substitutes (`references/spatial-extend-method.md` §6) |

Exact files, URLs, sizes, hashes, what the original setup had and lacked, install steps and a test plan:
`references/setup.md`.

## A job, step by step (method A)

### 1. Read the source

- Work at 24 fps; the loader forces 24 [wf]. Extract frames to look at, e.g. four per second of a span:
  `& $FF -ss <start s> -to <end s> -i src.mp4 -vf fps=4 <existing folder>\f_%04d.png`.
- Find hard cuts: `& $FF -i src.mp4 -vf "select='gt(scene,0.3)',showinfo" -an -f null - 2>&1 | Select-String pts_time`
  (0.3 is a starting threshold [untested]).

### 2. Plan the pieces

- Frames per piece must be **17n + 5** (H3's frame grid) [code]: 141, 192 (= 8.0 s), 209, 243. Prefer 141/192/243:
  multiples of 3 keep held audio on H3's 40 Hz grid [readme, Geiru].
- Each piece after the first starts with the **last 22 frames** of the one before, so it adds F − 22 new frames
  (192 → 170 = 7.08 s). ENDLESS computes piece k's start as (k − 1) × (F − 22) and needs the same F for every piece;
  the demo sets each start by hand (0, 170, 357 for 192, 209, 192 frames) [wf].
- A hard cut can stay inside a piece (write it as `[Shot 2]` in the prompt; the demo's piece 1 has one [wf]), or a new
  chain can start at it. If a chain must restart mid-shot, do it at a quiet moment [post] so the jump shows less.
- The last piece needs a full F frames of source. A short source silently loops back to the piece's start in the
  pinned strip [code: `repeat_to_batch_size`]; pad the end (`tpad=stop_mode=clone`) and cut the extra off later.

### 3. References

- **Picture 1**: one character sheet with several views of the character (the example is 3088×2048) [wf].
- **Picture 2**, optional: stills of the background from this piece, stacked into one image (the examples are
  1918×3240 and 1918×2160, i.e. three or two 1080p frames [setup, sizes]). Worth it when the source box is much
  smaller than the drawn part, so H3 still sees the background in detail [post]. Without it, delete the node and its
  link.
- Both go in at `ref_image_size` **max** (2048 px short edge): best identity, but several times slower per step than
  `match` [code tooltip].

### 4. Write the prompt

It describes the **whole** frame: the top strip, the bottom, and what happens when, with piece-local timestamps.
This is most of the work [post, readme]. Read `references/prompting.md`; it has the structure and worked examples.

### 5. Render piece 1, check, then chain

- Look at the full canvas before the crop: the strip must be the untouched source; the bottom must follow it in time;
  the character must match the sheet; no second split screen inside the bottom.
- ENDLESS: one run per piece. In the browser the piece number goes up by itself; through the API it does not (the
  increment is done by the browser [code]), so set it per run or switch the counter to "count saved latents".
- Keep canvas, frames per piece, model and VAE the same within a chain; Geiru Context refuses a latent of another
  size [code].

### 6. Keep the look steady

Geiru Keystone puts piece 1's first latent into every later piece; Keystone Attention makes it pull harder on 13
"lighting" blocks. Both are on in the workflows [wf]. Claimed effect: 8 % brightness lost by clip 10 instead of 28 %
[readme, Geiru]. When the scene changes for good, start a new chain or point Keystone's `source_clip` at the first
piece of the new scene [readme]. Details: `references/chaining-and-drift.md`.

### 7. Fix a bad span

- Simple, as designed [readme]: set the piece number back (counter on fixed), new seed or prompt, run. Its latent is
  overwritten, so every later piece must be rendered again.
- The post's way (inpaint only the bad bit and splice it in) is not in the workflows. A proposal for it is in
  `references/chaining-and-drift.md` §9 [untested].

### 8. Crop and join

Each piece video is already cropped to the bottom 1472×832, cut by 22 frames (pieces 2+) and carries the source's
sound for exactly its span [wf]; H3's own generated sound is never decoded. Join in order with ffmpeg's concat
demuxer (a `list.txt` of `file '<piece>.mp4'` lines, then `& $FF -f concat -safe 0 -i list.txt -c copy joined.mp4`;
stream copy works because every piece is saved the same way [untested]), or use the demo's JOIN group. No upscale is
part of the method.

## Settings and why

| Setting | Value | Why | Evidence |
|---|---|---|---|
| Model | FL2VA pruned int8 + Pika Flex FL2VA LoRA 1.0 | Flex is Pika's adapter, made to be sampled in 6 steps; Ref2VA + Flex Ref2VA is the stated alternative | [wf], [readme] |
| Sampler | lcm, BasicGuider (no CFG), 6 steps | the same as Comfy's official Flex template; lcm re-noises each step like Pika's "renoise" method | [wf], Pika manifest |
| Sigmas | 1.0, 0.972973, 0.923077, 0.8, 0.571429, 0.333333, 0 | exactly Pika's knots 1000/750/500/250/100/40/0 at video shift 12; Comfy's official Flex template uses the same | [wf], [code: math checked] |
| Canvas / pin | 1472×1280, top 448 rows mask 0 | 448 = 14 × 32 px, H3's token grid (VAE 16 × patch 2); bottom 1472×832 ≈ 16:9 | [wf], [code] |
| Frames | 192 per piece | 8 s, 57 latent frames, ≈105k video tokens | [wf], [code] |
| Overlap | 22 frames held, none dropped | continuity from the real latent, no colour seam; Geiru's own default is 39 / drop 17 | [wf], [readme] |
| Context Noise | on, strength 1, linear | held frames get some noise so H3 reads rather than copies them | [wf], [code] |
| Keystone | keystone front, source_clip 1 | piece 1's first latent in every piece | [wf] |
| Keystone Attention | balance 20, blocks 31-33, 36-44, 47, context slice | pulls the look back to piece 1; ~5–10 % slower | [wf], [readme] |
| Memory / speed | KJ chunk FFN 2 / 4096, low-VRAM attention head_chunks 14, mem-eff Sage, core sparse attention sol-attn τ 1.0 on 40–90 % | fits 16 GB; ~3× plain attention | [wf], [readme] |
| Output | crop 1472×832 at y 448, trim 22, 24 fps, source sound | | [wf] |

Time: the author measured 10–16 min per 192-frame piece and 44 min for the 3-piece demo on a 5070 Ti 16 GB (Linux,
no monitor on the card) [readme]. Not measured in the original setup. There, H3 video on a 32 GB card shared with
desktop apps (PCIe Gen5 x8) was memory-bound: an Open-H3 2K render took 10–11 min where its author needed 4; the
guess for that setup was 6–15 min per piece [untested].

## Method B in short

UltimateExtend's Spatial Extend node treats the source clip as tile 0 (encoded, never sampled) and samples a tile 1
twice as wide whose overlapping half is that clip, frozen [code]. The pastebin layout: source 512×768 with a 1 px
white line on its right edge, canvas 1024×768, 124 frames, Ref2VA int8 + lightx2v ref2v turbo 8-step LoRA, euler,
simple, 8 steps, CFG 1; the source's sound is held [wf, code]. The node is marked work in progress [readme].
`references/spatial-extend-method.md` has the node-by-node reading and how to run it without the GGUF encoder and the
turbo LoRA the pastebin names.

## Rules

- No real person's likeness. Use game footage, the user's own footage or animation as the source, and game or
  original characters as the new character. H3 redraws everyone in the bottom part, so real bystanders in a source
  would come back; describe them as generic people or pick another source.
- Licences: MiniMax H3 Community License for the models and the Flex LoRA (a model derivative). The original notes
  say its territory clause excludes the EU, UK, Korea and USA; that was not re-checked for this skill, so read the
  licence and decide whether it covers your use. The side-by-side repo has no licence file: keep its workflows for
  personal use and don't redistribute them (this skill ships only their URLs and hashes). Geiru Context Suite is
  GPL-3.0, UltimateExtend MIT.
- Credit: u/000TSC000 and the repo `LucianoCirino/h3-side-by-side-chain` (method A); roycho87 (Geiru Context Suite);
  bbaudio-2025 and the author of r/StableDiffusion post 1wh43wk (method B); Pika (Flex). Links in `assets/SOURCES.md`.
- Generic User-Agent for downloads; send no personal data anywhere.

## Files

| File | Holds |
|---|---|
| `references/side-by-side-method.md` | method A: canvas, mask, refs, both workflows node by node, outputs, example inputs |
| `references/chaining-and-drift.md` | Geiru Context, Context Noise, Keystone, Keystone Attention, counters, MT VAE, fixing spans |
| `references/prompting.md` | the two-sided prompt: structure, timestamps, worked examples with original characters |
| `references/spatial-extend-method.md` | method B: UltimateExtend nodes and the pastebin workflow |
| `references/setup.md` | workflow name → file, what may be missing (URL, size, sha256, folder), install and test plan |
| `references/troubleshooting.md` | every failure mode and limit found, with the fix |
| `assets/SOURCES.md` | download URLs pinned to a commit, sizes, sha256, licences and credits of the three upstream workflows (not included) |
