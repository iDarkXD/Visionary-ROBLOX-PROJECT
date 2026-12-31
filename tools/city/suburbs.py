"""The south of the city, that is where people lived: Willow Park with its small houses, the gated estate of Las Palmas, the garden apartments, the terraced
houses of Laurel Court and the Sunnyside trailer park. The models are in dwellings.py and the streets in plan.py."""

import math

import numpy as np

import base  # noqa: F401
import civic
import dwellings as D
import generic as G
import homes
import house
import parts
import plan as P
import rooms
import shapes
import strips
import yards

GATES = []  # Ways of the garages, for the lamps and trees of the street to leave them free: x, y, radius.
POOL = (228, -756, 276, -732)
POOLS = [(239, -584, 263, -574), (505, -584, 529, -574), (239, -900, 263, -890), (416, -900, 440, -890)]  # Of the villas
METRO = (P.METRO_EXIT[0] - 30, P.METRO_EXIT[1] - 30, P.METRO_EXIT[0] + 30, P.METRO_EXIT[1] + 30)
SHAFT = (min(p[0] for p in P.METRO_SHAFT), min(p[1] for p in P.METRO_SHAFT), max(p[0] for p in P.METRO_SHAFT), max(p[1] for p in P.METRO_SHAFT))
HOLES = [POOL, *POOLS, SHAFT]
CLEAR = [(306, -562, 374, -536)]
SKINS = ("stucco_yellow", "stucco_teal", "stucco_rose", "stucco_cream", "stucco_sand", "stucco_white")
MODELS = {  # function, middle of the garage, of the door, from where to where it goes
    "B": (D.bungalow, 23, -15, (-35, 34)), "C": (D.craftsman, -27, 4, (-15, 26)), "V": (D.villa, 30, 4, (-40, 42)),
}
count = {}


