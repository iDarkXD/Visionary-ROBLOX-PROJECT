"""West Mill: four floors of brick where cotton was opened, spun, woven and sewn; the shed of the looms, the dye house and the boilers with their chimney.
Its plot is 238 by 166; Foundry Road is at its north and Mill Street at its east. The east end of the big building fell."""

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
CLOTHS = ("cloth_red", "cloth_blue", "cloth_ochre", "cloth_raw", "cloth_green")


def props(store):
    if "Loom" in store.props:
        return
    for name, cloth in (("Loom", "cloth_raw"), ("LoomRed", "cloth_red"), ("LoomBlue", "cloth_blue")):  # 7 x 6
        p = kit.prop(store, name)
        g = p.ghost()
        for x in (-3.2, 3.2):
            g.box("machine_green", x - 0.25, -2.6, 0, x + 0.25, -2.0, 3.4)
            g.box("machine_green", x - 0.25, 2.0, 0, x + 0.25, 2.6, 4.4)
            g.box("machine_green", x - 0.25, -2.6, 0.6, x + 0.25, 2.6, 1.1)
            g.box("machine_green", x - 0.25, -0.4, 1, x + 0.25, 0.4, 6.4)
            g.beam("machine_green", (x, -2.3, 3.2), (x, 2.3, 4.2), 0.4)
        g.box("machine_green", -3.4, -0.4, 6.1, 3.4, 0.4, 6.6)
        g.rod(cloth, (-3.0, -2.3, 2.0), (3.0, -2.3, 2.0), 0.7, sides=14)
        g.rod("cloth_raw", (-3.0, 2.3, 2.4), (3.0, 2.3, 2.4), 1.0, sides=16)
        for x in (-3.0, 3.0):
            g.rod("iron_old", (x - 0.06, 2.3, 2.4), (x + 0.06, 2.3, 2.4), 1.3, sides=18)
        g.mesh(cloth, [(-2.8, -2.3, 3.3), (2.8, -2.3, 3.3), (2.8, 0, 3.6), (-2.8, 0, 3.6)], [(0, 1, 2, 3), (3, 2, 1, 0)])
        g.mesh("cloth_raw", [(-2.8, 0, 3.6), (2.8, 0, 3.6), (2.8, 2.3, 4.3), (-2.8, 2.3, 4.3)], [(0, 1, 2, 3), (3, 2, 1, 0)])
        for y in (-0.15, 0.2):
            g.box("bed_steel", -2.9, y - 0.05, 2.8, 2.9, y + 0.05, 5.4)
        g.box("timber", -3.6, -1.1, 3.0, 3.6, -0.7, 3.4)
        g.rod("machine_yellow", (3.5, 1.2, 1.8), (3.9, 1.2, 1.8), 1.1, sides=16)
        machines.motor(g, 2.4, 1.2, 0.8, 0.5, 1.2, "x", "machine_grey")
        p.collide(-3.6, -2.7, 0, 3.9, 2.7, 4.6)
    p = kit.prop(store, "Spinner")  # 20 long: two rows of bobbins
    g = p.ghost()
    for x in (-9.6, 9.6):
        g.box("machine_green", x - 0.4, -1.5, 0, x + 0.4, 1.5, 6.6, 0.1)
    g.box("machine_green", -9.4, -1.4, 0.4, 9.4, 1.4, 1.6)
    for s in (-1, 1):
        g.box("bed_steel", -9.4, s * 1.4 - 0.25, 1.6, 9.4, s * 1.4 + 0.25, 1.8)
        g.box("machine_green", -9.4, s * 0.5 - 0.12, 4.4, 9.4, s * 0.5 + 0.12, 4.8)
        for i in range(24):
            x = -8.9 + i * 0.775
            if (i * 7 + s) % 11 == 0:
                continue
            g.rod("cloth_raw", (x, s * 1.4, 1.8), (x, s * 1.4, 3.1), 0.2, 0.1, 6)
        for i in range(12):
            x = -8.6 + i * 1.56
            g.rod("cloth_raw" if i % 5 else "timber", (x, s * 0.8, 5.0), (x, s * 0.8, 6.2), 0.42, sides=8)
    g.box("bed_steel", -9.4, -1.2, 4.85, 9.4, 1.2, 4.98)
    g.box("bed_steel", -9.4, -0.1, 6.4, 9.4, 0.1, 6.6)
    p.collide(-10, -1.7, 0, 10, 1.7, 6.4)
    p = kit.prop(store, "Bale")
    p.box("cloth_raw", -2.2, -1.5, 0, 2.2, 1.5, 2.8, 0.25)
    for x in (-1.3, 0, 1.3):
        p.box("steel_dark", x - 0.08, -1.54, -0.0, x + 0.08, 1.54, 2.84, solid=False)
    p = kit.prop(store, "ClothRolls")  # On their rack: 8 x 3
    g = p.ghost()
    for x in (-3.9, 3.9):
        for y in (-1.3, 1.3):
            g.box("machine_grey", x - 0.12, y - 0.12, 0, x + 0.12, y + 0.12, 7.4)
        for z in (0.6, 2.9, 5.2):
            g.box("machine_grey", x - 0.12, -1.3, z - 0.2, x + 0.12, 1.3, z)
    for j, z in enumerate((0.6, 2.9, 5.2)):
        for y in (-1.3, 1.3):
            g.box("machine_grey", -3.9, y - 0.1, z - 0.2, 3.9, y + 0.1, z)
        for i in range(3):
            if (i, j) != (1, 2):
                g.rod(CLOTHS[(i * 2 + j) % 5], (-4.2 + 0.2 * i, -0.85 + i * 0.85, z + 0.55), (4.0 + 0.1 * j, -0.85 + i * 0.85, z + 0.55), 0.5, sides=10)
    p.collide(-4.2, -1.4, 0, 4.2, 1.4, 7.4)
    p = kit.prop(store, "SewingTable")  # 4 x 2.6; who sews is at -y
    g = p.ghost()
    g.box("timber", -2, -1.3, 2.7, 2, 1.3, 2.9)
    for x in (-1.7, 1.7):
        g.box("iron_old", x - 0.1, -1.0, 0, x + 0.1, 1.0, 0.2)
        g.box("iron_old", x - 0.1, -0.15, 0, x + 0.1, 0.15, 2.7)
    g.box("iron_old", -1.7, -0.1, 1.2, 1.7, 0.1, 1.35)
    g.box("paint_black", -0.9, -0.2, 2.9, 1.2, 0.4, 3.1)
    g.box("paint_black", 0.7, -0.1, 3.1, 1.2, 0.3, 4.1)
    g.box("paint_black", -0.9, -0.1, 3.8, 1.2, 0.3, 4.3)
    g.box("paint_black", -0.9, -0.1, 3.3, -0.6, 0.3, 3.8)
    g.rod("bright", (1.2, 0.1, 3.9), (1.45, 0.1, 3.9), 0.4, sides=12)
    g.box("cloth_blue", -1.9, -1.0, 2.9, -0.8, 0.8, 3.05)
    p.collide(-2, -1.3, 0, 2, 1.3, 3)
    for name, dye in (("DyeVatRed", "cloth_red"), ("DyeVatBlue", "cloth_blue"), ("DyeVatOchre", "cloth_ochre")):  # 9 x 6
        p = kit.prop(store, name)
        g = p.ghost()
        for a, b, c, d in ((-4.5, -3, 4.5, -2.7), (-4.5, 2.7, 4.5, 3), (-4.5, -2.7, -4.2, 2.7), (4.2, -2.7, 4.5, 2.7)):
            g.box("stainless_old", a, b, 0, c, d, 4.4)
        g.box("stainless_old", -4.5, -3, 0, 4.5, 3, 0.4)
        g.box(dye, -4.2, -2.7, 0.4, 4.2, 2.7, 3.0)
        g.box("machine_grey", -4.7, -3.2, 4.2, 4.7, -2.9, 4.6)
        g.box("machine_grey", -4.7, 2.9, 4.2, 4.7, 3.2, 4.6)
        for x in (-4.4, 4.4):
            for y in (-2.2, 2.2):
                g.box("machine_grey", x - 0.15, y - 0.15, 4.4, x + 0.15, y + 0.15, 8)
            g.box("machine_grey", x - 0.15, -2.2, 7.8, x + 0.15, 2.2, 8.1)
        for y in (-1.6, 1.6):
            g.rod("bed_steel", (-4.4, y, 7.6), (4.4, y, 7.6), 0.35, sides=10)
            g.box(dye, -3.4, y - 0.38, 3.0, 3.4, y - 0.32, 7.6)
        p.collide(-4.7, -3.2, 0, 4.7, 3.2, 4.6)


