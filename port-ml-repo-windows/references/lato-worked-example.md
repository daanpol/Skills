# Worked example: LATO on Windows and an RTX 5090

Read this when you need the exact versions, the patch, the parity numbers, the limits or the exit codes. All numbers were measured once, in one session in November 2026, on one machine. They show what to measure, not what you will get.

Upstream: [github.com/TianhaoZhao668/LATO](https://github.com/TianhaoZhao668/LATO) (MIT, ICML'26). Only the 512³ VAE is released: a mesh goes in, the model's own remesh of it comes out.

Paths below use placeholders: `<clone>` is the upstream clone on a local disk (with its `.venv` and checkpoint); `<glue>` is the folder in the owner's repository that holds the patch, lock file, installer, wrapper and tests.

## 1. Starting point and target

| | Upstream pins | What ran |
| --- | --- | --- |
| OS | Linux | Windows 10 |
| CUDA | 11.8 | 12.8 (PyTorch build `cu128`) |
| PyTorch | 2.4 | 2.10.0+cu128, from download.pytorch.org; its arch list includes sm_120 |
| GPU | | RTX 5090, 32 GB, sm_120 |
| Attention | flash-attn or xformers | neither installed; pure-PyTorch SDPA path (patch below) |

## 2. Versions

| Item | Value |
| --- | --- |
| Upstream commit | `8d8a3109b9df6430c12c71b9e9274b318dd54a80` |
| Python | 3.11.18, managed by uv (uv 0.13.9). The venv has no pip inside: use `uv pip --python .venv\Scripts\python.exe` |
| torch | `2.10.0+cu128`, index `https://download.pytorch.org/whl/cu128` |
| spconv / cumm | `spconv-cu126 2.3.8` / `cumm-cu126 0.7.11`, from PyPI. spconv 2.3.8 requires `cumm-cu126<0.8.0`, so not 0.8.x |
| torch-scatter | `2.1.2+pt210cu128`, the official PyG wheel from `https://data.pyg.org/whl/torch-2.10.0+cu128.html`. Not replaced, because the official wheel exists and runs on sm_120 |
| Others | numpy 2.2.6, PyYAML 6.0.3, networkx 3.4.2, trimesh 4.12.2, open3d 0.19.0, huggingface-hub 1.14.0, easydict 1.13; dev: pytest 9.2.0, coverage 7.17.5, pyfqmr 0.5.0 (decimation), pyflakes 4.1.0 |
| Lock file | `requirements.lock.txt`, 98 packages, the venv's `uv pip freeze`, dev tools included |
| Checkpoint | `checkpoints/128to512/vae/vae_128to512.pt` from the official LATO model repository on Hugging Face, revision `c2832ad53eb8ca1988c42a7849a121b004ec25d9`, 1,348,924,910 bytes |
| Checkpoint SHA-256 | `df5dbf5937f8efa039ffb7a7048a1710aebcca72bfcf82517f68b115dc2c8081` |
| Weights load | "All weights loaded perfectly": no skipped or missing keys |

## 3. Environment variables

Read once, when `lato` is first imported.

| Variable | Value | Why |
| --- | --- | --- |
| `SPARSE_ATTN_BACKEND` | `sdpa` | the new pure-PyTorch sparse attention (upstream accepts only `xformers` / `flash_attn`) |
| `ATTN_BACKEND` | `sdpa` | the dense attention module; upstream already supports `sdpa`, this just avoids importing xformers |
| `SPCONV_ALGO` | `native` | same results as the default implicit-GEMM path in fp32, decode 4-9x faster here, and the default path crashed on the full 734k-face input ("your data exceed int32 range", a spconv 2.3.8 limit) |

The glue sets the attention variables with `setdefault`, so an explicit value still wins. With neither attention variable set, upstream's default is unchanged.

Upstream's script, unchanged (cmd.exe):

```bat
cd <clone>
set SPARSE_ATTN_BACKEND=sdpa
set ATTN_BACKEND=sdpa
set SPCONV_ALGO=native
.venv\Scripts\python.exe scripts\infer_vae_512.py --mesh assert/sample/test.obj --checkpoint checkpoints/128to512/vae/vae_128to512.pt --config configs/infer_vae_512.yaml --output outputs
```

## 4. The patch

Five files under `lato/`, kept as one `lato_patches.diff`:

- `lato/modules/sparse/__init__.py`: accept `sdpa` as a sparse attention value.
- `lato/modules/sparse/attention/full_attn.py`, `serialized_attn.py`, `windowed_attn.py`: an `elif ATTN == 'sdpa'` branch at import and at the call.
- New `lato/modules/sparse/attention/sdpa_varlen.py`: `varlen_sdpa(q, k, v, q_seqlens, kv_seqlens)`.

How `varlen_sdpa` works: sequences are packed back to back. Sequences with the same (query length, key length) are gathered into one dense batch and sent through `torch.nn.functional.scaled_dot_product_attention` without a mask, so the result is exact and no padding is computed. Calls are chunked over the batch (at most 2²⁷ elements of batch × heads × Lq × Lk per call) to keep the math fallback at about 0.5 GB. One long query/key pair is a single SDPA call; its memory relies on PyTorch picking a fused kernel (it did).

The original `xformers` / `flash_attn` paths are untouched and still the default; a test pins that.

## 5. Install script, in order

PowerShell 5.1, ASCII, checks every native exit code. Each step is skipped, and only checked, when already done.

1. `git -c core.autocrlf=false clone https://github.com/TianhaoZhao668/LATO.git <clone>`, then check out the pinned commit. `autocrlf=false` so the LF patch applies byte for byte.
2. `git apply lato_patches.diff` (skipped when `git apply --reverse --check` passes), then check that exactly the five patched files differ from upstream.
3. `uv venv --no-python-downloads --python 3.11.18 .venv`, then install the lock with `--no-deps` in three parts:

   ```powershell
   uv pip install --python $py --no-deps --index-url https://download.pytorch.org/whl/cu128 -r torch.txt
   uv pip install --python $py --no-deps --no-index --find-links https://data.pyg.org/whl/torch-2.10.0+cu128.html -r scatter.txt
   uv pip install --python $py --no-deps --index-url https://pypi.org/simple -r pypi.txt
   ```

   Then `uv pip check`, and `uv pip freeze` must equal the lock. An existing venv is never changed, only checked.
4. Download the checkpoint with `hf download <repo> checkpoints/128to512/vae/vae_128to512.pt --revision <pinned>` (or copy an existing file given with `-CheckpointFrom`), then check the SHA-256. A bad file is renamed `.bad` and the install stops.
5. Copy the glue into the clone. Stop if the clone holds glue files that differ from the repository (they would be lost), unless `-OverwriteGlue` is given.

Upstream's `.gitignore` starts with `*`, so the glue in the clone is invisible to git there; that is why the owner's repository is the source of truth. `.gitattributes` in the glue folder was widened to `* -text`, so a byte comparison still holds after git checks the folder out with `autocrlf=true`.

Proof: run into a new folder with `-CheckpointFrom`: exit 0 in 17 s (wheels from uv's cache). `git status` showed exactly the five patched files; `uv pip freeze` equalled the lock; every glue file equalled the repository's byte for byte; the full test suite passed there. A second run only checked (exit 0). After a local edit to a glue file it stopped with "would be lost" (exit 1). The download branch was not exercised; the pinned revision was checked with a HEAD request (ETag equal to the SHA-256, size matching).

## 6. Parity: (a) attention and scatter against float64

Reference: naive softmax(QKᵀ/√d)V in float64 on the CPU, one sequence or window at a time, called through the model's own entry points. 8 heads; head widths 64 and 96 (found from a call log of a real run). For bf16 the inputs are rounded first so only kernel error counts, and a "control" does the same naive maths in bf16.

| Call shape (max abs error) | CPU fp32 | CUDA fp32 | CUDA bf16 | naive bf16 control |
| --- | --- | --- | --- | --- |
| windowed, shift 0 | 9.9e-07 | 1.8e-06 | 1.0e-02 | 1.6e-02 |
| windowed, shift 4 | 1.1e-06 | 1.6e-06 | 1.0e-02 | 1.6e-02 |
| windowed, shift 4, width 96 | 1.7e-06 | 1.6e-06 | 9.7e-03 | 2.2e-02 |
| serialized (stub ordering) | 8.7e-07 | 1.3e-06 | 4.0e-03 | 1.3e-02 |
| full self | 6.4e-07 | 1.4e-06 | 2.1e-03 | 7.3e-03 |
| full cross | 6.2e-07 | 1.3e-06 | 2.1e-03 | 7.4e-03 |
| full cross, width 96, one ~8k-token kv sequence | 9.4e-08 | 1.5e-07 | 3.2e-04 | 1.4e-03 |
| full, separate q / k / v | 5.6e-07 | 9.5e-07 | 3.2e-03 | 9.0e-03 |
| `scatter_mean` as the model calls it | 3.1e-07 | 2.7e-07 | 1.9e-02 | 1.9e-02 |

The serialized path needs a CUDA extension that was not installed and that this checkpoint never uses; it was tested with a stub ordering only.

## 7. Parity: (b) sparse convolution against dense convolution

Reference: the same sparse tensor densified and run through `torch.conv3d` / `conv_transpose3d` in float64.

| Layer (max abs error, fp32) | CPU native | CUDA auto | CUDA native | CUDA implicit GEMM |
| --- | --- | --- | --- | --- |
| SubMConv3d k3 | 2.4e-07 | 5.7e-07 | 2.0e-07 | 5.7e-07 |
| SparseConv3d k3 stride 2 | 1.9e-07 | 4.5e-07 | 1.7e-07 | 4.5e-07 |
| SparseInverseConv3d k3 | 5.4e-08 | 1.3e-07 | 5.5e-08 | 1.3e-07 |

Traps found on the way (spconv conventions, identical on CPU and GPU): weights are stored `[out, kD, kH, kW, in]`, and a 1×1×1 kernel is applied as `features @ weight.view(in, out)` (a reshape, not a transpose). spconv's CPU path refuses a fused bias in eval mode, so the CPU reference put only the spconv layers in train mode. Inside bf16 autocast spconv casts to float16 itself.

## 8. Parity: end to end on the upstream sample

One preprocessed batch saved to disk, posterior mean instead of a random sample. Overlap is the Jaccard index of the sets of vertex voxels, edges and faces.

| Comparison | vertices | edges | faces |
| --- | --- | --- | --- |
| same settings twice, bf16 (noise floor) | 0.9953 | 0.9897 | 0.9768 |
| same settings twice, fp32 | 1.0000 | 1.0000 | 1.0000 |
| **GPU fp32 vs CPU fp32** | **1.0000** | **1.0000** | **1.0000** |
| **spconv auto vs native, fp32** | **1.0000** | **1.0000** | **1.0000** |
| bf16 vs fp32 (four bf16 runs) | 0.9914-0.9930 | 0.9815-0.9847 | 0.9658-0.9697 |

GPU fp32 and CPU fp32 also agreed on every candidate edge probability to within 1.2e-05. No port fix was needed. The cause of bf16 non-repeatability was not pinned down.

## 9. Why the topology is the model, not the port

How the upstream script builds faces:

1. The decoder predicts occupied vertex voxels at 512³.
2. Every vertex pair is scored (all pairs), with threshold 0.45.
3. **Every 3-cycle** in the edge graph becomes a face. Faces have no orientation.
4. `trimesh.repair.fix_normals` guesses a winding; its inversion step only acts on watertight meshes, and the output is never watertight.

Consequences: any extra edge closes extra 3-cycles, which become overlapping faces and non-manifold edges; inside and outside are never decided; points that fall into one voxel merge.

Control: the source's own edges, quantised and sent through the same face builder ("perfect edges").

| | sample source | sample, perfect edges | sample output | owner's mesh (20k) source | perfect edges | output |
| --- | --- | --- | --- | --- | --- | --- |
| faces | 2,408 | 2,410 | 2,616 | 19,999 | 20,908 | 29,211 |
| non-manifold edges | 0 | 5 | 316 | 715 | 3,559 | 16,162 |
| edge precision / recall | | | 0.90 / 0.93 | | | 0.40 / 0.43 |

Clean low-poly controls through the model: an icosphere (320 faces) came back with 30 non-manifold edges; perfect edges gave 0. A threshold sweep only traded non-manifold edges for boundary edges; no threshold gave a clean mesh. The paper reports no manifold or watertight rates.

## 10. Size study (section (e) of the porting notes)

On the owner's generated mesh, decimated with pyfqmr. Script defaults (bf16, all-pairs edges, `SPCONV_ALGO=auto`). Times are in-process (after imports; a fresh process adds about 5.5 s). Memory is nvidia-smi's rise over the baseline.

| Input faces | decoded vertices N | wall s | edges s | GPU rise |
| --- | --- | --- | --- | --- |
| 2,408 (sample) | 1,276 | 13.5 | 0.04 | 7.1 GB |
| 20k | 9,351 | 19.5 | 2.2 | 7.9 GB |
| 50k | 20,782 | 34.7 | 10.9 | 11.9 GB |
| 100k | 38,597 | 74.2 | 40.3 | 22.1 GB |
| 200k | 75,142 | - | does not fit | |
| 734k (full) | 231,246 | - | does not fit | |

The all-pairs edge index is N(N-1)/2 pairs × 2 × int64: 0.65 GB at N = 9.3k, 3.2 GB at 20.8k, 11.1 GB at 38.6k, 42 GB at 75k, 398 GB at 231k. Its share of the run grew from 11 % (20k) to 54-70 % (100k). With `SPCONV_ALGO=native` decode was 4x (20k) to 9x (100k) faster; memory unchanged.

**Chosen default cap: 50,000 input faces**, about 21k decoded vertices, leaving room for other GPU programs. Through the wrapper at that cap, six runs: 32-68 s whole process, card rise 11.7-14.0 GB. Why one input took 32-35 s twice and 56 s once was not found.

The wrapper's memory guard before the edge stage uses 21 bytes per vertex pair + 0.5 GB, calibrated on one mesh only.

## 11. Normalisation and placement

From the model's dataset code: all scene nodes with transforms applied; `center` = centre of the axis-aligned bounding box; `scale` = its longest side; `normed = (world - center) / scale`, inside [-0.5, 0.5]³. The 512 quantisation (`floor((normed + 0.5) * 512)`, written back as the voxel's lower corner) is **inferred from data**, not read from code: 94.9 % of output vertices sat on floor-rule voxels against 14.3 % for round-rule, and adding the half voxel halved the surface error (0.50 → 0.24 voxel). The way back:

```
world = (out + 0.5 / 512) * scale + center
```

Result: bounding boxes within 0.7 voxel of the source; every output vertex at a voxel centre.

## 12. The wrapper's contract

One stable command, run with the clone's venv Python, from any working directory:

```bat
<clone>\.venv\Scripts\python.exe <clone>\lato_remesh.py --mesh IN --output OUT [--max-faces 50000] [--seed 42] [--device cuda] [--json REPORT.json] [--work-dir DIR]
```

What it does: reads OBJ, STL, PLY or GLB (scene meshes joined in world space); checks OUT and the report path are writable; checks for a CUDA GPU and about 8 GB free by nvidia-smi; writes the model's input as the **only file of a new folder** (upstream's loader silently loads the next mesh in the folder when one fails); welds, then decimates above the cap; runs the unchanged upstream function; guards the edge stage; places the result; writes OUT atomically.

