"""What the houses are covered with: boards, logs, windows, doors and roofs. All of it is real geometry, so that a board can be missing.

A wall is built in the frame of kit.wall: x goes along it, outside is -y and its line is y = 0. Holes are (from, to, bottom, top).
"""

import math

import numpy as np

import base  # noqa: F401
import kit
import shapes

LAP = 1.0  # Of a board. The texture has one board in each fifth of its tile, that is of 5.


def spans(s0, s1, z0, z1, holes):
    """What is left of a line of wall between two heights."""
    out, at = [], s0
    for h in sorted(h for h in holes if h[2] < z1 - 1e-4 and h[3] > z0 + 1e-4):
        if h[0] > at + 1e-3:
            out.append((at, min(h[0], s1)))
        at = max(at, h[1])
    if at < s1 - 1e-3:
        out.append((at, s1))
    return [(a, b) for a, b in out if b - a > 0.05]


def levels(z0, z1, pitch, holes):
    """The rows of boards: at each step, and where a hole begins or ends."""
    cuts = {round(z0, 4), round(z1, 4)}
    n = math.ceil((z1 - z0) / pitch)
    cuts |= {round(z0 + i * pitch, 4) for i in range(1, n)}
    cuts |= {round(v, 4) for h in holes for v in h[2:4] if z0 + 0.02 < v < z1 - 0.02}
    cuts = sorted(cuts)
    out = [cuts[0]]
    for c in cuts[1:]:
        if c - out[-1] > 0.03:
            out.append(c)
    return list(zip(out, out[1:]))


def lap(f, mat, s0, s1, z0, z1, holes, rng, y=0.0, miss=0.02, clip=None, old=None, burnt=None):
    """Boards that lie over each other. clip(z): from where to where they go at that height, for the ends of a roof. miss: how many fell. old: another colour that some have."""
    g = f.ghost()
    some = {}
    for a, b in levels(z0, z1, LAP, holes):
        row = round((a - z0) / LAP - 0.3)
        lo, hi = (s0, s1) if clip is None else (max(s0, clip(b)[0]), min(s1, clip(b)[1]))
        l2, h2 = (s0, s1) if clip is None else (max(s0, clip(a)[0]), min(s1, clip(a)[1]))
        if h2 - l2 < 0.1:
            continue
        whole = [(l2, h2, lo, hi)] if clip is not None else None
        for u, v in spans(l2, h2, a, b, holes):
            x = u
            while x < v - 0.02:
                e = min(v, x + rng.uniform(7, 15))
                if v - e < 2.5:
                    e = v
                if rng.random() < miss:
                    if e - x > 4 and rng.random() < 0.3:  # It holds by one nail.
                        t = rng.uniform(4, 13) * rng.choice((-1, 1))
                        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
                        m = np.eye(4)
                        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, -s, s, c
                        m[:3, 3] = (x if t < 0 else e, 0, a if t < 0 else a)
                        l = min(e - x, 6)
                        if a > 2.5:
                            g.tilt(m).box(mat, *((0, y - 0.3, 0, l, y - 0.12, LAP * 0.9) if t < 0 else (-l, y - 0.3, 0, 0, y - 0.12, LAP * 0.9)))
                    x = e
                    continue
                ta, tb = x, e
                if whole:
                    ta, tb = max(x, lo), min(e, hi)
                    if tb < ta:
                        ta = tb = (ta + tb) / 2
                out, inn = y - 0.27 - rng.uniform(0, 0.05), y - 0.05
                m = old if old and rng.random() < 0.1 else mat
                pts, faces, uv = some.setdefault(m, ([], [], []))
                n = len(pts)
                pts += [(x, out, a), (e, out, a), (tb, inn - 0.04, b), (ta, inn - 0.04, b), (x, inn, a), (e, inn, a)]
                faces += [(n, n + 1, n + 2, n + 3), (n + 4, n + 5, n + 1, n)]
                p, q = rng.uniform(0, 5), (row + int(rng.integers(5))) % 5
                uv += [[(p + x, q), (p + e, q), (p + tb, q + (b - a)), (p + ta, q + (b - a))], [(p + x, q), (p + e, q), (p + e, q + 0.1), (p + x, q + 0.1)]]
                x = e
    for m, (pts, faces, uv) in some.items():
        g.mesh(m, pts, faces, uv)


