"""The buildings of a small town that are not houses. As them, their front looks to the south and their origin is their south west corner."""

import math

import numpy as np

import furnish as F
import house
import kit
import parts
import rooms
import shapes
import skin
from homes import look
from house import House, chimney, porch, railing, steps, stovepipe


def board(k, words, x, y, z, w, h, mat="sign_white", ink="trim_dark", font="SERIF", size=None, broken=0, hung=0):
    """A painted board on a wall that is at +y; broken: how many degrees it hangs."""
    s = k.to(x, y, z).ghost()
    if broken:
        m = np.eye(4)
        c, n = math.cos(math.radians(broken)), math.sin(math.radians(broken))
        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, -n, n, c
        s = s.tilt(m)
    s.box(mat, -w / 2, -0.3, -h / 2, w / 2, 0, h / 2)
    for a, b, c, d in ((-w / 2 - 0.2, -h / 2 - 0.2, w / 2 + 0.2, -h / 2), (-w / 2 - 0.2, h / 2, w / 2 + 0.2, h / 2 + 0.2), (-w / 2 - 0.2, -h / 2, -w / 2, h / 2), (w / 2, -h / 2, w / 2 + 0.2, h / 2)):
        s.box(ink, a, -0.42, b, c, 0, d)
    for q in (-w * 0.36, w * 0.36) if hung else ():  # What it hangs from
        s.box(ink, q - 0.12, 0.0, -h / 2 - 1.5, q + 0.12, hung, h / 2)
    lines = words.split("\n")
    size = size or min(h / len(lines) * 0.62, w * 1.42 / max(len(l) for l in lines))
    for i, l in enumerate(lines):
        s.text(ink, l, 0, -0.3, (len(lines) / 2 - i - 0.5) * size * 1.2 - size * 0.34, size, font=font)


def lamps(h, spots):
    """Lamps that hang from the ceiling, without power."""
    for x, y in spots:
        if any(a - 1 < h.X(x) < c + 1 and b - 1 < y < d + 1 for a, b, c, d in h.sky):
            continue
        h.k.put("CeilingLamp", h.X(x), y, h.level(1) + h.high)


def store(k, name="GENERAL STORE", style="green", seed=1, broken=0.4, snow=0, flip=False, front="false"):
    """50 x 42, with a false front: the shop, its store room and an office."""
    h = House(k, 50, 42, look(style, shape="gable-y", rise=9, over=1.0), seed, high=12.5, broken=broken, snow=snow, flip=flip)
    masonry = h.look["kind"] == "flat"
    h.room("shop", 0, 0, 50, 27, "paper_mustard" if not masonry else "paper_white", "floor_old", wains="cab_green")
    h.room("store", 0, 27, 32, 42, "plank_wall", "floor_old", "ceiling_bad").room("study", 32, 27, 50, 42, "paper_green", "floor_oak")
    h.door("x", 0, 25, "DoorShop0", w=10.4, both=True).door("x", 27, 10).door("x", 27, 41).door("x", 42, 16, "DoorRoom2")
    h.window("x", 0, (10, 40), w=11, h=6, sill=2.4, cols=3).window("y", 0, 16).window("y", 50, 10).window("y", 50, 34).window("y", 0, 35, w=3, h=3.2, sill=5.2)
    h.build()
    f, y0 = porch(h, 0, 0, 50, gate=25, wide=12, deep=8, rail=False)
    steps(k, h.X(16), 42.9, 180, 6, h.base)
    g = k.ghost()  # Its false front
    o = house.OUT[h.look["kind"]] + 0.35
    z = h.top + 1.6
    if front == "false":
        out = [(-o - 0.4, h.top - 0.2), (50 + o + 0.4, h.top - 0.2), (50 + o + 0.4, h.top + 7), (38, h.top + 7), (36, h.top + 11), (14, h.top + 11), (12, h.top + 7), (-o - 0.4, h.top + 7)]
        g.prism("sheath", out, "y", -o - 2.0, -o - 1.6)
        top = lambda s: h.top + (11 if 13.4 < s < 36.6 else 7)
        skin.batten(k, h.look["mat"] if h.look["kind"] != "flat" else "lap_green", -o - 0.4, 50 + o + 0.4, h.top - 0.2, h.top + 11, [], h.rng, -o - 2.0, 0.03, top)
        for a, b, zz in ((-o - 0.8, 12.6, 7), (12, 38, 11), (37.4, 50 + o + 0.8, 7)):
            g.box(h.look["trim"], a, -o - 2.6, h.top + zz, b, -o - 1.4, h.top + zz + 0.6)
        for x in (3, 25, 47):
            g.beam("stud_old", (x, -o - 1.6, h.top + 5), (x, 8, h.top + 1.5), 0.4)
        g.box("sheath", -o - 0.4, -o - 1.9, h.top - 0.4, 50 + o + 0.4, 0, h.top)
        board(k, name, 25, -o - 2.3, h.top + 7.2, 21, 4.4, broken=(0, -4)[seed % 2])
    else:
        board(k, name, 25, y0 - 0.1, h.base + 11.6, 22, 3.2)
    s = F.space(h, "shop")
    s.free.append((19, 0, 31, 9))
    a, b = (("W", "E"), ("E", "W"))[flip]
    c = h.X(9)
    s.middle("ShopCounter", c, 15.5, 90 if not flip else -90)
    for wall, names in ((a, ["ShopShelf0"]), (b, ["ShopShelf1", "ShopShelf0"]), ("N", ["ShopShelf0", "ColdCase"]), ("N", ["ShopShelf1"])):
        rooms.row(s, names, wall, 2.2)
    for x, kind in ((22, "Gondola0"), (32, "GondolaFallen" if seed % 2 else "Gondola1")):
        s.middle(kind, h.X(x), 16.5, 90)
    s.against("Barrels", front=1)
    s.against("Sacks", front=0)
    s.against("VendingMachine", front=2)
    s.against("WoodenCrate", front=1.5)
    rooms.mess(s, 4)
    s.hang("WallClock", 8.2)
    lamps(h, ((14, 13), (36, 13)))
    rooms.furnish(h, skip=("shop",))
    k.put("Bench", h.X(8), y0 + 6.3, h.base, 0)
    k.put("VendingMachine", h.X(44), y0 + 5.6, h.base, 0, tag="loot")
    k.mark("Container", h.X(44), y0 + 5.6, h.base, 0, prop="VendingMachine")
    return h


def bar(k, name="THE LAST CALL", style="brown", seed=1, broken=0.4, snow=0, flip=False, wall="plank_wall_dark"):
    """60 x 42: the bar with its billiard table, its kitchen and its toilet."""
    h = House(k, 60, 42, look(style, rise=10), seed, high=12.5, broken=broken, snow=snow, flip=flip)
    h.casing = "trim_dark"
    h.room("bar", 0, 0, 60, 28, wall, "floor_dark", "plank_wall_dark").room("kitchen", 0, 28, 26, 42, "tile_wall_bad", "floor_checks").room("bath", 26, 28, 38, 42, "tile_wall_green", "floor_bath").room("store", 38, 28, 60, 42, "plank_wall", "floor_old", "ceiling_bad")
    h.door("x", 0, 30, "DoorShop1", w=10.4, both=True).door("x", 28, 7).door("x", 28, 32, w=5).door("x", 28, 54).door("x", 42, 21, "DoorRoom2")
    h.window("x", 0, (10, 50), w=8, h=5.2, sill=3.2, cols=3).window("y", 0, 12).window("y", 60, (8, 20)).window("y", 60, 35).window("x", 42, 8, h=3.6, sill=5).window("x", 42, 32, w=3, h=3.2, sill=5.2)
    h.build()
    f, y0 = porch(h, 0, 0, 60, gate=30, wide=11, deep=9)
    steps(k, h.X(21), 42.9, 180, 6, h.base)
    chimney(k, h.X(62.4), 14, 3.4, 6, h.top + 9)
    board(k, name, 30, y0 + 0.1, h.base + (min(h.top - h.base - 1.6, 11.2)) - 1.6 + 2.6, 26, 3.6, "trim_dark", "sign_white", broken=(0, 3)[seed % 2])
    s = F.space(h, "bar")
    s.free.append((24, 0, 36, 7))
    s.middle("BarCounter", h.X(21.5), 19.3, 0)
    s.free.append((h.X(28.8, 29.2)[0] - 1.6, 17, h.X(28.8, 29.2)[1] + 1.6, 28))
    s.against("BackBar", "N", front=0, near=h.X(20))
    for i in range(5):
        x = h.X(16 + i * 2.8)
        if s.rng.random() < 0.8:
            s.k.put("Stool", x, 16.4 + s.rng.uniform(-0.3, 0.2), s.z + 0.06)
    s.solid.append((h.X(14, 29)[0], 15.4, h.X(14, 29)[1], 18))
    s.middle("PoolTable", h.X(47), 17, 0)
    e = "E" if not flip else "W"
    s.against("Jukebox", e, front=2)
    s.against("Fireplace", e, front=2.4, near=14)
    w = "W" if not flip else "E"
    s.against("Booth", "S", front=0, near=h.X(6))
    s.against("Booth", "S", front=0, near=h.X(54))
    for x, y in ((14, 8), (43, 7.5), (21, 6.5)):
        got = s.middle("RoundTable", h.X(x), y)
        if got:
            rooms.chairs(s, got[0], got[1], 4.4, 4.4, n=4, fall=0.25)
    s.against("Barrels", front=1)
    s.against("VendingMachine", front=2)
    for i in range(3):
        s.hang(f"Picture{i}")
    s.hang("Antlers", 7.6)
    s.hang("WallClock", 8)
    s.k.put("Candles", h.X(18), 19.6, s.z + 3.9)
    s.k.put("Lantern", h.X(24), 19.4, s.z + 3.9)
    lamps(h, ((14, 9), (30, 11), (47, 17)))
    rooms.mess(s, 4)
    rooms.furnish(h, skip=("bar",))
    return h


