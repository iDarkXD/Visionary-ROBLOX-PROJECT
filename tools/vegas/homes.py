"""Mesquite Lane: eight houses, each with its garden, its car and its own end. A lot is 62 by 78; its front (-y) looks to the street."""

import math

import numpy as np

import fit
import neon as N
import parts
import plan as P
import shapes
import shell

LOT = (62, 78)


def hedge(k, a, b, seed):
    """A dry hedge between two points."""
    a, b = np.array(a, float), np.array(b, float)
    d = float(np.hypot(*(b - a)))
    q = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    rng = np.random.default_rng(seed)
    for i in range(int(d / 2.1)):
        if rng.random() < 0.13:
            continue
        q.ghost().ball("palm_leaf", 1 + i * 2.1, rng.uniform(-0.3, 0.3), 1.2 + rng.uniform(-0.2, 0.5), rng.uniform(1.2, 1.8), 7, 5)
    q.collide(0, -0.9, 0, d, 0.9, 2.4)


def pickets(k, a, b, seed, mat="tower_white", high=5.4):
    a, b = np.array(a, float), np.array(b, float)
    d = float(np.hypot(*(b - a)))
    q = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    rng = np.random.default_rng(seed)
    n = max(1, round(d / 8))
    for i in range(n):
        x0, x1 = i * d / n, (i + 1) * d / n
        q.box(mat, x0 - 0.3, -0.3, -0.3, x0 + 0.3, 0.3, high + 0.4)
        if rng.random() < 0.1:
            q.ghost().box(mat, x0 + 0.5, -4, 0, x1 - 0.5, 0.5, 0.25)
            continue
        q.box(mat, x0 + 0.3, -0.12, 0.4, x1 - 0.3, 0.12, high)
        for z in (1.2, high - 0.9):
            q.ghost().box(mat, x0 + 0.3, 0.12, z, x1 - 0.3, 0.32, z + 0.4)


def gable(k, x0, x1, y0, y1, z, rise, mat="roof_tile", end="tower_white", skip=(), out=2.0, parts_=4):
    """A roof of two slopes, with its ridge along x."""
    m = (y0 + y1) / 2
    for e in (0, 1):
        for i in range(parts_):
            if (e, i) in skip:
                continue
            a, b = x0 - out + (x1 - x0 + 2 * out) * i / parts_, x0 - out + (x1 - x0 + 2 * out) * (i + 1) / parts_
            f = k if e == 0 else k.to(a + b, 2 * m, 0, 180)
            shell.slope(f, mat, a, b, y0 - out, z, m, z + rise, 0.6)
    s = rise / (m - y0 + out) * out
    for x in (x0, x1):
        k.ghost().prism(end, [(y0, z - 0.7), (y1, z - 0.7), (y1, z + s - 0.7), (m, z + rise - 0.7), (y0, z + s - 0.7)], "x", x - 0.3, x + 0.3)
    n = 7
    for i in range(n):
        x = x0 + 0.8 + (x1 - x0 - 1.6) * i / (n - 1)
        for y in (y0, y1):
            k.ghost().beam("beam_wood", (x, y, z + s - 1.0), (x, m, z + rise - 1.0), 0.35, 0.6)


