"""The fire station: the bay with its two engines, the room of the suits, the hoses and their tower, the first aid room; over it the dormitory, the
kitchen, the gym and the showers, with the pole to come down."""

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

W, D = 66, 82


def bay(p):
    k = p.k
    k.put("FireEngine", 12, 21, 0.06, 0)
    k.put("FireEngine", 33, 23, 0.06, 0)
    p.taken += [(5.5, 5, 18.5, 37), (26.5, 7, 39.5, 39)]
    p.wall("TurnoutRack", "W", 0.55)
    p.wall("TurnoutRack", "W", 0.8)
    p.wall("ToolBoard", "N", 0.62, flat=True)
    p.wall("Extinguisher", "E", 0.35, z=3.2, flat=True)
    p.wall("Bench", "N", corner=True)
    p.loose("Cone", 3)
    for x in (12, 33):
        for s in (-8.6, 8.6):
            parts.line(k, "line_yellow", (x + s, 1), (x + s, 44), 0.5, 0.08)
    for x in (12, 33):  # The pipes for the smoke of the engines, along the ceiling
        g = k.ghost()
        g.rod("steel_yellow", (x + 5, 2, 17), (x + 5, 44, 17), 0.5, sides=10)
        for y in (6, 22, 40):
            g.rod("steel_dark", (x + 5, y, 17.4), (x + 5, y, 19), 0.12, sides=6)
        g.rod("steel_yellow", (x + 5, 30, 17), (x + 5, 34, 12), 0.35, sides=8)
    p.mess(6, 0.7)
    p.loot("fire", 3)


def suits(p):
    p.wall("TurnoutRack", "N", n=1)
    p.wall("TurnoutRack", "E", n=1)
    p.wall("LockerBankOpen1", "W", n=1)
    p.wall("OxygenTanks", "NSEW", n=2)
    p.wall("Bench", "S")
    p.loose("Helmet", 2)
    p.mess(2, 0.4)
    p.loot("fire", 3)


def hoses(p):
    p.wall("HoseShelf", "N", n=2, corner=True)
    p.wall("HoseShelf", "W", n=1)
    p.wall("ToolBoard", "E", 0.6, flat=True)
    p.wall("Workbench", "E")
    p.wall("ToolCart", "NSEW")
    p.loose("Jerrycan", 2)
    p.mess(2, 0.4)
    p.loot("tools", 3)


def watch(p):
    p.put("Workstation", p.cx, p.cy + 3, 0)
    p.wall("OfficeDesk", "E")
    p.wall("FilingCabinet", "N", corner=True)
    p.wall("CorkBoard", "NE", z=3, flat=True)
    p.mess(8, 0.3)
    p.loot("fire")


def dormitory(p):
    for i in range(4):
        for s in "SW":
            p.wall("Bed1", s, (i + 0.5) / 4)
    p.wall("LockerBank", "E", corner=True)
    p.wall("Wardrobe", "NE", n=2, corner=True)
    p.loose("Duffel", 1)
    p.mess(4, 0.7)
    p.loot("clothes", 2)


def mess_room(p):
    p.wall("KitchenRun", "E", corner=True)
    p.wall("Stove", "E", corner=True)
    p.wall("HomeFridge", "E", corner=True)
    p.put("BarrackTable", p.cx - 5, p.cy - 5, 90)
    p.put("BarrackTable", p.cx - 5, p.cy + 5, 90)
    p.wall("Couch", "S")
    p.wall("TvStand", "N")
    p.mess(5, 0.4)
    p.loot("food", 2)


