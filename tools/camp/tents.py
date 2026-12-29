"""The long tents, and the giant one of the chief. The canvas is that of the army, and of whatever they found; what holds it is wood.

A tent lies along y, with its door at -y. Inside of each one there is something different: see inside().
"""

import math

import numpy as np

import chests
import common  # noqa: F401
import kit
import response
from timber import BARK, WORN, beam, block, board, cloth, deck, drape, log, rope, strap, tilt

SEWN = ("tent_olive", "tent_sand", "tent_grey", "tent_brown", "tent_ochre")
DOOR = 7.6  # How wide the way into a long tent is.


class Shape:
    """Half of the section of a tent, from its ridge to the ground: x and z at 0..1 along the roof."""

    def __init__(self, w, wall, ridge, kind):
        self.w, self.wall, self.ridge, self.kind = w, wall, ridge, kind

    def roof(self, t):
        """0 at the ridge, 1 at the top of the wall."""
        x = self.w / 2
        if self.kind == "hoop":  # Bent poles.
            a = math.pi / 2 * (1 - t)
            return x * math.cos(a) ** 0.82, self.wall + (self.ridge - self.wall) * math.sin(a) ** 0.9
        return x * t, self.ridge + (self.wall - self.ridge) * t

    def at(self, x):
        """How high the canvas is over a point."""
        x = min(abs(x), self.w / 2)
        if self.kind == "hoop":
            lo, hi = 0.0, 1.0
            for _ in range(24):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if self.roof(m)[0] < x else (lo, m)
            return self.roof(lo)[1]
        return self.ridge + (self.wall - self.ridge) * x / (self.w / 2)


def skin(k, rng, s, long, mat, bays, patches=4, back=None):
    """The canvas over the frames: between two of them it hangs a bit."""
    g = k.ghost()
    nt, nb = 9, 5
    over = 1.3
    seeds = rng.uniform(0, 6, 4)
    y_at = lambda i: -long / 2 - 0.9 + (long + 1.8) * i / (bays * nb)

    def point(side, t, i):
        y = y_at(i)
        f = min(1, max(0, (y + long / 2) / long)) * bays
        dip = math.sin(math.pi * (f % 1)) if 0 < f < bays else 0
        if t <= 1:
            x, z = s.roof(t)
            hang = math.sin(math.pi * t) * (0.16 + 0.5 * dip) + 0.1 * math.sin(y * 0.7 + seeds[0] + t * 4) * math.sin(math.pi * t)
            if s.kind == "hoop":
                hang *= 0.45
            z -= hang
            z -= 0.12 * dip * (1 - t)
        else:  # Its edge, that hangs beyond the wall.
            u = (t - 1) * over
            x, z = s.w / 2 + u * 0.8, s.wall - u * 0.9 - 0.28 * dip * u
        return side * x, y, z

    ts = [i / nt for i in range(nt + 1)] + [1.5, 2.0]
    for side in (-1, 1):
        grid = [[point(side, t, i) for t in ts] for i in range(bays * nb + 1)]
        cloth(g, mat, grid, 0.09, flip=side > 0, back=back)
    # What they sewed over its holes.
    for _ in range(patches):
        side = -1 if rng.random() < 0.5 else 1
        t0, w, h = rng.uniform(0.12, 0.6), rng.uniform(0.14, 0.26), rng.uniform(2.0, 4.4)
        y0 = rng.uniform(-long / 2 + 1, long / 2 - h - 1)
        m = SEWN[rng.integers(len(SEWN))]
        if m == mat:
            m = "tent_brown" if mat != "tent_brown" else "tent_sand"
        i0 = lambda y: (y + long / 2 + 0.9) / (long + 1.8) * (bays * nb)
        rows = [[_lift(point(side, t0 + w * b / 3 + 0.02 * math.sin(a * 3), i0(y0 + h * a / 4)), s, side) for b in range(4)] for a in range(5)]
        cloth(g, m, rows, 0.05, flip=side > 0)
    return point


def _lift(p, s, side):
    d = np.array((side * (s.ridge - s.wall), 0, s.w / 2)) / math.hypot(s.ridge - s.wall, s.w / 2)
    return tuple(np.array(p) + d * 0.09)


def walls(k, rng, s, long, mat, bays, up=()):
    """The two long sides. up: (side, bay) whose canvas is rolled up, for the air to come in."""
    g = k.ghost()
    for side in (-1, 1):
        for b in range(bays):
            y0, y1 = -long / 2 + long * b / bays, -long / 2 + long * (b + 1) / bays
            x = side * (s.w / 2 + 0.04)
            if (side, b) in up:
                g.rod(mat, (x, y0 + 0.2, s.wall - 0.75), (x, y1 - 0.2, s.wall - 0.75), 0.42, sides=9)
                for y in (y0 + 1.6, y1 - 1.6):
                    g.rod("rope", (x, y - 0.06, s.wall - 0.75), (x, y + 0.06, s.wall - 0.75), 0.46, sides=9)
                continue
            n = 10
            grid = [[(x + side * (0.10 * math.sin(math.pi * i / n) * math.sin(math.pi * j / 5) - 0.05 * math.sin(i * 1.9 + b) + 0.45 * (1 - j / 5) ** 2), y0 + (y1 - y0) * i / n, s.wall * j / 5 - 0.12 * (j == 0)) for j in range(6)] for i in range(n + 1)]
            cloth(g, mat, grid, 0.08, flip=side < 0)
            # What keeps it down: trunks and stones.
            if rng.random() < 0.55:
                log(g, rng, "log_dark", (x + side * 0.75, y0 + 0.8, 0.3), (x + side * 0.75, y1 - 0.8, 0.3), 0.32, sides=7)
            else:
                for _ in range(4):
                    common.shapes.chunk(g, rng, "stone", x + side * 0.8, rng.uniform(y0 + 0.8, y1 - 0.8), 0, rng.uniform(0.7, 1.15), sink=0.15)
            k.collide(x - 0.3, y0, 0, x + 0.3, y1, s.wall)


