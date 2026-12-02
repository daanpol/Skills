# Manual: from a request to a 3MF

For an agent that is asked for a 3D-printed object. The object may be the user's own model, or one the agent has to design.

**Status:** written on 19 November 2026 at the owner's request. The SolidCraft tools it names were built the same day and tested on test pieces; a whole real model, a sculpted bird, was prepared with scripts for Fusion. The first real job went through it on 22 November 2026: a phone case job in TPU and PETG-CF, up to a sliced H2D project. On 25 November 2026 the sculpted bird's whole print preparation was done again with the SolidCraft tools: the first model with many pieces, dowels and scaffolds to go through phase 2 here. The sculpted bird has not been printed. The tools are part of the private skill and are not published here.

## The job in one view

| | What happens | Ends with |
| --- | --- | --- |
| **Phase 1: concept** | Ask a few questions. Model the whole object, assembled, in SolidCraft (Blender for an organic shape). No cuts, no dowels, no printer. | **Gate 1:** pictures of the concept. The user chooses: revise, or go on to printing |
| **Gate 2: plan** | Propose the printer (H2S or H2D), the material and how the object will be cut. | A yes to the plan |
| **Phase 2: print preparation** | Cut, join with dowels, add supports, stand every piece in its print direction, lay out the plates, export. | **Gate 3:** the 3MF, the report and pictures of every plate |

Rules that hold all the way:

