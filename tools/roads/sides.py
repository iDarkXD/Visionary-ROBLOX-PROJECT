"""What there is beside the roads: guard rails, signs, lamps, poles with their wires, hoardings, and the round squares."""

import math

import numpy as np

import kit
import land
import net as nets
import shapes
from net import net
from spans import floor, frame, tilt
from ways import CRATERS, fix, noise, seed, tube, zone

BUSY = []  # (x, y, radius): what is already taken beside the roads.


def free(x, y, r):
    return all((x - a) ** 2 + (y - b) ** 2 > (r + q) ** 2 for a, b, q in BUSY)


def far_from_roads(x, y, own, gap):
    """Whether no other road passes within `gap` of its edge."""
    for r in net().roads.values():
        if r is own:
            continue
        if np.min(np.hypot(r.p[:, 0] - x, r.p[:, 1] - y)) < r.half + gap + 8:
            return False
    for q in net().rotaries.values():
        if abs(math.hypot(x - q["at"][0], y - q["at"][1]) - q["r"]) < nets.RING + gap:
            return False
    for v in net().data["lots"].values():
        if math.hypot(x - v["at"][0], y + v["at"][1]) < max(v["half"]) + gap * 0.7:
            return False
    return True


# ------------------------------------------------------------------------------- Guard rails


def steep(r, s, side):
    """Whether the ground falls beside it, or it turns so much that there should be a rail."""
    x, y, z = r.at(s, side * (r.half + 26))
    drop = z - float(nets.native(np.array([x]), np.array([y]))[0][0])
    return drop


def rails(k):
    for r in net().roads.values():
        if r.cls == "track":
            continue
        rng = np.random.default_rng(seed(r.key, 21))
        n = int((r.end - r.start) / 12)
        ss = np.linspace(r.start, r.end, n + 1)
        curve = np.convolve(np.gradient(np.unwrap(np.arctan2(*r.way(ss)))) / 12, np.ones(5) / 5, "same") if n > 6 else np.zeros(n + 1)
        for side in (-1, 1):
            want = []
            for i in range(n):
                s = (ss[i] + ss[i + 1]) / 2
                near = any(a - 70 < s < b + 70 for q, a, b in r.structures)
                on = any(a - 14 < s < b + 14 for q, a, b in r.structures)
                bend = side * curve[i] < -1 / 330  # It is at the outer side of the bend.
                drop = steep(r, s, side)
                ok = not on and r.open(s, side, 8) and (near or (r.cls == "highway" and r.key != "x" and noise(seed(r.key, 9))(s + side * 3000, 320) > -0.45) or bend or drop > 6)
                want.append(ok)
            for i in range(1, n - 1):  # No lonely pieces.
                if want[i] and not want[i - 1] and not want[i + 1]:
                    want[i] = False
            hit = 0
            for i in range(n):
                if not want[i]:
                    continue
                s = (ss[i] + ss[i + 1]) / 2
                if hit == 0 and rng.random() < 0.05:
                    hit = int(rng.integers(1, 4))
                rail(k, r, ss[i], ss[i + 1], side, rng, bent=hit > 0, first=not want[i - 1] if i else True, last=not want[i + 1] if i < n - 1 else True)
                hit = max(0, hit - 1)


def rail(k, r, a, b, side, rng, bent, first, last):
    lat = side * (r.half + 1.5)
    g = k.of(zone(r, (a + b) / 2)).ghost()
    mat = "guard" if rng.random() < 0.62 else "guard_old"
    prof = [(0.0, 1.7), (-0.42, 2.05), (-0.1, 2.4), (-0.42, 2.75), (0.0, 3.1), (0.12, 2.4)]
    if bent and rng.random() < 0.35:
        return
    out = rng.uniform(1.0, 3.2) if bent else 0
    rings = []
    for s, o, d in ((a - 0.15, 0, 1.2 if first else 0), ((a + b) / 2, out, 0), (b + 0.15, 0, 1.2 if last else 0)):
        rings.append([tuple(r.at(s, lat + side * (o - x)) + (0, 0, z - o * 0.3 - d)) for x, z in prof])
    tube(g, mat, rings)
    for s, o in ((a, 0), ((a + b) / 2, out)):
        x, y, z = r.at(s, lat + side * (0.45 + o))
        f = g.to(x, y, z, r.yaw(s) + 180)
        f.box("guard_old", -0.25, -0.35, -3, 0.25, 0.35, 2.9 - o * 0.35)
    if not bent:
        f = frame(k, r, (a + b) / 2, lat)
        f.collide(-0.4, -(b - a) / 2, -0.6, 0.4, (b - a) / 2, 3.1)


# ------------------------------------------------------------------------------- Signs


