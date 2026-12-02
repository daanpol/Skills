# Setup

What the two methods need, where to get what is missing, how to install it, the test plan and its results. The
"original setup" columns record the test machine on 2 Dec 2026: ComfyUI 0.46.0 via Comfy Desktop, frontend 1.59.10,
PyTorch 2.10.0+cu130, sageattention 2.2.0, no flash-attn, triton-windows 3.6.0, Windows 10, RTX 5090 32 GB
(PCIe Gen5 x8, shared with desktop apps) [setup]. Both methods were installed and tested there that day (§4, §5). Use
it as a checklist for your own install.

"Your models folder" below means wherever ComfyUI looks for models: its own `models\` or a folder listed in your
`extra_model_paths` YAML.

## Contents
1. Models: workflow name → file
2. Nodes: workflow node → pack
3. What may be missing, with URLs, sizes, hashes, folders
4. Install steps (and what the test machine installed)
5. Test plan and results
6. Running from scripts (API prompts, scripts, joining)

## 1. Models

The workflows use loader subfolders (`minimax_h3/`, `Minimax_h3/turbo/fl2va/`). If your files sit at the top of each
folder (as in the original setup), re-point every loader in your own copies of the workflows
(`scripts/repoint_models.py` does it for method A, §6).

| Name in the workflow | Used by | File in the original setup (bytes) | Folder | State there |
|---|---|---|---|---|
| `minimax_h3/minimax_h3_fl2va_pruned_int8_convrot.safetensors` | A | same name (20,970,379,616) | `diffusion_models` | had |
| `minimax_h3_ref2va_pruned_int8_convrot.safetensors` | B, A-alt | same name (20,970,379,616) | `diffusion_models` | had |
| `Minimax_h3/turbo/fl2va/pika_h3_flex_fl2va_comfy_bf16.safetensors` | A | `pika_h3_flex_fl2va_v1_bf16.safetensors` (1,956,172,304; Comfy-Org's copy, §3.1) | `loras` | downloaded for the test |
| Flex Ref2VA (A-alt, B option 1) | | `pika_h3_flex_ref2va_v1_bf16.safetensors` (1,956,172,304; sha256 de3745ce…, identical to Comfy-Org's file) | `loras` | had |
| `minimax_h3/qwen3vl_32b_minimax_h3_int8_convrot.safetensors` | A | same name (27,141,342,152) | `text_encoders` | had |
| `qwen3vl_32b_minimax_h3-Q4_K_M.gguf` (CLIPLoaderGGUF) | B | none | | missing; use CLIPLoader type minimax with the int8 file (tested) or `qwen3vl_32b_minimax_h3_nvfp4_awq` (15,687,142,551) |
| `Minimax_h3/minimax_h3_video_vae_int8_convrot.safetensors` | A, B | same name (3,171,670,912; sha256 9bb2d96f…), **not** Comfy-Org's current build (2,811 MB) | `vae` | had, different build; worked in all tests |
| (VAE alternatives) | | `minimax_h3_video_vae_fp16` (5,207,808,496), `minimax_h3_video_vae_mt_fp16` (5,207,808,528; encoder = stock) | `vae` | had |
| `Minimax_h3/minimax_h3_audio_vae_fp32.safetensors` | A, B | same name (605,254,808); MT version 605,254,832 | `vae` | had |
| `minimax_h3\minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors` | B | same name, at the top of `loras` (1,956,193,000; §3.2) | `loras` | downloaded for the B A/B; optional |
| `minimax_h3\minimax_h3_fl2v_turbo_4step_v1.2_768p_comfyui_bf16.safetensors` | B, unconnected | none | | not needed |

Other H3 turbo LoRAs were not tried with the side by side; the author says "pretty much any turbo should work"
[post].

## 2. Nodes

| Node types | Pack | State in the original setup |
|---|---|---|
| H3ClownShotCounter, H3ClownContextExperimental, H3ClownContextNoise, H3ClownKeyframe, GeiruKeystoneAttention, GeiruLoadLatent, GeiruSaveLatent, GeiruH3ContextTrimExperimental | geiru_context_suite | missing; installed for the test (§4), used in tests 1–4 |
| MMH3SpatialTileEditor, MMH3SpatialExtendVideo, MMH3SampleParams | Comfyui-MMH3-UltimateExtend | missing; installed for the test (§4), used in test 5 |
| ReservedVRAMSetter | ComfyUI-ReservedVRAM | missing; don't install, delete the node (it changes reserved VRAM at run time; leave the launch settings as they are) |
| MiniMaxChunkFeedForward, MiniMaxLowVRAMAttention, MiniMaxH3MemoryEfficientSageAttentionPatch, INTConstant, ImageResizeKJv2 | comfyui-kjnodes (commit a20552b, 20 Nov 2026) | had, inputs match |
| VHS_LoadVideo, VHS_SelectImages, VHS_VideoCombine | comfyui-videohelpersuite | had |
| Seed (rgthree) | rgthree-comfy | had |
| CLIPLoaderGGUF | ComfyUI-GGUF | had (no GGUF encoder file) |
| MiniMaxH3ReferenceToVideo, BlockSparseAttention (sol-attn option present), ManualSigmas, KSamplerSelect, BasicGuider, SamplerCustomAdvanced, RandomNoise, LTXVSeparateAVLatent, LTXVConcatAVLatent, SolidMask, MaskComposite, ImageScale, EmptyImage, ImageCompositeMasked, SetLatentNoiseMask, VAEEncode/Decode(+Audio), ImageCrop, ImageCropV2, ImageBatch, AudioConcat, CreateVideo, SaveVideo, ComfyMathExpression, PrimitiveInt/String/StringMultiline, StringConcatenate, BasicScheduler, loaders | ComfyUI 0.46 core | had [setup] |
| MarkdownNote, Note | frontend only | had |

Related packs that were installed there: `ComfyUI-H3-Motion-Context` and `ComfyUI-H3-Motion-Context-MultiRef`
(Geiru's chain nodes are renamed copies; no node-ID clashes with either new pack [setup]).

## 3. Missing items

### 3.1 Pika Flex FL2VA LoRA (method A as published)

Pika's official H3 Flex adapter in ComfyUI layout. Two copies with identical tensor layout (416 tensors, same names,
dtypes, shapes and data offsets, 1,956,118,528 data bytes; only the header metadata differs) [setup: header range
reads]:

| | URL | Bytes | sha256 |
|---|---|---|---|
| **Use this** (same source and naming as Comfy-Org's Ref2VA file; the name Comfy's official Flex FL2VA template loads) | `https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/loras/pika_h3_flex_fl2va_v1_bf16.safetensors` | 1,956,172,304 | `cc5453aeecd6189468409003fe4cf1b57e52ff3a830a0a154b87decbe07358b7` |
| The workflow's file | `https://huggingface.co/Pika-Labs/Pika-H3-Flex/resolve/main/comfy/loras/pika_h3_flex_fl2va_comfy_bf16.safetensors` | 1,956,172,176 | `68783e6447696ec365d13c0554941e070bee4cfea13c37da52498ec4f9a53f89` |

