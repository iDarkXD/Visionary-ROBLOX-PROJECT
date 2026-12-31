"""Mesquite Clinic, green and white, with its ambulances; a house at its side, a little park and the tower of the water. Frame: 173 by 163, front to the north."""

import math

import numpy as np

import crown
import fit
import homes
import kit
import neon as N
import parts
import plan as P
import shapes
import shell


def heart(k, x, z, r, y=-0.2, color="lime"):
    """A heart with a leaf: the sign of the clinic."""
    pts = [(x + r * 0.062 * 16 * math.sin(t) ** 3, z + r * 0.062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (2 * math.pi * i / 28 for i in range(28))]
    k.ghost().prism("enamel_teal", pts, "y", y, y + 0.4)
    N.tube(k.to(0, y - 0.2), color, pts, 0.16, True, True, 0.2)


def clinic(k):
    w, d = 88, 60
    s = shell.Shell(k, w, d, (0, 14, 28), lambda n, side: "tower_mint" if n == 1 else "tower_white", 1.0, 151)
    s.stairwell(44, d - 23, 1, 2, "tile_teal", "Escalera", True, skin="tower_white")
    T, L = "tile_white", "tile_floor"
    hall = s.room(1, "Recepción", 30, 0, 70, 27, "paper_white", "terrazzo_cream", "ceil", (3, 2), "Downlight")
    way = s.room(1, "Pasillo", 0, 27, w, 37, "paper_white", "lino", "ceil", (6, 1), "Downlight")
    a1 = s.room(1, "Consulta 1", 0, 0, 15, 27, "paper_teal", "lino", "ceil", (1, 2), "Downlight")
    a2 = s.room(1, "Consulta 2", 15, 0, 30, 27, "paper_cream", "lino", "ceil", (1, 2), "Downlight")
    drug = s.room(1, "Farmacia", 70, 0, w, 27, T, L, "ceil", (2, 2), "Downlight", skirt=None)
    em = s.room(1, "Urgencias", 0, 37, 30, d, T, L, "ceil", (2, 1), "Downlight", skirt=None)
    wc = s.room(1, "Aseos", 30, 37, 44, d, "tile_blue", L, "ceil", (1, 1), "Downlight", skirt=None)
    op = s.room(1, "Quirófano", 56, 37, 72, d, "tile_teal", L, "ceil", (2, 1), "Downlight", skirt=None)
    st = s.room(1, "Material médico", 72, 37, w, d, "plaster_worn", "core", "ceil", (1, 1), "Downlight")
    way2 = s.room(2, "Pasillo", 0, 27, w, 37, "paper_white", "lino", "ceil", (6, 1), "Downlight")
    wards = []
    for i in range(4):
        wards.append(s.room(2, f"Habitación {i + 1}", i * 22, 0, i * 22 + 22, 27, ("paper_teal", "paper_cream")[i % 2], "lino", "ceil", (2, 1), "Downlight"))
    lab = s.room(2, "Laboratorio", 0, 37, 44, d, T, L, "ceil", (3, 1), "Downlight", skirt=None)
    rest = s.room(2, "Descanso médico", 56, 37, 72, d, "paper_gold", "lino", "ceil", (1, 1), "Downlight")
    boss = s.room(2, "Dirección", 72, 37, w, d, "paper_cream", "carpet_teal", "ceil", (1, 1), "Downlight", dado="panel_wood")
    s.door(1, "x", 0, 50, 10, 10.4, None, trim="chrome_old")
    s.door(1, "x", 27, 50, 10, 10, None)
    s.door(1, "x", 27, 8, 5.4, 9, "DoorWhite", 75)
    s.door(1, "x", 27, 22, 5.4, 9, "DoorWhite", 70)
    s.door(1, "x", 27, 79, 5.4, 9, "DoorWhite", 70)
    s.door(1, "x", 37, 15, 8, 9.6, "DoorWhite", 80, True)
    s.door(1, "x", 37, 37, 5.4, 9, "DoorWhite", 75)
    s.door(1, "x", 37, 64, 8, 9.6, "DoorWhite", 70, True)
    s.door(1, "x", 37, 80, 5.4, 9, "DoorGrey", 75)
    s.door(1, "y", 0, 50, 9, 10, None, trim="chrome_old")
    s.door(1, "y", w, 32, 5.4, 9, "DoorGrey", 65)
    s.door(1, "x", 37, 50, 6, 9.4, None)
    s.door(2, "x", 37, 50, 6, 9.4, None)
    for i in range(4):
        s.door(2, "x", 27, i * 22 + 7, 5.4, 9, "DoorWhite", (75, 60, 80, 70)[i])
        s.window(2, "x", 0, i * 22 + 11, 12, 6, 3.4, (0, 2, 1, 3)[i], 4, 1, "chrome_old")
    s.door(2, "x", 37, 22, 5.4, 9, "DoorWhite", 75)
    s.door(2, "x", 37, 64, 5.4, 9, "DoorWood", 75)
    s.door(2, "x", 37, 80, 5.4, 9, "DoorWood", 75)
    for c, t in ((7.5, 3), (22.5, 2), (37, 1), (63, 2), (79, 3)):
        s.window(1, "x", 0, c, 9 if c != 79 else 12, 6.4, 3, t, 3, 1, "chrome_old")
    for c, t in ((22, 2), (64, 1), (80, 3)):
        s.window(2, "x", d, c, 9, 5, 4, t, 3, 1, "chrome_old")
    s.build("roof_tar", 2.6, "limestone")
    q = s.inside(hall)
    q.put("Reception", 30, 13, 0, 90)
    for x, y in ((6, 8), (6, 15), (14, 24)):
        q.put("PlasticSeats", x, y, 0, 0)
    q.put("PotPalm", 4, 23.6)
    q.put("Wheelchair", 17, 11, 0, 40)
    fit.loot(s, hall, "W", 3.4, "VendingMachine")
    fit.loot(s, hall, "E", 22.8, "FilingCabinet")
    for r, seed in ((a1, 1), (a2, 2)):
        fit.put(s, r, "W", 14, "HospitalBed")
        s.inside(r).put("OfficeDesk", 8, 5.6)
        s.inside(r).put("Chair", 8, 2.8, 0, 180)
        fit.loot(s, r, "E", 20, "WallMedkit") if seed == 1 else fit.loot(s, r, "E", 14, "FilingCabinet")
        s.inside(r).put("DripStand", 10, 20)
    for i in range(3):
        fit.put(s, drug, "E", 5 + i * 8.4, "MedShelf")
    s.inside(drug).to(8, 13).put("MedShelf", 0, 0, 0, 90)
    s.inside(drug).to(8, 13).put("MedShelf", 0, 0, 0, -90)
    fit.loot(s, drug, "W", 9, "WeaponCabinet")
    fit.loot(s, drug, "W", 17, "WallMedkit")
    q = s.inside(em)
    for i, a in enumerate((8, 15, 22)):
        fit.put(s, em, "N", a, "HospitalBed")
        q.put("Curtain", a + 3.5, 22, 0) if i < 2 else None
    q.put("Monitor", 4.4, 18)
    q.put("InstrumentCart", 24, 9)
    fit.loot(s, em, "E", 8, "MilitaryCrate")
    fit.restroom(s, wc, "N", 2, 2, "W", 8)
    q = s.inside(op)
    q.put("OperatingTable", 8, 12)
    q.put("SurgeryLamp", 8, 12, 13)
    q.put("InstrumentCart", 12.6, 10)
    q.put("Monitor", 3, 15)
    fit.put(s, op, "N", 12.6, "OxygenTanks")
    fit.loot(s, op, "E", 9, "WallMedkit")
    fit.put(s, st, "E", 7, "SupplyRack")
    fit.put(s, st, "N", 6, "MedkitShelf")
    fit.loot(s, st, "E", 16, "MilitaryCrate")
    fit.put(s, st, "W", 9, "OxygenTanks")
    for i, r in enumerate(wards):
        for a in (8, 17):
            if (i, a) != (2, 8):
                fit.put(s, r, "E", a, "HospitalBed")
        fit.put(s, r, "W", 8, "Bookcase" if i == 3 else "Chest")
        s.inside(r).put("DripStand", 11, 12.4)
        fit.loot(s, r, "W", 15, ("BunkChest", "WallMedkit", "WoodenCrate", "Locker")[i])
    fit.rubble(s, wards[2], 4, 18, "ceil")
    q = s.inside(lab)
    for x in (8, 17, 34):
        q.put("SteelCounter", x, 13)
    for a, n in ((7, "SteelCounter"), (16, "MedShelf"), (36, "ServerRack")):
        fit.put(s, lab, "N", a, n)
    fit.loot(s, lab, "E", 9, "WallMedkit")
    fit.loot(s, lab, "W", 16, "WeaponCabinet")
    fit.put(s, rest, "N", 6, "Couch")
    fit.put(s, rest, "E", 12, "MilitaryBed")
    fit.put(s, rest, "N", 13, "Fridge")
    fit.loot(s, rest, "W", 5, "Locker")
    s.inside(boss).put("ChiefDesk", 9, 14)
    s.inside(boss).put("Chair", 8, 18)
    fit.put(s, boss, "E", 6, "Bookcase")
    fit.loot(s, boss, "W", 8, "WeaponCabinet")
    # The front, with its porch, and the side of the ambulances
    k.box("slab", 34, -14, -0.9, 66, -1, 0)
    k.box("limestone", 34, -14, 12, 66, -1, 13.4)
    for x in (35.4, 64.6):
        k.box("enamel_teal", x - 0.7, -13.4, 0, x + 0.7, -12, 12)
    k.ghost().box("enamel_dark", 36, -14.6, 13.4, 64, -14, 19)
    N.letters(k, "CLINIC", 50, 14.4, 3.6, "lime", "ROCK", 0.85, 6, y=-14.9)
    heart(k.to(44, -1.1), 0, 22.4, 3.8)
    k.box("roof_sheet", -16, 40, 12.6, -1, 60, 13.2)
    for y in (41, 59):
        k.box("enamel_teal", -15.6, y - 0.4, -0.6, -14.8, y + 0.4, 12.6)
    N.letters(k.to(-16.2, 50, 0, -90), "EMERGENCY", 0, 13.4, 2.6, "red", "ROCK", 0.85, 6, y=-0.2)
    k.ghost().box("enamel_dark", -16.4, 40, 13.0, -16, 60, 16.6)
    t = k.to(0, 0, 28)
    crown.box(t.to(20, 40))
    crown.box(t.to(78, 44))
    shell.loot(t, "MilitaryCrate", 20, 10, 0, 20)
    shell.loot(t, "AmmoBox", 74, 14, 0, 50)
    for x, yaw in ((12, 0), (30, 6)):
        t.put("Sandbags", x, 3, 0, yaw)
    return s


def water(k):
    """The tower of the water: a tank on six legs, with a balcony one can climb to."""
    h, r = 62, 11
    g = k.ghost()
    legs = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(30, 390, 60)]
    for x, y in legs:
        k.box("limestone", x * 1.3 - 1.4, y * 1.3 - 1.4, -0.4, x * 1.3 + 1.4, y * 1.3 + 1.4, 1)
        g.beam("steel_dark", (x * 1.3, y * 1.3, 0.6), (x, y, h), 1.1)
        k.collide(x * 1.2 - 0.7, y * 1.2 - 0.7, 0, x * 1.2 + 0.7, y * 1.2 + 0.7, h * 0.7)
    for i in range(6):
        a, b = legs[i], legs[(i + 1) % 6]
        for j in range(4):
            z0, z1 = 1 + j * 15.2, 1 + (j + 1) * 15.2
            f0, f1 = 1.3 - 0.3 * z0 / h, 1.3 - 0.3 * z1 / h
            g.beam("steel_dark", (a[0] * f1, a[1] * f1, z1), (b[0] * f1, b[1] * f1, z1), 0.5)
            g.rod("steel_dark", (a[0] * f0, a[1] * f0, z0), (b[0] * f1, b[1] * f1, z1), 0.14, sides=5)
    g.rod("steel_grey", (0, 0, 0), (0, 0, h + 2), 1.0, sides=10)
    k.collide(-0.8, -0.8, 0, 0.8, 0.8, h)
    R = 17
    g.lathe("walk", 0, 0, [(12, h), (R, h), (R, h + 0.5), (12, h + 0.5), (12, h)], 11, 285, 330)
    for i in range(12):  # The balcony, that leaves a gap for the ladder in the south
        if i == 9:
            continue
        a = math.radians(i * 30)
        k.to(14.6 * math.cos(a), 14.6 * math.sin(a), 0, i * 30).collide(-2.7, -4.4, h, 2.2, 4.4, h + 0.5)
    for x0, x1 in ((-5.4, -1.4), (1.4, 5.4)):
        k.box("walk", x0, -16.4, h, x1, -11.8, h + 0.5)
    ring = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in range(-75, 256, 30)]
    parts.rail(k, ring, h + 0.5, 3.6, "enamel_yellow", 3, 5)
    g.lathe("tower_mint", 0, 0, [(1, h - 5), (8, h - 2.6), (12.6, h + 1.6), (13, h + 4), (13, h + 20), (0, h + 28)], 20)
    g.lathe("enamel_red", 0, 0, [(13.1, h + 17), (13.1, h + 19.4)], 20)
    k.collide(-8.4, -8.4, h, 8.4, 8.4, h + 20)
    k.collide(-12, -4, h, 12, 4, h + 20)
    k.collide(-4, -12, h, 4, 12, h + 20)
    parts.ladder(k, 0, -13.6, 0, h + 0.5, 0)
    for a in (0, 120, 240):
        f = k.to(0, 0, 0, a).to(0, -13.3)
        f.ghost().box("enamel_dark", -10.4, 0, h + 8, 10.4, 0.6, h + 13.4)
        N.letters(f, "MESQUITE", 0, h + 9, 3.2, "pink", "BRUSH", 0.7, a, y=-0.1)
    shell.loot(k, "MilitaryCrate", 14.6, 2, h + 0.5, 90)
    shell.loot(k, "AmmoBox", -10.4, -10.4, h + 0.5, 45)


