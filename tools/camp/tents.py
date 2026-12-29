"""The long tents, and the giant one of the chief. The canvas is that of the army, and of whatever they found; what holds it is wood.

A tent lies along y, with its door at -y. Inside of each one there is something different: see inside().
"""

import math

import numpy as np

import chests
import common  # noqa: F401
import layout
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


def tent(k, rng, what, w=19, long=44, kind="ridge", mat="tent_olive", floor="earth", both=False, up=(), wall=6.0, ridge=13.6, door=DOOR, posts=False):
    """posts: a row of them at each side of the middle, for the widest."""
    s = Shape(w, wall, ridge, kind)
    bays = max(3, round(long / 11))
    point = skin(k, rng, s, long, mat, bays)
    walls(k, rng, s, long, mat, bays, up)
    gable(k, rng, s, -long / 2 + 0.05, mat, door, -1)
    gable(k, rng, s, long / 2 - 0.05, mat, door if both else 0, 1)
    frames(k, rng, s, long, bays, door)
    if posts:
        for i in range(1, bays):
            for side in (-1, 1):
                u, v = side * w / 4, -long / 2 + long * i / bays + 0.24 * side
                log(k.ghost(), rng, "log", (u, v, -0.4), (u, v, s.at(u) - 0.8), 0.42, 0.36, sides=8)
                block(k, (u, v, 0), (u, v, s.at(u) - 1), 0.8)
    guys(k, rng, s, long, bays, up)
    g = k.ghost()
    if floor == "boards":
        deck(k, rng, -w / 2 + 0.7, -long / 2 + 0.8, w / 2 - 0.7, long / 2 - 0.8, 0.3, along="x", w=1.45, over=0.0)
    elif floor == "rugs":
        for i, y in enumerate(np.arange(-long / 2 + 6, long / 2 - 4, 10.6)):
            k.put(f"Rug{i % 3}", rng.uniform(-0.6, 0.6), y, 0.0, 90 + rng.uniform(-4, 4))
    z = 0.3 if floor == "boards" else 0.0
    lamps(k, s, long, bays, posts)
    INSIDE[what](k.to(0, 0, z), rng, w / 2 - 0.9, long / 2 - 0.9)
    k.mark("Tent", 0, 0, 0, 0, use=what, wide=w, long=long)


def lamps(k, s, long, bays, big=False):
    """From the bar of every second frame."""
    z = s.wall + (s.ridge - s.wall) * 0.52 - 0.6 if s.kind == "ridge" else s.ridge - 0.54
    for i in range(1, bays, 2 if bays > 3 else 1):
        y = -long / 2 + long * i / bays
        k.put("WheelLamp", 0, y + long / bays / 2, s.ridge - 0.8 - 6.95) if big else k.put("Lantern", 0, y, z - 0.2 - 2.18)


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


def feast(k, rng, x, y):
    """Where all of them eat at once: four rows of tables, and at the end the counter where it is served."""
    step = 2 * (y + 0.9) / 7
    for i in range(1, 6):
        v = -y - 0.9 + step * (i + 0.5)
        for u in (-15, -6, 6, 15):
            k.put("PlankTable", u, v, 0, 90)
            for s in (-1, 1):
                k.put("LogBench", u + s * 2.75, v, 0, 90)
            some = (("Cans", 1.7), ("Candles", -0.6), ("Basket", -2.7)) if (i + (u > 0)) % 2 else (("Candles", 1.4), ("Cans", -1.8))
            for name, d in some:
                k.put(name, u + rng.uniform(-0.3, 0.3), v + d, 3.08, rng.uniform(0, 360))
    v = y - 6.2
    for u in (-12.6, -4.2, 4.2, 12.6):  # The counter.
        k.put("PlankTable", u, v, 0, 0)
    g = k.ghost()
    for u, r in ((-10.4, 1.25), (-3.2, 1.0), (5.4, 1.25)):  # Pots.
        g.lathe("iron_old", u, v, [(0, 3.06), (r * 0.75, 3.06), (r, 3.6), (r * 0.96, 4.6), (r * 1.08, 4.7), (r * 0.95, 4.75), (r * 0.84, 4.6), (r * 0.84, 4.1), (0, 4.1)], 14)
        g.lathe("soil", u, v, [(r * 0.86, 4.32), (0, 4.36)], 14)
    for u, name in ((-14.6, "Basket"), (-6.0, "Cans"), (2.6, "Basket"), (10.6, "Basket"), (13.0, "Candles"), (15.2, "Cans")):
        k.put(name, u, v, 3.08, 30 * u)
    for i, u in enumerate((-13.4, -5.2, 5.2, 13.4)):  # Behind it, against the end.
        k.put(f"WoodShelf{i % 2}", u, y - 0.2, 0, 0)
        k.mark("Container", u, y - 0.2, 0, 0, prop="WoodShelf")
    for u, w in ((0, -1.4), (-18.8, -1.6), (18.8, -1.6)):
        k.put("Cask", u, y + w)
    chests.put(k, "Scrap", -x + 1.6, y - 8.8, 0, -90)
    chests.put(k, "Plank", x - 1.6, y - 8.8, 0, 90)
    chests.put(k, "Plank", -14.6, -y + 1.9, 0, 180)
    for u in (12.0, 15.4):
        k.put("Cask", u, -y + 1.7)
    k.put("SackPile", -9.4, -y + 1.8, 0, 0)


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


INSIDE = {"sleep": sleep, "ground": ground, "armory": armory, "store": store, "care": care, "eat": eat, "feast": feast, "craft": craft}


import captives  # noqa: E402  It uses nothing of here but tent().

INSIDE.update(prison=captives.prison, pens=captives.pens)


def show(k):
    import gear

    gear.props(k.store)
    chests.props(k.store)
    rng = np.random.default_rng(8)
    for i, (what, kind, mat, floor) in enumerate((("sleep", "ridge", "tent_olive", "boards"), ("armory", "hoop", "tent_sand", "earth"), ("eat", "ridge", "tent_grey", "earth"), ("store", "hoop", "tent_brown", "boards"))):
        tent(k.to(i * 32, 0), rng, what, kind=kind, mat=mat, floor=floor, up=((1, 1),) if i == 2 else ())


def showfeast(k):
    import gear

    gear.props(k.store)
    chests.props(k.store)
    tent(k, np.random.default_rng(3), **layout.FEAST)
