"""High-frequency noise in a flat sky region: std of (image - Gaussian blur), on grey levels.
Higher = more speckle. Prints one line per image."""

import glob
import sys

import numpy as np
from PIL import Image, ImageFilter


def sky_noise(path, box):
    grey = Image.open(path).convert("L").crop(box)
    detail = np.asarray(grey, dtype=np.float32) - np.asarray(grey.filter(ImageFilter.GaussianBlur(3)), dtype=np.float32)
    return float(detail.std())


def main(box_text, *patterns):
    box = tuple(int(v) for v in box_text.split(","))
    for pattern in patterns:
        for path in sorted(glob.glob(pattern)):
            print(f"{sky_noise(path, box):6.2f}  {path.replace(chr(92), '/').rsplit('/', 1)[-1]}")


if __name__ == "__main__":
    main(*sys.argv[1:])
