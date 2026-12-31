"""The north and the east of the city: the ball park of the Comets, the houses of Hillcrest, a drive-in cinema, and the low shops, the car dealer and the storage
rooms beside the motorway that comes down there. That motorway is of tools/roads: see RAMP in plan.py."""

import math

import numpy as np

import base  # noqa: F401
import dwellings as D
import facade as F
import generic as G
import house
import kit
import leisure  # noqa: F401  Its kinds of room
import outskirts
import parts
import rooms
import shapes
import strips
import suburbs as S
import yards

GATES = []
HOLES = []
CLEAR = []
row = S.row


def props(store):
    if "Bleachers" in store.props:
        return
    p = kit.prop(store, "Bleachers")  # 24 wide, five steps; they look to -y
    for i in range(5):
        y, z = i * 2.6, 1.6 + i * 1.5
        p.ghost().box("steel_light", -12, y, z - 0.25, 12, y + 1.3, z)
        p.ghost().box("steel_grey", -12, y + 1.3, z - 1.5, 12, y + 2.6, z - 1.35)
        p.collide(-12, y, z - 1.6, 12, y + 2.6, z)
    for x in (-11.5, -4, 4, 11.5):
        p.ghost().beam("steel_grey", (x, 0.2, 1.2), (x, 13, 7.2), 0.3)
        p.ghost().rod("steel_grey", (x, 12.6, 0), (x, 12.6, 10.6), 0.16, sides=6)
        p.ghost().rod("steel_grey", (x, 5.6, 0), (x, 5.6, 4), 0.16, sides=6)
    for z in (9, 10.4):
        p.ghost().rod("steel_grey", (-11.5, 12.6, z), (11.5, 12.6, z), 0.1, sides=5)
    p.collide(-12, 12.5, 6, 12, 12.8, 10.6)
    p = kit.prop(store, "FloodLight")  # 52 high; it looks to -y
    g = p.ghost()
    g.rod("steel_grey", (0, 0, 0), (0, 0, 50), 0.8, 0.45, 8)
    g.box("steel_dark", -5, -0.4, 46, 5, 0.2, 52)
    for i in range(4):
        for j in range(2):
            g.rod("neon_off", (-3.7 + i * 2.5, -0.4, 47.6 + j * 2.8), (-3.7 + i * 2.5, -1.1, 47.3 + j * 2.8), 0.9, 1.05, 10)
    p.collide(-0.9, -0.9, 0, 0.9, 0.9, 40)
    p = kit.prop(store, "SpeakerPost")
    p.ghost().rod("steel_grey", (0, 0, 0), (0, 0, 4.4), 0.12, sides=6)
    for s in (-1, 1):
        p.ghost().box("steel_dark", s * 0.2, -0.3, 3.4, s * 0.8, 0.3, 4.4, 0.06)
    p.collide(-0.2, -0.2, 0, 0.2, 0.2, 4.4)


# ------------------------------------------------------------------------------- North


