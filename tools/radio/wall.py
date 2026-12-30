"""The outer wall: concrete panels between posts, 20 high, with wire on top. The gate looks to the south, where the road comes from; the west side has a stretch that
fell, and one can come in over what is left of it."""

import math

import numpy as np

import antenna
import base  # noqa: F401
import kit
import parts
import plan as P
import shapes
import shell

X, Y, H = P.X, P.Y, P.WALL
T = 1.6


def run(k, a, b, seed, open_ends=(False, False), signs=()):
    """A straight stretch from a to b, with outside at its right."""
    rng = np.random.default_rng(seed)
    l = math.dist(a, b)
    f = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    g = f.ghost()
    n = max(1, round(l / 13))
    s = l / n
    f.collide(0, -T / 2, -1, l, T / 2, H + 0.8)
    for i in range(n):
        x0, x1 = i * s, (i + 1) * s
        old = rng.random()
        g.box("fence_wall" if old < 0.55 else "fence_wall_old", x0, -T / 2, -1, x1, T / 2, H)
        for z in (5.4, 12.2):  # The joints of the panels
            for e in (-1, 1):
                g.box("wall_dark", x0 + 0.7, e * T / 2 - 0.05, z, x1 - 0.7, e * T / 2 + 0.05, z + 0.16)
        if old > 0.7:
            for e in (-1, 1):
                shapes.stain(g if e < 0 else g.to((x0 + x1) / 2 * 2, 0, 0, 180), "grime", (x0 + x1) / 2 + rng.uniform(-3, 3), rng.uniform(5, 15), rng.uniform(4, 8), rng.uniform(5, 10), int(rng.integers(99)), -T / 2 - 0.04)
    for i in range(n + 1):
        if i in (0, n) and open_ends[i > 0]:
            continue
        x = min(max(i * s, 0.4), l - 0.4)
        g.box("wall_old", x - 0.9, -T / 2 - 0.55, -1, x + 0.9, T / 2 + 0.55, H + 0.4, 0.12)
    g.box("wall_old", 0, -T / 2 - 0.35, H, l, T / 2 + 0.35, H + 0.7)
    drift(g, rng, l)
    # Brackets that lean to the outside, with straight wires
    m = max(1, round(l / 9))
    for i in range(m + 1):
        x = min(max(l * i / m, 0.3), l - 0.3)
        g.beam("angle_rust", (x, 0, H + 0.6), (x, -1.5, H + 3.4), 0.2)
    for q in (0.35, 0.68, 1.0):
        y, z = -1.5 * q, H + 0.6 + 2.8 * q
        for i in range(m):
            if rng.random() < 0.1:
                continue
            x0, x1 = l * i / m, l * (i + 1) / m
            g.rod("steel_light", (x0, y, z), (x1, y, z), 0.05, sides=4, caps=False)
            for j in range(4):
                x = x0 + (x1 - x0) * (j + 0.5) / 4
                g.beam("steel_light", (x - 0.12, y - 0.16, z - 0.14), (x + 0.12, y + 0.16, z + 0.14), 0.05)
    for x, words, mat, ink in signs:
        parts.sign(f, words, x, -T / 2 - 0.05, 9, 11, 3.6, 0, mat, ink)
    return f


def drift(g, rng, l):
    """Snow on the top, with an uneven line."""
    n = max(2, round(l / 5))
    h = rng.uniform(0.25, 0.9, n + 1)
    pts = []
    for i in range(n + 1):
        x = l * i / n
        pts += [(x, -T / 2 - 0.3, H + 0.68), (x, -0.5, H + 0.7 + h[i]), (x, 0.5, H + 0.7 + h[i] * 0.95), (x, T / 2 + 0.3, H + 0.68)]
    faces = [(4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j) for i in range(n) for j in range(3)]
    g.mesh("snow", pts, faces + [(0, 1, 2, 3), (4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n)])


def leaf(g, w, h):
    """Half of the gate: sheet over a frame of steel, from its hinge at x = 0 to +x."""
    for a, b, c, d in ((0, 0.6, w, 1.2), (0, h - 0.6, w, h), (0, h * 0.5 - 0.3, w, h * 0.5 + 0.3), (0, 0.6, 0.7, h), (w - 0.7, 0.6, w, h)):
        g.box("steel_yellow" if b > h - 0.7 else "steel_dark", a, -0.35, b, c, 0.35, d)
    for z0, z1 in ((1.2, h * 0.5 - 0.3), (h * 0.5 + 0.3, h - 0.6)):
        g.box("shutter_old", 0.7, -0.12, z0, w - 0.7, 0.12, z1)
        g.beam("steel_dark", (0.7, -0.2, z0), (w - 0.7, -0.2, z1), 0.35, 0.2, up=(0, 1, 0))


