"""Draws the plan of the power plant: draw_plan.py <picture.jpg> [ground.npz]. The ground is a survey of MapGround (h, every 20 studs)."""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import plan

S = 1.0  # Pixels of a stud, before the panel of the names.
X0, Y0, X1, Y1 = -1000, -990, 950, 880
W, H, PANEL = int((X1 - X0) * S), int((Y1 - Y0) * S), 640
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
font = lambda size, bold=True: ImageFont.truetype(FONT % ("-Bold" if bold else ""), size)
at = lambda x, y: ((x - X0) * S, (Y1 - y) * S)
box = lambda r: (*at(r[0], r[3]), *at(r[2], r[1]))

image = Image.new("RGB", (W, H), (92, 88, 66))
if len(sys.argv) > 2:
    h = np.nan_to_num(np.load(sys.argv[2])["h"])  # Rows from the north, columns from the west, 1500 and 2000 studs away.
    i0, i1 = (1500 - Y1) / 20, (1500 - Y0) / 20
    j0, j1 = (X0 + 2000) / 20, (X1 + 2000) / 20
    big = Image.fromarray(h.astype(np.float32)).resize((W, H), Image.BICUBIC, box=(j0, i0, j1, i1))
    z = np.asarray(big)
    dy, dx = np.gradient(z)
    light = np.clip(1 + (-dx - dy) * 0.55, 0.55, 1.4)[..., None]
    t = np.clip(z / 160, 0, 1)[..., None]
    base = np.array([96, 92, 64]) * (1 - t) + np.array([112, 104, 96]) * t
    image = Image.fromarray(np.clip(base * light, 0, 255).astype(np.uint8))

over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(over)
x, y, r = plan.LAKE
d.ellipse(box((x - r, y - r * 0.82, x + r, y + r * 0.82)), fill=(92, 150, 30, 235))
d.line([at(*p) for p in plan.CANAL], fill=(92, 150, 30, 235), width=34, joint="curve")
d.line([at(-1000, -530), at(-466, -532), at(-47, -482), at(373, -457), at(950, -640)], fill=(150, 134, 100, 200), width=22, joint="curve")
d.rectangle(box(plan.FENCE), fill=(120, 118, 108, 90))
image.paste(over, (0, 0), over)
over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(over)
bx, by = plan.BLAST
for reach, color in zip(reversed(plan.DAMAGE), ((230, 170, 40, 34), (235, 110, 30, 50), (190, 30, 20, 90))):
    d.ellipse(box((bx - reach, by - reach, bx + reach, by + reach)), fill=color, outline=(*color[:3], 200), width=2)
mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(mask).rectangle(box(plan.FENCE), fill=255)
image.paste(over, (0, 0), Image.composite(over.getchannel("A"), Image.new("L", (W, H), 0), mask))

d = ImageDraw.Draw(image)
for road in plan.ROADS:
    d.line([at(*p) for p in road], fill=(58, 58, 60), width=plan.ROAD, joint="curve")
    d.line([at(*p) for p in road], fill=(196, 170, 70), width=2)


def fence(r, color, gap):
    x0, y0, x1, y1 = box(r)
    d.rectangle((x0, y0, x1, y1), outline=color, width=4)
    for i in range(int((x1 - x0) / gap) + 1):
        for v in (y0, y1):
            d.ellipse((x0 + i * gap - 4, v - 4, x0 + i * gap + 4, v + 4), fill=color)
    for i in range(int((y1 - y0) / gap) + 1):
        for v in (x0, x1):
            d.ellipse((v - 4, y0 + i * gap - 4, v + 4, y0 + i * gap + 4), fill=color)


fence(plan.FENCE, (235, 235, 228), 50)
fence(plan.EXCLUSION, (240, 190, 40), 40)
for x, y in (*plan.GATES.values(), *plan.OPENINGS, plan.WASH_GATE):
    a, b = at(x, y)
    d.rectangle((a - 20, b - 20, a + 20, b + 20), fill=(58, 58, 60), outline=(255, 255, 255), width=3)

