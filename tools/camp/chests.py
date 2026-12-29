"""The chests of the camp, that hold its loot. Each is two props: the box and its lid, that turns around the back edge when a player
opens it. They look to -y, and stand on z = 0.

    Plank    what each mercenary has at the foot of his bed: boards and iron bands
    Scrap    the same, mended with plates of cars and signs
    Long     for long weapons
    Leader   the one of the chief: domed, with brass
"""

import math

import numpy as np

import common  # noqa: F401
import kit
import response
from furniture import rifle
from timber import beam, board, tilt

# name: wide, deep, high of the box, how high its lid is, wall
SIZES = {"Plank": (4.6, 2.7, 2.1, 0.75, 0.22), "Scrap": (5.2, 2.9, 2.3, 0.5, 0.22), "Long": (8.0, 2.5, 1.9, 0.45, 0.22), "Leader": (7.0, 3.9, 2.9, 1.7, 0.3)}
OPEN = 108


def box(p, rng, kind, wood):
    """Walls of boards that go along, with an empty inside."""
    w, d, h, _, t = SIZES[kind]
    g, x, y = p.ghost(), w / 2, d / 2
    rows = 3 if h < 2.6 else 4
    s = (h - 0.2) / rows
    for i in range(rows):
        z = 0.2 + s * (i + 0.5)
        for v in (-y + t / 2, y - t / 2):
            board(g, rng, wood, (-x, v, z), (x, v, z), s - 0.03, t, (0, 1, 0))
        for u in (-x + t / 2, x - t / 2):
            board(g, rng, wood, (u, -y + t, z), (u, y - t, z), s - 0.03, t * 0.96, (1, 0, 0))
    n = 3
    for i in range(n):
        q = -y + (i + 0.5) * d / n
        board(g, rng, wood, (-x, q, 0.14), (x, q, 0.14), d / n - 0.02, 0.24)
    for u in (-x + 0.45, x - 0.45):
        beam(g, rng, "board_dark", u - 0.25, -y + 0.1, 0, u + 0.25, y - 0.1, 0.06)
    p.collide(-x, -y, 0, x, y, h)
    return x, y, h, t


def bands(g, x, y, h, at, w=0.34, mat="strap", studs=True):
    """Iron bands up the front and the back, with their nails."""
    for u in at:
        for s in (-1, 1):
            g.box(mat, u - w / 2, s * y - 0.05, 0.04, u + w / 2, s * y + 0.05, h)
            if studs and s < 0:
                for z in np.linspace(0.3, h - 0.25, 4):
                    g.ball("iron_old", u, s * y - 0.04, z, 0.07, 6, 3)
        g.box(mat, u - w / 2, -y, -0.0, u + w / 2, y, 0.05)


def corners(g, x, y, h, mat, w=0.42, t=0.05):
    for a in (-1, 1):
        for b in (-1, 1):
            g.box(mat, a * x - (w if a > 0 else 0.05), b * y - 0.05, 0.02, a * x + (0.05 if a > 0 else w), b * y + 0.05, h)
            g.box(mat, a * x - 0.05, b * y - (w if b > 0 else 0.05), 0.02, a * x + 0.05, b * y + (0.05 if b > 0 else w), h)


def handle(g, x, z, s, mat="iron_old", w=0.55):
    """A bar at a side, between its two plates."""
    for v in (-w, w):
        g.box(mat, s * x - 0.02 if s > 0 else -x - 0.22, v - 0.12, z - 0.14, s * x + 0.22 if s > 0 else -x + 0.02, v + 0.12, z + 0.14)
    g.rod(mat, (s * (x + 0.17), -w, z), (s * (x + 0.17), w, z), 0.09, sides=8)


def hinges(g, at, d, mat="strap", drop=0.0):
    for u in at:
        g.rod(mat, (u - 0.28, 0.06, 0), (u + 0.28, 0.06, 0), 0.09, sides=8)