def steeple(h, x, y, w, z0, tall, spire, mat=None, roof="shingle_grey", bell=True):
    """A bell tower from a roof: a box of boards, an open room with its bell and a point."""
    k, L = h.k, h.look
    g = k.ghost()
    trim = L["trim"]
    mat = mat or L["mat"]
    flat = L["kind"] == "flat"
    a = w / 2
    k.box(mat if flat else "sheath", x - a, y - a, z0, x + a, y + a, z0 + tall)
    if not flat:
        for i in range(4):
            f = k.to(x, y, 0, 90 * i)
            skin.lap(f, mat, -a, a, z0, z0 + tall, [], h.rng, -a, 0.03, None, L.get("old"))
            f.ghost().box(trim, -a - 0.4, -a - 0.45, z0, -a + 0.5, -a + 0.3, z0 + tall)
    z = z0 + tall
    g.box(trim, x - a - 0.7, y - a - 0.7, z, x + a + 0.7, y + a + 0.7, z + 0.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c, d = x + sx * (a - 0.5), y + sy * (a - 0.5)
            g.box(trim, c - 0.45, d - 0.45, z + 0.6, c + 0.45, d + 0.45, z + 7)
    for i in range(4):
        f = k.to(x, y, z + 0.6, 90 * i)
        railing(f, (-a + 1, -a + 0.5), (a - 1, -a + 0.5), 0, trim, h.rng, 2.6, False, 0.2)
        f.ghost().prism(trim, [(-a + 0.9, 6.4), (a - 0.9, 6.4), (a - 0.9, 4.6), (a * 0.5, 5.7), (0, 6.0), (-a * 0.5, 5.7), (-a + 0.9, 4.6)], "y", -a + 0.2, -a + 0.7)
    if bell:
        g.lathe("brass", x, y, [(0.0, z + 5.2), (0.5, z + 5.2), (0.8, z + 4.6), (1.0, z + 3.4), (1.5, z + 2.7), (1.4, z + 2.65), (0.0, z + 3.2)][::-1], 16)
        g.beam("stud_old", (x - a + 0.3, y, z + 6.75), (x + a - 0.3, y, z + 6.75), 0.5)
        g.rod("iron_old", (x, y, z + 5.1), (x, y, z + 6.7), 0.14, sides=6)
    z += 7
    g.box(trim, x - a - 0.8, y - a - 0.8, z, x + a + 0.8, y + a + 0.8, z + 0.5)
    e = a + 1.0
    rows = 9
    for i in range(4):
        f = k.to(x, y, z + 0.5, 90 * i).ghost()
        for j in range(rows):
            t, u = j / rows, (j + 1) / rows
            if h.broken > 0.3 and i == 1 and j in (4, 5):
                f.mesh("deck_wood", [(-e * (1 - t), -e * (1 - t) + 0.1, spire * t), (e * (1 - t), -e * (1 - t) + 0.1, spire * t), (e * (1 - u), -e * (1 - u) + 0.1, spire * u), (-e * (1 - u), -e * (1 - u) + 0.1, spire * u)], [(0, 1, 2, 3)])
                continue
            m = "snow" if h.snow and j < 7 and (i + j) % 5 else roof
            f.mesh(m, [(-e * (1 - t) - 0.05, -e * (1 - t) - 0.22, spire * t - 0.1), (e * (1 - t) + 0.05, -e * (1 - t) - 0.22, spire * t - 0.1), (e * (1 - u), -e * (1 - u), spire * u), (-e * (1 - u), -e * (1 - u), spire * u)], [(0, 1, 2, 3)])
    k.collide(x - a, y - a, z + 0.4, x + a, y + a, z + spire * 0.5)
    return z + 0.5 + spire


def cross(k, x, y, z, h=5, mat="trim_dark"):
    g = k.ghost()
    g.box(mat, x - 0.2, y - 0.2, z - 1, x + 0.2, y + 0.2, z + h)
    g.box(mat, x - h * 0.3, y - 0.18, z + h * 0.6, x + h * 0.3, y + 0.18, z + h * 0.6 + 0.4)


def chapel(k, style="white", seed=1, broken=0.35, snow=0, flip=False, hurt=0):
    """34 x 58, with its tower over the door."""
    L = look(style, shape="gable-y", rise=13)
    h = House(k, 34, 58, L, seed, high=14, broken=broken, snow=snow, flip=flip)
    masonry = L["kind"] == "flat"
    wall = "paper_white" if masonry else "paper_cream"
    h.room("nave", 0, 0, 34, 46, wall, "floor_old", "plank_wall", wains="cab_wood").room("study", 0, 46, 17, 58, wall, "floor_old").room("store", 17, 46, 34, 58, wall, "floor_old")
    h.door("x", 0, 17, "DoorHome3", w=10.4, both=True).door("x", 46, 5).door("x", 46, 29).door("y", 34, 52, "DoorRoom1")
    h.window("y", 0, (9, 20, 31, 42), w=3.6, h=8.4, sill=3.2).window("y", 34, (9, 20, 31, 42), w=3.6, h=8.4, sill=3.2).window("x", 58, (8, 26))
    if hurt & 2:
        h.open_sky(6, 26, 22, 42)
    if hurt & 1:
        h.tear("y", 34 if not flip else 0, 12, 24, 0, h.top - 1)
    h.build()
    steps(k, 17, -0.9, 0, 13, h.base, "slab_new", deep=1.6)
    steps(k, h.X(34.9), 52, 90 if not flip else -90, 6, h.base)
    top = steeple(h, 17, 5.4, 10, h.top + 4, 15, 15)
    cross(k, 17, 5.4, top)
    s = F.space(h, "nave")
    s.free.append((14.6, 0, 19.4, 40))
    n = 0
    for y in np.arange(9, 33, 4.4):
        for x in (8.2, 25.8):
            n += 1
            u = s.rng.random()
            if u < 0.16 or (hurt & 2 and 28 < y < 40 and x < 17):
                continue
            s.middle("PewFallen" if u > 0.86 else "Pew", x, y, 180 + (s.rng.uniform(-5, 5) if u > 0.4 else 0))
    s.free.append((5, 34, 29, 36))
    k.box("floor_dark", 7, 37.5, h.base, 27, 45.3, h.base + 0.7)
    s.z += 0.64
    s.middle("Altar", 17, 41.8, 0)
    s.z -= 0.64
    k.put("Pulpit", 24.6, 39.6, h.base + 0.7, 0)
    s.solid.append((7, 37.4, 27, 45.4))
    f = k.to(17, 45.35, h.base).ghost()
    f.box("oak_dark", -0.35, -0.3, 4.6, 0.35, 0, 12)
    f.box("oak_dark", -2.4, -0.3, 8.8, 2.4, 0, 9.5)
    k.put("Candles", 15.4, 41.6, h.base + 4.2)
    k.put("Candles", 18.8, 41.9, h.base + 4.2)
    for x, y in ((5, 38), (28.8, 40.8)):
        k.put("Lantern", x, y, h.base + 0.06)
    s.against("WoodenCrate", front=1)
    for i in range(3):  # Those who took shelter here
        s.low("Mattress")
    s.against("Bookcase", front=1.5)
    rooms.mess(s, 3)
    lamps(h, ((17, 14), (17, 28)))
    rooms.furnish(h, skip=("nave",))
    return h


def roller(k, x, y, w, high, down, mat="tin"):
    """A shutter that rolls up over a gate, left at some height."""
    g = k.to(x, y, 0).ghost()
    g.rod("galva_old", (-w / 2, 0.8, high + 0.5), (w / 2, 0.8, high + 0.5), 0.9, sides=12)
    n = int((high - down) / 0.75)
    for i in range(n):
        z = high - (i + 1) * 0.75
        g.box("galva_old", -w / 2 + 0.05, 0.05, z + 0.03, w / 2 - 0.05, 0.22, z + 0.72)
    if n:
        g.box("steel_dark", -w / 2 + 0.05, 0, high - n * 0.75 - 0.25, w / 2 - 0.05, 0.3, high - n * 0.75 + 0.03)
        k.to(x, y, 0).collide(-w / 2, 0, high - n * 0.75 - 0.25, w / 2, 0.3, high)
    for s in (-1, 1):
        g.box("steel_dark", s * w / 2 - 0.15, -0.05, 0, s * w / 2 + 0.15, 0.4, high)


def garage(k, name="REPAIR & TIRES", style="brick_old", seed=1, broken=0.4, snow=0, flip=False, car="Pickup0"):
    """62 x 38: two bays, a shop and an office; the pump is outside."""
    h = House(k, 62, 38, look(style, shape="flat", front=4.5), seed, high=14, base=0.35, broken=broken, snow=snow, flip=flip)
    h.casing = "trim_dark"
    h.room("bays", 0, 0, 38, 38, "brick_white", "slab", "ceiling_bad").room("shop", 38, 0, 62, 20, "paper_white", "floor_checks").room("shed", 38, 20, 52, 38, "brick_white", "slab").room("bath", 52, 20, 62, 38, "tile_wall_bad", "floor_bath")
    h.door("x", 0, 10, None, w=13, h=12).door("x", 0, 28, None, w=13, h=12).door("x", 0, 50, "DoorShop0").door("y", 38, 10).door("y", 38, 30).door("x", 20, 57, w=5).door("x", 38, 45, "DoorRoom2")
    h.window("x", 0, 43, w=6, h=6, sill=2.4, cols=2).window("x", 0, 57, w=6, h=6, sill=2.4).window("y", 62, 10).window("y", 62, 32, w=3, h=3, sill=6).window("y", 0, (12, 26), w=6, h=4, sill=5, cols=3).window("x", 38, 19, w=6, h=4, sill=5, cols=3)
    h.build()
    o = house.OUT[h.look["kind"]]
    roller(k, h.X(10), 0.55, 12.6, h.base + 12, h.base + 6.2)
    roller(k, h.X(28), 0.55, 12.6, h.base + 12, h.base + 10.5)
    board(k, name, h.X(19), -o - 0.05, h.top + 1.9, 30, 3.8, "red_paint", "sign_white", "BAHNSCHRIFT")
    board(k, "OFFICE", h.X(50), -o - 0.1, h.base + 11.6, 9, 1.8, "sign_white", "trim_dark", "BAHNSCHRIFT")
    s = F.space(h, "bays")
    for x in (10, 28):
        s.free.append((h.X(x) - 6, 0, h.X(x) + 6, 4))
    x = h.X(28)
    k.put(car, x, 17, h.base + 0.06, 180)
    s.solid.append((x - 5, 6.5, x + 5, 28))
    x = h.X(10)  # A pit with its grating at the other one
    k.ghost().box("steel_dark", x - 2.6, 9, h.base + 0.05, x + 2.6, 25, h.base + 0.09)
    parts.hatch(k.to(0, 0, h.base + 0.07), "road_paint", x - 3.8, 8, x - 2.7, 26, pitch=2.4, w=0.9)
    parts.hatch(k.to(0, 0, h.base + 0.07), "road_paint", x + 2.7, 8, x + 3.8, 26, pitch=2.4, w=0.9)
    rooms.row(s, ["Workbench", "WorkbenchHome", "PartsRack"], "N", 2)
    s.against("ToolCart", front=1.4)
    s.against("ToolCart", front=1.4)
    for _ in range(3):
        s.against("Tyres", front=0)
    s.against("Barrel", front=0)
    s.against("Locker", front=1.5)
    s.against("WoodenCrate", front=1.4)
    rooms.mess(s, 3)
    s = F.space(h, "shop")
    rooms.row(s, ["ShopShelf1"], front=2)
    s.middle("ShopCounter", h.X(54), 14, 0)
    s.against("VendingMachine", front=2)
    s.against("ColdCase", front=2)
    s.against("Safe", front=1.6)
    s.hang("Calendar")
    s.hang("WallClock", 7.6)
    rooms.mess(s, 2)
    rooms.furnish(h, skip=("bays", "shop"))
    return h


def pumps(k, seed=1, snow=0, sign="GAS"):
    """Two pumps under a small roof, 30 x 16, and the post of the prices. Its middle is at the origin."""
    g = k.ghost()
    k.box("kerb", -11, -2.6, -0.5, 11, 2.6, 0.55, 0.1)
    for x in (-5, 5):
        k.put("FuelPump", x, 0, 0.3, 0)
    for x in (-10, 10):
        k.box("white_paint", x - 0.5, -0.5, 0.5, x + 0.5, 0.5, 15.6)
    for x0, y0, x1, y1 in ((-16, -9, 16, -8.4), (-16, 8.4, 16, 9), (-16, -8.4, -15.4, 8.4), (15.4, -8.4, 16, 8.4)):
        g.box("red_paint", x0, y0, 15.4, x1, y1, 17.4)
    k.box("white_paint", -15.4, -8.4, 15.6, 15.4, 8.4, 16.0)
    g.box("tar", -15.4, -8.4, 16.0, 15.4, 8.4, 16.2)
    if snow:
        n = shapes.Noise(seed, (9, 0.6), (4, 0.4))
        shapes.heap(k, "snow", (-15.8, -8.8, 15.8, 8.8), lambda x, y: 0.75 + 0.3 * n(x + y + 60), 2.4, seed, 0.05, 16.6)
    f = k.to(20, -4)
    f.box("kerb", -1.4, -1.4, -0.5, 1.4, 1.4, 0.8)
    f.box("galva_old", -0.35, -0.35, 0.8, 0.35, 0.35, 20)
    q = f.to(0, -0.4, 0)
    board(q, sign, 0, 0, 17.6, 7, 4, "red_paint", "sign_white", "BAHNSCHRIFT")
    board(q, "NO FUEL", 0, 0, 13.4, 7, 2.2, "sign_white", "trim_dark", "BAHNSCHRIFT", broken=4)


def office(k, name="SHERIFF", style="brick", seed=1, broken=0.35, snow=0, flip=False, kind="sheriff"):
    """46 x 34: sheriff (two cells and an armoury), clinic, ranger or assay."""
    shape = {"sheriff": dict(shape="hip", rise=8), "clinic": dict(shape="gable-x", rise=8), "ranger": dict(shape="gable-x", rise=9), "assay": dict(shape="flat", front=5)}[kind]
    h = House(k, 46, 34, look(style, **shape), seed, broken=broken, snow=snow, flip=flip, high=11.5)
    wall = {"sheriff": "paper_cream", "clinic": "paper_white", "ranger": "plank_wall", "assay": "paper_mustard"}[kind]
    tile = {"sheriff": "floor_oak", "clinic": "floor_bath", "ranger": "floor_pine", "assay": "floor_old"}[kind]
    h.curtain = "curtain_a" if kind == "clinic" else None
    back = "brick_white" if kind == "sheriff" else wall
    h.room("front", 0, 0, 28, 17, wall, tile, wains="cab_green" if kind != "ranger" else None).room("study", 28, 0, 46, 17, wall, "floor_oak")
    h.room("back", 0, 17, 30, 34, back, "slab" if kind == "sheriff" else tile).room("bath", 30, 17, 38, 34, "tile_wall", "floor_bath").room("store", 38, 17, 46, 34, wall, "floor_old", kind="narrow")
    h.door("x", 0, 14, "DoorShop1").door("y", 28, 6).door("x", 17, 9).door("x", 17, 34, w=5).door("x", 17, 42, w=5).door("x", 34, 26, "DoorRoom2")
    h.window("x", 0, (5, 22), w=5).window("x", 0, 37, w=6, cols=3).window("y", 46, 8).window("y", 0, 8)
    h.window("y", 0, 26, w=3, h=2.6, sill=6.4).window("x", 34, (6, 16), w=3, h=2.6, sill=6.4).window("x", 34, 34, w=3, h=3, sill=5.4)
    h.build()
    f, y0 = porch(h, 0, 4, 24, gate=14, deep=7) if kind != "assay" else porch(h, 0, 0, 46, gate=14, deep=7, rail=False)
    steps(k, h.X(26), 34.9, 180, 6, h.base)
    o = house.OUT[h.look["kind"]]
    if kind == "assay":
        board(k, name, 23, -o - 0.05, h.top + 2.7, 30, 3.6)
    else:
        board(k, name, h.X(14), y0 - 0.02, h.base + 11.2, 15, 2.4, {"sheriff": "trim_dark", "clinic": "sign_white", "ranger": "trim_green"}[kind], "trim_green" if kind == "clinic" else "sign_white", hung=0.5)
    s = F.space(h, "front")
    if kind == "clinic":
        for _ in range(2):
            s.against("Bench", front=2) if "Bench" in F.PIECES else None
        s.middle("ShopCounter", h.X(20.5), 9, 90 if flip else -90)
        s.against("FilingCabinet", front=1.6)
        s.against("SofaOld0", front=2.4)
        s.hang("WallMedkit", 5)
    elif kind == "assay":
        s.against("OreBench", front=2)
        s.middle("ShopCounter", h.X(20.5), 9, 90 if flip else -90)
        s.against("Safe", front=1.6)
        s.against("Sacks", front=0)
    else:
        d = s.middle("OfficeDesk", h.X(21), 10, 90 if flip else -90)
        s.against("WeaponCabinet" if kind == "sheriff" else "Fireplace", front=2)
        s.against("FilingCabinet", front=1.6)
        s.against("SofaOld1", front=2.4)
        s.hang("Antlers", 7.6) if kind == "ranger" else s.hang("Picture0")
    s.against("Bookcase", front=1.5)
    s.hang("WallClock", 7.8)
    s.hang("Calendar")
    rooms.mess(s, 2)
    s = F.space(h, "back")
    if kind == "sheriff":  # Two cells at the wall of the end
        a, b = h.X(0.5, 14.5)
        g = k.ghost()
        z = h.base + 0.06
        edge = 14.5 if not flip else 46 - 14.5
        s.free.append((*((edge, 17) if not flip else (edge - 5, 17)), *((edge + 5, 34) if not flip else (edge, 34))))
        for i in range(int(16 / 0.8) + 1):
            y = 17.6 + i * 0.8
            if any(abs(y - c) < 1.9 for c in (20.8, 30.4)):
                continue
            g.rod("iron_old", (edge, y, z), (edge, y, z + 9.6), 0.09, sides=6)
        for zz in (0.1, 4.8, 9.5):
            for y0_, y1_ in ((17.5, 18.9), (22.7, 28.5), (32.3, 33.5)) if zz < 9 else ((17.5, 33.5),):
                g.box("iron_old", edge - 0.12, y0_, z + zz, edge + 0.12, y1_, z + zz + 0.25)
        k.collide(edge - 0.15, 22.7, z, edge + 0.15, 28.5, z + 9.6)
        g.box("iron_old", a, 25.4, z, b, 25.7, z + 0.25)
        for i in range(int(14 / 0.8)):
            g.rod("iron_old", (a + 0.4 + i * 0.8, 25.55, z), (a + 0.4 + i * 0.8, 25.55, z + 9.6), 0.09, sides=6)
        g.box("iron_old", a, 25.4, z + 9.5, b, 25.7, z + 9.75)
        k.collide(a, 25.4, z, b, 25.7, z + 9.7)
        for c, sw in ((18.9, 60), (28.5, 95)):  # Their gates, open
            q = g.to(edge, c, z, 90 - sw if not flip else 90 + sw)
            for i in range(5):
                q.rod("iron_old", (0.3 + i * 0.8, 0, 0.2), (0.3 + i * 0.8, 0, 9), 0.09, sides=6)
            for zz in (0.2, 4.6, 8.9):
                q.box("iron_old", 0, -0.12, zz, 3.7, 0.12, zz + 0.25)
        s.solid += [(a, 25.2, b, 25.9)]
        far = "W" if not flip else "E"
        for y in (21.6, 29.8):
            s.against("BedBare", far, front=0, near=y)
        s.against("ToiletHome", "N", front=0, near=h.X(11.5))
        s.against("ToiletHome", "S", front=0, near=h.X(12.5))
        s.against("Locker", front=1.4)
        s.against("WeaponCabinet", front=1.4)
        s.against("FilingCabinet", front=1.4)
    elif kind == "clinic":
        for _ in range(3):
            s.against("ExamBed", front=0.5)
        rooms.row(s, ["CabBase", "CabSink"])
        s.against("MedShelf", front=2)
        s.against("Locker", front=1.4)
        s.hang("WallMedkit", 5)
    elif kind == "ranger":
        rooms.kitchen(s)
        s.against("GunRackHome", front=0)
        s.against("BedSingle", front=0)
    else:
        s.against("OreBench", front=2)
        s.against("Vat", front=0)
        s.against("Vat", front=0)
        s.against("ShopShelf1", front=2)
        s.against("WoodenCrate", front=1.4)
        s.against("Sacks", front=0)
    rooms.mess(s, 2)
    s = F.space(h, "store")
    for n in ("PantryHome", "WoodenCrate", "Boxes1", "AmmoBox" if kind in ("sheriff", "ranger") else "Boxes0"):
        s.against(n, front=1.2)
    rooms.furnish(h, skip=("front", "back", "store"))
    k.put("Lantern", h.X(24), 8, h.base + 0.06)
    return h


def diner(k, name="ROSIE'S DINER", style="stucco", seed=1, broken=0.4, flip=False, snow=0):
    """64 x 32: a counter with its stools, booths by the windows and a kitchen."""
    h = House(k, 64, 32, look(style, shape="flat", front=3.6, trim="trim_red"), seed, high=12, base=1.0, broken=broken, snow=snow, flip=flip)
    h.casing = "trim_red"
    h.room("hall", 0, 0, 64, 20, "paper_white", "floor_checks", wains="cab_blue").room("kitchen", 0, 20, 34, 32, "tile_wall_bad", "floor_bath").room("bath", 34, 20, 46, 32, "tile_wall_green", "floor_bath").room("store", 46, 20, 64, 32, "paper_white", "floor_old")
    h.door("x", 0, 32, "DoorShop0", w=10.4, both=True).door("x", 20, 5).door("x", 20, 40, w=5).door("x", 20, 58).door("x", 32, 28, "DoorRoom2")
    h.window("x", 0, (7, 20, 44, 57), w=9.4, h=6.2, sill=3.0, cols=3).window("y", 0, 10, w=8, h=6.2, sill=3, cols=3).window("y", 64, 10, w=8, h=6.2, sill=3, cols=3).window("x", 32, (10, 40), w=3, h=3, sill=5.6)
    h.build()
    o = house.OUT[h.look["kind"]]
    steps(k, 32, -o - 0.1, 0, 13, h.base, "slab_new", deep=1.6)
    g = k.ghost()
    for x0, x1 in ((-o, 26), (38, 64 + o)):
        g.box("red_paint", x0, -o - 0.2, h.base + 0.9, x1, -o, h.base + 1.6)
        g.box("blue_paint", x0, -o - 0.16, h.base + 0.1, x1, -o, h.base + 0.7)
    k.box("white_paint", 18, -o - 6, h.top - 1.4, 46, -o, h.top - 0.8)  # A canopy over the door
    for x in (20, 44):
        k.box("galva", x - 0.25, -o - 5.6, 0, x + 0.25, -o - 5.1, h.top - 1.4)
    board(k, name, 32, -o - 5.9, h.top + 1.4, 27, 4.4, "red_paint", "sign_white", "SERIF", broken=2)
    g.box("steel_dark", 20, -o - 5.9, h.top - 0.8, 20.4, -o - 5.6, h.top + 1)
    g.box("steel_dark", 43.6, -o - 5.9, h.top - 0.8, 44, -o - 5.6, h.top + 1)
    s = F.space(h, "hall")
    s.free.append((26, 0, 38, 7))
    s.middle("BarCounter", h.X(25), 12.6, 0)
    for i in range(5):
        if s.rng.random() < 0.85:
            k.put("Stool", h.X(19.5 + i * 2.8), 9.9, s.z + 0.06)
    s.solid.append((h.X(18, 32)[0], 9, h.X(18, 32)[1], 11.4))
    for x in (6, 50, 58):
        s.against("Booth", "S", front=0, near=h.X(x))
    rooms.row(s, ["CabBase", "CabSink", "CabDrawers"], "N", 2)
    s.against("ColdCase", "N", front=2)
    s.against("Jukebox", front=2)
    s.against("VendingMachine", front=2)
    s.middle("RoundTable", h.X(46), 13.6) and rooms.chairs(s, h.X(46), 13.6, 4.4, 4.4)
    s.hang("WallClock", 8)
    s.hang("Picture0")
    lamps(h, ((14, 7), (32, 9), (50, 7)))
    rooms.mess(s, 4)
    s = F.space(h, "kitchen")
    rooms.row(s, ["StoveHome", "StoveHome", "CabSink", "CabBase"])
    s.against("FridgeOpen", front=0.5)
    s.against("PantryHome", front=1.6)
    s.against("ShopShelf1", front=1.6)
    rooms.mess(s)
    rooms.furnish(h, skip=("hall", "kitchen"))
    return h


def school(k, style="yellow", seed=1, broken=0.4, snow=0, flip=False, hurt=2):
    """38 x 56: one big room, with its bell."""
    h = House(k, 38, 56, look(style, shape="gable-y", rise=12), seed, high=13, broken=broken, snow=snow, flip=flip)
    h.room("entry", 0, 0, 38, 11, "paper_green", "floor_old", kind="none").room("class", 0, 11, 38, 44, "paper_cream", "floor_old", wains="cab_green").room("study", 0, 44, 20, 56, "paper_white", "floor_old").room("store", 20, 44, 38, 56, "paper_white", "floor_old")
    h.door("x", 0, 19, "DoorHome1", w=10.4, both=True).door("x", 11, 19, w=10.4, both=True).door("x", 44, 6).door("x", 44, 32).door("y", 38, 50, "DoorRoom1")
    h.window("y", 0, (18, 27, 36), w=5, h=7, cols=3).window("y", 38, (18, 27, 36), w=5, h=7, cols=3).window("x", 0, (7, 31)).window("x", 56, (10, 29))
    if hurt & 2:
        h.open_sky(4, 14, 18, 27)
    h.build()
    steps(k, 19, -0.9, 0, 13, h.base, deep=1.5)
    steps(k, h.X(38.9), 50, 90 if not flip else -90, 6, h.base)
    steeple(h, 19, 5.5, 8, h.top + 5.5, 7, 8, roof=h.look["roof"][1])
    board(k, "SCHOOLHOUSE", 19, -0.95, h.top - 1.2, 18, 2.2)
    s = F.space(h, "entry")
    for _ in range(4):
        s.against("Locker", front=1.4)
    s.against("CoatRack", front=0)
    s.hang("Picture0")
    rooms.mess(s, 2)
    s = F.space(h, "class")
    s.free.append((17, 11, 21, 44))
    s.against("Blackboard", "N", front=0, near=19)
    s.middle("TeacherDesk", 12.5, 39.4, 0) or s.middle("TeacherDesk", 25.5, 39.4, 0)
    for y in (17.5, 23, 28.5, 34):
        for x in (6.4, 12.6, 25.4, 31.6):
            if s.rng.random() < 0.84:
                s.middle("SchoolDesk", x + s.rng.uniform(-0.4, 0.4), y, 180 + s.rng.uniform(-10, 10))
    s.against("BookcaseLow", front=1.2)
    s.against("Bookcase", front=1.4)
    s.against("Woodstove", front=1.4)
    s.hang("WallClock", 9)
    rooms.mess(s, 4)
    lamps(h, ((19, 20), (19, 34)))
    rooms.furnish(h, skip=("entry", "class"))
    return h


def barn(k, style="barn", seed=1, broken=0.35, snow=0, flip=False, hurt=2):
    """48 x 64, open to its roof: stalls, hay and a loft that one climbs to."""
    h = House(k, 48, 64, look(style, shape="gable-y", rise=17, over=2.2), seed, high=17, base=0.35, broken=broken, snow=snow, flip=flip)
    h.casing = "stud_old"
    h.room("barn", 0, 0, 48, 64, None, None, None, kind="none")
    h.rooms.pop()
    h.door("x", 0, 24, "DoorBarn", w=14.4, h=11.4, both=True).door("x", 64, 24, "DoorBarn", w=14.4, h=11.4, both=True).door("y", 48, 50, "DoorRoom2")
    h.window("y", 0, (12, 32, 52), w=4, h=4, sill=6).window("y", 48, (12, 32), w=4, h=4, sill=6)
    if hurt & 2:
        h.open_sky(29, 34, 45, 52)
    h.build()
    g = k.ghost()
    parts.plate(k, "dirt", 0, 0, 48, 64, 0.0, h.base + 0.02)
    loft = 11.6
    for y in np.arange(8, 60, 9.6):  # Its frame
        for x in (13, 35):
            k.box("stud_old", x - 0.5, y - 0.5, 0, x + 0.5, y + 0.5, h.top + 8.2)
            g.beam("stud_old", (x, y, h.top - 4), (x + (4 if x < 24 else -4), y, h.top), 0.6)
        g.box("stud_old", 0, y - 0.4, h.top - 0.8, 48, y + 0.4, h.top)
        g.box("stud_old", 13, y - 0.35, h.top + 7.6, 35, y + 0.35, h.top + 8.3)
    # Two lofts at the sides; the west one can be climbed to.
    for side in (0, 1):
        x0, x1 = ((0.3, 13), (35, 47.7))[side]
        y1 = 60 if side == 0 else 33
        parts.plate(k, "deck_wood", x0, 6, x1, y1, loft - 0.4, loft, [])
        for y in np.arange(8, y1, 9.6):
            g.box("stud_old", x0, y - 0.4, loft - 1.4, x1, y + 0.4, loft - 0.4)
        e = 13 if side == 0 else 35
        gate = 29 if side == 0 else 12
        railing(k, (e, 6), (e, gate - 1.6), loft, "stud_old", h.rng, 3.2, True, 0.25)
        railing(k, (e, gate + 1.6), (e, y1), loft, "stud_old", h.rng, 3.2, True, 0.25)
        parts.ladder(k, e + (1.0 if side == 0 else -1.0), gate, h.base, loft, 90 if side == 0 else -90, mat="stud_old")
    s = F.Space(k, (0, 0, 48, 64), h.base + 0.02, 11, [("S", 24, 14), ("N", 24, 14), ("E", 50, 6)], [], seed)
    s.house = h
    s.free += [(17, 0, 31, 64), (12, 25, 17, 33), (31, 8, 36, 16)]
    for y in np.arange(8, 60, 9.6):
        for x in (13, 35):
            s.solid.append((x - 0.5, y - 0.5, x + 0.5, y + 0.5))
    for i, y in enumerate((8, 17.6, 36.8, 46.4, 56)):  # Stalls at the west
        for z in (0.6, 2.4, 4.2):
            g.box("lap_grey", 0.4, y - 0.12, h.base + z, 12.5, y + 0.12, h.base + z + 1.3)
        k.collide(0.4, y - 0.15, 0, 12.5, y + 0.15, h.base + 5.5)
        s.solid.append((0.4, y - 0.3, 12.5, y + 0.3))
    for y in (12.8, 41.6, 51.2):
        s.against("Trough", "W", front=0, near=y) or s.middle("Trough", 3, y, 90)
        k.ghost().box("straw", 1, y - 4.4, h.base + 0.02, 12, y + 4.4, h.base + 0.16)
    s.middle("HayBales", 41, 21, 90, by=0) or s.against("HayBales", "E", front=0)
    s.middle("HayRound", 41, 28.6, 0)
    s.against("HayRound", "E", front=0, near=59)
    s.against("WorkbenchHome", "E", front=2, near=40)
    for n in ("MilkCans", "Sacks", "WoodenCrate", "ToolCart", "Barrels", "Barrel", "WoodenCrate", "HayBale", "MilitaryCrate"):
        s.against(n, "EW", front=1.2)
    up = F.Space(k, (0, 6, 13.4, 60), loft, 8, [("E", 29, 3)], [], seed + 5)
    for y in (12, 22, 44, 54):
        up.middle("HayBales" if y in (12, 54) else "HayBale", 5, y, 90)
    up.against("WoodenCrate", "W", front=1)
    up.middle("MilitaryCrate", 6, 37, 90)
    k.put("Mattress", 5, 32, loft, 90)  # Somebody slept up here.
    k.put("Lantern", 8.6, 33, loft)
    for i in (0, 1):  # A door for the hay over the gate, and its beam
        y, f = (-0.75, 0) if i == 0 else (64.75, 180)
        q = k.to(24, y, h.top, f).ghost()
        q.box("lap_barn", -3, -0.3, 1.2, 3, 0, 8)
        q.beam("trim_white", (-2.8, -0.38, 1.5), (2.8, -0.38, 7.7), 0.12, 0.6)
        for a, b, c, d in ((-3.4, 0.8, 3.4, 1.4), (-3.4, 7.8, 3.4, 8.4), (-3.4, 1.2, -2.8, 8), (2.8, 1.2, 3.4, 8)):
            q.box("trim_white", a, -0.45, b, c, 0, d)
        q.beam("stud_old", (0, 1, 13), (0, -5, 13), 0.7)
    return h


def sawmill(k, seed=1, snow=1):
    """72 x 36, a roof on posts open to the south: logs come in from the west, boards go out by the east."""
    rng = np.random.default_rng(seed)
    g = k.ghost()
    w, d, high = 72, 36, 15
    k.box("slab", -1, -1, -0.8, w + 1, d + 1, 0.3)
    for x in np.linspace(1, w - 1, 7):
        for y, z in ((1, high + 7), (d - 1, high)):
            k.box("stud_old", x - 0.6, y - 0.6, 0.3, x + 0.6, y + 0.6, z)
            for s in (-1, 1):
                if 1 < x + s * 4 < w - 1:
                    g.beam("stud_old", (x, y, z - 4), (x + s * 4, y, z - 0.4), 0.5)
        g.beam("stud_old", (x, 1, high + 6.6), (x, d - 1, high - 0.4), 0.6, 1.0)
    for y, z in ((1, high + 7), (d - 1, high)):
        g.box("stud_old", 0, y - 0.5, z - 0.2, w, y + 0.5, z + 0.8)
    t, long = skin.slope_frame(k.to(w, d, 0, 180), -2, -2, high + 0.6, 7.8, d + 4)
    skin.slope(t, 0, w + 4, 0, long, rng, "sheet", "tin_rust", holes=skin.torn(seed, 12, 14, 26, 26), bare=(), miss=0.06, snow=snow * 0.8, rafters=6)
    back = k.to(w, d, 0, 180)
    skin.batten(back, "lap_grey", 0, w, 0.3, high, [(30, 44, 0.3, 11)], rng, 0, 0.08)
    back.wall("sheath", (0, 0.25), (w, 0.25), 0.3, high, 0.4, [(30, 44, 0.3, 11)])
    # The saw: a bed with rails, its carriage with a log, the blade
    k.box("stud_old", 14, 13, 0.3, 58, 14, 2.6)
    k.box("stud_old", 14, 18, 0.3, 58, 19, 2.6)
    for y in (13.5, 18.5):
        g.box("rusty", 14, y - 0.15, 2.6, 58, y + 0.15, 2.9)
    for x in range(16, 58, 5):
        g.box("stud_old", x, 13, 1.4, x + 0.6, 19, 2.2)
    k.box("rusty", 19, 12.8, 2.9, 32, 19.2, 3.6)
    g.rod("log", (17, 16.6, 5.0), (33, 16.6, 5.0), 1.5, sides=12)
    g.rod("log_end", (16.95, 16.6, 5.0), (17, 16.6, 5.0), 1.5, sides=12)
    k.collide(17, 15.2, 3.6, 33, 18, 6.4)
    g.rod("galva_old", (36, 14.93, 5), (36, 15.03, 5), 3.3, sides=40)
    for i in range(36):
        a, b = 2 * math.pi * i / 36, 2 * math.pi * (i + 0.8) / 36
        q = [(36 + math.cos(a) * 3.2, 14.98, 5 + math.sin(a) * 3.2), (36 + math.cos(b) * 3.2, 14.98, 5 + math.sin(b) * 3.2), (36 + math.cos(b) * 3.7, 14.98, 5 + math.sin(b) * 3.7)]
        g.mesh("galva_old", q, [(0, 1, 2), (2, 1, 0)])
    k.box("green_paint", 34.5, 8.5, 0.3, 37.5, 12.6, 5.2, 0.1)
    g.rod("steel_dark", (36, 12.6, 5), (36, 15.4, 5), 0.35, sides=10)
    g.rod("steel_dark", (36, 8.0, 3.2), (36, 8.5, 3.2), 1.4, sides=16)
    for x in (44, 54):
        g.box("stud_old", x - 0.3, 15.8, 0.3, x + 0.3, 17.8, 3.02)
    for i, z in enumerate((3.0, 3.5, 4.0)):
        g.box("pine", 42, 15.6 + i * 0.1, z, 56, 18.0, z + 0.42)
    for x, y, n in ((63, 8, 6), (63, 24, 4), (52, 28, 5)):  # Boards in piles
        for i in range(n):
            for j in range(4):
                g.to(x, y, 0.3 + i * 1.0, 0).box("pine", -7, -3.6 + j * 1.85 + rng.uniform(-0.1, 0.1), 0.3, 7, -1.85 + j * 1.85, 0.92)
            for a in (-5, 0, 5):
                g.box("stud_old", x + a - 0.2, y - 3.7, 0.2 + i, x + a + 0.2, y + 3.8, 0.65 + i)
        k.collide(x - 7, y - 3.7, 0.3, x + 7, y + 3.8, 0.3 + n)
    logpile(k.to(7, 27, 0.3, 90), rng, 4, 12)
    shapes.heap(k, "straw", (30, 20.5, 42, 29), lambda x, y: max(0, 2.6 * (1 - ((x - 36) / 6) ** 2 - ((y - 24.7) / 4.2) ** 2)), 1.6, seed, 0.15, 0.3)
    s = F.Space(k, (0, 0, w, d), 0.3, high, [("N", 35, 14)], [], seed)
    s.solid += [(12, 8, 60, 20), (55, 3, 71, 13), (55, 19, 71, 33), (44, 23, 60, 33), (0, 19, 14, 35), (29, 20, 43, 29)]
    for n in ("Workbench", "ToolCart", "WoodenCrate", "Locker", "Barrel", "WoodenCrate"):
        s.against(n, "N", front=1.5)


def logpile(k, rng, rows=3, long=16, n=5, mat="log", snow=0):
    """Trunks between two posts, along x."""
    g = k.ghost()
    r = 1.05
    for j in range(rows):
        for i in range(n - j):
            y = (i - (n - j - 1) / 2) * 1.86 * r
            a = rng.uniform(-0.8, 0.8)
            z = r * 0.95 + j * r * 1.58
            g.rod(mat, (-long / 2 + a, y, z), (long / 2 + a, y, z), r * rng.uniform(0.9, 1), r * rng.uniform(0.82, 0.95), 10, caps=False)
            for x, d in ((-long / 2 + a, 0.02), (long / 2 + a, 0.02)):
                g.rod("log_end", (x - d, y, z), (x + d, y, z), r * 0.93, sides=10)
    k.collide(-long / 2, -n * r, 0, long / 2, n * r, r * 2)
    if rows > 1:
        k.collide(-long / 2, -(n - 1.5) * r, r * 2, long / 2, (n - 1.5) * r, rows * r * 1.58 + 0.5)
    if snow:
        g.box("snow", -long / 2, -(n - rows + 1) * r, rows * r * 1.58 + 0.15, long / 2, (n - rows + 1) * r, rows * r * 1.58 + 0.8, 0.3)


def bunkhouse(k, name="BUNKHOUSE", style="block", seed=1, broken=0.4, snow=0, flip=False, hurt=1):
    """64 x 30: two rooms of beds, a kitchen, showers."""
    h = House(k, 64, 30, look(style, rise=6), seed, high=11, base=0.9, broken=broken, snow=snow, flip=flip)
    h.casing = "trim_dark"
    h.room("bunks", 0, 0, 24, 30, "paper_white", "slab", "ceiling_bad").room("kitchen", 24, 0, 42, 18, "paper_mustard", "floor_checks").room("bath", 24, 18, 42, 30, "tile_wall_bad", "floor_bath").room("bunks2", 42, 0, 64, 30, "paper_white", "slab", "ceiling_bad", kind="bunks")
    h.door("x", 0, 33, "DoorRoom1").door("y", 24, 9).door("y", 42, 9).door("x", 18, 33, w=5).door("x", 0, 6, "DoorRoom1").door("x", 30, 52, "DoorRoom2")
    h.window("x", 0, (16, 26.5, 39.5, 48, 58)).window("x", 30, (6, 16), h=3.6, sill=4.8).window("y", 0, 15).window("y", 64, 15).window("x", 30, 33, w=3, h=3, sill=5.4)
    if hurt & 1:
        h.tear("y", 0, 18, 29, 0, h.top - 1)
    h.build()
    porch(h, 0, 0, 64, gate=33, deep=7, rail=False, mat="slab_new")
    steps(k, h.X(52), 30.8, 180, 6, h.base, "slab_new")
    board(k, name, h.X(33), -8.0, h.base + 11.0, 16, 2.2, hung=0.6)
    rooms.furnish(h)
    return h


# ------------------------------------------------------------------------------- What stands between them


def silo(k, r=8, high=38, seed=1, mat="galva_old"):
    g = k.ghost()
    k.box("footing", -r - 1, -r - 1, -0.8, r + 1, r + 1, 0.4)
    for i in range(int(high / 3)):
        z = 0.4 + i * 3
        g.lathe(mat, 0, 0, [(r, z), (r, z + 2.7), (r + 0.18, z + 2.8), (r, z + 3)], 28)
    top = 0.4 + int(high / 3) * 3
    g.lathe("tin_rust", 0, 0, [(r + 0.6, top - 0.2), (r * 0.72, top + 4), (1.6, top + 6.6), (0, top + 6.8)], 28)
    g.drum("galva", 0, 0, top + 6.4, 1.8, 1.3, 14, 1.2)
    for i in range(8):
        q = k.to(0, 0, 0, 45 * i)
        q.collide(-r * 0.42, -r, 0, r * 0.42, -r + 1.2, top)
    parts.ladder(k, 0, -r - 0.9, 0.4, top, 0, cage=True, mat="rusty")
    g.box("steel_dark", -1.5, -r - 0.2, 1.2, 1.5, -r + 0.2, 4.4)
    y0 = -r - 4.4  # A landing beside the end of the ladder: from there one sees far
    parts.plate(k, "deck_wood", 1.3, y0, 6.6, -r + 2.6, top - 0.35, top)
    for a, b in (((1.5, y0 + 0.2), (6.4, y0 + 0.2)), ((6.4, y0 + 0.2), (6.4, -r + 2.4))):
        railing(k, a, b, top, "rusty")
    for x in (1.6, 6.2):
        g.beam("rusty", (x, y0 + 0.3, top - 0.3), (x, -r + 1.6, top - 4.6), 0.3)
        g.box("rusty", x - 0.12, y0 + 0.1, top, x + 0.12, y0 + 0.34, top + 3.4)
    k.put("AmmoBox", 5.2, y0 + 1.6, top, 15, 1, "loot")
    k.mark("Container", 5.2, y0 + 1.6, top, 15, prop="AmmoBox")


def windmill(k, seed=1, high=36, broken=True):
    """The one that takes water from a well: a tower of iron and its wheel."""
    g = k.ghost()
    for s in range(4):
        a = math.radians(45 + 90 * s)
        b = a + math.pi / 2
        at = lambda t, z: (math.cos(t) * (6.6 - 5.6 * z / high), math.sin(t) * (6.6 - 5.6 * z / high), z)
        g.beam("rusty", at(a, 0), at(a, high), 0.4)
        k.box("footing", at(a, 0)[0] - 0.8, at(a, 0)[1] - 0.8, -0.8, at(a, 0)[0] + 0.8, at(a, 0)[1] + 0.8, 0.4)
        for z0, z1 in ((0.5, 10), (10, 19), (19, 27), (27, high - 1)):
            g.beam("rusty", at(a, z1), at(b, z1), 0.25)
            g.beam("rusty", at(a, z0), at(b, z1), 0.14)
            g.beam("rusty", at(b, z0), at(a, z1), 0.14)
    g.box("deck_wood", -2, -2, high - 0.3, 2, 2, high)
    q = g.to(0, 0, high + 2.4, 25)
    q.rod("rusty_dark", (0, -2.4, 0), (0, 2, 0), 0.4, sides=10)
    rng = np.random.default_rng(seed)
    n = 18
    for i in range(n):
        if broken and i in (3, 4, 11):
            continue
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        u = (-s, c)
        p = lambda r, w, dy: (c * r + u[0] * w, -2.2 + dy, s * r + u[1] * w)
        t = rng.uniform(-0.15, 0.15)
        pts = [p(2, -0.35, -0.2), p(2, 0.35, 0.2), p(6.4, 0.95, 0.4 + t), p(6.4, -0.95, -0.4 + t)]
        q.mesh("galva_old", pts, [(0, 1, 2, 3), (3, 2, 1, 0)])
        q.beam("rusty", (0, -2.2, 0), p(6, 0, 0.05), 0.1)
    for r in (2.6, 5.4):
        q.ghost().pipe("rusty", [(math.cos(2 * math.pi * i / 24) * r, -2.15, math.sin(2 * math.pi * i / 24) * r) for i in range(25)], 0.07, 4)
    q.beam("rusty", (0, 1.5, 0), (0, 7.5, 0.3), 0.18)
    q.prism("galva_old", [(6, -1.4), (10, -2.4), (10, 2.8), (6, 1.8)], "x", -0.05, 0.05)
    g.rod("rusty", (0, 0, 0), (0, 0, high), 0.16, sides=6)
    k.collide(-1, -1, 0, 1, 1, high)
    k.put("Trough", 0, -9, 0, 0)
    g.lathe("galva_old", 9.5, 4, [(4, -0.3), (4, 2.8), (3.8, 2.8), (3.8, 0.3), (0, 0.3)], 20)
    g.lathe("water_pond", 9.5, 4, [(3.8, 2.0), (0, 2.0)], 20)
    k.collide(6.4, 0.9, 0, 12.6, 7.1, 2.8)


def tank(k, seed=1, high=26, r=7, mat="stud_old", snow=0):
    """A wooden water tank on legs, with a hole."""
    g = k.ghost()
    for x in (-1, 1):
        for y in (-1, 1):
            k.box("footing", x * 6 - 1, y * 6 - 1, -0.8, x * 6 + 1, y * 6 + 1, 0.5)
            g.beam("stud_old", (x * 6, y * 6, 0.4), (x * 4.6, y * 4.6, high), 0.9)
            k.collide(x * 5.6 - 0.6, y * 5.6 - 0.6, 0, x * 5.6 + 0.6, y * 5.6 + 0.6, high * 0.5)
    for i in range(4):
        q = g.to(0, 0, 0, 90 * i)
        for z0, z1 in ((1, high * 0.5), (high * 0.5, high - 0.5)):
            a, b = 6 - 1.4 * z0 / high, 6 - 1.4 * z1 / high
            q.beam("stud_old", (-a, -a, z0), (b, -b, z1), 0.35)
            q.beam("stud_old", (a, -a, z0), (-b, -b, z1), 0.35)
            q.beam("stud_old", (-b, -b, z1), (b, -b, z1), 0.5)
    k.box("deck_wood", -r - 1, -r - 1, high, r + 1, r + 1, high + 0.6)
    z = high + 0.6
    n = 26
    for i in range(n):
        if i in (5, 6):
            continue
        a, b = 2 * math.pi * i / n + 0.01, 2 * math.pi * (i + 1) / n - 0.01
        g.hexa(mat, [(math.cos(a) * r, math.sin(a) * r, z), (math.cos(b) * r, math.sin(b) * r, z), (math.cos(b) * (r - 0.4), math.sin(b) * (r - 0.4), z), (math.cos(a) * (r - 0.4), math.sin(a) * (r - 0.4), z)],
               [(math.cos(a) * r * 0.96, math.sin(a) * r * 0.96, z + 11), (math.cos(b) * r * 0.96, math.sin(b) * r * 0.96, z + 11), (math.cos(b) * (r * 0.96 - 0.4), math.sin(b) * (r * 0.96 - 0.4), z + 11), (math.cos(a) * (r * 0.96 - 0.4), math.sin(a) * (r * 0.96 - 0.4), z + 11.45)])
    for zz in (0.8, 3.6, 6.4, 9.4):
        q = r * (1 - 0.04 * zz / 11) + 0.05
        g.rod("rusty_dark", (0, 0, z + zz), (0, 0, z + zz + 0.3), q, sides=26, caps=False)
    g.lathe("snow" if snow else "tin_rust", 0, 0, [(r + 0.8, z + 10.8), (0, z + 14.6)], 26)
    g.lathe("deck_wood", 0, 0, [(0, z + 14.3), (r + 0.7, z + 10.7)], 26)
    k.collide(-r * 0.8, -r * 0.8, z, r * 0.8, r * 0.8, z + 12)
    parts.ladder(k, 0, -r - 1.3, 0, z, 0, mat="stud_old")
    g.pipe("rusty", [(2, 0, high), (2, 0, 1.2), (2, -5, 1.2), (2, -5, 0)], 0.35, 8)


def fence(k, path, rng, kind="rail", gone=0.12, snow=0):
    """Wooden fence by its corners: rail (three rails), picket (white) or wire."""
    g = k.ghost()
    for a, b in zip(path, path[1:]):
        a, b = np.array(a, float), np.array(b, float)
        long = float(np.hypot(*(b - a)))
        f = k.to(a[0], a[1], 0, math.degrees(math.atan2(*(b - a)[::-1])))
        q = f.ghost()
        n = max(1, round(long / (8 if kind != "picket" else 7)))
        for i in range(n):
            x0, x1 = long * i / n, long * (i + 1) / n
            whole = rng.random() > gone
            m = "trim_white" if kind == "picket" else "stud_old"
            q.box(m, x0 - 0.25, -0.25, -0.8, x0 + 0.25, 0.25, 4.6 if kind != "picket" else 3.6)
            if kind == "rail":
                for z in (1.2, 2.5, 3.8):
                    if whole or rng.random() < 0.4:
                        q.beam(m, (x0, -0.3, z), (x1, -0.3, z), 0.16, 0.5)
                    else:
                        q.beam(m, (x0, -0.3, z), (x0 + (x1 - x0) * rng.uniform(0.5, 0.9), -0.4, 0.12), 0.16, 0.5)
            elif kind == "picket":
                for z in (0.9, 2.5):
                    q.box(m, x0, -0.1, z, x1, 0.1, z + 0.35)
                for j in range(int((x1 - x0) / 0.9)):
                    if rng.random() < (0.07 if whole else 0.6):
                        continue
                    x = x0 + 0.45 + j * 0.9
                    q.prism(m, [(x - 0.28, 0.25), (x + 0.28, 0.25), (x + 0.28, 3.4), (x, 3.8), (x - 0.28, 3.4)], "y", -0.2, -0.08)
            else:
                for z in (1.3, 2.6, 3.9):
                    q.rod("rusty_dark", (x0, 0, z), (x1, 0, z + rng.uniform(-0.1, 0.1)), 0.04, sides=4, caps=False)
            if whole or kind == "wire":
                f.collide(x0, -0.3, 0, x1, 0.2, 4)
        q.box("trim_white" if kind == "picket" else "stud_old", long - 0.25, -0.25, -0.8, long + 0.25, 0.25, 4.6 if kind != "picket" else 3.6)


def pole(k, high=34, arms=1, lean=0):
    """A power pole; its wires are made by `wires`."""
    g = k.ghost()
    g.rod("bark_dead", (0, 0, -1), (lean, 0, high), 0.6, 0.42, 9)
    k.collide(-0.5, -0.5, 0, 0.5, 0.5, high)
    for i in range(arms):
        z = high - 2 - 3.4 * i
        g.box("stud_old", lean - 0.2, -4, z, lean + 0.2, 4, z + 0.6)
        for y in (-3.6, -1.3, 1.3, 3.6):
            g.rod("ceramic", (lean, y, z + 0.6), (lean, y, z + 1.2), 0.18, sides=7)
    g.beam("stud_old", (lean + 0.25, 0, high - 5), (lean + 0.25, 2.8, high - 1.9), 0.2)


def wires(k, a, b, ys=(-3.6, -1.3, 1.3, 3.6), high=33.2, sag=3.2, only=None):
    g = k.ghost()
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.hypot(*(b - a))
    n = np.array([-d[1], d[0]])
    for i, y in enumerate(ys):
        if only and i not in only:
            continue
        pts = []
        for j in range(9):
            t = j / 8
            p = a + (b - a) * t + n * y
            pts.append((p[0], p[1], high - sag * 4 * t * (1 - t)))
        g.pipe("rubber", pts, 0.07, 4)


def mailbox(k, seed=1):
    g = k.ghost()
    g.box("stud_old", -0.2, -0.2, -0.6, 0.2, 0.2, 3.4)
    g.prism(("red_paint", "blue_paint", "white_paint", "green_paint")[seed % 4], [(-0.55, 3.4), (0.55, 3.4), (0.55, 4.1), (0.38, 4.5), (0, 4.65), (-0.38, 4.5), (-0.55, 4.1)], "y", -1.1, 1.0)
    g.box("red_paint", 0.56, 0.2, 3.8, 0.64, 0.35, 5.1)
    k.collide(-0.5, -1, 0, 0.5, 1, 4.6)


def outhouse(k, seed=1, snow=0):
    h = House(k, 6.4, 6.4, look("shed", shape="shed", rise=1.6, over=0.8), seed, high=9, base=0.5, broken=0.2, snow=snow)
    h.casing = "trim_dark"
    h.room("out", 0, 0, 6.4, 6.4, "plank_wall", "floor_old", None, kind="none")
    h.door("x", 0, 3.2, "DoorRoom2", swing=-70, w=4.6, h=8.2)
    h.build()
    k.box("deck_wood", 0.5, 3.9, h.base, 5.9, 5.9, h.base + 1.7)
    k.ghost().drum("trim_dark", 3.2, 4.9, h.base + 1.7, 0.6, 0.02, 12)
    return h


def well(k, snow=0):
    g = k.ghost()
    g.lathe("stone", 0, 0, [(3, -0.6), (3, 2.8), (2.1, 2.8), (2.1, -0.5)], 18)
    g.lathe("water_pond", 0, 0, [(2.1, 0.2), (0, 0.2)], 18)
    k.collide(-2.7, -2.7, 0, 2.7, 2.7, 2.8)
    for s in (-1, 1):
        g.box("stud_old", s * 2.6 - 0.25, -0.25, 2, s * 2.6 + 0.25, 0.25, 10)
    g.rod("stud_old", (-2.6, 0, 6.4), (2.6, 0, 6.4), 0.4, sides=8)
    g.rod("wood_light", (0.3, 0, 3.4), (0.3, 0, 6.2), 0.06, sides=5)
    g.drum("galva_old", 0.3, 0, 2.3, 0.6, 1.1, 10, 0.75)
    for s in (0, 1):
        t, l = skin.slope_frame(k.to(0, 0, 0, 180 * s), -3.6, -3, 8.2, 2.2, 3)
        skin.slope(t, 0, 7.2, -0.3, l, np.random.default_rng(3 + s), "shake", "shake", snow=snow, rafters=3)


def stall(k, seed=1, cloth="tarp_blue", goods=True):
    """A market stall, 12 x 7: its counter to the south."""
    rng = np.random.default_rng(seed)
    g = k.ghost()
    for x in (-5.6, 5.6):
        for y, z in ((-3.2, 9), (3.2, 7.6)):
            k.box("stud_old", x - 0.2, y - 0.2, -0.5, x + 0.2, y + 0.2, z)
    n, m = 8, 4
    pts, faces = [], []
    for j in range(m + 1):
        for i in range(n + 1):
            x, y = -6.4 + 12.8 * i / n, -4.2 + 8 * j / m
            pts.append((x, y, 9.3 - 1.6 * j / m - 0.5 * math.sin(math.pi * i / n) * math.sin(math.pi * j / m) + rng.uniform(-0.08, 0.08)))
    for j in range(m):
        for i in range(n):
            if (i, j) in ((5, 2), (6, 2)) and seed % 2:
                continue
            q = (j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)
            faces += [q, q[::-1]]
    g.mesh(cloth, pts, faces)
    k.box("deck_wood", -5.4, -3.0, 2.9, 5.4, -0.6, 3.2)
    for x in (-5.2, 4.9):
        g.box("stud_old", x, -2.9, 0, x + 0.3, -0.7, 2.9)
    g.box("deck_wood", -5.4, -3.0, 0.4, 5.4, -2.85, 2.9)
    for i in range(4):
        x = -4 + i * 2.6
        g.box("wood_light", x - 1.1, -2.6, 3.2, x + 1.1, -1.0, 3.9)
        for _ in range(5):
            if goods and rng.random() < 0.75:
                g.ball(("cloth_mustard", "cloth_green", "cloth_red", "cloth_brown")[i], x + rng.uniform(-0.8, 0.8), rng.uniform(-2.3, -1.3), 3.95, 0.36, 7, 5)
    k.put("WoodenCrate", 3.4, 1.6, 0, rng.uniform(-20, 20), tag="loot")
    k.mark("Container", 3.4, 1.6, 0, 0, prop="WoodenCrate")
    k.put("Sacks", -2.6, 1.6, 0, rng.uniform(-10, 10))


def tractor(k, mat="green_paint", flat=True):
    """An old tractor that looks to +x."""
    g = k.ghost()
    for s in (-1, 1):
        g.rod("rubber", (-3, s * 2.4, 3.1), (-3, s * 3.9, 3.1), 3.1, sides=22)
        g.rod("yellow_paint", (-3, s * 3.85, 3.1), (-3, s * 3.98, 3.1), 1.7, sides=18)
        for i in range(16):
            a = 2 * math.pi * i / 16
            g.beam("rubber", (-3 + math.cos(a) * 3.1, s * 2.4, 3.1 + math.sin(a) * 3.1), (-3 + math.cos(a + 0.2) * 3.1, s * 3.9, 3.1 + math.sin(a + 0.2) * 3.1), 0.35)
        z = 1.35 if flat and s > 0 else 1.6
        g.rod("rubber", (4.6, s * 1.9, z), (4.6, s * 2.8, z), 1.6, sides=16)
        g.rod("yellow_paint", (4.6, s * 2.75, z), (4.6, s * 2.86, z), 0.85, sides=12)
        g.prism(mat, [(-6.2, 4.4), (-5.4, 6.0), (-4, 6.8), (-2.2, 6.8), (-0.6, 5.6), (-0.4, 5.2), (-0.9, 5.2), (-2.4, 6.4), (-4, 6.4), (-5.2, 5.7), (-5.8, 4.4)], "y", *sorted((s * 2.2, s * 4.0)))
    k.box(mat, 0.2, -1.2, 3.0, 5.8, 1.2, 5.7, 0.25)
    g.box("vent", 5.8, -1.0, 3.2, 5.9, 1.0, 5.4)
    g.box("steel_dark", -4, -1.6, 2.4, 5.2, 1.6, 3.2)
    g.rod("steel_dark", (4.6, -1.9, 1.6), (4.6, 1.9, 1.6), 0.25, sides=8)
    g.rod("steel_dark", (-3, -2.4, 3.1), (-3, 2.4, 3.1), 0.4, sides=8)
    g.rod("rusty", (3.6, 0.6, 5.7), (3.6, 0.6, 9.0), 0.2, sides=8)
    g.box("leather_brown", -4.0, -1.1, 4.8, -2.2, 1.1, 5.2, 0.1)
    g.box("leather_brown", -4.3, -1.1, 5.0, -3.9, 1.1, 6.8, 0.1)
    g.box("steel_dark", -3.5, -0.5, 3.0, -2.7, 0.5, 4.9)
    g.rod("steel_dark", (0.5, 0, 5.1), (-1.0, 0, 6.6), 0.12, sides=6)
    g.box("steel_dark", -1.08, -0.92, 6.52, -0.92, 0.92, 6.68)
    g.pipe("rubber", [(-1.0 + 0.5 * math.sin(a), math.cos(a) * 0.95, 6.6 + math.sin(a) * 0.75) for a in np.linspace(0, 2 * math.pi, 15)], 0.1, 5)
    k.collide(-6, -3.9, 0, 0, 3.9, 6.2)
    k.collide(0, -2.8, 0, 6, 2.8, 5.7)


def wagon(k, load="ore"):
    """A mine car on two pieces of rail. Along x."""
    g = k.ghost()
    for s in (-1, 1):
        for x in (-1.6, 1.6):
            g.rod("rusty_dark", (x, s * 1.35, 0.95), (x, s * 1.65, 0.95), 0.72, sides=14)
    g.box("rusty_dark", -2.6, -1.2, 1.2, 2.6, 1.2, 1.7)
    k.collide(-3, -1.9, 0, 3, 1.9, 4.6)
    lo, hi = [(-2.4, -1.3, 1.7), (2.4, -1.3, 1.7), (2.4, 1.3, 1.7), (-2.4, 1.3, 1.7)], [(-3.1, -2, 4.6), (3.1, -2, 4.6), (3.1, 2, 4.6), (-3.1, 2, 4.6)]
    g.loft("rusty", [lo, hi], caps=False)
    g.mesh("rusty", lo, [(0, 1, 2, 3)])
    inn = [(x * 0.94, y * 0.92, z) for x, y, z in hi]
    g.loft("rusty_dark", [inn, [(x * 0.92, y * 0.9, 1.9) for x, y, z in lo]], caps=False)
    if load:
        shapes.heap(k, "rubble", (-2.9, -1.8, 2.9, 1.8), lambda x, y: 0.4 + max(0, 1.3 * (1 - (x / 2.9) ** 2 - (y / 1.8) ** 2)), 0.9, 3, 0.15, 3.9)


def rails(k, a, b, sleepers=True):
    a, b = np.array(a, float), np.array(b, float)
    long = float(np.hypot(*(b - a)))
    f = k.to(a[0], a[1], 0, math.degrees(math.atan2(*(b - a)[::-1]))).ghost()
    for s in (-1, 1):
        f.box("rusty", 0, s * 1.5 - 0.14, 0.12, long, s * 1.5 + 0.14, 0.42)
    for x in np.arange(0.8, long, 2.4) if sleepers else ():
        f.box("stud_old", x - 0.4, -2.4, -0.2, x + 0.4, 2.4, 0.16)