def garden(k, seed, drive, pool=False, door=20):
    """What is around: a path, the way of the car, the box of letters, a fence, a pool or a tree."""
    rng = np.random.default_rng(seed)
    a, b = drive
    k.box("slab", a, -2, -0.3, b, 30, 0.05)
    k.box("sidewalk", door - 2.5, -2, -0.3, door + 2.5, 21, 0.05)
    k.box("beam_wood", door + 6 - 0.2, 0.8, -0.3, door + 6 + 0.2, 1.2, 3)
    k.box(("p_red", "p_teal", "p_yellow")[seed % 3], door + 5.2, 0, 3, door + 6.8, 2.2, 4.2, 0.1)
    for p, q in (((0.4, 22), (0.4, 77.4)), ((0.4, 77.4), (61.6, 77.4)), ((61.6, 77.4), (61.6, 22))):
        pickets(k, p, q, seed + int(p[0]), ("tower_white", "ply", "stucco_teal", "tower_white")[seed % 4])
    hedge(k, *(((door + 9, 3), (59, 3)) if seed in (4, 5, 6) else ((b + 2 if a < door else 2, 3), (door - 5, 3))), seed)
    if pool:
        x0, y0, x1, y1 = 8, 62, 34, 74
        for c, d, e, f in ((x0 - 1.4, y0 - 1.4, x1 + 1.4, y0), (x0 - 1.4, y1, x1 + 1.4, y1 + 1.4), (x0 - 1.4, y0, x0, y1), (x1, y0, x1 + 1.4, y1)):
            k.box("tile_blue", c, d, -0.2, e, f, 1.8)
        k.ghost().box("tile_pool", x0, y0, -0.1, x1, y1, 0.12)
        k.put("PoolChair", 40, 72, 0, 20)
        k.put(f"Parasol{seed % 3}", 44, 68)
        shell.dune(k, 20, 62.4, 33.6, 73.6, 1.4, (1, 0), seed, z=0.1)
    else:
        k.put("PicnicTable", 18, 67, 0, seed * 17 % 90)
        k.put(("Cactus", "PalmTree1", "PalmTree0")[seed % 3], 34, 70, 0, seed * 31)
    x = 4 if drive[0] > 30 else 58
    k.put(("PalmTree0", "Cactus", "PalmTree3", "PalmTree2")[seed % 4], x, 10, 0, seed * 50)
    k.put("DryBush", 30 + rng.uniform(-3, 3), 12)
    k.put("Agave", door - 6, 16)
    k.put("Litter", b + 3.4 if b < 58 else a - 3.4, 4)


def bath(s, r, wall="N"):
    fit.put(s, r, wall, 3, "Lavatory")
    fit.put(s, r, wall, r.box[2] - r.box[0] - 3.5, "Washstand") if wall in "NS" else None


