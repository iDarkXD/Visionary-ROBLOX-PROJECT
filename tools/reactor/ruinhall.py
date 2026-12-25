"""The turbine hall of reactor 2, in ruins. The explosion was at its east: that wall is gone, its columns broke at the foot, and the
roof, that lost them, hangs from the columns of the west. One turbine lost its casing; the other one rolled off its base, and its
rotor went out through the west wall. Everything that fell points away from the reactor."""

import math

import numpy as np

import base
import floors
import lib
import parts
import plan
import reactors
import shapes

A, B, T, UP = 45, 120, 1.5, 0.5
EVERY = 30  # From column to column, along y.
WEST = [56, 56, 54, 50, 36, 0, 27, 48, 53]  # How high each one still is, from the south. 0: the rotor of TG-4 took it away.
EAST = [42, 27, 12, 5, 3, 2.4, 3.4, 8, 19]
RAIL = 42  # Of the crane.
SPOTS = []  # What the rubble must leave free: x0, y0, x1, y1.


def turned(axis, degrees):
    m = np.eye(4)
    m[:3, :3] = base.breakage.rotation(axis, degrees)
    return m


def along(k, p, q):
    """A frame at p whose z goes to q."""
    p, q = np.array(p, float), np.array(q, float)
    z = (q - p) / np.linalg.norm(q - p)
    x = np.cross((0, 1, 0) if abs(z[1]) < 0.9 else (0, 0, 1), z)
    x /= np.linalg.norm(x)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, np.cross(z, x), z, p
    return k.tilt(m)


def tube(k, mat, p, q, r, thick=0.35, start=0, sweep=360, sides=28, r1=None):
    """A hollow cylinder, or a part of one."""
    f = along(k, p, q)
    l = float(np.linalg.norm(np.subtract(q, p)))
    e = r if r1 is None else r1
    f.ghost().lathe(mat, 0, 0, [(r, 0), (e, l), (e - thick, l), (r - thick, 0), (r, 0)], max(6, round(sides * sweep / 360)), start, sweep)
    if sweep < 360:  # Its two long edges.
        for a, way in ((start, 1), (start + sweep, -1)):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            pts = [(c * r, s * r, 0), (c * e, s * e, l), (c * (e - thick), s * (e - thick), l), (c * (r - thick), s * (r - thick), 0)]
            f.ghost().mesh(mat, pts, [(0, 1, 2, 3)[::way]])


def cut_pipe(k, mat, path, r, ends=(False, True), solid=True):
    """A pipe; where it was cut one sees its thickness and the dark inside. ends: whether each one is cut."""
    path = [np.array(p, float) for p in path]
    for which, (a, b) in ((0, (0, 1)), (1, (-1, -2))):
        if not ends[which]:
            continue
        tip, back = path[a], path[b]
        u = (back - tip) / np.linalg.norm(back - tip)
        inner = tip + u * 3
        tube(k, mat, inner, tip, r, 0.3, sides=16)
        k.ghost().rod("burnt_dark", inner - u * 0.1, inner + u * 0.1, r * 0.98, sides=16)
        path[a] = inner
    k.ghost().pipe(mat, path, r, 16)
    if solid:
        for a, b in zip(path, path[1:]):
            l = float(np.linalg.norm(b - a))
            along(k, a, b).collide(-r * 0.85, -r * 0.85, 0, r * 0.85, r * 0.85, l)


def wheel(k, rng, z, r, lost=0.12, n=26):
    """A disc of the rotor, with its blades. The axis is z."""
    g = k.ghost()
    g.rod("steel_dark", (0, 0, z - 0.4), (0, 0, z + 0.4), r * 0.55, sides=20)
    for i in range(n):
        if rng.random() < lost:
            continue
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        w = 0.055 * r
        bend = rng.uniform(-0.15, 0.15)
        p = lambda q, t, h: (c * q - s * t, s * q + c * t, z + h)
        lo, hi = r * 0.52, r * rng.uniform(0.9, 1.0)
        g.hexa("steel_light", [p(lo, -w, -0.36), p(lo, 0, -0.42), p(lo, w, 0.36), p(lo, 0, 0.42)], [p(hi, -w * 2 + bend, -0.3), p(hi, bend, -0.42), p(hi, w * 2 + bend, 0.3), p(hi, bend, 0.42)])


