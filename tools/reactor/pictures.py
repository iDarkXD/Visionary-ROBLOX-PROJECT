"""Draws the screens, the boards and the site map of the plant in ./pictures/screens. Needs Pillow: python pictures.py

base.py puts them in the furniture that is shared with the air base, in place of those of that base.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures", "screens")
FONT = "C:/Windows/Fonts/bahnschrift.ttf"
G, A, R, B, W, D = (120, 236, 160), (250, 196, 84), (255, 122, 96), (134, 204, 255), (236, 240, 226), (40, 74, 80)
S = 512, 320


def font(size, name=FONT):
    return ImageFont.truetype(name, size)


def ground(size, color):
    """What is behind the drawings: a metal of the texture packs, dyed. Never black nor white: moderation takes a drawing over them for a code."""
    tile = Image.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "airbase", "background.jpg")).convert("L")
    im = Image.new("L", size)
    for x in range(0, size[0], tile.width):
        for y in range(0, size[1], tile.height):
            im.paste(tile, (x, y))
    return Image.merge("RGB", [im.point([min(255, round(c * (0.84 + 0.32 * v / 255))) for v in range(256)]) for c in color])


def screen(title, color=G):
    im = ground(S, D)
    d = ImageDraw.Draw(im)
    for x in range(0, S[0], 32):
        d.line((x, 0, x, S[1]), fill=(54, 92, 96))
    for y in range(0, S[1], 32):
        d.line((0, y, S[0], y), fill=(54, 92, 96))
    d.rectangle((0, 0, S[0], 38), fill=tuple((c + 3 * q) // 5 for c, q in zip(color, D)))
    d.text((14, 6), title, font=font(23), fill=color)
    d.text((S[0] - 14, 9), "NPP UNIT 1", font=font(17), fill=color, anchor="ra")
    d.rectangle((1, 1, S[0] - 2, S[1] - 2), outline=color, width=2)
    return im, d


def save(im, name):
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, name + ".png"), optimize=True)


def curve(d, box, f, color):
    x0, y0, x1, y1 = box
    q = [(x0 + (x1 - x0) * i / 60, y1 - (y1 - y0) * min(1, max(0, f(i / 60)))) for i in range(61)]
    d.line(q, fill=color, width=3)


def screens():
    r = random.Random(86)
    im, d = screen("REACTOR STATUS")
    for i, (t, v, s, c) in enumerate((("CORE TEMP", 0.62, "284 C", G), ("STEAM PRESSURE", 0.7, "6.9 MPa", G), ("COOLANT FLOW", 0.84, "46 kt/h", B), ("RODS IN", 0.42, "74 / 180", A), ("POWER", 0.55, "1760 MWt", G))):
        y = 48 + i * 52
        d.text((18, y), t, font=font(17), fill=W)
        d.text((250, y), s, font=font(17), fill=c, anchor="ra")
        d.rectangle((18, y + 23, 250, y + 36), outline=c)
        d.rectangle((18, y + 23, 18 + 232 * v, y + 36), fill=c)
    d.rectangle((272, 54, 496, 176), outline=G)
    d.text((280, 58), "THERMAL POWER", font=font(14), fill=W)
    curve(d, (274, 80, 494, 170), lambda t: 0.5 + 0.12 * math.sin(t * 14) + r.uniform(-0.05, 0.05), G)
    d.rectangle((272, 188, 496, 304), outline=B)
    d.text((280, 192), "DRUM LEVEL", font=font(14), fill=W)
    curve(d, (274, 212, 494, 298), lambda t: 0.45 + 0.2 * math.sin(t * 7), B)
    save(im, "screen_plant_status")
    # A grid of squares: in blues, far from black and white, for moderation not to take it for a QR code.
    im, d = screen("CORE MAP  -  CONTROL RODS", A)
    im.paste(ground((S[0] - 6, S[1] - 42), (50, 92, 132)), (3, 39))
    d.ellipse((28, 48, 292, 312), fill=(64, 112, 150))
    coral, amber, mint, blue = (244, 140, 106), (250, 204, 104), (140, 232, 182), (122, 178, 212)
    for i in range(-10, 11):
        for j in range(-10, 11):
            if math.hypot(i, j) < 10.4:
                c = coral if i % 4 == 0 and j % 4 == 0 else mint if (i + 2) % 4 == 0 and (j + 2) % 4 == 0 else amber if (i * 7 + j * 3) % 11 == 0 else blue
                x, y = 160 + i * 12, 180 + j * 12
                d.rectangle((x - 5, y - 5, x + 4, y + 4), fill=c)
    for i, (t, v, c) in enumerate((("AUTOMATIC", "12", mint), ("MANUAL", "163", coral), ("SHORTENED", "32", amber), ("EMERGENCY", "24", coral), ("REACTIVITY", "+0.02", (206, 226, 240)))):
        d.text((318, 56 + i * 48), t, font=font(16), fill=(206, 226, 240))
        d.text((318, 75 + i * 48), v, font=font(21), fill=c)
    save(im, "screen_plant_core")
    im, d = screen("EVENT LOG")
    lines = ("00:48  POWER REDUCTION STARTED", "01:09  UNIT 2: TURBINE TEST", "01:09  UNIT 2: EMERGENCY STOP", "01:09  UNIT 2: POWER SURGE", "01:10  UNIT 2: NO SIGNAL", "01:12  FIRE ALARM  -  BLOCK 2", "01:17  RADIATION  -  OFF SCALE", "01:30  EVACUATION ORDERED", "02:15  ARMY CONVOY AT GATE", "04:50  CONTAINMENT LINE LOST", "05:02  UNIT 1: HELD AT POWER", "--:--  OPERATOR NOT PRESENT")
    for i, t in enumerate(lines):
        d.text((16, 47 + i * 22), t, font=font(17), fill=R if "UNIT 2" in t or "OFF" in t or "LOST" in t else A if "ALARM" in t or "NOT" in t or "EVAC" in t else G)
    save(im, "screen_plant_text")
    im, d = screen("ACCESS CONTROL", B)
    for i, (t, s, c) in enumerate((("MAIN GATE", "OPEN", A), ("LOBBY", "OPEN", G), ("GUARD ARMORY", "LOCKED", R), ("FUEL STORE", "LOCKED", R), ("COMMAND CENTRE", "KEY CARD", A), ("REACTOR 1", "OPEN", G), ("REACTOR 2", "NO SIGNAL", R))):
        y = 50 + i * 37
        d.rectangle((16, y, 496, y + 31), outline=(84, 130, 142))
        d.ellipse((26, y + 8, 41, y + 23), fill=c)
        d.text((54, y + 6), t, font=font(18), fill=W)
        d.text((482, y + 6), s, font=font(18), fill=c, anchor="ra")
    save(im, "screen_plant_gates")
    im, d = screen("PATIENT DOSE MONITOR")
    for row, c in enumerate((G, A, B)):
        q = []
        for x in range(16, 380, 3):
            t = (x % 90) / 90
            v = {0: (-34 if 0.45 < t < 0.5 else 18 if 0.5 <= t < 0.55 else 0), 1: -20 * abs(math.sin(t * math.pi * 2)), 2: -16 * math.sin(t * 2 * math.pi)}[row]
            q.append((x, 90 + row * 80 + v))
        d.line(q, fill=c, width=3)
        d.text((396, 60 + row * 80), ("96", "91%", "2.4")[row], font=font(40), fill=c)
        d.text((396, 104 + row * 80), ("BPM", "SpO2", "GRAY")[row], font=font(15), fill=W)
    save(im, "screen_plant_medical")
    im, d = screen("TURBINES 1 AND 2", B)
    for q, y in enumerate((120, 236)):
        d.line((20, y, 330, y), fill=W, width=3)
        for x, h in ((40, 20), (92, 34), (160, 44), (228, 34)):
            d.polygon([(x, y - h * 0.6), (x + 48, y - h), (x + 48, y + h), (x, y + h * 0.6)], outline=B, width=3)
        d.rectangle((290, y - 26, 340, y + 26), outline=A, width=3)
        d.text((362, y - 42), "2998 rpm" if q == 0 else "0 rpm", font=font(24), fill=G if q == 0 else R)
        d.text((362, y - 12), "488 MWe" if q == 0 else "TRIPPED", font=font(20), fill=G if q == 0 else R)
        d.text((362, y + 14), "VIBR 28 um", font=font(16), fill=W)
    save(im, "screen_plant_turbine")
    im, d = screen("RADIATION  mSv/h", A)
    for i, (t, v, s, c) in enumerate((("LOBBY", 0.05, "0.02", G), ("LABORATORY", 0.12, "0.11", G), ("REACTOR 1", 0.3, "1.8", A), ("YARD WEST", 0.66, "240", R), ("REACTOR 2", 1, "OVER RANGE", R), ("CANAL", 0.5, "36", R))):
        y = 48 + i * 44
        d.text((18, y), t, font=font(17), fill=W)
        d.text((496, y), s, font=font(17), fill=c, anchor="ra")
        d.rectangle((18, y + 22, 496, y + 33), outline=(104, 112, 92))
        d.rectangle((18, y + 22, 18 + 478 * v, y + 33), fill=c)
    save(im, "screen_plant_radiation")
    im = ground(S, D)
    d = ImageDraw.Draw(im)
    for n in range(6):  # What the cameras see: four rooms, and two that lost their signal. Never snow: moderation takes it for a QR code.
        x, y = 6 + (n % 3) * 169, 6 + (n // 3) * 156
        if n in (2, 4):
            d.rectangle((x, y, x + 162, y + 149), fill=(58, 84, 96))
            for a, b in ((34, 26), (96, 32)):
                d.rectangle((x, y + a, x + 162, y + a + b), fill=(66, 94, 106))
            d.text((x + 81, y + 78), "NO SIGNAL", font=font(24), fill=R, anchor="mm")
        else:
            c = (62 + n * 5, 92, 84)
            d.rectangle((x, y, x + 162, y + 149), fill=c)
            d.polygon([(x, y + 149), (x + 50, y + 80), (x + 112, y + 80), (x + 162, y + 149)], fill=(84, 104, 94))
            d.polygon([(x, y), (x + 50, y + 34), (x + 112, y + 34), (x + 162, y)], fill=(44, 70, 66))
            d.rectangle((x + 50, y + 34, x + 112, y + 80), outline=(130, 150, 138))
            d.rectangle((x + 66 + n * 4, y + 50, x + 84 + n * 4, y + 80), fill=(40, 58, 60))
        d.text((x + 6, y + 4), f"CAM {n + 1:02d}", font=font(15), fill=W)
        d.rectangle((x, y, x + 162, y + 149), outline=(120, 140, 130))
    save(im, "screen_plant_cameras")


def boards():
    im = Image.new("RGB", (640, 384), (240, 231, 206))
    d = ImageDraw.Draw(im)
    blue, red, ink, green = (30, 60, 140), (190, 36, 26), (34, 44, 74), (26, 120, 62)
    d.text((24, 12), "SHIFT 5  -  NIGHT", font=font(34), fill=blue)
    d.line((24, 56, 330, 56), fill=red, width=4)
    for i, (t, c) in enumerate((("UNIT 1: 1760 MWt, HOLD", ink), ("UNIT 2: TURBINE TEST 01:09", ink), ("RODS LEFT IN CORE: 8  !!", red), ("CHECK PUMPS 4 AND 6", ink), ("DOSE LIMIT TODAY: 25 mSv", ink), ("NOBODY GOES TO THE ROOF", red))):
        d.text((32, 74 + i * 44), "- " + t, font=font(24), fill=c)
    d.ellipse((470, 70, 600, 200), outline=blue, width=4)
    d.text((535, 135), "2", font=font(60), fill=red, anchor="mm")
    d.line((465, 205, 605, 65), fill=red, width=5)
    d.line((450, 340, 450, 240), fill=ink, width=3)
    d.line((450, 340, 610, 340), fill=ink, width=3)
    d.line([(450, 330), (500, 326), (540, 318), (566, 290), (580, 236)], fill=green, width=4)
    save(im, "plant_board")
    import sys

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import plan

    w, h = 1024, 640
    im = ground((w, h), (40, 74, 80))
    d = ImageDraw.Draw(im)
    P = lambda x, y: (w * (x + 1000) / 1960, h * (1 - (y + 640) / 1500))
    for i in range(0, w, 40):
        d.line((i, 0, i, h), fill=(54, 92, 96))
    for i in range(0, h, 40):
        d.line((0, i, w, i), fill=(54, 92, 96))
    for key, q in plan.BUILDINGS.items():
        x, y, a, b = q[2:6]
        c = R if key in ("reactor2", "arena") else G if key == "main" else B
        u, v = P(x - a / 2, y + b / 2), P(x + a / 2, y - b / 2)
        d.rectangle((*u, *v), outline=c, width=3)
        if key in ("main", "reactor1", "reactor2"):
            d.text(((u[0] + v[0]) / 2, v[1] + 4), {"main": "MAIN BUILDING", "reactor1": "REACTOR 1", "reactor2": "REACTOR 2"}[key], font=font(16), fill=W, anchor="ma")
    x, y = P(*plan.BUILDINGS["reactor2"][2:4])
    for i, q in enumerate((70, 130, 200, 280)):
        d.ellipse((x - q, y - q, x + q, y + q), outline=(R, R, A, A)[i], width=3)
    d.text((20, 14), "SITE PLAN  -  RADIATION ZONES", font=font(28), fill=W)
    save(im, "plant_map")


if __name__ == "__main__":
    screens()
    boards()
    print(sorted(os.listdir(OUT)))
