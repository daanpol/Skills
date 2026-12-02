# Slicer settings

What each slicer setting does, plus pro tips.

**Status:** the owner's practical rules. The summary of the Bambu Studio wiki that follows them in the private skill is not in this public copy. Where the two disagree, practice wins.

## The owner's rules

### Walls: raise the count for strength

- The default is 2 walls. For a high-strength part, go much higher, for example 16.
- Keep the wall count high when the part is small enough to allow it (example: the hose coupling).

### Never more than 950 g of filament on one build plate

- Applies to filament that has to be changed by hand, such as PET-CF.
- Why 950 g: a roll is nominally 1 kg, but not every roll holds exactly 1000 g. Staying under 950 g avoids the print stalling in its last minutes and being ruined.
- Why one roll: if too much time passes during a manual filament change, the layers suffer.
- If a print goes over 950 g, lower the wall count and the infill until it fits.
- This is an economic trade-off: one big print from one roll, and the leftover is thrown away. Printing with leftovers is very time-consuming.

### Elephant foot: never design for it

- Do not take elephant foot into account in a design. No chamfer on bottom edges for it, no allowance at hole mouths on the bed face.
- The Bambu Lab printers do not have it, and the slicer has elephant foot compensation.

(owner's practice: elephant foot is nothing to worry about; the Bambu Lab printers do not have it and the slicer has elephant foot compensation, so it never has to be taken into account.)

### Infill: gyroid or rectilinear, never grid

- Never choose grid, or any other infill where the nozzle has to cross a line it has already printed.
- Reason: the nozzle can hit the print, unsettle it, and material can clump on the nozzle, which can kill the printer.
- PLA is forgiving here. PETG is horrible, and so are PET-CF and PETG-CF.
- **Bambu's stock process presets use grid** (seen in "0.20mm Standard @BBL H2D"). A project made from a stock preset breaks this rule until the sparse infill pattern is changed. On the phone case job Claude handed over such a project, and the owner caught it (owner's practice: grid infill was used instead of rectilinear; with PETG it would have caused nozzle clumping).

The design guide in `fdm-design-principles.md` disagrees on two of these points: it recommends grid and triangular infill, and calls more than 5 walls over-engineering. The owner's rules above win.

### PET-GF and PET-CF mechanical parts: the owner's settings (Bambu H2D)

