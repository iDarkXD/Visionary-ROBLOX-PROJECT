"""Sixth batch: the hospital with its tents, the clinic, the laboratories, the school with its gymnasium and the city hall with its clock."""

import math

import numpy as np

import base  # noqa: F401
import facade as F
import generic as G
import house
import kit
import parts
import rooms
import shapes
from leisure import VOID, molding

WET = dict(floor="tile_floor", wall="tile_old")
CLEAN = dict(floor="vinyl", wall="paper_white")


def doors_out(h, m, line, xs, **more):
    for x in xs:
        h.door(m, "x", line, x, **more)


# ------------------------------------------------------------------------------- Rooms of their own


def triage(p):
    for i in range(4):
        p.put("HospitalBed", p.x0 + 6 + i * 9, p.y0 + 5, 180)
    p.loose("Stretcher", 3)
    p.wall("MedShelf", "NSEW", n=2)
    p.wall("OxygenTanks", "NSEW", corner=True)
    p.loose("DripStand", 3)
    p.loose("Wheelchair", 2)
    p.mess(10, 0.8)
    p.loot("medical", 2)


def morgue(p):
    p.wall("DepositBoxes", "NSEW", n=2)
    p.wall("SteelCounter", "NSEW")
    p.loose("Stretcher", 2)
    p.mess(3, 0.4)
    p.loot("medical")


def nursery(p):
    p.wall("Dresser", "NSEW", n=2)
    p.loose("CoffeeTable", 2)
    p.wall("Bookcase", "NSEW", n=2)
    p.put("Rug1", p.cx, p.cy, 0, solid=False)
    p.mess(6, 0.4)
    p.loot("home")


def canteen(p):
    p.wall("ServingLine", p.far())
    p.rows("BarrackTable", 13, 9.5, 0, (0.04, 0.96), (0.05, 0.75), 0.1, 9)
    p.wall("VendingMachine", "NSEW", n=2, corner=True)
    p.wall("Bin", "NSEW", n=2)
    p.mess(14, 1)
    p.loot("food", 4)


def kitchen_big(p):
    p.wall("Range", "NSEW", n=2)
    p.wall("Fridge", "NSEW", n=2, corner=True)
    p.wall("KitchenSink", "NSEW")
    p.wall("PantryShelf", "NSEW", n=2)
    p.centre("SteelCounter")
    p.mess(4, 0.4)
    p.loot("food", 3)


def lockers(p):
    """A corridor of a school."""
    for i in range(int(p.w / 11)):
        if i % 2 == 0:
            p.wall("LockerBank" if i % 4 else "LockerBankOpen0", "NS")
    p.wall("Bin", "NSEW")
    p.loose("Backpack0", 3)
    p.mess(18, 1)
    p.loot("school", 2)


def tanks(p):
    """The great laboratory: six tanks of glass, two of them broken from inside."""
    for i in range(3):
        for j in range(2):
            x, y = p.x0 + p.w * (i + 0.5) / 3, p.y0 + p.d * (0.3 + 0.4 * j)
            p.put("TankLabBroken" if (i, j) in ((1, 0), (2, 1)) else "TankLab", x, y, 0)
    p.wall("Workstation", "NSEW", n=3)
    p.wall("ServerRack", "NSEW", n=2, corner=True)
    p.wall("LabBench", "NS", n=2)
    p.mess(12, 0.8)
    p.loot("medical", 3)
    p.k.mark("Zombies", p.cx, p.cy, 0, 0, count=5)


def council(p):
    """The benches of the public and the great table of the councillors."""
    for j in range(4):
        for c in (0.27, 0.73):
            p.put("Seats" if (j + int(c * 4)) % 3 else "SeatsOld", p.x0 + p.w * c, p.y1 - 9 - j * 4, 0, walk=False)
    k = p.k
    k.box("boards", p.x0 + 6, p.y0 + 0.4, 0, p.x1 - 6, p.y0 + 11, 1.2)
    for i in range(3):
        x = p.cx + (i - 1) * 13
        k.box("boards_dark", x - 6, p.y0 + 6.4, 1.2, x + 6, p.y0 + 9.4, 4.6)
        k.ghost().box("granite_rose", x - 6.3, p.y0 + 6.1, 4.6, x + 6.3, p.y0 + 9.7, 4.9)
        k.put("SwivelChair", x, p.y0 + 3.4, 1.2, 180)
    p.wall("Bookcase", "W")
    p.mess(12, 0.8)
    p.loot("office", 2)


def great_hall(p):
    k = p.k
    for x in (0.2, 0.8):
        for y in (0.25, 0.75):
            u, v = p.x0 + p.w * x, p.y0 + p.d * y
            k.drum("stone", u, v, 0, 1.7, p.h.clear(p.n), 14)
            k.ghost().drum("granite_rose", u, v, 0, 2.3, 1.6, 14)
    p.put("Reception", p.cx, p.cy + 6, 0)
    p.wall("Couch", "EW", n=2)
    p.wall("Plant", "EW", n=2, corner=True)
    p.put("CotField", p.x0 + p.w * 0.35, p.cy - 6, 70)
    p.put("CratePile", p.x0 + p.w * 0.66, p.cy - 5, 20)
    p.mess(18, 1)
    p.loot("survivor", 2)


