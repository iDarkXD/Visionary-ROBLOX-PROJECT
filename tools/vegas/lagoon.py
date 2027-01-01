"""Port Mirage: the hotel of the port. In front of it a lagoon that dried up, with a galleon, a lighthouse, a boardwalk and rocks with a cave.
Its frame is turned: x goes to the north and its front (-y) looks to Mirage Street. 157 by 360."""

import math

import numpy as np

import crown
import fit
import neon as N
import parts
import plan as P
import shapes
import shell
import ship
import tower
import turret as T

BASIN = (6, 17, 151, 171)
DEEP = 9
WALK = (112, 136)  # Of the boardwalk, in x.
HOTEL = (3.5, 177)
W, D, HIGH = 150, 86, 22
AT = (0, 34)
COUNT = 8
SHUT, CUT_WEST, CUT_EAST = (3, 5), (4,), (6,)
ENDS = {7: 100, 8: 75}


def podium(k):
    s = shell.Shell(k, W, D, (0, HIGH), lambda n, side: "stucco_teal" if side in (1, 3) else "tower_white", 1.2, 411)
    line = AT[1] + tower.NORTH
    s.stairwell(0, line, 1, 1, "paper_white", "Escalera sur", True, {1: 2}, closed=True)
    s.stairwell(W - 12, line, 1, 1, "paper_white", "Escalera norte", True, {1: 2}, closed=True)
    lobby = s.room(1, "Vestíbulo", 44, 0, 106, 50, "paper_cream", "floor_wood", "ceil", (3, 2), "Globe", dado="panel_wood")
    inn = s.room(1, "Comedor La Ballena", 0, 0, 44, 50, "panel_wood", "floor_wood", "ceil_dark", (3, 2), "Globe")
    bay = s.room(1, "Arcade Bahía", 106, 0, W, 50, "stucco_night", "carpet_star", "ceil_dark", (3, 3), "Downlight", dark=0.5)
    hall = s.room(1, "Galería", 0, 50, W, line, "paper_teal", "carpet_teal", "ceil", (7, 1), "Globe", dado="panel_wood")
    cook = s.room(1, "Cocina", 12, line, 62, D, "tile_white", "tile_floor", "ceil", (3, 1), "Downlight", clear=14, skirt=None)
    lifts = s.room(1, "Ascensores", 62, line, 88, D, "paper_teal", "marble_floor", "ceil", (2, 1), "Downlight", clear=14, dado="panel_wood")
    shop = s.room(1, "Tienda del puerto", 88, line, 114, D, "paper_white", "floor_wood", "ceil", (2, 1), "Downlight", clear=14)
    gym = s.room(1, "Gimnasio", 114, line, W - 12, D, "paper_cream", "lino_dark", "ceil", (2, 1), "Downlight", clear=14)
    for c, a in ((66, 75), (84, 30)):
        s.door(1, "x", 0, c, 9, 12, "DoorWood", a, True, trim="gold_old")
    s.door(1, "x", 0, 12, 7, 10, "DoorWood", 70, True, trim="gold_old")
    s.door(1, "x", 0, 138, 7, 10, "DoorWhite", 70, True, trim="gold_old")
    s.door(1, "y", 44, 14, 9, 11, None, trim="gold_old")
    s.door(1, "y", 106, 14, 9, 11, None, trim="gold_old")
    for c, w in ((75, 14), (24, 8), (128, 8)):
        s.door(1, "x", 50, c, w, 11, None, trim="gold_old")
    for c, w in ((6, 5.6), (W - 6, 5.6), (36, 6), (75, 12), (101, 7), (126, 6)):
        s.door(1, "x", line, c, w, 9.2, None if w > 6.5 else "DoorWood", 75, trim="gold_old")
    s.door(1, "x", D, 24, 6, 9.2, "DoorGrey", 70)
    s.door(1, "x", D, 126, 6, 9.2, "DoorWhite", 70)
    s.door(1, "y", 0, 57, 6, 9.2, "DoorGrey", 60)
    s.door(1, "y", W, 57, 6, 9.2, "DoorGrey", 60)
    for i, c in enumerate((26, 38, 52, 98, 112, 124)):
        s.window(1, "x", 0, c, 8, 11, 2.4, (1, 2, 1, 0, 3, 1)[i], 2, 3, "panel_wood")
    for c in (12, 34):
        s.window(1, "y", 0, c, 10, 11, 2.4, 1, 3, 3, "panel_wood")
        s.window(1, "y", W, c, 10, 11, 2.4, 3, 3, 3, "panel_wood")
    s.build("roof_tar", 3.4, "limestone")
    c = s.inside(lobby)  # A counter as a boat, and a whale of boards over it
    for i in range(6):
        c.put("Desk", 20 + i * 5, 38, 0, 0)
    c.put("TillDesk", 26, 36.6, 4.0)
    c.put("TableLampOff", 42, 36.6, 4.2)
    f = c.to(32, 30, 15.4)
    out = [(-12, 0.6), (-8, 3), (0, 3.8), (7, 2.6), (11, 0.4), (6, -2), (-3, -2.8), (-10, -1.8)]
    f.ghost().prism("enamel_blue", out, "y", -2, 2)
    for e in (-2.5, 2.5):
        f.ghost().prism("enamel_cream", [(-9, -1.2), (4, -1.5), (-3, -2.6), (-8, -2.2)], "y", min(e, e * 0.78), max(e, e * 0.78))
        f.ghost().ball("bulb_off", -8.4, e * 0.82, 0.8, 0.5, 8, 6)
    for z in (-1, 1):
        f.ghost().prism("enamel_blue", [(10, 0.2), (16, z * 3.4), (14, 0.2)] if z > 0 else [(10, 0.2), (14, 0.2), (16, z * 3.0)], "y", -0.5, 0.5)
    for x in (-5, 5):
        f.ghost().rod("steel_dark", (x, 0, 2), (x, 0, HIGH - 17), 0.14, sides=5)
    for q in ((14, 14), (48, 12)):
        c.put("LobbySofa", *q)
    for q in ((4, 5), (58, 5), (4, 45), (58, 45)):
        c.put("PotPalm", *q)
    for q, n in (((28, 14), "Suitcase0"), ((34, 20), "SuitcaseOpen"), ((26, 22), "Suitcase2")):
        c.put(n, *q, 0, q[0] * 9)
    c.put("LuggageCart", 38, 10, 0, 40)
    fit.loot(s, lobby, "W", 30, "Locker")
    fit.loot(s, lobby, "E", 30, "FilingCabinet")
    N.letters(s.side(lobby, "N", 31), "PORT MIRAGE", 0, 15.6, 3, "cyan", "PLAYBILL", 0.8, 2, y=-0.3)
    fit.rubble(s, lobby, 6, 22, "ceil")
    c = s.inside(inn)
    for i in range(4):
        c.put("Counter", 14 + i * 5, 43)
    for x, y in ((10, 20), (24, 22), (34, 30), (12, 32), (32, 10), (20, 9)):
        c.put("Barrel", x, y)
        c.ghost().lathe("wood_dark", x, y, [(3, 3.7), (3, 4.1), (0, 4.1)], 12)
        for j in range(3):
            c.to(x, y, 0, j * 120 + x * 3).put("BanquetChair", 0, 4)
    c.put("SodaFountain", 24, 41.4, 3.6)
    fit.loot(s, inn, "W", 23, "WoodenCrate")
    fit.loot(s, inn, "N", 6, "VendingMachine")
    fit.put(s, inn, "E", 34, "Jukebox")
    fit.rubble(s, inn, 8, 14, "ceil")
    fit.machines(s, bay, "E", 3, 27, 31)
    fit.machines(s, bay, "N", 30, 43, 33, names=("RollBall",))
    fit.island(s, bay, 20, 30, 4, 34)
    c = s.inside(bay)
    c.put("AirHockey", 15, 18, 0, 0)
    c.put("RocketRide", 24, 7, 0, 130)
    fit.put(s, bay, "W", 34, "TokenDesk")
    fit.loot(s, bay, "W", 44, "Locker")
    for i, a in enumerate((14, 50, 100, 140)):
        fit.put(s, hall, "S", a, f"Painting{i % 3}", z=7.5)
    for a in (40, 62, 90, 116):
        s.inside(hall).put("PotPalm", a, 2.9)
    fit.loot(s, hall, "S", 56, "VendingMachine")
    fit.rubble(s, hall, 9, 20, "ceil")
    for a, n in ((5, "KitchenSink"), (21.5, "Range"), (31, "Oven"), (37, "Fridge"), (43, "Fridge")):
        fit.put(s, cook, "N", a, n)
    for a in (14, 34):
        s.inside(cook).put("SteelCounter", a, 11.5)
        s.inside(cook).put("SteelCounter", a, 11.4, 0, 180)
    fit.loot(s, cook, "W", 9, "ToolCart")
    for a in (6, 16):
        fit.put(s, lifts, "W", a, "LiftDoorOpen" if a > 10 else "LiftDoor")
        fit.put(s, lifts, "E", a, "LiftDoor")
    fit.put(s, lifts, "N", 13, "Couch")
    fit.put(s, shop, "N", 7, "ShopShelf1")
    fit.put(s, shop, "N", 16, "PlushShelf")
    s.inside(shop).put("PostcardRack", 5, 9)
    s.inside(shop).put("Counter", 21, 12, 0, -90)
    fit.loot(s, shop, "E", 19, "BunkChest")
    fit.put(s, gym, "W", 7, "GearShelf")
    s.inside(gym).put("ChangingBench", 16, 11)
    fit.put(s, gym, "E", 15, "LockerBankOpen0")
    fit.loot(s, gym, "W", 15, "Locker")
    return s


