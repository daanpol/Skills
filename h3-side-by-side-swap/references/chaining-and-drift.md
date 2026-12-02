# Chaining and drift control

How a long video is built from pieces without seams and without getting darker. Node behaviour is read from
roycho87's Geiru Context Suite (https://github.com/roycho87/geiru_context_suite, version 1.1.20, commit a8b6edb,
GPL-3.0) [code]; the values used are from the side-by-side workflows [wf]. Geiru builds on seitanism's
ComfyUI-H3-Motion-Context-MultiRef, NikoDemon80's ComfyUI-H3-Motion-Context (both were installed in the original
setup), ethanfel's context
noise and drozbay's native H3 latent masks (credits in its README).

## Contents
1. Why chain in latent space
2. Geiru Context (the held head)
3. Geiru Context Noise
4. Geiru Keystone
5. Geiru Keystone Attention (and the flash-attention note)
6. Counter, Save / Load Latent, Trim
7. Scene changes
8. The MT VAE: where it matters
9. Fixing a bad span
10. Claimed results
11. Measured on the test machine

## 1. Why chain in latent space

A piece is only 141–243 frames (6–10 s). Each next piece starts with the **real latents** of the last 22 frames of
the piece before, not with decoded and re-encoded frames, so there is no VAE round trip and no colour step at the join
[readme]. The source strip of every piece is encoded fresh from the source video, never from a previous output [wf].

What still drifts: each piece is sampled from partly held content, and small losses in detail and brightness stack up
over many pieces [readme, Geiru]. That is what Keystone and Keystone Attention are for.

## 2. Geiru Context (`H3ClownContextExperimental`)

- Copies the previous shot's last `head_frames` latents into the start of this shot, in the same 17-frame block
  positions, with mask 0 so the sampler keeps them; the audio under them is held too [code].
- Frames go 5, 22, 39, 56 … (17n + 5); `drop_last` / `drop_first` free whole 17-frame blocks from either end of the
  overlap so H3 remakes them [code].
- On the first shot (shot_number ≤ first_shot) it passes the latent through and does not even load the previous one
  (lazy input) [code].
- Refuses a previous latent of another channel count or size: "same model and resolution needed" [code].
- `degradation_protection` (on) switches Keystone, Late Lock and Context Noise on or off together; Keystone Attention
  follows it too [code, readme].
- Side-by-side uses **22 held, nothing dropped** [wf]. Geiru's recommendation for ordinary chains is 39 with
  `drop_last` 17 [readme]. With 22/0 the new piece's frames 0–21 equal the old piece's last 22, which the trim then
  cuts.

22 frames = 7 latent frames: latent 0 = frame 0, latent 1 = frames 1–4, then a 17-frame block = 5 latents
(1 + 4 + 4 + 4 + 4 frames) [code: `video_latent_t`, `FRAME_PER_TOKEN`].

## 3. Geiru Context Noise (`H3ClownContextNoise`)

Gives the held latents part of the current noise at every step: mask value = strength × (1 − position), so most noise
at the start of the held context and none at the join; the real latents are put back after sampling [code]. Only
whole held latent frames count, so the pinned strip (partly masked frames) is not touched by it [code]. Workflow
values: on, strength 1.0, linear, skip_first on (latent 0 stays clean for the keystone) [wf].

## 4. Geiru Keystone (`H3ClownKeyframe`)

- During sampling, latent 0 of this piece is replaced by latent 0 of the **source clip** (piece 1 by default), locked
  with mask 0. With Geiru Context in front and the model plugged through, the real held latent 0 is put back after
  sampling [code].
- So every piece sees the clean, undrifted first frame of the chain. In a side by side that is the whole canvas of
  piece 1's first frame, strip included.
- Where the source clip comes from: ENDLESS sets `latent_folder` = the chain folder, and Keystone loads
  `clip_00001` itself; DEMO wires piece 1's sampler output into the `keyframe` input [wf].
- Passes through on the source clip's own shot and earlier [code].
- `placement` options: keystone front (used), keystone front + back, capstone front + back, keystone front + capstone
  back. The capstone is a late frame of the source clip tacked onto the back during each model call [code, readme].

## 5. Geiru Keystone Attention (`GeiruKeystoneAttention`)

- Each token's attention is shared between prompt, references, sound, new frames, carried frames and keystone. This
  node only moves share between **keystone** and **carried frames**, on 13 "lighting" blocks (31–33, 36–44, 47) that
  were found to carry brightness [code, readme].