def gable(k, rng, s, y, mat, door, face=-1, back=None):
    """An end of the tent: with a way in, door studs wide, or shut."""
    g = k.ghost()
    n = 9
    top = 8.6

    def panel(x0, x1, z0):
        m = max(2, round(abs(x1 - x0) / 0.9))
        grid = []
        for i in range(m + 1):
            x = x0 + (x1 - x0) * i / m
            h = s.at(x) - 0.12
            grid.append([(x, y + face * (0.13 * math.sin(x * 1.6 + 0.7) * (1 - j / n)), z0 + (h - z0) * j / n) for j in range(n + 1)])
        cloth(g, mat, grid, 0.08, flip=(face > 0), back=back)

    e = s.w / 2 + 0.1
    if not door:
        panel(-e, e, 0)
        k.collide(-e, y - 0.25, 0, e, y + 0.25, s.wall + (s.ridge - s.wall) * 0.4)
        return
    d = door / 2
    for a, b in ((-e, -d), (d, e)):
        panel(a, b, 0)
        k.collide(a, y - 0.25, 0, b, y + 0.25, s.wall)
    panel(-d, d, top)
    k.collide(-d, y - 0.25, top, d, y + 0.25, s.ridge - 1)
    for u in (-1, 1):  # Its two flaps, open and tied to the posts.
        a, b = (u * d, y + face * 0.35), (u * (d + 2.5), y + face * 0.55)
        drape(g, rng, mat, *((a, b) if u * face < 0 else (b, a)), 0.12, top - 0.05, tie=4.4, folds=3, deep=0.24, squeeze=0.55, side=(1 if u * face < 0 else -1), back=back)
        g.box("rope", u * (d + 1.7) - 0.85, y + face * 0.45 - 0.42, 4.3, u * (d + 1.7) + 0.85, y + face * 0.45 + 0.42, 4.5)


def frames(k, rng, s, long, bays, door):
    """The wood: posts, rafters and the ridge."""
    g = k.ghost()
    x = s.w / 2 - 0.35
    for i in range(bays + 1):
        y = -long / 2 + long * i / bays
        y += 0.35 if i == 0 else -0.35 if i == bays else 0
        for side in (-1, 1):
            log(g, rng, "log_pale", (side * x, y, -0.3), (side * x, y, s.wall - 0.1), 0.27, sides=7)
            k.collide(side * x - 0.25, y - 0.25, 0, side * x + 0.25, y + 0.25, s.wall)
        if s.kind == "hoop":
            pts = [s.roof(t) for t in np.linspace(1, 0, 6)]
            pts = [(-a * 0.955, b - 0.5) for a, b in pts] + [(a * 0.955, b - 0.5) for a, b in pts[::-1][1:]]
            for (a, b), (c, d) in zip(pts, pts[1:]):
                log(g, rng, "log_pale", (a, y, b), (c, y, d), 0.2, 0.2, sides=6, ends=False)
        else:
            for side in (-1, 1):
                far = 1.5 if i in (0, bays) else 0
                q = 0.62
                dx, dz = s.w / 2, s.ridge - s.wall
                l = math.hypot(dx, dz)
                nx, nz = dz / l * q, dx / l * q
                a = np.array((side * (dx - nx), y + 0.24 * side, s.wall - nz + 0.1))
                b = np.array((-side * nx * 0.2, y + 0.24 * side, s.ridge - nz - 0.05))
                log(g, rng, "log_pale", a, b, 0.24, 0.2, sides=7)
            z = s.wall + (s.ridge - s.wall) * 0.52
            w = s.w / 2 * 0.48 - 0.5
            log(g, rng, "log_pale", (-w - 0.5, y, z - 0.6), (w + 0.5, y, z - 0.6), 0.2, sides=6)
        if door and i == 0:
            for side in (-1, 1):
                u = side * (door / 2 + 0.25)
                log(g, rng, "log_pale", (u, y, -0.3), (u, y, s.at(u) - 0.8), 0.24, sides=7)
                k.collide(u - 0.25, y - 0.25, 0, u + 0.25, y + 0.25, 8.5)
            log(g, rng, "log_pale", (-door / 2 - 0.6, y + 0.1, 8.75), (door / 2 + 0.6, y + 0.1, 8.75), 0.22, sides=7)
    for side in (-1, 1):
        log(g, rng, "log_pale", (side * x, -long / 2 - 0.5, s.wall - 0.25), (side * x, long / 2 + 0.5, s.wall - 0.25), 0.24, sides=7)
    lower = 0.42 if s.kind == "hoop" else 0.5
    log(g, rng, "log", (0, -long / 2 - 2.2, s.ridge - lower), (0, long / 2 + 2.2, s.ridge - lower), 0.3, 0.27, sides=8)
    m = [s.wall, s.ridge]
    for side in (-1, 1):  # Two or three slabs of its slope, for who falls over it and for bullets.
        steps = 4 if s.kind == "hoop" else 1
        for i in range(steps):
            (a, b), (c, d) = s.roof(i / steps), s.roof((i + 1) / steps)
            block(k, (side * (a + c) / 2, -long / 2, (b + d) / 2 - 0.25), (side * (a + c) / 2, long / 2, (b + d) / 2 - 0.25), math.hypot(c - a, d - b), 0.25, (side * (b - d), 0, c - a))


def guys(k, rng, s, long, bays, skip=()):
    """The cords that hold it to the ground."""
    g = k.ghost()
    for i in range(bays + 1):
        y = -long / 2 + long * i / bays
        for side in (-1, 1):
            if (side, i) in skip:
                continue
            a = (side * (s.w / 2 + 0.5), y, s.wall - 0.75)
            e = side * (s.w / 2 + 4.4)
            rope(g, a, (e, y + rng.uniform(-0.5, 0.5), 0.55), 0.045)
            log(g, rng, "log_pale", (e + side * 0.25, y, 0.95), (e - side * 0.25, y, -0.5), 0.15, 0.08, sides=5)


def tent(k, rng, what, w=19, long=44, kind="ridge", mat="tent_olive", floor="earth", both=False, up=(), wall=6.0, ridge=13.6):
    s = Shape(w, wall, ridge, kind)
    bays = max(3, round(long / 11))
    point = skin(k, rng, s, long, mat, bays)
    walls(k, rng, s, long, mat, bays, up)
    gable(k, rng, s, -long / 2 + 0.05, mat, DOOR, -1)
    gable(k, rng, s, long / 2 - 0.05, mat, DOOR if both else 0, 1)
    frames(k, rng, s, long, bays, DOOR)
    guys(k, rng, s, long, bays, up)
    g = k.ghost()
    if floor == "boards":
        deck(k, rng, -w / 2 + 0.7, -long / 2 + 0.8, w / 2 - 0.7, long / 2 - 0.8, 0.3, along="x", w=1.45, over=0.0)
    elif floor == "rugs":
        for i, y in enumerate(np.arange(-long / 2 + 6, long / 2 - 4, 10.6)):
            k.put(f"Rug{i % 3}", rng.uniform(-0.6, 0.6), y, 0.0, 90 + rng.uniform(-4, 4))
    z = 0.3 if floor == "boards" else 0.0
    lamps(k, s, long, bays)
    INSIDE[what](k.to(0, 0, z), rng, w / 2 - 0.9, long / 2 - 0.9)
    k.mark("Tent", 0, 0, 0, 0, use=what, wide=w, long=long)


