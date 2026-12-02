# Pipeline details

Read this when changing the graph, a sampler setting, a model file, or a script.

## The graph (`assets/h3_krea_api.json`)

API-format prompt saved via the browser's `app.graphToPrompt()` from a workflow "H3 + Krea 2 combined (reference
images)", which was built from ComfyUI's shipped MiniMax H3 Image template (`image_minimax_h3_image_t2i`; the `23:*`
nodes are its subgraph) plus a Krea 2 refine. 32 nodes.

| Node | What | Set per job by |
|---|---|---|
| 29 / 30 / 31 | LoadImage for Picture 1 / 2 / 3 | `render_jobs.build` (unused ones removed) |
| 23:5 | MiniMaxH3ImageConditioning, slots `images.image_0..2` | same (unused slots removed) |
| 23:24 | H3 prompt text | `build` |
| 23:3 | H3 VAE `ostris_h3_image_vae_fp16` (Ostris decoder fine-tune, encoder identical to stock; used since 27 Nov 2026 after an A/B: calmer edges, better faces and small text). Stock `minimax_h3_image_vae_fp16` works in its place | fixed |
| 23:7 | H3 KSampler: 6 steps, CFG 1, euler, simple | seed from `build` |
| 23:22 | prompt-expander switch, **off** (it may drop the `<Picture n>` tags) | fixed |
| 14 | ResolutionSelector: 16:9 (Widescreen), 4 MP, multiple of 32 | fixed (change here for another aspect) |
| 9 | Save of the H3 image | prefix `RJ_<stem>` (both passes run separately, so always `RJ_`) |
| 33–36 | Krea: UNET `krea2_turbo_int8_convrot`, ModelSamplingAuraFlow shift 4.0 (the value from rakshazi/krea2-prompting), CLIP type krea2, `qwen_image_vae` | fixed |
| 37 | VAEEncode of the stage-1 image (`two_pass.split` feeds it from LoadImage 50) | fixed |
| 38 | Krea prompt text | `krea_prompt` |
| 39 | TextEncodeQwenImageEditPlus; `image1` removed, so the refine is text-only | fixed |
| 40 | empty-text negative (never ConditioningZeroOut: at CFG 3.5 on RAW it gave pure noise) | fixed |
| 41 | Krea KSampler: 8 steps, CFG 1, euler, **simple**, **denoise 0.4** | seed = job seed |
| 43 | Save final | prefix `KR_` |

In the original setup an older H3-only template equalled this graph's H3 half with two picture slots;
`two_pass.py --h3-only` builds the identical graph (that was tested there) and allows three pictures.

### What was replaced in this copy

The saved graph carried the last job's texts and picture names and the template's long prompt-expander texts. Here
they are placeholders; everything else (wiring, settings, titles) is as saved.

| Node | Placeholder | Matters when |
|---|---|---|
| 29, 30, 31 `image` | `picture1.png` … `picture3.png` | never for the scripts: `build` sets them per job |
| 23:24, 38 `value` | a note saying what goes there | never for the scripts: set per job |
| 23:17 `value` (system_prompt), 23:20 `value` (task_prompt) | a note | only if you switch the expander (23:22) on |

