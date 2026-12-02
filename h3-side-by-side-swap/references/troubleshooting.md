# Troubleshooting and limits

Nothing had failed when this was written because nothing had run yet. These are the failure modes found in the
code, the READMEs, the Geiru PR history and the original setup, each with its evidence. Add real cases from the
tests.

## Contents
1. Method A: picture
2. Method A: chain and drift
3. Method A: memory and speed
4. Method A: setup and scripting
5. Method B
6. Limits of both methods

## 1. Method A: picture

| Symptom | Cause | Fix | Evidence |
|---|---|---|---|
| From piece 2 on, the original strip is redrawn too | Geiru < 1.1.18 reset the pixel-sized noise mask to all ones | Geiru ≥ 1.1.18 (pin a8b6edb, 1.1.20) | [code, PR #10] |
| Near a piece's end the strip shows its start again; the motion repeats | the source ran out: fewer frames than FRAMES are tiled to fill the batch | pad the source end (`-vf tpad=stop_mode=clone:stop_duration=2`) and cut the extra afterwards, or end on a shorter piece | [code: `repeat_to_batch_size`] |
| The original looks squeezed or stretched in the strip | ImageScale stretches any source to exactly 788×444 | letterbox non-16:9 sources to 16:9 first, or change the box (keep the pin on the 32-px grid and the prompt's percentages) | [wf] |
| The bottom draws the original character instead of the new one | prompt describes the top's character; refs too weak; stills full of the original character | keep the top generic, describe `<Subject 1>` fully with cues repeated per shot; refs at `max`; pick stills where the background shows, not the original character | [post], [untested] |
| A second split screen, line or black band inside the bottom | prompt percentages don't match the canvas, or the split-screen line is missing | "TOP 35% strip … BOTTOM 65%" for 448/1280; update after any layout change | [wf], [untested] |
| Bottom out of step with the strip | actions/camera without times; strip too small to read | timestamp every action and camera move; a bigger box (more pinned rows, fewer drawn); Picture 2 for background detail | [post], [untested] |
| Bystanders, cars or props change | the bottom redraws everything | name them in the prompt as in the source | [wf] |
| A real bystander's face comes back in the bottom | the source has real people | the no-real-likeness rule: use game, animated or own footage; describe others as generic people | rule |
| Identity weak on the FL2VA model | FL2VA is trained for first/last frames, the node is Reference-to-Video | try Ref2VA + Flex Ref2VA (setup test 2) | [readme], Pika comfy README |
| Fast motion smears | few-step distills are weakest on fast motion | shorter piece over the fast part, sharper prompt; accept | [readme, Pika turbo fusion] |

## 2. Method A: chain and drift

| Symptom | Cause | Fix | Evidence |
|---|---|---|---|
| The chain gets darker and washed out | protection off or Keystone not finding piece 1 | `degradation_protection` on (Geiru Context); Keystone on; ENDLESS `latent_folder` = the chain folder holding `clip_00001`; console must not say "no source clip latent - latent passed through" | [code] |
| Look pulled toward an old scene | keystone from piece 1 after a scene change | new chain at the change, or `source_clip` = first piece of the new scene | [readme] |
| "source latent … doesn't match this shot (same model and resolution needed)" | canvas or model changed within a chain, or wrong chain folder | same canvas and model per chain; a new folder for a new chain | [code] |
| "overlap N doesn't start on a block boundary - using M" | FRAMES or head_frames not 17n + 5 | FRAMES 141 / 192 / 209 / 243; head 22 | [code] |
| Visible jump at a join | trim settings differ from Context (must be 22 / 0); FRAMES changed between ENDLESS runs (starts are computed from it) | keep both equal; same FRAMES for the whole chain; DEMO-style manual starts for mixed lengths | [wf], [code] |
| Piece continues from the wrong piece | piece number not set (API), or count mode with old files in the folder | set the number per run; one empty folder per chain | [code] |
| Load Latent finds nothing | the chain was started on the other server (the desktop app and the headless server write to different output folders) | render a chain on one server | [code], [setup] |
| Re-rolled piece k, later pieces don't fit | they continued from the old latent | render k+1 … again | [readme] |
| Sound out of step | CreateVideo / Trim fps not 24, or source not loaded at 24 | 24 everywhere | [wf] |
| Generated sound of held frames builds up over the chain | lengths not multiples of 3 put held audio off H3's 40 Hz grid | 141 / 192 / 243 / 294 / 345; harmless for the output, which uses the source's sound | [readme, Geiru], [wf] |
| Bottom follows the strip less well from piece 2 | Keystone Attention also counts the pinned strip as carried context | try `take_from` whole pie or balance 10 on one piece | [PR #10 note], [untested] |

## 3. Method A: memory and speed

| Symptom | Cause | Fix | Evidence |
|---|---|---|---|
| Out of memory in Keystone Attention | too few head groups (4 failed on 16 GB at 209 frames) | KJ low-VRAM attention head_chunks 14 (it follows); or pieces of 141 frames | [readme] |
| "sageattention is not new enough version…" | KJ's Sage patch can't find a recent sageattention | install sageattention 2.2.0 (the original setup's version); if it still fails, bypass that node (slower) | [code], [setup] |
| Very slow | `ref_image_size` max; VRAM shared with desktop apps (~5–7 GB in the original setup); PCIe Gen5 x8 there; the 27 GB int8 encoder swapping | close heavy GPU apps, `comfy_server.py free 8188` before a run, try `match` refs, try the nvfp4 encoder; expect memory-bound runs (in the original setup Open-H3 2K took 10–11 min where its author needed 4) | [code], original setup |
| Console names the "torch" route for Keystone Attention | the Sage patch is not on the model line | keep KJ Sage before it | [code] |
| VAE decode runs out of memory at the end | 192 frames at 1472×1280 in one decode | ComfyUI retries tiled by itself; otherwise decode only the bottom later from the saved latent | ComfyUI behaviour, [untested] |

## 4. Method A: setup and scripting

| Symptom | Cause | Fix |
|---|---|---|
| "Value not in list" on loaders | the workflows use subfolders (`minimax_h3/`, `Minimax_h3/turbo/fl2va/`) that your install may not have | re-point the loaders to your file names (setup.md §1) |
| Unknown node types H3Clown*, Geiru* | Geiru not installed, or the desktop app not restarted since | install; test on the headless server |
| PIECE NUMBER stays 1 through the API | `increment` is done by the browser | set it per run, or the counter's "count saved latents" mode |
| Uploaded files not seen | an agent's writes into the desktop app's input folder can be redirected (seen in the original setup) | `POST /upload/image` only |
| Example inputs not listed | stock loaders list only the top of `input/` | upload without subfolder |

## 5. Method B

| Symptom | Cause | Fix | Evidence |
|---|---|---|---|
| Missing `ReservedVRAMSetter` | pack ComfyUI-ReservedVRAM not installed | delete the node, wire UNET → LoRA | [wf] |
| CLIPLoaderGGUF: file not found | no Q4_K_M GGUF encoder (the original setup had none) | CLIPLoader type minimax with the int8 or nvfp4 Qwen3-VL 32B | [setup] |
| "Reference images not found in input folder" | the Tile Editor stores names only | upload the picture; reselect it in the editor (or edit `tile_data`) | [code] |
| "… must be a multiple of 32" / "horizontal scheme requires every tile to share the same height" | tile sizes off the grid or unequal heights | 512×768 source, tile 1 1024×768, overlap 512 | [code] |
| No file in the output folder | VHS_VideoCombine has `save_output` off; the crop is only a frame-0 preview | add ImageCrop 512×768 at x 512 and save with `save_output` on | [wf] |
| Mosaic-like artefacts near the seam | soft fade bands at intermediate timesteps | keep `fade_w` 0 (hard frozen edge) as published | [code] |
| Breaks after a pack update | "work in progress: sockets, parameters and on-disk formats may still change" | stay on commit c84e0a3 until tested | [readme] |

## 6. Limits of both methods

- One render covers a few seconds: method A 141–243 frames per piece, method B 124 frames; H3's trained range is
  ~124–362 frames. Longer means chaining, and every piece needs its own prompt with timestamps: most of the work.
- Output size: A 1472×832, B 512×768 (as published), 24 fps, no upscale step.
- A costs ~105k tokens per 8 s piece (≈3× a normal H3 clip); expect minutes per piece, not seconds.
- The post's inpaint-and-splice fix lives in the author's private app; only re-rolls are built in.
- The drift numbers (28 % → 8 % brightness loss) and speed claims are the authors' measurements, not this skill's.
- Licence: MiniMax H3 Community License (models and Flex LoRA); the original notes say its territory clause excludes
  the EU, UK, Korea and USA (not re-checked; read it yourself). The side-by-side repo has no licence file, so its
  workflows are not included here (`assets/SOURCES.md`).
