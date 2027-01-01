"""Cactus Court: four blocks of flats around a yard, with their laundry, a field of hoops and a place for children. Frame: 356 by 157, north up."""

import math

import numpy as np

import crown
import fit
import market
import neon as N
import parts
import plan as P
import school
import shapes
import shell

W, D = 104, 34
OUT = 6.5  # Width of the galleries of the front.
HOMES = ((0, 23), (23, 46), (58, 81), (81, 104))
STAIR = (46, D - 23)


def block(k, zone, count, skin, seed, letter, shut=(), ends=None, colors=("paper_cream", "paper_teal", "paper_pink")):
    """shut: (floor, home) that are nailed up. ends: floor -> x where it ends, for the one that lost a side."""
    k = k.of(zone)
    z = [i * shell.STOREY for i in range(count + 1)]
    s = shell.Shell(k, W, D, z, skin, 1.0, seed)
    ends = ends or {}
    for n, x in ends.items():
        s.outline[n] = (0, 0, x, D)
        s.opened.add((n, 1))
    s.stairwell(*STAIR, 1, count, "plaster_green", f"Escalera {letter}", True, skin="wall_old")
    homes = []
    for n in range(1, count + 1):
        s.room(n, f"Portal {letter}{n}", 46, 0, 58, STAIR[1], "plaster_green", "lino_dark", "ceil", (1, 1), "Downlight")
        s.door(n, "x", 0, 52, 7, 10, None, trim="steel_dark")
        s.door(n, "x", STAIR[1], 52, 6, 9.4, None)
        for i, (a, b) in enumerate(HOMES):
            if b > ends.get(n, W) + 0.1:
                continue
            left = i % 2 == 0  # The entrance, next to the stairs or to the end
            d, v = (a + 4.6, a + 14.6) if left else (b - 4.6, b - 14.6)
            nailed = (n, i) in shut
            s.window(n, "x", 0, v, 9, 6.4, 3, 3 if nailed else (1, 0, 2, 1, 3, 1)[(n * 5 + i + seed) % 6], 3, 1)
            s.window(n, "x", D, a + (7 if left else 16), 7, 5.6, 3.6, 4 if nailed else (1, 2, 0, 1)[(n + i * 3) % 4], 2, 1)
            s.door(n, "x", 0, d, 5.4, 9, ("DoorWood", "DoorWhite", "DoorGrey")[(n + i) % 3], 0 if nailed else 76, shut="inside" if nailed else "")
            if nailed:
                continue
            w = b - a
            room = lambda name, *q, **o: s.room(n, f"{name} {letter}{n}{i + 1}", *q, **o)
            c = colors[(n + i) % len(colors)]
            live = room("Sala", a, 0, b, 19, c, ("lino", "parquet", "carpet_sand")[(n * 2 + i) % 3], "ceil", (1, 1), "Downlight")
            x0, x1 = (a, a + 13.5) if left else (b - 13.5, b)
            bed = room("Dormitorio", x0, 19, x1, D, c, "carpet_sand", "ceil", (1, 1), "Downlight")
            x0, x1 = (a + 13.5, b) if left else (a, b - 13.5)
            bath = room("Baño", x0, 19, x1, D, "tile_white", "tile_floor", "ceil", (1, 1), "Downlight", skirt=None)
            s.door(n, "x", 19, a + 10.4 if left else b - 10.4, 5, 8.8, "DoorWhite", 70)
            s.door(n, "x", 19, a + 18.6 if left else b - 18.6, 5, 8.8, "DoorWhite", 60)
            homes.append((live, bed, bath, left))
    s.build("roof_tar", 2.6)
    for i, (live, bed, bath, left) in enumerate(homes):
        home(s, live, bed, bath, left, seed * 50 + i)
    galleries(s, count, ends)
    c = k.to(52, 0)
    c.ghost().box("enamel_dark", -7, -1.4, 10.8, 7, -0.9, 13)
    c.text("paint_white", f"BLOCK {letter}", 0, -1.45, 11.3, 1.4)
    return s