def lamps(k, s, long, bays):
    """From the bar of every second frame."""
    z = s.wall + (s.ridge - s.wall) * 0.52 - 0.6 if s.kind == "ridge" else s.ridge - 0.54
    for i in range(1, bays, 2 if bays > 3 else 1):
        y = -long / 2 + long * i / bays
        k.put("Lantern", 0, y, z - 0.2 - 2.18)


# ------------------------------------------------------------------------------- What is inside. x and y: half of what is free.


def sleep(k, rng, x, y):
    """Beds along both sides, and a chest at the foot of each two."""
    n = int((2 * y - 5) // 14.2)
    for side in (-1, 1):
        for i in range(n):
            v = -y + 7.0 + i * 14.2
            k.put(f"Bunk{(i + (side > 0)) % 3}", side * (x - 2.1), v, 0, 0 if (i + side) % 2 else 180)
            chests.put(k, "Plank" if (i + (side > 0)) % 3 else "Scrap", side * (x - 1.6), v + 7.1, 0, 90 * side, 0)
    k.put("Stove", 0, y - 4.4, 0, 0)
    k.put("Stool", 2.8, y - 8.0, 0, 30)
    k.put("Stool", -2.6, y - 8.4, 0, 70)
    k.put("Duffel", side * (x - 1.2), y - 1.6, 0, 8)
    k.put("Backpack1", -(x - 1.6), y - 1.6, 0, 200)


def ground(k, rng, x, y):
    """The ones who came last sleep on the ground."""
    for i, v in enumerate(np.arange(-y + 6, y - 5, 8.6)):
        for side in (-1, 1):
            if (i + side) % 5 == 4:
                k.put("Hay", side * (x - 1.4), v, 0, 90)
                continue
            k.put("Bedroll", side * (x - 2.0), v, 0, rng.uniform(-3, 3))
    chests.put(k, "Scrap", 0, y - 1.7, 0, 0)
    chests.put(k, "Plank", -5.6, y - 1.6, 0, 0)
    k.put("Cask", 5.0, y - 1.5)
    k.put("Candles", 5.0, y - 1.5, 3.05)
    for a, b, n in ((-1.9, -y + 9, "Cans"), (2.2, 3, "Backpack0"), (-1.8, 8, "Cans")):
        k.put(n, a, b, 0, rng.uniform(0, 360))


def armory(k, rng, x, y):
    for i, v in enumerate(np.arange(-y + 9, y - 10, 9.4)):
        k.put("Easel", 0, v, 0, 90)
        k.mark("Container", 0, v, 0, 90, prop="Easel")
    for i, v in enumerate(np.arange(-y + 6.5, y - 4, 10.4)):
        chests.put(k, "Long", -(x - 1.5), v, 0, -90, 0, level="Rare")
        response.loot(k, "MilitaryCrate", x - 2.2, v, 0, 90)
        k.put("AmmoBox", x - 1.6, v + 4.6, 0, 80)
        k.mark("Container", x - 1.6, v + 4.6, 0, 80, prop="AmmoBox")
    k.put("PlankTable", 0, y - 2.2, 0, 0)
    k.put("FieldRadio", 2.0, y - 1.9, 3.08, 0)
    k.put("Helmet", -1.4, y - 2.4, 3.08, 30)
    k.put("Candles", -3.0, y - 2.0, 3.08)


def store(k, rng, x, y):
    """What they brought from the last raids: shelves, crates and chests."""
    for i, v in enumerate(np.arange(-y + 6.4, y - 3.6, 8.2)):
        k.put(f"WoodShelf{i % 2}", x - 0.3, v, 0, -90)
        k.mark("Container", x - 0.3, v, 0, -90, prop="WoodShelf")
    q = np.arange(-y + 4.5, y - 3, 6.4)
    for i, v in enumerate(q):
        u = -(x - 2.2)
        if i % 3 == 0:
            response.loot(k, "WoodenCrate", u, v, 0, 90 + rng.uniform(-5, 5))
        elif i % 3 == 1:
            chests.put(k, "Scrap", u, v, 0, -90, 0)
        else:
            k.put("SackPile", u + 0.2, v, 0, 90)
    chests.put(k, "Long", 0.0, y - 1.7, 0, 0)
    k.put("Cask", 5.4, y - 1.6)
    k.put("Cask", -5.6, y - 1.6)


def care(k, rng, x, y):
    """Where they mend each other. Its mark is green."""
    for i, v in enumerate(np.arange(-y + 6.5, y - 8, 10.5)):
        k.put("CotField", -(x - 1.9), v, 0, 0)
        k.put("CotField", x - 1.9, v, 0, 0)
        k.put("DripStand", -(x - 4.4), v + 3.6, 0, 0)
        k.put("Stool", x - 4.6, v - 1.5, 0, 0)
    k.put("PlankTable", 0, y - 5.6, 0, 0)
    k.put("Pills", 0.8, y - 5.6, 3.08, 0)
    k.put("Candles", -2.8, y - 5.4, 3.08)
    k.put("WoodShelf1", -4.2, y - 0.4, 0, 0)
    k.mark("Container", -4.2, y - 0.4, 0, 0, prop="WoodShelf")
    chests.put(k, "Plank", 4.0, y - 1.7, 0, 0)
    s = k.to(DOOR / 2 + 3.4, -y - 1.75, 6.9).ghost()  # A board by the door.
    s.box("paint_green", -0.95, -0.08, -0.95, 0.95, 0.02, 0.95)
    s.box("paint_white", -0.62, -0.13, -0.18, 0.62, -0.08, 0.18)


def eat(k, rng, x, y):
    for i, v in enumerate(np.arange(-y + 9, y - 10, 10.6)):
        for side in (-1, 1):
            u = side * 3.9
            k.put("PlankTable", u, v, 0, 90)
            for s in (-1, 1):
                k.put("LogBench", u + s * 2.75, v, 0, 90)
            k.put("Cans", u, v + 1.6, 3.08, rng.uniform(0, 360))
            k.put("Candles", u, v - 1.2, 3.08, rng.uniform(0, 360))
    k.put("WoodShelf0", -4.0, y - 0.3, 0, 0)
    k.mark("Container", -4.0, y - 0.3, 0, 0, prop="WoodShelf")
    for u in (2.2, 5.0):
        k.put("Cask", u, y - 1.6)
    chests.put(k, "Plank", -(x - 1.5), y - 6.4, 0, -90)


def craft(k, rng, x, y):
    """Leather and cloth: where the clothes and the tents are mended."""
    for v in (-y + 8, y - 17):
        k.put("HideRack", -(x - 0.9), v, 0, 90)
    k.put("PlankTable", x - 2.2, -y + 8, 0, 90)
    g = k.ghost()
    for i in range(3):
        g.box(("tent_olive", "hide", "cloth_teal")[i], x - 3.4, -y + 5 + i * 2, 3.08, x - 1.2, -y + 6.5 + i * 2, 3.3 + 0.1 * i, 0.05)
    k.put("WoodShelf1", x - 0.3, y - 14, 0, -90)
    k.mark("Container", x - 0.3, y - 14, 0, -90, prop="WoodShelf")
    chests.put(k, "Scrap", x - 1.7, y - 6.4, 0, 90)
    chests.put(k, "Plank", -(x - 1.6), y - 6.4, 0, -90)
    for i in range(4):  # Rolls of canvas against the end.
        log_ = (-3.6 + i * 1.25, y - 0.9)
        g.rod(SEWN[i], (*log_, 0), (log_[0], y - 0.45, 6.0 + (i % 2) * 0.6), 0.5, sides=10)
    k.put("Stool", x - 5.2, -y + 8.4, 0, 0)


INSIDE = {"sleep": sleep, "ground": ground, "armory": armory, "store": store, "care": care, "eat": eat, "craft": craft}


# ------------------------------------------------------------------------------- The chief's


W, L = 58.0, 92.0
MASTS = (-26.0, 2.0, 30.0)
EDGE, TOP = 9.4, 33.0
SHEAR = 9.6  # From the middle to the foot of each trunk of a mast.


def over(x, y, full=True):
    """How high the canvas of the giant tent is: it hangs from three masts, and from the posts of its edge."""
    line = min(max(y, MASTS[0]), MASTS[-1])
    near = min(abs(line - m) for m in MASTS)
    half = (MASTS[1] - MASTS[0]) / 2
    ridge = TOP - 4.6 * math.sin(math.pi / 2 * min(1, near / half)) ** 1.0 + (1.6 if abs(y - MASTS[1]) < half else 0) * (1 - near / half)
    e = L / 2 - MASTS[-1] if y > 0 else L / 2 + MASTS[0]
    q = min(1, math.hypot(x / (W / 2), (y - line) / e))
    # Square corners: towards the edge the distance is that of a rectangle.
    r = max(abs(x) / (W / 2), abs(y - line) / e)
    q = q + (r - q) * min(1, r) ** 3
    return EDGE + (ridge - EDGE) * (1 - q) ** 1.45


def leader(k, rng):
    big_roof(k, rng)
    big_wood(k, rng)
    big_walls(k, rng)
    porch(k, rng)
    hall(k, rng)
    k.mark("Tent", 0, 0, 0, 0, use="leader", wide=W, long=L)


def big_roof(k, rng):
    g = k.ghost()
    nx, ny = 12, 52
    lines = [-(W / 2 + 1.6), *np.linspace(-W / 2, W / 2, 2 * nx + 1), W / 2 + 1.6]
    ys = [-(L / 2 + 1.6), *np.linspace(-L / 2, L / 2, ny + 1), L / 2 + 1.6]

    def point(x, y):
        z = over(max(-W / 2, min(W / 2, x)), max(-L / 2, min(L / 2, y)))
        z -= 0.75 * max(0, abs(x) - W / 2) + 0.75 * max(0, abs(y) - L / 2)
        if abs(x) >= W / 2 - 0.01 or abs(y) >= L / 2 - 0.01:  # Between two posts the edge hangs.
            z -= 0.5 * abs(math.sin(math.pi * (y + L / 2) / 11.5)) if abs(x) >= W / 2 - 0.01 else 0.5 * abs(math.sin(math.pi * (x + W / 2) / 9.67))
        return x, y, z + 0.1 * math.sin(x * 0.5 + y * 0.31)

    # In strips across, as it was sewn: some are of another canvas.
    colors = ["tent_leader", "tent_leader", "tent_leader_old", "tent_leader", "tent_leader", "tent_leader_old", "tent_leader", "tent_leader", "tent_brown", "tent_leader", "tent_leader", "tent_leader_old", "tent_leader"]
    n = len(ys) - 1
    cut = [round(n * i / len(colors)) for i in range(len(colors) + 1)]
    for (a, b), m in zip(zip(cut, cut[1:]), colors):
        grid = [[point(x, ys[j]) for j in range(a, b + 1)] for x in lines]
        cloth(g, m, grid, 0.12, uv=[[(x, ys[j]) for j in range(a, b + 1)] for x in lines], back="tent_leader_old")
    # Its hem, of torn cloth.
    e, f = W / 2 + 1.62, L / 2 + 1.62
    for (ax, ay), (bx, by) in (((-e, -f), (e, -f)), ((e, -f), (e, f)), ((e, f), (-e, f)), ((-e, f), (-e, -f))):
        long = math.hypot(bx - ax, by - ay)
        m = round(long / 1.9)
        d = np.array((bx - ax, by - ay)) / long
        out = np.array((d[1], -d[0])) * 0.05
        drop = [rng.uniform(0.75, 1.25) for _ in range(m + 1)]
        for i in range(m):
            p0, p1 = np.array((ax, ay)) + d * long * i / m, np.array((ax, ay)) + d * long * (i + 1) / m
            z0, z1 = point(*p0)[2], point(*p1)[2]
            c = p0 + (p1 - p0) * rng.uniform(0.35, 0.65)
            zc = (z0 + z1) / 2 - rng.uniform(1.0, 2.1)
            front = [(*(p0 + out), z0), (*(p0 + out), z0 - drop[i]), (*(c + out), zc), (*(p1 + out), z1 - drop[i + 1]), (*(p1 + out), z1)]
            rear = [(*(p0 - out), z0), (*(p0 - out), z0 - drop[i]), (*(c - out), zc), (*(p1 - out), z1 - drop[i + 1]), (*(p1 - out), z1)]
            g.mesh("tent_leader_old", front + rear, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)])
    # So that nobody goes through it.
    for side in (-1, 1):
        for x0, x1 in ((0, 8), (8, 18), (18, W / 2)):
            z0, z1 = over(x0, 2) - 1.5, over(x1, 2) - 0.6
            block(k, (side * (x0 + x1) / 2, -L / 2 + 14, (z0 + z1) / 2), (side * (x0 + x1) / 2, L / 2 - 14, (z0 + z1) / 2), math.hypot(x1 - x0, z1 - z0), 0.3, (side * (z0 - z1), 0, x1 - x0))
    k.collide(-W / 2, -L / 2, EDGE, W / 2, -L / 2 + 14, EDGE + 0.6)
    k.collide(-W / 2, L / 2 - 14, EDGE, W / 2, L / 2, EDGE + 0.6)


