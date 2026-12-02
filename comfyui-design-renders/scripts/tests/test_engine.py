"""Offline tests for the render engine: no ComfyUI server is needed.

Run from the skill folder with any Python that has pytest, requests, numpy, pillow and psutil, e.g.
  uv run --no-project --with pytest --with requests --with numpy --with pillow --with psutil python -m pytest scripts/tests -q
The original setup also had golden tests against its own render files (the accepted XJ13 x P3 view jobs and an
older H3-only template); those files are not shipped, so the view prompts are pinned as text here instead.
"""

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
sys.path.insert(0, SCRIPTS)

import comfy_server  # noqa: E402
import two_pass  # noqa: E402
import view_jobs  # noqa: E402
from render_jobs import build  # noqa: E402

TEMPLATE = os.path.join(os.path.dirname(SCRIPTS), "assets", "h3_krea_api.json")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class ServerProcessMatch(unittest.TestCase):
    def test_headless_server_on_its_port_matches(self):
        cmd = ["C:\\venv\\python.exe", "-s", "ComfyUI\\main.py", "--port", "8189", "--output-directory", "x"]
        self.assertTrue(comfy_server.is_server_cmdline(cmd, 8189))

    def test_other_port_or_other_script_does_not_match(self):
        self.assertFalse(comfy_server.is_server_cmdline(["python.exe", "ComfyUI\\main.py", "--port", "8188"], 8189))
        self.assertFalse(comfy_server.is_server_cmdline(["python.exe", "other.py", "--port", "8189"], 8189))
        self.assertFalse(comfy_server.is_server_cmdline(["python.exe", "ComfyUI\\main.py", "--port"], 8189))
        self.assertFalse(comfy_server.is_server_cmdline(None, 8189))

    def test_desktop_port_is_never_stopped(self):
        with self.assertRaises(ValueError):
            comfy_server.stop_server(8188)

    def test_only_server_processes_on_the_port_are_picked(self):
        class Proc:
            def __init__(self, cmdline):
                self.info = {"cmdline": cmdline}
        server = Proc(["python.exe", "ComfyUI\\main.py", "--port", "8189"])
        procs = [server, Proc(["python.exe", "ComfyUI\\main.py", "--port", "8188"]), Proc(["python.exe", "x.py"])]
        self.assertEqual(comfy_server.server_processes(8189, procs), [server])

    def test_python_processes_include_this_test_run_with_its_command_line(self):
        mine = [p for p in comfy_server.python_processes() if p.pid == os.getpid()]
        self.assertEqual(len(mine), 1)
        self.assertTrue(any("pytest" in a or "unittest" in a for a in mine[0].info["cmdline"]))

    def test_stopping_a_port_without_a_server_kills_nothing(self):
        self.assertEqual(comfy_server.stop_server(65431), [])


