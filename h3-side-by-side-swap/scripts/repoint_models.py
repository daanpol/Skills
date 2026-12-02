"""Copy an upstream UI workflow with its loader file names re-pointed to files at the top of each models folder.

  repoint_models.py <map> <upstream.json> <out.json>

The upstream workflows load models from subfolders (`minimax_h3/…`, `Minimax_h3/turbo/fl2va/…`). If your files sit
at the top of `diffusion_models`, `loras`, `text_encoders` and `vae` under the names Comfy-Org uses, this writes a copy
whose loaders name those files. <map> is one of the keys of MAPS; edit a map if your names differ. Only exact string
values are replaced (widget values in nodes and subgraphs); notes that merely mention a name stay as they are. The
upstream file is never changed.
"""

import json
import sys

A_FL2VA = {  # method A as published: FL2VA + Pika Flex FL2VA (Comfy-Org copy of the same adapter)
    "minimax_h3/minimax_h3_fl2va_pruned_int8_convrot.safetensors": "minimax_h3_fl2va_pruned_int8_convrot.safetensors",
    "Minimax_h3/turbo/fl2va/pika_h3_flex_fl2va_comfy_bf16.safetensors": "pika_h3_flex_fl2va_v1_bf16.safetensors",
    "minimax_h3/qwen3vl_32b_minimax_h3_int8_convrot.safetensors": "qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
    "Minimax_h3/minimax_h3_video_vae_int8_convrot.safetensors": "minimax_h3_video_vae_int8_convrot.safetensors",
    "Minimax_h3/minimax_h3_audio_vae_fp32.safetensors": "minimax_h3_audio_vae_fp32.safetensors",
}
A_REF2VA = {  # method A on Ref2VA + Pika Flex Ref2VA, the author's stated alternative
    **A_FL2VA,
    "minimax_h3/minimax_h3_fl2va_pruned_int8_convrot.safetensors": "minimax_h3_ref2va_pruned_int8_convrot.safetensors",
    "Minimax_h3/turbo/fl2va/pika_h3_flex_fl2va_comfy_bf16.safetensors": "pika_h3_flex_ref2va_v1_bf16.safetensors",
}
MAPS = {"a": A_FL2VA, "a-ref2va": A_REF2VA}


def repoint(obj, mapping):
    """Return (copy of obj with every string equal to a mapping key replaced, number of replacements)."""
    if isinstance(obj, str):
        return (mapping[obj], 1) if obj in mapping else (obj, 0)
    if isinstance(obj, list):
        parts = [repoint(x, mapping) for x in obj]
        return [p[0] for p in parts], sum(p[1] for p in parts)
    if isinstance(obj, dict):
        parts = {k: repoint(v, mapping) for k, v in obj.items()}
        return {k: p[0] for k, p in parts.items()}, sum(p[1] for p in parts.values())
    return obj, 0


def main(map_name, src, dst):
    with open(src, encoding="utf-8") as f:
        workflow = json.load(f)
    copy, count = repoint(workflow, MAPS[map_name])
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(copy, f, ensure_ascii=False, indent=1)
    print(f"{dst}: {count} names re-pointed ({map_name})")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main(*sys.argv[1:])
