"""Prairie Mart, the supermarket of the houses, with its laundry, its hardware shop and its parking. Frame: 173 by 160; its front (-y) is the north."""

import numpy as np

import crown
import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell


def library(store):
    if "Trolley" in store.props:
        return
    p = kit.prop(store, "Trolley").ghost()
    for a, b, z0, z1 in ((-1.0, 1.0, 1.6, 3.4),):
        for x in (a, b):
            p.box("steel_grey", x - 0.06, -1.6, z0, x + 0.06, 1.4, z1)
        p.box("steel_grey", a, -1.66, z0, b, -1.54, z1)
        p.box("steel_grey", a, 1.34, z0, b, 1.46, z1 + 0.4)
        p.box("steel_grey", a, -1.6, z0 - 0.1, b, 1.4, z0)
    p.rod("p_red", (-1.1, 2.1, 3.9), (1.1, 2.1, 3.9), 0.13, sides=6)
    for x in (-0.95, 0.95):
        p.beam("steel_dark", (x, 1.4, 3.4), (x, 2.1, 3.9), 0.12)
        p.beam("steel_dark", (x, 1.4, 1.6), (x, 1.7, 0.6), 0.14)
        p.beam("steel_dark", (x, 1.7, 0.6), (x, -1.4, 0.6), 0.14)
        for y in (-1.3, 1.6):
            p.rod("tyre", (x - 0.1, y, 0.32), (x + 0.1, y, 0.32), 0.32, sides=8)
    p.collide(-1.1, -1.7, 0, 1.1, 1.9, 3.6)
    p = kit.prop(store, "Checkout").ghost()
    p.box("enamel_cream", -1.7, -5, 0, 1.0, 5, 3.4)
    p.box("tyre", -1.4, -4.6, 3.4, 0.7, 1.6, 3.5)
    p.box("chrome_old", -1.8, -5.1, 3.2, 1.1, 5.1, 3.42)
    p.box("enamel_dark", -0.9, 2.4, 3.4, 0.7, 3.8, 4.8)
    p.box("p_red", -1.75, -5.05, 0.8, 1.05, 5.05, 1.4)
    p.rod("chrome_old", (-1.3, 4.4, 3.4), (-1.3, 4.4, 8), 0.1, sides=6)
    p.box("bulb_off", -1.9, 4.1, 7.4, -0.7, 4.7, 8.6)
    p.collide(-1.8, -5.1, 0, 1.1, 5.1, 3.5)
    p = kit.prop(store, "Washer").ghost()
    p.box("enamel_cream", -1.6, -3, 0, 1.6, 0, 5)
    p.box("steel_dark", -1.5, -3.05, 4.1, 1.5, -2.95, 4.8)
    p.rod("chrome_old", (0, -3.15, 2.3), (0, -2.9, 2.3), 1.15, sides=14)
    p.rod("enamel_dark", (0, -3.2, 2.3), (0, -3.0, 2.3), 0.85, sides=14)
    p.box("p_yellow", 0.7, -3.12, 4.25, 1.2, -3, 4.65)
    p.collide(-1.6, -3, 0, 1.6, 0, 5)