def batten(f, mat, s0, s1, z0, z1, holes, rng, y=0.0, miss=0.02, clip=None, wide=1.5):
    """Upright boards with a strip over each joint, as in the barns. clip(s): how high it goes there."""
    g = f.ghost()
    n = max(1, round((s1 - s0) / wide))
    w = (s1 - s0) / n
    pts, faces, uv = [], [], []

    def quad(a, b, lo, hi_a, hi_b, d):
        k = len(pts)
        pts.extend([(a, y - d, lo), (b, y - d, lo), (b, y - d, hi_b), (a, y - d, hi_a), (a, y, lo), (b, y, lo), (b, y, hi_b), (a, y, hi_a)])
        faces.extend([(k, k + 1, k + 2, k + 3), (k + 4, k, k + 3, k + 7), (k + 1, k + 5, k + 6, k + 2), (k + 4, k + 5, k + 1, k)])
        q, r = float(rng.integers(5)), rng.uniform(0, 5)
        p = lambda s, z: (r + z, q + (s - a) / w * 1.0)
        uv.extend([[p(a, lo), p(b, lo), p(b, hi_b), p(a, hi_a)], [(r + lo, q), (r + lo, q + 0.1), (r + hi_a, q + 0.1), (r + hi_a, q)], [(r + lo, q), (r + lo, q + 0.1), (r + hi_b, q + 0.1), (r + hi_b, q)],
            [(r, q), (r + 1, q), (r + 1, q + 0.1), (r, q + 0.1)]])

    top = clip or (lambda s: z1)
    for i in range(n):
        a, b = s0 + i * w, s0 + (i + 1) * w
        cuts = sorted({z0, *[v for h in holes if h[0] < b - 0.05 and h[1] > a + 0.05 for v in h[2:4] if z0 < v < z1]})
        cuts.append(1e9)
        gone = rng.random() < miss
        for lo, hi in zip(cuts, cuts[1:]):
            m = (lo + min(hi, z1)) / 2
            if any(h[0] < b - 0.05 and h[1] > a + 0.05 and h[2] < m < h[3] for h in holes) or gone:
                continue
            if min(top(a), top(b)) - lo < 0.05:
                continue
            quad(a + 0.02, b - 0.02, lo, min(hi, top(a)), min(hi, top(b)), 0.12 + rng.uniform(0, 0.04))
            if i and not any(h[0] - 0.1 < a < h[1] + 0.1 and h[2] < m < h[3] for h in holes) and rng.random() > miss * 2:
                quad(a - 0.14, a + 0.14, lo, min(hi, top(a)), min(hi, top(a)), 0.26)
    if faces:
        g.mesh(mat, pts, faces, uv)


def logs(f, mat, s0, s1, z0, z1, holes, rng, y=0.0, r=0.72, over=1.3, inside=True, odd=0):
    """Round logs one over another; their ends go past the corner. odd: half a log higher, for them to cross those of the next wall."""
    g = f.ghost()
    pitch = r * 1.72
    n = int(math.ceil((z1 - z0) / pitch))
    sides = 7
    for i in range(n + 1):
        z = z0 + r * 0.8 + (i - 0.5 * odd) * pitch
        if z > z1 + 0.2:
            break
        cut = spans(s0 - over, s1 + over, z - 0.3, z + 0.3, holes)
        for a, b in cut:
            if a <= s0 - over + 0.01:
                a -= rng.uniform(-0.3, 0.3)
            if b >= s1 + over - 0.01:
                b += rng.uniform(-0.3, 0.3)
            q = r * rng.uniform(0.94, 1.04)
            pts, faces, uv = [], [], []
            v0, u0 = float(rng.integers(5)), rng.uniform(0, 5)
            c0 = y - 0.1
            ring = [2 * math.pi * j / (sides * 2) for j in range(sides * 2)]
            for x in (a, b):
                pts += [(x, c0 + math.cos(t) * q, z + math.sin(t) * q) for t in ring]
            m = len(ring)
            for j in range(m):
                k = (j + 1) % m
                faces.append((j, k, m + k, m + j))
                uv.append([(u0 + a, v0 + j / m), (u0 + a, v0 + (j + 1) / m), (u0 + b, v0 + (j + 1) / m), (u0 + b, v0 + j / m)])
            g.mesh(mat, pts, faces, uv)
            g.mesh("log_end", pts, [tuple(range(m))[::-1], tuple(range(m, 2 * m))])
    f.wall("chink", (s0, y - 0.1), (s1, y - 0.1), z0, z1, 0.5, holes)