def props(store):
    if "ChestPlank" in store.props:
        return
    rng = np.random.default_rng(12)

    def new(kind):
        b, l = kit.prop(store, "Chest" + kind), kit.prop(store, "ChestLid" + kind)
        return b, l

    # ---------------------------------------------------------------- Of boards
    b, l = new("Plank")
    x, y, h, t = box(b, rng, "Plank", "board")
    g = b.ghost()
    bands(g, x, y, h, (-1.45, 1.45))
    for s in (-1, 1):
        handle(g, x, 1.3, s)
    g.box("strap", -0.35, -y - 0.07, 1.25, 0.35, -y, 1.95)
    g.rod("iron_old", (0, -y - 0.16, 1.55), (0, -y, 1.55), 0.12, sides=8)
    g.box("straw", -x + t, -y + t, 0.26, x - t, y - t, 0.62)
    g.to(-0.9, 0.1, 0.6, 12).box("cloth_grey", -0.8, -0.6, 0, 0.8, 0.6, 0.5, 0.14)
    for u, v, m in ((0.7, 0.3, "steel_red"), (1.25, 0.1, "steel_light"), (1.0, -0.55, "steel_light"), (1.75, 0.45, "steel_red")):
        g.rod(m, (u, v, 0.6), (u, v, 1.25), 0.24, sides=10)
    lid(l, rng, "Plank", "board", (-1.45, 1.45), "strap")
    # ---------------------------------------------------------------- Mended with scrap
    b, l = new("Scrap")
    x, y, h, t = box(b, rng, "Scrap", "board_grey")
    g = b.ghost()
    g.box("scrap_green", -x - 0.03, -y - 0.06, 0.25, -0.35, -y, h - 0.35)
    g.box("scrap_rust", 0.55, -y - 0.08, 0.7, x + 0.04, -y, h - 0.02)
    g.box("scrap_pale", -x - 0.06, -y + 0.3, 0.5, -x, y - 0.5, h - 0.2)
    for u in (-x + 0.2, -0.55, 0.75, x - 0.2):
        for z in (0.85 if u > 0 else 0.42, h - 0.55 if u < 0 else h - 0.2):
            g.ball("iron_old", u, -y - 0.06, z, 0.075, 6, 3)
    corners(g, x, y, h, "strap", 0.3)
    for s in (-1, 1):
        handle(g, x + 0.04, 1.35, s, "steel_dark")
    g.box("steel_dark", -0.25, -y - 0.12, 1.2, 0.35, -y, 2.0)
    g.box("ammo", -2.2, -0.9, 0.26, -0.5, 0.9, 1.35, 0.06)
    g.to(1.0, 0.1, 0.26, -14).box("canvas_grey", -1.0, -0.8, 0, 1.0, 0.8, 0.85, 0.2)
    g.box("straw", -x + t, -y + t, 0.26, x - t, y - t, 0.36)
    lid(l, rng, "Scrap", "board_grey", (-1.8, 1.8), "strap", ("scrap_zinc", "scrap_green"))
    # ---------------------------------------------------------------- Of long weapons
    b, l = new("Long")
    x, y, h, t = box(b, rng, "Long", "board_dark")
    g = b.ghost()
    bands(g, x, y, h, (-2.7, 0, 2.7))
    corners(g, x, y, h, "strap", 0.3)
    for s in (-1, 1):
        handle(g, x, 1.2, s)
    for u in (-1.5, 1.5):
        g.box("strap", u - 0.25, -y - 0.09, 1.2, u + 0.25, -y, 1.8)
    g.box("straw", -x + t, -y + t, 0.26, x - t, y - t, 0.95)
    for i, v in enumerate((-0.45, 0.45)):  # Lying on the straw: rifle() draws them on a wall.
        q = g.to(0.1 - 0.3 * i, v, 0.95).tilt(tilt(-90))
        rifle(q, 0, 0, 0, 5.4, i, "steel_dark", "wood_dark" if i else "plastic_dark")
    lid(l, rng, "Long", "board_dark", (-2.7, 0, 2.7), "strap")
    # ---------------------------------------------------------------- Of the chief
    b, l = new("Leader")
    x, y, h, t = box(b, rng, "Leader", "chest_red")
    g = b.ghost()
    for v in (-y - 0.02, y + 0.02):
        beam(g, rng, "board_dark", -x - 0.16, v - 0.16, 0, x + 0.16, v + 0.16, 0.34)
    for u in (-x, x):
        beam(g, rng, "board_dark", u - 0.16, -y + 0.14, 0, u + 0.16, y - 0.14, 0.34)
    for a, c in ((-x + 0.6, -1.0), (1.0, x - 0.6)):  # Leather between the bands.
        g.box("hide_dark", a, -y - 0.05, 0.55, c, -y, h - 0.25)
        for u in np.linspace(a + 0.15, c - 0.15, 6):
            for z in (0.68, h - 0.38):
                g.ball("brass_old", u, -y - 0.05, z, 0.06, 6, 3)
    corners(g, x, y, h, "brass_old", 0.55)
    bands(g, x, y, h, (-0.8, 0.8), 0.3, "brass_old", False)
    g.box("brass_old", -x - 0.06, -y - 0.06, h - 0.16, x + 0.06, -y + 0.02, h)
    g.box("iron_old", -0.5, -y - 0.14, 1.5, 0.5, -y, 2.75, 0.05)
    g.rod("brass_old", (0, -y - 0.2, 2.05), (0, -y - 0.1, 2.05), 0.2, sides=12)
    for s in (-1, 1):
        handle(g, x, 1.9, s, "brass_old", 0.8)
    g.box("cloth_wine", -x + t, -y + t, 0.3, x - t, y - t, 1.35)
    for u, v, z, a in ((-2.2, 0.2, 1.35, 8), (-2.1, 0.1, 1.95, -10)):
        g.to(u, v, z, a).box("ammo", -0.85, -0.6, 0, 0.85, 0.6, 0.6, 0.05)
    g.to(1.6, -0.4, 1.35, 22).box("case", -1.3, -0.75, 0, 1.3, 0.75, 0.55, 0.08)
    for i in range(9):
        a, r = i * 2.4, 0.18 + 0.09 * i
        g.rod("brass_old", (math.cos(a) * r, 0.9 + math.sin(a) * r * 0.4, 1.35), (math.cos(a) * r, 0.9 + math.sin(a) * r * 0.4, 1.95), 0.12, 0.1, 8)
    lid(l, rng, "Leader", "chest_red", (-0.8, 0.8), "brass_old")