def basin(k):
    """The bottom of the lagoon, its edges of rock, the cave and the way down."""
    x0, y0, x1, y1 = BASIN
    k = k.of("Port Mirage laguna")
    k.box("sand", x0 - 1, y0 - 1, -DEEP - 0.8, x1 + 1, y1 + 1, -DEEP)
    for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        k.wall("limestone_dark", p, q, -DEEP - 0.8, 0.02, 1.4)
        k.ghost().wall("tile_teal", p, q, -3.2, -2.6, 1.7)  # How high the water was
    rng = np.random.default_rng(44)
    g = k.ghost()
    for i in range(54):  # Rocks along the edge
        t = rng.random()
        side = i % 4
        x, y = ((x0 + t * (x1 - x0), y0 + 2), (x1 - 2, y0 + t * (y1 - y0)), (x0 + t * (x1 - x0), y1 - 2), (x0 + 2, y0 + t * (y1 - y0)))[side]
        if WALK[0] - 5 < x < WALK[1] + 5 and side in (0, 2) or (side == 1 and 120 < y < 160):
            continue
        r = rng.uniform(3, 6.5)
        shapes.chunk(k, rng, ("limestone_dark", "limestone_old")[i % 2], x, y, -DEEP, r, solid=False, deep=0.2)
        k.collide(x - r * 0.35, y - r * 0.35, -DEEP, x + r * 0.35, y + r * 0.35, -DEEP + r * 0.5)
    for x, y, r in ((60, 120, 16), (132, 60, 12), (40, 60, 9)):  # What is left of the water
        shapes.disc(g, "tile_pool", x, y, r, -DEEP + 0.06, int(r), 0.3, 28, 1.4)
    for _ in range(26):
        x, y = rng.uniform(x0 + 6, x1 - 6), rng.uniform(y0 + 6, y1 - 6)
        if not (40 < x < 82 and 36 < y < 146):
            k.put(("DryBush", "Cans", "Agave", "Litter")[int(rng.integers(4))] if rng.random() < 0.7 else "PalmFallen", x, y, -DEEP, rng.uniform(0, 360), 0.9)
    for x, y, n, a in ((24, 70, "WoodenCrate", 30), (100, 140, "MilitaryCrate", 10), (142, 30, "AmmoBox", 60), (98, 30, "WoodenCrate", 80)):
        shell.loot(k, n, x, y, -DEEP, a)
    # Steps down in the north and in the south
    for x, y, yaw in ((x1 - 3.2, 142, 180), (x0 + 3.2, 110, 0)):
        parts.stairs(k.to(x, y, -DEEP, yaw), 5, DEEP, 13, "core", "steel_dark", rails=(True, True), rail_mat="steel_dark")
        k.to(x, y, 0, yaw).box("core", -2.5, 12.9, -1, 2.5, 17, 0)
        e = 1 if x > 80 else -1
    shell.dune(k, 84, 120, 108, 168, 6, (0, 1), 12, z=-DEEP)
    shell.dune(k, 8, 20, 36, 50, 5, (-1, 0), 13, z=-DEEP)
    # The rail around
    for path in ([(x0 - 0.9, y1 - 50), (x0 - 0.9, y0 - 0.9), (24.6, y0 - 0.9)], [(31.4, y0 - 0.9), (WALK[0] - 0.5, y0 - 0.9)], [(WALK[1] + 0.5, y0 - 0.9), (x1 + 0.9, y0 - 0.9), (x1 + 0.9, 126)], [(x1 + 0.9, 133), (x1 + 0.9, y1 + 0.9), (WALK[1] + 0.5, y1 + 0.9)], [(WALK[0] - 0.5, y1 + 0.9), (x0 - 0.9, y1 + 0.9), (x0 - 0.9, 128)]):
        parts.rail(k, path, 0, 3.4, "wood_dark", 2, 9)