def home(s, live, bed, bath, left, seed):
    rng = np.random.default_rng(seed)
    near, far = ("W", "E") if left else ("E", "W")  # Of its front door
    x = lambda t: t if left else 23 - t  # From the side of the front door
    c = s.inside(live)
    fit.put(s, live, far, 11.2, "KitchenSink")
    fit.put(s, live, far, 4.6, ("Fridge", "Oven")[seed % 2])
    fit.put(s, live, near, 13.2, ("Couch", "Bookcase", "Television")[seed % 3])
    if seed % 3 == 0:
        c.put("CoffeeTable", x(6), 13, 0, 90)
    c.put("RoundTable", x(12.4), 6.5)
    for i in range(2 + seed % 2):
        c.to(x(12.4), 6.5, 0, i * 130 + seed * 31).put("DinerChair", 0, 2.9)
    dice = rng.random()
    if dice < 0.45:
        shell.loot(c, ("WoodenCrate", "AmmoBox", "MilitaryCrate")[int(rng.integers(3))], x(13.6), 13.3, 0, rng.uniform(0, 50))
    elif dice < 0.7:
        c.put(("SuitcaseOpen", "BoxOpen", "Trashbags", "FloorLampOff")[int(rng.integers(4))], x(13.6), 13.3, 0, rng.uniform(0, 360))
    c = s.inside(bed)
    y = lambda t: t if left else 13.5 - t  # From the outer side of the bedroom
    f = s.side(bed, "W" if left else "E", 9.4)
    f.put(f"HotelBed{seed % 3}", 0, 0)
    if rng.random() < 0.75:
        fit.put(s, bed, "S", y(3), "Wardrobe") if left else fit.put(s, bed, "S", 10, "Wardrobe")
    if rng.random() < 0.4:
        shell.loot(c, "BunkChest", y(10.6), 12.4, 0, 90)
    w = bath.box[2] - bath.box[0]
    fit.put(s, bath, "N", w / 2, "Bathtub")
    fit.put(s, bath, far, 4.4, "Lavatory")
    fit.put(s, bath, near, 9, "Washstand") if w > 9 else None
    if rng.random() < 0.3:
        fit.loot(s, bath, far, 8.6, "WallMedkit")
    if rng.random() < 0.5:
        fit.rubble(s, live, seed, 7, "ceil")


def galleries(s, count, ends):
    k = s.k
    rng = np.random.default_rng(s.seed)
    for n in range(1, count + 1):
        z, x1 = s.level(n), ends.get(n, W)
        if n == 1:
            k.box("slab", -1, -OUT - 1, -0.8, W + 1, -1, 0)
            continue
        k.box("core", -1, -OUT, z - 0.8, x1, -1, z)
        k.ghost().box("coping", -1.2, -OUT - 0.3, z - 1.1, x1, -OUT, z + 0.3)
        gone = int(rng.integers(1, 7)) * 14  # A piece of the rail that fell
        for a, b in ((-0.8, gone), (gone + 9, x1 - 0.3)):
            if b - a > 2:
                parts.rail(k, [(a, -OUT + 0.3), (b, -OUT + 0.3)], z, 3.5, "steel_dark", 4, 7)
        parts.rail(k, [(-0.8, -OUT + 0.3), (-0.8, -1)], z, 3.5, "steel_dark", 4, 7)
        if x1 == W:
            parts.rail(k, [(W - 0.3, -OUT + 0.3), (W - 0.3, -1)], z, 3.5, "steel_dark", 4, 7)
        f = k.to(0, 0, z)
        for x in rng.uniform(4, x1 - 6, 7):
            if all(abs(x - q) > 7.4 for a, b in HOMES for q in (a + 4.6, b - 4.6)) and abs(x - 52) > 6:
                f.put(("PoolChair", "Barrel", "Cans")[int(rng.integers(3))], x, -2.3, 0, 90)
    for x in (0, 23, 46, 58, 81, 104):  # Posts, as high as the gallery over them
        top = max(s.level(n) for n in range(1, count + 1) if ends.get(n, W) >= x - 1)
        k.box("steel_dark", x - 0.4, -OUT - 0.2, 0, x + 0.4, -OUT + 0.6, top - 0.8)


