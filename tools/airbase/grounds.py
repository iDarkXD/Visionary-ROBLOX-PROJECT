"""What is between the buildings: ground, runway, roads, plaza, control tower, fuel, power and the yards."""

import math

import numpy as np

import kit
import lib
import parts
from hangars import loot
from plan import AIR_GATE, APRON, ROAD, RUNWAY, TAXI, WALL, X, Y

R = ROAD / 2
H1, H2 = 5, -222  # Middle of the roads that go from east to west,
V1, V2 = -135, 135  # and of those from south to north.
SIDE = 556
PLAZA = (0, H2, 37)
HQ = (-112.5, -156.5, 112.5, -23.5)
BLOCKS = [HQ]  # Where buildings put their own floor.
for _x in (-480, -340):
    BLOCKS.append((_x - 61, 29, _x + 61, 131))
for _x in (325, 435):
    BLOCKS.append((_x - 46, 29, _x + 46, 131))
for _x in (225, 365):
    BLOCKS.append((_x - 61, -111, _x + 61, -14))
for _i in range(6):
    BLOCKS.append((-502 + _i * 62 - 24.5, -129.5, -502 + _i * 62 + 24.5, -34.5))
BLOCKS += [(-371.5, -195.5, -322.5, -142.5), (-490.5, -175.5, -451.5, -142.5), (-242.5, -175.5, -203.5, -142.5)]  # The mess hall and the wash blocks: barracks.MESS and WASH.
BLOCKS += [(84.4, -209, 106.2, -156.5), (-120.4, -131.9, -112.5, -89.5)]  # The way down to the loading bay and the emergency stairs: hq.RAMP and ESCAPE.
WALKS = []  # Where the ground is a sidewalk: ground() fills it.

ROADS = [
    (-R, -560, R, H2 - 30),
    (-SIDE - R, H2 - R, SIDE + R, H2 + R),
    (-SIDE - R, H1 - R, SIDE + R, H1 + R),
    (V1 - R, H2 + R, V1 + R, APRON[0]),
    (V2 - R, H2 + R, V2 + R, APRON[0]),
    (-SIDE - R, H2 + R, -SIDE + R, H1 - R),
    (SIDE - R, H2 + R, SIDE + R, H1 - R),
    (-SIDE - R, H1 + R, -SIDE + R, 62),
    (-448, -268, -428, H2 - R), (-122, -268, -102, H2 - R), (164, -268, 184, H2 - R), (415, -268, 435, H2 - R),
]
# Ways across the sidewalk that are not roads.
WAYS = [(170, -209, 425, -111), (150, 18, 176, 24), (-30, H2 - 36, 30, -180), (-118, 18, 118, 32), (V1 + R, 60, V1 + R + 8, 90), (V2 - R - 8, 60, V2 - R, 90), (V2 + R, 60, V2 + R + 8, 80), (V1 - R - 8, 60, V1 - R, 84)]
YARDS = {
    "runway": [(-700, RUNWAY[0], 566, RUNWAY[1])],
    "asphalt": ROADS,
    "asphalt_old": [(-560, TAXI[0], 566, TAXI[1])] + [(x - 28, TAXI[1], x + 28, RUNWAY[0]) for x in (-480, 0, 480)] + [(52, -428, 296, -268)],
    "slab": [(-560, APRON[0], 566, APRON[1]), (V1 + R + 6, H1 + R + 6, V2 - R - 6, APRON[0]), (165, -209, 432, -111), (V2 + R + 6, H1 + R + 6, 276, APRON[0]), (300, -428, 566, -268), (-568, -428, -328, -268), (-180, -428, -48, -268), (-280, H1 + R + 6, V1 - R - 6, APRON[0])],
    "gravel": [(-318, -428, -186, -268), (432, -190, 540, -10), (-582, 62, -541, 130), (482, 18, 582, 130)],
}


def cover(rects, minus=()):
    """Pieces that do not overlap: all of rects but what is in minus."""
    xs = sorted({v for r in (*rects, *minus) for v in (r[0], r[2])})
    ys = sorted({v for r in (*rects, *minus) for v in (r[1], r[3])})
    inside = lambda x, y, some: any(r[0] < x < r[2] and r[1] < y < r[3] for r in some)
    done = []
    open_ = {}
    for y0, y1 in zip(ys, ys[1:]):
        y = (y0 + y1) / 2
        spans, at = [], None
        for x0, x1 in zip(xs, xs[1:]):
            x = (x0 + x1) / 2
            if inside(x, y, rects) and not inside(x, y, minus):
                at = x0 if at is None else at
            elif at is not None:
                spans.append((at, x0))
                at = None
        if at is not None:
            spans.append((at, xs[-1]))
        now = {}
        for s in spans:
            now[s] = open_.pop(s, y0)
        for s, start in open_.items():
            done.append((s[0], start, s[1], y0))
        open_ = now
    for s, start in open_.items():
        done.append((s[0], start, s[1], ys[-1]))
    return done


def ground(k):
    k = k.of("Terreno")
    everything = (-700, -570, 640, 480)
    # The basement of the main building goes through it.
    solid = BLOCKS + [r for rects in YARDS.values() for r in rects]
    for x0, y0, x1, y1 in cover([everything], solid):
        n = max(1, round((x1 - x0) / 250))
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            k.box("grass", a, y0, -2, b, y1, 0)
    taken = list(BLOCKS)
    for mat, rects in YARDS.items():
        for x0, y0, x1, y1 in cover(rects, taken):
            n = max(1, math.ceil((x1 - x0) / 240))
            m = max(1, math.ceil((y1 - y0) / 240))
            for i in range(n):
                for j in range(m):
                    k.box(mat, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m, -2, x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * (j + 1) / m, 0)
        taken += rects
    # Sidewalks, with a curb.
    wide = [(a - 5.5, b - 5.5 if b > -500 else b, c + 5.5, d + 5.5) for a, b, c, d in ROADS[:8]]
    stop = ROADS + WAYS + BLOCKS + [r for m in ("runway", "asphalt_old") for r in YARDS[m]] + [(-560, APRON[0], 566, APRON[1]), (-32, -Y - 60, 32, -Y + 40)]
    x, y, r = PLAZA
    stop.append((x - r - 0.5, y - r - 0.5, x + r + 0.5, y + r + 0.5))
    inner = [(a - 5, b - 5 if b > -500 else b, c + 5, d + 5) for a, b, c, d in ROADS[:8]]
    WALKS[:] = cover(inner, stop)
    for a, b, c, d in WALKS:
        k.box("walk", a, b, -0.12, c, d, 0.5)
    for a, b, c, d in cover(wide, stop + inner):
        k.box("coping", a, b, -0.12, c, d, 0.35)


def paint(k):
    """Lines of the roads, the runway and the apron."""
    k = k.of("Marcas")
    y0, y1 = RUNWAY
    m = (y0 + y1) / 2
    for y in (y0 + 5, y1 - 5):
        for i in range(5):
            parts.line(k, "paint_white", (-690 + i * 248, y), (-690 + (i + 1) * 248, y), 1.6)
    for x in range(-520, 460, 44):
        k.ghost().box("paint_white", x, m - 0.9, 0, x + 26, m + 0.9, 0.03)
    for side in (-1, 1):
        x = -668 if side < 0 else 548
        for i in range(12):  # Piano keys
            y = y0 + 11 + i * 7.1
            a, b = sorted((x, x - side * 34))
            k.ghost().box("paint_white", a, y - 1.6 + (3 if i > 5 else 0) - 1.5, 0, b, y + 1.6 + (3 if i > 5 else 0) - 1.5, 0.03)
        k.text("paint_white", "09" if side < 0 else "27", -540 if side < 0 else 480, m, 0.03, 26, 90 * side, flat=True, font="BAHNSCHRIFT")
        for s in (-1, 1):
            a, b = sorted((side * 340 - 30, side * 340 + 30))
            k.ghost().box("paint_white", a, m + s * 24 - 4, 0, b, m + s * 24 + 4, 0.03)
    t = sum(TAXI) / 2
    for a, b in ((-556, -480), (-480, 0), (0, 480), (480, 560)):
        parts.line(k, "paint_yellow", (a, t), (b, t), 0.9)
    for x in (-480, 0, 480):
        parts.line(k, "paint_yellow", (x, t), (x, y0 + 24), 0.9)
        for i, y in enumerate((TAXI[1] + 10, TAXI[1] + 12.4)):  # Hold short.
            parts.line(k, "paint_yellow", (x - 27, y), (x + 27, y), 0.7)
        for y in (TAXI[1] + 15, TAXI[1] + 17.4):
            parts.dashed(k, "paint_yellow", (x - 27, y), (x + 27, y), 0.7, 3, 3)
    for x in (-480, -340, -410, -250, 0, 225, 325, 435):
        parts.line(k, "paint_yellow", (x, APRON[0] + 6), (x, t), 0.8)
        parts.line(k, "paint_yellow", (x - 7, 150), (x + 7, 150), 0.8)
    for x0, x1 in ((-556, -30), (30, 560)):
        parts.dashed(k, "paint_red", (x0, APRON[1] - 1.5), (x1, APRON[1] - 1.5), 0.8, 12, 5)
    # Pads of the helicopters.
    for i, x in enumerate((225, 325, 435)):
        g = k.to(x, 176).ghost()
        n = 40
        for r0, r1, mat in ((26, 24.4, "paint_white"), (20, 19, "paint_yellow")):
            for j in range(n):
                a, b = j * 2 * math.pi / n, (j + 1) * 2 * math.pi / n
                g.prism(mat, [(math.cos(a) * r0, math.sin(a) * r0), (math.cos(b) * r0, math.sin(b) * r0), (math.cos(b) * r1, math.sin(b) * r1), (math.cos(a) * r1, math.sin(a) * r1)], "z", 0, 0.035)
        for s in (-1, 1):
            g.box("paint_white", s * 6 - 1.2, -9, 0, s * 6 + 1.2, 9, 0.04)
        g.box("paint_white", -4.8, -1.2, 0, 4.8, 1.2, 0.04)
        g.text("paint_white", f"H{i + 1}", 16, -14, 0.04, 4, 0, flat=True)
        for j in range(12):
            a = j * math.pi / 6 + 0.13
            g.rod("steel_dark", (math.cos(a) * 28, math.sin(a) * 28, 0), (math.cos(a) * 28, math.sin(a) * 28, 0.3), 0.7, 0.5, 8)
            g.ball("glow_green", math.cos(a) * 28, math.sin(a) * 28, 0.3, 0.35, 8, 3, low=0)
    # Lamps of the edges of the runway and the taxiway: from one prop.
    p = kit.prop(k.store, "EdgeLight").ghost()
    p.rod("steel_yellow", (0, 0, 0), (0, 0, 0.7), 0.28, 0.2, 8)
    p.ball("glow", 0, 0, 0.75, 0.3, 8, 5)
    p = kit.prop(k.store, "EdgeLightBlue").ghost()
    p.rod("steel_yellow", (0, 0, 0), (0, 0, 0.7), 0.28, 0.2, 8)
    p.ball("glow_blue", 0, 0, 0.75, 0.3, 8, 5)
    for x in range(-680, 570, 50):
        for y in (y0 + 1, y1 - 1):
            if not (y == y0 + 1 and min(abs(x - c) for c in (-480, 0, 480)) < 30) and abs(x + X) > 12:
                k.put("EdgeLight", x, y)
    for x in range(-540, 560, 40):
        for y in (TAXI[1] - 1,):
            if min(abs(x - c) for c in (-480, 0, 480)) > 30:
                k.put("EdgeLightBlue", x, y)
    # Roads
    g = k
    d = lambda a, b: parts.dashed(g, "paint_yellow", a, b, 0.6, 7, 7)
    edges = lambda a, b, ax: [parts.line(g, "paint_white", (a[0], a[1] + s * (R - 1.2)) if ax == "x" else (a[0] + s * (R - 1.2), a[1]), (b[0], b[1] + s * (R - 1.2)) if ax == "x" else (b[0] + s * (R - 1.2), b[1]), 0.5) for s in (-1, 1)]
    crossings = {H1: (-SIDE, V1, V2, SIDE), H2: (-SIDE, V1, V2, SIDE)}
    for y, at in crossings.items():
        for a, b in zip(at, at[1:]):
            pieces = [(a + 22, b - 22)]
            if y == H2 and a == V1:
                pieces = [(a + 22, -46), (46, b - 22)]
            for q, w in pieces:
                d((q, y), (w, y))
                edges((q, y), (w, y), "x")
        for x in at:
            for s in (-1, 1):
                q = x + s * 18
                if abs(q) > SIDE + 5:
                    continue
                for i in range(6):  # Zebra
                    k.ghost().box("paint_white", q - 2.6, y - 10.6 + i * 3.9, 0, q + 2.6, y - 8.6 + i * 3.9, 0.035)
    for x in (-SIDE, V1, V2, SIDE):
        d((x, H2 + 22), (x, H1 - 22))
        edges((x, H2 + 22), (x, H1 - 22), "y")
    for x in (V1, V2):
        d((x, H1 + 22), (x, 122))
        edges((x, H1 + 22), (x, 122), "y")
    d((0, -555), (0, -484))
    d((0, -418), (0, H2 - 46))
    edges((0, -418), (0, H2 - 46), "y")
    for x, y, yaw, word in ((-6.5, -408, 180, "SLOW"), (6.5, -290, 0, "HQ")):
        k.text("paint_white", word, x, y, 0.035, 5, yaw, flat=True)