def floor(k, rng):
    parts.plate(k, "smooth_burnt", -A, -B, A, B, -1, UP)
    g = k.ghost()
    for y in range(-B + 12, B - 10, 12):  # The way that people had, painted, where it was not burnt.
        if rng.random() < 0.7:
            g.box("paint_yellow", -20.4, y, UP, -19.8, y + rng.uniform(4, 11), UP + 0.02)
    for i, (x, y, r) in enumerate(((22, 18, 24), (30, -40, 15), (28, 70, 17), (-12, 30, 13), (4, -88, 11))):
        shapes.soot(k, x, y, r if x + r < A else A - x - 0.5, UP + 0.02, "soot", 960 + i)


def walls(k, rng):
    def side(a, b, shape, seed, holes=()):
        noise = shapes.Noise(seed, (21, 3.4), (8, 2.4), (3, 1.4))
        xs, zs = zip(*shape)
        top = lambda s: float(np.interp(s, xs, zs)) + noise(s) * min(1, float(np.interp(s, xs, zs)) / 12)
        shapes.broken_wall(k, "concrete_burnt", a, b, 0, top, T, holes, "concrete_burnt", "rubble", 2.0, 0.5)
        return top

    e = T / 2
    side((-A, -B + e), (A, -B + e), [(0, 53), (30, 47), (48, 34), (68, 15), (90, 6)], 71, [(10, 16, 0, 9.4), (26, 46, 0, 18)])
    side((A - e, -B), (A - e, B), [(0, 36), (22, 24), (44, 9), (58, 2), (68, 0), (98, 0), (110, 3), (124, 1.4), (134, 0), (178, 0), (192, 4), (214, 8), (240, 17)], 72)
    side((A, B - e), (-A, B - e), [(0, 15), (30, 27), (60, 45), (90, 52)], 73, [(38, 58, 0, 16)])
    windows = [(EVERY * i + 8, EVERY * i + 22, 18, 30) for i in range(8)]
    top = side((-A + e, B), (-A + e, -B), [(0, 53), (26, 49), (46, 32), (62, 20), (72, 3), (78, 0), (104, 0), (110, 5), (122, 27), (150, 46), (240, 54)], 74, windows)
    for a, b, c, d in windows:  # What is left of their frames.
        if min(top(a), top(b)) < d + 1:
            continue
        f = k.to(-A + e, B - (a + b) / 2, c, -90).ghost()
        for x in (-6.8, -3.4, 0, 3.4, 6.8):
            if abs(x) > 5 or rng.random() < 0.6:
                f.box("steel_dark", x - 0.18, -0.2, 0, x + 0.18, 0.2, d - c)
        for z in (0.2, 6, d - c - 0.2):
            f.box("steel_dark", -7, -0.2, z - 0.18, 7, 0.2, z + 0.18)
    parts.frame(k.to(-32, -B + e), 6, 9.4, T, "steel_dark", 0.35)
    k.box("steel_grey", -35.6, -B + 4, UP, -29.6, -B + 13, UP + 0.3)  # Its door, on the floor.
    parts.sign(k.to(-25.6, -B), "TURBINE HALL 2", 0, 0, 25, 28, 4, 0, "steel_navy")
    parts.sign(k.to(-24.2, -B), "DANGER\nRADIATION", 0, 0, 5.2, 6.4, 3, 0, "steel_yellow", "paint_black")


