"""The two cooling towers, one with steam and the other broken, and the striped stack of the ventilation."""

import math

import numpy as np

import base  # noqa: F401
import kit
import parts
import plan
import shapes

PROFILE = [(125, 24), (112, 60), (98, 110), (86, 165), (79, 215), (77, 245), (79, 280), (84, 320)]
TOP, FOOT = 320, 24
LEGS = 44
_z = np.array([z for _, z in PROFILE], float)
_r = np.array([r for r, _ in PROFILE], float)
_fit = np.polyfit(_z, _r, 4)  # So that no corner of the profile is seen.


def radius(z):
    return float(np.polyval(_fit, z))


def thick(z):
    return 3.2 - 1.6 * min(1, (z - FOOT) / 120)


def skin(x, y):
    return lambda a, z, side: (x + math.cos(a) * (radius(z) - side * thick(z)), y + math.sin(a) * (radius(z) - side * thick(z)), z)


def basin(k, x, y, water="water", wrecked=False):
    """The pool under the shell, its wall, and the legs that hold everything."""
    g = k.ghost()
    r = radius(FOOT)
    n = 88
    shapes.ring(k, "stained", x, y, r + 7, r + 9.5, 0, 3.4, n)
    shapes.ring(g, "coping", x, y, r + 6.8, r + 9.8, 3.4, 3.9, n)
    for i in range(44):  # Its collision, with four ways in where the steps are.
        a = 360 * (i + 0.5) / 44
        if min(abs((a - q + 180) % 360 - 180) for q in (0, 90, 180, 270)) < 5:
            continue
        w = (r + 9.5) * math.pi / 44
        k.to(x, y, 0, a).collide(r + 7, -w, 0, r + 9.5, w, 3.9)
    # The floor of the pool is that of the yard: the water does not cover a knee.
    shapes.disc(k, "smooth_burnt" if wrecked else "smooth", x, y, r + 7, 0.1, sides=n)
    shapes.disc(k, water, x, y, r + 6.9, 1.1, sides=n)
    for q in range(4):  # Steps over the wall of the pool.
        s = k.to(x, y, 0, q * 90)
        for sign in (-1, 1):
            for i in range(4):
                a, b = r + 8.2 + sign * (1.4 + i * 1.5), r + 8.2 + sign * (2.9 + i * 1.5)
                s.box("grate", min(a, b), -3.5, 0 if i == 3 else 2.7 - i, max(a, b), 3.5, 3.9 - i * 1.0)
        s.box("plate", r + 6.6, -3.5, 3.9, r + 9.9, 3.5, 4.1)
        for e in (-3.4, 3.4):
            parts.rail(s, [(r + 6.7, e), (r + 9.8, e)], 4.1, 3.2, bars=2, solid=False)
    legs = []
    for i in range(LEGS):
        a = 2 * math.pi * i / LEGS
        b = a + math.pi / LEGS
        low = (x + math.cos(b) * (r + 4.5), y + math.sin(b) * (r + 4.5))
        for t in (a, a + 2 * math.pi / LEGS):
            legs.append((low, (x + math.cos(t) * (r - 1.6), y + math.sin(t) * (r - 1.6))))
        k.to(*low, 0, math.degrees(b)).block("stained", 0, 0, 0, 5, 5, 3.2, 0.3)
    return legs


def leg(k, mat, low, high, cut=1.0):
    p, q = np.array([*low, 3.0]), np.array([*high, FOOT + 1.2])
    k.ghost().rod(mat, p, p + (q - p) * cut, 1.25, 1.1, 8)
    m = p + (q - p) * cut / 2
    k.collide(m[0] - 1.2, m[1] - 1.2, 0, m[0] + 1.2, m[1] + 1.2, 3 + (FOOT - 2) * cut)