rooms.RECIPES.update({f.__name__: f for f in (triage, morgue, nursery, canteen, kitchen_big, lockers, tanks, council, great_hall)})


def props(store):
    if "TankLab" in store.props:
        return
    for name, broken in (("TankLab", False), ("TankLabBroken", True)):
        p = kit.prop(store, name)
        g = p.ghost()
        g.drum("steel_dark", 0, 0, 0, 3.2, 1.6, 20)
        g.drum("steel_light", 0, 0, 1.6, 2.9, 0.4, 20)
        g.drum("steel_dark", 0, 0, 9.4, 3.0, 1.6, 20)
        for a in range(4):
            c, s = math.cos(a * math.pi / 2 + 0.6), math.sin(a * math.pi / 2 + 0.6)
            g.rod("steel_grey", (c * 2.8, s * 2.8, 2), (c * 2.8, s * 2.8, 9.4), 0.15, sides=6)
        n = 20
        for i in range(n):
            if broken and 3 < i < 13:
                if i % 3 == 0:
                    a0, a1 = 6.283 * i / n, 6.283 * (i + 1) / n
                    q = [(2.6 * math.cos(a0), 2.6 * math.sin(a0), 2), (2.6 * math.cos(a1), 2.6 * math.sin(a1), 2), (2.6 * math.cos(a0), 2.6 * math.sin(a0), 3.6)]
                    g.mesh("glass_green", q, [(0, 1, 2), (2, 1, 0)])
                continue
            a0, a1 = 6.283 * i / n, 6.283 * (i + 1) / n
            q = [(2.6 * math.cos(a0), 2.6 * math.sin(a0)), (2.6 * math.cos(a1), 2.6 * math.sin(a1))]
            g.mesh("glass_green", [(*q[0], 2), (*q[1], 2), (*q[1], 9.4), (*q[0], 9.4)], [(0, 1, 2, 3), (3, 2, 1, 0)])
        if not broken:
            g.drum("glass_tower_green", 0, 0, 2, 2.3, 3.4, 16)
            p.light(0, 0, 6, (0.4, 1, 0.6), 0.7, 14)
        else:
            shapes.disc(g, "glass_green", 1.5, 2.5, 3.4, 0.03, 3, 0.4, 18)
        p.collide(-3, -3, 0, 3, 3, 11)
    p = kit.prop(store, "Hoop")  # Of basketball, against a wall at +y: its ring is 10 high.
    g = p.ghost()
    g.box("sign_white", -3, -1.4, 9.4, 3, -1.1, 13)
    g.box("sign_red", -1, -1.45, 10, 1, -1.4, 11.4)
    g.beam("steel_dark", (0, 0, 11), (0, -1.2, 11), 0.5)
    shapes.ring(g, "sign_orange" if "sign_orange" in _table() else "sign_red", 0, -2.5, 0.85, 1.0, 9.9, 10.0, 14)
    p = kit.prop(store, "HoopPost")
    g = p.ghost()
    g.rod("steel_dark", (0, 3, 0), (0, 3, 11), 0.35, sides=8)
    g.beam("steel_dark", (0, 3, 11), (0, 0, 11), 0.4)
    g.box("sign_white", -3, -0.3, 9.4, 3, -0.1, 13)
    g.box("sign_red", -1, -0.35, 10, 1, -0.3, 11.4)
    shapes.ring(g, "sign_red", 0, -1.4, 0.85, 1.0, 9.9, 10.0, 14)
    p.collide(-0.5, 2.5, 0, 0.5, 3.5, 11)


def _table():
    import mats
    return mats.TABLE


# ------------------------------------------------------------------------------- Hospital