- **Be fast in phase 1.** The user wants to see a shape, not a pipeline. Do not cut, orient or export anything before gate 1 is passed.
- **Nothing goes on without a yes.** Stop at every gate and wait.
- **Nothing is printed by the agent.** There is no connection to the printers. The job ends with files the user opens in Bambu Studio.
- **CAD is SolidCraft**, because it is free (owner's practice). Blender only for the basic organic shape. Never OpenSCAD.
- **The owner's practice wins** over the wiki and over general guides. Where a reference file marks something as untested or as Claude's own number, say so when you use it.
- **Say what you did not check.** "It reported ok" is not a check; a measurement that matches a number you computed is.

## Before you start

1. Read `SKILL.md` for which reference file to load when. Load a file only when its step comes.
2. In SolidCraft, load its own skill first: `skill_reference {"skill": "solidcraft-modeling"}` (command shapes and traps), and `file: "SKILL.md"` of the same skill for the way of working.
3. Run `inspect_design {"measure": false, "sketches": false}`. If a design is open with features in it, ask before `new_design` or `open`: both throw away unsaved work.
4. Agree on a job folder for the files (design, pictures, plates). Ask, or propose one.

## Phase 1: concept

### 1. Ask at most three questions

Ask only what changes the shape. Take a sensible default for the rest and say which defaults you took.

1. What is it for, and what does it carry or hold?
2. How big is it, or what must it fit on or around? (Ask for the real measurements of anything it mates with.)
3. Is there anything that must be exactly so (a look, an interface, a part that goes inside)?

Do not ask about the printer, the material, the colour or the cuts now. That is gate 2.

If the user brings a model, skip to step 3 and show it back to them.

### 2. Model the object, assembled

- **One design, real size, millimetres, Z up, as it will be used.** Not as it will be printed.
- **Work the numbers out first**, then build in a few `batch` calls and check each stage with `measure` against your numbers (SolidCraft's skill explains how).
- **Name every body and feature** after what it is. The names travel all the way into the slicer.
- **A user's own model:** `open` takes STEP and mesh files (`.step`, `.3mf`, `.stl`, `.obj`); `file.insert_step` and `file.insert_mesh` add one to the open design.
- **An organic or sculpted shape, generated:** the private skill has a mesh pipeline for this (not published). It makes the shape from the prompt and any pictures: four views, a coarse mesh, a refined mesh, a painted mesh, with a review after each. Its four-view sheet is a quick concept picture for gate 1. Take the refined mesh into SolidCraft with `file.insert_mesh`; every hole, fit and fastener is still made there. **Not yet tried:** a mesh from the pipeline in SolidCraft, or printed.
- **An organic or sculpted shape, modelled:** make only the basic shape in Blender, as a coarse cage of quads (`reference/blender-for-printing.md`). Every hole, fit and fastener is made in SolidCraft.
  - Turn the cage into a smooth solid and open the STEP file in SolidCraft (the private skill has a script for this; it is not published): one spline face per cage face, a closed solid in under a second, and holes and cuts on it are fast. The cage must be closed and all quads, exported from Blender without the subdivision applied.
  - **Where the cage has a point with three, five or more faces round it, the solid is creased next to that point**, which Blender's surface is not: about 20 degrees at the sculpted bird's wing roots, sharper where such points lie close together. The private script prints the sharpest crease. Keep such points out of curved areas that must look smooth, look at the solid at gate 1, and say what you see. Refining twice (`--refine 2` in the private script) shortens the creases but makes every later cut slower.
  - Do not take the subdivided mesh in and convert it (`mesh.convert`): that gives tens of thousands of flat facets, and one hole then takes a minute and a half.
- **Keep printing in mind without doing it yet.** Three cheap habits now save a redesign later: no wall thinner than the material prints, no shape that can only be printed with a large overhang, and a mount on a wall grows out of the wall on a 45-degree slope. The rules are in `reference/fdm-design-principles.md`, `reference/fits-and-fasteners.md` and `reference/orientation-and-splitting.md`.

### 3. Take pictures

`screenshot {"source": "model", "view": "iso", "width": 960, "height": 600, "path": "..."}`, and `top`, `front` or `right` where they show something the iso view hides. SolidCraft only writes into folders it is allowed to use; copy the pictures to the job folder.

### Gate 1: show the concept

Show the pictures and say, in a few lines:

- what the object is and its overall size;
- which defaults and assumptions you took;
- what is not decided yet (printer, material, cuts).

Then ask one question with two answers: **change something, or go on to print preparation?**

- On a change: make it, take new pictures, ask again. Keep going round as long as the user wants.
- On "go on": save the design, then go to gate 2.

## Gate 2: printer, material and cut plan

Propose all three together and wait for a yes. Give your recommendation first.

### The printer

| | H2S | H2D |
| --- | --- | --- |
| Nozzles | One | Two |
| Plate to plan for | 340 x 320 mm, 340 mm high | **300 x 320 mm**, 320 mm high: only what both nozzles reach. The 25 mm at each side is the grey strip of one nozzle, and the owner's rule is to stay out of it |
| Choose it when | One material; a piece longer than 316 mm or taller than 310 mm; fewer cuts | A second material in the same print (a support interface, an inlay): the second nozzle changes material without flushing |
| The owner's saved project (settings) | PET-CF | PETG-CF |

Details: `reference/bambu-h2d-h2s.md`.

### The material

`reference/materials.md` (the owner's practice) first, then `reference/filament-guide-wiki.md` (not in this public copy). The printer and the material come into the 3MF from a project saved in Bambu Studio (see "Settings" below), so there must be such a project for the pair you propose.

### The cut plan

Say how many pieces, where each cut lies and why, how each piece will stand on the bed, how the pieces are joined, and where a support or a scaffold is needed. Rules: `reference/orientation-and-splitting.md`. In short:

- Every piece fits the plate of the chosen printer, with a little room at the edges, and is centred on it.
- A plate carries at most 950 g (the owner's rule; plates are packed to 900 g of estimated weight (the agent's number, not tested on a printer)).
- The largest flat face goes on the bed. Make every cut face a bed face where you can.
- Nothing leans out more than 45 degrees. If it does: turn or cut the piece, then change the shape, and only then model a support.
- A long thin piece that stands up gets a vibration scaffold.

## Phase 2: print preparation

Work in a copy: `save` the design under a new name ending in `printprep`. The concept stays as it is.

The private skill has tools for this phase; they are not published. They drive SolidCraft through its command-line program, design file in and design file out; an agent can send the same commands through SolidCraft's MCP connection. Each step is marked: **[tool]** has a generator or a check that was tested in SolidCraft (in this public copy the step says only what it must achieve and what to check); **[by hand]** is done with SolidCraft commands directly. One whole model has been through these tools, a sculpted bird (with a script that does every step below); that run found two faults in them, since repaired. Nothing made with them has been printed, so check what they make.

- **A model that comes from another CAD program** may be refused by SolidCraft's kernel check as it arrives, and then no cut works. How to go on with that check off and what to check instead is in the private tools' notes (not in this public copy).

### 1. Cut the object into pieces **[by hand]**

- `solid.split_body {"body": ..., "plane": {"origin": [x, y, z], "normal": [...]}}`. A face of another body or a sketch line can be the cutting tool too.
- The new piece gets a name like `Bar (1)`: rename both pieces at once (`body.rename`).
- Count the bodies and compare the volumes after every cut. A cut meant for one part can go through another.
- Check what a cut does to pockets and holes: a wall can become a ceiling in the next piece.

### 2. Join the pieces with dowels **[tool: the private skill has a script for this; it is not published]**

The owner's rules are in `reference/orientation-and-splitting.md` ("Joining the pieces"). In short: hexagonal dowels, modelled per joint; a little space; a hole that lies on its side gets a 45-degree roof; thick parts get one or two bigger, flatter dowels; snug is fine; a hole may be angled to stay inside the part.

Do this while the pieces still stand assembled, before step 3.

1. Decide per joint where the dowels go and how big they are, and in which direction each of the two pieces will be printed. That is your decision; the tool does not choose.
2. Wall check: every hole, grown by the wall it needs, must lie inside its piece. Move or shrink a dowel that fails.
3. Make the dowels: the dowels become bodies, and each piece gets its hole with a roof for its own print direction and a lead-in round the mouth.
4. Assembly check: each piece is slid on along its dowels and may not run into anything; pushed sideways it must.

- All dowels of one joint must point the same way, or the piece cannot be slid on. The assembly check finds it if they do not.
- The assembly check looks at one joint at a time. To check the whole object, put it together in one order, each piece slid on past everything that is already in place (the sculpted bird: 15 moves).
- A dowel whose hole does not keep its wall is made smaller by you: the sculpted bird's script tries 100 % down to 50 % in steps of 10 and keeps the largest that passes.
- Where a piece is too thin for a roofed hole, a dowel can lie in the plane between two layers and key three pieces.
- Numbers, all Claude's and none tested on the printers: 0.3 mm space all round, 1 mm at each end, at least 2 mm of wall round a hole, a 1 mm lead-in (the agent's number, not tested on a printer).

### 3. Stand every piece in its print direction **[by hand]**

- `solid.move` with `axis`, `angle` and `origin` turns a body; with `translate` it moves it. After the move the piece's lowest point is at Z = 0 and its bed face lies on Z = 0.
- A dowel lies on one of its flats.

### 4. Supports and scaffolds **[tool: the private skill has a script for this; it is not published]**

The piece must stand as it will be printed, so this comes after step 3.

- **A long thin piece standing up gets the owner's vibration scaffold.** You choose the side (the less visible broad face) and the place along the piece. The step makes the fin, the foot and a nub every 20 mm, joins them to the piece, and checks the result. **Hard rule: the bottom of the scaffold is never connected to the print**; keep 5 mm (the agent's number, not tested on a printer) at the bed, and treat it as a fault if the finished piece does not show two separate faces on the bed. Where the scaffold's upright plane leaves the piece before its top (a feathered wing tip, a blade that runs out to a point), end the scaffold at a height: the rest stands free. Say at gate 3 how much stands free.
- **A support:** the owner wants supports modelled, in this order: first turn or cut the piece, then change the shape so it carries itself, and only then add a support that is broken off afterwards. The private script makes that last kind, a thin wall from the bed to a line, and joins it to the piece. Any other support is modelled by hand.
- After either, run the measurement of step 5 again.