def big_wood(k, rng):
    g = k.ghost()
    import outposts

    for y in MASTS:
        top = over(0, y)
        if y == MASTS[-1]:
            log(g, rng, "log_dark", (0, y, -0.5), (0, y, top + 5.5), 0.95, 0.55, 11)
            block(k, (0, y, 0), (0, y, top), 1.6)
            for z in (2.5, 9, top - 1.2):
                strap(g, (0, y, z), (0, 0, 1), 1.0 - 0.012 * z, 0.45, sides=11)
            for a in range(4):  # Props that spread from it.
                c, s = math.cos(math.pi / 4 + a * math.pi / 2), math.sin(math.pi / 4 + a * math.pi / 2)
                q = (c * 7.5, y + s * 7.5)
                log(g, rng, "log_pale", (c * 0.6, y + s * 0.6, 11), (*q, over(*q) - 0.55), 0.34, 0.28, 7)
        else:  # Two trunks that cross at the top, so that the way to the seat stays free.
            for s in (-1, 1):
                foot, head = np.array((s * SHEAR, y + 0.42 * s, -0.4)), np.array((-s * 0.9, y + 0.42 * s, top + 4.2))
                log(g, rng, "log_dark", foot, head, 0.85, 0.5, 10, tip=0.8)
                cut = foot + (head - foot) * (top - 1) / (top + 4.6)
                block(k, (*foot[:2], 0), cut, 1.4)
                for t in (0.1, 0.35):
                    strap(g, foot + (head - foot) * t, head - foot, 0.9 - 0.35 * t, 0.42, sides=10)
            z = 13.5
            u = SHEAR + (-0.9 - SHEAR) * (z + 0.4) / (top + 4.6)
            log(g, rng, "log", (-u - 1.2, y, z), (u + 1.2, y, z), 0.42, 0.38, 8)
        g.lathe("strap", 0, y, [(2.0, top - 0.55), (2.0, top - 0.2), (0.9, top + 0.75), (0.7, top + 0.75)], 14)
        outposts.pennant(k, rng, 0, y, top + (5.2 if y == MASTS[-1] else 3.0), 5.0, "cloth_ochre" if y == MASTS[1] else "cloth_teal", 5.0, 2.4, 25)
    ys = (-38, -22, -6, 10, 26, 40)
    along = lambda y: float(np.interp(y, ys, [over(15.5, v) - 1.1 for v in ys]))
    for side in (-1, 1):  # Two rows of posts, and the trunks that go along over them.
        x = side * 15.5
        for y in ys:
            top = over(x, y) - 0.75
            log(g, rng, "log", (x, y, -0.4), (x, y, top), 0.62, 0.5, 9)
            block(k, (x, y, 0), (x, y, top), 1.0)
        for a, b in zip(ys, ys[1:]):
            log(g, rng, "log_pale", (x, a, over(x, a) - 1.1), (x, b, over(x, b) - 1.1), 0.36, 0.34, 7)
    for side in (-1, 1):  # The edge.
        n = 8
        for i in range(n + 1):
            y = -L / 2 + 0.4 + (L - 0.8) * i / n
            log(g, rng, "log_pale", (side * (W / 2 - 0.4), y, -0.4), (side * (W / 2 - 0.4), y, EDGE - 0.3), 0.36, 0.33, 7)
            log(g, rng, "log_pale", (side * (W / 2 - 0.2), y, EDGE - 1.2), (side * 15.5, y, along(y)), 0.24, 0.2, 6) if 0 < i < n else None
        log(g, rng, "log_pale", (side * (W / 2 - 0.4), -L / 2, EDGE - 0.75), (side * (W / 2 - 0.4), L / 2, EDGE - 0.75), 0.3, 0.3, 7)
        for y in (-L / 2 + 0.4, L / 2 - 0.4):
            for x in (9.0, 19.3):
                log(g, rng, "log_pale", (side * x, y, -0.4), (side * x, y, EDGE - 0.2), 0.36, 0.33, 7)
    for y in (-L / 2 + 0.4, L / 2 - 0.4):
        log(g, rng, "log_pale", (-W / 2, y, EDGE - 0.75), (W / 2, y, EDGE - 0.75), 0.3, 0.3, 7)
    for side in (-1, 1):  # Cords and stakes, as thick as a wrist.
        for i in range(9):
            y = -L / 2 + 0.4 + (L - 0.8) * i / 8
            e = side * (W / 2 + 8.4)
            rope(g, (side * (W / 2 + 1.3), y, EDGE - 1.2), (e, y, 0.8), 0.085)
            log(g, rng, "log", (e + side * 0.4, y, 1.7), (e - side * 0.4, y, -0.6), 0.32, 0.2, 7)