def ball_park(k):
    """N1: -652..-354 by 568..912. The plate is in the south west and one hits to the north east."""
    q = k.of("Campo de béisbol").to(0, 0, 0.6)
    hx, hy = -590, 628
    t = q.to(hx, hy, 0, -45)  # The middle of the field goes along +y
    g = t.ghost()
    arc = [(math.sin(a) * 92, math.cos(a) * 92 + 0) for a in np.linspace(-math.pi / 4, math.pi / 4, 15)]
    g.mesh("soil", [(0, -9, 0.03), *[(x, y, 0.03) for x, y in arc]], [(0, i + 2, i + 1) for i in range(len(arc) - 1)])
    shapes.disc(g, "soil", 0, 0, 13, 0.035, 0, 0, 28)
    c = 63 / math.sqrt(2)
    g.mesh("lawn", [(0, 7, 0.05), (c - 6, c, 0.05), (0, 2 * c - 6, 0.05), (-c + 6, c, 0.05)], [(0, 1, 2, 3)])
    shapes.disc(g, "soil", 0, c, 7, 0.07, 0, 0, 20)
    g.box("cabinet_white", -1, c - 0.3, 0.07, 1, c + 0.3, 0.3)
    for x, y in ((c, c), (0, 2 * c), (-c, c)):
        t.ghost().to(x, y, 0, 45).box("cabinet_white", -1.1, -1.1, 0.03, 1.1, 1.1, 0.3)
    g.box("cabinet_white", -0.8, -0.8, 0.04, 0.8, 0.8, 0.1)
    for s in (-1, 1):
        parts.line(g, "paint_white", (s * 1.5, 1.5), (s * 186, 186), 0.5, 0.06)
    # The net behind the plate, the benches of the teams and the seats
    for a, b in (((-20, -12), (-9, -21)), ((-9, -21), (9, -21)), ((9, -21), (20, -12))):
        yards.fence(t, a, b, 20)
    for s, words, mat in ((1, "HOME", "sign_blue"), (-1, "VISITORS", "sign_red")):
        d = t.to(s * 46, 14, 0, 45 * s)
        w = d.wall
        w("brick_paint", (-15, -5.5), (15, -5.5), 0, 9, 0.8)
        for x in (-14.6, 14.6):
            d.box("brick_paint", x - 0.4, -5.5, 0, x + 0.4, 4, 9)
        d.box("roof_tar", -15.6, -6.4, 9, 15.6, 5, 9.7)
        d.ghost().box(mat, -15.6, 5, 8.2, 15.6, 5.3, 10.4)
        d.text("paint_white", words, 0, 5.32, 8.6, 1.3, 180)
        for x in (-8, 0, 8):
            d.put("Bench", x, -3.4, 0, 180)
        d.mark("Loot", 10, 0, 0.1, 0, kind="clothes")
        for i in range(2):
            t.put("Bleachers", s * (62 + i * 20), 22 + i * 20, 0, -45 * s)
    for x, y, a in ((-644, 700, 90), (-500, 576, 180), (-364, 700, -90), (-560, 902, 0), (-364, 900, -45)):
        q.put("FloodLight", x, y, 0, a)
    # The wall of the far field, with its advertisements, and the board
    ads = (("SIERRA FUEL", "sign_red"), ("QUICK MART", "sign_green"), ("BIG TONY'S", "sign_blue"), ("HALCYON", "sign_teal"), ("SUNNY DONUTS", "sign_orange"), ("STARLITE", "sign_black"))
    pts = [(math.sin(a) * 262, math.cos(a) * 262) for a in np.linspace(-math.pi / 4 + 0.03, math.pi / 4 - 0.03, 13)]
    m = [(t.m @ np.array([x, y, 0, 1]))[:2] for x, y in pts]
    m = [(min(-358, max(-648, x)), min(908, y)) for x, y in m]
    for i, (a, b) in enumerate(zip(m, m[1:])):
        long = math.dist(a, b)
        if long < 4 or i == 4:
            continue
        w = q.to(b[0], b[1], 0, math.degrees(math.atan2(a[1] - b[1], a[0] - b[0])))
        words, mat = ads[i % 6]
        w.box("steel_green", 0, -0.3, 0, long, 0.3, 10)
        w.ghost().box("sign_yellow", 0, -0.4, 10, long, 0.4, 10.5)
        for x in np.arange(3, long, 9):
            w.ghost().beam("steel_grey", (x, -0.3, 8), (x, -4, 0), 0.25)
        if long > 24:
            w.ghost().box(mat, long / 2 - 11, 0.3, 1.6, long / 2 + 11, 0.4, 8.4)
            w.text("paint_white", words, long / 2, 0.42, 3.8, min(3.4, 26 / len(words)), 180)
    b = q.to(-440, 893, 0, -28)
    for x in (-14, 14):
        b.box("steel_dark", x - 0.6, -0.6, 0, x + 0.6, 0.6, 30)
    b.box("sign_green", -20, -0.8, 14, 20, 0.8, 34)
    b.text("paint_white", "COMETS", -10, -0.84, 28, 3.4)
    b.text("paint_white", "GUEST", 9, -0.84, 28, 3.4)
    for x, n in ((-10, "7"), (9, "4")):
        b.ghost().box("sign_black", x - 4, -0.9, 18.4, x + 4, -0.8, 26.4)
        b.text("paint_yellow", n, x, -0.92, 19.6, 7)
    b.text("paint_white", "INNING 9", 0, -0.84, 15.4, 2)
    for a, c in (((-650, 570), (-520, 570)), ((-490, 570), (-356, 570)), ((-650, 700), (-650, 570))):
        yards.fence(q, a, c, 9)
    h = house.House(k, "Quiosco del campo", *G.spot("E", -404, 580, 40, 24), 40, 24, (12,), "brick_paint", "brick_paint", 811)
    h.lit = 0.4
    h.room(0, "snack_bar", 0, 0, 24, 24, floor="tile_floor")
    h.room(0, "toilets", 24, 0, 40, 24, floor="tile_floor", wall="tile_old")
    h.door(0, "x", 24, 6, leaf="DoorGrey")
    h.door(0, "x", 0, 36, leaf="DoorWhite")
    h.window(0, "S", 13, 15, 5, 3.4, 2)
    h.build(rooms.furnish)
    F.board(h, "S", 13, 11.4, 22, 2.4, "HOT DOGS - SODA", "sign_red")
    F.awning(h, "S", 13, 18, 9.8, "awning_red", torn=0.2)
    F.roof(h, 811, 1, vents=1)
    for i, (u, v, name) in enumerate(((-590, 712, "TentSmall"), (-560, 730, "FireBarrel"), (-574, 750, "TentSmall"), (-532, 742, "TentSmall"), (-540, 700, "CratePile"), (-520, 720, "CotField"), (-600, 736, "Barrel"), (-470, 800, "Pickup0"))):  # Who lived there afterwards
        q.put(name, u, v, 0.05, i * 47)
    q.mark("Loot", -556, 716, 0.1, 0, kind="survivor")
    q.mark("Zombies", -480, 720, 0, 0, count=8)
    q.mark("Zombies", -560, 800, 0, 0, count=5)
    s = q.to(-505, 566, 0)
    for x in (-15, 15):
        s.box("brick_red", x - 1.4, -1.4, 0, x + 1.4, 1.4, 17)
    s.box("sign_blue", -17, -0.7, 12.4, 17, 0.7, 17.6)
    s.text("paint_white", "COMETS FIELD", 0, -0.72, 13.8, 3)
    for x, a in ((-15, 0), (15, 0)):
        s.put("Barrier", x * 0.6, 4, 0, a)