def lid(p, rng, kind, wood, at, iron, plates=()):
    """Its origin is the line that it turns around: it goes from there to -y. Flat, or domed in five boards."""
    w, d, _, rise, t = SIZES[kind]
    g, x = p.ghost(), w / 2 + 0.04
    if rise < 0.7:
        n = 3
        for i in range(n):
            v = -d + (i + 0.5) * d / n
            board(g, rng, wood, (-x, v, 0.16), (x, v, 0.16), d / n - 0.02, 0.24)
        for a, b, c, e in ((-x, -d - 0.05, x, -d + 0.2), (-x, -0.2, x, 0.03), (-x, -d, -x + 0.2, 0), (x - 0.2, -d, x, 0)):
            beam(g, rng, wood, a, b, 0, c, e, 0.06)
        profile = [(-d - 0.05, 0.28), (0.03, 0.28)]
        for i, m in enumerate(plates):
            g.box(m, (-x + 0.3, 0.4)[i], -d + 0.25, 0.27, (0.1, x - 0.3)[i], -0.3 - 0.3 * i, 0.35)
    else:
        n = 6
        angles = [math.pi * i / n for i in range(n + 1)]
        base = 0.12
        arc = [(-d / 2 - math.cos(a) * (d / 2 + 0.03), base + math.sin(a) * (rise - base)) for a in angles]
        for (y0, z0), (y1, z1) in zip(arc, arc[1:]):
            long = math.hypot(y1 - y0, z1 - z0)
            up = np.array((0, -(z1 - z0), y1 - y0)) / long
            c = np.array((0, (y0 + y1) / 2, (z0 + z1) / 2)) - up * 0.1
            board(g, rng, wood, c + (-x, 0, 0), c + (x, 0, 0), long + 0.04, 0.2, tuple(up))
        for v in (-d + 0.06, -0.06):
            beam(g, rng, wood, -x, v - 0.1, 0, x, v + 0.1, 0.18)
        for s in (-1, 1):  # The two ends.
            pts = [(q[0], max(0, q[1] - 0.1)) for q in arc]
            g.prism(wood, [(-d, 0), *pts[1:-1], (0, 0)], "x", s * x - (0.2 if s > 0 else 0), s * x + (0 if s > 0 else 0.2))
        profile = arc
    for u in at:  # The bands go on over it.
        for (y0, z0), (y1, z1) in zip(profile, profile[1:]):
            g.beam(iron, (u, y0, z0 + 0.02), (u, y1, z1 + 0.02), 0.34, 0.1, up=(0, -(z1 - z0), y1 - y0) if abs(z1 - z0) > 0.01 else (0, 0, 1))
        if rise < 0.7:
            g.box(iron, u - 0.17, -d - 0.12, -0.05, u + 0.17, -d - 0.04, 0.33)
    if kind == "Leader":
        for s in (-1, 1):
            for (y0, z0), (y1, z1) in zip(profile, profile[1:]):
                g.beam(iron, (s * (x - 0.22), y0, z0 + 0.02), (s * (x - 0.22), y1, z1 + 0.02), 0.5, 0.1, up=(0, -(z1 - z0), y1 - y0))
    g.box("iron_old", -0.28, -d - 0.2, -0.5, 0.28, -d - 0.06, 0.24)  # What closes it.
    hinges(g, at, d)


def put(k, kind, x, y, z=0, yaw=0, open_=0, mark=True, level="Common"):
    """A chest in its place. open_: how much its lid is up, in degrees."""
    _, d, h, _, _ = SIZES[kind]
    k.put("Chest" + kind, x, y, z, yaw)
    at = k.to(x, y, z, yaw).to(0, d / 2, h)
    at.tilt(tilt(-open_)).put("ChestLid" + kind, 0, 0)
    if mark:
        k.mark("Container", x, y, z, yaw, prop="Chest" + kind, lid="ChestLid" + kind, opens=OPEN, rarity=level)


def show(k):
    """One of each, shut and open."""
    props(k.store)
    x = 0
    for kind in SIZES:
        w = SIZES[kind][0]
        x += w / 2
        put(k, kind, x, 0)
        put(k, kind, x, 6.5, open_=OPEN)
        x += w / 2 + 1.6
