"""The Comet: a round tower of the space age with a saucer at its top. Below, the biggest arcade of the city and a room of stars."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell

PODIUM = (196, 136)
HIGH = 20
MID = (98, 86)  # The middle of the tower.
R, IN, CORE = 40, 19, 13  # Of the tower, half of the square of the corridor, and of the core.
FLOORS = 8
SHUT = (3, 5, 6)  # Of the tower: 1 is the first over the ground one.
DISH = 62  # Of the saucer.
TOP = HIGH + FLOORS * shell.STOREY  # Floor of the saucer.
SKY = 18  # Its height.


def ring(k, mat, r, z0, z1, hole, n=32, under=None, solid=True):
    """A round slab with a square hole in its middle, of that half."""
    pts, faces, low = [], [], []
    angles = [2 * math.pi * i / n for i in range(n)]
    for a in angles:
        q = shapes.square(hole, a)
        x, y = math.cos(a), math.sin(a)
        pts += [(q * x, q * y, z1), (r * x, r * y, z1), (r * x, r * y, z0), (q * x, q * y, z0)]
    for i in range(n):
        a, b = i * 4, (i + 1) % n * 4
        faces += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1)]
        low.append((a + 2, a + 3, b + 3, b + 2))
    k.ghost().mesh(mat, pts, faces)
    k.ghost().mesh(under or mat, pts, low)
    if solid:
        step = 5
        m = int(2 * r / step)
        for i in range(m):
            y0 = -r + i * step
            y1 = y0 + step
            e = math.sqrt(max(0, r * r - max(abs(y0), abs(y1)) ** 2)) if max(abs(y0), abs(y1)) < r else 0
            e = max(e, math.sqrt(max(0, r * r - ((abs(y0) + abs(y1)) / 2) ** 2)) - 0.5)
            if y1 <= -hole or y0 >= hole:
                k.collide(-e, y0, z0, e, y1, z1)
            else:
                k.collide(-e, y0, z0, -hole, y1, z1)
                k.collide(hole, y0, z0, e, y1, z1)
                for a, b in ((y0, -hole), (hole, y1)):
                    if a < b:
                        k.collide(-hole, a, z0, hole, b, z1)


def core(k):
    levels = [0] + [HIGH + i * shell.STOREY for i in range(FLOORS + 1)] + [TOP + SKY]
    s = shell.Shell(k.to(MID[0] - 12, MID[1] - 12), 24, 24, levels, "paper_gold", 1.0, 5)
    last = len(levels) - 1
    s.stairwell(0, 0, 1, last, "paper_white", "Escalera", True, {1: 2, last: 2}, skin="enamel_teal")
    for n in range(1, last + 1):
        shut = n - 1 in SHUT
        s.door(n, "x", 0, 6, 5.4, 9, "DoorGrey", 0 if shut else 80, shut="inside" if shut else "", trim="steel_red")
    s.build("roof_tar", 0)
    return s


def rib(k, r, z0, z1, a, mat, out=1.0, wide=1.2):
    q = k.to(0, 0, 0, math.degrees(a))
    q.ghost().box(mat, r - 0.6, -wide / 2, z0, r + out, wide / 2, z1)


def outside(k, n, z, rng):
    """The windows around a floor, in 32 sides."""
    shut = n in SHUT
    m = 32
    for i in range(m):
        a, b = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m
        p, q = (R * math.cos(a), R * math.sin(a)), (R * math.cos(b), R * math.sin(b))
        w = math.dist(p, q)
        f = k.to(p[0], p[1], z, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])))
        color = ("tower_mint", "tower_white", "tower_white", "tower_mint")[i % 4]
        f.box(color, 0, 0, -1.2, w, 1, 2.2)
        f.box("tower_white", 0, 0, 10, w, 1, 12.8)
        f.ghost().box("chrome_old", 0, -0.25, 2.0, w, 0.05, 2.4)
        f.ghost().box("chrome_old", 0, -0.25, 9.8, w, 0.05, 10.2)
        dice = rng.random()
        if shut:
            f.ghost().box("window_dark", 0, 0.4, 2.2, w, 0.5, 10)
        elif dice < 0.45:
            f.ghost().box("glass", 0, 0.4, 2.2, w, 0.5, 10)
        else:
            for x, e in ((0, 1), (w, -1)):
                for zz, u in ((2.2, 1), (10, -1)):
                    if rng.random() < 0.55:
                        d, h = rng.uniform(0.2, 0.8) * w, rng.uniform(1, 5)
                        f.ghost().prism("glass", [(x, zz), (x + e * d, zz), (x + e * d * 0.4, zz + u * h * 0.4), (x, zz + u * h)], "y", 0.4, 0.5)
            if dice > 0.9:
                shell.boards(f.to(w / 2, 1.4, 2.2).ghost(), w - 1, 7.8, rng)
        f.collide(0, 0.2, 2.2, w, 0.7, 10)
        if i % 2 == 0:
            rib(k, R, z - 1.2, z + 12.8, a, "tower_white", 1.1)


def wedge(k, z, n, seed, colors):
    """The eight rooms of a floor and the corridor around the core."""
    f0 = k.to(0, 0, z)
    h = 12.6
    g0 = f0.ghost()
    carpet = "carpet_star" if n % 2 else "carpet_teal"
    for a, b, c, d in ((-IN, -IN, IN, -CORE), (-IN, CORE, IN, IN), (-IN, -CORE, -CORE, CORE), (CORE, -CORE, IN, CORE)):
        g0.box("carpet_star", a, b, 0, c, d, 0.06)
        g0.box("ceil", a, b, h, c, d, h + 0.2)
    rng = np.random.default_rng(seed)
    for q in range(4):
        f = f0.to(0, 0, 0, q * 90)
        g = f.ghost()
        # The wall of the corridor, with its two doors.
        holes = [(IN - 9.5 - 2.6, IN - 9.5 + 2.6, 0, 8.9), (IN + 9.5 - 2.6, IN + 9.5 + 2.6, 0, 8.9)]
        f.wall("paper_gold", (-IN, IN + 0.25), (IN, IN + 0.25), 0, h, 0.5, holes)
        f.wall("paper_teal", (-IN - 0.4, IN + 0.75), (IN + 0.4, IN + 0.75), 0, h, 0.5, [(a + 0.4, b + 0.4, c, d) for a, b, c, d in holes])
        g.wall("panel_wood", (-IN, IN - 0.06), (IN, IN - 0.06), 0, 3.4, 0.12, holes)
        for e in (-1, 1):
            f.put("Sconce" if rng.random() < 0.4 else "SconceOff", e * 3.2, IN - 0.1, 6.6, 0)
        f.wall("paper_teal", (0, IN + 1), (0, R - 1.4), 0, h, 0.8)
        c = math.cos(math.pi / 4)
        f.wall("paper_teal", (IN + 0.2, IN + 0.2), ((R - 0.7) * c, (R - 0.7) * c), 0, h, 0.8)
        for s in (-1, 1):
            i = q * 2 + (s > 0)
            r2 = np.random.default_rng(seed * 10 + i)
            arc = [(s * (R - 0.2) * math.sin(t), (R - 0.2) * math.cos(t)) for t in np.linspace(0, math.pi / 4, 5)]
            floor = [(0, IN), (s * IN, IN)] + arc[::-1]
            g.prism(carpet, floor, "z", 0, 0.06)
            g.prism("ceil", floor, "z", h, h + 0.2)
            d = f.to(s * 9.5, IN + 0.5)
            parts.doorway(d, 5.2, 8.9, 1.0, "DoorWood", float(r2.choice([20, 45, 70, 85])), "wood_dark")
            # Bathroom, at the side of the diagonal
            y1 = 28.2
            f.wall("paper_white", (s * 13, IN + 1), (s * 13, y1), 0, h, 0.5, [(0.8, 4.6, 0, 8)])
            f.wall("paper_white", (s * 12.75, y1), (s * (y1 - 0.6), y1), 0, h, 0.5)
            g.prism("tile_white", [(s * 13.2, IN + 1), (s * 19.6, IN + 1), (s * (y1 - 0.8), y1 - 0.2), (s * 13.2, y1 - 0.2)], "z", 0.05, 0.1)
            for a, b, u, v in ((IN + 1.6, IN + 1.85, 0, 8), (IN + 5.55, IN + 5.8, 0, 8), (IN + 1.6, IN + 5.8, 8, 8.3)):
                g.box("wood_dark", s * 13 - 0.35, a, u, s * 13 + 0.35, b, v)
            f.put("Bathtub", s * 19.4, y1 - 0.3, 0.05, 0)
            f.put("Lavatory", s * 16.8, IN + 1.1, 0.05, 180)
            f.put("Washstand", s * 13.3, IN + 7.0, 0.05, 90 * s, 0.62)
            if r2.random() < 0.25:
                shell.loot(f, "WallMedkit", s * 16.8, IN + 1.8, 5.2, 180)
            # The room
            v = r2.integers(3)
            f.put(f"HotelBed{v}", s * 0.45, 30.5, 0.05, 90 * s)
            for y in (25.8, 35.2):
                f.put("BedsideTable", s * 0.45, y, 0.05, 90 * s)
                f.put("TableLamp" if r2.random() < 0.3 else "TableLampOff", s * 1.3, y, 2.25)
            f.put(f"Painting{r2.integers(3)}", s * 0.42, 30.5, 7.2, 90 * s)
            f.put("Television", s * 17, y1 + 0.3, 0.05, 180)
            f.put("ArmSeat", s * 10.9, 34.7, 0.05, s * -15)
            f.put("FloorLamp" if r2.random() < 0.4 else "FloorLampOff", s * 14, 35, 0.05)
            dice = r2.random()
            if dice < 0.3:
                shell.loot(f, ("BunkChest", "WoodenCrate", "AmmoBox", "MilitaryCrate")[r2.integers(4)], s * 11, 30.6, 0.05, r2.uniform(-8, 8))
            elif dice < 0.6:
                f.put(("SuitcaseOpen", "Suitcase1", "Backpack0")[r2.integers(3)], s * 11, 30, 0.05, r2.uniform(0, 360))
            if r2.random() < 0.5:
                shell.debris(f, min(s * 9, s * 14), 28.6, max(s * 9, s * 14), 36, 7, seed + i, "ceil", (0.4, 1.4), 0.05)
    # What there is in the corridor: the lifts, a machine, ice.
    f0.put("LiftDoorOpen" if n % 3 == 1 else "LiftDoor", 6, -CORE, 0.05, 0)
    f0.put("LiftDoor", CORE, 4, 0.05, 90)
    f0.put("Painting1", CORE, -6, 7, 90)
    f0.put("IceBox", -CORE, 3, 0.05, -90) if n % 2 else shell.loot(f0, "VendingMachine", -CORE - 1.65, 3, 0.05, -90)
    f0.put("Painting2", 0, CORE, 7, 180)
    f0.put("PotPalm", 17, 17, 0.05)
    f0.put("PotPalm", -17, -17, 0.05)
    shell.debris(f0, -18, -18, 18, -14, 8, seed, "ceil", (0.4, 1.4))
    shell.debris(f0, 13.8, -10, 18, 16, 8, seed + 1, "ceil", (0.4, 1.4))
    shell.debris(f0, -10, 13.8, 14, 18, 6, seed + 2, "ceil", (0.4, 1.4))


def saucer(k):
    """The room that turned over the city: soda, music and a dance floor of lights."""
    z = TOP
    g = k.ghost()
    ring(k, "core", DISH - 1, z - 1.2, z, CORE - 1, 48)
    ring(k, "terrazzo_cream", DISH - 2, z, z + 0.06, CORE - 0.2, 48, solid=False)
    g.lathe("tower_white", 0, 0, [(R - 0.5, z - 9), (R + 3, z - 8.6), (DISH - 4, z - 3), (DISH, z - 1.4), (DISH, z + 1.6), (DISH - 1, z + 1.6)], 48)
    g.lathe("tower_white", 0, 0, [(DISH - 1.1, z + 1.7), (DISH - 1.1, z)], 48)
    roof = z + SKY
    ring(k, "roof_tar", 34, roof - 1.2, roof, CORE - 1, 48)
    g.lathe("tower_white", 0, 0, [(DISH + 3.9, z + 11.6), (DISH + 4.6, z + 12.2), (DISH + 3.4, z + 13), (46, z + 17.4), (34, roof + 0.1), (33, roof + 1.4), (32.4, roof + 1.4), (32.4, roof)], 48)  # The roof
    g.lathe("ceil_dark", 0, 0, [(CORE + 1, roof - 1.3), (34, roof - 1.3), (46, z + 16), (DISH + 2, z + 11.8), (DISH + 4, z + 11.6)], 48)
    n = 48
    rng = np.random.default_rng(5)
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p, q = (math.cos(a), math.sin(a)), (math.cos(b), math.sin(b))
        r0, r1 = DISH - 0.6, DISH + 2.4
        g.beam("chrome_old", (p[0] * r0, p[1] * r0, z + 1.5), (p[0] * r1, p[1] * r1, z + 12), 0.35)
        if i in (30, 31, 32, 33):
            pass  # Where the wind comes in.
        elif rng.random() < 0.7:
            shell.both(k, "glass", [(p[0] * r0, p[1] * r0, z + 1.6), (q[0] * r0, q[1] * r0, z + 1.6), (q[0] * r1, q[1] * r1, z + 12), (p[0] * r1, p[1] * r1, z + 12)], [(0, 1, 2, 3)])
        m = k.to((p[0] + q[0]) / 2 * (DISH + 0.4), (p[1] + q[1]) / 2 * (DISH + 0.4), z, math.degrees((a + b) / 2))
        m.collide(-1, -4.2, 0, 0.6, 4.2, 12)
        t = 1 if i not in (7, 8, 21, 40) else 0
        N.tube(k, "amber" if i % 8 < 4 else "pink", [(p[0] * (DISH + 4.7), p[1] * (DISH + 4.7), z + 12.2), (q[0] * (DISH + 4.7), q[1] * (DISH + 4.7), z + 12.2)], 0.2, bool(t))
        if i % 2 == 0:
            N.bulbs(k.to(p[0] * (DISH + 0.1), p[1] * (DISH + 0.1), z + 0.2, math.degrees(a) + 90), [(-0.2, 0), (0.6, 0)], 2, 0.5, i)
    for i in range(16):  # Ribs under the plate.
        a = 2 * math.pi * i / 16
        c, s = math.cos(a), math.sin(a)
        g.beam("enamel_teal", (c * (R + 0.6), s * (R + 0.6), z - 14), (c * (DISH - 3), s * (DISH - 3), z - 3.4), 1.0, 1.6)
    # Inside. The dance floor, of plates of colours, in the south.
    f = k.to(0, 0, z + 0.06)
    for i in range(6):
        for j in range(4):
            c = ("p_violet", "p_teal", "p_blue", "p_pink")[(i + j * 3) % 4]
            on = (i * 5 + j * 7) % 6 == 0
            f.ghost().box(N.NEON[("violet", "cyan", "pink")[(i + j) % 3]] if on else c, -12 + i * 4 + 0.1, -40 + j * 4 + 0.1, 0, -8 + i * 4 - 0.1, -36 + j * 4 - 0.1, 0.12)
    f.put("SpeakerStack", -19, -44, 0, -25)
    f.put("SpeakerStack", 19, -44, 0, 25)
    f.put("MicStand", 0, -46)
    f.put("Spot", -8, -30, roof - z - 1.4)
    f.put("SpotOn", 8, -30, roof - z - 1.4)
    for i in range(9):  # The counter, round, at the north of the core.
        a = math.radians(38 + i * 13)
        f.to(31 * math.cos(a), 31 * math.sin(a), 0, math.degrees(a) + 90).put("Counter", 0, 0, 0, 0, 1.42)
        if i not in (2, 7):
            f.put("BarStool", 37.2 * math.cos(a), 37.2 * math.sin(a), 0)
    f.put("SodaFountain", 0, 32.5, 5.3, 180)
    f.put("Shaker", 12, 30.6, 5.3)
    f.put("CakeStand", -12, 30.6, 5.3)
    for x in (-7, 7):
        f.put("WallShelf", x, CORE, 3.4, 180)
        f.put("SteelCounter", x, CORE, 0, 180)
    f.ghost().text("neon_cyan", "ORBIT SODA LOUNGE", 0, -13.1, 10, 2.1, font="BAUHAUS", deep=0.25)
    for i in range(12):  # Tables at the windows
        a = math.radians(-20 + i * 20)
        x, y = 53 * math.cos(a), 53 * math.sin(a)
        if -70 < i * 20 - 20 < 200:
            f.put("RoundTable", x, y)
            for j in range(3):
                if (i * 3 + j) % 5:
                    f.to(x, y, 0, math.degrees(a) + j * 120).put("DinerChair", 0, 2.8, 0, 0)
    for a in (200, 222, 318, 335):
        t = math.radians(a)
        f.put("LobbySofa", 48 * math.cos(t), 48 * math.sin(t), 0, a) if a in (222, 318) else f.put("PotPalm", 50 * math.cos(t), 50 * math.sin(t), 0)
    for i, x in enumerate((-6, 0.0, 6)):
        f.put(f"Arcade{i}" + ("On" if i == 1 else ""), -CORE - 0.1, x, 0, -90)
        f.put(f"Arcade{i + 3}", CORE + 0.1, x, 0, 90)
    f.put("Jukebox", 7, -CORE - 0.1, 0, 0)
    shell.loot(f, "VendingMachine", 14, 22, 0, 160)
    shell.loot(f, "MilitaryCrate", -44, -14, 0, 70)
    shell.loot(f, "WeaponCabinet", 21, 17.6, 0, 130)
    shell.loot(f, "AmmoBox", -41, -18, 0, 20)
    f.put("Sandbags", -46, -25, 0, 65)
    shell.debris(f, -48, -40, -26, -18, 24, 4, "glass", (0.4, 1.6))
    shell.debris(f, 14, -30, 40, 10, 20, 6, "ceil_dark", (0.5, 2))
    f.put("ChandelierOff", -26, -24, roof - z - 1.3)
    # On its roof: the spire, with a comet.
    t = k.to(0, 22, roof)
    t.ghost().rod("enamel_red", (0, 0, 0), (0, 0, 10), 2.2, 1.2, 12)
    t.collide(-1.6, -1.6, 0, 1.6, 1.6, 10)
    t.ghost().rod("chrome_old", (0, 0, 10), (0, 0, 52), 0.8, 0.2, 8)
    for i, h in enumerate((14, 20, 26, 32)):
        t.ghost().lathe("enamel_yellow" if i % 2 else "enamel_teal", 0, 0, [(0, h - 0.8), (3.6 - i * 0.6, h), (0, h + 0.8)], 14)
    s = t.to(0, 0, 42)
    for i in range(12):
        a = i * math.pi / 6
        l = 7 if i % 3 == 0 else 4.2
        s.ghost().rod("chrome_old", (0, 0, 0), (l * math.cos(a), 0, l * math.sin(a)), 0.35, 0.08, 6)
        N.tube(s.to(0, -0.4), "amber", [(1.2 * math.cos(a), 1.2 * math.sin(a)), (l * 0.95 * math.cos(a), l * 0.95 * math.sin(a))], 0.13, i not in (4, 9))
    s.ghost().ball("bulb", 0, 0, 0, 1.3, 12, 8)
    s.light(0, -2, 0, (1, 0.7, 0.35), 3, 60)
    shell.loot(k, "MilitaryCrate", -24, 6, roof, 80)
    k.put("AirUnit", 24, -6, roof + 1.7, 0)


def podium(k):
    w, d = PODIUM
    s = shell.Shell(k, w, d, (0, HIGH), "tower_white", 1.2, 31)
    cx, cy = MID
    lobby = s.room(1, "Vestíbulo", 62, 0, 134, d, "paper_teal", "terrazzo_pink", "ceil", (4, 6), "Globe", dado="enamel_yellow", dark=0.5)
    s.gaps[2] = [(cx - 12, cy - 12, cx + 12, cy + 12)]
    play = s.room(1, "Galaxia", 0, 0, 62, 100, "paper_night", "carpet_star", "ceil_dark", (0, 0), skirt="p_violet")
    party = s.room(1, "Sala de fiestas", 0, 100, 62, d, "paper_violet", "carpet_star", "ceil", (3, 2), "Globe")
    grill = s.room(1, "Comet Grill", 134, 0, w, 58, "paper_cream", "terrazzo_green", "ceil", (3, 3), "Globe", dado="p_teal")
    cook = s.room(1, "Cocina", 134, 58, w, 84, "tile_white", "tile_floor", "ceil", (3, 1), "Downlight", clear=13, skirt=None)
    stars = s.room(1, "Sala de estrellas", 134, 84, w, d, "paper_night", "carpet_star", "ceil_dark", (0, 0), skirt="p_violet")
    for c in (86, 98, 110):
        s.door(1, "x", 0, c, 8, 11, "DoorWhite", (80, 15, 70)[(c - 86) // 12], True, trim="chrome")
    s.door(1, "y", 62, 28, 14, 12, None, trim="chrome")
    s.door(1, "y", 62, 78, 10, 12, None, trim="chrome")
    s.door(1, "y", 62, 118, 8, 10, "DoorWood", 70, True, trim="chrome")
    s.door(1, "x", 100, 31, 10, 11, None, trim="chrome")
    s.door(1, "y", 134, 28, 14, 12, None, trim="chrome")
    s.door(1, "y", 134, 70, 6, 9.2, "DoorWhite", 75, trim="chrome")
    s.door(1, "x", 58, 180, 7, 9.2, "DoorWhite", 60, True, trim="chrome")
    s.door(1, "y", 134, 108, 9, 10, "DoorWood", 75, True, trim="chrome")
    s.door(1, "x", d, 98, 9, 10, "DoorWhite", 75, True, trim="chrome")
    s.door(1, "y", 0, 118, 7, 9.4, "DoorGrey", 65, True)
    for c in (146, 165, 184):
        s.window(1, "x", 0, c, 15, 12, 2.4, (1, 2, 0)[c % 3], 4, 1, "chrome")
    for c in (12, 31, 50):
        s.window(1, "x", 0, c, 13, 10, 3, (2, 1, 3)[c % 3], 3, 1, "chrome")
    s.window(1, "y", w, 28, 18, 12, 2.4, 1, 4, 1, "chrome")
    s.build("roof_tar", 3)
    # Lobby
    c = s.inside(lobby)
    c.put("LobbySofa", 18, 20)
    c.put("LobbySofa", 54, 22)
    for i in range(7):
        a = math.radians(-90 + (i - 3) * 13)
        c.to(36 + 26 * math.cos(a), 74 + 26 * math.sin(a), 0, (i - 3) * 13).put("Desk", 0, 0, 0, 0, 1.16) if i != 0 else None
    c.put("TillDesk", 36, 46.8, 4.95, 180)
    c.put("TableLamp", 43, 48, 4.95)
    c.ghost().text("neon_amber", "THE COMET", 36, 72.8, 15, 3.4, font="MAGNETO", deep=0.3)
    fit.loot(s, lobby, "W", 50, "Locker")
    fit.loot(s, lobby, "E", 50, "FilingCabinet")
    for q in ((6, 8), (66, 8), (6, 128), (66, 128)):
        c.put("PotPalm", *q)
    c.put("LuggageCart", 60, 36, 0, 20)
    c.put("SuitcaseOpen", 50, 36, 0, 60)
    c.put("Suitcase2", 14, 34, 0, 10)
    core_ = k.to(cx, cy, 0.06)
    core_.put("LiftDoor", 6, -CORE)
    core_.put("LiftDoorOpen", CORE, -5, 0, 90)
    core_.put("LiftDoor", CORE, 5, 0, 90)
    core_.put("Painting1", -CORE, 0, 7, -90)
    shell.loot(core_, "VendingMachine", -CORE - 1.65, 7, 0, -90)
    core_.put("Couch", 0, CORE, 0, 180)
    fit.put(s, lobby, "E", 100, "RocketRide")
    fit.put(s, lobby, "W", 100, "PhotoBooth")
    fit.rubble(s, lobby, 6, 26, "ceil")
    arcade(s, play)
    # Parties
    c = s.inside(party)
    for i in range(3):
        c.put("BanquetTable", 12 + i * 19, 18, 0, 0, 1.0)
        for j in range(5):
            c.to(12 + i * 19, 18, 0, j * 72 + i * 11).put("DinerChair", 0, 4.4)
        c.put("CakeStand", 12.9 + i * 19, 19, 2.95)
    for i in range(14):
        c.ghost().ball(("p_red", "p_yellow", "p_blue", "p_pink")[i % 4], 3 + (i * 17) % 56, 3 + (i * 7) % 30, 0.6, 0.6, 8, 5)
    fit.put(s, party, "W", 28, "PlushShelf")
    fit.loot(s, party, "E", 30, "WoodenCrate")
    # Grill
    c = s.inside(grill)
    for i in range(5):
        fit.put(s, grill, "E", 7 + i * 6.4, "Booth")
    for i in range(6):
        c.put("Counter", 14 + i * 5, 47)
        c.put("BarStool", 14 + i * 5, 42.4)
    c.put("SodaFountain", 20, 46.8, 3.75)
    c.put("Shaker", 32, 46, 3.75)
    fit.put(s, grill, "N", 18, "WallShelf", z=3.4)
    fit.put(s, grill, "N", 28, "MenuBoard", z=8)
    for q in ((14, 14), (30, 13), (22, 30), (38, 30)):
        c.put("RoundTable", *q)
        for j in range(3):
            c.to(*q, 0, j * 120 + q[0]).put("DinerChair", 0, 2.8)
    fit.put(s, grill, "W", 48, "Jukebox")
    for a, n in ((8, "KitchenSink"), (22, "Oven"), (30, "Oven"), (40, "SteelCounter")):
        fit.put(s, cook, "N", a, n)
    fit.put(s, cook, "E", 8, "Fridge")
    fit.put(s, cook, "E", 15, "Fridge")
    fit.put(s, cook, "S", 24, "PantryShelf")
    fit.loot(s, cook, "S", 12, "ToolCart")
    fit.loot(s, cook, "N", 53, "WoodenCrate")
    # Room of stars: rows around a machine that drew the sky.
    c = s.inside(stars)
    c.box("p_black", 28, 18, 0, 34, 24, 2.6, 0.4)
    g = c.ghost()
    g.rod("steel_dark", (31, 21, 2.6), (31, 21, 5.4), 0.5, sides=8)
    for e in (-1, 1):
        g.ball("steel_dark", 31 + e * 2.0, 21, 6.4, 1.7, 12, 8)
        for i in range(8):
            a = i * math.pi / 4
            g.ball("bulb" if i % 3 else "bulb_off", 31 + e * 2.6, 21 + 1.5 * math.cos(a), 6.4 + 1.5 * math.sin(a), 0.2, 6, 4)
    g.beam("steel_dark", (28, 21, 6), (34, 21, 6), 0.8)
    for j, (y, yaw) in enumerate(((9, 180), (4, 180), (33, 0), (38.5, 0))):
        for x in (17, 31, 45):
            c.put("TheatreSeats", x, y, 0, yaw)
    rng = np.random.default_rng(8)
    for _ in range(90):
        x, y, q = rng.uniform(2, 60), rng.uniform(2, 50), rng.uniform(0.05, 0.16)
        g.box("bulb" if rng.random() < 0.7 else "neon_cyan", x - q, y - q, HIGH - 1.56, x + q, y + q, HIGH - 1.4)
    c.light(31, 21, 12, (0.5, 0.55, 1), 1.2, 40)
    fit.loot(s, stars, "E", 26, "WoodenCrate")
    fit.rubble(s, stars, 6, 10, "ceil_dark")
    return s


def arcade(s, r):
    """The hall of machines, with its planets hanging."""
    names = ("Arcade", "Arcade", "Arcade", "Arcade", "Pinball", "Pinball")
    fit.machines(s, r, "W", 2, 74, 1, 0.45, names)
    fit.machines(s, r, "N", 2, 24, 2, 0.4, ("Racer",))
    fit.machines(s, r, "N", 38, 60, 3, 0.5, ("Hoops",))
    fit.machines(s, r, "E", 36, 71, 4, 0.4, ("RollBall",))
    c = s.inside(r)
    for x, y, n in ((25, 30, 6), (25, 58, 6)):
        fit.island(s, r, x, y, n, int(y), 0.45, "y")
    c.put("AirHockey", 40, 18, 0, 90)
    c.put("AirHockey", 51, 18, 0, 86)
    c.put("DanceOn", 39, 52, 0, 0)
    c.put("Dance", 39, 53, 0, 180)
    fit.topple(c, 40, 71, 0.1, 220, -88, "Arcade2")
    fit.topple(c, 14, 79, 0.1, 20, -86, "Arcade4")
    fit.put(s, r, "W", 84, "PlushShelf")
    fit.loot(s, r, "E", 7, "VendingMachine")
    fit.loot(s, r, "E", 90, "WoodenCrate")
    fit.loot_free(s, r, 46, 60, "ToolCart", 25)
    z = HIGH - 1.4
    for i, (x, y) in enumerate(((12, 14), (12, 40), (12, 66), (36, 12), (36, 40), (36, 66), (52, 40), (30, 88), (52, 84))):
        c.to(x, y, z - 0.2).tilt(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float) @ np.diag([1, 1, 1, 1.0])).put(("TubePink", "TubeCyan", "TubeDead", "TubeViolet", "TubeAmber")[i % 5], 0, 0)
    g = c.ghost()
    for x, y, h, q, m in ((25, 14, 13, 2.6, "p_red"), (44, 32, 12.6, 3.4, "p_yellow"), (30, 78, 13.4, 2.2, "p_teal"), (50, 74, 13, 1.7, "p_violet")):
        g.rod("steel_dark", (x, y, h), (x, y, z), 0.06, sides=4)
        g.ball(m, x, y, h, q, 16, 10)
        if m == "p_yellow":
            g.beam("steel_dark", (x - q * 1.5, y, h + 0.1), (x + q * 1.5, y, h + 0.1), 0.12)
            g.lathe("enamel_cream", x, y, [(q * 1.4, h), (q * 2, h + 0.1), (q * 1.4, h + 0.2), (q * 1.4, h)], 24)
    N.letters(s.side(r, "S", 31), "GALAXY", 0, 13.6, 4.2, "violet", "BAUHAUS", 0.8, 3, y=-0.1)
    for i, n in enumerate(("rocket", "star", "fish", "sun")):
        fit.sprite_wall(s, r, "W", 12 + i * 20, n, 5, 11, i != 2)
    fit.rubble(s, r, 9, 26, "ceil_dark")


def front(k):
    """The folded roof of the entrance, the signs of the arcade and the pylon of the street."""
    w, d = PODIUM
    g = k.ghost()
    # Folds
    n = 10
    for i in range(n):
        x0 = 58 + i * 8
        lo, hi, t = 13.5, 18.5, 0.6
        for a, b, za, zb in ((x0, x0 + 4, lo, hi), (x0 + 4, x0 + 8, hi, lo)):
            p = [(a, -24, za), (b, -24, zb), (b, -1.2, zb), (a, -1.2, za)]
            g.hexa("enamel_yellow" if i % 2 else "tower_white", p, [(x, y, z + t) for x, y, z in p])
            N.tube(k.to(0, -24.2), "amber", [(a, za + 0.3), (b, zb + 0.3)], 0.14, i not in (3, 7))
    k.collide(58, -24, 14, 138, -1.2, 18)
    for x in (62, 86, 110, 134):
        for e in (-1, 1):
            g.beam("enamel_teal", (x, -20, -0.6), (x + e * 5, -20, 16), 0.9)
        k.collide(x - 0.8, -20.8, 0, x + 0.8, -19.2, 8)
    k.box("sidewalk", 58, -24.4, -0.6, 138, -1.2, 0)
    k.put("LuggageCart", 78, -9, 0, 30)
    k.put("LobbySofa", 128, -12)
    # Panels between the windows, and a star over each
    for x, c in ((2.6, "enamel_teal"), (21.5, "enamel_yellow"), (40.5, "enamel_teal"), (155.5, "enamel_teal"), (174.5, "enamel_yellow"), (193.4, "enamel_teal")):
        g.box(c, x - 2, -1.6, 1, x + 2, -1.2, 17)
        N.tube(k.to(0, -1.8), "pink", N.star(x, 19, 1.8, 0.35, 4, 90), 0.12, x != 40.5, True)
    t = k.to(31, -1.6, HIGH + 2.4)
    t.ghost().box("enamel_violet", -26, -0.2, 0, 26, 0.6, 10)
    N.letters(t, "GALAXY ARCADE", 0, 2.6, 5.2, "cyan", "BAUHAUS", 0.75, 6, y=-0.25)
    N.bulbs(t.to(0, -0.3), N.rect(51, 9, 0, 0.5), 1.8, 0.28, 4)
    for q in (-20, 0, 20):
        t.ghost().beam("steel_dark", (q, 0.6, 8), (q, 7, -2), 0.4)
    # The pylon: a rocket, and the name on a boomerang
    p = k.to(150, -14, 0)
    for e in (-1, 1):
        p.ghost().beam("enamel_red", (e * 3.4, 0, -0.6), (e * 1.0, 0, 62), 1.1, 1.6)
    p.collide(-3.8, -1, 0, 3.8, 1, 30)
    p.ghost().lathe("tower_white", 0, 0, [(0, 60), (2.2, 61), (3.4, 66), (3.2, 74), (1.6, 81), (0, 86)], 14)
    p.ghost().lathe("enamel_red", 0, 0, [(1.7, 80.6), (0.1, 90)], 10)
    for i in range(3):
        a = math.radians(i * 120)
        c, s = math.cos(a), math.sin(a)
        p.ghost().beam("enamel_red", (c * 2.6, s * 2.6, 65), (c * 6, s * 6, 58), 0.5, 4)
    for yaw in (90, -90):
        f = p.to(0, 0, 0, yaw)
        f.ghost().prism("enamel_blue", [(-13, 34), (11, 30), (15, 46), (-9, 52)], "y", -1.6, -0.1)
        N.tube(f.to(0, -1.8), "amber", [(-13, 34), (11, 30), (15, 46), (-9, 52)], 0.22, True, True)
        N.letters(f, "Comet", 0.5, 38.4, 8.4, "red", "MAGNETO", 1 if yaw > 0 else 0.6, 9, y=-1.7)
        f.ghost().box("enamel_cream", -9, -1.4, 20, 9, 0, 27)
        for i, l in enumerate(("ORBIT SODA LOUNGE", "ROOM OF STARS")):
            f.text("paint_black", l, 0, -1.42, 24.2 - i * 2.8, 1.7)
    for i in range(7):  # The tail
        N.tube(p.to(0, -0.2), ("amber", "pink", "red")[i % 3], [(4 + i * 0.2, 60 - i * 3), (8 + i * 0.7, 52 - i * 3.5)], 0.2, i != 4, False, 0.2, True)
        p.ghost().beam("steel_dark", (1, 0, 60 - i * 3), (4 + i * 0.2, 0, 60 - i * 3), 0.25)


def build(k):
    x, y, w, d = P.LOTS["comet"]
    k = k.of("The Comet").to(x + 4, y, P.KERB)
    p = podium(k)
    front(k)
    c = core(k)
    t = k.to(*MID).of("The Comet torre")
    rng = np.random.default_rng(4)
    for n in range(1, FLOORS + 1):
        z = HIGH + (n - 1) * shell.STOREY
        ring(t, "core", R + 0.6, z - 1.2, z, CORE - 1)
        outside(t, n, z, rng)
        if n not in SHUT:
            wedge(t, z, n, 100 + n, ())
    saucer(k.to(*MID).of("The Comet platillo"))
    return p, c