### 5. Check every piece **[tool: the private skill has a script for this; it is not published]**

| Check | How |
| --- | --- |
| It is one closed body of the volume you expect | `measure {"summary": true}` |
| It fits the plate, both ways round | Its bounding box against the plate of the chosen printer, less 2 mm (the agent's number, not tested on a printer) at every edge |
| What leans out past 45 degrees | Export the bodies as 3MF and measure per piece the area on the bed, the area past 45 degrees and how high it starts. The same line is in the plate report of step 9. It measures; you decide per piece whether to reshape, cut, support or accept, and you say which |
| The scaffold's foot does not touch the piece | The same line: two islands on the bed and the gap between them. The scaffold step checks it too |
| The pieces can be put together | The assembly check, in step 2 |

The model checks before slicing are listed in `reference/printability-checklist.md`.

### 6. Lay the pieces out on plates **[by hand; the packing is a tested script in the private skill, not published]**

- One plate is one rectangle of the plate size, and the plates lie side by side with room between them (the sculpted bird used 400 mm from plate to plate).
- **Centre the pieces on each plate and use the edges as little as possible** (owner's practice: it prints better). Pack several pieces close together and put the group in the middle.
- **On the H2D nothing may reach into a grey strip.** A piece longer than 300 mm lies with its long side along the 320 mm.
- The packing is arithmetic and needs no CAD program: from each piece's footprint and estimated weight, work out the plates with every piece's place and whether it is turned a quarter (the private skill has a script for this; it is not published). Then put the pieces there with `solid.move`.
- Write down the corners of every plate rectangle: the export needs them.

### 7. A region in another filament **[the mechanism is tested; a real pair is not]**

For a support interface, or any region that must print in a second filament: model a body that overlaps the piece exactly where the other filament must be, and name it `<piece name> :: modifier filament <number>`.

- The number counts the filaments of the settings project. **Both of the owner's saved projects hold one filament**, so a modifier for filament 2 is reported as a PROBLEM until there is a project with two.
- Open: not confirmed by the owner which filament is the support interface, and how thick the region should be. Ask.

### 8. Take a picture of every plate **[by hand]**

`screenshot` with `source: "model"`, `view: "top"` and `view: "iso"`, with a `path`. Copy the pictures to the job folder.

### 9. Export **[tool: the private skill has a script for this; it is not published]**

1. `export {"path": "...3mf", "format": "3mf"}` writes all bodies, with their names, where they stand. SolidCraft only writes into its allowed folders.
2. Split that file into plates, one per plate rectangle (x0,y0,x1,y1 in mm), using the saved settings project, and let Bambu Studio check and slice them.

- The printer comes from the settings project. For the H2D the plate rectangle is 300 x 320 mm, for the H2S 340 x 320 mm.
- Bambu Studio must load and slice every file, and the weight per plate goes into the report.
- **Read `report.txt`.** Every line that starts with `PROBLEM:` must be solved in the model, not explained away. A sliced plate over 950 g has to be split again.

What comes out, per export: a plain 3MF per plate, a Bambu Studio project per plate, **one Bambu Studio project with all plates** (`<name>_all_bambu.3mf`), and the report.

## Gate 3: present the result

First go through `reference/preprint-checklist.md`, sections 1 to 5, on the project you are about to hand over.

Give the user:

1. **The Bambu Studio project with all plates.** Not the plain 3MF: Bambu Studio's window puts a plain 3MF in the middle of the bed and loses the placement.
2. **The pictures** of the assembled object and of every plate.
3. **The report in a few lines:** printer and material, number of plates and pieces, weight and time per plate from the slice, and every problem or note.
4. **What was not checked or not tried**, by name. Say per piece what leans out past 45 degrees and what you decided about it. For now the list always includes: nothing was opened in another slicer.

Then ask for approval, or for changes. A change to the shape goes back to phase 1; a change to cuts, joints or layout goes back into phase 2.

The user opens the project in Bambu Studio, looks at the sliced preview (`reference/gcode-viewer.md`, not in this public copy) and prints. The last checks at the printer are in `reference/printability-checklist.md`.

## Settings: the saved Bambu Studio project

A Bambu Studio project carries its printer, process and filaments. The tool copies them from a project that was saved from Bambu Studio's window; it never makes them up.

| Printer and material | The owner's project |
| --- | --- |
| H2D, PETG-CF, 0.16 mm layers, 4 walls, 15 % infill | a saved Bambu Studio project |
| H2S, PET-CF, 0.16 mm layers, 4 walls, 15 % infill | a saved Bambu Studio project |

- Another user needs their own saved projects: ask for one per printer and material.
- For another material, or for two filaments, ask the user to save a project with those presets first.
- **Check the process before the project is used**: go through `reference/preprint-checklist.md`. Above all: sparse infill gyroid or rectilinear, never grid. Bambu's stock presets use grid, which clumps on the nozzle with PETG; the owner caught this on the first real job.

## What is missing

Tell the user when a job runs into one of these.

| Missing | Meanwhile |
| --- | --- |
| Choosing where dowels go, how big they are, and where a scaffold stands | The agent decides and gives the numbers; the tools build and check |
| Shrinking a dowel automatically when its wall check fails | Change the size yourself and check again |
| A scaffold that leans along a swept feather to its tip | The scaffold's plane stands upright: end it where the plane leaves the piece (on the sculpted bird's wing tips the top 51 mm stand free) |
| Supports other than a wall under a line | Model them by hand |
| A smooth surface next to cage points with three, five or more faces | A crease there (measured: about 20 degrees at the sculpted bird's wing roots, more where such points crowd). Design the cage round it, refine, or accept and say so |
| A print made with these tools | One whole model went through them, a sculpted bird; nothing has been printed |
| A saved project with two filaments | Ask the owner; needed for any modifier |
| The support-interface filament and the thickness of the interface | Open: not confirmed by the owner. Ask |
| A connection to the printers | The user prints from Bambu Studio |
| A project with a modifier seen in Bambu Studio's window; any other slicer | Say so at gate 3 |

## Where things are

| | |
| --- | --- |
| Which rule file to read when | `SKILL.md` |
| Orientation, supports, scaffold, dowels, splitting, placing | `reference/orientation-and-splitting.md` |
| The two printers | `reference/bambu-h2d-h2s.md` |
| Materials | `reference/materials.md` |
| Blender cages | `reference/blender-for-printing.md` |
| Traps in the tools | `reference/tool-traps.md` |
| Numbers that are not tested on a printer | `reference/untested-numbers.md` |
