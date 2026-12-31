"""The Rattler: a coaster of wood around the fair. One can walk up its lift hill, that has the best view of the south, and follow the rails until
where they broke. Frame of `fair`: x to the east, y to the north, from the south west corner of the fair, on the sand."""

import math

import numpy as np

import kit
import neon as N
import parts
import plan as P
import shapes
import shell

WAY = [(250, 22, 9), (280, 22, 9), (310, 22, 9), (330, 22, 10), (405, 22, 40), (470, 22, 66), (490, 24, 71), (509, 34, 70), (518, 54, 64), (519, 90, 38), (519, 128, 12), (519, 152, 9), (519, 185, 27),
       (519, 218, 42), (517, 254, 38), (506, 290, 31), (482, 313, 26), (448, 319, 17), (420, 319, 9), (394, 319, 16), (366, 318, 28), (344, 306, 28), (332, 280, 22), (331, 246, 9), (332, 214, 14),
       (335, 184, 25), (338, 152, 20), (339, 124, 9), (330, 100, 12), (306, 86, 17), (270, 83, 19), (220, 83, 13), (170, 83, 19), (120, 82, 12), (76, 80, 18), (44, 70, 19), (29, 48, 15), (42, 28, 11), (74, 22, 9), (130, 22, 14), (190, 22, 9)]
STEP = 4.0
W = 5.6
GAP = (366, 394)  # Where it broke: x of the last stretch of the north


def curve():
    """Points at the same distance along the way, and the frame of each one: tangent, side and up."""
    p = np.array(WAY, float)
    n = len(p)
    dense = []
    for i in range(n):
        a, b, c, d = p[(i - 1) % n], p[i], p[(i + 1) % n], p[(i + 2) % n]
        for t in np.linspace(0, 1, 24, endpoint=False):
            dense.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    dense = np.array(dense + [dense[0]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))])
    m = int(s[-1] / STEP)
    at = np.linspace(0, s[-1], m, endpoint=False)
    q = np.stack([np.interp(at, s, dense[:, i]) for i in range(3)], 1)
    out = []
    for i in range(m):
        t = q[(i + 1) % m] - q[i - 1]
        t /= np.linalg.norm(t)
        side = np.array([t[1], -t[0], 0]) / math.hypot(t[0], t[1])  # To the right
        a, b = q[i] - q[i - 2], q[(i + 2) % m] - q[i]
        turn = math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])
        bank = max(-0.45, min(0.45, -turn * 1.0))  # To the inside of the curve
        up = np.cross(side, t)
        side2 = side * math.cos(bank) - up * math.sin(bank)
        out.append((q[i], t, side2, np.cross(side2, t)))
    return out


def gone(p):
    return p[1] > 300 and GAP[0] < p[0] < GAP[1]


def frame(p, t, side, up):
    """A matrix whose +y is the way that the train goes."""
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = side, t, up, p
    return m


def library(store):
    if "CoasterCar" in store.props:
        return
    p = kit.prop(store, "CoasterCar").ghost()
    p.hexa("enamel_red", [(-2.3, -3.6, 0.6), (2.3, -3.6, 0.6), (2.1, 3.6, 0.6), (-2.1, 3.6, 0.6)], [(-2.6, -3.8, 2.4), (2.6, -3.8, 2.4), (2.4, 3.8, 2.8), (-2.4, 3.8, 2.8)])
    p.beam("enamel_yellow", (-2.62, -3.6, 1.9), (-2.4, 3.6, 2.1), 0.12, 0.4)
    p.beam("enamel_yellow", (2.62, -3.6, 1.9), (2.4, 3.6, 2.1), 0.12, 0.4)
    for y in (-3.2, 0.2):
        p.box("vinyl_red", -2, y, 2.4, 2, y + 0.7, 4.6, 0.1)
        p.rod("chrome_old", (-2, y + 2.2, 3.4), (2, y + 2.2, 3.4), 0.12, sides=6)
    for y in (-2.4, 2.4):
        for e in (-1.9, 1.9):
            p.rod("steel_dark", (e - 0.25, y, 0.5), (e + 0.25, y, 0.5), 0.5, sides=8)
    p.collide(-2.5, -3.7, 0.2, 2.5, 3.7, 2.6)


