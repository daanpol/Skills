"""Behaviour of run_piece.piece_prompt: one ENDLESS API prompt becomes the prompt for a given piece."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from run_piece import Piece, job, parse_args, piece_prompt, console_since, log_size, CONSOLE_KEYS  # noqa: E402


def template():
    return {
        "1": {"class_type": "H3ClownShotCounter", "inputs": {"shot_number": 1, "shot_counter": "increment",
                                                            "use_classic_counter": True, "latent_prefix": "h3_side_by_side/clip"}},
        "2": {"class_type": "PrimitiveInt", "inputs": {"value": 192}},
        "3": {"class_type": "PrimitiveString", "inputs": {"value": "h3_side_by_side"}},
        "4": {"class_type": "VHS_LoadVideo", "inputs": {"video": "src.mp4", "skip_first_frames": ["5", 1]}},
        "7": {"class_type": "LoadImage", "inputs": {"image": "stills1.png"}},
        "8": {"class_type": "PrimitiveStringMultiline", "inputs": {"value": "piece 1 prompt"}},
        "9": {"class_type": "RandomNoise", "inputs": {"noise_seed": 1}},
        "61:44": {"class_type": "VAEDecode", "inputs": {}},
        "61:48": {"class_type": "SaveVideo", "inputs": {"filename_prefix": "video/h3_side_by_side/piece"}},
    }


PIECE2 = Piece(number=2, frames=209, start=170, stills="stills2.png", prompt="piece 2 prompt", seed=7, chain="chainA")


def test_piece_settings_reach_their_nodes():
    p = piece_prompt(template(), PIECE2)
    assert p["1"]["inputs"]["shot_number"] == 2
    assert p["1"]["inputs"]["shot_counter"] == "fixed"
    assert p["1"]["inputs"]["latent_prefix"] == "chainA/clip"
    assert p["2"]["inputs"]["value"] == 209
    assert p["3"]["inputs"]["value"] == "chainA"
    assert p["4"]["inputs"]["skip_first_frames"] == 170
    assert p["7"]["inputs"]["image"] == "stills2.png"
    assert p["8"]["inputs"]["value"] == "piece 2 prompt"
    assert p["9"]["inputs"]["noise_seed"] == 7
    assert p["61:48"]["inputs"]["filename_prefix"] == "video/chainA/piece"


def test_full_canvas_is_saved_beside_the_crop():
    p = piece_prompt(template(), PIECE2)
    saves = [n for n in p.values() if n["class_type"] == "SaveVideo"]
    prefixes = sorted(s["inputs"]["filename_prefix"] for s in saves)
    assert prefixes == ["video/chainA/full_canvas_02", "video/chainA/piece"]
    full = next(n for n in p.values() if n["class_type"] == "CreateVideo")
    assert full["inputs"]["images"] == ["61:44", 0]


def test_template_is_not_changed():
    t = template()
    piece_prompt(t, PIECE2)
    assert t == template()


def test_no_stills_drops_picture_2():
    t = template()
    t["31"] = {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": {"ref_images.ref_image_0": ["6", 0],
                                                                    "ref_images.ref_image_1": ["7", 0]}}
    p = piece_prompt(t, Piece(number=1, frames=192, start=0, stills=None, prompt="x", seed=1))
    assert "7" not in p
    assert "ref_images.ref_image_1" not in p["31"]["inputs"]


def test_as_is_queues_the_api_json_unchanged():
    a = parse_args(["methodB_api.json", "--as-is", "--results", "runs.jsonl"])
    prompt, piece = job(a, template())
    assert prompt == template()
    assert piece is None


def test_piece_is_required_without_as_is():
    with pytest.raises(SystemExit):
        parse_args(["endless_api.json", "--results", "runs.jsonl"])


def test_piece_mode_still_sets_the_piece():
    a = parse_args(["endless_api.json", "--piece", "2", "--frames", "209", "--start", "170", "--stills", "s2.png",
                    "--seed", "7", "--chain", "chainA", "--results", "runs.jsonl"])
    prompt, piece = job(a, template())
    assert prompt["1"]["inputs"]["shot_number"] == 2
    assert prompt["4"]["inputs"]["skip_first_frames"] == 170
    assert piece["number"] == 2 and piece["stills"] == "s2.png" and piece["prompt"] is None


def test_console_keeps_ultimate_extend_lines():
    assert "mmh3" in CONSOLE_KEYS


def test_console_lines_come_from_the_given_log(tmp_path):
    log = tmp_path / "comfy8189_auto.log"
    log.write_text("old line\n", encoding="utf-8")
    offset = log_size(str(log))
    with open(log, "a", encoding="utf-8") as f:
        f.write("[Geiru Keystone] source clip 1 loaded from chainA\nunrelated\nPrompt executed in 3.0 seconds\n")
    assert console_since(str(log), offset) == ["[Geiru Keystone] source clip 1 loaded from chainA",
                                               "Prompt executed in 3.0 seconds"]


def test_without_a_log_there_are_no_console_lines():
    assert log_size(None) == 0
    assert console_since(None, 0) == []


def test_log_is_an_optional_argument():
    assert parse_args(["api.json", "--as-is", "--results", "r.jsonl"]).log is None
    assert parse_args(["api.json", "--as-is", "--results", "r.jsonl", "--log", "c.log"]).log == "c.log"