Target: your models folder's `loras\`. The test machine downloaded the Comfy-Org copy (188 s; size and sha256
checked) [setup]. Licence: MiniMax H3 Community License Agreement (model derivative, Mellis, Inc. / Pika); keep it in
mind for any redistribution. Strength 1.0. Not to be confused with `Pika-Labs/Pika-H3-Flex-Turbo-LoRA` (fusions with
other distills, 2/4/8 steps, 3.9 GB each), which the workflow does not use.

### 3.2 lightx2v Ref2V turbo 8-step (method B as published, optional)

`https://huggingface.co/lightx2v/Minimax-h3-Turbo/resolve/main/minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors`,
1,956,193,000 bytes, sha256 `6a56f41ab4229c9dd845b9501bbd475ee57e112d846cf2e819d534a1ae928c5a`, to your `loras`
folder. The test machine downloaded it for test 5's A/B (curl, generic User-Agent, 170 s; size and sha256 checked
before the `.part` file was renamed) [setup]. Method B runs without it, and followed the motion better without it
(spatial-extend-method.md §6).

### 3.3 Node packs

| Pack | Repo | Pin | Python requirements | Licence |
|---|---|---|---|---|
| Geiru Context Suite | https://github.com/roycho87/geiru_context_suite | `a8b6edb47e6226c6b0a31a4b87110d61d0f5716b` (1.1.20, 2 Dec 2026); must be ≥ 1.1.18 (PR #10) | none ("No extra Python packages needed"; pyproject lists none) | GPL-3.0 |
| Comfyui-MMH3-UltimateExtend | https://github.com/bbaudio-2025/Comfyui-MMH3-UltimateExtend | `c84e0a39454352bf96bda48b2a133e76cca522ca` (v0.0.2, 18 Sep 2026) | none (`dependencies = []`); uses torchaudio, av, numpy, pillow, aiohttp (the original setup had torchaudio 2.10.0, av 17.0.1, numpy 2.4.4, pillow 12.2.0) | MIT |

