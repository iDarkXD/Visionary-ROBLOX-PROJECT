"""Mirage Galleria, the shopping centre: two floors of shops along an arcade with a glass roof, a department store at one end and a cinema at the other.
Frame: 356 by 157; its front (-y) is the north, to the parking."""

import math

import numpy as np

import crown
import fit
import market
import neon as N
import parts
import plan as P
import shapes
import shell

W, D = 324, 138
LOW, HIGH = 50, 84  # The two sides of the arcade.
A, B = 60, 264  # Where the big shops of the ends begin.
Z = (0, 18, 36)
VOIDS = ((72, 60, 138, 74), (186, 60, 252, 74))
GLASS = (72, 58, 252, 76)
STAIR = (B - 12, D - 23)

# Shops: floor, side ("S" of the arcade or "N"), from, to, name, kind, its front (1 open, 0 half shut), colour
SHOPS = ((1, "S", 60, 88, "SUNNY SOLES", "shoes", 1, "amber"), (1, "S", 88, 116, "TOY COMET", "toys", 1, "pink"), (1, "S", 116, 144, "PAGE ONE", "books", 1, "cyan"),
         (1, "S", 180, 208, "GLIMMER", "jewels", 0, "white"), (1, "S", 208, 236, "TUNE TOWN", "music", 1, "violet"), (1, "S", 236, 264, "VITA PHARMACY", "pharmacy", 1, "lime"),
         (1, "N", 60, 94, "DESERT DENIM", "clothes", 1, "blue"), (1, "N", 94, 128, "VOLT CITY", "screens", 0, "cyan"), (1, "N", 128, 162, "TRAIL KING", "outdoor", 1, "lime"), (1, "N", 162, 196, "HOME & NEST", "home", 1, "amber"),
         (1, "N", 196, 230, "LITTLE PALMS", "clothes", 1, "pink"), (1, "N", 230, 252, "SWEET TOOTH", "sweets", 1, "red"),
         (2, "S", 60, 88, "BOLD & CO", "clothes", 1, "white"), (2, "S", 88, 116, "FRAME IT", "photo", 1, "violet"), (2, "S", 208, 236, "CURLS", "beauty", 1, "pink"), (2, "S", 236, 264, "GAME VAULT", "screens", 1, "lime"),
         (2, "N", 128, 162, "MAPLE GOODS", "home", 0, "amber"), (2, "N", 162, 196, "KICKFLIP", "outdoor", 1, "cyan"), (2, "N", 196, 230, "VELVET ROOM", "clothes", 1, "violet"), (2, "N", 230, 252, "GIFT BOX", "toys", 1, "red"))


