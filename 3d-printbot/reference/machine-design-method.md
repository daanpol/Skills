# Designing complicated objects and mechanisms

How to get from an idea or a picture to a model with many parts and working joints, without guessing: references first, a parts breakdown before any geometry, every joint as a real mechanism, and checks that are measured.

**Status:** general method, taken from https://github.com/apekshik/anymachine (MIT licence, see `NOTICE.md`), which the owner handed over on 19 November 2026. That repository builds game and film models in Blender by script: a 30 m walking machine, a laptop with a working hinge, a helicopter, oil-rig equipment. **None of it was 3D-printed, and it says nothing about printing.** What is kept here is the order of work and the checks, written so they apply in any CAD program. What does not carry over to printing is listed at the end. Printing rules themselves are in `fdm-design-principles.md` and `printability-checklist.md`; the owner's practice wins over all of it.

## The idea

A whole-object picture is not enough to model from. A modeller can build a working joint, but only if they know what it looks like up close and how it carries its load. So the effort goes into **references and a written parts breakdown first**, and geometry comes after.

The repository's rule: anything with more than a few parts gets reference sheets first and is then modelled to them. If a part cannot be modelled from what the references show, that is a missing reference, not a licence to guess.

## Order of work

This table merges the repository's two step lists (machines that move, and complicated objects that do not) into one.

| # | Step | What is made |
| --- | --- | --- |
| 1 | Overall views | The object from six directions at one scale (front, left, back, right, top, three-quarter), with its real size stated |
| 2 | Close-ups | One per mechanism, not one per area: each hinge, joint, foot, working detail. Then the same mechanism from a second and third side, because a joint cannot be modelled from one side |
| 3 | Parts breakdown | Written before modelling: scale, axes, sizes, load path, every part, every joint and its axis |
| 4 | Model, part by part | The part list is built in order |
| 5 | Compare | The model shown from the same directions as the references, side by side, and the differences written down |
| 6 | Second pass | What the comparison showed missing is added |
| 7 | Motion check | Every joint moved through its whole range, checked for collisions |
| 8 | Export and verify | The exported file is opened again in an empty scene and checked |

For a real part that the owner will print, the references are usually photos, a drawing, measurements of the thing it must fit, or a sketch. The steps stay the same; steps 1 and 2 become "collect the views and the close measurements".

### References (steps 1 and 2)

- A person approves each set before the next step. A wrong overall view makes everything after it wrong.
- State the real size. In the repository, close-ups asked for without a size came back with details sized for a toy.
- The repository's references are generated pictures. They fix the look, not the dimensions: views of the same object disagree with each other. Sizes come from where the object has to fit.
- Look at each reference before using it. One sheet in the repository showed a lifting sling floating in the air above the object and had to be redone.
- How many sheets of views: two for a simple fixture, three for a piece of equipment with a mechanism, six for a lifeboat on its davit, ten for a helicopter.

### Parts breakdown (step 3)

Written before any geometry, from measurements taken off the views. It fixes:

- the axes and the origin;
- the scale, with how it was measured. Example from the walker: on the front view, ground to top is 1010 pixels for 30.0 m, so 29.7 mm per pixel;
- overall dimensions and the size of every joint housing;
- **how the object carries its load.** For the walker this was the decision to build each thin leg like a crane boom: a beam in compression, cables in tension held off the beam on spreaders, and an actuator across each joint. This came from asking the question, not from the pictures;
- the part list, and for a mechanism which moving member each part rides on;
- each joint: what kind (pin hinge, ball, bearing ring), where its pivot is, which axis it turns about, and its limits;
- where the views disagree, and which view wins for what. The walker's rule: the front view wins for heights and widths, the side view for the profile;
- deliberate deviations from the references, each with its reason.

Do not start modelling until the load path and the joint types are decided.

### Modelling, part by part (step 4)

- **Write the part list first**, then build it in order.
- **A part is something that would be a separate piece of material in the real thing.** Build it as its own body and let it touch its neighbours where the real one would be bolted or welded.
- **Every joint is a real mechanism**, not two shapes that happen to overlap: a fork and tongue on a pin, a drum with a bolted flange, a two-part cylinder and rod.
- **State the limits and check them.** Size and budget are checked by the build, not by eye: the repository's builds print the error of the bounding box against the intended size in millimetres.
- **Say where you left the reference.** When the object has to be taller, shorter or closed where the reference is open, write down what was changed and why.
- **Write the numbers out.** Every part, joint axis, pivot and stroke goes into a file for whoever uses the model next.

