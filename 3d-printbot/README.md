# 3D-Printbot

A Claude skill that acts as a 3D-print assistant for Bambu Lab H2D and H2S printers: it asks questions, models the object, plans the cuts and plates, and hands over a Bambu Studio project, with an approval gate before every step that commits to something.

Source: the public part of a private skill built in November 2026 from the owner's own printing practice on Bambu Lab H2D and H2S printers, plus two MIT-licensed guides (see NOTICE.md).

## What is in it

| File | What it holds |
| --- | --- |
| `SKILL.md` | The role, the workflow and which reference file to load when |
| `MANUAL.md` | The steps from a request to a 3MF: concept, three approval gates, print preparation, export |
| `NOTICE.md` | The third-party sources and their MIT licence notices |
| `reference/orientation-and-splitting.md` | Orienting a part on the bed, cutting it into pieces, dowels, scaffolds (the owner's practice) |
| `reference/materials.md` | Material choice and difficult materials: PET-CF, PET-GF (the owner's practice) |
| `reference/slicer-settings.md` | The owner's slicer rules and the owner's PET-CF and PET-GF settings for the H2D |
| `reference/bambu-h2d-h2s.md` | The owner's experience with the H2D and H2S |
| `reference/preprint-checklist.md` | Checks on a Bambu Studio project before it is handed over, and while it prints |
| `reference/fdm-design-principles.md` | Designing a part in CAD so it prints well (general guide) |
| `reference/fits-and-fasteners.md` | Hole sizes, clearances, screws, inserts, threads (general guide) |
| `reference/mechanical-parts.md` | Snap-fits, hinges, dovetails, bearing seats, gears (general guide) |
| `reference/material-design-data.md` | PLA, PETG, ABS: properties, design rules, starting settings (general guide) |
| `reference/printability-checklist.md` | Checks on the model, in the slicer preview and at the printer |
| `reference/machine-design-method.md` | Many-part objects and mechanisms: references, parts breakdown, joints, checks |
| `reference/blender-for-printing.md` | The hybrid way: cage in Blender, solid and details in Fusion or SolidCraft |
| `reference/tool-traps.md` | Traps met in Bambu Studio, SolidCraft, Blender and QuadWild |
| `reference/untested-numbers.md` | Which numbers are the agent's and not tested on a printer |

## What is not in it, and why

- **The summaries of the Bambu Lab wiki** (and the wiki parts of the slicer and printer files). They are not the owner's text to publish. Where a file refers to one, it says "(not in this public copy)".
- **The tools and the examples** (the scripts for dowels, scaffolds, supports, checks, plate packing and the export to 3MF, and the worked models). They are private. The manual's tool steps therefore describe only the goal of each step and what to check, not how a script does it.
- The interview transcripts the rules were distilled from.

## What it needs

- Bambu Studio.
- SolidCraft, Fusion or Blender for modelling.

## Install

Copy the folder to `~/.claude/skills/3d-printbot/`.

## Licence

No licence chosen yet for the owner's own text; the adapted parts keep their MIT notices.
