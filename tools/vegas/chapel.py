"""The Little Star: a hall for weddings of one hour, with its flowers, its photographer, its dresses and its garden.
Its frame: x goes to the south, y to the east, and its front (-y) looks to the west, to Encore Avenue."""

import math

import numpy as np

import fit
import neon as N
import parts
import plan as P
import shapes
import shell

AT = (24, 40)
W, D = 76, 96
HIGH = 18


def star_panel(k, mat, x, z, r, y0, y1, inner=0.46):
    pts = N.star(x, z, r, inner)
    pts = pts[:-1] if tuple(pts[0]) == tuple(pts[-1]) else pts
    n = len(pts)
    g = k.ghost()
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        g.prism(mat, [(x, z), a, b], "y", y0, y1)


def hall(k):
    s = shell.Shell(k, W, D, (0, HIGH), lambda n, side: "tower_white" if side != 2 else "stucco_old", 1.2, 41)
    way = s.room(1, "Recibidor", 20, 0, 56, 18, "paper_pink", "marble_floor", "ceil", (0, 0), dado="panel_wood")
    main = s.room(1, "Salón de la Estrella", 20, 18, 56, D, "paper_violet", "carpet_star", "ceil", (0, 0), dado="panel_wood")
    flower = s.room(1, "Floristería", 0, 0, 20, 30, "paper_teal", "terrazzo_green", "ceil", (2, 2), "Downlight")
    photo = s.room(1, "Estudio de fotos", 0, 30, 20, 60, "stucco_night", "floor_wood", "ceil_dark", (0, 0))
    wc = s.room(1, "Baños", 0, 60, 20, 78, "marble_white", "marble_green", "ceil", (2, 1), "Downlight", clear=13, skirt=None)
    office = s.room(1, "Oficina", 0, 78, 20, D, "paper_cream", "carpet_sand", "ceil", (2, 1), "Downlight", clear=13)
    dress = s.room(1, "Tienda de vestidos", 56, 0, W, 34, "paper_cream", "carpet_teal", "ceil", (2, 2), "Downlight")
    prep = s.room(1, "Vestidor", 56, 34, W, 62, "paper_pink", "carpet_sand", "ceil", (2, 2), "Downlight")
    cake = s.room(1, "Pastelería", 56, 62, W, D, "tile_white", "tile_floor", "ceil", (2, 2), "Downlight", skirt=None)
    s.door(1, "x", 0, 38, 11, 11.5, "DoorWhite", 76, True, trim="gold_old")
    s.door(1, "x", 18, 38, 10, 11, "DoorWood", -80, True, trim="gold_old")
    s.door(1, "x", D, 38, 9, 10.5, "DoorWhite", 70, True, trim="gold_old")
    s.door(1, "y", 20, 9, 7, 9.4, None, trim="gold_old")
    s.door(1, "y", 56, 9, 7, 9.4, None, trim="gold_old")
    for line, c in ((20, 45), (20, 69), (20, 87), (56, 48), (56, 80)):
        s.door(1, "y", line, c, 5.4, 9, "DoorWood", 72)
    s.door(1, "y", 0, 87, 5.4, 9, "DoorGrey", 60)
    s.door(1, "y", W, 80, 5.4, 9, "DoorGrey", 65)
    for i, (axis, line, c) in enumerate((("x", 0, 10), ("x", 0, 66), ("y", 0, 9), ("y", 0, 21), ("y", W, 10), ("y", W, 24), ("y", W, 48))):
        s.window(1, axis, line, c, 9, 9, 2.4, (1, 2, 0, 1, 3, 1, 2)[i], 3, 2, "gold_old")
    s.build("roof_tar", 2.6, "limestone")
    c = s.inside(way)
    c.put("Chandelier", 18, 9, HIGH - 1.5, 0, 0.8)
    fit.put(s, way, "S", 6, "Couch")
    fit.put(s, way, "S", 30, "Couch")
    for q in ((3.6, 14), (32.4, 14)):
        c.put("PotPalm", *q, 0, 0, 0.8)
    fit.put(s, way, "N", 28, "Painting1", z=8)
    # The hall: rows of benches at both sides of the carpet, and the stage with the big star
    c = s.inside(main)
    c.ghost().box("velvet", 15, 0.6, 0.02, 21, 58, 0.09)
    rng = np.random.default_rng(2)
    for i in range(7):
        for e, x in ((-1, 8), (1, 28)):
            if (i, e) in ((4, 1), (2, -1)):
                fit.shell.debris(c, x - 4, 9 + i * 6.4, x + 4, 12 + i * 6.4, 5, i, "ceil")
                continue
            q = c.to(x + rng.uniform(-0.5, 0.5), 10 + i * 6.4, 0, 180 + rng.uniform(-7, 7))
            q.box("panel_wood", -5.4, -1.8, 1.4, 5.4, 0, 2.0)
            q.box("panel_wood", -5.4, 0, 0, 5.4, 0.4, 4.4)
            for u in (-5.4, 5.0):
                q.box("wood_dark", u, -1.8, 0, u + 0.4, 0.4, 3)
            if i % 2 == 0:  # A posy at the end of each row
                q.ghost().ball("cloth_pink", 5.8 * e, -0.6, 3.4, 0.8, 7, 5)
    c.box("floor_stage", 5, 60, 0, 31, 72, 1.6)
    c.box("floor_stage", 8, 58, 0, 28, 60, 0.8)
    f = c.to(18, 72.5, 1.6)
    star_panel(f, "enamel_blue", 0, 9.4, 6.4, -0.5, -0.1)
    N.tube(f.to(0, -0.7), "amber", N.star(0, 9.4, 6.0, 0.46), 0.22, True, True, 0.5, True)
    N.tube(f.to(0, -0.7), "pink", N.star(0, 9.4, 3.6, 0.46), 0.18, True, True, 0.5, True)
    for a in range(9):  # An arch of flowers
        t = math.pi * a / 8
        c.ghost().ball(("cloth_pink", "cloth_white", "cloth_yellow")[a % 3], 18 + 6 * math.cos(t), 66, 1.6 + 5.6 + 4.4 * math.sin(t), 1.3, 7, 5)
    for e in (-6, 6):
        c.box("tower_white", 18 + e - 0.3, 65.7, 1.6, 18 + e + 0.3, 66.3, 7.4)
        c.ghost().ball("cloth_white", 18 + e, 66, 4.4, 1.1, 7, 5)
    c.put("FloorLamp", 7, 66, 1.6)
    c.put("MicStand", 18, 63, 1.6)
    c.put("Chandelier", 18, 20, HIGH - 1.5)
    c.put("ChandelierOff", 18, 44, HIGH - 1.5)
    for i in range(5):
        for e in ("W", "E"):
            if i != 3 or e == "W":
                fit.put(s, main, e, 8 + i * 13 if e == "W" else 6 + i * 11.4, "Sconce" if i % 2 else "SconceOff", z=8) if (e, i) not in (("W", 2), ("W", 4), ("E", 2)) else None
    fit.loot_free(s, main, 28, 69, "MilitaryCrate", 90, 1.6)
    fit.rubble(s, main, 5, 20, "ceil")
    # Flowers
    for i, a in enumerate((8, 20)):
        q = s.side(flower, "W", a)
        q.box("wood_dark", -5, -2.6, 0, 5, 0, 2.4)
        q.box("wood_dark", -5, -1.4, 2.4, 5, 0, 4.4)
        r = np.random.default_rng(i + 3)
        for j in range(8):
            x, row = -4 + (j % 4) * 2.7, j // 4
            y, z = (-2, 2.4) if row == 0 else (-0.7, 4.4)
            q.ghost().lathe("rusty", x, y, [(0.35, z), (0.55, z + 1.1)], 8)
            for _ in range(3):
                u, v = r.uniform(-0.5, 0.5, 2)
                q.ghost().beam("palm_leaf" if j % 3 else "palm_green", (x, y, z + 0.8), (x + u, y + v * 0.6, z + 2.4), 0.12)
                q.ghost().ball(("cloth_pink", "cloth_yellow", "beige_dark")[j % 3], x + u, y + v * 0.6, z + 2.5, 0.32, 6, 4)
    s.inside(flower).put("Counter", 13, 22, 0, -90)
    s.inside(flower).put("TillDesk", 11.6, 22, 3.8, 90)
    fit.loot(s, flower, "S", 6, "WoodenCrate")
    # Photographer: a cloth of a painted night and lamps
    q = s.side(photo, "W", 15)
    q.ghost().box("paper_night", -8, -0.5, 0, 8, -0.2, 13)
    q.ghost().box("paper_night", -8, -8, 0.02, 8, -0.4, 0.1)
    for x, z, r in ((-5, 10, 0.9), (0, 11, 1.2), (4.6, 9, 0.8), (-2, 7, 0.6)):
        star_panel(q, "gold", x, z, r, -0.62, -0.5)
    q.put("PianoBench", 0, -4)
    c = s.inside(photo)
    c.put("FloorLamp", 13, 5)
    c.put("FloorLampOff", 13, 25)
    g = c.to(15, 15, 0).ghost()
    for a in (90, 210, 330):
        g.rod("steel_dark", (0.2 * math.cos(math.radians(a)), 0.2 * math.sin(math.radians(a)), 4.2), (1.5 * math.cos(math.radians(a)), 1.5 * math.sin(math.radians(a)), 0), 0.12, sides=6)
    g.box("p_black", -0.9, -0.6, 4.2, 0.9, 0.6, 5.6)
    g.rod("p_black", (-0.9, 0, 4.9), (-1.8, 0, 4.9), 0.5, sides=10)
    fit.loot(s, photo, "S", 14, "FilingCabinet")
    fit.restroom(s, wc, "S", 1, 3)
    fit.office(s, office, "N", 5)
    fit.loot(s, office, "S", 15, "WeaponCabinet")
    # Dresses
    c = s.inside(dress)
    c.put("CostumeRail", 14, 13, 0, 90)
    c.put("CostumeRail", 14, 23, 0, 90)
    fit.put(s, dress, "S", 14, "MakeupTable")
    fit.put(s, dress, "N", 6, "ShoeRack")
    c.put("HatStand", 7, 20)
    fit.loot(s, dress, "N", 15, "Locker")
    fit.put(s, prep, "E", 5, "MakeupTable")
    fit.put(s, prep, "E", 24, "MakeupTable")
    fit.put(s, prep, "N", 7, "Wardrobe")
    fit.put(s, prep, "S", 7, "Couch")
    fit.loot(s, prep, "E", 14, "WallMedkit", z=5)
    # Cakes
    for a, n in ((5, "Fridge"), (11, "Oven")):
        fit.put(s, cake, "N", a, n)
    c = s.inside(cake)
    c.put("SteelCounter", 11, 14)
    c.put("SteelCounter", 11, 13.9, 0, 180)
    tier(c, 11, 14, 3.8)
    fit.put(s, cake, "S", 6, "KitchenSink")
    fit.loot(s, cake, "E", 7, "ToolCart")
    return s


