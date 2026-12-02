# Method B: spatial extend (outpainting a video)

Source: r/StableDiffusion post 1wh43wk "An easier way to control pose in MiniMax H3" (the handle was not in the pasted
text), its workflow https://pastebin.com/BUBUJpwK (download it as `assets/pastebin_BUBUJpwK.json`, see
`assets/SOURCES.md`; frontend 1.52.7, no licence stated, so not included) and the node pack
https://github.com/bbaudio-2025/Comfyui-MMH3-UltimateExtend (v0.0.2, commit c84e0a3 of 18 Sep 2026, MIT, "work in
progress: sockets, parameters and on-disk formats may still change"). [wf] = read from the pastebin JSON, [code] =
read in the pack, [setup] = installed and run on the test machine on 2 Dec 2026 (§5, §6).

## Contents
1. The idea
2. The pack's nodes
3. The pastebin workflow, node by node
4. Layout, masks and sound (from the code)
5. Cost (measured)
6. Running it without the GGUF encoder and the turbo LoRA (tested)
7. Limits

## 1. The idea

The author's earlier trick with Flux ControlNet, moved to video: give the model a clip, outpaint it sideways, and
prompt so the new half is the wanted character doing what the original half does. No pose extraction, and it holds up
when body proportions differ a lot; the cost is a wider video and more VRAM [post]. It is the same principle as
method A (source pinned by a noise mask, the rest drawn), arranged left/right instead of top/bottom.

## 2. The pack's nodes [code]

| Node | Role |
|---|---|
| MMH3 Spatial Tile Editor | Dock-panel editor (JS) that writes a `tile_data` JSON: plan (`horizontal_alternating`, `vertical_alternating`, `4_quadrants_expand`), per tile width, height, overlap, fade, prompt, negative, reference images, `cond_mode` FL2VA or Ref2VA, `ref_source` crop/own. Also `base_prompt` / `base_negative` shared by all tiles |
| MMH3 Spatial Extend Video | Builds each tile's conditioning from the config, samples the tiles in order and merges them into one AV latent. `latent_tile_0` (optional) = an existing latent used as tile 0 without sampling |
| MMH3 Sample Params | A HIGH stage (model, sigmas, sampler, cfg) and an optional LOW stage (no noise added, split sigma → 0) |
| MMH3 Mask Preview, MMH3 Last Quadrant Patch | mask preview; a fix for the 4-quadrant layout |
| MMH3 Latent Preview (approx) | fast preview with a tiny VAE (`taeh3*` in `models/vae_approx`, optional) |
| MMH3 Temporal Tile Editor / Temporal Extend Video / Temporal Overlap Params / Overlap Simple | the pack's other half: one long video as a chain of segments with re-rolls, sessions on disk and four seam presets (high continuity, low deterioration, soft restart, H3 video reference). Not used by the pastebin |

No Python requirements (`dependencies = []`); it imports torch, torchaudio, av, numpy, PIL and aiohttp, all present in
ComfyUI's environment in the original setup, and names from `comfy_extras.nodes_minimax_h3`, all of which exist in
ComfyUI 0.46 [setup: static check]. No node ID clashes with the packs installed there [setup]. Nothing is downloaded
at runtime [code].

## 3. The pastebin workflow, node by node [wf]

