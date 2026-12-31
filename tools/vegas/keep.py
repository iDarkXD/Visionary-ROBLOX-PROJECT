"""The Emerald Keep: a castle of plaster with a hotel inside. A wall with round towers that one climbs and walks around, a court,
the hall of the throne, a banquet room, arcades, and a dragon rolled around the tower of the roof.
Its frame is turned as that of Palm Meridian: x goes to the north, to the boulevard, and its front (-y) looks to the arena."""

import math

import numpy as np

import crown as brass
import fit
import neon as N
import parts
import plan as P
import shapes
import shell
import tower
import turret as T

HALL = (28, 66)
W, D = 150, 62
HIGH = 22
COUNT = 4
WALK = 15
CORNERS = ((14, 14), (192, 14), (14, 120), (192, 120))
GATE = (84, 122)
SHUT, CUT_WEST, CUT_EAST = (3,), (), (3,)


def hall(k):
    s = shell.Shell(k, W, D, (0, HIGH), lambda n, side: "limestone" if side != 2 else "limestone_old", 1.4, 31)
    north = 39
    s.stairwell(0, north, 1, 1, "limestone_old", "Escalera sur", True, {1: 2}, skin="limestone_old", closed=True)
    s.stairwell(W - 12, north, 1, 1, "limestone_old", "Escalera norte", True, {1: 2}, skin="limestone_old", closed=True)
    throne = s.room(1, "Salón del Trono", 45, 0, 105, 39, "limestone_old", "marble_green", "ceil", (0, 0), dado="panel_wood")
    feast = s.room(1, "Banquete de la Mesa Redonda", 0, 0, 45, 39, "paper_wine", "parquet", "ceil", (0, 0), dado="panel_wood")
    den = s.room(1, "Arcade La Guarida", 105, 0, W, 39, "stucco_night", "carpet_star", "ceil_dark", (0, 0))
    cook = s.room(1, "Cocina", 12, 39, 62, D, "tile_white", "tile_floor", "ceil", (4, 1), "Downlight", clear=14, skirt=None)
    lifts = s.room(1, "Ascensores", 62, 39, 88, D, "paper_gold", "marble_green", "ceil", (2, 1), "Downlight", clear=14, dado="panel_wood")
    shop = s.room(1, "Tienda del castillo", 88, 39, 138, D, "paper_violet", "floor_wood", "ceil", (4, 1), "Downlight", clear=14)
    s.door(1, "x", 0, 75, 12, 14, "DoorWood", 78, True, trim="gold_old")
    s.door(1, "x", 0, 22, 7, 10, "DoorWood", 70, True, trim="gold_old")
    s.door(1, "x", 0, 128, 7, 10, "DoorWood", 25, True, trim="gold_old")
    s.door(1, "y", 45, 14, 9, 12, None, trim="gold_old")
    s.door(1, "y", 105, 14, 9, 12, None, trim="gold_old")
    for c, w in ((6, 5.6), (144, 5.6), (34, 6), (75, 12), (118, 7)):
        s.door(1, "x", north, c, w, 9.4, None if w > 6 else "DoorWood", 75, trim="gold_old")
    s.door(1, "x", D, 24, 6, 9.2, "DoorGrey", 70)
    s.door(1, "x", D, 128, 6, 9.2, "DoorGrey", 60)
    for i, c in enumerate((8, 37, 54, 64, 86, 96, 113, 143)):
        s.window(1, "x", 0, c, 6, 13, 3, (1, 0, 2, 1, 1, 2, 3, 1)[i], 2, 4, "gold_old")
    s.build("roof_tar", 3.4, "limestone")
    # The throne, over steps, and what was the reception
    c = s.inside(throne)
    for i in range(3):
        c.box("marble_white", 19 + i * 2.2, 27 + i * 2.2, 0, 41 - i * 2.2, 38.4, 0.7 * (i + 1))
    q = c.to(30, 36.4, 2.1)
    q.box("velvet", -2, -2.6, 0, 2, 0, 2.2, 0.2)
    g = q.ghost()
    g.box("gold", -2.4, -2.8, 0, 2.4, 0.2, 0.6)
    g.box("velvet", -2, -0.5, 2.2, 2, 0.1, 9)
    for e in (-1, 1):
        g.box("gold", e * 2.0, -2.8, 0, e * 2.6, 0.3, 4)
        g.box("gold", e * 2.0, -0.6, 4, e * 2.6, 0.3, 10)
        g.ball("gold", e * 2.3, -0.2, 10.6, 0.7, 8, 6)
    g.prism("gold", [(-2.6, 9), (2.6, 9), (0, 12.6)], "y", -0.6, 0.3)
    for a in (8, 52):
        for b in (8, 19, 30):
            column(c, a, b, HIGH - 1.4)
    c.ghost().box("carpet_wine", 26, 0.6, 0.02, 34, 27, 0.08)
    c.put("Chandelier", 30, 17, HIGH - 1.5, 0, 1.3)
    for i in range(4):
        c.put("Desk", 15.6, 15.5 + i * 5, 0, 90)
    c.put("TillDesk", 15, 20, 4.25, -90)
    for a, b, y in ((44, 12, 20), (46, 22, -60)):
        c.put("LobbySofa", a, b, 0, y)
    for i, (wall, along) in enumerate((("W", 30), ("E", 30), ("W", 4), ("E", 4))):
        banner(s.side(throne, wall, along), i)
    fit.loot(s, throne, "N", 5, "Locker")
    fit.loot(s, throne, "N", 55, "WeaponCabinet")
    c.put("LuggageCart", 24, 11, 0, 30)
    c.put("Suitcase2", 21, 7, 0, 70)
    fit.rubble(s, throne, 5, 22, "ceil")
    # Banquet
    c = s.inside(feast)
    c.lathe("wood_dark", 22, 20, [(6.4, 3.0), (6.4, 3.6), (0, 3.6)], 24)
    c.ghost().drum("wood_dark", 22, 20, 0, 1.6, 3.2, 12)
    c.ghost().lathe("gold_old", 22, 20, [(4.4, 3.62), (3.9, 3.62)][::-1], 24)
    c.collide(17, 15, 0, 27, 25, 3.6)
    for i in range(9):
        if i == 3:
            continue
        a = i * 40 + 12
        c.to(22, 20, 0, a).put("BanquetChair", 0, 8.2, 0, 0)
    c.put("ChandelierOff", 22, 20, HIGH - 1.5, 0, 1.2)
    for a, b in ((7, 7), (37, 32), (8, 32)):
        c.put("BanquetTable", a, b)
        for i in (0, 1, 2):
            c.to(a, b, 0, i * 110 + a).put("BanquetChair", 0, 4.6)
    for i in range(3):
        c.put("Counter", 32 + i * 5, 6, 0, 0) if i < 2 else None
    for i, (wall, along) in enumerate((("W", 20), ("W", 6))):
        banner(s.side(feast, wall, along), i + 1)
    fit.loot(s, feast, "N", 24, "WoodenCrate")
    # Arcade
    fit.machines(s, den, "E", 3, 36, 4)
    fit.machines(s, den, "W", 20, 36, 7)
    fit.island(s, den, 22, 20, 5, 9)
    fit.put(s, den, "N", 26, "TokenDesk")
    c = s.inside(den)
    c.put("AirHockey", 34, 9, 0, 90)
    c.put("RocketRide", 6, 6, 0, 140)
    f = s.side(den, "N", 16)
    N.letters(f, "DRAGON'S DEN", 0, 14, 2.8, "lime", "PLAYBILL", 0.8, 4, y=-0.3)
    fit.loot(s, den, "N", 34, "VendingMachine")
    fit.rubble(s, den, 8, 14, "ceil")
    # Kitchen, lifts and shop
    for a, n in ((5, "KitchenSink"), (18, "Oven"), (25, "Oven"), (33, "Fridge"), (39, "Fridge")):
        fit.put(s, cook, "N", a, n)
    q = s.inside(cook)
    for a in (12, 32):
        q.put("SteelCounter", a, 12)
        q.put("SteelCounter", a, 11.9, 0, 180)
    fit.put(s, cook, "S", 8, "PantryShelf")
    fit.loot(s, cook, "E", 17, "ToolCart")
    fit.loot(s, cook, "S", 35, "WallMedkit", z=4)
    for a in (6, 16):
        fit.put(s, lifts, "W", a, "LiftDoor")
        fit.put(s, lifts, "E", a, "LiftDoorOpen" if a < 10 else "LiftDoor")
    fit.put(s, lifts, "N", 13, "Couch")
    for i, a in enumerate((7, 16, 25)):
        fit.put(s, shop, "N", a, ("ShopShelf0", "PlushShelf", "ShopShelf2")[i])
    fit.put(s, shop, "S", 8, "PlushShelf")
    fit.put(s, shop, "S", 18, "ShopShelf1")
    q = s.inside(shop)
    q.put("TeeTable", 14, 11, 0, 8)
    q.put("HatStand", 23, 9)
    q.put("PostcardRack", 42, 6)
    q.put("Counter", 44, 14, 0, -90)
    fit.loot(s, shop, "E", 20, "FilingCabinet")
    fit.loot_free(s, shop, 34, 12, "BunkChest", 30)
    return s