def furnish(s, r, kind, back, seed):
    """back: the wall in front of its entrance."""
    x0, y0, x1, y1 = r.box
    w, d = x1 - x0, y1 - y0
    rng = np.random.default_rng(seed)
    c = s.inside(r) if back == "N" else s.k.to(x1, y1, s.level(r.n) + 0.06, 180)  # y from the entrance to the back
    left, right = ("W", "E") if back == "N" else ("E", "W")
    wall = lambda side, t, *n, **q: fit.put(s, r, side, t if back == "N" else d - t, *n, **q)  # t from the entrance
    rear = lambda t, *n, **q: fit.put(s, r, back, t if back == "N" else w - t, *n, **q)
    def till(x, y, yaw=0):
        c.put("Counter", x, y, 0, yaw)
        c.to(x, y, 0, yaw).put("TillDesk", 0, -1.4, 3.5)
    slots = [8 + i * 10.4 for i in range(int((d - 13.5) / 10.4) + 1)]
    if kind in ("clothes", "shoes"):
        for i, t in enumerate(slots):
            wall(left, t, "ShoeRack" if kind == "shoes" or i % 2 else "WallShelf", z=0 if kind == "shoes" or i % 2 else 3)
            wall(right, t, "ShoeRack" if kind == "shoes" else ("ClothesRail", "Bookcase")[i % 2], off=1.3 if kind != "shoes" and i % 2 == 0 else 0)
        for i in range(2):
            for j in range(2):
                n = "ClothesRail" if kind == "clothes" else "ChangingBench"
                c.put(n, w / 2 - 5.2 + i * 10.4 if w > 30 else w / 2, 11 + j * 9 + i * (0 if w > 30 else 4.5), 0, rng.uniform(-9, 9)) if w > 30 or i == 0 else None
        till(w / 2, d - 6)
        rear(5, "Wardrobe")
        if w > 30:
            c.put("HatStand", w / 2, 8)
    elif kind == "toys":
        for t in slots:
            wall(left, t + 1, "PlushShelf")
            wall(right, t + 1, "ShopShelf1" if t > 20 else "PlushShelf")
        c.put("RocketRide", w / 2 - 3, 9, 0, 150)
        c.put("TeeTable", w / 2 + 1, 19, 0, 12)
        till(w / 2, d - 6)
    elif kind == "books":
        for i in range(int((d - 10) / 6.2)):
            wall(left, 7 + i * 6.2, "Bookcase")
            wall(right, 7 + i * 6.2, "Bookcase")
        for y in (13, 24):
            c.put("Bookcase", w / 2 - 3.2, y, 0, 0)
            c.put("Bookcase", w / 2 + 3.2, y + 0.1, 0, 180)
        c.put("PostcardRack", 7, 5)
        till(w / 2, d - 6)
    elif kind == "jewels":
        for x in (8, w - 8):
            for y in (10, 21, 32):
                c.put("AccessoryCase", x, y, 0, 90)
        c.put("AccessoryCase", w / 2, 15)
        till(w / 2, d - 7)
        shell.debris(c, 5, 6, w - 5, 30, 20, seed, "glass", (0.3, 0.9))
    elif kind == "music":
        c.put("GrandPiano", 9, 14, 0, 30)
        c.put("DrumSet", w - 8, 15, 0, -40)
        for t in slots[1:]:
            wall(left, t + 2, "ReelShelf")
            wall(right, t + 2, "WallShelf", z=2)
        rear(5, "SpeakerStack")
        rear(w - 5, "SpeakerStack")
        rear(10.5, "Jukebox")
        till(w / 2 + 1, d - 7)
    elif kind == "pharmacy":
        for t in slots:
            wall(left, t, "MedShelf")
            wall(right, t, "ShopShelf2" if t < 20 else "MedkitShelf")
        for y in (13, 23):
            c.put("ShopShelf0", w / 2, y)
            c.put("ShopShelf2", w / 2, y + 0.1, 0, 180)
        till(w / 2 - 4, d - 7)
        till(w / 2 + 2, d - 7)
    elif kind == "screens":
        for i, t in enumerate(slots):
            wall(left, t, "Television")
            wall(left, t, "WallScreen", z=6)
            wall(right, t, "ShopShelf1" if i % 2 else "WallScreen", z=0 if i % 2 else 4)
        for y in (12, 23):
            c.put("AccessoryCase", w / 2 + 2, y)
        for i in range(3):
            rear(5 + i * 3.6, f"Arcade{i * 2}" + ("On" if i == 1 else ""))
        till(w - 9, d - 7)
    elif kind == "outdoor":
        for i, t in enumerate(slots):
            wall(left, t + 1, "GearShelf" if i % 2 else "SupplyRack")
            wall(right, t, "ShoeRack" if i % 2 else "WallShelf", z=0 if i % 2 else 3)
        c.put("CotField", w / 2, 12, 0, 20)
        c.put("PicnicTable", w / 2 + 2, 22, 0, -12)
        c.put("Backpack0", w / 2 - 5, 15)
        c.put("Backpack1", w / 2 - 3, 18, 0, 70)
        till(w / 2, d - 6)
    elif kind == "home":
        c.to(9, d - 1).put("HotelBed1", 0, 0)
        c.put("BedsideTable", 4, d - 1)
        c.to(w - 9, d - 1).put("HotelBed2", 0, 0)
        wall(left, 11, "Couch")
        c.put("CoffeeTable", 7, 11, 0, 90)
        wall(right, 9, "Bookcase")
        wall(right, 16, "Chest")
        wall(right, 22, "Television")
        c.put("FloorLampOff", 4, 5.4)
        c.put("RoundTable", w / 2 + 2, 12)
        for i in range(3):
            c.to(w / 2 + 2, 12, 0, i * 120 + 20).put("DinerChair", 0, 2.9)
        till(w / 2, d - 6)
    elif kind == "sweets":
        for t in slots:
            wall(left, t, "PantryShelf")
        wall(right, 9, "IceBox")
        wall(right, 15, "DrinkFridge")
        c.put("PopcornCart", 7, 8, 0, 20)
        c.put("SnackCounter", w / 2, d - 7)
        c.put("CakeStand", w / 2 - 2, d - 8.4, 3.65)
    elif kind == "photo":
        wall(left, 8, "PhotoBooth")
        wall(left, 18, "PhotoBooth")
        for i, t in enumerate((7, 14, 21, 28)):
            wall(right, t, f"Painting{i % 3}", z=6)
        c.put("SpotOn", w / 2, 20, 16.5)
        c.put("BarStool", w / 2, d - 12)
        c.put("AccessoryCase", w / 2, 10)
        till(w - 7, d - 6)
    elif kind == "beauty":
        for t in (9, 15.5, 22, 28.5):
            wall(left, t, "MakeupTable")
            c.put("ArmSeat", 6.6, t - 1.2, 0, 90)
        for t in (10, 19, 28):
            wall(right, t, "WallShelf", z=3)
        c.put("PlasticSeats", w / 2 + 2, 6, 0, 180)
        till(w / 2 + 2, d - 7)
    if rng.random() < 0.9:
        box = ("WoodenCrate", "MilitaryCrate", "AmmoBox", "BunkChest")[int(rng.integers(4))]
        shell.loot(c, box, w - 4.4 if kind != "books" else 9, d - 3.4, 0, rng.uniform(-15, 15)) if kind not in ("home", "music", "screens") else shell.loot(c, "AmmoBox", w / 2 - 6, 6, 0, 30)
    shell.debris(c, 3, 4, w - 3, d - 8, 9, seed + 3, "ceil", (0.4, 1.4))
    return c


