# FDM design principles for CAD

How to design a part so that it prints well: strength direction, walls and ribs, corners, support-free shapes, holes and tolerances.

**Status:** general theory, taken from the `3d-print-designer` skill in https://github.com/wilsonwaters/3d-printing (MIT licence, see `NOTICE.md`), which the owner handed over on 18 November 2026. That skill is written for OpenSCAD; here everything is described as geometry, so it applies in any CAD program. It covers PLA, PETG and ABS on a 0.4 mm nozzle, and says nothing about PET-CF, PET-GF or the H2D and H2S. The owner's own practice wins wherever the two disagree; those places are listed first.

Related files from the same source: `fits-and-fasteners.md` (clearances, hole sizes, screws and inserts), `mechanical-parts.md` (gears, snap-fits, hinges), `material-design-data.md` (PLA, PETG and ABS) and `design-checks-and-review.md` (how to check a design before printing; not in this public copy).

**Angles in this file** are measured from vertical unless a table says otherwise: 0 degrees is a vertical wall, 90 degrees is a flat ceiling. "An overhang of at most 45 degrees" means the surface leans at most 45 degrees away from vertical.

## Where this guide disagrees with the owner's practice

| Topic | This guide | The owner's practice (wins) |
| --- | --- | --- |
| Grid infill | Recommends "grid or gyroid" for a standard part, and calls grid good for XY loads. | Never grid, or any pattern where the nozzle crosses a line it has already printed. Gyroid or rectilinear. See `slicer-settings.md`. |
| Triangular infill | Recommends it for maximum strength and compression. | Falls under the same rule: the Bambu wiki names grid and triangles as the patterns where the nozzle crosses printed lines (`print-problems-and-finishing.md`, not in this public copy). Not advised until the owner says otherwise. |
| Honeycomb infill | Calls it very good in compression. | The owner names only gyroid or rectilinear, so not advised until the owner says otherwise. Same treatment as in `slicer-settings.md`. |
| Elephant foot | Chamfer every bottom edge by 0.2 to 0.5 mm to cancel it. | Never take it into account: the Bambu Lab printers do not have it and the slicer compensates. See `slicer-settings.md`. |
| Wall count | 6 or more walls give diminishing returns; more than 5 is "over-engineering". | Around 16 walls for a high-strength small part in PET-CF (the hose reducer). |

Open points, not conflicts:

- The guide's strength, bridge and elephant-foot numbers are for PLA, PETG and ABS. There are none for PET-CF or PET-GF.
- The guide's bridge lengths for PETG (10 to 15 mm clean) are not checked against the owner's printers.
- The guide's hole and clearance numbers were measured on a Bambu X1C with a 0.4 mm nozzle in PETG. They are not measured on the H2D or H2S, or in PET-CF or PET-GF. See `fits-and-fasteners.md`.
- Where this guide and the Bambu Lab wiki give different numbers, both are recorded. The owner has not said which of the two ranks higher.

## The first rule: design for the print orientation from the start

Do not design a generic shape and then work out how to print it. Every design decision must account for how the part is built: layer by layer, bottom to top, with strength that depends on direction.

This matches the owner's lessons in `orientation-and-splitting.md`: design the overhang limit into the part, so the orientation follows from the geometry.

## Strength depends on direction

The bond between layers is always the weakest point. This is the most important structural fact for FDM.

Strength across the layers (Z) as a share of strength along the layers (XY):

| Material | Tension | Compression | Impact |
| --- | --- | --- | --- |
| PLA | 50-70% | 80-95% | 30-50% |
| PETG | 65-75% | 75-90% | 50-70% |
| ABS | 30-50% | 70-85% | 40-60% |

Compression is affected much less than tension: a compressive load squeezes the layers together instead of pulling them apart.

The owner's note that fibre-filled filaments have weaker layer adhesion (`materials.md`) points the same way for PET-CF; the guide has no numbers for it.

### Load path rules

| Load | Rule |
| --- | --- |
| Tension | Never in the Z direction if it can be avoided. Align it with the XY plane. If unavoidable, make the cross-section 2 to 3 times larger. |
| Compression | The Z direction is acceptable. Failure is by buckling, not by layers separating. Use thick perimeters. |
| Bending | Put the neutral axis parallel to the layers. The surface in tension must be a continuous XY extrusion. |
| Shear | In the plane of the layers (XY) is excellent. Across the layers (Z) is the weak point. |
| Torsion | A hollow shaft with the layers running along the wall (continuous in XY) is strong. |

