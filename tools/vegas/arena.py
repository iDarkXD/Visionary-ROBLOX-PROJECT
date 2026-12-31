"""Supernova Arena, at the end of the boulevard: an oval hall for concerts with a ring of two floors around, three thousand seats and a roof that is half open.
Its outside was a screen."""

import math

import numpy as np

import neon as N
import parts
import plan as P
import shapes
import shell

A, B = 96, 118  # Half of its outside.
RING = 24  # What the ring of the halls takes.
UP, TOP, RIM = 15, 30, 52  # Second floor, floor of the high seats, and upper edge of the outside.
ROWS, DEEP, HIGH = 12, 2.5, 1.15  # Of the low seats.
FLOOR = RING + ROWS * DEEP  # 54: from there to the middle is the floor.
N_ = 36
WEST = (17, 18)  # Pieces of the main entrance; the others: (piece, what).
GATES = {17: "main", 18: "main", 16: "main", 19: "main", 8: "side", 27: "side", 0: "back"}
STAIRS = (13, 22, 4, 31)  # Pieces that have stairs.
TORN = {5: 20, 6: 16, 7: 30}  # Pieces whose outside fell: height that is left.
VOM = (2, 6, 10, 14, 21, 25, 29, 33)  # Pieces where one comes out from the second floor to the low seats.
AISLE = (8, 17, 18, 27)  # Pieces of the low seats that are cut by a way to the floor.


def at(t, d):
    a = 2 * math.pi * t / N_
    return (A - d) * math.cos(a), (B - d) * math.sin(a)


def seg(k, i, d, z=0.0):
    """The frame of a piece of the oval, at d from the outside: x goes along it and +y to the middle. Returns it and how long it is."""
    a, b = at(i, d), at(i + 1, d)
    return k.to(a[0], a[1], z, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), math.dist(a, b)


def slab(k, mat, i, d0, d1, z0, z1, solid=True, under=None, t0=0.0, t1=1.0):
    q = [at(i + t0, d0), at(i + t1, d0), at(i + t1, d1), at(i + t0, d1)]
    k.ghost().hexa(mat, [(*p, z0) for p in q], [(*p, z1) for p in q])
    if solid:
        m, n = [(q[0][j] + q[1][j]) / 2 for j in (0, 1)], [(q[2][j] + q[3][j]) / 2 for j in (0, 1)]
        yaw = math.degrees(math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]))
        f = k.to(*m, 0, yaw)
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        deep = -(n[0] - m[0]) * s + (n[1] - m[1]) * c
        half = math.dist(q[0], q[1]) / 2 + (0.6 if t1 - t0 == 1 else 0)
        f.collide(-half, 0, z0, half, deep, z1)


def screen(u, v):
    """The picture of its outside: a star that bursts. u around, 0 at the entrance; v up."""
    x, y = u * 9, (v - 0.45) * 2.6
    r, a = math.hypot(x, y), math.atan2(y, x)
    ray = math.cos(a * 9 + r * 1.3)
    if r < 0.5:
        return "neon_white"
    if ray > 0.45 and r < 3.4:
        return "neon_amber" if r < 1.3 else "neon_red" if r < 2.1 else "neon_pink"
    w = math.sin(x * 2.1 + y * 1.7) + math.sin(y * 4 - x)
    return "neon_violet" if w > 1.15 else "neon_blue" if w > 0.6 else None


