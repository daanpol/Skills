"""cropcmp.py <target> l t r b <files...>: same crop (fractions) from each file, side by side at native size."""
import sys
from PIL import Image, ImageDraw
target, (l, t, r, b), files = sys.argv[1], map(float, sys.argv[2:6]), sys.argv[6:]
ims = []
for f in files:
    im = Image.open(f).convert("RGB"); w, h = im.size
    c = im.crop((int(w*l), int(h*t), int(w*r), int(h*b)))
    ImageDraw.Draw(c).text((6, 4), f.replace("\\","/").rsplit("/",1)[-1], fill=(255,255,0)); ims.append(c)
out = Image.new("RGB", (sum(c.width for c in ims) + 6*len(ims), ims[0].height), "white")
x = 0
for c in ims: out.paste(c, (x, 0)); x += c.width + 6
out.save(target, quality=90); print(target, out.size)
