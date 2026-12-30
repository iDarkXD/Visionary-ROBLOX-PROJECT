"""The Dusty Comet Motel: three wings of two floors around a court with an empty pool, its reception, and its comet of tubes at the road."""

import math

import numpy as np

import fit
import neon as N
import parts
import plan as P
import shell

DEEP, OUT = 30, 9  # Of the rooms, and of the gallery in front of them.
POOL = (72, 98, 118, 124)  # In the frame of the lot.
WATER = -9


def bed_room(s, n, x, w, seed, shut):
    """A room with its door and its window to the gallery. It is open, ajar, or nailed up."""
    door, win = x + 8.4, x + w - 7.6
    if shut:
        s.window(n, "x", 0, win, 9, 6.4, 3, 4, 2, 1, "p_teal")
        f = s.at(n, door, -s.t)
        f.put("DoorWood", -2.4, -0.15)
        parts.frame(f, 5.4, 9, 0.4, "p_teal", t=0.35)
        rng = np.random.default_rng(seed)
        shell.boards(f.ghost(), 5.4, 9, rng, -0.8)
        return
    r = s.room(n, f"Habitación {n}{seed % 100:02d}", x, 0, x + w, DEEP, ("paper_teal", "paper_pink", "paper_cream", "paper_gold")[seed % 4], ("carpet_sand", "carpet_wine", "carpet_teal")[seed % 3], "ceil", (1, 1), "Downlight")
    s.door(n, "x", 0, door, 5.4, 9, "DoorWood", (80, 35, 88, 60)[seed % 4], trim="p_teal")
    s.window(n, "x", 0, win, 9, 6.4, 3, (1, 0, 2, 3, 1)[seed % 5], 2, 1, "p_teal")
    r.guest = seed


def wing(k, w, rooms, seed, skip=()):
    """rooms: (floor, x, wide) of each one. Its front is to -y, with the gallery."""
    s = shell.Shell(k, w, DEEP, (0, 14, 28), "stucco_teal", 1.0, seed)
    for i, (n, x, wide) in enumerate(rooms):
        bed_room(s, n, x, wide, seed + i, i in skip)
    return s


def finish(s, w, rails, posts=26):
    s.build("roof_tar", 1.6)
    k = s.k
    for r in s.rooms:
        if hasattr(r, "guest"):
            x0, y0, x1, y1 = r.box
            fit.guest(s, k.to(x1, y1, s.level(r.n) + 0.06, 180), x1 - x0, y1 - y0, r.guest, view=False)
            k.text("p_white", r.name[-3:], x0 + 13.4, -1.02, s.level(r.n) + 6.4, 1.1, font="COOPER")
    k.box("sidewalk", 0, -OUT, -0.6, w, -1.0, 0)
    k.box("core", 0, -OUT, 13.0, w, -1.0, 14)
    k.box("stucco_yellow", 0, -OUT - 0.5, 12.8, w, -OUT, 14.2, solid=False)
    k.box("enamel_cream", 0, -OUT - 1.5, 27.2, w, -1.0, 28)
    k.box("enamel_teal", 0, -OUT - 1.8, 26.8, w, -OUT - 1.5, 28.6, solid=False)
    n = max(1, round(w / posts))
    for i in range(n + 1):
        x = min(max(w * i / n, 0.5), w - 0.5)
        k.box("p_teal", x - 0.4, -OUT + 0.1, 0, x + 0.4, -OUT + 0.9, 27.2)
    for a, b in rails:
        parts.rail(k, [(a, -OUT + 0.5), (b, -OUT + 0.5)], 14, 3.6, "p_teal", 3, 6.5, 0.13)
    for i in range(int(w / 13)):
        for z in (13.0, 27.2):
            if (i * 7 + int(z)) % 3 == 0:
                k.put("Globe" if (i + int(z)) % 4 == 0 else "GlobeOff", 6 + i * 13, -5, z)
    N.tube(k.to(0, -OUT - 1.9), "pink", [(0, 26.6), (w * 0.62, 26.6)], 0.16)
    N.tube(k.to(0, -OUT - 1.9), "pink", [(w * 0.64, 26.6), (w, 26.6)], 0.16, False)