def rails(k, pts):
    g = k.ghost()
    n = len(pts)
    for i in range(n):
        p, t, side, up = pts[i]
        q, _, side1, up1 = pts[(i + 1) % n]
        if gone(p) or gone(q):
            continue
        old = (i * 13) % 17 == 0
        for e in (-1, 1):
            a, b = p + side * e * 1.9 + up * 0.1, q + side1 * e * 1.9 + up1 * 0.1
            g.beam("beam_wood", tuple(a - up * 0.45), tuple(b - up1 * 0.45), 0.9, 0.9, up=tuple(up))
            g.beam("rail_steel", tuple(a + up * 0.12), tuple(b + up1 * 0.12), 0.5, 0.2, up=tuple(up))
        for u in (0.25, 0.75):  # Ties
            c = p + (q - p) * u - up * 0.95
            if not (old and u > 0.5):
                g.beam("wood_dark", tuple(c - side * W * 0.62), tuple(c + side * W * 0.62), 0.7, 0.4, up=tuple(up))
        k.beam("ply", tuple(p - up * 0.72 - t * 0.1), tuple(q - up1 * 0.72 + t * 0.1), 2.6, 0.12, up=tuple(up))
        m = frame(p, t, side, up)
        k.collide(-W * 0.67, -0.2, -1.2, W * 0.67, STEP + 0.3, -0.1, m)