def column(c, x, y, h):
    """A pillar of the hall: four thin shafts together, that open under the ceiling."""
    g = c.ghost()
    g.box("limestone_dark", x - 2, y - 2, 0, x + 2, y + 2, 1.4)
    for u, v in ((-0.7, 0), (0.7, 0), (0, -0.7), (0, 0.7)):
        g.rod("limestone", (x + u, y + v, 1.4), (x + u, y + v, h - 4), 0.62, sides=8, caps=False)
        g.beam("limestone", (x + u, y + v, h - 4.2), (x + u * 5, y + v * 5, h), 1.0, 0.8, up=(1, 1, 0))
    g.box("gold_old", x - 1.5, y - 1.5, h - 5, x + 1.5, y + 1.5, h - 4)
    c.collide(x - 1.3, y - 1.3, 0, x + 1.3, y + 1.3, h)


def banner(f, i):
    """A flag of cloth on a wall, with a crown."""
    mat = ("cloth_green", "velvet", "velvet_violet", "cloth_blue")[i % 4]
    f.ghost().rod("gold_old", (-3.4, -0.5, 16.4), (3.4, -0.5, 16.4), 0.16, sides=6)
    f.ghost().prism(mat, [(-2.8, 16.3), (-2.8, 7), (0, 5.2), (2.8, 7), (2.8, 16.3)], "y", -0.62, -0.5)
    out = [(-1.4, 10), (1.4, 10), (1.7, 12.4), (0.7, 11.3), (0, 12.8), (-0.7, 11.3), (-1.7, 12.4)]
    for a, b, c in ((0, 1, 3), (1, 2, 3), (0, 3, 5), (3, 4, 5), (0, 5, 6)):
        f.ghost().prism("gold", [out[a], out[b], out[c]], "y", -0.7, -0.6)