def plaza(k):
    k = k.of("Plaza")
    x, y, r = PLAZA
    c = k.to(x, y)
    g = c.ghost()
    n = 48
    ring = lambda r0, r1, z0, z1, mat, solid=False: [c.prism(mat, [(math.cos(a) * r1, math.sin(a) * r1), (math.cos(b) * r1, math.sin(b) * r1), (math.cos(b) * r0, math.sin(b) * r0), (math.cos(a) * r0, math.sin(a) * r0)], "z", z0, z1, solid=solid) for a, b in ((i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n) for i in range(n))]
    g.rod("asphalt", (0, 0, -0.1), (0, 0, 0.045), r, sides=n)
    for i in range(0, n, 2):
        a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
        q = 26.4
        g.prism("paint_yellow", [(math.cos(a) * (q + 0.3), math.sin(a) * (q + 0.3)), (math.cos(b) * (q + 0.3), math.sin(b) * (q + 0.3)), (math.cos(b) * (q - 0.3), math.sin(b) * (q - 0.3)), (math.cos(a) * (q - 0.3), math.sin(a) * (q - 0.3))], "z", 0.045, 0.075)
    # The round basin with the flag, as in the fifth reference.
    c.rod("walk", (0, 0, 0), (0, 0, 0.55), 17, sides=n)
    c.collide(-12, -12, 0, 12, 12, 0.55)
    c.lathe("coping", 0, 0, [(12.2, 0.5), (12.6, 0.5), (12.6, 2.4), (12.9, 2.5), (12.9, 3.0), (11.0, 3.0), (11.0, 2.5), (11.2, 2.4), (11.2, 0.5)], n)
    for i in range(12):
        a = i * math.pi / 6
        q = c.to(math.cos(a) * 12, math.sin(a) * 12, 0, math.degrees(a) + 90)
        q.collide(-3.3, -0.9, 0.5, 3.3, 0.9, 3)
    g.rod("water", (0, 0, 0.5), (0, 0, 2.2), 11.3, sides=n)
    c.rod("coping", (0, 0, 0.5), (0, 0, 3.6), 3.4, 2.8, 24)
    c.collide(-2.4, -2.4, 0.5, 2.4, 2.4, 3.6)
    g.lathe("steel_dark", 0, 0, [(0, 3.6), (1.6, 3.6), (1.5, 4.0), (0.8, 4.4), (0, 4.4)], 20)
    c.rod("alloy", (0, 0, 4), (0, 0, 66), 0.5, 0.26, 14)
    c.collide(-0.4, -0.4, 4, 0.4, 0.4, 66)
    g.ball("flag_gold", 0, 0, 66.4, 0.7, 14, 8)
    # The flag waves.
    cols, w, h = 14, 19, 11.4
    rings = lambda z: [(0.3 + w * i / cols, math.sin(i * 0.75) * 0.9 * min(1, i / 4), z) for i in range(cols + 1)]
    for a, b, mat in ((0, 0.34, "flag_green"), (0.34, 0.66, "sheet"), (0.66, 1, "flag_green")):
        low, high = rings(64.6 - h + h * a), rings(64.6 - h + h * b)
        pts = [(q[0], q[1] - 0.05, q[2]) for q in low + high] + [(q[0], q[1] + 0.05, q[2]) for q in low + high]
        m = cols + 1
        faces = []
        for i in range(cols):
            faces.append((i, i + 1, m + i + 1, m + i))
            faces.append((2 * m + i + 1, 2 * m + i, 3 * m + i, 3 * m + i + 1))
            faces.append((i + 1, i, 2 * m + i, 2 * m + i + 1))
            faces.append((m + i, m + i + 1, 3 * m + i + 1, 3 * m + i))
        faces += [(0, m, 3 * m, 2 * m), (cols, 2 * m + cols, 3 * m + cols, m + cols)]
        g.mesh(mat, pts, faces)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        q = c.to(math.cos(a) * 14.8, math.sin(a) * 14.8, 0.55, math.degrees(a) - 90)
        q.block("coping", 0, 0, 0, 4.4, 1.7, 1.6, 0.12)
    for i in range(8):  # Pots with shrubs at both sides of each bench.
        a = math.radians(i // 2 * 90 + (26 if i % 2 else 64))
        q = c.to(math.cos(a) * 14.9, math.sin(a) * 14.9, 0.55)
        q.ghost().lathe("coping", 0, 0, [(0, 0), (1.2, 0), (1.55, 1.7), (1.3, 1.7), (1.25, 1.5), (0, 1.5)], 14)
        q.ghost().rod("earth", (0, 0, 1.45), (0, 0, 1.55), 1.25, sides=14)
        q.collide(-1.2, -1.2, 0, 1.2, 1.2, 1.6)
        q.put("Shrub", 0, 0, 1.5, i * 70, 0.45)


def small_props(s):
    if "Shrub" in s.props:
        return
    rng = np.random.default_rng(5)
    p = kit.prop(s, "Shrub").ghost()  # As the golden ones of the seventh reference.
    for i in range(34):
        a, lean, h = rng.random() * 6.28, 0.35 + rng.random() * 0.75, 2.2 + rng.random() * 1.6
        d = np.array((math.cos(a), math.sin(a)))
        side = np.array((-d[1], d[0])) * 0.16
        q = [(*(d * 0.2 + side), 0), (*(d * 0.2 - side), 0), (*(d * lean * h * 0.55 - side * 0.9), h * 0.7), (*(d * lean * h * 0.55 + side * 0.9), h * 0.7), (*(d * lean * h), h * 0.92)]
        p.mesh("leaves", q, [(0, 1, 2, 3), (3, 2, 4), (3, 2, 1, 0), (4, 2, 3)])
    p = kit.prop(s, "StreetLamp")
    g = p.ghost()
    p.block("coping", 0, 0, 0, 1.8, 1.8, 1.2, 0.1)
    g.rod("steel_dark", (0, 0, 1.2), (0, 0, 21), 0.42, 0.26, 10)
    p.collide(-0.4, -0.4, 1.2, 0.4, 0.4, 21)
    g.beam("steel_dark", (0, 0.2, 20.6), (0, -6, 22), 0.36)
    g.box("steel_dark", -0.8, -8.4, 21.6, 0.8, -5.2, 22.2)
    g.box("glow", -0.6, -8.1, 21.5, 0.6, -5.6, 21.6)
    p.light(0, -6.8, 21, (1, 0.93, 0.8), power=1.6, reach=48)
    p = kit.prop(s, "FloodMast")  # Four lamps on a tall post.
    g = p.ghost()
    p.block("coping", 0, 0, 0, 3.4, 3.4, 1.6, 0.15)
    g.rod("steel_light", (0, 0, 1.6), (0, 0, 44), 0.75, 0.42, 12)
    p.collide(-0.6, -0.6, 1.6, 0.6, 0.6, 44)
    g.box("steel_dark", -5.5, -0.4, 43, 5.5, 0.4, 43.6)
    for i in range(4):
        x = -4.3 + i * 2.86
        g.hexa("steel_dark", [(x - 1.1, -1.7, 40.8), (x + 1.1, -1.7, 40.8), (x + 1.1, -0.1, 41.2), (x - 1.1, -0.1, 41.2)], [(x - 1.1, -0.9, 43), (x + 1.1, -0.9, 43), (x + 1.1, 0, 43.2), (x - 1.1, 0, 43.2)])
        g.hexa("glow", [(x - 0.95, -1.78, 41), (x + 0.95, -1.78, 41), (x + 0.95, -1.6, 41), (x - 0.95, -1.6, 41)], [(x - 0.95, -1.02, 42.8), (x + 0.95, -1.02, 42.8), (x + 0.95, -0.8, 42.8), (x - 0.95, -0.8, 42.8)])
    p.light(0, -3, 41, (1, 0.95, 0.86), power=5, reach=60)
    p = kit.prop(s, "Container")  # 20 x 8 x 8.6, along x.
    for i, m in enumerate(("corrugated_green", "corrugated_rust", "corrugated")):
        p = kit.prop(s, f"Container{i}")
        g = p.ghost()
        g.box(m, -9.8, -3.9, 0.5, 9.8, 3.9, 8.5)
        for x in np.arange(-9.2, 9.3, 0.92):  # Ribs
            for q in (-1, 1):
                g.box(m, x - 0.23, q * 3.9, 0.8, x + 0.23, q * 4.08, 8.1)
        for x in (-9.85, 9.85):
            for y in (-3.95, 3.95):
                g.box("steel_dark", x - 0.3, y - 0.3, 0, x + 0.3, y + 0.3, 8.9)
        for z in (0.35, 8.6):
            for y in (-3.95, 3.95):
                g.box("steel_dark", -10, y - 0.25, z - 0.3, 10, y + 0.25, z + 0.3)
            for x in (-9.9, 9.9):
                g.box("steel_dark", x - 0.2, -4, z - 0.3, x + 0.2, 4, z + 0.3)
        for y in (-2.9, -1, 1, 2.9):
            g.rod("steel_light", (10.05, y, 0.6), (10.05, y, 8.2), 0.12, sides=6)
            g.box("steel_light", 9.9, y - 0.3, 3.4, 10.25, y + 0.3, 3.8)
        g.box("steel_dark", 9.78, -0.06, 0.6, 9.86, 0.06, 8.3)
        p.collide(-10, -4.1, 0, 10, 4.1, 8.9)
    s.props.pop("Container")
    generator(s)
    pump(s)


def generator(s):
    """The generator of the references 6 to 9: cream body with grey corners, hoods with mesh and a black skid. 22 x 9 x 11."""
    p = kit.prop(s, "Generator")
    g = p.ghost()
    a, w, z0, z1 = 9, 4.2, 2.0, 10
    for x in (-7.5, 7.5):
        g.box("steel_slate", x - 0.8, -w - 0.3, 0, x + 0.8, w + 0.3, 0.7)
    g.box("steel_dark", -a - 0.3, -w - 0.2, 0.7, a + 0.3, w + 0.2, 1.7, 0.12)
    for y in (-1, 1):
        for x in (-6.5, -3, 0.5, 4):
            g.box("rubber", x - 0.9, y * (w + 0.2) - 0.08, 0.95, x + 0.9, y * (w + 0.2) + 0.08, 1.35)
        for x in (6.4, 8):
            g.box("steel_slate", x - 0.2, y * (w + 0.3) - 0.15, 0.7, x + 0.2, y * (w + 0.3) + 0.15, 1.8)
    g.box("steel_slate", -a - 0.4, -w - 0.4, 1.7, a + 0.4, w + 0.4, 2.0)
    g.box("cream", -a, -w, z0, a, w, z1)
    for x in (-1, 1):
        for y in (-1, 1):
            g.box("steel_slate", x * a - 0.35, y * w - 0.35, z0, x * a + 0.35, y * w + 0.35, z1)
    g.box("steel_slate", -a - 0.45, -w - 0.45, z1, a + 0.45, w + 0.45, z1 + 0.45, 0.1)
    p.collide(-a - 0.4, -w - 0.4, 0, a + 0.4, w + 0.4, z1 + 0.45)
    # The hood at the end: closed in front, open with mesh at its sides, cut below.
    g.prism("cream", [(a + 0.3, z1 - 0.3), (a + 3.8, z1 - 0.7), (a + 3.8, 5.2), (a + 0.3, 3.0)], "y", -w + 0.35, -w + 0.75)
    n = [(a + 0.3, z1 - 0.3), (a + 3.8, z1 - 0.7), (a + 3.8, 5.2), (a + 0.3, 3.0)]
    g.prism("cream", [(a + 0.3, z1 - 0.3), (a + 3.8, z1 - 0.7), (a + 3.8, z1 - 0.95), (a + 0.3, z1 - 0.55)], "y", -w + 0.3, w - 0.3)
    g.box("cream", a + 3.55, -w + 0.3, 5.2, a + 3.8, w - 0.3, z1 - 0.7)
    g.prism("cream", [(a + 3.8, 5.2), (a + 3.55, 5.3), (a + 0.3, 3.25), (a + 0.3, 3.0)], "y", -w + 0.3, w - 0.3)
    for y in (-1, 1):
        q = y * (w - 0.55)
        g.prism("mesh", [(a + 0.3, z1 - 0.5), (a + 3.6, z1 - 0.9), (a + 3.6, 5.3), (a + 0.3, 3.2)], "y", q - 0.05, q + 0.05)
        g.box("steel_slate", a + 0.3, q + y * 0.06 - 0.05, 5.6, a + 3.6, q + y * 0.06 + 0.05, 7.6)
    p.collide(a, -w + 0.3, 3.2, a + 3.8, w - 0.3, z1 - 0.4)
    # The scoop of the roof: a quarter of a circle with mesh in front.
    arc = [(4.2 - math.cos(t) * 4.4 + 0.2, z1 + 0.45 + math.sin(t) * 2.9) for t in np.linspace(0.05, math.pi / 2, 9)]
    out = [(x, z) for x, z in arc] + [(4.4, z1 + 0.45)]
    for y in (-1, 1):
        g.prism("steel_slate", out, "y", y * 2.8 - 0.15, y * 2.8 + 0.15)
    for (x0, q0), (x1, q1) in zip(arc, arc[1:]):
        g.mesh("cream", [(x0, -2.9, q0), (x1, -2.9, q1), (x1, 2.9, q1), (x0, 2.9, q0), (x0, -2.9, q0 + 0.12), (x1, -2.9, q1 + 0.12), (x1, 2.9, q1 + 0.12), (x0, 2.9, q0 + 0.12)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)])
    g.box("mesh", 4.15, -2.65, z1 + 0.45, 4.25, 2.65, z1 + 3.2)
    for q in ((-2.8, 2.8),):
        g.box("cream", 4.1, -2.95, z1 + 3.1, 4.6, 2.95, z1 + 3.5)
    # Side with the doors
    y = -w
    for x0, x1 in ((-8.4, -5), (1.6, 7.4)):
        for a0, a1, b0, b1 in ((x0, x1, 2.6, 2.7), (x0, x1, 9.3, 9.4), (x0, x0 + 0.1, 2.6, 9.4), (x1 - 0.1, x1, 2.6, 9.4)):
            g.box("steel_dark", a0, y - 0.05, b0, a1, y, b1)
        g.box("steel_dark", x0 + 0.4, y - 0.18, 8.2, x1 - 0.4, y, 8.7)
        g.box("steel_dark", x1 - 0.75 if x0 < 0 else x0 + 0.3, y - 0.25, 4.6, x1 - 0.35 if x0 < 0 else x0 + 0.7, y, 5.9)
    for i in range(3):
        g.rod("alloy", (-4 + i * 2, y - 0.3, 7.2), (-4 + i * 2, y - 0.3, 9.7), 0.42, sides=12)
    g.box("rubber", -4.8, y - 0.06, 5.2, 1.0, y, 6.7)
    for i in range(3):
        g.hexa("steel_slate", [(-4.6 + i * 1.9, y - 0.3, 5.3), (-3.1 + i * 1.9, y - 0.3, 5.3), (-3.1 + i * 1.9, y, 5.6), (-4.6 + i * 1.9, y, 5.6)], [(-4.6 + i * 1.9, y - 0.3, 5.5), (-3.1 + i * 1.9, y - 0.3, 5.5), (-3.1 + i * 1.9, y, 6.4), (-4.6 + i * 1.9, y, 6.4)])
    g.box("steel_grey", 3.4, y - 0.7, 4.6, 5.6, y, 7.5, 0.06)
    g.prism("paint_yellow", [(3.9, 5.5), (5.1, 5.5), (4.5, 6.6)], "y", y - 0.75, y - 0.7)
    g.prism("paint_black", [(4.55, 6.3), (4.3, 5.95), (4.5, 5.95), (4.4, 5.65), (4.7, 6.05), (4.5, 6.05)], "y", y - 0.79, y - 0.74)
    g.text("paint_white", "CAUTION", -3.6, y, 3.4, 0.9)
    g.box("steel_slate", -1.3, y - 0.1, 2.9, -0.3, y, 4.6)
    # Side with the nine latches
    y = w
    for i in range(3):
        for j in range(3):
            x, z = 7 - i * 2.4, 3.1 + j * 2.1
            g.box("steel_dark", x - 0.95, y, z, x + 0.95, y + 0.1, z + 1.75)
            g.box("cream", x - 0.8, y + 0.02, z + 0.15, x + 0.8, y + 0.13, z + 1.6)
            g.box("steel", x - 0.65, y + 0.02, z + 0.3, x + 0.65, y + 0.26, z + 1.45, 0.1)
            for q in (-0.4, 0.4):
                for h in (0.55, 1.2):
                    g.rod("steel_dark", (x + q, y + 0.26, z + h), (x + q, y + 0.34, z + h), 0.12, sides=6)
    for a0, a1, b0, b1 in ((-7.6, -3.2, 2.6, 2.7), (-7.6, -3.2, 9.3, 9.4), (-7.6, -7.5, 2.6, 9.4), (-3.3, -3.2, 2.6, 9.4)):
        g.box("steel_dark", a0, y, b0, a1, y + 0.05, b1)
    g.box("steel_dark", -7.2, y, 8.2, -3.6, y + 0.18, 8.7)
    g.box("steel_dark", -4.1, y, 4.6, -3.7, y + 0.25, 5.9)