def outer_stairs(k, x):
    """Up from the back to the gallery, along the end of a wing."""
    f = k.to(x, 21, 0, 180)
    parts.stairs(f, 5.6, 14, 22, "core", rail_mat="p_teal")
    a, b = (x - 3, x + 4) if x < 0 else (x - 4, x + 3)
    k.box("core", a, -OUT, 13.0, b, -1, 14)
    e = a if x < 0 else b
    parts.rail(k, [(b if x < 0 else a, -OUT + 0.5), (e, -OUT + 0.5), (e, -1)], 14, 3.6, "p_teal", 3, 6.5, 0.13)
    k.box("p_teal", e - 0.4, -OUT + 0.1, -0.6, e + 0.4, -OUT + 0.9, 13)
    parts.rail(k, [((a if x > 0 else b), -1.2), (a if x > 0 else b, -1.0)], 14, 3.6, "p_teal", 3)


def pool(k):
    x0, y0, x1, y1 = POOL
    g = k.ghost()
    mid = x0 + 18
    # Floor: shallow at the west, deep at the east. The stairs are in the shallow end.
    k.box("tile_pool", x0, y0, WATER - 1, mid, y1, -4.4)
    shell.slope(k.to(0, 0, 0, -90), "tile_pool", -y1, -y0, mid, -4.4, x1, WATER, 1.0)
    for a, b in (((x0 - 0.5, y0), (x0 - 0.5, y1)), ((x1 + 0.5, y1), (x1 + 0.5, y0)), ((x1 + 1, y0 - 0.5), (x0 - 1, y0 - 0.5)), ((x0 - 1, y1 + 0.5), (x1 + 1, y1 + 0.5))):
        k.wall("tile_pool", a, b, WATER - 1, -0.6, 1)
    for a, b, c, d in ((x0 - 2, y0 - 2, x1 + 2, y0), (x0 - 2, y1, x1 + 2, y1 + 2), (x0 - 2, y0, x0, y1), (x1, y0, x1 + 2, y1)):
        g.box("marble_white", a, b, -0.7, c, d, -0.25)
    for i in range(4):
        k.box("tile_teal", x0 + i * 2, y0 + 6, -4.6, x0 + (i + 1) * 2, y1 - 6, -0.6 - (i + 1) * 0.95)
    parts.ladder(k, x1 - 0.6, y0 + 3, WATER, 1.5, -90)
    b = k.to(x1 + 6, (y0 + y1) / 2, -0.6, 90)
    b.box("p_white", -1.4, -3, 0, 1.4, 3, 2.2)
    b.box("p_teal", -1.2, -3, 2.2, 1.2, 9, 2.5)
    shell.dune(k, x1 - 20, y0 + 6, x1 - 0.4, y1 - 0.4, 3.4, (0.8, 0.6), 21, z=WATER + 0.1)
    a = math.atan2(-4.4 - WATER, x1 - mid)
    lean = np.eye(4)
    lean[0, 0] = lean[2, 2] = math.cos(a)
    lean[0, 2], lean[2, 0] = math.sin(a), -math.sin(a)
    k.to(x0 + 30, y0 + 13, -4.4 - math.tan(a) * 12 + 0.05).tilt(lean).put("Wagon1", 0, 0, 0, 78)  # It did not brake in time.
    shell.loot(k, "MilitaryCrate", x0 + 12, y1 - 5, -4.4, 20)
    for i, (x, y, a) in enumerate(((x0 + 4, y1 + 7, 0), (x0 + 11, y1 + 7, 5), (x0 + 24, y1 + 7, -6), (x0 + 6, y0 - 8, 180), (x0 + 34, y0 - 8, 170), (x1 + 8, y0 - 4, 90))):
        k.put("PoolChair", x, y, -0.6, a)
    for x, y, n in ((x0 + 18, y1 + 8, 0), (x0 + 14, y0 - 9, 1), (x1 - 2, y1 + 9, 2)):
        k.put(f"Parasol{n}", x, y, -0.6)