def ranch(k, c, seed, burnt=False):
    """One floor, long and low, with a carport."""
    skin, roof, wall_ = c
    w, d, h = 46, 32, 12
    f = k.to(2, 22, 0.4)
    s = shell.Shell(f, w, d, (0, h), lambda n, side: "stucco_burnt" if burnt and side != 0 else skin, 0.9, seed)
    live = s.room(1, "Sala", 0, 0, 24, 18, wall_, "carpet_sand", "ceil", (2, 1), "Downlight")
    cook = s.room(1, "Cocina", 24, 0, w, 12.4, "tile_teal", "tile_floor", "ceil", (2, 1), "Downlight", skirt=None)
    way = s.room(1, "Pasillo", 24, 12.4, w, 19, wall_, "carpet_sand", "ceil", (1, 1), "Downlight")
    bed = s.room(1, "Dormitorio", 0, 18, 17, d, "paper_violet", "carpet_teal", "ceil", (1, 1), "Downlight")
    kid = s.room(1, "Cuarto de los niños", 29, 19, w, d, "paper_pink", "carpet_blue", "ceil", (1, 1), "Downlight")
    tub = s.room(1, "Baño", 17, 19, 29, d, "tile_white", "tile_floor", "ceil", (1, 1), "Downlight", skirt=None)
    s.door(1, "x", 0, 18, 5.2, 9, "DoorWood", 60 if seed % 2 else 80, trim="wood_dark")
    s.door(1, "y", 24, 6.4, 6, 9, None)
    s.door(1, "y", 24, 15.4, 4.6, 8.8, None)
    s.door(1, "x", 18, 9, 5, 8.8, "DoorWood", 75)
    s.door(1, "x", 19, 26.2, 4.6, 8.8, "DoorWhite", 75)
    s.door(1, "x", 19, 36, 5, 8.8, "DoorWood", 70)
    s.door(1, "y", w, 7, 5, 9, "DoorGrey", 70)
    st = (1, 2, 3, 0) if not burnt else (2, 2, 2, 2)
    s.window(1, "x", 0, 8, 11, 6.4, 2.6, st[seed % 4], 3, 2, "tower_white")
    s.window(1, "x", 0, 35, 9, 5, 4, st[(seed + 1) % 4], 3, 1, "tower_white")
    s.window(1, "x", d, 8, 7, 5, 3.4, st[(seed + 2) % 4], 2, 1, "tower_white")
    s.window(1, "x", d, 38, 7, 5, 3.4, st[(seed + 3) % 4], 2, 1, "tower_white")
    s.window(1, "y", 0, 9, 6, 5, 3.4, st[(seed + 2) % 4], 2, 1, "tower_white")
    s.build("ceil_dark", 0.1, "tower_white")
    gable(f, 0, w, 0, d, h + 0.5, 6.4, roof, skin, ((0, 1), (0, 2), (1, 2)) if burnt else ((1, seed % 4),) if seed % 3 == 0 else (), 2.2)
    f.box("floor_wood", 11, -5, -0.7, 25, -1, 0)
    for x in (11.6, 24.4):
        f.box("tower_white", x - 0.3, -4.6, 0, x + 0.3, -4, h)
    f.ghost().box("tower_white", 10.6, -5.2, h - 0.5, 25.4, -1, h)
    q = s.inside(live)
    fit.put(s, live, "W", 9, "Television" if seed % 2 else "Bookcase")
    q.put("Couch", 14.6, 7, 0, -90)
    q.put("CoffeeTable", 8, 8, 0, 90)
    q.put("FloorLampOff", 21.6, 15.6)
    fit.loot(s, live, "N", 19, "BunkChest")
    fit.put(s, live, "N", 3, "Painting1", z=6)
    for a, n in ((4, "KitchenSink"), (11, "Oven"), (17, "Fridge")):
        fit.put(s, cook, "N", a, n) if a != 4 else fit.put(s, cook, "S", 11, n)
    s.inside(cook).put("RoundTable", 5, 9)
    fit.put(s, bed, "W", 7.6, "HotelBed0")
    fit.put(s, bed, "E", 10, "Wardrobe")
    fit.loot(s, bed, "S", 14.8, "Locker")
    fit.put(s, tub, "N", 3, "Lavatory")
    fit.put(s, tub, "N", 8.4, "Washstand")
    fit.loot(s, tub, "W", 8, "WallMedkit")
    fit.put(s, kid, "E", 6, "HotelBed2")
    fit.put(s, kid, "W", 6, "Chest")
    fit.loot(s, kid, "N", 6, "WoodenCrate" if seed % 2 else "MilitaryCrate")
    if burnt:
        for x in (8, 38):
            shapes.stain(f.to(x, -1.0), "soot", 0, 9, 9, 6, seed)
        fit.rubble(s, live, seed, 24, "ceil_dark")
        fit.rubble(s, kid, seed + 1, 18, "ceil_dark")
    # The carport
    p = k.to(49.6, 22, 0)
    p.box("slab", -1, 0, -0.3, 11.4, 28, 0.1)
    for y in (1, 27):
        p.box("tower_white", 10.4, y - 0.3, 0, 11, y + 0.3, 10)
    p.ghost().box(roof if roof != "roof_tile" else "roof_sheet", -1, -1, 10, 11.6, 29, 10.6)
    p.collide(-1, -1, 10, 11.6, 29, 10.6)
    p.put(("Car0", "Wagon1", "Car2", "Pickup0")[seed % 4], 5, 12, 0.1, 180 if seed % 2 else 2)
    shell.loot(p, "ToolCart", 6.4, 25.6, 0.1, 0)
    garden(k, seed, (49, 61), seed % 2 == 0, 20)
    return s