def boardwalk(k):
    """Of planks, over the lagoon, from the street to the door, with lamps and its name."""
    k = k.of("Port Mirage muelle")
    a, b = WALK
    y0, y1 = BASIN[1] - 1, BASIN[3] + 1
    n = 22
    for i in range(n):
        u, v = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        e = b - 9 if i == 9 else b  # Some planks fell
        k.ghost().box("wood_old" if i % 3 else "floor_wood", a, u + 0.08, 0.02, e, v - 0.08, P.KERB)
        k.collide(a, u, 0.02, e, v, P.KERB)
    for x in (a + 1.5, (a + b) / 2, b - 1.5):
        k.box("beam_wood", x - 0.6, y0, -1.2, x + 0.6, y1, 0.02)
    for y in np.arange(y0 + 8, y1, 20):
        for x in (a + 1.5, b - 1.5):
            k.box("beam_wood", x - 0.8, y - 0.8, -DEEP, x + 0.8, y + 0.8, -1.2)
        k.ghost().beam("beam_wood", (a + 1.5, y, -DEEP + 1), (b - 1.5, y, -1.6), 0.5, 0.7)
    for x, cuts in ((a + 0.3, (76, 84)), (b - 0.3, None)):
        for u, v in (((y0, cuts[0]), (cuts[1], y1)) if cuts else ((y0, y1),)):
            parts.rail(k, [(x, u), (x, v)], P.KERB, 3.4, "wood_dark", 2, 9)
    for y in range(26, 170, 28):
        for x in (a + 1, b - 1):
            k.box("beam_wood", x - 0.4, y - 0.4, P.KERB, x + 0.4, y + 0.4, 12)
            e = 1 if x < 124 else -1
            k.ghost().beam("beam_wood", (x, y, 11.4), (x + e * 2.6, y, 11.4), 0.3)
            k.put("Globe" if (y + x) % 3 < 1 else "GlobeOff", x + e * 2.4, y, 11.3, 0, 0.9)
    # Gangway to the ship: from the boardwalk, by steps, up to its deck
    gx0 = 62 + ship.beam(36) * 0.9
    f = k.to(a + 0.2, 80, P.KERB, 90)
    rise, run = ship.DECK - P.KERB, a - gx0 - 8
    parts.stairs(f, 5.4, rise, run, "floor_wood", "wood_dark", "open", rail_mat="wood_dark")
    k.box("floor_wood", gx0, 77.3, ship.DECK - 0.5, a + 0.2 - run, 82.7, ship.DECK)
    parts.rail(k, [(gx0 + 2, 77.4), (a - run, 77.4)], ship.DECK, 3.4, "wood_dark", 2, 5)
    parts.rail(k, [(gx0 + 2, 82.6), (a - run, 82.6)], ship.DECK, 3.4, "wood_dark", 2, 5)
    for x in (a - run, a - run / 2):
        for y in (77.8, 82.2):
            k.box("beam_wood", x - 0.4, y - 0.4, -DEEP, x + 0.4, y + 0.4, ship.DECK - 0.5 if x < a - run + 1 else 2.4)
    # The gate at the street
    for x in (a - 2, b + 2):
        k.box("beam_wood", x - 1.2, 9, 0, x + 1.2, 11.4, 26)
        k.ghost().beam("beam_wood", (x, 10, 25), (x + (4 if x < 120 else -4), 10, 29), 0.9)
    q = k.to((a + b) / 2, 10)
    q.ghost().box("panel_wood", -18, -0.8, 18, 18, 0.8, 28)
    for yaw in (0, 180):
        f = q.to(0, 0, 0, yaw)
        N.letters(f, "PORT", 0, 23.4, 3.6, "amber", "PLAYBILL", 0.85, 3, y=-1)
        N.letters(f, "MIRAGE", 0, 18.9, 4, "cyan", "PLAYBILL", 0.8, 5, y=-1)
        N.bulbs(f, N.rect(35, 9.2, 0, 18.4), 2, 0.3, 4, 0.5, -0.9)