def torn(s, ends):
    """The side that came down, and its hill of rubble."""
    k = s.k
    rng = np.random.default_rng(s.seed + 5)
    g = k.ghost()
    for n, x1 in ends.items():
        z = s.level(n)
        for lev in (z + shell.STOREY,):
            y = -5
            while y < D - 1:
                w, out = rng.uniform(2.5, 5), rng.uniform(0.5, 5)
                e = min(y + w, D - 0.5)
                g.hexa("core", [(x1 - 0.2, y, lev - 1.2), (x1 + out, y + 0.3, lev - 1.2), (x1 + out * 0.8, e - 0.2, lev - 1.2), (x1 - 0.2, e, lev - 1.2)], [(x1 - 0.2, y, lev), (x1 + out * 0.9, y + 0.4, lev), (x1 + out * 0.7, e - 0.2, lev), (x1 - 0.2, e, lev)])
                for _ in range(2):
                    q = y + rng.uniform(0, w)
                    g.rod("rusty", (x1 + out * 0.4, q, lev - 0.6), (x1 + out + rng.uniform(1, 3.5), q, lev - 0.6 - rng.uniform(0, 2)), 0.09, sides=5)
                y = e
        full = s.outline.get(n - 1, (0, 0, W, D))[2]
        if full > x1 + 5:
            for _ in range(4):
                shapes.slab_piece(k, rng, "core", rng.uniform(x1 + 5, full - 4), rng.uniform(5, D - 5), z + 0.1, rng.uniform(4, 7), rng.uniform(4, 7), 1)
            shell.debris(k, x1 + 2, 2, full - 2, D - 2, 24, n, "core", (0.8, 3), z)
    shapes.heap(k, "rubble_sand", (W + 1, -8, W + 15, D + 2), lambda x, y: 7 * max(0, 1 - (x - W - 1) / 13) * max(0, 1 - abs(y - 13) / 22), 3, 5, 0.9)
    for _ in range(7):
        shapes.slab_piece(k, rng, "core", rng.uniform(W + 4, W + 13), rng.uniform(-4, D - 2), 1.0, rng.uniform(4, 8), rng.uniform(3, 6), 1)


def laundry(k):
    w, d = 62, 30
    s = shell.Shell(k, w, d, (0, 13), "stucco_teal", 0.9, 77)
    wash = s.room(1, "Lavandería del patio", 0, 0, 34, d, "tile_white", "tile_floor", "ceil", (2, 2), "Downlight", skirt=None)
    care = s.room(1, "Conserjería", 34, 0, w, 17, "paper_cream", "lino", "ceil", (2, 1), "Downlight")
    pumps = s.room(1, "Cuarto de bombas", 34, 17, w, d, "plaster_worn", "core", "ceil_dark", (2, 1), "Downlight")
    s.door(1, "x", d, 17, 6, 9.4, "DoorWhite", 75)
    s.door(1, "y", 34, 8, 5.4, 9, "DoorWood", 70)
    s.door(1, "x", 17, 40, 5.4, 9, "DoorGrey", 70)
    s.door(1, "y", w, 9, 5.4, 9, "DoorWood", 75)
    s.window(1, "x", d, 7, 8, 6, 3, 1, 3, 1)
    s.window(1, "x", d, 27, 8, 6, 3, 2, 3, 1)
    s.window(1, "x", 0, 48, 10, 6, 3, 3, 3, 1)
    s.build("roof_tar", 2)
    for i in range(7):
        if i != 2:
            fit.put(s, wash, "S", 5 + i * 3.8, "Washer")
    for i in range(5):
        fit.put(s, wash, "W", 9 + i * 3.8, "Washer")
    c = s.inside(wash)
    c.put("PlasticSeats", 18, 17)
    fit.loot(s, wash, "E", 20, "VendingMachine")
    c.put("LuggageCart", 11, 12, 0, 50)
    f = s.inside(care)
    f.put("OfficeDesk", 14, 8, 0, 180)
    f.put("Chair", 14, 4.6, 0, 180)
    fit.loot(s, care, "S", 23, "FilingCabinet")
    fit.loot(s, care, "S", 5, "Locker")
    fit.put(s, care, "N", 20, "Board")
    for x in (12, 20):
        q = s.inside(pumps)
        q.drum("rusty", x, 7.6, 0, 2.6, 8, 14)
        q.ghost().rod("steel_dark", (x, 7.6, 8), (x, 7.6, 11.5), 0.3, sides=6)
    fit.loot(s, pumps, "S", 23, "ToolCart")
    k.to(w / 2, d + 1).ghost().box("enamel_dark", -14, 0, 9.6, 14, 0.4, 12.6)
    N.letters(k.to(w / 2, d + 1.5, 0, 180), "COIN LAUNDRY", 0, 10.2, 1.8, "cyan", "ROCK", 0.7, 5)
    crown.box(k.to(16, 14, 13))