## Walls, infill and ribs

**Adding one perimeter is roughly worth doubling the infill percentage for strength.** Perimeters use material far more efficiently than infill. This agrees with the owner's rule to raise the wall count for strength.

| Perimeters (0.4 mm nozzle) | Wall thickness | Use |
| --- | --- | --- |
| 2 | 0.8 mm | Non-structural, display |
| 3 | 1.2 mm | Standard functional |
| 4 | 1.6 mm | High-strength mechanical |
| 5 | 2.0 mm | Critical structural |
| 6 or more | 2.4 mm and up | Diminishing returns (guide); the owner goes to about 16 |

The guide's combinations. The last column is not the guide's: it is the pattern to use under the owner's rule.

| Goal | Perimeters | Infill | Pattern in the guide | Pattern to use |
| --- | --- | --- | --- | --- |
| Lightweight | 2 | 10% | Lines | Lines (non-crossing according to the wiki) |
| Standard | 3 | 15% | Grid or gyroid | Gyroid |
| Strong | 4 | 20% | Gyroid | Gyroid |
| Maximum | 5 | 30% | Gyroid or triangular | Gyroid |

The guide calls more than 5 perimeters with 30% infill rarely justified.

Infill patterns according to the guide:

- **Gyroid:** best all-round. Equal strength in all directions, no weak planes. The default.
- **Grid:** good for XY loads, fast. Not allowed by the owner's rule.
- **Triangular:** excellent in compression. Lines cross; not advised, see the table at the top.
- **Honeycomb:** very good in compression, slow to print. Not advised, see the table at the top.

### Ribs: the most material-efficient reinforcement

A thin rib prints as solid wall (all perimeters, no infill), so it is very strong per gram.

| Parameter | Value |
| --- | --- |
| Rib thickness | 1.2 to 2.0 mm (3 to 5 perimeters) |
| Rib height | 2 to 5 times the rib thickness (unsupported) |
| Rib spacing | 10 to 20 mm to stiffen a panel |
| Fillet at the base | 0.5 to 1.0 mm minimum, to spread the stress |

- **Print ribs vertically whenever possible.** A vertical rib is a continuous perimeter wall and extremely strong. A horizontal rib (parallel to the layers) is 50 to 80% weaker.
- One 2 mm rib uses about 10 to 20% of the material of the same cross-section printed solid. Three ribs at 10 mm spacing give about 30 to 40% of the stiffness at about 20% of the weight.

## Stress concentration

A sharp internal corner that lines up with a layer boundary is where a crack starts. The guide calls this the number one cause of FDM part failure.

| Corner | Stress concentration factor |
| --- | --- |
| Sharp (0 mm radius) | 4 to 10 times |
| Small fillet (0.5 mm) | 2 to 3 times |
| Medium fillet (1 to 2 mm) | 1.5 to 2 times |
| Large fillet (3 mm and up) | 1.1 to 1.3 times |

### Fillet or chamfer

| Place | Use | Reason |
| --- | --- | --- |
| Bottom surfaces | 45-degree chamfer | Self-supporting, no supports |
| Top surfaces | Fillet | Looks better, no support concern |
| Internal corners under stress | Fillet of 2 mm or more | Best stress distribution |
| Angled surfaces | Chamfer | Cleaner staircase pattern |

**Rule: fillet on top, chamfer on the bottom. At least 1 mm on every internal corner.**

A fillet on an underside needs support, because the curve starts out horizontal. A 45-degree chamfer does not.

## Choosing the print orientation

Priority order:

1. **No supports** (strongest preference): orient the part so every overhang is at most 45 degrees. Printing without supports is the default goal.
2. **Load path:** main loads in the XY plane, along the layers and not across them.
3. **Surface quality:** critical faces perpendicular or parallel to the bed.
4. **Accuracy:** critical tolerances in XY.
5. **Print time:** a lower part prints faster.

Parts that flex (fins, barbs, snap arms, springs) must bend within the plane of the layers. Bending across the layers peels them apart. Gears print flat, so the tooth loads lie in XY.

When 1 and 2 conflict, prefer support-free, unless the part carries a significant structural load. In that case ask the person which trade-off they prefer.

Design the orientation into the model:

- Make one face clearly the bottom: the largest flat surface. This is the owner's first lesson in `orientation-and-splitting.md`.
- Keep all slopes on the upper part within 45 degrees of vertical.
- Consider engraving "PRINT THIS SIDE DOWN" on an inside surface.

### When to split a part