def curtain(k):
    """The wall around, with its towers and its two gates."""
    def stretch(a, b, holes=(), z=WALK):
        """From a to b (along x or y), with the outer side at its right."""
        a, b = np.array(a, float), np.array(b, float)
        n = float(np.hypot(*(b - a)))
        c = k.to(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        c.wall("limestone", (0, 0), (n, 0), -0.6, z - 0.8, 5, [(p, q, -0.6, h) for p, q, h in holes])
        c.box("limestone_dark", 0, -2.9, z - 0.8, n, 2.9, z)
        c.box("limestone", 0, -3.1, z, n, -2.1, z + 1.7)
        m = max(2, round(n / 5))
        for i in range(m):
            c.ghost().box("limestone" if (i * 7) % 5 else "limestone_old", (i + 0.2) * n / m, -3.1, z + 1.7, (i + 0.75) * n / m, -2.1, z + 3.8)
        parts.rail(c, [(0, 2.7), (n, 2.7)], z, 3.2, "steel_dark", 2, 6)
        c.ghost().box("enamel_teal", 0, -2.7, z - 3, n, -2.5, z - 1.8)
        for p, q, h in holes:
            for e in (p, q):
                c.ghost().box("limestone_dark", e - 0.9, -2.9, -0.6, e + 0.9, 2.9, h + 0.9)
            c.ghost().box("limestone_dark", p, -2.9, h, q, 2.9, h + 1.2)
        return c

    r = 11.5
    stretch((14 + r - 0.6, 14), (GATE[0] - 8, 14))
    stretch((GATE[1] + 8, 14), (192 - r + 0.6, 14))
    stretch((14, 120 - r + 0.6), (14, 14 + r - 0.6))
    north = stretch((192, 14 + r - 0.6), (192, 120 - r + 0.6), [(9, 27, 11.5)])
    # The big gate, higher: a bridge between its two towers
    a, b = GATE
    c = k.to(0, 14)
    n = b - a - 16
    f = c.to(a + 8, 0)
    f.box("limestone", 0, -2.5, 12.6, n, 2.5, WALK - 0.8)
    f.box("limestone_dark", -0.6, -2.9, WALK - 0.8, n + 0.6, 2.9, WALK)
    f.box("limestone", 0, -3.1, WALK, n, -2.1, WALK + 3)
    parts.rail(f, [(0, 2.7), (n, 2.7)], WALK, 3.2, "steel_dark", 2, 6)
    for i in range(9):  # The grating, half way up
        f.ghost().box("rusty", 1.2 + i * (n - 2.4) / 8 - 0.2, -0.3, 9.6, 1.2 + i * (n - 2.4) / 8 + 0.2, 0.1, 12.6)
    for z in (10.4, 12):
        f.ghost().box("rusty", 0, -0.35, z - 0.2, n, 0.15, z + 0.2)
    q = c.to((a + b) / 2, -3.2)
    q.ghost().box("enamel_dark", -15, -0.5, WALK + 3, 15, 0.3, WALK + 12)
    for e in (-13, 13):
        q.ghost().box("steel_dark", e - 0.4, 0.3, WALK, e + 0.4, 1.1, WALK + 11)
        q.ghost().beam("steel_dark", (e, 0.8, WALK + 9), (e, 5.4, WALK), 0.4)
    N.letters(q, "THE EMERALD", 0, WALK + 8, 3, "lime", "PLAYBILL", 0.85, 2, y=-0.55)
    N.letters(q, "KEEP", 0, WALK + 3.6, 4, "amber", "PLAYBILL", 0.8, 5, y=-0.55)
    N.bulbs(q, N.rect(29.4, 8.4, 0, WALK + 3.3), 1.6, 0.26, 3, 0.5, -0.6)
    f = north.to(18, -3.2)
    N.letters(f, "KEEP", 0, WALK - 2.6, 4.6, "lime", "PLAYBILL", 0.75, 8, y=0.2, root=0.5)
    # Towers: sides are of 30 degrees; that of 0 looks to +x
    for i, (x, y) in enumerate(CORNERS):
        t = k.to(x, y)
        ix, iy = (0 if x < 100 else 6), (3 if y < 60 else 9)
        inner = {(0, 3): 1, (6, 3): 5, (0, 9): 11, (6, 9): 7}[ix, iy]
        doors = [(iy, WALK, 4.4, 8), (inner, 0, 4.6, 8.4)]
        if y < 60:
            doors.append((ix, WALK, 4.4, 8))
        outs = [(ix + 6, 0), (iy + 6, 0)]
        windows = [(o, z, 2.4, 5, 2.6) for o, _ in outs for z in (WALK, 30)] + [(inner, 30, 2.4, 5, 2.6)]
        t_doors = tuple(doors)
        T.turret(t, r, (WALK, 30), 42, "tower_mint" if i % 3 else "limestone", "limestone_old", t_doors, windows, hatch=(inner + 5) % 12, trim="limestone_dark")
        T.crown(t, r + 0.4, 42, "limestone")
        if i != 1:
            T.cone(t, r + 0.4, 42.6, 27, ("enamel_violet", "", "enamel_teal", "enamel_violet")[i], *((230, 40) if i == 0 else ()), ball=("cloth_pink", "", "cloth_yellow", "cloth_pink")[i])
        else:  # That of the arena and the boulevard lost its cone: it lies in the court.
            shell.debris(t, -8, -8, 8, 8, 10, 4, "limestone_old", (0.6, 1.8), 30)
        shell.loot(t, ("MilitaryCrate", "WeaponCabinet", "AmmoBox", "MilitaryCrate")[i], *point(inner + 1, 6), 30, 40 * i)
        shell.loot(t, ("AmmoBox", "WoodenCrate", "BunkChest", "WoodenCrate")[i], *point(inner + 2, 7.6), 0, 60)
        t.put("Barrel", *point(inner + 8, 7), 0)
    for i, x in enumerate(GATE):
        t = k.to(x, 14)
        T.turret(t, 8, (WALK,), 30, "tower_mint", "limestone_old", ((0, WALK, 3.9, 8), (6, WALK, 3.9, 8), (3, 0, 4, 8.2)), ((9, WALK, 2.2, 5, 2.6), (9, 0, 2.2, 5, 3)), hatch=4 if i else 2, trim="limestone_dark")
        T.crown(t, 8.4, 30, "limestone")
        T.cone(t, 8.4, 30.6, 20, "enamel_teal", ball="cloth_yellow")


def point(side, r):
    a = math.radians(side * T.STEP)
    return r * math.cos(a), r * math.sin(a)


def court(k):
    parts.plate(k, "sidewalk", 14, 14, 192, 120, -0.6, 0, [(HALL[0], HALL[1], HALL[0] + W, 120)])
    g = k.ghost()
    g.box("sidewalk_red", 94, 17, 0, 112, HALL[1] - 1.5, 0.05)
    # The cone that fell from its tower
    q = k.to(160, 40, 0, 200)
    r, n = 11.9, 12
    ring = [(0, r * math.cos(2 * math.pi * i / n), r * 0.92 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    tip = (25, 0, 3.4)
    shell.both(q, "enamel_violet", [*ring, tip], [(i, (i + 1) % n, n) for i in range(n) if i not in (4, 5)])
    q.collide(1, -7, 0, 12, 7, 12)
    q.collide(12, -3.5, 0, 20, 3.5, 8)
    shell.debris(k, 140, 28, 178, 56, 16, 9, "limestone_old", (0.8, 2.8))
    # Stalls of the fair of the court
    for i, (x, y, yaw) in enumerate(((44, 32, 12), (66, 30, -6), (44, 54, 180))):
        f = k.to(x, y, 0, yaw)
        for u in (-5, 5):
            for v in (-3, 3):
                f.box("wood_dark", u - 0.25, v - 0.25, 0, u + 0.25, v + 0.25, 8 if v < 0 else 9.4)
        mat = ("cloth_pink", "cloth_yellow", "cloth_green")[i]
        shell.both(f, mat, [(-5.8, -4.2, 7.8), (5.8, -4.2, 7.8), (5.8, 3.6, 9.8), (-5.8, 3.6, 9.8)], [(0, 1, 2, 3)])
        f.box("ply", -4.6, -2.8, 0, 4.6, -1.2, 3.6)
        f.put(("Shaker", "CakeStand", "Cans")[i], -1.6, -2, 3.6)
        f.box("ply", -4.8, 3, 1.6, 4.8, 3.25, 8.4)
        f.put("WallShelf", 0, 3, 2.4)
        if i != 1:
            shell.loot(f, ("WoodenCrate", "", "BunkChest")[i], 1.6, 1, 0, 10)
    # A well, and planters
    x, y = 122, 34
    g.lathe("limestone_old", x, y, [(3, 0.2), (3, 3), (4.2, 3), (4.2, 0)][::-1], 14)
    k.collide(x - 3.6, y - 3.6, 0, x + 3.6, y + 3.6, 3)
    for e in (-3.6, 3.6):
        k.box("wood_dark", x + e - 0.3, y - 0.3, 0, x + e + 0.3, y + 0.3, 9.9)
    shell.both(k, "roof_tile", [(x - 5, y - 4, 7.4), (x + 5, y - 4, 7.4), (x + 5, y, 10.4), (x - 5, y, 10.4), (x + 5, y + 4, 7.4), (x - 5, y + 4, 7.4)], [(0, 1, 2, 3), (3, 2, 4, 5)])
    g.rod("wood_dark", (x - 3.6, y, 6.6), (x + 3.6, y, 6.6), 0.4, sides=8)
    for px, py in ((34, 61), (60, 61), (88, 60), (118, 60), (170, 61)):
        k.put("Planter", px, py)
    for px, py, yaw in ((78, 44, 90), (128, 50, 0), (22, 70, -90)):
        k.put("PlazaBench", px, py, 0, yaw)
    k.put("Wagon1", 103, 38, 0, 172)
    k.put("Bin", 90, 24)
    k.put("PhoneBox", 180, 24, 0, -90)
    k.put("DryBush", 24, 44)
    k.put("DryBush", 186, 80)
    shell.loot(k, "ToolCart", 22, 96, 0, 90)
    shell.dune(k, 17, 80, 27, 108, 2.4, (0, 1), 3)
    shell.dune(k, 178.5, 90, 189, 112, 2.2, (0, 1), 5)


def roof(k, s):
    """Of the hotel: four little towers, a thick one with its cone, and the dragon."""
    z = s.z[-1]
    for i, (x, y) in enumerate(((3, 3), (147, 3))):
        t = k.to(x, y, z - 10 if y < 20 else z - 4)
        h = 24 if y < 20 else 14
        g = t.ghost()
        g.drum("tower_mint", 0, 0, 0, 5.6, h, 12)
        g.lathe("limestone", 0, 0, [(5.6, 0), (0.4, -7)][::-1], 12)
        if y < 20:
            t.collide(-4.6, -4.6, 0, 4.6, 4.6, h)
            T.crown(t, 5.6, h, "limestone", 1.2, 2.8, False)
            T.cone(t, 6, h + 0.4, 17, ("enamel_violet", "enamel_teal")[i % 2], ball="cloth_yellow")
        else:
            t.collide(-4.6, -4.6, 0, 4.6, 4.6, h)
            T.crown(t, 5.6, h, "limestone", 1.2, 2.8, False)
    t = k.to(75, 24, z)
    r, high = 13, 40
    T.turret(t, r, (20,), high, "limestone", "limestone_old", ((9, 0, 5, 9), (3, 0, 5, 9)), [(q, 20, 2.8, 6, 3) for q in (0, 3, 6, 9)] + [(q, 0, 2.6, 5, 4) for q in (0, 6)], hatch=1, trim="limestone_dark")
    T.crown(t, r + 0.4, high, "limestone")
    T.cone(t, r + 0.4, high + 0.6, 36, "enamel_violet", ball="cloth_yellow")
    shell.loot(t, "MilitaryCrate", 5, -5, 20, 40)
    shell.loot(t, "WeaponCabinet", -7, -3, 20, 100)
    shell.loot(t, "AmmoBox", -3, 6, 0, 20)
    t.put("CotField", -6, 4, 20, 40)
    t.put("Barrel", 6, -6, 0)
    dragon(t, r)
    for x in (22, 34, 118, 130):
        brass.box(k.to(x, 12, z))
    shell.debris(k.to(0, 0, z), 36, 30, 60, 48, 12, 5, "limestone_old", (0.6, 2))


def dragon(t, r):
    """Of plaster painted green, around the tower: its tail below, its head out over the front, with a flame of tubes."""
    n = 46
    path, size = [], []
    for i in range(n):
        u = i / (n - 1)
        a = math.radians(-20 + 700 * u)
        rad = r + 1.6 + 2.6 * min(1, 3 * u)
        path.append(np.array([rad * math.cos(a), rad * math.sin(a), 5 + 30 * u]))
        size.append(0.4 + 2.9 * math.sin(min(1, 1.35 * u) * math.pi / 2) - 0.9 * max(0, u - 0.75) * 4)
    # It ends towards -y: the neck leaves the tower
    end = path[-1]
    out = np.array([end[0], end[1], 0]) / np.hypot(end[0], end[1])
    neck = [end + out * d + np.array([0, 0, h]) for d, h in ((3.4, 3.4), (7.5, 5.6), (12, 5.0))]
    path += neck
    size += [2.4, 2.2, 2.2]
    rings, k = [], 8
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        side = np.cross((0, 0, 1), d)
        side /= np.linalg.norm(side)
        up = np.cross(d, side)
        rings.append([tuple(p + size[i] * (math.cos(q) * side + math.sin(q) * up)) for q in (2 * math.pi * j / k for j in range(k))])
    g = t.ghost()
    for a, b in ((0, 24), (23, len(rings))):
        pts = [q for ring in rings[a:b] for q in ring]
        faces = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(b - a - 1) for j in range(k)]
        g.mesh("enamel_teal", pts, faces)
    for i in range(4, len(path) - 2, 2):  # Its crest
        p, s_ = path[i], size[i]
        d = path[i + 1] - path[i - 1]
        d /= np.linalg.norm(d)
        base = p + np.array([0, 0, s_ * 0.92])
        g.beam("p_yellow", tuple(base), tuple(base + np.array([0, 0, 1.1 + s_ * 0.5]) - d * 0.8), 0.5, 1.1, up=tuple(d))
    for i in range(6, len(path) - 4, 6):  # What holds it
        a = path[i] * (1, 1, 1)
        q = math.hypot(a[0], a[1])
        g.beam("steel_dark", tuple(a), (a[0] * (r - 0.2) / q, a[1] * (r - 0.2) / q, a[2]), 0.6)
    # The head
    yaw = math.degrees(math.atan2(out[1], out[0])) + 90
    p = path[-1]
    h = t.to(*p, yaw)
    g = h.ghost()
    g.hexa("enamel_teal", [(-2.6, -5, -0.4), (2.6, -5, -0.4), (3.2, 2, -1.6), (-3.2, 2, -1.6)], [(-1.8, -5, 1.6), (1.8, -5, 1.6), (2.8, 2, 3.4), (-2.8, 2, 3.4)])
    g.hexa("enamel_teal", [(-1.7, -10, 0), (1.7, -10, 0), (2.6, -5, -0.4), (-2.6, -5, -0.4)], [(-1.2, -10, 1.5), (1.2, -10, 1.5), (1.8, -5, 1.6), (-1.8, -5, 1.6)])
    g.hexa("enamel_teal", [(-1.3, -8.8, -3.4), (1.3, -8.8, -3.4), (2.4, 0, -2.2), (-2.4, 0, -2.2)], [(-1.5, -8.8, -2.6), (1.5, -8.8, -2.6), (2.6, 0, -1.0), (-2.6, 0, -1.0)])
    for e in (-1, 1):
        g.ball("bulb" if e < 0 else "bulb_off", e * 2.1, -2.2, 2.6, 0.9, 8, 6)
        g.rod("p_yellow", (e * 1.8, 1.4, 3), (e * 3.4, 5.4, 5.6), 0.7, 0.1, 6)
        for y in (-9.4, -7.8, -6.2):
            g.rod("enamel_cream", (e * 1.3, y, 0.1), (e * 1.3, y, -1.1), 0.35, 0.04, 5)
    for i, (c, s_) in enumerate((("red", 1.0), ("amber", 0.7), ("amber", 0.45))):
        f = h.to(0, 0, 0, 90)  # x of the tubes: the way that it looks
        pts = [(-10, -0.8), (-14, -0.8 + 2.4 * s_), (-18, -1.6 + 3.2 * s_), (-22 * (0.6 + 0.4 * s_), -2), (-17, -2 - 3 * s_), (-13, -1.6 - 2 * s_)]
        N.tube(f.to(0, -0.4 + 0.3 * i), c, pts, 0.22, True, True, 0.5)
    g.beam("steel_dark", (0, -5, -0.9), (0, -19, -1.6), 0.25)
    h.collide(-2.5, -9, -3, 2.5, 2, 3)


def build(k):
    x, y, w, d = P.LOTS["keep"]
    k = k.of("The Emerald Keep").to(x + 137, y + 1.4, P.KERB, 90)
    p = hall(k.to(*HALL))
    curtain(k.of("The Emerald Keep muralla"))
    court(k.of("The Emerald Keep patio"))
    t = k.to(HALL[0], HALL[1] + 10, HIGH).of("The Emerald Keep hotel")
    s, guests = tower.tower(t, "The Emerald Keep", COUNT, "tower_mint", SHUT, CUT_WEST, CUT_EAST, colors=("paper_wine", "paper_violet", "paper_gold"), carpet="carpet_wine", wall="paper_wine", window=(7, 8.4, 1.8), frame="gold_old", seed=12, coping="limestone")
    s.door(1, "x", 0, 71.4, 5, 8.6, "DoorWood", 70, trim="gold_old")
    s.build("roof_tar", 3.4, "limestone")
    tower.furnish(s, guests, 12)
    g = t.ghost()
    top = s.z[-1]
    for i in range(7):
        g.box("limestone", i * 25 - 1.2, -1.8, 0, i * 25 + 1.2, -1, top)
        if 0 < i < 6:
            g.box("limestone", i * 25 - 1.2, 53, 0, i * 25 + 1.2, 53.8, top)
    for i in range(30):
        g.box("limestone", i * 5 + 0.8, -1, top + 3.4, i * 5 + 3.6, 0, top + 5.4)
        g.box("limestone", i * 5 + 0.8, 52, top + 3.4, i * 5 + 3.6, 53, top + 5.4)
    for n in range(1, COUNT + 1):  # Pointed heads over the windows
        for i in range(6):
            c, z = i * 25 + 12.5, s.level(n) + 10.6
            g.prism("limestone", [(c - 4.4, z), (c + 4.4, z), (c, z + 2.8)], "y", -1.7, -1)
    # The terrace over the hall
    f = k.to(HALL[0], HALL[1], HIGH)
    for x_ in (12, 60, 110, 140):
        f.put("Barrel" if x_ == 110 else "PlazaBench", x_, 5, 0, 180 if x_ < 100 else 0)
    shell.loot(f, "WoodenCrate", 86, 5, 0, 10)
    roof(t, s)
    return p, s
