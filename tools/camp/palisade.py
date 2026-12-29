"""The wall of sharpened trunks, what they mended it with, its two gates and the walk behind the west one."""

import math

import numpy as np

import common  # noqa: F401
import kit
import layout
import outposts
from outposts import SCRAP, flight, parapet, railing
from timber import BARK, WORN, beam, block, board, cloth, deck, drape, log, strap, tilt

LOW, TALL = 13.2, 16.4
STEP = 1.86  # From the middle of a trunk to that of the next one.


def side(k, rng, a, b, first=True):
    """A straight piece of the wall. The camp is at its left."""
    a, b = np.array(a, float), np.array(b, float)
    long = np.linalg.norm(b - a)
    q = k.to(*a, 0, math.degrees(math.atan2(*(b - a)[::-1])))
    g = q.ghost()
    n = round(long / STEP)
    step = long / n
    for i in range(0 if first else 1, n + 1):
        r = rng.uniform(0.86, 1.06)
        x, y = i * step, rng.uniform(-0.12, 0.12)
        h = rng.uniform(LOW, TALL)
        log(g, rng, BARK[rng.integers(len(BARK))], (x, y, -0.6), (x + rng.uniform(-0.25, 0.25), y + rng.uniform(-0.25, 0.2), h), r, r * 0.86, 8, tip=rng.uniform(1.8, 2.8), ends=False)
    q.collide(-0.5, -0.9, -1, long + 0.5, 0.9, LOW - 1.5)
    m = max(1, round(long / 21))
    for z in (4.2, 9.6):  # Trunks along it, and the props that hold it.
        for i in range(m):
            s = long / m
            y = 1.25 + 0.1 * (i % 2)
            log(g, rng, "log", (i * s - 0.4, y, z + rng.uniform(-0.25, 0.25)), ((i + 1) * s + 0.4, y, z + rng.uniform(-0.25, 0.25)), 0.42, 0.36, sides=7)
    n = max(1, round(long / 14))
    for i in range(n):
        x = (i + 0.5) * long / n
        log(g, rng, BARK[i % 5], (x, 6.2, -0.4), (x, 1.5, 9.9), 0.46, 0.38, sides=7)
        block(q, (x, 6.0, 0), (x, 1.5, 9.8), 0.7)
        for z in (4.2, 9.6):
            for u in (x - 3.2, x + 3.4):
                g.box("strap", u - 0.16, 0.6, z - 0.62, u + 0.16, 1.85, z + 0.62)
    return q, long


def mended(q, rng, long, many):
    """Sheets, doors and hoods over the places where a trunk failed, on the outside."""
    g = q.ghost()
    for i in range(many):
        x = long * (i + rng.uniform(0.25, 0.75)) / many
        w, h, z = rng.uniform(4.5, 8), rng.uniform(5, 8.5), rng.uniform(0.0, 2.2)
        m = SCRAP[rng.integers(len(SCRAP))]
        p = g.to(x, -1.16, z).tilt(tilt(rng.uniform(-6, 6), "y"))
        if m in ("scrap_zinc", "scrap_red"):
            p.tilt(tilt(90)).wavy(m, -w / 2, w / 2, 0, h, lambda x: 0, 0.9, 0.18, 0.06)
        else:
            p.box(m, -w / 2, -0.1, 0, w / 2, 0.06, h, 0.03)
        for u in (-w / 2 + 0.35, w / 2 - 0.35):
            for v in (0.4, h - 0.4):
                p.rod("iron_old", (u, 0.6, v), (u, -0.22, v), 0.13, sides=6)
        if rng.random() < 0.6:
            for v in (h * 0.3, h * 0.72):
                board(p, rng, WORN[rng.integers(len(WORN))], (-w / 2 - 1, -0.3, v), (w / 2 + 1, -0.3, v + rng.uniform(-0.5, 0.5)), 0.85, 0.2, (0, 1, 0))


def spikes(k, rng, x, y, yaw, long=11.0):
    """Sharpened trunks crossed on a bar, that stop vehicles before the gates."""
    q = k.to(x, y, 0, yaw)
    g = q.ghost()
    log(g, rng, "log", (-long / 2, 0, 2.2), (long / 2, 0, 2.2), 0.4, 0.36, sides=7)
    n = round(long / 2.1)
    for i in range(n):
        x = -long / 2 + 0.9 + i * (long - 1.8) / (n - 1)
        s = 1 if i % 2 else -1
        log(g, rng, BARK[rng.integers(len(BARK))], (x, s * 2.6, -0.25), (x + rng.uniform(-0.2, 0.2), -s * 2.5, 4.9), 0.33, 0.27, 7, tip=1.2)
    q.collide(-long / 2, -1.6, 0, long / 2, 1.6, 4.0)


