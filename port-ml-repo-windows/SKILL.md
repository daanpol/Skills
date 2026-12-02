---
name: port-ml-repo-windows
description: >
  Port a machine-learning research repository pinned to Linux, an old CUDA and
  an old PyTorch to Windows and a new NVIDIA GPU (such as sm_120); make the
  install reproducible from official sources; prove the port is numerically
  exact before judging the model; then judge it on the owner's real data and,
  if the output is not clean, integrate it as "experimental" behind one
  wrapper with exit codes and a JSON report. Use for "no wheel for sm_120",
  "flash-attn / xformers won't install on Windows",
  "the repo pins CUDA 11.8", "get this paper's code running on my GPU", or "is
  the bad output the model or my port?". Worked example: LATO. Not for training
  models or for repositories that already run unchanged on the target.
---

# Port an ML research repository to Windows and a new GPU

Worked example: [LATO](https://github.com/TianhaoZhao668/LATO) (a mesh VAE, MIT) on an RTX 5090 under Windows. Read `references/lato-worked-example.md` when you need exact versions, the patch, the parity tables or the exit codes. This file is the method.

## When to use

- The repository pins Linux, an old CUDA and an old PyTorch. In the example: CUDA 11.8 and PyTorch 2.4, none of which run on sm_120.
- Some dependencies have no Windows wheel for the new GPU (in the example: flash-attn and xformers).
- The owner wants to know whether the model is useful on their data, and maybe to call it from their tools.

## Steps

### 1. Find a route that uses only official, prebuilt wheels

- Pick a newer PyTorch built for a newer CUDA whose arch list includes the GPU. Example: `torch 2.10.0+cu128` from download.pytorch.org.
- Take the matching prebuilt wheels for the native libraries (sparse convolution, scatter). Check each one's listed CUDA and torch versions, because a wrong pair fails late.
- Replace kernels that have no wheel with a pure-PyTorch path. Example: `torch.nn.functional.scaled_dot_product_attention` in place of flash-attn and xformers, selected by environment variables, so upstream's default path stays untouched.
- **Install only from official sources:** PyPI, download.pytorch.org, data.pyg.org, the official repositories and the official Hugging Face repository. **Never use third-party wheel mirrors**, because you cannot check what is inside them.

### 2. Make the install reproducible

- Pin the upstream commit.
- Keep all your changes to upstream code as **one patch file**, applied with `git apply`. Clone with `core.autocrlf=false` and mark the patch `-text` in `.gitattributes`, because git on Windows otherwise turns the LF patch into CRLF and it stops applying.
- Freeze a **pinned lock file** and install it into a `uv` virtual environment with `--no-deps`, so nothing is resolved again. Afterwards `uv pip check`, and `uv pip freeze` must equal the lock.
- Download the checkpoint at a pinned revision and **check its SHA-256 and size**.
- Put all of this in **one install script** that is idempotent: steps already done are only checked, an existing venv is never changed, and it refuses to overwrite glue files that differ (they would be lost).
- **Where things live:** keep the big clone, the venv and the checkpoint on a local disk, outside any cloud-synced folder, because they are gigabytes (the example's clone with venv and checkpoint was 6.2 GB). Keep the small glue (patch, lock, install script, wrapper, tests, notes) in the owner's repository as the source of truth. Edit there, then run the installer again.
- **Prove the installer** into a fresh, empty folder, then delete it. Say which branches were not exercised (in the example: the checkpoint download, skipped to save 1.35 GB; the pinned revision was checked with a HEAD request instead).

### 3. Prove the port before judging the model

Do this before you look at output quality, because otherwise you cannot tell a port bug from the model's own behaviour.

1. **Each replaced kernel against a reference.** Use float64 for attention and scatter; use a dense convolution (densify the sparse tensor, run `conv3d` in float64) for sparse convolution. Test every call shape the real model uses; log the shapes from a real run to find them.
2. **GPU float32 against CPU float32**, end to end, with any randomness removed (for example the posterior mean instead of a sample). In the example they matched exactly: Jaccard overlap 1.0000 for vertices, edges and faces.
3. **End to end on the upstream sample**, with the noise floor measured: run the same settings twice. In bf16 the example's runs differed by 0.5 to 2.5 % of faces between identical runs; fp32 repeated exactly.

- **Suspect your reference too.** In the example the first two mismatches were bugs in the reference (a library's weight-layout convention, a missing bias), proven by CPU and GPU agreeing with each other. Fix the reference, not the port.
- Write down what could not be compared. In the example no output from the authors' Linux environment existed, so "the model itself" rested on component checks, the CPU run and a control.

### 4. Judge the model on the owner's real data, not the sample

- The upstream sample is the case the authors chose. Run the owner's own inputs.
- In the example the shape came out right (vertices about a quarter of a voxel from the source), but the topology was triangle soup: non-manifold edges, flipped and overlapping faces, holes, never watertight.
- **Find out whether the fault is the model or the port, with evidence.** In the example the face builder makes a face of every 3-cycle in the predicted edge graph and never decides orientation. A control that fed the source's own edges through the same face builder, plus clean low-poly meshes, showed it is inherent to the model. Saying which of the two it is, with evidence, is the point of the parity work.
- Try the obvious knobs (thresholds, neighbour limits) and report that they only trade one fault for another, if they do.

### 5. Show renders to the owner before integrating

- Render source and output side by side, with back faces in a contrasting colour, because numbers alone do not show triangle soup.
- Then offer clear options: **park it**, **add it with a repair step**, or **add it as experimental**. In the example the owner chose experimental.

### 6. "Experimental" is a contract

When the owner chooses experimental, every integration must:

- carry the word in the button and card labels and in the output file names;
- show a warning that sits in the machine-readable report and is visible in the UI;
- **never chain the output automatically** into later steps; only a person picks it up;
- **never be part of "run everything"**.

### 7. One entry point

- Write a single command-line wrapper that every integration calls as a subprocess with the model's venv Python, because the host tools' own Pythons cannot import this torch.
- Document exit codes, and write a JSON report on success and failure. Integrations treat the run as done only on exit 0.
- Exit-code idea: 0 only when the output was written; distinct codes for usage, bad input, no GPU, not enough free memory, out of memory during the run, model returned nothing, input over the size cap, and cannot write. The example's codes are in the reference.
- Check that outputs are writable **before** the GPU run; write atomically (temporary name, then rename) so an older output survives a failure.

### 8. Measure the limits and cap them

- Measure time and memory against input size, from small to the owner's full inputs.
- Find the stage that grows fastest. In the example an all-pairs edge stage is O(N²): its index alone needed 0.65 GB at 9.3k vertices and 42 GB at 75k.
- Set a default cap from those numbers (example: 50,000 input faces) and refuse larger inputs with a clear exit code instead of running out of memory.
- **On Windows the driver spills GPU memory into shared system memory instead of failing**, so the run crawls. Guard before the expensive stage.
- **Read free GPU memory with `nvidia-smi`, matched to the device by UUID**, not `cudaMemGetInfo`. On Windows (WDDM) the latter mostly sees the calling process only; in the example it reported plenty free while another process held 22 GB.

### 9. Undo the model's normalisation

Put the output back where the input was, so it overlays the input in the owner's tools. Read the normalisation from the code; where the code is silent, infer it from data and say so. Example:

```
world = (out + 0.5 / 512) * scale + center
```

`center` is the bounding-box centre, `scale` its longest side, and the half voxel moves vertices from the voxel corner to its centre. Pin it with a round-trip test.

### 10. Tests

- Unit tests around the wrapper and placement, with a **stand-in for the heavy model**, so they run without the GPU.
- Make the stand-in return something **different from its input**, because a fake that echoes the input let two deliberate bugs ("writes the input back", "no half-voxel shift") pass every test in the example.
- Mark GPU tests so they can be left out.
- **Say what was not tested.** In the example: the edge-stage refusal never fired on the real card, only in tests; `cuda:N` with N > 0 (one GPU only); the installer's download branch.

## Process lessons

- **Design long jobs so they can resume.** The account's API limit ran out mid-job and the work continued in the main session. Write the notes file's skeleton early, so a dying session leaves facts behind, and read the earlier session's state instead of redoing it.
- **Review the glue, not only the port.** A second review round found real bugs in the glue: an input format (STL) that skipped decimation, memory room overstated, fakes too weak to catch bugs, and missing path checks. Fix each one test first.
- **Say at the end what stays open** (see the reference for the example's list), and whether anything was committed or pushed.