def build(k):
    machines.props(k.store)
    props(k.store)
    r = k.of("Textil").to(-262, -192)
    block(r)
    weaving(r.of("Textil telares"))
    dye(r.of("Textil tintorería"))
    boilers(r.of("Textil calderas"))
    yard(r.of("Textil patio"))


ST = 15


def edge(n, y):
    """Where the floor n ends at the side that fell."""
    return {2: 134, 3: 122, 4: 110, 5: 100}[n] + 5 * math.sin(y / 5 + n * 1.7) + 2.4 * math.sin(y / 1.9 + n)


def fall(x):
    """How high the long walls are, by x."""
    if x < 104:
        return 99
    t = min(1, (x - 104) / 34)
    return 61 - 47 * t ** 0.8 + 2.2 * math.sin(x * 0.9) + 1.1 * math.sin(x * 2.3)


def block(r):
    """x 10..150, y 106..154: four floors."""
    q = r.to(10, 108)
    w, d = 140, 46
    b = S.Building(q, w, d, ST, 4, 13.2, seed=71, name="Hilandería")
    broken = {"S": lambda s: fall(s - 1), "N": lambda s: fall(w + 1 - s), "E": lambda s: 13 + 5 * math.sin(s / 6) + 2 * math.sin(s * 1.1)}
    b.door(1, "x", d, 9, 7, leaf="DoorWood", both=True).gate("x", d, 66, 14, 11, 1.0).gate("x", 0, 44, 14, 11, 0.8).door(1, "x", 0, 9, swing=70)
    for n in range(1, 5):
        for i in range(10):
            x = 25 + i * 12
            if n == 1 and x in (61, 73):
                continue
            b.window(n, "x", d, x, 7, 8, 3, cols=4, rows=3, frame="girder_green")
        for i in range(10):
            x = 25 + i * 12
            if n == 1 and x in (37, 49):
                continue
            b.window(n, "x", 0, x, 7, 8, 3, cols=4, rows=3, frame="girder_green")
        b.window(n, "y", 0, 33, 7, 8, 3, cols=4, rows=3, frame="girder_green").window(n, "y", 0, 23, 7, 8, 3, cols=4, rows=3, frame="girder_green")
        b.gap(n, "y", 18, 23, 9, 10)
    b.footing(floor="floor_oil")
    b.outside("brick_old", b.top + 1.6, "brick_white", plinth=("stone_trim", 2.2), broken=broken, pillars=("brick_old", 12, 2.2, 0.7), band="brick_soot", coping="stone_trim")
    b.finish(broken)
    hole = (1, 1, 17, 14.4)
    for n in range(2, 6):
        z = b.level(n)
        solid = 96 if n == 5 else 104 if n == 4 else 112 if n == 3 else 124
        holes = [hole] if n < 5 else []
        if n == 4:
            holes.append((52, 24, 64, 36))
        parts.plate(q, "plank" if n < 5 else "gravel_dark", 0, 0, solid, d, z - 0.5, z, holes)
        parts.plate(q.ghost(), "timber_grey", 0, 0, solid, d, z - 0.7, z - 0.5, holes)
        ys = list(np.linspace(0, d, 24))
        out = [(solid, 0, 0), *[(edge(n, y), y) for y in ys], (solid, d)]
        shapes.flat(q.ghost(), "plank" if n < 5 else "gravel_dark", [(p[0], p[1]) for p in out], z - 0.7, z, under="timber_grey")
        for i in range(6):
            y0, y1 = d * i / 6, d * (i + 1) / 6
            e = min(edge(n, y) for y in np.linspace(y0, y1, 5))
            if e > solid + 0.5:
                q.collide(solid, y0, z - 0.7, e, y1, z)
        g = q.ghost()
        for x in np.arange(0.8, edge(n, 23) + 3, 12):  # Beams from wall to wall
            if x > 1 and x < edge(n, 12) + 4:
                g.box("timber_grey", x - 0.5, 0, z - 2.1, x + 0.5, d, z - 0.7)
        rng = np.random.default_rng(n)
        for _ in range(9):  # Boards that stick out
            y = rng.uniform(2, d - 2)
            e = edge(n, y)
            g.beam("plank", (e - 3, y, z - 0.3), (e + rng.uniform(1.5, 5), y + rng.uniform(-0.6, 0.6), z - rng.uniform(0.2, 2.6)), 0.9, 0.3)
    # Posts of iron in two rows, up to where there is something to carry
    for x in np.arange(24.8, 134, 12):
        for y in (15.5, 31):
            for n in range(1, 5):
                if edge(n + 1, y) > x + 1:
                    z = b.level(n)
                    q.box("iron_old", x - 0.45, y - 0.45, z, x + 0.45, y + 0.45, z + ST - 2.1, 0.15)
                    q.ghost().box("iron_old", x - 0.9, y - 0.9, z + ST - 2.9, x + 0.9, y + 0.9, z + ST - 2.1)
    # The stairs, in the west end, behind their own wall
    for n in range(1, 5):
        z = b.level(n)
        q.wall("brick_white", (18, 0.5), (18, d - 0.5), z, z + ST - (0.7 if n < 4 else 0.9), 0.9, [(h[0] - 0.5, h[1] - 0.5, h[2] + z, h[3] + z) for h in b.holes(n, "y", 18)])
        q.box("brick_white", 0.5, 14.4, z, 6.4, 15, z + 3.6) if n > 1 else None
        s = q.to(0, 0, z)
        if n < 4:
            parts.stairs(s.to(4.6, 14.2, 0, 180), 6, ST / 2, 8.6, "deck", "iron_old", "open", rails=(True, True), rail_mat="iron_old")
            s.box("deck", 1, 1, ST / 2 - 0.3, 17, 5.6, ST / 2)
            parts.stairs(s.to(13, 5.6, ST / 2), 6, ST / 2, 8.8, "deck", "iron_old", "open", rails=(True, True), rail_mat="iron_old")
        S.put(s, ("Extinguisher", 17.3, 30, 3, -90))
        if n > 1:
            parts.rail(s, [(1, 14.6), (9.6, 14.6)], 0, mat="iron_old")
        q.put("PanelLamp" if n in (1, 3) else "PanelLampOff", 9, 30, z + ST - 2.2, 90)
    floors(q, b)
    # What fell, in a heap that one can climb to the first floor
    c = q.to(133, 23)
    noise = shapes.Noise(8, (13, 1.6), (5, 0.8))

    def high(x, y):
        u, v = (x - 2) / 24, y / 27
        return max(-0.4, 14 * (1 - (u * u + v * v)) ** 1 + noise(x * 1.3 + y) * 1.2) if u * u + v * v < 1 else -0.4

    shapes.heap(c, "rubble_brick", (-20, -25, 27, 25), high, 2.4, 6, 0.5, 0.1)
    for f, h in ((0.86, 3.2), (0.7, 6.6), (0.5, 10), (0.3, 12.4)):
        c.collide(2 - 24 * f, -25 * f, 0, 2 + 24 * f, 25 * f, h)
    rng = np.random.default_rng(9)
    for i in range(24):
        a, u = rng.uniform(0, 6.3), rng.uniform(0.2, 1.1)
        x, y = 2 + math.cos(a) * 24 * u, math.sin(a) * 25 * u
        z = max(0, high(x, y) - 0.4)
        if i % 3:
            shapes.slab_piece(c, rng, "brick_bad", x, y, z, rng.uniform(3, 7), rng.uniform(2, 5), 1.0, None, False, 0)
        else:
            t = rng.uniform(0, 3.14)
            c.ghost().beam("timber_grey", (x - math.cos(t) * 5, y - math.sin(t) * 5, z + 0.6), (x + math.cos(t) * 5, y + math.sin(t) * 5, z + rng.uniform(1, 4)), 1, 1.3)
    for i, ch in enumerate("WEST MILL"):  # Painted between the third floor and the fourth
        if ch != " " and i != 6:
            q.ghost().text("paint_white", ch, 92 - i * 8.4, d + 1.06, b.level(4) - 1.0, 4.6, 180, deep=0.12)
    # On the roof, over the stairs: the tank of water of the fire pipes
    t = q.to(9, 23, b.level(5))
    for x in (-5, 5):
        for y in (-5, 5):
            t.box("girder_rust", x - 0.5, y - 0.5, 0, x + 0.5, y + 0.5, 11)
    for a, c_ in (((-5, -5), (5, -5)), ((5, -5), (5, 5)), ((5, 5), (-5, 5)), ((-5, 5), (-5, -5))):
        t.ghost().beam("girder_rust", (*a, 0.5), (*c_, 10.5), 0.35)
        t.ghost().beam("girder_rust", (*c_, 0.5), (*a, 10.5), 0.35)
    t.box("girder_rust", -6.4, -6.4, 11, 6.4, 6.4, 12)
    t.ghost().lathe("timber_grey", 0, 0, [(0, 12), (6, 12), (6, 23), (6.5, 23), (0, 28.6)], 22)
    for z in (13.4, 16.4, 19.4, 21.8):
        t.ghost().lathe("rust_dark", 0, 0, [(6.02, z), (6.14, z), (6.14, z + 0.35), (6.02, z + 0.35)], 22)
    t.collide(-5, -5, 12, 5, 5, 25)


