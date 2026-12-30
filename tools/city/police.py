"""The police station: lobby, interrogation, cells, garage, detectives, armoury, evidence, lockers and the control room of its radios."""

import math

import numpy as np

import base  # noqa: F401
import bite
import facade as F
import hangars
import house
import parts
import rooms
import shapes
from rooms import Room

W, D = 104, 84


def bars(k, a, b, high=10.5, gap=1.1, door=None, mat="steel_dark"):
    """A front of bars from a to b; door: (from, to) along it, left open."""
    d = math.dist(a, b)
    f = k.to(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    g = f.ghost()
    spans = [(0, d)] if not door else [(0, door[0]), (door[1], d)]
    for s, e in spans:
        for z in (0.1, 5, high - 0.3):
            g.box(mat, s, -0.14, z, e, 0.14, z + 0.3)
        n = max(1, round((e - s) / gap))
        for i in range(n + 1):
            x = s + (e - s) * i / n
            g.rod(mat, (x, 0, 0), (x, 0, high), 0.12, sides=5, caps=False)
        f.collide(s, -0.15, 0, e, 0.15, high)
    if door:
        g.box(mat, door[0], -0.14, 9, door[1], 0.14, high)


def leaf(store):
    if "DoorBars" in store.props:
        return
    import kit
    p = kit.prop(store, "DoorBars")  # Its hinge at the origin; it goes to +x: 4.4 by 8.9
    g = p.ghost()
    for z in (0.15, 4.2, 8.6):
        g.box("steel_dark", 0, -0.12, z, 4.4, 0.12, z + 0.3)
    for i in range(5):
        g.rod("steel_dark", (i * 1.1, 0, 0.15), (i * 1.1, 0, 8.9), 0.12, sides=5)
    g.box("steel_dark", 3.2, -0.3, 3.9, 4.3, 0.3, 4.9)
    p.collide(0, -0.15, 0.1, 4.4, 0.15, 8.9)


def interrogation(p):
    p.centre("InterrogationTable", 0)
    for s in (-1, 1):
        rooms.hangars.loot(p.k, "Chair", p.cx + s * 0.8, p.cy + s * 3.0, 0.06, 0 if s > 0 else 180)
    p.taken.append((p.cx - 2, p.cy - 4, p.cx + 2, p.cy + 4))
    p.mess(3, 0)
    p.loot("police")


def lobby(p):
    p.put("Reception", p.cx, p.y1 - 9, 0)
    for s in "EW":
        p.wall("Bench", s, n=2)
        p.wall("Plant", s, corner=True)
    p.wall("VendingMachine", "EW")
    p.wall("CorkBoard", "NEW", z=3, flat=True)
    p.k.put("FlagStand", p.x1 - 3, p.y1 - 3, 0.06)
    p.k.put("RoadBlock", p.cx - 9, p.y0 + 7, 0.06, 20)
    p.mess(20, 1)
    p.loot("police", 2)


def cells(p):
    k = p.k
    leaf(k.store)
    x0, x1, y0, y1 = p.x0, p.x1, p.y0, p.y1
    mid0, mid1 = p.cx - 5, p.cx + 5
    n, step = 3, (y1 - y0) / 3
    for s, (a, b) in enumerate(((x0, mid0), (mid1, x1))):
        line = mid0 if s == 0 else mid1
        for i in range(n):
            c0, c1 = y0 + i * step, y0 + (i + 1) * step
            if i:
                k.box("plaster_worn", a, c0 - 0.4, 0, b, c0 + 0.4, 10.6)
            at = c0 + step / 2 - 2.3
            bars(k, (line, c0), (line, c1), door=(at - c0, at - c0 + 4.6))
            k.put("DoorBars", line, at + 0.1, 0, 90 + (75, -70, 100, 15, 60, 85)[i + 3 * s] * (1 if s == 0 else -1), tag="door")
            k.mark("Door", line, at + 0.1, 0, 90, width=4.4, height=8.9)
            yaw = 90 if s == 0 else -90
            wall = a if s == 0 else b
            k.put("CellBunk", wall, c0 + step / 2, 0.06, yaw)
            k.put("CellToilet", (a + b) / 2 + (1.5 if s == 0 else -1.5), c1 - 0.42, 0.06, 0)
            if i == 1:
                k.mark("Loot", (a + b) / 2, c0 + 3, 0.1, 0, kind="police")
    p.mess(8, 0.7)


def booking(p):
    p.wall("OfficeDesk", "W")
    p.wall("FilingCabinet", "NW", n=2, corner=True)
    p.wall("Bench", "E")
    g = p.k.ghost()  # The wall for the photographs, with its lines of height
    for i in range(6):
        g.box("paint_black", p.cx - 3, p.y1 - 0.06, 3.2 + i, p.cx + 3, p.y1 - 0.02, 3.28 + i)
        g.text("paint_black", str(4 + i * 0.5), p.cx + 3.8, p.y1 - 0.02, 3.0 + i, 0.5)
    p.mess(8, 0.3)
    p.loot("police")


def garage(p):
    k = p.k
    k.put("PoliceCar", p.cx - 5, p.cy + 3, 0.06, 90)
    p.taken.append((p.cx - 15, p.cy - 2, p.cx + 5, p.cy + 8))
    p.wall("Workbench", "N", corner=True)
    p.wall("PartsWall", "N")
    p.wall("ToolCart", "WN")
    p.wall("Tyres", "S", corner=True)
    p.wall("HeavyRack", "W")
    p.loose("Jerrycan", 2)
    for y in (p.cy - 4, p.cy + 10):
        parts.line(k, "line_yellow", (p.x0 + 6, y), (p.x1, y), 0.4, 0.08)
    p.mess(4, 0.5)
    p.loot("police", 2)


def briefing(p):
    p.wall("Whiteboard", "S", 0.5, z=3, flat=True)
    p.put("FieldTable", p.cx, p.y0 + 6, 0)
    for j in range(3):
        for i in range(4):
            if (i, j) in ((2, 1), (0, 2)):
                continue
            hangars.loot(k := p.k, "Chair", p.cx - 7.5 + i * 5, p.y0 + 13 + j * 5, 0.06, 0 + (i * 37 + j * 11) % 14 - 7)
    p.wall("CorkBoard", "EW", z=3, flat=True)
    p.mess(12, 0.5)
    p.loot("police")


def armoury(p):
    """Behind bars and a counter: what is left of the guns of the station."""
    k = p.k
    y = p.y0 + 11
    leaf(k.store)
    bars(k, (p.x0, y), (p.x1, y), 10.8, door=(p.w - 7, p.w - 2.4))
    k.put("DoorBars", p.x1 - 7, y, 0, 70, tag="door")
    k.mark("Door", p.x1 - 7, y, 0, 0, width=4.4, height=8.9)
    p.taken.append((p.x0, y - 0.3, p.x1 - 7, y + 0.3))
    p.keep.append((p.x1 - 7.5, y - 5, p.x1 - 2, y + 5.5))
    p.put("ArmoryCounter", p.x0 + 8, y - 2.2, 0, walk=False)
    p.wall("GunWall", "N", 0.3, flat=True)
    p.wall("GunWall", "N", 0.75, flat=True)
    p.wall("AmmoShelf", "W", 0.75)
    p.wall("WeaponCabinet", "E", 0.55)
    p.wall("WeaponCabinet", "E", 0.7)
    p.put("GunRack", p.cx, p.cy + 6, 90, walk=False)
    p.wall("MilitaryCrate", "NW", corner=True)
    p.wall("VestStand", "E")
    p.loose("AmmoBox", 2)
    p.mess(4, 0.3)
    p.loot("weapons", 5)


def evidence(p):
    k = p.k
    p.wall("EvidenceShelf", "N", n=2, corner=True)
    p.wall("EvidenceShelf", "E", n=3, corner=True)
    p.wall("EvidenceShelf", "W", n=2, corner=True)
    p.put("FieldTable", p.cx, p.cy, 90)
    p.loose("BoxOpen", 2)
    p.mess(12, 0.4)
    p.loot("police", 3)


def gear(p):
    """Lockers, vests and shields."""
    p.wall("LockerBank", "N", n=1, corner=True)
    p.wall("LockerBankOpen0", "N", n=1)
    p.wall("LockerBankOpen1", "E", n=1)
    p.wall("LockerBank", "E", n=1)
    p.wall("GearShelf", "W", n=2)
    p.put("ChangingBench", p.cx, p.cy, 0)
    p.wall("Locker", "NESW", n=2)
    p.loose("Duffel", 2)
    p.loose("VestStand", 2)
    p.mess(3, 0.3)
    p.loot("weapons", 2)
    p.loot("clothes", 2)


def dispatch(p):
    k = p.k
    for i, a in enumerate((-13, -4.3, 4.3, 13)):
        p.put("Workstation", p.cx + a, p.y0 + 5, 180)
        if i % 2 == 0:
            hangars.loot(k, "Chair", p.cx + a, p.y0 + 9, 0.06, 0)
        p.put("Workstation", p.cx + a, p.y0 + 18, 180)
    p.wall("ServerRack", "EW", n=4, corner=True)
    g = k.ghost()  # The map of the city on the wall
    g.box("mullion_dark", p.cx - 9, p.y1 - 0.25, 3, p.cx + 9, p.y1 - 0.02, 10)
    g.box("paper_old", p.cx - 8.7, p.y1 - 0.3, 3.3, p.cx + 8.7, p.y1 - 0.24, 9.7)
    for q in (-6, -2, 0.5, 4, 6.5):
        g.box("goods_white", p.cx + q - 0.12, p.y1 - 0.34, 3.4, p.cx + q + 0.12, p.y1 - 0.3, 9.6)
    for q in (4.4, 6.6, 8.4):
        g.box("goods_white", p.cx - 8.6, p.y1 - 0.34, q, p.cx + 8.6, p.y1 - 0.3, q + 0.24)
    for x, z in ((-5, 5.2), (-1, 7.2), (2, 5), (5, 7.7), (5.4, 5.5)):
        g.ball("goods_red", p.cx + x, p.y1 - 0.4, z, 0.2, 6, 4)
    p.mess(12, 0.5)
    p.loot("police", 2)


def cases(p):
    """The room of the last case: who was leaving with the trucks of the plant."""
    p.wall("CorkBoard", "N", 0.3, z=3, flat=True)
    p.wall("CorkBoard", "N", 0.72, z=3, flat=True)
    p.centre("MeetingTable", 0)
    p.wall("FilingCabinet", "EW", n=3, corner=True)
    p.wall("EvidenceShelf", "EW")
    p.loose("BoxOpen", 2)
    p.mess(16, 0.3)
    p.loot("police", 2)


rooms.RECIPES.update(police_lobby=lobby, interrogation=interrogation, cells=cells, booking=booking, police_garage=garage, briefing=briefing, armoury=armoury, evidence=evidence, police_gear=gear, dispatch=dispatch, cases=cases)


def build(k):
    h = house.House(k, "Policía", -212, 42, 0, W, D, (16, 14, 14), "stucco_white", "paper_white", seed=21)
    h.trim, h.lit = "steel_grey", 0.45
    h.stair(0, 60, 15, D, 0, 3)
    for n in range(3):
        h.room(n, "corridor", 0, 36, W, 46, floor="lino")
        h.open(n, "x", 46, 7, 7, 10)
        h.door(n, "x", 60, 7, leaf="DoorGrey")
        h.room(n, "corridor", 0, 46, 15, 60, floor="lino")
    # Ground floor
    h.door(0, "x", 0, 52, 11, 9.4, "Door", both=True)
    h.room(0, "police_lobby", 30, 0, 74, 36, floor="checker")
    h.door(0, "x", 36, 66, 5.6, leaf="DoorGrey")
    for x in (7.5, 22.5):
        h.room(0, "interrogation", x - 7.5, 0, x + 7.5, 18, floor="lino_dark", lamps=(1, 1), wall="plaster_worn", lit=0.8)
        h.door(0, "x", 18, x - 3, leaf="DoorGrey")
        h.window(0, "S", x, 6, 2.4, 8, 0, "steel")
        h.windows.append((0, "x", 18, x + 3.6, 5, 4, 4, 1, "office"))
    h.room(0, "office", 0, 18, 30, 36, floor="lino")
    h.door(0, "x", 36, 7, leaf="DoorGrey")
    h.room(0, "open_office", 74, 0, W, 36, floor="lino")
    h.door(0, "y", 74, 18, leaf="DoorWhite")
    h.door(0, "x", 36, 95, leaf="DoorWhite")
    h.room(0, "booking", 15, 46, 30, D, floor="lino_dark")
    h.door(0, "x", 46, 22, leaf="DoorGrey")
    h.room(0, "cells", 30, 46, 74, D, floor="smooth", wall="plaster_worn", ceiling="ceiling_old", lamps=(1, 2), lit=0.6)
    h.door(0, "x", 46, 52, leaf="DoorGrey")
    h.door(0, "x", D, 52, leaf="DoorGrey")
    h.room(0, "police_garage", 74, 46, W, D, floor="smooth", wall="wall_old", ceiling=None)
    h.door(0, "x", 46, 80, leaf="DoorGrey")
    h.doors.append((0, "y", W, 68, 18, 12, "none", 0, False))
    # First floor
    h.room(1, "briefing", 0, 0, 30, 36, floor="lino")
    h.door(1, "x", 36, 15, leaf="DoorWhite")
    h.room(1, "open_office", 30, 0, W, 36, floor="lino")
    h.door(1, "x", 36, 40, leaf="DoorWhite")
    h.door(1, "x", 36, 90, leaf="DoorWhite")
    h.room(1, "armoury", 15, 46, 52, D, floor="smooth", wall="wall_old", lit=0.8)
    h.door(1, "x", 46, 44, leaf="DoorGrey")
    h.room(1, "evidence", 52, 46, 74, D, floor="lino_dark")
    h.door(1, "x", 46, 63, leaf="DoorGrey")
    h.room(1, "police_gear", 74, 46, W, D, floor="tile_floor", wall="tile_old")
    h.door(1, "x", 46, 89, leaf="DoorGrey")
    # Second floor
    h.room(2, "office", 0, 0, 30, 36, floor="carpet_sand")
    h.door(2, "x", 36, 15)
    h.room(2, "dispatch", 30, 0, 74, 36, floor="lino_dark")
    h.door(2, "x", 36, 40, leaf="DoorWhite")
    h.room(2, "meeting", 74, 0, W, 36, floor="lino")
    h.door(2, "x", 36, 90)
    h.room(2, "breakroom", 15, 46, 45, D, floor="vinyl")
    h.door(2, "x", 46, 30)
    h.room(2, "toilets", 45, 46, 60, D, floor="tile_floor", wall="tile_old")
    h.door(2, "x", 46, 52)
    h.room(2, "cases", 60, 46, W, D, floor="lino")
    h.door(2, "x", 46, 82)
    # Its windows
    for x in (36.5, 67.5):
        h.window(0, "S", x, 9, 8, 2, kind="office")
    for x in (80, 89, 98):
        h.window(0, "S", x, 6, 6, 4, kind="office")
    h.row((1, 2), "S", 8, 11, w=8, h=6, sill=3.6, kind="office")
    h.row((1, 2), "E", 8, 11.4, w=6, h=6, sill=3.6, kind="office", skip=(3,))
    h.row((2,), "N", 24, 11.4, w=6, h=6, sill=3.6, kind="office")
    h.row((1, 2), "W", 7, 12, count=3, w=6, h=6, sill=3.6, kind="office")
    h.build(rooms.furnish)

    # Its front
    F.plinth(h, "stone_base", 3)
    F.cornice(h, "stone", 1.2, 1.4)
    F.bands(h, "sign_blue", (1,), 0.3, 1.6, z=-2.2)
    F.bands(h, "stone", (2,), 0.3, 0.7)
    f = h.front("S", 0)
    f.box("office_grey", 40, -9.5, 12, 64, -1, 13.6)  # The roof over the door, on two pillars
    f.ghost().box("sign_blue", 40, -9.7, 12.2, 64, -9.5, 13.4)
    f.ghost().text("paint_white", "POLICE", 52, -9.7, 12.35, 1.25)
    for x in (42, 62):
        f.box("stone", x - 1, -9, -0.1, x + 1, -7, 12)
    F.letters(h, "S", 52, 3.3 + 7.6, "CITY POLICE  CENTRAL DIVISION", 2.4, "sign_blue", 1, gone=(6,))
    g = h.front("S", 0).ghost()
    for x in (7.5, 22.5, 80, 89, 98):  # Bars before the windows of below
        a = 3 if x > 30 else 3
        low, high = (4, 10) if x > 30 else (8, 10.4)
        for i in range(6):
            g.rod("steel_dark", (x - a + i * a * 0.4, -1.3, low - 0.3), (x - a + i * a * 0.4, -1.3, high + 0.3), 0.1, sides=5)
        for z in (low - 0.2, high + 0.2):
            g.box("steel_dark", x - a - 0.2, -1.42, z - 0.1, x + a + 0.2, -1.0, z + 0.1)
    F.roll_door(h.front("E", 0).to(68, -0.4, 0), 18, 12, 0.45, "shutter_old", skew=1.2)
    F.soot(h, "E", 1, h.windows[-1][3] if False else 42.2, 8, 9, 8)
    F.dirt(h, "S", 4, 5)
    F.roof(h, 5, 3)
    r = h.k.of(h.zone(2)).to(80, 62, h.top + 0.1)  # The antennas of its radios
    for x, high in ((0, 26), (4, 18)):
        r.rod("steel_light", (x, 0, 0), (x, 0, high), 0.25, 0.1, 8)
        for z in np.arange(8, high - 2, 4):
            r.ghost().beam("steel_light", (x - 1.6, 0, z), (x + 1.6, 0, z), 0.12)
    F.letters(h, "E", 40, 3.6, "POLICE", 3.2, "sign_blue", 0)
    bodies = bite.corner(8, W + 2, -2, 26, 20, 26, 8)
    bite.bite(h.k, ["Policía"], bodies, 3)
    yard(k, h)
    return h


def yard(k, h):
    """Behind: where the cars are kept, inside of a wall; and what was put before the door on the last days."""
    q = h.k.of("Policía patio")
    x0, x1, y0, y1 = -1, W + 1, D + 1, D + 74
    q.ghost().box("lot", x0, y0, -0.05, x1, y1, 0.72)
    q.collide(x0, y0, -0.5, x1, y1, 0.72)
    for a, b, holes in (((x0, y0), (x0, y1), ()), ((x0, y1), (x1, y1), ()), ((x1, y1), (x1, y0), [(38, 58, 0, 20)])):
        q.wall("brick_paint", a, b, 0, 10.5, 1.0, holes)
        q.ghost().wall("coping", a, b, 10.5, 10.9, 1.5, holes)
    q.to(0, 0, 0.72).put("PoliceCar", 18, y0 + 30, 0, 175)
    for i in range(7):
        parts.line(q.to(0, 0, 0.72), "line_white", (8 + i * 11, y1 - 22), (8 + i * 11, y1 - 2), 0.5)
    for i, name in ((0, "PoliceCar"), (2, "PoliceCar"), (3, "Pickup0"), (5, "PoliceCar")):
        q.to(0, 0, 0.72).put(name, 13.5 + i * 11, y1 - 11, 0, (3 * i) % 5 - 2)
    q.to(0, 0, 0.72).put("Dumpster", 60, y0 + 4, 0, 180)
    q.to(0, 0, 0.72).put("Generator", 84, y0 + 9, 0, 0)
    q.to(0, 0, 0.72).put("FloodMast", 100, y1 - 8, 0, -140)
    g = q.to(x1, y1 - 48, 0.72)  # The gate to the alley, off its hinges
    for s in (0, 1):
        m = g.to(-2 - 5 * s, 4 + 12 * s, 0.1 + 0.2 * s, 80 + 20 * s)
        for z in (0, 9):
            m.ghost().box("steel_dark", 0, z - 0.15, 0, 10, z + 0.15, 0.3)
        for i in range(8):
            m.ghost().box("steel_dark", i * 1.4, 0, 0.05, i * 1.4 + 0.2, 9, 0.25)
    f = h.front("S", 0).of("Policía patio").to(0, 0, -0.1)
    for x, y, a in ((36, -9, 8), (69, -9.4, -10)):
        f.put("Sandbags", x, y, 0, a)
    f.put("Stretcher", 46, -5, 0, 60)
    f.put("RoadBlock", 28, -8, 0, -14)
