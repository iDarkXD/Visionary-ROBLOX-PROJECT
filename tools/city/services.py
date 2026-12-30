"""The petrol station with its workshop, the car park of five levels and Founders' Plaza."""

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
from yards import CARS

CLEAR = [(436, -330, 600, -296)]


def garage(p):
    """Two places to mend cars, with their lifts."""
    k = p.k
    for i in range(2):
        x = p.x0 + p.w * (0.3 + 0.42 * i)
        for s in (-1, 1):
            k.box("sign_blue", x + s * 6.6 - 0.5, p.cy - 1, 0, x + s * 6.6 + 0.5, p.cy + 1, 12)
            z = 6.4 if i == 0 else 0.3
            for v in (-5, 5):
                k.ghost().beam("steel_dark", (x + s * 6.2, p.cy, z), (x + s * 2.6, p.cy + v, z), 0.6, 0.4)
        k.ghost().box("sign_blue", x - 7.1, p.cy - 0.6, 12, x + 7.1, p.cy + 0.6, 12.8)
        k.put("Car3" if i == 0 else "Pickup0", x, p.cy, (6.6 if i == 0 else 0.1), 180)
        p.taken.append((x - 7.4, p.cy - 9, x + 7.4, p.cy + 9))
    p.wall("Workbench", "N", n=2)
    p.wall("ToolBoard", "NE", z=3.4, flat=True)
    p.wall("PartsRack", "WE", n=2)
    p.wall("ToolCart", "NSEW")
    p.loose("Tyres", 2)
    p.loose("Jerrycan", 2)
    p.loose("EngineStand")
    p.wall("Barrel", "NSEW", n=2, corner=True)
    p.mess(4, 0.4)
    p.loot("tools", 4)


rooms.RECIPES.update(garage=garage)