def snack_bar(p):
    p.put("CashCounter", *p.r.get("counter", (13, 6)), 0)
    p.wall("Cooler", "NW")
    p.wall("PopcornStand", "NSEW", n=2)
    p.wall("SteelCounter", "NSEW")
    p.wall("PantryShelf", "NSEW")
    p.mess(5, 0.4)
    p.loot("food", 2)


rooms.RECIPES.update(snack_bar=snack_bar)


def hillcrest(k):
    e = "Hillcrest"
    row(k, e, ("C2", "B1", "C3"), -306, -28, 560, 0, 80)
    row(k, e, ("B3", "C1", "B2"), -306, -28, 724, 180, 80)
    row(k, e, ("B2", "C1", "B1", "C2"), -338, -28, 756, 0, 82)
    q = k.of("Hillcrest bosque").to(0, 0, 0.6)
    rng = np.random.default_rng(5)
    for i in range(16):  # Up to the edge of the city there is a grove
        q.put(("StreetTree", "Shrub", "StreetTree", "Palm2")[i % 4], -330 + i * 19.5 + rng.uniform(-6, 6), 862 + rng.uniform(-14, 38), 0, i * 50)
    q.mark("Zombies", -180, 880, 0, 0, count=5)
    q.put("TentSmall", -220, 885, 0, 30)
    q.put("FireBarrel", -205, 878, 0, 0)
    # N5, at the other side of Union Street
    row(k, e, ("C3", "B3", "C1", "B1"), 40, 358, 756, 0, 82, ((1, (6, 30, 12)),))
    for i in range(14):
        q.put(("StreetTree", "Shrub", "Palm0", "StreetTree")[i % 4], 44 + i * 23 + rng.uniform(-6, 6), 866 + rng.uniform(-14, 34), 0, i * 50)