def big_walls(k, rng):
    g = k.ghost()
    x = W / 2 - 0.05

    def run(a, b, m=None):
        """A piece of wall from a to b, given as (x, y): the outside is at its right."""
        a, b = np.array(a, float), np.array(b, float)
        long = np.linalg.norm(b - a)
        d = (b - a) / long
        out = np.array((d[1], -d[0]))
        n = max(2, round(long / 1.25))
        grid = []
        for i in range(n + 1):
            p = a + d * long * i / n
            grid.append([(*(p + out * (0.16 * math.sin(i * 1.7) + 0.35 * (1 - j / 7) ** 2)), (EDGE - 0.25) * j / 7 - 0.1 * (j == 0)) for j in range(8)])
        cloth(g, m or "tent_leader", grid, 0.1, back="tent_inside")
        block(k, (*a, EDGE / 2), (*b, EDGE / 2), 0.5, EDGE, (0, 0, 1))
        for i in range(max(1, round(long / 2.4))):
            p = a + d * long * (i + rng.uniform(0.2, 0.8)) / max(1, round(long / 2.4)) + out * 0.9
            common.shapes.chunk(g, rng, "stone", p[0], p[1], 0, rng.uniform(0.8, 1.4), sink=0.15)

    y = L / 2 - 0.05
    n = 4
    for i in range(n):
        a, b = -y + 2 * y * i / n, -y + 2 * y * (i + 1) / n
        run((x, a), (x, b), "tent_leader_old" if i == 2 else None)
        run((-x, b), (-x, a), "tent_leader_old" if i == 1 else None)
    run((x, y), (0, y))
    run((0, y), (-x, y))
    run((-x, -y), (-6.6, -y))
    run((6.6, -y), (x, -y))
    for side in (-1, 1):  # The way in: two heavy curtains.
        a, b = (side * 6.4, -y - 0.5), (side * 10.6, -y - 0.75)
        drape(g, rng, "cloth_wine", *((a, b) if side > 0 else (b, a)), 0.12, EDGE - 0.35, tie=4.6, folds=4, deep=0.35, squeeze=0.5, side=1 if side > 0 else -1)
        g.box("cloth_ochre", side * 9.3 - 1.0, -y - 1.2, 4.45, side * 9.3 + 1.0, -y - 0.1, 4.75)