def hospital(k):
    x, y, yaw = G.spot("W", -404, 172, 140, 96)
    w, d = 140, 96
    n = 6
    h = house.House(k, "Hospital", x, y, yaw, w, d, (15,) + (13,) * (n - 1), "stucco_white", "paper_white", 61)
    h.lit, h.trim = 0.35, "steel_grey"
    c0, c1 = 42, 54
    s1, s2 = 0, w - 16
    h.stair(s1, c1, s1 + 16, c1 + 24, 0, n)
    h.stair(s2, c1, s2 + 16, c1 + 24, 0, n)
    for m in range(n + 1):
        for s in (s1, s2):
            h.door(m, "x", c1, s + 8, leaf="DoorGrey")
    # Behind the stairs there is a store on each floor, that opens to the room beside it
    f = lambda **q: {**CLEAN, **q}
    south = {
        0: ((("pharmacy", 26, f()), ("waiting", 0, f(leaf="Door")), ("triage", 44, f()))),
        1: ((("surgery", 28, f(wall="tile_mint" if "tile_mint" in _table() else "tile_old")), ("surgery", 28, f(wall="tile_old")), ("lab", 0, f(floor="tile_store")), ("office", 24, f()))),
        2: ((("ward", 0, f()), ("exam", 22, f()), ("ward", 0, f()))),
        4: ((("exam", 0, f()), ("exam", 0, f()), ("nursery", 30, f(wall="paper_blue")), ("exam", 0, f()), ("office", 0, f()))),
        5: ((("refuge", 0, f()), ("ward", 0, f()), ("storage", 24, f(floor="smooth")))),
    }
    north = {
        0: ("canteen", "kitchen_big", "morgue"), 1: ("storage", "surgery", "server"), 2: ("breakroom", "ward", "toilets"), 4: ("meeting", "waiting", "office"), 5: ("lab", "empty", "toilets"),
    }
    h.same[3] = 2
    for m in range(n):
        q = h.like(m)
        h.room(m, "corridor", 0, c0, w, c1, floor="vinyl", wall="paper_white", base="steel_white", base_high=3)
        xx, left = 0, w - sum(r[1] for r in south[q])
        many = sum(1 for r in south[q] if not r[1])
        for kind, ww, more in south[q]:
            more = dict(more)
            ww = ww or left / many
            h.door(m, "x", c0, xx + ww / 2, 7, 9.4, more.pop("leaf", "DoorWhite"), both=True)
            h.room(m, kind, xx, 0, xx + ww, c0, **more)
            xx += ww
        a, b, c = north[q]
        for kind, u0, u1 in ((a, 16, 56), (b, 56, 96), (c, 96, w - 16)):
            h.room(m, kind, u0, c1, u1, d, **(WET if kind == "toilets" else CLEAN))
            h.door(m, "x", c1, (u0 + u1) / 2, leaf="DoorWhite")
        for u0, u1, line in ((0, 16, 16), (w - 16, w, w - 16)):
            h.room(m, "storage" if m % 2 else "office", u0, c1 + 24, u1, d, floor="smooth" if m % 2 else "vinyl")
            h.door(m, "y", line, 87, leaf="DoorGrey")
        for t in (60.5, 69.5):
            h.floor(m).put("ElevatorDoors", t, c0 + 0.52, 0.06, 180) if False else None
    h.door(0, "x", 0, 61, 12, 10, "Door", both=True)
    h.door(0, "x", 0, 118, 14, 11, "none")
    h.door(0, "x", d, 76, leaf="DoorGrey")
    h.door(0, "y", w, 48, 8, 9.4, "DoorGrey", both=True)
    for s in "SN":
        h.row(range(n), s, 5, 10, 14, 7.4, 6.4, 3.4, "office", skip=() if s == "S" else (0, 13))
    for s in "WE":
        h.row(range(1, n), s, 6, 12, 3, 7, 6.4, 3.4, "office")
        h.window(0, s, 12, 7, 6.4, 3.4, kind="office") if s == "W" else None
    h.build(rooms.furnish)
    F.plinth(h, "granite_rose", 2.4)
    F.bands(h, "spandrel", range(1, n), 0.3, 1.8, z=-0.5)
    F.pilasters(h, "S", [0, 40, 80, 100, 140], "stucco_sand", 3, 1.0, range(n))
    F.cornice(h, "stucco_sand", 0.8, 1.4)
    t = h.front("S", 0)  # The way in of the ambulances
    t.box("stucco_white", 104, -13, 12.6, 134, -1, 14.4)
    t.ghost().box("sign_red", 104, -13.3, 12.8, 134, -13, 14.2)
    t.text("paint_white", "EMERGENCY", 119, -13.32, 13, 1.1)
    for u in (106, 132):
        t.box("stucco_white", u - 1, -12, 0, u + 1, -10, 12.6)
    t.put("Ambulance", 119, -22, -1.3, 86)
    t.put("Ambulance", 125, -9, -0.6, 178) if False else None
    F.letters(h, "S", 61, 12.2, "ST. HELENA HOSPITAL", 2.0, "sign_blue", 0)
    F.letters(h, "S", 60, 11.6, "HOSPITAL", 5.6, "sign_blue", 5, gone=(3,))
    # The roof, with its helipad
    r = h.k.of(h.zone(n - 1)).to(0, 0, h.top + 0.1)
    c = r.to(70, 40, 0)
    c.box("smooth", -21, -21, 0, 21, 21, 3)
    shapes.ring(c.ghost(), "paint_yellow", 0, 0, 16, 17.4, 3.02, 3.05, 40)
    for a in ((-6, -8, -3.6, 8), (3.6, -8, 6, 8), (-3.6, -1.2, 3.6, 1.2)):
        c.ghost().box("paint_white", a[0], a[1], 3.02, a[2], a[3], 3.05)
    for i in range(3):
        c.box("smooth", -4, -21 - 1.4 * (i + 1), 0, 4, -21 - 1.4 * i, 3 - 0.75 * (i + 1))
    c.mark("Loot", 14, 14, 3, 0, kind="rare")
    for u, v in ((24, 80), (110, 82), (118, 24)):
        r.put("RoofUnit", u, v, 0, 0)
    G.ruins(h, (("corner", "SW", 3, 24, 22), ("fire", "S", 2, 92), ("hole", "N", 78, 4, 10)), 61)
    # The tents of the first days, at the back
    q = k.of("Hospital patio").to(0, 0, 0.62)
    q.ghost().box("road", -304, 212, -0.05, -222, 319, 0.02)
    for i, (u, v, a) in enumerate(((-284, 296, 90), (-284, 262, 90), (-250, 240, 0))):
        q.put("TentMedical", u, v, 0, a)
    for u, v, name, a in ((-244, 300, "Ambulance", 30), (-262, 276, "Stretcher", 20), (-256, 284, "Stretcher", 80), (-238, 268, "CratePile", 0), (-232, 262, "OxygenTanks", 0), (-268, 226, "Wheelchair", 30), (-240, 284, "Barrier", 90), (-228, 306, "Barrier", 0), (-296, 230, "Dumpster", 90)):
        q.put(name, u, v, 0, a)
    q.mark("Loot", -248, 274, 0, 0, kind="medical")
    q.mark("Zombies", -250, 270, 0, 0, count=5)
    return h