def north_shops(k):
    """N4: a row of shops that looks to Northline Boulevard, with its cars before it."""
    strips.strip(k, "Northline Plaza", 40, 654, 0, ("pharmacy", "store", "books", "salon", "cafe", "shop", "gym"), 36, 48, "stucco_cream", 4, "NORTHLINE PLAZA", (2, (20, 0, 7)), "deco_green")
    yards.parking(k, "Northline Plaza aparcamiento", 48, 572, 314, 638, 330, "x", 0.4)
    k.of("Northline Plaza aparcamiento").to(0, 0, 0.6).box("road", 168, 560, -0.4, 194, 573, 0.05)
    GATES.append((181, 558, 17))
    yards.court(k, "Northline Plaza detrás", 40, 703, 314, 716, 331, yards.BACK, 7)


def drive_in(k):
    """N6: the screen is in the north, and the rows of cars look to it."""
    q = k.of("Autocine").to(0, 0, 0.6)
    x0, x1 = 378, 732
    g = k.of("Autocine suelo").to(0, 0, 0.6)
    for i in range(4):
        g.box("asphalt_old", x0 + (x1 - x0) * i / 4, 606, -0.4, x0 + (x1 - x0) * (i + 1) / 4, 840, 0.04)
    g.box("road", 408, 560, -0.4, 440, 607, 0.05)
    g.box("road", 670, 560, -0.4, 702, 607, 0.05)
    GATES.extend(((424, 556, 20), (686, 556, 20)))
    s = q.to(555, 880, 0)  # The screen, 130 by 62, some of whose sheets fell
    for x in (-60, -30, 0, 30, 60):
        s.box("steel_dark", x - 1, 1, 0, x + 1, 3, 78)
        s.ghost().beam("steel_dark", (x, 3, 62), (x, 26, 0), 1.2)
        s.collide(x - 1, 20, 0, x + 1, 27, 8)
    for i in range(10):
        for j in range(5):
            if (i, j) in ((7, 0), (8, 0), (8, 1), (2, 4)):
                continue
            tilt = 1.6 if (i, j) == (9, 1) else 0
            s.box("sign_white", -65 + i * 13 + 0.05, 0, 14 + j * 12.4 - tilt, -65 + (i + 1) * 13 - 0.05, 0.9, 14 + (j + 1) * 12.4 - 0.1 - tilt)
    s.ghost().box("sign_black", -66, -0.1, 13, 66, 0.95, 14)
    s.ghost().box("sign_black", -66, -0.1, 76, 66, 0.95, 77)
    for u, v, a in ((30, -9, 20), (44, -14, -35), (-36, -10, 70)):
        s.to(u, v, 0, a).box("sign_white", -6.4, -6, 0.05, 6.4, 6, 0.8)
    rng = np.random.default_rng(31)
    for r in range(6):
        y = 640 + r * 33
        for u0, u1 in ((x0 + 26, 541), (569, x1 - 26)):
            k.of(f"Autocine fila {r + 1}").to(0, 0, 0.6).ghost().hexa("asphalt", [(u0, y + 3, 0), (u1, y + 3, 0), (u1, y + 13, 0), (u0, y + 13, 0)], [(u0, y + 3, 0.1), (u1, y + 3, 0.1), (u1, y + 13, 0.8), (u0, y + 13, 0.8)])
        f = k.of(f"Autocine fila {r + 1}").to(0, 0, 0.64)
        for i in range(22):
            x = x0 + 33 + i * 14
            if 538 < x < 572 or x > x1 - 30:
                continue
            if i % 2:
                f.put("SpeakerPost", x + 7, y + 8, 0.2, 0)
            if rng.random() < 0.3:
                f.put(yards.CARS[rng.integers(8)], x, y + 1, 0.05, 180 + rng.uniform(-5, 5))
        f.mark("Zombies", 555, y, 0, 0, count=2)
    h = house.House(k, "Autocine cabina", 520, 606, 0, 70, 30, (13,), "stucco_teal", "paper_white", 821)
    h.lit = 0.4
    h.room(0, "snack_bar", 0, 0, 36, 30, floor="checker", wall="paper_rose", counter=(20, 19))
    h.room(0, "projection", 36, 0, 54, 30, floor="lino_dark", wall="paper_blue", at=(45,))
    h.room(0, "toilets", 54, 0, 70, 30, floor="tile_floor", wall="tile_old")
    h.door(0, "x", 0, 18, 10, 9.4, "Door", both=True)
    h.door(0, "x", 30, 8, leaf="DoorWhite")
    h.door(0, "y", 36, 9, leaf="DoorGrey")
    h.door(0, "x", 0, 62, leaf="DoorWhite")
    h.window(0, "N", 45, 8, 4, 5, 2)
    for u in (6, 30):
        h.window(0, "S", u, 8, 7, 2, kind="shop")
    h.build(rooms.furnish)
    F.cornice(h, "deco_gold", 0.6, 1)
    F.board(h, "S", 18, 12, 30, 2.6, "SNACK BAR", "sign_red")
    F.roof(h, 821, 1)
    t = q.to(486, 566, 0)  # Its sign at the road
    for x in (-9, 9):
        t.box("steel_dark", x - 0.6, -0.6, 0, x + 0.6, 0.6, 36)
    t.box("sign_blue", -15, -1, 24, 15, 1, 38)
    t.box("sign_white", -13, -0.8, 13, 13, 0.8, 23)
    for v, a in ((-1.02, 0), (1.02, 180)):
        t.text("paint_yellow", "MOONLIGHT", 0, v, 32, 3.6, a)
        t.text("paint_white", "DRIVE-IN", 0, v, 26.4, 3.8, a)
        t.text("sign_black", "TONIGHT", 0, v * 0.82, 19.4, 1.9, a)
        t.text("sign_black", "SPACE RANCHERS 2", 0, v * 0.82, 15.6, 1.9, a)
    b = q.to(424, 590, 0)  # Where one paid
    b.box("stucco_teal", -3, -4, 0, 3, 4, 10)
    b.box("deco_gold", -13, -6, 10, 13, 6, 11)
    b.ghost().box("glass_dark", -3.06, -2, 4, 3.06, 2, 8)
    for a, c in (((x0, 850), (x0, 604)), ((x1, 604), (x1, 850)), ((x0, 604), (408, 604)), ((440, 604), (516, 604)), ((594, 604), (670, 604)), ((702, 604), (x1, 604))):
        D.planks(k.of("Autocine valla").to(a[0], a[1], 0.6, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))), math.dist(a, c), rng, 9)
    q.mark("Loot", 500, 700, 0.1, 0, kind="supplies")