def antlers(k, at, s):
    """Of a big deer, on a piece of wood."""
    g = k.ghost()
    at = np.array(at, float)
    g.box("board_dark", at[0] - 0.55 * s, at[1] - 0.18, at[2] - 0.6 * s, at[0] + 0.55 * s, at[1] + 0.18, at[2] + 0.6 * s, 0.05)
    for u in (-1, 1):
        p = [at + np.array((u * x, y, z)) * s for x, y, z in ((0.2, -0.2, 0.3), (1.0, -0.5, 0.9), (2.1, -0.65, 1.7), (2.7, -0.5, 2.9), (2.6, -0.3, 4.0))]
        for i, (a, b) in enumerate(zip(p, p[1:])):
            g.rod("horn", a, b, (0.2 - 0.035 * i) * s, (0.165 - 0.035 * i) * s, sides=6)
        for i, (x, y, z) in enumerate(((-0.1, -0.5, 1.5), (0.1, -0.5, 1.7), (-0.9, -0.3, 1.5))):
            g.rod("horn", p[i + 1], p[i + 1] + np.array((u * x, y, z)) * s, 0.12 * s, 0.03, sides=5)


def porch(k, rng):
    """A roof before the door, over a floor of boards, with a fire at each side."""
    q = k.to(0, -L / 2)
    g = q.ghost()
    deck(q, rng, -11, -15, 11, -0.6, 0.55, w=1.4, along="x")
    for x in (-10, 0, 10):
        log(g, rng, "log", (x, -15.0, 0.12), (x, -0.6, 0.12), 0.3, sides=7)
    board(g, rng, "board_dark", (-8, -15.9, 0.18), (8, -15.9, 0.18), 1.5, 0.3)
    for s in (-1, 1):
        x = s * 9.6
        log(g, rng, "log_dark", (x, -13.6, -0.5), (x, -13.6, 13.5), 0.75, 0.62, 10, tip=1.4)
        block(q, (x, -13.6, 0), (x, -13.6, 12), 1.2)
        for z in (3.2, 9.8):
            strap(g, (x, -13.6, z), (0, 0, 1), 0.82, 0.4)
        # A plate of a car on each, and the horns over the way.
        g.box("scrap_rust" if s > 0 else "scrap_green", x - 1.45, -14.5, 4.4, x + 1.45, -14.2, 8.4, 0.06)
        for u, z in ((-1.1, 4.8), (1.1, 4.8), (-1.1, 8.0), (1.1, 8.0)):
            g.rod("iron_old", (x + u, -14.63, z), (x + u, -14.45, z), 0.13, sides=6)
        for i in range(4):
            u = s * (12.4 + i * 1.5)
            log(g, rng, BARK[i % 5], (u, -2.0 + 0.2 * (i % 2), -0.5), (u + s * 0.3, -5.0, 6.0 + 0.7 * (i % 3)), 0.42, 0.34, 7, tip=1.3)
        q.put("Torch", s * 13.4, -14.6, 0, 0)
        q.mark("Fire", s * 13.4, -14.6, 7, 0, size=1)
    log(g, rng, "log", (-11.6, -13.6, 11.5), (11.6, -13.6, 11.5), 0.52, 0.48, 9)
    antlers(q, (0, -14.2, 11.9), 1.25)
    grid = []
    for i in range(15):
        t = i / 14
        u = -11.8 + 23.6 * t
        line = []
        for j in range(9):
            v = j / 8
            z = 12.15 + (EDGE - 0.1 - 12.15) * v - 1.35 * math.sin(math.pi * v) * (0.6 + 0.4 * math.sin(math.pi * t))
            line.append((u, -15.2 + 14.9 * v, z - (0.9 if j == 0 else 0)))
        grid.append(line)
    cloth(g, "tent_ochre", grid, 0.1)
    for s in (-1, 1):  # Two long cloths, of one colour.
        w = 3.4
        rows = [[(s * 16.8 - w / 2 + w * i / 6, -0.75 - 0.12 * math.sin(i * 1.7 + j), EDGE - 1.5 - 6.2 * j / 6 - (0.8 * abs(math.sin(i * 1.9)) if j == 6 else 0)) for j in range(7)] for i in range(7)]
        cloth(g, "cloth_teal", rows, 0.05, flip=True)
        board(g, rng, "board_dark", (s * 16.8 - 2.1, -0.75, EDGE - 1.45), (s * 16.8 + 2.1, -0.75, EDGE - 1.45), 0.4, 0.25)
        g.rod("iron_old", (s * 16.8, -0.7, EDGE - 1.45), (s * 16.8, 0.6, EDGE - 1.0), 0.09, sides=6)


