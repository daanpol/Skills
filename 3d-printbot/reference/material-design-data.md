# Material design data: PLA, PETG, ABS

Properties, design rules, failure modes and starting print settings for the three common filaments.

**Status:** general theory from the `3d-print-designer` skill in https://github.com/wilsonwaters/3d-printing (MIT licence, see `NOTICE.md`), handed over by the owner on 18 November 2026. It has no data for PET-CF or PET-GF; for those use `materials.md` (the owner's practice). The Bambu Lab wiki's numbers for the same filaments are in `filament-guide-wiki.md` (not in this public copy). Where the two sources differ, both stand: the owner has not ranked them. The source itself says the filament maker's profile wins over its starting values. The owner's practice wins over both.

Wall thicknesses, overhang limits, bridge lengths, shrinkage and smallest features per material are in `fdm-design-principles.md`. Snap-fit and hinge numbers are in `mechanical-parts.md`.

## Which material for what

| Use | Material | Why |
| --- | --- | --- |
| Prototypes, visual models, fine detail | PLA | Best overhangs and accuracy, easy to print |
| Functional and mechanical parts, snap-fits | PETG | Ductile, impact resistant, good layer adhesion |
| Outdoor use, some heat | PETG | Softens at 75 to 85 degrees (PLA 55 to 65), moderate UV resistance |
| Living hinges, flexible features | PETG | Stretches 150 to 300% before breaking (PLA 2.5 to 6%) |
| Watertight containers, cold food contact | PETG | Low water absorption |
| Heat up to 80 degrees | ABS | Softens at 100 to 110 degrees |
| Impact | ABS | 3 to 5 times the impact strength of PLA |
| Smooth surface | ABS | Acetone vapour removes the layer lines |
| Assemblies welded with solvent | ABS | Acetone welds close to full strength |

## What the printer must be able to do

| Material | Nozzle at least | Bed at least | Enclosure | Notes |
| --- | --- | --- | --- | --- |
| PLA | 200 | 50 or none | Not needed | PLA can soften if the chamber goes above about 50 degrees |
| PETG | 230 | 70 | Not needed | |
| TPU | 220 | 50 | Not needed | Direct drive strongly preferred |
| ABS, ASA | 240 | 90 | Required | |
| Nylon (PA) | 260 | 80 | Preferred | Direct drive preferred; must be stored dry |
| Polycarbonate | 280 | 110 | Required | Hardened nozzle recommended |
| Carbon-fibre filled | 240 and up | 80 and up | Preferred | Hardened nozzle required |

What the H2D and H2S can do is in `bambu-h2d-h2s.md`.

With soluble support material (a second nozzle or an AMS), a design may use steeper overhangs and closed cavities. Parts in two materials need interlocking shapes at the boundary.

## Properties