class TwoPassFlow(unittest.TestCase):
    """Which pass runs and where its images land; the server calls are replaced by recorders."""

    def setUp(self):
        import tempfile
        self.tmp = tempfile.mkdtemp()
        self.jobs = os.path.join(self.tmp, "jobs.json")
        with open(self.jobs, "w", encoding="utf-8") as f:
            json.dump([{"stem": "a", "pictures": [], "prompt": "p", "seed": 1, "krea_prompt": "k"}], f)
        self.calls = []
        self.saved = {n: getattr(two_pass, n) for n in ("server_up", "start_server", "run_batch", "refine_all", "time")}
        two_pass.time = type("NoWait", (), {"sleep": staticmethod(lambda seconds: None)})
        two_pass.server_up = lambda server: True
        two_pass.start_server = lambda server, out: self.calls.append(("start",))
        two_pass.run_batch = lambda s, graph, jobs, out, durable: self.calls.append(("h3", durable, "43" in graph))
        two_pass.refine_all = lambda s, graph, jobs, out, durable: self.calls.append(("krea", durable))

    def tearDown(self):
        for name, fn in self.saved.items():
            setattr(two_pass, name, fn)

    def run_main(self, **kw):
        two_pass.main("http://127.0.0.1:1", TEMPLATE, self.jobs, self.tmp, os.path.join(self.tmp, "out"), **kw)

    def test_default_runs_h3_into_stage1_then_krea_into_the_output(self):
        self.run_main()
        out = os.path.join(self.tmp, "out")
        self.assertEqual(self.calls, [("h3", os.path.join(out, "stage1"), False), ("krea", out)])

    def test_h3_only_writes_finals_straight_to_the_output(self):
        self.run_main(h3_only=True)
        self.assertEqual(self.calls, [("h3", os.path.join(self.tmp, "out"), False)])

    def test_a_new_server_output_folder_is_created_before_the_server_starts(self):
        server_out = os.path.join(self.tmp, "server-out", "8189")
        seen = []
        two_pass.server_up = lambda server: bool(seen)
        two_pass.start_server = lambda server, out: seen.append(os.path.isdir(out))
        two_pass.main("http://127.0.0.1:1", TEMPLATE, self.jobs, server_out, os.path.join(self.tmp, "out"))
        self.assertEqual(seen, [True])

    def test_the_run_reports_jobs_without_a_final_image(self):
        out = os.path.join(self.tmp, "out")
        self.assertEqual(two_pass.main("http://127.0.0.1:1", TEMPLATE, self.jobs, self.tmp, out), ["a"])
        open(os.path.join(out, "a.png"), "w").close()
        self.assertEqual(two_pass.main("http://127.0.0.1:1", TEMPLATE, self.jobs, self.tmp, out), [])

    def server_that_dies(self, times):
        import requests
        state = {"up": False, "deaths": times}
        two_pass.server_up = lambda server: state["up"]

        def start(server, out):
            state["up"] = True
            self.calls.append(("start",))

        def flaky(s, graph, jobs, out, durable):
            if state["deaths"]:
                state["deaths"] -= 1
                state["up"] = False
                raise requests.ConnectionError()
            self.calls.append(("h3", durable, False))
        two_pass.start_server, two_pass.run_batch = start, flaky

    def test_a_dead_server_is_restarted_and_the_batch_resumed(self):
        self.server_that_dies(1)
        self.run_main(restarts="1", h3_only=True)
        self.assertEqual(self.calls, [("start",), ("start",), ("h3", os.path.join(self.tmp, "out"), False)])

    def test_it_gives_up_after_the_allowed_restarts(self):
        self.server_that_dies(2)
        with self.assertRaises(RuntimeError):
            self.run_main(restarts="1", h3_only=True)
        self.assertEqual(self.calls, [("start",), ("start",)])


class ServerStatus(unittest.TestCase):
    def test_status_reports_both_ports(self):
        import contextlib
        import io
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            comfy_server.status()
        lines = text.getvalue().splitlines()
        self.assertTrue(lines[0].startswith("http://127.0.0.1:8188: "))
        self.assertTrue(lines[1].startswith("http://127.0.0.1:8189: "))


class FreeingAServer(unittest.TestCase):
    def test_freeing_a_port_without_a_server_only_says_so(self):
        import contextlib
        import io
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            comfy_server.free_port(65431)
        self.assertEqual(text.getvalue().strip(), "http://127.0.0.1:65431: not running")


class ServerOutputFolder(unittest.TestCase):
    def test_output_folder_is_read_from_the_command_line(self):
        cmd = ["python.exe", "ComfyUI\\main.py", "--port", "8189", "--output-directory", "C:\\out\\8189"]
        self.assertEqual(comfy_server.output_dir_of(cmd), "C:\\out\\8189")
        self.assertIsNone(comfy_server.output_dir_of(["python.exe", "ComfyUI\\main.py", "--port", "8189"]))