def front(s, n, y, x, w, words, color, side, seed, lit=0.75):
    """The sign over a shop, to the arcade. side "N": the shop is at the north of the line (the arcade is at its south)."""
    f = s.at(n, x, y, 0 if side == "N" else 180).to(0, -0.62)
    f.ghost().box("enamel_dark", -w / 2, -0.12, 12.4, w / 2, 0.1, 16)
    size = min(2.3, (w - 2) / (len(words) * 0.72))
    N.letters(f, words, 0, 13.2, size, color, ("COOPER", "ROCK", "BAUHAUS", "BROADWAY")[seed % 4], lit, seed, y=-0.3, root=0.2)


def escalator(k, x, y, yaw, rise=18, run=30):
    """Two flights side by side that stopped, that go up to +y."""
    for e in (-3.1, 3.1):
        f = k.to(x, y, 0, yaw).to(e, 0)
        parts.stairs(f, 5, rise, run, "deck", "steel_grey", "solid", rails=(False, False))
        a = math.atan2(rise, run)
        for q in (-2.75, 2.75):
            f.ghost().beam("glass", (q, 0, 1.7), (q, run, rise + 1.7), 0.12, 2.6)
            f.ghost().beam("tyre", (q, -1.4, 3.1), (q, 0, 3.2), 0.5, 0.35)
            f.ghost().beam("tyre", (q, 0, 3.2), (q, run, rise + 3.2), 0.5, 0.35)
            f.ghost().beam("tyre", (q, run, rise + 3.2), (q, run + 2, rise + 3.2), 0.5, 0.35)
            f.ghost().box("steel_grey", q - 0.3, -1.6, 0, q + 0.3, 0.4, 3)