def gate(k):
    s = P.GATE
    y = -Y
    g = k.ghost()
    for e in (-1, 1):  # Its two towers
        x = e * (s + 3)
        k.box("facade_old", x - 3, y - 3.4, -1, x + 3, y + 3.4, 25)
        g.box("wall_old", x - 3.5, y - 3.9, 25, x + 3.5, y + 3.9, 26)
        g.box("snow", x - 3.3, y - 3.7, 26, x + 3.3, y + 3.7, 26.7, 0.3)
        g.box("wall_dark", x - 3.08, y - 3.48, 0, x + 3.08, y + 3.48, 3)
        for i in range(5):  # Stripes on the inner edge
            g.box("paint_yellow" if i % 2 == 0 else "paint_black", x - e * 3 - 0.05, y - 3.44, 3 + i * 1.6, x - e * 3 + 0.05, y - 1.6, 4.6 + i * 1.6)
        parts.rail(g, [(x - 3.2, y - 3.6), (x + 3.2, y - 3.6)], 26, 2.4, "steel_yellow", 2, 3, 0.1, False)
        g.box("steel_dark", x - 1.4, y - 4.6, 20.4, x + 1.4, y - 3.4, 21.6)
        g.box("glow_lamp" if e > 0 else "radome_old", x - 1.2, y - 4.68, 20.6, x + 1.2, y - 4.6, 21.4)
        if e > 0:
            k.light(x, y - 7, 19, (1, 0.8, 0.55), 1.3, 40)
        antenna.icicles(k, 60 + e, (x - 3.4, y - 3.8), (x + 3.4, y - 3.8), 25.1, 6, (0.5, 1.8))
    g.box("steel_dark", -s, y - 0.8, 21, s, y + 0.8, 22.6)
    g.box("steel_dark", -s, y - 0.6, 24.2, s, y + 0.6, 25)
    for i in range(9):
        x0, x1 = -s + 2 * s * i / 9, -s + 2 * s * (i + 1) / 9
        g.beam("angle", (x0, y, 22.6 if i % 2 else 24.2), (x1, y, 24.2 if i % 2 else 22.6), 0.35)
    g.box("snow", -s, y - 0.55, 25, s, y + 0.55, 25.6, 0.2)
    antenna.icicles(k, 63, (-s, y - 0.8), (s, y - 0.8), 21.1, 24, (0.5, 2.2))
    k.box("steel_navy", -13, y - 1.1, 18.2, 13, y - 0.8, 22.2)
    k.text("paint_white", "FROST RIDGE RELAY STATION", 0, y - 1.0, 19.6, 1.75, deep=0.12)
    # Its leaves: the west one still hangs, half open; a truck tore off the east one, that lies inside.
    f = k.to(-s, y + 0.6, 0, 62)
    leaf(f.ghost(), s - 0.6, 17)
    f.collide(0, -0.35, 0.6, s - 0.6, 0.35, 17)
    m = kit.turn(24, (3.6, y + 33, 0.42)) @ np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])
    leaf(k.tilt(m).ghost(), s - 0.6, 17)
    for z in (2.4, 15):
        g.rod("steel_dark", (s + 0.05, y + 0.8, z), (s - 0.5, y + 0.8, z), 0.35, sides=8)
    # The booth of the guard, inside, at the east
    b = k.to(s + 13.6, y + 11, 0)
    w, d, h = 6, 5, 10
    b.box("slab", -w - 0.8, -d - 0.8, 0, w + 0.8, d + 0.8, 0.5)
    for i, (p, q) in enumerate((((-w, -d), (w, -d)), ((w, -d), (w, d)), ((w, d), (-w, d)), ((-w, d), (-w, -d)))):
        l = math.dist(p, q)
        c = b.to(*p, 0, (0, 90, 180, -90)[i])
        hole = [(1.6, l - 1.6, 4.2, 8.4)] if i in (0, 3) else [(3.2, 8.4, 0.5, 9)] if i == 2 else []
        c.wall("facade", (0, 0.4), (l, 0.4), 0.5, h, 0.8, hole)
        if i in (0, 3):
            shell.glazing(c.to(l / 2, 0.4, 4.2), l - 3.2, 4.2, (1, 2)[i > 0], 80 + i, 3, 1)
    b.box("wall_old", -w - 1, -d - 1, h, w + 1, d + 1, h + 0.8)
    q = b.ghost()
    q.box("snow", -w - 0.8, -d - 0.8, h + 0.8, w + 0.8, d + 0.8, h + 1.6, 0.35)
    q.box("lino", -w + 0.8, -d + 0.8, 0.5, w - 0.8, d - 0.8, 0.56)
    parts.doorway(b.to(0.2, d - 0.4, 0.5, 180), 5.2, 8.5, 0.8, "DoorGrey", 80)
    b.put("OfficeDesk", -1.6, -1.8, 0.56, 180)
    b.put("Chair", -1.6, 1.4, 0.56, 170)
    b.put("Locker", 4.0, -2.6, 0.56, 180, tag="loot")
    b.mark("Container", 4.0, -2.6, 0.56, 180, prop="Locker")
    b.put("WallMedkit", 4.4, 1.2, 5, -90, tag="loot")
    b.mark("Container", 4.4, 1.2, 5, -90, prop="WallMedkit")
    parts.sign(b, "ALL VISITORS\nSTOP HERE", 3.8, -d - 0.02, 2.3, 4.6, 2.4, 0, "steel_red", "paint_white")
    # What was put to hold the gate
    for x, z, t in ((-12.4, -124, 12), (-3.6, -121.4, -8)):
        k.put("Sandbags", x, z, 0, t)
    k.put("Barrier", 12.4, y - 9, 0, 14)
    k.put("Barrier", -12.6, y - 12, 0, -20)
    k.put("Cone", 3, y - 11, 0, 0)
    k.put("Cone", -4, y - 15, 0, 30)


