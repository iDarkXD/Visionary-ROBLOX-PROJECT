"""What each kind of room has. furnish(h) goes through the rooms of a house; the rest are for the shops and other places of the towns."""

import math

import numpy as np

import furnish as F
import shapes

DIR = {"N": (0, -1), "S": (0, 1), "E": (-1, 0), "W": (1, 0)}  # Where one looks from a wall.


def row(s, names, walls="NESW", front=2.6, corner=True):
    """Pieces side by side against one wall. A name can have a second one after a slash, for where a window is too low for it."""
    x0, y0, x1, y1 = s.box
    best = None
    for wall in s.rng.permutation(list(walls)):
        lo, hi = (x0, x1) if wall in "NS" else (y0, y1)
        for flip in (0, 1):
            for start in np.arange(0, max(0.1, hi - lo - 3), 0.6):
                put, at, solid = [], lo + start + 0.02, list(s.solid)
                for name in names:
                    for one in name.split("/"):
                        w, d, h, _ = F.PIECES[one]
                        if at + w > hi:
                            continue
                        m = at + w / 2
                        m = m if not flip else lo + hi - m
                        b, o = s.spot(wall, m, w, d)
                        dx, dy = DIR[wall]
                        f = (b[0] + (dx * d if dx > 0 else dx * front) , b[1] + (dy * d if dy > 0 else dy * front), b[2] + (dx * front if dx > 0 else dx * d), b[3] + (dy * front if dy > 0 else dy * d))
                        s.solid = solid
                        ok = s.tall_ok(wall, m - w / 2, m + w / 2, h) and s.fits(b, f, -0.02 if put else 0.05)
                        if ok:
                            put.append((one, o, b, m))
                            at += w + 0.01
                            break
                    else:
                        continue
                    s.solid = solid + [q[2] for q in put]
                s.solid = solid
                if not best or len(put) > len(best[1]):
                    best = (wall, put)
                if len(put) == len(names):
                    break
            if best and len(best[1]) == len(names):
                break
        if best and len(best[1]) == len(names):
            break
    if not best:
        return None, []
    wall, put = best
    for one, o, b, m in put:
        x, y = o if not F.PIECES[one][3] else ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        s.put(one, x, y, s.YAW[wall])
        s.solid.append(b)
    return wall, put


def chairs(s, x, y, w, d, name="ChairHome", n=4, fall=0.2, sides="NSEW"):
    """Around a table: each looks to it."""
    spots = []
    if "S" in sides or "N" in sides:
        for i in range(max(1, int(w / 3))):
            c = x - w / 2 + w * (i + 0.5) / max(1, int(w / 3))
            spots += [(c, y - d / 2 - 0.7, 180, "S"), (c, y + d / 2 + 0.7, 0, "N")]
    spots += [(x - w / 2 - 0.8, y, 90, "W"), (x + w / 2 + 0.8, y, -90, "E")]
    spots = [q for q in spots if q[3] in sides]
    for px, py, yaw, side in [spots[i] for i in s.rng.permutation(len(spots))][:n]:
        b = (px - 1, py - 1, px + 1, py + 1)
        inside = s.box[0] < b[0] and s.box[1] < b[1] and s.box[2] > b[2] and s.box[3] > b[3]
        if not inside or any(s.hit(b, q, -0.75) for q in s.solid) or any(s.hit(b, q, -0.4) for q in s.free):
            continue
        if s.rng.random() < fall:
            continue
        s.k.put(name, px, py, s.z + 0.06, yaw + s.rng.uniform(-14, 14))
        s.solid.append(b)


def table(s, name="DiningTable", n=4, **at):
    got = s.middle(name, yaw=at.pop("yaw", 90 if s.box[3] - s.box[1] > s.box[2] - s.box[0] else 0), **at)
    if got:
        x, y, b = got
        chairs(s, x, y, b[2] - b[0], b[3] - b[1], n=n)
    return got