| Node | Settings |
|---|---|
| VHS_LoadVideo | the author's clip, force_rate 24, frame_load_cap 124, skip_first_frames 910 |
| ImageResizeKJv2 | 512×768, lanczos, crop center, divisible by 2, cpu |
| INTConstant "Isolation Width (Pixel)" | 1 |
| EmptyImage "Set Color of Isolation" | width = 1, height = 768 (from the resize), white |
| ComfyMathExpression | `a - b` = 512 − 1 = 511 |
| ImageCompositeMasked | the 1 px white line at x 511 (right edge of the source) |
| VAEEncode + VAEEncodeAudio → LTXVConcatAVLatent | the source picture and its sound as one AV latent → `latent_tile_0` |
| UNETLoader | `minimax_h3_ref2va_pruned_int8_convrot` |
| ReservedVRAMSetter (pack ComfyUI-ReservedVRAM) | 0.8, auto, … between the UNET and the LoRA |
| LoraLoaderModelOnly | `minimax_h3\minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16` 1.0 → model_high and the scheduler |
| LoraLoaderModelOnly | `minimax_h3\minimax_h3_fl2v_turbo_4step_v1.2_768p_comfyui_bf16` 1.0, **output not connected** |
| BasicScheduler | simple, 8 steps, denoise 1 |
| KSamplerSelect | euler |
| MMH3SampleParams | cfg_high 1 (LOW stage unused) |
| CLIPLoaderGGUF | `qwen3vl_32b_minimax_h3-Q4_K_M.gguf`, type minimax |
| VAELoader | `minimax_h3_video_vae_int8_convrot`, `minimax_h3_audio_vae_fp32` |
| Seed (rgthree) → RandomNoise | 655525222162567 |
| MMH3SpatialTileEditor | plan horizontal_alternating, 2 tiles. Tile 0: 512×768, FL2VA, no refs. Tile 1: **1024×768, overlap_w 512**, fade_w 0, Ref2VA, ref = the author's character picture, prompt "Use <Picture 1> as reference frames. The anime chibi girl … is dancing on sunny beach. The girl's pose, action and movements are the same as the man at left side." |
| MMH3SpatialExtendVideo | length 124, ref_image_size match, masked_area_noise 0, fade_impl mask, init_content_weight 1, fade_mode flat, flat_fade_value 0.5, ref_mode use_ref_image, overlap_mode later, overlap_blend overwrite, second_pass_mode unmasked |
| VAEDecode + VAEDecodeAudio → VHS_VideoCombine | 24 fps, h264-mp4, crf 19, yuv420p, **save_output false** (temp only) |
| VHS_SelectImages "0" → ImageCropV2 (x 512, 512×768) → PreviewImage | a preview of frame 0's right half |

The Note in the graph: tile width twice the control video's (multiple of 32), height and overlap equal to the control
video's height and width; reference images are picked from ComfyUI's input folder.

## 4. Layout, masks and sound [code]

- Horizontal alternating offsets: tile 1 starts at (right edge of tile 0) − overlap = 512 − 512 = 0, so tile 1 covers
  the whole 1024×768 canvas and its left half is tile 0.
- With `latent_tile_0` connected, tile 0 is not sampled; the frame count comes from that latent (124 frames → 37
  latent frames) and `length` is ignored.
- Tile 1's starting latent has tile 0 copied into its overlap band; its noise mask is 0 there (fade 0 = a hard edge)
  and 1 elsewhere. The audio mask for tiles after the first is 0, so the **source's sound is held** and comes out as
  the result's sound (through one audio VAE round trip). Measured [setup]: in sync (−2.4 ms), same loudness, but
  32 kHz instead of the source's 44.1 kHz and a little duller (99 % of the energy below 3.4 kHz instead of 4.1 kHz).
- Overlap later + overwrite: tile 1's values win in the band, which are the frozen source anyway.
- All tile sizes, overlaps and fades must be multiples of 32; the editor rounds them, the node raises an error.
- Fade options (`flat` band at 0.5, `gradient`, `hybrid`, `qsample_init`) only matter when `fade_w` > 0; the code
  notes that soft mask bands can give mosaic-like artefacts on H3.

## 5. Cost

1024×768 × 124 frames = 37 × 24 × 32 = **28,416** video tokens (plus one reference at `match`, ≈ the canvas area).
That is less than a stock 1344×768 clip (37,296) and about a quarter of one method-A piece (≈105k). The "more VRAM"
in the post is relative to rendering only the 512×768 result (14,208 tokens) [my arithmetic].

Measured on the test machine [setup] (headless server on 8189; RTX 5090 32 GB shared with desktop apps):