def outside(k):
    for i in range(N_):
        f, w = seg(k, i, 0.5)
        gate = GATES.get(i)
        top = TORN.get(i, RIM)
        holes = []
        if gate:
            holes = [(w / 2 - 5.5, w / 2 + 5.5, 0, 11)]
        elif i % 2 and i not in STAIRS:
            holes = [(w / 2 - 4, w / 2 + 4, 4, 10)]
        if UP + 9 < top and i % 3 == 0 and i not in STAIRS:
            holes.append((w / 2 - 4, w / 2 + 4, UP + 3, UP + 9))
        if i in TORN:
            seed = i
            f.wall("stucco_night", (0, 0), (w, 0), -1.6, top - 6, 1, [h for h in holes if h[3] < top - 6])
            noise = shapes.Noise(seed, (6, 2.4), (2, 1.2))
            shapes.broken_wall(f.ghost(), "core", (0, 0), (w, 0), top - 6, lambda s: top - 1 + noise(s) * 1.4, 1, solid=False)
            f.collide(0, -0.5, top - 6, w, 0.5, top - 3)
        else:
            f.wall("stucco_night", (0, 0), (w, 0), -1.6, top, 1, holes)
            f.ghost().box("chrome_old", -0.1, -1.0, top, w + 0.1, 0.8, top + 1.2)
        for a, b, lo, hi in holes:
            q = f.to((a + b) / 2, 0, lo)
            if hi - lo > 10:
                parts.frame(q, b - a, hi - lo, 1, "chrome_old", t=0.4)
                if gate == "main":
                    for s, yaw in ((-5, 75), (0.1, 80)):
                        q.put("GlassDoorSlim", s, 0, 0, yaw * (1 if i % 2 else -1) if s < 0 else yaw)
                else:
                    q.put("DoorGrey", -4.9, 0, 0, 80, tag="door")
            else:
                shell.glazing(q, shell.Window(1, "x", 0, 0, b - a, hi - lo, lo, (1, 2, 0)[i % 3], 3, 2, "steel_dark"), i)
        # Inner lining of the wall
        f.wall("paper_night", (0, 0.75), (w, 0.75), 0, TOP - 1.2 if top > TOP else top - 7, 0.4, holes)
        g = f.ghost()
        g.beam("chrome_old", (0, -1.4, 13.5), (0, -1.4, min(top, RIM) - 1), 0.5, 1.8, up=(0, 1, 0))  # Fins
        for z in (15, 32, 49):
            if z < top:
                g.beam("steel_dark", (0, -1.4, z), (0, 0, z), 0.4)
        # The screen: tall dots between the fins
        n, m = 5, 12
        rng = np.random.default_rng(i)
        dark = i in (3, 4, 9, 23, 24, 30, 34)
        for p in range(n):
            for q in range(m):
                z0 = 14.6 + q * (RIM - 17) / m
                z1 = z0 + (RIM - 17) / m * 0.78
                if z1 > top - 7 and i in TORN or rng.random() < 0.04 or any(c > 11 and a_ < w * (p + 0.9) / n and b_ > w * (p + 0.1) / n and z1 > c and z0 < e_ for a_, b_, c, e_ in holes):
                    continue
                u = ((i + (p + 0.5) / n) / N_ - 0.5)
                color = screen(u * 2, (q + 0.5) / m)
                if color is None:
                    if (p + q) % 2:
                        continue
                    color = "enamel_dark"
                elif dark or rng.random() < 0.2:
                    color = "tube_off"
                x0, x1 = 0.6 + (w - 1.2) * (p + 0.1) / n, 0.6 + (w - 1.2) * (p + 0.9) / n
                g.box(color, x0, -0.85, z0, x1, -0.5, z1)