def shell_collision(k, x, y, top):
    """Boxes along the skin: what a shot from the ground can hit is close, and what is over it is not."""
    n = 40
    for i in range(n):
        a = 360 * (i + 0.5) / n
        q = k.to(x, y, 0, a)
        limit = top(math.radians(a))
        for z0, z1 in ((FOOT, 62), (62, 120), (120, 215), (215, TOP)):
            z1 = min(z1, limit)
            if z1 - z0 < 3:
                continue
            r0, r1 = radius(z0), radius(z1)
            tilt = math.atan2(r1 - r0, z1 - z0)
            long = math.hypot(r1 - r0, z1 - z0)
            c, s = math.cos(tilt), math.sin(tilt)
            m = np.eye(4)
            m[:3, 0], m[:3, 2], m[:3, 3] = (c, 0, -s), (s, 0, c), (r0, 0, z0)
            w = max(r0, r1) * math.pi / n + 0.2
            q.collide(-2.4, -w, 0, 0, w, long, m)


def whole(k):
    _, _, x, y, *_ = plan.BUILDINGS["tower1"]
    k = k.of("Chimenea 1")
    g = k.ghost()
    for low, high in basin(k, x, y):
        leg(k, "stained", low, high)
    n = 96
    point = skin(x, y)
    zs = [FOOT, 62, 108, 160, 214, 268, TOP]
    for i in range(8):  # In sectors: far ones can be left out by the game.
        ss = np.linspace(2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8, n // 8 + 1)
        for a, b in zip(zs, zs[1:]):
            m = len(ss)
            shapes.sheet(g, "tower", "tower_in", "stained", point, ss, np.full(m, a), np.full(m, b), 4, 100, (False, False), "coping")
    shell_collision(k, x, y, lambda a: TOP)
    # Ring at the foot and at the mouth, with its walkway.
    r = radius(FOOT)
    shapes.ring(g, "stained", x, y, r - 4, r + 1.3, FOOT - 1.6, FOOT + 1.4, n)
    r = radius(TOP)
    shapes.ring(g, "coping", x, y, r - 2.4, r + 1.2, TOP - 0.2, TOP + 1.2, n)
    shapes.ring(k, "grate", x, y, r + 1.1, r + 5.6, TOP - 3.2, TOP - 2.8, 60, solid=True)
    shapes.round_rail(k, x, y, r + 5.3, TOP - 2.8, every=11)
    for i in range(30):
        a = 2 * math.pi * i / 30
        c, s = math.cos(a), math.sin(a)
        g.beam("steel", (x + c * (r + 5.2), y + s * (r + 5.2), TOP - 3.3), (x + c * (r + 0.4), y + s * (r + 0.4), TOP - 8), 0.4)
    for z in (62, 108, 160, 214, 268):  # Joints of the lifts.
        shapes.ring(g, "stained", x, y, radius(z) - 0.2, radius(z) + 0.35, z - 0.5, z + 0.5, n)
    streaks(g, x, y, lambda a: TOP - 1, 70, 5)
    for z in (108, 214):  # Lights for the aircraft.
        for i in range(8):
            a = 2 * math.pi * (i + 0.5) / 8
            q = radius(z)
            g.box("steel_dark", *(np.array([x + math.cos(a) * (q + 0.6), y + math.sin(a) * (q + 0.6), z]) - 0.7), *(np.array([x + math.cos(a) * (q + 0.6), y + math.sin(a) * (q + 0.6), z]) + 0.7))
            g.ball("glow_red", x + math.cos(a) * (q + 1.5), y + math.sin(a) * (q + 1.5), z + 0.9, 0.8, 8, 5)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        g.ball("glow_red", x + math.cos(a) * (r + 5.3), y + math.sin(a) * (r + 5.3), TOP + 1.4, 0.9, 8, 5)
        k.light(x + math.cos(a) * (r + 7), y + math.sin(a) * (r + 7), TOP + 1.4, (1, 0.2, 0.12), 1.6, 40)
    climb(k, x, y, -68)
    inside(k, x, y)
    k.mark("Steam", x, y, TOP - 30, 0, radius=float(radius(TOP) - 12), height=260.0)


def streaks(g, x, y, top, n, seed, mat="grime", long=(30, 150)):
    """What the rain has brought down the shell."""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        z1 = top(a) - rng.uniform(0, 1.5)
        z0 = max(FOOT + 2, z1 - rng.uniform(*long))
        if z1 - z0 < 8:
            continue
        w = rng.uniform(0.8, 3.6)
        for f, off in ((1, 0.1), (0.55, 0.16)):
            zs = np.linspace(z0 + (z1 - z0) * (1 - f), z1, 6)
            pts = []
            for i, z in enumerate(zs):
                h = w * f * (0.25 + 0.75 * i / 5) / radius(z) / 2
                pts += [(x + math.cos(a + t) * (radius(z) + off), y + math.sin(a + t) * (radius(z) + off), z) for t in (-h, h)]
            g.mesh(mat, pts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(5)])