def park(k):
    """A little park of dry trees, with its benches and the games of the children."""
    g = k.ghost()
    shapes.disc(g, "sidewalk", 0, 0, 13, 0.04, 2, 0, 24)
    g.lathe("limestone", 0, 0, [(6, 0), (6, 2), (5, 2), (5, 0.6), (0, 0.6)], 18)
    g.lathe("limestone", 0, 0, [(1.4, 0.4), (1, 4), (2.6, 5), (2.4, 5.4), (0, 4.8)], 12)
    k.collide(-5, -5, 0, 5, 5, 2)
    for a in range(0, 360, 90):
        k.to(0, 0, 0, a + 45).put("PlazaBench", 0, 11, 0, 0)
    for x, y, n in ((-20, 6, "PalmTree1"), (20, -8, "PalmTree3"), (18, 12, "PalmTree0"), (-19, -10, "Cactus")):
        k.put(n, x, y, 0, x * 9)
    games(k.to(42, 0))


def games(k):
    """Swings, a slide and a frame to climb."""
    for x in (-8, 8):
        for y in (-3.4, 3.4):
            k.ghost().beam("p_red", (x, y, -0.2), (x, 0, 10.4), 0.4)
        k.collide(x - 0.4, -2, 0, x + 0.4, 2, 9)
    k.ghost().rod("p_red", (-8.4, 0, 10.4), (8.4, 0, 10.4), 0.28, sides=8)
    for i, x in enumerate((-5, 0, 5)):
        for e in (-0.8, 0.8):
            k.ghost().rod("steel_dark", (x + e, 0, 10.3), (x + e, 0 if i else 0.8, 2.2 if i != 1 or e < 0 else 4.4), 0.06, sides=4)
        if i != 1:
            k.ghost().box("tyre", x - 1.1, -0.5 + (0 if i else 0.8), 2, x + 1.1, 0.5 + (0 if i else 0.8), 2.25)
    q = k.to(0, 16)
    q.box("p_yellow", -9, -2, 5.6, -5, 2, 6)
    for x in (-8.8, -5.2):
        for y in (-1.8, 1.8):
            q.ghost().box("p_teal", x - 0.2, y - 0.2, 0, x + 0.2, y + 0.2, 9.4)
    q.ghost().prism("cloth_pink", [(-2.6, 9.2), (2.6, 9.2), (0, 11.6)], "x", -9.4, -4.6)
    q.ghost().hexa("chrome_old", [(-5, -1.3, 5.6), (6, -1.3, 0.3), (6, 1.3, 0.3), (-5, 1.3, 5.6)], [(-5, -1.3, 5.9), (6, -1.3, 0.6), (6, 1.3, 0.6), (-5, 1.3, 5.9)])
    for y in (-1.4, 1.4):
        q.ghost().beam("p_red", (-5, y, 6.4), (6, y, 1.1), 0.2, 0.9)
    for i in range(5):
        q.ghost().rod("p_teal", (-8.9, -1.7, 1 + i * 1.1), (-8.9, 1.7, 1 + i * 1.1), 0.12, sides=6)


