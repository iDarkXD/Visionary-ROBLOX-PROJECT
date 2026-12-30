"""The garages: four bays in a row for the vans and the trucks of the station, and the workshop for the heavy ones, that burnt. Both look to the north, to the yard."""

import math

import numpy as np

import antenna
import base
import kit
import parts
import plan as P
import rooms
import shapes
import shell

W, D, H = 88, 46, 18  # The row of four.
BAY = (17, 13.4)  # The hole of a door.
AT = (-32.4, -10.8, 10.8, 32.4)
WORK = (42, 52, 24)
F = 0.5


def shutter(k, w, h, open_, bent=0):
    """A door that rolls up, in a hole with its middle at x = 0. open_: how much of it is up."""
    g = k.ghost()
    low = h * open_
    for s in (-1, 1):
        g.box("steel_yellow", s * w / 2, -0.7, 0, s * (w / 2 - 0.5), 0.7, h)
    g.rod("shutter_old", (-w / 2, 0.9, h + 0.9), (w / 2, 0.9, h + 0.9), 0.55 + 0.7 * open_, sides=14)
    n = max(1, round((h - low) / 1.2))
    pts = []
    for i in range(n + 1):
        z = low + (h - low) * i / n
        out = bent * math.sin(math.pi * min(1, i / n * 1.4)) if bent and i < n else 0
        for x in (-w / 2 + 0.4, -w * 0.12, w * 0.2, w / 2 - 0.4):
            o = out * (1 if abs(x) < w * 0.3 else 0.1)
            pts += [(x, -0.1 + o, z), (x, 0.12 + o + (0.16 if i % 2 else 0), z)]
    faces = []
    for i in range(n):
        for j in range(3):
            a, b = i * 8 + j * 2, i * 8 + j * 2 + 2
            faces += [(a, b, b + 8, a + 8), (b + 1, a + 1, a + 9, b + 9)]
    if h - low > 0.4:
        g.mesh("shutter" if not bent else "shutter_old", pts, faces)
        g.box("steel_dark", -w / 2 + 0.4, -0.25 + bent * 0.05, low - 0.35, w / 2 - 0.4, 0.3 + bent * 0.05, low + 0.1)
        k.collide(-w / 2, -0.3, low, w / 2, 0.3, h)


def shell_of(k, w, d, h, doors, title, wall="facade", burnt=False):
    """Four walls and a flat roof. The front is at y = 0 and looks to -y. doors: (middle, wide, high)."""
    k.box("slab", -w / 2 - 1.5, -1.5, -1, w / 2 + 1.5, d + 1.5, F)
    g = k.ghost()
    g.box("floor_dark", -w / 2 + 1, 0.6, F, w / 2 - 1, d - 1, F + 0.06)
    front = [(x + w / 2 - a / 2, x + w / 2 + a / 2, F, b + F) for x, a, b in doors]
    n = round(d / 12)
    side = [(d * (i + 0.5) / n - 4, d * (i + 0.5) / n + 4, h - 6.6, h - 2.6) for i in range(n)]
    m = round(w / 13)
    back = [(w * (i + 0.5) / m - 4, w * (i + 0.5) / m + 4, h - 6.6, h - 2.6) for i in range(m)]
    rng = np.random.default_rng(int(w))
    for i, (a, b, hole) in enumerate((((-w / 2, 0), (w / 2, 0), front), ((w / 2, 0), (w / 2, d), side), ((w / 2, d), (-w / 2, d), back), ((-w / 2, d), (-w / 2, 0), side))):
        f = k.to(*a, 0, (0, 90, 180, -90)[i])
        l = math.dist(a, b)
        f.wall(wall, (0, 0.5), (l, 0.5), F, h + 2.4, 1, hole)
        q = f.ghost()
        q.wall("wall_dark", (0, -0.05), (l, -0.05), F, 3.2, 0.16, [(s - 0.4, t + 0.4, 0, 99) for s, t, *_ in hole] if i == 0 else (), solid=False)
        q.box("band", 0, -0.14, h + 0.4, l, 0, h + 2.0)
        q.box("wall_old", -0.3, -0.35, h + 2.4, l + 0.3, 1.3, h + 2.9)
        q.box("snow", 0, -0.2, h + 2.9, l, 1.1, h + 3.4, 0.16)
        if i:
            for s, t, z0, z1 in hole:
                shell.glazing(f.to((s + t) / 2, 0.4, z0), t - s, z1 - z0, int(rng.choice(4, p=(0.1, 0.3, 0.6, 0) if burnt else (0.4, 0.4, 0.2, 0))), int(rng.integers(999)), 4, 1)
                q.box("smooth", s - 0.4, -0.4, z0 - 0.4, t + 0.4, 0.2, z0)
            e = len(hole)
            for j in range(e + 1):
                x = min(max(l * j / e, 0.9), l - 0.9)
                q.box(wall, x - 0.9, -0.7, F, x + 0.9, 0, h + 0.2)
        else:
            for s, t, z0, z1 in hole:
                for x in (s - 0.5, t + 0.5):
                    q.box("paint_yellow", x - 0.5, -0.08, F, x + 0.5, 0, 6)
                    for j in range(3):
                        q.box("paint_black", x - 0.5, -0.1, F + 0.6 + j * 1.8, x + 0.5, -0.02, F + 1.4 + j * 1.8)
        antenna.icicles(q, int(w + i), (0, -0.3), (l, -0.3), h + 2.45, round(l / 4), (0.4, 1.7))
    parts.sign(k, title, 0, -0.16 if len(doors) == 1 else -0.02, h + 0.6 if len(doors) == 1 else h - 1.7, 22, 2.4, 0, "steel_navy", "paint_white")