def family(k, c, seed, fort=False):
    """Two floors, with a garage at its side."""
    skin, roof, wall_ = c
    w, d, h = 38, 34, 12
    f = k.to(22, 20, 0.4)
    s = shell.Shell(f, w, d, (0, h, 2 * h), lambda n, side: skin, 0.9, seed)
    s.stairwell(0, 11, 1, 2, wall_, "Escalera", False, skin=skin)
    hall = s.room(1, "Entrada", 0, 0, 14, 11, wall_, "floor_wood", "ceil", (1, 1), "Downlight")
    live = s.room(1, "Sala", 14, 0, w, 18, wall_, "floor_wood", "ceil", (2, 1), "Downlight")
    cook = s.room(1, "Cocina", 12, 18, w, d, "tile_white", "tile_floor", "ceil", (2, 1), "Downlight", skirt=None)
    land = s.room(2, "Rellano", 0, 0, 14, 11, wall_, "carpet_sand", "ceil", (1, 1), "Downlight")
    big = s.room(2, "Dormitorio", 14, 0, w, 18, "paper_teal", "carpet_sand", "ceil", (2, 1), "Downlight")
    tub = s.room(2, "Baño", 12, 18, 22, d, "tile_teal", "tile_floor", "ceil", (1, 1), "Downlight", skirt=None)
    kid = s.room(2, "Cuarto de los niños", 22, 18, w, d, "paper_gold", "carpet_blue", "ceil", (1, 1), "Downlight")
    s.door(1, "x", 0, 7, 5.2, 9, "DoorWood", 70, trim="wood_dark")
    s.door(1, "y", 14, 5.6, 5.4, 9, None)
    s.door(1, "x", 11, 6, 5, 8.8, None)
    s.door(1, "x", 18, 27, 6, 9, None)
    s.door(1, "x", d, 32, 5.2, 9, "DoorWhite", 60)
    s.door(1, "y", 0, 7.8, 5, 8.8, "DoorGrey", 60)
    s.door(2, "x", 11, 6, 5, 8.8, None)
    s.door(2, "y", 14, 5.6, 5, 8.8, "DoorWood", 80)
    s.door(2, "x", 18, 18.4, 4.6, 8.8, "DoorWhite", 75)
    s.door(2, "x", 18, 31, 5, 8.8, "DoorWood", 75)
    st = (1, 2, 0, 3) if not fort else (3, 3, 3, 2)
    s.window(1, "x", 0, 26, 12, 6.6, 2.4, st[seed % 4], 3, 2, "tower_white")
    s.window(1, "x", d, 20, 8, 4.6, 4.2, st[(seed + 1) % 4], 3, 1, "tower_white")
    s.window(1, "y", w, 9, 7, 6, 3, st[(seed + 2) % 4], 2, 2, "tower_white")
    s.window(2, "x", 0, 6.6, 5, 6, 3, st[(seed + 3) % 4], 2, 2, "tower_white")
    s.window(2, "x", 0, 26, 9, 6, 3, st[(seed + 1) % 4], 3, 2, "tower_white")
    s.window(2, "x", d, 30, 7, 6, 3, st[(seed + 2) % 4], 2, 2, "tower_white")
    s.window(2, "y", w, 9, 7, 6, 3, st[seed % 4], 2, 2, "tower_white")
    s.build("ceil_dark", 0.1, "tower_white")
    gable(f, 0, w, 0, d, 2 * h + 0.5, 9, roof, skin, ((1, 2),) if seed % 2 else (), 2)
    f.box("brick_old", w - 5, d + 0.9, -0.5, w - 1, d + 3.4, 2 * h + 12)
    f.ghost().box("limestone_old", w - 5.4, d + 0.7, 2 * h + 12, w - 0.6, d + 3.8, 2 * h + 12.8)
    f.box("slab", 1, -4, -0.7, 13, -0.9, 0)
    f.ghost().box(roof, 0.4, -5, 10.4, 13.6, -0.9, 11.2)
    for x in (1.4, 12.6):
        f.box("tower_white", x - 0.35, -4.4, 0, x + 0.35, -3.7, 10.4)
    q = s.inside(hall)
    q.put("HatStand", 11, 2.6)
    q = s.inside(live)
    fit.put(s, live, "E", 14.2, "Television")
    q.put("Couch", 11, 8, 0, 90)
    q.put("CoffeeTable", 15, 8, 0, 90)
    q.put("ArmSeat", 19, 3.4, 0, 180)
    fit.put(s, live, "N", 4, "Bookcase")
    fit.loot(s, live, "S", 3.2, "MilitaryCrate" if fort else "FilingCabinet")
    for a, n in ((9.6, "KitchenSink"), (2.9, "Fridge")):
        fit.put(s, cook, "N", a, n)
    fit.put(s, cook, "E", 4, "Oven")
    s.inside(cook).put("RoundTable", 6, 5)
    s.inside(cook).put("DinerChair", 6, 8, 0, 0)
    fit.loot(s, cook, "E", 12.6, "ToolCart")
    fit.put(s, big, "E", 9, "HotelBed1")
    fit.put(s, big, "E", 14, "Nightstand")
    fit.put(s, big, "S", 21, "Wardrobe")
    fit.loot(s, big, "W", 14.6, "Locker")
    fit.put(s, tub, "N", 2.8, "Lavatory")
    fit.put(s, tub, "N", 7, "Washstand")
    fit.loot(s, tub, "W", 6, "WallMedkit")
    fit.put(s, kid, "E", 11, "HotelBed2")
    fit.put(s, kid, "W", 9, "PlushShelf")
    fit.loot(s, kid, "N", 5, "BunkChest")
    # Garage
    g = k.to(2, 24, 0.05)
    g.box("slab", 0, 0, -0.4, 19, 28, 0.05)
    g.wall(skin, (0, 0.4), (19, 0.4), 0, 12, 0.8, [(2, 17, 0, 9.6)])
    g.wall(skin, (0.4, 0.8), (0.4, 28), 0, 12, 0.8)
    g.wall(skin, (0.8, 27.6), (19.1, 27.6), 0, 12, 0.8, [(12, 16.6, 0, 9)])
    g.box("roof_tar", -0.6, -0.6, 12, 19.1, 28.6, 12.7)
    shell.shutdown(g.to(9.5, 0.4), 15, 9.6, np.random.default_rng(seed))
    g.put(("Car3", "Car1", "Wagon0")[seed % 3], 9.6, 13, 0.05, 0 if seed % 2 else 180)
    g.to(6.3, 27.2, 0.05).put("Workbench", 0, -2.8)
    if fort:  # Someone held out here
        for x, y, yaw in ((16, 6, 0), (28, 8, 14), (40, 6, -8)):
            k.put("Sandbags", x, y, 0, yaw)
        k.put("Barrier", 50, 7.6, 0, 6)
        shell.loot(k, "AmmoBox", 28, 11, 0, 30)
    garden(k, seed, (4, 19), seed % 2 == 1, 29)
    return s