def hall(k, rng):
    """From the door: the table of the map, the seat of the chief, and behind the curtain his bed and the cage with the best loot."""
    g = k.ghost()
    deck(k, rng, -W / 2 + 0.7, -L / 2 + 0.3, W / 2 - 0.7, L / 2 - 0.7, 0.3, w=1.7, along="x", over=0)
    f = k.to(0, 0, 0.3)
    for i, y in enumerate((-40, -29.6, -19.2, -8.8)):
        f.put("Rug0", 0 if i else 0, y, 0, 90)
    for y in MASTS[:2]:
        f.put("WheelLamp", 0, y + 12.5, over(0, y + 12.5) - 0.3 - 0.45 - 7.0 - 3.6)
        g.rod("iron_old", (0, y + 12.5, over(0, y + 12.5) - 4.2), (0, y + 12.5, over(0, y + 12.5) - 0.1), 0.09, sides=6)
    # The council: a long table with the map of the plant.
    t = f.to(0, -15.5)
    for s in (-1, 1):
        t.put("PlankTable", 5.6 * 0 + s * 1.72, 0, 0, 90)
    t.put("MapSheet", 0.4, 0.4, 3.1, 90)
    t.put("Candles", -1.9, -3.1, 3.08, 0)
    t.put("Candles", 2.2, 3.2, 3.08, 60)
    for s in (-1, 1):
        t.put("LogBench", s * 5.2, 0, 0, 90)
    # The seat, on two steps, before the curtain.
    y = 11.0
    d = f.to(0, y)
    dg = d.ghost()
    for i, (w, l, z) in enumerate(((18, 11, 0.9), (14, 7.6, 1.8))):
        deck(d, rng, -w / 2, -l + 5.5, w / 2, 5.5, z, w=1.2, along="x", over=0)
        for v in (-l + 5.55, 5.4):
            board(dg, rng, "board_dark", (-w / 2, v, z - 0.5), (w / 2, v, z - 0.5), 0.85, 0.16, (0, 1, 0))
        for u in (-w / 2 + 0.05, w / 2 - 0.05):
            board(dg, rng, "board_dark", (u, -l + 5.5, z - 0.5), (u, 5.5, z - 0.5), 0.85, 0.16, (1, 0, 0))
    d.put("Rug2", 0, 1.6, 1.8, 0)
    throne(d.to(0, 2.4, 1.9), rng)
    for s in (-1, 1):
        d.put("Brazier", s * 7.4 + s * 3.6, -1.6, 0, 0)
        d.mark("Fire", s * 11, -1.6, 3, 0, size=1)
    chests.put(d, "Leader", -5.0, 3.2, 1.8, 0, level="Epic")
    d.mark("Leader", 0, -3.5, 1.8, 180)
    # The curtain that divides it, with a way at each side.
    for a, b, m in ((-13.5, -4.6, "cloth_wine"), (-4.8, 4.8, "cloth_ochre"), (4.6, 13.5, "cloth_wine")):
        drape(g, rng, m, (a, 18.4), (b, 18.4), 0.35, 13.2, folds=5, deep=0.42)
    log(g, rng, "log_pale", (-15.5, 18.4, 13.4), (15.5, 18.4, 13.4), 0.3, 0.3, 8)
    k.collide(-13.5, 18.1, 0.3, 13.5, 18.7, 13)
    for s in (-1, 1):
        fg = f.to(s * 20.5, 18.4).ghost()
        n = 9
        for i in range(n):
            log(fg, rng, "log_pale", (-4.0 + 8.0 * i / (n - 1) + s * 0.8, 0, -0.1), (-4.0 + 8.0 * i / (n - 1) + s * 0.8, 0, 8.3 + 0.5 * (i % 2)), 0.42, 0.38, 7)
        for z in (2.0, 6.8):
            log(fg, rng, "log_pale", (-4.4 + s * 0.8, 0.45, z), (4.8 + s * 0.8 - 0.4, 0.45, z), 0.2, sides=6)
        f.collide(s * 21.3 - 4.4, 18.0, 0, s * 21.3 + 4.4, 18.9, 8.5)
    # The sides of the hall: weapons, casks and what each raid left.
    for s in (-1, 1):
        f.put("Easel", s * 22.5, -34, 0, 90)
        f.mark("Container", s * 22.5, -34, 0, 90, prop="Easel")
        f.put(f"WoodShelf{int(s > 0)}", s * 27.6, -20, 0, -90 * s)
        f.mark("Container", s * 27.6, -20, 0, -90 * s, prop="WoodShelf")
        chests.put(f, "Scrap" if s > 0 else "Plank", s * 26.6, -11.5, 0, 90 * s)
        f.put("Cask", s * 26.8, -5.6)
        f.put("Cask", s * 26.6, -2.7)
        f.put("Cask", s * 24.0, -4.2)
        f.put("Bench" if s > 0 else "LogBench", s * 19.6, -20, 0, 90)
    chests.put(f, "Long", 25.8, 7.5, 0, 90, level="Rare")
    f.put("MilitaryCrate", -25.4, 6.5, 0, 88)
    f.mark("Container", -25.4, 6.5, 0, 88, prop="MilitaryCrate")
    private(f, rng)
    cage(f, rng)


def throne(k, rng):
    """A seat of a car on trunks, with the plates of others behind."""
    g = k.ghost()
    for x in (-1.9, 1.9):
        for y in (-1.3, 1.3):
            log(g, rng, "log_dark", (x, y, -0.1), (x, y, 3.6 if y < 0 else 7.6), 0.38, 0.34, 8, tip=0.0 if y < 0 else 0.9)
        log(g, rng, "log_dark", (x, -1.7, 3.55), (x, 1.5, 3.55), 0.36, 0.34, 8)
    board(g, rng, "board_dark", (-2.0, 0, 1.5), (2.0, 0, 1.5), 2.9, 0.35)
    g.box("hide_dark", -1.6, -1.4, 1.65, 1.6, 1.1, 2.35, 0.25)
    g.box("hide_dark", -1.6, 0.85, 2.2, 1.6, 1.45, 6.3, 0.25)
    g.box("fur", -1.75, -1.6, 2.3, 1.75, 0.9, 2.5, 0.1)
    for i, (a, l) in enumerate(((-62, 4.0), (-38, 5.2), (-15, 6.0), (15, 6.0), (38, 5.2), (62, 4.0))):  # Blades of a fan, or of a helicopter, around it.
        c, s = math.sin(math.radians(a)), math.cos(math.radians(a))
        p, q = np.array((c * 1.6, 1.72, 4.8 + s * 0.9)), np.array((c * l, 1.95, 4.8 + s * l))
        g.beam(("scrap_pale", "scrap_rust", "steel_dark")[i % 3], p, q, 0.85, 0.12, up=(0, 1, 0))
    antlers(k, (0, 1.35, 6.3), 0.8)
    k.collide(-2.2, -1.7, 0, 2.2, 1.9, 2.5)
    k.collide(-2.2, 0.8, 2.5, 2.2, 2.0, 7)


