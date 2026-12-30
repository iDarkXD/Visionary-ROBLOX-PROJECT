"""What the fronts have over their walls: cornices, bands, pilasters, awnings, signs, fire escapes, doors that roll up, and what stands on the roofs.
All of it goes in the zone of its floor, for what falls to fall with it."""

import math

import numpy as np

import base  # noqa: F401
import house
import parts
import shapes

OUT = house.OUT


def around(h, n, mat, z0, z1, out, sides="SENW"):
    """A moulding around the building; z from the floor of n."""
    for side in sides:
        f = h.front(side, n).ghost()
        long = h.w if side in "SN" else h.d
        f.box(mat, -OUT - out, -OUT - out, z0, long + OUT + (out if side in "SN" else 0), -OUT, z1)


def cornice(h, mat="stone", out=1.6, high=1.5, sides="SENW"):
    z = h.storeys[-1] + h.parapet
    around(h, h.n - 1, mat, z - high, z + 0.3, out, sides)
    around(h, h.n - 1, mat, z - high - 0.8, z - high, out * 0.5, sides)


def bands(h, mat="stone", floors=None, out=0.35, high=1.0, sides="SENW", z=-0.6):
    for n in floors if floors is not None else range(1, h.n):
        around(h, n, mat, z, z + high, out, sides)


def pilasters(h, side, xs, mat="stone", w=2.4, out=0.6, floors=None):
    for n in floors if floors is not None else range(h.n):
        f = h.front(side, n).ghost()
        for x in xs:
            f.box(mat, x - w / 2, -OUT - out, 0, x + w / 2, -OUT, h.storeys[n])


def plinth(h, mat="stone_base", high=2.4, out=0.25, sides="SENW", n=0):
    """The lower part of the wall, with the doors left free."""
    for side in sides:
        _, axis, line, a, b = next(s for s in h.sides() if s[0] == side)
        f = h.front(side, n).ghost()
        long = h.w if side in "SN" else h.d
        gaps = sorted((h.along(side, c) - w / 2 - 0.4, h.along(side, c) + w / 2 + 0.4) for m, ax, l, c, w, *_ in h.doors if (m, ax, l) == (n, axis, line))
        gaps += [(h.along(side, c) - w / 2, h.along(side, c) + w / 2) for m, ax, l, c, w, _, sill, *_ in h.windows if (m, ax, l) == (n, axis, line) and sill < high]
        at = -OUT - out
        for a, b in sorted(gaps):
            if a > at:
                f.box(mat, at, -OUT - out, 0, a, -OUT, high)
            at = max(at, b)
        f.box(mat, at, -OUT - out, 0, long + OUT + out, -OUT, high)


def lintels(h, side, floors, mat="stone", high=0.9, out=0.3, sill=True):
    """Over and under each window."""
    _, axis, line, a, b = next(s for s in h.sides() if s[0] == side)
    for m, ax, l, c, w, wh, s, *_ in h.windows:
        if (ax, l) == (axis, line) and m in floors:
            f = h.front(side, m).to(h.along(side, c), -OUT, 0).ghost()
            f.box(mat, -w / 2 - 0.6, -out, s + wh, w / 2 + 0.6, 0, s + wh + high)
            if sill:
                f.box(mat, -w / 2 - 0.4, -out * 1.8, s - 0.4, w / 2 + 0.4, 0, s)


def awning(h, side, c, w, z=10.5, mat="awning_red", deep=4.5, drop=2.6, n=0, torn=0.0):
    f = h.front(side, n).to(h.along(side, c), -OUT, z).ghost()
    m = max(2, round(w / 3))
    for i in range(m):
        if (i * 0.37 + c * 0.13) % 1 < torn:
            continue
        a, b = -w / 2 + w * i / m, -w / 2 + w * (i + 1) / m
        f.hexa(mat if i % 2 else "fabric_cream", [(a, -deep, -drop - 0.08), (b, -deep, -drop - 0.08), (b, 0, -0.08), (a, 0, -0.08)], [(a, -deep, -drop), (b, -deep, -drop), (b, 0, 0), (a, 0, 0)])
        f.box(mat if i % 2 else "fabric_cream", a, -deep - 0.06, -drop - 1, b, -deep, -drop)
    for x in (-w / 2, 0, w / 2):
        f.beam("steel_dark", (x, 0, -0.2), (x, -deep, -drop - 0.15), 0.12)
        f.beam("steel_dark", (x, 0, -drop - 0.15), (x, -deep, -drop - 0.15), 0.12)