- Geometry that needs many supports and cannot be turned: splitting is often better than printing with supports.
- Opposing orientation needs (critical surfaces on the top and on the bottom).
- L-shaped or branching geometry.
- Loads in several perpendicular directions.
- A part larger than the build volume.

How to split for support-free printing:

1. Find the boundary of the overhang.
2. Split the part along that boundary into two pieces.
3. Print each piece with its flat split face on the bed.
4. Join with glue, fasteners or alignment pins.

This often gives a stronger result than printing with supports, because both pieces have the best layer direction.

## Designing without supports

Supports waste material, leave marks, risk failures and add finishing work. The aim is to remove them through shape and orientation.

### The 45-degree rule

- **At most 45 degrees from vertical:** self-supporting.
- **Conservative target:** 40 degrees, safe on any printer.
- **Aggressive target:** 50 to 55 degrees, on a well-tuned printer with good cooling.

Per material, according to the guide:

| Material | Largest overhang without support | Notes |
| --- | --- | --- |
| PLA | 60 to 70 degrees | Best, because it sets fast under the fan |
| PETG | 45 to 50 degrees | Hotter and less cooling; 30 to 45 droops slightly, 45 to 50 sags, past 50 needs support |
| ABS | 40 to 45 degrees | The fan stays off; 45 to 50 sags noticeably |

The owner's practice: exactly 45 degrees printed cleanly in PET-CF at 300 degrees, and at 300 degrees overhangs beyond 45 degrees suffer (`materials.md`). So for PET-CF do not use the aggressive target.

Also from the owner: a face at 45 degrees is not enough if the shape starts in mid-air. Every layer needs something under it (`orientation-and-splitting.md`).

### Replace flat overhangs with angled shapes

A flat horizontal overhang (shelf, ledge, lip) always needs support.

| Instead of | Use | Why |
| --- | --- | --- |
| Flat shelf or ledge | 45-degree chamfer on the underside | Self-supporting and still works |
| Rectangular pocket open at the bottom | Pocket with a chamfered or V-shaped floor | No horizontal overhang |
| Flat-topped opening or round arch | Pointed (gothic) arch or 45-degree peaked top | Both sides self-supporting |
| Horizontal step outward | 45-degree ramp, or a staircase of steps of at most 45 degrees | Each step carries the next |
| Flat ceiling in an enclosure | Domed, peaked or bridged ceiling | No large flat overhang |

### Features that must stick out

- **Staircase:** a series of small steps, each overhanging the one below by at most 45 degrees.
- **Taper from below:** start the feature at the base and let it grow outward at 45 degrees or less. The owner's wall-grown screw mount is this technique.
- **Built-in support ribs:** thin vertical ribs under the overhang that stay as a structural part of the design.

### Gothic arch instead of a round arch

A semicircular arch is horizontal at its top. An opening whose top closes at 45 degrees or steeper is self-supporting. Two ways to draw it, for an opening of width w:

- **Peaked top:** two straight lines from the top of the side walls, each at 45 degrees, meeting in the middle. The peak is w/2 above the top of the side walls. This is the simplest and the lowest.
- **Pointed (gothic) arch:** two circular arcs that start vertical at the side walls and cross in the middle. For the crossing point itself to be no flatter than 45 degrees, each arc's centre must lie 1.21 x w beyond the middle of the opening, on the opposite side, at the height where the arc starts (arc radius 1.71 x w). The point is then 1.21 x w above that height. Arcs with their centres closer in give a lower arch, but its top is flatter than 45 degrees.

Note: the source gives a code example for this profile that does not produce a point; it produces a flat top about half the width of the opening. The two shapes above are worked out here from the 45-degree rule instead.

### Bridges

Longest reliable bridge according to the guide:

| Material | Clean | Functional |
| --- | --- | --- |
| PLA | 25 mm | 60 mm |
| PETG | 10 to 15 mm | 20 mm |
| ABS | 15 mm | 30 mm |

The guide also gives an absolute maximum with tuned settings: PLA 80 to 120 mm, PETG 30 mm, ABS 50 mm.

- Keep bridges as short as possible. Several short bridges are better than one long one.
- Add pillars under long spans.
- Give the bridge a 0.5 mm ledge to land on at each end.
- Turn an overhang into a bridge where the orientation allows it: a span held at both ends prints, a ledge held at one end does not.

Slicer settings for bridges are in `slicer-settings.md`.

### Chamfered shelf

To replace a flat shelf or ledge: keep the top face full size, and make the underside smaller by the chamfer on every free side, so the sides slope at 45 degrees from the small underside up to the full top. Leave at least one layer of full-size vertical edge at the top.