def tier(k, x, y, z):
    """A cake of four floors that nobody ate."""
    g = k.ghost()
    for i, (r, h) in enumerate(((2.0, 1.1), (1.5, 1.0), (1.05, 0.9), (0.6, 0.8))):
        g.lathe(("beige", "p_pink", "beige", "p_pink")[i], x, y, [(r, z), (r, z + h), (0, z + h)], 14)
        z += h
    g.ball("gold", x, y, z + 0.3, 0.35, 8, 5)


def outside(k):
    """The front: a high panel with the star, and the roof of the hall."""
    f = k.to(38, -1.2)
    f.box("tower_white", -20, -2.4, HIGH, 20, 0, HIGH + 2.6)
    f.prism("tower_white", [(-20, HIGH + 2.6), (20, HIGH + 2.6), (0, HIGH + 34)], "y", -2.4, 0, solid=False)
    f.collide(-11, -2.4, HIGH + 2.6, 11, 0, HIGH + 18)
    for a, b in (((-20.6, HIGH + 2.4), (0, HIGH + 34.6)), ((0, HIGH + 34.6), (20.6, HIGH + 2.4))):
        f.ghost().beam("gold_old", (a[0], -1.2, a[1]), (b[0], -1.2, b[1]), 3.4, 1)
        n = int(math.dist(a, b) / 1.8)
        N.bulbs(f, [a, b], math.dist(a, b) / n, 0.28, n, 0.55, -3.1)
    star_panel(f, "enamel_blue", 0, HIGH + 14, 8.6, -3, -2.4)
    for r, c, y in ((8.2, "pink", -3.2), (5.6, "amber", -3.2), (3.2, "white", -3.2)):
        N.tube(f.to(0, y), c, N.star(0, HIGH + 14, r, 0.46), 0.24, r != 5.6, True, 0.6, True)
    N.letters(f, "THE LITTLE STAR", 0, HIGH - 1.4, 3.7, "pink", "HARLOW", 0.85, 4, y=-2.7)
    f.box("tower_white", -14, -13, 12.4, 14, 0, 13.4)
    for x in (-12.6, 12.6):
        f.drum("gold_old", x, -11.8, -0.6, 0.45, 13, 8)
    N.letters(f, "WEDDINGS IN ONE HOUR", 0, 13.7, 1.8, "amber", "SHOW", 0.7, 6, y=-12.6)
    # The roof of the hall
    q = k.to(38, 0, HIGH)
    for e in (-1, 1):
        shapes_slope = [(e * 19.4, 0, 1.4), (0, 0, 16), (0, 97, 16), (e * 19.4, 97, 1.4)]
        rows = 8
        for j in range(rows):
            y0, y1 = 97 * j / rows, 97 * (j + 1) / rows
            if (j, e) in ((4, 1), (5, 1)):  # There the ceiling is gone; its beams stay.
                continue
            shell.both(q, "roof_tile", [(shapes_slope[0][0], y0, 1.4), (0, y0, 16), (0, y1, 16), (shapes_slope[0][0], y1, 1.4)], [(0, 1, 2, 3)])
            q.collide(min(0, e * 9.7), y0, 1.4, max(0, e * 9.7), y1, 9)
    for j in range(17):
        y = 0.4 + j * 6
        for e in (-1, 1):
            q.ghost().beam("wood_dark", (e * 19.4, y, 1.1), (0, y, 15.7), 0.4, 0.5)
    q.ghost().beam("wood_dark", (0, 0, 15.6), (0, 97, 15.6), 0.6, 0.8)
    q.ghost().prism("tower_white", [(-19, 0), (19, 0), (0, 15.6)], "y", 96, 96.6)
    parts.ladder(k, 66, D + 1.6, 0, HIGH + 2.6, 180)
    shell.loot(k, "AmmoBox", 66, 60, HIGH, 20)