def lot(k, estate, what, x, y, yaw, wide, deep, last=False, first=True, skin=None, hole=None, pool=False):
    """what: letter of the model and number of its seed, "X" for one that burnt down, "-" for a lot where nobody built."""
    n = count[estate] = count.get(estate, 0) + 1
    t = k.to(x, y, 0, yaw)
    if what == "-":
        q = t.of(f"{estate} jardín {n}").to(0, 0, 0.6)
        q.ghost().box("soil", -wide / 2 + 3, 10, -0.1, wide / 2 - 3, deep - 3, 0.03)
        for u, v, name in ((-12, 40, "Pallet"), (9, 46, "CratePile"), (-6, 26, "Barrier"), (16, 28, "Shrub")):
            q.put(name, u, v, 0.03, u * 9)
        return
    if what == "X":
        homes.burnt(k, *(t.m @ np.array([-20, D.FRONT, 0, 1]))[:2], yaw, f"{estate} {n} P1")
        drive, door, body = None, 0, (-22, 28)
        seed = 5
    else:
        make, drive, door, body = MODELS[what[0]]
        seed = int(what[1:])
        make(t, f"{estate} {n}", skin or SKINS[(n * 2 + n // 5) % len(SKINS)], seed, hole)
        gx, gy = (t.m @ np.array([drive, 3, 0, 1]))[:2]
        GATES.append((gx, gy, 11))
    D.yard(t, f"{estate} jardín {n}", wide, deep, seed + (4 if last else 0) + (0 if what[0] == "B" else 1), drive, door, body, last, first, pool)


def row(k, estate, models, x0, x1, y, yaw, deep, holes=()):
    """Houses side by side along x, between x0 and x1; their fronts are at y and look to the south (yaw 0) or to the north (180)."""
    wide = (x1 - x0) / len(models)
    for i, what in enumerate(models):
        at = x0 + wide * (i + 0.5) if yaw == 0 else x1 - wide * (i + 0.5)
        lot(k, estate, what, at, y, yaw, wide, deep, i == len(models) - 1, hole=dict(holes).get(i))


def willow_park(k):
    e = "Willow Park"
    a, b = -652, -254
    row(k, e, ("B1", "C2", "B3", "C1", "B2"), a, b, -716, 0, 78)
    row(k, e, ("C1", "B2", "C3", "B1", "C2"), a, b, -560, 180, 78, ((1, (40, 34, 11)),))
    row(k, e, ("C3", "B3"), -206, -28, -716, 0, 78)
    row(k, e, ("B2", "C1"), -206, -28, -560, 180, 78)
    row(k, e, ("C2", "B1"), a, -492.8, -748, 180, 83)
    row(k, e, ("C1",), -344, -254, -748, 180, 83)
    row(k, e, ("B1", "C3"), a, -492.8, -914, 0, 83)
    row(k, e, ("B3", "B2"), -492.8, -333.6, -914, 0, 65)
    row(k, e, ("C2",), -333.6, b, -914, 0, 83)
    row(k, e, ("C3", "X", "B2", "C1", "B3"), a, b, -1124, 0, 89)
    row(k, e, ("B1", "C2", "B3", "C2", "B1"), a, b, -946, 180, 89, ((3, (4, 10, 12)),))
    row(k, e, ("B2", "C3"), -206, -28, -1124, 0, 89)
    row(k, e, ("C1", "B3"), -206, -28, -946, 180, 89)
    q = k.of("Willow Park rincón").to(-463, -795, 0.6)  # Beside the house that was already there
    for u, v, name in ((-14, 8, "StreetTree"), (8, -14, "StreetTree"), (-8, -22, "Shrub"), (12, 14, "Bench"), (-4, 26, "Shrub")):
        q.put(name, u, v, 0, u * 7)
    # The park, with its playground and its court
    yards.park(k, "Parque Willow", -206, -906, -28, -826, 301)
    c = k.of("Parque Willow juegos").to(-72, -787, 0.62)
    civic.playground(c)
    c = k.of("Parque Willow juegos").to(-158, -787, 0.64)
    c.box("road", -44, -26, -0.5, 44, 26, 0)
    civic.court(c, 40, 22, "paint_white")
    for s in (-1, 1):
        hoop(c.to(s * 41, 0, 0, 90 * s))
    b = k.of("Parque Willow juegos").to(-117, -760, 0.6)
    b.box("stone_base", -13, -0.7, 0, 13, 0.7, 4.4)
    b.text("paint_white", "WILLOW PARK", 0, 0.72, 1.5, 2.2, 180)


def hoop(t):
    """It stands at the origin and its ring goes to +y."""
    t.box("steel_grey", -0.3, -0.3, 0, 0.3, 0.3, 11)
    t.ghost().beam("steel_grey", (0, 0, 11), (0, 3, 11.6), 0.35)
    t.ghost().box("cabinet_white", -3, 3, 9.6, 3, 3.25, 13.4)
    shapes.ring(t.ghost(), "sign_orange", 0, 4.4, 0.85, 1.0, 10, 10.15, 14)


def pool(k, box, seed, deep=5, water=True):
    """A basin of tiles in a hole of the ground, with some green water left. It has steps at one end, for whoever falls in."""
    x0, y0, x1, y1 = box
    q = k.to(0, 0, 0.6)
    q.box("tile_metro", x0, y0, -deep - 1, x1, y1, -deep)
    for a in ((x0 - 1, y0 - 1, x1 + 1, y0), (x0 - 1, y1, x1 + 1, y1 + 1), (x0 - 1, y0, x0, y1), (x1, y0, x1 + 1, y1)):
        q.box("tile_metro", a[0], a[1], -deep - 1, a[2], a[3], 0.02)
        q.box("stone", a[0] - 0.4, a[1] - 0.4, 0.02, a[2] + 0.4, a[3] + 0.4, 0.3)
    for i in range(4):
        q.box("tile_metro", x0, y0, -deep, x0 + 2 + i * 1.8, y1, -1 - i * 1.05)
    if water:
        q.ghost().box("murk", x0 + 0.05, y0 + 0.05, -deep + 0.5, x1 - 0.05, y1 - 0.05, -deep + 1.3)
    rng = np.random.default_rng(seed)
    rooms.litter(q, rng, x0 + 9, y0 + 1, x1 - 1, y1 - 1, 5, z=-deep + 1.32 if water else -deep + 0.02)


def estate_wall(k, a, b, gaps=()):
    """With its pillars. gaps: from where to where it is open, along it."""
    long = math.dist(a, b)
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    n = max(1, round(long / 88))
    for i in range(n):
        s0, s1 = long * i / n, long * (i + 1) / n
        t = k.of(f"Las Palmas muro {int(a[0])} {int(a[1])} {i}").to(a[0], a[1], 0.6, ang)
        parts_ = [(s0, s1)]
        for g0, g1 in gaps:
            parts_ = [r for p, q in parts_ for r in ((p, min(q, g0)), (max(p, g1), q)) if r[1] - r[0] > 0.5]
        for p, q in parts_:
            t.box("stucco_cream", p, -0.6, 0, q, 0.6, 8)
            t.ghost().box("tile_roof", p, -1.1, 8, q, 1.1, 8.6)
            m = max(1, round((q - p) / 22))
            for j in range(m + 1):
                u = p + (q - p) * j / m
                t.box("stucco_cream", u - 1, -1, 0, u + 1, 1, 9.2)
                t.ghost().box("stone", u - 1.3, -1.3, 9.2, u + 1.3, 1.3, 9.8)


def las_palmas(k):
    """X 30 to 650. Two lanes from west to east joined by three; the villas are around, and in the middle there is the club."""
    e = "Las Palmas"
    x0, x1, y0, y1 = 30, 650, -906, -568
    q = k.of("Las Palmas calles").to(0, 0, 0.6)
    lanes = ((x0 + 4, -682, x1 - 4, -658), (x0 + 4, -816, x1 - 4, -792), (118, -792, 142, -682), (538, -792, 562, -682), (328, -658, 352, -558))
    for i, a in enumerate(lanes):
        g = k.of(f"Las Palmas calles {i % 3}").to(0, 0, 0.6)
        n = max(1, round((a[2] - a[0]) / 110))
        for j in range(n):
            u0, u1 = a[0] + (a[2] - a[0]) * j / n, a[0] + (a[2] - a[0]) * (j + 1) / n
            g.box("road", u0, a[1], -0.4, u1, a[3], 0.05)
    for y in (-670, -804):
        parts.dashed(q.ghost(), "paint_yellow", (150, y), (530, y), 0.4, 5, 7, 0.08)
    wide = 88.5
    for i in range(7):  # The north, with the gate in the middle; and the south, whose fourth has the way out on foot
        cx = x0 + wide * (i + 0.5)
        if i != 3:
            lot(k, e, f"V{(1, 2, 3, 0, 2, 1, 3)[i]}", cx, -658, 0, wide, 88, i == 2, hole=(50, 6, 12) if i == 5 else None, pool=i in (2, 5))
        lot(k, e, f"V{(3, 1, 2, 1, 3, 2, 1)[i]}", cx, -816, 180, wide, 88, i == 0, hole=(8, 40, 12) if i == 3 else None, pool=i in (2, 4))
    lot(k, e, "V2", 118, -737, 90, 108, 86, True)
    lot(k, e, "V3", 562, -737, -90, 108, 86, True)
    for i, b in enumerate(POOLS):
        pool(k.of(f"Las Palmas piscina {i + 1}"), b, 40 + i, 4.4, i != 2)
    # The wall, open at the gate and where something went through it
    estate_wall(k, (x0, y1), (x1, y1), ((290, 330),))
    estate_wall(k, (x1, y1), (x1, y0))
    estate_wall(k, (x1, y0), (x0, y0), ((296, 324),))
    estate_wall(k, (x0, y0), (x0, y1))
    r = k.of("Las Palmas muro roto").to(340, y0, 0.6)
    rng = np.random.default_rng(8)
    for i in range(12):
        shapes.chunk(r, rng, ("stucco_cream", "rubble")[i % 2], rng.uniform(-13, 13), rng.uniform(-6, 5), 0, rng.uniform(1, 2.8))
    gate(k.of("Las Palmas entrada").to(340, y1, 0.6))
    club(k)
    GATES.append((340, -555, 26))


def gate(t):
    """The road enters along y through the origin."""
    t.box("stone_base", -3, -26, 0, 3, -10, 0.5)
    t.wall("stucco_cream", (-2.6, -24), (2.6, -24), 0.5, 10, 0.5, [(1.2, 4, 3.4, 8)])
    t.wall("stucco_cream", (2.4, -23.8), (2.4, -13), 0.5, 10, 0.5, [(1, 5, 0, 8), (6, 9.6, 3.4, 8)])
    t.wall("stucco_cream", (2.6, -12.8), (-2.6, -12.8), 0.5, 10, 0.5, [(1.2, 4, 3.4, 8)])
    t.wall("stucco_cream", (-2.4, -13), (-2.4, -23.8), 0.5, 10, 0.5, [(1.2, 9.6, 3.4, 8)])
    F_roof = t.to(-2.6, -24, 0)
    D.hipped(F_roof, 5.2, 11.2, 10, "tile_roof", 1.6, 3)
    t.put("SwivelChair", -0.8, -17, 0.5, 40)
    t.mark("Loot", 0.8, -15, 0.5, 0, kind="supplies")
    for s in (-1, 1):
        t.box("steel_yellow", s * 3.8 - 0.4, -10.4, 0, s * 3.8 + 0.4, -9.6, 3.4)
        t.ghost().beam("sign_white" if s < 0 else "sign_red", (s * 3.8, -10, 3), ((s * 11, -10, 10.5) if s > 0 else (s * 14, -11, 0.4)), 0.35)
        t.box("stucco_cream", s * 20 - 2, -2, 0, s * 20 + 2, 2, 13)
        t.ghost().box("tile_roof", s * 20 - 2.8, -2.8, 13, s * 20 + 2.8, 2.8, 14)
        c = t.to(s * 33, 2.4, 0)
        c.box("stone_base", -12, -0.8, 0, 12, 0.8, 7)
        c.text("paint_white", "LAS PALMAS", 0, 0.82, 4, 2.1, 180)
        c.text("paint_white", "ESTATES", 0, 0.82, 1.7, 1.5, 180)
        for i in range(3):
            t.put(f"Palm{i}", s * (24 + i * 10), -8 - i * 3, 0, i * 80)


def club(k):
    """Its house, the pool, a court of tennis and a garden, between the lanes."""
    x, y = 300, -780
    h = house.House(k, "Las Palmas club", x, y, 0, 84, 48, (16,), "stucco_white", "paper_white", 71)
    h.parapet, h.roof_mat, h.lit = 0, None, 0.35
    h.room(0, "hall_office", 0, 0, 44, 28, floor="marble_floor", wall="travertine", clear=13)
    h.room(0, "gym", 44, 0, 84, 28, floor="parquet", wall="paper_white", clear=13)
    h.room(0, "cafe", 0, 28, 44, 48, floor="checker", wall="paper_blue", clear=13)
    h.room(0, "toilets", 44, 28, 64, 48, floor="tile_floor", wall="tile_old", clear=13)
    h.room(0, "storage", 64, 28, 84, 48, floor="smooth", clear=13)
    h.door(0, "x", 0, 22, 10, 10, "DoorWhite", both=True)
    h.door(0, "x", 48, 12, 10, 10, "DoorWhite", both=True)
    h.door(0, "y", 44, 12, leaf="DoorWood")
    h.open(0, "x", 28, 12, 10, 11)
    h.door(0, "x", 28, 54, leaf="DoorWhite")
    h.door(0, "x", 28, 74, leaf="DoorGrey")
    h.door(0, "y", 84, 38, leaf="DoorGrey")
    for s, u in (("S", 8), ("S", 36), ("S", 54), ("S", 72), ("N", 30), ("W", 14), ("W", 38), ("E", 14)):
        h.window(0, s, u, 9, 8, 3, kind="office")
    h.build(rooms.furnish)
    f = h.floor(0)
    D.hipped(f, 84, 48, 16, "tile_roof", 3.4, 11)
    f.box("smooth", 4, -9, -1, 40, -1, -0.02)
    f.box("stucco_white", 4, -9, 12.4, 40, -1, 13.6)
    for u in (5.4, 14, 30, 38.6):
        f.box("stone", u - 0.8, -8.6, 0, u + 0.8, -7, 12.4)
    f.text("mullion_dark", "LAS PALMAS CLUB", 22, -9.02, 12.5, 1.05, deep=0.12)
    q = k.of("Las Palmas jardín del club").to(0, 0, 0.6)
    q.ghost().box("pavement", POOL[0] - 12, POOL[1] - 10, -0.1, POOL[0] - 1, POOL[3] + 10, 0.02)
    for a in ((POOL[0] - 1, POOL[1] - 10, POOL[2] + 12, POOL[1] - 1), (POOL[0] - 1, POOL[3] + 1, POOL[2] + 12, POOL[3] + 10), (POOL[2] + 1, POOL[1] - 1, POOL[2] + 12, POOL[3] + 1)):
        q.ghost().box("pavement", a[0], a[1], -0.1, a[2], a[3], 0.02)
    pool(k.of("Las Palmas jardín del club"), POOL, 39)
    for i in range(5):
        q.put("Lounger", POOL[0] + 5 + i * 9.5, POOL[3] + 6, 0.02, (0, 8, -20, 170, 5)[i])
    for i, (u, v) in enumerate(((222, -770), (286, -720), (222, -716), (300, -716), (400, -700), (158, -700), (158, -778), (520, -698), (400, -782), (520, -780))):
        q.put(f"Palm{i % 3}", u, v, 0, i * 70)
    for i, u in enumerate(range(166, 530, 40)):  # Along the lanes
        for v in (-686, -788):
            if v == -686 or not 290 < u < 396:
                q.put(f"Palm{(i + (v < -700)) % 3}", u, v, 0, i * 33 + v)
    for u in (100, 250, 430, 590):
        q.put("LampPost", u, -655.5, 0, 0)
        q.put("LampPost", u, -818.5, 0, 180)
    for u, v, a in ((215, -744, 90), (292, -744, -90), (396, -742, -90), (180, -712, 0)):
        q.put("Bench", u, v, 0.02, a)
    c = q.to(463, -738, 0.02)
    c.box("sign_green", -52, -32, -0.5, 52, 32, 0.02)
    g = c.ghost()
    for v in (-18, -13.5, 13.5, 18):
        parts.line(g, "paint_white", (-39, v), (39, v), 0.4, 0.05)
    for u in (-39, -21, 21, 39):
        w = 18 if abs(u) == 39 else 13.5
        parts.line(g, "paint_white", (u, -w), (u, w), 0.4, 0.05)
    parts.line(g, "paint_white", (-21, 0), (21, 0), 0.4, 0.05)
    c.box("steel_grey", -0.2, -20, 0, 0.2, -19.6, 3.6)
    c.box("steel_grey", -0.2, 19.6, 0, 0.2, 20, 3.6)
    c.box("cabinet_white", -0.08, -19.6, 3.0, 0.08, 6, 3.5)
    c.ghost().beam("cabinet_white", (0, 6, 3.3), (0, 19.6, 0.4), 0.15, 0.5)
    yards.fence(c, (-52, -32), (52, -32), 9, (0.4, 0.55))
    yards.fence(c, (52, 32), (-52, 32), 9)
    yards.fence(c, (52, -32), (52, 32), 9)
    q.mark("Zombies", 250, -726, 0, 0, count=5)
    q.mark("Loot", 440, -712, 0.1, 0, kind="clothes")


def apartments(k):
    """Willowbrook: four blocks of three floors around their car park."""
    for i, (side, x, y, seed, skin) in enumerate((("N", 690, -640, 31, "stucco_sand"), ("N", 868, -640, 32, "stucco_rose"), ("S", 690, -898, 32, "stucco_sand"), ("S", 868, -898, 31, "stucco_rose"))):
        h = G.flats(k, f"Willowbrook {i + 1}", *G.spot(side, x, y, 84, 62), 84, 62, (13, 12, 12), skin, "stucco", seed, 2, (), (("corner", "SE", 1, 18, 9),) if i == 3 else (), words=None)
        D.shared(h)
    yards.parking(k, "Willowbrook aparcamiento", 700, -800, 944, -676, 310, "x", 0.4, lamps=True)
    k.of("Willowbrook aparcamiento").to(0, 0, 0.6).box("road", 944, -750, -0.4, 984, -726, 0.05)
    GATES.append((987, -738, 16))
    c = k.of("Willowbrook jardín").to(821, -611, 0.62)
    civic.playground(c)
    q = k.of("Willowbrook jardín").to(0, 0, 0.6)
    for i, (u, v) in enumerate(((800, -870), (842, -880), (820, -840), (792, -820), (850, -826), (680, -620), (964, -600), (964, -860), (680, -870))):
        q.put(("Palm0", "StreetTree", "Shrub", "StreetTree", "Palm1")[i % 5], u, v, 0, i * 60)
    q.put("Grill", 830, -860, 0, 0)
    q.put("Bench", 818, -856, 0, 180)
    q.put("Dumpster", 688, -660, 0, 90)
    q.put("Dumpster", 688, -815, 0, 90)
    for a, b in (((790, -898), (852, -898)),):
        yards.fence(q, a, b, 7, (0.4, 0.6))
    q.mark("Zombies", 820, -660, 0, 0, count=5)
    s = q.to(958, -716, 0, 90)
    s.box("stone_base", -10, -0.7, 0, 10, 0.7, 5)
    s.text("paint_white", "WILLOWBROOK", 0, -0.72, 1.8, 2, 0)


def laurel_court(k):
    """Three rows of terraced houses with a playground, and the shops of the corner."""
    skins = ("brick_red", "stucco_cream", "brick_tan", "stucco_teal", "brick_brown", "stucco_yellow")
    n = 0
    for x, y, yaw in ((388, -946, 180), (574, -946, 180), (232, -1124, 0)):
        for i in range(6):
            n += 1
            at = x + i * 26 if yaw == 0 else x - i * 26
            t = k.to(at, y, 0, yaw)
            D.townhouse(t, f"Laurel Court {n}", skins[(n * 5 + n // 6) % 6], (1, 2, 1, 2, 1, 2)[i], (12, 2, 9) if n == 9 else None)
            yard = f"Laurel Court jardín {n}"
            q = t.of(yard).to(0, 0, 0.6)
            D.share(k.store, yard, q)
            D.props(k.store)
            q.ghost().box("smooth", 14, 7.5, -0.1, 22, D.FRONT - 6, 0.04)
            q.put("TrashBin", 4, 11, 0, 0)
            q.put("MailPost", 11, 7, 0, 0)
            if i % 2:
                q.put("Shrub", 6, 16, 0, 40 * i, 0.8)
            rng = np.random.default_rng(i % 2)
            D.planks(q.to(0, 63, 0, 90), 25, rng)
            D.planks(q.to(0, 88, 0), 26, rng, keep=0.7)
            q.put(("Grill", "Lounger")[i % 2], 12, 76, 0, 30)
            if i == 5:
                D.planks(q.to(26, 63, 0, 90), 25, rng)
    c = k.of("Laurel Court juegos").to(440, -1076, 0.62)
    civic.playground(c)
    c = k.of("Laurel Court juegos").to(530, -1076, 0.64)
    c.box("road", -44, -28, -0.5, 44, 28, 0)
    civic.court(c, 40, 24, "paint_yellow")
    for s in (-1, 1):
        hoop(c.to(s * 41, 0, 0, 90 * s))
    q = k.of("Laurel Court juegos").to(0, 0, 0.6)
    for i, (u, v) in enumerate(((404, -1048), (480, -1108), (404, -1108), (480, -1044), (586, -1044))):
        q.put("StreetTree", u, v, 0, 50 * i)
    q.mark("Zombies", 480, -1080, 0, 0, count=5)
    strips.strip(k, "Laurel Market", 200, -1026, 180, ("store", "laundry", "cafe", "salon"), 36, 48, "stucco_sand", 3, "LAUREL MARKET")
    yards.parking(k, "Laurel Market aparcamiento", 40, -1016, 206, -956, 320, "x", 0.35)
    k.of("Laurel Market aparcamiento").to(0, 0, 0.6).box("road", 112, -957, -0.4, 136, -946, 0.05)
    GATES.append((124, -943, 16))
    yards.court(k, "Laurel Market detrás", 40, -1114, 206, -1080, 321, yards.BACK, 7)


def shaft_edges(s):
    """The ground is open in a straight square around the stairs of the metro, that are turned: this fills its four corners."""
    c = P.METRO_SHAFT
    for (ax, ay), (bx, by) in zip(c, c[1:] + c[:1]):
        corner = next((x, y) for x, y in ((ax, by), (bx, ay)) if x in SHAFT[::2] and y in SHAFT[1::2])
        s.ghost().prism("pavement", [(ax, ay), (bx, by), corner], "z", -2.6, 0.05)
        long = math.hypot(bx - ax, by - ay)
        deep = abs((bx - ax) * (corner[1] - ay) - (by - ay) * (corner[0] - ax)) / long
        e = s.to(ax, ay, 0, math.degrees(math.atan2(by - ay, bx - ax)))
        out = 1 if (bx - ax) * (corner[1] - ay) - (by - ay) * (corner[0] - ax) > 0 else -1
        e.collide(0, min(0, out * deep), -2.6, long, max(0, out * deep), 0.05)


def sunnyside(k):
    """The trailer park, and in its middle the little square where the stairs of the metro to Las Vegas will be."""
    q = k.of("Sunnyside").to(0, 0, 0.6)
    for i in range(3):
        k.of(f"Sunnyside {i}").to(0, 0, 0.6).box("gravel", 612 + i * 124, -1032, -0.4, 736 + i * 124, -1012, 0.04)
    GATES.append((987, -1022, 16))
    skins = ("cabinet_white", "corrugated", "enamel", "clad_light")
    n = 0
    for i in range(9):
        x = 644 + i * 38
        for y in (-1006, -1086):
            if y < -1050 and METRO[0] - 24 < x < METRO[2] + 16 or (i, y) == (6, -1006):
                continue
            n += 1
            D.trailer(k.to(x, y + (3 if n % 3 else 0), 0.0, 90 + (0, 2, -3, 0, 1)[n % 5]), f"Sunnyside {n}", skins[n * 3 % 4], n % 3, (8, 0, 9) if n == 5 else None)
            t = q.to(x + 13, y + 34, 0)
            t.put(("Grill", "Tyres", "Lounger", "Jerrycan", "CratePile")[n % 5], 0, 0, 0, n * 40)
            if n % 3 == 0:
                t.put("MailPost", -1, -20 if y < -1050 else -32, 0, 0)
    for u, v, name, a in ((873, -984, "Car4", 60), (700, -1040, "Pickup0", 85), (930, -1040, "Wagon1", 95), (600, -1000, "Swing", 0), (872, -966, "Shed", 0), (610, -960, "StreetTree", 0), (975, -1000, "StreetTree", 0), (614, -1050, "FireBarrel", 0)):
        if name == "StreetTree" and u < 612:
            u = 616
        q.put(name, u, v, 0, a)
    x0, y0, x1, y1 = METRO
    s = k.of("Plaza del metro del sur").to(0, 0, 0.6)
    parts.plate(s, "pavement", x0, y0, x1, y1, -0.4, 0.05, [SHAFT])
    shaft_edges(s)
    for a, b in ((x0 + 3, y0 + 3), (x1 - 3, y0 + 3), (x1 - 3, y1 - 3), (x0 + 3, y1 - 3)):
        s.put("Planter", a, b, 0.05, 0)
    s.put("LampPost", x0 - 3, (y0 + y1) / 2, 0, 90)
    b = q.to(978, -1040, 0, 90)
    for u in (-9, 9):
        b.box("boards_dark", u - 0.4, -0.4, 0, u + 0.4, 0.4, 12)
    b.box("sign_yellow", -10, -0.3, 6.5, 10, 0.3, 12.4)
    for v, a in ((-0.32, 0), (0.32, 180)):
        b.text("sign_red", "SUNNYSIDE", 0, v, 9.4, 2.4, a)
        b.text("sign_black", "MOBILE HOMES", 0, v, 7.3, 1.5, a)
    q.mark("Zombies", 760, -1040, 0, 0, count=6)
    q.mark("Loot", 872, -990, 0, 0, kind="survivor")


def checkpoint(t):
    """Where the army closed a street, and what is left of it: the west half is open. The street goes along y."""
    q = t
    for x, y, a in ((9, 0, 4), (4, 9, 70), (12, 24, -20)):
        q.put("Barrier", x, y, 0, a)
    q.put("Sandbags", 10, 8, 0, 0) if "Sandbags" in q.store.props else None
    q.put("BoardEvacuate", 21, 6, 0.6, 20)
    q.put("TentSmall", 31, 22, 0.6, 8)
    q.put("CratePile", 27, 8, 0.6, 0)
    q.put("FireBarrel", 24, 14, 0.6, 0)
    for x, y in ((-3, -6), (0, 18), (-5, 30)):
        q.put("Cone", x, y, 0, 30)
    q.mark("Loot", 27, 14, 0.7, 0, kind="military")
    q.mark("Zombies", 0, 20, 0, 0, count=5)


def scars(k):
    """What happened in these streets: cars that crashed, a tree and some poles on the ground, walls that went down."""
    q = k.of("Barrio daños").to(0, 0, 0.0)
    for name, x, y, a in (("Car1", -243, -738, 40), ("Wagon0", -222, -725, -15), ("Pickup0", 8, -928, 65), ("Taxi", -8, -940, 10), ("Car3", 676, -548, 30), ("Car0", 694, -532, 110), ("Bus0", 560, -536, 82), ("Truck_2", 1004, -640, 6)):
        if name in k.store.props:
            q.put(name, x, y, 0, a)
    rng = np.random.default_rng(12)
    for x, y, r in ((-500, -735, 5), (-120, -934, 6), (330, -1143, 5), (1004, -860, 6), (420, -536, 7), (4, -640, 6)):
        shapes.disc(q, "soot", x, y, r * 1.7, 0.05, int(abs(x)), 0.5, 24)
        for _ in range(9):
            shapes.chunk(q.ghost(), rng, "road_bad", x + rng.uniform(-r, r), y + rng.uniform(-r, r), 0, rng.uniform(0.6, 1.5))
    for x, y, a in ((-60, -748, 35), (-560, -932, -30), (520, -1128, 15)):  # Trunks across the pavement
        t = q.to(x, y, 0.9, a).ghost()
        t.rod("palm_trunk", (0, 0, 0.3), (26, 0, 0.6), 0.95, 0.6, 8)
        t.lathe("palm_dead", 27, 0, [(0.6, -0.6), (3.4, 0.2), (2.2, 1.6), (0.3, 2.2)], 9)
        q.to(x, y, 0.9, a).collide(0, -0.8, -0.5, 26, 0.8, 1.2)


def build(k):
    D.props(k.store)
    willow_park(k)
    las_palmas(k)
    apartments(k)
    laurel_court(k)
    sunnyside(k)
    scars(k)
    checkpoint(k.of("Control sur").to(126, -1160, 0.0))
    checkpoint(k.of("Control oeste").to(-630, -732, 0.0, 90))