def bents(k, pts):
    """What carries it: two legs that open to below, with crosses of wood."""
    g = k.ghost()
    n = len(pts)
    rng = np.random.default_rng(3)
    last = None
    for i in range(0, n, 3):
        p, t, side, up = pts[i]
        flat = np.array([side[0], side[1], 0]) / math.hypot(side[0], side[1])
        h = p[2] - 1.2
        near = min((abs(p[0] - GAP[0]), abs(p[0] - GAP[1]))) < 10 and p[1] > 300
        if gone(p):
            last = None
            continue
        if h < 1.5:
            last = None
            continue
        if 246 < p[0] < 316 and p[1] < 40:  # The station carries it.
            last = None
            continue
        lean = 0.11
        lo = [np.array([p[0], p[1], 0]) + flat * e * (2.9 + h * lean) for e in (-1, 1)]
        hi = [p - up * 1.2 + side * e * 2.7 for e in (-1, 1)]
        for a, b in zip(lo, hi):
            k.beam("beam_wood", tuple(a - (0, 0, 0.3)), tuple(b), 0.9, 0.9, solid=True, up=tuple(t))
        g.beam("beam_wood", tuple(hi[0] - side * 0.6), tuple(hi[1] + side * 0.6), 0.8, 0.9)
        levels = max(1, round(h / 12))
        pts_ = [[lo[e] + (hi[e] - lo[e]) * j / levels for j in range(levels + 1)] for e in (0, 1)]
        for j in range(levels):
            if j:
                g.beam("beam_wood", tuple(pts_[0][j]), tuple(pts_[1][j]), 0.4, 0.8)
            if rng.random() < 0.88:
                a, b = (0, 1) if (i // 3 + j) % 2 else (1, 0)
                g.beam("beam_wood", tuple(pts_[a][j]), tuple(pts_[b][j + 1]), 0.35, 0.7)
        if last is not None:
            for e in (0, 1):
                m = min(len(last[e]), len(pts_[e]))
                for j in range(1, m):
                    if rng.random() < 0.85 and (j < m - 1 or m < 3):
                        g.beam("beam_wood", tuple(last[e][j]), tuple(pts_[e][j]), 0.35, 0.7)
                if m > 1 and (i // 3) % 2 and rng.random() < 0.9:
                    g.beam("beam_wood", tuple(last[e][0]), tuple(pts_[e][1]), 0.3, 0.6)
        last = pts_


def lift(k, pts):
    """A path of boards with its rail by the side of the hill where the chain pulls, and a landing at the crest."""
    hill = [q for q in pts if q[0][1] < 30 and 309 < q[0][0] < 492]
    for a, b in zip(hill, hill[1:]):
        p, q = a[0] + a[2] * 5.0, b[0] + b[2] * 5.0
        k.beam("walk", tuple(p - (0, 0, 1.0)), tuple(q - (0, 0, 1.0)), 2.6, 0.3, solid=True)
    path = [tuple(q[0] + q[2] * 6.2 - (0, 0, 0.8)) for q in hill[::2]]
    parts.rail(k.ghost(), path, 0, 3.4, "enamel_yellow", 2, 8, 0.12, False)
    for a, b in zip(hill, hill[1:]):  # The chain
        k.ghost().beam("chrome_old", tuple(a[0] - (0, 0, 0.35)), tuple(b[0] - (0, 0, 0.35)), 0.5, 0.2)
    c = hill[-1][0]
    f = k.to(c[0] - 4, c[1] - 11, c[2] - 1)
    f.box("walk", -7, -4, -0.6, 7, 6, 0)
    parts.rail(f, [(-7, 6), (-7, -4), (7, -4), (7, 6)], 0, 3.4, "enamel_yellow", 2, 6)
    for x in (-6, 6):
        k.beam("beam_wood", (c[0] - 4 + x, c[1] - 14.4, 0), (c[0] - 4 + x, c[1] - 14.4, c[2] - 1.6), 0.9, 0.9, solid=True, up=(1, 0, 0))
        k.ghost().beam("beam_wood", (c[0] - 4 + x, c[1] - 14.4, c[2] - 10), (c[0] - 4 + x, c[1] - 5, c[2] - 1.6), 0.6)
    for z in range(10, int(c[2]) - 4, 14):
        k.ghost().beam("beam_wood", (c[0] - 10, c[1] - 14.4, z), (c[0] + 2, c[1] - 14.4, z), 0.5, 0.8)
        k.ghost().beam("beam_wood", (c[0] - 10, c[1] - 14.4, z - 10), (c[0] + 2, c[1] - 14.4, z), 0.4, 0.6)
    shell.loot(f, "MilitaryCrate", -3.6, -2, 0, 0)
    shell.loot(f, "WeaponCabinet", 4.2, -2.4, 0, 180)
    k.ghost().rod("steel_grey", (c[0] + 2, c[1] - 14, c[2] - 1), (c[0] + 2, c[1] - 14, c[2] + 17), 0.25, sides=6)
    shell.both(k, "cloth_yellow", [(c[0] + 2, c[1] - 14, c[2] + 16.8), (c[0] + 9, c[1] - 14, c[2] + 14.6), (c[0] + 2, c[1] - 14, c[2] + 12.4)], [(0, 1, 2)])


def station(k):
    """Where one got on: two platforms with a roof of a gable, and the big sign over the front, that looks to the north."""
    x0, x1, y = 250, 312, 22
    z = 8.6
    for a, b in ((y - 13, y - 3.6), (y + 3.6, y + 15)):
        k.box("floor_wood", x0, a, z - 0.8, x1, b, z)
        for x in np.linspace(x0 + 1, x1 - 1, 6):
            for v in (a + 0.6, b - 0.6):
                k.box("beam_wood", x - 0.5, v - 0.5, -0.3, x + 0.5, v + 0.5, z - 0.8)
    for x in np.linspace(x0 + 1, x1 - 1, 6):  # What is under the rails
        k.box("beam_wood", x - 0.5, y - 3, -0.3, x + 0.5, y - 2, z - 0.6)
        k.box("beam_wood", x - 0.5, y + 2, -0.3, x + 0.5, y + 3, z - 0.6)
        for v in (y - 12.4, y + 14.4):
            k.box("enamel_teal", x - 0.4, v - 0.4, z, x + 0.4, v + 0.4, z + 12)
        k.ghost().beam("beam_wood", (x, y - 14, z + 12), (x, y + 1, z + 19), 0.6, 1)
        k.ghost().beam("beam_wood", (x, y + 16, z + 12), (x, y + 1, z + 19), 0.6, 1)
    n = 6
    for i in range(n):
        a, b = x0 - 2 + i * (x1 - x0 + 4) / n, x0 - 2 + (i + 1) * (x1 - x0 + 4) / n
        shell.slope(k, "roof_sheet", a, b, y - 15, z + 12.2, y + 1, z + 19.8, 0.3)
        if i != 4:
            shell.slope(k.to(a + b, 2 * (y + 1), 0, 180), "roof_sheet", a, b, y - 15, z + 12.2, y + 1, z + 19.8, 0.3)
    parts.rail(k, [(x0, y - 13), (x1, y - 13)], z, 3.4, "enamel_yellow", 2, 7)
    parts.rail(k, [(x0, y + 15), (x0 + 22, y + 15)], z, 3.4, "enamel_yellow", 2, 7)
    parts.rail(k, [(x0 + 40, y + 15), (x1, y + 15)], z, 3.4, "enamel_yellow", 2, 7)
    for a, b in ((y - 13, y - 4), (y + 4, y + 15)):
        for x in (x0, x1):
            if (x, a) != (x1, y - 13):
                parts.rail(k, [(x, a), (x, b)], z, 3.4, "enamel_yellow", 2, 5)
    parts.stairs(k.to(x0 + 31, y + 30, 0, 180), 17, z, 15, "floor_wood", rail_mat="enamel_yellow")
    for i in range(3):  # Little gates for the queue
        parts.rail(k, [(x0 + 26 + i * 6, y + 8), (x0 + 26 + i * 6, y + 14)], z, 3, "chrome_old", 2, 6)
    f = k.to((x0 + x1) / 2, y + 16.2, z + 12)
    f.ghost().box("enamel_dark", -24, -0.4, 0.4, 24, 0.4, 11)
    q = f.to(0, 0.5, 0, 180)
    N.letters(q, "THE RATTLER", 0, 3, 5.6, "red", "PLAYBILL", 0.85, 4, y=-0.1)
    N.bulbs(q, N.rect(47, 10, 0, 0.7), 1.8, 0.28, 7, 0.5, -0.15)
    for x in (-20, 0, 20):
        f.ghost().beam("beam_wood", (x, -0.6, 9), (x, -8, 4), 0.5)
    b = k.to(x0 + 5, y + 9, z)  # Its box of levers
    b.box("board_red", -3, -2.4, 0, 3, 2.4, 3.4)
    b.ghost().box("steel_grey", -2.6, -2, 3.4, 2.6, 2, 3.6)
    for i in range(3):
        b.ghost().rod("chrome_old", (-1.6 + i * 1.6, 0, 3.6), (-1.6 + i * 1.6, 0.6 * (i - 1), 5.6), 0.12, sides=6)
        b.ghost().ball("p_red", -1.6 + i * 1.6, 0.6 * (i - 1), 5.7, 0.3, 6, 4)
    shell.loot(k, "ToolCart", x1 - 5, y - 9, z, 10)
    shell.loot(k, "Locker", x0 + 3, y - 11, z, 180)
    # Below, the workshop of those who mended it
    k.put("Workbench", x0 + 17, y + 11, 0)
    k.put("CratePile", x0 + 48, y + 9)
    k.put("Barrel", x0 + 55, y + 2)
    k.put("WireCoil", x0 + 24, y - 8, 0, 20)
    shell.loot(k, "WoodenCrate", x0 + 40, y - 8, 0, 30)
    k.light(x0 + 30, y + 6, 6, (1, 0.8, 0.5), 1.4, 30)


def trains(k, pts):
    def car(i):
        p, t, side, up = pts[i % len(pts)]
        k.tilt(frame(p + up * 0.0, t, side, up)).put("CoasterCar", 0, 0, 0)

    near = lambda x, y: min(range(len(pts)), key=lambda i: math.hypot(pts[i][0][0] - x, pts[i][0][1] - y))
    a = near(444, 22)
    for j in range(4):
        car(a - j * 2)
    a = near(300, 22)
    for j in range(3):
        car(a - j * 2)
    # What fell from the gap
    k.to(0, 0, 0).tilt(kit.turn(70, (392, 306, 1.6)) @ np.array([[1, 0, 0, 0], [0, 0.94, -0.34, 0], [0, 0.34, 0.94, 0], [0, 0, 0, 1.0]])).put("CoasterCar", 0, 0, 0)
    k.to(0, 0, 0).tilt(kit.turn(20, (378, 298, 2.4)) @ np.array([[-0.2, 0, 0.98, 0], [0, 1, 0, 0], [-0.98, 0, -0.2, 0], [0, 0, 0, 1.0]])).put("CoasterCar", 0, 0, 0)
    rng = np.random.default_rng(8)
    for i in range(34):
        x, y, a = rng.uniform(362, 400), rng.uniform(308, 328), rng.uniform(0, math.pi)
        z, r = 0.4 + rng.random() * 1.6, rng.uniform(3, 9)
        k.ghost().beam("beam_wood", (x, y, 0.2), (x + r * math.cos(a), y + r * math.sin(a), z + (3 if i % 6 == 0 else 0)), 0.7, 0.7)
    k.collide(372, 312, 0, 390, 325, 1.6)
    shell.loot(k, "BunkChest", 381, 306, 0, 30)


def build(k):
    library(k.store)
    x, y, w, d = P.LOTS["fair"]
    k = k.of("The Rattler").to(x, y, 0)
    pts = curve()
    rails(k, pts)
    bents(k.of("The Rattler madera"), pts)
    lift(k, pts)
    station(k.of("The Rattler estación"))
    trains(k, pts)