def gym(p):
    """Weights, a bench and mats, that are made here."""
    k = p.k
    g = k.ghost()
    g.box("rubber", p.x0 + 1, p.y0 + 5, 0.06, p.x1 - 1, p.y1 - 1, 0.14)
    x, y = p.cx, p.cy + 3
    g.box("sign_black", x - 1, y - 3, 1.5, x + 1, y + 3, 1.9, 0.1)
    for s in (-1, 1):
        g.box("steel_grey", x - 0.8, y + s * 2.4 - 0.15, 0.1, x + 0.8, y + s * 2.4 + 0.15, 1.5)
        g.box("steel_grey", x + s * 2 - 0.15, y + 2, 0.1, x + s * 2 + 0.15, y + 2.3, 4.4)
        for i, r in enumerate((1.5, 1.5, 1.1)):
            g.rod("iron", (x + s * (3.0 + i * 0.32), y + 1.9, 4.3), (x + s * (3.25 + i * 0.32), y + 1.9, 4.3), r, sides=18)
    g.rod("steel_light", (x - 4.4, y + 1.9, 4.3), (x + 4.4, y + 1.9, 4.3), 0.11, sides=8)
    k.collide(x - 1, y - 3, 0, x + 1, y + 3, 1.9)
    p.taken.append((x - 4.5, y - 3.2, x + 4.5, y + 3.2))
    for i in range(5):  # Dumbbells in a row by the wall
        u = p.x0 + 3 + i * 1.6
        for s in (-1, 1):
            g.rod("iron", (u, p.y1 - 1.6 + s * 0.4, 0.5), (u, p.y1 - 1.6 + s * 0.8, 0.5), 0.4 - 0.04 * i, sides=8)
        g.rod("steel_light", (u, p.y1 - 2.0, 0.5), (u, p.y1 - 1.2, 0.5), 0.1, sides=6)
    p.wall("Bench", "EW")
    p.mess(2, 0.5)
    p.loot("clothes")


def showers(p):
    p.wall("Shower", "W", n=3, corner=True)
    p.wall("ToiletStall", "N", n=2, corner=True)
    p.wall("Sinks", "SE")
    p.mess(1, 0.4)


rooms.RECIPES.update(fire_bay=bay, suits=suits, hoses=hoses, watch=watch, dormitory=dormitory, mess_room=mess_room, gym=gym, showers=showers)


