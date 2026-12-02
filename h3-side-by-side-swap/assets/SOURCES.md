# Sources of the workflows this skill reads

The three upstream workflows are **not included** in this skill: the side-by-side repository has no licence file and
the pastebin states no licence, so they are not republished here. Download them into this folder (`assets/`) before
you use the skill; `SKILL.md` and the references cite them by these file names, and every [wf] claim was read from
these exact bytes. The pinned URLs below served exactly these bytes when this skill was published.

| File | Download URL | Page | Version | Bytes | sha256 | Licence |
|---|---|---|---|---|---|---|
| `H3_side_by_side_DEMO_3pieces.json` | https://raw.githubusercontent.com/LucianoCirino/h3-side-by-side-chain/402198e8082a71a7c9a6b48f90d75365592ea775/workflows/H3_side_by_side_DEMO_3pieces.json | https://github.com/LucianoCirino/h3-side-by-side-chain | commit 402198e8082a71a7c9a6b48f90d75365592ea775 | 285,394 | 63b23380d1865470f10754ea20475b266d27ce382fd8a9721b4b2ec42666229b | none stated (no LICENSE file): personal use, don't redistribute |
| `H3_side_by_side_ENDLESS.json` | https://raw.githubusercontent.com/LucianoCirino/h3-side-by-side-chain/402198e8082a71a7c9a6b48f90d75365592ea775/workflows/H3_side_by_side_ENDLESS.json | as above | same commit | 117,922 | a1db11851403f1c276be435e373674e2eedf2edaeb4960df3a432966cb9e07ef | as above |
| `pastebin_BUBUJpwK.json` | https://pastebin.com/raw/BUBUJpwK | https://pastebin.com/BUBUJpwK (pastebin gives no file name) | frontend 1.52.7 | 40,233 | 7623534ad8657e7b9dbd4c9bfe6d22c0dc0769076b07d0b4105e89960d325e0c | none stated |

A paste cannot be pinned to a version: if its hash differs, the paste has changed and the method-B notes may not
match it.

## Download (one line, from the skill folder)

PowerShell:

```
$c="402198e8082a71a7c9a6b48f90d75365592ea775"; $u="https://raw.githubusercontent.com/LucianoCirino/h3-side-by-side-chain/$c/workflows"; curl.exe -sL -o assets\H3_side_by_side_ENDLESS.json "$u/H3_side_by_side_ENDLESS.json"; curl.exe -sL -o assets\H3_side_by_side_DEMO_3pieces.json "$u/H3_side_by_side_DEMO_3pieces.json"; curl.exe -sL -o assets\pastebin_BUBUJpwK.json https://pastebin.com/raw/BUBUJpwK; Get-FileHash -Algorithm SHA256 assets\*.json | Format-Table Hash, Path
```

sh:

```
c=402198e8082a71a7c9a6b48f90d75365592ea775; u=https://raw.githubusercontent.com/LucianoCirino/h3-side-by-side-chain/$c/workflows; curl -sL -o assets/H3_side_by_side_ENDLESS.json "$u/H3_side_by_side_ENDLESS.json" && curl -sL -o assets/H3_side_by_side_DEMO_3pieces.json "$u/H3_side_by_side_DEMO_3pieces.json" && curl -sL -o assets/pastebin_BUBUJpwK.json https://pastebin.com/raw/BUBUJpwK && sha256sum assets/*.json
```

Compare the printed hashes with the table. Keep the downloads unchanged and make your own adapted copies next to them
(`references/setup.md` §4; method A's loaders with `scripts/repoint_models.py`, method B's edits in
`references/spatial-extend-method.md` §6). Those copies, and API prompts converted from them, are derived from the
files above, so they are not included either; the edits are described in text instead.

## Credits

- **Method A**: u/000TSC000 on r/StableDiffusion, post "Character swaps with H3, no LoRAs, no Viggle, no ...";
  workflows and docs in https://github.com/LucianoCirino/h3-side-by-side-chain. Example videos linked from the post:
  https://youtu.be/egoAtfFHtQA, https://youtu.be/za3TBEcAic8, https://youtu.be/FPiytPgDwPw,
  https://youtu.be/S1XYr0PoEJk.
- **Chaining and drift nodes**: roycho87, https://github.com/roycho87/geiru_context_suite (GPL-3.0), building on
  seitanism, NikoDemon80, ethanfel, drozbay, kijai, JalenBrunson, ckinpdx and TrentHunter82 (see its README).
- **Method B**: the author of r/StableDiffusion post 1wh43wk "An easier way to control pose in MiniMax H3", node pack
  https://github.com/bbaudio-2025/Comfyui-MMH3-UltimateExtend (MIT).
- **Pika H3 Flex**: Pika / Mellis, Inc., https://huggingface.co/Pika-Labs/Pika-H3-Flex (MiniMax H3 Community License
  Agreement); ComfyUI copies at https://huggingface.co/Comfy-Org/MiniMax-H3.
- **Speed and memory patches**: kijai, https://github.com/kijai/ComfyUI-KJNodes; ComfyUI core's sparse attention.
- **Video loading**: Kosinkadink, https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.

No code from Geiru Context Suite or UltimateExtend is copied into this skill; it only describes what their nodes do.
The two scripts in `scripts/` are this skill's own; they edit and queue workflow JSON, and contain none of it.