# ------------------------------------------------------------------------------- Breaks


def wound(seed, s0, s1, z0, z1, step=1.3, rough=1.4, low=True):
    """A hole with a torn edge, as many narrow ones. low: whether it reaches z0 all along."""
    rng = np.random.default_rng(seed)
    n = max(2, round((s1 - s0) / step))
    out = []
    for i in range(n):
        a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
        t = abs((i + 0.5) / n * 2 - 1)
        arch = (z1 - z0) * 0.42 * t**2.2
        lo = z0 if low else z0 + arch * 0.8 + rng.uniform(0, rough)
        hi = z1 - arch - rng.uniform(0, rough)
        if hi - lo > 0.6:
            out.append((a, b, lo, hi))
    return out


def grown(holes, by):
    return [(a - by, b + by, lo - by, hi + by) for a, b, lo, hi in holes]


def studs(f, holes, s0, s1, z0, z1, rng, y=0.0, mat="stud_old", every=2.6):
    """The skeleton of the wall, that is seen where it is torn."""
    g = f.ghost()
    if not holes:
        return
    a, b = min(h[0] for h in holes) - 1, max(h[1] for h in holes) + 1
    n = round((s1 - s0) / every)
    for i in range(n + 1):
        x = s0 + 0.2 + (s1 - s0 - 0.4) * i / n
        if not a < x < b:
            continue
        here = [h for h in holes if h[0] <= x <= h[1]]
        hi = max((h[3] for h in here), default=z1)
        lo = min((h[2] for h in here), default=z0)
        kind = rng.random()
        if kind < 0.45 or not here:
            g.box(mat, x - 0.17, y - 0.24, lo - 0.5 if lo > z0 + 0.5 else z0, x + 0.17, y + 0.24, hi + 0.5)
        else:
            t = lo + (hi - lo) * rng.uniform(0.2, 0.6)
            if kind < 0.8:
                g.box(mat, x - 0.17, y - 0.24, lo - 0.5 if lo > z0 + 0.5 else z0, x + 0.17, y + 0.24, t)
                g.hexa(mat, [(x - 0.17, y - 0.24, t), (x + 0.17, y - 0.24, t), (x + 0.17, y + 0.24, t), (x - 0.17, y + 0.24, t)], [(x - 0.17, y - 0.24, t + 0.7), (x - 0.02, y - 0.24, t + 0.2), (x - 0.02, y + 0.24, t + 0.3), (x - 0.17, y + 0.24, t + 0.9)])
            g.box(mat, x - 0.17, y - 0.24, hi - (hi - lo) * rng.uniform(0.05, 0.25), x + 0.17, y + 0.24, hi + 0.5)


# ------------------------------------------------------------------------------- Windows and doors