def halls(k):
    """The ring: two floors around the seats."""
    rng = np.random.default_rng(3)
    for i in range(N_):
        stairs = i in STAIRS
        slab(k, "slab", i, 0, RING + 1, -1.6, 0)
        slab(k, "carpet_star" if i in (15, 16, 17, 18, 19, 20) else "terrazzo_cream", i, 1, RING - 0.5, 0, 0.06, False)
        for z, mat in ((UP, "terrazzo_pink"), (TOP, "core")):
            if stairs:
                slab(k, "core", i, RING - 6.2, RING + 0.5, z - 1.2, z)  # Of the stairs only the strip of its landing; the rest comes with them.
                f, w = stair_frame(k, i)
                l, wd = seg(k, i, 1)
                for a, b in ((-1.2, 0.5), (11.5, 13.2)):
                    f.box("core", a, 6, z - 1.2, b, 23.2, z)
                slab(k, "core", i, 0.5, 2, z - 1.2, z)
                edge(k, i, z)
            else:
                slab(k, "core", i, 0.5, RING + 0.5, z - 1.2, z)
                if z == UP:
                    slab(k, mat, i, 1, RING - 0.5, z, z + 0.06, False)
        # Wall between the ring and the seats
        f, w = seg(k, i, RING)
        low = [(w / 2 - 4.5, w / 2 + 4.5, 0, 10)] if i in AISLE or i in (0, 35) else []
        high = [(w / 2 - 4, w / 2 + 4, 0, 10)] if i in VOM else []
        f.wall("block", (-0.2, 0), (w + 0.2, 0), 0, UP - 1.2, 1, low)
        f.wall("stucco_night", (-0.2, 0), (w + 0.2, 0), UP, TOP - 1.2, 1, [(a, b, UP + c, UP + d) for a, b, c, d in high])
        g = f.ghost()
        g.wall("paper_violet" if i % 6 < 3 else "paper_teal", (0, -0.62), (w, -0.62), 0.06, UP - 1.3, 0.2, low)
        g.wall("paper_teal" if i % 6 < 3 else "paper_wine", (0, -0.62), (w, -0.62), UP + 0.06, TOP - 1.3, 0.2, [(a, b, UP + c, UP + d) for a, b, c, d in high])
        for z, h in ((0, low), (UP, high)):
            if h:
                q = f.to(w / 2, 0, z)
                parts.frame(q, h[0][1] - h[0][0], 10, 1.2, "chrome_old", t=0.4)
                q.to(0, -0.8).ghost().box("enamel_dark", -4, -0.2, 10.6, 4, 0.1, 12.6)
                N.letters(q.to(0, -1.0), f"GATE {i}" if z else "FLOOR", 0, 11, 1.3, "amber" if z else "cyan", "BAUHAUS", 0.8, i)
        # Lamps
        for z in (UP - 1.3, TOP - 1.3):
            if stairs:
                continue
            p = at(i + 0.5, RING / 2 + 5)
            on = rng.random() < 0.4
            k.put("Downlight" if on else "DownlightOff", p[0], p[1], z)
            if on and i % 4 == 0:
                k.light(p[0], p[1], z - 1.5, (1, 0.85, 0.7), 1.2, 30)


def edge(k, i, z):
    """The rails at the sides of a hole of the stairs, in the upper floors."""
    f, _ = stair_frame(k, i)
    for x in (-0.6, 12.6):
        parts.rail(f, [(x, 6.4), (x, 22.6)], z, 3.6, "chrome_old", 3, 6)


def stair_frame(k, i):
    """The frame of the stairs: x along, +y to the outside, its front at the seats."""
    f, w = seg(k, i, RING)
    return f.to(w / 2 + 6, 0, 0, 180), w


def stairs(k):
    for i in STAIRS:
        f, _ = stair_frame(k, i)
        for z in (0, UP):
            shell.flight(f.to(0, 0.2, z), 12, 22.6, 15, "core", "chrome_old")


def bowl(k):
    """The low seats, in steps, with their colliders as ramps; and the high ones, over the ring."""
    rng = np.random.default_rng(12)
    for i in range(N_):
        cut = i in AISLE or i in (0, 35)  # The stage is in front of these two, and the ways to the floor.
        first = 0 if not cut else 99
        if not cut:
            tier(k, i, RING + 0.5, FLOOR, ROWS, UP, HIGH, rng, i in VOM)
        else:  # The way under the seats is open: walls at its sides.
            for t, e in ((0.02, 1), (0.98, -1)):
                a, b = at(i + t, RING), at(i + t, FLOOR)
                n = 6
                for j in range(n):
                    p, q = [tuple(a[c] + (b[c] - a[c]) * u / n for c in (0, 1)) for u in (j, j + 1)]
                    k.wall("block", p, q, 0, UP + 2.4 - j * (ROWS * HIGH / n), 0.9)
            for j in range(1, 3):
                slab(k, "terrazzo_cream", i, RING, FLOOR, 0, 0.05, False)
        if i not in STAIRS:
            tier(k, i, 2, RING - 6, 6, TOP + 7.8, 1.3, rng, False, base=TOP)
        # The rail in front of the high seats
        f, w = seg(k, i, RING + 0.2, TOP)
        f.box("paper_violet", -0.1, 0, -2.4, w + 0.1, 0.4, 2.6)
        f.ghost().box("chrome_old", -0.1, -0.1, 2.6, w + 0.1, 0.5, 2.9)


