"""Ridge Cement: the shed of the limestone, the tower and the kiln that burnt it, the mills, the silos under which lorries were filled and the hall of the sacks.
Its plot is 216 by 160; Kiln Street is at its south."""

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


def build(k):
    machines.props(k.store)
    r = k.of("Cementera").to(46, 232)
    shed(r.of("Cementera caliza"))
    tower(r.of("Cementera torre"))
    kiln(r.of("Cementera horno"))
    mills(r.of("Cementera molinos"))
    silos(r.of("Cementera silos"))
    packing(r.of("Cementera ensacado"))
    office(r.of("Cementera oficina"))
    yard(r.of("Cementera patio"))


def shed(r):
    """x 8..70, y 94..152: only posts and a roof over the heaps."""
    q = W.across(r, 8, 94, 62, 58)
    q.box("slab", -1, -1, -0.8, 59, 63, 0.2)
    S.trusses(q, 58, 62, 26, 9, 4, "girder_rust", 3, True, 0.2, (), 2)
    lost, hanging = W.wounds(58, 62, 26, 4, 3, ((38, 14, 13),), 3)
    S.gable(q, 58, 62, 26, 9, 4, 3, "sheet_zinc_old", "sheet_rust", 2, lost, hanging, seed=3, end="sheet_zinc_old")
    q.box("concrete_bad", -0.6, 0, 0, 0.8, 62, 8)  # Low walls at the north and at the west
    q.box("concrete_bad", 0, -0.8, 0, 40, 0.6, 8)
    q.box("concrete_bad", 1, 30, 0, 24, 31.4, 8)
    W.heap(q, "limestone", 13, 15, 10.4, 9, 3)
    W.heap(q, "clinker", 13, 46, 10.6, 8, 5)
    W.heap(q, "limestone", 38, 22, 6.5, 4, 7)
    S.sheets_on_floor(q, 4, (28, 4, 50, 26), 6, z=0.2)
    S.put(q, ("Skip", 50, 52, 0.2, 90), ("Barrel", 54, 8, 0.2, 0))
    W.gallery(r, (66, 120, 2), (91, 131, 38), 5, seed=3, foot=0, closed=0.6)


def tower(r):
    """x 84..108, y 118..144: five floors of concrete with the cyclones one over the other. One climbs to the top."""
    q = r.to(84, 118)
    w, d, n, st = 24, 26, 5, 16
    q.box("concrete_dark", -1.5, -1.5, -1, w + 1.5, d + 1.5, 0.3)
    g = q.ghost()
    for x in (0.9, w - 0.9):
        for y in (0.9, d - 0.9):
            q.box("concrete_old", x - 0.9, y - 0.9, 0, x + 0.9, y + 0.9, n * st)
    for i in range(1, n + 1):
        z = i * st
        for a, b, c, e in ((0, 0, w, 1.4), (0, d - 1.4, w, d), (0, 1.4, 1.4, d - 1.4), (w - 1.4, 1.4, w, d - 1.4)):
            q.box("concrete_old", a, b, z - 2.2, c, e, z)
        # The floor leaves room for the stairs at the south and for what falls in the middle
        parts.plate(q, "concrete_old", 1.4, 1.4, w - 1.4, d - 1.4, z - 0.9, z, [(1.4, 1.4, w - 5.6, 6.4) if i % 2 else (5.6, 1.4, w - 1.4, 6.4), (7, 12, 17, 22)])
        parts.rail(q, [(0.3, 0.3), (w - 0.3, 0.3), (w - 0.3, d - 0.3), (0.3, d - 0.3), (0.3, 0.3)], z, mat="machine_yellow") if i not in (2,) else parts.rail(q, [(0.3, d - 0.3), (0.3, 0.3), (w - 0.3, 0.3), (w - 0.3, d - 0.3)], z, mat="machine_yellow")
        parts.rail(q, [(1.4, 6.6), (w - 5.6, 6.6)] if i % 2 else [(5.6, 6.6), (w - 1.4, 6.6)], z, mat="machine_yellow")
        up = i % 2
        parts.stairs(q.to(1.6 if up else w - 1.6, 3.9, z - st + (0.3 if i == 1 else 0), -90 if up else 90), 4.2, st - (0.3 if i == 1 else 0), w - 7.4, "deck", "machine_yellow", "open", rail_mat="machine_yellow")
    for i in range(4):  # The cyclones
        z = i * st + 22
        c = q.to(12, 17)
        r0 = 4.7
        c.ghost().lathe("tank_rust" if i % 2 else "iron_brown", 0, 0, [(0, z - 9), (1.1, z - 9), (r0, z), (r0, z + 6.5), (1.8, z + 6.5), (1.8, z + 9), (0, z + 9)], 22)
        c.collide(-3.6, -3.6, z - 4, 3.6, 3.6, z + 6.5)
        c.ghost().pipe("tank_rust", [(0, 0, z + 8), (0, 0, z + 9)], 1.7, 12)
        c.ghost().rod("tank_rust", (4.2, 2.6, z + 4.6), (9.6, 2.6, z + 4.6), 1.3, sides=12)
        c.ghost().pipe("tank_rust", [(9.6, 2.6, z + 4.6), (9.6, 2.6, z + 13 if i < 3 else z + 17)], 1.3, 12)
    for i in range(n):  # Sheets that still close some of its sides
        for s, (a, b, yaw, long) in enumerate(((0, d, 180, d), (w, d + 0.3, 0, w))):
            if (i, s) in ((0, 0), (0, 1), (2, 1), (3, 0)):
                continue
            if s:
                g.box("sheet_zinc_old", 1.8, d - 0.2, i * st + 0.2, w - 1.8, d, i * st + st - 2.2)
            else:
                g.box("sheet_rust", 0, 1.8, i * st + 0.2, 0.2, d - 1.8, i * st + st - 2.2)
    g.pipe("tank_rust", [(21.6, 19.6, 84), (21.6, 19.6, 92), (12, 17, 92), (12, 17, 78)], 1.6, 12)