def building(k):
    s = shell.Shell(k, W, D, Z, lambda n, side: "stucco_pink" if side == 0 else "tower_white", 1.2, 311)
    s.gaps[2] = list(VOIDS)
    s.gaps[3] = [GLASS]
    s.stairwell(*STAIR, 1, 2, "plaster_worn", "Escalera de servicio", True, skin="tower_white")
    for n in (1, 2):
        floor = ("terrazzo_cream", "terrazzo_pink")[n - 1]
        s.room(n, f"Galería {n}", A, LOW, B, HIGH, "paper_white", floor, "ceil", (8, 2), "Downlight", skirt="chrome_old")
        for i, (m, side, a, b, words, kind, open_, color) in enumerate(SHOPS):
            if m != n:
                continue
            y0, y1 = (0, LOW) if side == "S" else (HIGH, 124)
            wall = ("paper_cream", "paper_teal", "paper_pink", "paper_white", "paper_violet")[i % 5]
            r = s.room(n, f"Tienda {words.title()}", a, y0, b, y1, wall, ("parquet", "lino", "carpet_sand", "floor_wood")[i % 4], "ceil", (2, 2), "Downlight")
            line = LOW if side == "S" else HIGH
            w = min(18, b - a - 6)
            s.door(n, "x", line, (a + b) / 2, w, 12, None, trim="chrome_old")
            back = "S" if side == "S" else "N"
            furnish(s, r, kind, back, 40 + i)
            front(s, n, line, (a + b) / 2, min(b - a - 3, 26), words, color, side, i + n * 3)
            if not open_:
                shell.shutdown(s.at(n, (a + b) / 2, line, 0 if side == "N" else 180), w, 12, np.random.default_rng(i))
            if side == "N" and i % 2 == 0:
                s.door(n, "x", 124, (a + b) / 2, 5.4, 9, "DoorGrey", 70)
        s.room(n, f"Pasillo de servicio {n}", A, 124, STAIR[0], D, "plaster_worn", "lino_dark", "ceil_dark", (7, 1), "Downlight")
        s.room(n, f"Paso a la escalera {n}", STAIR[0], HIGH, B, STAIR[1], "plaster_worn", "lino", "ceil", (1, 2), "Downlight")
        s.door(n, "x", HIGH, 258, 6, 9.4, "DoorGrey", 78)
        s.door(n, "x", STAIR[1], 258, 6, 9.4, None)
        s.door(n, "y", STAIR[0], 110, 5.4, 9, "DoorGrey", 70)  # To the last shop
    # The hall of the entrance, and over it where one ate
    hall = s.room(1, "Entrada", 144, 0, 180, LOW, "paper_gold", "terrazzo_cream", "ceil", (2, 3), "Downlight", dado="marble_white")
    s.door(1, "x", 0, 156, 10, 12, "GlassDoorSlim", 80, True, trim="chrome_old")
    s.door(1, "x", 0, 169, 10, 12, "GlassDoorSlim", 55, True, trim="chrome_old")
    s.door(1, "x", LOW, 162, 26, 14, None, trim="chrome_old")
    food = s.room(2, "Comedor", 116, 0, 208, LOW, "paper_cream", "terrazzo_green", "ceil", (6, 3), "Downlight", dado="tile_teal")
    s.door(2, "x", LOW, 162, 60, 14, None, trim="chrome_old")
    arcade = s.room(2, "Salón de juegos", 60, HIGH, 128, 124, "stucco_night", "carpet_star", "ceil_dark", (4, 2), "Downlight", dark=0.5)
    s.door(2, "x", HIGH, 94, 26, 12, None, trim="chrome_old")
    front(s, 2, HIGH, 94, 40, "ROCKET ROOM", "red", "N", 9)
    # The department store
    for n in (1, 2):
        r = s.room(n, f"Halloway {n}", B, 0, W, D, ("paper_white", "paper_cream")[n - 1], ("marble_floor", "carpet_sand")[n - 1], "ceil", (4, 8), "Downlight", dark=0.45)
        s.door(n, "y", B, 67, 20, 13, None, trim="gold_old")
        store(s, r, n)
    s.gaps[2].append((286, 84, 302, 118))
    for c in (282, 306):
        s.door(1, "x", 0, c, 12, 12, "GlassDoorSlim", 70, True, trim="chrome_old") if c < 290 else s.window(1, "x", 0, c, 16, 11, 1.6, 2, 4, 1, "chrome_old")
    s.door(1, "x", D, 300, 12, 11, None)
    # The cinema
    lobby = s.room(1, "Vestíbulo del cine", 0, 0, A, LOW, "paper_wine", "carpet_star", "ceil_dark", (3, 3), "Downlight", dado="panel_wood")
    one = s.room(1, "Sala 1", 0, LOW, A, D, "velvet", "carpet_wine", "ceil_dark", (2, 3), "Downlight", dark=0.8)
    up = s.room(2, "Cabina y oficina", 0, 0, A, LOW, "paper_wine", "carpet_wine", "ceil_dark", (3, 2), "Downlight", dado="panel_wood")
    two = s.room(2, "Sala 2", 0, LOW, A, D, "velvet_teal", "carpet_teal", "ceil_dark", (2, 3), "Downlight", dark=0.8)
    s.door(1, "x", 0, 20, 12, 12, "GlassDoorSlim", 75, True, trim="gold_old")
    s.door(1, "x", LOW, 8, 6, 9.4, "DoorWood", 80, trim="gold_old")
    s.door(1, "x", LOW, 52, 6, 9.4, "DoorWood", 30, trim="gold_old")
    s.door(2, "x", LOW, 8, 6, 9.4, "DoorWood", 80, trim="gold_old")
    s.door(2, "x", LOW, 52, 6, 9.4, "DoorWood", 70, trim="gold_old")
    s.door(1, "y", A, 57, 6, 9.4, "DoorWood", 70, trim="gold_old")  # From the arcade, by the side of the first room
    s.door(2, "y", A, 57, 6, 9.4, "DoorWood", 70, trim="gold_old")
    s.gaps[2].append((42, 8, 58, 42))
    parts.stairs(s.at(1, 50, 9), 9, 18, 32, "carpet_wine", "gold_old", "solid", rails=(True, True), rail_mat="gold_old")
    parts.rail(s.at(2), [(42, 42), (42, 8), (58, 8)], 0, 3.6, "gold_old")
    cinema(s, lobby, one, up, two)
    for i, c in enumerate((70, 98, 126, 198, 226, 254)):  # Windows to the street of the shops of the north
        s.window(1, "x", 0, c, 18, 9, 2, (1, 3, 2, 1, 3, 2)[i], 4, 1, "chrome_old")
    for i, c in enumerate((130, 151, 173, 194)):
        s.window(2, "x", 0, c, 18, 11, 2.4, (1, 2, 1, 0)[i], 4, 2, "chrome_old")
    for i, c in enumerate((84, 150, 216)):
        s.door(1, "x", D, c, 8 if i == 1 else 5.4, 9.4, "DoorGrey", 65, i == 1)
    for n in (1, 2):
        for c in (30, 100):
            s.window(n, "y", W, c, 14, 9, 3, 1 + n % 2, 3, 2, "chrome_old")
    s.build("roof_tar", 3.6, "tower_pink")
    gallery(s)
    entrance(s, hall)
    dine(s, food)
    games(s, arcade)
    service(s)
    return s


