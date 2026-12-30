"""Timberline Sawmill: the yard of the logs, the saws, the kilns where boards were dried and the workshop where they became furniture, that burnt by one end.
Its plot is 238 by 160; Cannery Street is at its north and Mill Street at its east."""

import math

import numpy as np

import base  # noqa: F401
import kit
import machines
import parts
import shapes
import shells as S
import works as W

F = S.F


def log(g, a, b, r, sides=10):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    g.rod("log_bark", a, b, r, r * 0.92, sides, caps=False)
    g.rod("log_end", a - d * 0.02, a, r * 0.98, sides=sides)
    g.rod("log_end", b, b + d * 0.02, r * 0.9, sides=sides)


def props(store):
    if "LogPile" in store.props:
        return
    p = kit.prop(store, "LogPile")  # 26 long along x, 15 deep, 9 high
    g = p.ghost()
    rng = np.random.default_rng(3)
    for j in range(5):
        for i in range(6 - j):
            r = 1.25 + rng.uniform(-0.12, 0.08)
            y, z = -6.25 + j * 1.25 + i * 2.5, 1.2 + j * 2.1
            s = rng.uniform(-1.2, 1.2)
            log(g, (-12.5 + s, y, z), (12.5 + s, y, z), r)
    for x in (-9, 9):
        for y in (-7.8, 7.8):
            g.box("girder_rust", x - 0.4, y - 0.3, 0, x + 0.4, y + 0.3, 6)
    p.collide(-12.8, -7.5, 0, 12.8, 7.5, 3)
    p.collide(-12.8, -5, 3, 12.8, 5, 6.8)
    p.collide(-12.8, -2.5, 6.8, 12.8, 2.5, 10.6)
    for name, m in (("Planks", "timber"), ("PlanksGrey", "timber_grey")):  # Boards with laths between them: 16 x 5, 5.4 high
        p = kit.prop(store, name)
        g = p.ghost()
        for x in (-6, 0, 6):
            g.box("wood_old", x - 0.3, -2.5, 0, x + 0.3, 2.5, 0.5)
        for j in range(7):
            z = 0.5 + j * 0.7
            s = rng.uniform(-0.25, 0.25)
            for i in range(4):
                if j == 6 and i == 1:
                    continue
                g.box(m, -8 + s, -2.5 + i * 1.26, z, 8 + s, -1.36 + i * 1.26, z + 0.5)
            for x in (-6, 0, 6):
                g.box("wood_old", x - 0.12, -2.5, z + 0.5, x + 0.12, 2.5, z + 0.7)
        p.collide(-8.2, -2.5, 0, 8.2, 2.5, 5.4)
    p = kit.prop(store, "TableSaw")  # 7 x 5
    g = p.ghost()
    g.box("machine_green", -2.4, -1.8, 0, 2.4, 1.8, 2.6, 0.12)
    g.box("bed_steel", -3.6, -2.5, 2.6, 3.6, 2.5, 2.9)
    g.rod("bright", (0, -0.03, 2.8), (0, 0.03, 2.8), 1.3, sides=28)
    g.box("machine_yellow", -3.5, 1.2, 2.9, 3.5, 1.5, 3.5)
    g.box("machine_grey", -2.7, -2.2, 1.2, -2.3, -1.2, 2.2)
    g.box("plank", -3.2, 0.2, 2.9, 1.0, 1.1, 3.1)
    p.collide(-3.6, -2.5, 0, 3.6, 2.5, 3.2)
    p = kit.prop(store, "BandSaw")  # The great one: two wheels one over the other, 7 x 4, 17 high
    g = p.ghost()
    g.box("machine_green", -1.2, 0.6, 0, 1.2, 3.2, 14.6, 0.2)
    for z in (2.6, 13):
        g.rod("machine_green", (0, -1.0, z), (0, -0.4, z), 3.0, sides=26)
        g.rod("iron_old", (0, -1.05, z), (0, 0.8, z), 0.5, sides=12)
        g.rod("bed_steel", (0, -1.08, z), (0, -1.0, z), 2.4, sides=26)
    for s in (-1, 1):
        g.box("bright", s * 3.0 - 0.04, -0.95, 2.6, s * 3.0 + 0.04, -0.5, 13)
    g.box("machine_yellow", 1.8, -1.3, 7.4, 3.9, -0.2, 12)
    machines.motor(g, 0, 4.4, 2.4, 1.1, 2.6, "y")
    p.collide(-3, -1.1, 0, 3, 3.2, 16)
    p = kit.prop(store, "Planer")  # 6 x 5
    g = p.ghost()
    g.box("machine_blue", -2.6, -2, 0, 2.6, 2, 2.6, 0.12)
    g.box("machine_blue", -1.6, -2.2, 3.4, 1.6, 2.2, 5.6, 0.2)
    for s in (-1, 1):
        g.box("machine_blue", -1.4, s * 2 - 0.2, 2.6, 1.4, s * 2 + 0.2, 3.6)
    g.box("bed_steel", -4, -1.8, 2.6, 4, 1.8, 2.8)
    g.box("timber", -5.5, -0.7, 2.8, 5.0, 0.7, 3.1)
    g.rod("lagging", (0, 0.8, 5.6), (0, 0.8, 7.4), 0.7, sides=12)
    p.collide(-4, -2.2, 0, 4, 2.2, 5.6)
    p = kit.prop(store, "Bench0")  # Of a carpenter, with a chair half made: 9 x 4
    g = p.ghost()
    g.box("timber", -4.5, -1.9, 2.7, 4.5, 1.9, 3.1)
    for x in (-4, 4):
        for y in (-1.5, 1.5):
            g.box("timber_grey", x - 0.3, y - 0.3, 0, x + 0.3, y + 0.3, 2.7)
    g.box("timber_grey", -4, -1.5, 0.8, 4, 1.5, 1.0)
    g.box("timber_grey", -4.9, -1.2, 2.0, -4.5, 0.2, 3.2)
    chair(g.to(1.6, 0.2, 3.1, 24), whole=False)
    g.box("machine_red", -3.4, 0.4, 3.1, -1.6, 1.4, 3.7)
    g.box("plank", -3.6, -1.4, 3.1, 0.4, -0.7, 3.2)
    p.collide(-4.6, -1.9, 0, 4.6, 1.9, 3.1)
    p = kit.prop(store, "WoodChair")
    chair(p.ghost())
    p.collide(-0.9, -0.9, 0, 0.9, 0.9, 2.4)
    p = kit.prop(store, "Wardrobe")  # 5 x 2.4, its back at y = 0
    g = p.ghost()
    for x in (-2.5, 2.3):
        g.box("wood_dark", x, -2.4, 0.3, x + 0.2, 0, 8)
    for z in (0.3, 7.8):
        g.box("wood_dark", -2.5, -2.4, z, 2.5, 0, z + 0.2)
    g.box("wood_dark", -2.5, -0.15, 0.3, 2.5, 0, 8)
    g.box("wood", -2.45, -2.55, 0.5, -0.03, -2.4, 7.8, 0.04)
    g.to(2.45, -2.4, 0, 70).box("wood", -2.4, -0.15, 0.5, 0, 0, 7.8, 0.04)
    g.rod("bed_steel", (-2.3, -1.2, 6.8), (2.3, -1.2, 6.8), 0.08, sides=6)
    g.box("wood_dark", -2.7, -2.6, 7.95, 2.7, 0.05, 8.2)
    for x in (-2.3, 2.3):
        for y in (-2.2, -0.2):
            g.box("wood_dark", x - 0.15, y - 0.15, 0, x + 0.15, y + 0.15, 0.3)
    p.collide(-2.5, -2.5, 0, 2.5, 0, 8.2)


