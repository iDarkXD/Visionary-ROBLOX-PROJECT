"""The raised motorway of the north: twelve hundred studs with its jam, the piece that fell beside Union Street and the ramp that comes down to Sunset Row."""

import math

import numpy as np

import base  # noqa: F401
import kit
import parts
import plan as P
import shapes

V = P.VIADUCT
Y, Z, H = V["y"], V["deck"], V["half"]
F0, F1 = V["fallen"]
R0, R1 = V["ramp"]
CLEAR = [(R0, Y - H - 20, R1 + 24, Y - H + 2)]
HOLES = []


def deck(p, long=60, south=True):
    """A piece from x = 0, its road on z = 0."""
    p.box("road", 0, -H, -1.6, long, H, 0)
    g = p.ghost()
    for v in (-30, -18, -6, 6, 18, 30):
        g.box("office_grey", 0, v - 1.5, -5.6, long, v + 1.5, -1.6)
    p.collide(0, -31.5, -5.6, long, 31.5, -1.6)
    for s in (-1, 1):
        if s < 0 and not south:
            continue
        a, b = sorted((s * H, s * (H - 1.4)))
        p.box("office_grey", 0, a, 0, long, b, 3)
        g.rod("steel_grey", (0, s * (H - 0.7), 4.2), (long, s * (H - 0.7), 4.2), 0.2, sides=6, caps=False)
        for i in range(int(long / 10)):
            g.box("steel_grey", i * 10 + 4.8, s * (H - 0.7) - 0.15, 3, i * 10 + 5.2, s * (H - 0.7) + 0.15, 4.2)
    p.box("office_grey", 0, -0.9, 0, long, 0.9, 2.8)
    for v in (-33, 33):
        parts.line(g, "paint_white", (0, v), (long, v), 0.5, 0.02)
    for v in (-2.4, 2.4):
        parts.line(g, "paint_yellow", (0, v), (long, v), 0.5, 0.02)
    for v in (-23, -12.6, 12.6, 23):
        parts.dashed(g, "paint_white", (2, v), (long, v), 0.45, 9, 11, 0.02)
    g.box("steel_dark", -0.3, -H, 0.01, 0.3, H, 0.04)


def props(store):
    if "Deck" in store.props:
        return
    deck(kit.prop(store, "Deck"))
    deck(kit.prop(store, "DeckOpen"), south=False)
    p = kit.prop(store, "Pier")  # Under a joint. Its top is at z = 0.
    p.box("office_grey", -3, -32, -10.5, 3, 32, -5.6)
    for s in (-1, 1):
        p.drum("office_grey", 0, s * 19, -Z - 1, 3.2, Z + 1 - 10.4, 14)
        p.ghost().drum("line_yellow", 0, s * 19, -Z + 3.4, 3.26, 1.2, 14)


def sign(k, x, y, words, yaw):
    """A green sign over the lanes, on its frame."""
    q = k.to(x, y, Z, yaw)
    q.rod("steel_grey", (-15.6, 0, 0), (-15.6, 0, 22), 0.5, sides=8)
    q.rod("steel_grey", (15.6, 0, 0), (15.6, 0, 22), 0.5, sides=8)
    for z in (18, 21):
        q.ghost().rod("steel_grey", (-15.6, 0, z), (15.6, 0, z), 0.3, sides=6)
    for i, (t, u) in enumerate(words):
        c = -7.4 + i * 14.8
        q.ghost().box("sign_green", c - 7, -0.7, 14.5, c + 7, -0.4, 22.5)
        q.ghost().text("paint_white", t, c, -0.72, 19.4, 1.55)
        q.ghost().text("paint_white", u, c, -0.72, 16, 1.3)


