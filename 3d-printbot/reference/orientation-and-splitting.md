# Orientation and splitting

The main lesson: how to orient a part on the bed, and when and where to cut it into pieces.

**Status:** started. Seven lessons from the owner so far, and the owner's rule on elephant foot in `slicer-settings.md`; the rest is to be filled from interview sessions with the owner. General design theory (strength direction, support-free shapes, splitting) is in `fdm-design-principles.md`.

## Orientation

### Put the largest face on the bed

- Orient the part so its largest diameter or largest flat face sits on the print bed. This makes the part more stable during the print.
- The more bed surface area is in contact with the model, the better the adhesion.

Example: a hose reducer from 25 mm to 38 mm is printed standing on the 38 mm end, not the 25 mm end.

### Keep overhangs at 45 degrees or less, and no supports are needed

- A part whose steepest overhang is exactly 45 degrees prints cleanly without supports, even in PET-CF at 300 degrees.
- Confirmed in practice: the hose reducer (barb backs, underside of the stop collar and the bore transition all at 45 degrees) came out pretty much perfect with no overhang artefacts.
- Confirmed again on a case job (PET-GF and PET-CF): openings with a 45-degree roof, sloped ribs and wall-grown mounts all printed without supports.
- Design the overhang limit into the part itself, so the orientation follows from the geometry.

### A screw mount on a wall must grow out of the wall

- A boss that hangs on a wall is a cantilever. It cannot be printed without supports unless its underside starts at the wall and rises at 45 degrees away from it.
- A cone under the boss does not solve it if the cone's tip sits on the boss's axis, away from the wall: the tip then starts in mid-air. Every face is at 45 degrees and the part still cannot be printed.
- So checking face angles is not enough. Also check that every layer has something under it: nothing may begin in mid-air.