class PickingUpResults(unittest.TestCase):
    """Results are found by prefix in a shared server folder: a stem must never pick up a longer stem's image."""

    def latest(self, names, *prefixes):
        """Empty files with these names in a new folder; the base name latest_output picks per prefix (or None)."""
        import tempfile
        from render_jobs import latest_output
        tmp = tempfile.mkdtemp()
        for name in names:
            open(os.path.join(tmp, name), "w").close()
        picked = [latest_output(tmp, prefix) for prefix in prefixes]
        return [os.path.basename(path) if path else None for path in picked]

    def test_latest_output_ignores_stems_that_extend_this_one(self):
        names = ("RJ_car_1_00001_.png", "RJ_car_1_00002_.png", "RJ_car_1_v2_00003_.png", "RJ_car_1_rear_9_00004_.png")
        self.assertEqual(self.latest(names, "RJ_car_1", "RJ_car_1_v2", "RJ_other"),
                         ["RJ_car_1_00002_.png", "RJ_car_1_v2_00003_.png", None])

    def test_a_counter_pushed_past_five_digits_is_still_found(self):
        """ComfyUI (folder_paths.get_save_image_path) counts on from 'RJ_a_418273_00001_.png' when the prefix is
        'RJ_a', so the next 'RJ_a' file is 'RJ_a_418274_.png'."""
        names = ("RJ_a_00009_.png", "RJ_a_418273_00001_.png", "RJ_a_418274_.png")
        self.assertEqual(self.latest(names, "RJ_a", "RJ_a_418273"), ["RJ_a_418274_.png", "RJ_a_418273_00001_.png"])

    def test_names_as_a_real_server_wrote_them_are_found(self):
        """File names as ComfyUI wrote them in a real two-pass batch of the original setup."""
        names = ("RJ_01_blended_wing_cargo_418273_00001_.png", "KR_01_blended_wing_cargo_418273_00001_.png")
        self.assertEqual(self.latest(names, "RJ_01_blended_wing_cargo_418273", "KR_01_blended_wing_cargo_418273"),
                         list(names))


class JsonFromPowerShell(unittest.TestCase):
    def test_job_and_card_files_with_a_byte_order_mark_load(self):
        import tempfile
        from render_jobs import load_json
        path = os.path.join(tempfile.mkdtemp(), "jobs.json")
        with open(path, "w", encoding="utf-8-sig") as f:
            json.dump([{"stem": "a"}], f)
        self.assertEqual(load_json(path), [{"stem": "a"}])


class TwoPassArguments(unittest.TestCase):
    def test_h3_only_flag_is_taken_out_of_the_positional_arguments(self):
        args, h3_only = two_pass.parse_args(["srv", "t.json", "--h3-only", "jobs.json", "out", "durable"])
        self.assertEqual(args, ["srv", "t.json", "jobs.json", "out", "durable"])
        self.assertTrue(h3_only)

    def test_without_flag_both_passes_run(self):
        args, h3_only = two_pass.parse_args(["srv", "t.json", "jobs.json", "out", "durable", "2"])
        self.assertEqual(args[-1], "2")
        self.assertFalse(h3_only)


class Graphs(unittest.TestCase):
    def setUp(self):
        self.template = load(TEMPLATE)
        self.h3, self.krea = two_pass.split(self.template)

    def job(self, n):
        return {"stem": "car_evo_1", "pictures": [f"p{i}.png" for i in range(n)], "prompt": "A car.", "seed": 7,
                "krea_prompt": "A car, refined."}

    def test_krea_half_refines_the_loaded_stage1_image_text_only(self):
        self.assertEqual(self.krea["37"]["inputs"]["pixels"], ["50", 0])
        self.assertNotIn("image1", self.krea["39"]["inputs"])
        self.assertEqual(self.krea["41"]["inputs"]["denoise"], 0.4)
        self.assertEqual(self.krea["41"]["inputs"]["scheduler"], "simple")

    def test_h3_graph_drops_unused_picture_slots(self):
        for n in range(4):
            names = [f"up{i}.png" for i in range(n)]
            p = build(self.h3, self.job(n), names)
            loaders = [k for k in ("29", "30", "31") if k in p]
            self.assertEqual(len(loaders), n)
            slots = [k for k in p["23:5"]["inputs"] if k.startswith("images.")]
            self.assertEqual(len(slots), n)
            self.assertEqual(p["23:24"]["inputs"]["value"], "A car.")
            self.assertEqual(p["9"]["inputs"]["filename_prefix"], "RJ_car_evo_1")

    def test_the_prompt_expander_is_switched_off(self):
        """The expander's texts in the shipped graph are placeholders, which is only safe while switch 23:22 is off."""
        self.assertIs(self.h3["23:22"]["inputs"]["switch"], False)
        self.assertEqual(self.h3["23:22"]["inputs"]["on_false"], ["23:24", 0])

    def test_every_job_field_of_the_shipped_graph_is_replaced_per_job(self):
        p = build(self.h3, self.job(3), ["u0.png", "u1.png", "u2.png"])
        self.assertEqual([p[k]["inputs"]["image"] for k in ("29", "30", "31")], ["u0.png", "u1.png", "u2.png"])
        self.assertEqual(p["23:24"]["inputs"]["value"], "A car.")
        self.assertEqual(p["23:7"]["inputs"]["seed"], 7)