- `balance` 20 = each keystone token counts 20×; with `take_from` = context slice that ends up about 4× the
  keystone's normal attention (max ~6×), ~5–10 % slower [code tooltip]. On the test machine: 4.3× (1.7 % → 7.4 %) on
  piece 2 and 5.5× (2.0 % → 10.8 %) on piece 3, and **~38 % slower per step** than piece 1, because its 13 blocks also
  leave sparse attention [setup]. `whole pie` takes from everything: about 8×, near free, holds less well [code
  tooltip].
- Wire it last on the model line before the guider, with Keystone's `av_latent` into `latent` [readme, wf].
- Memory: it splits heads into groups and follows KJ's `head_chunks` when set (else 4). On the author's 16 GB card,
  4 ran out of memory on a 209-frame piece, 14 fitted [readme]. On the 32 GB test machine 14 fitted at 192 and 209
  frames [setup]; 4 was not tried.

**Which attention it uses** [code]: it replaces the attention forward on its 13 blocks only, and picks a route from
what was there before:

| Model line before it | Route |
|---|---|
| KJ's MiniMax H3 Mem Eff Sage patch (the workflows) | Sage with log-sum-exp; plain Sage twice if the card can't return it |
| ComfyUI's PyTorch attention | PyTorch's flash kernel in one pass where PyTorch has it (Linux builds), else two passes |
| ComfyUI's sparse attention (also in the workflows) | its blocks stay dense; calls what is under the sparse override |

**The flash-attention note in the post.** The author changed Keystone Attention to run on flash attention because it
first doubled render times. That change is upstream now: Geiru 1.1.16 ("faster on PyTorch attention where flash is
available", 1 Dec 2026), credited in the code to "claudia (TSC)" [code, commit log]. On Windows nothing needs
changing: Windows PyTorch builds have no flash kernel, and with KJ's Sage patch in the line it takes the Sage route;
the original setup had sageattention 2.2.0 and no flash-attn [setup]. The console names the route and the keystone's
real share; in the test it said `[Geiru Keystone Attention] balanced attention: Sage` and that the sparse blocks stay
sparse except its 13 [setup].

**Caveat** (the side-by-side author, in Geiru PR #10): in a side by side, Keystone Attention counts every held token
as carried context, the pinned strip in every frame included, so the keystone is balanced against the guide footage
too. Not changed upstream. Not seen in the 3-piece test (troubleshooting.md §2). If the bottom follows the top's
motion less well from piece 2 on, try `take_from` whole pie or a lower balance on one piece [untested].

## 6. Counter, Save / Load Latent, Trim

- **Geiru Shot Counter**: outputs shot, shot − 1 and "continuation" [code]. `increment` is done by the browser after
  queueing [code: web/clown_shot_counter.js], so API and script runs must set the number themselves. Server-side
  alternative: `use_classic_counter` off = "count saved latents": shot = highest `<prefix>_NNNNN.safetensors` + 1. The
  prefix must equal Save Latent's (`h3_side_by_side/clip`). Each new chain needs an empty folder.
- **Geiru Save Latent**: writes `<output>/<prefix>_%05d.safetensors` (video + audio, plus labels); a re-roll
  overwrites its own file; clip_index 0 = a new numbered file each run [code].
- **Geiru Load Latent**: `latent_path` = chain folder, `clip_index` = the piece to continue from (0 loads nothing);
  `stock_format` on gives a normal H3 latent for stock nodes [code]. The file format matches NikoDemon80's Motion
  Context nodes [readme].
- **Geiru Context Trim**: cuts `overlap − drop_last` frames off the front of every piece but the first and
  `drop_last` off the end of every piece but the last, and cuts the sound to match at the given fps [code]. Workflow:
  22 / 0, last_shot 99999 [wf].

## 7. Scene changes

- A hard cut inside a piece is fine: describe it as `[Shot 2]` with its timestamp [wf].
- Over many pieces, the keystone should show the scene being rendered. Geiru advises protection on for long stretches
  of one scene, off around cuts, and pointing Keystone's `source_clip` at the first clip that fully shows a new scene
  [readme]. With the side-by-side canvas, starting a new chain (new chain folder, source trimmed to the cut) at a big
  scene change is the clean option [untested].
- The post cuts the source "mostly at shot changes or quiet parts" and continues only when a piece is the same shot as
  the one before [post].

## 8. The MT VAE: where it matters

Checked on the original setup: `minimax_h3_video_vae_mt_fp16` has the **same encoder** as stock
`minimax_h3_video_vae_fp16` (116 of 116 encoder tensors, `quant_conv`, latent mean and std identical); only the
decoder (439 of 440 tensors) and `post_quant_conv` differ [setup]. So:

- MT and stock fp16 make identical latents; a chain can switch decoders freely.
- In method A the chain never round-trips through pixels (§1), so MT's strength (a test clip in the original setup:
  37.45 vs 33.57 dB PSNR after 3 encode/decode trips) does **not** apply to the chain itself. It applies to anything
  that decodes and re-encodes: a pixel-level splice fix (§9), method B chained by frames, or other packs that continue
  from decoded frames.
- By measurement its decoder is no better. Decoding piece 1's saved latent on the test machine [setup]: int8 and stock
  fp16 give the same picture (39 dB apart, same sharpness; strip vs source 26.14 / 26.15 dB) and int8 is faster (30 vs
  50 s); MT is 0.35 dB closer to the source in the strip but softer (Laplacian variance −12 %) and 1.2 luma brighter.
  Keep int8.
- The workflows name `minimax_h3_video_vae_int8_convrot`. The original setup's file of that name (3,171,670,912
  bytes) is a different build from Comfy-Org's current one (2.81 GB) [setup]; check which one you have. That build
  encoded and decoded the whole test chain without trouble [setup]. Use one VAE for encoding within a chain.