def parking(k):
    k.box("asphalt", 2, 2, -0.4, 171, 64, 0.02)
    g = k.ghost()
    for i in range(14):
        x = 24 + i * 10
        if i % 9 != 4:
            parts.line(g, "paint_white", (x, 40), (x, 58), 0.4, 0.05)
            parts.line(g, "paint_white", (x, 14), (x, 32), 0.4, 0.05)
    rng = np.random.default_rng(3)
    for x, y, n, yaw in ((29, 49, "Wagon0", 2), (59, 49, "Car1", 184), (79, 50, "Pickup0", -4), (119, 49, "Car4", 180), (39, 23, "Car2", 176), (99, 23, "Wagon1", 6), (139, 22, "Car0", 182)):
        k.put(n, x, y, 0.32, yaw)
    k.put("Wreck2", 112, 27, 0.4, 70)
    for x in (14, 86, 160):
        k.put("StreetLamp", x, 34, 0, 0 if x < 100 else 180)
    for x, y in ((68, 36), (90, 12), (126, 36), (52, 30)):
        k.put("Trolley", x, y, 0.02, rng.uniform(0, 360))
    k.to(74, 24, 1.1).tilt(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.0]])).put("Trolley", 0, 0, 0)
    q = k.to(16, 48, 0)
    for x in (-3, 3):  # Where the trolleys are left
        parts.rail(q, [(x, -7), (x, 7)], 0, 3.4, "enamel_teal", 2, 7)
    for i in range(4):
        q.put("Trolley", 0, -5 + i * 2.6, 0.02, 0)
    t = k.to(8, 9, 0)  # The totem at the street
    for x in (-3.4, 3.4):
        t.box("steel_dark", x - 0.4, -0.4, -0.3, x + 0.4, 0.4, 26)
    t.ghost().box("enamel_red", -5.4, -0.8, 17, 5.4, 0.8, 27)
    for yaw in (0, 180):
        f = t.to(0, 0, 0, yaw)
        N.letters(f, "PRAIRIE", 0, 22.6, 2.4, "amber", "COOPER", 0.8, 3 + yaw, y=-1.0)
        N.letters(f, "MART", 0, 18.4, 3.0, "white", "COOPER", 0.8, 5 + yaw, y=-1.0)
    for x, y in ((152, 9), (30, 7), (100, 8)):
        k.put("Planter", x, y)
    k.put("Dumpster", 64, 159.4)
    shell.dune(k, 140, 40, 168, 62, 2.2, (1, 0), 4, z=0)