def sign(k):
    """At the road: a comet that falls on the name, over two posts."""
    for x in (-9, 9):
        k.box("enamel_teal", x - 0.8, -0.8, -0.6, x + 0.8, 0.8, 44)
    k.ghost().box("enamel_blue", -17, -1.3, 17, 17, 1.3, 34, 0.5)
    k.collide(-17, -1.3, 17, 17, 1.3, 34)
    for yaw in (0, 180):
        f = k.to(0, 0, 0, yaw).to(0, -1.4)
        N.letters(f, "DUSTY", -3, 27.4, 5.4, "amber", "MAGNETO", 0.8, 3 + yaw, y=-0.05)
        N.letters(f, "COMET", 3, 21.4, 5.4, "amber", "MAGNETO", 0.8, 6 + yaw, y=-0.05)
        N.letters(f, "MOTEL", 0, 17.7, 2.8, "pink", "BAUHAUS", 0.8, 9 + yaw, y=-0.05)
        N.bulbs(f, N.rect(33, 16.2, 0, 17.4), 1.9, 0.26, yaw)
        e = 1 if yaw == 0 else -1
        N.tube(f, "white", N.star(-11 * e, 41, 5.6), 0.24, True, True, 1.4, True)
        N.tube(f, "amber", N.star(-11 * e, 41, 3.4), 0.2, True, True, 1.4, True)
        for i in range(5):
            N.tube(f, ("cyan", "violet", "pink")[i % 3], [((-6 + i * 0.7) * e, 42.6 - i * 1.3 + 2), ((16 - i * 1.6) * e, 51 - i * 2.6)], 0.2, i != 2, False, 1.4, True)
        f.to(0, 0, 9).ghost().box("enamel_red", -8, -0.2, 0, 8, 1.2, 5.4)
        N.letters(f.to(0, -0.2, 9), "NO", -4.4, 1.2, 3, "red", "BAUHAUS", 0, 1)
        N.letters(f.to(0, -0.2, 9), "VACANCY", 2.2, 1.4, 2.5, "red", "BAUHAUS", 1, 2)
    for x in (-9, 9):
        k.ghost().beam("steel_dark", (x, 0, 43), (x, 0, 50 if x > 0 else 44), 0.4)
    k.ghost().beam("steel_dark", (-9, 0, 11.7), (9, 0, 11.7), 0.5)
    k.collide(-8, -1.2, 9, 8, 1.2, 14.4)
    k.ghost().box("enamel_blue", -10, -0.5, 36, 14, 0.5, 38)
    k.ghost().beam("steel_dark", (-9, 0, 40), (13, 0, 50), 0.6)
    k.ghost().beam("steel_dark", (9, 0, 36), (9, 0, 49), 0.6)