def columns(k, rng):
    for i in range(9):
        y = min(max(-B + EVERY * i, -B + 3.6), B - 3.6)
        for x, high, s in ((-A + 3.6, WEST[i], 1), (A - 3.6, EAST[i], -1)):
            if not high:
                for _ in range(7):
                    p = np.array([x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6), UP])
                    shapes.bar(k.ghost(), rng, p, p + 0.05, (-0.8, 0, 0.25), (0.8, 2), 0.12)
                continue
            lean = 0 if high > 30 or high < 6 else rng.uniform(5, 9)  # Towards the west: from where they were pushed.
            f = k.to(x, y, 0).tilt(turned((0, 1, 0), -lean))
            reactors.pillar(f, rng, "smooth_burnt", 0, 0, -0.4, high, 4.2, 4.2, 7)
            f.collide(-2.1, -2.1, 0, 2.1, 2.1, high - 1)
            k.box("smooth_burnt", x - 3, y - 3 if abs(y) < 115 else y - 2.8, UP - 0.1, x + 3, y + 3 if abs(y) < 115 else y + 2.8, UP + 0.9)
            SPOTS.append((x - 4, y - 4, x + 4, y + 4))
            if s > 0 and high > RAIL:  # What the rail of the crane rests on.
                k.ghost().hexa("smooth_burnt", [(x + 2, y - 1.4, RAIL - 5), (x + 2.2, y - 1.4, RAIL - 5), (x + 2.2, y + 1.4, RAIL - 5), (x + 2, y + 1.4, RAIL - 5)], [(x + 2, y - 1.4, RAIL - 2), (x + 5, y - 1.4, RAIL - 2), (x + 5, y + 1.4, RAIL - 2), (x + 2, y + 1.4, RAIL - 2)])
        if EAST[i] < 9 and i % 2:  # The upper part of the column fell beside its foot.
            c = k.to(A - 24 - rng.uniform(0, 4), y - 9, UP + 1.9, rng.uniform(-14, 14)).tilt(turned((0, 1, 0), 90))
            reactors.pillar(c, rng, "smooth_burnt", 0, 0, -9, 9, 4, 4, 6)
            c.collide(-1.9, -1.9, -9, 1.9, 1.9, 8)
            SPOTS.append((A - 40, y - 14, A - 12, y - 4))
    g = k.ghost()
    x = -A + 9
    for a, b in ((-B + 2, -28), (88, B - 2)):
        g.box("steel_yellow", x - 0.8, a, RAIL - 2, x + 0.8, b, RAIL)
        g.box("steel_dark", x - 0.25, a, RAIL, x + 0.25, b, RAIL + 0.5)
    g.beam("steel_yellow", (x, -28.4, RAIL - 1), (x + 3, -12, 30), 1.6, 2)  # It bent where there was nothing else to hold it.


def roof(k, rng):
    """Its beams: one end is still on the columns of the west."""
    lines = {}
    for i, dy, end in ((0, 4, 31), (1, -5, 30), (2, 7, 26), (3, 5, 24), (7, -6, 28), (8, -5, 24)):
        y = min(max(-B + EVERY * i, -B + 5), B - 5)
        p, q = np.array((-A + 4.2, y, WEST[i] - 1.4)), np.array((end, y + dy, UP + 0.3))
        reactors.truss(k, "rust", p, q, 4.6, 0.8)
        d = (q - p) / np.linalg.norm(q - p)
        side = np.cross(d, (0, 0, 1))
        side /= np.linalg.norm(side)
        lines[i] = p + np.cross(side, d) * 5.05, q + np.cross(side, d) * 5.05
        SPOTS.append((end - 12, y + dy - 3, end + 2, y + dy + 3))
    for a, b, some in ((0, 1, ((0.02, 0.2), (0.21, 0.4))), (1, 2, ((0.0, 0.17), (0.18, 0.3))), (2, 3, ((0.03, 0.24), (0.25, 0.44))), (7, 8, ((0.0, 0.2), (0.21, 0.42)))):
        for u, v in some:
            at = lambda i, t: lines[i][0] + (lines[i][1] - lines[i][0]) * min(0.62, max(0, t + rng.uniform(-0.02, 0.03)))
            pts = [at(a, u), at(a, v), at(b, v), at(b, u)]
            if pts[0][1] > pts[3][1]:
                pts = [pts[3], pts[2], pts[1], pts[0]]
            k.ghost().hexa("clad_burnt" if rng.random() < 0.4 else "corrugated_rust", pts, [p + (0, 0, 0.3) for p in pts])
    # The bridge of the crane went down with the rail of the east.
    g = k.ghost()
    a, b = np.array((-A + 9, -78, RAIL + 2.2)), np.array((27, -69, UP + 1.6))
    for s in (-3.4, 3.4):
        g.beam("steel_yellow", a + (0, s, 0), b + (0, s, 0), 1.6, 3.2)
        d = b - a
        along(k, a + (0, s, 0), b + (0, s, 0)).collide(-1.2, -1.2, 0, 1.2, 1.2, float(np.linalg.norm(d)))
    for i in range(9):
        p = a + (b - a) * (i + 0.3) / 9
        g.beam("steel_yellow", p - (0, 3.4, 0), p + (0, 3.4, 0), 0.8, 1.4)
    e = math.degrees(math.atan2(a[2] - b[2], b[0] - a[0]))
    p = a + (b - a) * 0.52
    t = k.to(*p, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))).tilt(turned((0, 1, 0), e))
    t.box("steel_grey", -4, -4.4, 1.6, 4, 4.4, 5.8, 0.2)
    t.ghost().rod("steel_dark", (0, -3.6, 6.4), (0, 3.6, 6.4), 1.4, sides=18)
    SPOTS.append((12, -78, 30, -60))