def gallery(s):
    """The arcade: its voids, its escalators, kiosks, palms and what fell from the glass."""
    for n in (1, 2):
        c = s.at(n, 0, 0)
        g = c.ghost()
        for x0, y0, x1, y1 in VOIDS:
            if n == 2:
                mouth = (y0, y1)
                e = x0 if x0 < 100 else x1
                o = x1 if x0 < 100 else x0
                parts.rail(c, [(e, y0), (o, y0), (o, y1), (e, y1)], 0, 3.6, "chrome_old", 1, 7)
                for q in (y0, y1):
                    g.wall("window_teal", (x0, q), (x1, q), 0.2, 3.3, 0.1)
                g.box("enamel_teal", x0 - 0.4, y0 - 0.4, -1.5, x1 + 0.4, y0, 0.3)
                g.box("enamel_teal", x0 - 0.4, y1, -1.5, x1 + 0.4, y1 + 0.4, 0.3)
    c = s.at(1)
    escalator(c, 72 + 30, 67, 90)
    escalator(c, 252 - 30, 67, -90)
    for x, y, i in ((118, 67, 0), (206, 67, 1)):  # Kiosks
        q = c.to(x, y)
        for u, v, yaw in ((0, -3, 0), (0, 3, 180)):
            q.to(u, v, 0, yaw).put("AccessoryCase", 0, 0)
        for u in (-5, 5):
            q.box("steel_dark", u - 0.2, -0.2, 0, u + 0.2, 0.2, 9.8)
        shell.both(q, ("cloth_yellow", "cloth_pink")[i], [(-6.4, -5.4, 8), (6.4, -5.4, 8), (6.4, 0, 9.8), (-6.4, 0, 9.8), (6.4, 5.4, 8), (-6.4, 5.4, 8)], [(0, 1, 2, 3), (3, 2, 4, 5)])
    f = c.to(162, 67)  # A dry fountain in the middle
    shapes.ring(f, "marble_white", 0, 0, 8, 9.4, 0, 2.2, 24)
    f.ghost().lathe("tile_pool", 0, 0, [(8, 0.3), (0, 0.3)], 24)
    f.ghost().lathe("marble_green", 0, 0, [(1.4, 0.3), (1.0, 4), (4.2, 5), (4.4, 5.6), (0.8, 5.4), (0.6, 9), (1.9, 9.6), (0, 10.2)], 18)
    f.collide(-6.6, -9, 0, 6.6, 9, 2.2)
    f.collide(-9, -6.6, 0, 9, 6.6, 2.2)
    f.collide(-1.2, -1.2, 2.2, 1.2, 1.2, 9)
    for n, x, y, name, yaw in ((1, 66, 54, "PotPalm", 0), (1, 66, 80, "PotPalm", 0), (1, 146, 54, "PotPalm", 0), (1, 180, 80, "PotPalm", 0), (1, 130, 80, "MetroBench", 0), (1, 112, 54, "MetroBench", 180), (1, 214, 54, "MetroBench", 180),
                                (1, 240, 80, "PhoneBox", 180), (1, 150, 78, "Bin", 0), (1, 90, 79, "WheelStairs", 90), (2, 66, 54, "PotPalm", 0), (2, 160, 80.5, "MetroBench", 0), (2, 145, 67, "PotPalm", 0), (2, 180, 67, "PotPalm", 0), (2, 236, 55, "PlazaBench", 180), (2, 104, 54, "Bin", 0)):
        if name != "WheelStairs":
            s.at(n, x, y, yaw).put(name, 0, 0, 0.06)
    for n, x, y, name, yaw in ((1, 190, 79, "WoodenCrate", 20), (1, 70, 67, "AmmoBox", 80), (2, 162, 62, "MilitaryCrate", 10), (2, 257, 56, "WoodenCrate", 70)):
        shell.loot(s.at(n), name, x, y, 0.06, yaw)
    for i, (x, y) in enumerate(((84, 56), (170, 57), (230, 78))):
        s.at(1).put(("Suitcase0", "Trashbags", "BoxOpen")[i], x, y, 0.06, i * 50)
    shell.debris(c, 74, 52, 250, 82, 40, 4, "glass", (0.3, 1.1), 0.06)
    shell.debris(c, 74, 52, 250, 82, 26, 6, "ceil", (0.5, 1.9), 0.06)
    # The roof of glass
    x0, y0, x1, y1 = GLASS
    t = s.k.to(0, 0, s.z[-1])
    rng = np.random.default_rng(8)
    m = (y0 + y1) / 2
    t.box("steel_white", x0 - 0.8, y0 - 0.8, -1.2, x1 + 0.8, y0, 1.6)
    t.box("steel_white", x0 - 0.8, y1, -1.2, x1 + 0.8, y1 + 0.8, 1.6)
    for x in (x0, x1):
        t.ghost().prism("steel_white", [(y0, -1.2), (y1, -1.2), (y1, 1.6), (m, 8), (y0, 1.6)], "x", x - 0.5, x + 0.5)
    n = 20
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        for a in (y0, y1):
            t.ghost().beam("steel_white", (x, a, 1.5), (x, m, 8), 0.4, 0.5)
        if i < n:
            u = x0 + (x1 - x0) * (i + 1) / n
            for a in (y0, y1):
                if rng.random() < 0.62:
                    pts = [(x, a, 1.6), (u, a, 1.6), (u, m, 8.1), (x, m, 8.1)]
                    if rng.random() < 0.3:
                        pts = [pts[0], pts[1], ((x + u) / 2, (a + m) / 2, 4.9), pts[3]]
                    shell.both(t, "window_teal", pts, [(0, 1, 2, 3)])
    t.ghost().beam("steel_white", (x0, m, 8.1), (x1, m, 8.1), 0.6)
    t.collide(x0, y0, 0, x1, y1, 7)
    for i in range(6):
        q = s.at(2, 84 + i * 31, 67)
        q.ghost().beam("steel_white", (0, -9, 16.9), (0, 9, 16.9), 0.5, 0.7)


