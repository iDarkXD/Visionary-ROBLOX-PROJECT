"""Northfield Ordnance: cartridges and shells, made behind banks of earth in case something went off. In one of its magazines it did.
Its plot is 238 by 160; Kiln Street is at its south."""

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


def shell(g, x, y, z, h=4.6, r=0.5, case="brass_shell", tip="machine_green"):
    g.lathe(case, x, y, [(0, z), (r * 1.1, z), (r * 1.1, z + 0.12), (r, z + 0.2), (r * 0.96, z + h * 0.55), (0, z + h * 0.55)], 12)
    g.lathe(tip, x, y, [(r * 0.9, z + h * 0.55), (r * 0.9, z + h * 0.7), (r * 0.55, z + h * 0.9), (r * 0.2, z + h), (0, z + h)], 12)


def props(store):
    if "ShellRow" in store.props:
        return
    p = kit.prop(store, "ShellRow")  # Twelve on their tray: 7 x 2.6
    g = p.ghost()
    g.box("machine_green", -3.5, -1.3, 0, 3.5, 1.3, 0.3)
    for s in (-1, 1):
        g.box("machine_green", -3.5, s * 1.3 - 0.06, 1.6, 3.5, s * 1.3 + 0.06, 1.8)
        for x in (-3.4, 0, 3.4):
            g.box("machine_green", x - 0.08, s * 1.3 - 0.08, 0.3, x + 0.08, s * 1.3 + 0.08, 1.8)
    for i in range(12):
        if i not in (4, 9):
            shell(g, -2.85 + (i % 6) * 1.14, -0.6 + (i // 6) * 1.2, 0.3)
    p.collide(-3.5, -1.3, 0, 3.5, 1.3, 4)
    p = kit.prop(store, "BigShells")  # Of artillery, standing on a pallet
    g = p.ghost()
    g.box("wood_old", -2.4, -2.2, 0, 2.4, 2.2, 0.5)
    for i in range(6):
        x, y = -1.6 + (i % 3) * 1.6, -1 + (i // 3) * 2
        g.lathe("machine_green", x, y, [(0, 0.5), (0.68, 0.5), (0.74, 0.8), (0.74, 3.4), (0.5, 4.8), (0.24, 5.6), (0, 5.6)], 12)
        g.lathe("copper", x, y, [(0.75, 0.9), (0.78, 0.9), (0.78, 1.2), (0.75, 1.2)], 12)
        g.lathe("machine_yellow", x, y, [(0.75, 3.0), (0.77, 3.0), (0.77, 3.3), (0.75, 3.3)], 12)
    g.box("bed_steel", -2.4, -1.85, 2.2, 2.4, -1.78, 2.4)
    g.box("bed_steel", -2.4, 1.78, 2.2, 2.4, 1.85, 2.4)
    p.collide(-2.4, -2.2, 0, 2.4, 2.2, 5)
    p = kit.prop(store, "SortTable")  # Where cartridges were looked at, one by one: 10 x 4
    g = p.ghost()
    g.box("bed_steel", -5, -2, 2.8, 5, 2, 3.0)
    for s in (-1, 1):
        g.box("machine_green", -5, s * 2 - 0.08, 2.6, 5, s * 2 + 0.08, 3.5)
        g.box("machine_green", s * 5 - 0.08, -2, 2.6, s * 5 + 0.08, 2, 3.5)
        for y in (-1.7, 1.7):
            g.box("machine_green", s * 4.7 - 0.2, y - 0.2, 0, s * 4.7 + 0.2, y + 0.2, 2.8)
    rng = np.random.default_rng(3)
    for i in range(70):
        x, y = rng.normal(-1.6 if i % 2 else 2.4, 1.0), rng.normal(0, 0.7)
        if abs(x) < 4.6 and abs(y) < 1.8:
            a = rng.uniform(0, 6.3)
            d = np.array([math.cos(a), math.sin(a), 0]) * 0.3
            c = np.array([x, y, 3.08 + rng.uniform(0, 0.1)])
            g.rod("brass_shell", c - d, c + d, 0.1, sides=6)
    g.box("machine_grey", 3.4, 0.6, 3.0, 4.6, 1.6, 4.2)
    p.collide(-5, -2, 0, 5, 2, 3.4)


def build(k):
    machines.props(k.store)
    props(k.store)
    r = k.of("Municiones").to(-262, 232)
    office(r.of("Municiones cuerpo de guardia"))
    cartridges(r.of("Municiones cartuchos"))
    filling(r.of("Municiones proyectiles"))
    magazines(r.of("Municiones polvorines"))
    firing(r.of("Municiones túnel de prueba"))
    yard(r.of("Municiones patio"))


def bank(k, x, y, yaw, long, h, run, seed=1, mat="dirt", top=3, both=False, dip=None):
    """A bank of earth along x from x, y. It falls to +y; with both, to the two sides. dip: (where, how wide) something opened it."""
    c = k.to(x, y, 0, yaw)
    noise = shapes.Noise(seed, (17, 0.6), (6, 0.35))

    def high(u, v):
        q = v if not both else abs(v) - top / 2
        e = 1 if q <= 0 else max(0, 1 - q / run)
        a = min(1, max(0, u / (h * 0.8)), max(0, (long - u) / (h * 0.8)))
        z = h * min(e, 1) * (a if both else 1)
        if dip:
            z *= 1 - 0.85 * math.exp(-(((u - dip[0]) / dip[1]) ** 2))
        return max(-0.4, z + noise(u + v * 3) * min(1, z / 3) - 0.1)

    y0, y1 = (-(run + top / 2), run + top / 2) if both else (0, run)
    shapes.heap(c, mat, (0, y0, long, y1), high, 3, seed, 0.12)
    if dip:
        spans = [(h * 0.4, dip[0] - dip[1]), (dip[0] + dip[1], long - h * 0.4)]
    else:
        spans = [(h * 0.4, long - h * 0.4)] if both else [(0, long)]
    a = math.atan2(h, run)
    s = math.hypot(h, run)
    for p, q in spans:
        for side in ((1, -1) if both else (1,)):
            m = np.eye(4)  # Its slope can be walked
            m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
            t = kit.turn(180 if side > 0 else 0, ((p + q) / 2, side * (run + (top / 2 if both else 0)), 0))
            c.collide(-(q - p) / 2, 0, -1.5, (q - p) / 2, s, 0, t @ m)
        if both:
            c.collide(p, -top / 2, 0, q, top / 2, h)
    rng = np.random.default_rng(seed)
    for _ in range(int(long * 0.5)):  # Dry bushes on it
        u, v = rng.uniform(1, long - 1), rng.uniform(y0 * 0.8, y1 * 0.8)
        z = high(u, v)
        if z > 0.6:
            tuft(c, rng, u, v, z - 0.7, 1.4)


def tuft(k, rng, x, y, z, size=1.0):
    g = k.ghost()
    for _ in range(3):
        a, h, w = rng.uniform(0, 3.14), rng.uniform(0.8, 1.9) * size, rng.uniform(0.5, 1.0) * size
        c, s = math.cos(a) * w, math.sin(a) * w
        e = rng.uniform(-0.4, 0.4, 2)
        g.mesh("weed", [(x - c, y - s, z), (x + c, y + s, z), (x + c * 0.6 + e[0], y + s * 0.6 + e[1], z + h)], [(0, 1, 2), (2, 1, 0)])


def office(r):
    """x 14..58, y 10..40: who came in was searched here."""
    q = r.to(14, 10)
    b = S.Building(q, 44, 30, 13, 1, 10.6, seed=51, name="Guardia")
    b.door(1, "x", 0, 8, 6.4).door(1, "x", 30, 8, 6.4, swing=80).door(1, "y", 15, 22, swing=-70).door(1, "x", 15, 22, swing=70).door(1, "x", 15, 36, swing=75)
    b.window(1, "x", 0, 22, 7, 5, 4, 3).window(1, "x", 0, 35, 7, 5, 4).window(1, "x", 30, 24, 7, 5, 4).window(1, "x", 30, 36, 7, 5, 4).window(1, "y", 44, 8, 7, 5, 4).window(1, "y", 44, 22, 7, 5, 4)
    b.footing()
    b.outside("block_old", b.top + 1.8, "plaster_green", coping="concrete_old", band="machine_green")
    b.flat_roof("gravel_dark", broken=[((28, 16, 43.4, 29.4), [(43.4, 16, True), (43.4, 29.4, True), (36, 29.4, False)])])
    b.finish()
    b.gap(1, "y", 15, 7, 6, 9)
    one = b.room(1, 0, 0, 15, 30, "plaster_green", "lino_dark", "ceiling_old", (1, 2))
    b.room(1, 15, 0, 44, 15, "plaster_worn", "lino", "ceiling_old", (2, 1))
    b.room(1, 15, 15, 29, 30, "plaster_green", "lino", "ceiling_old", (1, 1))
    b.room(1, 29, 15, 44, 30, "plaster_worn", "lino", None, (0, 0))
    q.wall("plaster_green", (29, 15.5), (29, 29.5), F, F + 10.6, 0.8, [(4, 9.4, F, F + 9)])
    S.put(one, ("Console", 3.6, 14, 0, 90), ("Bench", 2, 23, 0, 90), ("SteelCounter", 12.6, 17, 0, -90), ("OfficeDesk", 24, 3, 0, 0), ("Chair", 24, 6.4, 0, 190), ("FilingCabinet", 42.4, 3, 0, -90), ("ChiefDesk", 35, 6.2, 0, 90), ("Armchair", 38.6, 6.4, 0, -80), ("Bookcase", 28, 13.8, 0, 0),
          ("GunRack", 20.8, 27.8, 0, 0), ("WeaponCabinet", 41.8, 18.4, 0, -90), ("AmmoShelf", 28.5, 24.2, 0, -90), ("LockerBank", 36, 28.8, 0, 0), ("ChangingBench", 36, 22, 0, 0), ("Extinguisher", 2.4, 29.5, 3, 0))
    S.debris(one, 2, (30, 16, 43, 27), n=20, size=(0.4, 1.7))


def cartridges(r):
    """x 14..74, y 58..102: two rows of small presses, and the tables."""
    q = r.to(14, 58)
    b = S.Building(q, 60, 44, 17 - F, 1, seed=52, name="Cartuchería")
    b.gate("y", 60, 12, 14, 12, 1.0).door(1, "x", 0, 14, both=True, w=7).door(1, "x", 44, 30, swing=80).door(1, "y", 0, 30, swing=70)
    for x in (26, 37, 48):
        b.window(1, "x", 0, x, 7, 6, 4)
    for x in (8, 19, 41, 52):
        b.window(1, "x", 44, x, 7, 6, 4)
    b.window(1, "y", 0, 12, 7, 6, 4).window(1, "y", 60, 32, 7, 6, 4)
    S_roof(q, b, 60, 44, 17, 6, "brick_green", "floor_oil", ((40, 30, 9),), 7)
    z = F
    for i in range(6):
        q.put("PunchPress", 9 + i * 7.4, 36, z, 0)
        if i != 2:
            q.put("PunchPress", 9 + i * 7.4, 21, z, 180)
        q.put("Chair", 9 + i * 7.4 + 0.4, 31.2, z, 20 * i)
    q.put("Belt20", 18, 28, z, 0)
    q.put("Belt20", 38, 28, z, 0)
    S.put(q, ("SortTable", 9, 7, z, 0), ("SortTable", 24, 7, z, 0), ("SortTable", 37, 7, z, 2), ("Chair", 9, 3.4, z, 10), ("Chair", 25, 3.4, z, -20), ("Chair", 38, 10.6, z, 170), ("AmmoShelf", 57.6, 24, z, -90), ("MilitaryCrate", 56, 40.6, z, 0), ("AmmoBox", 50, 2.4, z, 10), ("AmmoBox", 52.4, 2.6, z, -8), ("AmmoBox", 47.4, 2.4, z, 30),
          ("Cabinets", 2.4, 20, z, 90), ("ToolCart", 3.6, 38, z, 80), ("Extinguisher", 0.6, 36, z + 3, 90), ("WallMedkit", 34, 43.4, z + 4.4, 0))
    rng = np.random.default_rng(8)
    g = q.ghost()
    for _ in range(150):  # Cases on the floor
        x, y = rng.uniform(4, 54), rng.uniform(4, 40)
        a = rng.uniform(0, 6.3)
        g.rod("brass_shell", (x, y, z + 0.09), (x + math.cos(a) * 0.55, y + math.sin(a) * 0.55, z + 0.09), 0.1, sides=5)
    W.lamps(q, [(x, y) for x in (14, 32, 48) for y in (12, 29)], 13, 0.5, 4, 0, top=16)


def S_roof(q, b, w, d, h, rise, wall, floor, holes, seed, bays=5, girder="girder_green", sheet=None, up=11):
    W.close(b, rise, bays, wall, sheet, up, "brick_white", floor, "sheet_zinc", "sheet_zinc_old", 2, holes=holes, girder=girder, deep=2.4, seed=seed, columns=True, panels=3)


def filling(r):
    """x 92..164, y 54..104: shells came along rollers, were filled and closed."""
    q = W.across(r, 92, 54, 72, 50)
    b = S.Building(q, 50, 72, 22 - F, 1, seed=53, name="Llenado")
    b.gate("x", 0, 12, 14, 13, 1.0).gate("x", 72, 36, 14, 13, 0.7).door(1, "y", 50, 34, both=True, w=7).door(1, "y", 0, 50, swing=75)
    for y in (10, 22, 48, 60):
        b.window(1, "y", 50, y, 8, 6, 5)
    for y in (10, 24, 36, 62):
        b.window(1, "y", 0, y, 8, 6, 5)
    b.breach(1, "x", 72, 14, 14, 12)  # The wind of the magazine came in here
    b.breach_mat = ("brick_bad", "brick_white", "rubble_brick")
    S_roof(q, b, 50, 72, 22, 7, "brick_green", "floor_red", ((12, 60, 16),), 9, 6)
    z = F
    for y in (16, 36, 56):
        q.put("Rollers20", 34, y, z, 90, 0.9)
    for i, y in enumerate((9, 17, 28, 37, 46, 58)):
        q.put("ShellRow", 34, y, z + 2.45, 90 + (i == 4) * 14)
    S.put(q, ("PunchPress", 41, 26, z, -90), ("PunchPress", 41, 42, z, -90), ("PunchPress", 41, 58, z, -90), ("BigLathe", 46, 12, z, -90), ("BigShells", 14, 8, z, 0), ("BigShells", 20, 8, z, 4), ("BigShells", 14, 13.4, z, 90), ("BigShells", 20, 13.6, z, -3), ("ShellPallet", 5, 26, z, 90), ("ShellPallet", 5, 31.6, z, 88), ("ShellPallet", 5, 37.4, z, 90),
          ("SackPallet", 46, 47, z, 90), ("SackPallet", 46, 69, z, 90), ("Cabinets", 2.4, 14, z, 90), ("MilitaryCrate", 4, 44.4, z, 90), ("ToolCart", 26, 26, z, 100), ("Forklift", 20, 42, z, 200), ("Extinguisher", 0.05, 30.2, z + 3, 90), ("Barrel", 46.4, 64, z, 0))
    vat = q.to(24, 60, z)  # What filled them
    for a in (-3, 3):
        for c in (-3, 3):
            vat.box("girder_green", a - 0.3, c - 0.3, 0, a + 0.3, c + 0.3, 9)
    vat.ghost().lathe("stainless_old", 0, 0, [(0, 5.4), (0.7, 5.4), (3.4, 9), (3.4, 14), (0, 14)], 20)
    vat.collide(-3.4, -3.4, 5, 3.4, 3.4, 14)
    vat.ghost().pipe("pipe_grey", [(0, 0, 5.6), (0, 0, 4.6), (7, -2, 6.4), (10, -2, 6.4)], 0.4, 8)
    W.lamps(q, [(x, y) for y in (14, 36) for x in (16, 34)], 17, 0.4, 4, 90, top=20.4)
    S.debris(q, 5, (4, 50, 28, 70), "rubble_brick", 40, (0.3, 1.5), z=z)
    for x, y, a in ((14, 62, 20), (18, 50, 100), (9, 54, 60)):
        t = np.eye(4)
        t[1:3, 1:3] = [[0, -1], [1, 0]]
        shell(q.to(x, y, z + 0.5, a).tilt(t).ghost(), 0, 0, 0)


def magazines(r):
    """Two rooms of concrete at the east under their earth. The south one is whole; of the north one there is a hole."""
    x0, y0, w, d, h = 188, 22, 28, 24, 11
    q = r.to(x0, y0)
    q.box("concrete_dark", -1, -1, -1, w + 1, d + 1, F)
    q.wall("concrete_old", (0, 0), (w, 0), 0, h + 1.6, 1.6, [(9, 19, F, 10)])
    q.wall("concrete_dark", (w, 0), (w, d), 0, h, 1.6)
    q.wall("concrete_dark", (w, d), (0, d), 0, h, 1.6)
    q.wall("concrete_dark", (0, d), (0, 0), 0, h, 1.6)
    q.box("concrete_dark", -0.8, -0.8, h, w + 0.8, d + 0.8, h + 1.4)
    parts.frame(q.to(14, 0, F), 10, 9.7, 1.6, "machine_green", 0.5)
    for s, a in ((-1, 105), (1, 24)):  # Leaves of steel
        t = q.to(14 + s * 4.6, -1.1, F, s * -a if s < 0 else a)
        t.box("machine_green", 0 if s < 0 else -4.5, -0.2, 0.1, 4.5 if s < 0 else 0, 0.2, 9)
    shapes.heap(q, "dirt", (-1, 0.8, w + 1, d + 1), lambda x, y: h + 1.9 + 0.5 * math.sin(x / 4) * math.cos(y / 5), 3, 3, 0.1)
    bank(q, -0.8, d + 0.8, 0, w + 1.6, h + 1.6, 16, 5)  # Behind
    bank(q, -0.8, 0.4, 90, d + 0.8, h + 1.6, 14, 6)  # West
    bank(q, w + 0.8, d + 1.2, -90, d + 0.8, h + 1.6, 14, 7)  # East
    for s in (-1, 1):  # The wings that hold the earth at the front
        q.hexa("concrete_old", *[[(p[0], p[1], z) for p, z in zip(c, zs)] for c, zs in (((((-14, -0.8), (-0.8, -0.8), (-0.8, 0.8), (-14, 0.8)) if s < 0 else ((w + 0.8, -0.8), (w + 14, -0.8), (w + 14, 0.8), (w + 0.8, 0.8))), (-0.5,) * 4), (((-14, -0.8), (-0.8, -0.8), (-0.8, 0.8), (-14, 0.8)) if s < 0 else ((w + 0.8, -0.8), (w + 14, -0.8), (w + 14, 0.8), (w + 0.8, 0.8)), (1.4, h + 1.6, h + 1.6, 1.4) if s < 0 else (h + 1.6, 1.4, 1.4, h + 1.6)))])
    parts.sign(q, "MAGAZINE 1", 14, -0.9, 11.4, 9, 1.4, mat="machine_yellow", ink="paint_black")
    i = q.to(0, 0, F)
    S.put(i, ("AmmoShelf", 1.0, 8, 0, 90), ("AmmoShelf", 1.0, 18.6, 0, 90), ("ShellPallet", 25, 20.6, 0, 0), ("ShellPallet", 19.6, 20.8, 0, 3), ("ShellPallet", 25, 20.6, 4.05, 6), ("BigShells", 25, 4 + 10, 0, 90), ("MilitaryCrate", 7.6, 21.4, 0, 0), ("MilitaryCrate", 13.4, 21.3, 0, 4), ("AmmoBox", 25.4, 3.4, 0, 0), ("BunkerLamp", 14, 23.25, 8, 0))
    # The other one: a hole with what is left of its walls, and its bank open to the west
    c = r.to(202, 104)
    rng = np.random.default_rng(6)

    def pit(x, y):
        a = math.hypot(x, y)
        return max(-0.2, 4.4 * math.exp(-(((a - 13) / 3.6) ** 2)) * (1 + 0.25 * math.sin(math.atan2(y, x) * 5)))

    shapes.heap(c, "mud", (-21, -21, 21, 21), pit, 2, 4, 0.25, 0.1)
    shapes.soot(c.ghost(), 0, 0, 10, 0.3, seed=5)
    c.collide(-17, 10, 0, 17, 15.6, 3)
    c.collide(10, -15, 0, 15.6, 10, 3)
    for x, y, yaw, l, t in ((-3, 12.6, 0, 15, 7), (12.4, -4, 90, 12, 9)):
        s = c.to(x, y, 0, yaw)
        shapes.broken_wall(s, "concrete_bad", (-l / 2, 0), (l / 2, 0), 0, lambda q, t=t, l=l: 1.2 + t * math.sin(math.pi * q / l) ** 0.6, 1.6, (), "facade_burnt", rebar=0.8)
    for _ in range(26):
        a, q_ = rng.uniform(0, 6.3), rng.uniform(5, 24)
        x, y = math.cos(a) * q_, math.sin(a) * q_
        if abs(x) < 25 and abs(y) < 25:
            shapes.slab_piece(c, rng, "facade_burnt" if _ % 2 else "concrete_bad", x, y, max(0, pit(x, y) - 0.5), rng.uniform(2, 6), rng.uniform(2, 4), rng.uniform(0.6, 1.3), None, _ % 3 == 0, 3)
    bank(r, 180, 134, 0, 48, 9, 9, 8, both=True)
    bank(r, 226, 80, 90, 48, 9, 6, 9, both=True)
    bank(r, 177, 130, -90, 52, 9, 7, 11, both=True, dip=(26, 11))


def firing(r):
    """A tunnel where each batch was tried: x 14..132, y 124..142; its bank of sand is at the east."""
    q = r.to(14, 124)
    L, d, h = 118, 16, 11
    q.box("concrete_dark", -1, -1, -0.6, L + 1, d + 1, F)
    shapes.broken_wall(q, "concrete_old", (0, 0), (L, 0), 0, lambda s: h if s < 60 or s > 86 else max(2.4, h - 7 * math.sin(math.pi * (s - 60) / 26)), 1.2, [(8, 14, F, 9.4)], "concrete_old", rebar=0.4)
    q.wall("concrete_old", (L, 0), (L, d), 0, h, 1.2)
    q.wall("concrete_old", (L, d), (0, d), 0, h, 1.2)
    q.wall("concrete_old", (0, d), (0, 0), 0, h, 1.2, [(4, 12, F, 9.4)])
    q.box("concrete_dark", -0.6, -0.6, h, 60, d + 0.6, h + 1)
    q.box("concrete_dark", 88, -0.6, h, L + 0.6, d + 0.6, h + 1)
    parts.doorway(q.to(11, 0, F), 6, 9.1, 1.2, "DoorGrey", 80)
    parts.doorway(q.to(0, 8, F, -90), 8, 9.1, 1.2, "DoorGrey", 75, both=True)
    i = q.to(0, 0, F)
    for y in (4, 8, 12):  # The places from which they fired
        i.box("wood_old", 20, y - 1.6, 2.9, 23, y + 1.6, 3.2)
        for a in (-1.4, 1.4):
            i.ghost().box("machine_green", 20.2, y + a - 0.12, 0, 22.8, y + a + 0.12, 2.9)
        if y != 4:
            i.box("ply", 19, y - 2.1, 0, 24, y - 1.9, 7.4)
        i.ghost().rod("bed_steel", (108.4, y, 5), (108.6, y, 5), 1.3, sides=20)  # Plates of steel, round
        i.ghost().rod("machine_red", (108.3, y, 5), (108.4, y, 5), 0.5, sides=16)
        i.ghost().rod("machine_grey", (108.7, y, 0), (108.7, y, 5), 0.14, sides=6)
    shapes.heap(i, "sawdust", (110, 0.7, L - 0.7, d - 0.7), lambda x, y: (x - 109.6) * 0.95 + 0.4 * math.sin(y), 1.6, 2, 0.15)
    i.collide(112, 0.7, 0, L - 0.6, d - 0.7, 4)
    S.put(i, ("AmmoBox", 26.4, 14.6, 0, 0), ("Workbench", 5.7, 13.4, 0, 0), ("GunRack", 15.3, 13.6, 0, 0), ("Sandbags", 30, 2, 0, 0), ("Bin", 17, 2, 0, 0))
    for x in (16, 40, 96):
        i.put("PanelLamp" if x == 16 else "PanelLampOff", x, 8, h - F, 0)
    S.debris(i, 6, (60, 1, 88, 15), n=46, size=(0.5, 2.4))


def yard(r):
    p = [(3, 3), (76, 3)], [(104, 3), (235, 3), (235, 70)], [(235, 96), (235, 157), (3, 157), (3, 3)]
    for i, path in enumerate(p):
        base.grounds.fence(r, path, "NO ENTRY" if i == 0 else None)
    W.gate(r, 90, 3.4, 26, 0)
    W.board(r, "NORTHFIELD ORDNANCE", 128, 8, 0, 34, 7, "NO SMOKING BEYOND THIS POINT", mat="machine_green")
    machines.truck(r, "Tractor0", "TrailerBox1", 150, 34, 0, 90, 0)
    S.put(r, ("Mrap_0", 78, 34, 0, 170), ("Transformer", 82, 106, 0, 0), ("ShellPallet", 84, 60, 0, 90), ("ShellPallet", 84, 66, 0, 86), ("GasBottles", 84, 92, 0, 90), ("RoadBlock", 96, 46, 0, 8), ("Barrier", 108, 48, 0, -12), ("Barrel", 11, 62, 0, 0), ("Barrel", 11, 65, 0, 0), ("Skip", 146, 120, 0, 12))
    shapes.soot(r.ghost(), 176, 104, 16, 0.05, seed=9)
