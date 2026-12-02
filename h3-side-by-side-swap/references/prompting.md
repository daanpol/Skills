# Prompting the two-sided frame

"The prompt becomes much more of an issue to get right, since it has to describe the whole thing: both sides and
what goes in each" [post]. The structure below is read from the author's three piece prompts [wf]; those three
rendered as intended on the test machine (character from the sheet, no second split screen, the cut at `[Shot 2]`
00:03.667 within 4 frames) [setup]. The examples in §5 are this skill's own and have not been rendered [untested].

One finding from the test [setup]: piece 2's prompt puts a camera dip in its last 0.3 s ("At 00:08.400 … the camera
dips slightly down"), and the drawn part nearly froze over those frames while the source moved. Those last 22 frames
are carried into the next piece, so keep late events plain and check the end of each piece.

## Contents
1. The structure H3 gets
2. Rules
3. Timestamps
4. A checklist per piece
5. Worked examples (original characters)
6. Method B prompts

## 1. The structure

The author writes H3's long structured format, the one H3's own prompt enhancer produces. Section labels as used [wf]:

| Section | What goes in |
|---|---|
| `subject_definitions:` | `<Subject 1> is … whose appearance comes from <Picture 1>:` then the full look, top to bottom, including what the character holds. A second line: `<Picture 2> is the reference for the setting and the … art style:` then the place |
| `summary:` | starts with a task tag: `[reference generation]` (piece 1) or `[reference generation, video editing]` (pieces 2 and 3). One sentence: the target video is a split screen, what the top strip shows, and that the bottom shows `<Subject 1>` "moving in sync with it", doing what |
| `retention_analysis:` | `<Subject 1> (the BOTTOM 65% of the frame, [Shot 1], [Shot 2]): fully_preserved - …` (face, hair, outfit, props from `<Picture 1>`) `, are retained.` and `<Picture 2>: partially_preserved - …` (setting and art style) |
| `detailed_description:` | a style line ("The target video is in a 3D CG style, as third-person open-world 3D game footage …"), the split-screen line, then `[Shot n]` blocks with timestamped action and camera |
| `overall_soundscape:` | ambience and timed sounds |
| `non_diegetic_music:` | `None.` |

The split-screen line the author repeats in every piece: "A split screen divided by a thin straight horizontal line:
the TOP 35% strip shows …; the BOTTOM 65% shows <Subject 1> performing the same movements in sync, in …" [wf].

## 2. Rules

1. **Name both parts with the canvas's real proportions.** 448 of 1280 rows = 35 % top, 65 % bottom. Change the
   numbers when the layout changes (method B: "left half" / "right half").
2. **Keep the top short and generic** ("third-person game footage on a sunny beachfront bar patio"). The original
   character is not described, so its look has no words pulling it into the bottom.
3. **Describe the bottom completely.** H3 redraws everything there: the other people, cars, props, the place. Name
   them as in the source ("a woman with blue hair in an orange jumpsuit stands by the left railing"), or they drift.