def build(k):
    x, y, w, d = P.LOTS["motel"]
    k = k.of("Dusty Comet Motel").to(x + 1, y, P.KERB)
    a, b = 42, 148
    # West wing: reception and the flat of who kept it, and five rooms on each floor.
    west = wing(k.to(32, 12, 0, 90), 178, [(n, 48 + 26 * i, 26) for n in (1, 2) for i in range(5)], 100, (1, 3, 5, 9))
    desk = west.room(1, "Recepción", 0, 0, 30, DEEP, "panel_wood", "terrazzo_cream", "ceil", (2, 2), "Globe", clear=12)
    back = west.room(1, "Oficina del motel", 30, 0, 48, DEEP, "paper_cream", "lino", "ceil", (1, 2), "Downlight")
    flat = west.room(2, "Casa del encargado", 0, 0, 48, DEEP, "paper_cream", "floor_wood", "ceil", (2, 2), "Globe", clear=12)
    west.door(1, "x", 0, 15, 8, 9.4, "DoorWhite", 80, True, trim="p_teal")
    west.door(1, "y", 30, 22, 5.4, 9, "DoorWood", 70)
    west.window(1, "x", 0, 5, 7, 6.4, 3, 1, 1, 1, "p_teal")
    west.window(1, "x", 0, 25, 7, 6.4, 3, 2, 1, 1, "p_teal")
    west.window(1, "x", 0, 39, 9, 6.4, 3, 3, 2, 1, "p_teal")
    west.window(1, "y", 0, 11, 10, 6.4, 3, 1, 2, 1, "p_teal")
    west.door(2, "x", 0, 9, 5.4, 9, "DoorWood", 75, trim="p_teal")
    west.window(2, "x", 0, 22, 9, 6.4, 3, 1, 2, 1, "p_teal")
    west.window(2, "x", 0, 39, 9, 6.4, 3, 2, 2, 1, "p_teal")
    finish(west, 178, ((0, 151), (160.5, 178)))
    k.wall("p_teal", (23, 190.2), (41, 190.2), 14, 17.6, 0.4)
    outer_stairs(k.to(32, 12, 0, 90), -4)
    c = west.inside(desk)
    for i in range(3):
        c.put("Counter", 8 + i * 5, 19.6)
    c.put("TillDesk", 16, 19, 3.75)
    fit.put(west, desk, "N", 15, "Bookcase")
    fit.put(west, desk, "W", 9, "Couch")
    fit.put(west, desk, "E", 6, "PostcardRack", off=1.2)
    fit.put(west, desk, "W", 25, "PotPalm", off=2)
    fit.loot(west, desk, "E", 11.5, "VendingMachine")
    fit.office(west, back, "N", 5)
    fit.loot(west, back, "E", 8, "WeaponCabinet")
    fit.loot(west, back, "W", 8, "Locker")
    fit.put(west, flat, "N", 6, "KitchenSink")
    fit.put(west, flat, "N", 13, "Oven")
    fit.put(west, flat, "N", 19, "Fridge")
    fit.put(west, flat, "E", 15, "HotelBed1")
    fit.put(west, flat, "E", 22, "BedsideTable")
    fit.put(west, flat, "N", 40, "Wardrobe")
    west.inside(flat).put("RoundTable", 11, 17)
    for i in range(3):
        west.inside(flat).to(11, 17, 0, i * 125).put("DinerChair", 0, 2.8)
    west.inside(flat).put("Couch", 27, 13, 0, 180)
    fit.put(west, flat, "N", 28, "Television")
    fit.loot(west, flat, "W", 15, "BunkChest")
    # East wing: six on each floor, and the laundry with the ice.
    east = wing(k.to(158, 190, 0, -90), 178, [(n, 26 * i, 26) for n in (1, 2) for i in range(6)], 200, (0, 4, 7, 8))
    wash = east.room(1, "Lavandería", 156, 0, 178, DEEP, "tile_white", "tile_floor", "ceil", (1, 2), "Downlight", skirt=None)
    linen = east.room(2, "Mantenimiento", 156, 0, 178, DEEP, "block", "epoxy_dark", "ceil", (1, 2), "Downlight")
    for n in (1, 2):
        east.door(n, "x", 0, 167, 5.4, 9, "DoorGrey", 70, trim="p_teal")
    finish(east, 178, ((0, 18), (27, 178)))
    k.wall("p_teal", (149, 190.2), (167, 190.2), 14, 17.6, 0.4)
    outer_stairs(k.to(158, 190, 0, -90), 182)
    import shops

    for i in range(4):
        shops.machine(east.side(wash, "N", 3.6 + i * 5), i)
    fit.put(east, wash, "W", 12, "SupplyRack")
    fit.put(east, wash, "E", 8, "IceBox")
    fit.loot(east, wash, "E", 20, "VendingMachine")
    fit.put(east, linen, "N", 11, "SupplyRack")
    fit.put(east, linen, "W", 10, "Workbench", off=1.8)
    fit.loot(east, linen, "E", 10, "ToolCart")
    fit.loot(east, linen, "E", 20, "WoodenCrate")
    # North wing: four on each floor.
    north = wing(k.to(a, 172), b - a, [(n, 26.5 * i, 26.5) for n in (1, 2) for i in range(4)], 300, (2, 5))
    finish(north, b - a, ((-1, b - a + 1),), 26.5)
    k.box("core", 40.9, 163, 13, 42, 171, 14)
    k.box("core", 148, 163, 13, 149.1, 171, 14)
    for x0, x1 in ((40.9, 42), (148, 149.1)):  # The passages of the corners: the gallery ends in a rail.
        parts.rail(k, [(x0 if x0 < 90 else x1, 171), (x0 if x0 < 90 else x1, 172)], 14, 3.6, "p_teal")
    k.put("IceBox", 36.5, 186, 0, 0)
    shell.loot(k, "VendingMachine", 153.5, 186.6, 0, 0)
    # The court
    parts.plate(k, "road", 41, 0, 149, 92, -1.0, -0.6)
    hx0, hy0, hx1, hy1 = POOL
    parts.plate(k, "sidewalk_red", 41, 92, 149, 163, -1.0, -0.55, [(hx0 - 1, hy0 - 1, hx1 + 1, hy1 + 1)])
    for i in range(6):
        for q, e in ((41.5, 1), (148.5, -1)):
            parts.line(k, "paint_old", (q, 10 + i * 13), (q + e * 18, 10 + i * 13), 0.5, -0.57)
    for i, (px, py, yaw, n) in enumerate(((51, 29.5, 88, "Car0"), (51.5, 56, 94, "Pickup0"), (139, 16.4, -92, "Wagon0"), (138.5, 68.6, -86, "Car3"), (96, 60, 24, "Car4"))):
        k.put(n, px, py, -0.6, yaw)
    pool(k)
    for px, py, n in ((56, 140, 0), (134, 142, 1), (64, 86, 2), (126, 87, 3)):
        k.block("sidewalk", px, py, -0.6, 5, 5, 0.9)
        k.put(f"PalmTree{n}", px, py, 0)
    k.put("PicnicTable", 60, 128, -0.6, 12)
    k.put("Trashbags", 45, 158, -0.6)
    sign(k.to(26, -2))
    k.put("Dumpster", 14, 195, -0.6, 180)
    return west, east, north


HOLE = POOL