def leaf(k, rng, w, h, s=1):
    """Half of a gate, from its hinge along x: trunks split in two, crossed boards and plates. s: the side of its boards, 1 for +y."""
    g = k.ghost()
    n = round(w / 1.35)
    q = w / n
    side = lambda y0, y1: (min(s * y0, s * y1), max(s * y0, s * y1))
    for i in range(n):
        x = (i + 0.5) * q
        board(g, rng, ("board", "board_dark", "board_grey")[rng.integers(3)], (x, 0, 0.35), (x, 0, h + rng.uniform(-0.35, 0.45)), q - 0.05, 0.42, (0, 1, 0), rough=0.12)
    band = side(-0.3, -0.2)
    for z in (1.8, h * 0.52, h - 1.7):
        board(g, rng, "board_dark", (0.1, 0.38 * s, z), (w - 0.1, 0.38 * s, z), 1.0, 0.36, (0, 1, 0))
        g.box("strap", -0.3, band[0], z - 0.3, w * 0.55, band[1], z + 0.3)
        g.rod("iron_old", (-0.05, 0.0, z - 0.6), (-0.05, 0.0, z + 0.6), 0.26, sides=8)
    board(g, rng, "board_dark", (0.6, 0.4 * s, 2.4), (w - 0.6, 0.4 * s, h * 0.5), 0.8, 0.3, (0, 1, 0))
    plate = side(-0.36, -0.2)
    g.box("scrap_rust", w * 0.35, plate[0], 0.8, w - 0.3, plate[1], 3.9)
    g.box("scrap_green", 0.7, plate[0], h * 0.56, w * 0.62, plate[1], h * 0.56 + 3.1)
    for x, z in ((w * 0.35 + 0.3, 1.1), (w - 0.6, 1.1), (w * 0.35 + 0.3, 3.6), (w - 0.6, 3.6), (1.0, h * 0.56 + 0.3), (1.0, h * 0.56 + 2.8)):
        g.ball("iron_old", x, -0.36 * s, z, 0.12, 6, 3)
    k.collide(0, -0.5, 0.2, w, 0.5, h)


def gate(k, rng, wide, high=17.5, cloth_="cloth_ochre", name="West"):
    """Two leaves, open inwards. The camp is at +y, and the middle of the way at the origin."""
    g = k.ghost()
    half = wide / 2
    for s in (-1, 1):
        x = s * (half + 1.1)
        for y in (-1.0, 1.2):
            log(g, rng, "log_dark", (x, y, -0.8), (x, y, high + 2.2 + 0.5 * y), 1.1, 0.95, 10, tip=1.8)
        k.collide(x - 1.0, -2, 0, x + 1.0, 2.2, high + 1)
        for z in (3.5, 9.5, 15.0):
            g.box("strap", x - 1.25, -2.25, z - 0.25, x + 1.25, 2.4, z + 0.25)
        leaf(k.to(s * (half - 0.05), 1.7, 0, 90 + 5 * s), rng, half - 0.4, 13.0, -s)
    for y, z in ((-1.0, high - 1.2), (1.2, high - 0.4)):
        log(g, rng, "log", (-half - 3.6, y, z), (half + 3.6, y, z + 0.3), 0.75, 0.66, 9)
    k.collide(-half - 3, -1.7, high - 2.0, half + 3, 1.9, high + 0.4)
    grid = []  # A plain cloth from the beam, torn below.
    w, h = wide * 0.42, 5.0
    for i in range(13):
        t = i / 12
        torn = 0.9 * abs(math.sin(i * 2.3)) + 0.4 * math.sin(i * 0.9)
        grid.append([(-w / 2 + w * t, -1.95 - 0.22 * math.sin(t * 9 + v) * v / 5, high - 1.4 - (h - torn) * v / 5) for v in range(6)])
    cloth(g, cloth_, grid, 0.06, flip=True)
    board(g, rng, "board_dark", (-w / 2 - 0.4, -1.84, high - 1.3), (w / 2 + 0.4, -1.84, high - 1.3), 0.5, 0.2, (0, 1, 0))
    for s in (-1, 1):
        k.put("Lantern", s * (half - 3.0), 1.2, high - 1.0 - 2.2 + 0.22)
    k.mark("Gate", 0, 0, 0, 0, width=wide, title=name)