def first(k, rng):
    """TG-3: on its base, but without the upper half of a casing; one sees its rotor."""
    x, z = -6, UP + 5 + 5.2
    a, b = -104, -20
    k.box("smooth_burnt", x - 8, a - 2, UP, x + 8, b + 2, UP + 5, 0.3)
    top = UP + 5
    g = k.ghost()
    p = lambda y: (x, y, z)
    g.rod("steel_dark", p(a + 1), p(b - 1), 0.75, sides=14)
    for u, v, r0, r1, m in ((a + 3, a + 14, 2.6, 4.0, "clad_burnt"), (a + 46, a + 50, 2.2, 2.2, "steel_dark"), (a + 53, a + 76, 4.6, 4.6, "burnt")):
        g.rod(m, p(u), p(v), r0, r1, 26)
        for y in (u, v - 0.5):
            g.rod("steel_dark", p(y), p(y + 0.5), (r0 if y == u else r1) + 0.35, sides=26)
        g.box("steel_dark", x - r0 * 0.75, u + 0.4, top, x + r0 * 0.75, v - 0.4, z - r0 * 0.6)
        k.collide(x - r1, u, top, x + r1, v, z + r1 * 0.9)
    for i in range(12):
        y = a + 54.6 + i * 1.75
        g.rod("steel_dark", p(y), p(y + 0.35), 4.85, sides=26)
    # The big casing: its lower half is at its place.
    u, v = a + 17, a + 43
    f = along(k, p(u), p(v))
    down = math.degrees(math.atan2(*(f.m[:3, :3].T @ (0, 0, -1))[[1, 0]]))
    tube(k, "clad_burnt", p(u), p(v), 5.6, 0.5, down - 90, 180)
    g.box("steel_dark", x - 6.3, u, z - 0.5, x - 5.2, v, z)
    g.box("steel_dark", x + 5.2, u, z - 0.5, x + 6.3, v, z)
    g.box("steel_dark", x - 3.4, u + 0.5, top, x + 3.4, v - 0.5, z - 4.2)
    k.collide(x - 5.6, u, top, x + 5.6, v, z + 0.4)
    for i, r in enumerate((2.6, 3.3, 4.0, 4.6, 4.6, 4.0, 3.3, 2.6)):
        wheel(f, rng, 2.6 + i * 2.97, r, 0.16)
        g.rod("steel_grey", p(u + 1.2 + i * 2.97), p(u + 1.7 + i * 2.97), 1.4, sides=14)
    for y in (a + 15.6, a + 44.6, a + 51.4):  # Bearings
        k.box("steel_yellow", x - 2, y - 1.1, top, x + 2, y + 1.1, z + 1.8, 0.2)
    # The upper half flew to the west and lies on its back.
    q0, q1 = (-29, -72, UP + 5.5), (-32, -48, UP + 5.7)
    f = along(k, q0, q1)
    down = math.degrees(math.atan2(*(f.m[:3, :3].T @ (0, 0, -1))[[1, 0]]))
    tube(k, "clad_burnt", q0, q1, 5.6, 0.5, down - 90 + 8, 180)
    for s in (-1, 1):  # Wedges of rubble keep it from rolling.
        k.collide(-30.5 + s * 3.2 - 2, -71, UP, -30.5 + s * 3.2 + 2, -49, UP + 4.4)
        for i in range(3):
            shapes.chunk(k, rng, "rubble", -30.5 + s * 4.6, -67 + i * 7.5, UP, 2.6)
    SPOTS.append((-38, -74, -23, -46))
    parts.stairs(k.to(x, a - 9, UP), 6, 5, 7, "smooth")
    SPOTS.append((x - 9, a - 12, x + 9, b + 4))
    g.text("paint_white", "TG-3", x + 4.95, a + 64, z - 1, 2.4, 90, font="STENCIL")
    floors.loot(k, "ToolCart", x + 5.6, b - 0.4, 90, top)


