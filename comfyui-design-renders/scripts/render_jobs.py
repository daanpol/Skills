"""The H3 queue that two_pass.py runs: fill the graph per job, queue it, wait, copy each result to a durable folder.

Library only; run batches with two_pass.py (H3 then Krea, or --h3-only). A job is
  {"stem": "mclaren_f1_evo_418273", "pictures": ["front.png", "rear.png"], "prompt": "...", "seed": 1,
   "krea_prompt": "..."}
with up to three pictures (Picture 1-3). A job whose <durable_dir>/<stem>.png exists is skipped.
Proven 22-24 Nov 2026 in the original setup; on 24 Nov 2026 the mixed H3+Krea mode (one queue that
swapped models every image) was removed, results are matched exactly (<prefix>_00042_.png), and the waiting loop is
shared with the Krea pass. Pinned by the FakeComfy tests in tests/test_engine.py.
"""

import copy
import re
import hashlib
import json
import os
import shutil
import time

import requests


def latest_output(folder, prefix):
    """Highest-numbered '<prefix>_<counter>_.png' that SaveImage wrote; a longer stem (prefix_v2_...) never matches.
    The counter is usually 5 digits, but ComfyUI counts on from a file like '<prefix>_418273_00001_.png' (another
    stem that extends this one with digits), giving '<prefix>_418274_.png', so any width is accepted."""
    pattern = re.compile(re.escape(prefix) + r"_(\d+)_\.png")
    made = [(int(m.group(1)), name) for name in os.listdir(folder) if (m := pattern.fullmatch(name))]
    return os.path.join(folder, max(made)[1]) if made else None


def load_json(path):
    """utf-8-sig: JSON written by Windows PowerShell 5.1 starts with a byte-order mark."""
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def upload(server, path, cache):
    """Upload a picture once per run under a content-hash name, so different files never collide."""
    if path not in cache:
        digest = hashlib.sha1(open(path, "rb").read()).hexdigest()[:12]
        with open(path, "rb") as f:
            r = requests.post(f"{server}/upload/image", files={"image": (f"rj_{digest}.png", f)},
                              data={"overwrite": "true"})
        r.raise_for_status()
        cache[path] = r.json()["name"]
    return cache[path]


def build(template, job, names):
    """The H3 graph for one job: pictures into slots 29-31 (unused slots removed), prompt, seed, save prefix."""
    p = copy.deepcopy(template)
    slots = (("29", "images.image_0"), ("30", "images.image_1"), ("31", "images.image_2"))
    for (loader, slot), name in zip(slots, names):
        p[loader]["inputs"]["image"] = name
    for loader, slot in slots[len(names):]:
        p.pop(loader, None)
        p["23:5"]["inputs"].pop(slot, None)
    p["23:24"]["inputs"]["value"] = job["prompt"]
    p["23:7"]["inputs"]["seed"] = job["seed"]
    p["9"]["inputs"]["filename_prefix"] = "RJ_" + job["stem"]
    return p


def queue(server, graph, stem, client_id):
    r = requests.post(f"{server}/prompt", json={"prompt": graph, "client_id": client_id}).json()
    if "prompt_id" not in r:
        print("REJECTED", stem, json.dumps(r)[:400], flush=True)
        return None
    return r["prompt_id"]


def copy_result(server_out, prefix, target):
    made = latest_output(server_out, prefix)
    if not made:
        print("NO OUTPUT FOUND", prefix, "in", server_out, "(is that the server's output folder?)", flush=True)
        return False
    shutil.copy2(made, target)
    return True


def wait_and_copy(server, pending, server_out, prefix, durable):
    """Poll /history until every queued (stem, prompt_id) finished; copy each success to <durable>/<stem>.png."""
    start = time.time()
    while pending:
        time.sleep(3)
        for stem, pid in list(pending):
            h = requests.get(f"{server}/history/{pid}").json()
            if pid not in h:
                continue
            pending.remove((stem, pid))
            if h[pid]["status"].get("status_str") != "success":
                print("FAILED", stem, json.dumps(h[pid]["status"])[:300], flush=True)
            elif copy_result(server_out, prefix + stem, os.path.join(durable, stem + ".png")):
                print(f"done {prefix}{stem}  ({time.time() - start:.0f} s)", flush=True)


def run_batch(server, template, jobs, server_out, durable):
    cache, pending = {}, []
    for job in jobs:
        if os.path.exists(os.path.join(durable, job["stem"] + ".png")):
            continue
        names = [upload(server, path, cache) for path in job["pictures"]]
        pid = queue(server, build(template, job, names), job["stem"], "render-jobs")
        if pid:
            pending.append((job["stem"], pid))
    print(f"queued {len(pending)}", flush=True)
    wait_and_copy(server, pending, server_out, "RJ_", durable)