class Resp:
    def __init__(self, body):
        self.body = body

    def json(self):
        return self.body

    def raise_for_status(self):
        pass


class FakeComfy:
    """Stands in for the ComfyUI HTTP API: uploads, /prompt (writes what each SaveImage would) and /history."""

    def __init__(self, out_dir, fail=()):
        self.out_dir, self.fail, self.prompts, self.uploads = out_dir, fail, {}, []

    def post(self, url, files=None, data=None, json=None):
        if url.endswith("/upload/image"):
            self.uploads.append(files["image"][0])
            return Resp({"name": files["image"][0]})
        pid = f"p{len(self.prompts) + 1}"
        self.prompts[pid] = json["prompt"]
        for node in json["prompt"].values():
            if node["class_type"] == "SaveImage":
                name = f"{node['inputs']['filename_prefix']}_{len(self.prompts):05d}_.png"
                with open(os.path.join(self.out_dir, name), "w") as f:
                    f.write(name)
        return Resp({"prompt_id": pid})

    def get(self, url):
        pid = url.rsplit("/", 1)[1]
        saves = [n["inputs"]["filename_prefix"] for n in self.prompts[pid].values() if n["class_type"] == "SaveImage"]
        failed = any(s.endswith("_" + stem) for s in saves for stem in self.fail)
        return Resp({pid: {"status": {"status_str": "error" if failed else "success"}}})


class BatchAgainstFakeServer(unittest.TestCase):
    """The whole two-pass run against FakeComfy: what is queued, what is copied where, what is reported."""

    def setUp(self):
        import tempfile
        import types
        import requests
        import render_jobs
        self.tmp = tempfile.mkdtemp()
        self.server_out = os.path.join(self.tmp, "server_out")
        self.durable = os.path.join(self.tmp, "renders")
        os.makedirs(self.server_out)
        pics = []
        for i in range(2):
            pics.append(os.path.join(self.tmp, f"pic{i}.png"))
            with open(pics[-1], "wb") as f:
                f.write(bytes([i]))
        self.jobs = os.path.join(self.tmp, "jobs.json")
        with open(self.jobs, "w", encoding="utf-8") as f:
            json.dump([{"stem": s, "pictures": pics, "prompt": f"H3 {s}", "seed": 3, "krea_prompt": f"Krea {s}"}
                       for s in ("a", "b")], f)
        self.modules = (render_jobs, two_pass)
        self.saved = [(m, m.requests, m.time) for m in self.modules] + [(two_pass, None, None)]
        self.saved_up = two_pass.server_up
        two_pass.server_up = lambda server: True
        self.fake_for = lambda fake: types.SimpleNamespace(post=fake.post, get=fake.get,
                                                           ConnectionError=requests.ConnectionError)
        self.no_wait = types.SimpleNamespace(sleep=lambda s: None, time=lambda: 0.0)

    def tearDown(self):
        for module, req, tm in self.saved[:2]:
            module.requests, module.time = req, tm
        two_pass.server_up = self.saved_up

    def run_with(self, fake, server_out=None, **kw):
        for module in self.modules:
            module.requests, module.time = self.fake_for(fake), self.no_wait
        return two_pass.main("http://fake", TEMPLATE, self.jobs, server_out or self.server_out, self.durable, **kw)

    def test_both_passes_copy_stage1_and_final_images(self):
        fake = FakeComfy(self.server_out)
        self.assertEqual(self.run_with(fake), [])
        for stem in ("a", "b"):
            self.assertTrue(os.path.exists(os.path.join(self.durable, "stage1", stem + ".png")))
            self.assertTrue(os.path.exists(os.path.join(self.durable, stem + ".png")))
        h3, krea = list(fake.prompts.values())[:2], list(fake.prompts.values())[2:]
        self.assertEqual([p["23:24"]["inputs"]["value"] for p in h3], ["H3 a", "H3 b"])
        self.assertEqual([p["38"]["inputs"]["value"] for p in krea], ["Krea a", "Krea b"])
        self.assertEqual(len(set(fake.uploads)), 4)  # two pictures, two stage-1 images; each uploaded once

    def test_finished_stems_are_not_queued_again(self):
        self.run_with(FakeComfy(self.server_out))
        again = FakeComfy(self.server_out)
        self.assertEqual(self.run_with(again), [])
        self.assertEqual(again.prompts, {})

    def test_a_failed_job_is_reported_and_the_rest_finish(self):
        self.assertEqual(self.run_with(FakeComfy(self.server_out, fail=("a",))), ["a"])
        self.assertTrue(os.path.exists(os.path.join(self.durable, "b.png")))

    def test_the_wrong_server_folder_is_reported_not_crashed_on(self):
        elsewhere = os.path.join(self.tmp, "elsewhere")
        os.makedirs(elsewhere)
        self.assertEqual(self.run_with(FakeComfy(self.server_out), server_out=elsewhere, h3_only=True), ["a", "b"])


