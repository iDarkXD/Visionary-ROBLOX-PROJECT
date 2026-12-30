"""Big parts that several factories share: halls, tanks, silos, chimneys, pipes, inclined belts, decks, signs and gates."""

import math

import numpy as np

import base  # noqa: F401
import kit
import parts
import shapes
import shells as S

F = S.F


def across(k, x0, y0, long, wide):
    """The frame of a hall whose ridge runs along x, with its corner at x0, y0. In it x goes to the south from its north wall, and y to the east:
    its sides S, E, N, W are then those of the west, the south, the east and the north."""
    return k.to(x0, y0 + wide, 0, -90)


def aim(k, p, q):
    """The frame of what is inclined: x goes from p to q, y to its left."""
    p, q = np.array(p, float), np.array(q, float)
    a = q - p
    long = np.linalg.norm(a)
    a /= long
    b = np.cross((0, 0, 1), a)
    b /= np.linalg.norm(b)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = a, b, np.cross(a, b), p
    return k.tilt(m), long


def wounds(w, d, z, bays, strips, holes, seed=1):
    """Which sheets of a gable are gone and which hang, from circles (x, y, r) of what fell."""
    rng = np.random.default_rng(seed)
    lost, hanging = set(), set()
    for s in (0, 1):
        for i in range(strips):
            for j in range(bays):
                x = w / 2 * (i + 0.5) / strips
                x, y = (w - x if s else x), d * (j + 0.5) / bays
                for a, b, r in holes:
                    q = math.hypot(x - a, y - b)
                    if q < r:
                        lost.add((s, i, j))
                    elif q < r * 1.45 and rng.random() < 0.5:
                        hanging.add((s, i, j))
    return lost - hanging, hanging - lost