def chair(g, whole=True):
    for x in (-0.75, 0.75):
        g.box("timber", x - 0.1, -0.85, 0, x + 0.1, -0.65, 2.3)
        g.box("timber", x - 0.1, 0.65, 0, x + 0.1, 0.85, 4.6 if whole else 3.4)
    g.box("timber", -0.95, -0.95, 2.2, 0.95, 0.9, 2.4)
    for z in (3.2, 4.0) if whole else (3.1,):
        g.box("timber", -0.75, 0.7, z, 0.75, 0.8, z + 0.4)


def build(k):
    machines.props(k.store)
    props(k.store)
    r = k.of("Aserradero").to(-262, -392)
    logs(r.of("Aserradero troncos"))
    saws(r)
    kilns(r.of("Aserradero secaderos"))
    workshop(r.of("Aserradero muebles"))
    yard(r.of("Aserradero patio"))


def logs(r):
    r.ghost().box("dirt", 4, 6, -0.2, 72, 118, 0.03)
    for i, (x, y, a) in enumerate(((20, 18, 0), (52, 18, 2), (20, 42, -2), (20, 66, 0), (52, 90, 3), (20, 92, 0))):
        r.put("LogPile", x, y, 0, a)
    g, rng = r.ghost(), np.random.default_rng(6)
    for i in range(9):  # A pile that came down
        x, y, t = 52 + rng.uniform(-9, 9), 52 + rng.uniform(-9, 9), rng.uniform(-0.5, 0.5) + (1.4 if i % 4 == 0 else 0)
        z = 1.2 if i < 6 else 3.1
        d = np.array([math.cos(t) * 10, math.sin(t) * 10, 0])
        c = np.array([x, y, z])
        log(g, c - d, c + d, 1.2)
    r.collide(40, 42, 0, 64, 62, 2.4)
    # The crane with a claw that moved them, on its tower
    c = r.to(37, 55)
    c.box("concrete_old", -4, -4, -0.6, 4, 4, 1)
    shapes.lattice(c, 2, 1.8, 1, 30, 4, ("girder_red", "girder_red"), 0.6, 0.3)
    c.collide(-2, -2, 1, 2, 2, 30)
    g = c.to(0, 0, 0, 32).ghost()
    g.box("machine_yellow", -3, -3, 30, 3, 3, 31)
    g.box("machine_yellow", -7, -2.4, 31, -2, 2.4, 36, 0.2)
    g.box("machine_yellow", -1, -3, 31, 3, 0.6, 37)
    g.box("glass_dirty", 3, -2.8, 32.6, 3.1, 0.4, 36.4)
    for s in (-1, 1):
        g.beam("machine_yellow", (0, 1.6 + s * 0.9, 33), (34, 1.6 + s * 0.4, 42), 0.5, 0.6)
    for i in range(9):
        a = i / 9
        g.beam("machine_yellow", (34 * a, 1.6 - 0.9 + 0.5 * a, 33 + 9 * a), (34 * (a + 0.1), 1.6 + 0.9 - 0.5 * a, 33 + 9 * (a + 0.1)), 0.25)
    for y in (1.2, 2.0):
        g.rod("steel_dark", (33.6, y, 42), (33.6, y, 17), 0.1, sides=4, caps=False)
    g.box("machine_grey", 32.4, 0.6, 15.6, 34.8, 2.6, 17)
    for s in (-1, 1):
        g.pipe("iron_old", [(33.6 + s * 0.8, 1.6, 15.8), (33.6 + s * 2.6, 1.6, 13.6), (33.6 + s * 2.2, 1.6, 11.2), (33.6 + s * 0.6, 1.6, 10)], 0.3, 6)
    parts.ladder(c.to(0, -2.4), 0, 0, 1, 30, cage=True)


