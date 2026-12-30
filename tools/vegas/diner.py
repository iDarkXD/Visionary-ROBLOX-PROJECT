"""Sunny Spur Diner: a wagon of chrome, as those of the fifties, with its kitchen. And the petrol station with its shop, Rattler Gas."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import props
import shapes
import shell
from shell import Door


def diner(k):
    x, y, w, d = P.LOTS["diner"]
    k = k.of("Cafetería").to(x + w, y + d - 6, P.KERB, 180)  # Its front, to the boulevard, is at local y = 0.
    k = k.to(12, 8)
    s = shell.Shell(k, 62, 43, (0, 14.5), "enamel_cream", 1.0, 3)
    hall = s.room(1, "Salón", 0, 0, 62, 26, "p_white", "terrazzo_pink", "ceil", (5, 2), "Globe", skirt="chrome", dado="p_red", dark=0.3)
    cook = s.room(1, "Cocina", 0, 26, 32, 43, "tile_white", "tile_floor", "ceil", (2, 1), "Downlight", skirt=None)
    wc = s.room(1, "Baños", 32, 26, 47, 43, "tile_white", "tile_teal", "ceil", (1, 1), "Downlight", skirt=None)
    store = s.room(1, "Despensa", 47, 26, 62, 43, "paper_white", "epoxy_dark", "ceil", (1, 1), "Downlight")
    s.door(1, "x", 0, 31, 8, 9.2, "DoorWhite", 75, True, trim="chrome")
    s.door(1, "x", 26, 8, 4.6, 9, None, trim="chrome")
    s.door(1, "x", 26, 42, 5.4, 9, "DoorWhite", 70, trim="chrome")
    s.door(1, "x", 26, 56, 5.4, 9, "DoorWood", 80, trim="chrome")
    s.door(1, "x", 43, 20, 5.6, 9.2, "DoorGrey", 70)
    s.window(1, "x", 26, 19, 11, 3.4, 4.2, 2, 1, 1, "chrome")  # The hatch of the kitchen.
    for i, c in enumerate((6.5, 14.5, 22, 40, 47.5, 55.5)):
        s.window(1, "x", 0, c, 6.6, 6.2, 3.6, (1, 0, 2, 1, 0, 1)[i], 2, 1, "chrome")
    for q, st in ((0, 1), (62, 2)):
        s.window(1, "y", q, 9, 12, 6.2, 3.6, st, 3, 1, "chrome")
    s.build("roof_tar", 0)
    g = k.ghost()
    # Its skin: bands of chrome, round corners and an edge of neon.
    for z, h, m in ((0.4, 0.5, "chrome"), (1.6, 0.35, "enamel_red"), (2.4, 0.35, "enamel_red"), (10.4, 0.4, "chrome"), (11.2, 0.4, "chrome")):
        for a, b, holes in (((-1, -1.05), (63, -1.05), [(28, 36, 0, 9.2)]), ((63.05, -1), (63.05, 44), []), ((-1.05, 44), (-1.05, -1), [])):
            g.wall(m, a, b, z, z + h, 0.16, holes)
    g.prism("enamel_teal", [(-3, -4), (65, -4), (66, -3), (66, 45), (-4, 45), (-4, -3)], "z", 13.3, 14.7)
    N.tube(k.to(0, -4.2, 0), "pink", [(-3, 14), (65, 14)], 0.16)
    N.tube(k.to(66.2, 0, 0, 90), "pink", [(-3, 14), (45, 14)], 0.16, False)
    for i in range(6):
        q = (4, 16, 27, 35, 46, 58)[i]
        g.rod("chrome", (q, -3.4, 0), (q, -3.4, 13.4), 0.18, sides=8)
        k.collide(q - 0.2, -3.6, 0, q + 0.2, -3.2, 13)
    # The sign over the roof, on a post of steel: a spur with the sun.
    t = k.to(31, -2, 14.6)
    for q in (-12, 0, 12):
        t.ghost().beam("steel_dark", (q, 0.6, 0), (q, 0.6, 9), 0.4)
        t.ghost().beam("steel_dark", (q, 0.6, 8), (q, 5, 0), 0.25)
    t.ghost().box("enamel_teal", -17, 0, 2, 17, 0.5, 9.4)
    N.letters(t, "SUNNY SPUR", 0, 5.2, 4.2, "amber", "BRUSH", 0.75, 4, y=-0.05)
    N.letters(t, "DINER", 0, 2.6, 2.4, "pink", "BROADWAY", 0.8, 5, y=-0.05)
    N.tube(t.to(0, -0.2), "cyan", N.rect(33, 6.8, 0, 2.3), 0.14)
    sun = t.to(-21, 0.2, 7)
    sun.ghost().rod("enamel_yellow", (0, 0, 0), (0, 0.5, 0), 3, sides=20)
    for i in range(10):
        a = i * math.pi / 5
        N.tube(sun, "amber", [(3.4 * math.cos(a), 3.4 * math.sin(a)), (5.2 * math.cos(a), 5.2 * math.sin(a))], 0.16, i not in (3, 7))
    sun.ghost().beam("steel_dark", (0, 0.6, -7), (0, 0.6, 2), 0.4)
    # Hall: booths at the windows, the counter with its stools in front of the hatch, and tables.
    for i, c in enumerate((4, 13, 21.5, 41, 49.5, 58)):
        fit.put(s, hall, "S", c, "Booth")
    c = s.inside(hall)
    for i in range(6):
        c.put("Counter", 5 + i * 5, 19.4)
        if i != 3:
            c.put("BarStool", 5 + i * 5, 14.9)
    fit.topple(c, 20.5, 13.6, 0.8, 60, -88, "BarStool")
    c.put("SodaFountain", 6, 19.2, 3.75)
    c.put("CakeStand", 12, 18.2, 3.75)
    c.put("Shaker", 21, 18, 3.75)
    c.put("TillDesk", 30, 18.4, 3.75, 180)
    fit.put(s, hall, "N", 28.5, "MenuBoard", z=8.8)
    fit.put(s, hall, "N", 36, "Jukebox")
    for x, y in ((41, 18.5), (52, 19)):
        c.put("RoundTable", x, y)
        for a in (20, 130, 250):
            c.to(x, y, 0, a).put("DinerChair", 0, 2.7)
    fit.put(s, hall, "E", 20, "DrinkFridge")
    fit.loot_free(s, hall, 36, 9.5, "ToolCart", 40)
    fit.rubble(s, hall, 4, 12, "ceil")
    fit.fallen(s, hall, 33, 7, 2)
    # Kitchen
    for a, n in ((5, "KitchenSink"), (11.5, "Oven")):
        fit.put(s, cook, "N", a, n)
    fit.put(s, cook, "W", 5, "Fridge")
    fit.put(s, cook, "E", 8, "SteelCounter")
    s.inside(cook).put("SteelCounter", 17, 9.3)
    fit.loot(s, cook, "N", 28, "WoodenCrate")
    fit.loot(s, cook, "S", 28.5, "WallMedkit")
    # Toilets and pantry
    fit.restroom(s, wc, "N", 0.6, 3, "W", 5.4)
    fit.put(s, store, "N", 5, "PantryShelf")
    fit.put(s, store, "E", 11, "PantryShelf")
    fit.loot(s, store, "W", 12.5, "FilingCabinet")
    fit.loot(s, store, "W", 6, "Locker")
    s.inside(store).put("Barrel", 12.5, 2.4)
    # Behind and around
    y = k.of("Cafetería")
    y.put("Dumpster", 46, 52, -0.6, 180)
    y.put("Trashbags", 52, 50, -0.6)
    y.put("PicnicTable", -6, 14, -0.5, 80)
    y.put("Parasol0", -6, 14, -0.5)
    shell.dune(y, 24, 44.2, 62, 58, 5, (0, -1), 3, z=-0.6)
    shell.dune(y, -8, 24, -1.2, 46, 4, (1, 0), 5, z=-0.6)
    k.mark("Door", 31, 0, 0)


def gas(k):
    """Rattler Gas: a roof over four pumps, and a shop."""
    x, y, w, d = P.LOTS["gas"]
    k = k.of("Gasolinera").to(x + w, y + d, P.KERB, 180)  # 88 along the boulevard, 90 deep.
    s = shell.Shell(k.to(18, 56), 52, 28, (0, 13), "block", 1.0, 6)
    shop = s.room(1, "Tienda", 0, 0, 36, 28, "paper_white", "lino", "ceil", (3, 2), "Downlight", dado="p_yellow")
    wc = s.room(1, "Aseo", 36, 0, 52, 11, "tile_white", "tile_floor", "ceil", (1, 1), "Downlight", skirt=None)
    back = s.room(1, "Trastienda", 36, 11, 52, 28, "block", "epoxy_dark", None, (1, 1), "WallLamp")
    s.door(1, "x", 0, 18, 8, 9.2, "DoorWhite", 82, True, trim="steel_red")
    s.door(1, "x", 0, 44, 5.4, 9, "DoorGrey", 60)
    s.door(1, "y", 36, 20, 5.4, 9, "DoorGrey", 75)
    s.window(1, "x", 0, 7, 11, 6.4, 3, 2, 2, 1, "steel_red")
    s.window(1, "x", 0, 29, 11, 6.4, 3, 1, 2, 1, "steel_red")
    s.window(1, "y", 0, 14, 12, 5, 4, 3, 2, 1, "steel_red")
    s.build("roof_tar", 2.4)
    fit.free(s, shop, 11, 13, "Gondola", 90)
    fit.free(s, shop, 21, 13.6, "Gondola", 94)
    fit.put(s, shop, "N", 6, "DrinkFridge")
    fit.put(s, shop, "N", 11, "DrinkFridge")
    fit.put(s, shop, "N", 22, "ShopShelf1")
    fit.put(s, shop, "W", 5, "PostcardRack", off=1)
    c = s.inside(shop)
    for i in range(3):
        c.to(29.5, 4 + i * 5, 0, -90).put("Counter", 0, 1.4)
    c.put("TillDesk", 29.4, 8, 3.75, -90)
    fit.loot(s, shop, "E", 14, "AmmoBox")
    fit.loot(s, shop, "N", 30, "VendingMachine")
    fit.rubble(s, shop, 9, 12, "ceil")
    fit.put(s, wc, "N", 4, "Lavatory")
    fit.put(s, wc, "E", 5, "Washstand")
    fit.loot(s, wc, "W", 5, "WallMedkit")
    fit.put(s, back, "N", 5.5, "SupplyRack")
    fit.loot(s, back, "E", 6, "ToolCart")
    fit.loot(s, back, "E", 12.5, "WoodenCrate")
    # The roof of the pumps: it lost a corner.
    z = 17
    for px in (22, 66):
        for py in (14, 34):
            k.box("steel_white", px - 0.7, py - 0.7, 0, px + 0.7, py + 0.7, z)
            k.box("p_red", px - 0.75, py - 0.75, 3, px + 0.75, py + 0.75, 4.2, solid=False)
    k.box("enamel_cream", 10, 4, z, 78, 44, z + 2.6)
    g = k.ghost()
    for a, b in (((9.8, 3.8), (78.2, 3.8)), ((78.2, 3.8), (78.2, 44.2)), ((78.2, 44.2), (9.8, 44.2)), ((9.8, 44.2), (9.8, 3.8))):
        g.wall("enamel_red", a, b, z + 0.5, z + 2.1, 0.2)
    N.tube(k.to(0, 3.5), "amber", [(10, z + 0.2), (60, z + 0.2)], 0.15)
    N.letters(k.to(44, 3.7), "RATTLER GAS", 0, z + 0.62, 1.7, "white", "MAGNETO", 0.7, 2)
    for px in (28, 44, 60):
        for py in (14, 34):
            k.of("Gasolinera").put("PanelLamp", px, py, z)
    for px, py in ((22, 14), (66, 14), (22, 34), (66, 34)):
        k.block("sidewalk", px, py, -0.6, 12, 4.4, 1.0)
        k.put("FuelPump", px + 3.2 * (1 if px < 40 else -1), py, 0.4, 0)
        k.put("Litter" if py < 20 else "Barrel", px - 4.6 * (1 if px < 40 else -1), py, 0.4)
    # The high sign: a rattlesnake of tubes.
    t = k.to(82, 6)
    t.ghost().box("steel_dark", -0.5, -0.5, -0.6, 0.5, 0.5, 34)
    t.collide(-0.5, -0.5, 0, 0.5, 0.5, 34)
    for yaw in (90, -90):
        q = t.to(0, 0, 34, yaw)
        q.ghost().box("enamel_yellow", -8, -0.8, -9, 8, -0.05, 6)
        path = [(-6 + i * 0.5, -5.2 + 1.7 * math.sin(i * 0.9) + i * 0.08) for i in range(22)] + [(5.6, -1.5), (6.4, 0.2), (5.4, 1.2)]
        N.tube(q.to(0, -0.95), "lime", path, 0.3)
        N.letters(q, "RATTLER", 0, 2.8, 2.1, "red", "MAGNETO", 0.8, 3, y=-0.9)
        N.letters(q, "GAS", 0, -8, 2.2, "red", "COOPER", 1, 3, y=-0.9)
    k.put("Car2", 32, 24, -0.6, 90)
    k.put("Pickup0", 60, 24, -0.6, -78)
    k.put("Tyres", 14, 60, -0.6)
    k.put("Barrel", 12.5, 66, -0.6)
    k.put("IceBox", 41, 55, 0)
    shell.dune(k, 70.8, 58, 82, 88, 5, (-1, 0), 9, z=-0.6)


def build(k):
    diner(k)
    gas(k)