# ------------------------------------------------------------------------------- East


def dealer(k):
    """E2, west: "Golden State Motors", with its cars under their little flags."""
    x, y, yaw = G.spot("N", 716, -160, 110, 62)
    h = house.House(k, "Concesionario", x, y, yaw, 110, 62, (18,), "steel_white", "paper_white", 831)
    h.lit = 0.4
    h.room(0, "showroom", 0, 0, 74, 40, floor="marble_floor", clear=15)
    h.room(0, "office", 74, 0, 92, 20, floor="carpet_blue", clear=11)
    h.room(0, "office", 92, 0, 110, 20, floor="carpet_blue", clear=11)
    h.room(0, "corridor", 74, 20, 110, 30, floor="vinyl", clear=11)
    h.room(0, "toilets", 74, 30, 110, 40, floor="tile_floor", wall="tile_old", clear=11)
    h.room(0, "storage", 0, 40, 50, 62, floor="smooth", clear=15)
    h.room(0, "breakroom", 50, 40, 110, 62, floor="vinyl", clear=11)
    h.door(0, "x", 0, 37, 11, 10, "Door", both=True)
    h.open(0, "y", 74, 25, 8, 10)
    for u in (83, 101):
        h.door(0, "x", 20, u, leaf="DoorWhite")
    h.door(0, "x", 30, 92, leaf="DoorWhite")
    h.door(0, "x", 40, 25, leaf="DoorGrey")
    h.door(0, "x", 40, 62, leaf="DoorWhite")
    h.door(0, "x", 62, 12, leaf="DoorGrey")
    h.door(0, "x", 62, 100, leaf="DoorGrey")
    for u in (9, 23, 51, 65):
        h.window(0, "S", u, 13, 11, 1.2, kind="shop")
    for u in (83, 101):
        h.window(0, "S", u, 8, 6, 3, kind="office")
    h.window(0, "W", 20, 16, 11, 1.2, kind="shop")
    h.build(rooms.furnish)
    F.cornice(h, "sign_blue", 0.8, 2.4)
    F.letters(h, "S", 55, 15, "GOLDEN STATE MOTORS", 2.8, "sign_blue", gone=(4,))
    F.roof(h, 831, 3)
    q = k.of("Concesionario patio").to(0, 0, 0.6)
    q.box("road", 716, -100, -0.4, 846, -38, 0.05)
    q.box("road", 770, -38, -0.4, 796, -28, 0.05)
    GATES.append((783, -26, 17))
    rng = np.random.default_rng(32)
    for j, y in enumerate((-90, -54)):
        for i in range(10):
            if 4 <= i <= 6 or rng.random() < 0.25:
                continue
            q.put(yards.CARS[(i + j * 3) % 8], 724 + i * 12.6, y, 0.06, 180 * j + 25)
    for a, b in (((718, -42), (842, -98)), ((842, -42), (718, -98))):  # Strings of flags
        for p in (a, b):
            q.box("steel_grey", p[0] - 0.25, p[1] - 0.25, 0, p[0] + 0.25, p[1] + 0.25, 20)
        last = None
        for i in range(21):
            t = i / 20
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 19.6 - 6 * 4 * t * (1 - t) * 0.6)
            if last:
                q.ghost().rod("rubber", last, p, 0.05, sides=4, caps=False)
                m = "sign_red" if i % 3 == 0 else "sign_white" if i % 3 == 1 else "sign_blue"
                q.ghost().mesh(m, [last, p, ((last[0] + p[0]) / 2, (last[1] + p[1]) / 2, (last[2] + p[2]) / 2 - 2)], [(0, 1, 2), (0, 2, 1)])
            last = p
    q.mark("Vehicle", 760, -72, 0.1, 0, kind="car")
    q.mark("Zombies", 790, -72, 0, 0, count=5)