### Compare, then a second pass (steps 5 and 6)

- A model that built without errors proves nothing about how it looks.
- Show the model from the same directions and framing as each reference, put the two side by side, and list what differs in outline, in part breakdown and in detail.
- The first pass is reliably plainer than the reference: the right parts, too few of them, too regular. The second pass is planned for from the start; it is not a repair.
- Differences that stay are written down ("what differs from the references"), not left for someone to find.

## Joints that cannot collide

### The coaxial hinge barrel

The laptop lid in the repository never touches the base at any angle, by construction:

- The lid is a flat slab whose hinge edge is a **cylinder with a radius of half the slab's thickness, on the same axis as the hinge**.
- When the lid turns, that cylinder turns in place. The slab therefore always stays on one side of the surface it closes onto, at every angle.
- The base carries a small pedestal under the barrel (1.2 mm in the laptop).
- Result measured there: 0 overlaps in a sweep from 0 to 135 degrees in steps of 1 degree; smallest clearance 0.32 mm, at 56 degrees, between the barrel and the pedestal.

Use this for lids, doors and flaps: with the round edge on the hinge axis, the lid cannot pass through the surface it closes onto. That is all it guarantees. A printed hinge still needs its own clearance between pin and barrel (`fits-and-fasteners.md`).

### Side-by-side slabs along the joint axis

The walking legs in the repository use the same idea for a chain of joints:

- Each link gets its own slab of space along the joint's axis, centred on that axis. Turning the joint maps a slab onto itself, so the two links of a joint cannot collide at any angle.
- Four-legged robot: body wall measured at 105 mm, pivot 30 mm inside it, thigh slab 24 mm wide, shin slab 20 mm, running gaps of 1 to 2 mm between them.
- Eight-legged robot: each joint is two half-barrels of the same radius on one axis, the parent on one side of a 1.5 mm gap and the child on the other.

These gaps were chosen for models on screen. For a print, use the printing clearances in `fits-and-fasteners.md`; nothing here was printed.

### Limits come from the sweep

- A joint's limit is first a design value, then the sweep corrects it. The four-legged robot's hip was first allowed to -70 degrees; the sweep found the hind leg hitting the front shin past -64, so the limit became -60.
- The eight-legged robot's leg swing is limited to 22 degrees either way: first contact was at 27.5 degrees, and at 25 degrees only 0.13 mm was left.
- **Sweeping one joint at a time is not enough.** Of 300 random poses with every joint inside its limits, 17 had a front leg touching a hind leg. Check combinations of joints as well, at least for neighbours that can reach each other.
- The same holds for controls that depend on each other: a sweep of one is only exact with the others at their defaults. Every remaining failure in the backpack experiment was such a combined case.

### Derive clearances, do not pick them

- The gap of a closed lid = the tallest thing left standing on the surface under it + a margin. In the laptop: tallest key 0.96 mm + 0.5 mm = 1.46 mm.
- Limits come from what the object is (a laptop lid opens 0 to 135 degrees) and are then checked.

For printed parts the printing clearances in `fits-and-fasteners.md` come on top of this: a gap that works on screen must still be at least the printable clearance.

### Other mechanisms the repository builds

- **Fork and tongue on a pin:** one member ends in two cheeks, the other in a tongue between them, a pin through all three. Used for knees, ankles and elbows.
- **Drum with a bolted flange** at a powered joint.
- **Abduction block:** a block on a pin that lies fore-and-aft between two lugs, carrying the main joint, to give a second axis at a hip or shoulder.
- **Wrist:** a pitch hinge inside a roll ring.
- **Cable over a drum:** a cable that runs tangent to a grooved drum centred on the joint axis stays tangent when the joint turns.
- **Two-part actuator across a joint:** a cylinder on the upper member and a rod on the lower one, each on its own pivot, aimed at each other.
  - The anchor points were not chosen by hand. The build tried the whole motion and kept the anchor points where the rod stays inside the cylinder over the full stroke, with the largest lever arm.
  - The build fails if a rod could leave its cylinder.