def lintel(k, w, d, h, y0=1, y1=None):
    """The beams under the roof."""
    g = k.ghost()
    n = round(d / 11)
    for i in range(1, n):
        y = d * i / n
        if y0 < y < (y1 or d):
            g.steel("steel_grey", (-w / 2 + 1, y, h - 1), (w / 2 - 1, y, h - 1), 1.1, 1.9)


def row(k):
    shell_of(k, W, D, H, [(x, *BAY) for x in AT], "GARAGES")
    k.box("wall_old", -W / 2 + 1, 1, H, W / 2 - 1, D - 1, H + 1)
    shell.blanket(k.to(0, 0, H + 1), (-W / 2 + 1.2, 1.2, W / 2 - 1.2, D - 1.2), 33, 1.5, -0.1)
    lintel(k, W, D, H)
    r = k.to(0, 0, F + 0.06)
    g = r.ghost()
    for x, o, b in zip(AT, (1.0, 0.52, 0.0, 0.9), (0, 0, 1.6, 0)):
        shutter(k.to(x, 0.5, F), *BAY, o, b)
    for i, x in enumerate(AT):
        parts.sign(k, str(i + 1), x - BAY[0] / 2 - 2.2, -0.08, 8.6, 2.6, 2.6, 0, "band", "paint_white", 2, False, "STENCIL")
        for s in (-1, 1):
            parts.line(r, "paint_yellow", (x + s * 7.4, 3), (x + s * 7.4, D - 9), 0.5)
    for x in (-21.6, 0, 21.6):  # Columns between the bays
        r.box("wall_old", x - 0.9, D / 2 - 0.9, 0, x + 0.9, D / 2 + 0.9, H - F - 0.1)
        g.box("paint_yellow", x - 0.95, D / 2 - 0.95, 0, x + 0.95, D / 2 + 0.95, 4)
        for z in (1, 2.6):
            g.box("paint_black", x - 0.97, D / 2 - 0.97, z, x + 0.97, D / 2 + 0.97, z + 0.7)
    base.lib.load(k.store, "Van_0", "Van_1", "Truck_1", "Truck_2")
    r.put("Van_1", AT[0], 19, 0, 0)
    r.put("Truck_1", AT[1] + 0.4, 21, 0, 2)
    # The third one had a van that somebody took to pieces: its engine is out, on the stand.
    r.put("EngineStand", AT[2] - 1, 12, 0, 30)
    shapes.disc(r, "grime", AT[2], 17, 6, 0.02, 3, 0.3, 26)
    for x, y in ((AT[2] - 4, 27), (AT[2] + 4.2, 26)):
        r.put("Tyres", x, y, 0, 40)
    r.put("Car3", AT[3], 17, 0, 180)
    for i, x in enumerate((-38, -26.4)):
        r.put("Workbench", x, D - 3.2, 0, 0)
    rooms.put(r, ("PartsRack", -14.6, D - 2.9, 0, 0), ("PartsRack", -3.6, D - 2.9, 0, 0), ("PartsWall", 7.2, D - 1.2, 0, 0), ("DrillPress", 14.6, D - 2.8, 0, 0), ("ToolCart", 19, D - 3, 0, 0), ("Rack", 27.4, D - 2.9, 0, 0), ("Rack", 38, D - 2.9, 0, 0),
        ("Barrel", -42, 3.4, 0, 0), ("Barrel", -42, 6, 0, 0), ("Barrel", 42, 3.2, 0, 0), ("Jerrycan", 42, 5.8, 0, 90), ("Jerrycan", 41.8, 7.7, 0, 80), ("Locker", -41.6, 30, 0, 90), ("Locker", -41.6, 32.5, 0, 90), ("Extinguisher", -42.96, 25, 3, 90), ("ToolCart", 4.4, 9, 0, 70), ("Forklift", 41 - 0.4, 28, 0, 0))
    for i, x in enumerate(AT):
        for y in (12, 32):
            r.put("TubeLamp" if (i, y) in ((0, 12), (1, 32), (2, 12), (3, 32)) else "TubeLampOff", x, y, H - 4.4, 0)
    antenna.snow(r, 71, [(AT[0] + 2, 1.4, 5.5, 2.6, 0), (AT[3] - 3, 1.8, 4.6, 2.4, 0)])