def lighthouse(k):
    """At the corner of the street. One goes up by its ladder to the lamp."""
    k = k.of("Port Mirage faro").to(28, 34, 0)
    rng = np.random.default_rng(6)
    k.ghost().lathe("limestone_dark", 0, 0, [(16, -DEEP), (13, -4), (11.5, -0.6), (0, -0.6)], 14)
    k.collide(-9, -9, -DEEP, 9, 9, -0.6)
    for i in range(12):
        a = i * math.pi / 6
        shapes.chunk(k, rng, "limestone_old", 13 * math.cos(a), 13 * math.sin(a), -DEEP, 5)
    r = 7.4
    for i, (z0, z1, mat) in enumerate(((0, 14, "enamel_red"), (14, 28, "tower_white"), (28, 42, "enamel_red"), (42, 54, "tower_white"))):
        T.turret(k.to(0, 0, z0) if z0 else k, r, (z1 - z0,) if z1 < 54 else (), z1 - z0, mat, "plaster_worn", ((9, 0, 4.4, 8.4),) if i == 0 else ((9 if i == 3 else 99, 0, 4.2, 8),) if i == 3 else (), ((0, 0, 2, 4, 4), (6, 0, 2, 4, 4)) if i < 3 else (), hatch=3, floor="floor_wood", trim="limestone", ladder=i < 3)
    shapes.ring(k.ghost(), "grate", 0, 0, 7.2, 11, 41.4, 42, 24)
    for i in range(12):
        k.to(0, 0, 0, i * 30).collide(7.4, -2.9, 41.4, 11, 2.9, 42)
        k.to(0, 0, 0, i * 30).ghost().beam("steel_dark", (7.8, 0, 37.6), (10.6, 0, 41.4), 0.4)
    shapes.round_rail(k, 0, 0, 10.7, 42, 3.4, 5, mat="steel_white")
    g = k.to(0, 0, 54).ghost()  # The lamp
    g.lathe("limestone", 0, 0, [(7.6, 0), (9.2, 0.6), (9.2, 1.4), (0, 1.4)], 12)
    g.lathe("window_teal", 0, 0, [(5, 1.4), (5, 9)], 8)
    for i in range(8):
        a = math.radians(i * 45)
        g.beam("steel_dark", (5 * math.cos(a), 5 * math.sin(a), 1.4), (5 * math.cos(a), 5 * math.sin(a), 9), 0.35)
    g.lathe("bulb", 0, 0, [(0, 2), (2, 3), (2, 7), (0, 8)], 10)
    g.lathe("enamel_red", 0, 0, [(6.4, 9), (3, 12.6), (0.3, 15)], 12)
    k.collide(-4, -4, 54, 4, 4, 64)
    shell.loot(k, "MilitaryCrate", -3, 3, 42, 30)
    shell.loot(k, "AmmoBox", -4, -2, 28, 80)
    shell.loot(k, "WoodenCrate", -4, 2, 0, 80)
    f = k.to(0, 0, 0)  # The plank from the street
    f.box("floor_wood", -3, -19, -0.4, 3, -7.6, 0.02)
    for e in (-3, 3):
        parts.rail(f, [(e, -17), (e, -8.6)], 0, 3.2, "wood_dark", 2, 5)