def sash(f, x, z, w, h, state, rng, trim="trim_white", y0=-0.5, y1=0.5, casing=0.55, shutters=None, curtain=None, cols=2, lintel=False, snow=False):
    """A window that slides up, in a hole that is between y0 and y1. state: 0 whole, 1 broken, 2 without glass, 3 boarded, 4 without anything."""
    k = f.to(x, 0, z)
    g = k.ghost()
    a, b = -w / 2, w / 2
    o = y0 - 0.38
    for s in (a, b):  # Its casing, outside and inside
        s0, s1 = (s - casing, s) if s < 0 else (s, s + casing)
        g.box(trim, s0, o, -0.1, s1, y0, h + casing)
        g.box(trim, s0, y1, -0.1, s1, y1 + 0.14, h + casing)
    g.box(trim, a - casing - 0.12, o - 0.08, h, b + casing + 0.12, y0, h + casing + 0.12)
    g.box(trim, a - casing, y1, h, b + casing, y1 + 0.14, h + casing)
    g.box(trim, a - casing - 0.15, o - 0.32, -0.32, b + casing + 0.15, y0 + 0.4, 0)
    g.box(trim, a - casing - 0.1, y1 - 0.4, -0.22, b + casing + 0.1, y1 + 0.42, 0)
    if snow:
        g.box("snow", a - casing - 0.1, o - 0.28, 0, b + casing + 0.1, y0 - 0.05, 0.28, 0.1)
    for s in (a, b):  # The lining of the hole
        s0, s1 = (s, s + 0.16) if s < 0 else (s - 0.16, s)
        g.box(trim, s0, y0, 0, s1, y1, h)
    g.box(trim, a, y0, h - 0.16, b, y1, h)
    g.box(trim, a, y0, 0, b, y1, 0.14)
    if state < 4:
        mid = h * 0.5
        for lo, hi, y in ((0.14, mid + 0.1, 0.08), (mid - 0.1, h - 0.16, -0.14)):
            up = lo
            if y > 0 and state == 2 and rng.random() < 0.5:  # The lower one was left open.
                d = rng.uniform(0.25, 0.75) * mid
                lo, hi = lo + d, hi + d
            for s in (a + 0.16, b - 0.16):
                s0, s1 = (s, s + 0.24) if s < 0 else (s - 0.24, s)
                g.box(trim, s0, y - 0.1, lo, s1, y + 0.1, hi)
            g.box(trim, a + 0.16, y - 0.1, lo, b - 0.16, y + 0.1, lo + 0.26)
            g.box(trim, a + 0.16, y - 0.1, hi - 0.22, b - 0.16, y + 0.1, hi)
            for i in range(1, cols):
                c = a + 0.16 + (w - 0.32) * i / cols
                if state < 2 or rng.random() < 0.6:
                    g.box(trim, c - 0.06, y - 0.07, lo + 0.26, c + 0.06, y + 0.07, hi - 0.22)
            panes = cols
            pw = (w - 0.8) / panes
            for i in range(panes):
                x0, x1, l0, l1 = a + 0.4 + pw * i + 0.02, a + 0.4 + pw * (i + 1) - 0.02, lo + 0.26, hi - 0.22
                if state in (0, 3) or (state == 1 and rng.random() < 0.35):
                    g.box("glass_home", x0, y - 0.03, l0, x1, y + 0.03, l1)
                elif state == 1 or rng.random() < 0.4:
                    for cx, cz, sx, sz in ((x0, l0, 1, 1), (x1, l0, -1, 1), (x1, l1, -1, -1), (x0, l1, 1, -1)):
                        if rng.random() < 0.7:
                            u, v = rng.uniform(0.3, 0.95) * (x1 - x0), rng.uniform(0.2, 0.7) * (l1 - l0)
                            g.prism("glass_home", [(cx, cz), (cx + sx * u, cz), (cx + sx * u * 0.35, cz + sz * v * 0.5), (cx, cz + sz * v)], "y", y - 0.03, y + 0.03)
            del up
    if state in (0, 1, 3):
        k.collide(a, -0.2, 0, b, 0.2, h)
    if state == 3:
        n = max(3, round(h / 1.25))
        for i in range(n):
            if rng.random() < 0.12:
                continue
            t = rng.uniform(-3, 3)
            c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
            m = np.eye(4)
            m[0, 0], m[0, 2], m[2, 0], m[2, 2], m[2, 3] = c, -s, s, c, 0.1 + (h - 1.0) * i / (n - 1)
            e = 0.05 * (i % 2)
            g.tilt(m).box(("ply", "deck_wood", "stud_old")[i % 3], a - casing - rng.uniform(0, 0.5), o - 0.22 - e, 0, b + casing + rng.uniform(0, 0.5), o - 0.02 - e, rng.uniform(0.75, 1.0))
    if shutters:
        sw = w * 0.42
        for s in (-1, 1):
            if rng.random() < 0.12:
                continue
            c = s * (w / 2 + casing + sw / 2 + 0.05)
            t = 0 if rng.random() < 0.75 else rng.uniform(3, 9) * s
            m = np.eye(4)
            co, si = math.cos(math.radians(t)), math.sin(math.radians(t))
            m[0, 0], m[0, 2], m[2, 0], m[2, 2], m[:3, 3] = co, -si, si, co, (c - s * sw / 2, 0, h)
            q = g.tilt(m)
            l, r = (0, sw) if s > 0 else (-sw, 0)
            q.box(shutters, l, o - 0.12, -h, r, y0 - 0.2, 0)
            for i in range(int(h / 0.55)):
                z0 = -h + 0.3 + i * 0.55
                if z0 < -0.6 and abs(z0 + h / 2) > 0.3:
                    q.box(shutters, l + 0.22, o - 0.2, z0, r - 0.22, o - 0.1, z0 + 0.34)
    if curtain and state != 3:
        curtains(k, curtain, w, h, y1, rng)