def arrow(g, mat, x, z, size, way):
    """Flat on a panel that looks to -y. way: degrees, 0 is up (straight on), 90 to the right."""
    a = math.radians(way)
    c, s = math.cos(a), math.sin(a)
    shape = [(-0.13, -0.5), (0.13, -0.5), (0.13, 0.08), (0.42, 0.08), (0, 0.55), (-0.42, 0.08), (-0.13, 0.08)]
    pts = [(x + (p * c + q * s) * size, -0.06, z + (-p * s + q * c) * size) for p, q in shape]
    g.ghost().mesh(mat, pts, [(0, 1, 2, 6), (2, 3, 4), (2, 4, 6), (4, 5, 6)])


def panel(k, lines, size=2.0, back="sign_road", ink="sign_ink", title=None):
    """A board that looks to -y: its middle below is the origin. lines: (words, degrees of the arrow or None). Gives its width and height."""
    longest = max(len(w) for w, _ in lines)
    wide = longest * size * 0.62 + size * 3.4
    high = len(lines) * size * 1.55 + size * 0.7 + (size * 1.4 if title else 0)
    k.box(back, -wide / 2, 0, 0, wide / 2, 0.3, high, 0.08, solid=False)
    g = k.ghost()
    g.box("sign_back", -wide / 2 + 0.1, 0.3, 0.1, wide / 2 - 0.1, 0.42, high - 0.1)
    e = size * 0.1
    for z in (0.18, high - 0.18 - e):
        g.box(ink, -wide / 2 + 0.2, -0.04, z, wide / 2 - 0.2, 0, z + e)
    for x in (-wide / 2 + 0.2, wide / 2 - 0.2 - e):
        g.box(ink, x, -0.04, 0.18, x + e, 0, high - 0.18)
    for i, (w, a) in enumerate(lines):
        z = high - (size * 1.4 if title else 0) - (i + 1) * size * 1.55 + size * 0.1
        if a is None:
            g.text(ink, w, 0, 0, z, size)
        else:
            left = a in (270, 315)
            x = (-1 if left else 1) * (wide / 2 - size * 1.1)
            arrow(g, ink, x, z + size * 0.38, size * 1.15, a)
            g.text(ink, w, (1 if left else -1) * size * 0.8, 0, z, size)
    if title:
        g.box("sign_yellow", -wide / 2 + 0.4, -0.05, high - size * 1.75, wide / 2 - 0.4, 0, high - 0.4)
        g.text("sign_black", title, 0, -0.05, high - size * 1.45, size * 0.8)
    return wide, high


def facing(k, r, s, way, lat):
    """Beside a road, looking at who comes along it. way: 1 for those who go with s."""
    x, y, z = r.at(s, lat)
    return k.of(zone(r, s)).to(x, y, z, r.yaw(s) + (0 if way < 0 else 180))


def post_sign(k, r, s, way, lines, size=1.7, high=8.0, back="sign_road", title=None, lean=0.0, ink="sign_ink"):
    """On two posts, at the right of who reads it."""
    longest = max(len(w) for w, _ in lines)
    wide = longest * size * 0.62 + size * 3.4
    lat = way * (r.half + 6 + wide / 2)
    f = facing(k, r, s, way, lat)
    x, y = f.m[0, 3], f.m[1, 3]
    BUSY.append((x, y, wide / 2 + 2))
    if lean:
        a = math.radians(lean)
        m = np.eye(4)
        m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
        f = f.tilt(m)
    g = f.to(0, 0, high)
    w, h = panel(g, lines, size, back, ink, title)
    for q in (-1, 1):
        p = f.m[:3, :3] @ np.array([q * w * 0.32, 0.7, 0]) + f.m[:3, 3]
        low = floor(p[0], p[1]) - f.m[2, 3]
        f.box("guard_old", q * w * 0.32 - 0.35, 0.4, low - 3, q * w * 0.32 + 0.35, 1.0, high + h - 0.4)
    f.collide(-w / 2, 0, high, w / 2, 0.4, high + h)