def build(k):
    h = house.House(k, "Bomberos", -97, 42, 0, W, D, (20, 14), "brick_red", "paper_white", seed=33)
    h.trim, h.lit = "steel_dark", 0.4
    h.stair(50, 58, W, D, 0, 2)
    for x in (12, 33):
        h.doors.append((0, "x", 0, x, 16, 15, "none", 0, False))
    h.room(0, "fire_bay", 0, 0, 45, 53, floor="smooth", wall="brick_paint", ceiling=None)
    h.room(0, "watch", 45, 0, W, 22, floor="lino", clear=12)
    h.door(0, "x", 0, 56, leaf="DoorGrey")
    h.door(0, "y", 45, 16, leaf="DoorWhite")
    h.room(0, "exam", 45, 22, W, 40, floor="tile_floor", clear=12)
    h.door(0, "y", 45, 32, leaf="DoorWhite")
    h.room(0, "corridor", 45, 40, W, 58, floor="lino", clear=12)
    h.open(0, "y", 45, 47, 7, 10)
    h.door(0, "y", W, 47, leaf="DoorGrey")
    h.door(0, "x", 58, 57, leaf="DoorGrey")
    h.room(0, "suits", 0, 53, 25, D, floor="smooth", wall="brick_paint", clear=12)
    h.door(0, "x", 53, 9, leaf="DoorGrey")
    h.room(0, "hoses", 25, 53, 50, D, floor="smooth", wall="brick_paint", clear=12)
    h.door(0, "x", 53, 32, leaf="DoorGrey")
    # Upper floor
    pole = (40.5, 43, 45.5, 48)
    h.hole(1, *pole)
    h.room(1, "corridor", 0, 40, W, 58, floor="lino", free=[])
    h.door(1, "x", 58, 57, leaf="DoorGrey")
    h.room(1, "dormitory", 0, 0, 34, 40, floor="boards")
    h.door(1, "x", 40, 26)
    h.room(1, "mess_room", 34, 0, W, 40, floor="vinyl")
    h.door(1, "x", 40, 56)
    h.room(1, "showers", 0, 58, 24, D, floor="tile_floor", wall="tile_old")
    h.door(1, "x", 58, 12)
    h.room(1, "gym", 24, 58, 50, D, floor="lino_dark")
    h.door(1, "x", 58, 36)
    for x in (56,):
        pass
    h.window(0, "S", 62.6, 4.4, 6, 3.4, 1, "steel")
    h.row((1,), "S", 7, 10.4, w=7, h=7, sill=3)
    h.row((0,), "E", 8, 12, count=3, w=7, h=6, sill=4)
    h.row((1,), "E", 8, 12, w=6, h=7, sill=3, skip=(5,))
    h.row((1,), "W", 8, 11, w=6, h=7, sill=3)
    h.row((0,), "W", 10, 14, count=3, w=6, h=5, sill=9)
    h.row((1,), "N", 22, 10, w=6, h=6, sill=4)
    h.build(rooms.furnish)

    u = h.floor(1)
    parts.rail(u, [(a, b) for a, b in ((40.5, 48), (40.5, 43), (45.5, 43), (45.5, 48))], 0.06, 3.6, "brass")
    h.floor(0).put("FirePole", 43, 45.5, 0.06)
    h.k.of(h.zone(0)).mark("Pole", 43, 45.5, h.z[1], 0, height=20)

    F.plinth(h, "stone_base", 3)
    F.cornice(h, "stone", 1.3, 1.5)
    F.bands(h, "stone", (1,), 0.4, 1.2)
    F.lintels(h, "S", (1,), "stone")
    F.lintels(h, "E", (0, 1), "stone")
    F.lintels(h, "W", (1,), "stone")
    f = h.front("S", 0)
    g = f.ghost()
    for x in (12, 33):
        for s in (-1, 1):
            g.box("stone", x + s * 8, -1.5, 0, x + s * 9.6, -1.0, 15)
        g.box("stone", x - 9.6, -1.6, 15, x + 9.6, -1.0, 16.6)
        g.text("mullion_dark", ("9", "9")[x > 12] if False else {12: "ENGINE 9", 33: "LADDER 9"}[x], x, -1.6, 15.35, 1.1)
    F.roll_door(f.to(12, -0.4, 0), 16, 15, 0.93, "engine_red")
    F.roll_door(f.to(33, -0.4, 0), 16, 15, 0.38, "engine_red", skew=1.4)
    F.letters(h, "S", 22.5, 0.35, "", 1)
    F.board(h, "S", 33, 12.6, 34, 2.6, "FIRE STATION 9", "engine_red", "paint_white", 1, 0.3, size=1.9)
    F.roof(h, 9, 2)
    F.soot(h, "E", 1, 32, 7, 10, 9)
    # The tower where the hoses dry: 14 by 14, over the back
    t = h.k.of(h.zone(1)).to(0, D - 15, h.top)
    high = 34
    for i, (a, b) in enumerate((((0, 0), (15, 0)), ((15, 0), (15, 15)), ((15, 15), (0, 15)), ((0, 15), (0, 0)))):
        holes = [(5, 10, high - 11, high - 3)] + ([(5, 10.4, 0, 9)] if i == 1 else [])
        t.wall("brick_red", a, b, 0, high, 1.0, holes)
        f = t.to(a[0], a[1], 0, i * 90).ghost()
        for z in range(6):
            f.box("steel_dark", 5, -0.4, high - 10.6 + z * 1.3, 10, 0.3, high - 10.3 + z * 1.3)
        f.box("stone", -0.9, -0.9, high - 13, 15.9, -0.5, high - 12)
        f.box("stone", -1.2, -1.2, high, 16.2, 0.6, high + 1.2)
    t.box("roof_tar", 0, 0, high - 0.6, 15, 15, high)
    parts.ladder(t, 7.5, 14.2, 0.1, high - 13)
    for x in (4, 7.5, 11):  # Hoses that hang flat, from side to side
        t.ghost().box("fabric_cream", x - 0.35, 4 + x * 0.2, 6, x + 0.35, 4.2 + x * 0.2, high - 3)
    t.ghost().box("steel_dark", 0.5, 3.8, high - 3, 14.5, 7, high - 2.7)
    s = t.to(7.5, 7.5, high)
    s.ghost().rod("steel_red", (0, 0, 0), (0, 0, 5), 0.3, sides=8)
    s.ghost().rod("steel_red", (-1.8, 0, 5.6), (1.8, 0, 5.6), 0.7, 1.3, 14)  # The siren
    # Before the doors
    q = h.k.of(h.zone(0)).to(0, 0, 0.62)
    q.put("Cone", 3, -6, 0)
    q.put("Cone", 23, -7, 0, 20)
    q.put("RoadBlock", 44, -7, 0, 12)
    bite.bite(h.k, ["Bomberos P2"], bite.crater(4, 1, 30, h.z[1] + 11, 9, 5), 5)
    return h
