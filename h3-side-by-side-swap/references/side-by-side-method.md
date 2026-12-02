# Method A: the side-by-side chain

Source: r/StableDiffusion post "Character swaps with H3, no LoRAs, no Viggle, no ..." by u/000TSC000, and the repo
https://github.com/LucianoCirino/h3-side-by-side-chain (commit 402198e, 2 Dec 2026; no licence file). Everything
marked [wf] was read from `assets/H3_side_by_side_ENDLESS.json` and `assets/H3_side_by_side_DEMO_3pieces.json`
(not included: download them first, `assets/SOURCES.md`); [readme] / [post] are only the author's word; [setup] was
measured in a test on the test machine (2 Dec 2026, the 3-piece example through ENDLESS with the DEMO's starts, seeds
and prompts; setup.md §5).

## Contents
1. The canvas and the pin
2. Sizes, tokens and why they are what they are
3. References
4. ENDLESS, node by node
5. DEMO (3 pieces), and how it differs
6. Outputs on disk
7. The example inputs
8. Post vs workflow: what differs

## 1. The canvas and the pin

Per frame, inside the subgraph "Side by side canvas" [wf]:

| Node | Setting | Effect |
|---|---|---|
| ImageScale | lanczos, 788×444, crop disabled | the source is **stretched** to 788×444 (≈16:9; a 4:3 or portrait source gets distorted: letterbox it first) |
| EmptyImage | 1472×1280, batch = frames, colour 0 | black canvas |
| ImageCompositeMasked | x 342, y 0 | source centred at the top ((1472 − 788) / 2 = 342) |
| EmptyImage | 1472×4, colour 16777215 | a white line |
| ImageCompositeMasked | x 0, y 444 | line under the source (rows 444–447) |
| VAEEncode | video VAE | whole canvas to latent |
| SolidMask 1 (1472×1280) × SolidMask 0 (1472×448), MaskComposite multiply at 0,0 | | mask: rows 0–447 = 0 (kept), rows 448–1279 = 1 (drawn) |
| SetLatentNoiseMask | | the pin |

Then, in the main graph, `LTXVConcatAVLatent` joins this pinned video latent with the **fresh audio latent** from
`MiniMaxH3ReferenceToVideo` (its empty AV latent, split by `LTXVSeparateAVLatent`) [wf]. So the picture is pinned
and the sound is generated (and later thrown away, see §6).

The mask is pixel-sized; the sampler resizes it to the latent. Geiru nodes before 1.1.18 reset such a mask to all
ones from piece 2 on, which redrew the original strip; PR #10 (by the side-by-side author, merged 1 Dec 2026) fixed
that [code, PR text]. Hence "Geiru up to date" in the README.

H3 handles a per-token noise mask natively: a kept token stays the encoded source at every step and the model is told
its noise level [code: nodes_minimax_h3, Geiru notes]. That is why no inpainting model or ControlNet is needed.

## 2. Sizes, tokens and why

- **32-px grid.** The video VAE downsamples 16× and H3 patches 1×2×2, so one token is 32×32 px [code]. 1472 = 46 × 32,
  1280 = 40 × 32, the pin boundary 448 = 14 × 32 and the drawn part 832 = 26 × 32: the pin ends exactly on a token
  row. Keep any new layout on that grid.
- **Frames.** H3 lengths are 17n + 5; latent frames = ((frames − 5) / 17) × 5 + 2 [code]. 192 frames → 57 latents;
  22 frames → 7 latents; 209 → 62.
- **Tokens per piece** (my arithmetic from the code): 192 frames × 1472×1280 = 57 × 40 × 46 = **104,880** video
  tokens; 209 frames = 114,080. References at `max` add about 6,100 each (sheet 3072×2048, stills 1920×3232). A stock
  124-frame 1344×768 clip is 37,296. So one piece is about 3× the tokens of a normal H3 clip, and attention grows
  faster than that: this is why the memory and speed patches are there.
- **Why a strip and not half/half.** The original only has to be big enough to read the motion. 35 % of the height
  for the guide leaves 65 % (1472×832, near 16:9) for the result [readme]. "Half" in the post is loose wording.