4. **Tie the bottom to the top in time**: "performing the same movements in sync", "moving in sync with it".
5. **Identity cues more than once.** The look goes in `subject_definitions`, the key cues again in
   `retention_analysis` and inside each shot ("her profile showing her face from <Picture 1>, the round red clown
   nose …") [wf].
6. **Camera moves get timestamps like actions**: "At 00:01.800 the camera starts to orbit right and tilt down as she
   turns to her right" [wf]. The model copies the camera from the strip, but the words keep both in step.
7. **Cuts inside a piece** become a new `[Shot n]`: "At 00:03.667, the shot cuts to a closer over-the-shoulder view …".
8. **Say what is there.** CFG is 1 (BasicGuider), so negations do nothing; describe the wanted state instead (the same
   rule as in the comfyui-design-renders skill's H3 and Krea image work).
9. **Match the art style to the source** in the style line ("3D CG style, open-world video game footage under bright
   midday sun"), or the bottom and the strip disagree.
10. **End at the piece's end**: the author's last sentence reaches the last timestamp ("still sipping as the video
    reaches 00:08.000") [wf].

## 3. Timestamps

- Time is **piece-local** from 00:00.000, format `mm:ss.mmm` [wf]. Frame f of the piece is at f / 24 s.
- Pieces 2 and later: frames 0–21 (00:00.000–00:00.875) are the held end of the piece before. Describe them too,
  consistently with how that piece ended.
- Source time of piece-local t = (start frame / 24) + t. With ENDLESS at 192 frames: piece k starts at
  (k − 1) × 170 / 24 = (k − 1) × 7.083 s.
- Get the times by looking: extract frames every 0.25 s over the piece's span of the source (`-vf fps=4`, see
  SKILL.md step 1), then subtract the start.

## 4. Checklist per piece

- [ ] The split-screen line with the right percentages
- [ ] `<Subject 1>` defined from `<Picture 1>`, `<Picture 2>` named (or its line removed when there is no Picture 2)
- [ ] Every shot change in this piece as `[Shot n]` with its time
- [ ] Every visible person, vehicle and big prop in the bottom named
- [ ] Each action and camera move with a time; the last line at the piece's end
- [ ] Identity cues repeated where the face or outfit shows
- [ ] Same character text in every piece of the chain (copy `subject_definitions` unchanged)

## 5. Worked examples (original characters) [untested]

Source for both: third-person game footage of a player character walking through a rainy night market, camera behind.
Picture 1: a sheet of "Brass Warden", an original character. Picture 2: three stills of the market from this piece.

**Piece 1 (192 frames, source 0.0–8.0 s):**

```
subject_definitions:
<Subject 1> is a stocky 3D game knight whose appearance comes from <Picture 1>: dented brass plate armour with
green-blue patina in the seams, a round helmet with a single glowing amber porthole visor, a short tattered red cape
fastened by two rivets at the shoulders, thick leather gloves, heavy brass boots, and an oil lantern hanging from a
chain on his left hip.
<Picture 2> is the reference for the setting and the 3D game art style: a narrow night market in the rain, paper
lanterns strung overhead, wet cobblestones reflecting pink and teal neon signs, wooden stalls with tarpaulin roofs.

summary:
[reference generation] The target video is a split screen: the TOP 35% strip shows third-person game footage of a
night market in the rain, and the BOTTOM 65% shows <Subject 1>, with the brass armour, amber visor and red cape from
<Picture 1>, moving in sync with it, walking through the same night market from <Picture 2> and stopping at a stall.

retention_analysis:
<Subject 1> (the BOTTOM 65% of the frame, [Shot 1]): fully_preserved - the dented brass armour with patina, the round
helmet with the amber porthole visor, the tattered red cape, the leather gloves, brass boots and the hip lantern from
<Picture 1>, are retained.
<Picture 2>: partially_preserved - the rainy night market, the paper lanterns, the neon reflections and the 3D game
art style are kept as the setting.

detailed_description:
The target video is in a 3D CG style, as third-person open-world 3D game footage at night in steady rain, neon light
glinting on wet surfaces. A split screen divided by a thin straight horizontal line: the TOP 35% strip shows
third-person game footage of a night market in the rain; the BOTTOM 65% shows <Subject 1> performing the same
movements in sync, in the night market from <Picture 2>, wooden stalls on both sides and paper lanterns overhead.
[Shot 1] A third-person camera at shoulder height follows <Subject 1> from behind, his red cape swinging over the
brass back plate, the lantern on his left hip bouncing with each heavy step; two shoppers under umbrellas walk toward
the camera on the right. At 00:02.250 he slows and turns his head left toward a noodle stall, the amber visor
catching the neon, and the camera drifts left to keep him at the left third. At 00:04.500 he steps under the stall's
tarpaulin, rain dripping from its edge onto his helmet. At 00:06.000 he raises his right gloved hand toward the
cook behind the counter, and at 00:07.250 the camera settles, holding on his patinated shoulder plates and the glow
of the visor as the video reaches 00:08.000.

overall_soundscape:
Steady rain on tarpaulins, the hiss of a wok, distant market chatter, heavy metal footsteps on wet stone until
00:04.500, a short clank as he raises his arm at 00:06.000.

non_diegetic_music:
None.
```

**Piece 2 (continues; source 7.08–15.08 s):** copy `subject_definitions` unchanged, swap the Picture 2 line if the
stills change, use `[reference generation, video editing]` as the author did, and start the description where piece 1
ended: "[Shot 1] The camera holds behind <Subject 1> at the noodle stall, his right gloved hand still raised toward
the cook …". From 00:00.917 on, describe what is new in the source.

**A cut inside a piece:** "… At 00:03.667, the shot cuts to a low front view of <Subject 1> walking toward the
camera, the amber porthole visor centred, the red cape behind him …" with the shot list in `retention_analysis`
updated to `[Shot 1], [Shot 2]`.

## 6. Method B prompts

The pastebin's tile prompt is short [wf]: it names the reference ("Use <Picture 1> as reference frames."), the
character and place, and ties the pose to the other half ("The girl's pose, action and movements are the same as the
man at left side."). It applies to the whole 1024-wide tile, which includes the frozen source half.

The prompt used in the method B test follows the same pattern, with both halves described. It worked: the sheet's
character on the right, the left half's action, timing and camera pan followed [setup]. But the facing direction was
not copied: the source woman has her back to the camera, and the drawn character faced the camera (side-on with the
turbo recipe), despite "from the same camera angle" [setup, by eye]. With a back or side view in the source, say the
facing direction outright (e.g. "seen from behind, her back to the camera") [untested].

```
Use <Picture 1> as reference frames.
The frame is split in two by a thin white vertical line. The left half shows third-person game footage of a woman in
a red swimsuit and a blue visor standing at a white metal railing on a sunny beachfront patio, sipping a drink, with
a woman in orange beside her. The right half shows the 3D game woman from <Picture 1>: <hair, face, outfit, props>,
standing at a white metal railing on a sunny beachfront patio with palm trees, a beach street and the sea behind her.
Her pose, action and movements are the same as the woman at left side, in sync, from the same camera angle.
```

A fuller version in the same spirit, for an original character [untested]:

```
Use <Picture 1> as reference frames. A split screen divided by a thin vertical white line. The left half shows a
3D game character dancing on a plain grey stage. The right half shows the small forest spirit from <Picture 1>:
moss-green skin, a cape of overlapping oak leaves, round black eyes and a crown of tiny white mushrooms, dancing on a
sunny beach at the water's edge. The spirit's pose, action and movements are the same as the dancer on the left
side, in sync, beat for beat; the camera stays still and frames the spirit full body.
```

Method B tiles also take a negative prompt and a shared base prompt (`base_prompt`, `base_negative` on the Tile
Editor) [code]; at CFG 1 the negative is not used.
