"""The houses of the suburbs: few models, each one repeated with other colours. Those that are the same share their meshes, also when they look another way:
store.frames has where each one is. A lot is written in its own frame: 0, 0 is the middle of its edge at the road, and it goes to +y."""

import math

import numpy as np

import base  # noqa: F401
import bite
import facade as F
import generic as G
import house
import kit
import outskirts
import parts
import rooms
import shapes

FRONT = 22  # From the road to the front of a house: 8 of pavement and 14 of garden.
WALLS = ("paper_blue", "paper_rose", "paper_green", "paper_white")


def share(store, zone, k):
    if not hasattr(store, "frames"):
        store.frames = {}
    store.frames[zone] = k.m


def shared(h):
    for n in range(h.n):
        share(h.k.store, h.zone(n), h.k)
    return h


def slope(k, mat, x0, x1, y0, z0, y1, z1, thick=0.7, in0=0.0, in1=0.0):
    """One side of a roof, from its low edge at y0 to the high one at y1 > y0. in0, in1: how much shorter it is above, at each end."""
    q = [(x0, y0, z0), (x1, y0, z0), (x1 - in1, y1, z1), (x0 + in0, y1, z1)]
    k.ghost().hexa(mat, q, [(a, b, c + thick) for a, b, c in q])
    ang, long = math.atan2(z1 - z0, y1 - y0), math.hypot(z1 - z0, y1 - y0)
    m = np.eye(4)
    m[1:3, 1:3] = [[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]]
    k.to(0, y0, z0 + thick).collide(x0 + in0 * 0.5, 0, -thick, x1 - in1 * 0.5, long, 0, m)


def gable(k, w, d, z, skin, mat="tile_roof", e=3.0, rise=9.0):
    """A roof of two slopes over a box of w by d whose ridge goes along x."""
    low, high = z - 0.9, z + rise - 0.4
    slope(k, mat, -e, w + e, -e, low, d / 2, high)
    slope(k.to(w, d, 0, 180), mat, -e, w + e, -e, low, d / 2, high)
    for x0 in (-0.9, w + 0.1):
        k.ghost().prism(skin, [(-1, z - 0.4), (d + 1, z - 0.4), (d / 2, z + rise - 0.6)], "x", x0, x0 + 0.8)


def hipped(k, w, d, z, mat="tile_roof", e=3.0, rise=9.0):
    low, high, r = z - 0.9, z + rise, d / 2 + e - 0.3
    for t, a, b in ((k, w, d), (k.to(w, d, 0, 180), w, d)):
        slope(t, mat, -e, a + e, -e, low, b / 2, high, in0=r, in1=r)
    for t in (k.to(w, 0, 0, 90), k.to(0, d, 0, -90)):
        slope(t, mat, -e, d + e, -e, low, d / 2 - 0.3, high, in0=r, in1=r)


# ------------------------------------------------------------------------------- Models. x is the middle of the lot


def bungalow(k, name, skin, seed, hole=None):
    """Of generic.py: 46 by 38 with its garage at the right, without its garden."""
    return shared(G.bungalow(k, name, -34, FRONT, 0, skin, seed, hole, garden=False))