def clinic(k):
    x, y, yaw = G.spot("W", 592, -250, 80, 56)
    h = house.House(k, "Clínica", x, y, yaw, 80, 56, (13, 12), "stucco_teal", "paper_white", 63)
    h.lit = 0.35
    h.stair(0, 32, 16, 56, 0, 2)
    f = CLEAN
    house.corridor_floor(h, 0, 23, 32, [("waiting", 0, f), ("exam", 20, f), ("exam", 20, f)], [("stair", 16), ("pharmacy", 26, f), ("surgery", 0, f), ("toilets", 14, WET)], "vinyl", "paper_white", leaf="DoorWhite")
    house.corridor_floor(h, 1, 23, 32, [("exam", 0, f), ("exam", 0, f), ("office", 24, f)], [("stair", 16), ("ward", 0, f), ("breakroom", 20, f)], "vinyl", "paper_white", leaf="DoorWhite")
    h.door(2, "x", 32, 8, leaf="DoorGrey")
    h.door(0, "x", 0, 20, 10, 9.6, "Door", both=True)
    h.door(0, "x", 56, 46, leaf="DoorGrey")
    h.row((0, 1), "S", 5, 10, 8, 7, 6, 3, "office")
    h.row((0, 1), "N", 25, 10, 5, 6, 6, 3, "office")
    h.row((0, 1), "E", 10, 12, 1, 6, 6, 3, "office")
    h.build(rooms.furnish)
    F.plinth(h, "stone_base", 1.8)
    F.cornice(h, "stucco_white", 0.7, 1.2)
    F.awning(h, "S", 20, 16, 11.4, "awning_tan", torn=0.2)
    F.letters(h, "S", 52, 1.2 + 9.2, "SUNRISE CLINIC", 1.9, "mullion_dark", 1)
    F.roof(h, 63, 1)
    G.ruins(h, (("corner", "SE", 1, 13, 14),), 63)


# ------------------------------------------------------------------------------- Laboratories


