"""Sundown Speedway: an oval where cars will run again. Stand, pits, tower of control and tyres. Frame of `motors`: x to the west, y to the south."""

import math

import numpy as np

import fit
import motors
import neon as N
import parts
import plan as P
import shapes
import shell

C = (194, 129)  # Middle of the oval
L = 91  # Half of the straight
R0, R1 = 62, 97  # Of its curves: inner and outer edge
STAND = ((40, 172), (216, 348))


def loop(r, n=16, l=L):
    """Points around, from the start of the straight of the stand."""
    out = [(C[0] - l + 2 * l * i / 8, C[1] - r) for i in range(8)]
    out += [(C[0] + l + r * math.sin(math.pi * i / n), C[1] - r * math.cos(math.pi * i / n)) for i in range(n)]
    out += [(C[0] + l - 2 * l * i / 8, C[1] + r) for i in range(8)]
    out += [(C[0] - l - r * math.sin(math.pi * i / n), C[1] + r * math.cos(math.pi * i / n)) for i in range(n)]
    return out


def ribbon(k, mat, r0, r1, z, skip=lambda i: False, mats=None):
    a, b = loop(r0), loop(r1)
    n = len(a)
    for i in range(n):
        if skip(i):
            continue
        j = (i + 1) % n
        m = mats[i % len(mats)] if mats else mat
        k.ghost().mesh(m, [(*b[i], z), (*b[j], z), (*a[j], z), (*a[i], z)], [(0, 1, 2, 3)])


