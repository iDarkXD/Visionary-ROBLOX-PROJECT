"""Comet Boulevard with its median of palms, the other streets, the lane around, the roundabout, and all that was left on them."""

import math

import numpy as np

import kit
import neon as N
import parts
import plan as P
import shapes
import shell

R, W_, SR, SW = P.ROAD, P.WALK, P.SIDE, P.SIDE_WALK
D, L = P.STREETS["Dune Street"], P.STREETS["Lantern Street"]
IN = P.RIM_Y - P.LANE  # Inner side of the lane around: 262.
EAST = P.RIM_X - P.LANE  # 490
WEST = -P.X
SQ = (360, -82, EAST, 82)  # The square of the roundabout.


def pave(k, mat, x0, y0, x1, y1, z0, z1):
    """A slab with the holes of what is under it that fall in it."""
    holes = [q for q in P.PITS if q[0] < x1 and q[2] > x0 and q[1] < y1 and q[3] > y0]
    parts.plate(k, mat, x0, y0, x1, y1, z0, z1, holes)


def strips(a, b, step=130):
    """A long thing in pieces, so that no mesh is too big."""
    n = max(1, round((b - a) / step))
    return [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]


def ground(k):
    r = k.of("Avenida")
    for a, b in strips(WEST, SQ[0]):
        pave(r, "road", a, -R, b, R, -0.6, 0)
    s = k.of("Calles")
    for x in (D, L):
        for y0, y1 in ((R, IN), (-IN, -R)):
            pave(s, "road", x - SR, y0, x + SR, y1, -0.6, 0)
    for y0, y1 in ((IN, IN + 24), (-IN - 24, -IN)):
        for a, b in strips(-504, P.RIM_X + P.LANE, 170):
            pave(s, "road_new", a, y0, b, y1, -0.6, 0)
    pave(s, "road_new", EAST, -IN, EAST + 24, IN, -0.6, 0)
    pave(s, "road_new", L - SR, IN + 24, L + SR, P.Y, -0.6, 0)
    # Pavements. Those of the boulevard go from corner to corner; those of the side streets, from there to the lane.
    w = k.of("Aceras")
    for x0, x1 in ((WEST + 6, D - SR), (D + SR, L - SR), (L + SR, SQ[0])):
        for a, b in strips(x0, x1):
            for y0, y1 in ((R, W_), (-W_, -R)):
                pave(w, "sidewalk", a, y0, b, y1, -0.6, P.KERB)
    for x in (D, L):
        for e in (-1, 1):
            a, b = sorted((x + e * SR, x + e * SW))
            for y0, y1 in ((W_, IN), (-IN, -W_)):
                pave(w, "sidewalk", a, y0, b, y1, -0.6, P.KERB)
    # What is between the buildings
    for i, (x0, x1) in enumerate(((WEST + 6, D - SW), (D + SW, L - SW), (L + SW, SQ[0]), (SQ[0], EAST))):
        for y0, y1 in ((W_ if i < 3 else 82, IN), (-IN, -W_ if i < 3 else -82)):
            for a, b in strips(x0, x1, 150):
                pave(k.of("Suelo"), ("sand", "asphalt", "asphalt", "asphalt")[i], a, y0, b, y1, -0.6, -0.05)