| Property | PLA | PETG | ABS |
| --- | --- | --- | --- |
| Tensile strength | 47 to 70 MPa (25 to 50 across layers) | 50 to 60 MPa | 40 to 50 MPa (25 to 40 printed, along layers) |
| Flexural strength | 80 to 110 MPa | 70 to 80 MPa | 60 to 80 MPa |
| Stiffness (Young's modulus) | 2.7 to 4.1 GPa | 2.0 to 2.2 GPa | 1.5 to 2.5 GPa |
| Stretch before breaking | 2.5 to 6% | 150 to 300% | 10 to 50% (5 to 25% printed) |
| Notched impact | 2.0 to 4.6 kJ/m2 | 2 to 8 kJ/m2 | 10 to 20 kJ/m2 |
| Softening (glass transition) | 55 to 65 degrees | 75 to 85 | 100 to 110 |
| Heat deflection at 0.45 MPa | 50 to 55 degrees | 65 to 70 | 80 to 100 |
| Longest continuous use | 40 to 45 degrees | not given | 80 degrees |
| Shrinkage | 0.3 to 0.5% | 0.3 to 0.8% | 0.4 to 0.9% |
| Strength across layers, share of along layers | 50 to 75% | 65 to 75% | 50 to 75% |
| Layer bond, share of solid material | 75 to 85% | 90 to 95% at 240 degrees | 70 to 90% enclosed without fan, 40 to 60% in the open |
| Density | 1.24 g/cm3 | 1.27 g/cm3 | 1.04 g/cm3 |

## Design rules per material

### PLA

- Infill 20 to 40% gyroid with 3 to 4 perimeters.
- Layers 0.16 to 0.20 mm; above 0.28 mm the strength across layers drops, so not for structural parts.
- Brittle: it breaks suddenly without bending first, and is very sensitive to notches. Sharp corners cut impact strength by 60 to 80%; a hole raises stress 2.5 to 3 times. Fillet every inside corner (at least 0.5 mm, better 1 to 2 mm).
- Elephant foot 0.1 to 0.3 mm according to the guide. The owner: not something to design for on the Bambu Lab printers.
- Not for outdoor use, hot places or dishwashers: UV costs 10 to 30% of its strength in 6 to 12 months, and it deforms above 55 degrees.

### PETG

- 4 walls with 20% infill is 30% stronger than 2 walls with 50% infill, for the same amount of material.
- Ductile: it bends and whitens before it breaks.
- Scale parts with precise fits by 1.003 to 1.005.
- **Watertight parts:** layer lines draw water in. Walls at least 2 mm (5 perimeters), 3 mm recommended, printed upright so the layer lines are at right angles to the water pressure. O-ring grooves 70 to 80% of the cord diameter deep. Labyrinth seals: 3 to 5 overlapping walls with 0.3 to 0.5 mm gaps. Two or three coats of epoxy seal the layer lines.
- **Outdoor:** better than PLA, worse than ASA. Under 15% strength loss in 6 to 12 months, 20 to 30% in 1 to 2 years. Make walls 50% thicker and use white or a light colour.
- **Food contact:** cold and dry only, never hot food or the dishwasher. Layer lines hold bacteria: use food-safe filament, a stainless nozzle (brass contains lead) and a food-safe epoxy coat.
- **Impact:** curved surfaces, 3 to 5 mm radius on exposed outside corners, and a thin outer shell (0.8 to 1.5 mm) over internal ribs. The source also names honeycomb here; the owner has not approved honeycomb, see `fdm-design-principles.md`.

The owner's own watertightness experience is with PET-CF, in `materials.md`: never a leak at the owner's settings.

### ABS

- Infill 25 to 40% gyroid with 4 to 6 perimeters. Higher infill raises shrinkage forces, so add perimeters, not infill.
- Round the base corners (2 mm or more) and follow the anti-warping rules in `fdm-design-principles.md`.
- **Enclosure strongly recommended** (40 to 60 degrees inside; the bed's heat usually provides it). Without one, only parts under about 60 mm print in a draught-free room.
- **Ventilation is required for safety.** ABS gives off styrene, formaldehyde and ultrafine particles. Vent outdoors or through a HEPA and activated-carbon filter.
- Holds its properties up to 80 degrees. Poor in UV (use ASA outdoors). Resists oils, alkalis and dilute acids; dissolves in acetone. Not food-safe.
- **Acetone vapour smoothing** removes 0.1 to 0.3 mm of surface: allow up to 0.5 mm on outside surfaces and expect fine detail to soften. Keep the surfaces to be smoothed reachable.
- **Acetone welding:** give mating faces flat overlaps at least 3 to 5 mm wide.

## Starting print settings

These are the source's starting points. On the owner's printers the Bambu profile for the filament is the base (see `materials.md` for how the owner sets up PET-CF).

### Temperature

| | PLA | PETG | ABS |
| --- | --- | --- | --- |
| Nozzle | 200 to 210 general; 215 to 225 for the strongest layer bond (more stringing); 190 to 200 for the best overhangs | 240 to 245 structural; 230 to 235 for detail, overhangs and bridges | 235 to 245; 245 to 250 for the strongest layer bond |
| First layer | +5 | +5 | +5 |
| Bed | 50 to 60 | 70 to 85 | 100 to 110 |

Layer bond against nozzle temperature: PETG 80 to 85% at 230, 90 to 95% at 240, 95 to 98% at 250 (with extreme stringing). ABS 40 to 60% at 230 in the open, 70 to 80% at 235 enclosed, 80 to 90% at 240 to 250 enclosed without fan. This is the same effect the owner uses when printing PET-CF at 300 degrees.

### Cooling fan

| | PLA | PETG | ABS |
| --- | --- | --- | --- |
| First layers | 0% | 0%, then 0 to 20% for layers 2 to 4 | 0% for the first 3 to 4 layers |
| Normal layers | 100% (50 to 70% to favour layer bond over surface) | 30 to 40%; more cooling weakens the layer bond | 0%; any fan causes warping and delamination |
| Overhangs past 45 degrees | 100% | 50 to 70% | 0 to 20% |
| Bridges | 100% | 80 to 100%, 5 to 10 degrees cooler, 20 to 30 mm/s | 30 to 50% burst during the bridge only |
| Small parts | 100% | 50 to 60% under 20 mm | 10 to 20% under 15 mm |

### Speed (mm/s)

| | PLA | PETG | ABS |
| --- | --- | --- | --- |
| Walls | 40 to 70 | 30 to 50 (outer 25 to 40) | outer 30 to 40, inner 40 to 50 |
| Infill | not given | 50 to 80 | 50 to 60 |
| First layer | 15 to 20 | 15 to 20 | 15 to 25 |
| Bridges | not given | 20 to 30 | 15 to 25 |

- PLA: flow limit 10 to 12 mm3/s on a standard hot end; above 100 mm/s the strength across layers drops 10 to 20%.
- PETG: strength against speed is 100% at 30 mm/s, 95% at 50, 88% at 70, 80% at 90.
- ABS: if layers separate, slow down in steps of 5 mm/s; cracking sounds during the print mean raise the chamber and nozzle temperature at once. Retraction 1 to 2 mm at 30 to 40 mm/s on direct drive.
- First layer for adhesion: 15 to 20 mm/s, 0.24 mm high on a 0.4 mm nozzle, fan off.

### Drying

| | Temperature | Time | Notes |
| --- | --- | --- | --- |
| PLA | 45, never over 60 | 4 to 6 h | |
| PETG | 60 to 65 | 4 to 6 h | Strength loss with moisture content: up to 5% at 0.05 to 0.15%, 10 to 20% at 0.2 to 0.4% (bubbles, strings), 25 to 35% at 0.5 to 0.8%, unusable over 1% |
| ABS | 80 | 4 to 6 h | Store under 15% humidity; wet ABS bubbles and warps about 30% more |

### Bed adhesion

| Surface | PLA | PETG | ABS |
| --- | --- | --- | --- |
| PEI, smooth or textured | Excellent, nothing needed | Use glue stick as a release agent: PETG bonds too strongly | Excellent: sticks hot, releases cool |
| Glass | Glue stick or hairspray | Glue stick | ABS dissolved in acetone, glue stick or hairspray |

ABS also wants an 8 to 15 mm brim, and a draught shield if there is no full enclosure.

### Infill patterns in the source

The source lists gyroid (default for structural parts), grid (general purpose), triangular (maximum strength) and lightning (fastest, for decorative parts). The owner's rule overrules grid and triangular; see `slicer-settings.md`.

### Calibration, once per filament

- **Temperature tower:** print it, judge each section for layer bond, surface, stringing and bridging, and save the best temperature in the filament profile.
- **Flow rate:** print a single-wall cube (1 perimeter, no infill, no top), measure the wall at 6 to 10 points, and set new flow = current flow x (nozzle diameter / measured thickness).

Bambu Studio's own calibration tools are in `bambu-studio-tools.md` (not in this public copy).