def craftsman(k, name, skin, seed, hole=None):
    """Narrow and deep, 36 by 46, with a porch as wide as the house."""
    w, d = 36, 46
    h = house.House(k, name, -14, FRONT, 0, w, d, (12.4,), skin, "paper_wall", 200 + seed)
    h.parapet, h.roof_mat, h.lit = 0, None, 0.2
    a, b, c = WALLS[seed % 4], WALLS[(seed + 1) % 4], WALLS[(seed + 2) % 4]
    h.room(0, "living", 0, 0, w, 17, floor="boards", wall=a)
    h.room(0, "kitchen", 0, 17, 16, 32, floor="checker", wall=b)
    h.room(0, "bedroom", 0, 32, 16, d, floor="carpet_sand", wall=c)
    h.room(0, "corridor", 16, 17, 22, d, floor="boards", wall=a, lamps=(1, 1))
    h.room(0, "bedroom", 22, 17, w, 31, floor="carpet_blue", wall=c)
    h.room(0, "bath", 22, 31, w, 39, floor="tile_floor", wall="tile_old")
    h.room(0, "storage", 22, 39, w, d, floor="lino")
    h.door(0, "x", 0, 18)
    h.open(0, "x", 17, 19, 4.6, 9.4)
    h.open(0, "x", 17, 8, 7, 9.6)
    h.door(0, "x", d, 19, 5, 9, "DoorWhite")
    h.door(0, "y", 22, 24.5)
    h.door(0, "y", 22, 35, leaf="DoorWhite", w=5.2)
    h.door(0, "y", 22, 42.5, leaf="DoorGrey", w=5.2)
    h.door(0, "y", 16, 39)
    for s, u in (("S", 8), ("S", 28), ("W", 8), ("W", 24.5), ("W", 39), ("E", 8), ("E", 24), ("N", 8)):
        h.window(0, s, u, 6, 5.6, 3.4)
    h.window(0, "E", 35, 3, 3, 6)
    h.build(rooms.furnish)
    f = h.floor(0)
    gable(f.to(w, 0, 0, 90), d, w, 12.4, skin, "roof_tar" if seed % 2 else "tile_roof", 2.8, 9.5)
    f.box("boards", -1, -9.5, -0.6, w + 1, -1, -0.02)
    slope(f, "roof_tar" if seed % 2 else "tile_roof", -2, w + 2, -10.6, 9.6, -1, 11.4, 0.6)
    for u in (0.4, 11.6, 24.4, 35.6):
        f.hexa("brick_brown", [(u - 1.3, -9.3, 0), (u + 1.3, -9.3, 0), (u + 1.3, -6.7, 0), (u - 1.3, -6.7, 0)], [(u - 0.9, -8.9, 3.4), (u + 0.9, -8.9, 3.4), (u + 0.9, -7.1, 3.4), (u - 0.9, -7.1, 3.4)])
        f.box("cabinet_white", u - 0.5, -8.5, 3.4, u + 0.5, -7.5, 9.9)
    for p, q in ((1.8, 10.2), (25.8, 34.2)):
        parts.rail(f, [(p - 0.8, -8.0), (q + 0.8, -8.0)], 0, 3, "cabinet_white", bars=2, posts=False)
    f.put("Couch" if seed % 2 else "Bench", 29, -2.6, 0, 0)
    f.box("brick_brown", w + 1, 6, -1, w + 4, 11, 24)  # The chimney
    f.box("brick_dark", w + 0.7, 5.7, 24, w + 4.3, 11.3, 24.8)
    if hole:
        bite.bite(h.k, [h.name + " P"], bite.crater(seed, *hole, 8), seed)
    return shared(h)


