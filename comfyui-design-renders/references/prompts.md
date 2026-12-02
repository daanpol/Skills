# Prompt patterns that worked

Each pattern was used for real in the original work; the small builder scripts that filled them in per project are
not shipped, so fill the fields in your own builder or by hand.
H3 prompts use `<Picture n>`; Krea prompts are plain text (the refine is text-only). End H3 prompts with a lens line
and the aspect ratio ("Shot on a 35mm lens, crisp automotive photography. 16:9."), which matches the graph's 16:9 at
4 MP.

## Contents
1. Redesign of a real car (evolution, radical)
2. Fusion of two cars
3. Vintage reinterpretation of a modern car
4. Conversion (single-seater)
5. Original concepts without references (autonomy, style, badges)
6. Smaller variations of a real family (drones)
7. Views
8. Scenes
9. Krea refine prompts
10. Wording that backfired

## 1. Redesign of a real car

Fields per car and where they go:

| Field | Used in | Example (McLaren F1) |
|---|---|---|
| `name` / `short` / `kind` | both | "McLaren F1 road car from the 1990s" / "McLaren F1" / "hypercar" |
| `proportions` | both | "a short nose, a compact cabin set forward and a long, low tail" |
| `keeps` (three cues seen from the front) | evolution | "the compact teardrop cabin with its central driving seat, the small air-intake snorkel on the roof and the closed butterfly doors with their curved cut lines running up into the roof" |
| `lights` (what replaces the lamps) | evolution | "a thin full-width white LED light line with two narrow LED slits at the corners of the nose where the old round lamps were" |
| `layout` → `{glass}` / `{roof}` | both | mid → "a dark tinted glass canopy wraps from the windscreen into the side windows" / "a dark glass bubble canopy that flows into the roof"; front → "a flush, dark-tinted glasshouse with slim pillars sits on the body" / "a low, dark glass roof set back on the body" |
| `spirit` | radical | "a central single-seat cockpit under a teardrop glass bubble, a roof snorkel that grows into a dorsal fin and a long, low tail" |
| `nose` | radical | "an ultra-low rounded nose with a thin glowing white light line" |
| `paint` | both | "Glossy papaya-orange paint" (heritage colours per car worked well: Bayside blue R34, midnight-purple R33) |
| `{scene}` | both | the shared scene below, which carries the camera and the lens |

The shared scene of the classics series (camera + place + light + lens in one block):
> The car is seen in a front three-quarter view from a low angle, parked on wet dark asphalt in front of a minimalist
> raw-concrete building at blue hour just after sunset, with slim warm light strips glowing in the building, a cool
> blue sky, a warm rim light tracing the body lines and long reflections on the wet ground. Shot on a 35mm lens, crisp
> automotive photography with natural reflections on the paint.

Other scenes that worked for designs: a dark photo studio with large soft light panels reflected as long highlights
and a glossy dark floor; an empty historic pit lane at golden hour with low sun raking across the body.

Evolution:
> A realistic photograph of a futuristic concept car that reinterprets the {name} from <Picture 1> and <Picture 2>
> as a 2040s electric {kind}. It keeps the {short}'s proportions, {proportions}, and three {short} cues: {keeps}.
> Everything else is new: {lights}; the bodywork is seamless and smooth with sharp creased edges; {glass}; small
> camera stalks take the place of mirrors; the doors have flush hidden handles; carbon-fibre aero blades run along
> the front splitter and the sills; the wheels are large enclosed aero-disc wheels in dark satin graphite with
> smooth plain black tyre sidewalls. {paint}, clean and unmarked. {scene} 16:9.

Radical:
> A realistic photograph of a radical 2050s {kind} inspired by the {name} from <Picture 1> and <Picture 2>. Only the
> {short}'s spirit remains: {spirit}, on its proportions of {proportions}. The body is a single sculpted aerodynamic
> shell with deep air channels cut through the flanks, {nose}, {roof}, exposed carbon-fibre aero blades along the
> lower body, and enclosed aero-disc wheels with smooth plain black tyre sidewalls. {paint} above a satin carbon lower
> body, clean and unmarked. {scene} 16:9.

- "Smooth plain black tyre sidewalls" keeps garbled tyre lettering away (H3 kept plain sidewalls; Krea re-adds them).
- Front-engine coupés kept their proportions when the template stated them (pilot R34 + NSX).
- A car that is already modern (R35) stays close to stock in both rounds; a stronger rewrite or an older
  reference is the open idea.