def build(k):
    props(k.store)
    x = -P.X
    joints = []
    while x < F0 - 55:
        k.of(f"Autopista {int((x + P.X) // 120) + 1}").put("Deck", x, Y, Z)
        joints.append(x)
        x += 60
    west = x
    x = P.X - 60
    while x > F1 + 1 or x == F1:
        k.of(f"Autopista {int((x + P.X) // 120) + 1}").put("DeckOpen" if x == R0 - 60 else "Deck", x, Y, Z)
        joints.append(x + 60)
        x -= 60
    joints.append(F1 + 6)
    joints.append(west)
    for x in joints:
        k.of(f"Autopista {min(11, int((x + P.X) // 120) + 1)}").put("Pier", min(max(x, -P.X + 3), P.X - 3), Y, Z)
    broken(k, west)
    ramp(k)
    # The jam: everybody was going to the west
    rng = np.random.default_rng(12)
    cars = ("Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0", "Taxi")
    for a, b in ((-P.X + 14, west - 16), (F1 + 22, P.X - 14)):
        x = a
        while x < b:
            q = k.of(f"Autopista coches {int((x + P.X) // 240) + 1}")
            free = (0 if math.sin(x / 90) > 0.2 else 2) if False else int(1 + math.sin(x / 130) * 1.4)  # Of each three lanes, one stays free
            for lane, v in enumerate((28, 17.8, 7.6)):
                if lane != free and rng.random() < 0.72:
                    name = "Bus1" if rng.random() < 0.05 and x < b - 40 and "Bus1" in k.store.props else cars[rng.integers(len(cars))]
                    if name != "Bus1":
                        q.put(name, x + rng.uniform(-2, 2), Y + v, Z, -90 + rng.uniform(-6, 6))
                    elif lane == 0:
                        q.put(name, x + 10, Y + v, Z, -90)
            if rng.random() < 0.22 and not (R0 - 70 < x < R0 + 20):
                q.put(cars[rng.integers(len(cars))], x, Y - (28 if rng.random() < 0.6 else 17.8), Z, 90 + rng.uniform(-14, 14))
            x += 24
    q = k.of("Autopista letreros")
    sign(q, 190, Y - 18, (("DOWNTOWN", "EXIT 1"), ("LAS VEGAS", "EAST")), -90)
    sign(q, 420, Y + 18, (("SUNSET ROW", "NEXT EXIT"), ("COAST", "WEST")), 90)
    sign(q, -330, Y + 18, (("PALM DRIVE", "CLOSED"), ("COAST", "WEST")), 90)
    for x in (west - 18, F1 + 20):  # Somebody shut the way before the gap
        for i in range(8):
            if i not in (2, 6):
                q.put("Barrier" if "Barrier" in k.store.props else "TrashBin", x, Y - 29 + i * 8.3, Z, 90)
    q.mark("Loot", -400, Y + 24, Z, 0, kind="supplies")
    q.mark("Loot", 330, Y + 24, Z, 0, kind="supplies")
    q.mark("Zombies", -300, Y, Z, 0, count=5)
    q.mark("Zombies", 250, Y, Z, 0, count=5)


def tilted(k, x0, z0, x1, z1, y0, y1, thick=1.8, mat="road"):
    """A slab of road that lies aslant."""
    k.hexa(mat, [(x0, y0, z0 - thick), (x1, y0, z1 - thick), (x1, y1, z1 - thick), (x0, y1, z0 - thick)], [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)])
    ang = math.atan2(z1 - z0, x1 - x0)
    m = np.eye(4)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(ang), -math.sin(ang), math.sin(ang), math.cos(ang)
    k.to(x0, 0, z0).collide(0, y0, -thick, math.hypot(x1 - x0, z1 - z0), y1, 0, m)