def villa(k, name, skin, seed, hole=None):
    """Two floors, 56 by 44, with an arch over its door and a garage for two cars."""
    w, d = 56, 44
    h = house.House(k, name, -39, FRONT + 2, 0, w, d, (13, 12.4), skin, "paper_white", 300 + seed)
    h.parapet, h.roof_mat, h.lit = 0, None, 0.25
    a, b = ("paper_white", "travertine", "paper_green")[seed % 3], WALLS[seed % 4]
    h.stair(42, 20, w, d, 0, 1, "boards_dark", "paper_white")
    h.room(0, "living", 0, 0, 30, 24, floor="parquet", wall=a)
    h.room(0, "kitchen", 0, 24, 30, d, floor="tile_floor", wall="paper_white")
    h.room(0, "lobby_house", 30, 0, w, 20, floor="marble_floor", wall=a)
    h.room(0, "bath", 30, 20, 42, d, floor="tile_floor", wall="tile_old")
    h.room(1, "bedroom", 0, 0, 30, 14, floor="carpet_sand", wall=b)
    h.room(1, "bedroom", 0, 14, 30, d, floor="carpet_wine", wall=WALLS[(seed + 1) % 4])
    h.room(1, "office", 30, 0, w, 20, floor="parquet", wall=a)
    h.room(1, "bath", 30, 20, 42, d, floor="tile_floor", wall="tile_old")
    h.door(0, "x", 0, 43, 9.6, 10, "DoorWood", both=True)
    h.open(0, "y", 30, 10, 9, 10.4)
    h.open(0, "x", 24, 8, 9, 10.4)
    h.door(0, "x", d, 21, 10, 9.4, "DoorWhite", both=True)
    for n in (0, 1):
        h.door(n, "x", 20, 49)
        h.door(n, "x", 20, 36, leaf="DoorWhite")
    h.door(1, "y", 30, 7)
    h.door(1, "y", 30, 17, 4.9)
    h.window(0, "S", 15, 12, 7.6, 2.4, kind="office")
    h.window(0, "W", 12, 8, 7, 2.6)
    h.window(0, "N", 8, 8, 5, 4.2)
    h.window(1, "S", 15, 10, 6.4, 3)
    h.window(1, "S", 43, 10, 6.4, 3)
    for s, u in (("W", 7), ("W", 30), ("N", 15), ("E", 10)):
        h.window(1, s, u, 7, 6, 3)
    h.window(1, "N", 36, 3, 3, 6)
    h.build(rooms.furnish)
    f = h.floor(1)
    hipped(f, w, d, 12.4, "tile_roof", 3.2, 9)
    F.bands(h, "stone", (1,), 0.35, 0.9)
    F.plinth(h, "stone_base", 1.8)
    e = h.floor(0)
    e.box("smooth", 34, -9, -1, 52, -1, -0.02)  # The porch, that is a balcony for the floor over it
    for u in (35.4, 50.6):
        e.box("stone", u - 1.1, -8.8, 0, u + 1.1, -6.6, 1)
        e.box(skin, u - 0.8, -8.5, 1, u + 0.8, -6.9, 11.4)
    e.box(skin, 34, -9, 11.4, 52, -1, 12.6)
    parts.rail(e, [(34.4, -1), (34.4, -8.6), (51.6, -8.6), (51.6, -1)], 12.6, 3, "steel_dark", bars=4, r=0.08)
    g = e.to(w + 1, 8, -0.1)  # The garage
    g.wall(skin, (0, 0.5), (24, 0.5), 0, 12, 1, [(2, 22, 0, 9.4)])
    g.wall(skin, (23.5, 1), (23.5, 28), 0, 12, 1, [(11, 16, 4, 8)])
    g.wall(skin, (24, 27.5), (0, 27.5), 0, 12, 1, [(15, 20.6, 0, 9.2)])
    parts.doorway(g.to(6.2, 27.5, 0), 5.6, 9.2, 1, "DoorGrey", 80)
    g.box("smooth", 0, 0, -0.4, 24, 28, 0.06)
    slope(g, "tile_roof", -0.4, 26, -2.4, 11.4, 29, 15.6)
    for x in (0.1, 23.1):
        g.ghost().prism(skin, [(0, 12), (28, 12), (28, 15.4)], "x", x, x + 0.8)
    g.ghost().box(skin, 0.1, 27.1, 12, 23.9, 27.9, 15.2)
    F.roll_door(g.to(12, 0.5, 0), 20, 9.4, (0.8, 0.1, 0.45)[seed % 3], "cabinet_white", "cabinet_white")
    g.put(("Wagon0", "Car2", "Car0")[seed % 3], 7, 14, 0.1, 180)
    g.put("Workbench", 17, 25, 0.1, 0)
    g.put("CratePile", 18, 14, 0.1, 30)
    g.mark("Loot", 13, 20, 0.1, 0, kind="tools")
    if hole:
        bite.bite(h.k, [h.name + " P"], bite.crater(seed, *hole, 9), seed)
    return shared(h)


def lobby_house(p):
    p.wall("Dresser", "NSEW")
    p.wall("Plant", "NSEW", n=2, corner=True)
    p.put("Rug1", p.cx, p.cy, 0, solid=False)
    p.mess(4, 0.4)
    p.loot("home")


rooms.RECIPES.update(lobby_house=lobby_house)


