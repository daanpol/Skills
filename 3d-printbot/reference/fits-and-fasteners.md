# Fits and fasteners

How much clearance to give mating parts, how much larger to draw a hole, and how to put a screw into a printed part.

**Status:** general theory and print results from the `3d-print-designer` skill in https://github.com/wilsonwaters/3d-printing (MIT licence, see `NOTICE.md`), handed over by the owner on 18 November 2026 and rewritten here without any CAD-specific code. **None of these numbers is measured on the H2D or H2S, or in PET-CF or PET-GF.** The measured ones come from one Bambu X1C with a 0.4 mm nozzle in PETG. Treat them as starting values and close the gap with the ladder coupon below. The owner's practice wins where it differs.

## Holes: two separate numbers

A hole is drawn as:

**nominal size + hole compensation + fit allowance**

- **Hole compensation** is how much smaller this printer prints a hole than drawn. It belongs to the printer, nozzle and material.
- **Fit allowance** is how tight or loose the fit should be. It belongs to the design.

Keep them apart, so a measured compensation can be reused for every fit.

| | Value | Evidence |
| --- | --- | --- |
| Hole compensation | +0.30 mm | Measured: a hole drawn 3.0 mm printed at 2.65 mm, one drawn 3.4 mm at 3.05 mm. X1C, PETG. |
| Typical compensation by nozzle, if nothing is measured | 0.2 mm nozzle +0.2, 0.4 mm +0.3, 0.6 mm +0.4 | Typical values, not measured |
| Allowance, press fit | -0.08 mm | Printed and worked. With 0.00 the part slid and a cam turned on its rod. |
| Allowance, bearing fit | +0.15 mm | Not tuned by a test |
| Allowance, free-running | +0.30 mm | Not tuned by a test |

With no compensation at all, the rod did not go in.

ABS needs more: +0.3 to 0.5 mm on functional holes.

### Measuring the compensation: the ladder coupon

1. Print a bar with one hole per candidate compensation value, from 0.18 to 0.42 mm in steps of 0.04 mm. Draw each hole as rod diameter + candidate - 0.08 mm, and label it with the candidate. Use the material and printer of the real job.
2. Push the real rod or pin into each hole.
3. The smallest hole that the rod enters with a firm push, and in which it cannot be turned, gives the compensation.
4. Write the value down with the printer, nozzle and material.

Judge by go or no-go on the real mating part. In the source's own test a value guessed from how much the rod rocked was wrong and cost two extra coupons, and measuring the swing of a rod tip gave inconsistent readings.

## Clearance between mating parts

General table from the guide. Add the clearance to the hole and take it off the peg.

| Fit | Clearance | Use |
| --- | --- | --- |
| Press or interference | 0.1 to 0.15 mm | Parts that must not move |
| Snug | 0.2 mm | Lids, caps, snap-fits |
| Clearance | 0.3 to 0.5 mm | Sliding parts, hinges |
| Loose | 0.5 to 1.0 mm | Parts that must move freely |

Sliding-fit clearance by material: PLA 0.2 mm, PETG 0.3 mm (0.3 to 0.4), ABS 0.4 mm (0.4 to 0.6 per side).

The guide gives press fits in two ways that do not agree: the table above (0.1 to 0.15 mm), and the measured rule (compensation plus an allowance of -0.08 mm; for PETG "-0.05 to -0.10 mm interference; 0.00 slides"). The measured rule has a print behind it; use that as the frame and the table as a rough guide.

Outside features print 0.05 to 0.1 mm too large.

### Parts printed in place (already assembled)

| Joint | Minimum clearance | Recommended |
| --- | --- | --- |
| Rotating (hinge) | 0.3 mm radial | 0.4 mm |
| Sliding | 0.2 mm per side | 0.3 mm per side |
| Ball joint | 0.4 mm | 0.5 mm |
| Gear mesh (backlash) | 0.3 mm total | 0.4 mm total |

The clearance must be at least twice the layer height.

## Fasteners

### Which one

