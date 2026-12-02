"""Grid of images: grid.py <target> <cols> <panel_width> <files...>; label = file name."""
import sys
from PIL import Image, ImageDraw
target, cols, width, files = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
panels = []
for f in files:
    im = Image.open(f).convert("RGB"); im = im.resize((width, int(im.height * width / im.width)))
    ImageDraw.Draw(im).text((6, 4), f.replace("\\", "/").rsplit("/", 1)[-1], fill=(255, 255, 0)); panels.append(im)
h = max(p.height for p in panels); rows = (len(panels) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (width + 6), rows * (h + 6)), "white")
for i, p in enumerate(panels):
    sheet.paste(p, ((i % cols) * (width + 6), (i // cols) * (h + 6)))
sheet.save(target, quality=88); print(target, sheet.size)
