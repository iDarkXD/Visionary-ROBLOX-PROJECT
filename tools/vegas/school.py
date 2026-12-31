"""Mesquite School: two floors of classrooms around a corridor, a gym, a yard with games and its yellow bus. Frame: 188 by 163, front to the north."""

import math

import numpy as np

import clinic
import crown
import fit
import homes
import kit
import neon as N
import parts
import plan as P
import shapes
import shell


def library(store):
    if "Pupil" in store.props:
        return
    p = kit.prop(store, "Pupil").ghost()  # A desk with its chair; one sits looking to +y
    p.box("ply", -1.5, -0.2, 2.7, 1.5, 1.6, 2.9)
    p.box("steel_grey", -1.4, 0, 2.2, 1.4, 1.5, 2.3)
    for x in (-1.3, 1.3):
        for y in (0, 1.4):
            p.rod("steel_dark", (x, y, 0), (x, y, 2.7), 0.08, sides=5)
    p.box("p_teal", -0.9, -2.4, 1.6, 0.9, -0.8, 1.75)
    p.box("p_teal", -0.9, -2.5, 2.6, 0.9, -2.35, 4)
    for x in (-0.8, 0.8):
        p.rod("steel_dark", (x, -2.4, 0), (x, -2.4, 3.6), 0.08, sides=5)
        p.rod("steel_dark", (x, -0.9, 0), (x, -0.9, 1.6), 0.08, sides=5)
    p.collide(-1.5, -2.5, 0, 1.5, 1.6, 2.9)
    p = kit.prop(store, "Board").ghost()  # Green, with what the last class left written
    p.box("wood_dark", -6.3, -0.3, 2.8, 6.3, 0, 8.2)
    p.box("enamel_teal", -6, -0.36, 3.1, 6, -0.3, 7.9)
    p.box("wood_dark", -6, -0.7, 2.7, 6, -0.3, 2.85)
    for z, a, b in ((6.9, -5, 1), (6.1, -5, 3.4), (5.3, -5, -1)):
        p.box("enamel_cream", a, -0.4, z, b, -0.36, z + 0.1)
    p = kit.prop(store, "Hoop").ghost()  # On a wall or on a post; the ring looks to -y
    p.box("enamel_cream", -3, -0.3, 9, 3, 0, 13)
    p.box("p_red", -1, -0.36, 9.8, 1, -0.3, 11.2)
    p.lathe("p_red", 0, -1.7, [(1.05, 9.7), (1.2, 9.7), (1.2, 9.85), (1.05, 9.85), (1.05, 9.7)], 14)
    p.box("p_red", -0.3, -0.7, 9.65, 0.3, -0.3, 9.85)


def pupils(s, r, seed, rows=3, cols=3):
    """The desks of a class, some of them moved or fallen; its board is in the west."""
    rng = np.random.default_rng(seed)
    q = s.inside(r)
    for i in range(cols):
        for j in range(rows):
            if rng.random() < 0.16:
                continue
            q.put("Pupil", 10 + i * 5, 5 + j * 5.2, 0, 90 + rng.uniform(-14, 14))
    fit.put(s, r, "W", 11.6, "Board")
    q.put("OfficeDesk", 4.6, 16.6, 0, -90) if seed % 2 else None