def yard(k):
    parts.plate(k, "asphalt", 0, 0, 356, 157, -0.6, 0.0)
    g = k.ghost()
    for x0, y0, x1, y1, mat in ((62, 58, 196, 104, "sand"), (206, 60, 300, 100, "sand")):
        g.box(mat, x0, y0, 0, x1, y1, 0.08)
    for x0, y0, x1, y1 in ((62, 58, 196, 104), (206, 60, 300, 100)):
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            k.ghost().wall("kerb", a, b, 0, 0.6, 0.8)
    # For the children: a tower with a slide, a dome of bars, a see-saw
    t = k.to(100, 82)
    for x in (-3, 3):
        for y in (-3, 3):
            t.box("enamel_yellow", x - 0.3, y - 0.3, 0, x + 0.3, y + 0.3, 13.7)
    t.box("enamel_blue", -3.3, -3.3, 5.6, 3.3, 3.3, 6)
    parts.rail(t, [(-3, -3), (3, -3)], 6, 3, "enamel_red", 3, 3)
    parts.rail(t, [(-3, 3), (3, 3)], 6, 3, "enamel_red", 3, 3)
    parts.stairs(t.to(-10.2, 0, 0, -90), 4, 6, 6.8, "deck", "enamel_red", "open", rail_mat="enamel_red")
    import reef

    reef.chute(t, [(3.2, 0, 6), (6, 0, 5.4), (10, 0, 3), (14, 0, 1), (17, 0, 0.6)], 1.8, "p_yellow", posts=False)
    shell.both(t, "enamel_red", [(-4.4, -4.4, 12.6), (4.4, -4.4, 12.6), (4.4, 4.4, 12.6), (-4.4, 4.4, 12.6), (0, 0, 16)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    q = k.to(140, 80).ghost()
    for i in range(6):
        a = math.radians(i * 30)
        pts = [(9 * math.cos(t_) * math.cos(a), 9 * math.cos(t_) * math.sin(a), 8 * math.sin(t_)) for t_ in np.linspace(0, math.pi, 9)]
        for u, v in zip(pts, pts[1:]):
            q.rod(("enamel_teal", "enamel_red", "enamel_yellow")[i % 3], u, v, 0.18, sides=5)
    for h in (0.4, 0.8):
        r = 9 * math.cos(h)
        for i in range(12):
            a, b = math.radians(i * 30), math.radians(i * 30 + 30)
            q.rod("steel_white", (r * math.cos(a), r * math.sin(a), 8 * math.sin(h)), (r * math.cos(b), r * math.sin(b), 8 * math.sin(h)), 0.15, sides=5)
    k.collide(135, 75, 0, 145, 85, 6.6)
    for i, y in enumerate((72, 82)):
        q = k.to(168, y)
        q.box("steel_dark", -0.4, -1, 0, 0.4, 1, 2.2)
        q.ghost().beam(("p_red", "p_blue")[i], (-7, 0, 0.5 if i else 4), (7, 0, 4 if i else 0.5), 1.2, 0.3)
        q.collide(-7, -0.6, 0, 7, 0.6, 2.4)
    # Hoops
    for x, yaw in ((208, 90), (298, -90)):
        f = k.to(x, 80, 0, yaw)
        f.box("steel_dark", -0.4, 1, 0, 0.4, 1.8, 13)
        f.ghost().box("p_white", -3.4, 0.3, 9, 3.4, 0.7, 13.4)
        f.put("Hoop", 0, 0.3, 0)
    for q in ((253, 62, 253, 98),):
        parts.line(g, "paint_white", q[:2], q[2:], 0.5, 0.1)
    shapes.ring(g, "paint_white", 253, 80, 7.5, 8, 0.08, 0.11, 28)
    for x, y, n, yaw in ((72, 64, "PicnicTable", 20), (84, 98, "PicnicTable", -10), (120, 62, "PlazaBench", 180), (160, 100, "PlazaBench", 0), (186, 64, "PlazaBench", 180), (230, 103, "PlazaBench", 180), (278, 103, "PlazaBench", 180), (190, 96, "Bin", 0), (118, 99, "Cactus", 0),
                          (68, 92, "Agave", 0), (182, 86, "DryBush", 0), (64, 74, "DryBush", 40), (216, 64, "DryBush", 0), (292, 66, "Agave", 0)):
        k.put(n, x, y, 0.05, yaw)
    for x, y in ((126, 92), (176, 60), (62, 110), (200, 82), (304, 56)):
        k.put(f"PalmTree{int(x) % 4}", x, y, 0, x)
    shell.loot(k, "WoodenCrate", 150, 96, 0.05, 30)
    shell.loot(k, "MilitaryCrate", 270, 66, 0.05, 10)
    shell.loot(k, "AmmoBox", 105, 79, 0.05, 10)
    # Parking in the east, and a few cars in the middle
    for i in range(12):
        parts.line(g, "paint_white", (334, 10 + i * 12), (354, 10 + i * 12), 0.4, 0.03)
    for y, n, yaw in ((16, "Car1", 90), (40, "Wagon0", 92), (52, "Car3", 268), (88, "Pickup0", 86), (112, "Car0", 90), (136, "Wagon1", 270)):
        k.put(n, 344, y, 0, yaw)
    k.put("Wreck1", 320, 72, 0, 70)
    for x, y, yaw in ((318, 30, 90), (318, 122, 90), (188, 54, 0), (60, 52, 0)):
        k.put("StreetLamp", x, y, 0, yaw)
    for x, y, a in ((324, 148, 0), (66, 148, 0), (190, 152, 0)):
        k.put("Dumpster", x, y, 0, a)
    k.put("Trashbags", 306, 146)
    shell.dune(k, 1, 2, 30, 14, 3, (0, -1), 9)
    shell.dune(k, 62, 84, 80, 104, 2, (-1, 0), 10)
    # The sign, over the way in of the east
    f = k.to(350, 78, 0, 90)
    for x in (-15, 15):
        f.box("limestone", x - 1.4, -1.4, -0.3, x + 1.4, 1.4, 15)
    f.ghost().box("enamel_teal", -16, -0.9, 15, 16, 0.9, 24)
    f.collide(-16, -0.9, 15, 16, 0.9, 24)
    for yaw in (0, 180):
        q = f.to(0, 0, 0, yaw)
        N.letters(q, "CACTUS COURT", 0, 19.2, 3, "lime", "COOPER", 0.8, 3 + yaw, y=-1.1)
        N.letters(q, "APARTMENTS", 0, 16.2, 2, "amber", "ROCK", 0.8, 5 + yaw, y=-1.1)


def build(k):
    market.library(k.store)
    school.library(k.store)
    x, y, w, d = P.LOTS["flats"]
    k = k.of("Cactus Court").to(x, y)
    yard(k)
    h = P.KERB
    block(k.to(76, 118, h), "Cactus Court A", 5, "stucco_yellow", 61, "A", ((2, 0), (3, 3), (4, 1)))
    ends = {4: 81, 5: 58}
    torn(block(k.to(196, 118, h), "Cactus Court B", 5, "stucco_pink", 62, "B", ((1, 2), (3, 0)), ends), ends)
    block(k.to(300, 39, h, 180), "Cactus Court C", 4, "stucco_teal", 63, "C", ((2, 2), (3, 1)))
    block(k.to(44, 26, h, 90), "Cactus Court D", 4, "stucco_yellow", 64, "D", ((1, 1), (4, 3)))
    laundry(k.of("Cactus Court lavandería").to(84, 12, h))