def petrol(k):
    q = k.of("Gasolinera").to(0, 0, 0.6)
    q.box("road", 394, -318, -0.4, 528, -196, 0.04)
    # The canopy, one of whose corners came down
    c = q.to(482, -270, 0.04)
    for x in (-22, 22):
        for y in (-9, 9):
            c.box("steel_white", x - 0.9, y - 0.9, 0, x + 0.9, y + 0.9, 17)
        c.box("smooth", x - 3, -15, 0, x + 3, 15, 0.7)
        for y in (-4.5, 4.5):
            c.put("FuelPump", x, y - 0.2, 0.7, 90)
        c.put("TrashBin", x, 0, 0.7, 0)
        c.put("Barrier" if False else "Cone", x + 2, -13, 0.7, 0)
    c.box("steel_white", -34, -20, 17, 34, 20, 18.6)
    for a in ((-34.4, -20.4, 34.4, -20), (-34.4, 20, 34.4, 20.4), (-34.4, -20, -34, 20), (34, -20, 34.4, 20)):
        c.box("sign_orange" if "sign_orange" in G.base.mats.TABLE else "sign_red", a[0], a[1], 16.6, a[2], a[3], 19.4)
    for y, yaw in ((-20.42, 0), (20.42, 180)):
        c.text("paint_white", "SIERRA FUEL", 0, y, 17.2, 1.7, yaw)
    for i in range(6):
        c.put("PanelLampOff", -22 + (i % 3) * 22, -9 + 18 * (i // 3), 16.95, 0)
    c.put("Car1", -13, 2, 0, 4)
    c.put("Wagon0", 13.5, -3, 0, 178)
    # Its tall sign
    s = q.to(520, -310, 0)
    for x in (-2, 2):
        s.box("steel_dark", x - 0.5, -0.5, 0, x + 0.5, 0.5, 40)
    s.box("sign_red", -8, -1, 30, 8, 1, 46)
    for y, yaw in ((-1.02, 0), (1.02, 180)):
        s.text("paint_white", "SIERRA", 0, y, 40, 3, yaw)
        s.text("paint_white", "FUEL", 0, y, 35.6, 3.4, yaw)
        s.ghost().text("paint_yellow", "OPEN 24 H", 0, y, 32, 1.8, yaw)
    # The shop
    x, y, yaw = G.spot("E", 398, -292, 46, 34)
    h = house.House(k, "Gasolinera tienda", x, y, yaw, 46, 34, (14,), "steel_white", "paper_white", 73)
    h.lit = 0.4
    h.room(0, "store", 0, 0, 46, 23, floor="tile_store")
    h.room(0, "storage", 0, 23, 24, 34, floor="smooth")
    h.room(0, "toilets", 24, 23, 46, 34, floor="tile_floor", wall="tile_old")
    h.door(0, "x", 0, 23, 10, 9.6, "Door", both=True)
    h.door(0, "x", 23, 12, leaf="DoorGrey")
    h.door(0, "x", 23, 38, leaf="DoorWhite")
    h.door(0, "x", 34, 6, leaf="DoorGrey")
    for u in (8.5, 37.5):
        h.window(0, "S", u, 13, 8.4, 1.6, kind="shop")
    h.build(rooms.furnish)
    F.cornice(h, "sign_orange" if "sign_orange" in G.base.mats.TABLE else "sign_red", 0.6, 1.4)
    F.board(h, "S", 23, 12.2, 26, 2.8, "SIERRA STOP", "sign_red", "paint_white")
    F.roof(h, 73, 1)
    # The workshop
    x, y, yaw = G.spot("S", 440, -230, 84, 36)
    h = house.House(k, "Taller", x, y, yaw, 84, 36, (18,), "brick_paint", "brick_paint", 75)
    h.lit = 0.4
    h.room(0, "garage", 0, 0, 56, 36, floor="smooth", ceiling="steel_white")
    h.room(0, "office", 56, 0, 84, 18, floor="vinyl", clear=11)
    h.room(0, "storage", 56, 18, 84, 36, floor="smooth", clear=11)
    for u in (17, 40):
        h.door(0, "x", 0, u, 16, 13, "none")
    h.door(0, "x", 0, 70, leaf="DoorWhite")
    h.door(0, "y", 56, 9, leaf="DoorGrey")
    h.door(0, "y", 56, 27, leaf="DoorGrey")
    h.door(0, "x", 36, 50, leaf="DoorGrey")
    h.window(0, "S", 79, 7, 6, 3, kind="shop")
    h.build(rooms.furnish)
    f = h.front("S", 0)
    F.roll_door(f.to(17, 0, 0), 16, 13, 0.9, "sign_blue")
    F.roll_door(f.to(40, 0, 0), 16, 13, 0.5, "sign_blue", skew=0.6)
    F.cornice(h, "steel_dark", 0.5, 1)
    F.board(h, "S", 28, 16, 44, 3, "BIG TONY'S AUTO REPAIR", "sign_blue", "paint_white", tilt=-1.5)
    F.roof(h, 75, 1)
    for name, u, v, a in (("Tyres", 446, -238, 0), ("Tyres", 452, -240, 40), ("Car0", 512, -244, 80), ("Truck_2", 412, -214, 8), ("Dumpster", 404, -246, 90), ("Barrel", 436, -234, 0), ("Cone", 470, -240, 0)):
        q.put(name, u, v, 0.04, a)
    q.mark("Fuel", 482, -270, 0, 0)
    q.mark("Zombies", 460, -250, 0, 0, count=4)
    q.mark("Vehicle", 500, -290, 0, 0, kind="car")


def car_park(k):
    """Five levels: one goes up by the ramp of the west, that begins in the south, and comes back along the lane of the east side."""
    x0, y0, w, d = -648, 46, 82, 120
    n, high = 4, 12.0
    h = house.House(k, "Estacionamiento", x0, y0, 0, w, d, (13.0,) + (high,) * (n - 1), "office_wall", "smooth", 77)
    h.no_skin = {(m, s) for m in range(n) for s in "SENW"}
    h.roof_mat, h.parapet = None, 0
    h.stair(w - 16, d - 24, w, d, 0, n, wall="office_wall")
    for m in range(n + 1):
        h.door(m, "x", d - 24, w - 8, leaf="DoorGrey")
    for m in range(1, n + 1):
        h.hole(m, 1.4, 24, 20, 96)
    h.build()
    rng = np.random.default_rng(77)
    for m in range(n + 1):
        f = h.k.of(h.zone(min(m, n - 1))).to(0, 0, h.z[m])
        up = h.z[m + 1] - h.z[m] if m < n else 0
        g = f.ghost()
        parts.plate(g, "road", 0.2, 0.2, w - 0.2, d - 0.2, 0, 0.05, ([(1.2, 23.8, 20.2, 96.2)] if m else []) + [(w - 16, d - 24, w, d)])
        if m:  # Low walls around
            for a, b in (((0, 0.4), (w, 0.4)), ((w - 0.4, 0), (w - 0.4, d - 24)), ((w - 16, d - 0.4), (0, d - 0.4)), ((0.4, d), (0.4, 0))):
                if m == 2 and a[1] == 0.4:  # Something went through
                    f.wall("office_wall", (0, 0.4), (44, 0.4), 0, 3.6, 0.8)
                    f.wall("office_wall", (58, 0.4), (w, 0.4), 0, 3.6, 0.8)
                    continue
                f.wall("office_wall", a, b, 0, 3.6, 0.8)
            f.box("office_grey", 20, 24, 0, 20.8, 96, 3.4)
            f.box("office_grey", 1.2, 23.2, 0, 20.8, 24, 3.4)
        if m < n:
            for u in (0.8 + 0.5, 21.6, 51, w - 1.3):
                for v in (1.3, 24, 48, 72, 95.4, d - 1.3):
                    if u > 60 and v > d - 26:
                        continue
                    f.box("office_grey", u - 1, v - 1, 0, u + 1, v + 1, up - 1.2)
            # The ramp, from y 24 up to y 96
            ang = math.atan2(up, 72)
            g.hexa("road", [(1.6, 24, -1), (20, 24, -1), (20, 96, up - 1.2), (1.6, 96, up - 1.2)], [(1.6, 24, 0.05), (20, 24, 0.05), (20, 96, up), (1.6, 96, up)])
            mm = np.eye(4)
            mm[1, 1], mm[1, 2], mm[2, 1], mm[2, 2] = math.cos(ang), -math.sin(ang), math.sin(ang), math.cos(ang)
            f.to(0, 24, 0).collide(1.6, 0, -1.2, 20, math.hypot(72, up), 0, mm)
            for v in range(3):
                parts.line(g.to(0, 0, up * (0.25 + 0.25 * v)), "paint_yellow", (10.8, 40 + 18 * v), (10.8, 44 + 18 * v), 0.5, 0.3)
            for u in (36, 66):
                for v in (20, 60, 100):
                    if not (u > 60 and v > 90):
                        f.put("TubeLamp" if rng.random() < 0.3 else "TubeLampOff", u, v, up - 1.2, 0)
            g.text("paint_yellow", f"LEVEL {m + 1}", 51, 48 - 1.03, 6, 1.5)
        for i in range(8):  # Places
            v = 5 + i * 11
            if v < d - 34:
                parts.line(g, "paint_white", (w - 21, v), (w - 2, v), 0.4, 0.07)
                if rng.random() < 0.55:
                    f.put(CARS[rng.integers(len(CARS))], w - 11.5, v + 5.5, 0.06, 90 + (180 if rng.random() < 0.3 else 0) + rng.uniform(-4, 4))
            if i > 1:
                parts.line(g, "paint_white", (23, v), (41, v), 0.4, 0.07)
                if rng.random() < 0.4 and v < 88:
                    f.put(CARS[rng.integers(len(CARS))], 32.4, v + 5.5, 0.06, -90 + rng.uniform(-4, 4))
        f.mark("Zombies", 48, 60, 0.1, 0, count=3)
        f.mark("Loot", 60, d - 6, 0.1, 0, kind="supplies")
    f = h.k.of(h.zone(1)).to(0, 0, h.z[2])
    f.put("Car2", 51, 1.5, 0.3, -4)  # That one stopped at the edge
    f = h.k.of(h.zone(0)).to(0, 0, h.z[0])
    f.box("office_wall", 30, -1.6, 12.2, 66, -0.6, 17.4)
    f.text("paint_white", "PARKING", 48, -1.62, 13.2, 3.0)
    f.box("sign_blue", 30.4, -1.61, 12.6, 65.6, -1.6, 17)
    f.put("GateControl" if False else "Barrier", 40, 3, 0, 0)
    f.put("TicketMachine", 24, 4, 0, 0) if "TicketMachine" in k.store.props else None
    G.ruins(h, (("corner", "NW", 3, 22, 0),), 77)


def props(store):
    if "Palanquin" in store.props:
        return
    p = kit.prop(store, "Palanquin")  # A stall of the market of the survivors.
    g = p.ghost()
    for x in (-5, 5):
        for y in (-3, 3):
            g.rod("wood_old", (x, y, 0), (x, y, 8.4), 0.2, sides=6)
    g.mesh("awning_green", [(-5.8, -4, 7.6), (5.8, -4, 7.6), (5.8, 3.6, 9.2), (-5.8, 3.6, 9.2)], [(0, 1, 2, 3), (3, 2, 1, 0)])
    p.box("wood_old", -5, -3, 2.9, 5, -0.6, 3.2)
    g.box("ply", -5, -2.9, 0, 5, -2.7, 2.9)
    for i, m in enumerate(("goods_red", "goods_yellow", "goods_blue" if "goods_blue" in G.base.mats.TABLE else "goods_white", "goods_white")):
        g.box(m, -4.4 + i * 2.3, -2.4, 3.2, -3 + i * 2.3, -1.2, 4.1, 0.06)


def plaza(k):
    """Founders' Plaza, between the city hall and the avenue."""
    props(k.store)
    q = k.of("Plaza").to(-110, -140, 0.62)
    g = q.ghost()
    shapes.disc(g, "granite_rose", 0, 0, 62, 0.02, 0, 0, 56)
    shapes.disc(g, "marble_floor", 0, 0, 52, 0.04, 0, 0, 56)
    shapes.ring(g, "granite_black", 0, 0, 33, 35, 0.045, 0.06, 56)
    for a in range(8):  # Ways to the middle
        c, s = math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)
        g.mesh("granite_rose", [(c * 24 + s * 2, s * 24 - c * 2, 0.06), (c * 52 + s * 2, s * 52 - c * 2, 0.06), (c * 52 - s * 2, s * 52 + c * 2, 0.06), (c * 24 - s * 2, s * 24 + c * 2, 0.06)], [(0, 1, 2, 3)])
    # The fountain, dry, with the globe that rolled off its foot
    shapes.ring(g, "stone", 0, 0, 20, 22.4, 0, 2.8, 40)
    shapes.disc(g, "tile_metro", 0, 0, 20.2, 0.2, 0, 0, 40)
    for i in range(20):
        a = i * math.pi / 10
        t = q.to(21.2 * math.cos(a), 21.2 * math.sin(a), 0, math.degrees(a))
        t.collide(-1.2, -3.4, 0, 1.2, 3.4, 2.8)
    q.drum("stone", 0, 0, 0.1, 6, 2.4, 20)
    q.drum("granite_rose", 0, 0, 2.5, 4, 3, 16)
    q.drum("stone", 0, 0, 5.5, 2.4, 1, 16)
    b = q.to(11, -7, 6.2)
    b.ghost().ball("deco_green", 0, 0, 0, 5.6)
    b.collide(-4, -4, -6, 4, 4, 5)
    for r in (0, 60, 120):
        t = math.radians(r)
        pts = [(5.8 * math.cos(a) * math.cos(t), 5.8 * math.cos(a) * math.sin(t), 5.8 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)]
        b.ghost().pipe("deco_gold", pts, 0.18, 5)
    q.box("granite_black", -5, -25.6, 0, 5, -24.6, 4)
    q.text("deco_gold", "TO THE FOUNDERS", 0, -25.62, 2.6, 0.8)
    q.text("deco_gold", "OF THIS CITY", 0, -25.62, 1.3, 0.8)
    for i in range(8):
        a = math.pi / 8 + i * math.pi / 4
        c, s = math.cos(a), math.sin(a)
        q.put(("Palm0", "Palm1", "Palm2")[i % 3], 44 * c, 44 * s, 0, i * 47)
        rooms.hangars.loot(q, "Bench", 29 * c, 29 * s, 0.05, math.degrees(a) - 90 + 180)
        if i % 2:
            q.put("Planter", 56 * c, 56 * s, 0, math.degrees(a) + 90)
    # What the survivors left: a market and a few tents
    for u, v, a in ((-40, -8, 80), (-38, 10, 100), (36, 22, -60)):
        q.put("Palanquin", u, v, 0.05, a)
    for u, v, a in ((20, 48, 20), (-16, 52, -30), (-54, 44, 40)):
        q.put("TentSmall", u, v, 0.05, a)
    q.put("FireBarrel", 4, 46, 0.05, 0)
    q.put("CratePile", -30, 24, 0.05, 30)
    q.put("BoardEvacuate", 44, -30, 0.05, -40)
    for u, v, name in ((-66, 68, "Newsstand"), (66, 66, "BusStop"), (-66, -60, "Planter"), (66, -60, "Planter")):
        q.put(name, u, v, 0.02, 0)
    q.mark("Loot", 20, 44, 0.1, 0, kind="survivor")
    q.mark("Loot", -40, 0, 0.1, 0, kind="food")
    q.mark("Zombies", 0, 34, 0.1, 0, count=6)
    q.mark("Zombies", -30, -40, 0.1, 0, count=6)


def build(k):
    petrol(k)
    car_park(k)
    plaza(k)


def _unused():
    return shapes