def close(b, rise, bays, wall="brick_old", sheet="sheet_zinc_old", up=11, inner=None, floor="floor_mill", mat="sheet_zinc", old="sheet_zinc_old", strips=3, holes=(), clear=4, girder="girder",
          broken=None, plinth=("concrete_dark", 2.4), fallen=(), columns=True, deep=3.2, seed=1, panels=4):
    """Builds a hall of which one has already said the holes of its walls. holes: circles where the roof is gone. fallen: trusses that are not there."""
    k, w, d, z = b.k, b.w, b.d, b.top
    b.footing(floor=floor)
    b.outside(wall, inner=inner, plinth=plinth, upper=(up, sheet) if sheet else None, broken=broken)
    b.finish(broken)
    S.trusses(k, w, d, z, rise, bays, girder, deep, columns, F, fallen, strips, panels=panels)
    lost, hanging = wounds(w, d, z, bays, strips, holes, seed)
    shine = {(s, i, j) for s in (0, 1) for i in range(strips) for j in range(bays) if clear and i == strips // 2 and j % clear == 1} - lost - hanging
    S.gable(k, w, d, z, rise, bays, strips, mat, old, lost=lost, hanging=hanging, clear=shine, seed=seed, end=sheet or wall)
    if holes:
        for n, (x, y, r) in enumerate(holes):
            S.sheets_on_floor(k, seed + n, (max(4, x - r), max(4, y - r), min(w - 4, x + r), min(d - 4, y + r)), int(r * 0.5), z=F)
    return b


def lamps(k, where, z, on=0.4, seed=3, yaw=0, name="TubeLamp", top=None):
    """Lamps that hang, some of them on. top: where their cables come from."""
    rng = np.random.default_rng(seed)
    for x, y in where:
        k.put(name + ("" if rng.random() < on else "Off"), x, y, z, yaw)
        if top:
            a = math.radians(yaw)
            k.store.__dict__.setdefault("hung", []).append((k.ghost(), [(x + math.cos(a) * s, y + math.sin(a) * s) for s in (-3.4, 3.4)], z + 0.6, k.store.instances[-1]))


def hang(store):
    """When everything is there: the cables of the lamps go up to what is over them. A lamp that has nothing over it is not there."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    points, faces, n = [], [], 0
    for mats in store.solids.values():
        for group in mats.values():
            for _, w, f, _ in group:
                points.append(w)
                faces += [tuple(int(v) + n for v in q) for q in f]
                n += len(w)
    tree = BVHTree.FromPolygons(np.vstack(points).tolist(), faces) if points else None
    for k, spots, z, item in store.__dict__.pop("hung", []):
        some = 0
        for x, y in spots:
            hit = tree.ray_cast(Vector((k.m @ np.array([x, y, z, 1]))[:3]), Vector((0, 0, 1)), 40)
            if hit[0] is not None:
                some += 1
                k.rod("steel_dark", (x, y, z), (x, y, z + hit[3] + 0.05), 0.05, sides=4, caps=False)
        if not some:
            store.instances.pop(next(i for i, q in enumerate(store.instances) if q is item))


def deck(k, x0, y0, x1, y1, z, mat="deck", rails="SENW", stair=None, legs=True, girder="machine_yellow", foot=0, gaps=(), thick=0.5):
    """A platform of metal. rails: the sides that have one. stair: (side, middle, run, width): it goes down away from that side. gaps: (side, from, to) without rail."""
    g = k.ghost()
    k.box(mat, x0, y0, z - 0.2, x1, y1, z)
    for y in (y0 + 0.3, y1 - 0.3):
        g.box(girder, x0, y - 0.25, z - 0.2 - thick - 0.5, x1, y + 0.25, z - 0.2)
    nx, ny = max(1, round((x1 - x0) / 14)), max(1, round((y1 - y0) / 14))
    for i in range(nx + 1):
        x = x0 + 0.4 + (x1 - x0 - 0.8) * i / nx
        g.box(girder, x - 0.2, y0, z - 0.2 - thick - 0.3, x + 0.2, y1, z - 0.21)
        if legs:
            for j in range(ny + 1):
                if 0 < i < nx and 0 < j < ny:
                    continue
                y = y0 + 0.4 + (y1 - y0 - 0.8) * j / ny
                k.box(girder, x - 0.35, y - 0.35, foot, x + 0.35, y + 0.35, z - 0.3)
                g.box(girder, x - 0.8, y - 0.8, foot, x + 0.8, y + 0.8, foot + 0.25)
    gaps = list(gaps)
    if stair:
        side, c, run, w = stair
        gaps.append((side, c - w / 2 - 0.2, c + w / 2 + 0.2))
        a = {"S": (c, y0 - run, 0), "N": (c, y1 + run, 180), "W": (x0 - run, c, -90), "E": (x1 + run, c, 90)}[side]
        parts.stairs(k.to(a[0], a[1], foot, a[2]), w, z - foot, run, mat, girder, "open", rail_mat=girder)
    for s in rails:
        a, b, p = {"S": (x0, x1, lambda t: (t, y0 + 0.15)), "N": (x0, x1, lambda t: (t, y1 - 0.15)), "W": (y0, y1, lambda t: (x0 + 0.15, t)), "E": (y0, y1, lambda t: (x1 - 0.15, t))}[s]
        at = a
        for q0, q1 in [*sorted((g0, g1) for q, g0, g1 in gaps if q == s), (b, b)]:
            if q0 - at > 0.6:
                parts.rail(k, [p(at), p(q0)], z, mat=girder)
            at = q1


def tank(k, x, y, r, h, mat="tank_old", z=0, base_mat="concrete_old", words=None, yaw=0, top="cone", ladder=True, rail=True, band=None, burst=False, ink="paint_black", sides=28):
    """An upright tank on its base. words: painted on it, to the side that yaw says. burst: it opened at its top and is black."""
    c = k.to(x, y, z)
    g = c.ghost()
    g.drum(base_mat, 0, 0, -0.6 if not z else 0, r + 1.2, 1.4 if not z else 0.8, sides)
    c.collide(-(r + 1.2) * 0.7, -(r + 1.2) * 0.7, 0, (r + 1.2) * 0.7, (r + 1.2) * 0.7, 0.8)
    m = "rust_dark" if burst else mat
    n = max(2, round(h / 9))
    line = [(r, 0.8)]
    for i in range(1, n):
        v = 0.8 + (h - 0.8) * i / n
        line += [(r, v - 0.12), (r + 0.12, v - 0.12), (r + 0.12, v + 0.12), (r, v + 0.12)]
    up = r * (0.32 if top == "cone" else 0.45)
    if burst:
        line += [(r, h), (r - 0.5, h), (r - 0.5, h * 0.5), (0, h * 0.5)]
    elif top == "dome":
        line += [(r * math.cos(a), h + up * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)[:-1]] + [(0, h + up)]
    else:
        line += [(r, h), (r + 0.25, h), (r + 0.25, h + 0.3), (r * 0.12, h + up), (0, h + up)]
    g.lathe(m, 0, 0, line, sides)
    if band and not burst:
        g.lathe(band, 0, 0, [(r + 0.06, h * 0.72), (r + 0.14, h * 0.72), (r + 0.14, h * 0.82), (r + 0.06, h * 0.82)], sides)
    for a in (0, 30, 60):  # Boxes that turn follow its round wall
        t = math.radians(a)
        q = kit.turn(a, (0, 0, 0))
        s, e = r * math.cos(math.radians(15)), r * math.sin(math.radians(15))
        c.collide(-s, -e, 0.8, s, e, h, q)
        c.collide(-e, -s, 0.8, e, s, h, q)
    if burst:
        rng = np.random.default_rng(int(abs(x * 3 + y)))
        for i in range(7):  # Its skin, turned outwards
            a = 2 * math.pi * i / 7 + 0.3
            b = a + 2 * math.pi / 7 * 0.8
            o, l = rng.uniform(1.5, 4), rng.uniform(2, 6)
            p = [(math.cos(t) * r, math.sin(t) * r, h - 0.2) for t in (a, b)]
            m_ = (a + b) / 2
            tip = (math.cos(m_) * (r + o), math.sin(m_) * (r + o), h + l)
            g.mesh(m, [*p, tip], [(0, 1, 2), (2, 1, 0)])
    if ladder:
        a = math.radians(yaw + 35)
        parts.ladder(c.to(math.cos(a) * (r + 0.7), math.sin(a) * (r + 0.7), 0, yaw + 35 + 90), 0, 0, 0.8, h, cage=h > 18)
    if rail and not burst:
        shapes.round_rail(c, 0, 0, r - 0.3, h + 0.2, start=yaw + 35 + 90 / r, sweep=360 - 180 / r, mat="machine_yellow")
    if words:
        size = min(3.4, r * 0.42)
        n = len(words)
        for i, ch in enumerate(words):
            step = size * 0.78 / r
            t = math.radians(yaw) + (i - (n - 1) / 2) * step
            if ch != " ":
                g.text(ink, ch, math.cos(t) * (r - 0.05), math.sin(t) * (r - 0.05), h * 0.5, size, math.degrees(t) + 90)
    return c


def lying(k, x, y, z, r, long, yaw=0, mat="tank_white", saddle="concrete_old", manhole=True):
    """A tank that lies on two saddles. x, y: its middle; z: the ground; it runs along x before it is turned."""
    c = k.to(x, y, z, yaw)
    g = c.ghost()
    a, m = long / 2, r + 1.4
    g.rod(mat, (-a, 0, m), (a, 0, m), r, sides=22, caps=False)
    for s in (-1, 1):
        q, p = [(r, 0), (r * 0.86, r * 0.24), (r * 0.5, r * 0.42), (0.01, r * 0.48)], None
        for (r0, d0), (r1, d1) in zip(q, q[1:]):
            g.rod(mat, (s * (a + d0), 0, m), (s * (a + d1), 0, m), r0, r1, 22, caps=False)
        c.box(saddle, s * a * 0.6 - 0.7, -r * 0.8, 0, s * a * 0.6 + 0.7, r * 0.8, m - r * 0.55)
        g.rod("bed_steel", (s * a * 0.6 - 0.2, 0, m), (s * a * 0.6 + 0.2, 0, m), r + 0.08, sides=22)
    c.collide(-a, -r * 0.85, 0.4, a, r * 0.85, m + r * 0.85)
    if manhole:
        g.rod(mat, (a * 0.25, 0, m + r - 0.2), (a * 0.25, 0, m + r + 1), 1.0, sides=14)
        g.rod("bed_steel", (a * 0.25, 0, m + r + 1), (a * 0.25, 0, m + r + 1.2), 1.25, sides=14)
    return c


def silo(k, x, y, r, h, foot=16, mat="concrete_old", hopper="tank_grey", legs=6, words=None, yaw=0, leg="concrete_old"):
    """A silo on legs, that empties on what is under it. foot: how high its skirt is; trucks go under it."""
    c = k.to(x, y)
    g = c.ghost()
    n = max(2, round((h - foot) / 12))
    line = [(0, foot + 0.6), (r - 0.8, foot + 0.6), (r - 0.8, foot - 0.6), (r, foot - 0.6)][1:]
    for i in range(1, n):
        v = foot + (h - foot) * i / n
        line += [(r, v - 0.35), (r + 0.25, v - 0.35), (r + 0.25, v + 0.35), (r, v + 0.35)]
    line += [(r, h), (r + 0.3, h), (r + 0.3, h + 0.8), (0, h + 0.8)]
    g.lathe(mat, 0, 0, [(0, foot), *[(r - 0.6, foot)], *line[2:]], 28)
    g.lathe(hopper, 0, 0, [(0, foot * 0.72), (1.0, foot * 0.72), (r * 0.72, foot + 0.05)], 20)
    g.rod("machine_yellow", (0, 0, foot * 0.62), (0, 0, foot * 0.74), 1.3, sides=12)
    for i in range(legs):
        a = 2 * math.pi * (i + 0.5) / legs
        q = c.to(math.cos(a) * (r - 1.6), math.sin(a) * (r - 1.6), 0, math.degrees(a))
        q.box(leg, -1.2, -1.2, -0.5, 1.2, 1.2, foot + 0.2)
    s = r * 0.76
    c.collide(-s, -s, foot, s, s, h + 0.8)
    c.collide(-r, -r * 0.4, foot, r, r * 0.4, h + 0.8)
    c.collide(-r * 0.4, -r, foot, r * 0.4, r, h + 0.8)
    c.collide(-r * 0.4, -r * 0.4, foot * 0.62, r * 0.4, r * 0.4, foot)
    if words:
        size = min(5, r * 0.5)
        for i, ch in enumerate(words):
            t = math.radians(yaw) + (i - (len(words) - 1) / 2) * size * 0.8 / r
            if ch != " ":
                g.text("paint_black", ch, math.cos(t) * (r - 0.05), math.sin(t) * (r - 0.05), foot + (h - foot) * 0.68, size, math.degrees(t) + 90)
    return c


def chimney(k, x, y, r0, r1, h, mat="brick_old", bands=("machine_red", "enamel_off"), broken=0, seed=1, plinth=True, hoops=True, thick=1.2):
    """broken: how much of its top fell. It is hollow, and has a door for its ashes."""
    c = k.to(x, y)
    g = c.ghost()
    n = 24
    noise = shapes.Noise(seed, (r1 * 2.2, broken * 0.45), (r1 * 0.7, broken * 0.2), around=2 * math.pi * r1) if broken else lambda s: 0
    top = h - broken
    rad = lambda z: r0 + (r1 - r0) * z / h
    ang = [2 * math.pi * i / n for i in range(n)]
    high = [top + noise(a * r1) for a in ang]
    steps = max(3, round(top / 14))
    pts, faces = [], []
    for a, hi in zip(ang, high):
        col = [(rad(hi * j / steps), hi * j / steps) for j in range(steps + 1)] + [(rad(hi) - thick, hi), (rad(hi) - thick, max(0, hi - 14))]
        pts += [(math.cos(a) * r, math.sin(a) * r, z) for r, z in col]
    m = steps + 3
    for i in range(n):
        j = (i + 1) % n
        faces += [(i * m + q, j * m + q, j * m + q + 1, i * m + q + 1) for q in range(m - 1)]
    g.mesh(mat, pts, faces)
    if bands:
        for i in range(4):
            a, b = top * (0.62 + i * 0.09), top * (0.62 + i * 0.09 + 0.045)
            if b < min(high) - 1:
                g.lathe(bands[i % 2], 0, 0, [(rad(a) + 0.05, a), (rad(a) + 0.12, a), (rad(b) + 0.12, b), (rad(b) + 0.05, b)], n)
    if hoops:
        for i in range(1, int(min(high) / 10)):
            z = i * 10
            g.lathe("rust_dark", 0, 0, [(rad(z) + 0.02, z), (rad(z) + 0.16, z), (rad(z) + 0.16, z + 0.5), (rad(z) + 0.02, z + 0.5)], n)
    if plinth:
        c.box("concrete_old", -r0 - 1.4, -r0 - 1.4, -0.6, r0 + 1.4, r0 + 1.4, 2.2)
    for i in range(6):
        a, b = top * i / 6, top * (i + 1) / 6
        s = rad(a) * 0.8
        c.collide(-s, -s, a, s, s, b)
    parts.ladder(c.to(0, -rad(0) - 0.75), 0, 0, 2.2, top * 0.3)
    if broken:
        rng = np.random.default_rng(seed)
        for _ in range(26):
            a, q = rng.uniform(0, 2 * math.pi), rng.uniform(r0 + 2, r0 + 13)
            shapes.chunk(g, rng, "rubble_brick" if "brick" in mat else "rubble", math.cos(a) * q, math.sin(a) * q, 0, rng.uniform(0.6, 2.4))
    return c


def gallery(k, p, q, w=5.5, every=28, skin="sheet_zinc_old", closed=0.75, seed=1, girder="girder_rust", belt=True, foot=0, legs=True, walk=True, skip=()):
    """An inclined belt in its gallery, from p to q: the points of its floor. closed: how much of its skin is left. People walk by the belt when it is not steep."""
    rng = np.random.default_rng(seed)
    f, long = aim(k, p, q)
    g = f.ghost()
    a = w / 2
    for s in (-1, 1):
        g.box(girder, 0, s * a - 0.2, -0.8, long, s * a + 0.2, 0)
        g.box(girder, 0, s * a - 0.2, 7.4, long, s * a + 0.2, 7.9)
    f.box("deck_rust", 0, -a, -0.15, long, a, 0.1)
    if belt:
        g.box("belt", 0.5, -a + 0.4, 2.3, long - 0.5, 0.2, 2.45)
        g.box("belt", 0.5, -a + 0.4, 1.5, long - 0.5, 0.2, 1.58)
        for x in np.arange(1.2, long, 5):
            for y in (-a + 0.3, 0.3):
                g.box("machine_grey", x - 0.12, y - 0.12, 0, x + 0.12, y + 0.12, 2.4)
            g.rod("bed_steel", (x, -a + 0.4, 2.05), (x, 0.2, 2.05), 0.22, sides=6)
        f.collide(0.5, -a, 0, long - 0.5, 0.35, 2.5)
    n = max(1, round(long / 8))
    for i in range(n + 1):
        x = long * i / n
        for s in (-1, 1):
            g.box(girder, min(max(x, 0.2), long - 0.2) - 0.2, s * a - 0.2, 0, min(max(x, 0.2), long - 0.2) + 0.2, s * a + 0.2, 7.5)
        if i == n:
            break
        x1 = long * (i + 1) / n
        for s in (-1, 1):
            g.beam(girder, (x, s * a, 0), (x1, s * a, 7.5), 0.22)
            f.collide(x, s * a - 0.2, 0, x1, s * a + 0.2, 7.5)
            if rng.random() < closed:
                y = s * (a + 0.25)
                low = 0 if rng.random() < 0.6 else 3.2
                g.box(skin, x + 0.05, y - 0.06, low, x1 - 0.05, y + 0.06, 7.9 if low == 0 else 7.9)
        if rng.random() < closed:
            g.hexa(skin, [(x + 0.05, -a - 0.5, 7.9), (x1 - 0.05, -a - 0.5, 7.9), (x1 - 0.05, a + 0.5, 7.9), (x + 0.05, a + 0.5, 7.9)], [(x + 0.05, -a - 0.5, 8.0), (x1 - 0.05, -a - 0.5, 8.0), (x1 - 0.05, a + 0.5, 8.0), (x + 0.05, a + 0.5, 8.0)])
            f.collide(x, -a - 0.5, 7.9, x1, a + 0.5, 8.1)
    if legs:
        p, q = np.array(p, float), np.array(q, float)
        side = np.array([-(q - p)[1], (q - p)[0], 0]) / np.hypot(*(q - p)[:2])
        m = max(1, round(np.hypot(*(q - p)[:2]) / every))
        for i in range(m + 1):
            if i in skip:
                continue
            c = p + (q - p) * min(max(i / m, 0.03), 0.97)
            if c[2] - foot < 4:
                continue
            u, v = c + side * a, c - side * a
            for t, o in ((u, 1), (v, -1)):
                b = t + side * o * (c[2] - foot) * 0.07
                g2 = k.ghost()
                g2.beam(girder, (b[0], b[1], foot), (t[0], t[1], t[2] - 0.6), 1.0, up=(side[1], -side[0], 0))
                k.box("concrete_old", b[0] - 1.3, b[1] - 1.3, foot - 0.5, b[0] + 1.3, b[1] + 1.3, foot + 0.6)
                k.collide(b[0] - 0.6, b[1] - 0.6, foot, b[0] + 0.6, b[1] + 0.6, foot + 9)
            steps = max(1, round((c[2] - foot) / 11))
            for j in range(steps):
                z0, z1 = foot + (c[2] - foot - 1) * j / steps, foot + (c[2] - foot - 1) * (j + 1) / steps
                wide = lambda z: a + (c[2] - z) * 0.07
                A, B = c + side * wide(z0), c - side * wide(z1)
                C, D = c - side * wide(z0), c + side * wide(z1)
                for s, e in ((A, B), (C, D)):
                    k.ghost().beam(girder, (s[0], s[1], z0), (e[0], e[1], z1), 0.35)
                k.ghost().beam(girder, (D[0], D[1], z1), (B[0], B[1], z1), 0.45)
    return f, long


def pipes(k, p, q, h=18, kinds=("pipe_grey", "pipe_yellow", "lagging", "pipe_green", "lagging"), every=22, levels=2, wide=9, girder="girder", seed=2, gone=()):
    """A rack that carries pipes over the ground, from p to q, both (x, y). gone: frames that fell."""
    rng = np.random.default_rng(seed)
    long = math.dist(p, q)
    c = k.to(p[0], p[1], 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])))
    g = c.ghost()
    n = max(1, round(long / every))
    a = wide / 2
    for i in range(n + 1):
        if i in gone:
            continue
        x = 0.7 + (long - 1.4) * i / n
        for s in (-1, 1):
            c.box("concrete_old", x - 1.1, s * a - 1.1, -0.5, x + 1.1, s * a + 1.1, 0.7)
            g.steel(girder, (x, s * a, 0.7), (x, s * a, h + 0.6), 1.0, 1.1, up=(1, 0, 0))
            c.collide(x - 0.5, s * a - 0.5, 0.7, x + 0.5, s * a + 0.5, h)
        for j in range(levels):
            z = h - j * 5
            g.box(girder, x - 0.45, -a - 0.8, z - 1.1, x + 0.45, a + 0.8, z)
        g.beam(girder, (x, -a, h - levels * 5 + 3), (x, a, h - 1), 0.3)
    for s in (-1, 1):
        g.box(girder, 0, s * a - 0.3, h - 1.1, long, s * a + 0.3, h - 0.4)
    for j in range(levels):
        at = -a + 1.2
        i = 0
        while at < a - 0.6:
            r = float(rng.choice((0.35, 0.55, 0.8, 1.05)))
            if at + 2 * r > a:
                break
            m = kinds[(i + j * 2) % len(kinds)]
            z = h - j * 5 + r
            e0, e1 = 0, long
            if rng.random() < 0.18:  # It broke
                e1 = long * rng.uniform(0.35, 0.8)
            g.rod(m, (e0, at + r, z), (e1, at + r, z), r, sides=10)
            for x in np.arange(every * 0.5, e1, every):
                g.rod("bed_steel", (x - 0.15, at + r, z), (x + 0.15, at + r, z), r * 1.35, sides=10)
            at += 2 * r + rng.uniform(0.35, 0.9)
            i += 1
    return c


def board(k, words, x, y, yaw=0, w=26, h=7, under=None, z=8, mat="steel_blue", ink="paint_white"):
    """The name of a factory on two posts, by its gate."""
    c = k.to(x, y, 0, yaw)
    for s in (-1, 1):
        c.box("girder", s * w * 0.36 - 0.4, 0.2, 0, s * w * 0.36 + 0.4, 1.0, z + h)
    c.collide(-w / 2, -0.3, z, w / 2, 0.3, z + h)
    parts.sign(c, words, 0, 0.1, z + h / 2 + (h * 0.12 if under else 0), w, h * (0.76 if under else 1), mat=mat, ink=ink)
    if under:
        parts.sign(c, under, 0, 0.1, z + h * 0.12, w, h * 0.24, mat=ink if ink != "paint_white" else "enamel_off", ink="paint_white")


def letters(k, words, x, y, z, size, yaw=0, mat="machine_red", lost=(), fallen=()):
    """Big letters, one by one, on a wall that is behind them; some fell."""
    g = k.to(x, y, z, yaw).to(0, 0.56).ghost()
    step = size * 0.82
    for i, ch in enumerate(words):
        if ch == " " or i in lost:
            continue
        a = (i - (len(words) - 1) / 2) * step
        if i in fallen:
            c, s = math.cos(0.5), math.sin(0.5)
            t = np.eye(4)
            t[0, 0], t[0, 2], t[2, 0], t[2, 2], t[0, 3], t[2, 3] = c, s, -s, c, a, -size * 0.25
            g.tilt(t).text(mat, ch, 0, -0.15, 0, size, deep=0.4)
        else:
            g.text(mat, ch, a, -0.15, 0, size, deep=0.4)


def gate(k, x, y, w, yaw=0, hut=True, open_=0.6, barrier=True, back=4):
    """The entry of a plot: pillars, a barrier that is up, and who watched it in his hut. Vehicles go along y."""
    c = k.to(x, y, 0, yaw)
    g = c.ghost()
    for s in (-1, 1):
        c.box("brick_old", s * (w / 2 + 1.5) - 1.5, -1.5, -0.5, s * (w / 2 + 1.5) + 1.5, 1.5, 9)
        g.box("concrete_old", s * (w / 2 + 1.5) - 1.8, -1.8, 9, s * (w / 2 + 1.5) + 1.8, 1.8, 9.6)
    if barrier:
        c.box("machine_grey", w / 2 - 1.6, 2.4, 0, w / 2 - 0.2, 3.8, 3.6)
        d = np.array([-math.cos(math.radians(72)), 0, math.sin(math.radians(72))])
        p = np.array([w / 2 - 0.9, 3.1, 3.2])
        for i in range(6):
            g.beam("machine_red" if i % 2 else "paint_white", p + d * (w * 0.8) * i / 6, p + d * (w * 0.8) * (i + 1) / 6, 0.35, 0.5)
    if hut:
        h = c.to(w / 2 + 4, back)
        h.box("concrete_old", 0, 0, -0.5, 9, 9, 0.35)
        for a, b, holes in (((0, 0), (9, 0), [(2, 7, 4, 8)]), ((9, 0), (9, 9), ()), ((9, 9), (0, 9), [(1.6, 7.2, 0.35, 9)]), ((0, 9), (0, 0), [(2, 7, 4, 8)])):
            h.wall("block_old", a, b, 0.3, 10, 0.6, holes)
        h.box("sheet_zinc_old", -1.2, -1.2, 10, 10.2, 10.2, 10.4)
        S.glazing(h.to(4.5, 0, 4), 5, 4, 1, 3, 2, 1)
        S.glazing(h.to(0, 4.5, 4, -90), 5, 4, 2, 5, 2, 1)
        S.put(h, ("Chair", 4, 4.4, 0.35, 160), ("Bin", 7.8, 1.6, 0.35, 0))
        h.box("wood_old", 1, 0.4, 3.1, 6.6, 2.2, 3.4)
        S.put(h, ("FilingCabinet", 7.6, 5, 0.35, -90))


def heap(k, mat, x, y, r, h, seed=1, stretch=1.0, step=3.0):
    S.mound(k, seed, x, y, r, h, mat, 0, True, stretch, step)


def bridge_crane(k, w, y0, y1, z, at, hook=None, load=12, girder="machine_yellow", rails=True, x=None, inset=2.4):
    """A crane that runs along y in a hall of that width. at: its place; x: where its trolley is; load: how far its hook hangs. z: over its rails."""
    g = k.ghost()
    if rails:
        for s in (inset, w - inset):
            g.steel("girder", (s, y0, z - 1.6), (s, y1, z - 1.6), 1.4, 2.6)
            g.box("rail_steel", s - 0.25, y0, z - 0.3, s + 0.25, y1, z)
            for y in np.arange(y0 + 2, y1, 22):  # What holds them from the columns
                g.box("girder", min(s, 1 if s < w / 2 else w - 1), y - 0.5, z - 4, max(s, 1 if s < w / 2 else w - 1), y + 0.5, z - 2.9)
    for y in (at - 3, at + 3):
        g.box(girder, inset - 0.6, y - 0.8, z + 0.6, w - inset + 0.6, y + 0.8, z + 3.8)
    for s in (inset, w - inset):
        g.box("machine_grey", s - 0.8, at - 5, z, s + 0.8, at + 5, z + 1.6)
    k.collide(inset, at - 3.8, z, w - inset, at + 3.8, z + 3.8)
    x = w / 2 if x is None else x
    g.box("machine_grey", x - 3, at - 4, z + 3.8, x + 3, at + 4, z + 6)
    g.rod("machine_red", (x - 2, at, z + 6.6), (x + 2, at, z + 6.6), 1.2, sides=14)
    for d in (-0.5, 0.5):
        g.rod("steel_dark", (x + d, at, z + 3.9), (x + d, at, z - load), 0.1, sides=4, caps=False)
    g.box("machine_yellow", x - 1.1, at - 0.6, z - load - 2, x + 1.1, at + 0.6, z - load)
    g.pipe("iron_old", [(x, at, z - load - 2), (x, at, z - load - 3), (x + 0.9, at, z - load - 3.6), (x + 0.6, at, z - load - 4.6), (x - 0.5, at, z - load - 4.4)], 0.28, 6)
    c = k.to(inset + 5, at - 5.6, z - 6)  # The cabin
    c.box("machine_grey", -2.4, -2.2, 0, 2.4, 2.2, 0.3)
    c.ghost().box("machine_grey", -2.4, -2.2, 6, 2.4, 2.2, 6.8)
    for a in (-2.2, 2.2):
        for b in (-2, 2):
            g.box("machine_grey", inset + 5 + a - 0.2, at - 5.6 + b - 0.2, z - 6, inset + 5 + a + 0.2, at - 5.6 + b + 0.2, z + 0.7)
    c.ghost().box("glass_dirty", -2.3, -2.25, 2.4, 2.3, -2.15, 6)
    c.ghost().box("machine_grey", -2.3, -2.25, 0.3, 2.3, -2.05, 2.4)