def board(h, side, c, z, w, high, words, mat="sign_blue", ink="paint_white", n=0, deep=0.7, tilt=0, size=None):
    """A box with letters over a shop. tilt: it hangs from one side."""
    f = h.front(side, n).to(h.along(side, c), -OUT, z)
    if tilt:
        a = math.radians(tilt)
        m = np.eye(4)
        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        f = f.tilt(m)
    g = f.ghost()
    g.box(mat, -w / 2, -deep, -high / 2, w / 2, 0, high / 2)
    g.box("mullion_dark", -w / 2 - 0.15, -deep * 0.8, -high / 2 - 0.15, w / 2 + 0.15, 0, -high / 2)
    g.box("mullion_dark", -w / 2 - 0.15, -deep * 0.8, high / 2, w / 2 + 0.15, 0, high / 2 + 0.15)
    size = size or min(high * 0.68, w * 1.55 / max(4, len(words)))
    g.text(ink, words, 0, -deep, -size * 0.35, size)


def letters(h, side, c, z, words, size, mat="mullion_dark", n=0, deep=0.35, gone=()):
    """Letters of their own on the wall, some of which fell."""
    f = h.front(side, n).to(h.along(side, c), -OUT, z).ghost()
    words = "".join(" " if i in gone else q for i, q in enumerate(words))
    for d in (deep, deep * 0.5):
        f.text(mat, words, 0, 0, 0, size, deep=d)


def blade(h, side, c, z0, z1, words, mat="sign_red", ink="paint_white", n=0, out=5.0):
    """A sign that comes out of the front, with its letters one over the other."""
    f = h.front(side, n).to(h.along(side, c), -OUT, 0).ghost()
    f.box(mat, -0.7, -out, z0, 0.7, -0.8, z1)
    f.box("mullion_dark", -0.8, -out - 0.12, z0 - 0.2, 0.8, -0.7, z0)
    f.box("mullion_dark", -0.8, -out - 0.12, z1, 0.8, -0.7, z1 + 0.2)
    for z in (z0 + 1, z1 - 1):
        f.box("steel_dark", -0.15, -0.9, z - 0.15, 0.15, 0, z + 0.15)
    step = (z1 - z0) / len(words)
    for i, q in enumerate(words):
        z = z1 - step * (i + 0.5) - step * 0.3
        for s, yaw in ((-0.7, -90), (0.7, 90)):
            f.text(ink, q, s, -(out + 0.8) / 2, z, min(step * 0.85, out * 0.85), yaw)


def fire_escape(h, side, c, floors, w=13, deep=4.6):
    """Landings of iron with their stairs; the last one hangs over the pavement."""
    for i, n in enumerate(floors):
        f = h.front(side, n).to(h.along(side, c), -OUT, 0)
        g = f.ghost()
        f.collide(-w / 2, -deep, 0.9, w / 2, 0, 1.15)
        for j in range(9):
            y = -deep + deep * j / 8
            g.box("rust", -w / 2, y - 0.1, 0.95, w / 2 - (3.6 if 0.5 < -y < 3 else 0), y + 0.1, 1.15)
        for x in (-w / 2, w / 2):
            g.box("rust", x - 0.12, -deep, 0.8, x + 0.12, 0, 1.15)
            g.beam("rust", (x, 0, -2), (x, -deep + 0.3, 0.9), 0.18)
        parts.rail(f, [(-w / 2, 0), (-w / 2, -deep), (w / 2, -deep), (w / 2, 0)], 1.1, 3.4, "rust", bars=3, r=0.09)
        rise = h.storeys[n - 1] if i else 7.5
        s = 1 if i % 2 else -1
        a, b = np.array([s * (w / 2 - 1.2), -1.8, 1.1 - rise]), np.array([-s * (w / 2 - 3.2), -1.8, 1.1])
        for y in (-0.8, 0.8):
            g.beam("rust", a + (0, y, 0), b + (0, y, 0), 0.16, 0.5)
        m = int(rise / 1.1)
        for j in range(1, m):
            q = a + (b - a) * j / m
            g.box("rust", q[0] - 0.45, q[1] - 0.8, q[2] - 0.05, q[0] + 0.45, q[1] + 0.8, q[2] + 0.05)