def showroom(p):
    for u, a, name in ((0.2, 20, "Car1"), (0.75, -25, "Car3")):
        x, y = p.x0 + p.w * u, p.cy + 1
        shapes.disc(p.k.ghost(), "granite_black", x, y, 9.5, 0.09, 0, 0, 28)
        p.put(name, x, y, a, 0.1)
    p.wall("OfficeDesk", "NSEW", n=2)
    p.wall("Plant", "NSEW", n=3, corner=True)
    p.wall("Couch", "NSEW")
    p.mess(8, 0.7)
    p.loot("office")


rooms.RECIPES.update(showroom=showroom)


def burgers(k):
    """E2, east: one ate in the car."""
    x, y, yaw = G.spot("N", 886, -138, 72, 44)
    h = house.House(k, "Hamburguesería", x, y, yaw, 72, 44, (14,), "sign_white", "paper_white", 841)
    h.lit = 0.4
    h.room(0, "cafe", 0, 0, 72, 24, floor="checker", wall="paper_rose")
    h.room(0, "burger_kitchen", 0, 24, 44, 44, floor="tile_floor", wall="tile_old")
    h.room(0, "toilets", 44, 24, 72, 44, floor="tile_floor", wall="tile_old")
    h.door(0, "x", 0, 36, 10, 9.6, "Door", both=True)
    h.open(0, "x", 24, 12, 7, 9.6)
    h.door(0, "x", 24, 58, leaf="DoorWhite")
    h.door(0, "x", 44, 10, leaf="DoorGrey")
    h.window(0, "W", 34, 6, 5, 3.4, 2)
    for u in (8, 21, 51, 64):
        h.window(0, "S", u, 11.4, 8.6, 1.6, kind="shop")
    for s in "EW":
        h.window(0, s, 12, 12, 8.6, 1.6, kind="shop")
    h.build(rooms.furnish)
    F.cornice(h, "sign_red", 1.6, 1.8)
    F.board(h, "S", 36, 14.4, 40, 3.4, "ROCKET BURGER", "sign_red", "paint_yellow")
    F.roof(h, 841, 2)
    r = h.k.of(h.zone(0)).to(36, 24, h.top + 0.1)  # The rocket on the roof
    r.ghost().lathe("sign_red", 0, 0, [(2.2, 2), (3.2, 7), (3.3, 13), (2.4, 19), (1.0, 24), (0.05, 27)], 16)
    r.ghost().lathe("sign_white", 0, 0, [(3.36, 9), (3.42, 13), (3.36, 14)], 16)
    r.collide(-2.6, -2.6, 0, 2.6, 2.6, 18)
    for a in range(4):
        r.to(0, 0, 0, a * 90).ghost().prism("sign_yellow", [(2.4, 8), (6, 1), (6, -0.1), (4.6, -0.1), (2, 3)], "y", -0.25, 0.25)
    q = k.of("Hamburguesería patio").to(0, 0, 0.6)
    q.box("road", 866, -94, -0.4, 978, -38, 0.05)
    q.box("road", 864, -190, -0.4, 884, -93, 0.05)
    q.box("road", 910, -38, -0.4, 934, -28, 0.05)
    GATES.append((922, -26, 16))
    for i in range(5):  # Places with their roof
        u = 882 + i * 20
        q.box("steel_yellow", u - 0.3, -52.3, 0, u + 0.3, -51.7, 10)
        q.put("SpeakerPost", u + 2, -52, 0, 0)
        if i in (0, 2, 3):
            q.put(yards.CARS[i + 1], u + 9, -62, 0.06, 0)
    q.box("sign_red", 876, -60, 10, 972, -44, 10.8)
    q.ghost().box("sign_yellow", 875.6, -60.4, 9.6, 972.4, -43.6, 10.2)
    for u in (930, 950):
        q.put("DiningTable", u, -86, 0.05, 20)
    q.mark("Zombies", 920, -80, 0, 0, count=4)


