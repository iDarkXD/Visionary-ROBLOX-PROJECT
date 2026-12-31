"""The fourteen houses that stand alone by the roads, each with its yard: the lots of tools/roads (previews/Carreteras/trazado.json).

A lot is 90 x 90 with its middle at the origin; the road passes in front of it, to the south, and its edge is at y = -55."""

import math

import numpy as np

import buildings as B
import furnish as F
import homes as H
import house
import kit
import nature as N
import parts
import rooms
import ruin as R
import shapes
import skin
from homes import look
from house import House, chimney, porch, railing, steps, stovepipe
from towns import Town


class Lot(Town):
    """One of these lots. on: its zone."""

    def __init__(self, k, name, seed, floor="dirt"):
        super().__init__(k, name, seed)
        self.taken = []
        self.floor = floor

    def way(self, path, w=11, mat=None, seed=1):
        N.strip(self.k.of(f"{self.name} - Suelo"), mat or self.floor, path, w, 0.03, 1.3, seed)
        for (a, b), (c, d) in zip(path, path[1:]):
            n = max(1, int(math.dist((a, b), (c, d)) / 5))
            for i in range(n + 1):
                x, y = a + (c - a) * i / n, b + (d - b) * i / n
                self.taken.append((x - w / 2, y - w / 2, x + w / 2, y + w / 2))

    def plants(self, names, n, r=1.0, scale=(0.8, 1.25), keep=0):
        if keep:  # The tall ones do not cover the house from the road
            self.taken.append((-32, -46, 32, -4))
        self.grow(names, n, "Plantas", r, scale, (-44, -44, 44, 44), keep)
        if keep:
            self.taken.remove((-32, -46, 32, -4))

    def ring(self, x, y, w, d, make, yaw=0, *a, front=9, zone="Casa", **o):
        return self.lot(zone, x, y, yaw, w, d, make, front, *a, **o)


def trailer(k, seed=1, style="lap_white", stripe="trim_blue", hurt=True):
    """A house on wheels, 48 x 14, that did not move in a long time."""
    L = dict(kind="batten", mat=style, trim=stripe, roof=("sheet", "tin_old"), shape="flat", front=0.8)
    h = House(k, 48, 14, L, seed, high=10, base=2.6, broken=0.5, footing="ply")
    h.curtain = "curtain_b"
    h.room("cabin", 0, 0, 20, 14, "plank_wall", "carpet_old_blue", "ceiling_bad", kind="lounge").room("kitchen", 20, 0, 32, 14, "paper_mustard", "floor_checks", "ceiling_bad").room("bed", 32, 0, 48, 14, "plank_wall", "carpet_old_red", "ceiling_bad")
    h.door("x", 0, 12, "DoorHome3").door("y", 20, 10, w=5).door("y", 32, 10, w=5)
    h.window("x", 0, (4, 26, 40), h=4, sill=4).window("x", 14, (10, 26, 40), h=3.6, sill=4.4).window("y", 0, 7, h=4, sill=4)
    if hurt:
        h.tear("y", 48, 0.6, 9, 0.2, 9, False)
    h.build()
    porch(h, 0, 6, 20, deep=7, gate=12, roof=False)
    g = k.ghost()
    for x in (17, 23):
        for y in (-0.75, 14.75):
            g.rod("tyre", (x, y - 0.3, 1.3), (x, y + 0.3, 1.3), 1.3, sides=14)
            g.rod("rusty", (x, y - 0.36, 1.3), (x, y + 0.36, 1.3), 0.6, sides=8)
    g.beam("rusty", (-0.6, 7, 1.7), (-5, 7, 1.2), 0.35)
    g.rod("rusty", (-5, 7, 0), (-5, 7, 1.4), 0.2)
    for x, y in ((6, 5), (15, 9), (27, 4), (38, 8)):  # Tyres on the roof, so that the wind does not take it
        k.put("Tyres", x, y, h.top + 0.5, x * 9, 0.8) if x == 15 else g.lathe("tyre", x, y, [(0.8, h.top + 0.5), (1.5, h.top + 0.5), (1.6, h.top + 0.9), (1.5, h.top + 1.25), (0.8, h.top + 1.25), (0.8, h.top + 0.5)], 14)
    rooms.furnish(h)
    return h


