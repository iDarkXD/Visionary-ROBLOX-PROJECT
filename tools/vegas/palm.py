"""Palm Meridian: a pink hotel of nine floors with a garden of palms inside, a hall for meetings, and a terrace with a pool over its ground floors.
Its frame is turned: x goes to the north, from the boulevard, and its front (-y) looks to the arena."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell
import tower

PODIUM = (206, 134)
HIGH = 22
AT = (52, 41)
COUNT = 9
SHUT, CUT_WEST, CUT_EAST = (3, 5, 6), (4,), (7,)


def podium(k):
    w, d = PODIUM
    x, y = AT
    s = shell.Shell(k, w, d, (0, HIGH), lambda n, side: "tower_pink" if side != 2 else "stucco_old", 1.4, 21)
    n_ = y + tower.NORTH  # 70
    s.stairwell(x, n_, 1, 1, "paper_white", "Escalera sur", True, {1: 2}, skin="tower_pink", closed=True)
    s.stairwell(x + tower.W - 12, n_, 1, 1, "paper_white", "Escalera norte", True, {1: 2}, skin="tower_pink", closed=True)
    lobby = s.room(1, "Vestíbulo", 0, 24, 52, 110, "paper_pink", "marble_floor", "ceil", (0, 0), dado="panel_wood")
    cafe = s.room(1, "Cabana Café", 0, 0, 52, 24, "paper_teal", "terrazzo_green", "ceil", (3, 1), "Globe")
    shop = s.room(1, "Tienda de playa", 0, 110, 52, d, "paper_cream", "terrazzo_pink", "ceil", (3, 1), "Downlight", clear=14)
    hall = s.room(1, "Galería", 52, 58, w, 70, "paper_pink", "carpet_teal", "ceil", (7, 1), "Globe", dado="panel_wood")
    wc = s.room(1, "Baños", 64, 70, 114, 93, "marble_white", "marble_green", "ceil", (3, 1), "Downlight", clear=13, skirt=None)
    lifts = s.room(1, "Ascensores", 114, 70, 140, 93, "paper_gold", "marble_floor", "ceil", (2, 1), "Downlight", clear=14)
    office = s.room(1, "Oficinas", 140, 70, 190, 93, "paper_cream", "carpet_sand", "ceil", (3, 1), "Downlight", clear=13)
    meet = s.room(1, "Salón Meridian", 52, 93, 129, d, "paper_violet", "carpet_star", "ceil", (0, 0), dado="panel_wood")
    cook = s.room(1, "Cocina y lavandería", 129, 93, w, d, "tile_white", "tile_floor", "ceil", (4, 2), "Downlight", clear=14, skirt=None)
    oasis = s.room(1, "Jardín Oasis", 52, 0, 130, 58, "tile_teal", "tile_white", "ceil", (0, 0), skirt="tile_blue")
    spa = s.room(1, "Gimnasio y spa", 130, 0, w, 58, "paper_teal", "floor_wood", "ceil", (4, 3), "Downlight", clear=15)
    # The front to the boulevard is the side of the west of this frame
    s.door(1, "y", 0, 67, 12, 13, "DoorWhite", 80, True, trim="gold_old")
    for c in (52, 82):
        s.door(1, "y", 0, c, 7, 11, "DoorWhite", 72 if c < 60 else 25, True, trim="gold_old")
    s.door(1, "y", 0, 12, 7, 10, "DoorWhite", 70, True, trim="p_teal")
    s.door(1, "y", 0, 122, 7, 10, "DoorWhite", 70, True, trim="p_pink")
    s.door(1, "x", 24, 26, 10, 11, None, trim="gold_old")
    s.door(1, "x", 110, 26, 9, 11, None, trim="gold_old")
    s.door(1, "y", 52, 64, 9, 12, None, trim="gold_old")
    s.door(1, "y", 52, 101, 8, 10, "DoorWood", 75, True, trim="gold_old")
    s.door(1, "y", 52, 12, 8, 10, None, trim="p_teal")
    s.door(1, "y", 129, 113, 7, 9.4, "DoorWhite", 60, True)
    s.door(1, "y", 130, 30, 9, 10, "DoorWhite", 75, True, trim="p_teal")
    s.door(1, "y", w, 113, 7, 9.4, "DoorGrey", 65, True)
    s.door(1, "y", w, 64, 7, 9.4, "DoorGrey", 65, True)
    s.door(1, "x", 0, 91, 9, 11, "DoorWhite", 75, True, trim="gold_old")
    s.door(1, "x", 0, 168, 7, 10, "DoorWhite", 65, True, trim="p_teal")
    for c, r in ((91, 58), (170, 58)):
        s.door(1, "x", r, c, 9, 11, None, trim="gold_old")
    for c, ww in ((x + 6, 5.6), (x + tower.W - 6, 5.6), (89, 6), (127, 12), (165, 6)):
        s.door(1, "x", 70, c, ww, 9.2, None if ww > 6.5 else "DoorWood", 75, trim="gold_old")
    for c in (32, 98):
        s.window(1, "y", 0, c, 10, 15, 1.6, 1 if c < 60 else 2, 2, 3, "gold_old")
    for c in (4.4, 19.6, 114.4, 129.6):
        s.window(1, "y", 0, c, 6, 8, 2, 1, 1, 1, "p_teal")
    for i, c in enumerate((9, 26, 43)):
        s.window(1, "x", 0, c, 12, 10, 2, (0, 1, 2)[i], 2, 1, "p_teal")
    for i, c in enumerate((62, 76, 106, 120)):
        s.window(1, "x", 0, c, 11, 16, 1.4, (1, 2, 1, 0)[i], 2, 3, "gold_old")
    for i, c in enumerate((142, 154, 182, 195)):
        s.window(1, "x", 0, c, 9, 9, 2, (1, 3, 1, 2)[i], 2, 1, "p_teal")
    s.build("roof_tar", 3.6, "limestone")
    # Lobby
    c = s.inside(lobby)
    for a in (14, 38):
        for b in (16, 34, 52, 70):
            pillar(c, a, b, HIGH - 1.4)
    c.put("Chandelier", 26, 43, HIGH - 1.5, 0, 1.4)
    c.put("ChandelierOff", 26, 17, HIGH - 1.5)
    c.put("ChandelierOff", 26, 69, HIGH - 1.5)
    c.put("LobbySofa", 24, 22)
    c.put("LobbySofa", 24, 66)
    for i in range(6):
        c.put("Desk", 45, 46 + i * 5, 0, 90 + 180)
    c.put("TillDesk", 44, 56, 4.25, 90)
    c.put("TableLampOff", 44, 66, 4.25)
    N.letters(s.side(lobby, "E", 61, 0.0), "PALM MERIDIAN", 0, 15.4, 2.6, "pink", "HARLOW", 0.8, 3, y=-0.3)
    fit.loot(s, lobby, "E", 30, "FilingCabinet")
    fit.loot(s, lobby, "E", 78, "Locker")
    for q in ((5, 5), (5, 81), (46, 5), (6, 36), (6, 50)):
        c.put("PotPalm", *q)
    c.put("LuggageCart", 14, 43, 0, 60)
    for q, n in (((18, 47), "Suitcase1"), ((21, 40), "SuitcaseOpen"), ((12, 38), "Suitcase0")):
        c.put(n, *q, 0, q[0] * 4)
    fit.rubble(s, lobby, 6, 24, "ceil")
    # Café
    c = s.inside(cafe)
    for i in range(3):
        c.put("Counter", 34 + i * 5, 17, 0, 0)
    fit.put(s, cafe, "N", 45, "DrinkFridge")
    c.put("SodaFountain", 37, 16.6, 3.85)
    for a, b in ((9, 8), (19, 16), (22, 6), (33, 7)):
        c.put("RoundTable", a, b)
        for t in (10, 130, 250):
            c.to(a, b, 0, t + a).put("DinerChair", 0, 2.9)
    fit.loot(s, cafe, "W", 20.6, "WallMedkit")
    # Shop
    c = s.inside(shop)
    for i, a in enumerate((16, 25.5, 35)):
        fit.put(s, shop, "N", a, f"ShopShelf{i}")
    c.put("TeeTable", 14, 9, 0, 4)
    c.put("HatStand", 23, 10)
    c.put("PostcardRack", 30, 9)
    c.put("Parasol1", 41, 12)
    c.put("PoolChair", 45.5, 14, 0, -8)
    c.put("Counter", 45, 5, 0, -90)
    fit.loot(s, shop, "N", 45, "VendingMachine")
    # Gallery
    for i, a in enumerate((26, 60, 100, 132)):
        fit.put(s, hall, "S", a, f"Painting{i % 3}", z=7.5)
    for a in (22, 70, 128):
        s.inside(hall).put("PotPalm", a, 2.9)
    fit.put(s, hall, "S", 84, "Couch")
    fit.loot(s, hall, "S", 108, "VendingMachine")
    fit.rubble(s, hall, 9, 22, "ceil")
    # Toilets, lifts, offices
    fit.restroom(s, wc, "N", 1, 5)
    fit.restroom(s, wc, "N", 26, 5)
    fit.loot(s, wc, "E", 8, "WallMedkit")
    for a in (6, 16):
        fit.put(s, lifts, "W", a, "LiftDoorOpen" if a > 10 else "LiftDoor")
        fit.put(s, lifts, "E", a, "LiftDoor")
    fit.put(s, lifts, "N", 13, "Couch")
    fit.office(s, office, "N", 3)
    fit.put(s, office, "S", 40, "FilingCabinet")
    fit.loot(s, office, "E", 12, "WeaponCabinet")
    # Hall for meetings: rows of chairs and a stage
    c = s.inside(meet)
    c.box("floor_stage", 50, 6, 0, 69, 35, 2.4)
    parts.stairs(c.to(46.4, 12, 0, -90), 6, 2.4, 3.6, "floor_stage", rails=(False, False), step=0.8)
    f = c.to(76.7, 20.5, 2.4, -90)
    f.ghost().box("enamel_dark", -9, -0.5, 1.6, 9, 0, 12)
    f.ghost().box("tube_off", -8.6, -0.55, 2, 8.6, -0.5, 11.6)
    c.put("MicStand", 54, 20, 2.4, 90)
    c.box("panel_wood", 56, 25, 2.4, 58.4, 28.6, 6.4)
    rng = np.random.default_rng(4)
    for a in range(6):
        for b in range(10):
            if rng.random() < 0.72 and not 4 < b * 1.0 < 5.2:
                c.put("BanquetChair", 12 + a * 5, 6 + b * 3.2, 0, -90 + rng.uniform(-14, 14))
    c.put("ChandelierOff", 26, 20, HIGH - 1.5)
    c.put("Chandelier", 52, 20, HIGH - 1.5)
    fit.loot(s, meet, "N", 8, "WoodenCrate")
    fit.loot_free(s, meet, 65, 31, "MilitaryCrate", 90, 2.4)
    fit.rubble(s, meet, 3, 16, "ceil")
    # Kitchen and laundry
    for a, n in ((8, "KitchenSink"), (17, "Oven"), (24, "Oven"), (31, "Fridge"), (37, "Fridge")):
        fit.put(s, cook, "N", a, n)
    import shops

    for i in range(4):
        shops.machine(s.side(cook, "S", 45 + i * 5.4), i)
    q = s.inside(cook)
    for a in (14, 22, 30):
        q.put("SteelCounter", a, 22)
        q.put("SteelCounter", a, 21.9, 0, 180)
    fit.put(s, cook, "S", 12, "PantryShelf")
    fit.put(s, cook, "S", 21, "PantryShelf")
    for a in (50, 60):
        q.put("CostumeRail", a, 25, 0, 90)
    fit.loot(s, cook, "N", 52, "ToolCart")
    fit.loot(s, cook, "N", 62, "WoodenCrate")
    garden(s, oasis)
    gym(s, spa)
    return s


def pillar(c, x, y, h):
    """A palm of plaster: a trunk with rings and gold leaves under the ceiling."""
    g = c.ghost()
    g.box("marble_white", x - 1.9, y - 1.9, 0, x + 1.9, y + 1.9, 1)
    pts = [(1.5, 1.0)]
    for i in range(7):
        z = 1.2 + (h - 5) * i / 7
        pts += [(1.05, z), (1.35, z + (h - 5) / 7 - 0.2)]
    g.lathe("tower_mint", x, y, pts + [(1.0, h - 3.6), (1.0, h)], 10)
    for i in range(8):
        a = math.radians(i * 45 + 10)
        u, v = math.cos(a), math.sin(a)
        for r0, z0, r1, z1 in ((0.9, h - 3.4, 3.2, h - 0.9), (3.2, h - 0.9, 5.4, h - 2.3)):
            g.beam("gold_old", (x + u * r0, y + v * r0, z0), (x + u * r1, y + v * r1, z1), 1.5 if r0 < 1 else 0.9, 0.16)
    c.collide(x - 1.2, y - 1.2, 0, x + 1.2, y + 1.2, h)


def garden(s, r):
    """The oasis: a pool with a raised edge under real palms, that went on growing until they broke the ceiling of glass."""
    c = s.inside(r)
    w, d = r.box[2] - r.box[0], r.box[3] - r.box[1]
    x0, y0, x1, y1 = 18, 16, 60, 40
    for a, b, e, f in ((x0, y0, x1, y0 + 2.4), (x0, y1 - 2.4, x1, y1), (x0, y0 + 2.4, x0 + 2.4, y1 - 2.4), (x1 - 2.4, y0 + 2.4, x1, y1 - 2.4)):
        c.box("tile_blue", a, b, 0, e, f, 2.2)
        c.ghost().box("marble_white", a - 0.2, b - 0.2, 2.2, e + 0.2, f + 0.2, 2.5)
    c.ghost().box("tile_pool", x0 + 2.4, y0 + 2.4, 0, x1 - 2.4, y1 - 2.4, 0.3)
    c.ghost().box("tank_glass", x0 + 2.4, y0 + 2.4, 0.9, x1 - 2.4, y1 - 2.4, 1.0)
    parts.stairs(c.to(x0 - 2.2, 28, 0, -90), 5, 2.4, 2.4, "marble_white", rails=(False, False), step=0.8)
    c.box("rubble_sand", 36, 25, 0, 43, 31, 1.6, 0.8)
    c.put("PalmTree1", 39.5, 28, 1.4, 40, 0.78)
    for a, b, n in ((8, 8, 1), (70, 8, 0), (70, 49, 1), (8, 49, 1)):
        c.box("tile_blue", a - 3.4, b - 3.4, 0, a + 3.4, b + 3.4, 2)
        c.ghost().box("sand", a - 2.8, b - 2.8, 2, a + 2.8, b + 2.8, 2.15)
        c.put(f"PalmTree{n}", a, b, 1.9, a * 5, 0.72 if n else 0.6)
        c.put("Agave", a + 1.6, b - 1.8, 2.1, 20, 0.7)
    for a, b, yaw in ((24, 11, 0), (30, 11, 5), (46, 11, -4), (25, 45, 180), (33, 45, 176), (52, 45, 186)):
        c.put("PoolChair", a, b + (3 if yaw < 90 else -3), 0, yaw)
    c.put("Parasol0", 27, 8.8)
    c.put("Parasol2", 48.6, 48)
    f = c.to(39, 54, 0)
    for i in range(3):
        f.put("Counter", -5 + i * 5, 0)
    N.letters(s.side(r, "N", 39), "OASIS", 0, 11.6, 4.4, "cyan", "BROADWAY", 0.8, 5, y=-0.2)
    fit.loot(s, r, "N", 56, "VendingMachine")
    fit.loot_free(s, r, 13, 31, "BunkChest", 80)
    c.light(39, 28, 16, (0.7, 1, 0.9), 2, 50)
    shell.dune(c, 58, 40, 76, 56, 2.4, (0.8, 0.6), 7)


def gym(s, r):
    c = s.inside(r)
    for i in range(4):  # Running machines
        q = c.to(12 + i * 7, 10, 0, 180)
        q.box("p_black", -1.7, -4, 0, 1.7, 4, 0.8, 0.1)
        q.ghost().box("tyre", -1.2, -3.8, 0.8, 1.2, 3, 0.86)
        for e in (-1.6, 1.6):
            q.ghost().rod("chrome_old", (e, 3.4, 0.6), (e, 2.8, 4.6), 0.14, sides=6)
            q.ghost().rod("chrome_old", (e, 2.8, 4.6), (e, 0.6, 4.2), 0.12, sides=6)
        q.ghost().box("p_black", -1.6, 2.6, 4.4, 1.6, 3.1, 5.8)
    for i in range(3):  # Weights
        q = c.to(12 + i * 9, 30, 0, 90 * (i % 2))
        q.box("vinyl_teal", -0.8, -3.2, 1.6, 0.8, 2.2, 2.1, 0.1)
        for y in (-2.6, 1.6):
            q.box("steel_dark", -1.1, y - 0.2, 0, 1.1, y + 0.2, 1.6)
        q.ghost().rod("chrome_old", (-3.4, 1.9, 3.9), (3.4, 1.9, 3.9), 0.1, sides=6)
        for e in (-1.5, 1.5):
            q.ghost().rod("steel_dark", (e, 1.9, 0), (e, 1.9, 4), 0.14, sides=6)
        for e in (-1, 1):
            for j, z in enumerate((1.3, 1.0)):
                q.ghost().rod("p_black", (e * (2.7 + j * 0.35), 1.9, 3.9), (e * (2.95 + j * 0.35), 1.9, 3.9), z, sides=12)
    fit.put(s, r, "N", 60, "LockerBank")
    fit.put(s, r, "N", 47, "LockerBankOpen0")
    fit.loot(s, r, "N", 10, "Locker")
    fit.loot(s, r, "N", 13, "Locker")
    for i in range(2):
        q = c.to(52 + i * 10, 30)
        q.box("cloth_white", -1.8, -4, 1.6, 1.8, 4, 2.6, 0.2)
        q.box("wood_dark", -1.6, -3.7, 0, 1.6, 3.7, 1.6)
    fit.put(s, r, "E", 40, "Sinks")
    fit.put(s, r, "E", 28, "Drapes")
    c.put("PlasticSeats", 46, 14)
    c.put("PotPalm", 70, 6)
    fit.loot(s, r, "E", 12, "WallMedkit")
    fit.loot_free(s, r, 58, 12, "WoodenCrate", 15)


def front(k):
    """Of the boulevard: a canopy like a fan with palms of tubes."""
    f = k.to(0, 67, 0, -90)
    f.box("tower_mint", -26, -14.6, 14.5, 26, -1.4, 16.4, 0.3)
    for x in (-24, -9, 9, 24):
        f.drum("gold_old", x, -13, -0.6, 0.7, 15.1, 10)
    N.bulbs(f, [(-25.5, 15.4), (25.5, 15.4)], 1.5, 0.26, 4, 0.5, -14.7)
    N.letters(f, "PALM MERIDIAN", 0, 17.2, 5, "pink", "HARLOW", 0.85, 5, y=-13.6, root=0.8)
    f.ghost().box("steel_dark", -21, -13.2, 16.4, 21, -12.8, 17.3)
    for e in (-1, 1):
        q = f.to(e * 47, -2.2, 0)
        q.ghost().box("steel_dark", -0.3, 0.2, 2, 0.3, 0.8, 19)
        N.tube(q, "amber", [(-0.5 * e, 2), (0.4 * e, 9), (0, 18)], 0.24, True, False, 0.8)
        for i, a in enumerate((20, 55, 90, 125, 160)):
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            N.tube(q, "lime", [(0, 18), (c * 3.6, 18 + s_ * 3.4), (c * 7, 18.6 + s_ * 2.0)], 0.2, i != 1, False, 0.8)
            q.ghost().beam("steel_dark", (0, 0.8, 18), (c * 7, 0.8, 18.6 + s_ * 2.0), 0.16)
    g = k.ghost()
    w, d = PODIUM
    for z, o in ((HIGH - 1.2, 0.9), (HIGH + 1.4, 0.5)):  # Bands of the old style, around the ground floors
        g.box("tower_mint", -1.4 - o, -1.4 - o, z, w + 1.4, -1.4, z + 0.8)
        g.box("tower_mint", -1.4 - o, -1.4 - o, z, -1.4, d + 1.4, z + 0.8)
    for x in (18, 52, 91, 130, 162):
        g.box("tower_mint", x - 1, -2.0, -0.6, x + 1, -1.4, HIGH - 1.2)
    # The entrance of the side of the arena
    f = k.to(91, 0)
    f.box("tower_mint", -8, -8.6, 12.4, 8, -1.4, 13.4)
    for x in (-7, 7):
        f.drum("gold_old", x, -7.6, -0.6, 0.4, 13, 8)
    N.letters(f, "OASIS", 0, 13.7, 2.4, "cyan", "BROADWAY", 0.7, 5, y=-8.2)


def terrace(k):
    """On the ground floors: a pool at the side of the arena, cabins of cloth and a counter for juices."""
    w, _ = PODIUM
    z = HIGH
    f = k.to(0, 0, z)
    parts.plate(f, "sidewalk_red", 4, 3, w - 4, 39.4, 0.02, 0.1, solid=False)
    x0, y0, x1, y1 = 66, 10, 122, 30
    for a, b, c, d in ((x0 - 2, y0 - 2, x1 + 2, y0), (x0 - 2, y1, x1 + 2, y1 + 2), (x0 - 2, y0, x0, y1), (x1, y0, x1 + 2, y1)):
        f.box("tile_blue", a, b, 0, c, d, 3)
        f.ghost().box("marble_white", a - 0.2, b - 0.2, 3, c + 0.2, d + 0.2, 3.25)
    f.ghost().box("tile_pool", x0, y0, 0.1, x1, y1, 0.3)
    parts.stairs(f.to(x0 - 5.6, 20, 0, -90), 6, 3.2, 3.6, "marble_white", rails=(False, False), step=0.8)
    shell.dune(f, 96, 11, 121, 29, 2.2, (1, 0), 12, z=0.3)
    f.put("PoolChair", 84, 24, 0.3, 130)
    shell.loot(f, "MilitaryCrate", 57, 9, 0.1, 24)
    rng = np.random.default_rng(3)
    for x in (72, 80, 104, 112):
        f.put("PoolChair", x, 38.4, 0.1, 0)
    for i, x in enumerate((16, 34, 136, 154, 172)):  # Cabins
        q = f.to(x, 32, 0.1)
        for u in (-5, 5):
            for v in (-5, 5):
                q.box("tower_white", u - 0.25, v - 0.25, 0, u + 0.25, v + 0.25, 8.6)
        if i != 3:
            shell.both(q, ("cloth_pink", "cloth_white", "cloth_yellow")[i % 3], [(-5.4, -5.4, 8.6), (5.4, -5.4, 8.6), (5.4, 5.4, 8.6), (-5.4, 5.4, 8.6), (0, 0, 11)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
        for u in np.arange(-5, 5, 1.2):
            q.ghost().box("cloth_white", u, 5 + 0.2 * rng.random(), 1.2 * rng.random(), u + 1.0, 5.25, 8.6)
        q.put("Couch", 0, 4.6)
        q.put("CoffeeTable", 0, -0.6)
    shell.loot(f, "WoodenCrate", 40, 30, 0.1, 20)
    shell.loot(f, "BunkChest", 160, 31, 0.1, 100)
    for x in (10, 50, 128, 190):
        f.box("tower_mint", x - 2.6, 8, 0, x + 2.6, 13, 2.4)
        f.put(f"PalmTree{x % 3}", x, 10.5, 2.2, x * 3, 0.75)
    b = f.to(150, 14, 0.1)
    for i in range(3):
        b.put("Counter", -5 + i * 5, 0)
        b.put("BarStool", -5 + i * 5, -4.6)
    b.put("DrinkFridge", 9.6, 0)
    N.letters(b.to(0, 0.4), "FRESH JUICE", 0, 9.4, 2.4, "lime", "BAUHAUS", 0.8, 3)
    for u in (-8, 8):
        b.box("tower_white", u - 0.3, 0.6, 0, u + 0.3, 1.2, 12)
    b.ghost().box("enamel_teal", -9, 0.7, 8.8, 9, 1.0, 12)
    # The other side, to the west: machines and a garden of sand
    g = k.to(0, 0, z)
    import crown

    for x in (70, 86, 102, 150, 166):
        crown.box(g.to(x, 114, 0))
    shell.dune(g, 6, 98, 46, 130, 3, (-0.7, 0.7), 14)
    shell.loot(g, "AmmoBox", 126, 104, 0, 20)
    shell.loot(g, "WoodenCrate", 182, 120, 0, 0)
    g.put("Sandbags", 26, 131.6, 0, 0)


def facade(k, s):
    """Rounded fins and balconies of the tower, and its crown of palms of tubes."""
    g = k.ghost()
    top = s.z[-1]
    for i in range(7):
        x = i * 25
        g.box("tower_mint", x - 1.1, -3.6, 0, x + 1.1, -1, top + 5)
        g.box("tower_mint", x - 1.1, 53, 0, x + 1.1, 54.4, top + 5)
    for n in range(1, COUNT + 1):
        z = s.level(n)
        for i in range(6):
            if (i * 5 + n * 3) % 11 == 0:
                continue
            a, b = i * 25 + 1.1, (i + 1) * 25 - 1.1
            g.box("tower_white", a, -3.4, z - 0.5, b, -1, z + 0.1)
            g.box("tower_pink", a, -3.4, z + 0.1, b, -3.1, z + 2.2)
        g.box("tower_white", -1.5, 53, z - 0.5, 151.5, 53.5, z + 0.2)
    for e, x in ((-1, -1), (1, 151)):  # Its sides: one of them looks to the boulevard, with the name from top to bottom.
        for z in range(14, int(top), 28):
            g.box("tower_mint", x, -1, z, x + e * 0.6, 53, z + 1)
    f = k.to(-1, 26, 0, -90)
    f.box("enamel_teal", -5, -3.4, 16, 5, 0, 108, 0.4)
    for i, c in enumerate("MERIDIAN"):
        N.letters(f, c, 0, 96 - i * 10.6, 9.4, "pink", "BROADWAY", 0.8, 11 + i, y=-3.5)
    N.bulbs(f, N.rect(9.2, 90.8, 0, 16.6), 2.2, 0.3, 6, 0.5, -3.45)
    # Roof: three palms of steel and tubes
    for j, (x, h) in enumerate(((52, 30), (75, 42), (98, 26))):
        q = k.to(x, 8, top)
        q.ghost().beam("steel_dark", (0, 0, 0), (0, 0, h), 1.3)
        q.ghost().beam("steel_dark", (0, 0, h * 0.6), (0, 12, 0), 0.6)
        q.collide(-0.8, -0.8, 0, 0.8, 0.8, h)
        for side in (0, 180):
            p = q.to(0, 0, 0, side).to(0, -0.9)
            N.tube(p, "amber", [(0, 1), (0, h)], 0.3, True)
            for i, a in enumerate((12, 38, 64, 90, 116, 142, 168)):
                c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
                pts = [(0, h), (c * 7, h + s_ * 6), (c * 13, h + s_ * 6 - 2.5 * abs(c))]
                N.tube(p, "lime" if j != 2 else "cyan", pts, 0.3, (i + j + side) % 5 != 0)
        for a in (12, 38, 64, 90, 116, 142, 168):
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            for u, v in (((0, h), (c * 7, h + s_ * 6)), ((c * 7, h + s_ * 6), (c * 13, h + s_ * 6 - 2.5 * abs(c)))):
                q.ghost().beam("steel_dark", (u[0], 0, u[1]), (v[0], 0, v[1]), 0.5, 1.7)
    for x in (24, 32, 120):
        import crown

        crown.box(k.to(x, 14, top))
    shell.loot(k, "MilitaryCrate", 75, 40, top, 10)
    shell.loot(k, "WeaponCabinet", 66, 40, top, 0)
    k.put("Sandbags", 75, 46.8, top)
    k.put("CotField", 84, 40, top, 80)
    k.put("Barrel", 92, 40, top)


def build(k):
    x, y, w, d = P.LOTS["palm"]
    k = k.of("Palm Meridian").to(x + 137, y + 1.4, P.KERB, 90)
    p = podium(k)
    front(k)
    terrace(k)
    t = k.to(AT[0], AT[1], HIGH).of("Palm Meridian torre")
    s, guests = tower.tower(t, "Palm Meridian", COUNT, "tower_pink", SHUT, CUT_WEST, CUT_EAST, colors=("paper_pink", "paper_teal", "paper_cream"), carpet="carpet_sand", wall="paper_pink", window=(13, 8.2, 1.4), frame="tower_white", seed=8, coping="limestone")
    s.door(1, "y", 0, 25, 5.6, 9, "DoorGrey", 75, trim="p_teal")
    s.door(1, "y", 150, 25, 5.6, 9, "DoorGrey", 60, trim="p_teal")
    s.build("roof_tar", 3.4, "limestone")
    tower.furnish(s, guests, 8)
    facade(t, s)
    return p, s