## 9. Fixing a bad span

1. **Re-roll the piece** (as designed): set the piece number back, counter on fixed, new seed or prompt, run [readme].
   Its latent is overwritten; every later piece continued from the old one and must be rendered again.
2. **Inpaint the span** (the post's method, not in the workflows) [untested design]: load piece k's latent (Geiru
   Load Latent, stock_format on) as the starting latent, with a noise mask that is 1 only in the drawn area of the bad
   latent frames and 0 everywhere else (strip and good frames), same conditioning and seed scheme, then decode and
   replace those frames. Use whole 17-frame blocks: frames 5 + 17b … 21 + 17b are latents 2 + 5b … 6 + 5b [code]. No
   node in these workflows builds a per-latent-frame mask; the follow-up needs a small helper (or Geiru Context's
   drop logic) for it. A span inside the last 22 frames also changes the next piece's context, so redo that piece
   too.

## 10. Claimed results [readme, Geiru]

- 50-clip chain (~5 min 20 s, four scenes): the plain chain fell apart by clip 20; with protection it stayed clean.
- Brightness lost by clip 10 of a beach chain: 28 % none, 22 % keystone only, 8 % keystone + Keystone Attention;
  over 30 clips about −9 %.
- All Geiru tests used `minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_resized_avg_rank_64_bf16`; other turbos may
  hold the frames differently.

## 11. Measured on the test machine (3-piece example, FL2VA + Flex FL2VA, 2 Dec 2026) [setup]

| Check | Result |
|---|---|
| Console, pieces 2 and 3 | Context held latents 0..6 = the previous piece's last 22 frames; Context Noise {1: 1.0 … 5: 0.2}; Keystone "source clip 1 loaded from `<chain folder>`"; Keystone Attention route Sage |
| Held frames across a join | decode the same in both pieces: 37–38 dB PSNR (author's renders 33–34) |
| Strip on pieces 2 and 3 | not redrawn: 24.4–24.5 dB vs the source, as on piece 1 |
| Mean luma of the drawn part | 89.0 / 88.9 / 88.5 (−0.6 %); across joins −0.6 and −0.6 (last 12 frames vs first 12 kept); relative to the source box, which gets brighter, −4.8 % (author's renders −6.5 %) |
| Saved latents | `clip_00001.safetensors` 40,356,056 bytes: video (1, 24, 57, 80, 92), audio (1, 32, 2, 320); 209 frames: (1, 24, 62, 80, 92) |
| Re-decoding a saved latent | Geiru Load Latent (`stock_format` on) → LTXVSeparateAVLatent → VAEDecode works with stock nodes (used for the VAE comparison in §8) |

How these were measured: frames read with OpenCV from the full-canvas and cropped videos; PSNR against the source
(placed in the strip the way the workflow does) and between the 22 held frames of neighbouring pieces; mean luma
(Rec. 709 weights) of the drawn part per frame.