def second(k, rng):
    """TG-4: it rolled off its base towards the west."""
    x, a, b = 8, 14, 98
    g = k.ghost()
    k.box("smooth_burnt", x - 8, a, UP, x + 8, a + 28, UP + 5, 0.3)
    k.box("smooth_burnt", x - 8, a + 42, UP, x + 8, b, UP + 5, 0.3)
    for s in range(14):  # Between both the base was crushed.
        shapes.chunk(k, rng, ("smooth_burnt", "rubble")[s % 2], x + rng.uniform(-6, 6), a + 35 + rng.uniform(-5, 5), UP, rng.uniform(3, 6), True)
    for y in (a + 27.8, a + 42.2):
        for i in range(9):
            w = 1 if y > a + 35 else -1
            shapes.bar(g, rng, (x - 7 + i * 1.75, y, UP + 1.5), (x - 7 + i * 1.75, y, UP + 4.4), (0, -w, 0), (1.5, 4), 0.12)
    top = UP + 5
    for y in np.arange(a + 3, a + 27, 4):  # Bolts that it broke when it left.
        for s in (-1, 1):
            g.rod("rust", (x + s * 5, y, top), (x + s * 5 - 0.3, y, top + rng.uniform(0.7, 1.7)), 0.28, sides=8)
    # The generator is still up there, askew.
    f = k.to(x - 1, a + 68, top, 13)
    q = f.ghost()
    q.box("steel_dark", -3.6, -10, 0, 3.6, 10, 2.2)
    f.collide(-4.4, -10.5, 0, 4.4, 10.5, 9)
    q.rod("burnt", (0, -10.5, 4.9), (0, 10.5, 4.9), 4.6, sides=26)
    for i in range(12):
        q.rod("steel_dark", (0, -9.4 + i * 1.7, 4.9), (0, -9.05 + i * 1.7, 4.9), 4.85, sides=26)
    q.rod("steel_yellow", (0, 10.5, 4.9), (0, 13.6, 4.9), 2.4, sides=18)
    q.rod("steel_dark", (0, -14, 4.9), (0, -10.5, 4.9), 0.75, sides=12)
    q.text("paint_white", "TG-4", 4.95, 2, 4, 2.4, 90, font="STENCIL")
    # The casing, on its side: what was its foot looks to the east.
    f = k.to(-17, 52, UP + 5.9, 12).tilt(turned((0, 1, 0), 98))
    c = f.ghost()
    for p, r, r0, r1 in ((-15, -1, 4.4, 5.9), (-1, 13, 5.9, 4.4)):
        tube(f, "clad_burnt", (0, p, 0), (0, r, 0), r0, 0.5, r1=r1)
        for y in (p, r - 0.6):
            c.rod("steel_dark", (0, y, 0), (0, y + 0.6, 0), (r0 if y == p else r1) + 0.4, sides=28) if y in (-1, r - 0.6) and r < 13 else tube(f, "steel_dark", (0, y, 0), (0, y + 0.6, 0), (r0 if y == p else r1) + 0.4, 0.9)
    for y in (-11, -2, 7):  # Its feet, with the plate that was bolted.
        c.box("steel_dark", -4.4, y - 0.9, -7.6, 4.4, y + 0.9, -3.6)
    c.box("rust", -5, -13, -8.2, 5, 10, -7.6)
    f.collide(-5, -15, -8.2, 4.8, 13, 4.6)
    SPOTS.append((-29, 34, -3, 70))
    # Its rotor, across the hole that it opened in the wall.
    p, q = np.array((-A - 7, 19, UP + 4.6)), np.array((-A + 11, 42, UP + 4.6))
    f = along(k, p, q)
    l = float(np.linalg.norm(q - p))
    f.ghost().rod("steel_grey", (0, 0, -3), (0, 0, l + 3), 0.8, sides=14)
    radii = (3.2, 3.9, 4.7, 4.7, 3.9, 3.9, 4.7, 4.7, 3.9, 3.2)
    for i, r in enumerate(radii):
        wheel(f, rng, 1.2 + i * (l - 2.4) / 9, r, 0.24)
    f.collide(-3.4, -3.4, 0, 3.4, 3.4, l)
    SPOTS.append((-A - 12, 14, -A + 16, 47))
    for i in range(46):  # Blades that it lost on its way.
        t = rng.random()
        u, v = 0 + (-44 - 0) * t + rng.normal(0, 5), 34 + rng.normal(0, 9)
        m = k.to(u, v, UP + 0.03 if abs(u) < A else 0.12, rng.uniform(0, 360)).ghost()
        m.box("steel_light", -0.22, -rng.uniform(0.7, 1.4), 0, 0.22, 0.9, 0.12)
    SPOTS.append((x - 10, a - 2, x + 10, b + 2))
    floors.loot(k, "MilitaryCrate", x + 4.6, a + 46, -90, top)
    parts.stairs(k.to(x, b + 7, UP, 180), 6, 5, 7, "smooth")
    SPOTS.append((x - 5, b, x + 5, b + 9))