- An extra push line for a too-tame result: "The body is dramatically wider and lower than the original, with sharp
  faceted surfaces, deep scoops cut into the doors and a floating roof." (R32 radical).
- Hybrid of two cars (P4 × GT40) used Picture 1 = P4 front, Picture 2 = GT40 front, and named which features come
  from which: one car on 6 of 6 seeds with the P4's high wings and the GT40's low roof and doors.

## 2. Fusion of two cars

> A realistic photograph of a one-off sports-racing car that fuses the 1966 Jaguar XJ13 in <Picture 1> and the 1966
> Ferrari 330 P3 in <Picture 2> into one design, a modern-day coachbuilt car. From the XJ13 it takes the long, low,
> smooth body, the small oval air mouth low in the nose, the flowing lines along the flanks and the rounded tail; from
> the P3 it takes the front wings that rise high and voluptuous over the front wheels, the headlamps under clear
> teardrop-shaped covers set into the tops of those wings, and the low wrap-around windscreen. The whole body is made
> of bare, unpainted, hand-formed aluminium panels with a satin brushed and polished finish, visible panel seams and
> fine rows of rivets. The detailing is modern: slim LED light units under the clear headlamp covers, a thin
> carbon-fibre front splitter, flush door handles, modern centre-lock wheels with slim spokes and carbon-ceramic brakes
> behind them, and a minimalist cockpit with a carbon dashboard and tan leather seats. The bodywork is clean and
> unmarked. The car is {setting}. Shot on a 35mm lens, crisp automotive photography. 16:9.

"From A it takes…; from B it takes…" with concrete parts gave 8 of 8 good renders (clean up close). One of them
(studio, seed 551906) has a Ferrari shield on the nose despite "clean and unmarked".

## 3. Vintage reinterpretation