def tier(k, i, d0, d1, rows, top, high, rng, vom=False, base=0.0):
    """Rows of seats from d0 (high) to d1 (low)."""
    deep = (d1 - d0) / rows
    p0, p1, pts, faces = i, i + 1, [], []
    prof = []
    for r in range(rows):  # From the highest one to the front
        z = top - r * high
        prof += [(d0 + r * deep, z), (d0 + (r + 1) * deep, z)]
    prof.append((d1, base))
    for t in (p0, p1):
        pts += [(*at(t, d), z) for d, z in prof]
    n = len(prof)
    faces = [(j, n + j, n + j + 1, j + 1) for j in range(n - 1)]
    k.ghost().mesh("epoxy_dark", pts, faces)
    # A ramp for whoever walks on it
    f, w = seg(k, i, d0)
    inner = seg(k, i, d1)[1]
    m0, m1 = at(i + 0.5, d0), at(i + 0.5, d1)
    long = math.dist(m0, m1)
    yaw = math.degrees(math.atan2(m1[1] - m0[1], m1[0] - m0[0])) - 90
    fall = rows * high
    q = k.to(m0[0], m0[1], top - 0.35, yaw)
    a = -math.atan2(fall - high * 0.6, long)
    m = np.eye(4)
    m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    q.collide(-w / 2 - 0.3, 0, -1, w / 2 + 0.3, math.hypot(long, fall), 0, m)
    for r in range(rows):
        z, d = top - r * high, d0 + r * deep
        if vom and r < 1:
            continue
        for s in range(3):
            if rng.random() < 0.1:
                continue
            t0, t1 = i + 0.09 + s * 0.29, i + 0.09 + (s + 0.93) * 0.29
            color = ("p_violet", "p_violet", "p_pink")[(r + i // 3) % 3]
            back = [at(t0, d + 0.25), at(t1, d + 0.25), at(t1, d + 0.5), at(t0, d + 0.5)]
            seat = [at(t0, d + 0.5), at(t1, d + 0.5), at(t1, d + 1.5), at(t0, d + 1.5)]
            k.ghost().hexa(color, [(*p, z + 0.9) for p in back], [(*p, z + 2.5) for p in back])
            if rng.random() < 0.8:
                k.ghost().hexa(color, [(*p, z + 0.75) for p in seat], [(*p, z + 1.05) for p in seat])
            for t in (t0 + 0.02, t1 - 0.02):
                a_ = at(t, d + 0.42)
                k.ghost().beam("steel_dark", (*a_, z), (*a_, z + 1.0), 0.18)
    # Steps in the aisle at its end
    for r in range(rows):
        z, d = top - r * high, d0 + r * deep
        c = [at(i + 0.96, d - 1.1), at(i + 1.04, d - 1.1), at(i + 1.04, d), at(i + 0.96, d)]
        if r and not vom:
            k.ghost().hexa("enamel_yellow" if r % 4 == 0 else "core", [(*p, z) for p in c], [(*p, z + high / 2) for p in c])


def inside_floor(k):
    """The floor, the stage at the east, and what fell on it."""
    a, b = A - FLOOR, B - FLOOR
    n = 36
    pts = [at(i, FLOOR - 0.4) for i in range(n)]
    k.ghost().prism("floor_stage", pts, "z", -0.6, 0.02)
    for y in range(-60, 61, 12):  # Bands that follow the oval
        e = a * math.sqrt(max(0, 1 - (max(0, abs(y) - 6) / b) ** 2)) + 0.6
        k.collide(-e, y - 6, -1.6, e, y + 6, 0.02)
    for i in range(N_):
        if i not in AISLE and i not in (0, 35):
            f, w = seg(k, i, FLOOR + 0.2)
            f.wall("enamel_dark", (-0.1, 0), (w + 0.1, 0), 0, 2.6, 0.5)
    s = k.to(8, 0)
    # The stage: a platform with a tongue
    s.box("floor_stage", 0, -30, 3.9, 30, 30, 4.5)
    s.box("enamel_dark", 0.3, -29.7, 0, 30, 29.7, 3.9)
    s.box("floor_stage", -22, -5, 3.9, 0, 5, 4.5)
    s.box("enamel_dark", -21.7, -4.7, 0, 0, 4.7, 3.9)
    for u in range(12):
        s.ghost().box("neon_pink" if u % 3 else "tube_off", -21 + u * 1.75, -5.1, 4.0, -19.7 + u * 1.75, -5, 4.35)
        s.ghost().box("neon_cyan" if u % 4 else "tube_off", -21 + u * 1.75, 5, 4.0, -19.7 + u * 1.75, 5.1, 4.35)
    for y in (-27, 27):
        parts.stairs(s.to(-6.4, y, 0, -90), 5, 4.5, 6.4, "floor_stage", rails=(False, False))
    for y in (-24, 24):
        for h in (0, 1):
            s.put("SpeakerStack", 5, y, 4.5 + h * 9.5, -90)
        s.put("SpeakerStack", 5, y * 0.84, 4.5, -90)
    s.put("DrumSet", 20, 6, 5.5, -90)
    s.box("epoxy_dark", 15, 1, 4.5, 25, 11, 5.5)
    s.put("GrandPiano", 14, -14, 4.5, -60)
    s.put("PianoBench", 11.4, -16.8, 4.5, 25)
    s.put("MicStand", 4, 0, 4.5, -90)
    s.put("MicStand", -18, 0, 4.5, -90)
    for q in ((9, 16, 80), (16, -27, 10), (26, 24, 95)):
        s.put("FlightCase", q[0], q[1], 4.5, q[2])
    # The big screen behind it, in three pieces, one leaning
    for j, (y, lean) in enumerate(((-19, 0), (0, 0), (19, 8))):
        f = s.to(29.4, y, 4.5, -90)
        t = math.radians(lean)
        m = np.eye(4)
        m[1:3, 1:3] = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]
        f = f.tilt(m)
        f.box("enamel_dark", -9, 0, -0.1, 9, 0.8, 21)
        rng = np.random.default_rng(j)
        for u in range(9):
            for v in range(10):
                w = math.sin((u + j * 9) * 0.7) + math.sin(v * 0.9)
                if rng.random() < 0.9:
                    c = "tube_off" if j == 2 or rng.random() < 0.25 else "neon_violet" if w > 0.7 else "neon_pink" if w > 0 else "neon_blue"
                    f.ghost().box(c, -8.7 + u * 1.95, -0.1, 1.4 + v * 1.95, -7.1 + u * 1.95, 0, 3 + v * 1.95)
    # The cube of screens and a truss of lamps that came down
    t = math.radians(28)
    m = np.eye(4)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(t), math.sin(t), -math.sin(t), math.cos(t)
    c = k.to(-24, 21, 3.4, 30).tilt(m)
    c.box("enamel_dark", -6, -6, 0, 6, 6, 9, 0.3)
    for yaw in range(0, 360, 90):
        c.to(0, 0, 0, yaw).ghost().box("tube_off" if yaw else "neon_violet", -5.2, -6.1, 1, 5.2, -6, 8)
    k.ghost().rod("steel_dark", (-20, 22, 11), (-10, 14, 40), 0.12, sides=5)
    truss(k, (-34, -34, 1.2), (6, -40, 5.6))
    truss(k, (-8, -20, 26), (24, 26, 33))
    truss(k, (20, -34, 34), (20, 34, 34))
    for i in range(7):
        k.put("SpotOn" if i % 3 == 0 else "Spot", 20, -30 + i * 10, 33.4, 90)
    for a, b in (((20, -33.5, 35.5), (22, -33.5, 71)), ((20, 33.5, 35.5), (22, 33.5, 71)), ((-8, -20, 27.5), (0, 0, RIM + 20)), ((23.5, 25.5, 34.5), (0, 0, RIM + 20))):
        k.ghost().rod("steel_dark", a, b, 0.14, sides=5)
    k.light(10, 0, 26, (0.9, 0.5, 1), 3, 70)
    k.light(-20, 0, 40, (1, 0.85, 0.7), 3, 90)
    for x, y in ((-30, 0), (-10, 40), (-14, -46), (-26, -18), (0, 44)):
        for q in range(4):
            k.put("BanquetChair", x + q * 2.6, y + (q % 2) * 0.7, 0, 90 + q * 25)
    shell.debris(k, -36, -44, 6, 44, 60, 8, "core", (0.5, 2.6))
    rng = np.random.default_rng(5)
    for x, y in ((-28, 40), (-18, 34), (-6, 48)):
        shapes.slab_piece(k, rng, "roof_sheet", x, y, 0.8, 9, 7, 0.4)
    # Who held out here: a camp by the stage
    f = k.to(-12, -50)
    f.put("TentSmall", 0, 6, 0, 90)
    shell.loot(k, "MilitaryCrate", -30, -24, 0, 30)
    shell.loot(k, "WeaponCabinet", 35, -27, 4.5, -90)
    shell.loot(k, "MilitaryCrate", 30, -8, 4.5, 90)
    shell.loot(k, "WoodenCrate", -34, 8, 0, 60)
    shell.loot(k, "AmmoBox", -14, 2, 4.5, 20)


def truss(k, a, b):
    a, b = np.array(a, float), np.array(b, float)
    n = max(2, round(np.linalg.norm(b - a) / 3.4))
    side = np.cross(b - a, (0, 0, 1))
    side = side / np.linalg.norm(side) * 0.9
    up = np.array((0, 0, 1.6))
    g = k.ghost()
    for o in (side, -side, up):
        g.beam("chrome_old", a + o, b + o, 0.28)
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        g.beam("chrome_old", p + side, q + up, 0.14)
        g.beam("chrome_old", p + up, q - side, 0.14)
        g.beam("chrome_old", p - side, q + side, 0.14)


def roof(k):
    """Beams from the edge to a ring in the middle; the sheets of a part of it fell."""
    g = k.ghost()
    r = lambda t, s: (at(t, 0)[0] * (1 - s) + at(t, 66)[0] * s, at(t, 0)[1] * (1 - s) + at(t, 66)[1] * s, RIM + 1.2 + 17 * math.sin(s * math.pi / 2))
    gone = {(4, 0), (4, 1), (5, 0), (5, 1), (5, 2), (6, 0), (6, 1), (6, 2), (7, 0), (7, 1), (7, 2), (8, 1), (8, 2), (9, 2), (20, 2), (21, 1), (21, 2), (28, 0), (33, 2), (14, 1)}
    for i in range(0, N_):
        if i % 2 == 0:
            pts = [np.array(r(i, s / 3)) for s in range(4)]
            for p, q in zip(pts, pts[1:]):
                if i == 6 and q is pts[1]:
                    continue
                g.beam("enamel_cream", p, q, 0.9, 1.4)
                g.beam("enamel_cream", p - (0, 0, 3.4), q - (0, 0, 3.4), 0.6, 0.6)
                g.beam("enamel_cream", p - (0, 0, 3.4), q, 0.35)
            if i != 6:
                g.beam("enamel_cream", pts[0], pts[0] - (0, 0, 4), 0.8)
        for s in (1, 2, 3):
            g.beam("enamel_cream", r(i, s / 3), r(i + 1, s / 3), 0.6, 1.0)
        for s in range(3):
            if (i, s) in gone:
                continue
            p = [np.array(v) + (0, 0, 0.8) for v in (r(i, s / 3), r(i + 1, s / 3), r(i + 1, (s + 1) / 3), r(i, (s + 1) / 3))]
            shell.both(g, "roof_sheet" if (i + s) % 5 else "shutter_old", p, [(0, 1, 2, 3)])
    top = [r(i, 1) for i in range(N_)]
    for i in range(0, N_, 3):
        g.beam("steel_dark", top[i], (0, 0, RIM + 20), 0.3)
    g.ball("steel_dark", 0, 0, RIM + 20, 1.4, 10, 6)


def furnish(k):
    """The halls: tickets, stalls, sofas, shops of shirts and what was left of all."""
    rng = np.random.default_rng(15)

    def back(i, name, z=0, t=0.5, off=0.8, yaw=0):  # Against the wall of the seats, looking to the outside
        f, w = seg(k, i, RING)
        return f.to(w * t, -off, z, yaw), name

    def put(*a, **q):
        f, n = back(*a, **q)
        f.put(n, 0, 0)

    # Lobby
    for i in (16, 17, 18, 19):
        f, w = seg(k, i, 9)
        for s in (0.3, 0.6):
            f.put("Turnstile", w * s, 0, 0, 0)
    for i, n in ((15, "TicketBooth"), (20, "TicketBooth")):
        f, w = seg(k, i, 11)
        f.put(n, w / 2, 0, 0, 0)
    for i in (17, 18):
        for t in (0.14, 0.86):
            f, w = seg(k, i, RING - 2.4)
            f.put("PotPalm", w * t, 0)
    # Stalls of the ground floor
    stalls = {10: ("STAR DOGS", "amber"), 11: ("SODA", "cyan"), 24: ("NEBULA NACHOS", "lime"), 25: ("SWEETS", "pink"), 2: ("SODA", "cyan"), 32: ("STAR DOGS", "amber")}
    for i, (words, color) in stalls.items():
        f, w = seg(k, i, RING - 0.8)
        for x in (3.4, 8.4, 13.4):
            if x < w - 2 and not (i == 2 and x > 8):
                f.put("Counter", x, -5.4, 0, 0)
        f.put("DrinkFridge", w * 0.25, 0)
        f.put("PopcornCart", w * 0.7, -1.7, 0, 180)
        f.put("Cans", 5, -7, 3.8)
        f.put("TillDesk", 8.4, -6.6, 3.8, 0)
        f.ghost().box("enamel_dark", 1, -7.4, 10.2, w - 1, -6.9, 13)
        for x in (1.5, w - 1.5):
            f.ghost().beam("steel_dark", (x, -7.1, 13), (x, -7.1, 13.8), 0.2)
        N.letters(f, words, w / 2, 10.8, 1.9 if len(words) < 9 else 1.35, color, "COOPER", 0.8, i, y=-7.5)
    # Shirts
    for i in (12, 23):
        f, w = seg(k, i, RING - 3)
        f.put("CostumeRail", w * 0.24, -3.4, 0, 10)
        f.put("TeeTable", w * 0.72, -3.6, 0, 5)
        f.to(0, 2.2).put("ShopShelf0", w * 0.5, 0)
    # Loot and the rest, by both floors
    for i, n, z in ((14, "VendingMachine", 0), (21, "VendingMachine", 0), (28, "VendingMachine", 0), (9, "FilingCabinet", 0), (26, "WoodenCrate", 0), (7, "WoodenCrate", 0), (3, "MilitaryCrate", 0), (33, "Locker", 0), (1, "ToolCart", 0), (34, "WeaponCabinet", 0),
                    (9, "VendingMachine", UP), (16, "AmmoBox", UP), (19, "MilitaryCrate", UP), (27, "VendingMachine", UP), (35, "WoodenCrate", UP), (1, "BunkChest", UP), (23, "FilingCabinet", UP)):
        f, w = seg(k, i, RING - 2.6)
        shell.loot(f, n, w * (0.24 if i in (28, 9, 33, 27) else 0.5), 0.2, z, 0)
    for i in (5, 30):
        f, w = seg(k, i, RING - 0.7)
        shell.loot(f, "WallMedkit", w / 2, -0.7, 4.4, 0)
    for i, n in ((17, "LobbySofa"), (12, "Couch"), (24, "Couch"), (3, "Couch"), (30, "Couch")):
        f, w = seg(k, i, 10 if n == "LobbySofa" else RING - 0.8, UP)
        f.put(n, w / 2, 0)
    for i in (0, 7, 11, 20, 26, 32):
        f, w = seg(k, i, 5, UP)
        f.put("RoundTable", w / 2, 0)
        for a in (20, 150, 260):
            f.to(w / 2, 0, 0, a).put("BarStool", 0, 3)
    for i in range(0, N_, 3):
        if i not in STAIRS:
            f, w = seg(k, i, 9, UP if i % 2 else 0)
            shell.debris(f, 1, 0, w - 1, 9, 7, i, "ceil", (0.4, 1.5))
    # Behind the stage: dressing rooms between walls
    for i in (2.9, 34.1):
        a, b = at(i, 1), at(i, RING - 0.4)
        k.wall("paper_cream", a, b, 0, UP - 1.2, 0.8, [(13, 18.6, 0, 9)])
        d = math.dist(a, b)
        q = k.to(a[0] + (b[0] - a[0]) * 15.8 / d, a[1] + (b[1] - a[1]) * 15.8 / d, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        parts.doorway(q, 5.6, 9, 0.8, "DoorWood", 70, "wood_dark")
    for i, n in ((0, "MakeupTable"), (1, "MakeupTable"), (35, "MakeupTable"), (34, "Wardrobe")):
        f, w = seg(k, i, 1.4)
        f.to(w * 0.75, 0.2, 0, 180).put(n, 0, 0)
    f, w = seg(k, 35, 13)
    f.put("CostumeRail", w / 2, 0, 0, 90)
    f, w = seg(k, 1, 12)
    f.put("Couch", w * 0.4, 0, 0, 90)


def front(k):
    """The canopy of the entrance with its name, the plaza and its poster stands."""
    f = k.to(-A, 0, 0, -90)  # Looks to the west
    f.box("enamel_dark", -34, -16, 13, 34, 2, 16.4, 0.4)
    f.ghost().box("ceil_dark", -33, -15, 12.7, 33, 1, 13)
    for x in (-30, -11, 11, 30):
        f.drum("chrome_old", x, -13, -0.6, 0.9, 13.6, 12)
    for x in range(-28, 29, 8):
        f.put("Downlight" if x % 3 else "DownlightOff", x, -8, 12.7)
    N.letters(f, "SUPERNOVA", 0, 17.4, 9, "pink", "BROADWAY", 0.85, 5, y=-15.4, deep=0.8, root=1.0)
    f.ghost().box("enamel_dark", -27, -14.9, 16.4, 27, -14.3, 17.5)
    N.letters(f, "ARENA", 0, 13.6, 2.2, "white", "BAUHAUS", 0.8, 5, y=-16.1)
    N.bulbs(f, [(-33.5, 13.3), (33.5, 13.3)], 1.6, 0.26, 4, 0.5, -16.05)
    for s in (-1, 1):
        N.marquee(f.to(s * 23, -16.05, 13.1), 17, 3, "TONIGHT: THE LAST TOUR" if s < 0 else "SOLD OUT", trim="enamel_red", seed=s + 3, deep=0.2, size=1.2)
    f.light(0, -10, 11, (1, 0.7, 0.9), 2, 50)


def build(k):
    x, y, w, d = P.LOTS["arena"]
    k = k.of("Supernova Arena").to(x + w / 2, y + d / 2, 0.0)
    shell.ALL.append((k.zone, "Pista", k.m, 0, (-34, -44, 4, 44)))
    outside(k)
    halls(k)
    stairs(k)
    bowl(k)
    inside_floor(k)
    roof(k)
    furnish(k)
    front(k)
    for n, z in (("Vestíbulo de la arena", 0), ("Segundo piso", UP)):
        shell.ALL.append((k.zone, n, k.m, z, (-A + 3, -20, -A + RING - 2, 20)))
    rng = np.random.default_rng(2)
    for i in (5, 6, 7):  # What fell from its outside, on the pavement
        f, w_ = seg(k, i, 0)
        for j in range(4):
            shapes.slab_piece(f, rng, "stucco_night", rng.uniform(2, w_ - 2), -rng.uniform(3, 9), 0.6, rng.uniform(4, 8), rng.uniform(3, 6), 0.9)
        shell.debris(f, 0, -11, w_, -1, 16, i, "core", (0.6, 2.4))
