"""The Starfall Theatre: foyer, stalls, balcony, stage with its tower, dressing rooms, costumes and the room of the projector."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell

UP = 22  # Of the upper foyer.
HALL, TOWER = 50, 66


def foyer(k):
    s = shell.Shell(k, 150, 36, (0, UP, 42), "stucco_night", 1.0, 41)
    low = s.room(1, "Vestíbulo", 0, 0, 150, 36, "paper_wine", "carpet_star", "ceil", (0, 0), dado="panel_wood")
    lounge = s.room(2, "Vestíbulo alto", 0, 0, 150, 20, "paper_gold", "carpet_wine", "ceil", (6, 1), "Globe", dado="panel_wood")
    left = s.room(2, "Pasillo del balcón oeste", 0, 20, 56, 36, "paper_wine", "carpet_wine", "ceil", (3, 1), "Downlight")
    film = s.room(2, "Proyección", 56, 20, 94, 36, "paper_night", "lino_dark", "ceil", (2, 1), "Downlight")
    right = s.room(2, "Pasillo del balcón este", 94, 20, 150, 36, "paper_wine", "carpet_wine", "ceil", (3, 1), "Downlight")
    for c in (57, 69, 81, 93):
        s.door(1, "x", 0, c, 9, 11, "DoorWood", (80, 20, 75, 60)[(c - 57) // 12], True, trim="gold_old")
    for n in (1, 2):
        for c in (6, 18, 132, 144):
            if n == 1 or c in (6, 144, 18):
                s.door(n, "x", 36, c, 6, 9.2, "DoorWood", 75, trim="gold_old")
    for c in (50, 100):
        s.door(1, "x", 36, c, 8, 11, "DoorWood", 80, True, trim="gold_old")
        s.door(2, "x", 36, c, 8, 10, "DoorWood", 78 if c == 50 else 30, True, trim="gold_old")
    s.door(2, "x", 20, 28, 12, 11, None, trim="gold_old")
    s.door(2, "x", 20, 122, 12, 11, None, trim="gold_old")
    s.door(2, "x", 20, 88, 5.4, 9, "DoorGrey", 60, trim="gold_old")
    s.window(2, "x", 36, 75, 5, 3, 5, 2, 1, 1, "steel_dark")
    for i in range(7):
        s.window(2, "x", 0, 15 + i * 20, 9, 13, 2.5, (1, 0, 2, 1, 3, 1, 0)[i], 2, 4, "gold_old")
    s.build("roof_tar", 5, "limestone")
    c = s.inside(low)
    c.put("Chandelier", 75, 18, UP - 1.5, 0, 1.15)
    c.put("ChandelierOff", 35, 18, UP - 1.5)
    c.put("Chandelier", 115, 18, UP - 1.5)
    c.put("TicketBooth", 75, 14)
    fit.put(s, low, "N", 75, "SnackCounter", off=5)
    fit.put(s, low, "N", 75, "WallShelf", z=3)
    c.put("PopcornCart", 87, 28)
    for x in (26, 124):
        c.put("LobbySofa", x, 14)
    for x in (4, 38, 62, 112, 146):
        c.put("PotPalm", x, 32 if x not in (4, 146) else 5)
    fit.loot(s, low, "W", 18, "VendingMachine")
    fit.loot(s, low, "E", 18, "VendingMachine")
    for i, x in enumerate((30, 66, 84, 116)):
        fit.put(s, low, "S", x if i in (0, 3) else (40, 110)[i - 1], f"Painting{i % 3}", z=8)
    fit.rubble(s, low, 7, 24, "ceil")
    c = s.inside(lounge)
    for x in (18, 58, 98, 135):
        fit.put(s, lounge, "N", x if x != 18 else 10, "Couch")
        c.put("CoffeeTable", x if x != 18 else 10, 13)
    c.put("GrandPiano", 112, 9, 0, 30)
    fit.loot(s, lounge, "E", 10, "VendingMachine")
    fit.put(s, lounge, "W", 10, "PotPalm", off=2)
    fit.rubble(s, lounge, 9, 16, "ceil")
    c = s.inside(film)
    c.put("FilmProjector", 19, 11.4, 0, 180)
    fit.put(s, film, "W", 8, "ReelShelf")
    fit.put(s, film, "E", 11.5, "ReelShelf")
    fit.loot(s, film, "S", 10, "WeaponCabinet")
    fit.loot(s, film, "N", 32, "FilingCabinet")
    c.put("OfficeDesk", 23, 5, 0, 10)
    return s


def hall(k):
    """Stalls and balcony. 98 by 70."""
    s = shell.Shell(k, 98, 70, (0, HALL), "stucco_night", 1.0, 42)
    r = s.room(1, "Sala", 0, 0, 98, 70, "paper_wine", "carpet_wine", "ceil_dark", (0, 0), dado="panel_wood")
    for c in (24, 74):
        s.door(1, "x", 0, c, 8, 11, None, trim="gold_old")
        s.windows.append(shell.Window(1, "x", 0, c, 8, 10, UP, 9, 1, 1, "gold_old"))
    s.windows.append(shell.Window(1, "x", 0, 49, 5, 3, UP + 5, 9, 1, 1, "steel_dark"))
    s.windows.append(shell.Window(1, "x", 70, 49, 64, 36, 0, 9, 1, 1, "gold_old"))
    s.build("roof_tar", 3)
    c = s.inside(r)
    rng = np.random.default_rng(3)
    for j in range(9):
        y = 10 + j * 5
        for i, x in enumerate((7, 16.4, 30.3, 39.6, 48.9, 58.2, 67.5, 81.6, 91)):
            if rng.random() < 0.1 or (j == 3 and x in (30.3, 67.5)):  # The pillars of the balcony.
                continue
            c.put("TheatreSeats", x, y, 0, 180)
    # The balcony comes down in steps towards the stage.
    for i in range(5):
        z = UP - i * 1.3
        c.box("core", 0.5, i * 5.2, z - 1.3 - (0.6 if i < 4 else 0), 97.5, (i + 1) * 5.2, z)
        c.ghost().box("carpet_wine", 0.5, i * 5.2, z, 97.5, (i + 1) * 5.2, z + 0.06)
        for x in (24, 74):
            if i:
                c.ghost().box("gold_old", x - 3, i * 5.2 - 0.3, z + 1.2, x + 3, i * 5.2, z + 1.32)
        if i:
            for x in (7, 16.4, 30.3, 39.6, 48.9, 58.2, 67.5, 81.6, 91):
                if rng.random() < 0.85:
                    c.put("TheatreSeats", x, i * 5.2 + 3.2, z, 180)
    z = UP - 5.2
    c.box("paper_gold", 0.5, 26, z - 2, 97.5, 26.7, z + 3)
    c.ghost().box("gold", 0.5, 25.8, z + 3, 97.5, 26.9, z + 3.4)
    for i in range(12):
        x = 5 + i * 8
        c.ghost().box("gold_old", x - 2.6, 26.7, z - 1.2, x + 2.6, 26.9, z + 2.2)
    for x in (22.5, 75.5):
        pillar(c, x + (5 if x < 49 else -5), 24, z - 2.0)
    # Boxes at the sides, only to look at.
    for e, x in ((1, 0.5), (-1, 97.5)):
        for y in (38, 52):
            for h in (13, 25):
                g = c.ghost()
                a, b = sorted((x, x + e * 5))
                g.box("paper_gold", a, y - 5, h, b, y + 5, h + 4)
                g.box("gold", a - 0.1, y - 5.2, h + 4, b + 0.1, y + 5.2, h + 4.4)
                g.box("velvet", *sorted((x, x + e * 0.3))[:1], y - 4.6, h + 4.4, sorted((x, x + e * 0.3))[1], y + 4.6, h + 11)
                g.hexa("gold_old", [(a, y - 2, h - 3), (b if e < 0 else a + 0.6, y - 2, h - 3), (b if e < 0 else a + 0.6, y + 2, h - 3), (a if e > 0 else b - 0.6, y + 2, h - 3)] if e > 0 else [(b - 0.6, y - 2, h - 3), (b, y - 2, h - 3), (b, y + 2, h - 3), (b - 0.6, y + 2, h - 3)], [(a, y - 5, h), (b, y - 5, h), (b, y + 5, h), (a, y + 5, h)])
    # The ceiling: rings of light, and a hole by which the sun comes in.
    g = c.ghost()
    for r_, m in ((9, "gold"), (15, "gold_old"), (21, "gold_old")):
        shapes.ring(g, m, 49, 40, r_ - 0.4, r_ + 0.4, HALL - 2.0, HALL - 1.4, 40)
        for i in range(int(r_)):
            a = 2 * math.pi * i / int(r_)
            g.ball("bulb" if i % 2 else "bulb_off", 49 + r_ * math.cos(a), 40 + r_ * math.sin(a), HALL - 2.1, 0.3, 6, 4)
    c.put("Chandelier", 49, 40, HALL - 1.5, 0, 1.6)
    c.light(49, 45, 32, (1, 0.75, 0.5), 3, 80)
    for i in range(4):
        shell.debris(c, 28, 20 + i * 8, 70, 30 + i * 8, 8, i, "ceil_dark", (0.6, 2.4))
    # Apron of the stage, with steps
    c.box("floor_stage", 14, 58, 0, 84, 71.6, 4.5)
    c.ghost().box("gold_old", 13.8, 57.7, 0, 84.2, 58, 4.7)
    for x in (10.8, 87.2):
        parts.stairs(c.to(x, 60.5), 5.4, 4.5, 7, "floor_stage", rails=(False, False))
        c.box("floor_stage", *( (x - 2.7, 67.5) if x < 49 else (x - 3.2, 67.5)), 0, x + 3.2 if x < 49 else x + 2.7, 69.4, 4.5)
    for i in range(9):
        c.ghost().box("bulb" if i % 3 else "bulb_off", 18 + i * 7.6, 58.4, 4.5, 19.4 + i * 7.6, 59, 5)
    c.put("GrandPiano", 28, 63, 4.5, 40)
    # Frame of the stage
    g.box("gold", 15.6, 68.9, 4.5, 17.6, 71, 37)
    g.box("gold", 80.4, 68.9, 4.5, 82.4, 71, 37)
    g.box("gold", 15.6, 68.9, 35.6, 82.4, 71, 38)
    for r_, col in ((4, "amber"), (2.4, "pink")):
        N.tube(c.to(0, 68.7), col, N.star(49, 42, r_), 0.18, True, True, 0.9)
    return s


def pillar(c, x, y, h):
    c.ghost().lathe("gold_old", x, y, [(1.5, 0), (1.5, 0.8), (0.9, 1.4), (0.8, h - 1.6), (1.5, h - 0.4), (1.5, h)], 12)
    c.collide(x - 0.9, y - 0.9, 0, x + 0.9, y + 0.9, h)


def stage(k):
    """The tower of the stage: 98 by 38."""
    s = shell.Shell(k, 98, 38, (0, TOWER), "stucco_burnt", 1.0, 43)
    r = s.room(1, "Escenario", 0, 0, 98, 38, "block", "epoxy_dark", None, (0, 0), skirt=None)
    s.windows.append(shell.Window(1, "x", 0, 49, 64, 36, 0, 9, 1, 1, "gold_old"))
    for x in (0, 98):
        s.door(1, "y", x, 9, 7, 10, None)
    s.door(1, "x", 38, 92, 9, 11, "DoorGrey", 78, True)
    s.build("roof_tar", 2)
    c = s.inside(r)
    c.box("floor_stage", 10, -2.4, 0, 88, 31, 4.5)
    parts.stairs(c.to(3.5, 9, 0, -90), 7, 4.5, 6.4, "floor_stage", rails=(False, False))
    parts.stairs(c.to(94.5, 9, 0, 90), 7, 4.5, 6.4, "floor_stage", rails=(False, False))
    g = c.ghost()
    # Curtains: the one of the left is still up; the one of the right hangs from one end.
    for i in range(26):
        x, o = 16 + i * 0.75, 0.35 * (i % 2)
        g.box("velvet", x, 2 + o, 4.6 + 0.3 * (i % 3), x + 0.75, 2.6 + o, 37)
    for i in range(18):
        x, o = 68 + i * 0.75, 0.35 * (i % 2)
        g.box("velvet", x, 2 + o, 4.6 + max(0, 12 - i) * 1.5, x + 0.75, 2.6 + o, 37)
    for y in (2.4, 11, 20, 28):  # Bars with lights and cloths.
        g.rod("steel_dark", (12, y, 38), (86, y, 38), 0.16, sides=6)
        for x in (12, 49, 86):
            g.rod("steel_dark", (x, y, 38), (x, y, TOWER - 1), 0.05, sides=4)
    for i in range(7):
        c.put("SpotOn" if i in (1, 5) else "Spot", 20 + i * 9.6, 11, 38)
    # The set: a desert of painted wood, with a moon and a rocket.
    for x0, w, h, y, m in ((14, 26, 15, 26, "stucco_red"), (34, 30, 11, 24, "stucco_yellow"), (58, 27, 17, 27, "stucco_red")):
        g.prism(m, [(x0, 4.5), (x0 + w, 4.5), (x0 + w * 0.8, 4.5 + h * 0.8), (x0 + w * 0.55, 4.5 + h), (x0 + w * 0.3, 4.5 + h * 0.75)], "y", y, y + 0.4)
        g.beam("wood_light", (x0 + w * 0.5, y + 0.4, 4.5 + h * 0.7), (x0 + w * 0.5, y + 4, 4.6), 0.4)
    g.rod("p_yellow", (66, 28.6, 27), (66, 29, 27), 5, sides=24)
    N.tube(c.to(0, 28.4), "amber", N.arc(66, 27, 4.9, 0, 360, 24), 0.16, hold=0.3)
    g.rod("wood_light", (66, 28.8, 32), (66, 28.8, 38), 0.06, sides=4)
    q = c.to(30, 14, 4.5)
    q.ghost().lathe("enamel_cream", 0, 0, [(0, 2.4), (1.4, 2.6), (2, 6), (1.7, 10), (0, 15)], 12)
    for i in range(3):
        a = math.radians(i * 120 + 30)
        q.ghost().beam("enamel_red", (math.cos(a) * 1.4, math.sin(a) * 1.4, 4), (math.cos(a) * 3.6, math.sin(a) * 3.6, 0.6), 0.3, 2.6)
    q.collide(-1.8, -1.8, 0, 1.8, 1.8, 12)
    c.put("MicStand", 49, 1, 4.5)
    c.put("DrumSet", 62, 15, 4.5)
    c.put("SpeakerStack", 14, 8, 4.5, 30)
    c.put("SpeakerStack", 84, 8, 4.5, -30)
    c.put("FlightCase", 78, 20, 4.5, 20)
    c.put("FlightCase", 6, 24, 0, 90)
    shell.loot(c, "WoodenCrate", 73, 22, 4.5, 30)
    shell.loot(c, "ToolCart", 12, 34.6, 0, 0)
    shell.loot(c, "MilitaryCrate", 60, 34.4, 0, 0)
    c.put("CostumeRail", 40, 34.6)
    c.put("CostumeRail", 24, 34.8)
    c.light(49, 12, 26, (1, 0.85, 0.65), 2, 60)
    # The walkway of the ropes, up by a ladder.
    c.box("deck", 0.6, 1, 26, 8, 32, 26.4)
    parts.rail(c, [(8, 1), (8, 32), (6, 32)], 26.4)
    parts.ladder(c, 3.6, 32.3, 0, 26.4, 180)
    c.put("FlightCase", 4, 6, 26.4, 90)
    shell.loot(c, "AmmoBox", 4, 12, 26.4, 30)
    shell.debris(c, 12, 3, 86, 30, 24, 4, "ceil_dark", (0.5, 2.2), 4.5)
    return s


def wing(k, east):
    """What is at a side of the hall: 24 by 110."""
    s = shell.Shell(k, 24, 110, (0, UP, 36), "stucco_night", 1.0, 44 + east)
    a, b = (12, 24) if east else (0, 12)
    c0, c1 = (0, 12) if east else (12, 24)
    side = "oeste este".split()[east]
    s.stairwell(a, 0, 1, 2, "paper_white", f"Escalera {side}", False, {1: 2})
    way = s.room(1, f"Pasillo {side}", c0, 0, c1, 110, "paper_wine", "carpet_wine", "ceil", (1, 7), "Downlight", clear=13)
    s.door(1, "x", 0, (a + b) / 2, 6, 9.2, None)
    s.door(2, "x", 0, (a + b) / 2, 6, 9.2, None)
    s.door(1, "x", 0, (c0 + c1) / 2, 6, 9.2, None)
    s.door(1, "y", 0 if east else 24, 81, 7, 10, "DoorWood", 80, True, trim="gold_old")
    line = 12
    if east:
        rooms = [s.room(1, f"Camerino {i + 1}", 12, 23 + i * 29, 24, 23 + (i + 1) * 29, ("paper_pink", "paper_teal", "paper_gold")[i], "carpet_sand", "ceil", (1, 2), "Downlight", clear=13) for i in range(3)]
        for i, r in enumerate(rooms):
            s.door(1, "y", line, 23 + i * 29 + 14, 5.4, 9, "DoorWood", (-80, -40, -70)[i])
        s.window(1, "y", 24, 95, 8, 5, 5, 3, 2, 1, "steel_white")
    else:
        wc = s.room(1, "Baños", 0, 23, 12, 57, "tile_white", "tile_teal", "ceil", (1, 2), "Downlight", clear=13, skirt=None)
        shop = s.room(1, "Taller de decorados", 0, 57, 12, 110, "block", "epoxy_dark", "ceil", (1, 3), "Downlight", clear=13)
        s.door(1, "y", line, 40, 5.4, 9, "DoorWhite", 80)
        s.door(1, "y", line, 66, 5.4, 9, "DoorGrey", 80)
    top = s.room(2, "Almacén de trajes" if not east else "Sala de ensayo", 0, 23, 24, 110, "paper_cream", "floor_wood", "ceil", (2, 5), "Downlight")
    land = s.room(2, f"Rellano {side}", c0, 0, c1, 23, "paper_wine", "carpet_wine", "ceil", (1, 1), "Downlight")
    if not east:
        s.door(2, "x", 0, 18, 6, 9.2, None)
    else:
        s.door(2, "y", 12, 3, 5.0, 9, None)
    s.door(2, "x", 23, (c0 + c1) / 2, 5.6, 9.2, "DoorWood", 75)
    for y in (40, 62, 84):
        s.window(2, "y", 24 if east else 0, y, 8, 6, 4, (1, 3, 2)[y % 3], 2, 1, "steel_white")
    s.build("roof_tar", 3)
    if east:
        for i, r in enumerate(rooms):
            fit.put(s, r, "E", 5, "MakeupTable")
            fit.put(s, r, "E", 11, "MakeupTable")
            for y in (5, 11):
                s.inside(r).put("DinerChair", 7.8, y, 0, 90 + 20 * i)
            s.inside(r).put("CostumeRail", 8.6, 24.6, 0, 0)
            fit.put(s, r, "E", 19, ("Couch", "ArmSeat", "Couch")[i])
            fit.loot(s, r, "S", 3.5, ("Locker", "WeaponCabinet", "Locker")[i])
        t = s.inside(top)
        t.ghost().box("mirror", 0.6, 20, 0.4, 0.7, 70, 9)
        t.ghost().rod("wood_light", (1.6, 20, 3.4), (1.6, 70, 3.4), 0.13, sides=8)
        for y in range(20, 71, 10):
            t.ghost().beam("gold_old", (1.6, y, 3.4), (0.3, y, 3.4), 0.12)
        t.put("GrandPiano", 14, 74, 0, 200)
        t.put("SpeakerStack", 20, 5, 0, 180, 0.8)
        fit.loot(s, top, "N", 5, "WoodenCrate")
        fit.put(s, top, "N", 16, "LockerBankOpen1")
        fit.rubble(s, top, 4, 18, "ceil")
    else:
        for i in range(5):
            fit.put(s, wc, "W", 4 + i * 4.3, "ToiletStall" if i % 2 else "ToiletStallOpen")
        fit.put(s, wc, "N", 6, "Sinks")
        fit.loot(s, wc, "S", 8, "WallMedkit")
        fit.put(s, shop, "W", 18, "Workbench", off=1.8)
        fit.put(s, shop, "W", 32, "HeavyRack")
        fit.put(s, shop, "W", 43, "HeavyRack")
        fit.loot(s, shop, "N", 6, "ToolCart")
        t = s.inside(top)
        for i in range(8):
            for x in (7, 17):
                if (i * 2 + x) % 9:
                    t.put("CostumeRail", x, 8 + i * 9.6, 0, 6 * ((i + x) % 3 - 1))
        fit.loot(s, top, "N", 5, "WoodenCrate")
        fit.loot(s, top, "N", 12, "MilitaryCrate")
        fit.put(s, top, "E", 80, "HatStand", off=1)
    fit.rubble(s, way, 5 + east, 10, "ceil")
    return s


def front(k):
    """The marquee, the fins and the upright sign with its falling star."""
    g = k.ghost()
    z = 13.4
    k.box("enamel_dark", 40, -20, z, 110, -1.1, z + 6)
    for a, b in (((40, -20.1), (110, -20.1)), ((110.1, -20), (110.1, -1.2)), ((39.9, -1.2), (39.9, -20))):
        f = g.wall("enamel_red", a, b, z - 0.2, z + 6.4, 0.3)
        l = math.dist(a, b)
        words = "THE LAST ENCORE\nONE NIGHT ONLY" if l > 40 else "STARFALL\nTONIGHT"
        N.marquee(f.to(l / 2, -0.4, z + 0.9), l - 5, 4.6, words, "enamel_cream", seed=int(l), deep=0.2)
    for i in range(6):
        for j in range(2):
            k.put("Downlight" if (i + j) % 3 == 0 else "DownlightOff", 47 + i * 11.2, -15 + j * 9, z)
    for x in (41, 109):
        k.box("gold_old", x - 0.7, -19.6, -0.6, x + 0.7, -18.2, z)
    # Fins of the front, higher towards the middle.
    for i, x in enumerate((30, 36, 42, 48, 54, 96, 102, 108, 114, 120)):
        h = 46 + 4 * (4 - abs(i - 4.5) + 0.5) * 1.6
        g.box("limestone", x - 0.9, -2.6, 19.8, x + 0.9, -1, h)
        N.tube(k.to(x, -2.8), "violet" if i % 2 else "pink", [(0, 21), (0, h - 1)], 0.16, i not in (3, 8))
    # The sign: letters one over the other and the star on top.
    f = k.to(75, -3.4, 21)
    f.ghost().box("enamel_blue", -5, 0.8, 0, 5, 2.4, 52)
    f.collide(-5, -1, 0, 5, 2.4, 52)
    f.ghost().box("enamel_blue", -4.4, -5, 1, 4.4, 1, 50, 0.6)
    for yaw, wide in ((0, 0), (90, 1), (-90, 1)):
        q = f.to(*((0, -5.1) if yaw == 0 else (4.5, -2) if yaw == 90 else (-4.5, -2)), 0, yaw)
        for i, c in enumerate("STARFALL"):
            N.letters(q, c, 0, 43 - i * 5.7, 4.9 if not wide else 4.2, "amber", "BROADWAY", (0.8, 0.8, 0.5)[wide], i + 3 + yaw, y=-0.05)
    N.bulbs(f.to(0, -5.15), N.rect(8, 48.2, 0, 1.2), 1.7, 0.28, 6, 0.6)
    for r, c in ((8, "amber"), (6, "white"), (4, "pink")):
        N.tube(f.to(0, -2), c, N.star(0, 58, r), 0.24, c != "white", True, 1, True)
    f.ghost().beam("steel_dark", (0, -1, 50), (0, -1, 66), 0.6)
    f.ghost().beam("steel_dark", (-7.6, -1, 60.4), (7.6, -1, 60.4), 0.4)
    for i in range(5):
        N.tube(f.to(0, -2), ("cyan", "violet")[i % 2], [(6 + i * 1.6, 62 - i * 2.6), (22 + i * 2, 71 - i * 2.6)], 0.2, i != 3, False, 0.4)
        f.ghost().beam("steel_dark", (0, -1, 60 - i * 1.4), (6 + i * 1.6, -1.6, 62 - i * 2.6), 0.22)
        f.ghost().beam("steel_dark", (6 + i * 1.6, -1.6, 62 - i * 2.6), (22 + i * 2, -1.6, 71 - i * 2.6), 0.18)
    for x in (14, 27, 123, 136):  # Boards of the shows
        N.panel(k.to(0, -1.5), "gold_old", [(x - 3.4, 2.4), (x + 3.4, 2.4), (x + 3.4, 11.6), (x - 3.4, 11.6)], 0, 0.4)
        N.panel(k.to(0, -1.6), "paper_old", [(x - 3, 2.8), (x + 3, 2.8), (x + 3, 11.2), (x - 3, 11.2)], 0, 0.3)
        k.text("p_red", "THE LAST", x, -1.6, 8.8, 1.2, font="BROADWAY")
        k.text("p_red", "ENCORE", x, -1.6, 7.4, 1.3, font="BROADWAY")
        g.mesh("p_violet", [(p, -1.68, q) for p, q in N.star(x, 5, 1.8)], [(0, 1, 9), (2, 3, 1), (4, 5, 3), (6, 7, 5), (8, 9, 7), (1, 3, 5, 7, 9)])


def build(k):
    x, y, w, d = P.LOTS["theatre"]
    k = k.of("Starfall Theatre").to(x + 4, y, P.KERB)
    out = [foyer(k), hall(k.to(26, 38).of("Starfall sala")), stage(k.to(26, 110).of("Starfall escenario")), wing(k.to(0, 38), 0), wing(k.to(126, 38), 1)]
    front(k)
    return out