def gantry(k, r, s, way, boards, broken=False):
    """A frame over one of the ways of the highway, with its boards. boards: (lat from the middle, lines)."""
    f = facing(k, r, s, way, 0)  # Its x goes to the right of who reads.
    inner, outer = 1.0, r.half + 5
    top = 29.0
    g = f.ghost()
    for x in (inner, outer):
        p = f.m[:3, :3] @ np.array([x, 0, 0]) + f.m[:3, 3]
        low = -1 if x == inner else floor(p[0], p[1]) - f.m[2, 3] - 3
        if x == inner:
            f.box("jersey_old", x - 1.3, -2.4, -1, x + 1.3, 2.4, 4.6)
        else:
            f.box("pier", x - 2, -2.6, low, x + 2, 2.6, 0.8)
        for y in (-1.4, 1.4):
            f.box("steel_grey", x - 0.45, y - 0.45, low + 2, x + 0.45, y + 0.45, top + 3.4)
        n = 5
        for i in range(n):
            z0, z1 = 5 + (top - 5) * i / n, 5 + (top - 5) * (i + 1) / n
            g.beam("steel_grey", (x, -1.4 if i % 2 else 1.4, z0), (x, 1.4 if i % 2 else -1.4, z1), 0.35)
    for y in (-1.4, 1.4):
        for z in (top, top + 3.4):
            g.box("steel_grey", inner, y - 0.35, z - 0.35, outer, y + 0.35, z + 0.35)
        n = 9
        for i in range(n):
            x0, x1 = inner + (outer - inner) * i / n, inner + (outer - inner) * (i + 1) / n
            g.beam("steel_grey", (x0, y, top if i % 2 else top + 3.4), (x1, y, top + 3.4 if i % 2 else top), 0.32)
    f.collide(inner, -1.6, top, outer, 1.6, top + 3.6)
    for x, lines in boards:
        q = f.to(x, -2.1, top - 1.6)
        w, h = panel(q, lines, 1.9)
        for e in (-1, 1):
            g.box("steel_dark", x + e * w * 0.3 - 0.2, -1.8, top - 0.6, x + e * w * 0.3 + 0.2, -1.3, top + 3)
        f.collide(x - w / 2, -2.1, top - 1.6, x + w / 2, -1.6, top - 1.6 + h)


N, E, S, W = 0, 90, 180, 270
L, R = 270, 90
SIGNS = {  # road: (s, way, lines)
    "A1a": [(560, 1, [("LAS VEGAS", 0), ("AIR BASE", L), ("TOWN", 0)])],
    "A2a": [(250, -1, [("CITY", R), ("LAS VEGAS", 0), ("TOWN", 0)]), (1180, 1, [("POWER PLANT", R), ("AIR BASE", 0)]), (1600, -1, [("POWER PLANT", L), ("CITY", 0)])],
    "A2": [(230, -1, [("CITY", R), ("POWER PLANT", 0)]), (1150, 1, [("AIR BASE", 0), ("FACTORIES", L)])],
    "R1": [(200, 1, [("POWER PLANT", 0), ("FOREST ROAD", R)])],
    "R2": [(230, -1, [("CITY", 0), ("AIR BASE", R)])],
    "R3": [(960, 1, [("AIR BASE", L), ("POWER PLANT", 0)]), (330, -1, [("CITY CENTER", 0)])],
    "R4": [(230, -1, [("CITY", 0), ("AIR BASE", R)]), (820, 1, [("TOWN", 0)])],
    "R5": [(330, 1, [("COLISEUM", 0), ("FARMS", R)]), (1080, 1, [("FARMS", R), ("COLISEUM", 0)]), (330, -1, [("TOWN", 0)])],
    "R6": [(160, 1, [("CITY", R), ("LAS VEGAS", L)]), (900, 1, [("PYRAMID", 0)]), (640, -1, [("CITY", L), ("LAS VEGAS", R)]), (1480, 1, [("JUNKYARD", L), ("PYRAMID", 0)])],
    "R7": [(200, 1, [("FARMS", R), ("JUNKYARD", 0)]), (1960, 1, [("CITY", R), ("LAS VEGAS", L)])],
    "R10": [(420, 1, [("SNOW ROAD", 0), ("POWER PLANT", L)]), (200, -1, [("TOWN", 0)])],
    "R11": [(2100, 1, [("RADIO TOWER", L)]), (2640, -1, [("RADIO TOWER", R)])],
    "R12": [(960, 1, [("LAS VEGAS", R), ("SNOW ROAD", 0)]), (2980, 1, [("SNOW ROAD", L)]), (1420, -1, [("LAS VEGAS", L), ("COLISEUM", 0)])],
    "R14": [(3100, 1, [("LAS VEGAS", 0)]), (330, -1, [("COLISEUM", L)])],
    "R20": [(560, 1, [("MINE", 0), ("AIR BASE", R)]), (1060, -1, [("FACTORIES", R), ("AIR BASE", 0)])],
    "R22": [(2480, 1, [("AIR BASE", L), ("CITY", R)])],
    "R23": [(110, 1, [("FACTORIES", R), ("QUARRY", 0)]), (1330, 1, [("RUINS", L), ("QUARRY", 0)]), (460, -1, [("CITY", 0), ("FACTORIES", L)])],
    "R21": [(180, 1, [("QUARRY", 0)])],
}
GANTRIES = {
    "A1": [(330, -1, [(22, [("CITY", 0), ("AIR BASE", 45)])]), (700, 1, [(14, [("LAS VEGAS", 0)]), (33, [("TOWN", 45)])]), (2300, -1, [(14, [("CITY", 0)]), (33, [("TOWN", 45)])]), (4700, 1, [(14, [("LAS VEGAS", 0)]), (33, [("JUNKYARD", 45)])]), (6900, -1, [(22, [("CITY", 0), ("JUNKYARD", 0)])])],
    "A2a": [(2060, 1, [(22, [("AIR BASE", 0), ("POWER PLANT", 0)])])],
    "A1b": [(250, 1, [(14, [("LAS VEGAS", 0)]), (33, [("AIR BASE", 45)])])],
}
BOARDS = [  # road, s, side, way, what it says, colour of the board and of the letters
    ("A1", 1250, 1, 1, ["FIZZLE COLA", "SO COLD IT BITES"], "sign_red", "sign_ink"), ("A1", 2900, -1, 1, ["LAS VEGAS", "THE NIGHT NEVER ENDS"], "sign_black", "sign_yellow"),
    ("A1", 3900, 1, 1, ["MESA MOTEL", "CLEAN BEDS  COLD AIR"], "sign_teal", "sign_ink"), ("A1", 6150, -1, 1, ["LAST GAS", "BEFORE THE CLIMB"], "sign_yellow", "sign_black"),
    ("A2a", 900, 1, -1, ["EVACUATION ROUTE", "KEEP RIGHT  DO NOT STOP"], "sign_orange", "sign_black"), ("R5", 2450, 1, 1, ["COLISEUM", "FIGHT NIGHT  EVERY FRIDAY"], "sign_red", "sign_yellow"),
    ("R12", 700, 1, 1, ["SNOW CHAINS", "FROM HERE ON"], "sign_blue", "sign_ink"), ("R3", 620, -1, -1, ["SUNSET HOMES", "MOVE IN TODAY"], "sign_teal", "sign_ink"), ("R14", 1900, -1, 1, ["VEGAS  VEGAS", "YOU ARE ALMOST THERE"], "sign_black", "sign_orange"),
]


