# Blender: the hybrid way, and modelling technical objects in it

When Blender is used, how a Blender shape becomes a Fusion solid, and how the anymachine repository builds technical objects in Blender.

**Status:** three sources, in order of rank.

1. **The hybrid way is the owner's own practice** (19 November 2026) and was tried the same day on a test model. It worked. It wins over everything else in this file.
2. The second part is the anymachine repository's way of working in Blender (https://github.com/apekshik/anymachine, MIT licence, see `NOTICE.md`), which makes game and film models. Nothing in it was printed.
3. The last part compares that with our printing rules; conclusions drawn here are marked.

The order of work (references, parts breakdown, compare, second pass) and the joint designs are in `machine-design-method.md`.

## The hybrid way: shape in Blender, solid and details in Fusion or SolidCraft

(owner's practice: use Blender for Fusion if you model shapes in it that are hard to do in Fusion. You can export a subd cage OBJ from Blender (preferably quad poly only), import it into Fusion and convert it to a B-rep of some kind. It then becomes smooth again, and now it is parametric and lets you easily add the technical modelling you would normally do in Fusion only. [...] This is how the owner models as well, and it is the fastest way.)

### When

- Blender: the basic shape, when it is organic or sculpted and hard to make with sketches and features.
- Fusion: everything technical. Holes, chamfers, fits, fasteners, pockets, panel lines, hardware. Never put those in the Blender mesh.
- A part that is all flat faces, holes and fits needs no Blender at all.

### The Blender half

- Model a **subdivision cage**: a coarse mesh that becomes smooth when subdivided. Export the cage itself, not the smoothed mesh.
- **Quads only**, a closed surface, every edge shared by exactly two faces, normals pointing out. Count these in the script; do not judge them by eye. A cage that is not closed comes out of Fusion as a surface, not a solid.
- **Keep it coarse.** The test body was 382 quads; Fusion turned it into 48 smooth faces in well under a second.
- **Hard edges come from holding loops**: a second row of points close to an edge keeps it crisp after smoothing. The closer the row, the sharper the edge (0.12 cm gave a clearly angular panel edge on a 36 cm model). OBJ cannot carry crease values, so creases set in Blender are lost.
- **Build separate cages for parts that stick out at odd places** (the test's tail blades), let them overlap, and join them in Fusion. Joining solids is easy in Fusion and hard in a cage.
- Leave shapes that will be cut in Fusion plain and a little oversize (the wing tips were left broad; the feather slots were cut later).
- **Units:** Fusion reads the numbers in the file as centimetres. Model with 1 Blender unit = 1 cm.
- **Axes:** export with Y up (the OBJ exporter's default). The owner's Fusion is Y-up, so the model arrives upright.
- Blender can run without its window from one command, which is how the test was done. Without a window its quick renders come out as unlit silhouettes: good for the outline, useless for the surface. Judge the surface in Fusion.

### Getting it into Fusion

By hand, as the owner does it: insert the OBJ as a mesh, convert the quad mesh to a T-spline in the Form workspace, finish the form. Fusion then makes a solid of it. (This route was not driven by Claude; the next one was.)

By script: Fusion's scripting interface has no call that reads an OBJ as a T-spline, but it reads T-spline bodies from a text format (TSM). A script converts a quad OBJ cage to that format, and refuses triangles, open edges and faces wound against each other (the private skill has a script for this; it is not published). In Fusion: add a form feature, start editing it, add each body with `addByTSMFile`, finish editing.

Check after conversion: the body is a solid, there is one body per cage, and the bounding box matches Blender's numbers. In the test: 360 mm wingspan in both.

### Getting it into SolidCraft

SolidCraft has no T-splines and cannot subdivide. A script works the smooth surface out itself and writes it as a STEP file, which SolidCraft opens as an ordinary solid (the private skill has a script for this; it is not published). It was tested on 19 November 2026 on the sculpted bird's body cage.

- The same cage as for Fusion: closed, all quads, hard edges made with holding loops, exported without the subdivision applied.
- One spline face per cage face. Where four faces meet at a point the surface is Blender's own. **Next to a point where three, five or more faces meet the solid is creased**, which Blender's surface is not: measured on the sculpted bird, about 20 degrees at the five-sided points by the wing roots and 87 degrees at the beak tip, where two six-sided points lie 2 mm apart. So build the cage with such points on nearly flat areas and away from each other. The tool refines the cage once by default, which shortens the creases.
- Check after conversion as for Fusion. In the test: closed, 1 528 faces (the cage refined once), 116 862.4 mm3 against 116 859.7 mm3 in Blender after five subdivisions, and the cage's points within 0.02 mm of Blender's.
- Do not import the subdivided mesh and convert that: it gives tens of thousands of flat facets and every later step takes minutes.

### The Fusion half: what worked and what did not

All of this was done on the converted solid, as ordinary timeline features. The design stayed parametric: 44 timeline items, all healthy.

| Detail | How | Result |
| --- | --- | --- |
| Join separate cages | Combine, join | Worked: three solids became one |
| Slots (feather tips) | Sketch of narrow triangles on the top plane, extrude cut through all | Worked |
| Panel lines | Sketch on a plane through the body; take the section of the body in that plane; offset it inward by the groove depth (0.3 mm); cut everything outside that inner loop as a thin slice (0.6 mm), out to a rectangle drawn round the section | Worked on wings, head, neck and body: a groove of even depth all round |
| Panel lines, as first made | The same, but cutting only the ring between the section and the inner loop | **Left a flaw**: the slice is straight and the body tapers, so a paper-thin flap of skin stayed along one edge of every groove. Invisible at 36 cm; found when the model was scaled up five times, and repaired in the print-prep file by adding the rectangle. The original file of the sculpted bird still has the flaps |
| Panel lines, first attempt | A pipe swept along the section and cut away | **Failed**: the pipe intersects itself where the section turns sharply, at a thin trailing edge |
| Eyes, rivets | Find the point on the skin nearest to a point outside it; the line between them is the direction out of the skin. Build the part on that point | Worked: 34 rivets, two eyes with bezel, lens and brow |
| Pocket (machinery bay) | Sketch on a plane at floor height, extrude cut upward | Worked; a ray cast down through it confirmed the floor is closed |
| Chamfer on the pocket rim | Chamfer feature on the rim edges | 0.6 mm **failed**, 0.3 mm worked. The rim runs over several smooth faces; keep chamfers on such edges small |
| Mounting hole | Sketch circle, extrude cut, chamfer on the mouth. 3.6 mm for M3 (`fits-and-fasteners.md`) | Worked |
| Hardware inside (gears, boiler, pipes, piston, propeller) | Built as separate bodies and placed in the pocket | Worked |

Before joining or placing anything, the shared volume of every pair of bodies was measured (`machine-design-method.md`, "Checking by measurement"). It found two real faults: the gear teeth ran into each other, and the propeller hub sat inside the body. Both were fixed and measured again at zero. A disc the size of the turning propeller was checked against the body as well.

Good to know about Fusion scripts: when a script fails halfway, everything it did is undone. Put steps that might fail in a script of their own.

### What the test did not prove

- **Nothing was printed.** The test model is for looking at: its wings end in edges under 1 mm thick and nothing in it follows the printing rules.
- Whether the Fusion features follow when the Blender cage is changed and read in again was not tried. In the test the form was simply replaced before the details were added.
- The by-hand route through Fusion's menus was not exercised.

## How the repository works in Blender

### One script builds the whole object

- The model is code. One Python script per object builds every part when it is run in Blender. A design change is a change to the script, and the whole object rebuilds.
- Blender is run without its window, with factory settings, from one command. The geometry of an object builds in seconds.
- The script starts with a header comment that says what the object is made of: the part list. The body builds that list in order.
- The script finds everything it needs by paths relative to itself and needs no network.
- The build fails loudly: it stops if a rule is broken (for example, a hydraulic rod that could leave its cylinder) and reports a non-zero exit if its output was not written.
- The build writes its numbers to a file: triangle count, and the error of the bounding box against the intended size.

### Conventions

- Units are metres. Z is up.
- An object's long side lies along X, its front faces -Y, and its origin is at the bottom centre.
- The bounding box must match the intended size within 5 mm (for objects of metres in size).
- Repeated members (four legs, two arms, left and right panels) are built once and copied.

### A small shared kit of part builders

Each object's script is short (80 to 250 lines for a piece of equipment, about 950 for the helicopter) because it calls a shared kit of builders. In words, the kit makes:

- a box with a chamfer that can be set per edge;
- a cylinder between two points, with any number of sides, a taper, and chamfered rims;
- a lathe-turned body: a profile of radius against height spun round an axis. A radius of 0 closes the end. A ring (torus) is made the same way;
- a plate with a hole, from a matched outer and inner outline;
- a prism: a flat outline pushed to a thickness;
- a tube along a path of straight lines, with mitred corners and ends cut flat;
- a pipe route: the corners of the path are rounded to a bend radius. The bend is drawn as a polygon around the arc, not inside it, so the tube keeps its true radius through the bend;
- a swept structural section: box, I, H, channel or angle;
- a pair of pipe flanges with a 6 mm gap between them and a circle of bolts midway between hub and rim. For pipe of 110, 220 and 400 mm: 8, 8 and 12 bolts, flanges 22, 28 and 36 mm thick;
- ready-made pieces on top of those: gate valve, clamp, pipe shoe, pressure vessel with domed ends (dome depth half the radius), nozzle, manway, saddle, lifting lug, ladder, handrail, handwheel, grating, weld bead, bolt head, rivet.

Parts are placed in nested frames that are always rotations, never mirrors.

There is no general hinge builder in the kit. Hinge knuckles on a pin are modelled by hand where an object needs them; the working hinges are in the laptop and leg experiments (`machine-design-method.md`).

### Part by part

- A part is something that would be a separate piece of metal. Each is its own mesh, and touches its neighbours where the real one is bolted or welded.
- Hard edges get a small chamfer where it matters, in one segment.
- No faces with more than four sides.
- Vertices closer than 0.2 mm are merged.
- Two things that must drop into place together (a lifeboat and its davit) are built in one shared frame, so one move places both.
- Moving parts sit with their origin on the pivot they turn about.

### Check renders

- Every object is rendered in plain grey ("clay") from the same six directions as its reference sheet, with the same framing and flat light, and the two are put side by side in one image.
- Big objects are also rendered from the camera of each close-up.
- The pairs are looked at and the differences listed. This is a gate: an object is not done until it has passed.
- A section or close orthographic view is rendered for mechanisms (the laptop hinge has its own close-up at four angles).

### What it costs

The walker is about 2,200 lines of script, 40 reference images and 40 check renders. The helicopter is ten reference sheets, about 950 lines and forty comparison stills. The repository says plainly that the results are still simpler and flatter than their references.

## Before a Blender model can be printed

Blender models surfaces, not solids. The repository's models are built to be looked at, and several of its habits produce a mesh a slicer cannot use. The table of those habits is in `machine-design-method.md` ("What does not carry over to printing"). In short, a model for printing must be the opposite on each point:

- **A closed solid.** No faces left out, no open edges. (The repository leaves out every face and end cap that cannot be seen.)
- **Nothing with zero thickness.** (Its swept strips are single surfaces, and its gratings are a see-through texture on a flat face.)
- **One connected body per printed part, truly merged.** The repository's parts are joined into one object but never merged into one solid: nozzle stubs sit 60 mm inside the shell they join, and bolts start 1 mm under the surface. For printing they must be united into one closed solid, or kept as separate printed parts with printing clearance between them.
- **All detail as real geometry**, at a size the nozzle can make. (The repository keeps bolts, rivets, weld beads and anything under about 8 mm only as a texture.)
- **Round things round enough.** (Its cylinders have 6 to 16 sides.)
- **Millimetres.** The repository works in metres; check the scale on export.
- **A check that the mesh is closed.** None of the repository's scripts has one.

The hybrid way above removes most of this list: the Blender cage only gives the shape, Fusion makes the closed solid, and all detail is real geometry added there.

Conclusions drawn here, not stated by the repository:

- The repository's size check allows 5 mm of error. That is fine for a game prop and far too loose for a part that must fit something; printed fits are decided in tenths of a millimetre (`fits-and-fasteners.md`).
- Blender has no parametric dimensions or history in the way Fusion and SolidCraft have. The repository gets the same effect by keeping every number in the script and rebuilding.

Every check in `printability-checklist.md` applies to a Blender model unchanged: closed solid, one body, nothing starting in mid-air, overhangs within 45 degrees, wall thicknesses that suit the nozzle.

## Not checked

- No model from this repository, and no model made the hybrid way, has been printed.
- Blender's own tools for checking and repairing a mesh for printing are not covered by the repository and are not described here.