def private(f, rng):
    """Behind the curtain, at the west: where the chief sleeps."""
    g = f.ghost()
    b = f.to(-14, 38, 0, 0)
    bg = b.ghost()
    for x in (-3.4, 3.4):
        for y in (-4.4, 4.4):
            log(bg, rng, "log_dark", (x, y, 0), (x, y, 5.4 if y > 0 else 3.0), 0.42, 0.36, 8)
    for x in (-3.4, 3.4):
        board(bg, rng, "board_dark", (x, -4.4, 1.6), (x, 4.4, 1.6), 0.9, 0.3, (1, 0, 0))
    for z in (2.6, 4.2):
        board(bg, rng, "board_dark", (-3.4, 4.4, z), (3.4, 4.4, z), 1.2, 0.25, (0, 1, 0))
    board(bg, rng, "board_dark", (-3.4, -4.4, 1.7), (3.4, -4.4, 1.7), 1.0, 0.25, (0, 1, 0))
    bg.box("burlap", -3.2, -4.2, 1.3, 3.2, 4.2, 2.35, 0.25)
    bg.box("fur_dark", -3.35, -4.25, 2.25, 3.35, 1.8, 2.65, 0.18)
    for x in (-1.6, 1.6):
        bg.box("cloth_wine", x - 1.3, 2.3, 2.3, x + 1.3, 4.0, 2.95, 0.25)
    b.collide(-3.5, -4.5, 0, 3.5, 4.5, 2.6)
    chests.put(f, "Leader", -14, 31.4, 0, 0, level="Epic")
    f.put("Rug1", -20.5, 33.5, 0, 90)
    f.put("PlankTable", -26.0, 27.5, 0, 90)
    f.put("Candles", -26.0, 29.6, 3.08)
    f.put("FieldRadio", -26.4, 26.2, 3.08, -90)
    f.put("Stool", -22.8, 27.4, 0, 0)
    f.put("WoodShelf0", -24, 44.6, 0, 0)
    f.mark("Container", -24, 44.6, 0, 0, prop="WoodShelf")
    f.to(-20, 33).light(0, 0, 8.8, (1, 0.7, 0.38), 0.7, 24)
    f.put("Lantern", -15.0, 26.0, over(-15.5, 26) - 1.1 - 0.35 - 0.3 - 2.2)
    f.mark("Bed", -14, 38, 0, 0)


def cage(f, rng):
    """At the east: bars of trunks and a gate, for what the chief keeps for himself."""
    c = f.to(16.5, 34.5)
    g = c.ghost()
    x, y, h = 10.0, 9.4, 8.2
    gate = (-2.6, 2.6)

    def bars(a, b, gap=None):
        a, b = np.array(a, float), np.array(b, float)
        long = np.linalg.norm(b - a)
        d = (b - a) / long
        n = round(long / 1.3)
        for i in range(n + 1):
            s = long * i / n
            if gap and gap[0] < s - long / 2 < gap[1]:
                continue
            p = a + d * s
            log(g, rng, "log_dark" if i % 4 == 0 else "log_pale", (*p, 0), (*p, h), 0.26 if i % 4 else 0.42, sides=6)
        for z in (0.5, 4.0, h - 0.5):
            if gap and z < 7:
                for p, q in ((a, a + d * (long / 2 + gap[0])), (a + d * (long / 2 + gap[1]), b)):
                    log(g, rng, "log_pale", (*p, z), (*q, z), 0.24, sides=6)
            else:
                log(g, rng, "log_pale", (*a, z), (*b, z), 0.24, sides=6)
        if gap:
            for p, q in ((a, a + d * (long / 2 + gap[0])), (a + d * (long / 2 + gap[1]), b)):
                block(c, (*p, h / 2), (*q, h / 2), 0.5, h, (0, 0, 1))
        else:
            block(c, (*a, h / 2), (*b, h / 2), 0.5, h, (0, 0, 1))

    bars((-x, -y), (x, -y), gate)
    bars((x, -y), (x, y))
    bars((x, y), (-x, y))
    bars((-x, y), (-x, -y))
    door = c.to(-2.6, -y, 0, -98)  # Its gate, open.
    dg = door.ghost()
    for i in range(5):
        log(dg, rng, "log_pale", (0.2 + i * 1.15, 0, 0.4), (0.2 + i * 1.15, 0, 7.2), 0.22, sides=6)
    for z in (1.0, 3.8, 6.6):
        dg.box("strap", 0, -0.32, z - 0.2, 4.9, -0.2, z + 0.2)
    dg.box("iron_old", 4.0, -0.5, 3.3, 5.0, -0.15, 4.4, 0.05)
    door.collide(0, -0.3, 0.2, 5.0, 0.3, 7.2)
    c.mark("Gate", 0, -y, 0, 0, width=5.2, title="Cage")
    chests.put(c, "Leader", 0, 6.8, 0, 0, level="Legendary")
    chests.put(c, "Long", -7.9, 0.9, 0, -90, level="Rare")
    chests.put(c, "Long", 7.9, 1.6, 0, 90, level="Rare")
    chests.put(c, "Scrap", 7.6, -5.6, 0, 90)
    c.put("MilitaryCrate", -6.8, 7.2, 0, 0)
    c.mark("Container", -6.8, 7.2, 0, 0, prop="MilitaryCrate")
    c.put("SackPile", 6.6, 7.4, 0, 0)
    c.put("Lantern", 0, 0, h - 0.5 - 0.24 - 2.2)
    log(g, rng, "log_pale", (-x, 0, h - 0.45), (x, 0, h - 0.45), 0.24, sides=6)


def show(k):
    import gear

    gear.props(k.store)
    chests.props(k.store)
    rng = np.random.default_rng(8)
    for i, (what, kind, mat, floor) in enumerate((("sleep", "ridge", "tent_olive", "boards"), ("armory", "hoop", "tent_sand", "earth"), ("eat", "ridge", "tent_grey", "earth"), ("store", "hoop", "tent_brown", "boards"))):
        tent(k.to(i * 32, 0), rng, what, kind=kind, mat=mat, floor=floor, up=((1, 1),) if i == 2 else ())


def showleader(k):
    import gear

    gear.props(k.store)
    chests.props(k.store)
    leader(k, np.random.default_rng(8))