def kiln(r):
    """A tube of 88 that turned slowly, from the tower to its burner; the skin gave way between two of its piers."""
    a, b = (107, 131, 25), (194, 131, 18.5)
    f, long = W.aim(r, a, b)
    g = f.ghost()
    r0 = 5.2
    cut = (0.52 * long, 0.66 * long)
    for p, q in ((-4, cut[0]), (cut[1], long)):
        g.rod("tank_rust", (p, 0, 0), (q, 0, 0), r0, sides=26, caps=False)
        g.rod("brick_soot", (q, 0, 0), (p, 0, 0), r0 - 0.7, sides=26, caps=False)
    # Its inside is seen where it broke: the skin below stays
    n = 26
    noise = shapes.Noise(5, (4, 1.1), (1.5, 0.5))
    pts, faces = [], []
    for i in range(n // 2 + 1):
        t = math.pi + math.pi * i / (n // 2)
        for x in (cut[0], cut[1]):
            for rad in (r0, r0 - 0.7):
                pts.append((x, math.cos(t) * rad, math.sin(t) * rad))
    for i in range(n // 2):
        o = i * 4
        faces += [(o + 4, o, o + 2, o + 6), (o + 1, o + 5, o + 7, o + 3)]
    for e in (0, (n // 2) * 4):
        faces += [(e, e + 1, e + 3, e + 2), (e + 2, e + 3, e + 1, e)]
    g.mesh("rust_dark", pts, faces)
    for x in (cut[0], cut[1]):  # The edges of what broke
        c = [(x, math.cos(t) * rad, math.sin(t) * rad) for t in np.linspace(0, math.pi, 14) for rad in (r0, r0 - 0.7)]
        e = []
        for i in range(13):
            q = (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)
            e += [q, q[::-1]]
        g.mesh("rust_dark", c, e)
    for x in (14, 44, 76):
        g.rod("bed_steel", (x - 1.1, 0, 0), (x + 1.1, 0, 0), r0 + 0.8, sides=28)
        z = 25 - 6.5 * x / long
        px = 107 + (194 - 107) * x / long
        r.box("concrete_old", px - 3, 124, -1, px + 3, 138, z - r0 - 2.6)
        for s in (-1, 1):
            r.ghost().rod("machine_grey", (px - 1.3, 131 + s * 3.9, z - r0 - 0.7), (px + 1.3, 131 + s * 3.9, z - r0 - 0.7), 1.5, sides=16)
            r.ghost().box("machine_grey", px - 1.6, 131 + s * 3.9 - 0.8, z - r0 - 2.6, px + 1.6, 131 + s * 3.9 + 0.8, z - r0 - 1.6)
    g.rod("iron_old", (26, 0, 0), (27.6, 0, 0), r0 + 1.6, sides=36)  # The toothed wheel and its motor
    for i in range(36):
        t = 2 * math.pi * i / 36
        g.beam("iron_old", (26.8, math.cos(t) * (r0 + 1.5), math.sin(t) * (r0 + 1.5)), (26.8, math.cos(t) * (r0 + 2.1), math.sin(t) * (r0 + 2.1)), 0.5, 1.4, up=(1, 0, 0))
    r.box("concrete_old", 128, 119, -1, 138, 124.6, 12.6)
    machines.motor(r.ghost(), 133, 121.6, 14.4, 1.3, 4, "x")
    f.collide(-4, -4, -4, cut[0], 4, 4)
    f.collide(cut[1], -4, -4, long, 4, 4)
    f.collide(cut[0], -4, -r0, cut[1], 4, -r0 + 0.8)
    S.debris(r, 6, (150, 122, 168, 140), "rubble_brick", 40, (0.4, 1.8))
    # The house of the burner and the cooler under it
    q = r.to(190, 116)
    b = S.Building(q, 22, 32, 33 - F, 1, seed=61, name="Quemador")
    b.gate("x", 0, 11, 14, 13, 1.0).door(1, "y", 0, 6, swing=80).gap(1, "y", 0, 15, 13, 13, 12)
    b.window(1, "y", 22, 8, 7, 6, 19).window(1, "y", 22, 23, 7, 6, 19).window(1, "y", 22, 23, 7, 6, 4).window(1, "x", 32, 11, 9, 6, 19)
    W.close(b, 5, 3, "block_old", "sheet_zinc_old", 16, "block_old", "floor_mill", "sheet_zinc_old", "sheet_rust", 1, holes=(), clear=0, girder="girder_rust", seed=3, panels=2, deep=2)
    q.box("machine_grey", 2.6, 8, 11.6, 19.4, 22, 26)
    q.collide(2.6, 8, 11.6, 19.4, 22, 26)
    q.ghost().rod("pipe_yellow", (11, 15, 19), (20.6, 15, 19.6), 0.9, sides=12)
    q.ghost().pipe("pipe_yellow", [(20.4, 15, 19.6), (20.4, 15, 1), (20.4, 28, 1)], 0.6, 8)
    for x in (3.4, 18.6):
        for y in (8.8, 21.2):
            q.box("girder_rust", x - 0.6, y - 0.6, F, x + 0.6, y + 0.6, 11.6)
    q.ghost().hexa("machine_grey", [(8, 12, 5), (14, 12, 5), (14, 18, 5), (8, 18, 5)], [(3, 8.4, 11.6), (19, 8.4, 11.6), (19, 21.6, 11.6), (3, 21.6, 11.6)])
    S.mound(q, 5, 11, 15, 4.4, 2.6, "clinker", F)
    S.put(q, ("Cabinets", 12, 31.2, F, 0), ("Barrel", 19.4, 27, F, 0), ("Console", 3.6, 26.6, F, 90))


def mills(r):
    """x 84..146, y 62..106: two drums full of balls of steel."""
    q = W.across(r, 84, 62, 62, 44)
    b = S.Building(q, 44, 62, 28 - F, 1, seed=62, name="Molinos")
    b.gate("x", 0, 22, 18, 14, 1.0).gate("x", 62, 30, 16, 13, 0.5, 1.0).door(1, "y", 44, 34).door(1, "y", 0, 50, swing=70)
    for y in (10, 24, 46, 55):
        b.window(1, "y", 44, y, 8, 6, 4)
    for y in (10, 24, 38, 56):
        b.window(1, "y", 0, y, 8, 6, 4)
    W.close(b, 8, 5, "block_old", "sheet_zinc_old", 12, "block_old", "floor_mill", "sheet_zinc", "sheet_rust", 2, holes=((10, 50, 13),), girder="girder_green", seed=12)
    z = F
    for x, m in ((11, "machine_green"), (33, "rust_dark")):
        c = q.to(x, 34, z)
        g = c.ghost()
        g.rod(m, (0, -11, 6.6), (0, 11, 6.6), 4.4, sides=24)
        for y in (-10, -4, 4, 10):
            g.rod("iron_old", (0, y - 0.3, 6.6), (0, y + 0.3, 6.6), 4.6, sides=24)
        for s in (-1, 1):
            g.rod(m, (0, s * 11, 6.6), (0, s * 12.6, 6.6), 4.4, 1.8, 24)
            g.rod("bed_steel", (0, s * 12.6, 6.6), (0, s * 15.4, 6.6), 1.5, sides=16)
            c.box("concrete_old", -2.6, s * 14.2 - 1.6, 0, 2.6, s * 14.2 + 1.6, 5.2)
        for i in range(8):
            for y in (-7, 0, 7):
                t = 2 * math.pi * i / 8
                g.rod("bed_steel", (math.cos(t) * 4.3, y, 6.6 + math.sin(t) * 4.3), (math.cos(t) * 4.7, y, 6.6 + math.sin(t) * 4.7), 0.3, sides=6)
        c.collide(-4.2, -11.6, 2.4, 4.2, 11.6, 11)
        g.rod("iron_old", (0, 11.4, 6.6), (0, 12.2, 6.6), 5.4, sides=30)
        machines.motor(g, 0 if x > 20 else 0, 19.4, 3.4, 1.7, 4.4, "y")
        c.box("concrete_old", -2.2, 16.8, 0, 2.2, 22.4, 1.6)
    g = q.ghost()
    rng = np.random.default_rng(4)
    for _ in range(46):  # Balls that rolled out
        x, y, s = rng.uniform(26, 40), rng.uniform(8, 19), rng.uniform(0.2, 0.42)
        g.ball("rust_dark", x, y, z + s, s, 8, 4)
    S.put(q, ("Cabinets", 43.4, 19.4, z, -90), ("Workbench", 41.6, 55.2, z, -90), ("Locker", 42.3, 48, z, -90), ("Skip", 22, 55, z, 90), ("Barrel", 4, 59, z, 0), ("Barrel", 6.8, 59.4, z, 0), ("GasBottles", 3, 8, z, 90), ("Extinguisher", 43.4, 40, z + 3, -90), ("ToolCart", 24, 24, z, 60))
    W.lamps(q, [(22, 14), (22, 34), (22, 54)], 18, 0.5, 4, 90, top=25)
    S.debris(q, 5, (3, 38, 22, 58), n=20, size=(0.3, 1.2), z=z)


def silos(r):
    for i, (x, y) in enumerate(((172, 92), (197, 92), (172, 67), (197, 67))):
        W.silo(r, x, y, 11.6, 74 if i != 3 else 52, 18, "concrete_old" if i != 1 else "wall_bad", legs=8, words="RIDGE" if i == 2 else None, yaw=-100)
    # One is broken at its top; what it had runs down its side
    rng = np.random.default_rng(3)
    c = r.to(197, 67)
    shapes.broken_wall(c, "concrete_bad", (-8, 8), (8, 8), 52.8, lambda s: 56 + 8 * math.sin(math.pi * s / 16), 1.2, (), rebar=0.8, solid=False)
    W.heap(r, "cement", 206, 52, 9, 6, 6)
    # The house over them and what brought the powder up
    q = r.to(163, 60, 74.8)
    q.ghost().box("concrete_old", 3, 26, 0, 43, 38, 0.6)
    q.collide(3, 26, 0, 43, 38, 0.6)
    for a, e, holes in (((3, 26), (43, 26), [(4, 9.4, 0.6, 9.4), (16, 22, 3, 7), (30, 36, 3, 7)]), ((43, 26), (43, 38), [(3, 9, 3, 7)]), ((43, 38), (3, 38), [(8, 14, 3, 7), (24, 30, 3, 7)]), ((3, 38), (3, 26), [(2.4, 9.6, 0.6, 9.4)])):
        q.wall("sheet_zinc_old", a, e, 0.6, 12, 0.3, holes)
    q.box("sheet_rust", 2.4, 25.4, 12, 43.6, 38.6, 12.4)
    f = q.to(0, 0, 0.6)
    f.put("Belt20", 24, 34, 0, 0)
    parts.rail(r, [(163.6, 72.4), (163.6, 61.6), (180.4, 61.6), (180.4, 72.4)], 74.8, mat="machine_yellow")
    r.box("deck", 169, 77.6, 74.4, 175, 86.6, 74.8)
    for x in (169.2, 174.8):
        parts.rail(r, [(x, 78), (x, 86)], 74.8, mat="machine_yellow")
    # Stairs around a mast, at the west of the silos
    m = r.to(154, 88)
    st, n = 12.4, 6
    for x in (-5, 5):
        for y in (-5, 5):
            m.box("girder_rust", x - 0.5, y - 0.5, 0, x + 0.5, y + 0.5, 76)
    for i in range(n):
        z = i * st + (0.4 if i == 0 else 0)
        h = (i + 1) * st + (0.4 if i == n - 1 else 0)
        s = 1 if i % 2 == 0 else -1
        parts.stairs(m.to(-2.6 * s, -3 * s, z, 0 if s > 0 else 180), 4.2, h - z, 7.6, "deck", "machine_yellow", "open", rail_mat="machine_yellow", step=1.3)
        y0, y1 = (4.6, 9) if s > 0 else (-9, -4.6)
        m.box("deck", -5.4, y0, h - 0.3, 5.4, y1, h)
        parts.rail(m, [(-5.2, y0), (-5.2, y1 if s > 0 else y0), (-5.2, y1), (5.2, y1), (5.2, y0)] if s > 0 else [(-5.2, y1), (-5.2, y0), (5.2, y0), (5.2, y1)], h, mat="machine_yellow") if i < n - 1 else None
        for x in (-5, 5):
            m.ghost().beam("girder_rust", (x, -5, z), (x, 5, h), 0.3)
    m.box("deck", 5, -9, 74.5, 13, -4.6, 74.8)


def packing(r):
    """x 92..160, y 8..48. At its south, a dock for the lorries."""
    q = W.across(r, 92, 12, 68, 38)
    b = S.Building(q, 38, 68, 22 - F, 1, seed=63, name="Ensacado")
    for y in (12, 34, 56):
        b.gate("y", 38, y, 13, 12, (1.0, 0.0, 0.8)[(y - 12) // 22], 0.9 if y == 34 else 0)
    b.gate("x", 0, 14, 14, 13, 1.0).door(1, "y", 0, 40, swing=80).gap(1, "x", 68, 12, 8, 9)
    for y in (10, 24, 54):
        b.window(1, "y", 0, y, 8, 6, 5)
    W.close(b, 7, 5, "block_old", "sheet_green", 13, "block_old", "floor_grey", "sheet_zinc", "sheet_zinc_old", 2, holes=((30, 48, 9),), girder="girder", seed=15, panels=3)
    z = F
    S.put(q, *[("SackPallet", 5 + (i % 2) * 5.4, 28 + (i // 2) * 5.6 + (8 if i > 3 else 0), z, 90 + i) for i in range(8)], ("SackPallet", 5, 28, z + 3.8, 88), ("Forklift", 17, 56, z, 110),
          ("Belt20", 20, 24, z, 90), ("Belt10", 20, 40, z, 90), ("Cabinets", 0.9 + 0.2, 8, z, 90), ("HandTruck", 30, 30, z, 60), ("Pallet", 35, 23.4, z, 0), ("Pallet", 35, 23.4, z + 0.7, 6), ("WallMedkit", 24, 0.6, z + 4.4, 180))
    c = q.to(20, 9, z)  # The machine that filled sacks: a wheel with six mouths
    c.drum("machine_green", 0, 0, 0, 1.6, 3, 16)
    c.ghost().lathe("machine_green", 0, 0, [(0, 3), (4.4, 3), (4.4, 6), (2.2, 9), (2.2, 13), (0, 13)], 18)
    c.collide(-3.6, -3.6, 0, 3.6, 3.6, 9)
    for i in range(6):
        t = 2 * math.pi * i / 6
        c.ghost().rod("machine_grey", (math.cos(t) * 4.2, math.sin(t) * 4.2, 4), (math.cos(t) * 5.6, math.sin(t) * 5.6, 3.8), 0.3, sides=8)
        if i % 2:
            c.to(math.cos(t) * 5.6, math.sin(t) * 5.6, 0, math.degrees(t)).ghost().box("sack", -0.5, -0.8, 1.2, 0.5, 0.8, 3.7, 0.2)
    c.ghost().rod("pipe_grey", (0, 0, 13), (0, 0, 21), 1.2, sides=12)
    for i, y in enumerate((17, 21, 26, 30)):
        q.to(20, y, z + 3.2, 90 + i * 7).ghost().box("sack", -1.1, -0.65, 0, 1.1, 0.65, 0.62, 0.22)
    shapes.disc(q.ghost(), "cement", 20, 12, 8, z + 0.05, 4, 0.5)
    W.lamps(q, [(20, 14), (20, 34), (28, 54)], 16, 0.5, 6, 90, top=19.6)


def office(r):
    """x 10..52, y 12..42: the room from which the kiln was run, the laboratory and the lockers."""
    q = r.to(10, 14)
    w, d = 44, 30
    b = S.Building(q, w, d, 13, 1, 10.6, seed=64, name="Oficina")
    b.door(1, "x", 0, 22, 6.4).door(1, "x", 15, 10, swing=75).door(1, "x", 15, 34, swing=70).door(1, "x", d, 34, swing=-80).gap(1, "y", 17, 7, 7, 9).gap(1, "y", 28, 7, 7, 9)
    for x in (8, 35):
        b.window(1, "x", 0, x, 8, 5, 4)
    b.window(1, "x", d, 10, 9, 5, 4).window(1, "y", w, 7, 7, 5, 4).window(1, "y", w, 23, 7, 5, 4).window(1, "y", 0, 7, 7, 5, 4).window(1, "y", 0, 23, 7, 5, 4)
    b.footing()
    b.outside("render_white", b.top + 1.8, "plaster_worn", coping="concrete_old", band="machine_green")
    b.flat_roof("gravel_dark", broken=[((2, 17, 16, 29), [(2, 29, False), (2, 17, False), (9, 17, True), (6, 29, False)])])
    b.finish()
    one = b.room(1, 0, 0, 17, 15, "plaster_worn", "lino", "ceiling_old", (1, 1))
    b.room(1, 17, 0, 28, 15, "plaster_green", "lino_dark", "ceiling_old", (1, 1))
    b.room(1, 28, 0, w, 15, "plaster_worn", "lino", "ceiling_old", (1, 1), dark=0.2)
    b.room(1, 0, 15, 22, d, "tile_old", "tile_floor", None, (0, 0))
    b.room(1, 22, 15, w, d, "plaster_green", "tile_floor", "ceiling_old", (2, 1))
    one.put("BigConsole", 37.8, 7.6, 0, 0, 0.8)
    S.put(one, ("OfficeDesk", 6, 9, 0, 3), ("Chair", 6, 12.4, 0, 190), ("FilingCabinet", 2.2, 3, 0, 90), ("FilingCabinet", 14.6, 13.4, 0, 0), ("Bin", 2, 13, 0, 0), ("Bench", 26.4, 9.4, 0, -90), ("Plant", 18.8, 13, 0, 0),
          ("Armchair", 36, 3.6, 0, 180), ("ServerRack", 42, 14.3, 0, 0), ("Workbench", 12.4, 27.4, 0, 0), ("SteelCounter", 1.0, 22, 0, 90), ("Rack", 20, 24, 0, 90),
          ("LockerBank", 42.8, 22.6, 0, -90), ("ChangingBench", 36, 20.4, 0, 90), ("Shower", 25.6, 29.2, 0, 0), ("Locker", 28, 17, 0, 180), ("Extinguisher", 18, 1, 3, 180))
    S.debris(one, 4, (3, 17, 16, 28), n=20, size=(0.4, 1.7))


def yard(r):
    W.gate(r, 74, 3.4, 26, 0, back=-2)
    W.board(r, "RIDGE CEMENT", 32, 7, 0, 30, 6, None, 14, mat="machine_green")
    machines.truck(r, "Tractor2", "TrailerTank", 74, 74, 0, 184, 4)
    machines.truck(r, "Tractor0", "TrailerTip", 172, 32, 0, 0, 0)
    S.put(r, ("SackPallet", 164, 40, 0, 0), ("SackPallet", 164, 34, 0, 5), ("Transformer", 208, 106.6, 0, 90), ("Skip", 16, 84, 0, 0), ("Tractor1", 208, 20, 0, 170), ("Barrier", 90, 56, 0, 14))
    shapes.disc(r.ghost(), "cement", 172, 67, 9, 0.06, 5, 0.6)
    shapes.disc(r.ghost(), "cement", 197, 92, 8, 0.06, 7, 0.6)
    W.chimney(r, 118, 146, 3.4, 2.4, 96, "tank_rust", ("machine_red", "paint_white"), broken=0, seed=3, hoops=False, plinth=True)
    r.ghost().pipe("tank_rust", [(106, 141, 40), (114.6, 146, 40)], 1.5, 12)
