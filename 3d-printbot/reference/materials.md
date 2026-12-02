# Materials

Which material to choose for which problem, and how to handle the difficult materials.

**Status:** started. PET-CF only so far; the rest is to be filled from interview sessions with the owner. This file is the owner's practice, with a comparison against the Bambu Lab wiki where the two meet.

## Material choice per problem

| Problem | Material | Why |
| --- | --- | --- |
| Part used in a humid or hot environment that needs maximum strength (example: a water hose coupling) | PET-CF | The owner calls this a perfect use case for it |

## Difficult materials

### PET-CF (Siraya Tech)

Setup the owner uses on the H2D:

- **Profile:** the roll is not recognised by the printer. Start from the Bambu Lab PET-CF profile.
- **Temperature:** set the minimum and maximum nozzle temperature both to 300 degrees. Siraya Tech recommends a higher temperature than the Bambu Lab profile uses. The reason is layer adhesion: at 300 degrees the print does not easily snap in half from its own stiffness.
- **Trade-off of 300 degrees:** overhangs steeper than 45 degrees give trouble, because the filament does not have enough time to solidify after it is laid down. Design and orient PET-CF parts so no overhang exceeds 45 degrees. Overhangs of exactly 45 degrees are fine: the hose reducer printed with no overhang artefacts.
- **Plate:** engineering plate.
- **Feeding:** from the AMS 2 Pro on the right printhead. Do not feed PET-CF from the AMS HT: in the owner's experience it throws motor errors and fails regularly.
- **Printhead compatibility:** change the filament's "filament printable" compatibility value from 1 to 3. At 1 the slicer treats the filament as not printable from a head fed by an AMS 2 Pro; the owner found that 3 overrides this limit. The wiki does not document the values. Likely explanation (Claude's inference from the wiki; open: not confirmed by the owner): the value says which nozzles may print the filament, 1 = left only, 2 = right only, 3 = both. The wiki recommends the left hot end for PET-CF because the tube to the right one bends more sharply, and the slicer's filament grouping checks "whether the material is a non-printable filament for the nozzle". If so, 1 blocks the right nozzle, not the AMS 2 Pro as such, and 3 lifts that block. To check: look at the value in the Bambu PPA-CF or PPS-CF profile (left only according to the wiki) and in an ordinary PLA profile.
- **Watertightness:** the owner has never had a leak with this filament at these settings.
- **One roll per plate:** see the 950 g rule in `slicer-settings.md`. PET-CF rolls have to be changed by hand.
- **Infill:** never grid; see `slicer-settings.md`.

#### What the Bambu Lab wiki says about PET-CF

From the wiki's carbon-fibre filament guide (https://wiki.bambulab.com/en/filament/petcf_ppacf, read 2026-11-18). It describes Bambu Lab's own PET-CF, not Siraya Tech's. The owner's experience above wins wherever the two differ.

Where the wiki and the owner differ:

| Topic | Wiki | The owner |
| --- | --- | --- |
| AMS | "AMS series not compatible". The AMS HT is to be used only to dry and seal the roll, with the filament led out through a short PTFE tube to the TPU port on the back of the printer, bypassing the feeder. | Prints perfectly from the AMS 2 Pro. The AMS HT gives motor errors when it feeds. |
| Printhead on the H2D | Left hot end recommended. PET-CF is brittle, and the tube to the right hot end bends sharply when the toolhead is at the back, which can snap the filament in the tube. | Right printhead, fed from the AMS 2 Pro. |
| Walls and infill | At most 6 walls and at most 50% infill, to limit shrinkage and warping. | Around 16 walls for strength on small parts. |

### PET-GF

The owner's practice, from a case job (olive green PET-GF):

- **Print PET-GF in sport mode.** At 80 mm/s it gave extrusion problems. With the printer switched to sport mode (124 %) it printed faster, without problems, and at very high quality.
- Why the faster mode cures the extrusion problems is not known; the owner did not say.
- Overhangs of 45 degrees, openings with a 45-degree roof and screw mounts that grow out of the wall all printed without supports.
- This differs from the Bambu Lab wiki's advice for PET-CF, which is to stay below 100 mm/s. The owner's experience wins.

(owner's practice: PET-GF printed at 80 mm/s caused extrusion problems; once the printer was changed to sport mode (124% faster) it printed faster without problems, at very high quality.) (The owner gave the speed loosely; it is read as 80 mm/s.)

### Hairs on a print can come from dust, not from the filament

- Fine hairs and stringing on a print are not always a fault of the filament or the settings.
- Dust near the printer is pushed through the filament tube and creates stringing. On a case job it was polyester dust from sanding nearby.
- On the hose reducer (17 November) the small hairs were also outside dust.
- So before changing settings for stringing, look at what is in the air around the printer.

### Fibre-filled filaments in general (carbon or glass fibre)

- Layer adhesion tends to be worse than in unfilled filament, because the small fibres get in the way between layers. Compensate with temperature (see PET-CF above).
- Fibre-core filament counteracts this, but it is very expensive per kg and is not available as PET-CF.
- TPU does not have this layer-adhesion problem, except TPU-GF and the much harder TPU 64D.