def circle(k):
    """The roundabout, in its square, with the ways in of the avenue, of the parking and of the lane."""
    k = k.of("Rotonda")
    cx, r, isle = P.HUB, P.CIRCLE, P.ISLAND
    shapes.ring(k, "road", cx, 0, isle, r, -0.6, 0, 48)
    k.collide(SQ[0], SQ[1], -0.6, SQ[2], SQ[3], 0)
    n = 72
    x0, y0, x1, y1 = SQ

    def edge(t):
        c, s = math.cos(t), math.sin(t)
        d = min((x1 - cx) / c if c > 1e-6 else (x0 - cx) / c if c < -1e-6 else 1e9, y1 / abs(s) if abs(s) > 1e-6 else 1e9)
        return cx + d * c, d * s

    corners = [math.atan2(y, x - cx) % (2 * math.pi) for x in (x0, x1) for y in (y0, y1)]
    ts = sorted({round(2 * math.pi * i / n, 5) for i in range(n)} | {round(t, 5) for t in corners})
    for a, b in zip(ts, ts[1:] + [ts[0] + 2 * math.pi]):
        m = math.degrees((a + b) / 2) % 360
        q = [(cx + r * math.cos(a), r * math.sin(a)), edge(a), edge(b), (cx + r * math.cos(b), r * math.sin(b))]
        if math.dist(q[0], q[1]) < 0.4 and math.dist(q[2], q[3]) < 0.4:
            continue
        way = 149 < m < 211 or m < 24 or m > 336 or 247 < m < 293
        if way:
            k.ghost().hexa("road", [(*p, -0.6) for p in q], [(*p, 0) for p in q])
        else:
            k.ghost().hexa("sidewalk", [(*p, -0.6) for p in q], [(*p, P.KERB) for p in q])
            far = (math.dist(q[1], (cx, 0)) + math.dist(q[2], (cx, 0))) / 2
            half = math.tan((b - a) / 2) * (r + far) / 2
            k.to(cx, 0, 0, math.degrees((a + b) / 2)).collide(r, -half, -0.6, far, half, P.KERB)
    shapes.ring(k.ghost(), "paint_amber", cx, 0, isle + 1.2, isle + 1.8, 0, 0.03, 48)
    for i in range(24):
        a = math.radians(i * 15)
        if i % 5:
            shapes.ring(k.ghost(), "paint_old", cx, 0, 45.6, 46.4, 0, 0.03, 48, i * 15, 8)


def median(k):
    k = k.of("Mediana")
    rng = np.random.default_rng(5)
    for x0, x1 in ((-446, D - 24), (D + 24, -150), (-128, 0), (22, L - 24), (L + 24, 334)):
        k.box("kerb", x0, -5, -0.4, x1, 5, 0.7, 0.12)
        k.box("sand", x0 + 0.7, -4.3, 0.7, x1 - 0.7, 4.3, 0.85, solid=False)
        n = max(1, int((x1 - x0) / 33))
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n + rng.uniform(-2, 2)
            dice = rng.random()
            if dice < 0.72:
                k.put(f"PalmTree{rng.integers(4)}", x, 0, 0.7, rng.uniform(0, 360), rng.uniform(1.05, 1.4))
            elif dice < 0.85:
                k.put("PalmFallen", x, 0, 0.8, rng.uniform(-14, 14))
            for _ in range(2):
                k.put(("Agave", "DryBush", "Cactus")[rng.integers(3)], x + rng.uniform(6, 15) * rng.choice((-1, 1)), rng.uniform(-2, 2), 0.7, rng.uniform(0, 360), rng.uniform(0.7, 1.1))


def paint(k):
    g = k.of("Avenida").ghost()
    for y in (-18, 18):
        for x0, x1 in ((WEST, D - 24), (D + 24, L - 24), (L + 24, 366)):
            for a, b in strips(x0, x1, 120):
                parts.dashed(g, "paint_old", (a, y), (b, y), 0.6, 9, 11, 0.03)
    for y in (-6.4, 6.4):
        for x0, x1 in ((-446, D - 24), (D + 24, L - 24), (L + 24, 334)):
            parts.line(g, "paint_amber", (x0, y), (x1, y), 0.4, 0.03)
    h = k.of("Calles").ghost()
    for x in (D, L):
        for y0, y1 in ((36, 258), (-258, -36)):
            parts.dashed(h, "paint_amber", (x, y0), (x, y1), 0.6, 9, 9, 0.03)
    for y in (-P.RIM_Y, P.RIM_Y):
        parts.dashed(h, "paint_amber", (-490, y), (490, y), 0.5, 9, 13, 0.03)
    parts.dashed(h, "paint_amber", (P.RIM_X, -258), (P.RIM_X, 258), 0.5, 9, 13, 0.03)
    rng = np.random.default_rng(4)
    for x, y0, y1 in ((D - 22, -30, 30), (D + 22, -30, 30), (L - 22, -30, 30), (L + 22, -30, 30), (-139, -30, 30), (11, -30, 30)):  # Where one crossed on foot
        for i in range(12):
            y = y0 + 2.5 + i * 5
            if rng.random() < 0.8 and (abs(y) > 5.4 or abs(x - (D if x < -200 else L)) < 23):
                g.box("paint_amber", x - 2.6, y - 0.8, 0, x + 2.6, y + 0.8, 0.03)


