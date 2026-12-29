"""The map of the table of the chief, drawn by hand on canvas: the lands, the mountains, the water and the places of tools/map/MapPlan.lua.

    sh run.sh warmap.py                 works out the ground and paints it (pictures/warmap.raw)
    python warmap.py                    writes and draws over it (pictures/warmap.png), with PIL

The noise of the mountains is not that of Roblox, so their shape is not exact. Where they are, is.
"""

import math
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(os.path.dirname(HERE), "map", "MapPlan.lua")
OUT = os.path.join(HERE, "pictures", "warmap")
W, H = 2048, 1536  # It is made at twice its size.
DRAWING = (2576, 1438)
SIZE = (12000, 9000)
SX, SY = SIZE[0] / DRAWING[0], SIZE[1] / DRAWING[1]
GROWTH = math.sqrt(SX * SY) / 3

TEXT = re.sub(r"--\[\[.*?\]\]|--[^\n]*", "", open(PLAN, encoding="utf-8").read(), flags=re.S)


def section(name):
    """What is between the braces of Plan.<name>."""
    i = TEXT.index(f"Plan.{name} = {{") + len(f"Plan.{name} = ")
    depth = 0
    for j in range(i, len(TEXT)):
        depth += {"{": 1, "}": -1}.get(TEXT[j], 0)
        if depth == 0:
            return TEXT[i + 1 : j]


def points(text):
    return [tuple(float(v) for v in m.split(",") if v.strip()) for m in re.findall(r"\{\s*(-?\d[\d.,\s-]*)\}", text)]


def lines(name):
    """The routes of a section: their points and their numbers."""
    out, depth, start = [], 0, 0
    body = section(name)
    for j, c in enumerate(body):
        if c == "{":
            depth += 1
            if depth == 1:
                start = j
        elif c == "}":
            depth -= 1
            if depth == 0:
                one = body[start + 1 : j]
                out.append((one, points(one), {k: float(v) for k, v in re.findall(r"(\w+) = (-?[\d.]+)", one)}))
    return out


SPOTS = {name: points(body) for name, body in re.findall(r"(\w+) = \{((?:\s*\{[^{}]*\},?)+)\s*\}", section("SPOTS"))}
PLACES = {"PowerPlant": (800, 245), "Bunker": (2320, 200), "Cave": (2390, 1108 + 180 / SY)}
PLACES.update({n: (float(x), float(y)) for n, x, y in re.findall(r"(\w+) = \{ at = at\((\d+), (\d+)\)", section("PLACES"))})
TOWN = (1295, 725)

TINT = {"Desert": (214, 186, 128), "Forest": (124, 130, 82), "Jungle": (102, 120, 76), "Snow": (214, 210, 196), "Plains": (182, 170, 112), "Toxic": (164, 160, 74), "Canyon": (188, 128, 88),
        "Savanna": (194, 164, 96), "Meadow": (156, 154, 92), "Burnt": (120, 106, 92), "Swamp": (120, 118, 82)}