def market(k):
    w, d, h = 112, 78, 20
    s = shell.Shell(k, w, d, (0, h), lambda n, side: "stucco_yellow" if side else "tower_white", 1.0, 131)
    s.stairwell(w - 12, d - 23, 1, 1, "plaster_worn", "Escalera", True, skin="stucco_yellow")
    shop = s.room(1, "Supermercado", 0, 0, w, 50, "paper_white", "lino", "ceil", (5, 3), "Downlight", skirt=None)
    store = s.room(1, "Almacén", 0, 50, 46, d, "plaster_worn", "core", "ceil_dark", (3, 1), "Downlight")
    cold = s.room(1, "Cámara fría", 46, 50, 66, d, "tile_white", "tile_floor", "ceil", (1, 1), "Downlight", skirt=None)
    office = s.room(1, "Oficina", 66, 50, 84, d, "paper_cream", "lino", "ceil", (1, 1), "Downlight")
    way = s.room(1, "Paso", 84, 50, 100, d, "plaster_worn", "lino", "ceil", (1, 1), "Downlight")
    s.room(1, "Rellano", 100, 50, w, d - 23, "plaster_worn", "lino", "ceil", (0, 0), skirt=None)
    s.door(1, "x", 50, 106, 6, 9.4, "DoorGrey", 80)
    s.door(1, "x", d - 23, 106, 6, 9.4, None)
    s.door(1, "x", 0, 34, 12, 11, None, trim="chrome_old")
    s.door(1, "x", 0, 78, 12, 11, None, trim="chrome_old")
    s.door(1, "x", 50, 22, 8, 10, "DoorGrey", 80, True)
    s.door(1, "x", 50, 92, 6, 9.4, "DoorGrey", 75)
    s.door(1, "y", 46, 60, 6, 9.4, "DoorGrey", 70)
    s.door(1, "y", 84, 62, 5.4, 9, "DoorWood", 75)
    s.door(1, "x", d, 14, 12, 11, None)
    s.door(1, "x", d, 92, 5.4, 9, "DoorGrey", 65)
    for c, st in ((14, 2), (56, 1), (99, 3)):
        s.window(1, "x", 0, c, 20, 10, 1.6, st, 5, 1, "chrome_old")
    s.window(1, "x", d, 75, 8, 5, 4, 2, 2, 1)
    s.build("roof_tar", 3, "limestone")
    q = s.inside(shop)
    for i in range(5):  # The aisles
        x = 12 + i * 12
        for j in range(3):
            if (i, j) in ((1, 2), (3, 0)):
                continue
            for e in (0, 180):
                q.put(f"ShopShelf{(i + j) % 3}", x, 24 + j * 8.2, 0, 90 + e)
    q.to(48, 24.2, 1.0).tilt(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])).put("ShopShelf1", 0, 0, 0)
    for i in range(4):
        q.put("Checkout", 44 + i * 7 if i < 4 else 0, 10.5, 0, 0)
    for i in range(6):
        fit.put(s, shop, "E", 8 + i * 5.2, "DrinkFridge")
    for a in (70, 74.4):
        fit.put(s, shop, "N", a, "IceBox")
    fit.put(s, shop, "W", 10, "NewsBoxes")
    for i, a in enumerate((8, 34, 43, 52, 61)):
        fit.put(s, shop, "N", a, ("PantryShelf", "ShopShelf2")[i % 2])
    for x, y, c in ((84, 18, "cloth_green"), (84, 27, "p_yellow"), (94, 22, "p_red")):  # Of the vegetables, dry since long
        q.box("wood_dark", x - 4, y - 2.4, 0, x + 4, y + 2.4, 2.6)
        for a, b in ((-2, 0), (2, 0)):
            q.box("beam_wood", x + a - 1.8, y - 2.1, 2.6, x + a + 1.8, y + 2.1, 3.3)
        q.ghost().box(c, x - 4.1, y - 2.5, 1.6, x + 4.1, y - 2.4, 2.4)
    for x, y, yaw in ((30, 12, 30), (36, 16, 80), (70, 20, 10), (92, 9, 200)):
        q.put("Trolley", x, y, 0, yaw)
    for i, (x, words, c) in enumerate(((12, "BREAD", "amber"), (36, "CANS", "cyan"), (60, "SOAP", "pink"), (88, "FRESH", "lime"))):
        q.ghost().box("enamel_dark", x - 5, 19, 12.4, x + 5, 19.3, 15.4)
        for e in (-4, 4):
            q.ghost().rod("steel_dark", (x + e, 19.15, 15.4), (x + e, 19.15, h - 1.2), 0.08, sides=4)
        N.letters(q, words, x, 12.9, 2, c, "ROCK", 0.8, i, y=18.9)
    fit.rubble(s, shop, 5, 26, "ceil")
    fit.loot(s, shop, "W", 26, "VendingMachine")
    fit.loot_free(s, shop, 66, 34, "WoodenCrate", 20)
    for a, n in ((8, "SupplyRack"), (36, "SupplyRack")):
        fit.put(s, store, "N" if a > 20 else "W", a if a > 20 else 9, n)
    q = s.inside(store)
    q.put("Pallet", 30, 9)
    q.put("CratePile", 30, 9, 0.6)
    q.put("Forklift", 14, 12, 0, 160)
    fit.loot(s, store, "E", 20, "WoodenCrate")
    fit.loot(s, store, "N", 27, "ToolCart")
    for a in (6, 13):
        fit.put(s, cold, "E", a + 4, "HeavyRack") if a < 10 else None
    fit.put(s, cold, "N", 9, "SupplyRack")
    fit.loot(s, cold, "W", 21, "MilitaryCrate")
    s.inside(office).put("OfficeDesk", 8, 18)
    s.inside(office).put("Chair", 8, 21.6)
    fit.loot(s, office, "W", 6, "FilingCabinet")
    fit.loot(s, office, "S", 9, "WeaponCabinet")
    fit.put(s, office, "E", 22, "ServerRack")
    fit.loot(s, way, "W", 22, "Locker")
    # The front
    f = k.ghost()
    f.prism("enamel_red", [(20, h - 3), (92, h - 3), (92, h + 9), (74, h + 13), (38, h + 13), (20, h + 9)], "y", -1.4, 0)
    N.letters(k, "PRAIRIE MART", 56, h + 1.6, 6.4, "amber", "COOPER", 0.8, 9, y=-1.7)
    N.letters(k, "GOOD FOOD EVERY DAY", 56, h - 1.8, 2.2, "white", "ROCK", 0.75, 3, y=-1.7)
    N.bulbs(k, [(20.6, h - 2.6), (20.6, h + 8.6), (38.4, h + 12.4), (73.6, h + 12.4), (91.4, h + 8.6), (91.4, h - 2.6)], 2, 0.3, 4, 0.5, -1.7)
    k.box("slab", 0, -10, -0.8, w, -1, 0)
    k.box("roof_sheet", 0, -10, 13, w, -1, 13.6)
    for x in (1, 27, 56, 85, w - 1):
        k.box("enamel_teal", x - 0.5, -9.6, 0, x + 0.5, -8.6, 13)
    k.put("NewsBoxes", 46, -1, 0)
    t = k.to(0, 0, h)
    crown.box(t.to(30, 44, 0))
    crown.box(t.to(62, 58, 0))
    shell.loot(t, "AmmoBox", 80, 40, 0, 10)
    shell.loot(t, "MilitaryCrate", 14, 60, 0, 30)
    return s