def entrance(s, r):
    c = s.inside(r)
    for x in (4, 32):
        c.put("PotPalm", x, 6)
        c.put("PotPalm", x, 40)
    c.put("Reception", 18, 24, 0, 180)
    fit.put(s, r, "W", 26, "MetroMap", z=7)
    fit.put(s, r, "E", 26, "MetroBench")
    fit.loot(s, r, "W", 16, "VendingMachine")
    fit.loot(s, r, "E", 15, "Locker")
    c.put("Trolley", 26, 9, 0, 130)
    fit.rubble(s, r, 31, 14, "ceil")
    k = s.k  # Outside: the canopy and the name
    k.box("slab", 130, -14, -0.8, 194, -1.2, 0)
    g = k.ghost()
    g.prism("enamel_teal", [(128, 15), (196, 15), (196, 17), (162, 24), (128, 17)], "y", -14, -1.2)
    k.collide(128, -14, 15, 196, -1.2, 18)
    for x in (131, 193):
        k.box("marble_white", x - 1.2, -13.4, 0, x + 1.2, -11, 15)
    g.prism("stucco_teal", [(118, 30), (206, 30), (206, 46), (184, 56), (140, 56), (118, 46)], "y", -2.6, -1.0)
    g.box("stucco_teal", 118, -1.0, 37, 206, 0.6, 44)
    N.letters(k, "MIRAGE", 162, 43.6, 9.5, "pink", "BROADWAY", 0.8, 3, y=-2.9, back="enamel_violet")
    N.letters(k, "GALLERIA", 162, 34, 7.4, "cyan", "BROADWAY", 0.75, 6, y=-2.9)
    N.bulbs(k, [(119, 31), (119, 45.4), (140.4, 55.2), (183.6, 55.2), (205, 45.4), (205, 31)], 2, 0.34, 5, 0.5, -2.9)
    N.tube(k.to(0, -14.2), "amber", [(128, 16), (162, 23), (196, 16)], 0.24)
    for x, words, c_, font in ((30, "CINEMA 2", "amber", "BROADWAY"), (294, "HALLOWAY'S", "white", "ROCK")):
        g.box("enamel_red" if x < 100 else "enamel_dark", x - 26, -2, 21, x + 26, -1.2, 32)
        N.letters(k, words, x, 23.6, 6, c_, font, 0.75, x, y=-2.2)
        N.bulbs(k, N.rect(51, 10, x, 21.5), 2.4, 0.32, x, 0.5, -2.2)
    N.marquee(k.to(20, -6.4, 14), 26, 6.4, "THE LAST SUNSET\nSPACE PUPPIES 3", seed=5, size=2.0)
    g.box("enamel_red", 5, -6, 12.6, 35, -1.2, 21.6)
    for x0, x1 in ((60, 116), (208, 264)):  # Awnings
        for i in range(7):
            a = x0 + (x1 - x0) * i / 7
            shell.both(k, ("cloth_sand", "cloth_pink")[i % 2], [(a, -6.4, 11.4), (a + (x1 - x0) / 7, -6.4, 11.4), (a + (x1 - x0) / 7, -1.2, 14), (a, -1.2, 14)], [(0, 1, 2, 3)])
    for x in range(64, 264, 50):
        g.box("stucco_teal", x - 1.4, -2, 0, x + 1.4, -1.2, 36)


def dine(s, r):
    c = s.inside(r)
    for i, (t, words, color) in enumerate(((13, "PIZZA PLANET 9", "red"), (79, "NOODLE NOOK", "lime"))):  # Two counters at the sides
        wall = "W" if i == 0 else "E"
        f = s.side(r, wall, 22)
        for j in range(3):
            f.put("SteelCounter", -9 + j * 9, -7)
        f.put("Range", -7, 0)
        f.put("KitchenSink", 3, 0)
        f.put("Fridge", 11, 0)
        f.ghost().box("enamel_dark", -14, -8.6, 11.4, 14, -8.2, 14.4)
        for q in (-13, 13):
            f.ghost().rod("steel_dark", (q, -8.4, 14.4), (q, -8.4, 16.6), 0.12, sides=5)
        N.letters(f, words, 0, 12, 1.9, color, "ROCK", 0.8, i, y=-8.7)
        f.put("TillDesk", 9, -8.6, 3.5)
    for i, (x, y) in enumerate(((30, 9), (42, 9), (54, 9), (64, 10), (30, 21), (43, 22), (56, 21), (34, 34), (46, 35), (58, 33))):
        c.put("RoundTable", x, y)
        for j in range(3 if i % 4 else 2):
            c.to(x, y, 0, j * 120 + i * 40).put("DinerChair", 0, 2.9)
    fit.put(s, r, "S", 46, "DrinkFridge")
    fit.loot(s, r, "S", 24, "VendingMachine")
    fit.loot_free(s, r, 66, 20, "WoodenCrate", 20)
    c.put("Bin", 24, 42)
    c.put("PotPalm", 70, 43)
    fit.rubble(s, r, 15, 26, "ceil")


