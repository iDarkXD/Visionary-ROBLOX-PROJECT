"""The King Coyote: an arcade that is a street of the old west under a roof, with its saloon of sodas and its show. Behind it, a mini golf."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell

W, D, H = 144, 98, 30


def hall(k):
    s = shell.Shell(k, W, D, (0, H), "board_wall", 1.2, 51)
    main = s.room(1, "Calle del Coyote", 0, 0, 100, D, "paper_night", "board_wall", "ceil_dark", (0, 0), skirt=None)
    bar = s.room(1, "Saloon", 100, 0, W, 60, "board_red", "floor_wood", "board_wall", (2, 3), "Globe", clear=17, skirt="wood_dark")
    cook = s.room(1, "Cocina", 100, 60, W, 78, "tile_white", "tile_floor", "ceil", (2, 1), "Downlight", clear=13, skirt=None)
    office = s.room(1, "Oficina", 122, 78, W, D, "board_white", "floor_wood", "ceil", (1, 1), "Downlight", clear=13)
    wc = s.room(1, "Baños", 100, 78, 122, D, "tile_white", "tile_floor", "ceil", (1, 1), "Downlight", clear=13, skirt=None)
    for c in (42, 54):
        s.door(1, "x", 0, c, 9, 11, "DoorWood", 80 if c == 42 else 55, True, trim="beam_wood")
    s.door(1, "x", 0, 122, 8, 11, "DoorWood", 75, True, trim="beam_wood")
    s.door(1, "y", 100, 24, 12, 12, None, trim="beam_wood")
    s.door(1, "y", 100, 70, 5.6, 9.2, "DoorWhite", 75, trim="beam_wood")
    s.door(1, "y", 100, 86, 5.6, 9.2, "DoorWood", 75, trim="beam_wood")
    s.door(1, "x", 78, 133, 5.6, 9.2, "DoorWood", 75, trim="beam_wood")
    s.door(1, "x", 60, 122, 6, 9.2, "DoorWhite", 75, trim="beam_wood")
    s.door(1, "x", D, 50, 10, 11, "DoorGrey", 80, True)
    for c in (106, 138):
        s.window(1, "x", 0, c, 8, 8, 3.4, (1, 2)[c > 120], 2, 2, "beam_wood")
    for c in (14, 28, 70, 86):
        s.window(1, "x", 0, c, 8, 8, 3.4, (3, 1, 2, 1)[c % 4], 2, 2, "beam_wood")
    s.build("roof_tar", 2)
    c = s.inside(main)
    street(c)
    # Rows of machines in the middle, on both sides of the street
    for x, y, n in ((32, 26, 6), (68, 26, 6), (32, 60, 5), (68, 60, 5)):
        fit.island(s, main, x, y, n, int(x + y), 0.4, "y")
    c.put("AirHockey", 50, 22, 0, 90)
    c.put("AirHockey", 50, 58, 0, 88)
    c.put("PinballOn", 47, 40, 0, 0)
    # The stage of the show, at the end of the street
    c.box("board_wall", 24, 82, 0, 44, 97, 3)
    c.box("board_wall", 56, 82, 0, 76, 97, 3)
    for a, b in ((24, 44), (56, 76)):
        parts.stairs(c.to((a + b) / 2, 77.6), 6, 3, 4.4, "board_wall", rails=(False, False), step=0.9)
    c.put("GrandPiano", 30, 87, 3, 20)
    c.put("MicStand", 40, 85, 3)
    c.put("DrumSet", 64, 91, 3)
    c.put("SpeakerStack", 72.6, 95, 3)
    c.put("SpeakerStack", 27, 96, 3, 0, 0.8)
    for x in (30, 66):
        c.put("SpotOn" if x < 50 else "Spot", x, 80, 22)
        c.ghost().rod("steel_dark", (x, 80, 22), (x, 80, H - 1.4), 0.06, sides=4)
    fit.loot(s, main, "N", 40, "WoodenCrate", z=3)
    fit.loot_free(s, main, 60, 94, "MilitaryCrate", 10, 3)
    fit.loot(s, main, "S", 63, "VendingMachine")
    fit.loot(s, main, "S", 34, "VendingMachine")
    fit.rubble(s, main, 5, 30, "wood_old")
    fit.topple(c, 58, 10, 0.1, 250, -88, "Arcade5")
    # Saloon
    b = s.inside(bar)
    for i in range(6):
        b.put("Counter", 9 + i * 5, 48)
        if i not in (2, 6):
            b.put("BarStool", 9 + i * 5, 43.3)
    fit.put(s, bar, "N", 13, "WallShelf", z=3.6)
    fit.put(s, bar, "N", 34, "WallShelf", z=3.6)
    b.put("SodaFountain", 10, 47.8, 3.75)
    b.put("Shaker", 21, 47, 3.75)
    b.put("CakeStand", 27, 47, 3.75)
    for i, (x, y) in enumerate(((10, 14), (30, 12), (12, 32), (32, 30))):
        b.put("BanquetTable" if i == 1 else "RoundTable", x, y)
        for j in range(4):
            if (i * 3 + j) % 5:
                b.to(x, y, 0, j * 90 + 20 * i).put("DinerChair", 0, 4.3 if i == 1 else 2.8)
    fit.put(s, bar, "E", 21, "Jukebox")
    fit.put(s, bar, "W", 42, "HatStand", off=1.2)
    fit.loot(s, bar, "E", 38, "Locker")
    b.ghost().text("neon_amber", "SARSAPARILLA SALOON", 22, 59.2, 11.4, 2.2, font="PLAYBILL", deep=0.2)
    fit.rubble(s, bar, 8, 10, "wood_old")
    for a, n in ((7, "KitchenSink"), (17, "SteelCounter")):
        fit.put(s, cook, "N", a, n)
    fit.put(s, cook, "S", 36, "Oven")
    fit.put(s, cook, "E", 9, "Fridge")
    fit.loot(s, cook, "S", 6, "ToolCart")
    fit.loot(s, cook, "S", 12, "WoodenCrate")
    fit.restroom(s, wc, "N", 2, 4)
    fit.loot(s, wc, "E", 8, "WallMedkit")
    fit.office(s, office, "N", 4)
    fit.loot(s, office, "E", 7, "WeaponCabinet")
    return s


def street(c):
    """Fronts of houses at both sides: machines stand under their porches."""
    g = c.ghost()
    kinds = (("BANK OF FUN", "board_red"), ("GENERAL STORE", "board_white"), ("SHERIFF", "board_wall"), ("BLACKSMITH", "board_red"), ("ASSAY OFFICE", "board_white"))
    for e, x in ((1, 0.6), (-1, 99.4)):
        for i in range(5):
            y0 = 3 + i * 15.6
            if e < 0 and i in (1, 4):
                continue  # The way to the saloon, and to the kitchen.
            name, m = kinds[(i + (2 if e < 0 else 0)) % 5]
            f = c.to(x, y0 + 7.4, 0, 90 if e > 0 else -90)  # Looks to the street, with its wall behind.
            top = 19 + (i * 5 % 4) * 1.5
            f.ghost().box(m, -7.4, -0.9, 10.4, 7.4, -0.3, top)
            f.ghost().box("beam_wood", -7.8, -1.3, top, 7.8, -0.2, top + 0.7)
            f.ghost().box("beam_wood", -7.6, -7.6, 10, 7.6, -0.3, 10.5)
            for q in (-7, 7):
                f.box("beam_wood", q - 0.3, -7.5, 0, q + 0.3, -6.9, 10)
            f.ghost().box("enamel_cream", -6, -1.1, 12, 6, -0.9, 15)
            f.text("paint_black", name, 0, -1.12, 12.7, 2.1, font="PLAYBILL")
            for q in (-3.5, 3.5):
                f.ghost().box("window_dark" if (i + q) % 2 else "bulb", q - 1.3, -1.0, 15.7, q + 1.3, -0.9, 18.4)
            k = f.to(0, -0.4)
            names = (("Hoops", "HoopsOn", "Hoops"), ("Arcade0", "Arcade1On", "Arcade2", "Arcade3"), ("RacerOn", "Racer", "Racer"), ("Pinball", "PinballOn", "Pinball", "Pinball"), ("PlushShelf",))[(i + (0 if e > 0 else 1)) % 5]
            for j, n in enumerate(names):
                k.put(n, (j - (len(names) - 1) / 2) * (4.6 if len(names) == 3 else 3.6), 0)
            f.put("GlobeOff" if i % 2 else "Globe", 0, -4.4, 10)
    # A sky of dusk painted over the houses, with a moon, and wagons of a mine that hang.
    for i in range(3):
        c.put(("TubeAmber", "TubePink", "TubeDead")[i], 50, 10 + i * 28, H - 3, 0)
        g.beam("steel_dark", (47, 10.1 + i * 28, H - 3), (47, 10.1 + i * 28, H - 1.4), 0.1)
        g.beam("steel_dark", (53, 10.1 + i * 28, H - 3), (53, 10.1 + i * 28, H - 1.4), 0.1)
    for e in (-0.9, 0.9):
        g.beam("rail_steel", (50 + e, 4, 22), (50 + e, 94, 24.5), 0.25)
    for i in range(16):
        y = 6 + i * 5.8
        g.beam("beam_wood", (48, y, 21.8 + y * 0.028), (52, y, 21.8 + y * 0.028), 0.5)
        if i % 4 == 0:
            for e in (-1.8, 1.8):
                g.rod("steel_dark", (50 + e, y, 22 + y * 0.028), (50 + e, y, H - 1.4), 0.07, sides=4)
    for y in (30, 36, 42):
        z = 22.0 + y * 0.028
        g.hexa("rusty", [(48.8, y - 1.8, z), (51.2, y - 1.8, z), (51.2, y + 1.8, z), (48.8, y + 1.8, z)], [(48.2, y - 2.3, z + 2.6), (51.8, y - 2.3, z + 2.6), (51.8, y + 2.3, z + 2.6), (48.2, y + 2.3, z + 2.6)])


def coyote(k, s=1.0, lit=True):
    """The head of the coyote with its hat, of sheets and tubes: 30 wide and 34 high, that looks to -y."""
    def p(pts):
        return [(x * s, z * s) for x, z in pts]
    face = p([(0, 0), (4, 3), (7, 9), (10, 14), (8, 19), (-8, 19), (-10, 14), (-7, 9), (-4, 3)])
    k.ghost().prism("enamel_yellow", face, "y", 0, 1.0)
    for e in (-1, 1):
        ear = p([(e * 4, 18.6), (e * 12.5, 26), (e * 9.8, 15)])
        k.ghost().prism("enamel_yellow", ear, "y", 0.1, 0.9)
        N.tube(k.to(0, -0.2), "amber", ear, 0.2 * s, lit and e > 0, True)
        k.ghost().prism("p_white", p([(e * 0.4, 2.2), (e * 3.4, 4.4), (e * 6, 9.4), (e * 2.4, 9)]), "y", -0.12, 0)
        k.ghost().prism("p_black", p([(e * 1.8, 11), (e * 5.8, 13), (e * 5.6, 14.6), (e * 2, 13.2)]), "y", -0.12, 0)
        N.tube(k.to(0, -0.3), "lime", p([(e * 2.2, 11.6), (e * 5.4, 13.4)]), 0.24 * s, lit)
    k.ghost().prism("p_black", p([(-1.7, 3.6), (0, 2.2), (1.7, 3.6), (1, 4.8), (-1, 4.8)]), "y", -0.3, 0)
    N.tube(k.to(0, -0.2), "amber", face, 0.2 * s, lit, True)
    k.ghost().prism("enamel_red", p([(-16, 19), (-13, 17.6), (13, 17.6), (16, 19), (13, 20), (-13, 20)]), "y", -0.6, 1.4)
    crown = p([(-7.6, 20), (7.6, 20), (6.4, 28.6), (2.6, 30), (0, 28.6), (-2.6, 30), (-6.4, 28.6)])
    k.ghost().prism("enamel_red", crown, "y", -0.3, 1.1)
    N.tube(k.to(0, -0.7), "red", p([(-16, 19), (-13, 17.6), (13, 17.6), (16, 19), (13, 20), (-13, 20)]), 0.2 * s, lit, True)
    N.tube(k.to(0, -0.5), "red", crown, 0.2 * s, lit, True)
    N.tube(k.to(0, -0.5), "white", p(N.star(0, 24, 2.4)), 0.16 * s, lit, True)


def front(k):
    """A long porch of posts, a false front with steps, and the king over it."""
    g = k.ghost()
    k.box("board_wall", 0, -14, -0.6, W, -1.2, 0)
    for i in range(13):
        x = 1 + i * (W - 2) / 12
        if abs(x - 48) < 7 or abs(x - 122) < 5:
            continue
        k.box("beam_wood", x - 0.5, -13.6, 0, x + 0.5, -12.6, 14)
        for e in (-1, 1):
            g.beam("beam_wood", (x, -13.1, 11.5), (x + e * 2.6, -13.1, 14), 0.4)
        if i < 12 and i not in (3, 4, 9, 10):
            parts.rail(k, [(x + 0.6, -13.1), (x + 10.6, -13.1)], 0, 3.2, "beam_wood", 2, 5.5, 0.16)
    g.hexa("roof_sheet", [(-1.5, -15.4, 13.6), (W + 1.5, -15.4, 13.6), (W + 1.5, -1.2, 17), (-1.5, -1.2, 17)], [(-1.5, -15.4, 14.1), (W + 1.5, -15.4, 14.1), (W + 1.5, -1.2, 17.5), (-1.5, -1.2, 17.5)])
    k.collide(0, -15, 13.8, W, -1.2, 15)
    out = ((-1, 26, 34), (26, 38, 40), (38, 72, 46), (72, 84, 40), (84, W + 1, 34))
    for a, b, z in out:
        k.box("board_red" if z > 34 else "board_wall", a, -1.9, H - 1, b, -1.2, z)
        g.box("beam_wood", a - 0.4, -2.3, z, b + 0.4, -0.9, z + 0.9)
    for x in (8, 20, 88, 100, 112, 124, 136):
        g.box("window_dark", x - 2.4, -1.36, 21, x + 2.4, -1.15, 28)
        for e in (-1, 1):
            g.box("board_white", x + e * 3.6 - 1.0, -1.5, 20.6, x + e * 3.6 + 1.0, -1.2, 28.4)
    N.letters(k.to(55, -2.2), "KING COYOTE", 0, 33.6, 7.6, "amber", "PLAYBILL", 0.8, 4, back="p_black", deep=0.7)
    N.letters(k.to(55, -2.0), "ARCADE  AND  SHOW", 0, 28.6, 3.6, "red", "PLAYBILL", 0.7, 7)
    N.bulbs(k.to(0, -2.2), [(38, 45.2), (72, 45.2)], 1.9, 0.3, 3)
    N.bulbs(k.to(0, -15.5), [(-1, 13.9), (W + 1, 13.9)], 3.2, 0.3, 4)
    for x in (48, 62):
        g.beam("steel_dark", (x, 0.6, H - 0.4), (x, 0.6, 58), 0.5)
        g.beam("steel_dark", (x, 0.6, 54), (x, 11.5, H - 0.4), 0.4)
    coyote(k.to(55, -1.4, 47))
    N.letters(k.to(122, -2.0), "SODA SALOON", 0, 29.6, 3.4, "cyan", "PLAYBILL", 0.8, 5, back="p_black")
    for x in (10, 30, 70, 90, 134):  # Barrels and benches of the porch
        k.put(("PlazaBench", "Barrel", "PlazaBench", "Barrel", "PlazaBench")[(x // 10) % 5], x, -3.2, 0)


def golf(k):
    """Nine holes among the rocks of the desert, in the yard behind."""
    y0, y1 = D + 3, 206
    parts.plate(k, "sand_red", 0, D + 1.4, W, y1, -0.6, 0)
    greens = ((8, 112, 26, 176), (34, 112, 58, 122), (34, 128, 44, 170), (52, 130, 76, 140), (84, 112, 94, 160), (100, 112, 136, 124), (104, 132, 114, 176), (122, 134, 136, 170), (40, 182, 92, 194))
    rng = np.random.default_rng(12)
    for i, (a, b, c, d) in enumerate(greens):
        k.box("cloth_green", a, b, 0, c, d, 0.25)
        for p, q in (((a, b), (c, b)), ((c, b), (c, d)), ((c, d), (a, d)), ((a, d), (a, b))):
            k.wall("board_white", p, q, 0, 1.0, 0.7)
        long = d - b > c - a
        hx, hy = ((a + c) / 2, d - 4) if long else (c - 4, (b + d) / 2)
        k.ghost().rod("p_black", (hx, hy, 0.25), (hx, hy, 0.29), 0.6, sides=12)
        k.ghost().rod("p_white", (hx, hy, 0.2), (hx, hy, 6), 0.08, sides=5)
        shell.both(k, ("p_red", "p_yellow", "p_blue")[i % 3], [(hx, hy, 6), (hx, hy, 4.4), (hx + 2.4, hy, 5.2)], [(0, 1, 2)])
        k.ghost().rod("p_white", (a + 2, b + 2.4, 0.25), (a + 2, b + 2.4, 0.7), 0.22, sides=8)
        s = k.to(a - 1.4, b + 2, 0, rng.uniform(-20, 20))
        s.ghost().box("beam_wood", -0.15, -0.15, 0, 0.15, 0.15, 3)
        s.ghost().box("board_white", -1, -0.3, 2.4, 1, -0.15, 4)
        s.text("p_black", str(i + 1), 0, -0.32, 2.65, 1.3, font="ROCK")
    # A windmill, a tunnel through a rock, a cactus with a hole, a rocket
    m = k.to(17, 146, 0.2)
    for e in (-1, 1):
        m.box("board_red", e * 4 - 1.6 if e < 0 else 2.4, -3, 0, e * 4 + 1.6 if e > 0 else -2.4, 3, 8)
    m.box("board_red", -5.6, -3, 4, 5.6, 3, 14)
    m.ghost().hexa("roof_sheet", [(-6.4, -3.8, 14), (6.4, -3.8, 14), (6.4, 3.8, 14), (-6.4, 3.8, 14)], [(-0.4, -0.4, 19), (0.4, -0.4, 19), (0.4, 0.4, 19), (-0.4, 0.4, 19)])
    for i in range(4):
        a = math.radians(20 + i * 90)
        m.ghost().beam("beam_wood", (0, -3.6, 11), (9 * math.cos(a), -3.6, 11 + 9 * math.sin(a)), 0.35)
        c, s = math.cos(a), math.sin(a)
        shell.both(m, "cloth_white", [(2 * c, -3.7, 11 + 2 * s), (9 * c, -3.7, 11 + 9 * s), (9 * c - 2 * s, -3.7, 11 + 9 * s + 2 * c), (2 * c - 2 * s, -3.7, 11 + 2 * s + 2 * c)], [(0, 1, 2, 3)])
    for x, y, r in ((64, 116, 6), (70, 160, 9), (30, 192, 5), (120, 190, 8), (98, 168, 5), (140, 104, 5)):
        for _ in range(6):
            shapes.chunk(k, rng, "limestone_dark", x + rng.uniform(-r, r) * 0.6, y + rng.uniform(-r, r) * 0.6, 0, rng.uniform(r * 0.6, r * 1.2), solid=True)
    for q in ((62, 150), (88, 172), (6, 104), (140, 128), (28, 104), (128, 180), (50, 176)):
        k.put("Cactus", *q, 0, rng.uniform(0, 360), rng.uniform(0.8, 1.4))
        k.put("Agave", q[0] + 3, q[1] - 2, 0)
    c = k.to(46, 187.6, 0.2)
    c.ghost().lathe("board_red", 0, 0, [(3.4, 0), (3.4, 2.6)], 16)
    h = k.to(20, 194)  # The hut of the clubs
    h.box("board_white", -7, -4, 0, 7, 4, 0.3)
    for a, b, o in (((-7, -4), (7, -4), [(3, 11, 3.4, 8)]), ((7, -4), (7, 4), []), ((7, 4), (-7, 4), [(4, 9.4, 0, 9)]), ((-7, 4), (-7, -4), [])):
        h.wall("board_red", a, b, 0, 10, 0.5, o)
    h.box("roof_sheet", -8.4, -5.4, 10, 8.4, 5.4, 10.6)
    h.box("board_white", -4.4, -5.2, 3, 4.4, -3.8, 3.4)
    h.ghost().text("paint_white", "PUTT COYOTE", 0, -4.3, 8.4, 1.4, font="PLAYBILL")
    shell.loot(h, "WoodenCrate", -4.4, 1.8, 0.3, 0)
    shell.loot(h, "Locker", 5.4, 2.2, 0.3, 0)
    k.put("PicnicTable", 66, 176, 0, 20)
    k.put("Parasol2", 66, 176)
    k.put("PicnicTable", 82, 176, 0, -8)
    for p, q, hole in (((0, D + 1), (0, y1), []), ((0, y1), (W, y1), [(66, 78, 0, 12)]), ((W, y1), (W, D + 1), [])):
        k.wall("board_wall", p, q, -0.6, 7, 0.5, hole)


def build(k):
    x, y, w, d = P.LOTS["coyote"]
    k = k.of("King Coyote").to(x + w - 2, y + d, P.KERB, 180)
    s = hall(k)
    front(k)
    golf(k.of("King Coyote minigolf"))
    return (s,)