def burger_kitchen(p):
    p.wall("Stove", "N", n=3)
    p.wall("SteelCounter", "NSEW", n=2)
    p.wall("HomeFridge", "NSEW", n=2, corner=True)
    p.wall("ChestFreezer", "NSEW")
    p.wall("PantryShelf", "NSEW")
    p.mess(5, 0.5)
    p.loot("food", 3)


rooms.RECIPES.update(burger_kitchen=burger_kitchen)


def storage_rooms(k, name, x0, y0, n, pitch, yaw=0, seed=1):
    """A row of rooms to rent, each with its rolling door: some shut, some open with what someone kept."""
    t = k.of(name).to(x0, y0, 0.6, yaw)
    long, deep = n * pitch, 20
    t.box("office_grey", -0.5, -0.5, -0.6, long + 0.5, deep + 0.5, 0.03)
    t.wall("brick_paint", (0, 0.4), (long, 0.4), 0, 11, 0.8, [(i * pitch + 2, (i + 1) * pitch - 2, 0, 9) for i in range(n)])
    t.wall("brick_paint", (long, deep - 0.4), (0, deep - 0.4), 0, 11, 0.8)
    for i in range(n + 1):
        t.box("brick_paint", max(0, i * pitch - 0.4), 0.8, 0, min(long, i * pitch + 0.4), deep - 0.8, 10.4)
    t.box("roof_tar", -0.6, -1.4, 10.4, long + 0.6, deep + 0.6, 11.4)
    t.ghost().box("sign_orange", -0.6, -1.5, 9.8, long + 0.6, -1.3, 11.6)
    rng = np.random.default_rng(seed)
    kept = ("CratePile", "Couch", "SupplyRack", "Wardrobe", "Piano", "Tyres", "WoodenCrate", "Bed1", "Dresser", "Workbench")
    for i in range(n):
        up = (0, 0.95, 0, 0.35, 0.95, 0.12, 0.7)[(i * 3 + seed) % 7]
        c = (i + 0.5) * pitch
        F.roll_door(t.to(c, 0.4, 0), pitch - 4, 9, up, "sign_orange", "steel_dark", 0.5 if up == 0.35 else 0)
        t.text("sign_black", str(seed * 100 + i + 1), i * pitch + 1, -0.03, 5.6, 0.9)
        if up:
            for j in range(2):
                p = t.to(c + (j - 0.5) * (pitch - 9), 13 - j * 4, 0.03)
                p.put(kept[int(rng.integers(len(kept)))], 0, 0, 0, 0)
            if up > 0.6:
                t.mark("Loot", c, 6, 0.1, 0, kind=("home", "tools", "supplies")[i % 3])