def face(k, s):
    """The front of the tower: balconies of wood, beams, and the mast with its sail on the roof."""
    g = k.ghost()
    for n in range(2, COUNT + 1):  # The first opens to the terrace
        x1, z = ENDS.get(n, tower.W), s.level(n)
        for i in range(6):
            a = i * 25
            if a + 25 > x1 + 0.1:
                continue
            for y0, y1, e in ((-5.4, -1, -1),):
                g.box("wood_dark", a + 2.5, y0, z - 0.6, a + 22.5, y1, z + 0.1)
                g.box("panel_wood", a + 2.5, y0, z + 2.8, a + 22.5, y0 + 0.4, z + 3.2)
                for q in range(6):
                    g.box("panel_wood", a + 2.7 + q * 3.86, y0 + 0.05, z + 0.1, a + 3.0 + q * 3.86, y0 + 0.3, z + 2.8)
                k.collide(a + 2.5, y0, z - 0.6, a + 22.5, y1, z + 3.0)
    for i in range(7):
        x = i * 25
        high = max(s.level(n) + 14 for n in range(1, COUNT + 1) if ENDS.get(n, tower.W) >= x - 1)
        g.box("beam_wood", x - 0.8, -2, 0, x + 0.8, -1, high)
    z = s.z[-1]
    m = k.to(38, 12, z)
    m.rod("wood_dark", (0, 0, 0), (0, 0, 54), 1.2, 0.7, 10)
    m.collide(-1, -1, 0, 1, 1, 54)
    for h, w in ((16, 24), (40, 17)):
        m.ghost().rod("wood_dark", (-w, -1.6, h), (w, -1.6, h), 0.6, 0.6, 8)
    f = m.to(0, -2.2, 0, 180)
    ship.sail(f, 0, 17, 39, 22, 16, 3, 77, "cloth_sand")
    N.letters(m.to(0, -7), "PORT MIRAGE", 0, 25, 5.6, "cyan", "PLAYBILL", 0.75, 5, y=0, root=1.4)
    for e in (-16, 0, 16):
        m.ghost().beam("steel_dark", (e, -5.6, 22), (e, -5.6, 32), 0.4)
        m.ghost().beam("steel_dark", (e, -5.6, 31), (e, -1.6, 40 if e else 31), 0.3)
        m.ghost().beam("steel_dark", (e, -5.6, 23), (e, -1.6, 16), 0.3)
    m.ghost().beam("steel_dark", (-20, -5.6, 24), (20, -5.6, 24), 0.4)
    for e in (-1, 1):
        m.ghost().rod("steel_dark", (e * 0.8, 0, 50), (e * 34, 0, 0), 0.16, sides=5)
        m.ghost().rod("steel_dark", (0, 0.8, 50), (e * 14, 36, 0), 0.16, sides=5)