def floors(q, b):
    one, two, three, four = (q.to(0, 0, b.level(n)) for n in (1, 2, 3, 4))
    # Below: bales that came in, and the machines that opened them
    rng = np.random.default_rng(3)
    for i in range(4):
        for j in range(3):
            for h in range(3 - (i + j) % 3):
                one.put("Bale", 23 + j * 3.4, 24 + i * 4.7, h * 2.85, 90 + rng.uniform(-3, 3))
    for x in (80, 96):
        for y in (9, 38):
            c = one.to(x, y)
            g = c.ghost()
            c.box("machine_green", -6, -3.4, 0, 6, 3.4, 5.4, 0.2)
            g.rod("iron_old", (0, -3.7, 5), (0, 3.7, 5), 2.4, sides=20)
            g.rod("machine_yellow", (-3, 3.4, 3), (-3, 3.8, 3), 1.6, sides=16)
            g.rod("cloth_raw", (4.6, -3, 5.9), (4.6, 3, 5.9), 0.9, sides=12)
            g.hexa("machine_green", [(-6, -3, 5.4), (-3, -3, 5.4), (-3, 3, 5.4), (-6, 3, 5.4)], [(-7.6, -3, 8), (-3.4, -3, 8), (-3.4, 3, 8), (-7.6, 3, 8)])
    S.put(one, ("HandTruck", 40, 24, 0, 20), ("Bale", 40, 24, 1.4, 20), ("Skip", 56, 5.4, 0, 0), ("ToolCart", 72, 24, 0, 40), ("Reception", 12, 38, 0, 180), ("Bench", 2, 26, 0, 90), ("Locker", 28, 2, 0, 180), ("Locker", 31, 2, 0, 180), ("Plant", 2.6, 43, 0, 0), ("SackPallet", 108, 6, 0, 0), ("Barrel", 104, 42, 0, 0), ("WallMedkit", 18.6, 38, 4.4, 90))
    for x in (30, 66, 90, 114):
        for y in (8, 38):
            one.put("PanelLamp" if (x + y) % 5 == 0 else "PanelLampOff", x, y, ST - 2.2, 90)
    # The first floor: spinning
    for i in range(6):
        for j, y in enumerate((8, 23.4, 38)):
            x = 32 + i * 13
            if (i, j) in ((3, 1), (5, 2)):
                continue
            two.put("Spinner", x, y, 0, 90, 0.62) if y != 23.4 else two.put("Spinner", x, y, 0, 90, 0.6)
    S.put(two, ("ClothRolls", 23, 42.6, 0, 0), ("HandTruck", 72, 24, 0, 80), ("Locker", 19.6, 8, 0, 90), ("Locker", 19.6, 11, 0, 90))
    # The second: tables for cutting, and rolls
    for x in (34, 58, 82):
        for y in (9, 38):
            c = three.to(x, y)
            c.box("timber", -8.6, -2.6, 2.9, 8.6, 2.6, 3.2)
            for a in (-8, 0, 8):
                for e in (-2.2, 2.2):
                    c.ghost().box("timber_grey", a - 0.25, e - 0.25, 0, a + 0.25, e + 0.25, 2.9)
            c.ghost().box(CLOTHS[(x + y) % 5], -7.6, -2.0, 3.2, 1 + x % 7, 2.0, 3.36)
            c.ghost().rod(CLOTHS[(x + y) % 5], (-7.8, -2.1, 3.7), (-7.8, 2.1, 3.7), 0.5, sides=10)
    S.put(three, *[("ClothRolls", 28 + i * 10, 23.2, 0, 0) for i in range(3)], ("ClothRolls", 19.9, 9, 0, 90), ("ClothRolls", 70, 44.0, 0, 0), ("Bin", 45, 3, 0, 0))
    # The third: where they sewed, by the light of the windows
    for i in range(9):
        for y in (6, 13, 34, 41):
            x = 25 + i * 8
            if 50 < x < 66 and y == 34:
                continue
            if (i * 3 + y) % 7 == 0:
                S.tip(four, "SewingTable", x, y, 1.4, 30 * i, "x", 90)
                continue
            four.put("SewingTable", x, y, 0, 180 if y in (6, 34) else 0)
            four.put("Chair", x + 0.4, y + (2.6 if y in (6, 34) else -2.6), 0, (y * 7 + i * 20) % 60 - 30 + (180 if y in (6, 34) else 0))
    S.put(four, ("ClothRolls", 23, 24, 0, 90), ("Locker", 19.6, 41, 0, 90))
    rng = np.random.default_rng(5)
    for s, m in ((two, 90), (three, 84), (four, 76)):
        for _ in range(12):
            x, y = rng.uniform(22, m), rng.uniform(3, 43)
            s.to(x, y, 0.02 + _ * 0.004, rng.uniform(0, 360)).ghost().box(CLOTHS[_ % 5], -rng.uniform(0.8, 2), -1, 0, rng.uniform(0.8, 2), 1, 0.05)
        S.debris(s, m, (22, 2, m + 10, 44), "rubble_brick", 24, (0.3, 1.2))


