"""Nova Motors, where cars were sold; Big Torque Garage, where they were mended; and between them the gate of the speedway.
Its frame: x to the west, y to the south, and its front (-y) looks to the north, to the street."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell
import turret as T

SHOW = (8, 26, 126, 58)
WORK = (252, 26, 126, 62)
GATE = (158, 228)
HIGH = 20


def library(store):
    """Cars of the races, low and wide; and one of the dealer, of two seats."""
    if "RaceCar0" in store.props:
        return
    for i, (body, band_) in enumerate((("p_red", "p_white"), ("p_blue", "p_yellow"), ("p_yellow", "p_red"), ("p_teal", "p_pink"))):
        p = kit.prop(store, f"RaceCar{i}").ghost()
        for y in (-5.6, 5.6):
            for e in (-1, 1):
                a, b = sorted((e * 2.5, e * 4.0))
                p.rod("tyre", (a, y, 1.35), (b, y, 1.35), 1.4, sides=14)
                p.rod("chrome_old", (e * 3.98, y, 1.35), (e * 4.04, y, 1.35), 0.75, sides=8)
        lo = [(-3.7, -9, 0.7), (3.7, -9, 0.7), (3.9, 8.8, 0.7), (-3.9, 8.8, 0.7)]
        p.hexa(body, lo, [(-3.4, -9, 1.7), (3.4, -9, 1.7), (3.8, 8.8, 3.3), (-3.8, 8.8, 3.3)])
        p.hexa("window_dark", [(-3.0, -2.4, 2.4), (3.0, -2.4, 2.4), (3.0, 6.6, 3.1), (-3.0, 6.6, 3.1)], [(-2.3, 0.4, 4.5), (2.3, 0.4, 4.5), (2.3, 4.2, 4.5), (-2.3, 4.2, 4.5)])
        p.box(body, -2.35, 0.3, 4.45, 2.35, 4.3, 4.65)
        p.beam(band_, (0, -9, 1.74), (0, -2.4, 2.32), 1.6, 0.06)
        p.box(band_, -0.8, 0.3, 4.65, 0.8, 4.3, 4.7)
        for e in (-1, 1):  # A round with its number at each door
            p.rod(band_, (e * 3.72, 1.6, 2.1), (e * 3.86, 1.6, 2.1), 0.95, sides=16)
            p.to(e * 3.9, 1.6, 0, 90 * e).text("p_black" if band_ != "p_red" else "p_white", str((27, 8, 41, 66)[i]), 0, 0, 1.55, 1.1)
            p.beam(body, (e * 2.9, 8, 3), (e * 2.9, 8.4, 5), 0.2, 0.8)
        p.box(band_, -3.7, 7.6, 4.9, 3.7, 9.2, 5.1)
        p.box("p_black", -3.9, -9.6, 0.5, 3.9, -8.6, 0.8)
        for e in (-2.6, 2.6):
            p.box("bulb_off", e - 0.7, -9.05, 1.1, e + 0.7, -8.95, 1.6)
            p.box("red_band", e - 0.7, 8.78, 2.4, e + 0.7, 8.88, 3)
        p.collide(-3.8, -9.2, 0, 3.8, 9, 3)
        p.collide(-2.7, -1.6, 3, 2.7, 6, 4.6)
    p = kit.prop(store, "TyreWall").ghost()
    for i in range(4):
        for j in range(3):
            p.rod(("tyre", "p_red", "p_white")[(i + j) % 3 if j == 2 else 0], (-4.2 + i * 2.8, 0, j * 0.95), (-4.2 + i * 2.8, 0, j * 0.95 + 0.9), 1.38, sides=10)
    p.collide(-5.6, -1.3, 0, 5.6, 1.3, 2.8)
    p = kit.prop(store, "CarLift").ghost()
    for e in (-1, 1):
        p.box("board_red", e * 5.6 - 0.5, -0.7, 0, e * 5.6 + 0.5, 0.7, 12.5)
        for y in (-3.4, 3.4):
            p.beam("steel_dark", (e * 5.2, 0, 6.1), (e * 2.6, y, 6.1), 0.5, 0.4)
        p.box("steel_dark", e * 5.6 - 1.2, -1.6, 0, e * 5.6 + 1.2, 1.6, 0.25)
        p.collide(e * 5.6 - 0.5, -0.7, 0, e * 5.6 + 0.5, 0.7, 12.5)
    p.box("steel_dark", -6.1, -0.4, 12.1, 6.1, 0.4, 12.7)


def showroom(k):
    x, y, w, d = SHOW
    s = shell.Shell(k, w, d, (0, HIGH, HIGH + 13), lambda n, side: "tower_white" if n == 1 else "stucco_red", 1.2, 61)
    s.outline[2] = (82, 14, w, d)
    s.stairwell(w - 12, 35, 1, 2, "paper_white", "Escalera", True, skin="stucco_red")
    room = s.room(1, "Salón de ventas", 0, 0, 82, d, "paper_white", "marble_floor", "ceil", (0, 0))
    wait = s.room(1, "Sala de clientes", 82, 0, w, 20, "paper_teal", "carpet_sand", "ceil", (3, 1), "Downlight", clear=13)
    sell = s.room(1, "Oficinas de ventas", 82, 20, 114, 40, "paper_cream", "carpet_teal", "ceil", (2, 2), "Downlight", clear=13)
    wc = s.room(1, "Baños", 82, 40, 114, d, "tile_white", "tile_floor", "ceil", (2, 1), "Downlight", clear=13, skirt=None)
    hall = s.room(1, "Paso", 114, 20, w, 35, "paper_cream", "lino", "ceil", (1, 1), "Downlight", clear=13)
    boss = s.room(2, "Despacho del dueño", 82, 14, 114, d, "panel_wood", "carpet_wine", "ceil", (2, 3), "Downlight")
    land = s.room(2, "Rellano", 114, 14, w, 35, "paper_white", "lino", "ceil", (1, 1), "Downlight")
    s.door(1, "x", 0, 41, 14, 13, "DoorWhite", 78, True, trim="chrome")
    s.door(1, "x", d, 24, 18, 14, None, trim="chrome")
    s.door(1, "y", 82, 10, 8, 10, None, trim="chrome")
    s.door(1, "y", 82, 30, 6, 9.4, "DoorWood", 70)
    s.door(1, "x", 20, 120, 7, 9.4, None)
    s.door(1, "y", 114, 28, 5.4, 9, "DoorWood", 75)
    s.door(1, "x", 40, 90, 5.4, 9, "DoorWood", 70)
    s.door(1, "x", 35, w - 6, 5.6, 9.2, "DoorGrey", 78)
    s.door(1, "y", w, 27, 5.6, 9.2, "DoorGrey", 60)
    s.door(2, "x", 35, w - 6, 5.2, 8.6, "DoorGrey", 80)
    s.door(2, "y", 114, 22, 5.4, 8.8, "DoorWood", 70)
    s.door(2, "x", 14, 98, 5.4, 9, "DoorWhite", 60, trim="chrome")
    for i, c in enumerate((9, 25, 57, 73)):
        s.window(1, "x", 0, c, 14, 15, 1, (1, 2, 1, 2)[i], 3, 2, "chrome")
    for i, c in enumerate((12, 32, 48)):
        s.window(1, "y", 0, c, 16 if i != 1 else 18, 15, 1, (2, 1, 1)[i], 3, 2, "chrome")
    for c in (92, 106):
        s.window(1, "x", 0, c, 10, 7, 3, 1 if c < 100 else 3, 2, 1, "chrome")
    s.window(2, "y", 82, 36, 26, 7, 2.4, 1, 6, 1, "chrome")
    s.window(2, "x", 14, 88, 8, 6, 3, 2, 2, 1, "chrome")
    s.build("roof_tar", 2.8, "limestone")
    c = s.inside(room)
    # A turning stage with the best car, under a ring of light
    c.ghost().lathe("chrome_old", 41, 31, [(11.4, 0), (11.4, 1), (10.8, 1.2)], 28)
    c.ghost().lathe("floor_stage", 41, 31, [(10.8, 1.2), (0, 1.2)], 28)
    c.collide(31.6, 21.6, 0, 50.4, 40.4, 1.2)
    c.put("RaceCar3", 41, 31, 1.2, 52)
    c.ghost().lathe("enamel_cream", 41, 31, [(9.4, 15.6), (10.6, 15.6), (10.6, 16.6), (9.4, 16.6), (9.4, 15.6)], 28)
    N.tube(c.to(41, 31, 15.4).tilt(kit.turn(0)), "white", [(10 * math.cos(math.radians(a)), 10 * math.sin(math.radians(a)), 0) for a in range(0, 360, 15)], 0.2, True, True)
    for a in (45, 135, 225, 315):
        u, v = 41 + 10 * math.cos(math.radians(a)), 31 + 10 * math.sin(math.radians(a))
        c.ghost().rod("chrome_old", (u, v, 16.6), (u, v, HIGH - 1.4), 0.12, sides=6)
    c.light(41, 31, 13, (1, 0.97, 0.9), 2.4, 40)
    for n, a, b, q in (("Car1", 13, 16, 24), ("Wagon0", 13, 40, 160), ("Car2", 71.6, 15, -8), ("Pickup0", 69, 42, 20)):
        c.put(n, a, b, 0, q)
    for a in (20, 62):
        for b in (8, 48):
            c.box("chrome_old", a - 0.7, b - 0.7, 0, a + 0.7, b + 0.7, HIGH - 1.4)
    for a, b in ((29, 9), (53, 9), (28, 51), (54, 51)):
        c.put("PanelLamp", a, b, HIGH - 1.4)
        c.put("PotPalm", a, b - 3.5 if b < 20 else b + 2, 0, a * 3) if a in (29, 54) else None
    for i in range(3):
        c.put("Desk", 77, 38 + i * 5, 0, -90 + 180)
    c.put("TillDesk", 75.6, 43, 4.25, 90)
    q = s.side(room, "N", 58)
    N.letters(q, "DRIVE A NOVA", 0, 13, 3, "cyan", "MAGNETO", 0.8, 3, y=-0.3)
    fit.loot(s, room, "E", 54.4, "FilingCabinet")
    fit.rubble(s, room, 4, 24, "ceil")
    c = s.inside(wait)
    fit.put(s, wait, "S", 24, "Couch")
    fit.put(s, wait, "E", 12, "Television")
    c.put("CoffeeTable", 24, 6)
    c.put("ArmSeat", 14, 6, 0, 60)
    fit.loot(s, wait, "N", 14, "VendingMachine")
    fit.put(s, wait, "N", 22, "Painting2", z=7)
    c = s.inside(sell)
    c.put("OfficeDesk", 9, 14.6)
    c.put("Chair", 9, 11.6, 0, 180)
    c.put("OfficeDesk", 22, 14.6)
    c.put("Chair", 22, 11.4, 0, 150)
    fit.loot(s, sell, "S", 8, "FilingCabinet")
    fit.put(s, sell, "S", 18, "Bookcase")
    fit.restroom(s, wc, "N", 12, 4, at=None)
    fit.loot(s, wc, "E", 12, "WallMedkit", z=4)
    c = s.inside(boss)
    fit.put(s, boss, "N", 14, "Bookcase")
    fit.put(s, boss, "N", 22, "Painting0", z=7)
    c.put("ChiefDesk", 16, 30, 0, 180)
    c.put("Armchair", 16, 35, 0, 0)
    c.put("Couch", 28.6, 14, 0, -90)
    fit.loot(s, boss, "N", 28, "WeaponCabinet")
    fit.loot(s, boss, "E", 34, "MilitaryCrate")
    c.put("RocketRide", 6, 36, 0, 160)
    import crown

    for a, b in ((20, 44), (36, 46), (56, 44)):
        crown.box(k.to(a, b, HIGH))
    shell.loot(k, "WoodenCrate", 70, 10, HIGH, 15)
    k.put("CotField", 62, 8, HIGH, 80)
    # Outside: a fin with the name, and the front of steel
    f = k.to(0, -1.2)
    f.ghost().box("enamel_red", -1.2, -1.4, HIGH - 3, 83, 0, HIGH + 3.4)
    N.letters(f, "NOVA MOTORS", 41, HIGH - 1.4, 4, "white", "MAGNETO", 0.85, 3, y=-1.7)
    q = k.to(90, -4)
    q.box("enamel_red", -2.4, -1.6, -0.6, 2.4, 1.6, 48, 0.3)
    for e, yaw in ((-1.8, 0), (1.8, 180)):
        h = q.to(0, e, 0, yaw)
        N.tube(h, "amber", N.star(0, 50, 8.4, 0.4), 0.3, True, True, 0.8, True)
        N.tube(h, "red", N.star(0, 50, 5.4, 0.4), 0.24, yaw == 0, True, 0.8, True)
        for i, ch in enumerate("CARS"):
            N.letters(h, ch, 0, 33 - i * 6.4, 5, "amber", "MAGNETO", 1.0 if i != 2 else 0, i, y=-0.1)
    q.ghost().ball("enamel_red", 0, 0, 50, 2.4, 10, 8)
    return s


def workshop(k):
    x, y, w, d = WORK
    s = shell.Shell(k, w, d, (0, HIGH), lambda n, side: "brick_paint" if side != 2 else "brick_old", 1.2, 71)
    s.stairwell(w - 12, d - 23, 1, 1, "wall_old", "Escalera", True, skin="brick_old", closed=False)
    bay = s.room(1, "Taller", 0, 0, 84, d, "brick_paint", "slab", "ceiling_old", (0, 0), skirt=None, clear=HIGH - 1.4)
    shop = s.room(1, "Recepción y repuestos", 84, 0, w, 24, "plaster_green", "lino", "ceil", (3, 2), "Downlight", clear=13)
    wash = s.room(1, "Vestuario", 84, 24, w, 39, "tile_old", "tile_floor", "ceil", (2, 1), "Downlight", clear=13, skirt=None)
    paint_ = s.room(1, "Cabina de pintura", 84, 39, 114, d, "cladding", "slab", "ceil", (2, 2), "Downlight", clear=15, skirt=None)
    for i, c in enumerate((13, 35, 57)):
        s.door(1, "x", 0, c, 17, 14, None, trim="enamel_yellow")
    s.door(1, "x", d, 35, 18, 14, None, trim="enamel_yellow")
    s.door(1, "x", 0, 76, 5.6, 9.2, "DoorGrey", 65)
    s.door(1, "x", 0, 104, 8, 10, "DoorWhite", 70, True)
    s.door(1, "y", 84, 12, 6, 9.4, "DoorGrey", 70)
    s.door(1, "x", 24, 104, 5.6, 9.2, "DoorGrey", 70)
    s.door(1, "y", 84, 51, 14, 13, None, trim="enamel_yellow")
    s.door(1, "x", 39, w - 6, 5.6, 9.2, "DoorGrey", 78)
    for i, c in enumerate((92, 117)):
        s.window(1, "x", 0, c, 9, 8, 3, 1 + i, 3, 2, "steel_dark")
    for i, c in enumerate((14, 44)):
        s.window(1, "y", 0, c, 18, 9, 5, 2 if i else 1, 6, 3, "steel_dark")
    s.build("roof_tar", 2.6, "limestone_old")
    rng = np.random.default_rng(3)
    shell.shutdown(k.to(57, 0), 17, 14, rng)
    shell.shutdown(k.to(13, 0), 17, 14, np.random.default_rng(9))
    c = s.inside(bay)
    for i, a in enumerate((13, 35, 57)):
        c.put("CarLift", a, 20)
        c.put(("Car3", "RaceCar1", "Pickup0")[i], a, 20, 5.45 if i != 1 else 0.05, 0 if i != 2 else 180)
        parts.line(c, "paint_old", (a - 8, 2), (a - 8, 36), 0.4)
        parts.line(c, "paint_old", (a + 8, 2), (a + 8, 36), 0.4)
        for b in (8, 30):
            c.put("PanelLamp", a, b, HIGH - 1.4, 90)
    c.light(24, 26, 15, (1, 0.93, 0.8), 1.6, 46)
    c.light(60, 40, 15, (1, 0.93, 0.8), 1.4, 46)
    for a, n in ((7, "PartsRack"), (18.6, "PartsRack"), (53, "Workbench"), (65, "Workbench")):
        fit.put(s, bay, "N", a, n, off=1.8)
    fit.put(s, bay, "N", 76, "PartsWall")
    for a, b, n, q in ((26, 48, "EngineStand", 30), (46, 48, "EngineStand", -10), (72, 27, "DrillPress", 0), (6, 34, "Tyres", 0), (6, 39, "Tyres", 60), (79, 34, "Barrel", 0), (79, 37, "Barrel", 0), (70, 50, "Jerrycan", 20), (24, 33, "Jerrycan", 70)):
        c.put(n, a, b, 0, q)
    fit.loot_free(s, bay, 47, 27, "ToolCart", 80)
    fit.loot_free(s, bay, 24, 13, "ToolCart", 95)
    fit.loot(s, bay, "E", 24, "Locker")
    fit.loot(s, bay, "E", 27, "Locker")
    c.ghost().beam("enamel_yellow", (0.5, 40, HIGH - 4), (83.5, 40, HIGH - 4), 0.9, 1.6)
    c.put("CraneHook", 40, 40, HIGH - 3)
    fit.rubble(s, bay, 4, 20)
    c = s.inside(shop)
    for i in range(3):
        c.put("Counter", 9 + i * 5, 17, 0, 0)
    c.put("TillDesk", 9, 15.6, 3.8, 180)
    fit.put(s, shop, "N", 30, "GearShelf")
    fit.put(s, shop, "E", 8, "PartsWall")
    fit.loot(s, shop, "N", 5, "FilingCabinet")
    fit.loot(s, shop, "E", 18, "WeaponCabinet")
    c.put("PlasticSeats", 27, 5, 0, 0)
    fit.put(s, wash, "E", 7, "Shower")
    fit.put(s, wash, "N", 7, "LockerBank")
    fit.loot(s, wash, "W", 11, "WallMedkit", z=4)
    c = s.inside(paint_)
    c.put("Car0", 15, 12, 0, 88)
    for a in (4, 26):
        c.ghost().box("cloth_white", a - 0.1, 1.4, 0.2, a + 0.1, 5 if a < 10 else 8, 13)
    fit.loot(s, paint_, "E", 18, "MilitaryCrate", off=0.3)
    fit.put(s, paint_, "N", 8, "WallShelf", z=3)
    # Out of it
    f = k.to(0, -1.2)
    f.ghost().box("enamel_yellow", 1, -0.9, 15.4, 83, 0, HIGH - 0.4)
    N.letters(f, "BIG TORQUE GARAGE", 42, 16, 3, "red", "ROCK", 0.8, 5, y=-1.1)
    q = k.to(42, 5, HIGH)  # A big spanner of sheet over the roof
    g = q.ghost()
    m = q.tilt(np.array([[math.cos(0.5), 0, -math.sin(0.5), 0], [0, 1, 0, 0], [math.sin(0.5), 0, math.cos(0.5), 13], [0, 0, 0, 1]])).ghost()
    m.box("chrome_old", -10, -0.5, -1.4, 10, 0.5, 1.4)
    for e in (-1, 1):
        for a in range(3, 13):
            t0, t1 = math.radians(a * 22.5 + (180 if e < 0 else 0)), math.radians((a + 1) * 22.5 + (180 if e < 0 else 0))
            out = [(e * 12 + r * math.cos(t), r * math.sin(t)) for r, t in ((2, t0), (4.4, t0), (4.4, t1), (2, t1))]
            m.prism("chrome_old", out, "y", -0.7, 0.7)
    N.tube(m.to(0, -0.8), "amber", [(-9, -1), (9, -1), (9, 1), (-9, 1)], 0.2, True, True, 0.3)
    for u in (-6, 6):
        g.beam("steel_dark", (u, 0.6, 0), (u, 0.6, 13 + u * 0.55), 0.6)
        g.beam("steel_dark", (u, 0.6, 9), (u, 8, 0), 0.4)
    shell.loot(k, "AmmoBox", 70, 20, HIGH, 30)
    return s


def gate(k):
    """The way in to the races: two towers and a board over the lane, from where one goes under the stand to the track."""
    a, b = GATE
    m = (a + b) / 2
    k.box("asphalt", a - 26, 0, -0.6, b + 22, 110, 0)
    for i, x in enumerate((m - 17, m + 17)):
        t = k.to(x, 30)
        T.turret(t, 6, (16,), 30, "tower_white", "limestone_old", ((3, 0, 3.0, 8),), ((9, 16, 2.4, 5, 3), (3, 16, 2.4, 5, 3)), hatch=0 if i else 6, trim="enamel_red")
        T.crown(t, 6.3, 30, "enamel_red", 1.0, 2.4, False)
        g = t.ghost()
        for z in (5, 12, 19, 26):
            g.lathe("enamel_red", 0, 0, [(6.4, z), (6.4, z + 2)], 12, 15)
        g.rod("steel_grey", (0, 0, 16), (0, 0, 46), 0.25, sides=6)
        g.box("enamel_red", 0.2, -0.05, 41, 7.5, 0.05, 45.6)
        shell.loot(t, "WoodenCrate" if i else "AmmoBox", 1.6 if i else -1.6, 1.4, 16, 90)
    f = k.to(m, 27.6)
    f.box("enamel_dark", -11.6, -1.6, 17, 11.6, 1.6, 29)
    N.letters(f, "SUNDOWN", 0, 24, 3.6, "amber", "ROCK", 0.85, 4, y=-1.8)
    N.letters(f, "SPEEDWAY", 0, 19, 3.6, "red", "ROCK", 0.85, 6, y=-1.8)
    N.bulbs(f, N.rect(22.4, 11.2, 0, 17.4), 1.6, 0.28, 5, 0.5, -1.75)
    sun = f.to(0, 0, 29)
    N.tube(sun.to(0, -0.3), "amber", N.arc(0, 0, 7.4, 0, 180, 14), 0.26, True, False, 0.4)
    N.tube(sun.to(0, -0.3), "red", N.arc(0, 0, 5.2, 0, 180, 12), 0.22, True, False, 0.4)
    sun.ghost().prism("enamel_yellow", [(8 * math.cos(math.pi * i / 14), 8 * math.sin(math.pi * i / 14)) for i in range(15)], "y", -0.2, 0.3)
    # Ticket booths, turnstiles and the way
    for x in (a - 12, b + 10):
        k.put("TicketBooth", x, 34, 0, 0)
    for i in range(3):
        k.put("Barrier", a + 6 + i * 22, 60 + i * 9, 0, 14 * i)
    for x in (a - 20, b + 16):
        k.put("RoadBlock", x + (3 if x < a else 0), 56, 0, 6)
    k.put("Car0", m - 4, 86, 0, 190)
    k.put("Bin", a - 4, 33)
    k.put("Cone", m + 8, 50)
    k.put("Cone", m + 6, 55, 0, 30)
    shell.loot(k, "BunkChest", b + 14, 74, 0, 60)


def yard(k):
    """Used cars: rows with their prices behind the glass, lines of little flags and a small office."""
    parts.plate(k, "sidewalk", 0, 0, 132, 26, -0.6, 0)
    k.box("asphalt", 0, 26, -0.6, SHOW[0], 110, 0)
    k.box("asphalt", SHOW[0], SHOW[1] + SHOW[3], -0.6, 132, 110, 0)
    parts.plate(k, "sidewalk", 250, 0, 386, 26, -0.6, 0)
    k.box("asphalt", 250, 26, -0.6, WORK[0], 110, 0)
    k.box("asphalt", WORK[0] + WORK[2], 26, -0.6, 386, 110, 0)
    k.box("asphalt", WORK[0], WORK[1] + WORK[3], -0.6, WORK[0] + WORK[2], 110, 0)
    names = ("Car0", "Wagon1", "Car3", "Car4", "Wagon0", "Car1", "Pickup0")
    for i in range(7):
        if i == 4:
            continue
        k.put(names[i], 14 + i * 11, 12.4, 0, 180 + (i * 37) % 9 - 4)
    g = k.ghost()
    cols = ("cloth_pink", "cloth_yellow", "cloth_blue", "cloth_green")
    for row, y in enumerate((2, 22.6)):
        for i in range(4):
            x = 4 + i * 27
            k.box("steel_grey", x - 0.25, y - 0.25, 0, x + 0.25, y + 0.25, 14)
            if i < 3 and (row, i) != (0, 1):
                pts = [(x + 27 * t, y, 13.6 - 4 * 1.6 * t * (1 - t)) for t in np.linspace(0, 1, 10)]
                for a, b in zip(pts, pts[1:]):
                    g.beam("p_black", a, b, 0.08)
                    u, v = np.array(a), np.array(b)
                    shell.both(k, cols[int(a[0]) % 4], [tuple(u + (v - u) * 0.15), tuple(u + (v - u) * 0.85), tuple((u + v) / 2 - (0, 0, 1.6))], [(0, 1, 2)])
    k.put("Car2", 20, 96, 0, 92)
    k.put("Wreck1", 60, 98, 0.35, 10)
    k.put("Dumpster", 100, 106, 0, 0)
    k.put("Tyres", 122, 100)
    shell.loot(k, "ToolCart", 112, 90, 0, 20)
    shell.dune(k, 34, 88, 52, 108, 2, (0, 1), 4)
    # Before and behind the garage
    k.put("Wreck2", 300, 12, 0.35, 8)
    k.put("Pickup0", 272, 12, 0, 176)
    k.put("TyreWall", 330, 21)
    k.put("Planter", 350, 16)
    k.put("Container1", 262, 101)
    k.put("Wreck0", 296, 100, 0.35, -12)
    k.put("WireCoil", 330, 100, 0, 20)
    k.put("CratePile", 350, 100)
    k.put("Generator", 366, 100)
    shell.loot(k, "MilitaryCrate", 318, 98, 0, 80)


def build(k):
    library(k.store)
    x, y, w, d = P.LOTS["motors"]
    k = k.of("Nova Motors").to(x + w, y + d, P.KERB, 180)
    a = showroom(k.to(SHOW[0], SHOW[1]))
    b = workshop(k.of("Big Torque Garage").to(WORK[0], WORK[1]))
    gate(k.of("Sundown Speedway entrada"))
    yard(k.of("Patio de autos"))
    return a, b