def breach(k):
    """The west wall between P.BREACH: what stands is low and broken, and what fell makes a ramp on both sides."""
    a, b = P.BREACH
    rng = np.random.default_rng(5)
    m = (a + b) / 2
    noise = shapes.Noise(9, (6, 1.6), (2.4, 1.0))

    def top(s):  # From y = b + 9 to y = a - 9
        far = abs(s - (b - a + 18) / 2)
        return min(H, 3.6 + max(0, far - 7) * 1.7 + noise(s) * min(1.6, 0.4 + max(0, far - 7) * 0.3))

    shapes.broken_wall(k, "fence_wall_old", (-X, b + 9), (-X, a - 9), -0.5, top, T, rebar=0.5)
    hill = lambda x, y: max(0, 4.9 - 0.27 * math.hypot(x, max(0, abs(y - m) - 5) * 1.5) + 0.2 * math.sin(y * 0.9))
    shapes.heap(k, "rubble", (-X - 20, m - 21, -X + 20, m + 21), lambda x, y: hill(x + X, y), 2.6, 6, 0.28)
    for e in (-1, 1):  # Something to walk on: two slopes that meet over the wall
        t = math.atan2(4.6, 17)
        c = k.to(-X, m, 0, 0 if e > 0 else 180)
        q = np.eye(4)
        q[0, 0], q[0, 2], q[2, 0], q[2, 2] = math.cos(t), math.sin(t), -math.sin(t), math.cos(t)
        q[2, 3] = 4.7
        c.collide(-0.4, -7, -1.4, 17.8, 7, 0, q)
    for x, y, w, d in ((-10, 5, 11, 9), (11, -3, 12, 9), (13, 9, 8, 7), (-13, -7, 8, 7)):
        shapes.slab_piece(k, rng, "fence_wall_old", -X + x, m + y, max(0, hill(x, m + y) - 0.6), w, d, 1.4, 13, False)
    for _ in range(46):
        x, y = rng.normal(0, 11), rng.uniform(-22, 22)
        shapes.chunk(k.ghost(), rng, "rubble", -X + x, m + y, hill(x, m + y), rng.uniform(0.5, 2.1))
    antenna.snow(k, 41, [(-X + 15, m - 12, 6, 4, 0), (-X - 14, m + 12, 7, 4, 0)])


def build(k):
    k = k.of("Muro")
    s = P.GATE + 5.6
    a, b = P.BREACH
    red, yellow = ("steel_red", "paint_white"), ("steel_yellow", "paint_black")
    run(k, (-X, -Y), (-s, -Y), 1, signs=((120, "RESTRICTED AREA\nNO ENTRY WITHOUT PASS", *red),))
    run(k, (s, -Y), (X, -Y), 2, signs=((26, "RADIO WAVES\nKEEP YOUR DISTANCE", *yellow),))
    run(k, (X, -Y), (X, Y), 3, signs=((140, "RESTRICTED AREA\nNO ENTRY WITHOUT PASS", *red),))
    run(k, (X, Y), (-X, Y), 4, signs=((200, "RADIO WAVES\nKEEP YOUR DISTANCE", *yellow),))
    run(k, (-X, Y), (-X, b + 9), 5, (False, True))
    run(k, (-X, a - 9), (-X, -Y), 6, (True, False), ((60, "RESTRICTED AREA\nNO ENTRY WITHOUT PASS", *red),))
    gate(k.of("Entrada"))
    breach(k.of("Brecha del muro"))