def saws(r):
    """x 84..164, y 72..124: logs went in at the west and came out as boards at the east. It has walls only at the north and by half."""
    q = W.across(r, 84, 72, 80, 52)
    w, d, z, h = 52, 80, F, 22
    q.box("slab", -1, -1, -0.8, w + 1, d + 1, z)
    g = q.ghost()
    for x in (0.8, w - 0.8):
        for y in np.linspace(0.8, d - 0.8, 7):
            q.box("timber_grey", x - 0.7, y - 0.7, z, x + 0.7, y + 0.7, h)
            s = 1 if x < w / 2 else -1
            g.beam("timber_grey", (x, y, h - 6), (x + s * 5, y, h - 0.6), 0.7)
    for y in np.linspace(0.8, d - 0.8, 7):  # Trusses of wood
        g.beam("timber_grey", (0, y, h - 0.4), (w, y, h - 0.4), 0.8, 1)
        g.beam("timber_grey", (0, y, h), (w / 2, y, h + 10.4), 0.8, 0.9)
        g.beam("timber_grey", (w, y, h), (w / 2, y, h + 10.4), 0.8, 0.9)
        g.beam("timber_grey", (w / 2, y, h), (w / 2, y, h + 10), 0.7)
        for s in (-1, 1):
            g.beam("timber_grey", (w / 2, y, h + 0.4), (w / 2 + s * 13, y, h + 5), 0.5)
    for i in range(5):
        for s in (0, 1):
            x = 1 + i * 6
            g.box("timber_grey", (w - x if s else x) - 0.25, -1, h + 10.6 * x / 26 - 0.4, (w - x if s else x) + 0.25, d + 1, h + 10.6 * x / 26 + 0.2)
    lost, hang = W.wounds(w, d, h, 7, 3, ((36, 58, 14), (8, 20, 9)), 5)
    S.gable(q, w, d, h + 0.8, 11, 7, 3, "sheet_zinc_old", "sheet_rust", 2.4, lost, hang, (), 5, "plank", (True, True))
    q.wall("plank", (0, 0), (0, d), z, h, 0.4, [(20, 32, z, 14), (50, 58, z + 4, 13)])  # North
    q.wall("plank", (w, 0), (w, 30), z, 9, 0.4)
    q.wall("plank", (w, 46), (w, d), z, 9, 0.4)
    # The way of the logs: rollers, the carriage and the great saw
    for y in (-13, 7, 27):
        q.put("Rollers20", 17, y, 0.05 if y < 0 else z, 90)
    for y, e in ((-14, 0), (12, 0.3)):
        log(g, (17, y - 9, 3.74 + e), (17, y + 9, 3.74 + e), 1.15)
    q.put("BandSaw", 23, 40, z, 0)
    c = q.to(17, 44, z)
    c.box("machine_yellow", -2.2, -9, 0.6, 2.2, 9, 1.4)
    for s in (-1, 1):
        c.ghost().box("rail_steel", s * 1.7 - 0.12, -14, 0, s * 1.7 + 0.12, 22, 0.35)
        for y in (-7, 0, 7):
            c.box("machine_yellow", -2.4, y - 0.4, 1.4, -1.4, y + 0.4, 5)
    log(c.ghost(), (0.2, -8, 2.7), (0.2, 8, 2.7), 1.25)
    for y in (60, 70):
        q.put("Belt20" if y == 60 else "Belt10", 32, y - (0 if y == 60 else -5), z, 90)
    S.put(q, ("TableSaw", 38, 14, z, 90), ("TableSaw", 38, 28, z, 90), ("Planer", 45, 58, z, 90), ("Planks", 8, 70, z, 90), ("PlanksGrey", 14, 70, z, 90), ("Planks", 45, 72, z, 90), ("Planks", 8, 70, z + 5.4, 91), ("Cabinets", 1.6, 40, z, 90), ("Workbench", 49.6, 8, z, -90), ("Extinguisher", 0.2, 46.6, z + 3, 90), ("ToolCart", 49, 50, z, 20), ("Bin", 3, 3, z, 0), ("Barrel", 4, 62 - 5, z, 0))
    for i in range(5):
        g.box("timber", 31 + (i % 3) * 0.8, 52 + i * 3.6, z + 3.2 + 0.0 * i, 31.7 + (i % 3) * 0.8, 62 + i * 3, z + 3.45)
    S.mound(q, 5, 25.4, 52, 4.6, 2.8, "sawdust", z)
    S.mound(q, 7, 39, 21, 3, 1.4, "sawdust", z)
    shapes.disc(g, "sawdust", 34, 32, 12, z + 0.03, 6, 0.5)
    W.lamps(q, [(17, 20), (38, 21), (30, 62)], 16, 0.6, 5, 90, top=21.5)
    # The pipe that took the dust to its cyclone, at the north
    c = r.to(150, 137)
    for x in (-3.4, 3.4):
        for y in (-3.4, 3.4):
            c.box("girder_rust", x - 0.4, y - 0.4, -0.4, x + 0.4, y + 0.4, 24)
    c.ghost().lathe("sheet_zinc_old", 0, 0, [(0, 13), (1, 13), (4.6, 24), (4.6, 33), (1.4, 33), (1.4, 36), (2.6, 36), (0, 38)], 22)
    c.collide(-3.6, -3.6, 14, 3.6, 3.6, 33)
    r.ghost().pipe("lagging", [(150, 133, 30), (150, 126, 30), (150, 122, 17), (150, 112, 17), (126, 112, 17)], 1.0, 12)
    W.heap(r, "sawdust", 150, 137, 7, 6, 5)