def games(s, r):
    fit.machines(s, r, "N", 3, 64, 21)
    fit.machines(s, r, "W", 4, 34, 22, names=("Pinball", "Racer"))
    fit.island(s, r, 22, 22, 4, 23)
    c = s.inside(r)
    c.put("AirHockey", 42, 14)
    c.put("DanceOn", 54, 28, 0, 0)
    fit.put(s, r, "E", 14, "TokenDesk")
    fit.loot(s, r, "E", 24, "Locker")
    fit.loot(s, r, "S", 64, "VendingMachine")
    fit.rubble(s, r, 24, 14, "ceil")


def store(s, r, n):
    """Halloway's: by lanes, with mirrors and columns."""
    c = s.inside(r)
    for x in (18, 42):
        for y in (24, 50, 76, 122):
            c.box("marble_white", x - 1.2, y - 1.2, 0, x + 1.2, y + 1.2, 16.6)
            c.ghost().box("gold_old", x - 1.4, y - 1.4, 0, x + 1.4, y + 1.4, 0.8)
    rng = np.random.default_rng(n + 70)
    if n == 1:
        for i, y in enumerate((14, 32, 40, 58)):
            for x in (12, 30, 48):
                if y > 50 and x < 20:
                    continue
                c.put("AccessoryCase", x, y, 0, 0 if i % 2 else 180)
        for i in range(5):
            fit.put(s, r, "E", 48 + i * 9.4 - 0.5 if i else 48, ("ShoeRack", "WallShelf")[i % 2], z=0 if i % 2 == 0 else 3)
        for y in (88, 97, 106):
            c.put("ClothesRail", 10, y, 0, 90 + rng.uniform(-8, 8))
            c.put("ClothesRail", 50, y, 0, 90 + rng.uniform(-8, 8))
        c.put("LobbySofa", 30, 75)
        c.put("Counter", 30, 130, 0, 0)
        fit.loot(s, r, "N", 8, "WoodenCrate")
        fit.loot(s, r, "N", 50, "MilitaryCrate")
        # Its own flights to the upper floor
        escalator(s.at(1), 294, 86, 0, 18, 32)
    else:
        parts.rail(s.at(2), [(286, 118), (286, 84), (302, 84), (302, 118)], 0, 3.6, "gold_old")
        for i, (x, y, yaw) in enumerate(((9, 12, 90), (9, 24, 90), (51, 14, -90), (51, 26, -90))):
            c.to(x, y, 0, yaw).put(f"HotelBed{i % 3}", 0, 4)
        for x, y, yaw in ((28, 12, 0), (28, 34, 180), (10, 42, 90)):
            c.to(x, y, 0, yaw).put("Couch", 0, 0)
            c.to(x, y, 0, yaw).put("CoffeeTable", 0, -5)
        for i in range(5):
            fit.put(s, r, "E", 48 + i * 7.2, ("Bookcase", "Chest", "Wardrobe")[i % 3])
        for y in (88, 97, 106, 126):
            c.put("ClothesRail", 10, y, 0, 90 + rng.uniform(-8, 8))
            c.put("ClothesRail", 50, y, 0, 90 + rng.uniform(-8, 8))
        for a in (16, 23, 30):
            fit.put(s, r, "N", a, "MakeupTable")
        c.put("FloorLamp", 22, 14)
        c.put("FloorLampOff", 38, 14)
        fit.loot(s, r, "N", 44, "WeaponCabinet")
        fit.loot(s, r, "W", 52, "Locker")
    fit.rubble(s, r, 60 + n, 30, "ceil", box=(3, 3, 20, 134))