(owner's practice, with the settings open in Bambu Studio: these are ideal settings for mechanical parts printed in PET-GF and PET-CF; they do not clump, they print perfect and fast.)

The owner set them on the plate of a control-module enclosure with a tilted battery holder. Read from the owner's saved project; Bambu Studio had nothing unsaved, so the file is what was on screen.

**Base presets**

- Printer: Bambu Lab H2D 0.4 nozzle, both nozzles Standard.
- Process: 0.24mm Standard @BBL H2D, with the changes below (shown as "* 0.24mm Standard").
- Filament 1, the part: Bambu PET-CF @BBL H2D, the system preset unchanged.
- Filament 2, support only: Bambu ASA @BBL H2D 0.4 nozzle, the system preset unchanged.
- Plate: Engineering Plate.
- No settings on single objects.

**What the owner changed in the process (everything else is the stock preset)**

| Setting | The owner | Stock 0.24 Standard (as in the PLA projects) |
| --- | --- | --- |
| Layer height | 0.2 mm (first layer 0.2) | 0.24 |
| Wall loops | 6 | 2 |
| Top shell layers / thickness | 8 / 2 mm | 4 / 1 mm |
| Bottom shell layers / thickness | 8 / 2 mm | 3 / 0 |
| Top area threshold | 500 % | 200 % |
| Only one wall on first layer | on | off |
| Sparse infill pattern | zig-zag (no crossing lines, in line with the rule above) | grid in the stock preset |
| Sparse infill density | 15 % (also skin and skeleton infill) | — |
| Bridge flow | 1.5 | 1 |
| Supports | on, normal (manual): only where painted | off |
| Support filament, support interface filament | 2 (ASA) for both | default |
| Support top Z distance / bottom Z distance | 0 / 0 | 0.2 / 0.2 |
| Support interface top layers | 4, concentric, spacing 0 | 2, auto, 0.5 |
| Top Z distance overrides XY distance | on | off |
| Independent support layer height | off | on |

**Speeds, set on the right nozzle (R1, Standard).** The left nozzle kept the stock speeds.

| Setting | Right nozzle | Stock (left nozzle) |
| --- | --- | --- |
| Outer wall | 150 | 200 |
| Inner wall | 175 | 300 |
| Sparse infill | 175 | 350 |
| Internal solid infill | 175 | 250 |
| Gap infill | 175 | 250 |
| Top surface | 100 | 200 |
| Bridge | 15 | 50 |
| Support | 100 | 150 |
| Initial layer infill | 50 | 105 |

Unchanged:
- **Speed:** support interface 80, initial layer 50, travel 1000.
- **Accelerations:** normal 8000, outer wall 5000, top surface 2000, initial layer 500.

**Stock values that matter, as they come with these presets**

Process:
- Line width 0.42.
- Seam aligned, Classic wall generator, walls inner/outer.
- Elephant foot compensation 0.15.
- Arc fitting off.
- Auto brim.
- Prime tower on, 60 mm.
- Support threshold 35 degrees, XY distance 0.35, 2 bottom interface layers.

Filaments:

| | PET-CF | ASA |
| --- | --- | --- |
| Nozzle | 270 | 270 |
| Engineering plate | 100 | 100 |
| Chamber | 50 | 65 |
| Part fan, min / max | 1 / 80 % | 10 / 35 % |
| Max volumetric speed on a Standard nozzle | 5 mm3/s | 20 mm3/s |
| Flow ratio | 0.9555 | 0.95 |

**How the owner used them on the control-module plate**
- The owner deleted Claude's modelled support comb from the module's channel.
- The owner painted supports instead:
  - about 50 cm2 on the module, under the channel;
  - the whole 45-degree back plate of the tilted battery holder, about 52 cm2.
- The supports print in ASA with no gap to the PET-CF.
- Bambu's slice: 19 h 42 min, 346.65 g.

**Notes**
- Bambu Studio shows "Risk of nozzle clumping detected with the current high-temperature filament (ASA, PET-CF)". The owner says they do not clump.

**Open: not confirmed by the owner**
- Bambu's filament grouping put PET-CF on the left nozzle, but the slower speeds are set on the right nozzle. With PET-CF capped at 5 mm3/s on a Standard nozzle, the cap probably sets the real speed anyway. Not asked yet: was this meant?
- Does PET-GF use exactly the same settings, with its own filament preset? Only the PET-CF preset was on screen.

**Supporting a tilted part**
- (owner's practice: make the support hug the slanted object so its overhangs print perfectly.)
- The painted ASA support lies against the whole 45-degree underside of the tilted battery holder, with no gap and 4 concentric interface layers. Its overhangs then print perfectly.
- Why the zero gap works (owner's practice: PET-CF does not bond with ASA, so it is possible). The support comes off cleanly although it touches the part.
- So with ASA in the second nozzle, a modelled support comb (as Claude made for the control-module enclosure) is not needed: paint the support and print it in ASA.

**Where the owner painted support on the control-module plate** (read from the painted triangles in the owner's project)

On the module, 7 areas:
- **Channel roof:** the whole flat roof, 4297.6 mm2, 21.3 mm up.
- **Pocket tents:** both 45-degree cones in the 15 mm pockets, 247 mm2 each, 10 to 17.5 mm up.
- **Insert tents:** all four 45-degree cones in the 8 mm holes, 70.9 mm2 each, 13 to 17 mm up.
- **Not painted:** the 5.1 and 3.5 mm flats on top of the roofed side holes (the gland holes and the switch hole).

On the battery holder, 2 areas:
- **Back plate:** the whole 45-degree back plate, 4828.8 mm2, from the bed to 68 mm up.
- **Window ledge:** the 45-degree ledge inside the window, 413.2 mm2, 20 to 58 mm up. Together with the back plate this covers both 43 mm level lines at the window that would otherwise start in mid-air.
- **Not painted:** the slide's rails and lips. At 45 degrees they need none, as the owner asked for in the tilt.

So:
- **Painted:** every surface that leans 45 degrees and the one flat roof. Open: not confirmed by the owner whether support on every 45-degree surface is a general rule or belongs to this one job.
- **Left alone:** the narrow bridges of 5 mm and less.