def modern(k, c, seed):
    """Low and flat, of glass and stone, with stairs to a terrace on its roof."""
    skin, roof, wall_ = c
    w, d, h = 48, 36, 13
    f = k.to(12, 22, 0.4)
    s = shell.Shell(f, w, d, (0, h), lambda n, side: skin if side != 0 else "limestone", 0.9, seed)
    s.stairwell(w - 12, d - 23, 1, 1, wall_, "Escalera", True, skin=skin)
    live = s.room(1, "Sala", 0, 0, 30, 20, wall_, "terrazzo_cream", "ceil", (2, 2), "Downlight", skirt=None)
    cook = s.room(1, "Cocina", 30, 0, w, 13, "tile_teal", "terrazzo_cream", "ceil", (2, 1), "Downlight", skirt=None)
    bed = s.room(1, "Dormitorio", 0, 20, 21, d, "paper_wine", "carpet_wine", "ceil", (1, 1), "Downlight")
    tub = s.room(1, "Baño", 21, 20, 36, d, "tile_blue", "tile_white", "ceil", (1, 1), "Downlight", skirt=None)
    s.rooms.append(shell.Room(1, "Paso", 30, 13, 36, 20, wall_, "terrazzo_cream", "ceil", (0, 0), skirt=None))
    s.door(1, "x", 0, 24, 6, 9.6, "DoorWood", 75, trim="gold_old")
    s.door(1, "y", 30, 6.4, 7, 9.4, None)
    s.door(1, "x", 13, 42, 5, 8.8, "DoorGrey", 75)
    s.door(1, "x", 20, 9, 5, 8.8, "DoorWood", 75)
    s.door(1, "x", 20, 25.6, 5, 8.8, "DoorWood", 75)
    s.door(1, "y", 30, 16.6, 4.6, 8.8, None)
    s.window(1, "x", 0, 10, 16, 9, 1, 1, 4, 1, "chrome_old")
    s.window(1, "x", 0, 39, 12, 5, 4, 2, 4, 1, "chrome_old")
    s.window(1, "x", d, 10, 12, 8, 1.4, 2, 3, 1, "chrome_old")
    s.window(1, "y", 0, 10, 12, 9, 1, 0, 3, 1, "chrome_old")
    s.build("roof_tar", 2.4, "limestone")
    f.ghost().box("limestone", -3, -6, h - 0.6, w + 3, -0.9, h + 0.5)
    f.collide(-3, -6, h - 0.6, w + 3, -0.9, h + 0.5)
    for x in (-2, 17, w + 2):
        f.box("chrome_old", x - 0.3, -5.4, -0.4, x + 0.3, -4.8, h - 0.6)
    q = s.inside(live)
    q.put("LobbySofa", 9, 9.6)
    q.put("GrandPiano", 23, 9, 0, 30)
    fit.put(s, live, "N", 17, "Jukebox")
    fit.loot(s, live, "N", 3, "FilingCabinet")
    q.put("PotPalm", 3.6, 3.4)
    fit.put(s, cook, "E", 6, "Fridge")
    fit.put(s, cook, "S", 6, "SteelCounter")
    q = s.inside(cook)
    q.put("Counter", 6, 10.6)
    fit.put(s, bed, "W", 8, "HotelBed0")
    fit.put(s, bed, "E", 9, "Wardrobe")
    fit.loot(s, bed, "S", 16.4, "WeaponCabinet")
    fit.put(s, tub, "N", 5, "Bathtub")
    fit.put(s, tub, "E", 5, "Washstand")
    fit.put(s, tub, "N", 11, "Lavatory")
    fit.loot(s, tub, "W", 10, "WallMedkit")
    t = f.to(0, 0, h)
    t.put("Parasol1", 14, 14)
    t.put("PoolChair", 18, 18, 0, 20)
    t.put("PoolChair", 10, 18, 0, -10)
    shell.loot(t, "MilitaryCrate", 26, 8, 0, 15)
    t.put("Sandbags", 26, 3)
    k.put("Car4", 4.6, 12, 0.06, 6)
    garden(k, seed, (0.6, 10), True, 36)
    return s


HOUSES = (  # Which one, its colours, its seed and more
    (ranch, ("stucco_yellow", "roof_tile", "paper_cream"), 2, {}), (family, ("stucco_pink", "roof_tile", "paper_cream"), 5, {}), (modern, ("tower_mint", "roof_tar", "paper_white"), 8, {}),
    (family, ("stucco_teal", "roof_sheet", "paper_gold"), 4, {"fort": True}), (ranch, ("tower_white", "roof_tile", "paper_pink"), 3, {"burnt": True}), (family, ("stucco_yellow", "roof_tile", "paper_teal"), 6, {}))


def build(k):
    x, y, w, d = P.LOTS["homes"]
    top, low = y + d, P.SAGE + 17  # The two rows look to their own street
    out = []
    for i, (make, c, seed, more) in enumerate(HOUSES):
        r = k.of(f"Casa {i + 1} de Mesquite Lane")
        if i < 3:
            q = r.to(x + w - 0.5 - i * 62.5, top, -0.02, 180)
        else:
            q = r.to(x + 0.5 + (i - 3) * 62.5, low, -0.02)
        out.append(make(q, c, seed, **more))
    return tuple(out)