def pump(s):
    p = kit.prop(s, "FuelPump")
    g = p.ghost()
    g.box("coping", -2.6, -1.6, 0, 2.6, 1.6, 0.5)
    g.box("steel_red", -1.5, -0.9, 0.5, 1.5, 0.9, 6.4, 0.1)
    for q in (-1, 1):
        g.box("glass_dark", -1.1, q * 0.9 - 0.06, 4.6, 1.1, q * 0.9 + 0.06, 5.9)
        g.box("steel_white", -1.2, q * 0.9 - 0.04, 1.2, 1.2, q * 0.9 + 0.04, 4.2)
        g.pipe("rubber", [(1.5, q * 0.3, 5.4), (2.3, q * 0.4, 4), (2.2, q * 0.4, 1.6), (1.7, q * 0.4, 3.0)], 0.12, 6)
        g.box("steel_dark", 1.45, q * 0.4 - 0.15, 2.8, 1.9, q * 0.4 + 0.15, 3.8)
    p.collide(-2.6, -1.6, 0, 2.6, 1.6, 0.5)
    p.collide(-1.6, -1, 0.5, 1.6, 1, 6.4)


def tank(k, x, y, r=25, h=27):
    """A fuel tank as that of the third reference: grey-blue plates, a red band and a yellow railing on top."""
    c = k.to(x, y)
    g = c.ghost()
    n = 32
    c.lathe("coping", 0, 0, [(0, 0), (r + 2, 0), (r + 2, 1), (0, 1)], n)
    g.lathe("tank_plate", 0, 0, [(r, 1), (r, h * 0.42)], n)
    g.lathe("band_red", 0, 0, [(r + 0.02, h * 0.42), (r + 0.02, h * 0.62)], n)
    g.lathe("tank_plate", 0, 0, [(r, h * 0.62), (r, h), (r * 0.5, h + 1.4), (0, h + 2)], n)
    for z in (1.2, h * 0.21, h * 0.42, h * 0.62, h * 0.81, h):
        g.lathe("steel_light", 0, 0, [(r, z - 0.15), (r + 0.3, z - 0.15), (r + 0.3, z + 0.15), (r, z + 0.15)], n)
    for i in range(n // 2):  # Railing
        a, b = i * 4 * math.pi / n, (i + 1) * 4 * math.pi / n
        p, q = (math.cos(a) * (r - 0.5), math.sin(a) * (r - 0.5)), (math.cos(b) * (r - 0.5), math.sin(b) * (r - 0.5))
        g.rod("steel_yellow", (*p, h), (*p, h + 3.6), 0.12, sides=5)
        for z in (1.9, 3.5):
            g.rod("steel_yellow", (*p, h + z), (*q, h + z), 0.1, sides=5, caps=False)
    for i in range(6):  # A round wall to touch.
        a = i * 30
        c.to(0, 0, 0, a).collide(-r * 0.26, -r, 0, r * 0.26, r, h + 0.6)
    parts.ladder(c, 0, -r - 0.5, 0, h + 3, 0, cage=True)
    c.lathe("steel_dark", 6, 6, [(0, h + 1), (1.6, h + 1), (1.6, h + 2.6), (0, h + 2.8)], 14)


def fuel(k):
    k = k.of("Depósito de combustible")
    g = k.ghost()
    for x in (352, 427, 502):
        tank(k, x, -368)
    # Wall around the tanks, that would hold what spills.
    x0, y0, x1, y1 = 316, -404, 538, -332
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        length = math.dist(a, b)
        f = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        gap = [(length / 2 - 4, length / 2 + 4, 0, 5)] if b == (x0, y1) else ()
        f.wall("wall", (0, 0), (length, 0), 0, 4.4, 1.2, gap)
        f.ghost().wall("coping", (0, 0), (length, 0), 4.4, 4.9, 1.7, [(h[0], h[1], 4.4, 5) for h in gap], solid=False)
    # Pipes that go to the pumps.
    for i, x in enumerate((352, 427, 502)):
        g.pipe("steel_light", [(x + 9, -345, 2.6), (x + 9, -326, 2.6), (x + 9, -326, 1.2), (427, -326 + i * 0.01, 1.2)], 0.55, 8)
        g.lathe("steel_red", x + 9, -338, [(0, 3.4), (1.1, 3.4), (1.1, 3.6), (0, 3.6)], 12)
        g.rod("steel_dark", (x + 9, -338, 2.6), (x + 9, -338, 3.4), 0.16, sides=6)
        g.box("steel_dark", x + 8.4, -329.4, 0, x + 9.6, -328.6, 2.1)
    g.pipe("steel_light", [(427, -326, 1.2), (427, -309, 1.2), (427, -309, 0.1)], 0.7, 8)
    for x in (375, 402, 450, 480):
        g.box("steel_dark", x - 0.5, -326.6, 0, x + 0.5, -325.4, 0.8)
    # Pumps under their roof.
    for x in (398, 456):
        for y in (-306, -286):
            k.block("steel_grey", x, y, 0, 1.6, 1.6, 18)
            k.ghost().block("plate_yellow", x, y, 0, 2.0, 2.0, 4)
    k.box("steel_white", 390, -314, 18, 464, -278, 20.4)
    g.box("band", 389.8, -314.2, 18.6, 464.2, -277.8, 19.8)
    for s, y in ((0, -314.2), (180, -277.8)):
        g.text("paint_white", "FUEL STATION", 427, y, 18.75, 1.1, s)
    for x in (412, 427, 442):
        k.put("FuelPump", x, -296, 0, 90)
        for y in (-304, -288):
            k.put("PanelLamp", x, y, 18)
    parts.hatch(k, "paint_yellow", 404, -302.6, 450, -289.4, 0.04, 5, 1.2, 0.5)
    lib.load(k.store, "Truck_0", "Truck_3")
    k.put("Truck_3", 380, -296, 0, 0)
    for i in range(9):
        k.put("Barrel", 548 + (i % 3) * 2.7, -300 + (i // 3) * 2.7, 0)
    k.put("Pallet", 551, -288, 0)
    for i in range(3):
        k.put("Extinguisher", 398 + i * 0, -307.05, 2.2, 0) if i == 0 else None
    for x in (330, 340, 350):
        k.put("Barrier", x, -272.5, 0, 0)
    parts.sign(k, "DANGER  -  FLAMMABLE  -  NO SMOKING", 380, -331.35, 1.0, 30, 2.4, 180, "steel_red")
    for x, y, a in ((306, -420, 135), (560, -420, 225), (306, -276, 45)):
        k.put("FloodMast", x, y, 0, a)


def trench(k, *path):
    """The cover of a ditch with cables, level with what is around, along straight lines. It goes on over the sidewalks."""
    g = k.ghost()
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        along = abs(x1 - x0) > abs(y1 - y0)
        a, b = sorted((x0, x1) if along else (y0, y1))
        line = y0 if along else x0
        a, b = a - 0.8, b + 0.8
        ways = []
        for r in WALKS + [(-502 + i * 62 - 5, -204, -502 + i * 62 + 5, -129.5) for i in range(6)]:
            lo, hi, u, v = (r[0], r[2], r[1], r[3]) if along else (r[1], r[3], r[0], r[2])
            if u < line < v and hi > a and lo < b:
                ways.append((max(a, lo), min(b, hi), 0.5 if r in WALKS else 0.3))
        at, some = a, []
        for lo, hi, z in sorted(ways):
            if lo > at:
                some.append((at, lo, 0))
            some.append((max(lo, at), hi, z))
            at = max(at, hi)
        if at < b:
            some.append((at, b, 0))
        for lo, hi, z in some:
            n = max(1, round((hi - lo) / 40))
            for i in range(n):
                p, q = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
                if along:
                    g.box("plate", p, line - 0.8, z - 0.1, q, line + 0.8, z + 0.05)
                else:
                    g.box("plate", line - 0.8, p, z - 0.1, line + 0.8, q, z + 0.05)


def cables(k):
    """From the transformers to every building, under the ground."""
    k = k.of("Zanjas")
    north, south = 24.9, -17
    trench(k, (245, 74.6), (245, north))
    trench(k, (-480, north), (435, north))
    for x in (325, 435, -480, -340):
        trench(k, (x, north), (x, 28.4))
    trench(k, (-206, north), (-206, 63.4))  # Control tower
    k.put("Conduit", -206, 64, 0, 0)
    for x in (225, 365):
        trench(k, (x, north), (x, -13.4))
    trench(k, (80.67, north), (80.67, -22.6))  # Main building
    k.put("Conduit", 80.67, -23.5, 0, 180)
    trench(k, (-182, north), (-182, south), (-490, south))
    for i in range(6):
        trench(k, (-490 + i * 62, south), (-490 + i * 62, -33.6))
    for x in (-467, -343, -219):  # Between the barracks, to what they share.
        trench(k, (x, south), (x, -141.6))
    for x in (-467, -343, -219):
        k.put("Conduit", x, -143.9, 0.5, 180)


def fire_point(k, x, y, yaw):
    """Two extinguishers on a post, outside."""
    q = k.to(x, y, 0, yaw)
    for s in (-1, 1):
        q.block("steel_red", s * 1.9, 0.15, 0, 0.3, 0.3, 7.4)
    q.box("steel_red", -2.05, 0, 2.2, 2.05, 0.2, 6.2)
    for s in (-1, 1):
        q.put("Extinguisher", s * 0.98, 0, 2.6)
    parts.sign(q, "FIRE POINT", 0, 0, 7.0, 4.1, 0.9, 0, "steel_red")


def power(k):
    """Generators, transformers and containers, at the east of the arena."""
    k = k.of("Central eléctrica")
    g = k.ghost()
    x0, y0, x1, y1 = 158, 30, 270, 122
    for i, (x, y, a) in enumerate(((186, 48, 0), (186, 70, 0), (186, 92, 0), (228, 48, 180))):
        k.put("Generator", x, y, 0.4, a)
        k.box("coping", x - 13, y - 6, 0, x + 13, y + 6, 0.4)
        g.pipe("rubber", [(x - 8, y - 4.6 if a == 0 else y + 4.6, 2.4), (x - 8, y - 6.4 if a == 0 else y + 6.4, 0.3), (212, y - 6.4 if a == 0 else y + 6.4, 0.3), (212, 76, 0.3), (222, 76, 0.3)], 0.3, 6)
    # Their fuel: a tank lying on its feet, inside of a low wall that would hold it, and the pipe that goes to the four under a plate.
    b0, c0, b1, c1 = 158.8, 31, 170.2, 57
    for a, b in (((b0, c0), (b1, c0)), ((b1, c0), (b1, c1)), ((b1, c1), (b0, c1)), ((b0, c1), (b0, c0))):
        k.wall("wall", a, b, 0, 2.6, 0.9)
    for x, y in ((b0, c0), (b1, c0), (b1, c1), (b0, c1)):
        k.block("wall", x, y, 0, 0.9, 0.9, 2.6)
    k.box("smooth", b0, c0, 0, b1, c1, 0.1)
    x, r = 164.5, 3.6
    for y in (37.6, 50.4):
        g.prism("smooth", [(x - 3.2, 0.1), (x + 3.2, 0.1), (x + 2.9, 3.0), (x + 1.8, 2.05), (x, 1.62), (x - 1.8, 2.05), (x - 2.9, 3.0)], "y", y - 0.7, y + 0.7)
    m = np.array([[1, 0, 0, x], [0, 0, 1, 44], [0, -1, 0, 1.5 + r], [0, 0, 0, 1]], float)
    m[:3, 1] = (0, 0, 1)
    m[:3, 0] = (-1, 0, 0)
    t = g.tilt(m)
    t.lathe("tank_plate", 0, 0, [(0, -10.6), (2.2, -10.3), (3.3, -9.6), (r, -8.8), (r, 8.8), (3.3, 9.6), (2.2, 10.3), (0, 10.6)], 28)
    for y in (-8.8, 0, 8.8):
        t.lathe("steel_light", 0, 0, [(r, y - 0.12), (r + 0.1, y - 0.12), (r + 0.1, y + 0.12), (r, y + 0.12)], 28)
    k.collide(x - r, 33.8, 0.1, x + r, 54.2, 1.5 + 2 * r)
    top = 1.5 + 2 * r
    g.rod("steel_dark", (x, 44, top - 0.2), (x, 44, top + 0.7), 0.9, sides=16)
    g.rod("steel_dark", (x, 44, top + 0.7), (x, 44, top + 0.85), 1.05, sides=16)
    g.pipe("steel_light", [(x, 39, top - 0.2), (x, 39, top + 2.2), (x + 0.9, 39, top + 2.2), (x + 0.9, 39, top + 1.7)], 0.16, 8)
    parts.sign(k.to(x + r + 0.05, 44, 0, 90), "DIESEL", 0, 0, 1.5 + r, 6, 1.6, 0, "steel_yellow", "paint_black")
    parts.sign(k, "NO SMOKING", x, c0 - 0.45, 1.35, 6, 1.1, 0, "steel_red")
    g.pipe("steel_red", [(x, 54.4, 2.4), (x, 55.6, 2.4), (x, 55.6, 0.6), (171.7, 55.6, 0.6), (171.7, 55.6, 0.0)], 0.22, 8)
    g.rod("steel_dark", (x + 2, 55.6, 0.1), (x + 2, 55.6, 1.3), 0.12, sides=6)
    g.lathe("steel_red", x + 2, 55.6, [(0, 1.25), (0.5, 1.25), (0.5, 1.4), (0, 1.4)], 12)
    trench(k, (171.7, 92), (171.7, 36.2), (241.4, 36.2), (241.4, 48))
    for y in (48, 70, 92):
        g.pipe("steel_red", [(172.2, y, 0.0), (172.2, y, 1.5), (176.8, y, 1.5)], 0.2, 8)
    g.pipe("steel_red", [(241.0, 48, 0.0), (241.0, 48, 1.5), (237.2, 48, 1.5)], 0.2, 8)
    # What they give goes to the transformers, and from these to the ditch.
    g.pipe("rubber", [(222, 76, 0.3), (224.4, 76, 0.3), (224.4, 83, 0.3), (224.4, 83, 3.0), (228.1, 83, 3.0)], 0.3, 6)
    g.pipe("rubber", [(224.4, 76, 0.3), (241, 76, 0.3), (241, 83, 0.3), (241, 83, 3.0), (246.1, 83, 3.0)], 0.3, 6)
    for x in (232, 250):
        g.pipe("rubber", [(x + 1, 81.1, 2.6), (x + 1, 76.3, 2.6), (x + 1, 76.3, 0.3), (x + 1, 74.6, 0.3), (245, 74.6, 0.3), (245, 74.6, 0.0)], 0.26, 6)
    fire_point(k, 200.4, 53, 0)
    fire_point(k, 217.6, 84, 90)
    # Transformers behind a fence.
    for x in (232, 250):
        c = k.to(x, 84)
        q = c.ghost()
        c.box("coping", -7, -7, 0, 7, 7, 0.8)
        c.box("steel_grey", -4, -3, 0.8, 4, 3, 9, 0.2)
        for s in (-1, 1):
            for i in range(6):
                q.box("steel_grey", -3.6 + i * 1.3, s * 3, 2, -3.2 + i * 1.3, s * 4.8, 8)
        q.rod("steel_grey", (-4.4, 0, 10.0), (4.4, 0, 10.0), 1.1, sides=14)
        for i in range(3):
            z = 9
            q.lathe("ceramic", -2.6 + i * 2.6, 1.9, [(0, z), (0.5, z), (0.3, z + 0.4), (0.55, z + 0.7), (0.3, z + 1.1), (0.55, z + 1.4), (0.3, z + 1.8), (0.5, z + 2.1), (0.2, z + 2.6), (0, z + 2.6)], 10)
            q.rod("copper", (-2.6 + i * 2.6, 1.9, z + 2.6), (-2.6 + i * 2.6, 1.9, z + 3.4), 0.1, sides=6)
    fence(k, [(222, 72), (262, 72), (262, 96), (222, 96), (222, 88)], "DANGER  HIGH VOLTAGE")
    k.put("Container0", 250, 110, 0, 0)
    k.put("Container2", 226, 110, 0, 0)
    k.put("Container1", 238, 110, 8.9, 0)
    k.put("Container1", 200, 112, 0, 8)
    loot(k, "WoodenCrate", 214, 100, 0, 15)
    loot(k, "MilitaryCrate", 178, 110, 0, 0)
    loot(k, "ToolCart", 204, 58, 0, 70)
    for i in range(4):
        k.put("Barrel", 262 - (i % 2) * 2.7, 40 + (i // 2) * 2.7)
    for x, y, a in ((162, 118, 135 - 90), (268, 34, 225)):
        k.put("FloodMast", x, y, 0, a)


def fence(k, path, words=None):
    """Mesh between posts, with a barbed top."""
    g = k.ghost()
    for i, (a, b) in enumerate(zip(path, path[1:])):
        length = math.dist(a, b)
        f = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        q = f.ghost()
        n = max(1, round(length / 8))
        for j in range(n + 1):
            x = length * j / n
            q.rod("steel_light", (x, 0, 0), (x, 0, 9), 0.2, sides=6)
            q.beam("steel_light", (x, 0, 9), (x, -0.9, 10.2), 0.16)
        q.box("mesh", 0, -0.04, 0.2, length, 0.04, 8.8)
        for z in (0.4, 8.8):
            q.rod("steel_light", (0, 0, z), (length, 0, z), 0.12, sides=5)
        for z, y in ((9.4, -0.3), (9.8, -0.6), (10.2, -0.9)):
            q.rod("steel_light", (0, y, z), (length, y, z), 0.05, sides=4, caps=False)
        f.collide(0, -0.2, 0, length, 0.2, 9.5)
        if words and i == 0:
            parts.sign(f, words, length / 2, -0.1, 5.6, 13, 2, 0, "steel_yellow", "paint_black")


def control_tower(k):
    """Air traffic control: a shaft with stairs and, over it, the room with glass all around."""
    k = k.of("Torre de control")
    c = k.to(-215, 74)
    g = c.ghost()
    a, b, rise, n = 15, 10, 18, 4
    top = rise * n
    sides = [((-a, -b), (a, -b)), ((a, -b), (a, b)), ((a, b), (-a, b)), ((-a, b), (-a, -b))]
    for i, (p, q) in enumerate(sides):
        f = c.to(*p, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])))
        length = math.dist(p, q)
        hole = [(4.2, 9.8, 0.4, 9.4)] if i == 0 else []
        hole += [(length / 2 - 1.5, length / 2 + 1.5, z * rise + 8, z * rise + 14) for z in range(n)] if i in (1, 3) else []
        f.wall("wall_dark", (0, 0.75), (length, 0.75), 0, 8 if i else 9.4, 1.5, hole)
        f.wall("wall", (0, 0.75), (length, 0.75), 8 if i else 9.4, top + 0.3, 1.5, hole)
        q_ = f.ghost()
        for z in (rise * 1 + 1, rise * 2 + 1, rise * 3 + 1):
            q_.box("band", 0, -0.14, z, length, 0, z + 3)
        q_.box("coping", -0.3, -0.35, 0, 1.6, 0.2, top)
        q_.box("coping", length - 1.6, -0.35, 0, length + 0.3, 0.2, top)
        if i in (1, 3):
            for z in range(n):
                parts.window(f.to(length / 2, 0.75, z * rise + 8), 3, 6, 1, 2, "steel_dark", "glass", 0.25, 0.5)
    c.box("smooth", -a + 1.5, -b + 1.5, 0, a - 1.5, b - 1.5, 0.4)
    parts.doorway(c.to(-8, -b + 0.75, 0.4), 5.6, 9, 1.5, "DoorGrey", 80)
    for i in range(n):
        z = 0.4 + i * rise
        h = rise if i < n - 1 else rise - 0.4 + 0.4
        parts.stairs(c.to(-6, -4.2, z, -90), 7.4, h / 2, 12, "smooth", rails=(True, False))
        c.box("smooth", 6, -b + 1.5, z + h / 2 - 0.8, a - 1.5, b - 1.5, z + h / 2)
        parts.stairs(c.to(6, 4.2, z + h / 2, 90), 7.4, h / 2, 12, "smooth", rails=(True, False))
        c.box("smooth", -a + 1.5, -b + 1.5, z + h - 0.8, -6, b - 1.5, z + h)
        c.put("BunkerLamp", 10, b - 1.5, z + 13, 0)
        c.put("BunkerLamp", -11, b - 1.5, z + 8, 0)
    # The room on top.
    z = 0.4 + top
    r0, r1 = 19, 21
    ring = lambda r, h: [(r * math.cos(math.pi / 8 + i * math.pi / 4), r * math.sin(math.pi / 8 + i * math.pi / 4), h) for i in range(8)]
    g.loft("wall", [ring(15.5, z - 12), ring(r0 + 3, z - 3), ring(r0 + 3, z - 0.8)], caps=False)
    # Its floor, with the hole of the stairs.
    apo = math.cos(math.pi / 8)
    out = (r0 + 3) * apo
    t = out * math.tan(math.pi / 8)
    parts.plate(c, "smooth", -out, -t, out, t, z - 0.8, z, [(-6, -b + 1.6, 8.6, b - 1.6)])  # Over the last landing there is floor: it is nine below.
    for q in (-1, 1):
        c.box("smooth", -t, min(q * t, q * out), z - 0.8, t, max(q * t, q * out), z)
        for u in (-1, 1):
            corner = [(u * t, q * t), (u * out, q * t), (u * t, q * out)]
            c.prism("smooth", corner if u * q > 0 else corner[::-1], "z", z - 0.8, z)
            c.collide(min(u * t, u * out * 0.72), min(q * t, q * out * 0.72), z - 0.8, max(u * t, u * out * 0.72), max(q * t, q * out * 0.72), z)
            m = (t + out) / 2  # The slanted edge: without this one falls from the corners of the balcony.
            c.to(u * m, q * m, 0, math.degrees(math.atan2(q, u))).collide(-7, -t, z - 0.8, 0, t, z)
    parts.rail(c, [(-6, -0.4), (-6, -b + 1.5), (8.7, -b + 1.5), (8.7, b - 1.5), (-6, b - 1.5)], z, 3.6)
    edge = ring(r0 - 1, 0)
    for i in range(8):
        p, q = edge[i], edge[(i + 1) % 8]
        f = c.to(p[0], p[1], z, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])))
        length = math.dist(p, q)
        fg = f.ghost()
        door = i == 5
        if door:
            f.wall("wall", (0, 0.4), (length, 0.4), 0, 14, 0.8, [(length / 2 - 2.8, length / 2 + 2.8, 0, 9)])
            parts.doorway(f.to(length / 2, 0.4), 5.6, 9, 0.8, "DoorGrey", 80)
        else:
            f.wall("wall", (0, 0.4), (length, 0.4), 0, 3.4, 0.8)
            fg.box("band", 0, -0.1, 1.2, length, 0, 2.6)
            lean = 1.6
            fg.hexa("glass_armor", [(0, 0.2, 3.4), (length, 0.2, 3.4), (length, 0.4, 3.4), (0, 0.4, 3.4)], [(-0.7, -lean, 13), (length + 0.7, -lean, 13), (length + 0.7, -lean + 0.2, 13), (-0.7, -lean + 0.2, 13)])
            f.collide(0, -0.8, 3.4, length, 0.4, 13)
            for j in range(4):
                x = length * j / 3
                w = x + (j / 3 - 0.5) * 1.4
                fg.beam("steel_dark", (x, 0.3, 3.4), (w, -lean + 0.1, 13), 0.4)
            fg.beam("steel_dark", (0, 0.3, 3.5), (length, 0.3, 3.5), 0.5)
    g.loft("steel_dark", [ring(r0 + 1.6, z + 12.9), ring(r0 + 2.4, z + 14.2)])
    g.loft("corrugated", [ring(r0 + 2.4, z + 14.2), ring(6, z + 18)])
    c.collide(-r0, -r0, z + 13, r0, r0, z + 14.5)
    # Balcony around it.
    walk = ring(r0 + 2.8, z)
    parts.rail(c, [(p[0], p[1]) for p in walk] + [(walk[0][0], walk[0][1])], z, 3.6)
    # Each in front of its glass. The one of the corner is used standing: there the stairs arrive.
    for x, y, yaw, seat in ((-13.8, 0, 90, True), (0, 13.8, 0, True), (-9.75, 9.75, 45, False)):
        c.put("Workstation", x, y, z, yaw)
        if seat:
            c.to(x, y, z, yaw).put("Armchair", 0, -3.2, 0, 180)
    for x, y in ((-8, 0), (8, 0)):
        c.put("PanelLamp", x, y + 11 * (1 if x > 0 else -1), z + 13)
    lib.load(k.store, "Dish_2")
    c.put("Dish_2", 0, 0, z + 18, 40)
    for x, y, h in ((7, 5, 14), (-7, 5, 11), (7, -5, 9)):
        g.rod("steel_light", (x, y, z + 15.5), (x, y, z + 16 + h), 0.16, 0.06, 6)
        g.ball("glow_red", x, y, z + 16 + h, 0.32, 8, 5)
    c.put("Extinguisher", 0, b - 1.5, 0.4 + 2.6, 0)
    p, q = edge[5], edge[6]
    c.to(p[0], p[1], z, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))).put("Extinguisher", math.dist(p, q) / 2 + 4.6, 0.8, 2.6, 180)
    parts.sign(g, "TOWER", 6, -b, 12, 11, 3, 0, "steel_green")
    c.box("walk", -13, -b - 6, -0.1, -3, -b, 0.4)
    k.put("Generator", -254, 48, 0, 90)
    lib.load(k.store, "Van_0", "RadarLorry_0")
    k.put("Van_0", -178, 52, 0, 0)
    k.put("RadarLorry_0", -256, 98, 0, 0)