### Teardrop holes for horizontal holes

A round hole whose axis is parallel to the bed is horizontal at its top. Use a teardrop profile instead:

- Bottom half: an exact semicircle.
- Top half: two straight lines, tangent to the circle at 45 degrees either side of the top, that meet in a point.
- For a hole of radius r the point is r x 1.414 above the hole's axis.
- The point must face up in the print direction. Check this again after turning the part.

Use it for bolt and shaft holes that must print without supports; the bolt rests in the round bottom half.

Printed evidence from the source (PETG, Bambu X1C, 0.2 mm layers; first version failed, the fix is not confirmed by a print):

- A 3.35 mm horizontal bore through a 2.4 mm wall broke through both faces and left a slot along its whole length. Thicken the wall locally so at least 2.5 mm of plastic surrounds the bore.
- A teardrop whose point faced sideways let the roof of the hole sag.
- A tab added to the part after the bore was cut plugged one end of it. Cut holes last, after everything is joined.

### Lessons from the source's printed parts

| Lesson | Numbers | Printer, material | Status |
| --- | --- | --- | --- |
| A chamfer that stops short of the edge prints as a flat land. Run it past the edge to get a sharp edge. | A bevel that stopped 0.3 mm short printed square; a 2.4 mm wall top stayed flat until tapered to a point | X1C, PETG | Printed and failed, seen on two prints |
| A ball stud can print lying on its side without supports: a flat on the ball on the bed, a keel under the root of the neck with sides no flatter than 40 degrees from vertical, and a bridge under the rest of the neck. | 17 mm ball, 8 mm flat, about 9 mm bridge, neck 14 mm tapering to 10 mm | X1C enclosed, ASA, 0.2 mm layers, 6 perimeters, 20% gyroid | Printed and worked on a test piece |
| Fins that grip by flexing must have a constant cross-section along Z and lean sideways, so they bend within the layers. | Thin barbed fingers that flexed across the layers snapped off when pushed into an 18 mm tube | PETG, 0.2 mm layers | Printed and failed; the replacement is not confirmed by a print |
| Sizes of a mating part estimated from photos can be far off. Print thin profile templates and a draft fit piece first. | A ledge guessed at 6 mm was 18 mm. Templates 2.4 mm thick take about 20 minutes; draft fit print in PLA, 0.28 mm layers, 2 walls, 8% lightning infill | X1C | Printed, corrected by fitting |
| A chamber that must pour out liquid needs a low lip. | Walls 11 mm above the pour edge needed about 90 degrees of tilt to drain; redesigned to a 1.8 mm lip | X1C, PETG | Printed and failed; fix not confirmed |

## First layer and bed adhesion

### Elephant foot

**Overruled by the owner (19 November 2026): do not design for elephant foot.** The rest of this section is the guide's text, kept for printers that are not Bambu Lab's.

The first layer spreads 0.2 to 0.5 mm wider because it is squeezed onto the bed. Design a small 45-degree chamfer on the bottom edge to cancel it:

| Material | Chamfer width |
| --- | --- |
| PLA | 0.3 to 0.4 mm |
| PETG | 0.4 to 0.5 mm |
| ABS | 0.2 to 0.3 mm |

How to draw it: the outline that touches the bed is the nominal outline moved inward by the chamfer width; it widens at 45 degrees and reaches the nominal outline at a height equal to the chamfer width. The squeezed first layer then spreads back out to about the nominal size. Apply it to every edge that touches the bed.

The slicer has its own elephant foot compensation; see `slicer-settings.md`. Do not apply both without checking.

### Open footprints: keep the first layer in one piece

For a part whose footprint is open (a lattice, grid, frame, ribbed or perforated plate), any slot, notch or channel cut all the way down to the bed cuts the first layer into separate islands with free ends. PETG curls up from free ends, and a slicer brim cannot reach islands in the middle of the part. This is a matter of geometry, not of settings.

Measured by the guide's author on a 196 mm PETG lattice (a plant pot stand) on a textured PEI plate:

| | Channels cut down to the bed | Channels on a sill, with a flared foot |
| --- | --- | --- |
| Separate first-layer islands | 36 (average 0.9 cm2) | 1 |
| Area touching the bed | 32.6 cm2 | 72.8 cm2 |
| Result | Printed: peeled off repeatedly, with and without brim | Measured on the sliced model only; the source's print log does not report a successful reprint (its skill file says "prints") |