def weaving(r):
    """x 10..114, y 20..92: the light of the north for forty looms."""
    q = r.to(10, 20)
    w, d = 104, 72
    b = S.Building(q, w, d, 17 - F, 1, seed=72, name="Telares")
    b.gate("y", w, 30, 14, 12, 1.0).door(1, "x", d, 20, 7, both=True).door(1, "x", 0, 80, swing=80).gate("y", 0, 50, 14, 12, 0.4, 0.8)
    for x in (8, 34, 48, 62, 76, 90):
        b.window(1, "x", d, x, 7, 7, 4, cols=4, rows=3, frame="girder_green")
    for x in (10, 24, 38, 52, 66, 94):
        b.window(1, "x", 0, x, 7, 7, 4, cols=4, rows=3, frame="girder_green")
    b.breach(1, "y", w, 56, 13, 11)
    b.breach_mat = ("brick_bad", "brick_white", "rubble_brick")
    b.footing(floor="floor_mill")
    b.outside("brick_old", b.top, "brick_white", plinth=("stone_trim", 2.2), pillars=("brick_old", 14, 1.8, 0.5))
    b.finish()
    S.sawtooth(q, w, d, 17, 6, 8, seed=4, lost={(1, 3), (1, 4), (2, 3), (4, 0)}, frame="girder_green", broken=0.4)
    z = F
    S.posts(q, [(x, y) for x in (21, 42, 62, 83) for y in (24, 48)], 16.4, "iron_old", z, 0.9, guard=False)
    names = ("Loom", "LoomRed", "LoomBlue")
    for i in range(8):
        for j in range(5):
            x, y = 9.4 + i * 10.6 + (3 if i > 3 else 0), 8 + j * 12.4
            if (i, j) in ((7, 4), (7, 2), (3, 2), (0, 3)) or abs(x - 83) < 4 and y in (20.4, 45.2):
                continue
            q.put(names[(i + 2 * j) % 3 if (i * j) % 4 else 0], x, y, z, 0)
    S.sheets_on_floor(q, 5, (58, 8, 92, 40), 9, z=z)
    S.put(q, ("ClothRolls", 101.6, 12, z, 90), ("ClothRolls", 101.6, 42, z, 90), ("HandTruck", 97, 66, z, 20), ("Locker", 2.2, 40, z, 90), ("Cabinets", 98, 71, z, 0), ("Extinguisher", 1.0, 30, z + 3, 90), ("WallMedkit", 1.0, 26, z + 4.4, 90))
    W.lamps(q, [(x, y) for x in (15, 47, 80) for y in (14, 38, 62)], 13.4, 0.45, 5, 0, top=16.2)
    S.debris(q, 4, (56, 10, 100, 66), "rubble_brick", 40, (0.3, 1.4), z=z)