def curtains(k, mat, w, h, y, rng):
    """Cloth on both sides of a window, from a bar over it. Some of it fell."""
    g = k.ghost()
    top = h + 0.75
    g.rod("iron_old", (-w / 2 - 1.1, y + 0.5, top), (w / 2 + 1.1, y + 0.5, top), 0.07, sides=6)
    for s in (-1, 1):
        g.box("iron_old", s * (w / 2 + 0.9) - 0.06, y, top - 0.08, s * (w / 2 + 0.9) + 0.06, y + 0.5, top + 0.08)
        if rng.random() < 0.18:
            continue
        wide, low = w * rng.uniform(0.26, 0.48), -rng.uniform(0.6, 1.9)
        n, pts = 9, []
        x0 = s * (w / 2 + 0.95)
        for i in range(n + 1):
            x = x0 - s * wide * i / n
            d = 0.16 * (1 if i % 2 else -1)
            e = rng.uniform(0, 0.5) if rng.random() < 0.8 else rng.uniform(0.5, 2.2)
            pts += [(x, y + 0.5 + d * 0.5, top), (x + s * 0.05 * i, y + 0.5 + d, low + e)]
        faces = []
        for i in range(n):
            q = (2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)
            faces += [q, q[::-1]]
        g.mesh(mat, pts, faces)