Same structure as the redesign, run backwards in time: name the year and body type ("as if Ferrari had built it as a
1964 berlinetta"), keep the modern car's proportions and three cues (the 296's flying buttresses…), then name the
period parts that replace the modern ones (egg-crate grille with a chrome horse, covered round headlamps, wire
wheels). Two levels worked: a 1964 berlinetta and a 1955 coachbuilt sports racer with a cream nose band.

## 4. Conversion (single-seater)

Front (Picture 1 = the look's own front, Picture 2 = the other look, Picture 3 = a D-type cut-out):
> A realistic photograph of a single-seat version of the car in <Picture 1> and <Picture 2>: the same nose, small
> oval mouth, high front wings with headlamps under clear covers, bare riveted aluminium panels, wheels and modern
> details, unchanged, and clean unmarked bodywork. It is a single-seater like the Jaguar D-type Le Mans car in
> <Picture 3>: an open cockpit for one driver with a small wrap-around aero screen, the passenger side closed by a
> flush riveted aluminium cover, and a streamlined headrest fairing behind the driver's seat. Its back: {tail}. …

Rear views must start from the converted front (`rear_from_front`): "exactly the same single-seat car as in
<Picture 1> … open to the sky like the Jaguar D-type in <Picture 2>. Its back is redesigned: {tail}." The Krea text
adds "open cockpit with no roof". The D-type picture also brought its white roundel and wire wheels into one look.

Six tails that all rendered (A–F): a tall D-type dorsal fin on a rounded tail; a Le Mans long tail with two small
fins and a full-width LED bar; a cut-off Kamm tail with four round LEDs; a long louvred deck with a ducktail; a split
tail of two pods with LED rings and the exhausts visible between; a clear glass engine cover over V12 trumpets.

## 5. Original concepts without references

One concept = (body and where the engines sit, finish, scene with camera, Krea short text).

> A realistic photograph of a super cool jet-powered autonomous aircraft concept: {body}, exactly two jet engines.
> It flies itself, so it has no cockpit: the whole nose is solid and opaque, the same painted skin as the fuselage,
> with one slim glowing sensor band and a small sensor dome where a canopy would be. Its finish: {colour}, a plain,
> unmarked livery. The scene: {scene}. Shot like professional air-to-air aviation photography, crisp detail and
> natural light. 16:9.

- Autonomous car version: "It is fully autonomous, so it has no cabin: the whole upper body is solid and opaque, made
  of the same painted panels as the rest of the body, with one slim glowing sensor band and two small lidar domes
  where a windscreen would be." (fixed 3 of the 4 cars that got glass from the "no windows" version).
- "Exactly two jet engines": the first 20 aircraft all passed on the first seed (doubtful ones checked); the 20
  Colani ones passed too.
- A style named and described: "in the biodynamic style of the designer Luigi Colani: every surface is fluid and
  organic, swelling and tapering like a living creature, made only of soft continuous curves that flow into each
  other", plus "smooth droplet-shaped nacelles" and one creature or natural form per concept (whale, dolphin, seed
  pod, gull, nautilus…). 20 of 20 passed on the first seed.
- A truck front: "a smooth, plain, badge-free front panel crossed by one light bar" (removed a real brand's star).

## 6. Smaller variations of a real family (drones)

> A realistic photograph of a new, much smaller variation of {the Anduril Fury drone}: {what changes}. It is unarmed,
> with clean, smooth wings and belly, in a plain, unmarked {colour} livery. The size: {scale cue}. The scene: {scene}.

Scale cues that read well: "only about 3.5 metres long, sitting on a pneumatic launch rail on the back of a pickup
truck, with two technicians beside it"; "two technicians carry it by hand"; "a small fishing boat below for scale".
If a variation loses the family look, name the family features as kept "exactly". Text-only families need the shape
spelled out ("a tailless drone with a lambda-shaped wing planform, a flush air intake on top of the fuselage behind
the nose, a sharp chine line around a flat shovel-shaped nose").

## 7. Views (`scripts/view_jobs.py`)

The texts live in `VIEWS` in the script; the frame around them:
> A realistic photograph of exactly the same car as in <Picture 1> and <Picture 2>: the same body shape, proportions,
> {finish}, lights, wheels and every detail, unchanged. Its tail is {tail}. It stands in the same place, {place}, and
> is now photographed from a different angle. {camera text} {lens}

- Give the top view its own place line (the ground only, no building or sky); with it, the F40 and XJ13 × P3 top
  views came out as true plan views.
- For an open car, adapt the side text's "roofline" and "side windows" to what it has.
- For aircraft, write view texts in the same visible-result style; none were needed so far.

## 8. Scenes

Each scene = (pose: what the camera sees of the car, the scene, Krea's car text for that angle). H3:
> A realistic photograph of exactly the same car as in <Picture 1>, <Picture 2> and <Picture 3>, which show one car
> from different sides: the same body shape, paint, lights, wheels and every detail, unchanged, and only this one
> car. The car is {pose}. The scene: {scene}. Shot on a 35mm lens, crisp cinematic automotive photography. 16:9.

- Poses that worked: a low front three-quarter tracking shot in a hairpin with speed blur; parked on a quay from the
  left-rear corner; a side-profile panning shot on a track; a drone shot from high behind (use the top view as a
  picture); almost head-on in a tunnel.
- Indoors, say "its paint dry and freshly polished" (the source car was wet).
- Spy-film scene: "a tall man in a black tuxedo with a bow tie, a suave secret agent in the style of a 1960s spy film".
- Background text (timing boards, shop signs) comes out garbled; keep signs out of the brief or accept it.

## 9. Krea refine prompts

Start with the subject in Krea's own words, then the angle-specific details, then the place:
> A realistic automotive photograph of {design in plain words}, {what this angle shows}. The car is {place}.

Krea follows the text, so name the key details of this angle (tail lamps for a rear shot, intakes for a side shot).
Say "plain unmarked livery" and "unarmed" again for aircraft, and "smooth plain black tyre sidewalls" for cars
(untested in Krea; it re-adds tyre lettering).

For a redesign the F40 Krea text named the original as a concept: "a futuristic red Ferrari F40 concept car,
glossy Rosso Corsa red paint with a black roof, {front details}, {wheels}". Text-only, this stayed close to the H3
image; it was the stock *photo* as Krea's reference that pulled the design back to stock. The classics series had no
Krea pass, so this is one car's evidence.

## 10. Wording that backfired

| Wording | What happened | Instead |
|---|---|---|
| "keeps the F40's identity" + additions | stock car with accessories (4/4) | name the replacement for each stock part |
| "no cockpit and no side windows" | glass cabin on 4/20 | say what the upper body is |
| "outlined by a thin white light line" | big glowing frame (R33 and 4+ others) | describe the real shape (slim grille slot above a wide intake) |
| "exactly beside its left side" | rear three-quarter on most | the side-elevation text in `view_jobs.py` |
| rear lights described in a front view | lamps drawn on the nose | describe only what this camera sees |
| "middle ages" for a 17th-century ship | generic medieval boats | name the era and the exact type |
| "cog" | meant nothing to the model | describe the shape (round-bellied clinker hull, one mast, stern castle) |