def lantern(s, on=None, name="Lantern"):
    """Somebody slept here: a light that still burns, on a piece or on the floor."""
    if on:
        x, y, z = on
        s.k.put(name, x, y, s.z + z, s.rng.uniform(0, 360))
    else:
        s.low(name)


def mess(s, n=1):
    for i in range(n):
        s.low(f"Junk{int(s.rng.integers(5))}")


def living(s):
    big = (s.box[2] - s.box[0]) * (s.box[3] - s.box[1]) > 260
    sofa = s.against(f"SofaOld{int(s.rng.integers(3))}", front=3.2)
    if sofa:
        wall, at, b = sofa
        opposite = {"N": "S", "S": "N", "E": "W", "W": "E"}[wall]
        s.against("TvStand", opposite, near=at) or s.against("TvStand")
        dx, dy = DIR[wall]
        cx, cy = (b[0] + b[2]) / 2 + dx * 4.3, (b[1] + b[3]) / 2 + dy * 4.3
        s.rug(int(s.rng.integers(3)), cx + dx * 0.6, cy + dy * 0.6, 0 if wall in "NS" else 90) if big else None
        s.middle("CoffeeTable", cx, cy, 0 if wall in "NS" else 90)
    if big:
        s.against(f"ArmchairOld{int(s.rng.integers(2))}", front=2.6)
        s.against("Bookcase", front=1.6)
        s.against(("Piano", "ClockTall", "BookcaseLow")[int(s.rng.integers(3))], front=1.6)
    else:
        s.against("BookcaseLow", front=1.4)
    s.against("FloorLamp", front=0)
    s.against(("CoatRack", "ClockTall")[int(s.rng.integers(2))], front=0)
    if s.rng.random() < 0.4:
        s.against("WoodenCrate", front=1.6)
    for i in range(3):
        s.hang(f"Picture{i}")
    s.hang("WallClock", 7.4)
    mess(s, 1 + big)


def bedroom(s, name=None):
    small = min(s.box[2] - s.box[0], s.box[3] - s.box[1]) < 11.5
    kinds = ("BedSingle", "BedBare") if small else ("BedDouble", "BedDouble", "BedBare")
    bed = s.against(name or kinds[int(s.rng.integers(len(kinds)))], front=1.0) or s.against("BedSingle", front=0.6) or s.against("BedBare", front=0)
    if bed:
        wall, at, b = bed
        half = (b[2] - b[0]) / 2 if wall in "NS" else (b[3] - b[1]) / 2
        s.against("NightTable", wall, front=0, near=at + (half + 1) * (1 if s.rng.random() < 0.5 else -1))
        if half > 2.5:
            s.against("NightTable", wall, front=0, near=at - (half + 1))
    s.against("WardrobeOpen" if s.rng.random() < 0.5 else "Wardrobe", front=2.4)
    s.against(("Dresser", "DresserMirror")[int(s.rng.integers(2))], front=1.8)
    if s.rng.random() < 0.5:
        s.against("Trunk", front=1.6)
    if s.rng.random() < 0.4:
        s.against("BookcaseLow", front=1.4)
    if s.rng.random() < 0.6 and not small:
        s.rug(int(s.rng.integers(3)))
    s.hang(f"Picture{int(s.rng.integers(3))}")
    s.hang(("Picture2", "Calendar", "WallShelf")[int(s.rng.integers(3))])
    mess(s)


