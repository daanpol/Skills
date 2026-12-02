"""Wikimedia Commons helper (generic User-Agent, paced requests).
  commons_find.py cats "<query>"                 -> list matching categories with file counts
  commons_find.py sheet "<Category:Name>" <dir> [limit] -> thumbnails + license list + numbered contact sheet
  commons_find.py sheet "search:<words>" <dir> [limit]  -> the same for a file search instead of a category
  commons_find.py get "<File:Name>" <dir> <name> -> download + a line in <dir>/credits.tsv
sheet keeps only free licences (CC0, public domain, CC BY, CC BY-SA) and files at least 1200 px wide.
get asks for the first standard width of 1920/1280/960/500 below the original's width: originals, and thumbnails
at a size the file can't give (or a non-standard size such as 1024), get HTTP 429 with a 10-minute block.
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "ComfyUI-reference-fetch/1.0 (personal research script)"}
OK_LICENSES = ("cc0", "public domain", "pd", "cc by", "cc-by", "cc by-sa", "cc-by-sa", "attribution")


def api(**params):
    params.update(format="json")
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers=UA)
    for attempt in range(5):
        time.sleep(1.5)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:  # 429 / transient: back off
            print("  api retry", attempt, e, file=sys.stderr)
            time.sleep(15 * (attempt + 1))
    raise RuntimeError("API kept failing")


def fetch(url, path):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
                f.write(r.read())
            time.sleep(0.4)
            return True
        except Exception as e:  # 429 or transient: back off
            print("  retry", attempt, e)
            time.sleep(5 * (attempt + 1))
    return False


def strip(html):
    import re
    return re.sub(r"<[^>]+>", "", html or "").strip()


def cats(query):
    d = api(action="query", generator="search", gsrsearch=query, gsrnamespace=14, gsrlimit=12, prop="categoryinfo")
    for page in sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        print(page.get("categoryinfo", {}).get("files", "?"), page["title"])


def file_infos(category, limit):
    common = dict(action="query", prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=320)
    if category.startswith("search:"):
        d = api(generator="search", gsrsearch=category[7:], gsrnamespace=6, gsrlimit=limit, **common)
    else:
        d = api(generator="categorymembers", gcmtitle=category, gcmtype="file", gcmlimit=limit, **common)
    pages = [p for p in d.get("query", {}).get("pages", {}).values() if "imageinfo" in p]
    return sorted(pages, key=lambda p: p["title"])


def license_of(info):
    meta = info.get("extmetadata", {})
    return strip(meta.get("LicenseShortName", {}).get("value")), strip(meta.get("Artist", {}).get("value"))[:80]


def sheet(category, out_dir, limit=60):
    os.makedirs(out_dir, exist_ok=True)
    rows, thumbs = [], []
    for i, page in enumerate(file_infos(category, int(limit))):
        info = page["imageinfo"][0]
        lic, artist = license_of(info)
        if not any(k in lic.lower() for k in OK_LICENSES) or info.get("width", 0) < 1200:
            continue
        n = len(rows)
        path = os.path.join(out_dir, f"t{n:02d}.jpg")
        if fetch(info["thumburl"], path):
            rows.append(f"{n:02d}\t{page['title']}\t{lic}\t{artist}\t{info['width']}x{info['height']}")
            thumbs.append((n, path))
    with open(os.path.join(out_dir, "list.tsv"), "w", encoding="utf-8") as f:
        f.write("\n".join(rows))
    cols, w, h = 6, 320, 220
    grid = Image.new("RGB", (cols * w, ((len(thumbs) + cols - 1) // cols) * h), "white")
    for k, (n, path) in enumerate(thumbs):
        im = Image.open(path).convert("RGB")
        im.thumbnail((w - 4, h - 18))
        grid.paste(im, ((k % cols) * w, (k // cols) * h + 16))
        ImageDraw.Draw(grid).text(((k % cols) * w + 4, (k // cols) * h + 2), str(n), fill=(200, 0, 0))
    grid.save(os.path.join(out_dir, "sheet.jpg"), quality=85)
    print(len(thumbs), "usable files ->", os.path.join(out_dir, "sheet.jpg"))


def get(title, out_dir, name):
    os.makedirs(out_dir, exist_ok=True)
    # Originals are refused to scripts (HTTP 429): ask for a standard thumbnail size smaller than the original.
    d = api(action="query", titles=title, prop="imageinfo", iiprop="size", format="json")
    width = next(iter(d["query"]["pages"].values()))["imageinfo"][0]["width"]
    size = next(s for s in (1920, 1280, 960, 500) if s < width)
    d = api(action="query", titles=title, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=size)
    info = next(iter(d["query"]["pages"].values()))["imageinfo"][0]
    lic, artist = license_of(info)
    ok = fetch(info["thumburl"], os.path.join(out_dir, name))
    line = f"{name}\t{title}\t{lic}\t{artist}\t{info['descriptionurl']}"
    if ok:
        with open(os.path.join(out_dir, "credits.tsv"), "a", encoding="utf-8") as f:
            f.write(line + "\n")
    print("ok" if ok else "FAILED", size, line)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    {"cats": cats, "sheet": sheet, "get": get}[sys.argv[1]](*sys.argv[2:])
