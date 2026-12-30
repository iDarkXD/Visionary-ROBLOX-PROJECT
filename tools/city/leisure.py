"""Fourth batch: the supermarket with its car park, the theatre and the cinema."""

import math

import numpy as np

import base  # noqa: F401
import facade as F
import generic as G
import house
import parts
import rooms
import shapes
import yards

VOID = dict(floor=None, ceiling=None, lamps=(0, 0))


def nothing(p):
    pass


def market(p):
    k = p.k
    for i in range(5):
        p.put("Checkout", 29 + i * 8.6, 15, 0 if i % 4 != 3 else 9, walk=False)
    for i in range(7):  # Aisles
        for j in range(3):
            if (i, j) in ((4, 1), (5, 1)):  # Under the hole of the roof
                continue
            p.put(f"Gondola{(i * 3 + j) % 3}", 11 + i * 9.4, 30.5 + j * 12.4, 90 + (7 if (i, j) == (2, 2) else 0), walk=False)
    for j in range(4):
        p.put("ProduceStand", 81, 27 + j * 8.5, 90 if j % 2 else 85, walk=False)
    for i in range(6):
        p.wall("Cooler", "N", at=(i + 0.5) / 11 if i < 2 else (i + 3.2) / 11)
    p.wall("WallShelf", "W", n=4)
    p.wall("ChestFreezer", "E", n=3, corner=True)
    for i in range(6):
        p.put("Cart", 82 + (i % 2) * 3, 6 + (i // 2) * 2.2, 3 * i)
    p.loose("Cart", 5)
    p.loose("BoxOpen", 5)
    rooms.debris(k, p.rng, 52, 44, 7, 26, ("rubble", "core", "ceiling_tile"))
    p.mess(26, 1)
    p.loot("food", 9)


def stock(p):
    for i in range(3):
        p.put("EvidenceShelf", 12 + i * 13, 98, 0)
    p.loose("CratePile", 4)
    p.wall("WoodenCrate", "WE")
    p.wall("FilingCabinet", "W")
    p.loose("BoxOpen", 4)
    p.loose("Cart", 1)
    p.mess(8, 1)
    p.loot("food", 4)
    p.loot("supplies", 2)


def cold(p):
    for side in "NS":
        p.wall("WallShelf", side, corner=True)
    p.wall("Cooler", "E")
    p.loose("BoxOpen", 2)
    p.loot("food", 2)


def foyer(p):
    p.wall("CashCounter", "E", at=0.7)
    p.wall("PopcornStand", "E", at=0.3)
    p.put("Stanchions", p.cx - 12, p.cy, 0)
    p.put("Stanchions", p.cx + 12, p.cy, 0)
    for s in "WE":
        p.wall("Couch", s)
        p.wall("Plant", s, corner=True)
    p.wall("Plant", "S", n=2)
    p.mess(14, 1)
    p.loot("food")
    p.loot("office")


def snacks(p):
    for x in (34, 43.3, 52.6):
        p.put("CashCounter", x, 22.5, 0)
    p.put("PopcornStand", 61, 26.5, 0)
    p.put("PopcornStand", 27.5, 26.5, 0)
    p.wall("VendingMachine", "W", n=3)
    p.put("Stanchions", 38, 13, 0)
    p.put("Stanchions", 50, 13, 0)
    p.wall("Couch", "S", n=2)
    p.wall("Plant", "SE", corner=True)
    g = p.k.ghost()
    for i, (x, m) in enumerate(((8, "sign_red"), (15, "sign_blue"), (22, "sign_teal"), (68, "sign_yellow"))):  # Posters
        g.box("deco_gold", x - 2.3, 27.2, 3.4, x + 2.3, 27.5, 9.8)
        g.box(m, x - 2, 27.12, 3.7, x + 2, 27.2, 9.5)
        g.text("paint_white", ("GALAXY RIDERS", "THE LAST SUMMER", "OCEAN SONG", "ROBOT CHEF")[i], x, 27.1, 4.2, 0.42)
    p.mess(16, 1)
    p.loot("food", 3)


def molding(k, box, zs, mat="deco_gold", sides="SNWE"):
    """Around a hall as high as many floors, over the edges of those floors."""
    x0, y0, x1, y1 = box
    g = k.ghost()
    for z in zs:
        for s, a in zip("SNWE", ((x0 + 0.3, y0 + 0.3, x1 - 0.3, y0 + 1), (x0 + 0.3, y1 - 1, x1 - 0.3, y1 - 0.3), (x0 + 0.3, y0 + 0.3, x0 + 1, y1 - 0.3), (x1 - 1, y0 + 0.3, x1 - 0.3, y1 - 0.3))):
            if s in sides:
                g.box(mat, a[0], a[1], z - 1.45, a[2], a[3], z + 0.25)


def dressing(p):
    for _ in range(3):
        p.wall("Dresser", "WE")
    p.wall("Wardrobe", "WNE", corner=True)
    p.wall("TurnoutRack", "NSEW")
    p.loose("Suitcase0", 2)
    p.wall("Couch", "NSEW")
    p.mess(6, 0.5)
    p.loot("clothes", 2)


def rehearsal(p):
    p.put("Piano", p.x1 - 12, p.cy, 90)
    for i in range(6):
        p.wall("SwivelChair", "NS")
    p.loose("BoxOpen", 2)
    p.mess(8, 1)
    p.loot("supplies", 2)


def projection(p):
    for x in p.r["at"]:
        p.put("Projector", x, p.y1 - 4, 180, walk=False)
    p.wall("EvidenceShelf", "W")
    p.wall("Workbench", "S")
    p.loose("BoxOpen", 2)
    p.mess(6, 0.4)
    p.loot("rare")


rooms.RECIPES.update({f.__name__: f for f in (nothing, market, stock, cold, foyer, snacks, dressing, rehearsal, projection)})


def curtain(k, mat, x0, x1, y, z0, z1, n=None, ragged=0.0, seed=1):
    """Cloth that hangs in folds. ragged: how much of its lower edge is torn."""
    rng = np.random.default_rng(seed)
    n = n or max(3, int(abs(x1 - x0) / 0.8))
    xs = np.linspace(x0, x1, n + 1)
    pts, faces = [], []
    for i, x in enumerate(xs):
        e = 0.45 if i % 2 else -0.45
        low = z0 + (rng.uniform(0, 1) ** 2) * ragged * (z1 - z0)
        pts += [(x, y + e, low), (x, y + e * 0.6, z1)]
    for i in range(n):
        a = i * 2
        faces += [(a, a + 2, a + 3, a + 1), (a + 1, a + 3, a + 2, a)]
    k.ghost().mesh(mat, pts, faces)


def supermarket(k):
    x, y, yaw = G.spot("E", -214, 224, 92, 110)
    h = house.House(k, "Supermercado", x, y, yaw, 92, 110, (19,), "stucco_cream", "paper_white", 41)
    h.lit, h.parapet, h.trim = 0.3, 5, "steel_grey"
    h.room(0, "market", 0, 0, 92, 74, floor="tile_store", lamps=(5, 5))
    h.room(0, "stock", 0, 74, 56, 110, floor="smooth", wall="brick_paint")
    h.room(0, "cold", 56, 74, 76, 92, floor="tile_floor", wall="steel_white", clear=11)
    h.room(0, "office", 76, 74, 92, 92, floor="carpet_plain", clear=11)
    h.room(0, "breakroom", 56, 92, 76, 110, floor="vinyl", clear=11)
    h.room(0, "toilets", 76, 92, 92, 110, floor="tile_floor", wall="tile_old", clear=11)
    h.door(0, "x", 0, 16, 11, 10, "Door", both=True)
    h.door(0, "x", 0, 76, 11, 10, "Door", both=True)
    h.door(0, "x", 74, 28, 10, 10, "DoorWhite", both=True)
    h.door(0, "x", 74, 84, leaf="DoorWhite")
    h.door(0, "y", 56, 83, leaf="DoorGrey")
    h.door(0, "y", 56, 101, leaf="DoorWhite")
    h.door(0, "y", 76, 101, leaf="DoorWhite")
    h.door(0, "x", 110, 44, leaf="DoorGrey")
    h.door(0, "x", 110, 18, 16, 12, "none")
    for c in (30, 41, 52, 63):
        h.window(0, "S", c, 10, 10, 1.4, kind="shop")
    h.build(rooms.furnish)
    F.roll_door(h.front("N", 0).to(h.along("N", 18), 0, 0), 16, 12, 0.55)
    F.plinth(h, "stone_base", 1.6)
    F.cornice(h, "sign_green", 0.7, 1.2)
    F.board(h, "S", 46, 17, 66, 5.4, "SUNNY FARMS MARKET", "sign_green", "paint_white", tilt=2)
    F.around(h, 0, "awning_green", 11.6, 12.4, 4.5, "S")
    F.dirt(h, "S", 41, 6)
    F.roof(h, 41, 3)
    f = h.front("W", 0)
    parts.ladder(f, 100, -2.0, 0, 24, 0, True)
    G.ruins(h, (), 41)
    import bite
    bite.bite(h.k, [h.name + " P"], bite.crater(41, 52, 44, 20, 9.5), 41)
    yards.parking(k, "Supermercado Patio", -100, 224, -36, 314, 42, "y")
    q = k.of("Supermercado Patio").to(0, 0, 0.62)
    for i in range(7):
        q.put("Cart", -96.5 + (i > 3) * 3, 262 + (i % 4) * 2.4, 0.02, 4 * i - 8)
    return h


def theatre(k):
    x, y, yaw = G.spot("W", 322, 212, 96, 120)
    h = house.House(k, "Teatro", x, y, yaw, 96, 120, (16, 14, 14), "stone", "paper_rose", 43)
    h.lit, h.trim = 0.4, "boards_dark"
    red = dict(floor="carpet_wine", wall="paper_rose")
    h.stair(0, 28, 14, 54, 0, 3)
    for n in range(4):
        h.door(n, "x", 28, 7, leaf="DoorGrey")
    h.room(0, "foyer", 0, 0, 96, 28, floor="checker", wall="travertine", base="granite_rose", base_high=1.4)
    h.room(1, "cafe", 0, 0, 96, 28, **red)
    h.room(2, "rehearsal", 0, 0, 96, 28, floor="boards", wall="paper_white")
    h.room(0, "toilets", 0, 54, 14, 84, floor="tile_floor", wall="tile_old")
    h.door(0, "y", 14, 74, leaf="DoorWhite")
    h.room(1, "office", 0, 54, 14, 84, **red)
    h.door(1, "x", 84, 7, leaf="DoorWhite")
    h.room(2, "storage", 0, 54, 14, 84, floor="boards")
    h.door(2, "x", 84, 7, leaf="DoorWhite")
    for n in range(3):
        h.room(n, "corridor", 82, 28, 96, 84, lamps=(1, 2), **red)
        h.door(n, "x", 28, 89, leaf="DoorWood")
        h.door(n, "x", 84, 89, leaf="DoorGrey")
        h.room(n, "dressing", 82, 84, 96, 120, floor="boards", wall="paper_green")
        h.room(n, "dressing" if n < 2 else "storage", 0, 84, 14, 120, floor="boards", wall="paper_blue", free=[(1, 111, 13.4, 119.4)])
    # The hall and the stage, as high as the building
    for n in range(3):
        more = dict(VOID, ceiling="ceiling_tile" if n == 2 else None)
        h.room(n, "nothing", 14, 28, 82, 84, wall="paper_rose", **{**more, "floor": "carpet_wine" if n < 2 else None})
        h.room(n, "nothing", 14, 84, 82, 120, wall="brick_dark", **{**more, "floor": "boards_dark" if n == 0 else None})
    h.hole(1, 14.5, 50, 81.5, 119.5)
    h.hole(1, 1.4, 114.2, 5.6, 119.4)  # Two ladders, for those who work behind the stage
    h.hole(2, 7, 114.2, 11.2, 119.4)
    h.hole(2, 14.5, 28.5, 81.5, 119.5)
    for c in (27, 69):
        h.door(0, "x", 28, c, 9, 10, "DoorWood", both=True)
    for c in (18, 78):
        h.door(1, "x", 28, c, leaf="DoorWood")
    h.open(0, "x", 84, 48, 52, 14.7)
    h.open(1, "x", 84, 48, 52, 12.6)
    h.door(0, "y", 14, 115, leaf="DoorGrey")
    h.door(0, "y", 82, 115, leaf="DoorGrey")
    h.door(0, "y", 82, 50, leaf="DoorWood")
    h.door(0, "x", 120, 89, leaf="DoorGrey")
    # Outside
    for c in (30, 48, 66):
        h.door(0, "x", 0, c, 10, 10, "Door", both=True)
    for n in (1, 2):
        h.row([n], "S", 9, 13, 7, 6.4, 9, 2.4, "tall")
    h.row([0, 1, 2], "E", 98, 12, 2, 5, 6, 4)
    h.row([0, 1, 2], "W", 100, 12, 2, 5, 6, 4)
    h.build(rooms.furnish)
    k0, k1 = h.floor(0), h.floor(1)
    parts.ladder(k0, 3.5, 118.9, 0, h.z[1] - h.z[0])
    parts.ladder(k1, 9.1, 118.9, 0, h.z[2] - h.z[1])
    # Seats: below, flat; the balcony goes up
    rng = np.random.default_rng(43)
    for j in range(8):
        for c in (26, 38.7, 57.3, 70):
            if rng.random() < 0.12:
                continue
            bad = rng.random()
            k0.put("SeatsOld" if bad < 0.4 else "Seats", c, 37 + j * 4.9, 0.06, 180 + (rng.uniform(-14, 14) if bad < 0.2 else 0))
    for j in range(4):
        y1, z = 48.6 - j * 4.4, 0.9 * j
        if j:
            k1.box("boards_dark", 22, 34, z - 0.9 if j > 1 else 0, 74, y1 + 1.2, z)
        for c in (28.6, 41.4, 54.6, 67.4):
            if rng.random() < 0.9:
                k1.put("SeatsOld" if rng.random() < 0.5 else "Seats", c, y1 - 1.6, z + 0.05, 180)
    k1.box("deco_gold", 14.5, 49.3, -1.3, 81.5, 50.4, 3)
    k1.ghost().box("velvet_dark", 14.5, 49.1, 3, 81.5, 50.6, 3.4)
    molding(k0, (14, 28, 82, 83.6), (30,))
    molding(k0, (14, 50.5, 82, 83.6), (16,), sides="WE")
    molding(k0, (14, 85, 82, 120), (16, 30), "steel_dark", "NWE")
    # Stage: 4.4 high, with its apron, that has its steps at both sides
    k0.box("boards", 21, 78, 0, 75, 112, 4.4)
    for s in (0, 1):
        u = 21 if s == 0 else 75
        for i in range(4):
            a = u - 1.4 * (i + 1) if s == 0 else u + 1.4 * i
            for v in (79, 107):
                k0.box("boards_dark", a, v, 0, a + 1.4, v + 4, 4.4 - 0.9 * (i + 1) + 0.0)
    # The gilt arch
    for u0, u1 in ((18, 22.4), (73.6, 78)):
        k0.box("deco_gold", u0, 82.6, 0, u1, 85.2, 29)
        for q in (0.8, 2.2, 3.4):
            k0.ghost().box("velvet_dark", u0 + q, 82.5, 6, u0 + q + 0.4, 82.7, 27)
    k0.box("deco_gold", 14.6, 82.6, 26.6, 81.4, 85.2, 31)
    k0.box("paper_rose", 14.6, 83.2, 14.2, 18.2, 84.8, 16.4)
    k0.box("paper_rose", 77.8, 83.2, 14.2, 81.4, 84.8, 16.4)
    k0.text("velvet_dark", "VALENTINE", 48, 82.6, 27.6, 2.6)
    curtain(k0, "velvet", 22.4, 36, 86.4, 4.6, 27, ragged=0.25, seed=2)
    curtain(k0, "velvet", 62, 73.6, 86.4, 4.6, 27, ragged=0.5, seed=5)
    curtain(k0, "velvet", 22.4, 73.6, 85.8, 21, 27, 60, 0.6, 7)
    for v in (90, 97, 104):
        k0.rod("steel_dark", (15, v, 36), (81, v, 36), 0.25, sides=8)
        for c in (26, 37, 59, 70):
            k0.ghost().rod("steel_dark", (c, v, 36), (c, v, 43), 0.08, sides=5)
            k0.put("StageLight", c, v, 35.8, 0)
    s = k0.to(0, 0, 4.4)
    s.put("Piano", 34, 96, 0, 200)
    for u, w, hh, m in ((40, 11, 13, "stucco_teal"), (52, 9, 10, "stucco_yellow"), (62, 10, 15, "stucco_rose")):  # The set: a painted street
        s.box("ply", u, 108, 0, u + w, 108.5, hh)
        s.ghost().box(m, u + 0.1, 107.9, 0.1, u + w - 0.1, 108, hh - 0.1)
        for i in range(2):
            s.ghost().box("glass_night" if False else "sign_black", u + 1.5 + i * (w / 2 - 0.5), 107.8, hh * 0.5, u + 3.6 + i * (w / 2 - 0.5), 107.9, hh * 0.78)
    s.mark("Loot", 60, 100, 0, 0, kind="rare")
    s.light(48, 98, 20, (1, 0.85, 0.6), 2.2, 50)
    # The great lamp, that fell on the seats
    c = k0.to(47, 60, 3.2)
    shapes.ring(c.ghost(), "brass", 0, 0, 5.6, 6.2, 0, 0.5, 24)
    shapes.ring(c.ghost(), "brass", 0, 0, 3.0, 3.5, 1.6, 2.0, 18)
    for i in range(12):
        a = i * math.pi / 6
        c.ghost().beam("brass", (6 * math.cos(a), 6 * math.sin(a), 0.3), (0, 0, 4.6), 0.16)
        c.ghost().ball("glass", 5.9 * math.cos(a), 5.9 * math.sin(a), 0.9, 0.42)
    c.collide(-4.5, -4.5, -1, 4.5, 4.5, 2)
    # The tower over the stage
    r = h.k.of("Teatro Tramoya").to(0, 0, h.top)
    for a, b in (((14, 84), (82, 84)), ((82, 84), (82, 120)), ((82, 120), (14, 120)), ((14, 120), (14, 84))):
        r.wall("stone_old", a, b, 0, 15, 1.4)
    r.box("roof_tar", 12.6, 82.6, 15, 83.4, 121.4, 16)
    # Its front
    F.plinth(h, "granite_rose", 3)
    F.cornice(h, "stone", 2.4, 2.2)
    F.bands(h, "stone", (1,), 0.8, 1.4)
    F.pilasters(h, "S", [2, 15.5, 28.5, 41.5, 54.5, 67.5, 80.5, 94], "stone", 2.2, 1.1, (1, 2))
    marquee(h, 48, 62, ("THE LAST SUMMER - TONIGHT",), 43)
    F.blade(h, "S", 12, 18, 44, "VALENTINE", "sign_red", "deco_gold", 0, 6.5)
    F.roof(h, 43, 1, stuff=False)
    F.dirt(h, "S", 43, 6)
    G.ruins(h, (("corner", "NW", 2, 13, 0),), 43)
    return h


def marquee(h, c, w, words, seed=1, z=11.6, deep=12):
    """The canopy with its lit board, that hangs from the front."""
    f = h.front("S", 0).to(h.along("S", c), -house.OUT, z)
    f.box("sign_red", -w / 2, -deep, 0, w / 2, 0, 0.8)
    f.box("sign_red", -w / 2, -deep, 4.2, w / 2, 0, 4.9)
    g = f.ghost()
    g.box("sign_white", -w / 2 + 0.3, -deep + 0.3, 0.8, w / 2 - 0.3, -0.1, 4.2)
    for i, t in enumerate(words):
        g.text("paint_black", t, 0, -deep + 0.3, 1.7 if len(words) == 1 else 2.55 - 1.6 * i, 2.3 if len(words) == 1 else 1.5)
    rng = np.random.default_rng(seed)
    for i in range(int(w / 2)):
        if rng.random() < 0.8:
            g.ball("deco_gold", -w / 2 + 1 + i * 2, -deep - 0.05, 4.55, 0.22)
            g.ball("deco_gold", -w / 2 + 1 + i * 2, -deep - 0.05, 0.4, 0.22)
    for s in (-1, 1):
        g.beam("steel_dark", (s * w * 0.4, -deep + 1, 4.9), (s * w * 0.4, 0, 12), 0.3)
    f.light(0, -deep / 2, -0.4, (1, 0.8, 0.5), 1.2, 24)


def cinema(k):
    x, y, yaw = G.spot("W", 38, -240, 100, 106)
    h = house.House(k, "Cine", x, y, yaw, 100, 106, (16, 16), "stucco_teal", "paper_blue", 47)
    h.lit, h.trim = 0.4, "boards_dark"
    dark = dict(wall="velvet_wall" if "velvet_wall" in base.mats.TABLE else "paper_bad")
    h.room(0, "snacks", 0, 0, 100, 28, floor="checker", wall="paper_rose")
    h.stair(84, 28, 100, 54, 0, 2)
    for n in range(3):
        h.door(n, "x", 28, 92, leaf="DoorGrey")
    h.room(1, "projection", 0, 0, 78, 28, floor="lino_dark", at=(22, 66))
    h.room(1, "office", 78, 0, 100, 28, floor="carpet_blue")
    h.door(1, "y", 78, 14, leaf="DoorWhite")
    h.room(0, "toilets", 84, 54, 100, 80, floor="tile_floor", wall="tile_old")
    h.room(0, "storage", 84, 80, 100, 106, floor="smooth", wall="brick_paint")
    h.room(1, "storage", 84, 54, 100, 106, floor="smooth", wall="brick_paint")
    h.door(0, "y", 84, 60, leaf="DoorWhite")
    h.door(0, "y", 84, 96, leaf="DoorGrey")
    h.door(0, "x", 106, 92, leaf="DoorGrey")
    h.room(0, "corridor", 74, 28, 84, 106, floor="carpet_wine", wall="paper_rose")
    h.room(1, "corridor", 74, 28, 84, 106, floor="carpet_wine", wall="paper_rose")
    h.open(0, "x", 28, 79, 8, 10)
    h.door(1, "x", 28, 81.4, 4.2, leaf="DoorGrey")
    h.door(1, "y", 84, 70, leaf="DoorGrey")
    halls = ((0, 38, 48), (38, 74, 49))
    for a, b, s in halls:
        for n in (0, 1):
            h.room(n, "nothing", a, 28, b, 106, wall="paper_blue", floor="carpet_wine" if n == 0 else None, ceiling="ceiling_tile" if n else None, lamps=(0, 0))
        h.hole(1, a + 0.5, 28.5, b - 0.5, 105.5)
    h.door(0, "y", 74, 95, 7, 9.4, "DoorWood", both=True)  # To the first one
    h.open(0, "y", 38, 95, 7, 9.4)  # And through it to the other
    h.door(0, "x", 106, 6, leaf="DoorGrey")
    for c in (22, 66):  # The little windows of the projectors
        h.doors.append((1, "x", 28, c, 3, 0.01, "none", 0, False))
    for c in (30, 50, 70):
        h.door(0, "x", 0, c, 10, 10, "Door", both=True)
    h.row([1], "S", 10, 13.3, 7, 7, 7, 3, "office")
    h.build(rooms.furnish)
    k0 = h.floor(0)
    rng = np.random.default_rng(47)
    for a, b, s in halls:
        mid = (a + b) / 2
        for j in range(12):  # It goes up from the screen to the back
            y1, z = 88 - j * 4.6, 0.85 * j
            if j:
                k0.box("smooth", a + 0.6, y1 - 4.6 if j < 11 else 28.6, 0, b - 0.6, y1, z)
                k0.ghost().box("carpet_wine", a + 0.6, y1 - 4.6 if j < 11 else 28.6, z, b - 0.6, y1, z + 0.05)
            for u in ((mid - 6.5, mid + 6.5) if b - a > 36 else (mid - 6.5, mid + 6.5)):
                if rng.random() < 0.9 and j < 12:
                    k0.put("SeatsOld" if rng.random() < 0.5 else "Seats", u, y1 - 3, z + 0.05, 180)
        k0.box("sign_black", a + 2, 104.6, 3, b - 2, 105.2, 23)
        k0.ghost().box("sign_white", a + 3, 104.4, 4, b - 3, 104.6, 22)
        curtain(k0, "velvet", a + 0.8, a + 4.2, 103.6, 0.4, 25, seed=s)
        curtain(k0, "velvet", b - 4.2, b - 0.8, 103.6, 0.4, 25, ragged=0.4, seed=s + 1)
        k0.mark("Loot", mid, 99, 0.1, 0, kind="supplies")
        for z in (6, 18):
            k0.light(mid, 60, z + 8, (0.5, 0.6, 1), 0.5, 36)
        molding(k0, (a, 28, b, 106), (16,), "sign_black")
    # A torn screen in the second one
    k0.ghost().mesh("sign_black", [(50, 104.35, 6), (57, 104.35, 9), (60, 104.35, 19), (54, 104.35, 13)], [(0, 1, 2, 3)])
    F.plinth(h, "granite_black", 2.4)
    F.cornice(h, "deco_gold", 0.8, 1.2)
    f = h.front("S", 1)
    z = h.storeys[1] + h.parapet
    for i, (a, q) in enumerate(((22, 6), (15, 12), (8, 18))):
        f.ghost().box(("stucco_teal", "deco_green", "stucco_teal")[i], 50 - a, -house.OUT - 0.3 * (i + 1), z - 3, 50 + a, 0.4, z + q)
    for i in range(5):
        f.ghost().box("deco_gold", 50 - 6 + i * 3 - 0.25, -house.OUT - 1.3, z - 2, 50 - 6 + i * 3 + 0.25, -house.OUT - 0.8, z + 17)
    marquee(h, 50, 60, ("GALAXY RIDERS - 2 SCREENS",), 47)
    F.blade(h, "S", 86, 17, 46, "STARLITE", "sign_blue", "paint_white", 0, 7)
    F.roof(h, 47, 2)
    F.dirt(h, "S", 47, 6)
    G.ruins(h, (("hole", "N", 20, 1, 9),), 47)
    return h


def build(k):
    supermarket(k)
    theatre(k)
    cinema(k)