def kitchen(s, eat=True):
    fridge = "FridgeOpen" if s.rng.random() < 0.4 else "FridgeHome"
    wall, put = row(s, ["CabBase", "CabSink", "CabDrawers", "StoveHome", "FridgeHome"])
    names = [q[0] for q in put]
    for q in put:  # Cupboards over them
        if q[0] in ("CabBase", "CabDrawers") and s.tall_ok(wall, q[3] - 2, q[3] + 2, 9) and not any(w == wall and abs(c - q[3]) < dw / 2 + 2.6 for w, c, dw in s.doors):
            s.k.put("WallCab", *q[1], s.z + 5.6, s.YAW[wall])
            s.hung.append((wall, q[3] - 2, q[3] + 2))
    for need in ("StoveHome", "CabSink"):
        if need not in names:
            s.against(need)
    if "FridgeHome" not in names:
        s.against(fridge) or s.against("FridgeHome")
    s.against("PantryHome", front=2)
    if eat:
        size = min(s.box[2] - s.box[0], s.box[3] - s.box[1])
        (table(s, "DiningTable", 4) if size > 13 else None) or table(s, "RoundTable", 3)
    s.hang("WallClock", 7.6)
    s.hang("Calendar", 5.6)
    mess(s)


def bath(s):
    s.against("Bathtub", front=1.6)
    s.against("ToiletHome", front=1.5)
    s.against("BasinHome", front=1.8)
    s.against("TowelShelf", front=1)
    s.hang("WallMedkit", 5.0)


def laundry(s):
    row(s, ["Washer", "Washer", "WaterHeater"])
    s.against("PantryHome", front=1.6)
    s.against("Boxes0", front=0)


def hall(s):
    s.against("CoatRack", front=0)
    s.against("BookcaseLow", front=1.4)
    s.hang("Picture0")
    s.hang("Picture2")


def store_room(s):
    for name in ("ShopShelf0", "WoodenCrate", "ShopShelf1", "Boxes1", "FilingCabinet", "Boxes0", "WoodenCrate"):
        s.against(name, front=1.6)
    mess(s)


def cabin(s):
    """One room for everything."""
    s.against("Woodstove", front=2)
    s.against("FirewoodStack", front=1)
    s.against("BedSingle", front=0.8) or s.against("BedBare", front=0)
    row(s, ["CabBase", "CabSink"])
    s.against("Trunk", front=1.5)
    s.against("ArmchairOld0", front=2)
    table(s, "RoundTable", 3)
    s.against("WardrobeOpen", front=2)
    s.hang("Antlers", 7.4)
    s.hang("WallShelf", 6)
    mess(s)


def lounge(s):
    """The living room of a cabin."""
    s.against("Fireplace", front=3) or s.against("Woodstove", front=2)
    s.against("FirewoodStack", front=0.8)
    s.against("SofaOld1", front=2.6)
    s.middle("RockingChair", yaw=s.rng.uniform(0, 360), by=0.4)
    s.against("BookcaseLow", front=1.4)
    s.against("Trunk", front=1.5)
    table(s, "LogTable", 3)
    s.hang("Antlers", 7.6)
    s.hang("Picture1")
    s.hang("WallShelf", 6)
    mess(s, 2)


def study(s):
    d = s.against("DeskHome", front=3)
    if d:
        wall, at, b = d
        dx, dy = DIR[wall]
        s.k.put("ChairHome", (b[0] + b[2]) / 2 + dx * 2.2, (b[1] + b[3]) / 2 + dy * 2.2, s.z + 0.06, s.YAW[wall] + 180 + s.rng.uniform(-20, 20))
        s.solid.append(((b[0] + b[2]) / 2 + dx * 2.2 - 1, (b[1] + b[3]) / 2 + dy * 2.2 - 1, (b[0] + b[2]) / 2 + dx * 2.2 + 1, (b[1] + b[3]) / 2 + dy * 2.2 + 1))
    s.against("Bookcase", front=1.6)
    s.against("FilingCabinet", front=1.8)
    s.against("Safe", front=1.8)
    s.hang("Picture0")
    s.hang("WallClock", 7.4)
    mess(s)


def shed(s):
    s.against("WorkbenchHome", front=2.4)
    s.against("ToolCart", front=1.4)
    s.against("ShopShelf1", front=1.6)
    s.against("Barrel", front=0)
    s.against("Tyres", front=0)
    s.against("WoodenCrate", front=1.4)
    s.against("Boxes1", front=0)
    mess(s)