| Exit | Meaning |
| --- | --- |
| 0 | the output mesh was written (only then) |
| 2 | usage: bad option, unsupported output extension, output = input |
| 3 | bad input: missing, unreadable, wrong format, no triangles, no surface |
| 4 | no CUDA GPU (or no such `cuda:N`) |
| 5 | not enough free GPU memory, before the run or before the edge stage |
| 6 | out of memory during the run |
| 7 | the model returned no mesh |
| 8 | the input could not be decimated to `--max-faces`; refused before the model runs |
| 9 | a file could not be written (OUT, its folder or the report) |

Errors go to stderr as `lato_remesh: error: ...`; the warning line is printed on every run. The JSON report (written on failure too) holds `ok`, `experimental: true`, `warning`, input / model-input / output counts, `decimated`, `seed`, `device`, `spconv_algo`, timings with their basis, peak GPU memory (PyTorch's and nvidia-smi's), and `transform` (`center`, `scale`, `voxel_offset`, `voxels`). On failure: `ok: false` and `error` with `kind`, `exit_code`, `message`.

The warning sentence: "LATO output is not manifold or watertight: for looking at, not for printing, booleans or subdivision".

## 13. Tests

- A stand-in model reads its input with upstream's own normalisation and returns a **different** mesh (each triangle split in four, snapped to voxel corners). Checks: the written file is that mesh, triangle for triangle, at voxel centres.
- Two tests pin upstream's loader behaviour (swap to the next mesh; recursion with a single file).
- GPU tests carry a `gpu` marker: `pytest -q -m "not gpu"` leaves them out.
- Final suite: 136 passed, 0 failed, 0 skipped, with GPU tests. The mutation tool could not run (it needs symbolic links, WinError 1314), so every changed line was mutated by hand on a copy: 31 of 31 killed.

## 14. What stayed open

- The edge-stage refusal never fired on the real card, only in tests and through the stand-in.
- `--device cuda:N` with N > 0 is untested (one GPU).
- Inputs of 200k faces and more need a chunked edge stage; out of scope.
- bf16 runs are not bit-repeatable; the cause was not found.
- No reference output from the authors' Linux / CUDA 11.8 environment exists.
- The installer's download branch was not run.
- The 21 bytes per vertex pair are calibrated on one mesh.