def east(k):
    # E1: under and beside the motorway that comes down
    strips.strip(k, "Meridian Corner", 712, 106, 0, ("laundry", "store", "exam", "salon", "shop"), 36, 48, "brick_paint", 5, None, (3, (18, 0, 8)), "awning_tan")
    yards.parking(k, "Meridian Corner aparcamiento", 716, 40, 900, 92, 340, "x", 0.4)
    k.of("Meridian Corner aparcamiento").to(0, 0, 0.6).box("road", 796, 28, -0.4, 820, 41, 0.05)
    GATES.append((808, 26, 16))
    yards.court(k, "Meridian Corner detrás", 716, 160, 890, 190, 341, yards.BACK, 7)
    q = k.of("Depósitos patio").to(0, 0, 0.6)
    for a in ((716, 212, 860, 300),):
        q.box("road", a[0], a[1], -0.4, a[2], a[3], 0.03)
    q.box("road", 700, 248, -0.4, 717, 270, 0.04)
    GATES.append((698, 259, 15))
    storage_rooms(k, "Depósitos 1", 852, 246, 8, 16, 180, 1)
    storage_rooms(k, "Depósitos 2", 724, 274, 6, 16, 0, 2)
    for a, b in (((716, 206), (858, 206)), ((716, 300), (822, 300)), ((716, 206), (716, 246)), ((716, 272), (716, 300)), ((858, 206), (858, 262))):
        yards.fence(q, a, b, 9)
    s = q.to(712, 236, 0, 90)
    s.box("sign_orange", -9, -0.5, 9, 9, 0.5, 15)
    for u in (-7, 7):
        s.box("steel_dark", u - 0.3, -0.3, 0, u + 0.3, 0.3, 9)
    for v, a in ((-0.52, 0), (0.52, 180)):
        s.text("sign_black", "SAFE-T STORAGE", 0, v, 11.4, 1.7, a)
    # Beyond the ramp: a hill of what the works left, and a camp in the corner
    q = k.of("Rincón de la autopista").to(0, 0, 0.6)
    for i, (u, v, name) in enumerate(((820, 478, "TentSmall"), (846, 494, "TentSmall"), (836, 464, "FireBarrel"), (872, 470, "Container0"), (900, 492, "Container2"), (930, 440, "Barrier"), (946, 452, "Barrier"), (964, 480, "Truck_2"), (1000, 420, "CratePile"),
                                       (760, 494, "StreetTree"), (780, 500, "Shrub"), (1006, 500, "StreetTree"), (990, 360, "StreetTree"), (1010, 330, "Shrub"), (880, 440, "Pallet"), (860, 500, "CotField"), (728, 330, "StreetTree"), (736, 366, "Shrub"), (770, 330, "StreetTree"), (960, 190, "StreetTree"), (1000, 140, "Palm1"), (950, 130, "Shrub"), (960, 70, "Palm0"), (1006, 60, "StreetTree"), (930, 170, "StreetTree"))):
        if not outskirts.near_ramp(u, v):
            q.put(name, u, v, 0, i * 57)
    q.mark("Loot", 850, 480, 0, 0, kind="survivor")
    q.mark("Zombies", 960, 420, 0, 0, count=6)
    q.mark("Zombies", 960, 110, 0, 0, count=5)
    f = q.to(972, 100, 0)  # An advertisement for those who arrive
    for x in (-18, 18):
        f.box("steel_dark", x - 0.8, -0.8, 0, x + 0.8, 0.8, 26)
    f.box("sign_white", -26, -0.8, 22, 26, 0.8, 42)
    f.text("sign_red", "WELCOME TO THE CITY", 0, -0.82, 35, 3.2)
    f.text("sign_black", "OF GOLDEN SUMMERS", 0, -0.82, 28, 3.2)


def east_homes(k):
    """E2, south half, and E3: garden apartments and houses towards Harbor Way."""
    row(k, "Harborside", ("B1", "C1", "B2"), 716, 976, -330, 0, 92)
    yards.court(k, "Harborside callejón", 716, -226, 976, -200, 350, yards.BACK, 7)
    row(k, "Harborside", ("C2", "B3", "C3"), 716, 976, -370, 180, 76)
    row(k, "Harborside", ("B2", "B3", "B1"), 716, 976, -520, 0, 72)


def build(k):
    D.props(k.store)
    props(k.store)
    ball_park(k)
    hillcrest(k)
    north_shops(k)
    drive_in(k)
    dealer(k)
    burgers(k)
    east(k)
    east_homes(k)
