"""The Brass Crown: the big old hotel, with its columns, its ballroom and its dome. It looks to the south, over a round fountain that is dry."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell
import tower

PODIUM = (222, 118)  # Ground floor.
HIGH = 24
AT = (36, 60)  # The tower over it.
COUNT = 10
SHUT, CUT_WEST, CUT_EAST = (3, 6, 7), (5,), (8,)


def podium(k):
    w, d = PODIUM
    x, y = AT
    s = shell.Shell(k, w, d, (0, HIGH), "limestone_old", 1.4, 11)
    st = s.stairwell
    st(x, y + tower.NORTH, 1, 1, "paper_white", "Escalera oeste", True, {1: 2}, skin="limestone_old", closed=True)
    st(x + tower.W - 12, y + tower.NORTH, 1, 1, "paper_white", "Escalera este", True, {1: 2}, (1,), skin="limestone_old", closed=True)
    lobby = s.room(1, "Vestíbulo", 66, 0, 156, 62, "paper_gold", "marble_floor", "ceil", (0, 0), dado="panel_wood")
    ball = s.room(1, "Salón de baile", 0, 0, 66, 72, "paper_wine", "floor_wood", "ceil", (0, 0), dado="panel_wood")
    dine = s.room(1, "Restaurante", 156, 0, w, 62, "paper_teal", "carpet_teal", "ceil", (3, 3), "Globe", dado="panel_wood")
    hall = s.room(1, "Galería", 0, 72, 186, 89, "paper_gold", "carpet_wine", "ceil", (9, 1), "Globe", dado="panel_wood")
    back = s.room(1, "Tras el mostrador", 66, 62, 156, 72, "paper_cream", "carpet_wine", "ceil", (4, 1), "Downlight")
    cook = s.room(1, "Cocina", 186, 62, w, d, "tile_white", "tile_floor", "ceil", (2, 3), "Downlight", clear=15, skirt=None)
    pantry = s.room(1, "Paso", 156, 62, 186, 72, "paper_cream", "carpet_teal", "ceil", (2, 1), "Downlight")
    cloak = s.room(1, "Guardarropa", 0, 89, 36, d, "paper_wine", "carpet_wine", "ceil", (2, 1), "Downlight", clear=14)
    lifts = s.room(1, "Ascensores", 98, 89, 124, d, "paper_gold", "marble_floor", "ceil", (2, 2), "Downlight", clear=14)
    wc = s.room(1, "Baños", 48, 89, 98, d, "marble_white", "marble_green", "ceil", (3, 1), "Downlight", clear=13, skirt=None)
    office = s.room(1, "Oficinas", 124, 89, 174, d, "paper_cream", "carpet_wine", "ceil", (3, 1), "Downlight", clear=13)
    s.door(1, "x", 0, 111, 12, 13, "DoorWood", 80, True, trim="gold_old")
    for c in (96, 126):
        s.door(1, "x", 0, c, 7, 11, "DoorWood", 70 if c < 100 else 20, True, trim="gold_old")
    s.door(1, "y", 66, 30, 14, 12, None, trim="gold_old")
    s.door(1, "y", 156, 30, 14, 12, None, trim="gold_old")
    s.door(1, "x", 72, 33, 12, 11, None, trim="gold_old")
    s.door(1, "x", 62, 72, 8, 11, None, trim="gold_old")
    s.door(1, "x", 72, 72, 8, 11, None, trim="gold_old")
    s.door(1, "x", 62, 150, 8, 11, None, trim="gold_old")
    s.door(1, "x", 72, 150, 8, 11, None, trim="gold_old")
    s.door(1, "x", 62, 171, 7, 10, None, trim="gold_old")
    s.door(1, "x", 72, 171, 7, 10, None, trim="gold_old")
    s.door(1, "y", 186, 67, 6, 9.4, "DoorWhite", 75)
    s.door(1, "y", 186, 80, 6, 9.4, "DoorWhite", 30)
    s.door(1, "x", 62, 204, 7, 9.4, "DoorWhite", 60, True)
    for c, w_ in ((42, 5.6), (180, 5.6), (18, 7), (111, 12), (73, 6), (149, 6)):
        s.door(1, "x", 89, c, w_, 9.2, None if w_ > 6.5 else "DoorWood", 75, shut="", trim="gold_old")
    s.door(1, "x", d, 204, 7, 9.4, "DoorGrey", 60, True)
    s.door(1, "y", 0, 80, 7, 9.4, "DoorWood", 55, True)
    for c in (11, 33, 55):
        s.window(1, "x", 0, c, 11, 14, 2.4, (1, 2, 1)[c % 3], 2, 3, "gold_old")
        s.window(1, "x", 0, w - c, 11, 14, 2.4, (0, 1, 2)[c % 3], 2, 3, "gold_old")
    for c in (18, 50):
        s.window(1, "y", 0, c, 11, 14, 2.4, 1, 2, 3, "gold_old")
        s.window(1, "y", w, c, 11, 14, 2.4, 2, 2, 3, "gold_old")
    s.build("roof_tar", 4, "limestone")
    c = s.inside(lobby)
    for x_ in (14, 32, 58, 76):
        for y_ in (14, 44):
            col(c, x_, y_, HIGH - 1.4)
    c.put("Chandelier", 45, 30, HIGH - 1.5, 0, 1.3)
    c.put("ChandelierOff", 23, 30, HIGH - 1.5)
    c.put("ChandelierOff", 67, 30, HIGH - 1.5)
    c.put("LobbySofa", 45, 28)
    for x_, yaw in ((9, 90), (81, -90)):
        c.put("Couch", x_ - 5 if x_ < 45 else x_ + 5, 28, 0, yaw)
        c.put("CoffeeTable", x_, 28, 0, 90)
    for i in range(8):  # The counter of the reception.
        c.put("Desk", 27.5 + i * 5, 55)
    c.put("TillDesk", 34, 54, 4.25, 180)
    c.put("TableLamp", 40, 53.6, 4.25)
    c.put("TableLampOff", 56, 53.6, 4.25)
    c.ghost().text("gold", "THE BRASS CROWN", 45, 61.66, 13.5, 4, font="BROADWAY", deep=0.3)
    fit.loot(s, lobby, "N", 33, "FilingCabinet")
    fit.loot(s, lobby, "N", 58, "Locker")
    for q in ((20, 8), (70, 8), (20, 52), (70, 52)):
        c.put("PotPalm", *q)
    c.put("LuggageCart", 62, 18, 0, 30)
    for q, n in (((60, 21), "Suitcase0"), ((64, 24), "SuitcaseOpen"), ((30, 20), "Suitcase2")):
        c.put(n, *q, 0, q[0] * 3)
    fit.rubble(s, lobby, 2, 20, "ceil")
    # Ballroom: a stage at its west, tables, and the big lamp that fell in the middle.
    b = s.inside(ball)
    b.box("floor_stage", 0.6, 16, 0, 14, 56, 2.4)
    b.ghost().box("velvet", 0.6, 16, 0, 0.9, 56, 0.1)
    for i in range(12):
        for a_, e in ((15.2, -1), (56.8, 1)):
            b.ghost().box("velvet", 1.2 + i * 0.5, a_ - 0.25 + 0.3 * (i % 2), 2.4, 1.65 + i * 0.5, a_ + 0.25 + 0.3 * (i % 2), 21)
    parts.stairs(b.to(18.2, 22, 0, 90), 6, 2.4, 4, "floor_stage", rails=(False, False), step=0.8)
    b.put("GrandPiano", 7, 24, 2.4, 60)
    b.put("PianoBench", 9.8, 22.6, 2.4, 60)
    b.put("DrumSet", 5, 44, 2.4, 90)
    b.put("MicStand", 11.5, 35, 2.4, 90)
    b.put("SpeakerStack", 4, 51, 2.4, 90, 0.9)
    m = np.eye(4)
    t = math.radians(24)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(t), math.sin(t), -math.sin(t), math.cos(t)
    b.to(38, 36, 7.8).tilt(m).put("ChandelierOff", 0, 0, 0, 0, 1.1)
    b.collide(33, 31, 0, 43, 41, 3)
    b.put("Chandelier", 38, 14, HIGH - 1.5)
    b.put("Chandelier", 38, 59, HIGH - 1.5)
    for i, (x_, y_) in enumerate(((27, 12), (43, 13), (57, 10), (56, 54), (42, 60), (27, 61))):
        b.put("BanquetTable", x_, y_)
        for j in range(5):
            b.to(x_, y_, 0, j * 72 + i * 20).put("BanquetChair", 0, 4.4)
    fit.loot(s, ball, "N", 8, "WoodenCrate")
    fit.loot_free(s, ball, 5, 60, "MilitaryCrate", 90)
    fit.rubble(s, ball, 5, 26, "ceil", box=(18, 6, 62, 66))
    # Restaurant
    r = s.inside(dine)
    for i, (x_, y_) in enumerate(((14, 12), (34, 13), (52, 12), (14, 48), (33, 34), (53, 32), (52, 51))):
        r.put("BanquetTable", x_, y_)
        for j in range(4):
            if (i + j) % 6:
                r.to(x_, y_, 0, j * 90 + i * 25).put("BanquetChair", 0, 4.3)
    fit.put(s, dine, "N", 34, "ServingLine", off=1.8)
    fit.put(s, dine, "E", 34, "Painting2", z=8)
    fit.loot(s, dine, "N", 60, "VendingMachine")
    fit.rubble(s, dine, 8, 16, "ceil")
    # Kitchen
    for a, n in ((6, "KitchenSink"), (28, "Oven")):
        fit.put(s, cook, "N", a, n)
    for a, n in ((34, "Fridge"), (28, "Fridge"), (8, "PantryShelf")):
        fit.put(s, cook, "E", a, n)
    q = s.inside(cook)
    for y_ in (22, 34):
        q.put("SteelCounter", 14, y_)
        q.put("SteelCounter", 22, y_)
        q.put("SteelCounter", 14, y_ - 0.1, 0, 180)
        q.put("SteelCounter", 22, y_ - 0.1, 0, 180)
    fit.loot(s, cook, "W", 40, "WoodenCrate")
    fit.loot(s, cook, "W", 30, "ToolCart")
    # Behind the counter, offices, toilets, cloakroom, gallery
    b = s.inside(back)
    fit.put(s, back, "S", 30, "Bookcase")
    fit.put(s, back, "S", 40, "FilingCabinet")
    fit.loot(s, back, "S", 52, "FilingCabinet")
    fit.office(s, office, "N", 3)
    fit.put(s, office, "E", 15, "OfficeDesk", off=1.8)
    fit.loot(s, office, "W", 20, "WeaponCabinet")
    fit.restroom(s, wc, "N", 1, 5)
    fit.restroom(s, wc, "N", 26, 5)
    fit.loot(s, wc, "E", 10, "WallMedkit")
    for a in (8, 18, 28):
        s.inside(cloak).put("CostumeRail", a, 18, 0, 90)
    fit.loot(s, cloak, "W", 8, "Locker")
    fit.loot(s, cloak, "W", 11, "Locker")
    for a in (6, 19):
        fit.put(s, lifts, "W", a, "LiftDoor")
        fit.put(s, lifts, "E", a, "LiftDoorOpen" if a == 6 else "LiftDoor")
    fit.put(s, lifts, "N", 13, "Couch")
    g = s.inside(hall)
    for i, x_ in enumerate((8, 60, 88, 130, 160)):
        fit.put(s, hall, "S", x_ + (6 if x_ in (60, 130) else 0), f"Painting{i % 3}", z=8)
    for x_ in (100, 122):
        g.put("PotPalm", x_, 14)
    fit.put(s, hall, "S", 100, "Couch")
    fit.put(s, hall, "S", 124, "ArmSeat")
    fit.loot(s, hall, "N", 58, "VendingMachine")
    fit.rubble(s, hall, 11, 22, "ceil")
    return s


def col(f, x, y, h, r=1.5, mat="marble_green", foot="marble_white", cap="gold_old"):
    """A column with its foot and its capital, from the floor to a height."""
    g = f.ghost()
    g.box(foot, x - r * 1.45, y - r * 1.45, 0, x + r * 1.45, y + r * 1.45, 1.1)
    g.lathe(mat, x, y, [(r * 1.25, 1.1), (r * 1.25, 1.5), (r, 1.9), (r * 0.88, h - 2.2), (r * 1.3, h - 1.2)], 14)
    g.box(cap, x - r * 1.4, y - r * 1.4, h - 1.2, x + r * 1.4, y + r * 1.4, h)
    f.collide(x - r, y - r, 0, x + r, y + r, h)


def front(k):
    """The portico with its eight columns, its steps and its name."""
    w, _ = PODIUM
    m = 111
    g = k.ghost()
    for i in range(3):
        k.box("marble_white", m - 38 - i * 1.5, -18 - i * 1.6, -0.6, m + 38 + i * 1.5, -1.4, -i * 0.2)
    for i in range(8):
        col(k, m - 35 + i * 10, -14.5, 25, 1.9, "limestone", "limestone_old", "limestone")
    k.box("limestone", m - 40, -18, 25, m + 40, -1.4, 28.5)
    g.box("gold_old", m - 40.2, -18.2, 28.5, m + 40.2, -1.4, 29.2)
    g.prism("limestone_old", [(m - 41, 29.2), (m + 41, 29.2), (m, 42)], "y", -17.6, -1.4)
    for a, b in (((m - 42.5, 29.4), (m, 43.4)), ((m, 43.4), (m + 42.5, 29.4))):
        g.beam("limestone", (a[0], -10, a[1]), (b[0], -10, b[1]), 18.6, 1.4)
    k.collide(m - 24, -17.6, 29, m + 24, -1.4, 37)
    N.letters(k.to(m, -18.2), "THE BRASS CROWN", 0, 25.5, 2.6, "amber", "BROADWAY", 0.75, 3)
    crown(k.to(m, -17.9, 31.6), 8, True)
    for i in range(5):
        k.put("Downlight" if i in (1, 4) else "DownlightOff", m - 30 + i * 15, -9, 24.98)
    # Cornice and pilasters of the rest of the front
    for a, b in ((0, m - 41), (m + 41, w)):
        g.box("limestone", a - 2.2, -2.4, 21.5, b + (2.2 if b == w else 0), -1.4, 23)
        g.box("limestone", a - 2.6, -2.9, 23, b + (2.6 if b == w else 0), -1.4, 24)
    for x in (0.8, 22, 44, 65, 157, 178, 200, w - 0.8):
        g.box("limestone", x - 1.5, -2.1, -0.6, x + 1.5, -1.4, 21.5)
        g.box("limestone", x - 2, -2.5, -0.6, x + 2, -1.4, 1.6)
    # Urns on the parapet
    for x in (3, 24, 46, 176, 198, w - 3):
        k.ghost().lathe("limestone_old", x, -0.7, [(0.8, 28.4), (0.5, 29), (1.6, 30.6), (1.7, 31.4), (1.0, 31.7), (0, 32.4)], 10)
    for q, yaw in ((m - 36, 25), (m + 34, -30)):
        k.put("LuggageCart", q, -7.6, 0, yaw)


def crown(k, size, lit=False):
    """A crown of brass with balls of light, that looks to -y."""
    h = size
    out = [(-h, 0), (h, 0), (h * 1.12, h * 0.95), (h * 0.55, h * 0.5), (0, h * 1.15), (-h * 0.55, h * 0.5), (-h * 1.12, h * 0.95)]
    k.ghost().mesh("gold", [(x, 0, z) for x, z in out] + [(x, 0.9, z) for x, z in out], [(0, 1, 3), (1, 2, 3), (0, 3, 5), (3, 4, 5), (0, 5, 6), (10, 8, 7), (10, 9, 8), (12, 10, 7), (12, 11, 10), (13, 12, 7), *[(i, i + 7, (i + 1) % 7 + 7, (i + 1) % 7) for i in range(7)]])
    N.tube(k.to(0, -0.2), "amber", [(x * 0.93, z * 0.9 + 0.3) for x, z in out], 0.02 * size, lit, True, 0.3)
    for i in (2, 4, 6):
        x, z = out[i]
        k.ghost().ball("bulb" if lit and i != 6 else "bulb_off", x, 0.4, z + size * 0.08, size * 0.12, 8, 6)


def top(k, s):
    """The roof: a drum of columns with the dome, that one can go into, and the big crown over the front."""
    z = s.z[-1]
    c = k.to(75, 24, z)
    r = 19
    g = c.ghost()
    shapes.disc(g, "marble_floor", 0, 0, r + 1.5, 0.3, 1, 0, 40)
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        if i == 5:  # One fell.
            g.rod("limestone", (r * math.cos(a) + 3, r * math.sin(a) + 4, 1.2), (r * math.cos(a) - 9, r * math.sin(a) + 7, 1.2), 1.1, 1.0, 12)
            continue
        col(c, r * math.cos(a), r * math.sin(a), 18, 1.15, "limestone", "limestone_old", "limestone")
    g.lathe("limestone", 0, 0, [(r - 2.4, 18), (r + 2.4, 18), (r + 2.4, 21), (r + 3.2, 21.4), (r + 3.2, 22.4), (r - 0.5, 22.4)], 32)
    dome = [(r - 0.5, 22.4)] + [((r - 0.8) * math.cos(t), 23 + 15 * math.sin(t)) for t in np.linspace(0.05, 1.36, 8)]
    g.lathe("gold_old", 0, 0, dome, 32, 0, 292)
    g.lathe("ceil", 0, 0, [(x - 0.7, h - 0.6) for x, h in dome][::-1], 32, 0, 292)
    for i in range(33):  # Its ribs; there where the skin fell, one sees them.
        if i % 2 == 0:
            a = 2 * math.pi * i / 32
            pts = [(x * math.cos(a), x * math.sin(a), h) for x, h in dome]
            for p, q in zip(pts, pts[1:]):
                g.beam("rusty", p, q, 0.35, 0.5)
    for j in (2, 4, 6):
        x, h = dome[j]
        for i in range(26, 32):
            a, b = 2 * math.pi * i / 32, 2 * math.pi * (i + 1) / 32
            g.beam("rusty", (x * math.cos(a), x * math.sin(a), h), (x * math.cos(b), x * math.sin(b), h), 0.3)
    g.lathe("gold", 0, 0, [(3.6, 37.4), (3.8, 38.4), (2.6, 38.8), (2.6, 42), (3.2, 42.4), (0.6, 45), (0.3, 50), (0, 52)], 14)
    c.collide(-14, -14, 26, 14, 14, 36)
    # What is under the dome: the last post of somebody.
    c.put("BanquetTable", 0, 0, 0.3)
    c.put("BanquetChair", 4, 2, 0.3, 200)
    shell.loot(c, "MilitaryCrate", -8, 6, 0.3, 30)
    shell.loot(c, "WeaponCabinet", 9, 8.5, 0.3, -45)
    shell.loot(c, "AmmoBox", -5, 9, 0.3, 80)
    c.put("Sandbags", 0, -15, 0.3)
    c.put("Chandelier", 0, 0, 37)
    c.ghost().rod("gold_old", (0, 0, 36.9), (0, 0, 38.4), 0.14, sides=6)
    c.ghost().beam("gold_old", (-3.75, 0, 38.35), (3.75, 0, 38.35), 0.25)
    # The big crown, over the front
    f = k.to(75, 1.5, z)
    for q in (-10, 0, 10):
        f.ghost().beam("steel_dark", (q, 1.2, 0), (q, 1.2, 14), 0.5)
        f.ghost().beam("steel_dark", (q, 1.2, 12), (q, 6.5, 0), 0.3)
    crown(f.to(0, 0, 8), 15, True)
    for x_, y_ in ((22, 12), (30, 12), (120, 10), (130, 14)):
        box(k.to(x_, y_, z))
    shell.debris(k.to(0, 0, z), 40, 30, 130, 48, 24, 5, "limestone_old", (0.8, 2.6))


def box(f):
    """A machine of the air on a roof."""
    f.box("steel_grey", -2.6, -2.2, 0.4, 2.6, 2.2, 4)
    g = f.ghost()
    g.box("steel_dark", -2.4, -2, 0, 2.4, 2, 0.4)
    g.rod("steel_dark", (0, 0, 4), (0, 0, 4.3), 1.7, sides=14)
    for i in range(5):
        g.box("steel_dark", -2.3, -2.25, 0.9 + i * 0.6, 2.3, -2.2, 1.2 + i * 0.6)


def facade(k, s):
    """Cornices and pilasters of the tower."""
    g = k.ghost()
    top_ = s.z[-1]
    for z, o, h in ((0, 0.9, 1.6), (42, 0.8, 1.2), (98, 0.8, 1.2), (top_ - 2.4, 1.0, 1.2), (top_ - 1.2, 1.8, 1.4)):
        g.box("limestone", -1 - o, -1 - o, z, 151 + o, -1, z + h)
        g.box("limestone", -1 - o, 53, z, 151 + o, 53 + o, z + h)
        g.box("limestone", -1 - o, -1, z, -1, 53, z + h)
        g.box("limestone", 151, -1, z, 151 + o, 53, z + h)
    for i in range(7):
        x = i * 25
        g.box("limestone", x - 1.4, -1.7, 1.6, x + 1.4, -1, top_ - 2.4)
    for i in range(6):  # Little iron balconies at the floors of the middle, and pediments.
        x = 12.5 + i * 25
        for n in (4, 5, 8, 9):
            z = s.level(n)
            if (i * 3 + n) % 7 == 0:
                continue
            g.box("limestone", x - 5.6, -3.4, z + 1.2, x + 5.6, -1, z + 1.9)
            parts.rail(g, [(x - 5.4, -1), (x - 5.4, -3.2), (x + 5.4, -3.2), (x + 5.4, -1)], z + 1.9, 2.6, "steel_dark", 2, 2.2, 0.09, False)
        for n in (2, 10):
            z = s.level(n) + 9.9
            g.prism("limestone", [(x - 5.8, z), (x + 5.8, z), (x, z + 2.2)], "y", -1.9, -1)
    # Stains of fire over some windows
    for i, n in ((1, 4), (4, 8), (2, 9)):
        shapes.stain(k.to(12.5 + i * 25, -1.02, s.level(n)), "soot", 0, 9.6, 11, 9, i + n)


def fountain(k):
    """Dry, between the street and the hotel."""
    g = k.ghost()
    r = 25
    k_ = k
    g.lathe("limestone_old", 0, 0, [(r - 2.4, -0.4), (r - 2.4, 1.9), (r - 2.8, 2.2), (r + 0.4, 2.2), (r, 1.7), (r, -0.6)][::-1], 44)
    shapes.disc(g, "tile_pool", 0, 0, r - 2.3, -0.1, 3, 0, 40)
    for i in range(16):
        a = 2 * math.pi * i / 16
        q = k_.to((r - 1.2) * math.cos(a), (r - 1.2) * math.sin(a), 0, math.degrees(a))
        q.collide(-1.4, -5, -0.6, 1.4, 5, 2.2)
    g.lathe("limestone", 0, 0, [(0, 9), (7.5, 9), (8, 9.6), (7.6, 9.6), (6.6, 8.2), (1.8, 6.6), (1.6, 2), (3.4, 0.4), (3.4, -0.2)][::-1], 24)
    g.lathe("limestone", 0, 0, [(0, 15), (4, 15), (4.4, 15.5), (3.2, 14.2), (1, 13), (1, 9)][::-1], 18)
    crown(k.to(0, 0.4, 15.2), 2.6, False)
    k.collide(-2.6, -2.6, 0, 2.6, 2.6, 15)
    for i in range(20):
        a = 2 * math.pi * i / 20
        g.rod("chrome_old", (17 * math.cos(a), 17 * math.sin(a), -0.1), (16.6 * math.cos(a), 16.6 * math.sin(a), 0.9), 0.14, 0.1, 6)
    shell.dune(k, -21, -14, -4, 10, 1.8, (0, 0), 4, z=-0.1)
    shell.dune(k, 3, -16, 20, 0, 1.5, (0, 0), 6, z=-0.1)


def build(k):
    x, y, w, d = P.LOTS["crown"]
    k = k.of("Brass Crown").to(x + 34, y, P.KERB)
    p = podium(k)
    front(k)
    t = k.to(AT[0], AT[1], HIGH).of("Brass Crown torre")
    s, guests = tower.tower(t, "Brass Crown", COUNT, "limestone_old", SHUT, CUT_WEST, CUT_EAST, colors=("paper_cream", "paper_gold", "paper_pink"), carpet="carpet_wine", frame="steel_white", seed=3, coping="limestone")
    s.build("roof_tar", 3.4, "limestone")
    tower.furnish(s, guests, 3)
    facade(t, s)
    top(t, s)
    fountain(k.to(111, -46, 0))
    return p, s