- **A slight zigzag in a leg** (knee ahead of the line from hip to foot, ankle behind it) so the load path is visible and the joint has somewhere to fold.

## Measuring a joint from an existing shape

When the starting point is a scan or a rough mesh of something with a hinge:

- **Have the object in an opened pose.** A lid at 110 degrees gives two flat groups of surface whose intersection line is the hinge axis. A closed object leaves no seam to find.
- **Fit planes with a median, not a maximum or a mean.** Fitting the laptop's deck to its highest points doubled the slope (2.1 degrees against the true 1.05), because keys and hinge parts stick up. A median per 1 cm strip, weighted by area, gave the right plane.
- Hinge line = where the lid's plane meets the deck's plane.
- **Treat the rough mesh as a skin.** Measure the joint axes off it, then rebuild the moving parts as clean geometry on those axes. Keep the original surface only where its detail matters.
- **Mark every number as measured or designed.** A side view gives hip height, segment lengths and knee direction; it cannot give the sideways layout, which has to be designed.
- **Use left against right as the quality signal.** On the four-legged robot the two sides agreed within 1 to 7 mm on hip position and 6 mm on segment length; after that the legs were made symmetrical.
- **Never trust a count taken from a picture.** Two image generators and two 3D generators drew six legs when eight were asked for. Counts come from the brief; the picture gives proportions only.
- A view from straight above can leave front and back ambiguous. Tilt it slightly.
- A generated mesh of a door-and-cavity object (a microwave) had no real cavity: a probe into the opening hit a wall 7 cm in on a 55 cm deep body. Interiors have to be built; they cannot be cut out of such a mesh.

## Checking by measurement

"Checked by machine before anyone looks at it" means, in the repository:

- **Sweep every joint through its full range** in small steps (1 degree for the laptop hinge) and count overlaps between parts. The target is zero.
- **Go past the limits** in the sweep (6 to 20 degrees beyond, in the leg experiments), to see how much margin the limit has.
- **Report the smallest clearance** and where it occurs, separately for parts that share a joint and parts that do not. Four-legged robot: 2.0 mm between joint partners (the designed gap), 8 mm between other parts, 12.5 mm to the ground.
- **State what must not move, and check it.** When an existing model is reworked, the positions that others depend on (pivots, overall size, a sight line) are checked by the build to be unchanged.
- **Check the checker.** A contact threshold of 0.2 mm reported a foot slipping 1.7 mm; the real figure was 0.014 mm, found with a threshold of 0.05 mm. An inside-or-outside test based on surface direction was wrong by up to 25 cm on a mesh with holes, and was replaced by a vote of five rays.
- **Check the limits:** a command beyond the range must stop at the limit.
- **Check moving parts against each other through every motion**, and report any intersection that is not already there at rest.
- **Open the exported file again** in an empty scene and count what is in it, so what the receiver sees is known.
- A check that failed is reported as failed. The repository's backpack experiment is recorded as "partly": two of three bags fail where controls interact.

## What does not carry over to printing

These practices are right for a game or film model and wrong for a printed part:

| In the repository | Why it does not print |
| --- | --- |
| Faces that cannot be seen are left out | A printable part must be a closed solid |
| Separate meshes that touch or pass through each other | A printed part must be one connected, closed body, or deliberately separate parts with clearance |
| Detail under about 8 mm (bolt heads, weld beads, rivets) exists only as a baked texture | A texture does not print; detail must be real geometry, and large enough for the nozzle |
| Triangle budgets, kept low for speed | Irrelevant; a print needs a mesh fine enough for round shapes |
| Meshes from image-to-3D generators | The laptop base came back with 47,776 open edges; filling the holes automatically put giant triangles across the keyboard |
| Hard edges with a 6 to 20 mm chamfer on a 30 m machine, for the look | Print chamfers follow `fdm-design-principles.md` |
| Sizes in metres | Print work is in millimetres |

Left out entirely: generating reference sheets with a paid image service, texture baking and the render farm, wear shaders, UV layouts, rigs and bones, animation and motion reference from video models, game-engine export, soft-goods joint types, and the three rifle models (game props; nothing in them concerns printing).
