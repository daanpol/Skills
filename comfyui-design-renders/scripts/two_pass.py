"""H3 + Krea in two passes: every H3 composition first, then every Krea refine, so each model stays loaded.
Mixed jobs swapped the two models every time (60-460 s per image, Krea at 3-6 s/step); one model per pass avoids it.
The refine graph is the Krea half of h3_krea_api.json (text-only, denoise 0.4), fed from the saved stage-1 PNG.

  two_pass.py <server> <h3_krea_api.json> <jobs.json> <server_out_dir> <durable_dir> [restarts] [--h3-only]
Stage-1 images go to <durable_dir>/stage1/<stem>.png, finals to <durable_dir>/<stem>.png; existing files are skipped.
--h3-only runs the first pass alone and writes the H3 images straight to <durable_dir>/<stem>.png (no Krea).
jobs.json: [{"stem": ..., "pictures": [0-3 paths], "prompt": "H3 text with <Picture n>", "seed": int,
             "krea_prompt": "Krea text, no Picture tags"}, ...]
<server_out_dir> must be the output folder of the server on <server>: results are picked up from there.
At the end it lists the stems without a final image and exits with code 1 if there are any.
To redo a job with a new prompt, give it a new stem (e.g. <stem>_r2) or delete both its final and stage-1 files.
"""

import copy
import os
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comfy_server import server_up, start_server  # noqa: E402
from render_jobs import load_json, queue, run_batch, upload, wait_and_copy  # noqa: E402

KREA_NODES = ("33", "34", "35", "36", "37", "38", "39", "40", "41", "42", "43")


def split(template):
    h3 = {k: v for k, v in template.items() if k not in KREA_NODES}
    krea = {k: copy.deepcopy(template[k]) for k in KREA_NODES}
    krea["50"] = {"class_type": "LoadImage", "inputs": {"image": ""}}
    krea["37"]["inputs"]["pixels"] = ["50", 0]
    krea["39"]["inputs"].pop("image1", None)
    return h3, krea


def refine_all(server, krea, jobs, server_out, durable):
    cache, pending = {}, []
    for job in jobs:
        stem = job["stem"]
        source = os.path.join(durable, "stage1", stem + ".png")
        if os.path.exists(os.path.join(durable, stem + ".png")) or not os.path.exists(source):
            continue
        p = copy.deepcopy(krea)
        p["50"]["inputs"]["image"] = upload(server, source, cache)
        p["38"]["inputs"]["value"] = job["krea_prompt"]
        p["41"]["inputs"]["seed"] = job["seed"]
        p["43"]["inputs"]["filename_prefix"] = "KR_" + stem
        pid = queue(server, p, stem, "two-pass")
        if pid:
            pending.append((stem, pid))
    print(f"refine queued {len(pending)}", flush=True)
    wait_and_copy(server, pending, server_out, "KR_", durable)


def parse_args(argv):
    """Positional arguments as before, plus an --h3-only flag anywhere."""
    return [a for a in argv if a != "--h3-only"], "--h3-only" in argv


def missing(jobs, durable):
    return [j["stem"] for j in jobs if not os.path.exists(os.path.join(durable, j["stem"] + ".png"))]


def main(server, template_path, jobs_path, server_out, durable, restarts="3", h3_only=False):
    """Runs the batch and returns the stems that still have no final image."""
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    h3, krea = split(load_json(template_path))
    jobs = load_json(jobs_path)
    first_pass_dir = durable if h3_only else os.path.join(durable, "stage1")
    os.makedirs(first_pass_dir, exist_ok=True)
    os.makedirs(server_out, exist_ok=True)  # start_server logs next to it and ComfyUI writes into it
    for attempt in range(int(restarts) + 1):
        if not server_up(server):
            start_server(server, server_out)
        try:
            run_batch(server, h3, jobs, server_out, first_pass_dir)
            if not h3_only:
                refine_all(server, krea, jobs, server_out, durable)
            left = missing(jobs, durable)
            print(f"MISSING {len(left)} of {len(jobs)}: {', '.join(left)}" if left else f"all {len(jobs)} done",
                  flush=True)
            return left
        except requests.ConnectionError:
            print(f"server went away (attempt {attempt}); restarting", flush=True)
            time.sleep(5)
    raise RuntimeError("server kept dying")


if __name__ == "__main__":
    positional, only_h3 = parse_args(sys.argv[1:])
    sys.exit(1 if main(*positional, h3_only=only_h3) else 0)