COLOR = {"ok": (112, 158, 176), "hit": (206, 160, 84), "ruin": (176, 72, 54)}
(ax, ay), (cx, cy), _ = plan.BRIDGE
d.rectangle(box((ax, ay - 9, cx, ay + 9)), fill=COLOR["ok"], outline=(20, 20, 20), width=2)
for key, (number, name, x, y, w, l, tall, state) in plan.BUILDINGS.items():
    r = box((x - w / 2, y - l / 2, x + w / 2, y + l / 2))
    fill = COLOR[state]
    if key.startswith("tower") or key == "stack":
        d.ellipse(r, fill=fill, outline=(20, 20, 20), width=3)
        if key.startswith("tower"):
            k = 0.29
            d.ellipse(box((x - w * k, y - l * k, x + w * k, y + l * k)), fill=(60, 60, 62), outline=(20, 20, 20), width=2)
    elif tall:
        d.rectangle(r, fill=fill, outline=(20, 20, 20), width=3)
    else:
        d.rectangle(r, fill=(74, 74, 78) if state == "ok" else (120, 48, 40), outline=fill, width=4)
        if state == "ok":
            for i in range(1, int(w / 14)):
                for v in (r[1] + 6, r[3] - 34):
                    d.line((r[0] + i * 14, v, r[0] + i * 14, v + 28), fill=(220, 220, 214), width=1)
    text = str(number)
    f = font(34 if w > 30 else 24)
    a, b = at(x, y)
    if key == "stack":
        a += 34
    d.text((a, b), text, font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(20, 20, 20), anchor="mm")
label = lambda x, y, text, size=20: d.text(at(x, y), text, font=font(size), fill=(255, 255, 255), stroke_width=3, stroke_fill=(20, 20, 20), anchor="mm")
label(70, -790, "Lago tóxico (ya existe)")
label(-700, -565, "Camino a la base militar")
label(730, -520, "Camino al pueblo")
label(340, -446, "Entrada")
label(-880, -165, "Servicio", 17)
label(-885, 400, "Hueco en la cerca", 17)
label(-90, -235, "Puesto de control", 17)
label(-600, 672, "Zona de exclusión")

sheet = Image.new("RGB", (W + PANEL, H), (24, 26, 28))
sheet.paste(image, (0, 0))
d = ImageDraw.Draw(sheet)
x, y = W + 34, 40
d.text((x, y), "Central nuclear", font=font(44), fill=(255, 255, 255))
fw, fd = plan.FENCE[2] - plan.FENCE[0], plan.FENCE[3] - plan.FENCE[1]
d.text((x, y + 60), f"{fw} x {fd} studs dentro de la cerca", font=font(24, False), fill=(200, 204, 206))
y += 120
for number, name, _, _, w, l, tall, state in plan.BUILDINGS.values():
    d.rounded_rectangle((x, y, x + 46, y + 36), 6, fill=COLOR[state])
    d.text((x + 23, y + 18), str(number), font=font(22), fill=(255, 255, 255), stroke_width=2, stroke_fill=(20, 20, 20), anchor="mm")
    words, line = name.split(), ""
    lines = []
    for word in words:
        if d.textlength(line + " " + word, font=font(22, False)) > PANEL - 130:
            lines.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    for text in [*lines, line]:
        d.text((x + 60, y + 4), text, font=font(22, False), fill=(236, 238, 238))
        y += 28
    y += 22
y += 14
for color, text in ((COLOR["ok"], "En pie"), (COLOR["hit"], "Dañado"), (COLOR["ruin"], "En ruinas"), ((235, 235, 228), "Cerca doble con torres"), ((240, 190, 40), "Cerca de la zona de exclusión")):
    d.rectangle((x, y + 4, x + 46, y + 24), fill=color)
    d.text((x + 60, y), text, font=font(22, False), fill=(236, 238, 238))
    y += 40
d.text((x, y + 6), "Círculos: daño de la explosión, de más a menos", font=font(20, False), fill=(200, 204, 206))
d.line((x, H - 90, x + 200, H - 90), fill=(255, 255, 255), width=5)
d.text((x, H - 78), "200 studs", font=font(22, False), fill=(255, 255, 255))
d.polygon([(x + 400, H - 130), (x + 380, H - 70), (x + 420, H - 70)], fill=(255, 255, 255))
d.text((x + 400, H - 48), "Norte", font=font(22), fill=(255, 255, 255), anchor="mm")
sheet.save(sys.argv[1], quality=90)
print(sheet.size)