def dye(r):
    """x 128..180, y 24..84."""
    q = r.to(128, 24)
    w, d = 50, 60
    b = S.Building(q, w, d, 21 - F, 1, seed=73, name="Tintorería")
    b.gate("x", d, 25, 14, 12, 1.0).gate("x", 0, 14, 13, 12, 0.65).door(1, "y", w, 30, swing=80).door(1, "y", 0, 46, swing=70)
    for y in (10, 22, 44, 54):
        b.window(1, "y", w, y, 7, 7, 4, cols=4, rows=3, frame="girder_green")
    for y in (10, 22, 34):
        b.window(1, "y", 0, y, 7, 7, 4, cols=4, rows=3, frame="girder_green")
    W.close(b, 9, 5, "brick_old", None, 0, "brick_white", "floor_red", "sheet_zinc_old", "sheet_rust", 2, holes=((14, 44, 12),), girder="girder_rust", seed=6)
    z = F
    for i, y in enumerate((12, 24, 36, 48)):
        q.put(("DyeVatRed", "DyeVatBlue", "DyeVatOchre", "DyeVatRed")[i], 8.4, y, z, 0)
        q.put(("DyeVatBlue", "DyeVatOchre", "DyeVatRed", "DyeVatBlue")[i], 40, y, z, 0) if i != 1 else None
    g = q.ghost()
    for i, (x, m, y) in enumerate(((20, "cloth_red", 14), (22.6, "cloth_blue", 20), (28, "cloth_ochre", 30), (30, "cloth_raw", 40), (20.4, "cloth_raw", 34))):  # Cloths that hang to dry
        pts, n = [], 8
        for j in range(n + 1):
            v = y + 10 * j / n
            for h in (17.4, 6 + math.sin(j * 1.9 + i) * 1.1):
                pts.append((x + math.sin(j * 1.3) * 0.35 * (h < 10), v, h))
        for j in range(n):
            p = pts[2 * j : 2 * j + 4]
            s = lambda c, o: (c[0] + o, c[1], c[2])
            g.mesh(m, [s(p[1], 0), s(p[1], 0.08), s(p[3], 0.08), s(p[3], 0), s(p[0], 0), s(p[0], 0.08), s(p[2], 0.08), s(p[2], 0)], kit.BOX)
        g.rod("timber_grey", (x, y - 0.6, 17.5), (x, y + 10.6, 17.5), 0.14, sides=6)
        for v in (y, y + 10):
            g.rod("steel_dark", (x, v, 17.5), (x, v, 20.4), 0.05, sides=4)
    shapes.disc(g, "puddle", 26, 26, 8, z + 0.04, 4, 0.5)
    S.put(q, ("DrumPallet", 46, 24, z, 90), ("Barrel", 43, 27.8, z, 0), ("SackPallet", 46.4, 55.6, z, 90), ("Workbench", 34, 2.4, z, 180), ("ToolCart", 25, 5, z, 10), ("Barrel", 2.6, 56.6, z, 0), ("Barrel", 5.2, 57, z, 0), ("Bin", 34, 58, z, 0))
    W.lamps(q, [(25, 12), (25, 48)], 17, 1, 5, 90, top=19)