The brim made no difference because it reaches only the roughly 20 outer pieces, not the 16 in the middle. The fix used a 0.8 mm sill and a 0.6 mm flare. Printer: Bambu X1C, PETG, 5 perimeters.

1. **Never cut a through-feature down to the bed on an open footprint.** Let it start on a sill of at least 3 layers (0.6 to 0.8 mm), so the bottom stays one connected region.
2. **Flare the foot instead of chamfering it** wherever nothing has to mate at the bed: make every wall about 0.5 to 0.8 mm wider per side at the bed and taper back at 45 degrees. It is self-supporting and works as a brim that is part of the model. Then set the slicer's elephant foot compensation to 0 and leave out the elephant foot chamfer on that face.

Warning signs when checking a first layer: an island smaller than 1 cm2, or a largest region that holds less than 20% of the contact area.

### Designing against warping

- Round the corners of the footprint: 5 to 10 mm radius for PETG, at least 2 mm for ABS. Sharp corners concentrate the warping stress.
- Chamfer the bottom edges.
- Leave room around the base for a brim (5 to 10 mm for PETG, 8 to 15 mm for ABS): no delicate features at the base edge.
- ABS: avoid large flat bottoms. Add relief features or ribs every 20 to 30 mm on large flat panels, taper changes in cross-section over 3 to 5 mm, and prefer tall walls to wide flat areas (print flat panels on edge where possible).
- Typical corner lift: PLA 0.1 to 0.5 mm on parts over 150 mm, PETG 0.5 to 2 mm on parts over 100 mm. Warping is the main failure of ABS.

### Designing against stringing (PETG)

PETG strings 3 to 5 times worse than PLA. Reduce travel moves and the places strings can catch:

- Connect separate features where possible.
- Make protrusions at least 2 mm in diameter.
- Avoid small details on large flat surfaces.
- Put 0.5 to 1 mm fillets on sharp outside corners.
- Give the seam a corner or edge to hide in.
- Space several parts on a plate more than 10 mm apart and line holes up in rows.

The owner's note in `materials.md` that the hairs on the PET-CF reducer were dust, not stringing, still stands; this section is the guide's advice for PETG.

### Mouse ears

Small discs at the corners of the base hold the part to the bed and come off more easily than a slicer brim.

- Diameter 10 to 20 mm, thickness one layer.
- 2 to 4 per part, at the corners of the base.
- A score line between ear and part makes removal easy.
- For ABS the guide gives smaller ears: 3 to 5 mm discs, one layer thick, at the corners of a rectangular base.

Bambu Studio can add brim ears itself; see `bambu-studio-tools.md` (not in this public copy).

## Designing for the nozzle size

Make a wall thickness a whole number of extrusion widths (about 1.125 times the nozzle diameter). A thickness in between forces weak gap-fill passes.

| Walls | 0.4 mm nozzle | 0.6 mm nozzle |
| --- | --- | --- |
| 2 | 0.9 mm | 1.35 mm |
| 3 | 1.35 mm | 2.0 mm |
| 4 | 1.8 mm | 2.7 mm |

Note: the perimeter table further up uses 0.4 mm per wall (0.8, 1.2, 1.6 mm) and this one 0.45 mm. Both are in the guide. The real value is the line width set in the slicer; check it there.

What the nozzle size sets, according to the guide:

| Design value | Rule | 0.2 mm | 0.4 mm | 0.6 mm |
| --- | --- | --- | --- | --- |
| Extrusion width | nozzle x 1.125 | 0.225 mm | 0.45 mm | 0.675 mm |
| Thinnest wall | 2 x extrusion width | 0.45 mm | 0.9 mm | 1.35 mm |
| Smallest free-standing feature | about 4 x extrusion width | about 0.9 mm | about 1.8 mm | about 2.7 mm |
| Hole compensation (typical, if not measured) | see `fits-and-fasteners.md` | +0.2 mm | +0.3 mm | +0.4 mm |
| Sliding clearance per side | about 0.5 x nozzle | 0.1 mm | 0.2 mm | 0.3 mm |
| Thinnest line of raised text | about 6 x nozzle | 1.5 mm | 2.5 mm | 3.0 mm |
| Thinnest line of engraved text | about 2.5 x nozzle | 0.5 mm | 1.0 mm | 1.5 mm |
| Thickest layer | about 0.75 x nozzle | 0.15 mm | 0.3 mm | 0.45 mm |

### Wall thickness by purpose