def pipes(k, rng):
    """Steam came from the reactor over the yard, and water from tower 2 by the west."""
    for i, y in enumerate((-4, 4)):
        end = 74 - i * 17
        cut_pipe(k, "clad_burnt", [(24, y, UP + 0.2), (24, y, 17), (end, y, 17)], 1.8)
        n = k.to(146, 18 + y)
        cut_pipe(n, "clad_burnt", [(2, 0, 8), (-14 - i * 5, 0, 8)], 1.8)
        n.box("smooth_burnt", -9.5, -2.4, 0, -6.5, 2.4, 6.3)
        k.ghost().rod("steel_dark", (24, y, UP), (24, y, UP + 0.6), 2.6, sides=16)
        SPOTS.append((21, y - 3, 27, y + 3))
    for x in (34, 53):  # The frames that carry them.
        for y in (-7.4, 7.4):
            k.box("rust", x - 0.7, y - 0.7, 0, x + 0.7, y + 0.7, 15.2)
            SPOTS.append((x - 2, y - 2, x + 2, y + 2))
        k.box("rust", x - 0.7, -8.4, 13.8, x + 0.7, 8.4, 15.2)
    cut_pipe(k, "clad_burnt", [(60, 8, 1.8), (82, 17, 1.8)], 1.8, (True, True))  # A length of them, on the ground.
    SPOTS.append((58, 4, 84, 20))
    for y, m in ((-44, "plastic_blue"), (-34, "plastic_red")):
        cut_pipe(k, "pipe_white", [(-A - 9, y, -0.5), (-A - 9, y, 9), (-A + 8, y, 9)], 2.4)
        k.ghost().rod(m, (-A - 4.5, y, 9), (-A - 3, y, 9), 2.46, sides=16)
        k.box("smooth", -A - 12.4, y - 3.4, 0, -A - 5.6, y + 3.4, 0.8)
        SPOTS.append((-A, y - 4, -A + 10, y + 4))
    # Pumps of the feed water, at the west: one was torn from its base.
    k.put("FeedPump", -30, -28, UP, 90)
    k.put("FeedPump", -32, -4, UP, 118)
    k.box("coping", -36, -16.5, UP, -28, -12.5, UP + 0.6)
    SPOTS.extend([(-34, -36, -26, -20), (-41, -13, -24, 5)])