| Option | When | Times it can be undone | Space needed |
| --- | --- | --- | --- |
| Heat-set insert | Load or torque matters | Many | Boss about 2 x the insert hole |
| Captive nut | High clamping force, no insert or soldering iron | Many | Nut across corners + 2 walls, and a way in for the nut |
| Self-tapping hole | No room for a nut, nothing to buy | A few | 2.75 mm wall round the pilot at M8 |
| Printed thread | Plastic to plastic only (caps, jars), M10 and larger | Many | Thread depth a quarter of the pitch |

**A metal screw never goes into a printed metric thread.** The thread does not form.

### Rules

- **Hole axis vertical** where possible, so the perimeters wrap round the hole. A boss that takes an insert or a self-tapped thread: at least 4 perimeters and 50 to 100% infill.
- **Clearance hole for a screw:** screw diameter + hole compensation + 0.30 mm. M3 gives 3.6 mm. Recess a screw head at head diameter + hole compensation. A countersink on the top face is self-supporting.
- **Self-tapping pilot hole:** screw diameter - 0.4 x pitch, as drawn. That gives about 50% thread once printed.
  - M2 1.8 mm, M3 2.8, M4 3.7, M5 4.7, M6 5.6, M8 7.5, M10 9.4. These are at the loose end of published tables.
  - Open the mouth of the hole to screw diameter + 0.6 mm for a depth of half the screw diameter, so the thread only forms deeper in.
  - Let about 1.4 x the screw diameter engage.
  - Form the thread once with a plain bolt before final assembly.
  - For a size not proven below, print a small block with three pilot holes: the rule value, 0.1 mm smaller and 0.1 mm larger. Keep the tightest one the screw still drives into.
- **Heat-set insert:** use the insert's data sheet first. Otherwise typical holes as drawn: M2 3.2 mm, M3 4.0, M4 5.6, M5 6.4, well under the diameter of the knurl. Depth = insert length + 1 mm. Boss about 2 x the hole, and never under 1.75 x. Give the boss a 45-degree flare of about 1 mm at its root. Iron temperature: PETG 200 to 220 degrees, ABS 230 to 250 (inserts hold best in ABS), PLA per the data sheet.
- **Captive nut:** a hexagon is sized across its corners, so divide the width across flats by 0.866. Pocket width across flats = nut + hole compensation + 0.1 mm. A pocket underneath a smaller hole leaves a hexagonal ceiling in mid-air: put the pocket on the top face, slide the nut in from the side, or print one sacrificial layer across the hole and drill it out.
- **Printed thread:** axis vertical, and the downward-facing flank at most 45 degrees from vertical: a trapezoidal thread, a buttress thread with its flat face up, or a shallow rounded thread (depth a quarter of the pitch, flanks about 38 degrees from vertical). Radial clearance: PLA 0.2 to 0.3 mm, PETG and ABS 0.25 to 0.35 mm. Check mating threads for collision at a whole number of pitches apart.

For wall-hung bosses, the owner's rule in `orientation-and-splitting.md` applies: the boss grows out of the wall on a 45-degree slope.

### Evidence

| Value | Printer, nozzle | Material | Result | Status |
| --- | --- | --- | --- | --- |
| Printed M8 x 1.25 thread in a cone nut | Bambu, 0.4 | PETG | Did not form; the teeth broke when it was driven | **failed** |
| M8 self-tap pilot 7.0 mm (about 90% thread) | Bambu, 0.4 | PETG | Seized | **failed** |
| M8 self-tap pilot 7.5 mm (about 50%), mouth 8.6 mm x 4 deep, 11 mm engaged, 2.75 mm wall, thread pre-formed with a bolt | X1C, 0.4 | PETG | Held a caster wheel | **proven** |
| Self-tap M6 5.0 mm and M10 9.3 mm (5.0 breaks the rule; use 5.6) | - | PETG | - | **designed, not printed** |
| Insert sizes, M2 to M5 pilots, thread clearances, pull-out force (insert 200 to 600 N, printed thread 50 to 150 N) | - | - | - | **typical**, from published tables |
| A case job: holes of 4.0 mm, 7 mm deep, for M3 heat-set inserts; 0.3 mm clearance between the printed parts | The owner's Bambu printer, not stated which | PET-GF, PET-CF | (owner's practice: fits perfectly) (lid on tub, inserts, saddle, antenna pocket) | **printed, fits** |

Add a row here whenever a fit or fastener is printed on the owner's machines, with what happened.
