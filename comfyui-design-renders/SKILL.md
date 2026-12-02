---
name: comfyui-design-renders
description: >
  Design and render photoreal vehicles and other objects on a local ComfyUI with MiniMax H3 Image (up to three
  reference pictures) and a Krea 2 refine. Covers futuristic or vintage versions of real cars, fusions of two cars,
  conversions (single-seater, street version), original concepts (jet cars, autonomous aircraft, Colani style,
  smaller drone variations), extra views of a finished design (rear, side, top, head-on), and scenes with it
  (mountain pass, Monaco, dealership, racetrack). Use it whenever the user asks for something like "a futuristic
  version of the F40", "combine the XJ13 and the P3", "make 20 more in Colani style", "views of the 3rd and 4th one",
  "render it near the boats in Monaco", "use reference images", or "unload comfyui", even if ComfyUI isn't named.
  Also covers Commons reference photos, SAM 3 cut-outs, prompt wording that worked, batch runs, and delivery.
  Not for CAD or 3D modelling (Fusion, Blender, image-to-mesh pipelines), video (see h3-side-by-side-swap), or
  keeping a real person's face.
---

# ComfyUI design renders

This skill turns a design brief into finished, photoreal renders on the user's own GPU. It comes from several hundred
renders made 22–24 Nov 2026: 24 futuristic classics, 26 designs × 3 views, an F40 showcase with 15 scenes, 40
aircraft, 20 drones, an XJ13 × P3 fusion and a single-seater version. Every rule below is a result from that work, and
the evidence is given so you can judge how far it carries. The original setup was ComfyUI 0.46 via Comfy Desktop on
Windows 10 with an RTX 5090 (32 GB); timings are from there. `references/worked-examples.md` lists those projects;
`references/prompts.md` has the wording; `references/pipeline.md` the graph, settings and model files.

## Set up for your machine

| What | Where |
|---|---|
| Desktop ComfyUI | the one the user works in, API on `http://127.0.0.1:8188` (Comfy Desktop in the original setup). Never change its launch settings; only `/free` it. |
| Headless server | `http://127.0.0.1:8189`, for batches. Started and stopped by `scripts/comfy_server.py`, which reads the paths below. |
| Python | ComfyUI's own environment has everything the scripts need (requests, numpy, pillow, psutil). Run scripts with `-I`; they add their own folder to `sys.path`. |
| Server output | one folder you choose, e.g. `<work folder>\comfy-out\8189`. Give every script this same folder: results are picked up from it. |
| Project folder | anywhere, e.g. ComfyUI's `output\<project>\` (layout below) |
| Write-up | a short block per project in the user's own notes |

`comfy_server.py` reads these environment variables when it starts a headless server (`status`, `free`, `stop` and
`unload` need none). If a required one is unset or points nowhere, it stops before starting anything, with a message
such as `COMFY_ROOT is not set: set it to the ComfyUI folder that holds main.py`.

| Variable | Set it to | Required |
|---|---|---|
| `COMFY_ROOT` | the ComfyUI folder that holds `main.py` | yes |
| `COMFY_PYTHON` | the `python.exe` of ComfyUI's environment | yes |
| `COMFY_EXTRA_MODEL_PATHS` | an `extra_model_paths` YAML, so the headless server finds the desktop app's models. Comfy Desktop keeps one per install (in the original setup under the roaming app-data folder, in `Comfy Desktop\instance-model-paths\`) | no |
| `COMFY_INPUT_DIR` | the desktop app's input folder, so both servers share uploads | no |

```
$env:COMFY_ROOT   = "<folder with ComfyUI's main.py>"
$env:COMFY_PYTHON = "<ComfyUI's environment>\Scripts\python.exe"
$env:COMFY_EXTRA_MODEL_PATHS = "<extra_model_paths.yaml>"      # optional
$env:COMFY_INPUT_DIR = "<input folder of the desktop ComfyUI>"  # optional
$PY  = $env:COMFY_PYTHON
$SK  = "$HOME\.claude\skills\comfyui-design-renders"
$OUT = "<work folder>\comfy-out\8189"
& $PY -I "$SK\scripts\comfy_server.py" status
& $PY -I "$SK\scripts\comfy_server.py" start 8189 $OUT     # needed before sam_cut.py; two_pass.py starts it itself
```