def broken(k, west):
    q = k.of("Autopista caída").to(0, Y, 0)
    rng = np.random.default_rng(4)
    g = q.ghost()
    # West: it came down in one piece and is now a slope that can be climbed; its other half broke in two
    tilted(g, west, Z, -34, 1.2, -H, -1.2)
    q.to(0, 0, 0)
    tilted(g, west, Z, west + 20, Z - 6, 1.2, H)
    tilted(g, west + 26, 17, -32, 2.5, 4, H - 2)
    for x0, z0, x1, z1, y0, y1 in ((west, Z, -34, 1.2, -H, -1.2), (west, Z, west + 20, Z - 6, 1.2, H), (west + 26, 17, -32, 2.5, 4, H - 2)):
        ang = math.atan2(z1 - z0, x1 - x0)
        m = np.eye(4)
        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(ang), -math.sin(ang), math.sin(ang), math.cos(ang)
        q.to(x0, 0, z0).collide(0, y0, -1.8, math.hypot(x1 - x0, z1 - z0), y1, 0, m)
        for s, v in ((-1, y0), (1, y1)):
            for i in range(9):
                t = rng.uniform(0, 1)
                g.rod("rebar", (x1, y0 + (y1 - y0) * (i + 0.5) / 9, z1 - 0.9), (x1 + rng.uniform(2, 5), y0 + (y1 - y0) * (i + 0.5) / 9 + rng.uniform(-1, 1), z1 - 0.9 + rng.uniform(-1.6, 1.2)), 0.12, sides=5)
    long = math.hypot(-34 - west, Z - 1.2)
    ang = math.atan2(1.2 - Z, -34 - west)
    for i in range(4):  # What is left of its wall
        a, b = i / 4 + 0.02, (i + 1) / 4 - 0.02
        p = lambda t: (west + (-34 - west) * t, -H + 0.7, Z + (1.2 - Z) * t + 1.5)
        g.beam("office_grey", p(a), p(b), 1.4, 3)
    # East: the edge hangs over the void
    e = q.to(F1, 0, Z)
    shapes.flat(e, "road", [(0, -H), (-9, -30), (-4, -22), (-12, -12), (-7, -2), (-13, 8), (-5, 17), (-10, 27), (-3, H), (0, H)][::-1], -1.6, 0)
    for v in (-30, -18, -6, 6, 18, 30):
        e.ghost().box("office_grey", -rng.uniform(1, 6), v - 1.5, -5.6, 0, v + 1.5, -1.6)
        for i in range(4):
            e.ghost().rod("rebar", (-3, v + rng.uniform(-3, 3), -0.8), (-rng.uniform(11, 17), v + rng.uniform(-4, 4), rng.uniform(-6, 0)), 0.12, sides=5)
    b = q.to(0, 0, 0.6)
    for i, (x, y, s) in enumerate(((44, -20, 9), (50, 8, 11), (38, 24, 8), (-30, 28, 7), (-40, 12, 8), (52, -32, 7), (36, 2, 5), (-32, -34, 5))):
        shapes.chunk(b, rng, "core" if i % 2 else "office_grey", x, y, 0, s)
    height = lambda x, y: max(0, 6.5 * (1 - ((x - 47) / 14) ** 2) * (1 - (y / 36) ** 2)) if abs(x - 47) < 14 and abs(y) < 36 else 0
    shapes.heap(b, "rubble", (33, -36, 61, 36), height, 4.0, 3, 0.9)
    b.put("Car2", 38, -31, 0.2, 40)
    b.put("Taxi", -33, 20, 0.6, -70) if "Taxi" in k.store.props else None
    b.mark("Loot", 41, 12, 1, 0, kind="supplies")


def ramp(k):
    """The way out, along the south side: 36 studs down in 240."""
    q = k.of("Autopista salida")
    y0, y1 = Y - H - 17, Y - H
    q.box("road", R0 - 34, y0, Z - 1.6, R0, y1 + 0.2, Z)
    q.box("office_grey", R0 - 34, y0, Z, R0, y0 + 1.2, Z + 3)
    q.box("office_grey", R0 - 35.2, y0, Z - 1.6, R0 - 34, y1, Z + 3)
    q.box("office_grey", R0 - 60, y1, Z, R0 - 34, y1 + 1.4, Z + 3)
    n = 6
    z = lambda x: Z + (0.6 - Z) * (x - R0) / (R1 - R0)
    for i in range(n):
        a, b = R0 + (R1 - R0) * i / n, R0 + (R1 - R0) * (i + 1) / n
        tilted(q.ghost(), a, z(a), b, z(b), y0, y1 - 1)
        ang = math.atan2(z(b) - z(a), b - a)
        m = np.eye(4)
        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(ang), -math.sin(ang), math.sin(ang), math.cos(ang)
        q.to(a, 0, z(a)).collide(0, y0, -1.8, math.hypot(b - a, z(b) - z(a)), y1 - 1, 0, m)
        for v in (y0 + 0.6, y1 - 1.6):
            q.ghost().beam("office_grey", (a, v, z(a) + 1.4), (b, v, z(b) + 1.4), 1.2, 2.8)
            q.to(a, 0, z(a)).collide(0, v - 0.6, 0, math.hypot(b - a, z(b) - z(a)), v + 0.6, 2.8, m)
        if z(a) > 9:
            q.box("office_grey", a + 4, y0 + 3, 0, a + 8, y1 - 4, z(a + 8) - 1.8)
    q.box("road", R1, y0, 0, R1 + 20, y1 - 1, 0.66)
    q.box("road", R1 + 2, 368, 0, R1 + 20, y0, 0.66)
    q.put("Car3", R0 + 70, y0 + 6, z(R0 + 70) - 0.2, -90)