def cinema(s, lobby, one, up, two):
    c = s.inside(lobby)
    for i in range(3):
        c.put("SnackCounter", 8 + i * 10.4, 37.5)
    c.put("PopcornCart", 4.5, 32, 0, 60)
    fit.put(s, lobby, "N", 17, "DrinkFridge")
    fit.put(s, lobby, "N", 22, "MenuBoard", z=9)
    fit.put(s, lobby, "N", 30, "MenuBoard", z=9)
    c.put("TicketBooth", 31, 14, 0, 0)
    fit.put(s, lobby, "W", 12, "Painting1", z=7)
    fit.put(s, lobby, "W", 22, "Painting2", z=7)
    fit.loot(s, lobby, "W", 17, "VendingMachine")
    fit.rubble(s, lobby, 41, 12, "ceil")
    for r, seed in ((one, 1), (two, 2)):
        c = s.inside(r)
        rng = np.random.default_rng(seed)
        d = r.box[3] - r.box[1]
        g = c.ghost()
        g.box("p_black", 4, d - 2.4, 2.6, 56, d - 2, 16)
        g.box("cloth_white", 5, d - 2.5, 3.4, 55, d - 2.35, 15.2)
        if seed == 1:  # Torn
            g.prism("p_black", [(30, 3.4), (36, 15.2), (41, 15.2), (34, 9), (38, 3.4)], "y", d - 2.6, d - 2.45)
        for e in (1.6, 54.4):
            g.box("velvet", e, d - 3, 0.1, e + 4, d - 2.6, 16)
        c.box("panel_wood", 3, d - 8, 0, 57, d - 1, 1.5)
        rows = 7
        for j in range(rows):
            h = (rows - 1 - j) * 0.7
            y = 15 + j * 7.4
            if h:
                c.box("carpet_wine" if seed == 1 else "carpet_teal", 9, y - 3.6, 0, 51, y + 3.8, h)
            for i in range(4):
                if rng.random() < 0.9:
                    c.put("TheatreSeats", 14.6 + i * 10.3, y, h, 180)
            if h > 1.5:  # Steps at the sides
                for e in (7.4, 52.6):
                    c.box("carpet_wine" if seed == 1 else "carpet_teal", min(e, 30 + (e - 30) * 1.0) - 1.6, y - 3.6, 0, e + 1.6, y + 3.8, h / 2)
        shell.loot(c, ("WoodenCrate", "MilitaryCrate")[seed - 1], 48, d - 5, 1.5, 20)
        shell.loot(c, "AmmoBox", 12, d - 5, 1.5, 70)
        fit.rubble(s, r, 50 + seed, 18, "ceil")
    c = s.inside(up)
    c.put("FilmProjector", 24, 44, 0, 180)
    c.put("FilmProjector", 32, 44, 0, 180)
    fit.put(s, up, "W", 30, "ReelShelf")
    fit.put(s, up, "W", 38, "ReelShelf")
    fit.put(s, up, "S", 14, "Couch")
    c.put("CoffeeTable", 14, 6)
    c.put("OfficeDesk", 30, 8, 0, 180)
    c.put("Chair", 30, 4, 0, 180)
    fit.loot(s, up, "W", 20, "FilingCabinet")
    fit.loot(s, up, "S", 38, "Locker")
    fit.rubble(s, up, 43, 10, "ceil", box=(3, 3, 38, 40))


def service(s):
    for n in (1, 2):
        r = s.named(f"Pasillo de servicio {n}")
        for i, a in enumerate((14, 40, 62, 104, 130, 170)):
            fit.put(s, r, "N", a, ("Pallet", "SupplyRack", "CratePile", "SupplyRack", "Dumpster", "Pallet")[i] if (i + n) % 3 else "Conduit", off=2 if (i + n) % 3 and i in (0, 2, 5) else 0)
        fit.loot(s, r, "N", 50, "ToolCart")
        fit.loot(s, r, "N", 114, "WoodenCrate")
        fit.loot(s, r, "N", 180, ("MilitaryCrate", "WeaponCabinet")[n - 1])
    k = s.k
    t = k.to(0, 0, s.z[-1])
    for x, y in ((20, 30), (36, 100), (100, 24), (100, 110), (160, 110), (210, 24), (290, 40), (300, 110)):
        crown.box(t.to(x, y))
    shell.loot(t, "MilitaryCrate", 230, 100, 0, 20)
    shell.loot(t, "AmmoBox", 120, 30, 0, 50)
    t.put("Sandbags", 236, 108, 0, 30)
    t.put("CotField", 222, 112, 0, 80)


def build(k):
    market.library(k.store)
    x, y, w, d = P.LOTS["mall"]
    k = k.of("Mirage Galleria").to(x + w, y + d, 0, 180)
    g = k.of("Mirage Galleria exterior")
    parts.plate(g, "sidewalk_red", 0, 0, w, 15, -0.6, P.KERB)
    parts.plate(g, "asphalt", 0, 15, 15, d, -0.6, 0.02)
    parts.plate(g, "asphalt", 341, 15, w, d, -0.6, 0.02)
    parts.plate(g, "asphalt", 15, 153, 341, d, -0.6, 0.02)
    for q, n, yaw in (((30, 5), "PlazaBench", 180), ((90, 6), "Planter", 0), ((112, 5), "PlazaBench", 180), ((214, 6), "Planter", 0), ((250, 5), "NewsBoxes", 180), ((330, 6), "Planter", 0), ((8, 60), "Dumpster", 90), ((347, 100), "Dumpster", 90), ((8, 120), "Trashbags", 0)):
        g.put(n, *q, P.KERB if q[1] < 15 else 0.02, yaw)
    for x_ in (60, 126, 240, 322):
        g.put(f"PalmTree{x_ % 4}", x_, 4, P.KERB, x_)
    shell.loot(g, "WoodenCrate", 349, 60, 0.02, 90)
    shell.dune(g, 1, 90, 14, 150, 3, (1, 0), 6)
    return building(k.to(16, 15, P.KERB))