def kilns(r):
    """x 84..138, y 14..52: three rooms of block with great doors to the north."""
    q = r.to(84, 14)
    w, d, h = 54, 38, 16
    b = S.Building(q, w, d, h, 1, 14, seed=91, name="Secaderos")
    b.footing(floor="floor_mill")
    for i, x in enumerate((9.5, 27, 44.5)):
        b.gap(1, "x", d, x, 13, 13)
    b.window(1, "y", 0, 10, 5, 4, 8).window(1, "y", w, 10, 5, 4, 8)
    b.outside("block_old", b.top + 1.4, coping="concrete_old", plinth=("concrete_dark", 2.4))
    b.finish()
    b.flat_roof("gravel_dark", broken=[((36, 4, 53, 26), [(53, 4, False), (53, 26, True), (44, 22, True), (36, 4, False)])])
    q.wall("block_old", (18.2, 0), (18.2, d), F, b.top - 1.4, 1)
    q.wall("block_old", (35.8, 0), (35.8, d), F, b.top - 1.4, 1)
    for i, x in enumerate((9.5, 27, 44.5)):  # Their doors hang from a rail and go aside
        q.ghost().box("girder_rust", x - 8.4, d, 14.2, x + 8.4, d + 1.75, 14.9)
        o = (6, 7.6, 0)[i]
        y = d + 1.7
        if i == 2:  # This one fell
            q.to(46, d + 10, 0.03, 8).box("sheet_zinc_old", -7, -7, 0, 7, 7, 0.4)
            continue
        q.box("sheet_zinc_old", x - 7 + o, y, F + 0.1, x + 7 + o, y + 0.4, 14.25)
        for t in (-7, -0.25, 6.5):
            q.ghost().box("girder_rust", x + o + t, y + 0.4, F + 0.1, x + o + t + 0.5, y + 0.6, 14)
    z = F
    S.put(q, ("Planks", 6, 12, z, 90), ("Planks", 12.6, 12, z, 90), ("Planks", 6, 12, z + 5.4, 90), ("PlanksGrey", 12.6, 28, z, 90), ("PlanksGrey", 23, 11, z, 90), ("PlanksGrey", 30.6, 11, z, 90), ("PlanksGrey", 23, 11, z + 5.4, 90), ("Planks", 41, 27, z, 90))
    for x in (9, 27):
        q.ghost().rod("lagging", (x, 1, 12.6), (x, 34, 12.6), 1.0, sides=12)
        for y in (6, 30):
            q.ghost().rod("steel_dark", (x, y, 13.5), (x, y, b.top - 1.4), 0.08, sides=4)
    S.debris(q, 4, (38, 3, 52, 24), n=24, size=(0.4, 1.8), z=z)
    q.put("PanelLampOff", 27, 24, b.top - 1.4, 0)


