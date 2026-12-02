"""Cut the main car out of a reference photo with SAM 3 text prompts, blur number plates, put it on grey and crop.

  sam_cut.py <server> <out_dir_of_server> <src.jpg> <key> <result_dir> [pick] [plates] [subject]
out_dir_of_server: the output folder of the server on <server> (the masks are read from there).
pick: 'largest' (default) or 'center' or an index into the per-car masks.
plates: 'blur' (default) or 'keep' (generated images: no plates, and the blur can hit a badge).
subject: SAM 3 text prompt for the thing to keep (default 'car'; e.g. 'aircraft').
Writes <result_dir>/<key>.png (car on #C8C8C8, cropped + 60 px) and <key>_masks.jpg (all candidate masks, numbered).
"""

import glob
import json
import os
import sys
import time

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFilter

GREY = (200, 200, 200)
SAM = "sam3.1_multiplex_fp16.safetensors"


def run(server, src, key, subject="car"):
    with open(src, "rb") as f:
        name = requests.post(f"{server}/upload/image", files={"image": (f"src_{key}.jpg", f)},
                             data={"overwrite": "true"}).json()["name"]
    g = {
        "1": {"class_type": "LoadImage", "inputs": {"image": name}},
        "2": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": SAM}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": subject, "clip": ["2", 1]}},
        "4": {"class_type": "SAM3_Detect", "inputs": {"model": ["2", 0], "image": ["1", 0], "conditioning": ["3", 0],
                                                      "threshold": 0.4, "refine_iterations": 2, "individual_masks": True}},
        "5": {"class_type": "MaskToImage", "inputs": {"mask": ["4", 0]}},
        "6": {"class_type": "SaveImage", "inputs": {"images": ["5", 0], "filename_prefix": f"mask_{key}_car"}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"text": "license plate", "clip": ["2", 1]}},
        "8": {"class_type": "SAM3_Detect", "inputs": {"model": ["2", 0], "image": ["1", 0], "conditioning": ["7", 0],
                                                      "threshold": 0.4, "refine_iterations": 1, "individual_masks": False}},
        "9": {"class_type": "MaskToImage", "inputs": {"mask": ["8", 0]}},
        "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": f"mask_{key}_plate"}},
    }
    pid = requests.post(f"{server}/prompt", json={"prompt": g, "client_id": "sam-cut", "front": True}).json()["prompt_id"]
    for _ in range(300):
        h = requests.get(f"{server}/history/{pid}").json()
        if pid in h:
            status = h[pid]["status"]
            if status.get("status_str") != "success":
                raise RuntimeError(json.dumps(status)[:800])
            return
        time.sleep(1)
    raise TimeoutError(pid)


def masks(out_dir, key, part):
    return [np.asarray(Image.open(p).convert("L")) > 127
            for p in sorted(glob.glob(os.path.join(out_dir, f"mask_{key}_{part}_*.png")))]


def choose(cars, size, pick):
    if pick.isdigit():
        return cars[int(pick)]
    if pick == "center":
        w, h = size
        cx, cy = w / 2, h / 2
        def score(m):
            ys, xs = np.nonzero(m)
            return m.sum() / (1 + ((xs.mean() - cx) ** 2 + (ys.mean() - cy) ** 2) ** 0.5)
        return max(cars, key=score)
    return max(cars, key=lambda m: m.sum())


def preview(cars, src_im, path):
    small = src_im.copy()
    small.thumbnail((640, 640))
    tiles = []
    for i, m in enumerate(cars):
        overlay = Image.fromarray((m * 255).astype("uint8")).resize(small.size)
        tile = Image.composite(small, Image.new("RGB", small.size, (40, 40, 40)), overlay)
        ImageDraw.Draw(tile).text((6, 4), f"{i}  area {m.mean():.2f}", fill=(255, 255, 0))
        tiles.append(tile)
    sheet = Image.new("RGB", (len(tiles) * (small.width + 6), small.height), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * (small.width + 6), 0))
    sheet.save(path, quality=85)


def main(server, out_dir, src, key, result_dir, pick="largest", plates="blur", subject="car"):
    for old in glob.glob(os.path.join(out_dir, f"mask_{key}_*.png")):
        os.remove(old)
    run(server, src, key, subject)
    im = Image.open(src).convert("RGB")
    cars = [m for m in masks(out_dir, key, "car") if m.any()]
    if not cars:
        raise RuntimeError(f"{key}: no car found")
    os.makedirs(result_dir, exist_ok=True)
    preview(cars, im, os.path.join(result_dir, f"{key}_masks.jpg"))
    car = choose(cars, im.size, pick)
    plates = masks(out_dir, key, "plate") if plates == "blur" else []
    if plates and plates[0].any():
        plate = Image.fromarray((plates[0] * 255).astype("uint8")).filter(ImageFilter.MaxFilter(15))
        im = Image.composite(im.filter(ImageFilter.GaussianBlur(18)), im, plate)
        print(f"{key}: plate blurred ({plates[0].mean():.4f} of frame)")
    alpha = Image.fromarray((car * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.composite(im, Image.new("RGB", im.size, GREY), alpha)
    ys, xs = np.nonzero(car)
    pad = 60
    box = (max(0, xs.min() - pad), max(0, ys.min() - pad), min(im.width, xs.max() + pad), min(im.height, ys.max() + pad))
    out.crop(box).save(os.path.join(result_dir, f"{key}.png"))
    print(f"{key}: {len(cars)} car masks, picked {pick}, crop {box}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main(*sys.argv[1:])