- **Line.** The 4 px white line marks the border so H3 reads a split screen; the prompt names it ("divided by a thin
  straight horizontal line") [wf]. It sits inside the pinned rows, so it never appears in the crop.

## 3. References

`MiniMaxH3ReferenceToVideo` [wf]: width 1472, height 1280, length = FRAMES (the 124 in the widget is overridden by
the link), `ref_image_size` max, `ref_image_0` = Picture 1, `ref_image_1` = Picture 2, prompt from the text node. The
node itself only builds the conditioning and an empty AV latent [code].

- At `max`, refs are scaled to a 2048 px short edge (down only) and VAE-encoded; reference tokens ride through every
  step, so this costs time each step [code tooltip]. `match` scales them to the canvas area instead.
- Picture 1 = character sheet: several angles of one character on one image. Unlike SCAIL-2 (which needs the sheet
  cut up), H3's reference path takes the sheet whole [wf]; that worked in the test with the 3088×2048 example sheet
  [setup].
- Picture 2 = background stills of **this** piece, stacked into one tall image. Optional [readme].
- The model is FL2VA, but the conditioning node is Reference-to-Video. The author says Ref2VA works for this too
  [readme]; Pika describes its FL2VA adapter as being for text and first/last frames, its Ref2VA adapter for
  references (Pika comfy README). Both worked in the test on piece 1, with no clear winner (setup.md §5, test 2).

## 4. ENDLESS, node by node

Main canvas, settings group [wf]:

| Node (title) | Type | Value |
|---|---|---|
| PIECE NUMBER (goes up by 1 each run) | Geiru Shot Counter (`H3ClownShotCounter`) | 1, increment, classic counter, prefix `h3_side_by_side/clip` |
| FRAMES PER PIECE | PrimitiveInt | 192 |
| CHAIN FOLDER (in output/) | PrimitiveString | `h3_side_by_side` |
| where this piece starts | ComfyMathExpression | `(a - 1) * (b - 22)`, a = piece, b = frames |
| SOURCE VIDEO (24 fps) | VHS_LoadVideo | `h3sbs_gta_source.mp4`, force_rate 24, cap = frames, skip = start |
| PICTURE 1: character sheet | LoadImage | `h3sbs_geiru_sheet.png` |
| PICTURE 2: background stills | LoadImage | `h3sbs_stills_piece1.png` |
| PROMPT for THIS piece | PrimitiveStringMultiline | see prompting.md |
| SEED | RandomNoise | 545021679476752, fixed |
| H3 Reference to Video | MiniMaxH3ReferenceToVideo | see §3 |

Subgraphs, left to right:

1. **Models** [wf]: UNETLoader `minimax_h3/minimax_h3_fl2va_pruned_int8_convrot` (default dtype) → LoraLoaderModelOnly
   `Minimax_h3/turbo/fl2va/pika_h3_flex_fl2va_comfy_bf16` 1.0 → MiniMaxChunkFeedForward (chunks 2, seq_threshold
   4096) → MiniMaxLowVRAMAttention (head_chunks 14) → MiniMaxH3MemoryEfficientSageAttentionPatch →
   BlockSparseAttention (sol-attn, tau 1.0, start 0.4, end 0.9, dense_blocks "", min_tokens 12288, extra_tokens 256,
   sink exact_kv_and_rows). CLIPLoader `minimax_h3/qwen3vl_32b_minimax_h3_int8_convrot` type minimax; VAELoader
   `Minimax_h3/minimax_h3_video_vae_int8_convrot`; VAELoader `Minimax_h3/minimax_h3_audio_vae_fp32`; KSamplerSelect
   lcm; ManualSigmas `1.0, 0.972973, 0.923077, 0.8, 0.571429, 0.333333, 0.0`. All four KJ/core patch nodes existed in
   the original setup (ComfyUI 0.46, KJNodes a20552b) with the same inputs [setup].
2. **Canvas**: §1.
3. **Prompt + refs**: the H3 node, then `LTXVSeparateAVLatent` (its audio) → `LTXVConcatAVLatent` with the pinned video.
4. **Geiru chain** [wf]: GeiruLoadLatent (path = chain folder, clip_index = previous shot, stock_format off) →
   Geiru Context (head_frames 22, drop_last 0, drop_first 0, hold_audio on, first_shot 1, audio_drop_last 0,
   feather 0, degradation_protection on) → Geiru Context Noise (on, strength 1.0, linear, skip_first on; model through)
   → Geiru Keystone (on, keystone front, source_clip 1, latent_folder = chain folder; model through) → Geiru Keystone
   Attention (balance 20, lighting blocks "31-33, 36-44, 47", on, context slice; latent from Keystone). On piece 1 all
   of these pass through [code].
5. **Sample** [wf]: BasicGuider (model from the chain, conditioning from the H3 node) → SamplerCustomAdvanced (noise =
   SEED, sampler lcm, the manual sigmas, latent from the chain).
6. **Save** [wf]: GeiruSaveLatent (`<chain folder>/clip`, clip_index = piece) → `output/<chain>/clip_0000N.safetensors`;
   LTXVSeparateAVLatent → VAEDecode → ImageCrop 1472×832 at x 0, y 448 → Geiru Context Trim (overlap 22, drop_last 0,
   first_shot 1, last_shot 99999, fps 24; audio = the source's sound from VHS; shot = piece) → CreateVideo 24 fps →
   SaveVideo `video/h3_side_by_side/piece`.

Re-roll: set PIECE NUMBER back with the counter on fixed, change seed or prompt [readme].

## 5. DEMO (3 pieces)

Same row three times [wf]. Differences from ENDLESS:

| | Piece 1 | Piece 2 | Piece 3 |
|---|---|---|---|
| PIECE NUMBER (fixed) | 1 | 2 | 3 |
| FRAMES | 192 | 209 | 192 |
| START FRAME (by hand) | 0 | 170 | 357 |
| Picture 2 | stills_piece1 | stills_piece2 | stills_piece3 |
| SEED | 545021679476752 | 261619116681067 | 863890535769614 |
| previous_shot | none | piece 1's sampler output | piece 2's sampler output |
| keystone from | (none) | piece 1's output (keyframe input) | piece 1's output |
| kept after trim | 192 | 187 | 170 |

- No Save/Load Latent: the latents pass inside the graph. Start = previous start + previous frames − 22.
- JOIN subgraph: two ImageBatch + two AudioConcat ("after") → CreateVideo 24 → SaveVideo `video/gta_side_by_side/joined`;
  192 + 187 + 170 = 549 frames = 22.875 s, the source's length [wf].
- Piece videos go to `video/gta_side_by_side/piece1..3`.
- All three pieces and both models stay in one prompt: heavier on RAM than ENDLESS, but no model reloads [untested;
  the test ran the DEMO's pieces one by one through ENDLESS instead].

## 6. Outputs on disk

| What | Path under the server's output folder |
|---|---|
| chain latents (ENDLESS) | `h3_side_by_side/clip_00001.safetensors`, `..._00002` … (video + audio latent; 40,356,056 bytes for a 192-frame piece [setup]) |
| piece videos | `video/h3_side_by_side/piece_*.mp4` (ENDLESS), `video/gta_side_by_side/piece1..3`, `joined` (DEMO); `scripts/run_piece.py` adds `video/<chain>/full_canvas_NN_*.mp4` |

Measured in the test [setup]: piece videos are h264 1472×832 at ~11 Mb/s with AAC stereo 44.1 kHz; full canvases
1472×1280 at ~15.6 Mb/s.

The output folder is the server's: a desktop ComfyUI writes to its own output folder, the headless server to the
folder it was started with (`comfy_server.py start 8189 <server out>`). A chain's latents live there, so render one
chain on one server.

H3 generates sound too, but only the source's sound reaches the video: the trim node cuts the VHS audio to each
piece's kept span [wf]. The generated audio latent is still carried and held in the chain.

## 7. The example inputs (repo `example_inputs/`)

| File | Size | What |
|---|---|---|
| `h3sbs_gta_source.mp4` | 21.7 MB | first ~22.9 s of the author's "Geiru Theft Auto" source (game footage) |
| `h3sbs_geiru_sheet.png` | 3088×2048 | character sheet of the author's original character |
| `h3sbs_stills_piece1.png`, `..._piece2.png` | 1918×3240 | background stills, likely three 1080p frames stacked (from the size) |
| `h3sbs_stills_piece3.png` | 1918×2160 | two stacked |

Copy them to ComfyUI's input folder top level (the loaders don't list subfolders [readme]); through the API that means
`POST /upload/image` for each. `example_outputs/demo_3pieces_joined.mp4` (30.8 MB) has the workflow embedded.
`docs/` shows the source, each render with the original on top, the joins and the final crop (diagram text read by
OCR: piece 1 = source frames 0–191, piece 2 = 170–361, piece 3 = 340–531, the ENDLESS example; the strips of the
repo's piece renders match the source from frames 0, 170 and 340 [setup]).

## 8. Post vs workflow

| Point | Post / README says | Workflow / code shows |
|---|---|---|
| Lock area | "one half" | top 448 of 1280 rows (35 %) |
| LoRA name | "Pika flex FL2VA turbo LoRA" | `pika_h3_flex_fl2va_comfy_bf16` = Pika's official H3 Flex adapter (6 steps), not the separate "Pika-H3-Flex-Turbo-LoRA" fusions (2/4/8 steps, 3.9 GB) |
| Sigmas | 1.0, 0.973, 0.923, 0.8, 0.571, 0.333, 0 | same, to 6 decimals |
| Flash attention change to Keystone Attention | "I changed it a bit" | upstream since Geiru 1.1.16 (credited "claudia / TSC" in the code); Windows PyTorch has no flash kernel, so on Windows it takes the Sage route |
| README example | ENDLESS, 3 × 192 frames | DEMO file uses 192 / 209 / 192 |
| VAE | (not named) | `video_vae_int8_convrot` |
| Inpaint-and-splice fixes | done in the author's private app | not in either workflow |
| Clip lengths | Geiru README: multiples of 3, 39 / 17 overlap | 209-frame piece, 22 / 0 overlap |