def garden(k):
    """Behind: four cabins of the beach and a fire."""
    k = k.of("Port Mirage cabañas")
    y0 = HOTEL[1] + D + 3
    parts.plate(k, "sand", 0, y0, 157, 360, -0.6, 0.02)
    k.ghost().box("sidewalk", 72, y0, 0.02, 82, 356, 0.1)
    k.ghost().box("sidewalk", 10, 308, 0.02, 147, 314, 0.1)
    for i, (x, y, yaw, color) in enumerate(((16, 282, 0, "stucco_yellow"), (100, 282, 0, "stucco_pink"), (44, 352, 180, "stucco_teal"), (142, 352, 180, "stucco_yellow"))):
        cabin(k.to(x, y, 0.62, yaw) if yaw == 0 else k.to(x + 14, y, 0.62, 180), i, color)
    for x, y in ((66, 286), (90, 330), (8, 340), (150, 300), (88, 270), (60, 342)):
        k.put(f"PalmTree{int(x) % 4}", x, y, 0, x * 3)
    f = k.to(77, 311)
    shapes.ring(f, "limestone_dark", 0, 0, 3.4, 4.6, 0, 1.2, 12)
    f.ghost().lathe("ash", 0, 0, [(3.4, 0.5), (0, 0.9)], 12)
    f.collide(-3.6, -3.6, 0, 3.6, 3.6, 1.2)
    for a in (20, 110, 200, 300):
        q = f.to(0, 0, 0, a)
        q.ghost().rod("beam_wood", (-4, 9, 0.9), (4, 9, 0.9), 0.9, sides=8)
        q.collide(-4, 8.2, 0, 4, 9.8, 1.8)
    k.put("PicnicTable", 64, 326, 0, 20)
    k.put("Dumpster", 20, y0 + 5, 0.02)
    k.put("Trashbags", 28, y0 + 4, 0.02)
    shell.loot(k, "WoodenCrate", 120, y0 + 4, 0.02, 10)
    shell.loot(k, "MilitaryCrate", 88, 300, 0.02, 60)
    shell.dune(k, 4, 316, 14, 356, 3, (-1, 0), 71)
    for x in (2, 155):
        k.wall("board_wall", (x, y0), (x, 358), 0, 6, 0.6)
    k.wall("board_wall", (2, 358), (70, 358), 0, 6, 0.6)
    k.wall("board_wall", (84, 358), (155, 358), 0, 6, 0.6)