def laboratories(k):
    x, y, yaw = G.spot("E", -602, 192, 112, 122)
    w, d = 112, 122
    h = house.House(k, "Laboratorios", x, y, yaw, w, d, (18, 13, 13, 13), "stucco_white", "paper_white", 65)
    h.lit, h.trim = 0.4, "steel_grey"
    for n in range(5):
        h.door(n, "x", 38, 8, leaf="DoorGrey")
        if n < 4:
            h.door(n, "x", 38, w - 8, leaf="DoorGrey")
    h.stair(0, 38, 16, 62, 0, 4)
    h.stair(w - 16, 38, w, 62, 0, 3)
    lab_ = dict(floor="tile_store", wall="paper_white")
    fronts = {0: (("hall_office", 0, dict(floor="marble_floor", wall="paper_white")), ("meeting", 34, dict(floor="carpet_blue"))), 1: (("office", 0), ("open_office", 60), ("office", 0)), 2: (("lab", 0, lab_), ("lab", 0, lab_)), 3: (("lab", 0, lab_), ("office", 28), ("server", 34, dict(floor="lino_dark")))}
    for n in range(4):
        h.room(n, "corridor", 0, 28, w, 38, floor="vinyl", wall="paper_white", base="steel_grey", base_high=2)
        xx = 0
        left = w - sum(r[1] for r in fronts[n])
        many = sum(1 for r in fronts[n] if not r[1])
        for r in fronts[n]:
            ww = r[1] or left / many
            h.room(n, r[0], xx, 0, xx + ww, 28, **{"floor": "carpet_plain", **(r[2] if len(r) > 2 else {})})
            h.door(n, "x", 28, xx + ww / 2, leaf="DoorWhite")
            xx += ww
        for u0, u1, line, kind in ((0, 16, 16, "storage"), (w - 16, w, w - 16, "toilets")):
            h.room(n, kind, u0, 62, u1, 92, **(WET if kind == "toilets" else dict(floor="smooth")))
        h.room(n, "storage" if n else "lab", 0, 92, w, d, **lab_)
        h.door(n, "y", 16, 80, leaf="DoorGrey") if n >= 2 else h.door(n, "x", 92, 8, leaf="DoorGrey")
        h.door(n, "y", w - 16, 80, leaf="DoorGrey") if n >= 2 else h.door(n, "x", 92, w - 8, leaf="DoorGrey")
    # The middle: the hall of the tanks, two floors high; over it, laboratories
    h.room(0, "tanks", 16, 38, w - 16, 92, floor="tile_store", wall="steel_white", ceiling=None, lamps=(0, 0))
    h.door(0, "x", 38, 56, 10, 11, "DoorGrey", both=True)
    h.door(0, "x", 92, 56, 10, 11, "DoorGrey", both=True)
    h.room(1, "nothing", 16, 38, w - 16, 92, wall="steel_white", floor=None, lamps=(4, 2))
    h.hole(1, 27, 49, w - 27, 81)  # A gallery goes around, over the tanks
    h.door(1, "x", 38, 56, leaf="DoorGrey")
    h.door(1, "x", 92, 56, leaf="DoorGrey")
    for n in (2, 3):
        h.room(n, "lab", 16, 38, 64, 92, **lab_)
        h.room(n, "server" if n == 2 else "refuge", 64, 38, w - 16, 92, floor="lino_dark")
        h.door(n, "x", 38, 40, leaf="DoorWhite")
        h.door(n, "x", 38, 80, leaf="DoorWhite")
        h.door(n, "x", 92, 40, leaf="DoorWhite")
    h.door(0, "x", 0, 39, 12, 10.4, "Door", both=True)
    h.door(0, "x", d, 30, leaf="DoorGrey")
    for s in "SEWN":
        long = w if s in "SN" else d
        c = round(long / 11)
        h.row((1, 2, 3), s, long / c / 2, long / c, c, long / c - 2.4, 6.4, 3, "office", skip=[i for i in range(c) if s in "EW" and 36 < ((i + 0.5) * long / c if s == "E" else (i + 0.5) * long / c) < 64])
    h.row([0], "S", 8, 12, 9, 9, 9, 2, "shop")
    h.build(rooms.furnish)
    g1 = h.floor(1)
    parts.rail(g1, [(27, 49), (w - 27, 49), (w - 27, 81), (27, 81), (27, 49)], 0, 3.6, "steel_grey")
    F.plinth(h, "granite_black", 2)
    F.bands(h, "spandrel_green", (1, 2, 3), 0.35, 2.6, z=-0.6)
    F.cornice(h, "mullion_dark", 0.6, 1.4)
    F.letters(h, "S", 76, 13.6, "NOVALIS RESEARCH", 2.4, "mullion_dark", 0, gone=(11,))
    r = h.k.of(h.zone(3)).to(0, 0, h.top + 0.1)  # A greenhouse on the roof
    t = r.to(62, 84, 0)
    for u in range(-18, 19, 9):
        for v in (-12, 12):
            t.ghost().box("steel_white", u - 0.2, v - 0.2, 0, u + 0.2, v + 0.2, 9)
        t.ghost().beam("steel_white", (u, -12, 9), (u, 0, 13), 0.35)
        t.ghost().beam("steel_white", (u, 12, 9), (u, 0, 13), 0.35)
        if u < 18:
            if u != -9:
                t.box("glass", u, -12.05, 0.2, u + 9, -11.95, 9)
            t.box("glass", u, 11.95, 0.2, u + 9, 12.05, 9)
            if u != 0:
                t.ghost().mesh("glass", [(u, -12, 9), (u + 9, -12, 9), (u + 9, 0, 13), (u, 0, 13)], [(0, 1, 2, 3), (3, 2, 1, 0)])
            t.ghost().mesh("glass", [(u, 12, 9), (u + 9, 12, 9), (u + 9, 0, 13), (u, 0, 13)], [(0, 1, 2, 3), (3, 2, 1, 0)])
    for i in range(6):
        t.put("Planter", -13.5 + (i % 3) * 13.5, -5 + 10 * (i // 3), 0, 0)
        t.put("Shrub", -13.5 + (i % 3) * 13.5, -5 + 10 * (i // 3), 1.2, i * 50)
    t.mark("Loot", 0, 0, 0, 0, kind="medical")
    for u, v in ((24, 14), (88, 16), (98, 78)):
        r.put("RoofUnit", u, v, 0, 0)
    G.ruins(h, (("hole", "S", 88, 2, 11), ("corner", "NE", 2, 18, 0)), 65)


# ------------------------------------------------------------------------------- School


def school(k):
    x, y, yaw = G.spot("E", -548, -252, 160, 72)
    w, d = 160, 72
    h = house.House(k, "Escuela", x, y, yaw, w, d, (13.4, 13), "brick_red", "paper_wall", 67)
    h.lit = 0.3
    c = lambda i, **q: dict(floor=("vinyl", "boards", "lino")[i % 3], wall=("paper_blue", "paper_green", "paper_wall", "paper_rose")[i % 4], **q)
    h.stair(0, 42, 16, 72, 0, 2)
    h.stair(w - 16, 42, w, 72, 0, 1)
    house.corridor_floor(h, 0, 30, 42, [("office", 26, c(1)), ("classroom", 0, c(0)), ("lobby", 24, c(2)), ("classroom", 0, c(1)), ("classroom", 0, c(2))], [("stair", 16), ("canteen", 58, dict(floor="checker")), ("kitchen_big", 24, WET), ("toilets", 0, WET), ("toilets", 0, WET), ("stair", 16)], "vinyl", "paper_wall", "lockers", "DoorWood")
    house.corridor_floor(h, 1, 30, 42, [("classroom", 0, c(2)), ("classroom", 0, c(3)), ("lab", 0, c(0)), ("classroom", 0, c(1))], [("stair", 16), ("books", 52, dict(floor="boards", wall="paper_green")), ("classroom", 0, c(3)), ("office", 26, c(1)), ("toilets", 14, WET), ("stair", 16)], "vinyl", "paper_wall", "lockers", "DoorWood")
    h.door(2, "x", 42, 8, leaf="DoorGrey")
    lobby = next(r for r in h.rooms if r["kind"] == "lobby")["box"]
    h.door(0, "x", 0, (lobby[0] + lobby[2]) / 2, 12, 9.6, "DoorWood", both=True)
    h.door(0, "x", d, 45, 8, 9.4, "DoorGrey", both=True)
    h.row((0, 1), "S", 6.7, 13.3, 12, 9.4, 6.8, 3, "steel")
    h.row((0, 1), "N", 26, 12, 10, 8, 6.4, 3.4, "steel")
    h.row((0, 1), "E", 9, 12, 2, 7, 6.8, 3, "steel")
    h.row((0, 1), "W", 51, 12, 2, 7, 6.8, 3, "steel")
    h.build(rooms.furnish)
    F.plinth(h, "stone_base", 2.4)
    F.cornice(h, "stone", 1, 1.4)
    F.bands(h, "stone", (1,), 0.5, 1.2)
    F.lintels(h, "S", (0, 1), "stone")
    cx = (lobby[0] + lobby[2]) / 2
    f = h.front("S", 0)
    f.box("stone", cx - 9, -7, 11.4, cx + 9, -1, 13)
    for s in (-1, 1):
        f.box("stone", cx + s * 8 - 0.8, -6.8, 0, cx + s * 8 + 0.8, -5.2, 11.4)
    F.letters(h, "S", cx, 14.4, "PALM DRIVE SCHOOL", 2.0, "stone", 0)
    F.roof(h, 67, 3)
    F.dirt(h, "S", 67, 7)
    G.ruins(h, (("corner", "NE", 0, 22, 26), ("fire", "S", 0, 126)), 67)
    # The gymnasium
    x, y, yaw = G.spot("N", -646, -318, 92, 62)
    g = house.House(k, "Gimnasio", x, y, yaw, 92, 62, (28,), "brick_red", "brick_paint", 68)
    g.lit, g.parapet = 0.4, 2
    g.room(0, "nothing", 0, 0, 76, 62, floor="boards", ceiling="steel_white", lamps=(4, 3), clear=24)
    g.room(0, "dressing", 76, 0, 92, 30, clear=11, floor="tile_floor", wall="tile_old")
    g.room(0, "storage", 76, 30, 92, 62, clear=11, floor="smooth")
    g.door(0, "y", 76, 15, leaf="DoorGrey")
    g.door(0, "y", 76, 46, leaf="DoorGrey")
    g.door(0, "x", 0, 38, 10, 10, "DoorGrey", both=True)
    g.door(0, "x", 62, 12, leaf="DoorGrey")
    g.row([0], "S", 8, 12, 6, 9, 5, 18, "steel")
    g.row([0], "N", 8, 12, 6, 9, 5, 18, "steel")
    g.build(rooms.furnish)
    t = g.floor(0)
    court(t.to(38, 33, 0.07), 32, 19, "paint_white")
    t.put("Hoop", 0.5, 33, 0, 90)
    t.put("Hoop", 75.5, 33, 0, -90)
    for i in range(4):  # The stand
        t.box("boards", 22, 61 - 2.6 * (4 - i) if False else 50.6 + 2.6 * i, 0, 70, 61.2, 1.4 * (i + 1))
    for u, v, a in ((20, 20, 20), (28, 30, 80), (48, 24, 60), (56, 38, 0), (14, 40, 90)):  # People slept here
        t.put("CotField", u, v, 0.07, a)
    t.mark("Loot", 40, 20, 0.1, 0, kind="survivor")
    t.mark("Zombies", 38, 30, 0.1, 0, count=5)
    F.cornice(g, "stone", 0.6, 1.2)
    F.letters(g, "S", 38, 13.2, "HOME OF THE COYOTES", 1.9, "stone", 0)
    F.roof(g, 68, 2)
    # Its yard
    q = k.of("Escuela patio").to(0, 0, 0.62)
    q.ghost().box("road", -644, -246, -0.05, -553, -60, 0.02)
    court(q.to(-600, -206, 0.03, 90), 32, 20, "paint_white")
    q.put("HoopPost", -600, -238, 0, 180)
    q.put("HoopPost", -600, -174, 0, 0)
    playground(q.to(-598, -118, 0.02))
    q.put("Bus0", -566, -84, 0.02, 0)
    for i in range(4):
        q.put("BarrackTable", -562, -190 + i * 13, 0.02, 90)
    return h


def court(k, a, b, mat):
    g = k.ghost()
    for p, q in (((-a, -b), (a, -b)), ((a, -b), (a, b)), ((a, b), (-a, b)), ((-a, b), (-a, -b)), ((0, -b), (0, b))):
        parts.line(g, mat, p, q, 0.4, 0.02)
    shapes.ring(g, mat, 0, 0, 5.6, 6, 0.0, 0.02, 28)
    for s in (-1, 1):
        for p, q in (((s * a, -5.6), (s * (a - 13), -5.6)), ((s * (a - 13), -5.6), (s * (a - 13), 5.6)), ((s * (a - 13), 5.6), (s * a, 5.6))):
            parts.line(g, mat, p, q, 0.4, 0.02)


def playground(k):
    k.ghost().box("soil", -26, -20, -0.02, 26, 20, 0.03)
    c = k.to(-8, 0, 0)  # The castle with its slide
    for x in (-5, 5):
        for y in (-5, 5):
            c.box("sign_red", x - 0.4, y - 0.4, 0, x + 0.4, y + 0.4, 12)
    c.box("boards", -5, -5, 5, 5, 5, 5.5)
    c.ghost().prism("sign_blue", [(-6.4, 12), (6.4, 12), (0, 16)], "x", -6, 6)
    for p, q in (((-5, -5), (-5, 5)), ((-5, 5), (5, 5)), ((5, -5), (5, -2))):
        parts.rail(c, [p, q], 5.5, 3, "sign_yellow", bars=2)
    parts.stairs(c.to(0, -13, 0), 4, 5.5, 8, "boards", rails=(True, True), rail_mat="sign_yellow")
    s = c.to(5, 1, 0)
    s.hexa("sign_yellow", [(0, -1.6, 5.1), (13, -1.6, 0.4), (13, 1.6, 0.4), (0, 1.6, 5.1)], [(0, -1.6, 5.5), (13, -1.6, 0.8), (13, 1.6, 0.8), (0, 1.6, 5.5)])
    ang = math.atan2(-4.7, 13)
    m = np.eye(4)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(ang), -math.sin(ang), math.sin(ang), math.cos(ang)
    s.to(0, 0, 5.5).collide(0, -1.6, -0.4, 13.8, 1.6, 0, m)
    for y in (-1.7, 1.7):
        s.ghost().beam("sign_yellow", (0, y, 6), (13, y, 1.3), 0.2, 1.0)
    t = k.to(18, 8, 0, 25)  # A see-saw
    t.box("steel_dark", -0.4, -1, 0, 0.4, 1, 2)
    t.ghost().beam("sign_teal", (-8, 0, 0.6), (8, 0, 3.6), 1.2, 0.3)
    g = k.to(17, -10, 0)  # The dome for climbing
    for i in range(8):
        a = i * math.pi / 4
        pts = [(6 * math.cos(b) * math.cos(a), 6 * math.cos(b) * math.sin(a), 5.6 * math.sin(b)) for b in np.linspace(0, math.pi / 2, 5)]
        g.ghost().pipe("sign_green", pts, 0.16, 6)
    for b in (0.4, 0.8, 1.2):
        shapes.ring(g.ghost(), "sign_green", 0, 0, 6 * math.cos(b) - 0.15, 6 * math.cos(b) + 0.15, 5.6 * math.sin(b) - 0.15, 5.6 * math.sin(b) + 0.15, 16)


# ------------------------------------------------------------------------------- City hall


def city_hall(k):
    x, y, yaw = G.spot("N", -186, -318, 152, 74)
    w, d = 152, 74
    h = house.House(k, "Ayuntamiento", x, y, yaw, w, d, (18, 14, 14), "stone", "paper_white", 71)
    h.lit, h.trim = 0.35, "boards_dark"
    red, wood = dict(floor="carpet_wine", wall="paper_green"), dict(floor="boards", wall="paper_wall")
    for s in (0, w - 16):
        h.stair(s, 44, s + 16, 74, 0, 3 if s == 0 else 2)
        for m in range(4 if s == 0 else 3):
            h.door(m, "x", 44, s + 8, leaf="DoorGrey")
    # Ground floor: the great hall crosses it
    h.room(0, "great_hall", 50, 0, 102, 34, floor="marble_floor", wall="travertine", base="granite_rose", base_high=1.6)
    h.room(0, "corridor", 0, 34, w, 44, floor="marble_floor", wall="travertine")
    h.open(0, "x", 34, 76, 20, 14)
    for a, b, kind, more in ((0, 26, "open_office", wood), (26, 50, "office", wood), (102, 126, "waiting", dict(floor="vinyl")), (126, 152, "books", wood)):
        h.room(0, kind, a, 0, b, 34, **more)
        h.door(0, "x", 34, (a + b) / 2)
    for a, b, kind, more in ((16, 46, "books", wood), (46, 76, "storage", dict(floor="smooth")), (76, 106, "canteen", dict(floor="checker")), (106, 136, "toilets", WET)):
        h.room(0, kind, a, 44, b, 74, **more)
        h.door(0, "x", 44, (a + b) / 2)
    house.corridor_floor(h, 1, 34, 44, [("office", 0, red), ("council", 60, red), ("meeting", 0, red)], [(None, 16), ("office", 0, wood), ("open_office", 0, wood), ("office", 0, wood), (None, 16)], "carpet_wine", "paper_wall")
    house.corridor_floor(h, 2, 34, 44, [("books", 0, wood), ("bosses" if False else "office", 60, red), ("office", 0, wood)], [(None, 16), ("server", 0, dict(floor="lino_dark")), ("meeting", 0, wood), ("breakroom", 0, dict(floor="vinyl")), (None, 16)], "carpet_wine", "paper_wall")
    for c in (64, 76, 88):
        h.door(0, "x", 0, c, 8, 12, "DoorWood", both=True)
    h.door(0, "x", d, 61, leaf="DoorGrey")
    h.row((0,), "S", 7, 11.5, 13, 5.6, 9, 3.4, "tall")
    h.row((1, 2), "S", 7, 11.5, 13, 5.6, 8, 2.8, "tall")
    h.row((0, 1, 2), "N", 22, 12, 10, 5.6, 7.4, 3, "tall")
    h.row((0, 1, 2), "E", 9, 13, 2, 5.6, 7.4, 3, "tall")
    h.row((0, 1, 2), "W", 52, 13, 2, 5.6, 7.4, 3, "tall")
    h.build(rooms.furnish)
    F.plinth(h, "granite_rose", 3.4)
    F.cornice(h, "stone", 2.4, 2.4)
    F.bands(h, "stone", (1,), 0.9, 1.6)
    F.lintels(h, "S", (1, 2), "stone")
    f = h.front("S", 0)
    f.box("granite_rose", 46, -15, -0.7, 106, -1, 0)
    F.columns(h, "S", (50, 60.4, 70.8, 81.2, 91.6, 102), 0, 44, 1.9, "stone", -10, 0)
    f.box("stone", 46, -13.4, 44, 106, -1, 48)
    f.text("mullion_dark", "CITY HALL", 76, -13.4, 44.9, 2.6)
    f.prism("stone", [(45, 48), (107, 48), (76, 59)], "y", -14, -0.4)
    # The clock tower
    t = h.k.of("Ayuntamiento torre").to(76, 37, h.top)
    for i, (r, z0, z1) in enumerate(((13, 0, 34), (10.5, 34, 40))):
        if i == 0:
            for q in range(4):
                t.to(0, 0, 0, 90 * q).wall("stone", (-r, -r + 0.8), (r, -r + 0.8), 0, z1, 1.6, [(r - 3, r + 3, 0, 9.4)] if q == 0 else ())
        else:
            for a in (-1, 1):
                for b in (-1, 1):
                    t.box("stone", a * r - 1.4, b * r - 1.4, z0 + 1.2, a * r + 1.4, b * r + 1.4, z0 + 15)
    t.box("stone", -14.6, -14.6, 34, -2, 14.6, 35.2)
    t.box("stone", 2, -14.6, 34, 14.6, 14.6, 35.2)
    t.box("stone", -2, -14.6, 34, 2, 6.4, 35.2)
    t.box("stone", -2, 11, 34, 2, 14.6, 35.2)
    parts.ladder(t, 0, 10.6, 0.1, 35.2, 0, False)
    t.box("stone", -1.4, 11.2, 0, 1.4, 12.2, 34)
    parts.rail(t, [(-14, -14), (14, -14), (14, 14), (-14, 14), (-14, -14)], 35.2, 3.6, "steel_dark")
    t.box("stone", -13, -13, 49, 13, 13, 51)
    shapes_dome(t.to(0, 0, 51), 11.6)
    t.ghost().drum("deco_gold", 0, 0, 40, 3.6, 4.6, 16, 1.8)
    t.ghost().box("wood_old", -11, -0.5, 45.4, 11, 0.5, 46.4)
    t.ghost().rod("steel_dark", (0, 0, 44.4), (0, 0, 45.6), 0.4, sides=6)
    for s in (-1, 1):
        t.ghost().box("wood_old", s * 10.5 - 0.5, -10, 45.6, s * 10.5 + 0.5, 10, 46.6)
    t.mark("Loot", 8, -8, 35.2, 0, kind="rare")
    for q in range(4):
        c = t.to(0, 0, 0, 90 * q).to(0, -13, 24).ghost()
        c.rod("mullion_dark", (0, 0, 0), (0, -0.4, 0), 7.4, sides=32)
        c.rod("paint_white", (0, -0.4, 0), (0, -0.5, 0), 6.8, sides=32)
        for i in range(12):
            a = i * math.pi / 6
            c.beam("sign_black", (5.4 * math.sin(a), -0.55, 5.4 * math.cos(a)), (6.4 * math.sin(a), -0.55, 6.4 * math.cos(a)), 0.4 if i % 3 else 0.8, 0.1, up=(0, 1, 0))
        c.beam("sign_black", (0, -0.62, 0), (3.4 * math.sin(0.62), -0.62, 3.4 * math.cos(0.62)), 0.7, 0.12, up=(0, 1, 0))
        c.beam("sign_black", (0, -0.68, 0), (5.6 * math.sin(2.7), -0.68, 5.6 * math.cos(2.7)), 0.45, 0.12, up=(0, 1, 0))
    r = h.k.of(h.zone(2)).to(0, 0, h.top + 0.1)
    for u, v in ((30, 20), (124, 22), (40, 58)):
        r.put("RoofUnit", u, v, 0, 0)
    F.dirt(h, "S", 71, 8)
    G.ruins(h, (("corner", "SW", 1, 24, 24), ("hole", "N", 110, 1, 9)), 71)
    return h


def shapes_dome(k, r):
    pts = [(r * math.cos(a), r * math.sin(a) * 1.1) for a in np.linspace(0, math.pi / 2 - 0.12, 8)]
    n = 24
    points, faces = [], []
    for u, z in pts:
        points += [(u * math.cos(2 * math.pi * i / n), u * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for j in range(len(pts) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(range((len(pts) - 1) * n, len(pts) * n)))
    k.ghost().mesh("copper_green" if "copper_green" in _table() else "deco_green", points, faces)
    k.ghost().rod("deco_gold", (0, 0, r), (0, 0, r + 9), 0.35, 0.1, 8)
    k.collide(-r * 0.7, -r * 0.7, 0, r * 0.7, r * 0.7, r)


def build(k):
    props(k.store)
    hospital(k)
    clinic(k)
    laboratories(k)
    school(k)
    city_hall(k)


def _unused():
    return VOID, molding
