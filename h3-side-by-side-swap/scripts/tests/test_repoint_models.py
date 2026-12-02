"""Behaviour of repoint_models: upstream loader names in a UI workflow become the names of top-level model files."""

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from repoint_models import repoint  # noqa: E402

UPSTREAM = "minimax_h3/minimax_h3_fl2va_pruned_int8_convrot.safetensors"
TOP_LEVEL = "minimax_h3_fl2va_pruned_int8_convrot.safetensors"


def workflow():
    loader = {"id": 10, "type": "UNETLoader", "widgets_values": [UPSTREAM, "default"]}
    note = {"id": 49, "type": "MarkdownNote", "widgets_values": ["uses " + UPSTREAM]}
    return {"nodes": [note], "definitions": {"subgraphs": [{"nodes": [loader]}]}}


def test_loader_in_a_subgraph_gets_the_top_level_name():
    out, count = repoint(workflow(), {UPSTREAM: TOP_LEVEL})
    assert out["definitions"]["subgraphs"][0]["nodes"][0]["widgets_values"] == [TOP_LEVEL, "default"]
    assert count == 1


def test_text_that_only_mentions_the_name_is_left_alone():
    out, _ = repoint(workflow(), {UPSTREAM: TOP_LEVEL})
    assert out["nodes"][0]["widgets_values"] == ["uses " + UPSTREAM]


def test_input_is_not_changed():
    original = workflow()
    repoint(original, {UPSTREAM: TOP_LEVEL})
    assert original == workflow()


def test_cli_writes_the_copy_and_reports_the_count(tmp_path):
    src, dst = tmp_path / "in.json", tmp_path / "out.json"
    src.write_text(json.dumps(workflow()), encoding="utf-8")
    script = os.path.join(os.path.dirname(__file__), "..", "repoint_models.py")
    run = subprocess.run([sys.executable, script, "a", str(src), str(dst)], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert "1 names" in run.stdout
    assert TOP_LEVEL in dst.read_text(encoding="utf-8")