def hoarding(k, r, s, side, way, lines, back, ink, i):
    """A big board on posts, with torn sheets."""
    rng = np.random.default_rng(i + 40)
    lat = side * (r.half + 46)
    f = facing(k, r, s, way, lat).to(0, 0, 0, -side * way * 14)
    x, y = f.m[0, 3], f.m[1, 3]
    if not far_from_roads(x, y, r, 30):
        print("no place for the hoarding", lines[0])
        return
    BUSY.append((x, y, 26))
    base = floor(x, y) - f.m[2, 3]
    w, h, z = 44, 17, base + 13
    g = f.ghost()
    for q in (-16, -5.3, 5.3, 16):
        p = f.m[:3, :3] @ np.array([q, 2.2, 0]) + f.m[:3, 3]
        low = floor(p[0], p[1]) - f.m[2, 3]
        f.box("guard_old", q - 0.7, 1.5, low - 4, q + 0.7, 2.9, z + h - 1)
        g.beam("guard_old", (q, 7.5, low - 1), (q, 2.6, z + h * 0.55), 0.6)
    for zz in (z + 1, z + h * 0.5, z + h - 1):
        g.box("guard_old", -w / 2, 1.0, zz - 0.35, w / 2, 1.5, zz + 0.35)
    n = 8
    lost = set(rng.choice(np.arange(n), 1 + i % 2, replace=False)) if i % 3 else set()
    for j in range(n):  # Its sheets: some have come off
        x0, x1 = -w / 2 + w * j / n, -w / 2 + w * (j + 1) / n
        if j in lost and j in (0, 1, n - 1, n - 2):
            g.box("sign_back", x0 + 0.05, 0.6, z, x1 - 0.05, 0.9, z + h * rng.uniform(0.2, 0.5))
            continue
        g.box(back, x0 + 0.03, 0.6, z, x1 - 0.03, 1.0, z + h)
    f.collide(-w / 2, 0.6, z, w / 2, 1.2, z + h)
    size = min(5.4, w * 0.84 / (len(lines[0]) * 0.62))
    g.text(ink, lines[0], 0, 0.6, z + h * 0.5, size, font="IMPACT")
    g.text(ink, lines[1], 0, 0.6, z + h * 0.2, min(2.4, w * 0.84 / (len(lines[1]) * 0.6)))
    g.box("steel_dark", -w / 2, -2.4, z - 0.5, w / 2, 0.6, z - 0.2)  # The walkway of who changes them.
    for q in (-15, -5, 5, 15):
        g.beam("steel_dark", (q, 0.6, z + h), (q, -4.6, z + h + 1.6), 0.25)
        g.box("steel_dark", q - 1, -5.4, z + h + 1.2, q + 1, -4.4, z + h + 2)


