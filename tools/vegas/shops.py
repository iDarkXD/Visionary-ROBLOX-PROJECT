"""The block of shops: souvenirs, magic and costumes, games, records and a laundry, with flats over them. Its long side looks to Lantern Street."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell

W, D = 84, 150
UP, TOP = 18, 32


def flat(s, r, seed):
    """A flat of one room: kitchen, bed, sofa and what was left."""
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = r.box
    w, d = x1 - x0, y1 - y0
    fit.put(s, r, "W", 5, "KitchenSink")
    fit.put(s, r, "W", 12.4, "Oven")
    fit.put(s, r, "W", 18, "Fridge")
    fit.put(s, r, "E", d - 8, f"HotelBed{seed % 3}")
    fit.put(s, r, "E", d - 13, "BedsideTable")
    fit.put(s, r, "E", 6, "Television")
    c = s.inside(r)
    c.put("Couch", w - 13, 6.4, 0, 90)
    c.put("CoffeeTable", w - 8.4, 6.2, 0, 90)
    c.put("RoundTable", 10, d - 7)
    for j in range(2):
        c.to(10, d - 7, 0, 80 + j * 170).put("DinerChair", 0, 2.8)
    fit.loot(s, r, "N" if d > 42 else "W", 4 if d > 42 else 24, ("Locker", "BunkChest", "WoodenCrate")[seed % 3])
    fit.put(s, r, "E", d / 2, "Wardrobe")
    fit.rubble(s, r, seed, 10, "ceil")


def build(k):
    x, y, w, d = P.LOTS["shops"]
    k = k.of("Tiendas").to(x + w - 1.2, y + d, P.KERB, 180)
    s = shell.Shell(k, W, D, (0, UP, TOP), lambda n, side: "brick_red" if n == 2 else "stucco_yellow", 1.1, 71)
    s.outline[2] = (0, 0, W, 106)
    gifts = s.room(1, "Souvenir City", 0, 0, 44, 44, "paper_pink", "terrazzo_cream", "ceil", (3, 3), "Downlight")
    magic = s.room(1, "Mystic Trunk", 44, 0, W, 44, "paper_violet", "carpet_star", "ceil_dark", (2, 2), "Globe")
    game = s.room(1, "Pixel Palace", 0, 44, 62, 82, "paper_night", "carpet_star", "ceil_dark", (0, 0), skirt="p_teal")
    music = s.room(1, "Rattlesnake Records", 0, 82, 62, 116, "brick_paint", "floor_wood", "ceil", (3, 2), "Globe")
    wash = s.room(1, "Suds Laundry", 0, 116, 62, D, "tile_white", "tile_pool", "ceil", (3, 2), "Downlight", skirt=None)
    hall = s.room(1, "Portal", 62, 44, W, 60, "paper_cream", "tile_floor", "ceil", (1, 1), "Downlight", clear=13)
    s.stairwell(62, 60, 1, 2, "paper_white", "Escalera", True, {1: 2}, skin="brick_red")
    store = s.room(1, "Almacén", 74, 60, W, 106, "block", "epoxy_dark", None, (1, 2), "Globe")
    load = s.room(1, "Muelle", 62, 106, W, D, "block", "epoxy_dark", None, (1, 2), "Globe")
    s.door(1, "x", 0, 22, 8, 10, "DoorWhite", 78, True, trim="p_pink")
    s.door(1, "x", 0, 64, 8, 10, "DoorWood", 70, True, trim="p_violet")
    s.door(1, "x", 44, 34, 6, 9.2, "DoorGrey", 75)
    s.door(1, "x", 44, 73, 6, 9.2, "DoorWood", 75)
    s.door(1, "y", 62, 52, 6, 9.2, "DoorGrey", 75)
    s.door(1, "y", 0, 63, 9, 10, "DoorWhite", 78, True, trim="p_teal")
    s.door(1, "y", 0, 99, 8, 10, "DoorWood", 72, True, trim="p_red")
    s.door(1, "y", 0, 133, 8, 10, "DoorWhite", 60, True, trim="p_blue")
    s.door(1, "y", 62, 124, 6, 9.2, "DoorGrey", 80)
    s.door(1, "x", 60, 79, 6, 9.2, "DoorGrey", 60)
    s.door(1, "x", 60, 68, 5.4, 9.2, "DoorGrey", 75, trim="steel_red")
    s.door(1, "x", 106, 79, 6, 9.2, "DoorGrey", 60)
    s.door(1, "x", D, 73, 9, 11, "DoorGrey", 75, True)
    s.door(1, "y", W, 52, 7, 9.6, "DoorGrey", 65, True)
    for c in (8.5, 35.5):
        s.window(1, "x", 0, c, 14, 9, 2, 1 if c < 20 else 2, 3, 1, "p_pink")
    for c in (51, 77):
        s.window(1, "x", 0, c, 11, 9, 2, 2 if c < 60 else 1, 2, 1, "p_violet")
    for c, m, st in ((12, "p_pink", 1), (30, "p_pink", 0), (51, "p_teal", 2), (75, "p_teal", 1), (88, "p_red", 1), (110, "p_red", 3), (123, "p_blue", 2), (143, "p_blue", 1)):
        s.window(1, "y", 0, c, 10, 9, 2, st, 2, 1, m)
    way = s.room(2, "Pasillo de los pisos", 0, 52, W, 60, "paper_cream", "carpet_sand", "ceil", (6, 1), "Downlight", dado="panel_wood")
    flats = [s.room(2, f"Piso {i + 1}", a, 0, b, 52, ("paper_cream", "paper_pink", "paper_teal")[i], "floor_wood", "ceil", (2, 2), "Globe") for i, (a, b) in enumerate(((0, 28), (28, 56), (56, W)))]
    flats += [s.room(2, f"Piso {i + 4}", a, 60, b, 106, ("paper_teal", "paper_cream")[i], "floor_wood", "ceil", (2, 2), "Globe") for i, (a, b) in enumerate(((0, 31), (31, 62)))]
    s.room(2, "Trasteros", 74, 60, W, 106, "block", "epoxy_dark", "ceil", (1, 2), "Downlight")
    for i, c in enumerate((14, 42, 70)):
        s.door(2, "x", 52, c, 5.4, 9, "DoorWood", (-75, -30, -80)[i])
    for i, c in enumerate((15, 46)):
        s.door(2, "x", 60, c, 5.4, 9, "DoorWood", (70, 85)[i])
    s.door(2, "x", 60, 68, 5.4, 9, "DoorGrey", 80, trim="steel_red")
    s.door(2, "x", 60, 79, 5.4, 9, "DoorGrey", 80)
    for i, c in enumerate((8, 20, 36, 48, 64, 76)):
        s.window(2, "x", 0, c, 6, 7.4, 2.6, (1, 0, 3, 2, 1, 1)[i], 2, 2, "steel_white")
    for i, c in enumerate((14, 36, 70, 92)):
        s.window(2, "y", 0, c, 6, 7.4, 2.6, (2, 1, 1, 3)[i], 2, 2, "steel_white")
    for i, c in enumerate((15, 46)):
        s.window(2, "x", 106, c, 6, 7.4, 2.6, 1, 2, 2, "steel_white")
    s.build("roof_tar", 3)
    parts.plate(k, "roof_tar", 0, 106, W, D, UP - 1.2, UP + 0.02)  # Of the part with one floor.
    for a, b in (((-1.1, 106), (-1.1, D + 1.1)), ((-1.1, D + 0.55), (W + 1.1, D + 0.55)), ((W + 0.55, D + 1), (W + 0.55, 107))):
        k.wall("stucco_yellow", (max(a[0], -0.55), a[1]), (max(b[0], -0.55), b[1]), UP - 1.2, UP + 2, 1.1)
    for i, r in enumerate(flats):
        flat(s, r, i + 3)
    r = s.named("Trasteros")
    for a in (8, 20, 32):
        fit.put(s, r, "E", a, "SupplyRack")
    fit.loot(s, r, "N", 5, "MilitaryCrate")
    # Souvenirs
    c = s.inside(gifts)
    for i, q in enumerate((9, 18.4)):
        fit.put(s, gifts, "N", q, f"ShopShelf{i}")
    fit.put(s, gifts, "W", 21, "ShopShelf2")
    fit.put(s, gifts, "E", 14, "ShopShelf0")
    fit.put(s, gifts, "E", 24, "ShopShelf1")
    c.put("TeeTable", 14, 16)
    c.put("TeeTable", 14, 27, 0, 5)
    c.put("Gondola", 27, 23, 0, 90)
    c.put("PostcardRack", 7, 9)
    c.put("PostcardRack", 34, 10)
    c.put("HatStand", 21, 10)
    c.put("Counter", 36, 34.6, 0, 180)
    c.put("TillDesk", 36, 36.4, 3.75, 180)
    fit.loot(s, gifts, "W", 38, "VendingMachine")
    fit.rubble(s, gifts, 3, 14, "ceil")
    # Magic and costumes: a trunk of swords, a box with a star, wands
    c = s.inside(magic)
    for i, q in enumerate((14, 26)):
        c.put("CostumeRail", 9, q, 0, 90)
        c.put("CostumeRail", 15, q, 0, 90)
    fit.put(s, magic, "E", 14, "ShopShelf1")
    fit.put(s, magic, "E", 24, "ShopShelf2")
    fit.put(s, magic, "N", 8, "MakeupTable")
    c.box("p_violet", 24.6, 31, 0, 29.4, 35.8, 8.6)
    N.tube(c.to(27, 30.8), "amber", N.star(0, 4.6, 1.8), 0.12, True, True)
    c.put("HatStand", 22, 12)
    c.put("Counter", 24, 21, 0, 90)
    fit.loot(s, magic, "N", 37, "WoodenCrate")
    # Games
    fit.machines(s, game, "N", 1, 55, 8, 0.45, ("Arcade", "Arcade", "Pinball"))
    fit.machines(s, game, "S", 1, 28, 9, 0.45, ("Racer", "Arcade"))
    fit.machines(s, game, "S", 40, 56, 10, 0.4, ("Hoops",))
    fit.island(s, game, 26, 19, 7, 4, 0.45, "x")
    fit.put(s, game, "E", 26, "PlushShelf")
    c = s.inside(game)
    for i, q in enumerate((12, 31, 50)):
        N.sprite(s.side(game, "N", q), ("fish", "cactus", "car")[i], 0, 10, 5, -0.12, i != 1)
        c.put(("TubeCyan", "TubePink", "TubeDead")[i], q, 19, 15.6)
        for e in (-3, 3):
            c.ghost().rod("steel_dark", (q + e, 18.9, 15.6), (q + e, 18.9, 16.6), 0.06, sides=4)
    fit.loot(s, game, "E", 34, "VendingMachine")
    # Records
    c = s.inside(music)
    for i in range(4):
        f = c.to(16 + i * 11, 14, 0, 90)
        f.box("wood_dark", -6, -1.6, 0, 6, 1.6, 2.6)
        for j in range(16):
            for e in (-1, 1):
                f.ghost().box(("p_red", "p_blue", "p_yellow", "p_teal", "p_black", "p_white")[(j * 5 + i + e) % 6], -5.6 + j * 0.7, min(e * 0.2, e * 1.4), 2.6, -5.4 + j * 0.7, max(e * 0.2, e * 1.4), 3.8)
    for i in range(6):
        N.panel(s.side(music, "N", 6 + i * 10), ("p_red", "p_teal", "p_yellow")[i % 3], [(-2, 6), (2, 6), (2, 10), (-2, 10)], -0.15, 0)
        s.side(music, "N", 6 + i * 10).ghost().rod("p_black", (0, -0.2, 8), (0, -0.15, 8), 1.5, sides=16)
    fit.put(s, music, "E", 7, "Jukebox")
    fit.put(s, music, "N", 20, "SpeakerStack")
    c.put("DrumSet", 52, 27, 0, -120)
    c.put("Counter", 10, 29, 0, 180)
    fit.loot(s, music, "W", 28, "FilingCabinet")
    fit.loot(s, music, "N", 40, "WoodenCrate")
    # Laundry
    for i in range(8):
        q = s.side(wash, "N", 6 + i * 6)
        machine(q, i)
    for i in range(6):
        machine(s.side(wash, "S", 14 + i * 6), i + 3)
    c = s.inside(wash)
    c.put("PlasticSeats", 24, 18)
    c.put("PlasticSeats", 38, 19, 0, 180)
    c.put("TeeTable", 52, 17, 0, 90)
    fit.loot(s, wash, "E", 28, "VendingMachine")
    fit.loot(s, wash, "S", 53, "WallMedkit")
    # Behind
    fit.put(s, store, "E", 10, "PantryShelf")
    fit.put(s, store, "E", 20, "PantryShelf")
    fit.put(s, store, "E", 31, "SupplyRack")
    fit.loot(s, store, "W", 40, "ToolCart")
    c = s.inside(load)
    c.put("CratePile", 13, 40, 0, 10)
    c.put("Pallet", 18, 28)
    fit.loot(s, load, "E", 12, "WoodenCrate")
    fit.loot(s, load, "E", 20, "MilitaryCrate")
    fit.put(s, load, "W", 30, "HeavyRack")
    signs(k)
    # Yard
    parts.plate(k, "asphalt", 0, D + 1.2, W, 206, -0.6, 0)
    k.put("Dumpster", 60, 156, 0, 180)
    k.put("Wagon0", 24, 178, 0, 95)
    k.put("Trashbags", 50, 155)
    shell.dune(k, 0, 186, 50, 206, 4, (0, 1), 3)
    return (s,)


def machine(q, i):
    q.box("p_white", -2.4, -3, 0, 2.4, 0, 4.4, 0.1)
    q.ghost().rod("chrome", (0, -3.08, 2.2), (0, -3, 2.2), 1.4, sides=14)
    q.ghost().rod("window_dark" if i % 3 else "cloth_blue", (0, -3.14, 2.2), (0, -3.06, 2.2), 1.05, sides=14)
    q.ghost().box("p_blue", -2.2, -3.06, 3.8, 2.2, -3, 4.3)


def signs(k):
    g = k.ghost()
    for a, b, words, m, color, font in ((0, 44, "SOUVENIR CITY", "enamel_pink", "amber", "COOPER"), (45, 84, "MYSTIC TRUNK", "enamel_violet", "cyan", "HARLOW")):
        f = k.to((a + b) / 2, -1.2, 12.4)
        f.ghost().box(m, -(b - a) / 2 + 1, -0.5, 0, (b - a) / 2 - 1, 0, 4.6)
        N.letters(f, words, 0, 1.1, 3.2, color, font, 0.75, a, y=-0.55)
        N.bulbs(f.to(0, -0.6), [(-(b - a) / 2 + 2, 0.4), ((b - a) / 2 - 2, 0.4)], 1.8, 0.25, a)
        awning(k.to((a + b) / 2, -1.1, 12.2), b - a - 4, ("cloth_pink", "cloth_white") if a == 0 else ("velvet_violet", "cloth_yellow"))
    for a, b, words, m, color, font in ((45, 81, "PIXEL PALACE", "enamel_dark", "lime", "BAUHAUS"), (83, 115, "RATTLESNAKE RECORDS", "enamel_red", "amber", "ROCK"), (117, 149, "SUDS LAUNDRY", "enamel_blue", "white", "BRUSH")):
        f = k.to(-1.2, (a + b) / 2, 12.4, -90)
        f.ghost().box(m, -(b - a) / 2 + 1, -0.5, 0, (b - a) / 2 - 1, 0, 4.6)
        N.letters(f, words, 0, 1.2, 3.1 if len(words) < 15 else 2.1, color, font, 0.75, a, y=-0.55)
        awning(k.to(-1.1, (a + b) / 2, 12.2, -90), b - a - 4, {45: ("p_teal", "p_black"), 83: ("velvet", "cloth_sand"), 117: ("cloth_blue", "cloth_white")}[a])
    # A blade sign at the corner, for who comes from the roundabout.
    N.blade(k.to(-4.2, 40, 17, 0), 26, 5.4, "GAMES", "enamel_teal", "pink", "BAUHAUS", 4)
    g.beam("steel_dark", (-4.2, 40, 22), (-1, 40, 22), 0.4)
    g.beam("steel_dark", (-4.2, 40, 38), (-1, 40, 38), 0.4)


def awning(f, w, mats_):
    """Cloth over the windows, with stripes; a strip or two are missing."""
    n = max(4, round(w / 3))
    for i in range(n):
        if i in (3, n - 2):
            continue
        a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        shell.both(f, mats_[i % 2], [(a, 0, 0), (b, 0, 0), (b, -5, -2), (a, -5, -2), (b, -5, -3), (a, -5, -3)], [(0, 3, 2, 1), (3, 5, 4, 2)])
    for x in (-w / 2, 0, w / 2):
        f.ghost().beam("steel_dark", (x, 0, -2.4), (x, -5, -2.05), 0.12)
        f.ghost().beam("steel_dark", (x, 0, 0), (x, -5, -2.05), 0.12)
