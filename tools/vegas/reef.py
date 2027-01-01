"""Moonlit Reef: the hotel of the sea in the middle of the desert. Its tower lost a corner of the top; behind it there is a water park without water."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import props
import shapes
import shell
import tower

PODIUM = (186, 88)
HIGH = 22
AT = (18, 36)
COUNT = 11
SHUT, CUT_WEST, CUT_EAST = (2, 5, 6), (4,), (7,)
ENDS = {9: 100, 10: 100, 11: 75}
DEEP = 6  # Of the pools.
POOLS = ((14, 104, 92, 142), (120, 106, 172, 134))  # In the frame of the hotel.


def frame(k):
    x, y, w, d = P.LOTS["reef"]
    return k.to(x + w - 2, y + d, P.KERB, 180)


def tank(f, x0, y0, x1, y1, z0, z1, seed=1, water=0.0, top=True):
    """A fish tank with its rocks and its corals, seen from everywhere."""
    f.box("p_black", x0, y0, 0, x1, y1, z0)
    g = f.ghost()
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        g.wall("tank_glass", a, b, z0, z1, 0.3)
        n = max(1, round(math.dist(a, b) / 9))
        for i in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            g.box("chrome_old", x - 0.25, y - 0.25, z0, x + 0.25, y + 0.25, z1)
    f.collide(x0, y0, z0, x1, y1, z1)
    if top:
        g.box("p_black", x0 - 0.4, y0 - 0.4, z1, x1 + 0.4, y1 + 0.4, z1 + 1.2)
    g.box("sand", x0 + 0.3, y0 + 0.3, z0, x1 - 0.3, y1 - 0.3, z0 + 0.4)
    corals(f, x0 + 1.5, y0 + 1.5, x1 - 1.5, y1 - 1.5, z0 + 0.3, z1 - z0, int((x1 - x0) * (y1 - y0) / 14) + 3, seed)


def corals(f, x0, y0, x1, y1, z, high, n, seed=0):
    rng = np.random.default_rng(seed)
    g = f.ghost()
    for i in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        kind = rng.integers(4)
        c = ("coral", "p_pink", "p_yellow", "p_violet", "p_teal")[rng.integers(5)]
        h = high * rng.uniform(0.15, 0.5)
        if kind == 0:
            shapes.chunk(g, rng, "limestone_dark", x, y, z, rng.uniform(1.5, 3.4))
        elif kind == 1:
            for j in range(5):
                a = rng.uniform(0, 6.28)
                g.rod(c, (x, y, z), (x + math.cos(a) * h * 0.4, y + math.sin(a) * h * 0.4, z + h * rng.uniform(0.7, 1.1)), 0.22, 0.08, 5)
        elif kind == 2:
            g.lathe(c, x, y, [(0.2, z), (0.35, z + h * 0.6), (1.1, z + h * 0.8), (0.9, z + h * 0.85), (0, z + h * 0.75)], 9)
        else:
            g.ball(c, x, y, z + 0.6, 0.9, 9, 5)


def podium(k):
    w, d = PODIUM
    x, y = AT
    s = shell.Shell(k, w, d, (0, HIGH), "tower_white", 1.2, 21)
    s.stairwell(x, y + tower.NORTH, 1, 1, "paper_white", "Escalera oeste", True, {1: 2}, closed=True)
    s.stairwell(x + tower.W - 12, y + tower.NORTH, 1, 1, "paper_white", "Escalera este", True, {1: 2}, (1,), closed=True)
    lobby = s.room(1, "Vestíbulo", 56, 0, 130, 54, "paper_teal", "terrazzo_cream", "ceil_dark", (4, 3), "Downlight", dado="tile_blue", dark=0.5)
    sea = s.room(1, "Acuario", 0, 0, 56, 54, "paper_night", "carpet_teal", "ceil_dark", (3, 3), "Downlight", dark=0.6)
    food = s.room(1, "Buffet", 130, 0, w, 54, "paper_cream", "terrazzo_green", "ceil", (3, 3), "Globe", dado="tile_teal")
    hall = s.room(1, "Galería", 0, 54, w, 65, "paper_teal", "carpet_teal", "ceil", (9, 1), "Downlight", clear=14, dado="tile_blue")
    lifts = s.room(1, "Ascensores", 80, 65, 106, d, "paper_teal", "marble_floor", "ceil", (2, 1), "Downlight", clear=13)
    pool = s.room(1, "Salida a la piscina", 106, 65, 156, d, "tile_white", "tile_teal", "ceil", (3, 1), "Downlight", clear=13, skirt=None)
    change = s.room(1, "Vestuarios", 30, 65, 80, d, "tile_white", "tile_pool", "ceil", (3, 1), "Downlight", clear=13, skirt=None)
    cook = s.room(1, "Cocina", 168, 65, w, d, "tile_white", "tile_floor", "ceil", (1, 2), "Downlight", clear=13, skirt=None)
    linen = s.room(1, "Lavandería", 0, 65, 18, d, "tile_white", "tile_floor", "ceil", (1, 2), "Downlight", clear=13, skirt=None)
    for c in (81, 93, 105):
        s.door(1, "x", 0, c, 8, 11, "DoorWhite", 75 if c != 93 else 25, True, trim="enamel_teal")
    s.door(1, "y", 56, 16, 12, 11, None, trim="enamel_teal")
    s.door(1, "y", 130, 16, 12, 11, None, trim="enamel_teal")
    s.door(1, "x", 54, 93, 11, 11, None, trim="enamel_teal")
    s.door(1, "x", 54, 62, 6, 10, None, trim="enamel_teal")
    s.door(1, "x", 54, 28, 9, 10, None, trim="enamel_teal")
    s.door(1, "x", 54, 160, 9, 10, None, trim="enamel_teal")
    for c, v, leaf in ((24, 5.4, "DoorGrey"), (162, 5.4, "DoorGrey"), (93, 12, None), (118, 6, "DoorWhite"), (142, 6, "DoorWhite"), (42, 6, "DoorWhite"), (68, 6, "DoorWhite"), (177, 6, "DoorWhite"), (9, 6, "DoorWhite")):
        s.door(1, "x", 65, c, v, 9.2, leaf, 72, trim="enamel_teal")
    for c in (120, 142):
        s.door(1, "x", d, c, 9, 10, "DoorWhite", 80, True, trim="enamel_teal")
    s.door(1, "x", d, 55, 7, 9.4, "DoorWhite", 60, True, trim="enamel_teal")
    for i, c in enumerate((9, 28, 47, 139, 158, 177)):
        s.window(1, "x", 0, c, 14, 13, 2.4, (1, 0, 2, 1, 2, 1)[i], 3, 2, "enamel_teal")
    for c in (14, 38):
        s.window(1, "y", 0, c, 14, 13, 2.4, 1, 3, 2, "enamel_teal")
        s.window(1, "y", w, c, 14, 13, 2.4, 2, 3, 2, "enamel_teal")
    s.build("roof_tar", 3.4)
    # Lobby: a tank with a tunnel through it, and the counter as a wave.
    c = s.inside(lobby)
    tank(c, 14, 31, 31, 49, 1.6, 17, 3)
    tank(c, 43, 31, 60, 49, 1.6, 17, 5)
    c.ghost().box("p_black", 31, 30.6, 13, 43, 49.4, 18.2)
    c.ghost().text("p_white", "THE DEEP", 37, 30.5, 14.2, 2.6, font="BAUHAUS")
    for i in range(3):
        c.to(37, 35 + i * 5.5, 13).put("Downlight" if i == 1 else "DownlightOff", 0, 0)
    for i in range(7):
        a = -36 + i * 12
        c.to(37 + 30 * math.sin(math.radians(a)), 47 - 30 * math.cos(math.radians(a)), 0, a).put("Desk", 0, 0, 0, 0, 1.2) if i not in (3,) else None
    c.put("TableLamp", 31.5, 17, 5.1)
    fit.loot(s, lobby, "W", 47, "VendingMachine")
    fit.loot(s, lobby, "E", 44, "FilingCabinet")
    for q in ((8, 8), (66, 8)):
        c.put("LobbySofa", *q)
    for q in ((4, 34), (70, 34)):
        c.put("PotPalm", *q)
    c.put("LuggageCart", 52, 9, 0, 70)
    c.put("Suitcase1", 46, 10, 0, 20)
    fit.rubble(s, lobby, 3, 18, "ceil")
    # Aquarium: columns, a tank that burst and a wreck of a galleon among the corals.
    c = s.inside(sea)
    for q in ((11, 12), (24, 10), (44, 12)):
        c.put("TankColumn", *q)
    tank(c, 2, 33, 24, 52, 2.4, 15, 9)
    c.box("p_black", 34, 26, 0, 54, 42, 2.4)
    for a, b, h in (((34, 26), (54, 26), 5), ((54, 26), (54, 42), 11), ((54, 42), (34, 42), 8)):
        c.ghost().wall("tank_glass", a, b, 2.4, h, 0.3)
    corals(c, 36, 28, 52, 40, 2.4, 9, 12, 6)
    g = c.ghost()
    ribs = [(-5, 0.6), (-3, 1.0), (-1, 1.15), (1, 1.1), (3, 0.9)]
    q = c.to(44, 34, 2.6, 20)
    for t, r in ribs:
        for e in (-1, 1):
            pts = [(t * 1.7, 0, 0.4), (t * 1.7, e * 2.6 * r, 1.4), (t * 1.7, e * 3.4 * r, 3.6), (t * 1.7, e * 3.0 * r, 5.6 * r)]
            for a, b in zip(pts, pts[1:]):
                q.ghost().beam("beam_wood", a, b, 0.4)
    q.ghost().beam("beam_wood", (-9.5, 0, 1.4), (7, 0, 0.3), 0.6)
    q.ghost().beam("beam_wood", (0, 0, 0.3), (1.5, 0.8, 10), 0.45)
    shell.debris(c, 28, 20, 52, 25.5, 22, 8, "glass", (0.4, 1.3))
    shell.debris(c, 28, 18, 54, 25, 12, 9, "coral", (0.5, 1.4))
    fit.put(s, sea, "N", 40, "MetroBench")
    fit.loot(s, sea, "N", 48, "WoodenCrate")
    c.ghost().text("neon_cyan", "OCEAN HALL", 28, 53.4, 14.5, 2.4, font="BAUHAUS", deep=0.2)
    # Buffet
    c = s.inside(food)
    fit.put(s, food, "N", 12, "ServingLine", off=1.8)
    fit.put(s, food, "N", 47, "ServingLine", off=1.8)
    for i, (x_, y_) in enumerate(((12, 10), (30, 11), (46, 10), (12, 34), (30, 32), (46, 34))):
        c.put("RoundTable", x_, y_)
        for j in range(3):
            c.to(x_, y_, 0, j * 120 + i * 35).put("DinerChair", 0, 2.8)
    c.put("PopcornCart", 50, 22, 0, -70)
    fit.put(s, food, "E", 27, "DrinkFridge")
    fit.loot(s, food, "W", 40, "ToolCart")
    fit.rubble(s, food, 13, 16, "ceil")
    # Behind
    for a in (6, 15):
        fit.put(s, lifts, "W", a, "LiftDoor")
        fit.put(s, lifts, "E", a, "LiftDoorOpen" if a == 15 else "LiftDoor")
    for a in (8, 34):
        fit.put(s, change, "N", a, "LockerBankOpen0")
    fit.put(s, change, "W", 11, "LockerBank")
    for a in (22, 28.5):
        fit.put(s, change, "S", a, "Shower")
    fit.put(s, change, "E", 12, "Sinks")
    s.inside(change).put("MetroBench", 14, 13)
    fit.loot(s, change, "N", 43, "Locker")
    fit.loot(s, change, "N", 45.6, "Locker")
    fit.loot(s, change, "E", 19, "WallMedkit")
    fit.put(s, pool, "W", 11, "Couch")
    fit.put(s, pool, "E", 6, "DrinkFridge")
    fit.loot(s, pool, "E", 17, "VendingMachine")
    fit.free(s, pool, 25, 10, "PotPalm")
    for a, n in ((5, "Oven"), (13, "KitchenSink")):
        fit.put(s, cook, "N", a, n)
    fit.put(s, cook, "W", 6, "Fridge")
    fit.loot(s, cook, "E", 6, "WoodenCrate")
    for a in (4, 9, 14):
        q = s.side(linen, "W", a + 1)
        q.box("p_white", -2, -3, 0, 2, 0, 4, 0.1)
        q.ghost().rod("chrome", (0, -3.06, 2), (0, -3, 2), 1.3, sides=14)
        q.ghost().rod("window_dark", (0, -3.1, 2), (0, -3.05, 2), 1.0, sides=14)
    fit.put(s, linen, "E", 13, "SupplyRack")
    fit.loot(s, linen, "N", 9, "ToolCart")
    for a in (46, 78, 108, 142):
        fit.put(s, hall, "S", a, f"Painting{a % 3}", z=7)
    fit.rubble(s, hall, 17, 16, "ceil")
    return s


def wave(x, n):
    """How far the balconies go out at a point of a floor."""
    return 4.2 + 2.6 * math.sin(x / 150 * 2 * math.pi * 1.5 + n * 0.62) + 1.1 * math.sin(x / 21 + n * 1.3)


def balconies(k, s):
    for n in range(1, COUNT + 1):
        x1 = ENDS.get(n, tower.W)
        z = s.level(n)
        for y0, e in ((-1, -1), (tower.D + 1, 1)):
            m = int(x1 / 6.25)
            pts, low = [], z - 1.0
            line = []
            for i in range(m + 1):
                x = i * 6.25
                o = max(1.8, wave(x + (40 if e > 0 else 0), n)) * (1 if 0 < i < m or x1 < 150 and i == m else 0.55)
                line.append((x, y0 + e * o))
            for x, y in line:
                pts += [(x, y0, low), (x, y, low), (x, y, z + 0.1), (x, y0, z + 0.1)]
            faces = []
            for i in range(m):
                a, b = i * 4, i * 4 + 4
                q = [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3)]
                faces += [f[::-1] for f in q] if e > 0 else q
            ends = [(0, 1, 2, 3), (m * 4 + 3, m * 4 + 2, m * 4 + 1, m * 4)]
            faces += ends if e < 0 else [f[::-1] for f in ends]
            k.ghost().mesh("tower_white", pts, faces)
            rng = np.random.default_rng(n * 2 + (e > 0))
            for i, (a, b) in enumerate(zip(line, line[1:])):
                if rng.random() < 0.13:
                    continue
                f = k.ghost()
                f.wall("window_teal", (a[0], a[1] - e * 0.3), (b[0], b[1] - e * 0.3), z + 0.1, z + 3.1, 0.12)
                f.beam("chrome_old", (a[0], a[1] - e * 0.3, z + 3.2), (b[0], b[1] - e * 0.3, z + 3.2), 0.25)


def front(k):
    """The canopy, as a shell, the waves of light and the name."""
    g = k.ghost()
    m = 93
    for i in range(9):  # Ribs of the shell.
        a = math.radians(-64 + i * 16)
        tip = (m + 44 * math.sin(a), -17, 13 + 13 * math.cos(a))
        back = (m + 20 * math.sin(a), -1.4, 14 + 4 * math.cos(a))
        g.beam("enamel_pink", back, tip, 0.8, 0.8)
        if i < 8:
            b = math.radians(-64 + (i + 1) * 16)
            t2 = (m + 44 * math.sin(b), -17, 13 + 13 * math.cos(b))
            b2 = (m + 20 * math.sin(b), -1.4, 14 + 4 * math.cos(b))
            mid = tuple((p + q) / 2 + (0, -0.8, 1.6)[j] for j, (p, q) in enumerate(zip(tip, t2)))
            shell.both(g, "tower_pink", [back, tip, mid, b2, t2], [(0, 1, 2), (0, 2, 3), (3, 2, 4)])
            N.tube(k, "pink" if i % 2 else "cyan", [(*tip[:2], tip[2] + 0.5), (*mid[:2], mid[2] + 0.5), (*t2[:2], t2[2] + 0.5)], 0.18, i not in (2, 6))
    for q in (-39, -13, 13, 39):
        k.box("tower_white", m + q - 0.8, -17, -0.6, m + q + 0.8, -15.4, 13 + 13 * math.cos(math.asin(min(1, abs(q) / 44))))
    k.box("sidewalk", m - 44, -17.5, -0.6, m + 44, -1.2, 0)
    # The name, over the parapet
    t = k.to(m, -1.6, HIGH + 3.4)
    for q in (-34, -17, 0, 17, 34):
        t.ghost().beam("steel_dark", (q, 0.6, -2), (q, 0.6, 11), 0.4)
    t.ghost().beam("steel_dark", (-36, 0.6, 2.4), (36, 0.6, 2.4), 0.4)
    t.ghost().beam("steel_dark", (-36, 0.6, 6.4), (36, 0.6, 6.4), 0.4)
    N.letters(t, "MOONLIT REEF", 0, 1.6, 8.5, "cyan", "BAUHAUS", 0.72, 8, deep=0.6, back="enamel_blue", root=0.5)
    for j in range(3):
        N.tube(k.to(0, -1.5 - 0.02 * j), "cyan" if j != 1 else "blue", [(i * 3.1, 17.6 + j * 1.1 + 0.5 * math.sin(i * 0.9 + j)) for i in range(61)], 0.15, j != 2)
    # Fish that jump on both sides.
    for x, e in ((14, 1), (172, -1)):
        f = k.to(x, -8, 0)
        f.ghost().beam("steel_dark", (0, 0, -0.6), (0, 0, 13), 0.7)
        f.collide(-0.4, -0.4, 0, 0.4, 0.4, 13)
        out = [(-7, 0), (-5, 1.7), (-1, 2.7), (3, 2.1), (6.5, 0), (3, -2), (-1, -2.4), (-5, -1.4)]
        a = math.radians(38 * e)
        out = [(px * e * math.cos(a) - pz * math.sin(a), px * e * math.sin(a) * 1 + pz * math.cos(a) + 15) for px, pz in out]
        f.ghost().prism("enamel_teal", out, "y", -0.7, 0.7)
        tail = [(-6.5, 0), (-10.5, 3), (-9.5, 0), (-10.5, -3)]
        tail = [(px * e * math.cos(a) - pz * math.sin(a), px * e * math.sin(a) + pz * math.cos(a) + 15) for px, pz in tail]
        f.ghost().prism("enamel_teal", [tail[0], tail[1], tail[2]], "y", -0.5, 0.5)
        f.ghost().prism("enamel_teal", [tail[0], tail[2], tail[3]], "y", -0.5, 0.5)
        for yy in (-0.85, 0.85):
            N.tube(f.to(0, yy), "pink", out, 0.16, e > 0, True)


def chute(k, path, r=2.2, mat="p_yellow", posts=True, gap=()):
    """A slide: half a tube along a path of points, with its supports."""
    path = [np.array(p, float) for p in path]
    rings = []
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        side = np.cross(d, (0, 0, 1.0))
        side /= np.linalg.norm(side)
        up = np.cross(side, d)
        rings.append([p + side * math.cos(t) * r - up * math.sin(t) * r + up * r for t in np.linspace(-0.25, math.pi + 0.25, 8)])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        if i in gap:
            continue
        faces = []
        for j in range(7):
            f = (j, j + 1, 8 + j + 1, 8 + j)
            faces.append(f)
        shell.both(k, mat, list(a) + list(b), faces)
        c, d = path[i], path[i + 1]
        flat = math.hypot(*(d - c)[:2])
        m = np.eye(4)
        yaw, pitch = math.atan2(d[1] - c[1], d[0] - c[0]), math.atan2(d[2] - c[2], flat)
        x = np.array([math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch)])
        y = np.array([-math.sin(yaw), math.cos(yaw), 0])
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, np.cross(x, y), c
        long = float(np.linalg.norm(d - c))
        k.collide(0, -r * 0.7, -0.4, long, r * 0.7, 0.1, m)
        for e in (-1, 1):
            k.collide(0, e * r - 0.2, 0, long, e * r + 0.2, r, m)
        if posts and i % 3 == 1 and c[2] > 3:
            k.ghost().rod("steel_white", (c[0], c[1], -0.5), (c[0], c[1], c[2]), 0.4, sides=8)
            k.collide(c[0] - 0.3, c[1] - 0.3, 0, c[0] + 0.3, c[1] + 0.3, c[2] - 0.5)


def park(k):
    """The pools behind, dry, with their slides, chairs and a bar of juices."""
    y1 = 206
    w = PODIUM[0]
    parts.plate(k, "sidewalk", 0, 89.2, w, y1, -0.6, 0, POOLS)
    for x0, y0, a, b in POOLS:
        k.box("tile_pool", x0 - 0.6, y0 - 0.6, -DEEP - 0.6, a + 0.6, b + 0.6, -DEEP)
        for p, q in (((x0, y0), (a, y0)), ((a, y0), (a, b)), ((a, b), (x0, b)), ((x0, b), (x0, y0))):
            k.wall("tile_pool", p, q, -DEEP, 0, 1.0)
            k.ghost().wall("tile_white", p, q, 0, 0.25, 1.6)
        for i in range(1, 4):  # Lines on its bottom.
            k.ghost().box("tile_blue", x0 + 1, y0 + (b - y0) * i / 4 - 0.4, -DEEP, a - 1, y0 + (b - y0) * i / 4 + 0.4, -DEEP + 0.04)
        for i in range(5):  # Steps at a corner.
            k.box("tile_white", x0 + 0.5, y0 + 0.5, -DEEP, x0 + 8, y0 + 2 + (4 - i) * 1.6, -DEEP + (i + 1) * DEEP / 6)
        shell.dune(k, a - 22, y0 + 4, a - 0.6, b - 1, 4.4, (1, 0), int(a), z=-DEEP)
        shell.debris(k, x0 + 10, y0 + 4, a - 4, b - 3, 12, int(a), "palm_leaf", (0.8, 2.4), -DEEP)
    k.put("PoolChair", 60, 122, -DEEP, 70)
    k.put("Parasol1", 46, 128, -DEEP)
    shell.loot(k, "WoodenCrate", 34, 134, -DEEP, 25)
    # The tower of the slides
    t = k.to(62, 170)
    for x in (-7, 7):
        for y in (-7, 7):
            t.box("steel_white", x - 0.5, y - 0.5, 0, x + 0.5, y + 0.5, 34)
    for z in (9, 18, 27):
        parts.plate(t, "enamel_blue", -8, -8, 8, 8, z - 0.6, z, [(-7.2, -3.2, -2.7, 4.9)])
        parts.rail(t, [(-2, -7.8), (3.0 if z > 9 else 7.8, -7.8)], z)
        parts.rail(t, [(7.8, -7.8), (7.8, 7.8)] if z != 18 else [(7.8, 2.4), (7.8, 7.8)], z)
        parts.rail(t, [(7.8, 7.8), (-7.8, 7.8)], z) if z != 27 else parts.rail(t, [(1.6, 7.8), (-7.8, 7.8)], z)
        parts.rail(t, [(-7.8, 7.8), (-7.8, -7.8), (-7.4, -7.8)], z)
    for z in (0, 9, 18):  # One over the other: two that cross leave no room for the head
        parts.stairs(t.to(-4.9, -6.6, z), 4.4, 9, 11.4, "deck", "steel_white", "open", rail_mat="steel_white")
        parts.rail(t, [(-7.3, -3.4), (-2.5, -3.4), (-2.5, 0.6)] if z == 18 else [(-2.5, -3.4), (-2.5, 0.6)], z + 9)
    # The roof of the tower: a parasol of sheet.
    for x in (-7.4, 7.4):
        for y in (-7.4, 7.4):
            t.ghost().beam("steel_white", (x, y, 33), (x * 0.97, y * 0.97, 36.2), 0.35)
    for i in range(8):
        a, b = math.radians(i * 45 + 22.5), math.radians(i * 45 + 67.5)
        shell.both(t, "enamel_yellow" if i % 2 else "enamel_red", [(0, 0, 41), (12 * math.cos(a), 12 * math.sin(a), 35), (12 * math.cos(b), 12 * math.sin(b), 35)], [(0, 1, 2)])
    pts = [(5.4, 7.6, 27.1), (5.4, 12, 26.4)]
    for i in range(23):
        a = math.radians(180 - i * 32)
        pts.append((17 + 11.6 * math.cos(a), 12 + 11.6 * math.sin(a) * 1.0 + 4 * min(1, i / 3), 25.6 - i * 1.12))
    chute(t, pts + [(pts[-1][0] - 3, pts[-1][1] - 5, 0.5)], 2.3, "p_yellow", gap=(9,))
    chute(t, [(8, -1, 18.1), (13, -1.4, 17.2), (20, -4, 14.4), (25, -9, 11.2), (26, -16, 8), (24, -22, 4.5), (20, -28, 0.8), (17, -33, -3.8)], 2.3, "p_blue")
    # Lazy bits: a mushroom that threw water, chairs, parasols, palms.
    m = k.to(146, 120, -DEEP)
    m.ghost().rod("p_white", (0, 0, 0), (0, 0, 11), 1, 0.7, 12)
    m.collide(-0.8, -0.8, 0, 0.8, 0.8, 11)
    m.ghost().lathe("p_red", 0, 0, [(0.7, 10.2), (6, 10.4), (5.4, 12.6), (3, 14), (0, 14.6)], 20)
    rng = np.random.default_rng(9)
    for i in range(9):
        x = 18 + i * 8.4
        k.put("PoolChair", x, 153, 0, rng.uniform(-12, 12))
        if i % 3 == 0:
            k.put(f"Parasol{i // 3}", x + 4, 149)
    for i in range(5):
        k.put("PoolChair", 126 + i * 9.5, 146, 0, 180 + rng.uniform(-20, 20))
    for q in ((5, 96), (106, 100), (106, 145), (180, 98), (180, 150), (8, 196), (104, 196), (178, 198)):
        k.put(f"PalmTree{rng.integers(4)}", *q, 0, rng.uniform(0, 360))
        k.ghost().box("sand", q[0] - 2.5, q[1] - 2.5, 0, q[0] + 2.5, q[1] + 2.5, 0.12)
    # Juices, under a roof of palm.
    b = k.to(146, 176)
    for x in (-13, 13):
        for y in (-7, 7):
            b.box("palm_bark", x - 0.5, y - 0.5, 0, x + 0.5, y + 0.5, 10)
    g = b.ghost()
    for i in range(3):
        o, z0 = 16.5 - i * 5.2, 9.4 + i * 2.6
        g.hexa("palm_leaf", [(-o, -o * 0.62, z0), (o, -o * 0.62, z0), (o, o * 0.62, z0), (-o, o * 0.62, z0)], [(-o + 5.4, -o * 0.62 + 4, z0 + 2.8), (o - 5.4, -o * 0.62 + 4, z0 + 2.8), (o - 5.4, o * 0.62 - 4, z0 + 2.8), (-o + 5.4, o * 0.62 - 4, z0 + 2.8)])
    for i in range(4):
        b.put("Counter", -7.5 + i * 5, -2)
        b.put("BarStool", -7.5 + i * 5, -6.6)
    b.put("WallShelf", 0, 6, 3)
    b.box("board_red", -4.5, 6, 0, 4.5, 6.5, 9)
    b.put("Shaker", -4, -3.6, 3.75)
    shell.loot(b, "WoodenCrate", 9.6, 3.6, 0, 80)
    N.letters(b.to(0, -10.6), "COCO LOCO JUICE", 0, 8.4, 1.9, "lime", "BAUHAUS", 0.7, 2)
    b.ghost().box("board_red", -13, -10.5, 8.1, 13, -10.2, 10.6)
    # The wall around
    for p, q, hole in (((0, 90), (0, y1), []), ((0, y1), (w, y1), [(84, 96, 0, 12)]), ((w, y1), (w, 90), [])):
        k.wall("stucco_teal", p, q, -0.6, 9, 1, hole)
        k.ghost().wall("tower_white", p, q, 9, 9.5, 1.6, [(a, b_, 9, 12) for a, b_, _, _ in hole])


def build(k):
    k = frame(k).of("Moonlit Reef")
    p = podium(k)
    front(k)
    t = k.to(*AT, HIGH).of("Moonlit Reef torre")
    s, guests = tower.tower(t, "Moonlit Reef", COUNT, "tower_white", SHUT, CUT_WEST, CUT_EAST, ENDS, ("paper_teal", "paper_cream", "paper_white"), "carpet_teal", "paper_teal", (15, 8.6, 1.2), "chrome_old", 5)
    s.build("roof_tar", 3)
    tower.torn(s, 4)
    tower.furnish(s, guests, 5)
    balconies(t, s)
    z = s.z[-1]
    crescent(t.to(34, 4, z))
    shell.loot(t, "MilitaryCrate", 44, 38, z, 20)
    shell.loot(t, "AmmoBox", 40, 36, z, 70)
    t.put("Sandbags", 40, 44, z, 10)
    t.put("Barrel", 34, 40, z)
    park(k.of("Moonlit Reef piscinas"))
    return p, s


def crescent(k):
    """A moon of tubes on the roof."""
    for q in (-6, 6):
        k.ghost().beam("steel_dark", (q, 0.8, 0), (q, 0.8, 20), 0.6)
        k.ghost().beam("steel_dark", (q, 0.8, 16), (q, 8, 0), 0.4)
    r, n = 13, 22
    out = [(r * math.cos(t), 21 + r * math.sin(t)) for t in np.linspace(math.radians(50), math.radians(310), n)]
    inn = [(5.2 + 10.4 * math.cos(t), 21 + 10.4 * math.sin(t)) for t in np.linspace(math.radians(73), math.radians(287), n)]
    pts = [(x, 0, z) for x, z in out] + [(x, 0, z) for x, z in inn] + [(x, 0.8, z) for x, z in out] + [(x, 0.8, z) for x, z in inn]
    faces = []
    for i in range(n - 1):
        faces += [(i, i + 1, n + i + 1, n + i), (2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1), (i, 2 * n + i, 2 * n + i + 1, i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
    k.ghost().mesh("enamel_cream", pts, faces)
    for path, c in ((out, "white"), (inn, "cyan")):
        N.tube(k.to(0, -0.2), c, path, 0.24)
    for x, z, q in ((9, 27, 1.8), (15, 19, 1.3), (6, 15, 1.1)):
        N.tube(k.to(0, -0.2), "amber", N.star(x, z, q), 0.14, z != 19, True, 0.6, True)
        k.ghost().beam("steel_dark", (-6, 0.4, z if z < 25 else 24), (x + q * 0.4, 0.4, z), 0.22)