| Run | Wall time | Sampling | Peak VRAM (whole card) |
|---|---|---|---|
| option 1, first run (loads Ref2VA 21 GB + encoder 27 GB) | 125 s | 59 s, 6 steps at ~9.9 s | 31,621 MiB |
| option 1, other seed (models loaded) | 115 s | 78 s, 6 steps at ~13 s | 31,901 MiB |
| option 2 as published, two seeds | 100 s, 105 s | 82 s, 8 steps at ~10.4 s | 31,730 / 31,566 MiB |

About 2 min per clip whatever is loaded: the spatial node encodes its conditioning again on every run, and the card
fills up as with method A. Compare one 192-frame method-A piece there: 7.5–9.5 min.

## 6. Running it without the GGUF encoder and the turbo LoRA (tested 2 Dec 2026)

The original setup had no GGUF encoder; the lightx2v ref2v 8-step LoRA was downloaded for the A/B (setup.md §3.2).
Two ways, both run [setup]:

1. **Nothing to download** (recommended): Ref2VA + Pika Flex Ref2VA, lcm, the 6 Flex sigmas.
2. **As published**: the same copy with the lightx2v turbo LoRA, euler, simple, 8 steps.

### The test copy (option 1)

The edited workflow itself is not included (it is derived from the unlicensed pastebin). Make your own from the
download with these changes [setup]:

| Node (id in the pastebin) | Change |
|---|---|
| CLIPLoaderGGUF (1), ReservedVRAMSetter (4), unconnected FL2V turbo LoRA (5), BasicScheduler (18) | removed |
| UNETLoader (3) → LoraLoaderModelOnly (2) | `minimax_h3_ref2va_pruned_int8_convrot` → `pika_h3_flex_ref2va_v1_bf16` 1.0 |
| CLIPLoader (new, 36 in the test copy) | `qwen3vl_32b_minimax_h3_int8_convrot`, type minimax |
| ManualSigmas (new, 37) → `sigma_high` | `1.0, 0.972973, 0.923077, 0.8, 0.571429, 0.333333, 0.0` |
| KSamplerSelect (19), MMH3SampleParams (17) | lcm; cfg 1 |
| VHS_LoadVideo (11) | your uploaded clip, skip 0, cap 124, **format `None`** (troubleshooting.md §5) |
| Tile Editor (31) | tile 1: ref image = your uploaded character picture, a new two-sided prompt (below) |
| VHS_VideoCombine (15) | full canvas, a filename prefix of your choice (the test used `method_b/full`), `save_output` on |
| ImageCrop (new, 38) → VHS_VideoCombine (new, 39) | crop **504×768 at x 520** (not 512×768 at 512: see §7), prefix e.g. `method_b/crop`, h264 crf 19 yuv420p with `pix_fmt`, `crf`, `save_metadata`, `trim_to_audio` set, the decoded sound, `save_output` on |
| Seed (22) | 655525222162567 (as published) |

How the test copy was made: the pastebin JSON was staged in ComfyUI's user folder (`POST /api/userdata/…`, setup.md
§6), loaded in a browser on the server, edited with the LiteGraph API (remove nodes, `LiteGraph.createNode`, connect,
set widget values), then saved twice: `app.graph.serialize()` for the UI copy and `app.graphToPrompt()` for the API
copy. The crop size and node 39's h264 options were fixed afterwards by hand in both files (same values in both).

Tile 1's prompt (full text in prompting.md §6): "Use <Picture 1> as reference frames. The frame is split in two by a
thin white vertical line. The left half shows third-person game footage of a woman in a red swimsuit and a blue visor
… The right half shows the 3D game woman from <Picture 1>: <appearance> … Her pose, action and movements are the same
as the woman at left side, in sync, from the same camera angle." Describe both halves; the left one generically.

Option 2 from the API copy (no browser needed): node 2 `lora_name` =
`minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors`; node 19 `euler`; add node 18 BasicScheduler
(simple, 8, denoise 1, model from node 2) as `sigma_high`; delete node 37.

### Test and results [setup]

Source: 124 frames, 512×768, 24 fps with sound, cut from the repo's example source (`h3sbs_gta_source.mp4`, setup.md
§3.4) at 8.0–13.17 s and cropped to a portrait of the woman at the railing (x 110, 296×444, scaled up 1.73× with
lanczos); the camera pans slowly. Character: the example sheet. Queued with `scripts/run_piece.py --as-is`.

