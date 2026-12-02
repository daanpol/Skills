# Pre-print checklist

Go through this before a Bambu Studio project goes to the owner. Go through it again whenever a filament, nozzle, plate or process setting changes, even after the export report is clean.

**Why it exists:** the owner asked for it on 22 November 2026, after the first real job (a phone case job), to avoid mistakes like the ones on that job. On that job:

- The project carried **grid infill** from Bambu's stock process preset, against the owner's rule in `slicer-settings.md`. The owner caught it before printing.
- The rim was designed for **TPU**, which stretches over the phone, and was printed in a **rigid** filament. Nobody went back to the design.
- The two filaments came out on the **other regions than planned**: rim in PETG-CF, back in white PETG.

The model checks are in `printability-checklist.md`; this list is about the project around the model. Each item names the place in Bambu Studio's window where it is checked.

## 1. The process

In the Process panel, switch Advanced on.

- [ ] **Sparse infill pattern is rectilinear or gyroid** (Strength tab). Never grid, triangles, tri-hexagon, honeycomb or cubic: any pattern where the nozzle crosses a line it has already printed. With PETG, PETG-CF and PET-CF the material clumps on the nozzle (the owner's rule, `slicer-settings.md`).
  - Bambu's stock presets ("0.20mm Standard @BBL H2D" and the like) use **grid**, so a project made from a stock preset breaks the rule until the pattern is changed.
  - In the project file (`Metadata/project_settings.config`), rectilinear is stored as `"sparse_infill_pattern": "zig-zag"` and grid as `"grid"`. The owner's own projects hold `zig-zag`, once `hilbertcurve` (hilbert-curve infill, open: not confirmed by the owner).
- [ ] **Compare walls, infill and layer height with the owner's saved project for that material**, and say where they differ. The owner's projects for PETG-CF and PET-CF:
  - 0.16 mm layers, 0.2 mm first layer;
  - 4 walls, 5 top and 3 bottom layers;
  - 15 % rectilinear infill.
  - The owner uses around 16 walls on small PET-CF parts that must be strong (`materials.md`).
- [ ] **Supports and brim** are as intended: supports only where the model asks for them (the owner prefers modelled supports, `orientation-and-splitting.md`), brim on auto.
- [ ] **With two filaments:** the prime tower is on. "Use beam interlocking" (Others tab) is on for soft with hard (`bambu-h2d-h2s.md`). The owner has not said what to use for two rigid filaments: ask.

## 2. Filaments, nozzles and regions

- [ ] **Each filament slot holds the filament that will be loaded**, in the order the modifiers count: a body named `... :: modifier filament 2` prints in slot 2.
- [ ] **Nozzles:** slice, then read Filament Grouping in the preview. It must show each filament on the intended nozzle. On the H2D:
  - TPU goes on the right nozzle;
  - PPA-CF and PPS-CF go on the left;
  - TPU must not go into a hot end that has printed fibre filament unless it has had 3 to 5 cold pulls;
  - fibre filament needs a hardened nozzle.
  - The grouping is chosen automatically ("Auto For Flush") and can change when another printer is connected: check it again at the printer.
- [ ] **Regions:** in the preview, set the colour scheme to Filament and look at every region. Write down which filament prints which part ("rim: white PETG, back: PETG-CF") and say it when handing over. Compare it with the plan: on the phone case job it came out the other way round.
- [ ] **If the material of a part changed after the design** (soft to rigid, PETG to PETG-CF), go back to the design before printing. Fits, lips, snap-fits and clearances were sized for the old material (`fits-and-fasteners.md`, `mechanical-parts.md`).

## 3. Plate and temperatures

- [ ] **The plate type suits every filament on the plate.**
  - The owner's saved projects all use the **Cool Plate SuperTack**, also for PETG, PETG-CF and PET-CF. That is the owner's practice; the wiki says "not the cool plate" for PETG.
  - TPU: not on SuperTack (wiki), glue on another plate.
- [ ] **One bed temperature serves every filament.** Bambu Studio took the highest of the filaments' values on the phone case job (70 °C). Check that it suits each of them.
  - For PLA and TPU, open the door or top so the chamber stays cool (`bambu-h2d-h2s.md`).
- [ ] **Filaments are dry:** TPU and PETG always (`filament-guide-wiki.md`, not in this public copy).

## 4. Printer

- [ ] **The project's printer is the printer it goes to**: H2D or H2S, and the nozzle size.
  - When Bambu Studio offers to adapt the project to the connected printer ("Sync Printer Information"), answer Cancel unless that is the intent.
  - It turns an H2D project into an H2S project.
- [ ] **On the H2D,** nothing reaches into the grey strips: x 25 to 325 mm.
- [ ] **The pieces are centred,** and each plate holds at most 950 g.
- [ ] **The export report (`report.txt`) has no `PROBLEM:` line.**

## 5. Slice, read back, hand over

- [ ] **Slice and read the numbers:** time, layer count, and weight per filament.
  - Explain the differences from the modelled volumes: infill, the prime tower, interlocking.
  - A filament that should be used and is missing means a modifier did not take.
- [ ] **Go through the slicer-preview checks** in section 5 of `printability-checklist.md`.
- [ ] **Save the project after the last change**, and hand over that file with:
  - the printer, plate and filaments per nozzle;
  - which filament prints which region;
  - what was checked and what was not.

## 6. At the printer (the owner)

- [ ] **The last checks** in section 6 of `printability-checklist.md`: plate and nozzle clean, filament dry, enough on the spool, the right printer and profile.
- [ ] **The filaments are loaded on the nozzles** that the Filament Grouping shows.

## 7. During the print

- **Check the camera about every 30 minutes,** not more often (owner's practice: let the print finish; check every 30 minutes).
  - The camera is in Bambu Studio's Device tab. Look once at the first layer, then every half hour.
  - Report briefly: progress, the estimated end, and anything wrong.
- **Do not get in the owner's way on the owner's desktop.**
  - If Bambu Studio is minimized, restore its window (`user32 ShowWindow`). Opening the app again starts a second copy.
  - Do not touch the print controls.
- The first layer of a two-filament print is slow: on the phone case job it took about 25 minutes, with the idle nozzle cooling and heating at every switch. The Device tab's layer counter can lag behind the percentage.

Sources: the owner's words and the owner's saved projects (read on 22 November 2026); the Bambu Lab wiki.
