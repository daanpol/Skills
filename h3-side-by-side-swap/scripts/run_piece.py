"""Render one piece of a method A chain on the headless server and record time, VRAM and the Geiru console lines.

  run_piece.py <endless_api.json> --piece N [--frames 192] [--start S] [--stills NAME|none] [--seed S]
               [--prompt-file F] [--chain h3_side_by_side] [--label L] [--server http://127.0.0.1:8189]
               [--log <console log>] --results R
  run_piece.py <any_api.json> --as-is --results R [--label L] [--log <console log>]   (queue unchanged, e.g. method B)

<endless_api.json> is your copy of the ENDLESS workflow converted to an API prompt in the browser (graphToPrompt; see
references/setup.md section 6); graphToPrompt keeps the workflow's node ids, which the constants below name. Without
--start the piece starts at (N - 1) * (frames - 22), as ENDLESS computes it; give --start for DEMO-style hand starts.
Without --prompt-file the template's prompt is kept. Inputs must already be uploaded (POST /upload/image). Each run
appends one JSON line to the --results file. The full canvas (strip + drawn part) is saved beside the crop. --log is
the server's console log (comfy_server.py writes <parent of the output folder>/comfy<port>_auto.log); without it the
results line has no console lines. The script waits for the piece (8-16 min on the test machine): start it detached.
"""

import argparse
import copy
import json
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from typing import Optional

import requests

# ENDLESS API node ids (graphToPrompt of the ENDLESS workflow; subgraph nodes carry their subgraph's prefix)
COUNTER, FRAMES, CHAIN, SOURCE, STILLS, PROMPT, SEED, H3_NODE, DECODE, SAVE = (
    "1", "2", "3", "4", "7", "8", "9", "31", "61:44", "61:48")
OVERLAP = 22
CONSOLE_KEYS = ("geiru", "keystone", "context", "route", "error", "exception", "out of memory", "prompt executed",
                "requested to load", "loaded completely", "loaded partially", "mmh3", "missing input")


@dataclass(frozen=True)
class Piece:
    number: int
    frames: int
    start: int
    stills: Optional[str]
    prompt: Optional[str]
    seed: int
    chain: str = "h3_side_by_side"

    def __post_init__(self):
        if self.number < 1 or (self.frames - 5) % 17 or self.frames < 22 or self.start < 0:
            raise ValueError(f"bad piece: {self} (frames must be 17n + 5, piece >= 1, start >= 0)")


def piece_prompt(template, piece):
    """The template API prompt with this piece's settings, plus a video of the full canvas."""
    p = copy.deepcopy(template)
    p[COUNTER]["inputs"].update(shot_number=piece.number, shot_counter="fixed", latent_prefix=f"{piece.chain}/clip")
    p[FRAMES]["inputs"]["value"] = piece.frames
    p[CHAIN]["inputs"]["value"] = piece.chain
    p[SOURCE]["inputs"]["skip_first_frames"] = piece.start
    p[SEED]["inputs"]["noise_seed"] = piece.seed
    if piece.prompt is not None:
        p[PROMPT]["inputs"]["value"] = piece.prompt
    if piece.stills:
        p[STILLS]["inputs"]["image"] = piece.stills
    else:
        del p[STILLS]
        p.get(H3_NODE, {}).get("inputs", {}).pop("ref_images.ref_image_1", None)
    p[SAVE]["inputs"]["filename_prefix"] = f"video/{piece.chain}/piece"
    p["full_canvas_video"] = {"class_type": "CreateVideo", "inputs": {
        "fps": 24, "bit_depth": "auto", "color_space": "sRGB", "chroma_subsampling": "auto", "codec": "none",
        "images": [DECODE, 0]}}
    p["full_canvas_save"] = {"class_type": "SaveVideo", "inputs": {
        "filename_prefix": f"video/{piece.chain}/full_canvas_{piece.number:02d}", "format": "auto",
        "format.codec": "auto", "codec": "auto", "video": ["full_canvas_video", 0]}}
    return p