(owner's practice, on a case job: screw mounts that are all cantilever structures cannot be printed without supports; make them printable by giving them a 45-degree base slope that connects to the walls.)

Confirmed in practice: the case with six such mounts was printed in PET-GF without any supports, and everything fits.

### A long thin part printed standing up needs a scaffold against vibration

- When a long thin part (a wing) stands straight up, the higher the print head goes, the more of the printer's vibration is fed into the part. It shows as vibration artefacts on the surface.
- The owner's fix: print a small scaffold next to the part, tied to it by a small nub. One nub every 2 cm of height.
- The scaffold is part of the same model as the part, so the slicer prints scaffold, nubs and part as one piece.
- Keep the scaffold small, so it does not waste filament, but sturdy, and give it a good surface on the bed.
- **Hard rule: the bottom of the scaffold is never connected to the print.** The small nubs higher up are fine. A connection at the bed needs a lot of post-processing.

For SolidCraft the scaffold is made and checked by a script, with the sizes below (the private skill has a script for this; it is not published). It built the sculpted bird's ten scaffolds on 25 November 2026 (not printed). Its plane stands upright, where the Fusion script's could lean along a feather: on the wing tips it stops at 204 of 255 mm and on the outer tail halves at 164 of 191 mm, and what is above stands free.

How this was modelled for the sculpted bird (modelled, **not printed**). The owner confirmed the sizes on 19 November 2026, apart from the first version's foot, which touched the print:

- A fin 1.8 mm thick stands at right angles to the part's broad face, on its less visible side. It is 45 mm wide at the bed and 8 mm at the top, and follows the part's lean and sweep 1.5 mm away from the skin.
- A foot of 20 x about 50 mm, 1.2 mm thick, lies on the bed.
- At the bed, foot and fin stay 5 mm clear of the part (the agent's number, not tested on a printer); the fin closes in to its 1.5 mm gap by the first nub, 20 mm up. The 5 mm is Claude's choice, not the owner's number. Measured on the ten pieces: 4.8 to 5.2 mm.
- Nubs 1.2 mm wide and 0.8 mm high bridge the 1.5 mm gap every 20 mm.
- Cost: 10 to 17 cm3 of filament per piece of 170 to 260 mm.
- On a wing tip that ends in separate feathers, the fin can only follow one feather. The others stand free above the point where the slots start.

### Model the supports yourself

(owner's practice: if an object needs supports, try to model the support yourself.)

Tried on the sculpted bird, in this order of preference (modelled, not printed):

1. Turn or cut the piece so the overhang is gone. Example: the head was split down the middle and laid on the cut, so eyes, brows and beak hook face up.
2. Change the shape so it supports itself, and say so. Examples: a web under each brow plate down to the skin; a collar under each eye bezel; a 45-degree peaked roof on a hole that lies on its side; a flat underside on a gear.
3. Only then a removable support: a 0.8 mm wall (the agent's number, not tested on a printer) under each propeller blade's lower edge, joined to the blade.

## Joining the pieces: printed dowels

The owner's practice:

- Pieces are joined with dowel pins that are modelled for each joint.
- A dowel is **hexagonal**, so it prints lying down without support.
- Leave **a little space** between dowel and hole, so the dowel is not hard to push in.
- **A dowel hole follows the overhang rule.** It needs a slanted roof.
- Dowels are shaped for the part. **A thick round part gets one or two bigger, flatter dowels**, so the pieces cannot shift.

- Dowel ends and hole mouths get a lead-in chamfer, so a dowel starts easily. The owner approved this on Claude's proposal.
- **Dowels that fit snugly are fine.** Every dowel in a joint keeps the same small space; none is loosened to allow for tolerance.
- **Do not allow for elephant foot at hole mouths, or anywhere else** (`slicer-settings.md`).
- **A dowel hole may be angled.** If a straight dowel would stick through a wall, angle the hole so it stays inside the part. That is fine as long as the overhang stays at 45 degrees or less.

For SolidCraft, dowels, their roofed holes and both checks are made by a script, with the numbers below (the private skill has a script for this; it is not published). It made all 34 of the sculpted bird's dowels again on 25 November 2026 (not printed): the same places and directions as in Fusion, 72 fits of 0.300 mm (the agent's number, not tested on a printer), and no overhang gained from the holes.

How this was modelled for the sculpted bird (modelled, **not printed**; the numbers are Claude's, not the owner's):

- Lead-in: a 45-degree chamfer of 1 mm (the agent's number, not tested on a printer) on both ends of every dowel and round every hole mouth (a quarter of the thickness on dowels thinner than 4 mm). At exactly 45 degrees it adds no overhang, also on a hole that opens on the bed face.
- **Check that the pieces can be put together**, not only that they fit when together. Each piece was slid on along its joint direction from 25 mm away, and at seven stops it shared no volume with its dowels or its neighbours. A control proves the check can fail: a piece pushed 3 mm sideways does run into its dowels.
- **Angled holes, as reworked on the sculpted bird after the owner's rule.** On the wings and tail blades each dowel now runs along the middle of the part's thickness, following its lean and sweep (up to 19 degrees off the joint face's normal), instead of straight out of the joint face. That let the dowels grow:

  | Joint | Straight hole | Angled hole |
  | --- | --- | --- |
  | Wing at 385 mm | 17.5 x 7 x 22 mm | 23.8 x 9.5 x 38 mm |
  | Wing at 645 mm | 12.5 x 5 x 22 mm | 16.3 x 6.5 x 38 mm |
  | Tail root | 11.2 x 4.5 x 18 mm | 13.8 x 5.5 x 28 mm |
  | Tail middle | 7.5 x 3 x 18 mm | 8 x 3.2 x 28 mm (the blade is only 8 mm thick there) |
  | Wing root | 5.8 x 5 x 20 mm | 14 x 8 x 30 mm (see below) |

- **How to find the angle:** measure the middle of the part's thickness 20 mm either side of the cut, at the place along the chord where the dowel goes. The line through those two points is the dowel's direction. Size the dowel at half the thickness there, and let the 2 mm wall check (the agent's number, not tested on a printer) shrink it if it does not fit (it shrank the tail-middle dowel to 80 %).
- **All dowels of one joint point the same way** (the average of their own lines), because the piece slides on along them. The assembly check takes each piece's direction of travel from its dowels.
- **The mouth chamfer is set against the joint face, not against the hole.** On an angled hole that opens on the bed face it then still leans exactly 45 degrees.
- **Where angling did not help: a layer too thin for a roofed hole.** At the wing root the top layer is 13 mm thick, and no angle gave room for a bigger hole with its roof. What worked instead: lay the dowel in the plane between two layers. Each layer gets half of it as a V-shaped groove in its bed face, which needs no roof at all, and the dowel keys three pieces at once (wing, top layer, middle layer). It is laid in before the top layer goes on.
- **Measuring a section: cut the mesh, do not look for mesh corners near the height.** The first version took the mesh corners within 6 mm of a height to find the wing's chord. A smooth wing can be meshed with long triangles that have no corner there: the left wing gave a chord of 1 mm, the right wing, its mirror image, was fine. The wall check caught it (only 80 % of the hole was inside the wing). The fix is to cut every triangle with the plane at that height.
- **The wall check is what makes bigger dowels safe.** Every change here was tried at full size first and only kept because the grown hole stayed inside the piece.
- One order of assembly works for the sculpted bird: stack the flat layers, join the two head halves, then slide on head, rear, wings and tail blades. No piece has to move in two directions at once.

- Space: 0.3 mm all round and 1 mm at each end (the agent's number, not tested on a printer), taken from the sliding fit in `fits-and-fasteners.md`. Measured on all 68 fits in the model: 0.30 mm. Not tested on the H2D.
- Flat dowels 24 to 30 mm wide and 8 mm thick on the thick fuselage joints and between flat layers; flat dowels a third of the local thickness on wings and tail blades (3 to 7 mm thick, 2.5 times as wide); small regular hexagons of 5 mm only at the wing root, where the layer is thin.
- **The roof belongs to the piece, not to the dowel.** The same hole needs a different roof in each of the two pieces it joins, because they are printed in different directions. In each piece the hole is closed off, in that piece's print direction, by faces leaning out no more than 45 degrees: a tent over the end of a hole that points down from the bed face, a peak along a hole that lies on its side. A hole that opens upward needs none.
- Turn a flat dowel so its wide side stands along the print direction of the piece where the hole lies on its side: its upper faces then lean only 30 degrees and the roof almost disappears (4 % extra volume instead of 30 %).
- Every hole, grown by 2 mm (1 mm at its chamfered mouth) (the agent's number, not tested on a printer), was checked to lie wholly inside its piece. Six of the first 34 positions failed that check and were moved or made smaller.
- No piece gained any overhang from its holes (measured before and after).

## Splitting a part into pieces

From the owner's practice:

- **On the H2D, cut and place for 300 x 320 mm, not for the whole bed.** The 25 mm at each side of the H2D's bed is reached by one nozzle only (the grey strips in Bambu Studio). (owner's practice: the H2D does not like it if the print falls into one of the grey areas, especially with multi-nozzle printing.) A piece may be up to about 316 mm long if it lies along the 320 mm depth (owner's practice: rotated 90 degrees, the model fits). So: longest side at most 320 mm less a small edge, the other side at most 300 mm less a small edge, and a piece that is too long for the width is turned a quarter about the vertical.
  - What went wrong first: the sculpted bird's plates were laid out 315 mm wide, for one nozzle's reach. The 312 mm centre pieces lay with their long side across the bed and reached into a grey strip. Turned a quarter they fit, and all 71 pieces went onto the same ten plates.

- **Centre the pieces on the build plate and use its edges as little as possible.** (owner's practice: centre the objects as much as possible on the build plate; it gives better print quality; use the edges as little as possible.) One piece goes in the middle of the plate. Several pieces are packed close together and the group goes in the middle; a row that is shorter than the others is centred too.
  - Why it prints better was not said.

General theory on when and how to split a part is in `fdm-design-principles.md` (a guide the owner handed over on 18 November 2026).

What the sculpted bird's print-prep taught (Claude's findings on a model, not printed, not yet confirmed by the owner).

- **Make every cut face a bed face.** Choose each cut so that the piece can stand or lie on it. Of 16 skin pieces, 15 then needed no support at all.
- **Check what a cut does to pockets.** A cut through the machinery bay turned the bay's rear wall into a ceiling of 101 cm2 in the next piece. Moving the cut behind the bay removed it.
- **Slice a body with a pocket into flat layers at the pocket's floor.** The floor then becomes the bed face of the layer below, and the pocket is a window through the layer above.
- **A thin part that sticks out sideways (a wing stub) goes with the layer that is cut near its edge line.** The height of the slicing plane was chosen by measuring the overhang for four candidate heights.
- **Cut a thin blade at right angles to its own length**, not along the model's axes, so the piece stands straight.
- **A groove that runs round a part lies flat when the part stands on end**, and its upper wall becomes a small roof. The grooves were made shallower (1.5 to 0.5 mm, about one line width) instead of sloping the roof.
- **Count bodies after every cut.** A plane meant for the wing also cut through the tail blades; those pieces had to be joined back on.
- **Measure, do not judge by eye.** For every piece in its print direction: height, footprint, area on the bed, area leaning out more than 45 degrees and how high above the bed it starts.
- **Scaling multiplies everything.** Scaled five times, a 3.6 mm screw hole is 18 mm, and parts that fitted with zero clearance still have zero clearance. Holes and fits have to be set again after scaling.