def west(k, rng):
    """The main way in: a tower at each side, and a bridge from one to the other over the gate."""
    x, y, wide = layout.WEST
    q = k.to(x, y, 0, -90)  # The camp is at +y of this frame; its +x is the south.
    gate(q, rng, wide)
    d = wide / 2 + 12.6
    for s in (-1, 1):
        outposts.tower(q.to(s * d, 14.5, 0, 0), rng, 1 + s, loot="Scrap" if s > 0 else "Plank", sheet="scrap_red" if s > 0 else "scrap_zinc")
    # The walk behind the wall, at each side of the towers.
    for s, long in ((-1, 44), (1, 28)):
        a, b = sorted((s * (d + 13.5), s * (d + 13.5 + long)))
        walk(q, rng, a, b, first=s > 0)


def walk(q, rng, a, b, first):
    """A walkway behind the wall, 9.6 up, from x = a to b, with its stairs at the end that is farther from the gate."""
    z, y0, y1 = 9.6, 2.0, 7.4
    g = q.ghost()
    deck(q, rng, a, y0, b, y1, z, along="y", w=1.3, over=0.25)
    for y in (2.7, 4.7, 6.7):  # What the boards lie on.
        log(g, rng, "log_pale", (a - 0.2, y, z - 0.4), (b + 0.2, y, z - 0.4), 0.21, sides=6)
    n = round((b - a) / 9)
    for i in range(n + 1):
        x = a + 0.4 + (b - a - 0.8) * i / n
        log(g, rng, BARK[i % 5], (x, y1 - 0.4, -0.4), (x, y1 - 0.4, z - 0.2), 0.42, sides=7)
        block(q, (x, y1 - 0.4, 0), (x, y1 - 0.4, z), 0.7)
        log(g, rng, "log_pale", (x, 1.4, z - 0.86), (x, y1 + 0.3, z - 0.86), 0.32, sides=7)
        if i < n:
            log(g, rng, "log_pale", (x, y1 - 0.4, z - 3.6), (x + 3.2, y1 - 0.4, z - 0.5), 0.2, sides=6)
    e = b if first else a
    s = 1 if first else -1
    railing(q, rng, (a, y1 - 0.1), (b, y1 - 0.1), z)
    railing(q, rng, (a if first else b, y0), (a if first else b, y1), z)
    flight(q, rng, e + s * 11, e, y0 + 0.5, y1 - 0.2, 0, z, y1 - 0.2)


def south(k, rng):
    x, y, wide = layout.SOUTH
    q = k.to(x, y, 0, 0)
    gate(q, rng, wide, 16.5, "cloth_teal", "South")
    outposts.tower(q.to(wide / 2 + 13.2, 14.5, 0, 0), rng, 3, "cloth_teal", "Plank", "scrap_green")


def corners(k, rng):
    for i, (x, y, yaw, loot) in enumerate(layout.TOWERS):
        outposts.tower(k.of(f"Campamento torre {i + 1}").to(x, y, 0, yaw), rng, i, ("cloth_ochre", "cloth_teal")[i % 2], loot, SCRAP[i], 0.35)


def build(k):
    rng = np.random.default_rng(31)
    w = k.of("Campamento empalizada")
    for run in layout.WALL:
        for i, (a, b) in enumerate(zip(run, run[1:])):
            q, long = side(w, rng, a, b, i == 0)
            mended(q, rng, long, max(1, round(long / 34)))
    west(k.of("Campamento puerta oeste"), rng)
    south(k.of("Campamento puerta sur"), rng)
    corners(k, rng)
    p = k.of("Campamento defensas")
    x, y, wide = layout.WEST
    for dx, dy, yaw in ((-20, 25, 74), (-19, -24, 104), (-38, 13, 80), (-41, -17, 98)):
        spikes(p, rng, x + dx, y + dy, yaw)
    x, y, wide = layout.SOUTH
    for dx, dy, yaw in ((-21, -17, 8), (20, -18, -10)):
        spikes(p, rng, x + dx, y + dy, yaw)


def show(k):
    import chests
    import gear

    gear.props(k.store)
    chests.props(k.store)
    build(k)