def workshop(r):
    """x 152..228, y 12..66: benches, saws and what was finished. The east end burnt."""
    q = W.across(r, 152, 12, 76, 54)
    w, d, z = 54, 76, F
    b = S.Building(q, w, d, 21 - F, 1, seed=92, name="Muebles")
    b.gate("x", 0, 27, 14, 12, 1.0).gate("y", 0, 22, 14, 12, 0.7).door(1, "y", w, 40, swing=80).door(1, "y", 0, 40, swing=70)
    for y in (10, 26, 54, 66):
        b.window(1, "y", w, y, 8, 6, 4.5, cols=4, rows=3, frame="girder_red")
    for y in (8, 52, 66):
        b.window(1, "y", 0, y, 8, 6, 4.5, cols=4, rows=3, frame="girder_red", state=2)
    broken = {"N": lambda s: 9 + 5 * math.sin(s / 7) + 2 * math.sin(s * 1.3), "E": lambda s: 99 if s < 58 else max(9, 21.3 - (s - 58) * 0.72 + 1.4 * math.sin(s * 1.7)), "W": lambda s: 99 if s > 17 else max(9, 21.3 - (17 - s) * 0.7 + 1.5 * math.sin(s * 1.9))}
    b.footing(floor="floor_oil")
    b.outside("brick_old", inner="brick_soot", plinth=("concrete_dark", 2.4), broken=broken)
    b.finish(broken)
    S.trusses(q, w, 54, 21, 8, 4, "girder_red", 2.8, True, z, (), 2)
    S.gable(q, w, 54, 21, 8, 4, 2, "sheet_red", "sheet_rust", 2, {(0, 0, 3), (0, 1, 3), (1, 1, 3)}, {(1, 0, 3)}, {(0, 0, 1), (1, 0, 1)}, 6, "brick_old", (True, False))
    g = q.ghost()
    rng = np.random.default_rng(8)
    for x0, y0, x1, y1, h0 in ((6, 58, 40, 64, 12), (44, 60, 20, 73, 9), (8, 70, 30, 60, 6)):  # Beams that the fire brought down
        g.beam("burnt", (x0, y0, h0), (x1, y1, z + 0.5), 0.9, 1.2)
    shapes.soot(g, 27, 64, 14, z + 0.03, seed=4)
    S.mound(q, 6, 27, 67, 6, 2.6, "rubble_brick", z)
    S.debris(q, 7, (4, 54, 50, 74), "rubble_brick", 50, (0.3, 1.6), z=z)
    for x, y in ((12, 64), (42, 56), (38, 70)):
        q.put(base_burnt(r.store, "Bench0"), x, y, z, 30)
    for y in (12, 26):
        for x in (10, 20):
            q.put("Bench0", x, y + (x - 10) * 0.2, z, 0)
    S.put(q, ("TableSaw", 38, 12, z, 90), ("TableSaw", 38, 26, z, 90), ("Planer", 38, 42, z, 90), ("DrillPress", 49, 32, z, -90), ("PartsWall", 52.9, 19.6, z, -90), ("PlanksGrey", 14, 48, z, 3), ("Wardrobe", 52.9, 47, z, -90), ("Wardrobe", 6, 1.0, z, 180), ("Wardrobe", 12, 1.0, z, 180), ("Wardrobe", 42.8, 1.0, z, 180), ("Bookcase", 48.6, 1.2, z, 180), ("Extinguisher", 0.05, 32.6, z + 3, 90), ("Locker", 2, 47, z, 90), ("ToolCart", 28, 34, z, 60), ("Bin", 28, 3, z, 0))
    for i, (x, y, a) in enumerate(((16, 36, 20), (18.4, 36.4, 90), (20.6, 35.8, 200), (17, 39, 140), (24, 39, 10))):
        q.put("WoodChair", x, y, z, a)
    for x, y, a in ((21, 40, 40), (13, 40.4, 100)):
        S.tip(q, "WoodChair", x, y, z + 0.95, a, "x", 90)
    W.lamps(q, [(15, 19), (38, 19), (15, 42)], 16.4, 0.7, 4, 90, top=18.4)