def boilers(r):
    """x 190..230, y 34..76; its chimney is at the north."""
    q = r.to(190, 34)
    w, d = 38, 42
    b = S.Building(q, w, d, 24 - F, 1, seed=74, name="Calderas")
    b.gate("y", 0, 30, 14, 13, 1.0).door(1, "x", 0, 8, swing=75).gap(1, "y", w, 32, 9, 8)
    for x in (18, 30):
        b.window(1, "x", 0, x, 7, 9, 5, cols=4, rows=3, frame="girder_green").window(1, "x", d, x, 7, 9, 5, cols=4, rows=3, frame="girder_green")
    b.window(1, "y", 0, 10, 7, 9, 5, cols=4, rows=3, frame="girder_green")
    W.close(b, 7, 4, "brick_soot", None, 0, "brick_old", "floor_oil", "sheet_rust", "sheet_zinc_old", 2, holes=((30, 12, 9),), girder="girder_rust", seed=7, panels=3)
    z = F
    for y in (9, 21):
        q.put("Boiler", 22, y, z, 0)
    q.ghost().pipe("pipe_grey", [(25, 9, z + 11.4), (25, 9, 19), (25, 38, 19), (25, 41.4, 19)], 0.9, 10)
    q.ghost().rod("pipe_grey", (25, 21, z + 11.4), (25, 21, 19), 0.8, sides=10)
    S.mound(q, 5, 31.5, 34, 5, 4.4, "coal", z)
    S.put(q, ("Pump", 10, 38.6, z, 0), ("Pump", 18, 38.6, z, 0), ("Locker", 2.0, 18, z, 90), ("ToolCart", 5, 5, z, 20), ("HandTruck", 16, 30.6, z, 10), ("Extinguisher", 12.4, 0.7, z + 3, 180), ("WoodenCrate", 21.6, 39.6, z, 0))
    W.lamps(q, [(8, 14), (22, 30)], 18, 1, 5, 90, top=21.6)
    W.chimney(r, 208, 96, 6.2, 3.8, 132, "brick_old", None, broken=11, seed=5)
    r.box("brick_soot", 204, 77, 0, 212, 90, 7)


