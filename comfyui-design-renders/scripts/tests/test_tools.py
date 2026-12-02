"""Offline tests for the helper tools: SAM cut-out, Wikimedia Commons fetcher, sky-noise measure, grid and crop sheets.
The ComfyUI server and the Commons API are replaced by fakes; nothing goes over the network."""

import contextlib
import io
import json
import os
import runpy
import sys
import tempfile
import types
import unittest
import urllib.parse
from unittest import mock

import numpy as np
from PIL import Image

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPTS)

import commons_find  # noqa: E402
import sam_cut  # noqa: E402
import sky_noise  # noqa: E402

NO_WAIT = types.SimpleNamespace(sleep=lambda seconds: None)


def quiet(fn, *args, **kw):
    """Run fn and return (result, printed text)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        return fn(*args, **kw), out.getvalue()


def save_mask(path, size, box):
    m = np.zeros((size[1], size[0]), dtype="uint8")
    left, top, right, bottom = box
    m[top:bottom, left:right] = 255
    Image.fromarray(m).save(path)


class Reply:
    def __init__(self, body):
        self.body = body

    def json(self):
        return self.body


class FakeSam:
    """Stands in for ComfyUI: the upload, /prompt (writes the masks SAM 3 would) and /history."""

    def __init__(self, out_dir, cars, plate=None, status="success", finishes=True):
        self.out_dir, self.cars, self.plate, self.status, self.finishes = out_dir, cars, plate, status, finishes
        self.graph = None

    def post(self, url, files=None, data=None, json=None):
        if url.endswith("/upload/image"):
            return Reply({"name": files["image"][0]})
        self.graph = json["prompt"]
        key = self.graph["6"]["inputs"]["filename_prefix"][len("mask_"):-len("_car")]
        for i, box in enumerate(self.cars):
            save_mask(os.path.join(self.out_dir, f"mask_{key}_car_{i + 1:05d}_.png"), (200, 100), box)
        if self.plate:
            save_mask(os.path.join(self.out_dir, f"mask_{key}_plate_00001_.png"), (200, 100), self.plate)
        return Reply({"prompt_id": "p1"})

    def get(self, url):
        return Reply({"p1": {"status": {"status_str": self.status}}} if self.finishes else {})


class SamCut(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.out_dir = os.path.join(self.tmp, "server_out")
        self.result = os.path.join(self.tmp, "cut")
        os.makedirs(self.out_dir)
        self.src = os.path.join(self.tmp, "photo.png")
        rng = np.random.default_rng(1)
        Image.fromarray(rng.integers(0, 255, (100, 200, 3), dtype="uint8")).save(self.src)
        self.saved = sam_cut.requests, sam_cut.time
        sam_cut.time = NO_WAIT

    def tearDown(self):
        sam_cut.requests, sam_cut.time = self.saved

    def run_main(self, fake, *args):
        sam_cut.requests = fake
        return quiet(sam_cut.main, "http://fake", self.out_dir, self.src, "car1", self.result, *args)

    def test_largest_car_is_cut_out_on_grey_with_the_plate_blurred(self):
        fake = FakeSam(self.out_dir, cars=[(70, 30, 130, 70), (0, 0, 10, 10)], plate=(90, 55, 110, 65))
        _, printed = self.run_main(fake)
        self.assertIn("car1: plate blurred", printed)
        out = Image.open(os.path.join(self.result, "car1.png"))
        self.assertEqual(out.size, (179, 100))  # car columns 70-129, rows 30-69, plus 60 px, clipped to the photo
        self.assertEqual(out.getpixel((2, 2)), sam_cut.GREY)
        self.assertTrue(os.path.exists(os.path.join(self.result, "car1_masks.jpg")))
        self.assertEqual(fake.graph["3"]["inputs"]["text"], "car")
        self.assertTrue(fake.graph["4"]["inputs"]["individual_masks"])

    def test_keep_leaves_plates_alone_and_the_subject_is_the_text_prompt(self):
        fake = FakeSam(self.out_dir, cars=[(70, 30, 130, 70)], plate=(90, 55, 110, 65))
        _, printed = self.run_main(fake, "largest", "keep", "aircraft")
        self.assertNotIn("plate blurred", printed)
        self.assertEqual(fake.graph["3"]["inputs"]["text"], "aircraft")

    def test_old_masks_of_the_same_key_are_removed_first(self):
        stale = os.path.join(self.out_dir, "mask_car1_car_00099_.png")
        save_mask(stale, (200, 100), (0, 0, 200, 100))
        self.run_main(FakeSam(self.out_dir, cars=[(70, 30, 130, 70)]))
        self.assertFalse(os.path.exists(stale))

    def test_no_car_found_is_an_error(self):
        with self.assertRaises(RuntimeError):
            self.run_main(FakeSam(self.out_dir, cars=[(0, 0, 0, 0)]))

    def test_a_failed_or_endless_run_is_reported(self):
        with self.assertRaises(RuntimeError):
            self.run_main(FakeSam(self.out_dir, cars=[], status="error"))
        with self.assertRaises(TimeoutError):
            self.run_main(FakeSam(self.out_dir, cars=[], finishes=False))


class ChoosingAMask(unittest.TestCase):
    def masks(self):
        big = np.zeros((100, 200), bool)
        big[0:60, 0:80] = True       # bigger, in the corner
        centred = np.zeros((100, 200), bool)
        centred[40:60, 90:110] = True
        return [big, centred]

    def test_largest_center_and_index(self):
        big, centred = self.masks()
        self.assertIs(sam_cut.choose([big, centred], (200, 100), "largest"), big)
        self.assertIs(sam_cut.choose([big, centred], (200, 100), "center"), centred)
        self.assertIs(sam_cut.choose([big, centred], (200, 100), "1"), centred)


def api_response(params):
    """Answers like the Commons API for the calls commons_find makes."""
    if params.get("generator") == "search" and params.get("gsrnamespace") == "14":
        return {"query": {"pages": {"2": {"index": 2, "title": "Category:B", "categoryinfo": {"files": 5}},
                                    "1": {"index": 1, "title": "Category:A"}}}}
    if params.get("iiprop") == "size":
        return {"query": {"pages": {"7": {"imageinfo": [{"width": 1500}]}}}}
    if "titles" in params:
        return {"query": {"pages": {"7": {"imageinfo": [image_info("CC BY-SA 4.0", 1500)]}}}}
    pages = {"1": {"title": "File:b.jpg", "imageinfo": [image_info("CC BY-SA 4.0", 2000)]},
             "2": {"title": "File:a.jpg", "imageinfo": [image_info("All rights reserved", 4000)]},
             "3": {"title": "File:c.jpg", "imageinfo": [image_info("CC0", 800)]},
             "4": {"title": "File:no_info.jpg"}}
    return {"query": {"pages": pages}}


def image_info(licence, width):
    return {"width": width, "height": width // 2, "thumburl": "https://upload.example/thumb.jpg",
            "descriptionurl": "https://commons.example/File", "extmetadata": {
                "LicenseShortName": {"value": licence}, "Artist": {"value": "<a href='x'>Some Author</a>"}}}


def jpeg_bytes():
    buf = io.BytesIO()
    Image.new("RGB", (64, 32), (10, 120, 200)).save(buf, "JPEG")
    return buf.getvalue()


class FakeCommons:
    """urlopen stand-in: API URLs get JSON, other URLs an image; the first `failures` calls raise."""

    def __init__(self, failures=0):
        self.failures, self.calls = failures, []

    def __call__(self, req, timeout=None):
        self.calls.append(req.full_url)
        if self.failures:
            self.failures -= 1
            raise OSError("HTTP Error 429")
        if req.full_url.startswith(commons_find.API):
            query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(req.full_url).query))
            return io.BytesIO(json.dumps(api_response(query)).encode())
        return io.BytesIO(jpeg_bytes())


class Commons(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.patches = [mock.patch.object(commons_find, "time", NO_WAIT)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def using(self, fake):
        p = mock.patch.object(commons_find.urllib.request, "urlopen", fake)
        p.start()
        self.patches.append(p)
        return fake

    def test_api_backs_off_and_retries_then_gives_up(self):
        fake = self.using(FakeCommons(failures=1))
        result, printed = quiet(commons_find.api, action="query", titles="File:x.jpg", iiprop="size")
        self.assertEqual(result["query"]["pages"]["7"]["imageinfo"][0]["width"], 1500)
        self.assertIn("api retry 0", printed)
        self.assertIn("format=json", fake.calls[0])
        fake.failures = 5
        with self.assertRaises(RuntimeError):
            quiet(commons_find.api, action="query")

    def test_a_generic_user_agent_is_sent(self):
        seen = []
        self.using(lambda req, timeout=None: seen.append(req.get_header("User-agent")) or io.BytesIO(b"{}"))
        quiet(commons_find.api, action="query")
        self.assertEqual(seen, [commons_find.UA["User-Agent"]])

    def test_fetch_retries_and_reports_failure(self):
        path = os.path.join(self.tmp, "x.jpg")
        self.using(FakeCommons(failures=1))
        self.assertTrue(quiet(commons_find.fetch, "https://upload.example/x.jpg", path)[0])
        self.assertTrue(os.path.getsize(path) > 0)
        self.using(FakeCommons(failures=4))
        self.assertFalse(quiet(commons_find.fetch, "https://upload.example/x.jpg", path)[0])

    def test_categories_are_listed_in_search_order(self):
        self.using(FakeCommons())
        _, printed = quiet(commons_find.cats, "jaguar xj13")
        self.assertEqual(printed.splitlines(), ["? Category:A", "5 Category:B"])

    def test_category_and_search_listings(self):
        fake = self.using(FakeCommons())
        pages = quiet(commons_find.file_infos, "Category:Jaguar XJ13", 60)[0]
        self.assertEqual([p["title"] for p in pages], ["File:a.jpg", "File:b.jpg", "File:c.jpg"])
        self.assertIn("gcmtitle=Category%3AJaguar+XJ13", fake.calls[-1])
        quiet(commons_find.file_infos, "search:jaguar xj13", 60)
        self.assertIn("gsrsearch=jaguar+xj13", fake.calls[-1])

    def test_sheet_keeps_free_licences_at_1200_px_and_up(self):
        self.using(FakeCommons())
        quiet(commons_find.sheet, "Category:X", self.tmp)
        with open(os.path.join(self.tmp, "list.tsv"), encoding="utf-8") as f:
            rows = f.read().splitlines()
        self.assertEqual(rows, ["00\tFile:b.jpg\tCC BY-SA 4.0\tSome Author\t2000x1000"])
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "sheet.jpg")))

    def test_get_asks_for_a_standard_width_below_the_original_and_writes_credits(self):
        fake = self.using(FakeCommons())
        _, printed = quiet(commons_find.get, "File:XJ13.jpg", self.tmp, "xj13_front.jpg")
        self.assertIn("iiurlwidth=1280", fake.calls[1])
        self.assertTrue(printed.startswith("ok 1280"))
        with open(os.path.join(self.tmp, "credits.tsv"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "xj13_front.jpg\tFile:XJ13.jpg\tCC BY-SA 4.0\tSome Author\t"
                                       "https://commons.example/File\n")

    def test_a_failed_download_writes_no_credit(self):
        self.using(FakeCommons())
        with mock.patch.object(commons_find, "fetch", lambda url, path: False):
            _, printed = quiet(commons_find.get, "File:XJ13.jpg", self.tmp, "x.jpg")
        self.assertTrue(printed.startswith("FAILED"))
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "credits.tsv")))


class SkyNoise(unittest.TestCase):
    def test_flat_is_zero_and_speckle_is_more(self):
        tmp = tempfile.mkdtemp()
        flat, speckle = os.path.join(tmp, "a_flat.png"), os.path.join(tmp, "b_speckle.png")
        Image.new("L", (64, 64), 128).save(flat)
        Image.fromarray(np.random.default_rng(2).integers(0, 255, (64, 64), dtype="uint8")).save(speckle)
        self.assertEqual(sky_noise.sky_noise(flat, (0, 0, 64, 64)), 0.0)
        _, printed = quiet(sky_noise.main, "0,0,64,64", os.path.join(tmp, "*.png"))
        lines = printed.splitlines()
        self.assertTrue(lines[0].endswith("a_flat.png") and lines[1].endswith("b_speckle.png"))
        self.assertGreater(float(lines[1].split()[0]), float(lines[0].split()[0]))


class Sheets(unittest.TestCase):
    """grid.py and cropcmp.py are plain command-line scripts: run them as the shell would."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.files = []
        for i, colour in enumerate(((255, 0, 0), (0, 255, 0), (0, 0, 255))):
            self.files.append(os.path.join(self.tmp, f"img{i}.png"))
            Image.new("RGB", (400, 200), colour).save(self.files[-1])

    def run_script(self, name, *args):
        with mock.patch.object(sys, "argv", [name, *args]):
            quiet(runpy.run_path, os.path.join(SCRIPTS, name), run_name="__main__")

    def test_grid_lays_out_labelled_panels(self):
        target = os.path.join(self.tmp, "sheet.jpg")
        self.run_script("grid.py", target, "2", "100", *self.files)
        self.assertEqual(Image.open(target).size, (2 * 106, 2 * 56))

    def test_cropcmp_puts_the_same_crop_side_by_side(self):
        target = os.path.join(self.tmp, "crops.jpg")
        self.run_script("cropcmp.py", target, "0", "0", "0.5", "0.5", *self.files)
        self.assertEqual(Image.open(target).size, (3 * 200 + 3 * 6, 100))


if __name__ == "__main__":
    unittest.main()