class ViewJobsPinned(unittest.TestCase):
    """The exact view prompts, as the original view_jobs.py built them (the wording is the tested part)."""

    CARD = {"stem": "concept", "front": "front.png", "tail": "a short cut-off tail with four round LED rings",
            "place": "parked on wet dark asphalt in front of a raw-concrete building at blue hour",
            "top_place": "seen from high above the wet dark asphalt",
            "top_ground": "wet dark asphalt with puddle reflections",
            "top_layout": "the glass canopy in the centre, the long bonnet on the left and the rear wing on the right",
            "krea_car": "a red concept car with a black roof",
            "krea_views": {"rear": "seen from behind, its four round LED rings glowing", "top": "seen from straight above"}}

    def test_rear_job_text(self):
        (job,) = view_jobs.jobs(view_jobs.parse_card(dict(self.CARD)), ["rear"], [418273])
        self.assertEqual(job, {
            "stem": "concept_rear_418273", "pictures": ["front.png"], "seed": 418273,
            "prompt": "A realistic photograph of exactly the same car as in <Picture 1>: the same body shape, "
                      "proportions, paint, lights, wheels and every detail, unchanged. Its tail is a short cut-off "
                      "tail with four round LED rings. It stands in the same place, parked on wet dark asphalt in "
                      "front of a raw-concrete building at blue hour, and is now photographed from a different "
                      "angle. The camera stands low behind the car's left-rear corner: the whole tail faces the "
                      "viewer at an angle in the foreground on the right of the frame, the left flank runs away "
                      "toward the nose in the background on the left, and the headlights cannot be seen. Shot on a "
                      "35mm lens, crisp automotive photography. 16:9.",
            "krea_prompt": "A realistic automotive photograph of a red concept car with a black roof, seen from "
                           "behind, its four round LED rings glowing. The car is parked on wet dark asphalt in front "
                           "of a raw-concrete building at blue hour."})

    def test_top_job_text(self):
        (job,) = view_jobs.jobs(view_jobs.parse_card(dict(self.CARD)), ["top"], [902114], rear="rear.png")
        self.assertEqual(job, {
            "stem": "concept_top_902114", "pictures": ["front.png", "rear.png"], "seed": 902114,
            "prompt": "A realistic photograph of exactly the same car as in <Picture 1> and <Picture 2>: the same "
                      "body shape, proportions, paint, lights, wheels and every detail, unchanged. It stands in the "
                      "same place, seen from high above the wet dark asphalt, and is now photographed from a "
                      "different angle. The photo is a top-down plan view taken from directly above, like a drone "
                      "photo looking straight down: wet dark asphalt with puddle reflections fills the whole frame, "
                      "the car lies across the frame with its nose to the left and its tail to the right, the glass "
                      "canopy in the centre, the long bonnet on the left and the rear wing on the right, both flanks "
                      "seen as symmetrical outlines, and the tyres just showing at the four corners. Shot on a 35mm "
                      "lens, crisp automotive photography. 16:9.",
            "krea_prompt": "A realistic automotive photograph of a red concept car with a black roof, seen from "
                           "straight above. The car is seen from high above the wet dark asphalt."})