def track(k):
    ribbon(k, "road_new", R0, R1, 0.06)
    # Edges red and cream in the curves, a white line in the straights, and the marks of tyres
    curve = lambda i: 8 <= i < 24 or 32 <= i < 48
    ribbon(k, "", R0, R0 + 1.8, 0.1, lambda i: not curve(i), ("board_red", "enamel_cream"))
    ribbon(k, "", R1 - 1.8, R1, 0.1, lambda i: not curve(i), ("enamel_cream", "board_red"))
    ribbon(k, "paint_white", R0 + 1, R0 + 1.6, 0.1, curve)
    ribbon(k, "paint_white", R1 - 1.6, R1 - 1, 0.1, curve)
    for d in (9, 11.4, 21, 23.4):
        ribbon(k, "roof_tar", R0 + d, R0 + d + 0.8, 0.09, lambda i, d=d: (i * 7 + int(d)) % 5 == 0)
    g = k.ghost()
    g.box("paint_white", C[0] + 24, C[1] - R1 + 1.4, 0.1, C[0] + 26.4, C[1] - R0 - 1.4, 0.13)
    for i in range(8):  # Where each one starts
        x, y = C[0] + 10 - (i // 2) * 15 - (i % 2) * 6, C[1] - R1 + 11 + (i % 2) * 13
        for a, b in (((x, y - 4), (x, y + 4)), ((x, y - 4), (x - 6, y - 4)), ((x, y + 4), (x - 6, y + 4))):
            parts.line(g, "paint_white", a, b, 0.5, 0.12)
    for (a, b), yaw in (((C[0] - 30, C[1] + 80), 90), ((C[0] + 40, C[1] + 78), 90), ((C[0] - 60, C[1] - 79), -90)):
        q = g.to(a, b, 0.1, yaw)
        q.box("paint_amber", -0.5, -5, 0, 0.5, 3, 0.03)
        q.prism("paint_amber", [(-1.6, 3), (1.6, 3), (0, 6)], "z", 0, 0.03)


def walls(k):
    """The wall around, with its wires, and the low one of inside."""
    pts = loop(R1 + 1.4)
    n = len(pts)
    for i in range(n):
        a, b = np.array(pts[i]), np.array(pts[(i + 1) % n])
        if i == 3 or i == 4:  # The gate, before the middle of the stand
            a, b = (a, np.array((C[0] - 11, a[1]))) if i == 3 else (np.array((C[0] + 11, b[1])), b)
        d = float(np.hypot(*(b - a)))
        q = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        broken = i in (19, 38)
        q.box("limestone" if i % 3 else "limestone_old", 0, -0.7, -0.3, d + 0.2, 0.7, 1.4 if broken else 3.6)
        if broken:
            shell.debris(k, *(np.minimum(a, b) - 3), *(np.maximum(a, b) + 3), 9, i, "limestone_old", (0.6, 2))
            continue
        q.ghost().box(("enamel_red", "enamel_yellow", "enamel_teal")[(i // 4) % 3], 0, 0.7, 1.2, d, 0.76, 2.9)
        if 8 <= i < 48 or i in (0, 7):
            for x in np.arange(0, d, max(d / 2, 5)):
                q.ghost().rod("steel_grey", (x, 0, 3.4), (x, 0, 11), 0.18, sides=6)
                q.ghost().rod("steel_grey", (x, 0, 11), (x, 2.4, 13), 0.16, sides=5)
            for z in (5, 6.5, 8, 9.5, 11):
                q.ghost().beam("steel_grey", (0, 0, z), (d, 0, z), 0.07)
            if i not in (13, 14, 30):
                q.collide(0, -0.15, 3.6, d, 0.15, 11)
    for i in (10, 11, 12, 20, 21, 34, 35, 36, 44, 45):
        a, b = np.array(pts[i]), np.array(pts[(i + 1) % n])
        m = (a + b) / 2
        c = np.array(C, float)
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        q = k.to(*m, 0, yaw)
        q.put("TyreWall", 0, 2.3 if i % 2 else 2.4, 0, 180)
    inner = loop(R0 - 1.2)
    for i in range(n):
        a, b = np.array(inner[i]), np.array(inner[(i + 1) % n])
        if i in (0, 1, 6, 7):  # In and out of the pits
            continue
        d = float(np.hypot(*(b - a)))
        q = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        q.box("limestone", 0, -0.5, -0.3, d + 0.2, 0.5, 2)
        q.ghost().box("board_red" if i % 2 else "enamel_cream", 0, -0.56, 1.0, d, -0.5, 1.9)


def stand(k, x0, x1, seed):
    """Nine rows of seats that go up to the north, with rooms under them and a roof of steel."""
    rng = np.random.default_rng(seed)
    w = x1 - x0
    top, back = 17, 2.0
    n = 8
    f = k.to(x0, 0)
    front = 27.6
    deep, rise = (front - 3 - back) / n, (top - 4) / n
    for i in range(n):
        y, z = front - 3 - (i + 1) * deep, 4 + (i + 1) * rise - rise
        f.box("limestone", 0, y, z - 0.9, w, y + deep + 0.2, z)
        m = int(w / 11)
        for j in range(m):
            if j in (m // 3, 2 * m // 3 + 1):  # Steps
                f.box("limestone_dark", j * w / m + 3, y + deep - 1.0, z, j * w / m + 8, y + deep + 0.2, z + 0.1)
                f.box("limestone_dark", j * w / m + 3, y + 0.0, z, j * w / m + 8, y + deep / 2, z + rise / 2)
                continue
            if rng.random() < 0.1:
                continue
            f.box(("p_red", "p_yellow", "p_teal")[(j // 2) % 3], j * w / m + 0.6, y + 0.4, z + 0.9, (j + 1) * w / m - 0.6, y + 1.5, z + 1.15)
            f.ghost().box("steel_dark", j * w / m + 2, y + 0.7, z, j * w / m + 2.4, y + 1.2, z + 0.9)
            f.ghost().box("steel_dark", (j + 1) * w / m - 2.4, y + 0.7, z, (j + 1) * w / m - 2, y + 1.2, z + 0.9)
    parts.rail(f, [(0, front - 0.4), (w, front - 0.4)], 4, 3, "enamel_yellow", 2, 8)
    f.box("limestone", 0, front - 3, 3.1, w, front, 4)
    f.wall("limestone_old", (0, front - 0.5), (w, front - 0.5), -0.3, 3.2, 1)
    # The back and the sides, with doors to what is below
    doors = [(12, 20, 0, 9.4), (w / 2 - 7, w / 2 + 7, 0, 10), (w - 20, w - 12, 0, 9.4)]
    f.wall("brick_paint", (0, back - 0.6), (w, back - 0.6), -0.3, top - 0.8, 1, doors)
    f.wall("limestone", (0, back - 0.6), (w, back - 0.6), top - 0.8, top + 3, 1)
    for x in (0.5, w - 0.5):
        for i in range(n):
            y, z = front - 3 - (i + 1) * deep, 4 + i * rise
            f.box("brick_paint", x - 0.5, y, -0.3, x + 0.5, y + deep, z - 0.8)
        parts.rail(f, [(x, front - 3, 4), (x, back, top - rise)], 0, 3.2, "steel_dark", 2, 6)
    # Stairs from the track side of the lane, at each end
    e = w if x0 < 100 else 0
    s = 1 if x0 < 100 else -1
    q = f.to(e + s * 11.4, front - 1.6, 0, 90 * s)
    parts.stairs(q, 2.8, 4, 8.2, "walk", rails=(False, True))
    f.box("walk", min(e, e + s * 3.2), front - 3, 3.2, max(e, e + s * 3.2), front - 0.1, 4)
    # Under the rows: bar, toilets and the store
    for x in (w / 2 - 22, w / 2 + 22):
        f.wall("plaster_worn", (x, back), (x, back + 13), -0.3, 8, 0.8, [(5, 10, 0, 8)])
        f.wall("plaster_worn", (x, back + 0.2), (x, back + 6), 8, 12, 0.8)
    f.ghost().box("lino_dark", 1, back, 0, w - 1, back + 18, 0.06)
    r = f.to(w / 2, back + 13)
    for i in range(4):
        r.put("Counter", -9 + i * 5, 0, 0, 0)
    r.put("PopcornCart", 14, -6, 0, 30)
    f.put("DrinkFridge", w / 2 - 16, back + 0.2, 0, 180)
    f.put("PlasticSeats", w / 2 + 11, back + 0.2, 0, 180)
    f.put("PicnicTable", w / 2 - 14, back + 7)
    shell.loot(f, "VendingMachine", w / 2 + 19, back + 1.8, 0, 180)
    for i in range(4):
        f.put("ToiletStallOpen" if i % 2 else "ToiletStall", 6 + i * 4.4, back + 13)
    f.put("Sinks", 30, back + 13)
    f.wall("tile_old", (1, back + 13.5), (36, back + 13.5), 0, 9, 0.8)
    shell.loot(f, "WoodenCrate", w - 8, back + 11, 0, 10)
    shell.loot(f, "ToolCart", w - 30, back + 12, 0, 0)
    f.put("Barrel", w - 14, back + 12)
    f.put("CratePile", w - 36, back + 3)
    for x in (16, w / 2, w - 16):
        f.put("TubeAmber", x, back + 6, 9.4)
        f.ghost().rod("p_black", (x - 3, back + 5.8, 9.4), (x - 3, back + 5.8, 12.4), 0.05, sides=4)
        f.ghost().rod("p_black", (x + 3, back + 5.8, 9.4), (x + 3, back + 5.8, 12.4), 0.05, sides=4)
        f.light(x, back + 7, 8, (1, 0.85, 0.6), 1.2, 26)
    # The roof
    z = top + 17
    m = 6
    for i in range(m + 1):
        x = 1 + i * (w - 2) / m
        f.box("enamel_teal", x - 0.5, back - 0.5, top + 3, x + 0.5, back + 0.5, z - 2)
        f.ghost().beam("enamel_teal", (x, back, z - 2), (x, back + 24, z + 2.6), 0.6, 1.2)
        f.ghost().beam("enamel_teal", (x, back, z - 9), (x, back + 11, z), 0.4)
        f.ghost().beam("enamel_teal", (x, back, z - 2), (x, back - 1.8, z - 4), 0.4)
    for i in range(m):
        if (i + seed) % 4 == 3:
            continue
        a, b = 1 + i * (w - 2) / m, 1 + (i + 1) * (w - 2) / m
        shell.slope(f, "roof_sheet", a, b, back - 3, z - 1.9, back + 25, z + 3.4, 0.3)
    for j in range(4):
        y = back + 2 + j * 7
        f.ghost().beam("steel_dark", (1, y, z - 1.4 + j * 1.33), (w - 1, y, z - 1.4 + j * 1.33), 0.4, 0.5)
    return f


def pits(k):
    """Garages of the teams between the track and the grass, with a terrace on them, and the tower where races were told."""
    x0, y0 = C[0] - 66, C[1] - 34
    w, d, h = 108, 26, 13
    k.ghost().box("road", C[0] - 88, C[1] - R0 + 1, 0.03, C[0] + 88, y0, 0.08)
    s = shell.Shell(k.to(x0, y0, 0.3), w, d, (0, h), lambda n, side: "tower_white" if side != 2 else "stucco_old", 1.0, 81)
    names = ("Relámpago", "Estrella", "Tormenta", "Cometa")
    for i in range(4):
        r = s.room(1, f"Boxes {names[i]}", i * 22, 0, i * 22 + 22, d, ("paper_white", "plaster_green")[i % 2], "slab", "ceil", (1, 2), "Downlight", skirt=None)
        s.door(1, "x", 0, i * 22 + 11, 16, 10.4, None, trim=("enamel_red", "enamel_yellow", "enamel_teal", "enamel_violet")[i])
        if i < 3:
            s.door(1, "y", i * 22 + 22, 19, 6, 9, None)
    med = s.room(1, "Enfermería", 88, 0, w, d, "tile_white", "tile_floor", "ceil", (1, 2), "Downlight", skirt=None)
    s.door(1, "x", 0, 98, 7, 9.4, "DoorWhite", 70, True)
    s.door(1, "x", d, 33, 7, 9.4, "DoorGrey", 70, True)
    s.window(1, "x", d, 77, 12, 5, 4, 2, 3, 1)
    s.build("roof_tar", 1.2, "limestone")
    for i in range(4):
        r = s.named(f"Boxes {names[i]}")
        c = s.inside(r)
        if i != 2:
            c.put(f"RaceCar{i}", 11, 11, 0, 0 if i != 1 else 8)
        else:
            c.put("EngineStand", 9, 10, 0, 20)
            c.put("Tyres", 16, 14)
        fit.put(s, r, "N", 5.6 if i != 1 else 5.4, "Workbench", off=1.9) if i != 1 else None
        fit.put(s, r, "W", 6, "Tyres", off=2.2) if i in (0, 3) else None
        N.letters(k.to(x0 + i * 22 + 11, y0 - 0.6, 0.3), str((27, 8, 41, 66)[i]), 0, 10.9, 1.7, ("red", "amber", "cyan", "violet")[i], "ROCK", i != 1, i)
    fit.loot(s, s.named("Boxes Relámpago"), "N", 16, "ToolCart")
    fit.loot(s, s.named("Boxes Estrella"), "N", 17, "Locker")
    fit.loot(s, s.named("Boxes Tormenta"), "N", 16, "MilitaryCrate")
    fit.loot(s, s.named("Boxes Cometa"), "N", 17, "ToolCart")
    fit.put(s, med, "N", 5, "HospitalBed")
    fit.put(s, med, "N", 11, "HospitalBed")
    fit.put(s, med, "W", 6, "MedShelf")
    fit.loot(s, med, "E", 10, "WallMedkit", z=4)
    s.inside(med).put("DripStand", 14.4, 20)
    # Stairs outside to the terrace, by the side of the infirmary
    q = k.to(x0 + w + 2.4, y0 + d - 1, 0, 180)
    parts.stairs(k.to(x0 + w + 2.6, y0 + 1, 0), 4, h + 0.3, 19, "walk", kind="open", rail_mat="enamel_yellow")
    k.box("walk", x0 + w + 0.4, y0 + 20, h - 0.4, x0 + w + 4.8, y0 + d, h + 0.3)
    parts.rail(k, [(x0 + w + 4.6, y0 + 20), (x0 + w + 4.6, y0 + d - 0.2), (x0 + w + 1, y0 + d - 0.2)], h + 0.3, 3.4, "enamel_yellow", 2, 5)
    k.box("walk", x0 + w - 0.8, y0 + 21, h + 0.3, x0 + w + 1.2, y0 + d - 0.6, h + 1.4)
    t = k.to(x0, y0, h + 0.3)
    for a, n, b in ((20, "Parasol0", 12), (46, "Parasol1", 14), (78, "Parasol2", 10)):
        t.put(n, a, b)
        t.put("PicnicTable", a, b + 6)
    shell.loot(t, "WoodenCrate", 60, 20, 0, 40)
    shell.loot(t, "AmmoBox", 90, 6, 0, 10)
    # The tower, next to them
    v = shell.Shell(k.to(C[0] + 56, y0, 0.3), 26, 31, (0, 14, 28, 41), lambda n, side: "tower_white" if n < 3 else "enamel_red", 1.0, 91)
    v.stairwell(0, 8, 1, 3, "paper_white", "Escalera", True, skin="stucco_red")
    low = v.room(1, "Vestíbulo de la torre", 12, 0, 26, 31, "paper_cream", "lino", "ceil", (1, 2), "Downlight")
    mid = v.room(2, "Cronometraje", 12, 0, 26, 31, "paper_teal", "carpet_sand", "ceil", (1, 2), "Downlight")
    up = v.room(3, "Cabina de comentaristas", 12, 0, 26, 31, "foam_wall", "carpet_blue", "ceil_dark", (1, 1), "Downlight")
    v.door(1, "x", 0, 19, 7, 9.4, "DoorWhite", 70, True)
    v.window(2, "x", 0, 19, 10, 6, 3, 1, 3, 1)
    v.window(3, "x", 0, 19, 12, 7, 2.6, 2, 3, 1, "chrome_old")
    v.window(3, "y", 26, 15, 20, 7, 2.6, 1, 5, 1, "chrome_old")
    for n in (1, 2, 3):
        strip = v.room(n, f"Rellano {n}", 0, 0, 12, 8, "paper_white", "lino", "ceil", (1, 1), "Downlight")
        v.door(n, "y", 12, 4.4, 5, 8.6, None, trim="wood_dark")
        v.door(n, "x", 8, 6, 5.2, 8.6, None)
    v.build("roof_tar", 3, "limestone")
    fit.put(v, mid, "N", 7, "Workstation", off=1.8)
    fit.loot(v, mid, "E", 8, "FilingCabinet")
    fit.put(v, up, "S", 7, "Desk")
    v.inside(up).put("MicStand", 5, 5)
    v.inside(up).put("Chair", 8, 5, 0, 180)
    fit.loot(v, up, "N", 7, "WeaponCabinet")
    fit.loot(v, low, "N", 7, "VendingMachine")
    r = v.k.to(13, 13, 41)
    shell.loot(r, "MilitaryCrate", 6, -6, 0, 30)
    r.put("Sandbags", 6, -10.6)
    f = v.k.to(13, -1)
    e = v.k.to(26, 15, 0, 90)
    for i, ch in enumerate("RACE"):
        N.letters(e, ch, 0, 21 - i * 5.4, 4.4, "red", "ROCK", 1.0 if i != 1 else 0, i, y=-1.2)
    return s, v


def middle(k):
    """What is inside of the oval: the board of the times, a stage for who won, grass that died, and what was left on the track."""
    b = k.to(C[0] - 20, C[1] + 34)
    for x in (-18, 18):
        b.box("steel_dark", x - 0.8, -0.8, -0.3, x + 0.8, 0.8, 30)
        b.ghost().beam("steel_dark", (x, 0.8, 24), (x, 12, 0), 0.7)
    b.box("p_black", -22, -1.4, 12, 22, 0.6, 32)
    g = b.ghost()
    g.box("enamel_red", -22.4, -1.7, 32, 22.4, 0.8, 33)
    N.letters(b, "LAP 41", 0, 26.4, 3.6, "amber", "ROCK", 0.8, 3, y=-1.6)
    for i, (n, t) in enumerate(((27, "1:04.8"), (66, "1:05.1"), (8, "1:05.9"), (41, "- - -"))):
        z = 22.8 - i * 2.9
        g.text("paint_amber", str(i + 1), -17, -1.5, z, 2)
        g.text("paint_white", str(n), -8, -1.5, z, 2)
        g.text("paint_amber", t, 8, -1.5, z, 2)
    # Podium
    q = k.to(C[0] + 40, C[1] + 24, 0, 0)
    for x, h, n in ((0, 3.6, "1"), (-5, 2.4, "2"), (5, 1.4, "3")):
        q.box("enamel_teal", x - 2.4, -2.4, -0.1, x + 2.4, 2.4, h)
        q.ghost().text("paint_white", n, x, -2.45, h - 1.3, 1.1)
    q.box("tower_white", -10, 3, -0.1, 10, 3.6, 11)
    N.tube(q.to(0, 2.7), "amber", N.star(0, 7.4, 2.8, 0.46), 0.2, True, True, 0.3, True)
    k.ghost().box("sand", C[0] - 92, C[1] + 1, -0.05, C[0] + 92, C[1] + R0 - 3, 0.03)
    for e in (-1, 1):
        k.ghost().prism("sand", [(C[0] + e * 92, C[1] + 1), (C[0] + e * 150, C[1] + 1), (C[0] + e * 141, C[1] + 32), (C[0] + e * 122, C[1] + 51), (C[0] + e * 92, C[1] + 59)][::e], "z", -0.05, 0.03)
    # Trucks of the teams, tents and lights
    for n, x, y, yaw in (("Container0", 116, 142, 8), ("Container2", 118, 156, -4), ("Ambulance", 292, 122, 100), ("Bus1", 230, 172, 96), ("TentSmall", 150, 176, 6), ("Pickup0", 262, 150, 40)):
        k.put(n, x, y, 0, yaw)
    for x, y in ((104, 112), (284, 176), (104, 178), (310, 130)):
        k.put("FloodMast", x, y, 0, 180 if y < 130 else 0)
    shell.loot(k, "MilitaryCrate", 152, 172, 0, 20)
    shell.loot(k, "BunkChest", 128, 149, 0, 80)
    shell.loot(k, "WoodenCrate", 300, 134, 0, 20)
    for x0, y0, x1, y1, h, l in ((180, 166, 214, 188, 3, (0, 1)), (70, 116, 98, 146, 2.6, (-0.7, 0.7)), (318, 140, 342, 166, 2.4, (1, 0))):
        shell.dune(k, x0, y0, x1, y1, h, l, int(x0), z=-0.05)
    for x, y in ((90, 160), (250, 184), (170, 150), (330, 118), (212, 150)):
        k.put("DryBush", x, y, 0, x)
    # On the track
    for n, x, y, yaw in (("RaceCar0", 150, 40, 84), ("RaceCar2", 120, 52, 96), ("RaceCar1", 318, 66, 20), ("RaceCar3", 60, 200, -60), ("Wreck3", 246, 210, 14), ("RaceCar2", 268, 204, 70)):
        k.put(n, x, y, 0.06, yaw)
    for x, y in ((304, 60), (326, 80), (256, 201), (238, 204), (74, 192), (194, 60)):
        k.put("Cone", x, y, 0.06, x)
    k.put("Tyres", 292, 196, 0.06)
    k.put("RoadBlock", 200, 200, 0.06, 80)
    for x0, y0, x1, y1, h, l in ((20, 98, 44, 140, 2.8, (-1, 0)), (300, 186, 340, 214, 3.2, (0.7, 0.7)), (120, 210, 170, 224, 2.4, (0, 1))):
        shell.dune(k, x0, y0, x1, y1, h, l, int(y0), z=0)
    # A bridge of steel over the start, that carries the lights
    x = C[0] + 25
    y0, y1 = C[1] - R1 - 0.2, C[1] - R0 + 2.4
    for y in (y0, y1):
        for u in (-1.5, 1.5):
            k.box("enamel_red", x + u - 0.3, y - 0.3, -0.2, x + u + 0.3, y + 0.3, 22)
        for i in range(5):
            k.ghost().beam("enamel_red", (x - 1.5, y, i * 4), (x + 1.5, y, i * 4 + 4), 0.22)
    k.box("walk", x - 2, y0 - 0.6, 17.4, x + 2, y1 + 0.6, 18)
    parts.rail(k, [(x - 1.9, y0), (x - 1.9, y1)], 18, 3.4, "enamel_red", 2, 6)
    parts.rail(k, [(x + 1.9, y0), (x + 1.9, y1)], 18, 3.4, "enamel_red", 2, 6)
    parts.ladder(k, x, y1 + 0.9, 0, 17.8, 180)
    q = k.to(x - 2.2, (y0 + y1) / 2, 0, -90)
    q.ghost().box("enamel_dark", -13, -0.5, 18.4, 13, 0, 23)
    N.letters(q, "START", 0, 19, 3.2, "white", "ROCK", 0.8, 2, y=-0.6)
    for i in range(5):
        q.ghost().rod("bulb" if i == 1 else "bulb_off", (-6 + i * 3, -0.5, 16.4), (-6 + i * 3, -0.9, 16.4), 0.8, sides=10)
    q.ghost().box("p_black", -8, -0.5, 15.2, 8, 0, 17.6)
    shell.loot(k, "AmmoBox", x, y0 + 8, 18, 90)


def build(k):
    motors.library(k.store)
    x, y, w, d = P.LOTS["circuit"]
    k = k.of("Sundown Speedway").to(x + w, y + d, 0, 180)
    track(k)
    walls(k)
    for i, (a, b) in enumerate(STAND):
        stand(k.of(f"Sundown Speedway grada {i + 1}"), a, b, i + 2)
    pits(k.of("Sundown Speedway boxes"))
    middle(k.of("Sundown Speedway pista"))
