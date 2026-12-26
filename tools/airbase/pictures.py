"""Draws the screens, the maps and the targets of the base in ./pictures. Needs Pillow: python pictures.py"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures")
FONT = "C:/Windows/Fonts/bahnschrift.ttf"
G, A, R, B, W, D = (110, 238, 164), (250, 196, 84), (255, 122, 96), (134, 204, 255), (236, 240, 226), (38, 66, 84)
# From tools/map/MapPlan.lua, in the pixels of the drawing (2576 x 1438).
PLACES = {"AIRFIELD": (330, 240), "POWER PLANT": (800, 245), "CAMP": (1540, 250), "RADIO TOWER": (1895, 190), "BUNKER": (2320, 200), "DEAD CITY": (645, 700), "TOWN": (1295, 725), "QUARRY": (270, 1200), "RUINS": (840, 1120), "PYRAMID": (1320, 1180), "COLISEUM": (2035, 715), "JUNKYARD": (1800, 1130), "OUTPOST": (2210, 1280), "CAVE": (2390, 1108)}


def font(size):
    return ImageFont.truetype(FONT, size)


def ground(size, color):
    """What is behind the drawings: a metal of the texture packs, dyed. Never black nor white: moderation takes a drawing over them for a code."""
    tile = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "background.jpg")).convert("L")
    im = Image.new("L", size)
    for x in range(0, size[0], tile.width):
        for y in range(0, size[1], tile.height):
            im.paste(tile, (x, y))
    return Image.merge("RGB", [im.point([min(255, round(c * (0.84 + 0.32 * v / 255))) for v in range(256)]) for c in color])


def screen(w, h, title, color=G):
    im = ground((w, h), D)
    d = ImageDraw.Draw(im)
    for x in range(0, w, 32):
        d.line((x, 0, x, h), fill=(52, 84, 100))
    for y in range(0, h, 32):
        d.line((0, y, w, y), fill=(52, 84, 100))
    d.rectangle((0, 0, w, 38), fill=tuple((c + 3 * q) // 5 for c, q in zip(color, D)))
    d.text((14, 6), title, font=font(24), fill=color)
    if len(title) < 22:
        d.text((w - 14, 8), "VISIONARY AIR BASE", font=font(18), fill=color, anchor="ra")
    d.rectangle((1, 1, w - 2, h - 2), outline=color, width=2)
    return im, d


def save(im, name):
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, name + ".png"), optimize=True)


def field(w, h, seed, n=9):
    """Smooth hills, from 0 to 1."""
    r = random.Random(seed)
    small = Image.new("L", (n * w // h + 2, n))
    small.putdata([r.randrange(256) for _ in range(small.width * small.height)])
    big = small.resize((w, h), Image.BICUBIC)
    fine = Image.new("L", (small.width * 4, small.height * 4))
    fine.putdata([r.randrange(256) for _ in range(fine.width * fine.height)])
    return Image.blend(big, fine.resize((w, h), Image.BICUBIC), 0.16).filter(ImageFilter.GaussianBlur(5))


def contours(w, h, seed, ink, paper, step=14):
    hills = field(w, h, seed)
    band = hills.point(lambda v: (v // step) % 2 * 255)
    edge = band.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(0.6)).point(lambda v: min(255, v * 2))
    base = Image.new("RGB", (w, h), paper)
    base.paste(Image.new("RGB", (w, h), ink), (0, 0), edge)
    return base, hills


def places(d, w, h, ink, mark, size, box=None):
    for name, (x, y) in PLACES.items():
        px, py = x / 2576 * w, 40 + y / 1438 * (h - 60)
        s = 11 if name != "AIRFIELD" else 16
        d.rectangle((px - s, py - s, px + s, py + s), outline=mark, width=3)
        d.line((px - s, py, px + s, py), fill=mark)
        d.line((px, py - s, px, py + s), fill=mark)
        side = px < w * 0.86
        d.text((px + (s + 6 if side else -s - 6), py), name, font=font(size), fill=ink, anchor="lm" if side else "rm")


def point(name, w, h):
    x, y = PLACES[name]
    return x / 2576 * w, 40 + y / 1438 * (h - 60)


def maps():
    w, h = 1024, 640
    im, _ = contours(w, h, 5, (62, 124, 116), (36, 68, 80))
    d = ImageDraw.Draw(im)
    for x in range(0, w, 64):
        d.line((x, 0, x, h), fill=(48, 84, 94))
    for y in range(0, h, 64):
        d.line((0, y, w, y), fill=(48, 84, 94))
    home = point("AIRFIELD", w, h)
    for r in (90, 180, 270):
        d.ellipse((home[0] - r, home[1] - r, home[0] + r, home[1] + r), outline=(84, 176, 150))
    for name, c in (("DEAD CITY", R), ("POWER PLANT", A), ("COLISEUM", R), ("BUNKER", B)):
        x, y = point(name, w, h)
        d.ellipse((x - 46, y - 34, x + 46, y + 34), outline=c, width=2)
        n = 14
        for i in range(0, n, 2):
            a, b = i / n, (i + 1) / n
            d.line((home[0] + (x - home[0]) * a, home[1] + (y - home[1]) * a, home[0] + (x - home[0]) * b, home[1] + (y - home[1]) * b), fill=c, width=2)
    places(d, w, h, W, G, 17)
    d.rectangle((0, 0, w, 36), fill=(40, 82, 80))
    d.text((14, 6), "STRATEGIC MAP  -  THEATER OF OPERATIONS", font=font(22), fill=G)
    d.text((w - 14, 8), "LIVE", font=font(20), fill=R, anchor="ra")
    save(im, "screen_map")
    # The printed one, for the table.
    im, hills = contours(w, h, 5, (170, 140, 96), (222, 210, 178), 12)
    green = hills.point(lambda v: 90 if v < 118 else 0)
    im.paste(Image.new("RGB", (w, h), (158, 172, 118)), (0, 0), green)
    water = hills.point(lambda v: 255 if v < 72 else 0).filter(ImageFilter.GaussianBlur(1))
    im.paste(Image.new("RGB", (w, h), (120, 164, 180)), (0, 0), water)
    d = ImageDraw.Draw(im)
    for x in range(0, w, 64):
        d.line((x, 0, x, h), fill=(150, 140, 116))
        d.text((x + 3, 2), chr(65 + x // 64), font=font(14), fill=(90, 80, 60))
    for y in range(0, h, 64):
        d.line((0, y, w, y), fill=(150, 140, 116))
        d.text((3, y + 3), str(y // 64 + 1), font=font(14), fill=(90, 80, 60))
    places(d, w, h, (40, 34, 26), (150, 40, 30), 18)
    home = point("AIRFIELD", w, h)
    for name in ("DEAD CITY", "POWER PLANT", "CAMP"):
        x, y = point(name, w, h)
        d.line((*home, x, y), fill=(170, 40, 30), width=4)
        a = math.atan2(y - home[1], x - home[0])
        d.polygon([(x - 18 * math.cos(a), y - 18 * math.sin(a)), (x - 36 * math.cos(a - 0.3), y - 36 * math.sin(a - 0.3)), (x - 36 * math.cos(a + 0.3), y - 36 * math.sin(a + 0.3))], fill=(170, 40, 30))
    d.rectangle((3, 3, w - 4, h - 4), outline=(80, 70, 50), width=4)
    save(im, "map")


def layout(d, x0, y0, k, ink, soft):
    """The plan of the base. k: pixels of a stud."""
    P = lambda x, y: (x0 + (x + 600) * k, y0 + (450 - y) * k)

    def box(a, b, c, e, **q):
        p, r = P(a, e), P(c, b)
        d.rectangle((*p, *r), **q)

    box(-590, -440, 590, 440, outline=ink, width=3)
    box(-600, 290, 560, 390, fill=soft)
    box(-560, 210, 560, 260, fill=soft)
    d.line((*P(-540, 340), *P(540, 340)), fill=ink)
    for q in ((-540, 30, -420, 130), (-400, 30, -280, 130), (280, 30, 370, 130), (390, 30, 480, 130), (165, -110, 285, -15), (305, -110, 425, -15), (-110, -155, 110, -25)):
        box(*q, outline=ink, width=2)
    for i in range(6):
        box(-525 + i * 62, -125, -479 + i * 62, -35, outline=ink, width=2)
    return P


def screens():
    w, h = 512, 320
    r = random.Random(3)
    # Radar
    im, d = screen(w, h, "AIR SEARCH RADAR")
    c = (190, 180)
    for q in (30, 60, 90, 120):
        d.ellipse((c[0] - q, c[1] - q, c[0] + q, c[1] + q), outline=(84, 176, 140), width=2)
    for a in range(0, 360, 30):
        d.line((*c, c[0] + 120 * math.cos(math.radians(a)), c[1] + 120 * math.sin(math.radians(a))), fill=(62, 118, 112))
    for i in range(40):
        a = math.radians(-60 - i)
        d.line((*c, c[0] + 120 * math.cos(a), c[1] + 120 * math.sin(a)), fill=(int(46 + 40 * (1 - i / 40)), int(80 + 150 * (1 - i / 40)), 110), width=2)
    for i in range(7):
        a, q = r.random() * 6.28, 30 + r.random() * 80
        x, y = c[0] + q * math.cos(a), c[1] + q * math.sin(a)
        k = R if i < 2 else G
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=k)
        d.text((x + 8, y - 8), f"T{i + 1:02d}", font=font(13), fill=k)
    for i in range(7):
        d.text((340, 60 + i * 34), f"T{i + 1:02d}  {r.randrange(10, 99)}.{r.randrange(10)} km  FL{r.randrange(20, 320):03d}", font=font(16), fill=R if i < 2 else G)
    save(im, "screen_radar")
    # The three systems of defence
    for name, title, color, rows in (("hailguard", "HAILGUARD  -  FIRE CONTROL", A, 4), ("skyward", "SKYWARD  -  ENGAGEMENT CONTROL", B, 4), ("irongate", "IRONGATE 35 mm  -  AIR DEFENSE", G, 4)):
        im, d = screen(w, h, title, color)
        for i in range(rows):
            y = 56 + i * 62
            d.rectangle((16, y, 250, y + 50), outline=color, width=2)
            d.text((26, y + 6), f"UNIT {i + 1}", font=font(20), fill=color)
            d.text((26, y + 28), "ARMED" if i != 2 else "STANDBY", font=font(15), fill=R if i != 2 else A)
            n = 10 if i != 2 else 6
            for q in range(12):
                d.rectangle((116 + q * 10, y + 30, 123 + q * 10, y + 42), fill=color if q < n else (58, 88, 104))
        c = (388, 180)
        for q in (24, 56, 88):
            d.ellipse((c[0] - q, c[1] - q, c[0] + q, c[1] + q), outline=color, width=2)
        d.line((c[0] - 100, c[1], c[0] + 100, c[1]), fill=color)
        d.line((c[0], c[1] - 100, c[0], c[1] + 100), fill=color)
        d.rectangle((c[0] + 20, c[1] - 52, c[0] + 44, c[1] - 28), outline=R, width=3)
        d.text((c[0] + 50, c[1] - 50), "LOCK", font=font(16), fill=R)
        save(im, "screen_" + name)
    # Gates
    im, d = screen(w, h, "BASE ACCESS CONTROL")
    P = layout(d, 14, 52, 0.27, G, (56, 100, 104))
    for q, c, t in (((0, -440), G, "VEHICLE GATE"), ((-590, 340), G, "AIRCRAFT GATE"), ((97, -65), R, "BUNKER HATCH")):
        x, y = P(*q)
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=c)
    for i, (t, s, c) in enumerate((("VEHICLE GATE", "OPEN", G), ("AIRCRAFT GATE", "OPEN", G), ("BUNKER HATCH", "LOCKED", R), ("HANGARS", "OPEN", G), ("HQ DOORS", "OPEN", G))):
        d.text((352, 58 + i * 48), t, font=font(17), fill=W)
        d.text((352, 78 + i * 48), s, font=font(19), fill=c)
    save(im, "screen_gates")
    # Vehicles: the console of the hangars
    im, d = screen(w, h, "VEHICLE STATUS", B)
    d.polygon([(90, 210), (120, 180), (330, 180), (370, 210), (340, 240), (110, 240)], outline=W, width=4)
    d.polygon([(160, 180), (178, 142), (270, 142), (292, 180)], outline=W, width=4)
    d.line((280, 156, 440, 146), fill=W, width=7)
    for i in range(6):
        d.ellipse((118 + i * 38, 206, 146 + i * 38, 234), outline=W, width=3)
    for i, (t, v) in enumerate((("ENGINE", 0.8), ("ARMOR", 0.55), ("FUEL", 0.35))):
        d.text((24 + i * 165, 262), t, font=font(16), fill=B)
        d.rectangle((24 + i * 165, 284, 160 + i * 165, 298), outline=B)
        d.rectangle((24 + i * 165, 284, 24 + i * 165 + 136 * v, 298), fill=B if v > 0.5 else A)
    save(im, "screen_vehicles")
    # Status, with graphs
    im, d = screen(w, h, "SYSTEMS STATUS", G)
    for i, t in enumerate(("POWER GRID", "COMMS LINK", "WATER", "FUEL DEPOT", "PERIMETER")):
        y = 54 + i * 50
        v = (0.92, 0.7, 0.81, 0.44, 0.97)[i]
        d.text((18, y), t, font=font(17), fill=W)
        d.rectangle((18, y + 22, 238, y + 34), outline=G)
        d.rectangle((18, y + 22, 18 + 220 * v, y + 34), fill=G if v > 0.5 else A)
    last = None
    for i in range(60):
        q = (268 + i * 3.8, 170 + 42 * math.sin(i / 5) + r.randrange(-12, 12))
        if last:
            d.line((*last, *q), fill=B, width=3)
        last = q
    for i in range(18):
        v = r.randrange(8, 60)
        d.rectangle((268 + i * 13, 300 - v, 277 + i * 13, 300), fill=G)
    d.rectangle((262, 56, 500, 304), outline=G)
    save(im, "screen_status")
    # Text
    im, d = screen(w, h, "COMMS CHANNELS", G)  # Words and bars. Never lines of code: moderation can take them for a link.
    for i, (t, v, state, c) in enumerate((("TOWER", 0.95, "CLEAR", G), ("CONVOY", 0.72, "CLEAR", G), ("OUTPOST", 0.34, "WEAK", A), ("RADIO TOWER", 0.88, "CLEAR", G), ("BUNKER", 0.6, "WAITING", B), ("DEAD CITY", 0.08, "SILENT", R))):
        y = 52 + i * 44
        d.text((18, y + 4), t, font=font(20), fill=W)
        for q in range(16):
            tall = 8 + q
            d.rectangle((180 + q * 12, y + 28 - tall, 188 + q * 12, y + 28), fill=c if q < v * 16 else (58, 88, 104))
        d.text((494, y + 4), state, font=font(20), fill=c, anchor="ra")
    save(im, "screen_text")
    # Medical
    im, d = screen(w, h, "PATIENT MONITOR", G)
    for row, c in enumerate((G, A, B)):
        last = None
        for x in range(16, 380, 3):
            t = (x % 90) / 90
            y = 90 + row * 80
            v = {0: (-34 if 0.45 < t < 0.5 else 18 if 0.5 <= t < 0.55 else 0), 1: -20 * abs(math.sin(t * math.pi * 2)), 2: -16 * math.sin(t * 2 * math.pi)}[row]
            q = (x, y + v)
            if last:
                d.line((*last, *q), fill=c, width=3)
            last = q
        d.text((400, 60 + row * 80), ("72", "98%", "16")[row], font=font(42), fill=c)
    save(im, "screen_medical")


def papers():
    # Target of the shooting range: rings with their points. Never the shape of a person, for the moderation of Roblox.
    im = Image.new("RGB", (512, 768), (226, 214, 182))
    d = ImageDraw.Draw(im)
    green, pale, line = (62, 92, 70), (232, 222, 194), (120, 96, 66)
    d.rectangle((14, 14, 498, 754), outline=line, width=3)
    for i in range(8):
        q = 224 - i * 28
        inner = i > 3
        d.ellipse((256 - q, 384 - q, 256 + q, 384 + q), fill=green if inner else (226, 214, 182), outline=pale if inner else line, width=3)
    d.ellipse((244, 372, 268, 396), fill=(196, 92, 40))
    for i in range(7):
        q = 210 - i * 28
        for x, y in ((q, 0), (-q, 0), (0, q), (0, -q)):
            d.text((256 + x, 384 + y), str(i + 3), font=font(20), fill=pale if i > 3 else line, anchor="mm")
    d.text((256, 72), "SHOOTING RANGE", font=font(40), fill=line, anchor="mm")
    d.text((256, 704), "VISIONARY AIR BASE", font=font(26), fill=line, anchor="mm")
    r = random.Random(8)
    for _ in range(12):
        x, y = r.gauss(256, 62), r.gauss(384, 70)
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(58, 46, 36), outline=(160, 136, 100), width=1)
    save(im, "target")
    # Plan of the base, on the wall of the lobby
    im = Image.new("RGB", (768, 640), (28, 52, 74))
    d = ImageDraw.Draw(im)
    for x in range(0, 768, 24):
        d.line((x, 0, x, 640), fill=(38, 66, 90))
    for y in range(0, 640, 24):
        d.line((0, y, 768, y), fill=(38, 66, 90))
    P = layout(d, 24, 70, 0.6, (210, 226, 236), (44, 78, 106))
    d.text((24, 18), "VISIONARY AIR BASE  -  SITE PLAN", font=font(30), fill=(230, 240, 246))
    for t, q in (("RUNWAY", (0, 340)), ("AIRCRAFT", (-410, 80)), ("HELICOPTERS", (380, 80)), ("HEADQUARTERS", (0, -90)), ("BARRACKS", (-345, -160)), ("TANKS", (295, -62)), ("AIR DEFENSE", (-380, -330)), ("FUEL AND POWER", (370, -330)), ("GATE", (0, -415))):
        d.text(P(*q), t, font=font(19), fill=(255, 214, 120), anchor="mm")
    save(im, "plan")
    # Emblem: the V of Visionary over a runway. No wings, stars, eagles nor eyes, that are those of real armies or of others.
    im = Image.new("RGB", (1024, 1024), (42, 58, 48))
    d = ImageDraw.Draw(im)
    gold, pale, deep = (206, 170, 74), (226, 220, 196), (28, 42, 40)
    d.ellipse((32, 32, 992, 992), fill=deep, outline=gold, width=24)
    d.ellipse((140, 140, 884, 884), fill=(38, 62, 58), outline=gold, width=8)
    d.polygon([(470, 300), (554, 300), (650, 730), (374, 730)], fill=(58, 82, 76))
    for i in range(5):
        y, tall = 330 + i * 78, 34 + i * 6
        d.rectangle((508 - i, y, 516 + i, y + tall), fill=pale)
    for s in (-1, 1):
        q = lambda x, y: (512 + s * x, y)
        d.polygon([q(230, 330), q(120, 330), q(38, 540), q(92, 590)], fill=gold)
        d.polygon([q(82, 616), q(28, 566), q(0, 640), q(0, 720), q(44, 720)], fill=gold)
    d.text((512, 786), "VISIONARY", font=font(68), fill=pale, anchor="mm")
    d.text((512, 222), "AIR BASE", font=font(64), fill=pale, anchor="mm")
    im = im.resize((512, 512), Image.LANCZOS)
    save(im, "emblem")
    # Board of the briefing room
    im = Image.new("RGB", (640, 384), (240, 231, 206))
    d = ImageDraw.Draw(im)
    d.text((24, 16), "OPERATION DAYBREAK", font=font(30), fill=(30, 60, 130))
    d.line((24, 54, 330, 54), fill=(180, 40, 30), width=4)
    for i, t in enumerate(("0500  CONVOY LEAVES BY SOUTH GATE", "0530  JETS ON RUNWAY 09", "0600  HELI 1 OVER DEAD CITY", "0645  SECURE POWER PLANT", "JUGGERNAUT: KEEP DISTANCE")):
        d.text((30, 74 + i * 42), "- " + t, font=font(21), fill=(180, 40, 30) if i == 4 else (34, 44, 74))
    d.rectangle((440, 90, 610, 210), outline=(30, 60, 130), width=3)
    d.line((440, 210, 520, 130, 610, 170), fill=(180, 40, 30), width=4)
    d.ellipse((500, 250, 580, 330), outline=(30, 120, 60), width=4)
    d.line((470, 290, 610, 290), fill=(30, 120, 60), width=3)
    save(im, "board")


if __name__ == "__main__":
    maps()
    screens()
    papers()