def townhouse(k, name, skin, seed, hole=None):
    """One of a row, 24 by 40 with two floors; the next one is at 26. x is its west wall."""
    w, d = 24, 40
    h = house.House(k, name, 1, FRONT, 0, w, d, (12.4, 12.4), skin, "paper_wall", 400 + seed)
    h.lit = 0.2
    a, b = WALLS[seed % 4], WALLS[(seed + 1) % 4]
    h.stair(10, 18, w, d, 0, 1, "boards_dark", "paper_white")
    h.room(0, "living", 0, 0, w, 18, floor="boards", wall=a)
    h.room(0, "kitchen", 0, 18, 10, d, floor="vinyl", wall=b)
    h.room(1, "bedroom", 0, 0, w, 11, floor="carpet_sand", wall=b)
    h.room(1, "corridor", 0, 11, w, 18, floor="boards", wall=a)
    h.room(1, "bath", 0, 18, 10, d, floor="tile_floor", wall="tile_old")
    h.door(0, "x", 0, 18)
    h.open(0, "x", 18, 5, 6, 9.6)
    h.door(0, "x", d, 5, leaf="DoorWhite")
    h.door(0, "x", 18, 17)
    h.door(1, "x", 18, 17)
    h.door(1, "x", 18, 5, leaf="DoorWhite")
    h.door(1, "x", 11, 6)
    h.window(0, "S", 7.5, 8, 6.4, 2.8)
    for u in (6, 18):
        h.window(1, "S", u, 6, 6.4, 3)
    h.window(1, "N", 5, 4, 3.6, 5)
    h.build(rooms.furnish)
    F.cornice(h, "cabinet_white", 0.8, 1.2, "SN")
    F.lintels(h, "S", (0, 1), "cabinet_white", 0.6, 0.3)
    f = h.floor(0)
    f.box("smooth", 13.4, -6, -0.6, 22.6, -1, -0.02)
    f.box("cabinet_white", 13, -6.4, 10.2, 23, -1, 10.9)
    for u in (13.8, 22.2):
        f.box("cabinet_white", u - 0.35, -6, 0, u + 0.35, -5.3, 10.2)
    F.roof(h, 400 + seed, 1, vents=1)
    if hole:
        bite.bite(h.k, [h.name + " P"], bite.crater(seed, *hole, 8), seed)
    return shared(h)


def trailer(k, name, skin, seed, hole=None):
    """A home on wheels that no longer goes anywhere: 46 by 15, over its skirt. x, y is its south west corner, its door looks to the south."""
    w, d = 46, 15
    h = house.House(k, name, 0, 0, 0, w, d, (10.6,), skin, "ply", 500 + seed, floor0=2.4)
    h.parapet, h.roof_mat, h.lit = 0.2, "steel_white", 0.2
    h.room(0, "caravan", 0, 0, 24, d, floor="lino", wall="ply", lamps=(1, 1))
    h.room(0, "bath", 24, 0, 32, 9, floor="tile_floor", wall="tile_old", lamps=(1, 1))
    h.room(0, "nothing", 24, 9, 32, d, floor="lino", wall="ply", lamps=(0, 0))
    h.room(0, "bedroom", 32, 0, w, d, floor="carpet_sand", wall=WALLS[seed % 4], lamps=(1, 1))
    h.door(0, "x", 0, 18, 4.9, 8, "DoorWhite")
    h.open(0, "y", 24, 12, 4.6, 8)
    h.door(0, "x", 9, 28, 4.6, 8, "DoorWhite")
    h.open(0, "y", 32, 12, 4.6, 8)
    for s, u, q in (("S", 7, 9), ("S", 39, 5), ("N", 13, 7), ("W", 7.5, 6), ("E", 7, 5)):
        h.window(0, s, u, q, 4, 3.4)
    h.build(rooms.furnish)
    f = h.floor(0)
    F.around(h, 0, ("sign_teal", "sign_orange", "sign_blue")[seed % 3], 1.6, 2.4, 0.06)
    F.around(h, 0, "steel_grey", 10.2, 11, 0.4)
    F.around(h, 0, "rust", -2.4, -0.2, 0.05)
    parts.stairs(f.to(18, -6.4, -2.3), 5, 2.2, 3.4, "boards", "boards", rails=(True, True), rail_mat="steel_grey")
    f.box("boards", 15.2, -3.2, -2.4, 20.8, -1, -0.05)
    F.awning(h, "S", 18, 14, 9.6, ("awning_green", "awning_tan", "awning_red")[seed % 3], 7, 1.6, torn=0.2)
    f.put("AcUnit", w - 6, d + 1, 4, 180)
    if hole:
        bite.bite(h.k, [h.name + " P"], bite.crater(seed, *hole, 7), seed)
    return shared(h)