def leaves(store):
    """The doors of the houses: 5 x 8.6, with their hinge at the origin and their leaf to +x."""
    w, h = 5.0, 8.6

    def body(name, mat, panels, glass=None, knob="brass", thick=0.16):
        p = kit.prop(store, name).ghost()
        holes = [glass] if glass else []
        p.wall(mat, (0.06, 0), (w - 0.06, 0), 0.08, h - 0.05, thick * 2, holes)
        for x0, x1, z0, z1 in panels:
            for s in (-1, 1):
                a, b = sorted((s * thick, s * (thick + 0.07)))
                p.box(mat, x0, a, z0, x1, b, z1, 0.06)
        if glass:
            p.box("glass_home", glass[0], -0.04, glass[2], glass[1], 0.04, glass[3])
            c = (glass[0] + glass[1]) / 2
            p.box(mat, c - 0.07, -thick, glass[2], c + 0.07, thick, glass[3])
            m = (glass[2] + glass[3]) / 2
            p.box(mat, glass[0], -thick, m - 0.07, glass[1], thick, m + 0.07)
        for s in (-1, 1):
            p.rod(knob, (w - 0.6, s * thick, 3.95), (w - 0.6, s * (thick + 0.32), 3.95), 0.1, sides=6)
            p.ball(knob, w - 0.6, s * (thick + 0.36), 3.95, 0.2, 8, 5)
            a, b = sorted((s * thick, s * (thick + 0.04)))
            p.box(knob, w - 0.75, a, 3.5, w - 0.45, b, 4.3)
        for z in (1.2, 4.2, 7.2):
            p.rod("iron_old", (0.05, 0.18, z), (0.05, 0.18, z + 0.6), 0.09, sides=6)
        p.solid = True
        p.collide(0.06, -thick, 0.08, w - 0.06, thick, h - 0.05)

    two = [(0.6, 2.3, 0.6, 3.2), (2.7, 4.4, 0.6, 3.2)]
    six = two + [(0.6, 2.3, 3.8, 6.2), (2.7, 4.4, 3.8, 6.2), (0.6, 2.3, 6.7, 8.0), (2.7, 4.4, 6.7, 8.0)]
    for i, m in enumerate(("trim_red", "trim_green", "trim_blue", "cab_wood", "trim_white")):
        body(f"DoorHome{i}", m, two, (0.8, 4.2, 4.4, 7.8))
    body("DoorRoom0", "trim_white", six)
    body("DoorRoom1", "cab_wood", six)
    body("DoorRoom2", "lap_brown", [(0.4, 4.6, 1.0, 1.7), (0.4, 4.6, 6.6, 7.3)], knob="iron_old")
    body("DoorBurnt", "lap_burnt", [(0.4, 4.6, 1.0, 1.7), (0.4, 4.6, 6.6, 7.3)], knob="rusty_dark")
    body("DoorShop0", "trim_green", [(0.6, 4.4, 0.6, 2.4)], (0.7, 4.3, 3.0, 7.9))
    body("DoorShop1", "trim_dark", [(0.6, 4.4, 0.6, 2.4)], (0.7, 4.3, 3.0, 7.9))
    p = kit.prop(store, "DoorScreen").ghost()  # Light, of wood and mesh.
    for a, b, c, d in ((0.05, 0.1, 0.5, 8.5), (4.5, 0.1, 4.95, 8.5), (0.5, 0.1, 4.5, 0.9), (0.5, 3.6, 4.5, 4.0), (0.5, 8.0, 4.5, 8.5)):
        p.box("trim_white", a, -0.08, b, c, 0.08, d)
    p.box("mesh", 0.5, -0.02, 0.9, 4.5, 0.02, 3.6)
    p = kit.prop(store, "DoorBarn").ghost()  # 7 x 11, of boards with a cross; its hinge is at the origin too.
    for i in range(5):
        p.box("lap_barn", 0.05 + i * 1.4, -0.12, 0.1, 1.4 + i * 1.4, 0.1, 11)
    for s in (-1, 1):
        a, b = sorted((s * 0.12, s * 0.26))
        for z in (0.4, 5.1, 9.9):
            p.box("trim_white", 0.1, a, z, 6.95, b, z + 0.8)
        p.beam("trim_white", (0.4, s * 0.19, 1.2), (6.6, s * 0.19, 5.2), 0.12, 0.7)
        p.beam("trim_white", (6.6, s * 0.19, 5.8), (0.4, s * 0.19, 10), 0.12, 0.7)
    for z in (0.7, 10.2):
        p.box("iron_old", 0, -0.32, z, 2.6, -0.26, z + 0.3)
    p.solid = True
    p.collide(0.05, -0.15, 0.1, 7, 0.15, 11)


def doorway(f, x, w, h, leaf, swing, trim="trim_white", y0=-0.5, y1=0.5, both=False, casing=0.55, z=0.0, out=True):
    """The casing of a door hole, its lining and its leaf. Its room is at +y, and the leaf opens there."""
    k = f.to(x, 0, z)
    g = k.ghost()
    a, b = -w / 2, w / 2
    for y, d in ((y0, -0.36 if out else -0.13), (y1, 0.13)):
        for s0, s1 in ((a - casing, a), (b, b + casing)):
            g.box(trim, s0, y, 0, s1, y + d, h + casing)
        g.box(trim, a - casing - 0.1, y, h, b + casing + 0.1, y + d * 1.2, h + casing + 0.1)
    for s0, s1 in ((a, a + 0.2), (b - 0.2, b)):
        g.box(trim, s0, y0, 0, s1, y1, h)
    g.box(trim, a, y0, h - 0.2, b, y1, h)
    if leaf is None:
        return
    inner = w - 0.4
    n = 2 if both else 1
    size = {"DoorBarn": 7.0}.get(leaf, 5.0)
    s = inner / n / size
    tall = {"DoorBarn": 11.0}.get(leaf, 8.6) * s
    for i in range(n):
        left = i == 0
        k.put(leaf, -inner / 2 if left else inner / 2, 0.0, 0.03, swing if left else 180 - swing, 1 if abs(s - 1) < 0.02 else s, tag="door")
        k.mark("Door", -inner / 2 if left else inner / 2, 0, 0, 0 if left else 180, width=inner / n, height=min(tall, h - 0.2))