def workshop(k):
    w, d, h = WORK
    shell_of(k, w, d, h, [(0, 22, 17)], "WORKSHOP", "facade_burnt", True)
    r = k.to(0, 0, F + 0.06)
    g = r.ghost()
    # Its roof fell from the middle to the back, at the west side
    y0 = 25
    k.box("wall_bad", -w / 2 + 1, 1, h, w / 2 - 1, y0, h + 1)
    edge = [(-w / 2 + 1, y0, False), (w / 2 - 1, y0, False), (w / 2 - 1, d - 1, False), (w / 2 - 9, d - 1, True)]
    rag = shapes.ragged(8, edge, 2.4, 2.2)
    shapes.flat(k.ghost(), "wall_bad", rag, h, h + 1, under="broken")
    k.collide(6, y0, h, w / 2 - 1, y0 + 12, h + 1)
    k.collide(w / 2 - 9, y0 + 12, h, w / 2 - 1, d - 1, h + 1)
    shell.blanket(k.to(0, 0, h + 1), (-w / 2 + 1.2, 1.2, w / 2 - 1.2, y0 - 1), 35, 1.4, -0.1)
    lintel(k, w, d, h, 1, y0 + 1)
    rng = np.random.default_rng(8)
    for i in range(len(rag) - 1):
        (x0, a), (x1, b) = rag[i], rag[i + 1]
        if abs(x0) < w / 2 - 2 and y0 + 1 < a < d - 2:
            shapes.bar(k.ghost(), rng, ((x0 + x1) / 2, (a + b) / 2, h + 0.1), ((x0 + x1) / 2, (a + b) / 2, h + 0.9), (-0.6, 0.8, 0), (1, 3))
    g.steel("burnt", (-w / 2 + 1, 36, h - 2), (-4, 33, 1.2), 1.1, 1.9)  # A beam that lies from the wall to the ground
    shapes.heap(r, "rubble", (-19.5, 26, 6, 50.5), lambda x, y: max(0, 5.4 - 0.36 * math.hypot(x + 12, y - 43)), 2.6, 5, 0.4)
    r.collide(-19, 37, 0, -6, 50, 3)
    for x, y, a, b in ((-8, 36, 10, 8), (-13, 45, 9, 8), (1, 45, 7, 6)):
        shapes.slab_piece(r, rng, "wall_bad", x, y, 1, a, b, 1, 20, True)
    for _ in range(24):
        x, y = rng.uniform(-18, 12), rng.uniform(20, 49)
        shapes.chunk(g, rng, "rubble", x, y, 0, rng.uniform(0.4, 1.6))
    r.put(base.vehicles.charred(k.store, "Ambulance"), 8.6, 18, 0, 4)
    shapes.soot(r, 8, 18, 12, 0.02, seed=5)
    rooms.put(r, ("Workbench", -18.4, 12, 0, 90), ("PartsRack", 17.9, 43, 0, -90), ("Barrel", -18.6, 20, 0, 0), ("Barrel", -18.4, 22.8, 0, 0), ("MilitaryCrate", -17, 4, 0, 90), ("Tyres", 17.4, 34.6, 0, 0))
    rooms.tip(r, "Barrel", -13.6, 21, 1.15, 40, "x", 90)
    # What somebody who looked for parts left there: a lamp on a stand
    g.rod("steel_yellow", (-16.6, 9.4, 0), (-16.6, 9.4, 7), 0.14, sides=6)
    for i in range(3):
        a = i * 2.1
        g.rod("steel_yellow", (-16.6, 9.4, 2), (-16.6 + math.cos(a) * 1.3, 9.4 + math.sin(a) * 1.3, 0), 0.1, sides=5)
    g.box("steel_dark", -17.6, 8.9, 6.6, -15.6, 9.7, 7.9)
    g.box("glow_lamp", -15.62, 9.0, 6.8, -15.55, 9.6, 7.7)
    r.light(-14, 12, 8, (1, 0.85, 0.65), 1.6, 42)
    f = k.to(0, 0, 0)
    for x, z, a, b in ((-8, h - 2.4, 9, 5), (0, h - 1.4, 14, 5), (8, h - 2.8, 8, 5)):  # Smoke that came out of the door
        shapes.stain(f, "soot", x, z, a, b, int(x) + 9, -0.17)
    shutter(k.to(0, 0.5, F), 22, 17, 0.8, 1.2)
    antenna.snow(r, 72, [(-8, 27, 6, 5, 0), (6, 40, 6, 4, 0), (2, 1.4, 8, 2.8, 0)])


def build(k):
    row(k.to(*P.GARAGE, 0, 180).of("Garajes"))
    workshop(k.to(*P.WORKSHOP, 0, 180).of("Taller quemado"))