def caravan(p):
    p.wall("KitchenRun", "NW", corner=True) or p.wall("Stove", "NSEW", corner=True)
    p.wall("HomeFridge", "NSEW", corner=True)
    p.wall("Couch", "SWEN")
    p.mess(3, 0.4)
    p.loot("food")
    p.loot("home")


rooms.RECIPES.update(caravan=caravan)


# ------------------------------------------------------------------------------- Gardens


def props(store):
    if "Shed" in store.props:
        return
    outskirts.props(store)
    p = kit.prop(store, "Shed")  # 12 by 9, open; it looks to -y
    for a, b, holes in (((-6, -4.4), (6, -4.4), [(3.4, 8.6, 0, 7.6)]), ((5.9, -4.5), (5.9, 4.5), ()), ((6, 4.4), (-6, 4.4), ()), ((-5.9, 4.5), (-5.9, -4.5), ())):
        p.wall("planks_old", a, b, 0, 8, 0.25, holes)
    p.box("boards_dark", -6.2, -4.6, -0.3, 6.2, 4.6, 0.12)
    g = p.ghost()
    for s in (-1, 1):
        q = [(-6.8, s * 5.4, 7.4), (6.8, s * 5.4, 7.4), (6.8, 0, 10.6), (-6.8, 0, 10.6)]
        q = q if s < 0 else [q[1], q[0], q[3], q[2]]
        g.hexa("corrugated_rust", q, [(a, b, c + 0.2) for a, b, c in q])
    for x in (-6, 5.8):
        g.prism("planks_old", [(-4.5, 8), (4.5, 8), (0, 10.5)], "x", x, x + 0.2)
    p.collide(-6.4, -5, 8, 6.4, 5, 9.6)
    p = kit.prop(store, "Swing")  # Two seats, one of which hangs from one side: 14 wide
    g = p.ghost()
    for x in (-6.5, 6.5):
        for y in (-3, 3):
            g.rod("sign_red", (x, y, 0), (x, 0, 9), 0.16, sides=6)
    g.rod("sign_yellow", (-6.5, 0, 9), (6.5, 0, 9), 0.18, sides=6)
    for x, low in ((-3, 2.0), (3, 0.3)):
        g.rod("steel_grey", (x - 0.8, 0, 9), (x - 0.8, 0, 2.0), 0.05, sides=4)
        g.rod("steel_grey", (x + 0.8, 0, 9), (x + 0.8, 0, max(low, 1.1)), 0.05, sides=4)
        g.hexa("sign_blue", [(x - 1, -0.45, 2.0), (x + 1, -0.45, low), (x + 1, 0.45, low), (x - 1, 0.45, 2.0)], [(x - 1, -0.45, 2.15), (x + 1, -0.45, low + 0.15), (x + 1, 0.45, low + 0.15), (x - 1, 0.45, 2.15)])
    for x in (-6.5, 6.5):
        p.collide(x - 0.3, -3, 0, x + 0.3, 3, 5)
    p = kit.prop(store, "Grill")
    g = p.ghost()
    for a in (0.5, 2.6, 4.7):
        g.rod("steel_dark", (math.cos(a) * 1.0, math.sin(a) * 1.0, 0), (math.cos(a) * 0.4, math.sin(a) * 0.4, 2.4), 0.08, sides=5)
    g.lathe("sign_red", 0, 0, [(0.2, 2.0), (1.0, 2.4), (1.2, 3.1), (1.0, 3.9), (0.1, 4.3)], 14)
    p.collide(-1, -1, 0, 1, 1, 4)
    p = kit.prop(store, "Lounger")  # By a pool; its head is at +y
    g = p.ghost()
    g.box("cabinet_white", -1.2, -3.2, 1.0, 1.2, 1.2, 1.25)
    g.beam("cabinet_white", (0, 1.2, 1.15), (0, 3.2, 2.9), 2.4, 0.25)
    for x in (-1, 1):
        for y in (-2.8, 1.0):
            g.box("cabinet_white", x - 0.12, y - 0.12, 0, x + 0.12, y + 0.12, 1.0)
    p.collide(-1.2, -3.2, 0, 1.2, 1.6, 1.25)