def signs(k):
    for key, some in SIGNS.items():
        r = net().roads[key]
        for i, (s, way, lines) in enumerate(some):
            if r.start + 10 < s < r.end - 10 and not any(a - 12 < s < b + 12 for _, a, b in r.structures) and r.open(s, way, 14):
                post_sign(k, r, s, way, lines, 2.0 if r.cls == "highway" else 1.6, lean=(0, 0, -7, 0, 9)[(i + len(key) + int(s)) % 5])
            else:
                print("no place for the sign", key, s, lines)
    for key, some in GANTRIES.items():
        r = net().roads[key]
        for s, way, boards in some:
            gantry(k, r, s, way, boards)
    for i, (key, s, side, way, lines, back, ink) in enumerate(BOARDS):
        hoarding(k, net().roads[key], s, side, way, lines, back, ink, i)
    for r in net().roads.values():  # Bends, and how fast.
        if r.cls != "road":
            continue
        rng = np.random.default_rng(seed(r.key, 31))
        s = r.start + 200
        while s < r.end - 200:
            t = np.array(r.way(s - 40)), np.array(r.way(s + 40))
            turn = float(t[0][0] * t[1][1] - t[0][1] * t[1][0])
            if abs(turn) > 0.32 and not any(a - 60 < s < b + 60 for _, a, b in r.structures):
                side = 1 if turn > 0 else -1  # The outer side.
                for d in (-44, -22, 0, 22, 44):
                    if rng.random() < 0.78 and r.open(s + d, side, 10):
                        chevron(k, r, s + d, side)
                s += 260
            else:
                s += 30


def chevron(k, r, s, side):
    x, y, z = r.at(s, side * (r.half + 5))
    if not free(x, y, 2):
        return
    BUSY.append((x, y, 2))
    f = k.of(zone(r, s)).to(x, y, z, r.yaw(s) + (90 if side < 0 else -90))
    low = floor(x, y) - z
    g = f.ghost()
    g.box("guard_old", -0.2, 0.2, low - 2, 0.2, 0.5, 6.4)
    g.box("sign_yellow", -1.5, 0, 3.4, 1.5, 0.2, 6.6)
    g.box("sign_yellow", -1.5, 0.5, 3.4, 1.5, 0.7, 6.6)
    for y0, e in ((-0.04, 1), (0.74, -1)):
        p = [(-0.9, 3.8), (0.1, 3.8), (0.9, 5.0), (0.1, 6.2), (-0.9, 6.2), (-0.1, 5.0)]
        pts = [(a, y0, b) for a, b in p]
        g.mesh("sign_black", pts, [(0, 1, 2, 5), (5, 2, 3, 4)] if e > 0 else [(5, 2, 1, 0), (4, 3, 2, 5)])


# ------------------------------------------------------------------------------- Lamps and wires


def props(store):
    p = kit.prop(store, "MastLamp")  # In the median: two arms.
    g = p.ghost()
    p.box("pier", -1.4, -1.4, -2, 1.4, 1.4, 4.4)
    g.rod("steel_grey", (0, 0, 4.4), (0, 0, 33), 0.55, 0.32, 8)
    p.collide(-0.5, -0.5, 4.4, 0.5, 0.5, 33)
    for s in (-1, 1):
        g.rod("steel_grey", (0, 0, 32.6), (s * 8, 0, 34.4), 0.24, 0.18, 6)
        g.box("steel_dark", s * 7.4, -0.6, 34.1, s * 11, 0.6, 34.8, 0.1)
        g.box("radome_old", s * 7.8, -0.45, 33.95, s * 10.6, 0.45, 34.1)
    p = kit.prop(store, "MastLampBroken")
    g = p.ghost()
    p.box("pier", -1.4, -1.4, -2, 1.4, 1.4, 4.4)
    g.rod("guard_old", (0, 0, 4.4), (0.3, 0.2, 14), 0.55, 0.5, 8)
    g.rod("guard_old", (0.3, 0.2, 13.6), (3.4, 9, 5.2), 0.48, 0.42, 8)
    g.rod("guard_old", (3.4, 9, 5.2), (4.4, 13.5, 0.3), 0.42, 0.32, 8)
    p.collide(-0.6, -0.6, 4.4, 0.6, 0.6, 14)
    p = kit.prop(store, "WoodPole")  # Its arm is along x.
    g = p.ghost()
    g.rod("pole_wood", (0, 0, -4), (0, 0, 36), 0.75, 0.5, 8)
    p.collide(-0.6, -0.6, -2, 0.6, 0.6, 36)
    for z, w in ((33.4, 5.5), (30.2, 4.2)):
        g.box("pole_dark", -w, 0.5, z, w, 1.0, z + 0.7)
        for x in (-w + 0.6, -w * 0.45, w * 0.45, w - 0.6):
            g.rod("ceramic", (x, 0.75, z + 0.7), (x, 0.75, z + 1.5), 0.22, 0.16, 6)
        for q in (-1, 1):
            g.beam("guard_old", (0, 0.75, z - 1.8), (q * w * 0.6, 0.75, z), 0.18)
    p = kit.prop(store, "PoleTransformer").ghost()
    p.rod("steel_grey", (0, -1.5, 24.4), (0, -1.5, 28.2), 1.15, sides=12)
    p.box("steel_dark", -0.3, -0.6, 25, 0.3, 0, 27.6)
    for x in (-0.5, 0.5):
        p.rod("ceramic", (x, -1.5, 28.2), (x, -1.5, 29.3), 0.18, 0.12, 6)
    p = kit.prop(store, "KmPost").ghost()
    p.box("jersey", -0.55, -0.3, -1.5, 0.55, 0.3, 2.8, 0.1)
    p.box("sign_red", -0.57, -0.32, 2.0, 0.57, 0.32, 2.5)