def ground():
    """The colours of the canvas, without anything written. In Blender: it has numpy and noise."""
    import numpy as np
    from mathutils import noise

    m, n = 516, 387
    gx, gy = np.meshgrid((np.arange(m) + 0.5) / m * DRAWING[0], (np.arange(n) + 0.5) / n * DRAWING[1])
    x, y = gx * SX, gy * SY
    flat = [(a, b) for a, b in zip(x.ravel(), y.ravel())]
    rough = lambda s, z: np.array([noise.noise((a / s, b / s, z)) for a, b in flat]).reshape(x.shape)
    slow, fine, wind = rough(520, 6.6), rough(190, 2.9), rough(300, 3.8)

    def near(line):
        best = np.full(x.shape, 1e9)
        for (ax, ay), (bx, by) in zip([p[:2] for p in line], [p[:2] for p in line[1:]]):
            ax, ay, dx, dy = ax * SX, ay * SY, (bx - ax) * SX, (by - ay) * SY
            t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
            best = np.minimum(best, np.hypot(x - ax - dx * t, y - ay - dy * t))
        return best

    soft = lambda v: (lambda t: t * t * (3 - 2 * t))(np.clip(v, 0, 1))
    high = 22 * slow + 12 * fine
    for _, line, how in lines("RANGES"):
        high += np.maximum(0, how["height"] * GROWTH**0.35 * (1 - soft((near(line) + wind * how["width"] * 0.7) / (how["width"] * GROWTH**0.4))) * (0.75 + 0.7 * slow + 0.5 * fine))
    for px, py, up, r in points(section("HILLS")) + [(2390, 1108, 150, 250)]:
        high += up * (1 - soft(np.hypot(x - px * SX, y - py * SY) / (r * GROWTH**0.5) + fine * 0.3))
    px, py = PLACES["Bunker"]
    high += 640 * np.clip(1 - np.hypot(x - px * SX, y - py * SY + 560) / 900 - 0.15 * wind, 0, 1) ** 1.25
    water = np.zeros(x.shape, bool)
    for _, line, how in lines("RIVERS"):
        water |= near(line) + 26 * fine < how["half"] * 1.25
    for px, py, r in re.findall(r"at\((\d+), (\d+)\), radius = (\d+)", section("LAKES")):
        water |= np.hypot(x - float(px) * SX, y - float(py) * SY) < float(r) * (0.86 + 0.5 * wind + 0.3 * fine) * (0.55 if px == "640" else 1)
    names = list(SPOTS)
    away = np.stack([np.min([np.hypot(x - p[0] * SX, y - p[1] * SY) - (p[2] if len(p) > 2 else 0) * GROWTH for p in SPOTS[name]], axis=0) for name in names])
    away += np.stack([90 * np.roll(wind, 31 * i, 1) + 60 * np.roll(fine, 17 * i, 0) for i in range(len(names))])
    share = np.exp(-(away - away.min(0)) / 45)
    color = np.tensordot(np.array([TINT[name] for name in names], float).T, share / share.sum(0), axes=1)

    def big(a):
        v, u = np.clip((np.arange(H) + 0.5) / H * n - 0.5, 0, n - 1.001), np.clip((np.arange(W) + 0.5) / W * m - 0.5, 0, m - 1.001)
        i, j = v.astype(int), u.astype(int)
        v, u = (v - i)[:, None], (u - j)[None]
        return (a[i][:, j] * (1 - u) + a[i][:, j + 1] * u) * (1 - v) + (a[i + 1][:, j] * (1 - u) + a[i + 1][:, j + 1] * u) * v

    high, wet = big(high), big(water.astype(float))
    rgb = np.stack([big(c) for c in color], 2)
    paper = np.array((205, 180, 134), float)
    rgb = rgb * 0.66 + paper * 0.34
    gy, gx = np.gradient(high)
    rgb *= (1 - np.clip((gx + gy) * 0.055, -0.16, 0.3))[..., None]  # The light, from the north-west.
    steps = np.floor((high + 1000) / 48)
    edge = (steps != np.roll(steps, 1, 0)) | (steps != np.roll(steps, 1, 1))
    edge &= high > 40
    ink = np.array((92, 62, 38), float)
    rgb = np.where(edge[..., None], rgb * 0.45 + ink * 0.55, rgb)
    lake = wet > 0.5
    shore = lake & (wet < 0.86)
    rgb = np.where(lake[..., None], np.array((104, 128, 126), float) * 0.85 + paper * 0.15, rgb)
    rgb = np.where(shore[..., None], np.array((52, 66, 66), float), rgb)
    rng = np.random.default_rng(3)
    v, u = np.mgrid[0:H, 0:W]
    rgb *= (1 + 0.035 * np.sin(u * 1.55) * np.sin(v * 1.55) + rng.normal(0, 0.022, (H, W)))[..., None]  # The weave.
    away = np.minimum(np.minimum(u, W - u), np.minimum(v, H - v)) + 34 * big(fine) + 20 * big(wind)
    rgb *= (0.55 + 0.45 * np.clip(away / 95, 0, 1))[..., None]
    for fold in (W // 3, 2 * W // 3):  # It has been folded.
        rgb *= (1 - 0.13 * np.exp(-(((u - fold) / 5.0) ** 2)))[..., None]
    rgb *= (1 - 0.13 * np.exp(-(((v - H // 2) / 5.0) ** 2)))[..., None]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    np.clip(rgb, 0, 255).astype(np.uint8).tofile(OUT + ".raw")


# The ways from the camp that the chief is thinking of, by the passes of the map. The table has them in thread too.
ROUTES = {
    "PowerPlant": [(1540, 250), (1440, 250), (1378, 330), (1330, 420), (1312, 492), (1200, 430), (1080, 392), (960, 360), (880, 318), (800, 245)],
    "RadioTower": [(1540, 250), (1440, 250), (1378, 330), (1330, 420), (1345, 560), (1480, 545), (1640, 480), (1750, 350), (1840, 270), (1895, 190)],
}
NAMES = {"Airfield": "AIRFIELD", "PowerPlant": "POWER PLANT", "Camp": "CAMP", "RadioTower": "RADIO TOWER", "Bunker": "BUNKER", "City": "DEAD CITY", "Quarry": "QUARRY", "Ruins": "SUNKEN RUINS", "Pyramid": "PYRAMID",
         "Coliseum": "COLISEUM", "Junkyard": "JUNKYARD", "Cave": "CAVE", "Outpost": "OUTPOST"}


def writing():
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    im = Image.frombytes("RGB", (W, H), open(OUT + ".raw", "rb").read())
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    rng = random.Random(4)
    ink, red = (44, 30, 20, 235), (142, 30, 22, 235)
    at = lambda p: (p[0] / DRAWING[0] * W, p[1] / DRAWING[1] * H)
    font = lambda s: ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", s)

    def stroke(line, color, width, dash=0, gap=0):
        """A line by hand: it shakes a little."""
        some = []
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            n = max(1, round(math.hypot(bx - ax, by - ay) / 5))
            some += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n)]
        some.append(line[-1])
        for i, (a, b) in enumerate(zip(some, some[1:])):
            if dash and i % (dash + gap) >= dash:
                continue
            w = width * rng.uniform(0.85, 1.15)
            d.line((a, b), fill=color, width=max(1, round(w)))

    for text, line, _ in lines("PASSES"):  # The ways on foot.
        if len(line) > 1:
            stroke([at(p) for p in line], (70, 48, 30, 170), 4, 2, 2)
    for i in range(1, 8):  # A grid, thin.
        d.line((i * W / 8, 0, i * W / 8, H), fill=(60, 42, 28, 70), width=2)
        d.line((0, i * H / 6, W, i * H / 6), fill=(60, 42, 28, 70), width=2) if i < 6 else None
    for name, line in ROUTES.items():
        q = [at(p) for p in line]
        (ax, ay), (bx, by) = q[-2], q[-1]
        a = math.atan2(by - ay, bx - ax)
        tip = (bx - math.cos(a) * 78, by - math.sin(a) * 78)
        q[-1] = tip
        stroke(q, red, 9, 7, 2)
        for s in (-1, 1):
            stroke([tip, (tip[0] - math.cos(a + s * 0.55) * 44, tip[1] - math.sin(a + s * 0.55) * 44)], red, 10)
    for name, p in [*PLACES.items(), ("Town", TOWN)]:
        if name not in NAMES and name != "Town":
            continue
        x, y = at(p)
        r = {"City": 52, "Airfield": 40, "Town": 44}.get(name, 22)
        if name == "City":  # Its blocks.
            for i in range(-2, 3):
                for j in range(-1, 2):
                    a, b = x + i * 24, y + j * 28
                    d.rectangle((a - 8, b - 10, a + 8, b + 10), fill=(58, 42, 32, 200) if (i + j) % 2 else None, outline=ink, width=3)
        elif name == "Airfield":
            stroke([(x - 46, y + 22), (x + 46, y - 22)], ink, 9)
            stroke([(x - 30, y - 22), (x + 30, y + 26)], ink, 7)
        elif name == "Town":  # A wall with its towers.
            pts = [(x + 40 * math.cos(math.pi / 4 * i + 0.39), y + 40 * math.sin(math.pi / 4 * i + 0.39)) for i in range(9)]
            stroke(pts, ink, 8)
            for a, b in pts[:8]:
                d.rectangle((a - 7, b - 7, a + 7, b + 7), fill=ink)
            for a, b in ((-12, 8), (10, -6), (4, 14)):
                d.polygon([(x + a - 9, y + b + 6), (x + a, y + b - 8), (x + a + 9, y + b + 6)], fill=ink)
        elif name == "Pyramid":
            stroke([(x - 30, y + 20), (x, y - 26), (x + 30, y + 20), (x - 30, y + 20)], ink, 6)
            stroke([(x, y - 26), (x + 9, y + 20)], ink, 4)
        elif name == "RadioTower":
            stroke([(x - 14, y + 24), (x, y - 30), (x + 14, y + 24)], ink, 6)
            stroke([(x - 9, y + 4), (x + 9, y + 4)], ink, 5)
        elif name == "PowerPlant":
            for s in (-17, 17):
                d.polygon([(x + s - 13, y + 22), (x + s - 7, y - 22), (x + s + 7, y - 22), (x + s + 13, y + 22)], fill=(70, 52, 38, 160), outline=ink, width=4)
        elif name == "Camp":
            for s in (-20, 20, 0):
                d.polygon([(x + s - 20, y + 18), (x + s, y - 18 - 8 * (s == 0)), (x + s + 20, y + 18)], fill=(176, 128, 52, 255), outline=ink, width=5)
        elif name in ("Quarry", "Cave", "Bunker"):
            stroke([(x - 24, y + 16), (x - 14, y - 14), (x + 14, y - 14), (x + 24, y + 16)], ink, 7)
            stroke([(x - 32, y + 16), (x + 32, y + 16)], ink, 6)
        else:
            d.rectangle((x - r, y - r * 0.75, x + r, y + r * 0.75), outline=ink, width=6)
            stroke([(x - r, y - r * 0.75), (x + r, y + r * 0.75)], ink, 4)
        words = NAMES.get(name, "TOWN")
        f = font(40 if name in ("City", "Town", "Camp", "Airfield") else 34)
        w = d.textlength(words, font=f)
        tx, ty = min(max(x - w / 2, 40), W - w - 40), y + {"City": 54, "Town": 56, "Coliseum": 50, "Pyramid": 44}.get(name, 34)
        if name in ("Outpost", "Cave"):
            ty = y - 82 if name == "Cave" else ty
        d.text((tx, ty), words, font=f, fill=ink, stroke_width=5, stroke_fill=(206, 182, 138, 150))
    d.text((W - 118, 46), "N", font=font(52), fill=ink)
    stroke([(W - 98, 190), (W - 98, 122)], ink, 7)
    for s in (-1, 1):
        stroke([(W - 98, 118), (W - 98 + s * 16, 144)], ink, 6)
    im.paste(over, (0, 0), over.filter(ImageFilter.GaussianBlur(0.8)))
    im = im.point([round(255 * 0.8 * (v / 255) ** 1.45) for v in range(256)] * 3)  # The lamps are close to it.
    im.resize((W // 2, H // 2), Image.LANCZOS).save(OUT + ".png")


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
    except ImportError:
        writing()
    else:
        ground()