To switch the expander on, copy the two texts from the template your ComfyUI serves (subgraph nodes 17 and 20 are
this graph's 23:17 and 23:20):

```
& $PY -I -c "import json, requests; t = requests.get('http://127.0.0.1:8188/templates/image_minimax_h3_image_t2i.json', timeout=30).json(); n = {x['id']: x for x in t['definitions']['subgraphs'][0]['nodes']}; g = json.load(open(r'$SK\assets\h3_krea_api.json', encoding='utf-8')); g['23:17']['inputs']['value'] = n[17]['widgets_values'][0]; g['23:20']['inputs']['value'] = n[20]['widgets_values'][0]; json.dump(g, open('h3_krea_api_expander.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)"
```

Then set 23:22's `switch` to true in that copy and pass it to `two_pass.py`. This recipe was checked against the
template file shipped with ComfyUI 0.46, served over local HTTP (the texts it fills in equal the ones the original
graph carried), not against a running ComfyUI.

## Model files

The graph and `sam_cut.py` name these files, as they were called in the original setup. ComfyUI checks every loader's
file name before it runs a prompt, including loaders on the switched-off expander branch, so each name must exist in
your install: rename the values in the graph (or `SAM` in `sam_cut.py`) to your files where they differ.

| Node | Loader | File |
|---|---|---|
| 23:1 | UNETLoader | `minimax_h3_image_pruned_int8_convrot.safetensors` |
| 23:2 | CLIPLoader, type minimax | `qwen3vl_32b_minimax_h3_int8_convrot.safetensors` |
| 23:3 | VAELoader | `ostris_h3_image_vae_fp16.safetensors` (or stock `minimax_h3_image_vae_fp16.safetensors`) |
| 23:16 | CLIPLoader, type minimax (expander only) | `minimax-h3-image-pe-t2i-abliterated-nvfp4.safetensors`; with the switch off it is never loaded, so any text-encoder file name of yours passes the check |
| 33 | UNETLoader | `krea2_turbo_int8_convrot.safetensors` |
| 35 | CLIPLoader, type krea2 | `Huihui-Qwen3-VL-4B-Instruct-abliterated-fp8_scaled.safetensors` |
| 36 | VAELoader | `qwen_image_vae.safetensors` |
| `sam_cut.py` | CheckpointLoaderSimple | `sam3.1_multiplex_fp16.safetensors` |

ComfyUI's MiniMax H3 Image template lists download links for the stock H3 files (Comfy-Org on Hugging Face).

## Why these settings (tests 22 Nov 2026)

Refine strength, frozen H3 base, a historic ship at a wharf:

| Denoise | Result |
|---|---|
| 0.2–0.3 | barely changes |
| **0.4 with the photo as Krea reference** | the ship becomes the real ship from the photos; structure intact |
| 0.4 without the reference | generic ornate stern (the reference does the work for a real object) |
| 0.55 | Krea redraws the structure |

Scheduler, sky speckle (`sky_noise.py`, std of image minus blur): H3 0.81, refine with beta 1.30, with **simple**
1.00, 12 steps 1.55. So simple, 8 steps.

Order: H3 first, then Krea. H3 never duplicated the main subject; Krea first brought duplicates and clutter.

Krea's own reference route (vision tokens) pastes reference content into the scene: a second person, the background
car and fence, cranes and yachts, the ship twice. That is why design work uses the text-only refine.

## Speed (original setup: RTX 5090 32 GB, Windows 10, ComfyUI 0.46)

- H3: ~6 s per image without pictures (20 jet-car compositions in ~2 min), 13–40 s with 1–3 pictures; native
  ~4 MP; each picture slows every step.
- Krea refine: ~20 s.
- One queue mixing both swaps the models each image: 60–480 s per image, Krea at 3–6 s/step. `two_pass.py` avoids it.
- The first image of a pass also loads the model.
- Slow runs were memory-bound: desktop apps held ~5–7 GB of VRAM and the card linked at PCIe Gen5 x8. The launch
  settings were kept as they were (no `--reserve-vram`); closing heavy GPU apps helped.

## Headless server

`comfy_server.start_server` runs, from the parent folder of `COMFY_ROOT`:
```
<COMFY_PYTHON> -s <COMFY_ROOT folder name>\main.py --port 8189
  [--extra-model-paths-config <COMFY_EXTRA_MODEL_PATHS>] [--input-directory <COMFY_INPUT_DIR>]
  --output-directory <server_out>
```
It logs to `<parent of server_out>\comfy8189_auto.log`. Two `python.exe` processes appear (the venv launcher and its
child); `stop` kills both by matching `main.py --port 8189`. Files uploaded through the headless server may not
show in the desktop app's own input folder (unless `COMFY_INPUT_DIR` is that folder); re-upload there if the desktop
app needs them. The process flags used to start it are Windows ones (no console window, own process group).

Queue a small, urgent graph (a SAM cut-out during a batch) with `"front": true`, or it waits behind the batch.

## SAM 3 cut-out graph (`sam_cut.py`)

`CheckpointLoaderSimple(sam3.1_multiplex_fp16)` → `CLIPTextEncode("car")` → `SAM3_Detect(conditioning,
threshold 0.4, refine 2, individual_masks)` → masks saved; a second detect with "license plate" gives the blur mask.
The script keeps the largest (or centred, or numbered) mask, blurs plates (Gaussian 18 inside a dilated mask),
composites on #C8C8C8 and crops with 60 px padding. Point prompts also work but need hand-picked points.

## Wikimedia Commons (`commons_find.py`)

- API calls paced 1.5 s, with back-off; generic User-Agent.
- Originals → HTTP 429 with a 10-minute block. Thumbnails only at the standard widths 1920/1280/960/500 and below the
  original's width (1024 also got a 429).
- More than 50 files in one listing: some pages come back without `imageinfo`; they are skipped.
- `sheet` filters licences (CC0, PD, CC BY, CC BY-SA) and width ≥1200 px.
- No photos ship with this skill. Credit every CC BY / CC BY-SA photo you use (`credits.tsv` → `CREDITS.txt`).

## Known script limits

- `two_pass.py` and `sam_cut.py` read results from the server's output folder, so they need the folder that server
  was started with (`comfy_server.py status` prints it). Results are matched exactly as `<prefix>_<digits>_.png`
  (highest counter wins), so a stem like `a_r2` never picks up `a`'s image or the other way round. The counter is
  normally 5 digits; ComfyUI counts on from a file such as `<prefix>_418273_00001_.png` (stem `a` next to stem
  `a_418273`), which gives `<prefix>_418274_.png`, and that is matched too. Simplest: end every stem with its seed.
- 24 Nov 2026 changes to the proven queue, tested only against the in-process FakeComfy (`tests/test_engine.py`), not
  yet on a live server at the time of writing: the shared `wait_and_copy` loop for both passes, exact result
  matching, `NO OUTPUT FOUND` instead of a crash, the end-of-run `MISSING` report, BOM-tolerant JSON, removal of the
  mixed H3+Krea mode. `sam_cut.py` and `commons_find.py` are the proven originals with corrected usage text.
- The `COMFY_*` configuration replaced the original setup's fixed paths for this public copy. With the original
  paths set, it builds the same command line (pinned by `tests/test_config.py`); it has not been run against a live
  server in this form.