def main(k):
    w, d = 122, 57
    s = shell.Shell(k, w, d, (0, 14, 28), lambda n, side: "brick_old", 1.0, 161)
    s.stairwell(55, 34, 1, 2, "plaster_green", "Escalera", True, skin="brick_old")
    out = []
    for n in (1, 2):
        s.room(n, "Pasillo", 0, 24, w, 34, "plaster_green", "lino", "ceil", (7, 1), "Downlight", dado="tile_teal")
        s.door(n, "x", 34, 61, 6, 9.4, None)
    F = ("lino", "ceil", (2, 2), "Downlight")
    A = s.room(1, "Aula 1", 0, 0, 32, 24, "paper_cream", *F)
    boss = s.room(1, "Dirección", 32, 0, 52, 24, "paper_gold", "carpet_teal", "ceil", (1, 1), "Downlight", dado="panel_wood")
    hall = s.room(1, "Vestíbulo", 52, 0, 70, 24, "plaster_green", "terrazzo_cream", "ceil", (1, 2), "Downlight")
    nurse = s.room(1, "Sala de profesores", 70, 0, 90, 24, "paper_cream", "lino", "ceil", (1, 1), "Downlight")
    B = s.room(1, "Aula 2", 90, 0, w, 24, "paper_teal", *F)
    eat = s.room(1, "Comedor", 0, 34, 40, d, "tile_white", "tile_floor", "ceil", (3, 1), "Downlight", skirt=None)
    wc = s.room(1, "Aseos", 40, 34, 55, d, "tile_blue", "tile_floor", "ceil", (1, 1), "Downlight", skirt=None)
    art = s.room(1, "Taller de arte", 67, 34, 95, d, "paper_pink", *F)
    C = s.room(1, "Laboratorio de ciencias", 95, 34, w, d, "tile_teal", "tile_floor", "ceil", (2, 1), "Downlight", skirt=None)
    D = s.room(2, "Aula 3", 0, 0, 32, 24, "paper_teal", *F)
    E = s.room(2, "Aula 4", 32, 0, 62, 24, "paper_cream", *F)
    G = s.room(2, "Aula 5", 62, 0, 92, 24, "paper_gold", *F)
    H = s.room(2, "Aula 6", 92, 0, w, 24, "paper_cream", *F)
    books = s.room(2, "Biblioteca", 0, 34, 55, d, "paper_cream", "carpet_teal", "ceil", (4, 1), "Downlight", dado="panel_wood")
    pc = s.room(2, "Sala de computación", 67, 34, 95, d, "paper_white", *F)
    store = s.room(2, "Depósito", 95, 34, w, d, "plaster_worn", "floor_wood", "ceil_dark", (1, 1), "Downlight")
    s.door(1, "x", 0, 61, 10, 10.4, None, trim="limestone")
    s.door(1, "x", 24, 61, 10, 10, None)
    for n, line, at, leaf in ((1, 24, 26, "DoorWood"), (1, 24, 42, "DoorWood"), (1, 24, 80, "DoorWood"), (1, 24, 96, "DoorWood"), (1, 34, 34, "DoorWhite"), (1, 34, 47, "DoorWhite"), (1, 34, 81, "DoorWood"), (1, 34, 101, "DoorGrey"), (2, 24, 26, "DoorWood"), (2, 24, 56, "DoorWood"), (2, 24, 86, "DoorWood"), (2, 24, 116, "DoorWood"), (2, 34, 28, "DoorWood"), (2, 34, 90, "DoorWood"), (2, 34, 101, "DoorGrey")):
        s.door(n, "x", line, at, 5.4, 9, leaf, 60 + at % 25)
    s.door(1, "y", w, 29, 7, 9.6, None)
    s.door(1, "y", 0, 29, 6, 9.4, "DoorGrey", 65)
    s.door(1, "x", d, 6, 5.4, 9, "DoorGrey", 65)
    for n in (1, 2):
        for i, c in enumerate((9, 23, 42, 80, 99, 113) if n == 1 else (9, 23, 40, 54, 70, 84, 99, 113)):
            s.window(n, "x", 0, c, 10, 7, 3, (0, 2, 3, 1, 2, 0, 2, 3)[(i + n) % 8], 3, 2, "tower_white")
        for i, c in enumerate((22, 81, 109)):
            s.window(n, "x", d, c, 12, 6, 3.6, (2, 1, 3)[(i + n) % 3], 4, 1, "tower_white")
    s.build("roof_tar", 2.6, "limestone")
    for r, seed in ((A, 1), (B, 2), (D, 3), (E, 4), (G, 5), (H, 6)):
        pupils(s, r, seed)
    for r, n in ((A, "BunkChest"), (B, "WoodenCrate"), (D, "FilingCabinet"), (E, "MilitaryCrate"), (H, "WoodenCrate")):
        fit.loot(s, r, "E", 5, n)
    fit.rubble(s, G, 5, 28, "ceil")
    fit.loot(s, G, "E", 5, "BunkChest")
    s.inside(boss).put("ChiefDesk", 10, 8)
    s.inside(boss).put("Chair", 10, 4.4, 0, 180)
    fit.put(s, boss, "E", 8, "Bookcase")
    fit.loot(s, boss, "W", 6, "WeaponCabinet")
    fit.loot(s, boss, "W", 13, "FilingCabinet")
    fit.put(s, hall, "W", 13, "LockerBank")
    fit.put(s, hall, "E", 13, "LockerBankOpen0")
    fit.put(s, nurse, "E", 9, "Couch")
    s.inside(nurse).put("RoundTable", 8, 10)
    s.inside(nurse).put("DinerChair", 8, 13)
    fit.put(s, nurse, "W", 17, "Fridge")
    fit.loot(s, nurse, "W", 5, "WallMedkit")
    fit.loot(s, nurse, "E", 19, "Locker")
    for r in [q for q in s.rooms if q.name == "Pasillo"]:
        for i, a in enumerate((10, 70 if r.n == 1 else 74, 106)):
            fit.put(s, r, "S", a, ("LockerBank", "LockerBankOpen1", "LockerBankOpen0")[i])
    q = s.inside(eat)
    for x in (10, 20, 30):
        for y in (6, 13):
            if (x, y) != (30, 6):
                q.put("PicnicTable", x, y, 0, 90 if x != 20 else 78)
    q.put("ServingLine", 26, 20, 0, 0)
    fit.loot(s, eat, "E", 17, "VendingMachine")
    fit.restroom(s, wc, "N", 2.6, 2, "W", 8)
    q = s.inside(art)
    for x in (8, 19):
        q.put("BarrackTable", x, 11)
        q.put("DinerChair", x, 6.6, 0, 180)
    fit.put(s, art, "E", 10, "WallShelf", z=2.4)
    fit.put(s, art, "W", 14, "WallShelf", z=2.4)
    fit.loot(s, art, "E", 19, "ToolCart")
    q = s.inside(C)
    for x in (9, 19):
        for y in (9, 16):
            q.put("SteelCounter", x, y)
    fit.loot(s, C, "E", 5, "WallMedkit")
    fit.loot(s, C, "W", 14, "Locker")
    q = s.inside(books)
    for x in (10, 18, 40, 48):
        for y in (8, 14.4):
            for e in (90, 270):
                q.put("Bookcase", x, y, 0, e)
    q.put("RoundTable", 25, 13)
    q.put("DinerChair", 25, 16)
    q.put("ArmSeat", 32, 12, 0, 60)
    fit.put(s, books, "N", 7, "Bookcase")
    fit.loot(s, books, "N", 14, "MilitaryCrate")
    fit.loot(s, books, "E", 9, "FilingCabinet")
    q = s.inside(pc)
    for i, x in enumerate((6, 14, 22)):
        fit.put(s, pc, "N", x, "OfficeDesk", off=2.4)
    fit.put(s, pc, "W", 9, "ServerRack")
    fit.loot(s, pc, "E", 14, "Locker")
    fit.put(s, store, "E", 9, "SupplyRack")
    fit.put(s, store, "N", 6, "CostumeRail", off=2)
    fit.loot(s, store, "N", 14, "WoodenCrate")
    fit.loot(s, store, "W", 12, "ToolCart")
    # The front: steps, a porch with a clock that stopped, its name
    k.box("limestone", 48, -10, -0.9, 74, -1, 0)
    k.box("limestone", 50, -9, 12, 72, -1, 13.4)
    for x in (51.4, 70.6):
        k.box("tower_white", x - 0.8, -8.6, 0, x + 0.8, -7, 12)
    k.ghost().prism("brick_old", [(50, 28), (72, 28), (72, 33), (61, 40), (50, 33)], "y", -0.6, 0.4)
    c = k.to(61, -0.7, 33.4)
    c.ghost().prism("enamel_cream", [(3 * math.cos(math.radians(a)), 3 * math.sin(math.radians(a))) for a in range(0, 360, 20)], "y", -0.3, 0)
    c.ghost().beam("enamel_dark", (0, -0.4, 0), (1.2, -0.4, 1.2), 0.25)
    c.ghost().beam("enamel_dark", (0, -0.4, 0), (-0.6, -0.4, 2.4), 0.2)
    k.ghost().box("enamel_dark", 45.6, -9, 13.4, 76.4, -8.4, 17.6)
    N.letters(k, "MESQUITE SCHOOL", 61, 14.0, 2.8, "amber", "COOPER", 0.8, 6, y=-9.2)
    t = k.to(0, 0, 28)
    crown.box(t.to(24, 30))
    crown.box(t.to(96, 40))
    shell.loot(t, "MilitaryCrate", 84, 14, 0, 20)
    shell.loot(t, "AmmoBox", 12, 44, 0, 60)
    return s