def shift(k, rng):
    """The room of who watched it, in the corner that is farthest from the explosion."""
    f = k.of("Nave de turbinas 2 cuarto")
    x0, y0, x1, y1 = -A + 6.4, 93, -17, B - T
    h = 13
    f.wall("wall", (x0, y0), (x1, y0), UP, h, 1.0, [(9, 15, UP, 9.9)])
    f.wall("wall", (x1, y0), (x1, y1), UP, h, 1.0, [(6, 18, 4.5, 10)])
    f.wall("wall", (x0, y1), (x0, y0), UP, h, 1.0)
    f.box("smooth_burnt", x0 - 0.8, y0 - 0.8, h, x1 + 0.8, y1, h + 1)
    parts.frame(f.to(x0 + 12, y0, UP), 6, 9.4, 1.0, "steel_dark", 0.35)
    g = f.ghost()
    for y in (y0 + 6.2, y0 + 12, y0 + 17.8):
        g.box("steel_dark", x1 - 0.2, y - 0.2, 4.5, x1 + 0.2, y + 0.2, 10)
    parts.sign(f.to(x0 + 12, y0 - 0.5), "SHIFT ENGINEER", 0, 0, 11.2, 9, 1.2, 0, "steel_navy")
    f.put("OfficeDesk", x1 - 4.6, y0 + 12, UP, 90)
    f.put("Chair", x1 - 9, y0 + 11, UP, 40)
    floors.loot(f, "WeaponCabinet", x0 + 5, y1, 0, UP)
    floors.loot(f, "FilingCabinet", x0 + 10, y1, 0, UP)
    floors.loot(f, "FilingCabinet", x0 + 12.6, y1, 0, UP)
    f.put("Bench", x0 + 1.8, y0 + 10, UP, 90)
    SPOTS.append((x0 - 2, y0 - 10, x1 + 3, y1))


def rubble(k, rng):
    """More at the east, and what flew over the wall of the west."""
    clear = lambda x, y, r: not any(a - r < x < c + r and b - r < y < d + r for a, b, c, d in SPOTS)
    for x, y, w, d in ((36, 46, 15, 11), (32, -28, 14, 10), (-62, 58, 17, 12), (-70, 6, 15, 11), (-58, -8, 11, 9), (24, 109, 11, 9), (-26, 20, 10, 8)):
        if clear(x, y, 4):
            shapes.slab_piece(k, rng, "concrete_burnt", x, y, UP if abs(x) < A else 0, w, d, 1.8, rng.uniform(8, 20))
            SPOTS.append((x - w / 2, y - d / 2, x + w / 2, y + d / 2))
    done = 0
    for _ in range(1500):
        x = A - abs(rng.normal(0, 34)) if rng.random() < 0.75 else -A - 4 - abs(rng.normal(0, 16))
        y = rng.uniform(-B + 5, B - 5) if x > -A else rng.normal(26, 24)
        s = float(np.clip(rng.gamma(1.4, 1.2) * (1.4 if x > 14 else 0.8), 0.5, 5))
        if x < -A - 48 or -A - 3 < x < -A + 3 or abs(x - A) < 3 + s or not clear(x, y, s * 0.7):
            continue
        shapes.chunk(k, rng, ("rubble", "rubble_dark", "concrete_burnt")[rng.integers(3)], x, y, UP if abs(x) < A else 0.05, s, s > 2.4)
        done += 1
        if done > 150:
            break
    for x, y, a in ((-14, 6, 30), (34, 88, 70), (-64, 30, 10), (16, -112, 100), (-33, 76, 50)):  # Sheets of the roof.
        f = k.to(x, y, UP if abs(x) < A else 0.06, a).ghost()
        f.hexa("corrugated_rust", [(-4, -3, 0), (4, -3.4, 0), (3.6, 3, 0.4), (-4.2, 2.8, 0)], [(-4, -3, 0.12), (4, -3.4, 0.5), (3.6, 3, 0.9), (-4.2, 2.8, 0.14)])


def build(b):
    _, _, x, y, *_ = plan.BUILDINGS["turbines2"]
    SPOTS.clear()
    k = b.of("Nave de turbinas 2").to(x, y)
    floors.props(k.store)
    lib.load(k.store, "ToolCart", "MilitaryCrate", "WeaponCabinet", "FilingCabinet", "Bench", "Chair", "WoodenCrate")
    rng = np.random.default_rng(560)
    floor(k, rng)
    walls(k, rng)
    columns(k.of("Nave de turbinas 2 columnas"), rng)
    roof(k.of("Nave de turbinas 2 techo"), rng)
    first(k.of("Nave de turbinas 2 TG-3"), rng)
    second(k.of("Nave de turbinas 2 TG-4"), rng)
    pipes(k.of("Nave de turbinas 2 tubos"), rng)
    shift(k, rng)
    rubble(k.of("Escombros nave de turbinas 2"), rng)
    floors.loot(k, "WoodenCrate", -26, -100, 20, UP)
    k.mark("Hazard", 28, 20, UP, 0, kind="radiation", radius=26)