UNDER = ((-190, -120), (24, 54))  # Of the north pavement: what the canopies of the Comet and of the theatre cover


def furniture(k):
    """Lamps, lights of the corners, benches and the rest of the pavement."""
    k = k.of("Aceras")
    rng = np.random.default_rng(11)
    clear = [(a - 4, c + 4, 1 if b > 0 else -1) for a, b, c, d in P.PITS[len(P.POOLS):]]
    free = lambda x, e: not any(a < x < b and s == e for a, b, s in clear) and min(abs(x - D), abs(x - L)) > 20
    for e in (1, -1):
        i = 0
        x = -492 if e > 0 else -470
        while x < 352:
            if min(abs(x - D), abs(x - L)) > 18 and not (e > 0 and any(a < x < b for a, b in UNDER)):
                k.put("LamppostOn" if (i * 5 + (e > 0)) % 7 < 3 else "Lamppost", x, e * (R + 1.6), P.KERB, 90)
            spot = x + 22
            n = ("PlazaBench", "NewsBoxes", "Hydrant", "PlazaBench", "PhoneBox", "Planter", "Litter")[(i * 3 + (e < 0) * 2) % 7]
            if free(spot, e) and spot < 352:
                k.put(n, spot, e * (R + 3.4), P.KERB, 0 if e < 0 else 180)
                if n == "Litter":
                    k.put("Trashbags", spot + 4, e * (R + 3.6), P.KERB, rng.uniform(0, 360))
            i += 1
            x += 44
    for x in (D, L):
        for sx, sy, yaw in ((1, 1, 0), (-1, -1, 180), (-1, 1, 90), (1, -1, -90)):
            k.put("TrafficLight", x + sx * (SR + 1.8), sy * (R + 1.8), P.KERB, yaw)
        for y in (90, 150, 210, -90, -150, -210):
            k.put("LamppostOn" if y in (90, -150) else "Lamppost", x + (SR + 1.6) * (1 if y % 60 else -1), y, P.KERB, 0)
        s = k.to(x - SR - 6, R + 2.2, P.KERB)  # Names of the streets
        s.rod("steel_dark", (0, 0, 0), (0, 0, 11), 0.18, sides=6)
        for yaw, z, words in ((0, 10, "DUNE ST" if x == D else "LANTERN ST"), (90, 8.4, "COMET BLVD")):
            f = s.to(0, 0, z, yaw).ghost()
            f.box("enamel_teal", -3.2, -0.1, 0, 3.2, 0.1, 1.4)
            f.text("paint_white", words, 0, -0.11, 0.35, 0.95)
            f.to(0, 0, 0, 180).text("paint_white", words, 0, -0.11, 0.35, 0.95)
    for x, y in ((-420, 12), (-210, -20), (-60, 20), (80, -12), (250, 14), (D, 120), (L, -170)):
        k.put("Manhole", x, y, 0, 0)


