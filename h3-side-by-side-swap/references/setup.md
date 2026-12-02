# Setup

What the two methods need, where to get what is missing, how to install it, and a test plan. The "original setup"
columns record one machine on 2 Dec 2026, read only (nothing installed, downloaded into ComfyUI or run): ComfyUI
0.46.0 via Comfy Desktop, frontend 1.59.10, PyTorch 2.10.0+cu130, sageattention 2.2.0, no flash-attn,
triton-windows 3.6.0, Windows 10, RTX 5090 32 GB [setup]. Use them as a checklist for your own install.

"Your models folder" below means wherever ComfyUI looks for models: its own `models\` or a folder listed in your
`extra_model_paths` YAML.

## Contents
1. Models: workflow name → file
2. Nodes: workflow node → pack
3. What may be missing, with URLs, sizes, hashes, folders
4. Install steps
5. Test plan
6. Running from scripts

## 1. Models

The workflows use loader subfolders (`minimax_h3/`, `Minimax_h3/turbo/fl2va/`). If your files sit at the top of each
folder (as in the original setup), re-point every loader in your own copies of the workflows.

| Name in the workflow | Used by | File in the original setup (bytes) | Folder | State there |
|---|---|---|---|---|
| `minimax_h3/minimax_h3_fl2va_pruned_int8_convrot.safetensors` | A | same name (20,970,379,616) | `diffusion_models` | had |
| `minimax_h3_ref2va_pruned_int8_convrot.safetensors` | B, A-alt | same name (20,970,379,616) | `diffusion_models` | had |
| `Minimax_h3/turbo/fl2va/pika_h3_flex_fl2va_comfy_bf16.safetensors` | A | none | | **missing** (§3.1) |
| Flex Ref2VA (A-alt, B option 1) | | `pika_h3_flex_ref2va_v1_bf16.safetensors` (1,956,172,304; sha256 de3745ce…, identical to Comfy-Org's file) | `loras` | had |
| `minimax_h3/qwen3vl_32b_minimax_h3_int8_convrot.safetensors` | A | same name (27,141,342,152) | `text_encoders` | had |
| `qwen3vl_32b_minimax_h3-Q4_K_M.gguf` (CLIPLoaderGGUF) | B | none | | missing; use CLIPLoader type minimax with the int8 file or `qwen3vl_32b_minimax_h3_nvfp4_awq` (15,687,142,551) |
| `Minimax_h3/minimax_h3_video_vae_int8_convrot.safetensors` | A, B | same name (3,171,670,912; sha256 9bb2d96f…), **not** Comfy-Org's current build (2,811 MB) | `vae` | had, different build |
| (VAE alternatives) | | `minimax_h3_video_vae_fp16` (5,207,808,496), `minimax_h3_video_vae_mt_fp16` (5,207,808,528; encoder = stock) | `vae` | had |
| `Minimax_h3/minimax_h3_audio_vae_fp32.safetensors` | A, B | same name (605,254,808); MT version 605,254,832 | `vae` | had |
| `minimax_h3\minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors` | B | none | | missing, optional (§3.2) |
| `minimax_h3\minimax_h3_fl2v_turbo_4step_v1.2_768p_comfyui_bf16.safetensors` | B, unconnected | none | | not needed |

Other H3 turbo LoRAs were not tried with the side by side; the author says "pretty much any turbo should work"
[post].

## 2. Nodes

| Node types | Pack | State in the original setup |
|---|---|---|
| H3ClownShotCounter, H3ClownContextExperimental, H3ClownContextNoise, H3ClownKeyframe, GeiruKeystoneAttention, GeiruLoadLatent, GeiruSaveLatent, GeiruH3ContextTrimExperimental | geiru_context_suite | **missing** |
| MMH3SpatialTileEditor, MMH3SpatialExtendVideo, MMH3SampleParams | Comfyui-MMH3-UltimateExtend | **missing** |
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

Target: your models folder's `loras\`. Licence: MiniMax H3 Community License Agreement (model derivative, Mellis,
Inc. / Pika); keep it in mind for any redistribution. Strength 1.0. Not to be confused with
`Pika-Labs/Pika-H3-Flex-Turbo-LoRA` (fusions with other distills, 2/4/8 steps, 3.9 GB each), which the workflow does
not use.

### 3.2 lightx2v Ref2V turbo 8-step (method B as published, optional)

`https://huggingface.co/lightx2v/Minimax-h3-Turbo/resolve/main/minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors`,
1,956,193,000 bytes, sha256 `6a56f41ab4229c9dd845b9501bbd475ee57e112d846cf2e819d534a1ae928c5a`, to your `loras`
folder. Method B also runs without it (spatial-extend-method.md §6).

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
author's original character: fine under the no-real-likeness rule. Download to a work folder, then upload.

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
6. Make your own copies of the workflows (keep the downloads in `assets/` unchanged): loader names for your files,
   the FL2VA LoRA name, encoder and VAE choice, ReservedVRAMSetter and the unused LoRA removed (B), B's output cropped
   and saved.
7. For API runs, convert with the browser (in the ComfyUI page's developer console, `app.loadGraphData(json)` then
   `app.graphToPrompt()`) and set the piece number per run.

## 5. Test plan

| # | Test | Pass when |
|---|---|---|
| 0 | node types and model names load (`/object_info`, a dry queue that fails fast on a missing file) | all present |
| 1 | Method A piece 1 as published: example inputs, 192 frames, seed 545021679476752, FL2VA + Flex FL2VA | strip unchanged; the character follows the strip; compare with the repo's `docs/2_piece1_full_canvas.mp4` |
| 2 | Same piece on Ref2VA + Flex Ref2VA (no extra download if you have those) | identity and sync vs test 1, side by side |
| 3 | Pieces 2 and 3 (ENDLESS with explicit piece numbers, or the DEMO) | no seam at the joins, strip not redrawn on piece 2+, brightness of piece 3 close to piece 1 (mean luma of matching frames) |
| 4 | Decode one saved piece latent with int8, stock fp16 and MT VAE | pick a decoder; MT and fp16 latents are interchangeable |
| 5 | Method B with the files you have (spatial-extend-method.md §6, option 1) on a 124-frame game clip and an original character | right half follows the left; then crop and save |
| 6 | head_chunks 14 vs 4 on one piece | speed and peak VRAM; keep the faster one that doesn't run out |

Record per test: run time, peak VRAM (`nvidia-smi`), the console lines from Geiru (route, keystone share) and any
error. Free the server afterwards (`comfy_server.py unload`).

Estimates for the original setup [untested]: one 192-frame piece at 1472×1280 is ≈105k video tokens plus ≈12k
reference tokens at `max`. The author needed 10–16 min per piece on a 16 GB 5070 Ti with nothing else on the card.
The RTX 5090 is faster, but there desktop apps held ~5–7 GB and the card ran at PCIe Gen5 x8, so the 21 GB model plus
activations would not fit whole and weights would stream: expect a full VRAM bar and 6–15 min per piece, 20–45 min
for the demo. The int8 text encoder (27 GB) runs once per run and is swapped out; the nvfp4 one (15.7 GB) loads
faster. Method B (≈28k tokens) should take about as long as an ordinary 5 s H3 clip.

## 6. Running from scripts

- Uploads: `POST /upload/image` for the video, sheet and stills (VHS lists videos uploaded that way).
- The chain's latents and piece videos go to the **server's** output folder; render a whole chain on one server.
- The browser-only counter increment does not happen through the API (chaining-and-drift.md §6).
- `"front": true` is for small urgent graphs only; a chain piece should queue normally.