def heart(cx, cz, r, n=26):
    out = []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        out.append((cx + r * math.sin(t) ** 3, cz + r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16))
    return out


def garden(k):
    """Behind: hedges that dried, a pavilion, tables under a tent, and a heart of tubes for the pictures."""
    g = k.ghost()
    parts.plate(k, "sidewalk", 4, 0, 120, AT[1], -0.6, 0)
    parts.plate(k, "sidewalk", 4, AT[1], AT[0], 142, -0.6, 0)
    parts.plate(k, "sidewalk", AT[0] + W, AT[1], 120, 142, -0.6, 0)
    k.box("sand", 4, 142, -0.6, 120, 200, 0)
    g.box("sidewalk_red", 57, 137, 0, 67, 166, 0.06)
    for a, b in (((4, 142), (4, 200)), ((120, 142), (120, 200)), ((4, 200), (54, 200)), ((70, 200), (120, 200))):
        k.wall("tower_white", a, b, -0.6, 3.4, 1.2)
        g.wall("limestone_old", a, b, 3.4, 3.9, 1.8)
    # The pavilion
    c = k.to(62, 176)
    r = 9.5
    for i in range(8):
        a, b = math.radians(22.5 + i * 45), math.radians(67.5 + i * 45)
        p, q = (r * math.cos(a), r * math.sin(a)), (r * math.cos(b), r * math.sin(b))
        c.box("tower_white", p[0] - 0.4, p[1] - 0.4, 0, p[0] + 0.4, p[1] + 0.4, 11)
        c.ghost().beam("tower_white", (*p, 10.6), (*q, 10.6), 0.6, 1.2)
        if i not in (5, 1):
            parts.rail(c.ghost(), [p, q], 1, 3, "enamel_cream", 2, 3, 0.12, False)
            shell_mid = c.to((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0, 45 * i + 135)
            shell_mid.collide(-3.4, -0.2, 0, 3.4, 0.2, 4)
        if i != 3:
            shell.both(c, "enamel_pink", [(p[0] * 1.12, p[1] * 1.12, 10.8), (q[0] * 1.12, q[1] * 1.12, 10.8), (0, 0, 17)], [(0, 1, 2)])
    c.ghost().lathe("floor_wood", 0, 0, [(r + 0.6, 0), (r + 0.6, 1), (0, 1)], 8, 22.5)
    c.collide(-r * 0.92, -r * 0.92, 0, r * 0.92, r * 0.92, 1)
    N.tube(c, "amber", N.star(0, 19, 2, 0.46), 0.2, True, True, 0.4, True)
    c.ghost().rod("steel_dark", (0, 0.4, 16.8), (0, 0.4, 19), 0.16, sides=6)
    shell.loot(c, "BunkChest", 3, 5, 1, 30)
    # The heart
    f = k.to(97, 193, 0, 180)
    for i, (r_, col) in enumerate(((7, "pink"), (5.4, "red"))):
        N.tube(f, col, heart(0, 9, r_), 0.24, i == 0, True, 0.8, True)
    for e in (-4, 4):
        f.box("steel_dark", e - 0.2, 0.7, 0, e + 0.2, 1.1, 13)
    # Tables of the party
    for i, (x, y) in enumerate(((22, 156), (22, 176), (38, 190), (102, 156), (104, 174))):
        k.put("BanquetTable", x, y)
        for j in range(4):
            if (i + j) % 5:
                k.to(x, y, 0, j * 90 + i * 20).put("BanquetChair", 0, 4.8)
    tier(k, 22, 156, 3.0)
    for u in (12, 32):
        for v in (147, 186):
            k.box("steel_grey", u - 0.2, v - 0.2, 0, u + 0.2, v + 0.2, 10)
    shell.both(k, "cloth_white", [(10, 145, 9.8), (34, 145, 9.8), (34, 166, 11.6), (10, 166, 11.6), (34, 188, 9.8), (10, 188, 9.8)], [(0, 1, 2, 3), (3, 2, 4, 5)])
    g.beam("steel_grey", (12, 166, 11.3), (32, 166, 11.3), 0.3)
    for u in (12, 32):
        k.box("steel_grey", u - 0.2, 165.8, 0, u + 0.2, 166.2, 11.4)
    for x, y, yaw in ((46, 146, 0), (78, 146, 0), (46, 160, 90), (78, 160, 90)):
        hedge(k.to(x, y, 0, yaw))
    shell.loot(k, "WoodenCrate", 110, 150, 0, 20)
    shell.dune(k, 76, 182, 90, 199, 2, (0, 1), 9)
    # The front: a lane for cars under the canopy, and a long white car
    for x, yaw in ((16, 0), (108, 0)):
        k.put("Planter", x, 36, 0, yaw)
    for x in (30, 94):
        k.put("PotPalm", x, 35)
    limousine(k.to(62, 20.5, 0, 91))
    k.put("Wagon0", 16, 18, 0, 84)
    k.put("Bin", 47, 36)
    k.put("PlazaBench", 84, 36)
    k.put("Car2", 112, 110, 0, 4)
    k.put("Dumpster", 14, 120, 0, 90)
    shell.dune(k, 102, 60, 118, 84, 2, (-1, 0), 4)


def hedge(q):
    q.box("beam_wood", -6, -1.2, 0, 6, 1.2, 1)
    rng = np.random.default_rng(int(abs(q.m[0, 3] * 7)) % 97)
    for i in range(7):
        q.ghost().ball("palm_leaf", -5.4 + i * 1.8, rng.uniform(-0.3, 0.3), 1.6 + rng.uniform(0, 0.7), rng.uniform(1.0, 1.5), 7, 5)
    q.collide(-6, -1.2, 1, 6, 1.2, 3)


def limousine(k):
    """Long and white, with flowers and cans behind. It goes along y."""
    g = k.ghost()
    for z0, z1, a, w0, w1 in ((1.1, 3.0, 13.4, 3.7, 3.7),):
        g.hexa("car_white", [(-w0, -a, z0), (w0, -a, z0), (w0, a, z0), (-w0, a, z0)], [(-w1, -a, z1), (w1, -a, z1), (w1, a, z1), (-w1, a, z1)])
    g.hexa("window_dark", [(-3.5, -7.4, 3), (3.5, -7.4, 3), (3.5, 10.4, 3), (-3.5, 10.4, 3)], [(-2.8, -5.2, 5.1), (2.8, -5.2, 5.1), (2.8, 9, 5.1), (-2.8, 9, 5.1)])
    g.box("car_white", -2.9, -5.3, 5.1, 2.9, 9.1, 5.4)
    for y in (-2, 1.4, 4.8):
        for e in (-1, 1):
            g.beam("car_white", (e * 3.55, y, 3), (e * 2.85, y, 5.2), 0.5, 0.3)
    for y in (-9, 9.4):
        for e in (-1, 1):
            g.rod("tyre", (e * 2.8, y, 1.3), (e * 3.85, y, 1.3), 1.4, sides=14)
            g.rod("chrome_old", (e * 3.85, y, 1.3), (e * 3.9, y, 1.3), 0.8, sides=10)
    for y in (-13.7, 13.4):
        g.box("chrome_old", -3.8, y, 1.1, 3.8, y + 0.4, 1.8)
    for e in (-2.7, 2.7):
        g.box("bulb_off", e - 0.6, -13.5, 2.0, e + 0.6, -13.38, 2.7)
        g.box("red_band", e - 0.7, 13.38, 2.0, e + 0.7, 13.5, 2.7)
    for i in range(5):
        g.ball(("cloth_pink", "cloth_white")[i % 2], -1.6 + i * 0.8, -11, 3.2, 0.55, 7, 5)
    for x, y in ((-1.4, 15), (0.2, 15.8), (1.5, 14.8)):
        g.rod("steel_grey", (x, y, 0.3), (x + 0.6, y + 0.2, 0.3), 0.28, sides=8)
    k.collide(-3.7, -13.6, 0, 3.7, 13.6, 3)
    k.collide(-3, -6, 3, 3, 9.6, 5.4)


def build(k):
    x, y, w, d = P.LOTS["chapel"]
    k = k.of("The Little Star").to(x, y + d, P.KERB, -90)
    t = k.to(*AT)
    s = hall(t)
    outside(t)
    garden(k.of("The Little Star jardín"))
    return s