def yard(r):
    W.heap(r, "coal", 222, 100, 10, 7, 4, 1.0)
    r.box("concrete_bad", 233.4, 86, -0.5, 235, 114, 7)
    machines.truck(r, "Tractor1", "TrailerBox0", 124, 98, 0, -90, 0)
    S.put(r, ("Bale", 118, 86, 0, 0), ("Bale", 118, 82.6, 0, 6), ("Bale", 118, 84.6, 2.85, 4), ("Skip", 120, 62, 0, 90), ("Transformer", 184, 90, 0, 0), ("Van_1", 200, 132, 0, 200), ("Car4", 220, 140, 0, 180), ("Wagon0", 210, 141, 0, 178), ("Bench", 176, 104, 0, 0))
    W.gate(r, 186, 163, 26, 180)
    W.board(r, "WEST MILL", 214, 160.6, 180, 24, 7, "COTTON AND CLOTH", mat="girder_green")
    path = [(170, 164), (156, 164), (4, 164), (4, 4), (234, 4), (234, 60)]
    for a, c in zip(path, path[1:]):  # A low wall of brick, broken here and there
        n = max(1, round(math.dist(a, c) / 24))
        for i in range(n):
            p = [a[j] + (c[j] - a[j]) * i / n for j in (0, 1)]
            e = [a[j] + (c[j] - a[j]) * (i + 1) / n for j in (0, 1)]
            if (i + int(a[0])) % 5 == 3:
                l = math.dist(p, e)
                shapes.broken_wall(r, "brick_bad", p, e, 0, lambda s, l=l: max(0.6, 6.5 - 5.4 * math.sin(math.pi * s / l) ** 0.5 + (0.9 * math.sin(s * 1.7) + 0.6 * math.sin(s * 4.1)) * math.sin(math.pi * s / l)), 1.2, (), "brick_bad", rebar=0)
            else:
                r.wall("brick_old", p, e, -0.4, 6, 1.2)
                r.ghost().wall("stone_trim", p, e, 6, 6.5, 1.7, solid=False)