def bunks(s):
    n = 0
    for wall in "NSNSEW":
        if s.against("MilitaryBed", wall, front=0.4):
            n += 1
    for _ in range(3):
        s.against("Locker", front=1.6)
    s.against("Trunk", front=1.4)
    s.against("Trunk", front=1.4)
    table(s, "RoundTable", 3)
    s.hang("Calendar")
    s.hang("WallShelf", 6)
    mess(s, 2)


KINDS = {"living": living, "bed": bedroom, "bed2": bedroom, "bed3": bedroom, "kitchen": kitchen, "bath": bath, "laundry": laundry, "hall": hall, "store": store_room, "cabin": cabin, "lounge": lounge, "study": study, "shed": shed, "bunks": bunks}


def debris(h):
    """What fell from the roof and from the walls."""
    rng = np.random.default_rng(h.seed + 900)
    g = h.k.ghost()
    burnt = "burnt" in h.look["mat"]
    wood = "lap_burnt" if burnt else "deck_wood"
    spots = []
    z = h.level(h.floors)
    for x0, y0, x1, y1 in h.sky:
        spots.append(((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.32, (y1 - y0) * 0.32, z + 0.06, 13))
    for axis, line, a, b, z0, z1, low in h.wounds:
        far = {("x", 0): (0, -1), ("x", h.d): (0, 1), ("y", 0): (-1, 0), ("y", h.w): (1, 0)}[(axis, line)]
        m = (a + b) / 2
        x, y = (m, line) if axis == "x" else (line, m)
        for s, zz, n in ((3.2, 0.0, 9), (-2.4, h.level(1 if z0 < h.base + 3 else h.floors) + 0.06, 4)):
            rx, ry = ((b - a) * 0.4, 1.7) if axis == "x" else (1.7, (b - a) * 0.4)
            if zz == 0 or z0 < h.base + 3:
                spots.append((x + far[0] * s, y + far[1] * s, rx, ry, zz, n))
    masonry = h.look["kind"] == "flat"
    for x, y, rx, ry, zz, n in spots:
        for i in range(n):
            px, py = x + rng.uniform(-rx, rx), y + rng.uniform(-ry, ry)
            if zz > 0.1 and not (1.5 < px < h.w - 1.5 and 1.5 < py < h.d - 1.5):
                continue
            u = rng.random()
            if u < 0.5:
                l = rng.uniform(1.2, 3.4)
                if zz > 0.1:
                    l = min(l, 2 * min(px - 0.8, h.w - 0.8 - px, py - 0.8, h.d - 0.8 - py))
                q = g.to(px, py, zz, rng.uniform(0, 180))
                q.box(wood if u < 0.35 else h.look["mat"] if h.look["kind"] in ("lap", "batten") else "stud_old", -l / 2, -0.35, -0.05, l / 2, 0.35, 0.16)
            elif u < 0.75:
                shapes.chunk(g, rng, "footing" if masonry else "paper_worse", px, py, zz, rng.uniform(0.6, 1.4))
            else:
                shapes.chunk(g, rng, h.look["mat"] if masonry else "rubble", px, py, zz, rng.uniform(0.5, 1.2))


def furnish(h, skip=()):
    out = {}
    for r in h.rooms:
        if r["name"] in skip or r["kind"] in skip:
            continue
        s = F.space(h, r["name"])
        for x0, y0, x1, y1 in h.sky if r["n"] == h.floors else ():
            s.free.append(((x0 + x1) / 2 - (x1 - x0) * 0.25, (y0 + y1) / 2 - (y1 - y0) * 0.25, (x0 + x1) / 2 + (x1 - x0) * 0.25, (y0 + y1) / 2 + (y1 - y0) * 0.25))
        if r["kind"] in KINDS:
            KINDS[r["kind"]](s)
        out[r["name"]] = s
    debris(h)
    return out