def gym(k):
    w, d, h = 54, 76, 24
    s = shell.Shell(k, w, d, (0, h), lambda n, side: "brick_old", 1.0, 171)
    court = s.room(1, "Gimnasio", 0, 16, w, d, "plaster_worn", "parquet", "ceil_dark", (2, 3), "Downlight", skirt=None)
    lock = s.room(1, "Vestuario", 0, 0, 27, 16, "tile_teal", "tile_floor", "ceil", (2, 1), "Downlight", skirt=None)
    kitr = s.room(1, "Material deportivo", 27, 0, w, 16, "plaster_worn", "floor_wood", "ceil", (2, 1), "Downlight")
    s.door(1, "y", 0, 29, 8, 10, None)
    s.door(1, "x", 16, 13, 5.4, 9, "DoorGrey", 70)
    s.door(1, "x", 16, 41, 7, 9.4, "DoorGrey", 75)
    s.door(1, "x", d, 27, 10, 10.4, None)
    s.door(1, "x", 0, 13, 5.4, 9, "DoorGrey", 80)
    for i, c in enumerate((32, 46, 60)):
        s.window(1, "y", w, c, 10, 6, 14, (2, 0, 2)[i], 3, 1, "steel_dark")
        s.window(1, "y", 0, c + (6 if i == 0 else 0) + 2, 6 if i == 0 else 10, 6, 14, (1, 2, 0)[i], 3, 1, "steel_dark")
    s.build("roof_sheet", 2, "limestone")
    q = s.inside(court)
    g = q.ghost()
    for a, b in (((4, 4), (49, 4)), ((49, 4), (49, 55)), ((49, 55), (4, 55)), ((4, 55), (4, 4)), ((4, 29.5), (49, 29.5))):
        parts.line(g, "paint_white", a, b, 0.4, 0.03)
    g.lathe("paint_white", 26.5, 29.5, [(6, 0.02), (6.4, 0.02), (6.4, 0.04), (6, 0.04), (6, 0.02)], 28)
    q.put("Hoop", 26.5, 59.1, 0)
    q.put("Hoop", 26.5, 0.4, 0, 180)
    for j in range(3):  # Steps to sit, on the east
        q.box("ply", 49 - 2.6 * (3 - j) + 3.4, 9, 0 if j == 0 else 0, 49 - 2.6 * (2 - j) + 3.4, 50, 1.6 * (j + 1))
    fit.loot_free(s, court, 10, 50, "MilitaryCrate", 20)
    fit.rubble(s, court, 6, 30, "roof_sheet")
    for x, y in ((18, 20), (33, 41), (36, 38)):
        q.ghost().ball("p_red", x, y, 0.8, 0.8, 10, 6)
    fit.put(s, lock, "E", 7.6, "LockerBank")
    fit.put(s, lock, "W", 7.6, "LockerBankOpen0")
    s.inside(lock).put("ChangingBench", 13, 6)
    fit.loot(s, lock, "N", 20, "WoodenCrate")
    fit.put(s, kitr, "E", 7.6, "GearShelf")
    fit.loot(s, kitr, "S", 5, "WeaponCabinet")
    fit.loot(s, kitr, "S", 13, "AmmoBox")
    return s