def cars(k):
    """What was going out of the city when everything stopped: the lanes to the west are full."""
    k = k.of("Coches")
    rng = np.random.default_rng(17)
    names = ("Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0", "Wreck0", "Wreck1", "Wreck2", "Wreck3", "Wreck0", "Wreck3")

    def one(x, y, yaw, n=None):
        if n is None and y > 0 and (-168 < x < -116 or x < -486):  # The bus and the control are there.
            return
        n = n or names[rng.integers(len(names))]
        k.put(n, x, y, 0, yaw if n.startswith("Wreck") else yaw - 90)

    for y in (12, 24.5):  # Queue to the west, on the north side
        x = -500 + rng.uniform(0, 14)
        while x < 330:
            jam = x < -120
            if min(abs(x - D), abs(x - L)) > 24 and rng.random() < (0.72 if jam else 0.3):
                one(x, y + rng.uniform(-1.4, 1.4), 180 + rng.uniform(-9, 9))
            x += rng.uniform(21, 30) if jam else rng.uniform(34, 60)
    for x, y, a, n in ((-468, -13, 10, None), (-360, -25, -4, None), (-196, -14, 24, None), (-70, -24, 3, None), (36, -12, -30, None), (96, -25, 2, None), (232, -14, 8, None), (318, -24, -16, None), (D + 5, 74, 86, None), (D - 7, -118, 95, None), (L + 6, 96, 262, None), (L - 6, -96, 84, None), (L + 5, 212, 80, None), (D, -210, 60, None), (P.RIM_X, 150, 92, None), (0, P.RIM_Y + 2, 176, None), (-150, -P.RIM_Y, 5, None), (300, -P.RIM_Y - 2, 0, None), (398, 40, 130, None), (470, -32, 60, None)):
        one(x, y, a, n)
    k.put("WreckBus", -142, 17, 0, 158)
    k.put("WreckBus", 196, -19, 0, 4)
    k.put("Bus0", -326, -20, 0, -88)
    k.put("Ambulance", 60, 23, 0, 80)
    for x, y, a in ((-498, 8, 90), (-498, 20, 80), (-498, -16, 96), (-497, -26, 90)):  # The control at the way out, that did not hold.
        k.put("Barrier", x, y, 0, a)
    k.put("Sandbags", -488, -24, 0, 90)
    k.put("Sandbags", -488, 27, 0, 90)
    for i in range(6):
        k.put("Cone", -480 + i * 7, -4 + rng.uniform(-2, 2) - 4, 0)
    shell.loot(k, "MilitaryCrate", -482, -26.6, 0, 10)
    shell.loot(k, "AmmoBox", -480, 27.6, 0, 80)
    for x, y in ((-405, 18), (-250, 24), (-20, -20), (120, 18), (280, 22), (L + 9, -210), (D - 9, 190)):
        for _ in range(3):
            k.put(("Suitcase0", "Suitcase1", "Suitcase2", "Backpack0", "BoxOpen", "SuitcaseOpen")[rng.integers(6)], x + rng.uniform(-6, 6), y + rng.uniform(-4, 4), 0, rng.uniform(0, 360))
        shapes.soot(k, x + 9, y, 6, 0.03, seed=int(x + 600))
    shell.loot(k, "WoodenCrate", -118, 22, 0, 20)
    shell.loot(k, "AmmoBox", 214, -24, 0, 70)
    shell.loot(k, "WoodenCrate", L - 10, 180, 0, 100)
    shell.loot(k, "MilitaryCrate", D + 10, -160, 0, 85)


def sand(k):
    """The desert that is coming back."""
    k = k.of("Arena")
    for i, (x0, y0, x1, y1, h, lean) in enumerate(((-516, 26, -470, 47, 3, (0, 1)), (-424, -31, -384, -16, 2, (0, -1)), (-94, 16, -40, 31, 2.4, (0, 1)), (110, -31, 134, -18, 2, (0, -1)), (290, 14, 350, 31, 2.4, (0, 1)), (D - 16, 214, D + 2, 258, 2.6, (-1, 0)),
                                                     (L - 2, -250, L + 16, -200, 2.4, (1, 0)), (-506, 262, -430, 286, 6, (-1, 0)), (-506, -286, -440, -262, 6, (-1, 0)), (488, 180, 514, 262, 4, (1, 0)), (380, -286, 470, -270, 3, (0, -1)), (-60, 272, 30, 286, 3, (0, 1)),
                                                     (440, 26, 478, 60, 2, (0.7, 0.7)), (-230, -31, -200, -20, 1.6, (0, -1)), (-34, 47, 30, 56, 0.01, (0, 1)))):
        if h > 0.1:
            shell.dune(k, x0, y0, x1, y1, h, lean, i + 30)