# ------------------------------------------------------------------------------- Roofs


def slope_frame(k, x0, y, z, rise, run):
    """A frame on a slope that goes up to +y from the point x0, y, z: x along it, y up, z out of it. And how long it is."""
    long = math.hypot(rise, run)
    c, s = run / long, rise / long
    m = np.eye(4)
    m[1:3, 1:3] = [[c, -s], [s, c]]
    m[:3, 3] = (x0, y, z)
    return k.tilt(m), long


def torn(seed, u0, v0, u1, v1, step=1.4, rough=1.2):
    """A torn hole of a slope, by rows: (from u, from v, to u, to v)."""
    rng = np.random.default_rng(seed)
    n = max(2, round((v1 - v0) / step))
    out = []
    for i in range(n):
        a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n
        t = abs((i + 0.5) / n * 2 - 1)
        d = (u1 - u0) * 0.3 * t**2
        out.append((u0 + d + rng.uniform(-rough, rough), a, u1 - d + rng.uniform(-rough, rough), b))
    return out


def left(u0, u1, v0, v1, holes):
    return spans(u0, u1, v0, v1, [(h[0], h[2], h[1], h[3]) for h in holes])


def slope(t, u0, u1, v0, v1, rng, kind="shingle", mat="shingle", holes=(), bare=(), miss=0.03, clip=None, deck="deck_wood", rafters=4.0, solid=True, snow=0.0, frame="stud_old"):
    """One side of a roof in its frame. holes: where nothing is left but some rafters. bare: where only the boards are. clip(v): from where to where it goes at that height."""
    g = t.ghost()
    clip = clip or (lambda v: (u0, u1))
    # Rafters
    n = max(1, round((u1 - u0) / rafters))
    for i in range(n + 1):
        u = u0 + 0.3 + (u1 - u0 - 0.6) * i / n
        top = v1
        for q in np.linspace(v1, v0, 25):
            if clip(q)[0] <= u <= clip(q)[1]:
                top = q
                break
        else:
            continue
        here = [h for h in holes if h[0] < u < h[2]]
        if here and rng.random() < 0.5:
            lo, hi = min(h[1] for h in here), max(h[3] for h in here)
            m = lo + (hi - lo) * rng.uniform(0.05, 0.5)
            g.box(frame, u - 0.18, v0 + 0.1, -1.0, u + 0.18, m, -0.3)
            if hi + 0.5 < top:
                g.box(frame, u - 0.18, hi - rng.uniform(0, 1.5), -1.0, u + 0.18, top, -0.3)
        elif top - v0 > 1:
            g.box(frame, u - 0.18, v0 + 0.1, -1.0, u + 0.18, top, -0.3)
    # The boards under the roof
    rows = max(1, round((v1 - v0) / 1.4))
    for i in range(rows):
        a, b = v0 + (v1 - v0) * i / rows, v0 + (v1 - v0) * (i + 1) / rows
        la, lb = clip(a), clip(b)
        for p, q in left(la[0], la[1], a, b, holes):
            p2, q2 = max(p, lb[0]), min(q, lb[1])
            if q2 <= p2:
                p2 = q2 = (p + q) / 2
            g.hexa(deck, [(p, a + 0.02, -0.3), (q, a + 0.02, -0.3), (q2, b, -0.3), (p2, b, -0.3)], [(p, a + 0.02, 0), (q, a + 0.02, 0), (q2, b, 0), (p2, b, 0)])
    if solid:
        rows = max(1, round((v1 - v0) / 5)) if clip(v1) != clip(v0) or holes else 1
        for i in range(rows):
            a, b = v0 + (v1 - v0) * i / rows, v0 + (v1 - v0) * (i + 1) / rows
            c = clip((a + b) / 2)
            mid = [(h[0], min(a, h[1]) if h[1] < (a + b) / 2 < h[3] else 9e9, h[2], b) for h in holes if h[1] < (a + b) / 2 < h[3]]
            for p, q in left(c[0], c[1], a, b, mid):
                t.collide(p, a, -0.35, q, b, 0.15)
    # What covers it
    if kind == "sheet":
        w = 3.0
        m = max(1, round((u1 - u0) / w))
        for i in range(m):
            a, b = u0 + (u1 - u0) * i / m, u0 + (u1 - u0) * (i + 1) / m
            c = (a + b) / 2
            tops = [v for v in np.linspace(v1, v0, 25) if clip(v)[0] <= c <= clip(v)[1]]
            if not tops:
                continue
            cuts = sorted([(h[1], h[3]) for h in [*holes, *bare] if h[0] < c < h[2]])
            at, runs = v0 - 0.25, []
            for lo, hi in cuts:
                if lo > at + 0.5:
                    runs.append((at, lo + rng.uniform(-0.6, 0.6)))
                at = max(at, hi)
            if tops[0] > at + 0.5:
                runs.append((at, tops[0]))
            for a0, b0 in runs:
                if rng.random() < miss and b0 - a0 > 2:
                    continue
                lift = rng.uniform(0.15, 0.7) if rng.random() < 0.1 else 0
                e = 0.05 * (i % 2)
                g.wavy(mat, a - 0.12, b + 0.12, a0, b0, lambda x, e=e, lift=lift: 0.14 + e + lift, 0.8, 0.2, 0.05, rise=-lift)
    else:
        pitch = {"tile": 1.4, "shake": 1.5}.get(kind, 1.2)
        rows = max(1, round((v1 - v0) / pitch))
        pts, faces, uv = [], [], []
        for i in range(rows):
            a, b = v0 - (0.2 if i == 0 else 0) + (v1 - v0) * i / rows, v0 + (v1 - v0) * (i + 1) / rows
            la, lb = clip(a), clip(b)
            for p, q in left(la[0], la[1], a, b, [*holes, *bare]):
                x = p
                while x < q - 0.02:
                    e = min(q, x + (rng.uniform(1.6, 2.6) if kind == "shake" else rng.uniform(2.6, 4.2)))
                    if q - e < 1:
                        e = q
                    if rng.random() < miss:
                        x = e
                        continue
                    h = {"tile": 0.42, "shake": 0.34}.get(kind, 0.26) + rng.uniform(-0.05, 0.06)
                    x2, e2 = min(max(x, lb[0]), lb[1]), max(min(e, lb[1]), lb[0])
                    if e2 < x2:
                        x2 = e2 = (x2 + e2) / 2
                    n = len(pts)
                    over = b + 0.12 if i < rows - 1 else b
                    pts += [(x, a, h), (e, a, h), (e2, over, 0.08), (x2, over, 0.08), (x, a, 0), (e, a, 0)]
                    faces += [(n, n + 1, n + 2, n + 3), (n + 4, n + 5, n + 1, n), (n + 4, n, n + 3), (n + 5, n + 2, n + 1)]
                    s, r = (rng.uniform(0, 9), rng.uniform(0, 9)) if kind != "tile" else (0, 0)
                    f = lambda c, d: (s + c, r + d)
                    uv += [[f(x, a), f(e, a), f(e2, b), f(x2, b)], [f(x, a), f(e, a), f(e, a + h), f(x, a + h)], [f(x, a), f(x, a + h), f(x2, b)], [f(e, a), f(e2, b), f(e, a + h)]]
                    x = e
        if faces:
            g.mesh(mat, pts, faces, uv)
    if snow:
        noise, other = shapes.Noise(int(rng.integers(999)), (13, 0.7), (5, 0.4)), shapes.Noise(int(rng.integers(999)), (9, 0.6), (4, 0.4))

        def deep(x, y):
            c = clip(y)
            edge = min(x - c[0], c[1] - x, (y - v0) * 1.6 + 0.4, 9)
            for h in [*holes]:
                far = max(h[0] - x, x - h[2], h[1] - y, y - h[3])
                edge = min(edge, far)
            v = 0.55 + 0.45 * noise(x + 200) + 0.45 * other(y + 200)
            return max(0, min(v * 1.5, edge * 0.9)) * snow

        top = clip(v1)
        wide = clip(v0)
        shapes.heap(t, "snow", (wide[0], v0 - 0.2, wide[1], v1 + (0.3 if top[1] - top[0] > 1 else 0)), lambda x, y: deep(x, y) + (0.3 if deep(x, y) > 0 else 0), 2.0, int(rng.integers(999)), 0.06, 0.0)