Neither changes any package in the environment. A static check found every ComfyUI name both packs import present in
ComfyUI 0.46, and Keystone Attention's copy of the H3 attention forward matches `comfy/ldm/minimax/model.py` there
(`qkv_proj`, `rms_rope_split_half(_)`) [setup].

### 3.4 Example inputs (for the test)

From `https://github.com/LucianoCirino/h3-side-by-side-chain/raw/main/example_inputs/<file>`:
`h3sbs_gta_source.mp4` (21,697,782 bytes), `h3sbs_geiru_sheet.png` (7,836,983), `h3sbs_stills_piece1.png`
(5,792,767), `h3sbs_stills_piece2.png` (7,220,219), `h3sbs_stills_piece3.png` (3,740,685). Game footage and the
author's original character: fine under the no-real-likeness rule. Download to a work folder, then upload. The source
is 788×444, 24 fps, 549 frames (22.88 s), AAC stereo [setup]. The repo's `docs/` folder has the author's renders of
each piece (full canvas) and the final crop, for comparison.

## 4. Install steps

1. `& $PY -I "$CDR\scripts\comfy_server.py" status` ($CDR = the comfyui-design-renders skill folder; its `SKILL.md`
   sets up the `COMFY_*` variables). Don't touch the desktop app's queue or settings.
2. `git clone https://github.com/roycho87/geiru_context_suite` and
   `git clone https://github.com/bbaudio-2025/Comfyui-MMH3-UltimateExtend` into ComfyUI's `custom_nodes\` folder
   (under `COMFY_ROOT`), then `git checkout <pin>` in each. No pip.
3. Download §3.1 (and §3.2 if wanted) with curl and a generic User-Agent into your `loras` folder; check size and
   sha256.
4. Download the three workflows into this skill's `assets/` and check their sha256 (`assets/SOURCES.md`).
5. Start the headless server: `comfy_server.py start 8189 <server out>`. Check its log
   (`<parent of server out>\comfy8189_auto.log`) for import errors, and `/object_info` for every node type in §2.
   The desktop app sees the packs only after its next restart; the tests don't need that.
6. Make your own copies of the workflows (keep the downloads in `assets/` unchanged). Method A: loader names for your
   files (`scripts/repoint_models.py`, §6). Method B: the edits in spatial-extend-method.md §6 (in a browser).
7. Convert your copies to API prompts in a browser on the server (§6), upload the inputs with `POST /upload/image`,
   and run pieces with `scripts/run_piece.py`.

What the test machine installed on 2 Dec 2026 [setup]:

| Item | Pin / check |
|---|---|
| `geiru_context_suite` (git clone into `custom_nodes`) | commit a8b6edb4 = 1.1.20; no pip |
| `Comfyui-MMH3-UltimateExtend` (git clone into `custom_nodes`) | commit c84e0a39 = v0.0.2; no pip |
| Pika Flex FL2VA LoRA, Comfy-Org copy, top of `loras` | 1,956,172,304 bytes, sha256 `cc5453aeecd6189468409003fe4cf1b57e52ff3a830a0a154b87decbe07358b7` |
| lightx2v ref2v turbo 8-step LoRA, top of `loras` (for the B A/B) | 1,956,193,000 bytes, sha256 `6a56f41ab4229c9dd845b9501bbd475ee57e112d846cf2e819d534a1ae928c5a` |
| Own copies: ENDLESS (FL2VA and Ref2VA variants) and DEMO with re-pointed loaders; the method B copy (spatial-extend-method.md §6) | made from the pinned downloads; not included here |