def climb(k, x, y, angle, top=TOP, rests=8):
    """The caged ladder that goes up the shell, with places to rest. It follows the curve, so it is made of short flights."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    zs = np.linspace(4, top - 3, rests + 1)
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        out = max(radius(max(a, FOOT)), radius(b)) + 3.4
        q = k.to(x, y, 0, angle)
        side = 2.6 if i % 2 else -2.6
        parts.ladder(q, out, side, a, b, -90 + 180, cage=True)
        r = radius(b)
        q.box("grate", r - 0.4, -5.2, b - 0.4, out + 3.2, 5.2, b, solid=True) if i == rests - 1 else parts.plate(q, "grate", r - 0.4, -5.2, out + 3.2, 5.2, b - 0.4, b, [(out - 0.6, side - 1.7, out + 3.0, side + 1.7)])
        parts.rail(q, [(out + 3.1, -5.1), (out + 3.1, 5.1)], b, 3.4, bars=2)
        for e in (-5.1, 5.1):
            parts.rail(q, [(r + 0.6, e), (out + 3.1, e)], b, 3.4, bars=2)
            q.ghost().beam("steel", (out + 2.6, e * 0.9, b - 0.4), (radius(b - 6) - 0.3, e * 0.9, b - 6), 0.4)


def inside(k, x, y):
    """What makes the rain of a cooling tower: the grid of the sprays on its columns, the riser and the drift slats."""
    k = k.of("Chimenea 1 interior")
    g = k.ghost()
    r = radius(34) - 6
    step = 25
    for i in range(-5, 6):
        for j in range(-5, 6):
            u, v = i * step, j * step
            d = math.hypot(u, v)
            if d < r - 4 and (i or j):
                k.block("stained", x + u, y + v, 0, 2.2, 2.2, 33)
        u = i * step
        half = math.sqrt(max(0, r * r - u * u))
        if half > 10:
            g.box("stained", x + u - 1.1, y - half, 33, x + u + 1.1, y + half, 35.4)
            g.box("stained", x - half, y + u - 0.9, 33.4, x + half, y + u + 0.9, 35.0)
    for j in np.arange(-r + 6, r - 4, 6.0):  # Pipes of the sprays.
        half = math.sqrt(max(0, r * r - j * j)) - 2
        if abs(j % step) < 1.5:
            continue
        g.rod("pipe_white", (x - half, y + j, 35.75), (x + half, y + j, 35.75), 0.42, sides=6)
    for i in range(-5, 6):  # What holds the slats, on posts over the columns.
        half = math.sqrt(max(0, r * r - (i * step) ** 2))
        if half < 1:
            continue
        g.box("stained", x + i * step - 0.4, y - half, 37.3, x + i * step + 0.4, y + half, 38.05)
        for j in range(-5, 6):
            if abs(j * step) < half - 4 and (i or j):
                g.box("stained", x + i * step - 0.4, y + j * step - 0.4, 35.3, x + i * step + 0.4, y + j * step + 0.4, 37.4)
    for j in np.arange(-r + 4, r, 3.0):  # Slats
        half = math.sqrt(max(0, r * r - j * j))
        g.hexa("plastic_dark", [(x - half, y + j, 38), (x + half, y + j, 38), (x + half, y + j + 0.2, 38), (x - half, y + j + 0.2, 38)], [(x - half, y + j + 1.6, 40), (x + half, y + j + 1.6, 40), (x + half, y + j + 1.8, 40), (x - half, y + j + 1.8, 40)])
    k.drum("pipe_white", x, y, 0, 5.4, 36, 28)
    for z in (3, 14, 25, 34):
        g.rod("steel", (x, y, z), (x, y, z + 0.8), 5.9, sides=28)


# ------------------------------------------------------------------------------- The other one

SOUTH = -90.0  # Degrees. Reactor 2 is there.
_edge = shapes.Noise(21, (46, 13), (15, 8), (6, 4.5), (2.6, 1.8), around=2 * math.pi * 100)


def left(a):
    """Up to where the shell of the second tower stands: the side that looks to the reactor is almost gone."""
    d = abs((math.degrees(a) - SOUTH + 180) % 360 - 180) / 180  # 0 at the south, 1 at the north.
    t = min(1, max(0, (d - 0.10) / 0.62))
    return max(FOOT - 20, 14 + 168 * t * t * (3 - 2 * t) + _edge(a * 100) * (0.45 + 0.75 * t))


def wreck(k):
    _, _, x, y, *_ = plan.BUILDINGS["tower2"]
    k = k.of("Chimenea 2")
    g = k.ghost()
    rng = np.random.default_rng(12)
    point = skin(x, y)
    for low, high in basin(k, x, y, "sludge", True):
        a = math.atan2(high[1] - y, high[0] - x)
        stands = left(a) > FOOT + 6
        if stands or rng.random() < 0.6:
            leg(k, "stained_dark", low, high, 1.0 if stands else rng.uniform(0.2, 0.75))
    n = 384
    aa = np.linspace(0, 2 * math.pi, n + 1)
    tops = np.array([left(a) for a in aa])
    i = 0
    while i < n:
        if tops[i] < FOOT + 3 or tops[i + 1] < FOOT + 3:
            i += 1
            continue
        j = i
        while j < n and tops[j + 1] >= FOOT + 3 and j - i < 48:
            j += 1
        zs = [FOOT, 62, 104, 400]
        ss, tt = aa[i : j + 1], tops[i : j + 1]
        closed = (tops[i - 1] < FOOT + 3 if i else False, j < n and tops[(j + 1) % n] < FOOT + 3)
        for a, b in zip(zs, zs[1:]):
            keep = tt > a + 0.5
            u = 0
            while u < len(ss) - 1:
                if not (keep[u] and keep[u + 1]):
                    u += 1
                    continue
                v = u
                while v < len(ss) - 1 and keep[v + 1]:
                    v += 1
                e = np.minimum(tt[u : v + 1], b)
                ends = (closed[0] if u == 0 else True, closed[1] if v == len(ss) - 1 else True)
                shapes.sheet(g, "tower_burnt" if a > 100 else "tower", "tower_in", "broken_dark", point, ss[u : v + 1], np.full(v - u + 1, a), e, max(1, round((e.max() - a) / 14)), 100, ends)
                u = v
        i = j
    for i in range(0, n, 2):  # Bars out of the edge.
        if tops[i] > FOOT + 3 and rng.random() < 0.8:
            p, q = np.array(point(aa[i], tops[i], 0)), np.array(point(aa[i], tops[i], 1))
            shapes.bar(g, rng, p, q, long=(2, 7), r=0.16)
    shell_collision(k, x, y, left)
    for i in range(96):
        a, b = 2 * math.pi * i / 96, 2 * math.pi * (i + 1) / 96
        if min(left(a), left(b)) > FOOT + 8:
            shapes.ring(g, "stained_dark", x, y, radius(FOOT) - 4, radius(FOOT) + 1.3, FOOT - 1.6, FOOT + 1.4, 96, math.degrees(a), 3.75)
    streaks(g, x, y, left, 46, 9, "soot", (12, 60))
    # What is left of the grid inside.
    m = k.of("Chimenea 2 interior")
    for i in range(-4, 5):
        for j in range(-4, 5):
            u, v = i * 25, j * 25
            if math.hypot(u, v) < 104 and rng.random() < 0.72:
                h = 33 if v > 10 and rng.random() < 0.7 else rng.uniform(5, 24)
                m.block("stained_dark", x + u, y + v, 0, 2.2, 2.2, h)
                if h < 33:
                    for _ in range(3):
                        shapes.bar(m.ghost(), rng, (x + u - 0.7, y + v - 0.7, h), (x + u + 0.7, y + v + 0.7, h), long=(1, 3))
                elif j < 4 and rng.random() < 0.8:
                    m.ghost().box("stained_dark", x + u - 1.1, y + v, 33, x + u + 1.1, y + v + (25 if rng.random() < 0.6 else 13), 35.4)
    # Its pieces, on the ground: around it, more towards the reactor, and inside.
    f = k.of("Escombros chimenea 2")
    for u, v, a, wide, tall, lean, spin in (
        (-374, 326, 262, 0.34, 46, 71, 8), (-302, 306, 284, 0.42, 56, 78, -14), (-238, 344, 312, 0.3, 40, 66, 20), (-420, 352, 236, 0.26, 34, 62, -24),
        (-338, 356, 268, 0.22, 30, 48, 30), (-280, 384, 300, 0.25, 36, 57, -10), (-398, 410, 230, 0.24, 34, 74, 40), (-300, 452, 290, 0.3, 40, 82, 60),
        (-226, 402, 330, 0.2, 26, 80, 12), (-352, 278, 270, 0.2, 24, 84, 50), (-266, 268, 280, 0.16, 20, 80, 85),
    ):
        shard(f, u, v, a, wide, tall, lean, spin, rng)


def shard(k, x, y, angle, wide, tall, lean, spin, rng, mats=("tower", "tower_in"), r=92.0, t=1.9):
    """A piece of the shell, curved as it was, that lies on the ground. lean: 0 upright, 90 flat on its outer side."""
    n = max(6, int(wide * r / 2.4))
    ss = np.linspace(-wide / 2, wide / 2, n + 1)
    seed = int(abs(x * 3 + y))
    up, down = shapes.Noise(seed, (13, 6), (5, 3), (2.4, 1.3)), shapes.Noise(seed + 1, (13, 5), (5, 3), (2.4, 1.3))
    taper = 1 - np.abs(np.linspace(-1, 1, n + 1)) ** 3 * 0.75
    low = np.array([-tall / 2 * q + down(s * r) for s, q in zip(ss, taper)])
    high = np.array([tall / 2 * q + up(s * r) for s, q in zip(ss, taper)])
    high = np.maximum(high, low + 2)
    point = lambda a, z, side: ((r - side * t) * math.cos(a) - r, (r - side * t) * math.sin(a), z)
    e = math.radians(lean)
    c, s = math.cos(e), math.sin(e)
    m = np.eye(4)
    m[:3, 0], m[:3, 2] = (c, 0, s), (-s, 0, c)  # It falls on its inner side, -x: it stands on its edges, as an arch.
    m = kit.turn(angle) @ m
    turn = np.eye(4)
    q = math.radians(spin)
    turn[1:3, 1:3] = [[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]]  # In its own plane.
    m = m @ turn
    corners = np.array([point(a, z, side) for a, l, h in zip(ss, low, high) for z in (l, h) for side in (0, 1)]) @ m[:3, :3].T
    m[:3, 3] = (x, y, -corners[:, 2].min() - 0.3 * tall * abs(math.cos(e)) - 1.2)
    f = k.tilt(m)
    shapes.sheet(f.ghost(), mats[0], mats[1], "broken", point, ss, low, high, max(1, round(tall / 12)), r)
    for i in range(n):
        for z, u in ((high[i], 1), (low[i], -1)):
            if rng.random() < 0.45:
                shapes.bar(f.ghost(), rng, point(ss[i], z, 0), point(ss[i], z, 1), (0, 0, u), (1, 4), 0.13)
    for i in range(26):  # What broke off when it fell.
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(0.3, 0.75) * max(wide * r, tall)
        shapes.chunk(k, rng, "broken" if rng.random() < 0.7 else "tower", x + math.cos(a) * d, y + math.sin(a) * d, 0, 0.6 + 4.5 * rng.random() ** 2.5, False)
    m = max(2, round(wide * r / 9))
    for i in range(m):
        a, b = -wide / 2 + wide * i / m, -wide / 2 + wide * (i + 1) / m
        inn = (ss >= a - 1e-6) & (ss <= b + 1e-6)
        q = math.degrees((a + b) / 2)
        f.to(-r, 0, 0, q).collide(r - t, -r * (b - a) / 2, float(low[inn].mean()), r, r * (b - a) / 2, float(high[inn].mean()))


# ------------------------------------------------------------------------------- The stack


def stack(k):
    """As that of Chernobyl: a striped pipe inside a frame of steel, with walkways."""
    _, _, x, y, _, _, high, _ = plan.BUILDINGS["stack"]
    k = k.of("Torre de ventilación").to(x, y)
    g = k.ghost()
    k.box("stained", -13, -13, 0, 13, 13, 5, 0.3)
    k.box("cement", -8.6, -8.6, 5, 8.6, 8.6, 12, 0.3)
    g.box("coping", -9, -9, 12, 9, 9, 12.8)
    n = 12
    for i in range(n):
        z0, z1 = 12 + (high - 12) * i / n, 12 + (high - 12) * (i + 1) / n
        r = lambda z: 7.2 - 1.9 * (z - 12) / (high - 12)
        last = i == n - 1
        g.lathe("stripe_red" if (n - i) % 2 else "stripe_white", 0, 0, [(r(z0), z0), (r(z1), z1)] + ([(r(z1) - 0.5, z1), (r(z1) - 0.5, z1 - 14)] if last else []), 28)
        g.lathe("steel", 0, 0, [(r(z1) + 0.05, z1 - 0.5), (r(z1) + 0.45, z1 - 0.4), (r(z1) + 0.45, z1 + 0.1), (r(z1), z1 + 0.2)], 28)
    k.collide(-5.6, -5.6, 12, 5.6, 5.6, high)
    g.rod("burnt_dark", (0, 0, high - 14), (0, 0, high - 13.9), 5, sides=20)
    shapes.lattice(k.to(0, 0, 5), 11.6, 7.2, 0, 205, 10, ("steel_red", "steel_white"), 0.95, 0.5)
    for z in (87, 169, 210):
        half = 11.6 - 4.4 * (z - 5) / 205 + 2.4
        parts.plate(k, "grate", -half, -half, half, half, z - 0.5, z, [(-6.9, -6.9, 6.9, 6.9), (half - 2.9, -1.7, half - 0.2, 1.7)])
        parts.rail(k, [(-half, -half), (half, -half), (half, half), (-half, half), (-half, -half)], z, 3.6, bars=2, every=8)
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            g.ball("glow_red", sx * half, sy * half, z + 4.1, 0.7, 8, 5)
        k.light(half + 3, 0, z + 5, (1, 0.2, 0.12), 1.4, 36)
    for a, b, half in ((5, 87, 13), (87, 169, 12.2), (169, 210, 10.6)):
        q = 11.6 - 4.4 * (b - 5) / 205 + 2.4 - 1.5
        parts.ladder(k, q, 0, a, b, 90, cage=True)
    for i in range(3):
        g.ball("glow_red", math.cos(i * 2.1) * 6, math.sin(i * 2.1) * 6, high + 0.8, 0.8, 8, 5)
    for i in range(4):  # Lightning rods
        a = i * math.pi / 2 + 0.6
        g.rod("steel_light", (math.cos(a) * 5.2, math.sin(a) * 5.2, high - 4), (math.cos(a) * 5.2, math.sin(a) * 5.2, high + 7), 0.14, 0.05, 5)
    shapes.plaque(k, 0, -8.6, 8.4, 0, 2.4)


def build(k):
    whole(k)
    wreck(k)
    stack(k)
