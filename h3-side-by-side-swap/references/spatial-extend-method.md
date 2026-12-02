# Method B: spatial extend (outpainting a video)

Source: r/StableDiffusion post 1wh43wk "An easier way to control pose in MiniMax H3" (the handle was not in the pasted
text), its workflow https://pastebin.com/BUBUJpwK (download it as `assets/pastebin_BUBUJpwK.json`, see
`assets/SOURCES.md`; frontend 1.52.7, no licence stated, so not included) and the node pack
https://github.com/bbaudio-2025/Comfyui-MMH3-UltimateExtend (v0.0.2, commit c84e0a3 of 18 Sep 2026, MIT, "work in
progress: sockets, parameters and on-disk formats may still change"). [wf] = read from the pastebin JSON, [code] =
read in the pack. Not installed or run when this was written.

## Contents
1. The idea
2. The pack's nodes
3. The pastebin workflow, node by node
4. Layout, masks and sound (from the code)
5. Cost
6. Running it without the GGUF encoder and the turbo LoRA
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
  the result's sound (through one audio VAE round trip).
- Overlap later + overwrite: tile 1's values win in the band, which are the frozen source anyway.
- All tile sizes, overlaps and fades must be multiples of 32; the editor rounds them, the node raises an error.
- Fade options (`flat` band at 0.5, `gradient`, `hybrid`, `qsample_init`) only matter when `fade_w` > 0; the code
  notes that soft mask bands can give mosaic-like artefacts on H3.

## 5. Cost

1024×768 × 124 frames = 37 × 24 × 32 = **28,416** video tokens (plus one reference at `match`, ≈ the canvas area).
That is less than a stock 1344×768 clip (37,296) and about a quarter of one method-A piece (≈105k). The "more VRAM"
in the post is relative to rendering only the 512×768 result (14,208 tokens) [my arithmetic]. Expect it to run like
a normal short H3 clip; not measured.

## 6. Running it without the GGUF encoder and the turbo LoRA [untested]

The original setup had neither the GGUF encoder nor the lightx2v ref2v 8-step LoRA. Two ways:

1. **Nothing to download** (needs only the node pack): UNETLoader `minimax_h3_ref2va_pruned_int8_convrot` →
   LoraLoaderModelOnly `pika_h3_flex_ref2va_v1_bf16` 1.0 → `model_high`; `sigma_high` = ManualSigmas
   `1.0, 0.972973, 0.923077, 0.8, 0.571429, 0.333333, 0.0`; `sampler_high` = lcm; cfg 1. CLIPLoader (type minimax)
   with `qwen3vl_32b_minimax_h3_int8_convrot` or `_nvfp4_awq`. Delete ReservedVRAMSetter, the unused FL2V LoRA node
   and CLIPLoaderGGUF. This is Pika Flex's own 6-step recipe on Ref2VA, as in method A.
2. **As published**: download `minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16` (setup.md §3.2), keep
   euler / simple / 8 steps, and swap only the encoder loader.

Then: upload the source clip and the character picture with `POST /upload/image`, set them in VHS_LoadVideo and the
Tile Editor (tile 1's ref image), add ImageCrop 512×768 at x 512 after the decode and a save with `save_output` on.

## 7. Limits

- One clip of about 5 s (124 frames; H3's trained range is ~124–362 frames [code tooltip]). Longer needs the temporal
  nodes or method A's chain; that combination is untested.
- The output as shipped is a temp preview of the full 1024-wide video; the crop is only previewed for frame 0.
- The Tile Editor is a browser panel. Through the API, edit its `tile_data` JSON string directly.
- Reference images are looked up by name in the input folder [code]; a missing one stops the run with "Reference
  images not found in input folder".
- The README calls the spatial node "still under development".
