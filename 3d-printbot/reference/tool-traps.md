# Tool traps

Traps met in practice while preparing prints with Bambu Studio, SolidCraft, Blender and QuadWild, in the words of the private project's notes.

**Status:** the owner's and the agent's experience in the private project, on Windows. Traps about Windows shells, git, the mesh pipeline and ComfyUI, sub-agents and summaries are not in this public copy.

## General

- **"It reported ok" is not a check.** Three things looked right and were wrong until measured: a section taken from mesh corners near a height, a mesh section at a height where mesh corners lie exactly, and the word "smooth" for the cage solid. Measure against a number that did not come from the same code.
- **SolidCraft's kernel fails on faces that lie on each other.** A tool body must cross the faces it cuts, not touch them: the dowel's mouth tool runs on past the depth where it meets the hole for that reason.
- **Bambu Studio sets a modifier to filament 1 without a word** when the project holds fewer filaments than the modifier asks for. The export reports it as a problem.

## Bambu Studio's window

- Opening an H2D project while an H2S is connected brings up "Sync Printer Information". Answer Cancel, or the project is turned into an H2S project.
- The first slice with TPU on the H2D offers a tutorial video: answer No.
- `Ctrl+S` on a project that was not changed in the window writes nothing.
- A "Save Project as" name typed after a triple-click can be added to the old name instead of replacing it. Check the name on disk afterwards.
- Computer use sees only the granted app. When the PC is locked, every screenshot is one solid colour: wait for the owner.

## SolidCraft

- When the SolidCraft app is not running, the solidcraft MCP works headless and the owner sees nothing. Start the app with `--control 27878` before showing work. The MCP connects to the app only while its own session has no features: once a headless session has built anything, it stays headless. Start the app before the first build call.
- `solid.split_face` needs its tool to cross the face ("the tool does not cross face 1313").
- An extrude of several profiles with one `body_name` makes "X", "X (2)" and so on, and a script that looks up mirror copies by name takes "X (2)" for the mirror copy. Give each profile its own body.
- A batch of commands is all or nothing: one bad detail fails the whole stage.
- Opening or snapshotting a `.sc` replays every feature: 25 s for 3 cuts, about 1.5 minutes (82 to 91 s) per snapshot of the full model's `.sc`.
- `solidcraft-cli` has no `describe` subcommand; use the MCP's `describe_command`.
- The live MCP (the app) writes only into its temp folder (`AppData\Local\Temp\solidcraft-mcp-<pid>-<id>`); the error lists the allowed folders. `--allow-path` would widen it, but that is set when the server starts.
- `open` on the path that is already open keeps the unsaved state instead of reloading. Undo work by deleting its features (`timeline.delete`).
- The renderer in 0.45.0-rc.1 is a CPU ray tracer, driven through `execute` only, lit from above only.

## Blender (scripted and headless use)

- **Give every test Blender its own profile and its own TEMP** (and TMP). A windowed Blender writes `quit.blend` into TEMP when it quits, and File > Recover > Last Session opens that file. Point TEMP and TMP at a scratch folder for every test Blender.
- On the machine used, no Blender was on PATH, and a search for `blender.exe` under Program Files found 4.4 first. A script (in the private project; not published) gave no output under 4.4 (never diagnosed) and worked on 5.2.
- `--factory-startup` brings a default cube, camera and light. A script that joins the imported meshes joins the cube too: the first survey of a car body measured a 4572 mm cube. Remove every object before importing (the private skill has a script for this; it is not published).
- `--factory-startup` also leaves installed extensions disabled.
- A Blender script given a relative output path writes under the drive root. Use absolute paths.
- Blender's vertex collection cannot be sliced with a step (`vertices[::7]`). Read it into numpy with `foreach_get` first.
- A headless Blender never calls `invoke()`, cannot undo, and keeps no operator history. The modal path, Esc, undo, clicks and Repeat Last need the windowed test.
- The voxel Remesh modifier can fail silently, giving a blob or the input unchanged, on some holes 5 to 10 voxels wide, and below a voxel size of about 1e-5 units. Check the copy.
- Float properties are single precision: 0.02 reads back as 0.0199999995.
- Imported OBJ, STL and PLY meshes arrive with no faces selected; a new primitive has all of them selected.

## QuadWild

- Both programs exit 0 on an unreadable input and write nothing. Delete each expected output before a step and treat a missing one as a failure.
- They open files with fopen, so paths outside the Windows ANSI code page fail; spaces and Latin-1 letters work. Pass names relative to the work folder.
- quadwild sorts extra arguments by substring (`.sharp`, `.txt`, `.rosy`) and cuts the last 4 characters off the input name. Keep the input `*.obj` and keep those strings out of folder names (from the source; untested).
- An open mesh lying through the origin makes quadwild's remesher grow without end.
- The result OBJ has a broken `mtllib` line and one material per patch. Read only its `v` and `f` lines.
- Do not relink a build tree while a `quadwild.exe` from it runs (LNK1104). The second configure of a fresh clone recompiles lemon, satsuma and quadretopology once.
- `%TEMP%` is a short 8.3 path with no spaces, so work folders under it have no spaces. Test paths with spaces on purpose.
- Windows will not delete a file that a running process holds open, and `shutil.rmtree(ignore_errors=True)` hides that. Wait for QuadWild to stop before removing its work folder.