| Purpose | Minimum | Recommended |
| --- | --- | --- |
| Decorative | 0.8 mm (2 perimeters) | 1.2 mm |
| Light functional | 1.2 mm (3 perimeters) | 1.6 mm |
| Structural | 1.6 mm (4 perimeters) | 2.0 mm |
| Heavy duty or impact | 2.0 mm (5 perimeters) | 2.4 mm and up |

ABS needs each of these one step thicker (minimum 1.2 mm decorative, 2.0 mm structural) because of its shrinkage stress.

### Smallest features (0.4 mm nozzle)

| Feature | Minimum | Practical |
| --- | --- | --- |
| Wall | 0.8 mm | 1.2 mm |
| Pin diameter | 1.5 mm | 2.0 mm |
| Hole diameter | 1.0 mm | 1.5 mm |
| Slot width | 0.8 mm | 1.2 mm |
| Text height | 2.0 mm | 3.0 mm and up |
| Raised or engraved depth | 0.3 mm | 0.5 mm |
| Detail | 0.4 mm | 0.8 mm |

ABS needs larger minimums: pin 2.0 mm, hole 1.5 mm, slot 0.8 mm, depth 0.4 mm.

## Dimensional accuracy

| Axis | Typical | Well tuned |
| --- | --- | --- |
| XY | plus or minus 0.1 to 0.2 mm | plus or minus 0.05 mm |
| Z | plus or minus 0.05 to 0.15 mm | plus or minus 0.02 mm |

The guide says in its orientation list that XY is more accurate than Z, while this table gives the smaller error to Z. Both statements are in the guide; open.

Shrinkage:

| Material | Shrinkage | Scale to compensate |
| --- | --- | --- |
| PLA | 0.3 to 0.5% | 1.003 to 1.005 |
| PETG | 0.3 to 0.8% | 1.003 to 1.008 |
| ABS | 0.8 to 1.5% (the ABS data sheet in the same source says 0.4 to 0.9%) | 1.008 to 1.015 |

ABS shrinks more in XY than in Z, and more at high infill. Print parts that must mate on the same plate so they shrink alike.

Compensation rules:

- Holes print 0.1 to 0.3 mm too small. How much to add is in `fits-and-fasteners.md`.
- Outside features print 0.05 to 0.1 mm too large.
- Make Z sizes a multiple of the layer height. Example: 10.2 mm is 34 layers of 0.3 mm, exact; 10.0 mm is 33.33 layers and comes out at 9.9 mm.
- The first layer is 10 to 30% compressed and 0.2 to 0.5 mm wider.

### Stepping on sloped surfaces

At 0.2 mm layers. Angles in this table are measured from horizontal:

| Angle from horizontal | Step | Result |
| --- | --- | --- |
| 15 degrees | 0.77 mm | Severe stepping |
| 30 degrees | 0.40 mm | Noticeable |
| 45 degrees | 0.28 mm | Visible close up |
| 60 degrees | 0.23 mm | Slight |
| 75 degrees | 0.21 mm | Nearly smooth |
| 90 degrees (vertical) | 0.20 mm | Layer lines only |

Design visible surfaces at 60 degrees or more from horizontal for the best finish. A deliberate texture 0.2 to 0.5 mm deep hides layer lines on sloped surfaces.

Surface by face: the face on the bed is the smoothest, the top is good, vertical walls show regular layer lines. Put mating surfaces on vertical walls for the most consistent size, and keep supports off visible and mating surfaces.

## Common mistakes

### Too much

- More than 30% infill: little benefit, much material and time.
- More than 5 perimeters: under 5% extra strength per perimeter (guide; the owner uses far more for PET-CF strength parts).
- 100% infill in large sections: use perimeters with 20% infill.
- Walls over 5 mm: use ribs.

### Too little

- No fillets on internal corners: the number one cause of failure.
- Ignoring the weak Z direction: a hook printed upright fails at 30% of the expected load.
- The same thin wall everywhere: make it thicker at stress points.
- Using data-sheet strength without a safety factor: use 2 to 3 times for XY and 3 to 5 times for Z.
- Holes not compensated: design them 0.2 to 0.3 mm larger.

### Habits from CNC and injection moulding that fail in FDM

- Sharp internal corners (cracks start at layer boundaries).
- Walls under 0.8 mm (cannot be printed reliably).
- Tolerances under 0.1 mm (FDM reaches 0.1 to 0.2 mm).
- Holes under 1.5 mm (come out oval or filled).
- Assuming the material is equally strong in all directions.
- One uniform wall thickness (a missed chance to optimise).