def shops(k):
    """A laundry and a hardware shop side by side."""
    w, d, h = 50, 46, 14
    s = shell.Shell(k, w, d, (0, h), lambda n, side: "stucco_teal", 0.9, 141)
    wash = s.room(1, "Lavandería", 0, 0, 25, 34, "tile_white", "tile_floor", "ceil", (1, 2), "Downlight", skirt=None)
    back = s.room(1, "Cuarto de máquinas", 0, 34, 25, d, "plaster_worn", "core", "ceil_dark", (1, 1), "Downlight")
    tool = s.room(1, "Ferretería", 25, 0, w, 30, "plaster_worn", "floor_wood", "ceil", (1, 2), "Downlight")
    keep = s.room(1, "Bodega", 25, 30, w, d, "plaster_worn", "core", "ceil_dark", (1, 1), "Downlight")
    s.door(1, "x", 0, 18, 6, 9.4, "DoorWhite", 70)
    s.door(1, "x", 0, 32, 6, 9.4, "DoorWood", 70)
    s.door(1, "x", 34, 20, 5, 9, "DoorGrey", 75)
    s.door(1, "x", 30, 45, 5, 9, "DoorGrey", 75)
    s.door(1, "x", d, 38, 5.4, 9, "DoorGrey", 60)
    s.window(1, "x", 0, 8, 11, 8, 1.8, 2, 3, 1, "chrome_old")
    s.window(1, "x", 0, 42, 11, 8, 1.8, 3, 3, 1, "chrome_old")
    s.build("roof_tar", 2.4, "limestone")
    q = s.inside(wash)
    for i in range(7):
        if i != 3:
            fit.put(s, wash, "W", 6 + i * 3.7, "Washer")
    for i in range(5):
        fit.put(s, wash, "E", 10 + i * 3.7, "Washer")
    q.put("PlasticSeats", 12, 20)
    q.put("RoundTable", 12, 27)
    fit.loot(s, wash, "N", 13, "WoodenCrate")
    fit.loot(s, back, "W", 5, "ToolCart")
    fit.put(s, back, "N", 14, "Conduit")
    fit.put(s, tool, "E", 9, "PartsWall")
    fit.put(s, tool, "E", 21, "PartsWall")
    fit.put(s, tool, "N", 6, "WallShelf", z=2.4)
    s.inside(tool).put("PartsRack", 11, 17, 0, 90)
    s.inside(tool).put("Counter", 5, 24, 0, 90)
    fit.loot(s, tool, "W", 14, "Locker")
    fit.put(s, keep, "W", 7, "GearShelf")
    fit.loot(s, keep, "E", 8, "MilitaryCrate")
    fit.loot(s, keep, "N", 5, "AmmoBox")
    for x, words, c, font in ((12.5, "SPIN & DRY", "cyan", "BRUSH"), (37.5, "HANDY TOOLS", "amber", "ROCK")):
        k.ghost().box("enamel_dark", x - 11, -0.7, 11.4, x + 11, 0, 16.6)
        N.letters(k, words, x, 12.6, 2.6, c, font, 0.85, int(x), y=-0.9)
    k.box("slab", 0, -8, -0.8, w, -0.9, 0)
    return s


def build(k):
    library(k.store)
    x, y, w, d = P.LOTS["market"]
    k = k.of("Prairie Mart").to(x + w, y + d, 0, 180)
    parking(k.of("Prairie Mart aparcamiento"))
    return market(k.to(4, 76, P.KERB)), shops(k.of("Lavandería y ferretería").to(119, 76, P.KERB))