def cabin(k, i, skin):
    w, d = 30, 24
    s = shell.Shell(k, w, d, (0, 11.4), skin, 0.8, 500 + i)
    bed = s.room(1, f"Cabaña {i + 1}", 0, 0, 20, d, ("paper_cream", "paper_teal")[i % 2], "floor_wood", "ceil", (1, 1), "Downlight")
    bath = s.room(1, f"Baño de la cabaña {i + 1}", 20, 0, w, d, "tile_white", "tile_teal", "ceil", (1, 1), "Downlight", skirt=None)
    s.door(1, "x", 0, 6, 5.4, 9, "DoorWood", 72)
    s.door(1, "y", 20, 6, 5, 8.8, "DoorWhite", 70)
    s.window(1, "x", 0, 14, 6, 5, 3.6, 1 + i % 3, 2, 1, "panel_wood")
    s.window(1, "y", 0, 8, 7, 5, 3.6, 1, 2, 1, "panel_wood")
    s.build("roof_tar", 0)
    fit.put(s, bed, "N", 9, f"HotelBed{i % 3}")
    fit.put(s, bed, "N", 3.6, "BedsideTable")
    fit.put(s, bed, "E", 17, ("Television", "Bookcase")[i % 2])
    if i % 2:
        fit.loot(s, bed, "W", 15.4, "BunkChest")
    else:
        fit.loot(s, bed, "W", 15.4, "WoodenCrate")
    fit.put(s, bath, "N", 5, "Bathtub")
    fit.put(s, bath, "E", 13, "Lavatory")
    fit.put(s, bath, "E", 7, "Washstand")
    g = k.ghost()  # A roof of palm
    for a, b, z in ((3.4, 0, 11), (-1.6, 3, 13.2)):
        x0, y0, x1, y1 = -a, -a, w + a, d + a
        g.hexa("palm_leaf", [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(x0 + 7, y0 + 7, z + 3.6), (x1 - 7, y0 + 7, z + 3.6), (x1 - 7, y1 - 7, z + 3.6), (x0 + 7, y1 - 7, z + 3.6)])
    k.collide(0, 0, 11.4, w, d, 15)
    k.box("floor_wood", 0, -6, -0.62, 20, -0.9, 0)
    for x in (0.6, 19.4):
        k.box("palm_bark", x - 0.4, -5.8, 0, x + 0.4, -5, 11)