POLES = {"R3": 1, "R4": -1, "R5": 1, "R6": -1, "R8": 1, "R9": -1, "R10": 1, "R12": -1, "R14": 1, "R16": -1, "R20": 1, "R22": -1, "R23": 1, "R11": 1, "R7": 1}


def wires(k, a, b, yaw_a, yaw_b, rng, z):
    """Between two poles: three wires that hang."""
    g = k.ghost()
    for x, h in ((-4.9, 34.9), (4.9, 34.9), (-2.4, 31.7)):
        ends = []
        for p, yaw in ((a, yaw_a), (b, yaw_b)):
            t = math.radians(yaw)
            ends.append(np.array([p[0] + math.cos(t) * x - math.sin(t) * 0.75, p[1] + math.sin(t) * x + math.cos(t) * 0.75, p[2] + h]))
        sag = np.linalg.norm(ends[1] - ends[0]) * 0.035
        n = 5
        pts = [ends[0] + (ends[1] - ends[0]) * i / n - (0, 0, sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
        for p, q in zip(pts, pts[1:]):
            g.rod("wire", p, q, 0.09, sides=3, caps=False)


def poles(k):
    for key, side in POLES.items():
        r = net().roads[key]
        rng = np.random.default_rng(seed(key, 41))
        before = None
        s = r.start + 60
        while s < r.end - 50:
            lat = side * (r.half + 17)
            x, y, _ = r.at(s, lat)
            blocked = any(a - 8 < s < b + 8 for _, a, b in r.structures) or not r.open(s, side, 12) or not far_from_roads(x, y, r, 6) or not free(x, y, 3) or not np.isnan(nets.graded(np.array([x]), np.array([y]))[1][0])
            if blocked:
                s += 26
                if before is not None and s - before[3] > 175:
                    before = None
                continue
            z = floor(x, y)
            yaw = r.yaw(s)
            BUSY.append((x, y, 3))
            g = k.of(zone(r, s))
            dice = rng.random()
            if dice < 0.07:  # It fell away from the road.
                turn = rng.uniform(-0.5, 0.5)
                tx, ty = r.way(s)
                ox, oy = (ty * side, -tx * side)
                dx, dy = ox * math.cos(turn) - oy * math.sin(turn), ox * math.sin(turn) + oy * math.cos(turn)
                line = [np.array([x + dx * q, y + dy * q, floor(x + dx * q, y + dy * q) + 0.45]) for q in (2.5, 18, 34)]
                for q in (0, 1):
                    g.ghost().rod("pole_wood", line[q], line[q + 1], 0.72 - q * 0.1, 0.62 - q * 0.1, 8)
                tip = line[2] + (line[1] - line[2]) * 0.12
                g.ghost().beam("pole_dark", tip + (-dy * 4.2, dx * 4.2, 0.3), tip - (-dy * 4.2, dx * 4.2, -0.3), 0.5, 0.7)
                g.to(x, y, z).ghost().rod("pole_wood", (0, 0, -3), (0.2, 0, 2.6), 0.78, 0.7, 8)
                before = None
            else:
                lean = rng.normal(0, 1.6) if dice > 0.2 else rng.uniform(4, 9) * side
                f = g.to(x, y, z, yaw)
                a = math.radians(lean)
                m = np.eye(4)
                m[:3, :3] = [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]
                straight = abs(lean) < 3.9
                (f if straight else f.tilt(m)).put("WoodPole", 0, 0, 0)
                if straight and rng.random() < 0.16:
                    f.put("PoleTransformer", 0, 0, 0)
                if straight and before is not None and s - before[3] < 190 and rng.random() < 0.86:
                    d = abs((yaw - before[4] + 180) % 360 - 180)
                    if d < 60:
                        wires(g, before[:3], (x, y, z), before[4], yaw, rng, z)
                before = (x, y, z, s, yaw) if straight else None
            s += rng.uniform(100, 125)


def lamps(k):
    for key, a, b in (("A1b", 90, 420), ("A1", 80, 1500), ("A2a", 90, 1200), ("A1", 6800, 7180), ("A1a", 60, 560)):
        r = net().roads[key]
        rng = np.random.default_rng(seed(key, 51))
        for s in np.arange(a, min(b, r.end - 20), 118):
            if any(p - 6 < s < q + 6 for p, q, _ in r.mouths) or any(p - 6 < s < q + 6 for p, q in __import__("ways").GAPS.get(key, ())) or any(abs(s - c) < q + 8 and abs(l) < q + 6 for c, l, q in CRATERS.get(key, ())) or any(abs(s - g[0]) < 12 for g in GANTRIES.get(key, ())):
                continue
            x, y, z = r.at(s)
            k.of(zone(r, s)).to(x, y, z, r.yaw(s)).put("MastLampBroken" if rng.random() < 0.14 else "MastLamp", 0, 0, 0)
    for r in net().roads.values():
        if r.cls in ("track", "ramp"):
            continue
        for i, s in enumerate(np.arange(500, r.end - 60, 500)):
            if s > r.start and not any(p - 5 < s < q + 5 for _, p, q in r.structures) and r.open(s, 1, 6):
                x, y, _ = r.at(s, r.half + 3.6)
                if free(x, y, 1):
                    f = k.of(zone(r, s)).to(x, y, floor(x, y), r.yaw(s) + 180)
                    f.put("KmPost", 0, 0, 0)
                    f.ghost().text("sign_black", str(i + 1), 0, -0.31, 0.9, 0.9)


def islands(k):
    """The middle of the round squares: a hill with what is left of a monument, and the flagpoles of who was here last."""
    for name, q in net().rotaries.items():
        (x, y), rad, z = q["at"], q["r"], q["z"]
        rng = np.random.default_rng(seed(name, 3))
        g = k.of(name)
        inner = rad - nets.RING - 6
        for i in range(26 if rad > 150 else 14):  # Stones and bushes
            a, l = rng.uniform(0, 6.28), rng.uniform(34, inner - 8)
            shapes.chunk(g.ghost(), rng, "rock", x + math.cos(a) * l, y + math.sin(a) * l, z - 0.8, rng.uniform(1.5, 5), flatness=0.8)
        for i in range(18 if rad > 150 else 10):
            a, l = rng.uniform(0, 6.28), rng.uniform(30, inner - 6)
            g.put("Shrub", x + math.cos(a) * l, y + math.sin(a) * l, z - 0.55, rng.uniform(0, 360), rng.uniform(0.8, 1.5))
        shapes.ring(g, "slab", x, y, 0.1, 26, z - 2, z + 0.4, 28)
        shapes.ring(g, "jersey", x, y, 26, 27.5, z - 2, z + 1.8, 28, solid=True)
        if rad > 150:  # An arch that joined the city with the desert: half of it has fallen.
            f = g.to(x, y, z + 0.4, 20)
            for e in (-1, 1):
                f.box("pier", e * 17 - 4, -4, 0, e * 17 + 4, 4, 5)
            pts = lambda t: (17 * math.cos(t), 0, 5 + 34 * math.sin(t))
            ang = np.linspace(0, math.pi, 23)
            for e in (-1.6, 1.6):
                for i, (a, b) in enumerate(zip(ang, ang[1:])):
                    if i > 14:
                        break
                    p, w = np.array(pts(a)) + (0, e, 0), np.array(pts(b)) + (0, e, 0)
                    f.ghost().beam("girder_red" if i % 3 else "girder_rust", p, w, 1.5, 1.5)
                    f.ghost().beam("guard_old", (p[0], -1.6, p[2]), (w[0], 1.6, w[2]), 0.5)
            for i, (a, b) in enumerate(zip(ang[19:], ang[20:])):
                for e in (-1.6, 1.6):
                    f.ghost().beam("girder_rust", np.array(pts(a)) + (0, e, 0), np.array(pts(b)) + (0, e, 0), 1.5)
            for e in (-1.6, 1.6):  # What fell lies there.
                f.ghost().beam("girder_rust", (-14, 6 + e, 0.8), (3, 15 + e, 0.8), 1.5)
                f.ghost().beam("girder_rust", (3, 15 + e, 0.8), (9, 20 + e, 4.2), 1.5)
            f.collide(-15, 4, 0, 4, 17, 1.8)
            for i in range(10):
                shapes.chunk(f.ghost(), rng, "rubble", rng.uniform(-20, 6), rng.uniform(-10, 18), 0, rng.uniform(1, 4))
        else:  # A mast of the militia over a base of sandbags.
            f = g.to(x, y, z + 0.4)
            f.rod("steel_grey", (0, 0, 0), (0, 0, 44), 0.6, 0.35, 10)
            f.collide(-0.6, -0.6, 0, 0.6, 0.6, 44)
            f.box("pier", -3, -3, 0, 3, 3, 2.4, 0.2)
            f.ghost().mesh("canvas", [(0.5, 0, 42), (9, 0.8, 40), (12.5, -0.6, 37.5), (10, 0.4, 35), (13, 0, 32.4), (6, -0.5, 32.8), (0.5, 0, 34)], [(0, 6, 5, 1), (1, 5, 3, 2), (5, 4, 3)])
            f.ghost().mesh("canvas", [(0.5, 0, 42), (9, 0.8, 40), (12.5, -0.6, 37.5), (10, 0.4, 35), (13, 0, 32.4), (6, -0.5, 32.8), (0.5, 0, 34)], [(1, 5, 6, 0), (2, 3, 5, 1), (3, 4, 5)])
            for i in range(8):
                a = 45 * i
                if i not in (1, 5):
                    f.to(0, 0, 0, a).put("Sandbags", 0, -14, 0)


def stub(k):
    """The other end of the raised highway of the city: it went on over the river, and it is no longer there."""
    x0, z0 = net().data["ends"]["City High W"]["at"]
    h = net().data["ends"]["City High W"]["height"]
    rng = np.random.default_rng(77)
    y0 = -z0
    g = k.of("Ramal roto")
    w = 36.0
    long = 86
    f = g.to(x0, y0, h, 90)  # y ahead is the west: x is... north to the right.
    ground = lambda x, y: floor(*(f.m[:3, :3] @ np.array([x, y, 0]) + f.m[:3, 3])[:2]) - h
    edge = lambda x: long - 10 + 7 * math.sin(x * 0.21) + 4 * math.sin(x * 0.63 + 1)
    xs = np.linspace(-w, w, 19)
    top = [(x, 0) for x in xs] + [(x, edge(x)) for x in xs[::-1]]
    shapes.flat(f.ghost(), "tar_3", top, -1.9, 0.0, under="bridge_dark")
    f.collide(-w, 0, -1.9, w, long - 14, 0)
    for x in np.linspace(-w + 5, w - 5, 7):
        f.box("bridge_dark", x - 1.3, 0, -6.6, x + 1.3, edge(x) - rng.uniform(1, 6), -1.8)
    for e in (-1, 1):
        f.box("bridge_wall", e * (w - 0.8) - 0.8, 0, -0.1, e * (w - 0.8) + 0.8, long - 18 - 6 * (e > 0), 3.2)
        for y in range(8, 60, 12):
            f.ghost().box("line_yellow" if e > 0 else "line_white", e * 14 - 0.6, y, 0.01, e * 14 + 0.6, y + 7, 0.05)
    for y in (26, 66):
        for x in (-23, 0, 23):
            low = ground(x, y)
            f.drum("pier", x, y, low - 6, 3, -9.9 - low + 6, 14)
            f.box("pier_dark", x - 4.4, y - 4.4, low - 7, x + 4.4, y + 4.4, low + 0.8)
        f.box("bridge_wall", -w, y - 2.8, -10, w, y + 2.8, -6.6)
    for i in range(24):  # Its bars, and what fell.
        x = rng.uniform(-w, w)
        e = edge(x)
        l = rng.uniform(2, 6)
        f.ghost().rod("rebar", (x, e - 1, -0.9), (x + rng.uniform(-1, 1), e + l, -1.4 - rng.uniform(0, 3)), 0.12, sides=5)
    for i in range(12):
        x, y = rng.uniform(-w, w), rng.uniform(80, 120)
        shapes.slab_piece(f, rng, "bridge_wall", x, y, ground(x, y) - 0.4, rng.uniform(8, 18), rng.uniform(6, 12), 1.9, rng.uniform(8, 32), bars=4)
    for i in range(6):  # So that nobody drives on.
        ways_jersey(f.to(-28 + i * 11, 52 + rng.uniform(-2, 2), 0, 90 + rng.uniform(-9, 9)))


def ways_jersey(f):
    from ways import jersey

    jersey(f, 10, "jersey_old")


def build(k):
    props(k.store)
    rails(k)
    signs(k)
    lamps(k)
    poles(k)
    islands(k)
    stub(k)