def lodge(k, style="stone", seed=1, snow=0, broken=0.35):
    """The house of the hunters: 34 x 34, under a very steep roof."""
    h = House(k, 34, 34, look(style, rise=21, over=2.4, roof=("shake", "shake"), shape="gable-y"), seed, high=11.5, broken=broken, snow=snow)
    h.casing = "trim_dark"
    h.room("lounge", 0, 0, 34, 20, "plank_wall", "floor_dark", "plank_wall_dark").room("bunks", 0, 20, 20, 34, "plank_wall", "floor_dark", "plank_wall_dark").room("kitchen", 20, 20, 34, 34, "plank_wall", "floor_dark", "plank_wall_dark")
    h.door("x", 0, 17, "DoorHome1").door("x", 20, 9).door("x", 20, 27).door("x", 34, 24, "DoorRoom2")
    h.window("x", 0, (6, 28), w=6, cols=3).window("y", 0, (9, 27)).window("y", 34, (9, 27)).window("x", 34, 8)
    h.build()
    porch(h, 0, 0, 34, gate=17)
    steps(k, 24, 34.9, 180, 6, h.base)
    chimney(k, 37, 12, 4, 5.6, h.top + 22, "stone", seed=seed)
    s = F.space(h, "lounge")
    s.against("Fireplace", "E", front=3, near=12)
    s.against("SofaOld1", "W", front=2.4)
    s.against("GunRackHome", front=1.6)
    s.rug(1)
    s.middle("LogTable", 17, 12, 90)
    rooms.chairs(s, 17, 12, 3.2, 6, n=3)
    for _ in range(3):
        s.hang("Antlers", 7.4)
    s.against("Trunk", front=1.6)
    s.against("FirewoodStack", front=0)
    s.hang("Picture1")
    rooms.mess(s, 2)
    rooms.furnish(h, skip=("lounge",))
    k.put("Bench", 6, -2.4, h.base, 180)
    return h


def adobe(k, seed=1, w=42, d=30):
    """A house of the desert, of mud and with a flat roof that one can climb to."""
    h = House(k, w, d, look("adobe", shape="flat", front=2.2), seed, high=11, base=0.5, broken=0.45)
    h.casing = "trim_blue"
    h.curtain = "curtain_c"
    h.room("living", 0, 0, 24, 16, "stucco_old", "floor_old", "deck_wood").room("kitchen", 0, 16, 18, 30, "stucco_old", "floor_old", "deck_wood").room("bath", 18, 16, 28, 30, "tile_wall_green", "floor_bath").room("bed", 28, 16, 42, 30, "stucco_old", "floor_old", "deck_wood").room("bed2", 24, 0, 42, 16, "stucco_old", "floor_old", "deck_wood")
    h.door("x", 0, 12, "DoorHome2").door("x", 16, 7).door("x", 16, 21, w=5).door("y", 24, 8).door("x", 16, 35).door("y", 0, 24, "DoorHome3")
    h.window("x", 0, (5, 20, 34), w=3.6, h=4.2, sill=4).window("y", 0, 8, w=3.6, h=4.2, sill=4).window("y", 42, (8, 23), w=3.6, h=4.2, sill=4).window("x", 30, (8, 34), w=3.6, h=4.2, sill=4.4)
    h.open_sky(30, 18, 40, 27)
    h.build()
    g = k.ghost()
    for x in np.arange(2.5, w, 4):  # The ends of its beams
        g.rod("bark", (x, -2.1, h.top - 0.9), (x, 0.3, h.top - 0.9), 0.42, sides=8)
    porch(h, 0, 4, 28, gate=12, deep=8, mat="slab_new", rail=False)
    parts.ladder(k, w + 1.3, 6, 0, h.top + 0.4, 90, mat="stud_old")
    steps(k, -0.7, 24, -90, 6, h.base, "slab_new")
    rooms.furnish(h)
    return h


