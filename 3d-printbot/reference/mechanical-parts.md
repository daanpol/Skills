# Mechanical parts

Design numbers for snap-fits, living hinges, pin hinges, dovetails, bearing seats and gears.

**Status:** general theory from the `3d-print-designer` skill in https://github.com/wilsonwaters/3d-printing (MIT licence, see `NOTICE.md`), handed over by the owner on 18 November 2026. Only the design numbers are kept; the modelling itself is done in Fusion or SolidCraft. It covers PLA, PETG and ABS only, and nothing here is checked on the owner's printers or in PET-CF or PET-GF. Screws, inserts and clearances are in `fits-and-fasteners.md`.

## The rule for everything that flexes

Fins, barbs, snap arms and springs must bend **within the plane of the layers**. Bending across the layers peels them apart. Print snap features with their length lying along the layers.

## Snap-fits

| | PLA | PETG | ABS |
| --- | --- | --- | --- |
| Suitability | Brittle, the worst common filament for this | Excellent | Good |
| Largest strain, repeated use | 1.0 to 1.5% | 5 to 8% | 3 to 5% |
| Largest strain, single use | 2 to 3% | 10 to 15% | not given |
| Arm length to thickness | at least 10:1 | 10:1 to 15:1 | 5:1 |
| Hook depth (undercut) | 0.3 to 0.5 mm | 0.5 to 1.0 mm | 0.8 to 1.5 mm |
| Fillet at the root | at least 1 mm, better 2 mm | 0.5 mm and up | at least 0.5 mm |
| Lead-in angle | - | 30 to 45 degrees | 30 to 45 degrees |

General rules:

- Arm length 5 to 10 times its thickness; hook depth 0.5 to 1.5 mm.
- Give the hook a 45-degree entry ramp. The hook shape: the arm keeps its thickness, and at the tip a wedge sticks out by the hook depth, sloping back to the arm over the same distance.
- The slot it catches in is the hook plus clearance on every side.
- The wall behind the catch must be thick enough to take the force.
- Fillet every corner (0.5 mm and up) and add a stop that prevents over-bending.
- PETG: use 100% infill in the snap area; 0.1 to 0.15 mm layers make it more flexible.
- PLA: prefer a ring-shaped (annular) snap over an arm, because it spreads the stress. Design for single use or very gentle engagement. If it must snap repeatedly, use PETG.

## Living hinges

A living hinge is a thin strip of plastic that bends.

- **PETG only.** PLA breaks within 50 to 100 bends; ABS is marginal. (The source also names TPU.)
- Cycles before failure in PETG by thickness: 0.3 mm 50,000 to 100,000; 0.4 mm 20,000 to 50,000; 0.5 mm 10,000 to 30,000; 0.6 mm 5,000 to 15,000.
- For a 0.4 mm nozzle: 0.4 to 0.5 mm thick, at least 5 mm wide, tapering from 2 to 3 mm thick down to the hinge over 2 to 3 mm.
- Print it so the hinge bends along the layer lines, with 0% infill in the hinge (a single wall is strongest).
- Work it in with 5 to 10 slow bends.
- A hinge can also be split into several short strips side by side with gaps of 0.5 mm between them; each strip at least 0.8 mm wide.

## Pin hinges

- Knuckle: a ring with outer diameter of choice and a bore of pin diameter + clearance.
- Pin: pin diameter - clearance.
- Interleave the knuckles of the two parts and push the pin through all of them.
- Clearance values are in `fits-and-fasteners.md`.

## Dovetail joints

- Flanks lean 15 degrees: the tail is narrowest at its root and wider at its far end by 2 x height x tan 15 degrees.
- The socket is the same shape with the clearance added on every face.

## Bearing seats

- Example: a 608 bearing is 8 mm bore, 22 mm outer diameter, 7 mm high.
- Press-fit seat: the source draws it 0.1 mm under the bearing's outer diameter; a loose seat gets the normal clearance.
- This does not include hole compensation. Work it out with the two-number rule in `fits-and-fasteners.md` (compensation + bearing allowance) and treat it as unproven until a test ring is printed.

## Gears

- Parameters: number of teeth, module (tooth size; larger is bigger teeth), pressure angle 20 degrees, backlash about 0.2 mm (0.3 to 0.4 mm total for gears printed in place).
- Pitch radius = teeth x module / 2. Tooth height above the pitch circle = module; below it = 1.25 x module.
- Centre distance of two meshing gears = (teeth 1 + teeth 2) x module / 2. Turn the second gear half a tooth so the teeth interlock.
- Use a true involute tooth profile for any gear that carries load or runs continuously. A simple trapezoid tooth is fine only for looks or a light hand-turned drive: its contact and backlash vary as it turns.
- Fewer than about 17 teeth at a 20-degree pressure angle causes undercut, unless the profile is shifted. Keep the contact ratio above 1.2.
- Print gears flat, so the tooth loads lie in XY.

## Checks for anything that moves, flexes or latches

- Every moving part is held in all six directions; nothing can tip, lift or slide out of its guide.
- Every part has a way into place: there is an assembly order, and nothing has to pass through a solid.
- End stops exist, and the travel matches what the design says.
- Springs and flexures are free along their whole bending length (not fused to a neighbour), and their force beats friction and ramps. A ramp locks itself when it is steeper than about 90 degrees - 2 x atan(friction coefficient).
- No moving part sweeps through another part anywhere along its travel. Check for collisions at rest, at mid-travel and at the end of travel.
- Simulated in the source, not printed: dry PETG on PETG, a cam stalled at a friction coefficient of 0.45 and worked at 0.35 or less.

## Material notes for mechanical use

- **PLA creeps.** Keep sustained stress under 12 to 15 MPa. Not for springs, clamps or anything under constant tension. Never load PLA in cycles across the layers (fatigue life there is 20 to 40% of that along the layers).
- **PETG is ductile:** it bends and whitens before breaking. Leave room to deform, and add ribs every 30 to 40 mm against buckling under compression.
- **ABS** snap-fits handle repeated use.
