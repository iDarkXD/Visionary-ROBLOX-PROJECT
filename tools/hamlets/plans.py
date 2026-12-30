"""The names of the buildings over a view from above: plans.py <town> <view.jpg> <studs across> <out.jpg>. With the usual Python and Pillow. The places are from sitios.json."""

import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

town, view, wide, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
here = os.path.dirname(os.path.abspath(__file__))
places = json.load(open(os.path.join(here, "../../previews/Pueblos_Chicos/sitios.json"), encoding="utf8"))["towns"][town]
im = Image.open(view).convert("RGB")
W, H = im.size
d = ImageDraw.Draw(im, "RGBA")
font = lambda s: ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", s)
small, big = font(round(W / 78)), font(round(W / 38))


def label(x, y, words, f):
    a, b, c, e = d.textbbox((x, y), words, font=f, anchor="mm")
    p = f.size * 0.3
    d.rounded_rectangle((a - p, b - p, c + p, e + p), p, fill=(20, 21, 24, 205))
    d.text((x, y), words, font=f, anchor="mm", fill=(240, 236, 226))


for q in places["places"]:
    x, y = q["model"]
    label(W / 2 + x * W / wide, H / 2 - y * W / wide, q["name"], small)
north = {0: "norte arriba", 270: "norte a la izquierda"}[places["turn"]]
label(W / 2, big.size, f"{town}  ·  {north}", big)
n = 50 * W / wide
d.rectangle((30, H - 34, 30 + n, H - 26), fill=(240, 236, 226, 255))
label(30 + n / 2, H - 52, "50 studs", small)
im.save(out, quality=88)
