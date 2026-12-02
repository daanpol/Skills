# Printability checklist

What to check on a finished model before it is sliced, in the slicer preview, and at the printer.

**Status:** the checks come from the `3d-print-designer` skill in https://github.com/wilsonwaters/3d-printing (MIT licence, see `NOTICE.md`), handed over by the owner on 18 November 2026, plus the owner's own rules. Only the checks on the part are kept. The source's way of building models (OpenSCAD files, its file layout and its automated script) is not used: the owner does not like the models it produces, and models are built in Fusion or SolidCraft. The reasons behind each check are in `fdm-design-principles.md`.

## 1. Before modelling

- Write the requirements as a numbered list that can be measured, with units and tolerances. Example: "fits an 18 mm tube" becomes "outer diameter at most 17 mm".
- Decide the print orientation first, then the features. Model the part in its print orientation where the CAD program allows it, so what is on screen is what is printed. If the part is used in another orientation, write down which way is up in use.
- Pick the material within what the printer can do (`material-design-data.md`, `bambu-h2d-h2s.md`).
- If the part can be made either with or without supports, the default is without. Ask when the support-free version costs something (chamfered undersides, a split).
- For something with many parts or moving joints: write the parts breakdown first, with the load path and each joint's type, pivot, axis and limits (`machine-design-method.md`).
- For a part that must fit something that was only measured from photos: print a thin profile template or a draft fit piece first.

## 2. Checks on the model

Solid and size:

- [ ] Every printed part is one connected body. Nothing floats: raised text is sunk into its face, teeth overlap their hub.
- [ ] The body is a closed solid. Two solids that touch only along an edge or at a corner are not properly joined, and Bambu Studio reports that as edges needing repair. Let neighbours overlap by a real volume.
- [ ] Joined bodies overlap slightly, and cutting bodies pass through the faces they cut, so no two faces lie exactly on top of each other.
- [ ] Each part rests on the bed in its print orientation and fits the build volume, with 5 to 10 mm to spare at the edges.
- [ ] Every measurable requirement from the list is checked against the model by measurement, not by eye.

Printing without supports:

- [ ] No overhang beyond 45 degrees from vertical, or the supports are named and justified.
- [ ] **Nothing starts in mid-air: every layer has something under it.** A face-angle check cannot see this (the owner's lesson, `orientation-and-splitting.md`).
- [ ] Horizontal holes have a teardrop top, with the point facing up in the print direction.
- [ ] No flat unsupported undersides: chamfered or sloped. Bottom edges chamfered, top edges filleted.
- [ ] Arches are peaked or pointed, not round.
- [ ] Short spans are bridges within the material's bridge length.

Strength:

- [ ] The main loads run along the layers, not across them.
- [ ] No sharp inside corners: at least a 1 mm fillet where there is stress.
- [ ] Wall thicknesses are whole multiples of the line width.
- [ ] Ribs instead of thick walls where that works.
- [ ] Holes have enough wall around them; a hole through a thin wall gets a local boss.

First layer:

- [ ] No allowance for elephant foot in the model: the slicer compensates (the owner's rule, `slicer-settings.md`).
- [ ] The first layer is one connected region where possible; no island under 1 cm2.
- [ ] Footprint corners rounded for materials that warp.

Fits and fasteners (`fits-and-fasteners.md`):

- [ ] Holes are drawn larger by the hole compensation plus the fit allowance.
- [ ] Mating parts have the clearance for their material.
- [ ] No metal screw into a printed thread; inserts, nuts and self-tap holes follow the rules.

Several parts:

- [ ] Each part has its own print orientation written down.
- [ ] Mating and moving parts do not intersect in the assembled position. For anything that moves, also at mid-travel and at the end of travel.
- [ ] Look at a section view: holes go all the way through, walls are not paper thin, threads and mechanisms engage.
- [ ] The moving-parts checks in `mechanical-parts.md`.
- [ ] Every joint is moved through its whole range in small steps, and a little past its limits, with zero collisions and the smallest clearance written down. Joints that can reach each other are also checked in combination (`machine-design-method.md`).

Looking at pictures is not measuring: sizes come from the CAD program's measurements, shape and proportion from the views.

## 3. A second pair of eyes

For a new design, a structural change, a change of orientation or a change of material, have the model reviewed by someone who did not build it (a second Claude session or a person), with the requirement list, the printer and the material. They look at views and sections and walk through section 2. A changed number or a cosmetic change needs only a re-check of what the change could have broken: a new overhang, a wall no longer a multiple of the line width, a new coincident face.

Things only a real print can prove (a real bolt fits, a snap holds) are reported as open, not as passed.

## 4. Export

- Export a mesh fine enough that curves stay round on small radii: about 2 degrees per segment and 0.5 mm smallest segment is a good target.
- STL works everywhere. 3MF is smaller and is what Bambu Studio prefers. Bambu Studio also reads STEP.
- Open the mesh in the slicer and look for holes in the surface, inside-out faces and repair warnings before slicing. A model built as a clean solid rarely needs repair.
- Write the print settings down with the part: material, layer height, walls, infill percentage and pattern, supports, orientation, notes (drying, temperature, cooling).

## 5. Slicer preview

- [ ] Walls: right thickness, no gaps or missing perimeters.
- [ ] Infill: connects to the walls, density as set.
- [ ] Supports: only where intended.
- [ ] Bridges: short and anchored at both ends.
- [ ] First layer: full coverage, enough contact with the bed.
- [ ] Top surface: closed, no infill showing through.
- [ ] Travel moves shown, to judge the stringing risk.
- [ ] Total filament under 950 g on one plate (the owner's rule, `slicer-settings.md`).

| What you see | What to do |
| --- | --- |
| A wall made of a single line | The model is too thin for the nozzle: thicken it |
| Gaps between infill and walls | Raise the infill-to-wall overlap |
| Sections floating without support | Fix the model, or enable supports |
| Infill pattern visible on top | Add top layers |
| Huge support structures | Turn the model, split it, or use tree supports |

## 6. At the printer

- [ ] Build plate clean.
- [ ] Nozzle clean.
- [ ] Filament dry, spool turns freely.
- [ ] Enough filament for the print (the source says plus 20%; the owner's rule is at most 950 g per plate from one roll).
- [ ] Right printer and filament profile selected; settings match what was written down with the part.