| Check | Option 1 (seeds 1 / 2) | Option 2 as published (seeds 1 / 2) |
|---|---|---|
| left half vs the source (PSNR) | 31.0 / 31.0 dB | 30.8 / 30.8 dB |
| motion correlation left ↔ right | 0.71 / 0.81 | −0.13 / 0.34 |
| camera pan, left −86 px | right −91 / −65 px (dx correlation 0.64 / 0.81) | right −44 / −62 px (−0.07 / 0.23) |
| CLIP: right half vs the sheet; "pink-haired polka-dot woman" | 0.765 / 0.693; 85 % / 76 % | 0.737 / 0.717; 88 % / 88 % |
| sharpness of the right half (Laplacian variance; left half ≈ 235) | 148 / 148 | 225 / 163 |
| time | 125 s (cold) / 115 s | 100 s / 105 s |

How these were measured: frames read with OpenCV; PSNR of the left 511 columns against the uploaded clip; motion =
mean absolute frame-to-frame change of each half; camera pan = summed mean Farnebäck optical flow of each half (at
half size); CLIP ViT-L/14 similarity to the sheet and zero-shot labels as a stand-in for looking.

Both put the character from the sheet on the right and keep the left as the source. Option 1 follows the source's
motion and camera better on both seeds; option 2 is sharper. Keep option 1 (no download); try option 2 when detail
matters more than sync.

By eye [setup]: the action and its timing carry over (she raises the cup and sips when the source woman does), but the
**body orientation does not**. The source woman stands with her back to the camera; option 1 drew the character facing
the camera, and option 2 drew her side-on, both framed closer than the source, even though the prompt said "from the
same camera angle". The numbers above miss this. Method A on the same footage kept the back view. So method B copies
action and timing, not the pose's facing direction. With a back or side view in the source, say the facing direction
outright in tile 1's prompt (e.g. "seen from behind, her back to the camera") [untested], or use method A.

To run another clip: upload the source (512×768, 124 frames) and the character picture with `POST /upload/image`, set
them in node 11 and in tile 1's `ref_images` inside node 31's `tile_data`, rewrite tile 1's prompt there, and queue
your API copy with `scripts/run_piece.py --as-is`. Outputs (server output folder): `<prefix>_*`; VHS writes a silent
`.mp4`, an `-audio.mp4` and a first-frame `.png` for each save.

## 7. Limits

- One clip of about 5 s (124 frames; H3's trained range is ~124–362 frames [code tooltip]). Longer needs the temporal
  nodes or method A's chain; that combination is untested.
- The pastebin as shipped saves only a temp preview of the full 1024-wide video, and its crop is a frame-0 preview;
  the test copy saves both (§6).
- The 1 px white line at x 511 does not stay there: after decoding it shows at **x 512–515** (luma ~190–225 against
  ~100), inside the drawn half, on every run [setup]. A crop at x 512 starts with that stripe; crop at x 520 (504
  wide).
- Output 504×768 (512×768 with the stripe), 24 fps. A portrait crop of a 444-high source is an upscale (1.73× in the
  test), so the left half is soft and the drawn half follows it; use a source at least 768 px tall when there is one.
- The sound is the source's after one audio VAE round trip: 32 kHz, slightly duller (§4). For the source's own sound,
  mux it in: `& $FF -i crop.mp4 -i source.mp4 -map 0:v -map 1:a -c:v copy -c:a aac out.mp4` (124 frames kept, 0 ms
  offset measured; `-shortest` drops the last frame because the sound is 12 ms shorter) [setup].
- Method B copies action and timing, not the facing direction (§6, by eye) [setup].
- The Tile Editor is a browser panel. Through the API, edit its `tile_data` JSON string directly [setup].
- Reference images are looked up by name in the input folder [code]; a missing one stops the run with "Reference
  images not found in input folder".
- The README calls the spatial node "still under development".