def base_burnt(store, name):
    new = name + " quemado"
    if new not in store.props:
        old = store.props[name]
        store.props[new] = {**old, "solids": {"burnt": [g for v in old["solids"].values() for g in v]}, "lights": []}
    return new


def yard(r):
    # The roof of the boards that were sold, by the street of the east
    q = r.to(180, 84)
    w, d = 48, 52
    for x in (1, 24, 47):
        for y in (1, 17.6, 34.4, 51):
            q.box("timber_grey", x - 0.6, y - 0.6, -0.5, x + 0.6, y + 0.6, 16 + (x / 47) * 3)
    for y in (1, 17.6, 34.4, 51):
        q.ghost().beam("timber_grey", (-1.5, y, 16.0), (49.5, y, 19.2), 0.7, 1)
    for i in range(6):
        for j in range(2):
            if (i, j) in ((3, 0), (4, 0)):
                continue
            S.panel(q, "sheet_zinc_old" if (i + j) % 3 else "sheet_rust", -2 + j * 26, 16.5 + j * 1.6, 24 + j * 26, 18.13 + j * 1.6, i * 9 - 1, i * 9 + 8)
    for i, y in enumerate((6, 13, 26, 39, 46)):
        for x in (12, 36):
            if (i, x) not in ((1, 36), (3, 12)):
                q.put("Planks" if (i + x) % 3 else "PlanksGrey", x, y, 0, (i % 2) * 2)
                if (i * x) % 5 == 0:
                    q.put("Planks", x, y, 5.4, 1)
    W.gate(r, 104, 157, 26, 180)
    W.board(r, "TIMBERLINE SAWMILL", 60, 155, 180, 36, 7, "TIMBER AND FURNITURE", mat="girder_green")
    machines.truck(r, "Tractor1", "TrailerFlat", 145.1, 52, 0, 180, 0)
    for i in range(4):
        log(r.ghost(), (141.8 + i * 2.2, 14, 6.1), (141.8 + i * 2.2, 46, 6.1), 1.1)
    for i in range(3):
        log(r.ghost(), (142.9 + i * 2.2, 15, 8.0), (142.9 + i * 2.2, 45, 8.0), 1.1)
    S.put(r, ("Forklift", 172, 96, 0, 200), ("Pickup0", 128, 140, 0, 175), ("Skip", 171, 74, 0, 0), ("Generator", 76, 127, 0, 90), ("Barrel", 80, 113.6, 0, 0), ("Barrel", 80, 110.6, 0, 0))
    # A house of planks: the office of who bought the wood
    q = r.to(10, 126)
    b = S.Building(q, 34, 22, 12, 1, 10, seed=93, name="Oficina de madera")
    b.door(1, "x", 22, 10, swing=75, leaf="DoorWood").window(1, "x", 22, 24, 7, 5, 3.6).window(1, "y", 0, 11, 7, 5, 3.6).window(1, "x", 0, 10, 7, 5, 3.6).window(1, "y", 34, 11, 7, 5, 3.6)
    b.footing()
    b.outside("plank", b.top, "ply", plinth=None)
    b.finish()
    one = b.room(1, 0, 0, 34, 22, None, "plank", "ply", (2, 1))
    for y in (0.1, 7, 14, 21.5):
        q.ghost().box("timber_grey", 0, y, 10.4, 34, y + 0.4, 12.5)
    S.gable(q, 34, 22, 12.4, 6, 2, 2, "sheet_green", "sheet_rust", 1.6, {(1, 1, 0)}, (), (), 3, "plank")
    S.put(one, ("OfficeDesk", 24, 12, 0, 90), ("Armchair", 28, 12, 0, -80), ("Bookcase", 31.6, 4, 0, -90), ("Sofa", 5, 2, 0, 180), ("WoodChair", 19, 11, 0, 90), ("FilingCabinet", 32, 18.6, 0, -90), ("Plant", 3, 18, 0, 0), ("Wardrobe", 17, 0.9, 0, 180))