def tower(k, high=42, seed=1, snow=0):
    """A tower to look out for fires: a cabin of 16 x 16 with windows all around, over legs. One climbs by ladders, from landing to landing."""
    g = k.ghost()
    r = 8.2
    for x in (-1, 1):
        for y in (-1, 1):
            k.box("footing", x * 9.6 - 1.2, y * 9.6 - 1.2, -1, x * 9.6 + 1.2, y * 9.6 + 1.2, 0.7)
            g.beam("stud_old", (x * 9.6, y * 9.6, 0.5), (x * 7, y * 7, high), 1.0)
            for z in (0, high / 2):
                q = 9.6 - 2.6 * (z + high / 4) / high
                k.collide(x * q - 0.8, y * q - 0.8, z, x * q + 0.8, y * q + 0.8, z + high / 2)
    for i in range(4):
        q = g.to(0, 0, 0, 90 * i)
        for j in range(3):
            z0, z1 = high * j / 3 + 0.6, high * (j + 1) / 3 - 0.4
            a, b = 9.6 - 2.6 * z0 / high, 9.6 - 2.6 * z1 / high
            q.beam("stud_old", (-a, -a, z0), (b, -b, z1), 0.4)
            q.beam("stud_old", (a, -a, z0), (-b, -b, z1), 0.4)
            q.beam("stud_old", (-b, -b, z1), (b, -b, z1), 0.6)
    # Two landings and the platform, each with its hole over the ladder
    n = 3
    for i in range(1, n + 1):
        z = high * i / n
        s = 1 if i % 2 else -1
        half = (9.6 - 2.6 * z / high) if i < n else 12
        hole = (s * 4 - 1.8, -2.0, s * 4 + 1.8, 2.4)
        parts.plate(k, "deck_wood", -half, -half, half, half, z - 0.5, z, [hole])
        parts.ladder(k, s * 4, 1.6, high * (i - 1) / n, z, 0, mat="stud_old")
        if i < n:
            for a, b in (((-half, -half), (half, -half)), ((half, -half), (half, half)), ((half, half), (-half, half)), ((-half, half), (-half, -half))):
                railing(k, a, b, z, "stud_old")
    for a, b in (((-12, -12), (12, -12)), ((12, -12), (12, 12)), ((12, 12), (-12, 12)), ((-12, 12), (-12, -12))):
        railing(k, a, b, high, "stud_old")
    for a in (-11.9, 0, 11.9):
        for b in (-11.9, 0, 11.9):
            if a or b:
                g.box("stud_old", a - 0.25, b - 0.25, high, a + 0.25, b + 0.25, high + 3.7)
    # The cabin: a low wall, posts, glass and its hat. The hatch is inside of it.
    z = high
    for i in range(4):
        q = k.to(0, 0, 0, 90 * i)
        cuts = [(-r, r)] if i else [(-r, 2.0), (r - 1.0, r)]
        for a, b in cuts:
            q.box("lap_brown", a, -r, z, b, -r + 0.5, z + 3.4)
            q.ghost().box("trim_green", a, -r - 0.15, z + 3.4, b, -r + 0.6, z + 3.7)
        for x in (-r + 0.25, -r / 3, 2.0, r - 1.0 if not i else r / 3 + 1):
            q.box("trim_green", x - 0.2, -r + 0.05, z + 3.4 if i else z, x + 0.2, -r + 0.45, z + 9.4)
        q.box("trim_green", -r, -r, z + 9.0, r, -r + 0.5, z + 10.5)
        q.ghost().box("glass_home", -r + 0.4, -r + 0.2, z + 3.7, -r / 3 - 0.2, -r + 0.26, z + 9.0) if i % 2 else None
    g.mesh("snow" if snow else "shingle_green", [(-10.6, -10.6, z + 9.4), (10.6, -10.6, z + 9.4), (10.6, 10.6, z + 9.4), (-10.6, 10.6, z + 9.4), (0, 0, z + 14.6)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    g.mesh("deck_wood", [(-10.6, -10.6, z + 9.35), (10.6, -10.6, z + 9.35), (10.6, 10.6, z + 9.35), (-10.6, 10.6, z + 9.35), (0, 0, z + 14.3)], [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)])
    k.collide(-10, -10, z + 9.6, 10, 10, z + 11.5)
    for name, x, y, yaw, dz in (("DeskHome", -3.4, 7.4, 0, 0), ("BedSingle", 5.4, 7.4, 0, 0), ("FilingCabinet", -6.3, -5.6, 180, 0), ("ChairHome", -3.6, 3.6, 170, 0)):
        k.put(name, x, y, z + dz, yaw, 1, "loot" if name.startswith(F.LOOT) else None)
        if name.startswith(F.LOOT):
            k.mark("Container", x, y, z, yaw, prop=name)
    k.put("FieldRadio", -4.4, 6.2, z + 3.2, 0) if "FieldRadio" in k.store.props else None
    k.put("Lantern", -2.0, 6.0, z + 3.0, 0)
    return None


def pier(k, long=26, w=6, z=0.9, seed=1):
    """A footbridge of boards over the mud, to -y."""
    rng = np.random.default_rng(seed)
    g = k.ghost()
    y = 0.0
    while y > -long:
        if rng.random() > 0.07:
            q = g.to(0, y - 0.45, z - 0.12, rng.uniform(-3, 3))
            q.box("deck_wood", -w / 2 - rng.uniform(0, 0.5), -0.42, -0.1, w / 2 + rng.uniform(0, 0.5), 0.42, 0.1)
        y -= 0.95
    for y in np.arange(-1, -long, -6.0):
        for x in (-w / 2 + 0.4, w / 2 - 0.4):
            k.rod("bark_dead", (x, y, -2), (x, y, z + rng.uniform(0.5, 2.8)), 0.36, 0.3, 7)
    for x in (-w / 2 + 0.4, w / 2 - 0.4):
        g.box("stud_old", x - 0.15, -long, z - 0.6, x + 0.15, 0, z - 0.2)
    k.collide(-w / 2, -long, z - 0.6, w / 2, 0, z)


def cactus(store):
    if "Cactus0" in store.props:
        return
    rng = np.random.default_rng(6)
    for i, high in enumerate((13, 9, 16)):
        p = kit.prop(store, f"Cactus{i}")
        g = p.ghost()

        def stem(points, r):
            for a, b in zip(points, points[1:]):
                g.rod("cactus", a, b, r, r * 0.96, 10, caps=False)
            g.ball("cactus", *points[-1], r * 0.97, 10, 6)
            for q in points[1:-1]:
                g.ball("cactus", *q, r * 0.99, 10, 6)
        stem([(0, 0, -0.5), (0, 0, high)], 0.95)
        for s in ((-1, 1) if i != 1 else (1,)):
            z = high * rng.uniform(0.35, 0.55)
            stem([(s * 0.6, 0, z), (s * 2.7, 0, z + 0.5), (s * 2.9, 0, z + high * rng.uniform(0.22, 0.4))], 0.62)
        p.collide(-0.9, -0.9, 0, 0.9, 0.9, high)


# ------------------------------------------------------------------------------- The lots


def one(k):
    """The house that burnt."""
    t = Lot(k, "Casa 1", 101)
    t.way([(-22, -56), (-24, -20), (-30, 8)], 11, "dirt")
    R.shell(t.k.of("Casa 1 - Casa").to(-14, -8), 40, 30, 5)
    t.taken.append((-18, -14, 30, 26))
    t.lot("Cobertizo", -30, 20, 0, 24, 20, H.shack, 5, "shed", 21, 0.7, kind="shed")
    t.put("Wreck1", -23, -26, 74, 0.02, r=8)
    t.thing("Patio", 34, -24, 0, B.well, 4)
    t.thing("Patio", 14, 36, 180, R.rubble, 9, 0, 0, 8, 5, 2.4, 4, "ash")
    t.fence(t.k.of("Casa 1 - Patio"), [(-14, -43), (43, -43), (43, 30)], t.rng, "picket", 0.45)
    B.mailbox(t.k.of("Casa 1 - Patio").to(-14, -47), 3)
    t.put("Trash1", 25, -22, 20, r=4)
    t.plants(["Oak1", "Oak1"], 3, 9, (0.8, 1.1), 9)
    t.plants(["Tuft0", "Tuft1", "Tuft2", "Bush0"], 40)
    return t


def two(k):
    """The cabin of the woodcutter."""
    t = Lot(k, "Casa 2", 102)
    t.way([(18, -56), (18, -24), (24, 6)], 11, "dirt_dark")
    t.ring(-10, -6, 34, 26, H.cabin, 0, "log", 32, 0.35, 0)
    t.thing("Patio", 28, 16, 90, lambda q: B.logpile(q, t.rng, 3, 18, 5), 10)
    t.lot("Letrina", -34, 30, 20, 6.4, 6.4, B.outhouse, 3, 4)
    for x, y, a in ((10, 26, 0), (-34, 4, 90)):
        t.put("FirewoodStack", x, y, a, r=3)
    t.put("Pickup0", 19, -14, 8, 0.03, r=8)
    t.thing("Patio", 6, -33, 0, lambda q: q.put("Log", 0, 0, 0), 2)
    t.thing("Patio", -26, -30, 0, R.camp, 10, 2, "tarp_brown")
    t.plants(["Pine0", "Pine1", "Pine2"], 9 + 4, 3, (0.8, 1.15), 5)
    t.plants(["Fern0", "Grass0", "Grass2", "Bush1"], 45)
    return t


def three(k):
    """The house of the hunters."""
    t = Lot(k, "Casa 3", 103)
    t.way([(-24, -56), (-24, -10)], 12, "lane_gravel")
    t.ring(8, -10, 34, 34, lodge, 0, "stone", 33, 0)
    t.lot("Cobertizo", -28, 12, 0, 24, 20, H.shack, 5, "brown", 23, 0.35, kind="shed")
    t.put("Wagon1", -24, -20, 176, 0.03, r=8)
    g = t.k.of("Casa 3 - Patio")
    for x in (-3, 3):  # Where they hung what they hunted
        g.beam("stud_old", (x + 34, -30, -0.3), (x + 34, -30, 8), 0.4)
    g.ghost().beam("stud_old", (30, -30, 7.9), (38, -30, 7.9), 0.4)
    t.taken.append((29, -32, 39, -28))
    t.put("FirewoodStack", 36, 6, 90, r=3)
    t.put("FireBarrel", 24, -24, 0, r=3)
    t.put("Log", 19, -27, 60, r=3)
    t.plants(["Pine0", "Pine1", "Pine2"], 8 + 4, 3, (0.9, 1.2), 5)
    t.plants(["Fern0", "Grass0", "Grass1", "Bush1"], 45)
    return t


def four(k):
    """The tower of the forest guards, with their cabin."""
    t = Lot(k, "Casa 4", 104)
    t.way([(4, -56), (4, -18), (10, 4)], 12, "lane_gravel")
    t.ring(-24, -14, 34, 26, H.cabin, 0, "log_grey", 34, 0.3, 0, True)
    t.thing("Torre", 26, 16, 0, tower, 14, 42)
    t.put("Pickup0", 8, -22, 185, 0.03, r=8)
    t.put("FirewoodStack", -26, 20, 180, r=3)
    t.put("Trash0", -40, 20, 90, r=4)
    t.plants(["Pine0", "Pine1", "Pine2"], 7 + 4, 3, (0.8, 1.1), 5)
    t.plants(["Fern0", "Grass0", "Grass1", "Bush0"], 45)
    return t


def five(k):
    """The old farm."""
    t = Lot(k, "Casa 5", 105)
    t.way([(26, -56), (26, -10), (22, 14)], 11, "dirt")
    t.ring(-14, -12, 40, 34, H.two_floors, 0, "white", 35, 0.5, hurt=2)
    t.lot("Cobertizo", 26, 18, 0, 24, 20, H.shack, 5, "barn", 25, 0.45, kind="shed")
    t.thing("Patio", -32, 34, 0, B.windmill, 9, 7)
    t.thing("Patio", 28, -22, 150, B.tractor, 8, "red_paint")
    t.put("HayRound", 0, 38, 20, r=4)
    t.fence(t.k.of("Casa 5 - Patio"), [(18, -43), (-43, -43), (-43, 24)], t.rng, "rail", 0.25)
    B.mailbox(t.k.of("Casa 5 - Patio").to(34, -47), 5)
    t.plants(["Oak0"], 2, 8, (0.8, 1.0), 9)
    t.plants(["Tuft0", "Tuft1", "Grass0", "Tuft2"], 60)
    return t


def six(k):
    """The house that the jungle takes."""
    t = Lot(k, "Casa 6", 106)
    t.way([(-26, -56), (-26, -22), (-20, 10)], 10, "dirt_dark")
    h = t.ring(8, -8, 40, 28, H.tin_house, 0, "stucco_yellow", 36, 0.6, hurt=3)
    q = t.homes[-1][2]
    for i, (axis, line, a, b) in enumerate(h.sides()):
        if i in (1, 2):
            N.ivy(q.of("Casa 6 - Hiedra").to(a[0], a[1], 0, (0, 90, 180, -90)[i]).to(1, 0), 9 if i == 1 else 6, h.top - 0.5, 60 + i, "ivy", 1.0, -0.95)
    t.lot("Cobertizo", -28, 16, 0, 24, 20, H.shack, 5, "shed", 26, 0.6)
    t.put("Wreck3", -26, -20, 96, 0.03, r=8)
    N.cover(t.k.of("Casa 6 - Hiedra"), -28, -26, -24, -14, 2.9, 5, "ivy", 40)
    t.thing("Patio", 18, 32, 0, B.well, 4)
    t.plants(["Palm0", "Palm1", "Palm2"], 9, 4, (0.8, 1.2), 4)
    t.plants(["Fern0", "Fern1", "Fern2", "Grass0", "Bush1", "Bush2"], 80, scale=(0.9, 1.7))
    return t


def seven(k):
    """The ranch, with its corral."""
    t = Lot(k, "Casa 7", 107)
    t.way([(-2, -56), (-4, -20)], 12, "dirt")
    t.ring(-22, -6, 40, 28, H.tin_house, 0, "adobe", 37, 0.4)
    t.lot("Establo", 24, 18, 0, 24, 20, H.shack, 5, "barn", 27, 0.4, kind="shed")
    q = t.k.of("Casa 7 - Corral")
    t.fence(q, [(8, 8), (8, -28), (43, -28), (43, 8)], t.rng, "rail", 0.18)
    t.taken.append((8, -28, 43, 8))
    q.put("Trough", 20, -12, 0, 10)
    q.put("HayBales", 34, -4, 0, 80)
    q.put("HayBale", 28, -20, 0, 30)
    t.thing("Patio", -30, 34, 90, B.tank, 9, 7, 20)
    t.put("Wreck0", -2, -34, 80, 0.03, r=8)
    t.plants(["Oak1", "Oak0"], 2, 8, (0.8, 1.0), 9)
    t.plants(["Tuft0", "Tuft1", "Tuft2", "Bush0"], 55)
    return t


def eight(k):
    """The house on wheels."""
    t = Lot(k, "Casa 8", 108)
    t.way([(30, -56), (30, -14)], 12, "dirt")
    t.ring(-10, 0, 48, 14, trailer, 0, 38, "lap_white", front=10)
    t.thing("Patio", -26, 28, 0, R.camp, 10, 3, "tarp_blue")
    t.put("Wreck4", 30, -20, 92, 0.03, r=8)
    t.put("Wreck2", 28, 26, 20, 0.03, r=8)
    for x, y in ((8, 26), (12, 30)):
        t.put("Tyres", x, y, x * 9, r=3)
    t.put("Trash2", -38, 2, 80, r=4)
    t.put("Trash0", 20, 12, 200, r=4)
    t.put("SofaOld2", -20, -22, 200, r=4)
    t.put("FireBarrel", -20, -30, 0, r=2)
    t.fence(t.k.of("Casa 8 - Patio"), [(22, -43), (-43, -43), (-43, 43), (43, 43)], t.rng, "wire", 0.2)
    t.plants(["Oak1"], 2, 8, (0.7, 0.9), 9)
    t.plants(["Tuft0", "Tuft1", "Tuft2", "Bush0"], 50)
    return t


def nine(k):
    """The house with the orchard."""
    t = Lot(k, "Casa 9", 109)
    t.way([(28, -56), (28, -10)], 11, "lane_gravel")
    t.ring(-8, -14, 44, 32, H.cottage, 0, "green", 39, 0.35, 0)
    q = t.k.of("Casa 9 - Huerta")
    for i in range(4):  # Its orchard, dry
        y = 27 + i * 4.4
        N.strip(q, "dirt_dark", [(-34, y), (10, y)], 2.8, 0.03, 0.3, i)
        for x in np.arange(-32, 9, 3.6):
            if t.rng.random() < 0.7:
                q.put(("Grass2", "Tuft2", "Bush1", "Fern0")[i], x, y, 0, t.rng.uniform(0, 360), 0.55 if i > 1 else 0.9)
    t.taken.append((-37, 24, 13, 44))
    t.fence(q, [(-37, 24), (-37, 43), (13, 43), (13, 24)], t.rng, "picket", 0.25)
    t.lot("Cobertizo", 30, 16, 0, 24, 20, H.shack, 5, "green", 29, 0.35, kind="shed")
    t.put("Car1", 28, -24, 4, 0.03, r=8)
    t.fence(t.k.of("Casa 9 - Patio"), [(-43, 10), (-43, -43), (-13, -43)], t.rng, "picket", 0.15)
    t.fence(t.k.of("Casa 9 - Patio"), [(-3, -43), (20, -43)], t.rng, "picket", 0.2)
    B.mailbox(t.k.of("Casa 9 - Patio").to(20, -47), 9)
    t.plants(["Oak0"], 2, 8, (0.8, 1.0), 9)
    t.plants(["Grass0", "Grass1", "Grass2", "Bush1"], 70)
    return t


def ten(k):
    """The house of the desert."""
    t = Lot(k, "Casa 10", 110)
    cactus(k.store)
    t.way([(22, -56), (22, -18)], 12, "sand")
    t.ring(-6, -6, 42, 30, adobe, 0, 40)
    t.thing("Patio", 33, 22, 0, B.tank, 9, 10, 18)
    t.put("Wreck2", 23, -28, 82, 0.03, r=8)
    q = t.k.of("Casa 10 - Arena")
    n = shapes.Noise(4, (9, 0.4), (3, 0.15))
    for x, y, rx, ry, z in ((-34, 8, 9, 15, 4.0), (23, -30, 9, 5, 1.6), (6, 34, 14, 6, 2.6)):  # The sand comes in
        shapes.heap(q, "sand", (x - rx, y - ry, x + rx, y + ry), lambda a, b, x=x, y=y, rx=rx, ry=ry, z=z: max(-0.5, z * (1 - ((a - x) / rx) ** 2 - ((b - y) / ry) ** 2) * (1 + 0.3 * n(a + b))), 1.8, 3, 0.05, 0)
        t.taken.append((x - rx, y - ry, x + rx, y + ry))
    t.put("Barrels", -20, 30, 0, r=3)
    t.plants(["Cactus0", "Cactus1", "Cactus2"], 8, 3, (0.7, 1.1), 4)
    t.plants(["Tuft0", "Tuft2", "Bush0"], 22)
    return t


def eleven(k):
    """The house that somebody defended. Since the city grew it is in Willow Park, between other houses: the pavement of the city (8 studs) ends at y=-47, its lamp is
    at x=29 and its tree at x=48, and the neighbours already have fences at the back (y=46) and in the west (x=-45) from y=-29 to 28."""
    t = Lot(k, "Casa 11", 111)
    g = t.k.of("Casa 11 - Suelo").ghost()
    g.box("smooth", 32, -47, -0.4, 42, 13, 0.05)  # Way of the car, as those of the neighbours
    g.box("smooth", -10.4, -47, -0.4, -5.6, -24.5, 0.04)
    shapes.disc(g, "dirt", 36.5, 3, 3.6, 0.07, 5, 0.4, 16)
    t.taken += [(31, -48, 43, 14), (-11, -48, -5, -22)]
    t.ring(-8, -14, 32, 46, H.long_house, 0, "grey", 41, 0.9)
    q = t.k.of("Casa 11 - Defensa")
    R.barricade(q.to(12, -36, 0, 0), 3, 24)
    t.taken.append((-2, -43, 30, -30))
    t.fence(q, [(-12, -39), (-44.5, -39), (-44.5, -30)], t.rng, "wire", 0.06)
    for path in ([(44, 46), (44, -30)], [(-45, 28.5), (-45, 46)]):
        planks(q, *path, t.rng)
    for x, y, yaw in ((-16.5, -30, 0), (0.5, -30, 0), (-30, -10, 90), (-30, 12, 90)):
        if "Sandbags" in k.store.props:
            t.put("Sandbags", x, y, yaw, r=4)
    t.thing("Defensa", 30, 28, 0, watch, 7)
    t.thing("Patio", 21.5, 4, -90, R.camp, 9, 4)
    t.thing("Patio", -13, -44, 0, B.mailbox, 2, 1)
    t.put("Trash1", 12, 38, 10, r=4)
    t.put("Palm1", -36, -24, 70, r=3, zone="Plantas")
    t.plants(["Tuft0", "Tuft1", "Tuft2", "Grass0"], 45)
    return t


def planks(k, a, b, rng, high=5.6):
    """A garden fence of upright boards, as those of the city."""
    long = math.dist(a, b)
    t = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    g = t.ghost()
    n = max(1, round(long / 8))
    for i in range(n + 1):
        g.box("stud_old", long * i / n - 0.25, -0.25, -0.6, long * i / n + 0.25, 0.25, high + 0.3)
    for z in (1.2, 4.2):
        g.box("stud_old", 0, 0.1, z, long, 0.35, z + 0.4)
    m = int(long / 1.05)
    for i in range(m):
        if rng.random() < 0.93:
            g.box("deck_wood", long * i / m + 0.04, -0.08, 0.1, long * (i + 1) / m - 0.04, 0.1, high + rng.uniform(-0.25, 0.15))
    t.collide(0, -0.3, 0, long, 0.35, high)


def watch(k, high=14):
    """A place to keep watch from, made of what there was."""
    g = k.ghost()
    for x in (-3.6, 3.6):
        for y in (-3.6, 3.6):
            k.beam("stud_old", (x, y, -0.8), (x, y, high + 8), 0.55)
    for a in range(4):
        q = g.to(0, 0, 0, a * 90)
        q.beam("stud_old", (-3.6, -3.6, 1), (3.6, -3.6, high - 1), 0.35)
    parts.plate(k, "deck_wood", -4.4, -4.4, 4.4, 4.4, high - 0.4, high, [(-1.7, -3.4, 1.7, 0.6)])
    parts.ladder(k, 0, -0.2, 0, high, 0, mat="stud_old")
    for a in range(4):
        q = k.to(0, 0, high, a * 90)
        for z in (0.1, 1.2, 2.3):
            q.ghost().box(("lap_grey", "deck_wood", "stud_old")[(a + int(z)) % 3], -4.3, -4.4, z, 4.3, -4.15, z + 0.95)
        q.collide(-4.4, -4.5, 0, 4.4, -4.1, 3.3)
    g.hexa("tin_rust", [(-5, -5, high + 7.2), (5, -5, high + 7.2), (5, 5, high + 8.6), (-5, 5, high + 8.6)], [(-5, -5, high + 7.35), (5, -5, high + 7.35), (5, 5, high + 8.75), (-5, 5, high + 8.75)])
    k.collide(-5, -5, high + 7.4, 5, 5, high + 8.4)
    k.put("AmmoBox", 3.0, 2.8, high, 20, 1, "loot")
    k.mark("Container", 3.0, 2.8, high, 20, prop="AmmoBox")


def stilts(k, seed=1):
    """A house of the swamp, over the water: 36 x 26."""
    h = House(k, 36, 26, look("shed", kind="batten", mat="lap_grey", rise=8, shape="gable-x", roof=("sheet", "tin_rust"), over=2.2), seed, high=11, base=5.6, broken=0.55, footing="stilts")
    h.casing = "trim_green"
    h.curtain = "curtain_b"
    h.room("lounge", 0, 0, 22, 26, "plank_wall", "floor_old", "plank_wall_dark").room("bed", 22, 0, 36, 15, "plank_wall", "floor_old", "plank_wall_dark").room("bath", 22, 15, 36, 26, "plank_wall", "floor_old", "plank_wall_dark")
    h.door("x", 0, 9, "DoorHome3").door("y", 22, 6, "DoorRoom2").door("y", 22, 20, "DoorRoom2")
    h.window("x", 0, (17, 29)).window("y", 0, (8, 19)).window("y", 36, 8).window("x", 26, (8, 29), h=4, sill=4.4)
    h.tear("x", 26, 14, 20, 0, 8)
    h.build()
    porch(h, 0, 0, 36, gate=9, deep=8)
    stovepipe(k, 4, 22, h.top, h.top + 7)
    rooms.furnish(h)
    return h


def twelve(k):
    """The house of the fisherman, in the swamp."""
    t = Lot(k, "Casa 12", 112)
    q = t.k.of("Casa 12 - Suelo")
    shapes.flat(q.ghost(), "mud", shapes.ragged(5, [(-44, -30, 1), (44, -30, 1), (44, 44, 1), (-44, 44, 1)], 3.0), -0.06, 0.03)
    t.way([(-13, -56), (-13, -44)], 11, "dirt_dark")
    t.ring(-4, -4, 36, 26, stilts, 0, 42, front=22)
    pier(t.k.of("Casa 12 - Muelle").to(-13, -19.5), 25, 6.5)
    pier(t.k.of("Casa 12 - Muelle").to(30, 40, 0, 0), 46, 5, 0.9, 4)
    t.taken += [(-18, -46, -8, -18), (26, -8, 34, 41)]
    if "LakeBoat" in k.store.props:
        t.put("LakeBoat", 37, 14, 90, 0.05, r=6)
    t.put("Barrels", -36, -14, 30, r=3)
    t.thing("Patio", 14, -34, 0, lambda z: z.put("Trash1", 0, 0, 0), 4)
    t.plants(["Oak1", "Oak0"], 4, 7, (0.8, 1.2), 7)
    t.plants(["Fern0", "Fern2", "Grass1", "Tuft1", "Bush2"], 75, scale=(0.9, 1.8))
    return t


def thirteen(k):
    """The house of the one that was ready for the end."""
    t = Lot(k, "Casa 13", 113)
    t.way([(-24, -56), (-24, -14)], 12, "lane_gravel")
    h = t.ring(12, -8, 44, 32, H.cottage, 0, "brown", 43, 0.3, 0, True)
    t.lot("Depósito", -27, 12, 0, 24, 20, H.shack, 5, "block", 31, 0.2, kind="store", wall="block", floor="slab")
    q = t.k.of("Casa 13 - Patio")
    g = q.ghost()
    for i in range(3):  # Panels that took the light of the sun
        x = -2 + i * 9
        for s in (-3, 3):
            q.beam("galva_old", (x + s, 36, -0.4), (x + s, 36, 4.6), 0.3)
        g.hexa("steel_light", [(x - 4, 33.4, 2.6), (x + 4, 33.4, 2.6), (x + 4, 38.6, 6.4), (x - 4, 38.6, 6.4)], [(x - 4, 33.3, 2.75), (x + 4, 33.3, 2.75), (x + 4, 38.5, 6.55), (x - 4, 38.5, 6.55)])
        for u in range(4):
            for v in range(3):
                a, b, c, d = x - 3.8 + u * 1.93, x - 3.8 + u * 1.93 + 1.8, v / 3 + 0.02, (v + 1) / 3 - 0.02
                p = lambda s, w: (s, 33.3 + 5.2 * w, 2.78 + 3.8 * w)
                g.mesh("blue_paint" if (u * v + i) % 7 else "glass_dark", [p(a, c), p(b, c), p(b, d), p(a, d)], [(0, 1, 2, 3)])
        q.collide(x - 4, 33.5, 2.4, x + 4, 38.5, 4.6)
    t.taken.append((-8, 32, 22, 40))
    if "Generator" in k.store.props:
        t.put("Generator", -36, -10, 90, r=5)
    for i in range(12):  # An antenna
        g.beam("galva_old", (39 + (0.6 if i % 2 else -0.6), 34, i * 3), (39 - (0.6 if i % 2 else -0.6), 34, i * 3 + 3), 0.12)
    for s in (-0.6, 0.6):
        g.beam("galva_old", (39 + s, 34, -0.5), (39 + s, 34, 38), 0.18)
    q.collide(38, 33.4, 0, 40, 34.6, 38)
    for z in (30, 33.5, 37):
        g.beam("galva_old", (36, 34, z), (42, 34, z), 0.12)
    t.taken.append((35, 31, 43, 37))
    t.fence(q, [(-14, -43), (43, -43), (43, 43), (-43, 43), (-43, -43), (-34, -43)], t.rng, "wire", 0.05)
    t.put("Wagon0", -24, -28, 176, 0.03, r=8)
    t.plants(["Pine0", "Pine1", "Pine2"], 6 + 4, 3, (0.9, 1.2), 5)
    t.plants(["Fern0", "Grass0", "Grass1", "Bush0"], 40)
    return t


def fourteen(k):
    """The refuge of the mountain, in the snow."""
    t = Lot(k, "Casa 14", 114, "snow_dirty")
    t.way([(-22, -56), (-22, -14)], 12, "snow_dirty")
    t.ring(10, -10, 34, 34, lodge, 0, "log", 44, 0.9)
    t.lot("Cobertizo", -28, 14, 0, 24, 20, H.shack, 5, "shed", 32, 0.4, 0.8, kind="shed")
    t.put("Pickup0", -22, -24, 172, 0.03, r=8)
    q = t.k.of("Casa 14 - Nieve")
    for x, y, rx, ry, z in ((-15, -26, 5, 9, 1.8), (36, 10, 6, 14, 2.4), (4, 34, 15, 6, 2.8), (32, -34, 9, 5, 1.6), (-38, -20, 5, 10, 1.7)):
        N.drift(q, x, y, rx, ry, z, int(x + 60))
        t.taken.append((x - rx, y - ry, x + rx, y + ry))
    t.put("FirewoodStack", -26, 38, 180, r=3)
    t.thing("Patio", 26, -30, 0, lambda z: z.put("FireBarrel", 0, 0, 0), 2)
    t.plants(["PineSnow0", "PineSnow1", "PineSnow2"], 12, 3, (0.8, 1.15), 5)
    t.plants(["Bush0", "Tuft0"], 10, scale=(0.6, 0.9))
    return t


LOTS = {1: (one, "farm"), 2: (two, "jungle"), 3: (three, "jungle"), 4: (four, "jungle"), 5: (five, "farm"), 6: (six, "jungle"), 7: (seven, "farm"), 8: (eight, "farm"), 9: (nine, "jungle"), 10: (ten, "farm"), 11: (eleven, "farm"), 12: (twelve, "jungle"), 13: (thirteen, "jungle"), 14: (fourteen, "snow")}


def build(k, *which):
    """The lots with those numbers, in rows, 130 studs apart; or all of them."""
    skin.leaves(k.store)
    F.props(k.store)
    N.props(k.store)
    R.props(k.store)
    which = [int(w) for w in which] or list(LOTS)
    n = 1 if len(which) == 1 else 4 if len(which) > 4 else len(which)
    out = {}
    for i, w in enumerate(which):
        x, y = ((i % n) - (n - 1) / 2) * 130, (((len(which) - 1) // n) / 2 - i // n) * 140
        out[w] = LOTS[w][0](k.to(x, y))
    return out