class ViewJobsRules(unittest.TestCase):
    def card(self, **extra):
        card = {"stem": "f40", "front": "front.png", "tail": "four round LED rings", "place": "on wet asphalt",
                "top_place": "seen from high above the wet asphalt", "top_ground": "wet asphalt",
                "top_layout": "the roof in the centre", "krea_car": "a red concept car",
                "krea_views": {"rear": "from behind", "side": "in profile", "top": "from above", "front": "head-on"}}
        card.update(extra)
        return view_jobs.parse_card(card)

    def check_job(self, view, texts, **fields):
        """One job for <view> (chosen rear given): its prompt holds every text, and the named fields are equal."""
        (job,) = view_jobs.jobs(self.card(), [view], [1], rear="rear.png")
        for text in texts:
            self.assertIn(text, job["prompt"])
        for key, value in fields.items():
            self.assertEqual(job[key], value)

    def test_rear_uses_only_the_front_image_and_describes_the_tail(self):
        self.check_job("rear", ["Its tail is four round LED rings.", "<Picture 1>:"], pictures=["front.png"])

    def test_front_and_top_views_do_not_describe_the_tail(self):
        for view in ("front", "top"):
            (job,) = view_jobs.jobs(self.card(), [view], [1], rear="rear.png")
            self.assertNotIn("Its tail is", job["prompt"])
            self.assertEqual(job["pictures"], ["front.png", "rear.png"])

    def test_top_view_uses_the_top_place_and_layout(self):
        self.check_job("top", ["seen from high above the wet asphalt", "wet asphalt fills the whole frame",
                               "the roof in the centre, both flanks"], stem="f40_top_1")

    def test_missing_field_is_reported_by_name(self):
        with self.assertRaises(ValueError) as e:
            view_jobs.parse_card({"stem": "x"})
        self.assertIn("front", str(e.exception))

    def test_top_fields_are_needed_only_for_a_top_view(self):
        card = {"stem": "s", "front": "f.png", "tail": "t", "place": "p", "krea_car": "k",
                "krea_views": {"rear": "r", "top": "t"}}
        self.assertEqual(len(view_jobs.jobs(view_jobs.parse_card(card), ["rear"], [1])), 1)
        with self.assertRaises(ValueError) as e:
            view_jobs.jobs(view_jobs.parse_card(card), ["top"], [1], rear="r.png")
        self.assertIn("top_layout", str(e.exception))

    def test_views_after_the_rear_need_the_chosen_rear_unless_front_only(self):
        with self.assertRaises(ValueError):
            view_jobs.jobs(self.card(), ["side"], [1])
        (job,) = view_jobs.jobs(self.card(), ["side"], [1], front_only=True)
        self.assertEqual(job["pictures"], ["front.png"])

    def test_a_card_can_replace_one_camera_text(self):
        card = self.card(camera={"side": "A flat side view of the open car."})
        (side,) = view_jobs.jobs(card, ["side"], [1], rear="rear.png")
        (rear,) = view_jobs.jobs(card, ["rear"], [1])
        self.assertIn("A flat side view of the open car.", side["prompt"])
        self.assertIn(view_jobs.VIEWS["rear"], rear["prompt"])

    def test_command_line_writes_the_job_list(self):
        import tempfile
        tmp = tempfile.mkdtemp()
        card_path, out_path = os.path.join(tmp, "card.json"), os.path.join(tmp, "jobs.json")
        with open(card_path, "w", encoding="utf-8") as f:
            json.dump(self.card(), f)
        view_jobs.main(card_path, "side,top", "5,6", out_path, "rear.png")
        got = load(out_path)
        self.assertEqual([j["stem"] for j in got], ["f40_side_5", "f40_side_6", "f40_top_5", "f40_top_6"])
        self.assertTrue(all(j["pictures"] == ["front.png", "rear.png"] for j in got))

    def test_view_without_krea_text_is_refused(self):
        card = self.card(krea_views={"rear": "from behind"})
        with self.assertRaises(ValueError):
            view_jobs.jobs(card, ["side"], [1], rear="rear.png")


if __name__ == "__main__":
    unittest.main()