def arena(k):
    """The yard in the middle, where the Juggernaut waits."""
    k = k.of("Arena del Juggernaut")
    c = k.to(0, 76)
    g = c.ghost()
    n = 48
    for r0, r1, mat in ((40, 38.6, "paint_red"), (15, 14, "paint_red")):
        for i in range(n):
            a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
            g.prism(mat, [(math.cos(a) * r0, math.sin(a) * r0), (math.cos(b) * r0, math.sin(b) * r0), (math.cos(b) * r1, math.sin(b) * r1), (math.cos(a) * r1, math.sin(a) * r1)], "z", 0, 0.035)
    for i in range(4):
        q = g.to(0, 0, 0, i * 90 + 45)
        q.box("paint_red", 17, -0.6, 0, 36, 0.6, 0.035)
    g.text("paint_red", "DANGER ZONE", 0, -25, 0.035, 5, 0, flat=True, font="STENCIL")
    c.mark("BossSpawn", 0, 0, 0.1, 0, boss="Juggernaut", radius=40)
    for i in range(16):  # Barriers around, open at the four sides.
        a = math.radians(i * 22.5 + 11.25)
        if i % 4 in (0, 3):
            c.put("Barrier", math.cos(a) * 50, math.sin(a) * 44, 0, math.degrees(a) + 90)
    for x, y, a in ((-84, -34, 90), (84, -34, 90), (-84, 28, 0), (84, 28, 0)):
        c.put(f"Container{int(abs(x + y)) % 3}", x, y, 0, a)
    c.put("Container1", -98, -34, 0, 90)
    c.put("Container0", 84, 28, 8.9, 20)
    for x, y, a in ((-62, 6, 90), (65.5, -8, 90), (-22, -20, 30), (24, 22, 200), (-58, 34, 0), (56, 36, 15)):
        c.put("Sandbags", x, y, 0, a)
    for x, y, a in ((-66, -30, 20), (66, 14, -30), (30, -24, 10)):
        c.put("CratePile", x, y, 0, a)
    for x, y in ((-70, 10), (70, -34), (-26, 26)):
        for i in range(3):
            c.put("Barrel", x + (i % 2) * 2.6, y + (i // 2) * 2.5)
    for x, y, a in ((-104, -48, 135 + 0), (104, -48, 225), (-104, 44, 45), (104, 44, -45)):
        c.put("FloodMast", x, y, 0, a)
    lib.load(k.store, "Escort_0", "GunNest_0")
    c.put("Escort_0", -96, 6, 0, 25)
    for x, a in ((-40, 0), (40, 0)):
        c.put("GunNest_0", x, 40.6, 0, a)


def yards(k):
    """Motor pool, containers, obstacle course, water tower and the parked aircraft."""
    m = k.of("Parque de vehículos")
    lib.load(k.store, "Truck_0", "Truck_1", "Truck_2", "Escort_1", "ArmoredCar_1", "Carrier_1", "Tank_1", "Tank_3", "Van_1", "Jet_1", "Jet_3", "Airlifter_0", "Helicopter_0", "Tug_0", "WeaponCart_1", "Interceptor_0")
    g = m.ghost()
    rows = [(-404, 0, ["Truck_0", "Truck_1", "Truck_2", "Truck_0", None, "Escort_1", "Escort_1", "ArmoredCar_1", "Truck_1"]), (-316, 180, ["Escort_1", None, "Carrier_1", "Carrier_1", "Van_1", None, "Truck_2", "Truck_0", None])]
    for y, yaw, some in rows:
        s = 1 if yaw == 0 else -1
        for i in range(len(some) + 1):
            g.box("paint_white", 70 + i * 23 - 0.35, min(y - s * 17, y + s * 17), 0, 70 + i * 23 + 0.35, max(y - s * 17, y + s * 17), 0.03)
        g.box("paint_white", 70, y - s * 17 - 0.35, 0, 70 + len(some) * 23, y - s * 17 + 0.35, 0.03)
        for i, name in enumerate(some):
            if name:
                m.put(name, 81.5 + i * 23, y, 0, yaw)
        # Its roof: steel posts and corrugated sheets.
        if yaw == 0:
            for i in range(0, len(some) + 1, 3):
                x = 70 + i * 23
                for q in (y - 18, y + 17):
                    m.block("steel_grey", x, q, 0, 1.4, 1.4, 17 if q < y else 19.4)
                m.ghost().steel("steel_grey", (x, y - 20, 17.2), (x, y + 21, 20.2), 1.0, 1.6)
            for q in (-18, -6, 6, 18):
                z = 17.2 + (q + 20) / 41 * 3 + 0.9
                m.ghost().box("steel_dark", 68, y + q - 0.4, z, 70 + len(some) * 23 + 2, y + q + 0.4, z + 0.8)
            x1 = 72 + len(some) * 23
            m.ghost().hexa("corrugated", [(67, y - 21, 18.9), (x1, y - 21, 18.9), (x1, y + 22, 22.0), (67, y + 22, 22.0)], [(67, y - 21, 19.2), (x1, y - 21, 19.2), (x1, y + 22, 22.3), (67, y + 22, 22.3)])
            for i in range(6):
                m.light(90 + i * 36, y, 16, (1, 0.93, 0.82), 1.2, 40)
    for x in (62, 288):
        m.put("FloodMast", x, -362, 0, 90 if x < 100 else -90)
    parts.sign(m, "MOTOR POOL", 60, -284, 6, 12, 2.6, 0, "steel_green")
    for x in (55, 65):
        m.ghost().block("steel_light", x, -283.8, 0, 0.4, 0.4, 8)
    m.put("Tyres", 292, -300)
    m.put("Tyres", 292, -306, 0, 30)

    c = k.of("Patio de contenedores")
    for i, (x, y, z, a, t) in enumerate(((-160, -416, 0, 0, 0), (-138, -416, 0, 0, 2), (-116, -416, 0, 0, 1), (-94, -416, 0, 0, 0), (-149, -416, 8.9, 0, 1), (-105, -416, 8.9, 0, 2), (-160, -400, 0, 0, 1), (-138, -400, 0, 0, 0), (-68, -412, 0, 90, 2), (-168, -340, 0, 90, 0), (-168, -318, 0, 90, 1), (-168, -329, 8.9, 90, 2), (-70, -330, 0, 82, 1))):
        c.put(f"Container{t}", x, y, z, a)
    for x, y, a in ((-120, -374, 0), (-110, -374, 30), (-96, -350, 60), (-140, -350, 10), (-84, -300, 0)):
        c.put("CratePile", x, y, 0, a)
    for i in range(5):
        c.put("Pallet", -130 + i * 7, -388, 0, i * 11)
    for x, y in ((-104, -384), (-98, -384), (-150, -372)):
        loot(c, "WoodenCrate", x, y, 0, x % 40)
    loot(c, "MilitaryCrate", -88, -372, 0, 0)
    loot(c, "MilitaryCrate", -80, -372, 0, 0)
    crane(c.to(-112, -330))
    c.put("FloodMast", -56, -420, 0, 135)
    c.put("FloodMast", -174, -276, 0, 0 - 45)

    course(k.of("Pista de obstáculos"))

    t = k.of("Patio de tanques")
    for x, y, a, name in ((182, -150, 0, "Tank_1"), (408, -150, 0, "Tank_1"), (295, -150, 180, "Tank_3")):
        t.put(name, x, y, 0, a)
    for x in (182, 295, 408):
        t.ghost().box("paint_yellow", x - 11, -172, 0, x - 10.4, -128, 0.03)
        t.ghost().box("paint_yellow", x + 10.4, -172, 0, x + 11, -128, 0.03)
    for x in (172, 424):
        t.put("FloodMast", x, -198, 0, 180)
    water_tower(t.to(510, -50))

    a = k.of("Plataforma")
    a.put("Airlifter_0", 0, 170, 0, 180)
    for x, name in ((-410, "Jet_1"), (-250, "Jet_3"), (-190, "Jet_1")):
        a.put(name, x, 178, 0, 180)
        a.put("Cone", x - 18, 176)
        a.put("Cone", x + 18, 176)
    a.put("Helicopter_0", 225, 176, 0.04, 180)
    a.put("Tug_0", -276, 160, 0, 30)
    a.put("WeaponCart_1", -222, 158, 0, 80)
    a.put("Interceptor_0", 100, 158, 0, 90)
    for x in (-555, -270, -80, 90, 275, 560):
        a.put("FloodMast", x, 138, 0, 180)
    windsock(a.to(-260, 418))
    for i in range(4):  # Lights that tell the pilots their angle.
        q = a.to(-430, 398 + i * 5)
        q.box("steel_red", -1.2, -1.4, 0.4, 1.2, 1.4, 1.6, 0.1)
        q.ghost().box("glow_red" if i < 2 else "glow", -1.3, -0.9, 0.8, -1.2, 0.9, 1.4)
        q.ghost().box("steel_dark", -0.3, -1, 0, 0.3, 1, 0.4)
    for x, yaw, words in ((-440, 0, "A1"), (40, 0, "B2"), (440, 0, "C3")):
        q = a.to(x, 266, 0, yaw)
        q.box("steel_dark", -4, -0.4, 0.6, 4, 0.4, 4)
        for s in (-1, 1):
            q.ghost().box("steel_dark", s * 3 - 0.2, -0.2, 0, s * 3 + 0.2, 0.2, 0.6)
        q.ghost().box("paint_yellow", -3.7, -0.5, 0.9, 3.7, -0.4, 3.7)
        q.ghost().text("paint_black", words, 0, -0.5, 1.2, 2)


def crane(k):
    """A gantry crane over the containers."""
    g = k.ghost()
    for x in (-26, 26):
        for y in (-12, 12):
            k.box("steel_yellow", x - 1.4, y - 1.4, 1.6, x + 1.4, y + 1.4, 30, 0.1)
            for q in (-1, 1):
                g.rod("tyre", (x - 1.2, y + q * 2.2, 1.3), (x + 1.2, y + q * 2.2, 1.3), 1.3, sides=16)
            g.box("steel_dark", x - 1.6, y - 3.8, 1.8, x + 1.6, y + 3.8, 3.2)
        g.beam("steel_yellow", (x, -12, 8), (x, 12, 8), 1.2)
        g.beam("steel_yellow", (x, -12, 8), (x, 12, 29), 0.8)
        g.beam("steel_yellow", (x, -12, 30.6), (x, 12, 30.6), 2, 1.6)
    for y in (-3, 3):
        g.steel("steel_yellow", (-32, y, 32.75), (32, y, 32.75), 1.6, 3)
    g.box("steel_dark", -5, -4.4, 34.2, 5, 4.4, 37)
    g.box("steel_grey", -4, -3.6, 37, 4, 3.6, 39)
    for x in (-3, 3):
        for y in (-1.6, 1.6):
            g.rod("steel_dark", (x, y, 14.2), (x, y, 34.2), 0.1, sides=5, caps=False)
    g.box("steel_yellow", -10, -4.2, 13.2, 10, 4.2, 14.2)
    for x in (-9.6, 9.6):
        for y in (-3.8, 3.8):
            g.box("steel_dark", x - 0.3, y - 0.3, 12.3, x + 0.3, y + 0.3, 13.2)
    k.box("glass_dark", 26.4, -2.6, 21, 31, 2.6, 27)
    g.box("steel_yellow", 26, -3, 20.4, 31.4, 3, 21)
    g.box("steel_yellow", 26, -3, 27, 31.4, 3, 27.6)
    k.put("Container0", 0, 0, 0)
    for y in (-12, 12):
        parts.hatch(k, "paint_yellow", -30, y - 5, -22, y + 5, 0.04, 3, 1, 0.4)
        parts.hatch(k, "paint_yellow", 22, y - 5, 30, y + 5, 0.04, 3, 1, 0.4)


def course(k):
    """Where the soldiers train: walls, trunks, tyres, net, a bridge and a barbed crawl."""
    c = k.to(-252, -348)
    g = c.ghost()
    for i, h in enumerate((5, 7, 9)):
        c.box("wood_old", -56 + i * 14, -66, 0, -55 + i * 14, -46, h)
        for y in (-66, -56, -46):
            c.block("wood_dark", -55.5 + i * 14, y, 0, 1.4, 1.4, h + 0.6)
    for i in range(5):
        for s in (-1, 1):
            c.block("wood_dark", -6 + i * 9, -56 + s * 8, 0, 1, 1, 2.6 + (i % 2) * 1.4)
        c.rod("wood_dark", (-6 + i * 9, -65, 2.4 + (i % 2) * 1.4), (-6 + i * 9, -47, 2.4 + (i % 2) * 1.4), 0.6, sides=10)
        c.collide(-6.5 + i * 9, -65, 1.9 + (i % 2) * 1.4, -5.5 + i * 9, -47, 3 + (i % 2) * 1.4)
    for i in range(10):  # Tyres on the floor.
        for s in (0, 1):
            q = g.to(-54 + i * 4.4, -28 + s * 4.4 + (i % 2) * 0.6)
            q.lathe("tyre", 0, 0, [(0.9, 0.2), (1.5, 0), (1.95, 0.12), (2.05, 0.5), (1.95, 0.9), (1.5, 1.03), (0.9, 0.83), (0.9, 0.2)], 14)
    x = 28  # Tower with its net
    for a in (-7, 7):
        for b in (-7, 7):
            c.block("wood_dark", x + a, -22 + b, 0, 1.3, 1.3, 20)
    c.box("wood_old", x - 7.6, -29.6, 14.4, x + 7.6, -14.4, 15.2)
    parts.rail(c, [(x + 7, -29), (x + 7, -15), (x - 7, -15)], 15.2, 3.4, mat="wood_dark", bars=2)
    parts.ladder(c, x, -14.1, 0, 15.4, 180, mat="steel")
    for i in range(9):
        q = x - 6.6 + i * 1.65
        g.rod("net", (q, -36, 0.1), (q, -29.4, 15), 0.1, sides=5)
        t = i / 9
        g.rod("net", (x - 6.6, -36 + 6.6 * t, 0.1 + 14.9 * t), (x + 6.6, -36 + 6.6 * t, 0.1 + 14.9 * t), 0.1, sides=5)
    c.mark("Ladder", x, -33, 0, 0, height=15.4, width=13)
    for i in range(7):  # Crawl under the wire.
        for s in (0, 1):
            g.box("wood_dark", -55.2 + i * 7, 8 + s * 14 - 0.2, 0, -54.8 + i * 7, 8 + s * 14 + 0.2, 3)
        g.rod("steel_light", (-55 + i * 7, 8, 2.9), (-55 + i * 7, 22, 2.9), 0.06, sides=4)
    for i in range(6):
        g.rod("steel_light", (-55, 9 + i * 2.4, 2.9), (-13, 9 + i * 2.4, 2.9), 0.06, sides=4)
    g.box("earth", -56, 8, -0.5, -12, 22, 0.05)
    for s in (-1, 1):  # Balance beams
        c.box("wood_dark", 6, 14 + s * 3.4 - 0.6, 2.2, 50, 14 + s * 3.4 + 0.6, 3.2)
        for x in (8, 28, 48):
            g.box("wood_dark", x - 0.6, 14 + s * 3.4 - 0.9, 0, x + 0.6, 14 + s * 3.4 + 0.9, 2.2)
    for i in range(3):
        c.put("Sandbags", -44 + i * 26, 46, 0, 0)
    parts.sign(k, "TRAINING GROUND", -240, -269.6, 6, 18, 2.6, 0 + 180, "steel_green")
    for x in (-247, -233):
        g2 = k.ghost()
        g2.block("steel_light", x, -269.8, 0, 0.4, 0.4, 8)
    k.put("FloodMast", -314, -420, 0, 135)
    k.put("FloodMast", -190, -420, 0, 225)


def windsock(k):
    g = k.ghost()
    k.block("coping", 0, 0, 0, 2.4, 2.4, 0.8)
    g.rod("steel_white", (0, 0, 0.8), (0, 0, 20), 0.25, 0.18, 8)
    g.lathe("steel_dark", 0, 0, [(0, 19.8), (0.3, 19.8), (0.3, 20.4), (0, 20.4)], 8)
    g.beam("steel_dark", (0, 0, 19.6), (0.7, 0, 18.5), 0.12)
    g.beam("steel_dark", (0, 0, 19.7), (0.7, 0, 20.8), 0.12)
    at = [(0.6 + i * 1.7, 19.6 - i * i * 0.14, 1.25 - i * 0.14) for i in range(6)]
    for i, (p, q) in enumerate(zip(at, at[1:])):
        g.rod("plastic_orange" if i % 2 == 0 else "sheet", (p[0], 0, p[1]), (q[0], 0, q[1]), p[2], q[2], 14, caps=False)
        g.rod("plastic_orange" if i % 2 == 0 else "sheet", (q[0], 0, q[1]), (p[0], 0, p[1]), q[2] - 0.05, p[2] - 0.05, 14, caps=False)


def water_tower(k):
    g = k.ghost()
    r = 12
    for i in range(6):
        a = i * math.pi / 3
        p = (math.cos(a) * 15, math.sin(a) * 15, 0)
        q = (math.cos(a) * 10, math.sin(a) * 10, 42)
        k.block("coping", p[0], p[1], 0, 3, 3, 1)
        g.rod("steel_light", (p[0], p[1], 0.8), q, 0.6, sides=10)
        b = (i + 1) * math.pi / 3
        for z0, z1 in ((1, 21), (21, 41)):
            u = lambda t, z: (math.cos(t) * (15 - z * 5 / 42), math.sin(t) * (15 - z * 5 / 42), z)
            g.beam("steel_light", u(a, z0), u(b, z1), 0.28)
            g.beam("steel_light", u(b, z0), u(a, z1), 0.28)
            g.beam("steel_light", u(a, z1), u(b, z1), 0.45)
    g.lathe("steel_white", 0, 0, [(0, 38), (6, 39.5), (r, 45), (r, 50)], 28)
    g.lathe("band", 0, 0, [(r, 50), (r, 54)], 28)
    g.lathe("steel_white", 0, 0, [(r, 54), (r, 60), (r + 0.6, 60.2), (7, 64.6), (0, 66)], 28)
    g.rod("steel_light", (0, 0, 0), (0, 0, 39), 1.2, sides=12)
    k.collide(-1.2, -1.2, 0, 1.2, 1.2, 39)
    k.collide(-9, -9, 41, 9, 9, 62)
    g.lathe("grate", 0, 0, [(r - 0.5, 44.8), (r + 3, 44.8), (r + 3, 45.1), (r - 0.5, 45.1)], 28)
    n = 16
    for i in range(n):
        a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
        p, q = (math.cos(a) * (r + 2.8), math.sin(a) * (r + 2.8)), (math.cos(b) * (r + 2.8), math.sin(b) * (r + 2.8))
        g.rod("steel", (*p, 45), (*p, 48.4), 0.1, sides=5)
        g.rod("steel", (*p, 48.4), (*q, 48.4), 0.1, sides=5, caps=False)
        g.rod("steel", (*p, 46.7), (*q, 46.7), 0.08, sides=5, caps=False)
    parts.ladder(k, 0, -r - 3.6, 0, 45.4, 0, cage=True)
    g.ball("glow_red", 0, 0, 66.4, 0.6, 10, 6)


def signs(k):
    """Lamps of the streets, posts with where things are, shrubs."""
    k = k.of("Calles")
    for x in range(-520, 560, 74):
        if min(abs(x - v) for v in (V1, V2)) > 20 and abs(x) > 118:
            k.put("StreetLamp", x, H1 + R + 3, 0.5, 0)
        if abs(x) > 50 and min(abs(x - v) for v in (V1, V2)) > 20 and not 165 < x < 432:
            k.put("StreetLamp", x, H2 + R + 3, 0.5, 0)
    for y in (-170, -100, -40, 60, 110):
        if y not in (60,):
            k.put("StreetLamp", V1 - R - 3, y, 0.5, 90) if y != 110 else None
            k.put("StreetLamp", V2 + R + 3, y, 0.5, -90) if y != 110 else None
    for y in (-380, -310):
        for s in (-1, 1):
            k.put("StreetLamp", s * (R + 3), y, 0.5, -90 * s)
    def post(x, y, yaw, rows, back):
        """Read from both sides: `back` is for who comes the other way, so its arrows are those of that way."""
        q = k.to(x, y, 0, yaw)
        n = max(len(rows), len(back))
        for s in (-1, 1):
            q.block("steel_light", s * 6.4, 0, 0, 0.5, 0.5, 5 + n * 2.3)
        for side, some in ((0, rows), (180, back)):
            for i, words in enumerate(some):
                parts.sign(q.to(0, 0, 0, side), words, 0, -0.2, 5.4 + (n - 1 - i) * 2.3, 14, 2.1, 0, "steel_green")
    post(R + 9, -300, 0, ("HEADQUARTERS", "<  BARRACKS", "<  AIRCRAFT", "TANKS  -  HELICOPTERS  >"), ("VEHICLE GATE", "FUEL  -  MOTOR POOL", "CONTAINERS  >"))
    post(V1 - R - 9.5, H2 + 25, 0, ("<  BARRACKS 1 - 6", "<  MESS HALL", "AIRCRAFT  -  NORTH"), ("BARRACKS 1 - 6  >", "MESS HALL  >", "<  VEHICLE GATE"))
    post(V2 + R + 9.5, H2 + 25, 0, ("TANK HANGARS  >", "HELICOPTERS  -  NORTH"), ("VEHICLE GATE  >", "<  TANK HANGARS"))
    post(-460, H2 - R - 9, 180, ("AIR DEFENSE BATTERY",), ("BARRACKS 1 - 6",))
    post(400, H2 - R - 9, 180, ("FUEL DEPOT",), ("TANK HANGARS",))
    post(V1 - R - 9.5, H1 + 26, 0, ("CONTROL TOWER", "<  AIRCRAFT HANGARS"), ("AIRCRAFT HANGARS  >", "<  HEADQUARTERS", "BARRACKS  -  SOUTH"))
    post(V2 + R + 9.5, H1 + 26, 0, ("POWER STATION", "HELI HANGARS  >"), ("<  HELI HANGARS", "HEADQUARTERS  >", "TANK HANGARS  -  SOUTH"))
    rng = np.random.default_rng(3)
    # Shrubs in the grass between the barracks, in front of the wall and at the sides of the main building.
    spots = [(-471 + i * 62 + d, y) for i in range(5) for y in (-118, -99, -80, -61, -46) for d in (0,)]
    spots += [(s * 114.0, y) for s in (-1, 1) for y in range(-150, -30, 12) if abs(y + 86 + (8 if s > 0 else 0)) > 10 and not (s < 0 and -137 < y < -76)]  # Not before the doors, nor over the emergency stairs.
    spots += [(x, 420 + rng.random() * 3) for x in range(-540, 560, 38) if abs(abs(x) - 300) > 24 and abs(x - 145) > 22 and abs(x) > 16]
    spots += [(s * (24 + rng.random() * 12), y) for s in (-1, 1) for y in range(-392, -264, 13) if not (s > 0 and abs(y + 300) < 9)]
    for i, (x, y) in enumerate(spots):
        near = abs(x) in (114.0,) or i < 25  # Between two walls: smaller ones.
        k.put("Shrub", x + (0 if near else rng.random() * 2 - 1), y + rng.random() * 3, 0, rng.random() * 360, (0.42 if abs(x) == 114.0 else 0.6 + rng.random() * 0.25) if near else 0.8 + rng.random() * 0.6)
    # A path from the road to each barrack.
    for i in range(6):
        k.box("walk", -502 + i * 62 - 5, -204, -0.12, -502 + i * 62 + 5, -129.5, 0.3)
    # And from these to the porches of what the barracks share.
    for x in (-471, -347, -223):
        for s in (-1, 1):
            k.box("walk", x + s * 26, -141.5, -0.12, x + s * 7.5, -137.5, 0.3)


def build(k):
    import furniture

    furniture.build(k.store)
    if "PanelLamp" not in k.store.props:
        parts.library(k.store)
    small_props(k.store)
    ground(k)
    paint(k)
    plaza(k)
    fuel(k)
    power(k)
    cables(k)
    control_tower(k)
    arena(k)
    yards(k)
    signs(k)
