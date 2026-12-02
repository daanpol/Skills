# Bambu Lab H2D and H2S

Printer-specific knowledge for the H2D and the H2S: what each machine can do, its limits and its quirks.

**Status:** the owner's experience where recorded. The private skill also holds a summary of the Bambu Lab wiki here; that summary is not in this public copy. The owner's experience always wins over the wiki.

## The machines

- Each printer has an AMS 2 Pro and an AMS HT.
- On the H2D the AMS 2 Pro feeds the right nozzle (confirmed by the owner).
- **On the H2D, keep the print out of the grey strips** (owner's practice: the H2D does not like it if the print falls into one of the grey areas, especially with multi-nozzle printing). The grey strips are the 25 mm at each side of the bed that only one nozzle reaches. So the plate to plan for is **300 x 320 mm, from x 25 to x 325**, not 325 or 350 wide. A piece longer than 300 mm goes with its long side along the 320 mm depth (owner's practice: rotated 90 degrees, the model fits).
- **On every printer, centre the pieces on the plate and use the edges as little as possible** (owner's practice: it gives better print quality). See `orientation-and-splitting.md`.
- Open, not confirmed by the owner: what the AMS HT is connected to on the H2D, and how many AMS units of each kind each printer has.

## H2D

- **PET-CF feeding:** PET-CF prints perfectly from the AMS 2 Pro and not from the AMS HT. In the owner's experience the AMS HT throws motor errors and fails regularly with it.
- **Unrecognised rolls:** third-party filament (example: Siraya Tech PET-CF) is not recognised. Pick the closest Bambu Lab profile by hand and adjust it; see `materials.md`.
- **Printhead compatibility:** the Bambu PET-CF profile blocks printing from a head fed by an AMS 2 Pro (compatibility value 1). Setting the value to 3 overrides this, so the roll in the AMS 2 Pro on the right printhead can be used. Details in `materials.md`.