def build(k):
    x, y, w, d = P.LOTS["clinic"]
    k = k.of("Mesquite Clinic").to(x + w, y + d, 0, 180)
    s = clinic(k.to(20, 30, P.KERB))
    g = k.of("Mesquite Clinic patio")
    g.box("asphalt", 2, 2, -0.4, 18, 100, 0.02)
    g.box("asphalt", 18, 2, -0.4, 108, 13, 0.02)
    g.box("sidewalk", 64, 13, -0.4, 76, 16, 0.3)
    g.put("Ambulance", 9, 58, 0.3, 4)
    g.put("Ambulance", 34, 7.6, 0.3, 84)
    g.put("Car3", 94, 8, 0.32, 92)
    g.put("Barrier", 10, 34, 0, 12)
    for a, b in ((26, 22), (47, 22), (92, 22), (103, 22)):
        g.put("Planter", a, b)
    for a, b in ((22, 18), (106, 18), (6, 104)):
        g.put("LamppostOn", a, b)
    homes.hedge(g, (22, 27), (52, 27), 5)
    homes.hedge(g, (88, 27), (107, 27), 6)
    house = homes.ranch(k.of("Casa 7 de Mesquite Lane").to(110.8, 1, -0.02), ("stucco_teal", "roof_sheet", "paper_gold"), 7)
    water(k.of("Torre del agua").to(146, 124))
    park(k.of("Parque de Mesquite").to(44, 130))
    return s, house