def border(k):
    """A rail at the edge of the plateau, with the ways out of the west and of the north."""
    k = k.of("Borde")
    y = P.RIM_Y + P.LANE + 1.6
    x, low = P.FAR_X + P.LANE + 1.6, P.FAR_Y - P.LANE - 1.6
    lines = [((-508, y), (L - SR - 2, y)), ((L + SR + 2, y), (x, y)), ((x, y), (x, low)), ((x, low), (-508, low)), ((-520, -90.4), (-520, -R - 14)), ((-512, R + 14), (-512, y))]
    rng = np.random.default_rng(2)
    for a, b in lines:
        d = math.dist(a, b)
        n = max(1, round(d / 14))
        for i in range(n):
            if rng.random() < 0.12:
                continue
            p, q = [tuple(a[j] + (b[j] - a[j]) * t / n for j in (0, 1)) for t in (i, i + 1)]
            k.beam("mast_old", (*p, 2.1), (*q, 2.1 if rng.random() < 0.85 else 0.9), 0.25, 1.1)
            k.beam("angle_rust", (*p, -0.6), (*p, 2.7), 0.5)
            yaw = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
            k.to(*p, 0, yaw).collide(0, -0.2, 0, d / n, 0.2, 2.8)


def welcome(k):
    """The sign that said hello, at the beginning of the median: a rocket that comes out of the name."""
    k = k.of("Bienvenida").to(-470, 0)
    k.box("kerb", -14, -6, -0.4, 14, 6, 1.0, 0.2)
    k.box("sand", -13.2, -5.2, 1.0, 13.2, 5.2, 1.2, solid=False)
    f = k.to(0, 0, 1)
    for y in (-4.4, 4.4):
        f.box("enamel_red", -0.8, y - 0.8, 0, 0.8, y + 0.8, 38)
    for yaw in (-90, 90):
        q = f.to(0, 0, 0, yaw).to(0, -1.5)
        out = [(-17, 16), (13, 13), (18, 20), (15, 33), (-13, 35), (-19, 26)]
        N.panel(q, "enamel_teal", out, 0, 1.45)
        N.panel(q, "enamel_cream", [(x * 0.91, 24.3 + (z - 24.3) * 0.88) for x, z in out], -0.15, 0.1)
        N.tube(q.to(0, -0.1), "pink", [(x * 0.96, 24.3 + (z - 24.3) * 0.95) for x, z in out], 0.2, yaw < 0, True)
        N.letters(q, "WELCOME TO", -1, 28.4, 2.7, "red", "BRUSH", 0.9, 3, y=-0.2)
        N.letters(q, "LOST VEGAS", 0, 21.6, 5.2, "amber", "COOPER", 0.8, 5, y=-0.2)
        q.text("p_teal", "THE CITY THAT FORGOT TO SLEEP", 0, -0.16, 18, 1.35, font="COOPER")
        N.tube(q, "cyan", [(-12, 38), (-4, 41), (6, 47)], 0.2, hold=1.5, frame=True)
        N.tube(q, "violet", [(-11, 36.6), (-2, 39.4), (8, 45)], 0.2, False, hold=1.5, frame=True)
    f.ghost().beam("steel_dark", (0, 0, 30), (0, 0, 47), 0.6)
    r = f.to(0, 0, 46)
    r.ghost().lathe("enamel_cream", 0, 0, [(0, 0), (1.6, 0), (2.3, 4), (1.9, 8), (0, 13)], 14)
    r.ghost().lathe("enamel_red", 0, 0, [(1.95, 8), (0, 13.1)], 14)
    for i in range(3):
        a = math.radians(i * 120)
        r.ghost().beam("enamel_red", (math.cos(a) * 1.6, math.sin(a) * 1.6, 3), (math.cos(a) * 4, math.sin(a) * 4, -1), 0.3, 2.4)
    for x, y in ((-10, 3), (10, -3), (9, 3.4)):
        k.put("Agave", x, y, 1)
    k.put("Cactus", -9, -3, 1, 40, 1.2)