class GpuSampler(threading.Thread):
    """Samples nvidia-smi every 2 s: peak memory used (MiB) and mean power (W) while the piece runs."""

    def __init__(self):
        super().__init__(daemon=True)
        self.samples, self.stop = [], threading.Event()

    def run(self):
        while not self.stop.is_set():
            out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,utilization.gpu,power.draw",
                                  "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout
            try:
                self.samples.append([float(x) for x in out.strip().split(",")])
            except ValueError:
                pass
            self.stop.wait(2)

    def summary(self):
        if not self.samples:
            return {}
        mem, util, power = zip(*self.samples)
        return {"peak_vram_mib": max(mem), "mean_util_pct": round(sum(util) / len(util)),
                "mean_power_w": round(sum(power) / len(power))}


def console_since(log, offset):
    """The console lines worth keeping that the log got after offset; none without a log."""
    if log is None:
        return []
    with open(log, encoding="utf-8", errors="replace") as f:
        f.seek(offset)
        lines = f.read().splitlines()
    return [ln for ln in lines if any(k in ln.lower() for k in CONSOLE_KEYS)][-60:]


def log_size(log):
    if log is None:
        return 0
    with open(log, "rb") as f:
        return f.seek(0, 2)


def render(server, prompt, log=None):
    """Queue, wait, and return (status, seconds, outputs, gpu summary, console lines)."""
    offset, gpu = log_size(log), GpuSampler()
    gpu.start()
    t0 = time.time()
    prompt_id = requests.post(f"{server}/prompt", json={"prompt": prompt}, timeout=60).json()["prompt_id"]
    while True:
        time.sleep(5)
        hist = requests.get(f"{server}/history/{prompt_id}", timeout=30).json().get(prompt_id)
        if hist and hist.get("status", {}).get("completed") is not None:
            break
    seconds = round(time.time() - t0)
    gpu.stop.set()
    status = hist["status"]
    outputs = [f.get("subfolder", "") + "/" + f["filename"] for o in hist.get("outputs", {}).values()
               for f in o.get("images", []) + o.get("gifs", []) + o.get("video", [])]
    return (status.get("status_str"), seconds, outputs, gpu.summary(), console_since(log, offset),
            status.get("messages", []))


def parse_args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("template")
    ap.add_argument("--piece", type=int)
    ap.add_argument("--as-is", action="store_true", help="queue the API JSON unchanged (no piece edits), e.g. method B")
    ap.add_argument("--frames", type=int, default=192)
    ap.add_argument("--start", type=int)
    ap.add_argument("--stills", default=None)
    ap.add_argument("--seed", type=int, default=545021679476752)
    ap.add_argument("--prompt-file")
    ap.add_argument("--chain", default="h3_side_by_side")
    ap.add_argument("--label", default="")
    ap.add_argument("--server", default="http://127.0.0.1:8189")
    ap.add_argument("--log", help="the server's console log, to keep its Geiru/MMH3 lines in the results")
    ap.add_argument("--results", required=True)
    a = ap.parse_args(argv)
    if a.piece is None and not a.as_is:
        ap.error("--piece is required unless --as-is")
    return a


def job(a, template):
    """(API prompt to queue, the piece settings for the results line; None with --as-is)."""
    if a.as_is:
        return template, None
    prompt = open(a.prompt_file, encoding="utf-8").read() if a.prompt_file else None
    start = a.start if a.start is not None else (a.piece - 1) * (a.frames - OVERLAP)
    stills = None if a.stills == "none" else (a.stills or template[STILLS]["inputs"]["image"])
    piece = Piece(a.piece, a.frames, start, stills, prompt, a.seed, a.chain)
    return piece_prompt(template, piece), piece.__dict__ | {"prompt": a.prompt_file}


def main():
    a = parse_args()
    with open(a.template, encoding="utf-8") as f:
        template = json.load(f)
    prompt, piece = job(a, template)
    status, seconds, outputs, gpu, console, messages = render(a.server, prompt, a.log)
    result = {"label": a.label, "template": a.template, "piece": piece,
              "status": status, "seconds": seconds, **gpu, "outputs": outputs, "console": console,
              "errors": [m for m in messages if m[0] == "execution_error"]}
    with open(a.results, "a", encoding="utf-8") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "console"}, ensure_ascii=False, indent=1))
    print("\n".join(console[-25:]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