def build(k):
    x, y, w, d = P.LOTS["lagoon"]
    k = k.of("Port Mirage").to(x + w, y, 0, 90)
    parts.plate(k.of("Port Mirage exterior"), "sidewalk_red", 0, 0, 157, HOTEL[1] + D + 3, -0.6, 0.02, [BASIN])
    basin(k)
    boardwalk(k)
    lighthouse(k)
    ship.build(k.of("Merry Mirage").to(62, 44, 0))
    h = k.to(*HOTEL, P.KERB)
    podium(h)
    h.box("slab", 40, -5, -0.6, 128, -1.2, 0)
    t = h.to(*AT, HIGH).of("Port Mirage torre")
    s, guests = tower.tower(t, "Port Mirage", COUNT, "tower_white", SHUT, CUT_WEST, CUT_EAST, ENDS, ("paper_cream", "paper_teal", "paper_white"), "carpet_teal", "paper_teal", (8, 8, 1.6), "panel_wood", 44)
    s.door(1, "x", 0, 71.4, 5, 8.6, "DoorWood", 70, trim="gold_old")
    s.build("roof_tar", 3)
    tower.torn(s, 14)
    tower.furnish(s, guests, 44)
    face(t, s)
    z = s.z[-1]
    shell.loot(t, "MilitaryCrate", 50, 40, z, 20)
    shell.loot(t, "AmmoBox", 60, 30, z, 70)
    t.put("Sandbags", 56, 44, z, 10)
    f = h.to(0, 0, HIGH)  # The terrace over the ground floor
    for x_ in (14, 44, 104, 136):
        f.put("PoolChair", x_, 12, 0, x_)
        f.put(f"Parasol{x_ % 3}", x_ + 7, 15)
    shell.loot(f, "WoodenCrate", 90, 20, 0, 10)
    crown.box(f.to(120, 24))
    garden(k)
    for x_, y_, n, yaw in ((40, 6, "PlazaBench", 180), (84, 6, "PlazaBench", 180), (60, 5, "NewsBoxes", 180), (4, 120, "PlazaBench", 90), (153, 90, "PlazaBench", -90), (152, 12, "Bin", 0)):
        k.put(n, x_, y_, 0.02, yaw)
    for x_, y_ in ((3, 60), (3, 150), (154, 50), (154, 160), (74, 8), (20, 174), (100, 174)):
        k.put(f"PalmTree{(x_ + y_) % 4}", x_, y_, 0, x_ * 7)