Set the variables once (`setx`, or the shell profile) so every session has them. The model files the graph and
`sam_cut.py` load are listed in `references/pipeline.md`; rename the loader values to your files where they differ.

- Send images in only through `POST /upload/image`; the scripts do this. In the original setup, an agent's file
  writes into the desktop app's input folder (under the per-user app-data folder) landed in a redirected copy that
  ComfyUI never saw.
- Starting and restarting the headless server is part of this skill. Ask before starting or restarting the user's
  desktop ComfyUI.
- The GPU is shared. If the desktop ComfyUI (8188) is up with models loaded, run `comfy_server.py free 8188` before
  a batch; that unloads its models without closing it. Other desktop apps hold VRAM too (~5–7 GB in the original
  setup): check `nvidia-smi`.
- `comfy_server.py status` prints which ports answer and the output folder of a running 8189. If that folder isn't
  `$OUT`, run `comfy_server.py stop 8189` first.
- Write JSON (jobs, cards) from Python, or at least know that PowerShell 5.1 adds a byte-order mark (the scripts
  accept it). PowerShell passes `*.png` literally: give `grid.py`/`cropcmp.py` `(Get-ChildItem <dir>\*.png).FullName`.

Project folder layout:

| Folder | Holds | Delivered? |
|---|---|---|
| `_work\commons\`, `_work\cut\` | downloaded photos, `credits.tsv`, cut-outs and `*_masks.jpg` (masks show the unblurred photo) | no |
| `renders\` (with `renders\stage1\`) | `<durable_dir>` of the design jobs: Krea finals, H3 stage 1 | yes, as the full set |
| `views\` (with `stage1\`), `scenes\` | `<durable_dir>` of view and scene jobs | yes |
| `final\` | the picks, numbered readable names (`01_McLaren_F1_evolution.jpg`) | yes |
| `reference_photos\` | only the blurred cut-outs actually used | yes |
| `PROMPTS*.json`, `CREDITS.txt`, `OVERVIEW_<project>.jpg` | the job files as run, attributions, the sheet of picks | yes |

## Workflow

### 1. Read the brief, then show something early

Defaults that worked:

- **Redesign of a real car:** two levels. *Evolution* is clearly new but recognisable; *radical* keeps only the
  spirit. 3 seeds (418273, 902114, 337560), 16:9 at 4 MP, one shared scene for the whole series so the cars compare
  (giving each car its own setting is an untested idea).
- **"Make 20":** 20 different concepts with one seed each, then targeted reruns of the failures. Each concept gets
  its own scene.
- **"Views" / "multiple views":** rear, side and head-on (plus top on request), and one sheet per design with the
  front and every view.
- **Seeds** in order of use: 418273, 902114, 337560, 551906. Rear views take all four; other views the first two.

Within one design, pick the best seed yourself (say which and why) and carry on with the steps the user asked for, as
in "render it, then a rear and side view of the evolution one". Which design goes further (views, scenes, a
single-seater version) is the user's choice: in the original work they picked "the 3rd and 4th one" of a series and
one favourite F40. When the brief is ambiguous, say what you assume (which generation of a named car: "Lancia
Stratos" → the 1973–78 HF), and show the first 2–4 renders before a big batch when the subject word could mean two
things. "Jet-powered autonomous vehicle" became 20 cars; the user meant aircraft.

For a series of four or more designs, pilot two contrasting ones on 2 seeds first: copy those jobs into a small job
file, run it, check, then run the full file (finished stems are skipped). That costs about 2 minutes of GPU and
catches shared-template mistakes. Prefer a range of results over near-copies unless asked otherwise.

### 2. Reference photos

A real photo beats any wording for a specific object (a specific historic ship was never right from text in three
rounds, and right with photos). Crop every reference to exactly what should be copied: anything else in the frame
comes back (cranes, yachts, a fence, a second car, a second person).

1. Find candidates: `commons_find.py cats "<words>"`, then `commons_find.py sheet "Category:<Name>" _work\commons`
   (or `"search:<words>"`): a numbered contact sheet of free-licence files ≥1200 px.
2. Pick a front three-quarter and a rear three-quarter of the same car and generation; download each with
   `commons_find.py get "File:<name>" _work\commons <car>_front.jpg` (appends `credits.tsv`).
3. Start the server, then cut out each one:
   `sam_cut.py http://127.0.0.1:8189 $OUT <photo> <key> _work\cut largest blur car`.
   SAM 3 with the text prompt "car" (or `aircraft`), on grey #C8C8C8, number plates blurred. It picked the right car
   on 22 of 22 photos. Look at `<key>_masks.jpg`, and check every plate blur by eye: SAM missed the D-type's rear
   plate. Blur a missed one by hand:
   `& $PY -I -c "from PIL import Image, ImageFilter as F; im=Image.open(r'<png>'); box=(82,492,382,697); im.paste(im.crop(box).filter(F.GaussianBlur(18)), box); im.save(r'<png>')"`
   (that box, left-top-right-bottom in pixels, was the D-type's plate).
   For generated images use `largest keep` (a plate blur can hit a badge).
4. No free photo: go text only and say so (Lockheed Vectis: company renders only).
5. Original concepts need no references: H3 text-to-image passed 40 of 40 aircraft on the first seed.
6. Copy the used cut-outs to `reference_photos\` and turn `credits.tsv` into `CREDITS.txt`: one line per photo with
   our file name, the Commons title, licence, author and URL. CC BY and CC BY-SA need attribution.

The Commons rules are built into the script: generic User-Agent, paced requests, never the original file or a
non-standard size (HTTP 429 with a 10-minute block).

### 3. Write the prompts

Read `references/prompts.md` first: it has the templates, a filled-in example and the wording that worked.

1. **For a redesign, name what replaces each stock part,** and keep only two or three identity cues. "Keeps the
   F40's identity" plus additions gave a stock F40 with accessories on 4 of 4 seeds.
2. **Describe only what the camera sees.** Rear lights described in a front three-quarter view landed on the nose.
   So pick kept cues that show from the front; a car's rear cues (a louvred tail, round lamps) go into the tail text
   for the views.
3. **Say what a part is, not what it isn't.** "No cockpit, no side windows" still gave a glass cabin on 4 of 20 jet
   cars; "the whole upper body is solid and opaque, the same painted panels…, a sensor band where a windscreen would
   be" fixed 3 of those 4.
4. **Give every render a camera.** The design renders said "seen in a front three-quarter view from a low angle"
   (no side named); every view chain started from such a render. Camera views are described by what is visible: the
   side-elevation text in `view_jobs.py` gave true profiles on 25 of 26 designs.
5. **The prompt's paint wins over the reference's colour.** Decals and race numbers on references did not carry over.
6. **Badges and markings:** default to "clean and unmarked". A brand's own badge on its own redesign is acceptable
   (the favourite F40 pick has the Ferrari shield Krea added); another brand's badge, invented text, roundels and
   plates are flaws. "a smooth, plain, badge-free front panel" removed an invented three-pointed star (1 case);
   "plain, unmarked livery" did **not** stop small roundels and a copied "YFQ-42A" on several drones. "outlined by a
   light line" gives a glowing frame and repeated across 4+ cars: vary it.
7. **Two prompts per job.** H3 names pictures as `<Picture 1>`–`<Picture 3>`; the redesigns just said "the {car}
   from <Picture 1> and <Picture 2>" (front and rear photo) and that worked on all 24. Krea gets plain words, no
   picture tags (the refine is text-only).

### 4. Build jobs and run

A job is `{"stem", "pictures": [0-3 paths], "prompt", "seed", "krea_prompt"}`. Write a small Python builder per
project (the templates in `references/prompts.md` with the fields filled in, dumped with `json.dump`) or use
`view_jobs.py` for views. The job file you run is the record: keep it in the project folder as `PROMPTS*.json`.

```
& $PY -I "$SK\scripts\two_pass.py" http://127.0.0.1:8189 "$SK\assets\h3_krea_api.json" jobs.json $OUT <durable_dir>
```

- Starts the headless server if needed; runs every H3 composition first (`<durable_dir>\stage1\`), then every Krea
  refine (`<durable_dir>\`). `--h3-only` skips Krea and writes H3 images straight to `<durable_dir>`.
- Ends with `all N done` or `MISSING k of N: <stems>` (exit code 1). Check that line and any `REJECTED`, `FAILED` or
  `NO OUTPUT FOUND` before looking at images.
- Skips stems that already have a final file, so rerunning the same command resumes after a crash, and restarts the
  server if it dies (one died mid-batch with no error). To redo a job with a new prompt, give it a new stem
  (`<stem>_r2`) or delete both its final and stage-1 files.
- Never mix H3 and Krea in one queue: the models swap every image (60–480 s each instead of ~20–40 s).
- Timing in the original setup: H3 ~6 s without pictures, 13–40 s with them; Krea ~20 s; each `two_pass.py` call
  loads both models once (the first image of a pass takes a minute or two longer). Put related jobs in one file
  rather than many small runs.
- Run it with the shell tool's background mode and read its output when notified. For runs over ~30 minutes, tell
  the user how far it is about every 30 minutes and send overview sheets as they come.

**Which pipeline:**

| Goal | Use | Evidence |
|---|---|---|
| Design or concept, default | `two_pass.py`: H3, then Krea text-only refine (denoise 0.4). Both versions are kept, so compare stage 1 and final per pick | the favourite F40 pick is the Krea pass; F40 views and scenes, aircraft, drones, fusion, single-seater |
| Fastest, cleanest detail | `--h3-only` | all 24 futuristic classics and the 26×3 views; for the F40 redesign the H3 stage 1 was cleaner, Krea more photographic |
| A specific real object placed in a composed scene | the whole graph `assets/h3_krea_api.json` as one prompt, with Picture 1 also as Krea's reference (node 39's `image1`); fill in the pictures and both prompts yourself, as no script here queues it unsplit | a historic ship at a wharf: 7/7 checks on 5/5 seeds |
| Keeping a real person's face | neither works; say so | face crops: both drift |

Krea side effects to check for: garbled tyre-sidewall lettering (back in every F40 refine checked), water droplets on
paint, small garbled badges, a pebble texture on asphalt (pit-lane single-seaters). When one hurts, deliver the
stage-1 image of that pick. Never give Krea the stock photo for a redesign: it pulled the F40 back to stock details
on 2 of 4 checked.

### 5. Review and pick

- Sheet of everything: `grid.py <sheet.jpg> 4 640 <files...>`. Each pick at full size: `cropcmp.py <out.jpg> l t r b
  <files...>` (fractions) puts the same crop side by side. Thumbnails hid a red lamp in a headlight and a garbled badge.
- Checklist per image: exactly one subject; the asked view really is that view; no stock part pasted back; no flaw
  markings (rule 6 above); the design matches across its views.
- Fix a failure by rewording the prompt for that case, not by adding seeds: the R33's "outlined" grille became a big
  glowing frame until its real slim grille slot was described; the R32 radical was too tame until an extra line asked
  for a much wider, lower, faceted body; Fury #4 lost its look until "keeps the long pointed chined nose … exactly".
- Some cars stay close to stock however you push (R35). Say so rather than hide it.

### 6. Views of a finished design

Chain them, because the front image shows no tail. Picture 1 is the delivered front pick (the Krea final when that
was chosen; F40 and fusion views were made that way).

1. **Rear first:** the front image only, with the tail described in words, 4 seeds; pick one.
2. **Then side and top** (and head-on) from Pictures 1 + 2 = front + chosen rear, 2 seeds each.

`view_jobs.py <card.json> rear <seeds> jobs.json`, then `view_jobs.py <card.json> side,top <seeds> jobs.json <rear.png>`
(it refuses views after the rear without the chosen rear, unless `--front-only`). The card format is in its docstring.

- Write the tail yourself in the design's own language, echoing the original's tail cue (the Skyline's four round
  lamps became "four round LED rings"); the rear seeds then offer a choice.
- Fill `top_layout` with this design's features seen from above. For an open car or anything the stock camera texts
  don't fit, put your own text in the card's `camera` field instead of editing the script.
- Never use a stock rear photo as a picture for views: it pasted the stock tail, the P4's "PROVA MO-36" plate and the
  photo's wheels back in.
- For a conversion (coupé → single-seater), chain from the converted front render. Rears from the coupé fronts copied
  the closed roof on 12 of 12.
- Views straight from the front image (`--front-only`, the 26-design run) also worked; chaining keeps the tail
  consistent across angles.

### 7. Scenes with a design

- References: SAM cut-outs of the chosen views (`largest keep`) as Pictures 1–3: front + side + rear for most shots,
  front + side + top for aerial shots.
- H3: "exactly the same car as in <Picture 1>, <Picture 2> and <Picture 3>, which show one car from different sides …
  and only this one car", then the pose, then the scene. Krea: the car's details for that angle plus the scene.
- A 3-scene pilot, then 2 seeds per scene (the F40: 15 scenes × 2 seeds, all the same car).
- People are archetypes, never a real actor or a named character's face: the Bond request became "a tall man in a
  black tuxedo with a bow tie, a suave secret agent in the style of a 1960s spy film".

### 8. Deliver

- Copy the picks into `final\` as numbered, readable JPGs:
  `& $PY -I -c "from PIL import Image; Image.open(r'<png>').convert('RGB').save(r'<jpg>', quality=92)"`.
- `OVERVIEW_<project>.jpg` = `grid.py` of the picks with readable names. Add `PROMPTS*.json`, `CREDITS.txt`,
  `reference_photos\` (blurred cut-outs only).
- Show the overview sheets to the user and give the folder paths in the message.
- Add a short block to the user's project notes: what was made, the picks, known flaws, evidence for any claim.

### 9. Unload when done

`& $PY -I "$SK\scripts\comfy_server.py" unload`: POST `/free` to every server that answers, then stop the headless
8189 by PID (it matches `main.py --port 8189`; many unrelated `python.exe` may run). The desktop ComfyUI is only ever
freed, never stopped. Afterwards `nvidia-smi` should show only the desktop apps' memory. (`stop` and `unload` first
ran against a live headless 8189 on 25 Nov 2026: freed it, stopped both PIDs.)

## Content rules

- Drones and aircraft: unarmed concepts in civil or test settings, with a size cue (technicians, a pickup, a launch
  rail).
- No real person's likeness; generic archetypes instead of actors or characters.
- Blur real number plates in every reference, and check by eye.
- Attribute CC BY / CC BY-SA photos in `CREDITS.txt`. Generic User-Agent; send no personal data to outside services.

## Scripts

| Script | Does |
|---|---|
| `comfy_server.py` | `status` (ports, output folder of 8189), `start <port> <out>`, `free <port>`, `stop <port>`, `unload`; reads the `COMFY_*` variables |
| `two_pass.py` | batch runner: H3 then Krea, or `--h3-only`; restart-proof, skips finished stems, reports what is missing |
| `render_jobs.py` | the H3 queue `two_pass.py` builds on (graph filling, uploads by content hash, exact result matching) |
| `view_jobs.py` | jobs for rear/side/top/front views from a design card |
| `sam_cut.py` | SAM 3 text-prompt cut-out on grey, plate blur |
| `commons_find.py` | Commons categories, contact sheets, safe downloads with credits |
| `grid.py`, `cropcmp.py` | contact sheets; the same crop from several images |
| `sky_noise.py` | speckle measure in a flat region (`box` = l,t,r,b pixels) |
| `assets/h3_krea_api.json` | the API graph: H3 nodes + Krea refine nodes, job texts and file names as placeholders |

Tests, offline (fakes stand in for ComfyUI and the Commons API; no GPU, no network), from the skill folder:
`uv run --no-project --with pytest --with requests --with numpy --with pillow --with psutil python -m pytest scripts/tests -q`.
They pin the view prompts' exact text, the graph filling, the two-pass flow against a fake server, and the
`COMFY_*` configuration.