def yard(k):
    """Behind: a court, the games and a fence; in front, the bus."""
    k.box("asphalt", 60, 108, -0.4, 124, 156, 0.02)
    g = k.ghost()
    for a, b in (((64, 112), (120, 112)), ((120, 112), (120, 152)), ((120, 152), (64, 152)), ((64, 152), (64, 112)), ((92, 112), (92, 152))):
        parts.line(g, "paint_white", a, b, 0.4, 0.05)
    for x, yaw in ((62, 90), (122, -90)):
        q = k.to(x, 132, 0, yaw)
        q.box("steel_dark", -0.4, 0.4, -0.3, 0.4, 1.2, 11)
        q.ghost().beam("steel_dark", (0, 0.8, 10.8), (0, 0, 11), 0.5)
        q.put("Hoop", 0, 0.1)
    clinic.games(k.to(26, 122))
    k.put("PicnicTable", 20, 104, 0, 8)
    k.put("PicnicTable", 38, 102, 0, -14)
    for x, y, n in ((8, 150, "PalmTree0"), (46, 148, "PalmTree3"), (134, 150, "PalmTree1"), (8, 100, "Cactus")):
        k.put(n, x, y, 0, x * 7)
    for i, (a, b) in enumerate((((1, 74), (1, 162)), ((1, 162), (187, 162)), ((187, 162), (187, 24)))):
        homes.pickets(k, a, b, 20 + i, "enamel_teal", 6)
    k.box("asphalt", 4, 2, -0.4, 184, 18, 0.02)
    k.put("Bus0", 40, 10, 0.45, 91)
    k.put("Wagon0", 130, 10, 0.32, 88)
    k.put("Car2", 156, 11, 0.32, 95)
    k.box("sidewalk", 58, 18, -0.4, 72, 24, 0.3)
    for x in (30, 100, 150):
        k.put("LamppostOn", x, 21)
    f = k.to(84, 21)
    f.rod("steel_grey", (0, 0, 0), (0, 0, 34), 0.3, 0.16, 8)
    shell.both(f.ghost(), "cloth_green", [(0, 0, 33), (6, 1, 32), (5.6, 1.4, 28.6), (0, 0, 29)], [(0, 1, 2, 3)])
    for a, b, c, e in ((132, 126, 160, 150), (150, 104, 180, 120)):
        shell.dune(k, a, b, c, e, 2.4, (0, 1), a, z=-0.05)
    k.put("PlazaBench", 46, 22, 0, 180)
    shell.loot(k, "WoodenCrate", 110, 104, 0, 30)


def build(k):
    library(k.store)
    x, y, w, d = P.LOTS["school"]
    k = k.of("Mesquite School").to(x + w, y + d, 0, 180)
    a = main(k.to(4, 34, P.KERB))
    b = gym(k.of("Gimnasio de la escuela").to(131, 34 , P.KERB))
    c = k.of("Mesquite School patio")
    c.box("sidewalk", 126, 58, -0.4, 131, 68, P.KERB)
    yard(c)
    return a, b