def roll_door(k, w, high, up=0.0, mat="shutter", rail="steel_dark", skew=0.0):
    """Centred in x, on z = 0; outside is -y. up: how much of it is open."""
    g = k.ghost()
    for s in (-1, 1):
        g.box(rail, s * w / 2, -0.4, 0, s * (w / 2 - 0.5), 0.3, high)
    g.box(rail, -w / 2, -0.7, high - 1.6, w / 2, 0.9, high)
    z = high * up
    n = max(1, int((high - 1.6 - z) / 0.9))
    for i in range(n):
        a = z + (high - 1.6 - z) * i / n
        b = z + (high - 1.6 - z) * (i + 1) / n
        t = skew * (1 - (a - z) / (high - z))
        g.hexa(mat, [(-w / 2 + 0.4, -0.12, a), (w / 2 - 0.4, -0.12, a + t), (w / 2 - 0.4, 0.12, a + t), (-w / 2 + 0.4, 0.12, a)], [(-w / 2 + 0.4, -0.02, b - 0.06), (w / 2 - 0.4, -0.02, b - 0.06 + t * 0.8), (w / 2 - 0.4, 0.1, b - 0.06 + t * 0.8), (-w / 2 + 0.4, 0.1, b - 0.06)])
    if high - z > 1:
        k.collide(-w / 2, -0.15, z, w / 2, 0.15, high)


def columns(h, side, xs, z0, z1, r=1.6, mat="stone", y=-6, n=0):
    f = h.front(side, n)
    for x in xs:
        f.box(mat, x - r * 1.35, y - r * 1.35, z0, x + r * 1.35, y + r * 1.35, z0 + 1.0)
        f.ghost().lathe(mat, x, y, [(r * 1.25, z0 + 1.0), (r * 1.2, z0 + 1.6), (r, z0 + 1.9), (r * 0.94, (z0 + z1) / 2), (r * 0.84, z1 - 2.0), (r * 1.15, z1 - 1.2), (r * 1.25, z1 - 1.0)], 18)
        f.box(mat, x - r * 1.35, y - r * 1.35, z1 - 1.0, x + r * 1.35, y + r * 1.35, z1)
        f.collide(x - r * 0.85, y - r * 0.85, z0, x + r * 0.85, y + r * 0.85, z1)


def roof(h, seed=1, units=2, tank=False, vents=3, stuff=True):
    """Machines on the roof, out of the way of its door."""
    rng = np.random.default_rng(seed)
    k = h.k.of(h.zone(h.n - 1)).to(0, 0, h.top + 0.1)
    taken = [(a - 2, b - 2, c + 2, d + 2) for a, b, c, d in h.holes_in.get(h.n, ())]
    for x0, y0, x1, y1, first, last, *_ in h.stairs:
        if last == h.n:
            taken.append((x0 - 3, y0 - 8, x1 + 3, y1 + 3))

    def place(name, w, d, yaws=(0, 90)):
        for _ in range(30):
            x, y = rng.uniform(w / 2 + 2, max(w / 2 + 2.1, h.w - w / 2 - 2)), rng.uniform(d / 2 + 2, max(d / 2 + 2.1, h.d - d / 2 - 2))
            a = (x - w / 2, y - d / 2, x + w / 2, y + d / 2)
            if a[2] > h.w - 1 or a[3] > h.d - 1 or any(a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1] for b in taken):
                continue
            taken.append(a)
            if name:
                k.put(name, x, y, 0, float(rng.choice(yaws)))
            return x, y
        return None

    if tank:
        place("WaterTank", 11, 11)
    for _ in range(units):
        place("RoofUnit", 9, 9)
    for _ in range(vents):
        q = place(None, 3, 3)
        if q:
            k.drum("steel_grey", q[0], q[1], 0, 0.8, rng.uniform(1.6, 3), 10)
            k.ghost().drum("rust", q[0], q[1], 2.9, 1.2, 0.35, 10, 0.3)
    if stuff:
        shapes.disc(k.ghost(), "road_bad", rng.uniform(8, h.w - 8), rng.uniform(8, h.d - 8), rng.uniform(4, 7), 0.03, seed, 0.4, 20)


def soot(h, side, n, c, w=7, z=9, high=9):
    """Over a window through which the fire came out."""
    f = h.front(side, n).to(h.along(side, c), -OUT - 0.02, 0).ghost()
    for i, q in enumerate((1, 0.7, 0.42)):
        shapes.stain(f, "soot", 0, z + high * 0.35 * q, w * q, high * q, int(c * 7 + n + i), -0.02 * (i + 1), 0.6)


def dirt(h, side, seed=1, n=6, mat="soot"):
    """Rain and dust on a wall."""
    rng = np.random.default_rng(seed)
    long = h.w if side in "SN" else h.d
    for i in range(n):
        m = int(rng.integers(h.n))
        f = h.front(side, m).to(rng.uniform(4, long - 4), -OUT - 0.02, 0).ghost()
        shapes.stain(f, mat, 0, rng.uniform(2, 9), rng.uniform(4, 9), rng.uniform(3, 8), seed * 10 + i, -0.02, 0.7)