def yard(k, name, wide, deep, seed, drive=22, door=-15, body=(-36, 34), last=False, first=True, pool=False):
    """Path, way of the garage, trees, letter box, shed and fences. body: from where to where the house goes; drive, door: the middle of its garage and door."""
    props(k.store)
    q = k.of(name).to(0, 0, 0.6)
    share(k.store, name, k)
    rng = np.random.default_rng(900 + seed)
    g = q.ghost()
    g.box("smooth", door - 2.4, 7.5, -0.1, door + 2.4, FRONT, 0.04)
    if drive is not None:
        g.box("smooth", drive - 8, 0, -0.1, drive + 8, FRONT + 8, 0.05)
        shapes.disc(g, "road_bad", drive, 14, 3, 0.06, seed, 0.4, 14)
    q.put("MailPost", door + 5, 6.4, 0, 0)
    q.put(("Palm0", "StreetTree", "Palm1", "StreetTree")[seed % 4], body[0] + 4 if door > body[0] + 9 else body[0] + 14, 14, 0, seed * 50)
    for x in (body[0] + 8, body[0] + 26):
        if abs(x - door) > 4:
            q.put("Shrub", x, FRONT - 3.4, 0, rng.uniform(0, 360), rng.uniform(0.7, 1))
    back = FRONT + 47
    if deep - back > 11:
        q.put("Shed", body[1] - 12, deep - 7, 0, 0)
        q.put(("Swing", "Grill", "Swing", "Lounger")[seed % 4], body[0] + 12, deep - 7, 0, (0, 90, 0, 60)[seed % 4])
        if not pool:
            q.put("StreetTree", (body[0] + body[1]) / 2 - 5, deep - 6, 0, seed * 77)
            rooms.litter(q, rng, body[0] + 4, back + 2, body[1] - 20, deep - 3, 4, z=0.03)
        q.mark("Loot", body[1] - 12, deep - 8, 0.2, 0, kind="tools")
    q.put("TrashBin", (drive or 0) + 10, 10.5, 0, 0)
    if seed % 3 == 0 and drive is not None:
        q.put(("Car3", "Wagon1", "Pickup0")[seed // 3 % 3], drive, 13, 0.05, 180 + rng.uniform(-4, 4))
    lines = [((wide / 2, deep), (-wide / 2, deep))]
    if first:
        lines.append(((-wide / 2, deep), (-wide / 2, FRONT + 4)))
    if last:
        lines.append(((wide / 2, FRONT + 4), (wide / 2, deep)))
    for (ax, ay), (bx, by) in lines:
        planks(q.to(ax, ay, 0, math.degrees(math.atan2(by - ay, bx - ax))), math.hypot(bx - ax, by - ay), rng)
    q.mark("Zombies", door, 14, 0, 0, count=2)


def planks(t, long, rng, high=5.6, mat="planks_old", keep=0.85):
    """A fence of wood, some of whose panels fell."""
    n = max(1, round(long / 9))
    p = long / n
    for i in range(n + 1):
        t.ghost().box("boards_dark", i * p - 0.25, -0.25, 0, i * p + 0.25, 0.25, high + 0.4)
    for i in range(n):
        if rng.random() > keep:
            if rng.random() < 0.6:
                t.ghost().box(mat, i * p + 0.4, 0.8, 0.02, i * p + p - 0.4, high, 0.2)
            continue
        t.ghost().box(mat, i * p + 0.25, -0.1, 0.3, i * p + p - 0.25, 0.1, high)
        t.ghost().box("boards_dark", i * p, -0.2, high - 1.2, i * p + p, 0.2, high - 0.8)
        t.collide(i * p, -0.2, 0, i * p + p, 0.2, high)