Both packs imported on the headless server and every node type of the three workflows was in `/object_info`.

## 5. Test plan and results

Run on 2 Dec 2026 on the headless server (8189), example inputs, RTX 5090 32 GB with ~6.5 GB held by desktop apps
and the idle server, PCIe Gen5 x8 [setup]. Checked by measurement: frames extracted with ffmpeg, then numpy/OpenCV
(PSNR, motion, luma) and CLIP ViT-L/14 as a stand-in for looking; contact sheets were also looked at by eye.

| # | Test | Pass when | Result [setup] |
|---|---|---|---|
| 0 | node types and model names load (`/object_info`, a dry queue that fails fast on a missing file) | all present | **pass** |
| 1 | Method A piece 1 as published: example inputs, 192 frames, seed 545021679476752, FL2VA + Flex FL2VA | strip unchanged; the character follows the strip; compare with the repo's `docs/2_piece1_full_canvas.mp4` | **pass**. Strip vs source 24.5 dB PSNR (author's render 25.9: the strip is VAE-encoded, not redrawn; the drawn part vs the author's is 13–19 dB). Strip↔bottom motion correlation 0.93 (author 0.92). The source's hard cut at frame 88 lands at frame 84 in the bottom (author 82). CLIP finds the pink-haired character in the bottom (strip: not) and no split screen; by eye: character swapped in the source's pose, close to the author's piece 1. Crop 1472×832, 192 frames, 8.00 s, AAC stereo |
| 2 | Same piece on Ref2VA + Flex Ref2VA | identity and sync vs test 1, side by side | **pass, no clear winner**. Cut lands on frame 88 exactly; motion correlation 0.91; CLIP similarity to the sheet 0.529 (FL2VA 0.513); bottom luma 86.9 (FL2VA 89.0). Same speed |
| 3 | Pieces 2 and 3 (ENDLESS with explicit piece numbers and the DEMO's starts, seeds and prompts) | no seam at the joins, strip not redrawn on piece 2+, brightness of piece 3 close to piece 1 | **pass, one note**. Strip 24.4–24.5 dB on all pieces. Held 22 frames decode the same across joins (37–38 dB). Bottom luma 89.0 / 88.9 / 88.5 (piece 3 / piece 1 = 0.994; against the brightening source 0.952, author 0.935). Join 1: no step beyond the source's own cadence. Join 2: piece 2's bottom almost freezes for its last ~6 frames while the source camera dips, then piece 3 moves on: a small step (troubleshooting.md §1). Console: Keystone loaded clip 1, route Sage. By eye: same character over all three pieces |
| 4 | Decode one saved piece latent with int8, stock fp16 and MT VAE | pick a decoder | **keep int8**. int8 = fp16 (39 dB apart, same sharpness), int8 30 s vs 50 s; MT 0.35 dB closer to the source in the strip but softer (Laplacian variance −12 %) and +1.2 luma |
| 5 | Method B without the GGUF encoder and turbo LoRA (spatial-extend-method.md §6, option 1) on a 124-frame game clip and the example sheet | right half follows the left; then crop and save | **pass, one note**. Left half = the source (31.0 dB); motion correlation left ↔ right 0.71 / 0.81 on two seeds; the camera pan is followed (−91 / −65 px vs −86 px); CLIP finds the sheet's character on the right (0.765 / 0.693). By eye: action and timing carried over, but not the facing direction (back view in the source, front view drawn). Two traps fixed in the copy: the divider bleeds into x 512–515, so crop at x 520 (504×768); the added crop save lacked its h264 options. Option 2 as published (turbo LoRA): sharper, but followed the motion worse (−0.13 / 0.34) |
| 6 | head_chunks 14 vs 4 on one piece | speed and peak VRAM; keep the faster one that doesn't run out | **not run**; 14 fits (no out-of-memory in any piece) |

Record per test: run time, peak VRAM (`nvidia-smi`), the console lines from Geiru (route, keystone share) and any
error (`scripts/run_piece.py` records all of these). Free the server afterwards (`comfy_server.py unload`).

### Measured time and memory [setup]

| Run | Frames | Wall time | Sampling | Peak VRAM (whole card) |
|---|---|---|---|---|
| A piece 1 FL2VA (first run: model 20 GB + encoder 26 GB loaded) | 192 | 481 s | 5:26 (6 steps, 54 s/step) | 31,747 MiB |
| A piece 2 FL2VA + Keystone Attention | 209 | 922 s | 12:14 (122 s/step) | 31,680 MiB |
| A piece 3 FL2VA + Keystone Attention | 192 | 562 s | 7:15 (73 s/step) | 31,712 MiB |
| A piece 1 Ref2VA (other 21 GB model loaded) | 192 | 446 s | 5:12 (52 s/step) | 31,700 MiB |
| VAE decode only, 192 frames 1472×1280 | | int8 30 s, fp16 50 s, MT 50 s | | no out-of-memory |
| B option 1, 1024×768 (first run, loads Ref2VA + encoder) | 124 | 125 s | 0:59 (6 steps, 9.9 s/step) | 31,621 MiB |
| B option 1, other seed | 124 | 115 s | 1:18 (13 s/step) | 31,901 MiB |
| B option 2 as published, two seeds | 124 | 100 s, 105 s | 1:22 (8 steps, 10.4 s/step) | 31,730 / 31,566 MiB |

- The 3-piece chain took 32.8 min for 22.9 s of video; the author's demo took 44 min on a 16 GB 5070 Ti [readme].
- The card was full on every piece (ComfyUI's dynamic VRAM loading: "19995MB Staged"); nothing ran out of memory and
  VAE decode never fell back to tiles. Mean power 320–380 W.
- Keystone Attention (pieces 2+) costs **~38 % per step** at 192 frames (steps 2–6: 71 vs 51 s), not the 5–10 % of
  the tooltip: its 13 blocks also leave sparse attention.
- 209 frames: 111 s per step against 71 s at 192 (+57 %), but its steps were uneven (72 to 185 s), so memory pressure
  or another app on the card may have added to it; one sample. Prefer 192-frame pieces on a card like this until
  measured again.
- Steps inside the sparse window (40–90 %) took ~40 s, the others ~64 s (Ref2VA run).
- About 2–3 min per run go to the text encoder (prompt and both references at `max`), VAE encode/decode and saving.
- After `comfy_server.py unload` no ComfyUI process was left on the GPU.

## 6. Running from scripts

- Uploads: `POST /upload/image` for the video, sheet and stills (VHS lists videos uploaded that way).
- The chain's latents and piece videos go to the **server's** output folder; render a whole chain on one server.
- The browser-only counter increment does not happen through the API (chaining-and-drift.md §6); `run_piece.py` sets
  the number and the counter to fixed.
- `"front": true` is for small urgent graphs only; a chain piece should queue normally.

### API prompts

The UI → API conversion is done by the frontend, so it needs a browser on the server. How the test copies were
converted [setup]:

1. Stage the UI JSON in ComfyUI's user folder: `POST /api/userdata/<folder>%2F<name>.json` with the file as body (it
   lands in `<COMFY_ROOT>\user\default\<folder>\`).
2. Open `http://127.0.0.1:8189` in a browser and run in its developer console: fetch that file, `await
   app.loadGraphData(wf)`, `const p = await app.graphToPrompt()`, then `POST` `JSON.stringify(p.output)` to
   `/api/userdata/<folder>%2F<name>_api.json`.
3. Copy the `_api.json` files out and delete the staging folder (it lives in ComfyUI's user folder).

For method B the graph was also edited in that page before saving, with the LiteGraph API (remove nodes,
`LiteGraph.createNode`, connect, set widget values), then `app.graph.serialize()` gave the UI copy and
`app.graphToPrompt()` the API copy (spatial-extend-method.md §6). Redo the conversion after any change made in the
browser; small value changes (a crop size, a VHS option) can be made by hand in both files instead.

ENDLESS node ids after `graphToPrompt` (the workflow's own ids; subgraph nodes keep their subgraph prefix): "1"
counter, "2" frames, "3" chain folder, "4" VHS_LoadVideo, "5" start expression, "6" sheet, "7" stills, "8" prompt, "9"
seed, "31" H3 node; "57:10".."57:20" models and sampler, "58:*" canvas, "59:34".."59:38" Geiru chain, "60:40" sampler,
"61:42" Save Latent, "61:44" VAE decode, "61:45" crop, "61:46" trim, "61:48" SaveVideo [setup]. In the DEMO the piece
prompts are nodes "18", "51", "84". Method B (test copy): source in node 11, tile prompts and refs in node 31's
`tile_data`, seed in node 22.

### Scripts

| Script | Does | Tested |
|---|---|---|
| `scripts/repoint_models.py <a\|a-ref2va> <upstream.json> <out.json>` | copies an upstream UI workflow with the loader names re-pointed to files at the top of each models folder (exact string values only; notes untouched). `a` = FL2VA + Flex FL2VA, `a-ref2va` = Ref2VA + Flex Ref2VA; edit its maps if your names differ | offline tests; made the test copies |
| `scripts/run_piece.py <endless_api.json> --piece N [--frames --start --stills --seed --prompt-file --chain --label --log] --results <runs.jsonl>` | sets one piece (number fixed, frames, start, Picture 2, prompt, seed, chain folder), adds a SaveVideo of the full canvas (`video/<chain>/full_canvas_NN`), queues on 8189, waits, samples `nvidia-smi` every 2 s, appends one JSON line (status, seconds, peak VRAM, mean power, outputs, console lines, errors) | offline tests; ran 4 pieces on the test machine |
| `scripts/run_piece.py <any_api.json> --as-is --results <runs.jsonl> [--label --log]` | queues the API prompt unchanged, with the same waiting and measuring; `"piece": null` in the results line | offline tests; ran method B 5 times |

`--log` is the server's console log (`comfy_server.py` writes `<parent of server out>\comfy8189_auto.log`); the
results line then keeps its Geiru and MMH3 lines. Tests, from this skill's folder:
`uv run --no-project --with pytest --with requests python -m pytest scripts/tests -q`.

`run_piece.py` waits until the piece is done (8–16 min on the test machine), so start it detached and check the
results file:

```powershell
$PY = $env:COMFY_PYTHON; $S = "<this skill's folder>"; $W = "<work folder>"
Start-Process $PY -ArgumentList "-I", "`"$S\scripts\run_piece.py`"", "`"$W\ENDLESS_api.json`"",
  "--piece", "2", "--frames", "192", "--start", "170", "--stills", "my_stills2.png", "--seed", "123",
  "--prompt-file", "`"$W\prompt2.txt`"", "--chain", "my_chain", "--log", "`"<parent of server out>\comfy8189_auto.log`"",
  "--results", "`"$W\runs.jsonl`"" -RedirectStandardOutput "$W\p2.out.txt" -RedirectStandardError "$W\p2.err.txt" -WindowStyle Hidden
```

What to read in the console on piece 2+: `[Geiru Keystone] source clip 1 loaded from <chain>`, `keystone (clip 1
latent 0) -> latent 0`, `[Geiru Keystone Attention] balanced attention: Sage` and the share line (1.7 % → 7.4 % on
piece 2, 2.0 % → 10.8 % on piece 3 in the test). Never: "no source clip latent - latent passed through".

### Join the pieces

Stream copy joins the **video** fine (549 = 192 + 187 + 170 frames), but not the sound: each piece's AAC starts with
its own priming, the concat demuxer keeps it, and the sound runs **~33 ms later per join** (measured 23 / 57 / 91 ms
in pieces 1 / 2 / 3; re-encoding the joined sound still gave 23 / 34 / 44 ms) [setup]. Every piece's sound is the
source's sound for its span, so take it from the source (0 ms at every join, measured):

```powershell
# list.txt: one line per piece in order:  file 'video/<chain>/piece_00001_.mp4'
& $FF -f concat -safe 0 -i list.txt -ss <first start / 24> -i <source.mp4> -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t <total frames / 24> joined.mp4
```

For the example: start 0, 549 frames → `-t 22.875`.