def arch(k):
    """Of tubes, over the whole boulevard, in the middle of the city."""
    k = k.of("Arco").to(-47, 0)
    for e in (-1, 1):
        k.box("limestone", -2.4, e * 39 - 2.4, P.KERB, 2.4, e * 39 + 2.4, 5)
        shapes.lattice(k.to(0, e * 39), 1.6, 1.2, 5, 34, 6, ("enamel_teal", "enamel_teal"), 0.35, 0.2)
        k.collide(-1.6, e * 39 - 1.6, 5, 1.6, e * 39 + 1.6, 34)
        N.tube(k.to(0, e * 39, 34, 90), "amber", N.star(0, 4.4, 4), 0.24, e > 0, True)
        k.ghost().beam("steel_dark", (0, e * 39, 34), (0, e * 39, 38), 0.4)
    pts = [(39 * math.cos(math.pi * i / 20), 34 + 13 * math.sin(math.pi * i / 20)) for i in range(21)]
    for x in (-1.2, 1.2):
        for h in (0, 3):
            for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
                k.ghost().beam("enamel_teal", (x, y0, z0 + h), (x, y1, z1 + h), 0.35)
    for i, ((y0, z0), (y1, z1)) in enumerate(zip(pts, pts[1:])):
        k.ghost().beam("steel_dark", (-1.2, y0, z0), (-1.2, y1, z1 + 3), 0.18)
        k.ghost().beam("steel_dark", (1.2, y0, z0), (1.2, y1, z1 + 3), 0.18)
        k.ghost().beam("steel_dark", (-1.2, y0, z0), (1.2, y0, z0), 0.2)
    for yaw in (90, -90):
        f = k.to(0, 0, 0, yaw).to(0, -1.7)
        f.ghost().box("enamel_dark", -29, 0.1, 34.6, 29, 0.5, 42.4)
        for u in (-24, 0, 24):
            f.ghost().beam("steel_dark", (u, 0.6, 42), (u, 1.2, 44.6 if u else 47), 0.25)
        N.letters(f, "COMET BOULEVARD", 0, 36.4, 5.2, "cyan" if yaw > 0 else "pink", "BROADWAY", 0.75, 4 + yaw, y=0)
        N.bulbs(f.to(0, 0.34), [(-39 * math.cos(math.pi * i / 20), 34 + 13 * math.sin(math.pi * i / 20) + 3.3) for i in range(21)], 2.2, 0.34, 3)


def alleys(k):
    """The narrow places between the buildings, by which one gets to the back of all."""
    k = k.of("Callejones")
    for x, y, n, a in ((-47, 90, "Dumpster", 90), (-48, 130, "Trashbags", 0), (-46, 200, "Dumpster", 88), (-104, -90, "Dumpster", -90), (-105, -150, "Trashbags", 30), (-103.5, -210, "Tyres", 0), (25, -100, "Dumpster", 90), (25, -180, "Trashbags", 60), (378, -120, "Dumpster", 90), (377, -200, "Trashbags", 20),
                       (190, 100, "PlazaBench", 0), (240, 96, "NewsBoxes", 180), (460, 104, "PlazaBench", 0), (-300 + 6, 240, "Litter", 0)):
        k.put(n, x, y, 0, a)
    for x, y, n, a in ((-46, 160, "WoodenCrate", 90), (-104, -180, "WoodenCrate", 80), (24.6, -140, "AmmoBox", 90), (378, -160, "MilitaryCrate", 90), (-46, 246, "ToolCart", 90)):
        shell.loot(k, n, x, y, 0, a)


def build(k):
    ground(k)
    circle(k)
    median(k)
    paint(k)
    furniture(k)
    cars(k)
    sand(k)
    border(k)
    welcome(k)
    arch(k)
    alleys(k)
    import suburbs
    import west

    suburbs.build(k)
    west.build(k)
