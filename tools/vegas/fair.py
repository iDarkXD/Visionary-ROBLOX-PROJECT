"""Dusty's Fun Fair, on the south: a carousel, bumper cars, a house of fear, a tower that drops, flying chairs, a big tent, stalls and food.
The coaster is in `coaster`. Frame: x to the east, y to the north; the gate is in the north, in front of Lantern Street."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell
import turret as T

GATE = 208
PLAZA = (208, 186)
CLOTHS = ("cloth_pink", "cloth_yellow", "cloth_blue", "cloth_green")


def library(store):
    if "Horse" in store.props:
        return
    p = kit.prop(store, "Horse").ghost()  # Of the carousel, on its pole; it looks to -y.
    p.hexa("enamel_cream", [(-0.8, -2, 3.2), (0.8, -2, 3.2), (0.9, 2, 3.2), (-0.9, 2, 3.2)], [(-0.8, -2, 4.9), (0.8, -2, 4.9), (0.7, 2, 5.0), (-0.7, 2, 5.0)])
    p.hexa("enamel_cream", [(-0.5, -2.8, 4.0), (0.5, -2.8, 4.0), (0.6, -1.2, 4.0), (-0.6, -1.2, 4.0)], [(-0.4, -3.4, 6.9), (0.4, -3.4, 6.9), (0.45, -2.2, 7.1), (-0.45, -2.2, 7.1)])
    p.hexa("enamel_cream", [(-0.4, -4.8, 5.6), (0.4, -4.8, 5.6), (0.45, -2.8, 6.0), (-0.45, -2.8, 6.0)], [(-0.35, -4.8, 6.3), (0.35, -4.8, 6.3), (0.45, -2.6, 7.2), (-0.45, -2.6, 7.2)])
    p.beam("p_pink", (0, -2.0, 7.2), (0, -0.9, 4.8), 0.3, 0.7, up=(1, 0, 0))
    p.beam("p_pink", (0, 2, 4.8), (0, 3.2, 2.8), 0.5, 0.6)
    for e in (-0.55, 0.55):
        p.beam("enamel_cream", (e, -1.7, 3.4), (e, -2.9, 2.2), 0.45)
        p.beam("enamel_cream", (e, -2.9, 2.2), (e, -2.3, 1.3), 0.4)
        p.beam("enamel_cream", (e, 1.7, 3.4), (e, 2.3, 2.1), 0.45)
        p.beam("enamel_cream", (e, 2.3, 2.1), (e, 1.8, 1.0), 0.4)
        p.box("p_yellow", e - 0.12, -3.1, 7.0, e + 0.12, -2.8, 7.5)
    p.box("vinyl_red", -0.95, -0.7, 4.0, 0.95, 0.9, 5.15, 0.1)
    p.rod("gold_old", (0, 0, 0), (0, 0, 14), 0.14, sides=6)
    p.collide(-0.9, -2.4, 1.5, 0.9, 2.2, 5)
    for i, body in enumerate(("p_red", "p_blue", "p_yellow", "p_teal")):  # Bumper cars
        p = kit.prop(store, f"Bumper{i}").ghost()
        out = [(3.0 * math.copysign(abs(math.cos(t)) ** 0.7, math.cos(t)), 3.8 * math.copysign(abs(math.sin(t)) ** 0.7, math.sin(t))) for t in (2 * math.pi * j / 14 for j in range(14))]
        p.prism("tyre", out, "z", 0.4, 1.5)
        p.prism(body, [(x * 0.86, y * 0.88) for x, y in out], "z", 1.5, 2.3)
        p.prism(body, [(x * 0.8, y * 0.8 if y < 0 else y * 0.8) for x, y in out if y < -1] , "z", 2.3, 3.1)
        p.box("vinyl_red", -1.6, 1.0, 2.3, 1.6, 1.8, 4.6, 0.1)
        p.rod("steel_dark", (0, -2.0, 2.4), (0, -0.7, 3.7), 0.1, sides=6)
        p.rod("steel_dark", (-0.7, -0.75, 3.7), (0.7, -0.75, 3.7), 0.16, sides=6)
        p.rod("chrome_old", (0, 2.7, 2.2), (0, 2.9, 12.2), 0.1, sides=6)
        p.box("bulb", -0.4, -3.5, 1.7, 0.4, -3.3, 2.1)
        p.collide(-2.7, -3.4, 0.4, 2.7, 3.4, 2.6)
    p = kit.prop(store, "Swing").ghost()  # A chair that hangs from its chains; its top is at z = 0.
    for e in (-0.8, 0.8):
        p.rod("steel_dark", (e, 0, 0), (e, 0, -15), 0.05, sides=4, caps=False)
    p.box("p_red", -0.9, -0.8, -15.4, 0.9, 0.8, -15.1)
    p.box("p_red", -0.9, 0.6, -15.1, 0.9, 0.8, -13.4)
    p = kit.prop(store, "Cone0").ghost()  # A big ice cream, of a stall
    p.lathe("enamel_yellow", 0, 0, [(0.1, 0), (2.2, 6)], 12)
    p.ball("p_pink", 0, 0, 6.6, 2.5, 12, 7)
    p.ball("enamel_cream", 0, 0, 9, 1.9, 12, 7)
    p.ball("p_red", 0, 0, 11, 0.6, 8, 5)


def ground(k):
    """Paths, the fence of boards and the lamps."""
    g = k.ghost()

    def path(x0, y0, x1, y1, mat="sidewalk_red"):
        k.box(mat, x0, y0, -0.3, x1, y1, 0.02)
        for a, b, c, d in ((x0 - 0.7, y0, x0, y1), (x1, y0, x1 + 0.7, y1)) if y1 - y0 > x1 - x0 else ((x0, y0 - 0.7, x1, y0), (x0, y1, x1, y1 + 0.7)):
            g.box("limestone_old", a, b, -0.2, c, d, 0.16)

    path(GATE - 13, PLAZA[1] + 34, GATE + 13, 344)
    shapes.disc(g, "sidewalk_red", *PLAZA, 38, 0.05, 2, 0, 40)
    path(40, PLAZA[1] - 8, PLAZA[0] - 34, PLAZA[1] + 8)
    path(PLAZA[0] + 34, PLAZA[1] - 8, 326, PLAZA[1] + 8)
    path(PLAZA[0] + 6, 100, PLAZA[0] + 22, PLAZA[1] - 32)
    path(PLAZA[0] + 6, 88, 290, 100)
    path(272, 54, 290, 88)
    # The fence: boards of colours, as high as one cannot see over
    rng = np.random.default_rng(6)
    line = [((1, 1), (543, 1)), ((543, 1), (543, 345)), ((543, 345), (GATE + 17, 345)), ((GATE - 17, 345), (1, 345)), ((1, 345), (1, 1))]
    for a, b in line:
        a, b = np.array(a, float), np.array(b, float)
        d = float(np.hypot(*(b - a)))
        n = max(1, round(d / 14))
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        for i in range(n):
            q = k.to(*(a + (b - a) * i / n), 0, yaw)
            w = d / n
            q.box("beam_wood", -0.4, -0.4, -0.3, 0.4, 0.4, 7.4)
            r = rng.random()
            if r < 0.07 or abs((a + (b - a) * (i + 0.5) / n)[1] - 172) < 7 and a[0] < 10:  # It lies on the sand, or it is the way of the west
                q.ghost().box("ply", 0.6, -4, 0, w - 0.6, 2, 0.3)
                continue
            q.box(("enamel_red", "enamel_cream", "enamel_teal", "enamel_yellow")[i % 4] if r < 0.8 else "ply", 0.4, -0.15, 0.5, w - 0.4, 0.15, 6.8)
            q.ghost().box("beam_wood", 0.4, 0.15, 5.6, w - 0.4, 0.4, 6.1)
            q.ghost().box("beam_wood", 0.4, 0.15, 1.4, w - 0.4, 0.4, 1.9)
    for x, y in ((GATE - 16, 300), (GATE + 16, 270), (GATE - 16, 240), (172, 172), (244, 200), (110, 196), (70, 176), (296, 176), (234, 120), (262, 104)):
        k.put("LamppostOn" if (x + y) % 3 else "Lamppost", x, y)
    for x, y, yaw in ((GATE - 17, 282, 90), (GATE + 17, 252, -90), (180, 160, 40), (236, 212, 220), (130, 197, 0), (90, 175, 180), (290, 197, 0)):
        k.put("PlazaBench", x, y, 0, yaw)
    for x, y in ((GATE + 16, 300), (176, 206), (240, 168), (300, 174), (60, 197)):
        k.put("Bin", x, y)
    for i, (x0, y0, x1, y1, h, l) in enumerate(((4, 300, 40, 342, 3.4, (-0.7, 0.7)), (244, 212, 262, 236, 2, (0, 1)), (150, 104, 184, 126, 2.4, (0, -1)), (4, 100, 18, 146, 3, (-1, 0)), (500, 60, 512, 110, 2.4, (1, 0)), (350, 40, 400, 60, 2.2, (0, -1)))):
        shell.dune(k, x0, y0, x1, y1, h, l, i, z=-0.05)
    for x, y in ((30, 210), (356, 130), (480, 120), (150, 210), (96, 104), (400, 60), (470, 270), (230, 60), (120, 50)):
        k.put("DryBush", x, y, 0, x)


def gate(k):
    """An arch of steel between two towers, with the sun of the fair."""
    y = 338
    for i, e in enumerate((-1, 1)):
        t = k.to(GATE + e * 21, y)
        T.turret(t, 6, (15,), 27, "enamel_cream", "limestone_old", ((3, 15, 2.4, 6), (9, 0, 3, 8)), ((9, 15, 2.4, 5, 3),), hatch=0 if i else 6, trim="enamel_red")
        T.crown(t, 6.3, 27, "enamel_yellow", 1.0, 2.4, False)
        T.cone(t, 6.5, 27.4, 15, ("enamel_red", "enamel_teal")[i], ball="cloth_yellow")
        for z in (4, 11, 18):
            t.ghost().lathe("enamel_red", 0, 0, [(6.45, z), (6.45, z + 2)], 12, 15)
        shell.loot(t, ("WoodenCrate", "AmmoBox")[i], 0, 2, 0, 0)
    f = k.to(GATE, y)
    pts = [(15 * math.cos(math.radians(a)), 17 + 8 * math.sin(math.radians(a))) for a in range(180, -1, -15)]
    for a, b in zip(pts, pts[1:]):
        f.ghost().beam("steel_dark", (a[0], 0, a[1]), (b[0], 0, b[1]), 1.4, 0.8, up=(0, 1, 0))
        f.ghost().beam("steel_dark", (a[0], 0, a[1] - 3), (b[0], 0, b[1] - 3), 1.0, 0.6, up=(0, 1, 0))
        f.ghost().beam("steel_dark", (a[0], 0, a[1] - 3), (b[0], 0, b[1]), 0.4)
    for yaw in (0, 180):
        q = f.to(0, 0, 0, yaw).to(0, -1)
        N.letters(q, "DUSTY'S", 0, 25.4, 4, "amber", "PLAYBILL", 0.9, 3, y=-0.2)
        N.letters(q, "FUN FAIR", 0, 17.4, 4.4, "pink", "PLAYBILL", 0.8, 5, y=-0.2)
        N.bulbs(q, pts, 1.6, 0.3, 4 + yaw, 0.5, -0.1)
        for i in range(9):
            a = math.radians(12 + i * 19.5)
            c, s = math.cos(a), math.sin(a)
            N.tube(q.to(0, 0, 25), "amber", [(c * 9, s * 6.6), (c * 14, s * 10.6)], 0.22, i not in (2, 6), False, 0.8)
    f.ghost().prism("enamel_dark", [(-12, 16.6), (12, 16.6), (12, 22.4), (-12, 22.4)], "y", -0.7, 0.7)
    f.ghost().prism("enamel_red", [(9 * math.cos(math.pi * i / 12), 24.8 + 6.4 * math.sin(math.pi * i / 12)) for i in range(13)], "y", -0.6, 0.6)
    k.put("TicketBooth", GATE - 34, 330, 0, 180)
    k.put("TicketBooth", GATE + 36, 328, 0, 170)
    for i in range(3):
        k.put("Turnstile", GATE - 8 + i * 8, 326, 0, 0)
    k.put("Barrier", GATE + 2, 312, 0, 24)
    k.put("Cone", GATE - 6, 308)


def carousel(k):
    r = 22
    g = k.ghost()
    g.lathe("floor_wood", 0, 0, [(r, 0), (r, 1.2), (0, 1.2)], 28)
    g.lathe("enamel_red", 0, 0, [(r + 0.1, 0.1), (r + 0.1, 0.9)], 28)
    for a in range(0, 90, 30):
        c, s = math.cos(math.radians(a)) * 0.98, math.sin(math.radians(a)) * 0.98
        k.to(0, 0, 0, a).collide(-r * 0.97, -6.2, 0, r * 0.97, 6.2, 1.2)
        k.to(0, 0, 0, a + 90).collide(-r * 0.97, -6.2, 0, r * 0.97, 6.2, 1.2)
    k.to(0, 0, 0, 0).collide(-r * 0.7, -r * 0.7, 0, r * 0.7, r * 0.7, 1.2)
    # The heart, with mirrors, and the roof of cloth over its ring
    for i in range(12):
        c = k.to(0, 0, 1.2, i * 30)
        c.ghost().box("mirror" if i % 3 else "enamel_teal", 5.6, -1.5, 1, 5.8, 1.5, 11)
        c.ghost().box("gold_old", 5.4, -1.7, 0, 6.1, -1.3, 13)
        c.ghost().box("enamel_cream", 5.2, -1.6, 0, 5.9, 1.6, 1)
        c.ghost().box("enamel_cream", 5.2, -1.6, 11, 5.9, 1.6, 14)
    k.collide(-5, -5, 1, 5, 5, 15)
    n = 24
    z = 15.2
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p, q = (math.cos(a), math.sin(a)), (math.cos(b), math.sin(b))
        if i not in (7, 8, 17):
            shell.both(k, ("cloth_pink", "cloth_white")[i % 2], [(p[0] * r, p[1] * r, z + 3), (q[0] * r, q[1] * r, z + 3), (q[0] * 4, q[1] * 4, z + 12), (p[0] * 4, p[1] * 4, z + 12)], [(0, 1, 2, 3)])
        g.beam("gold_old", (p[0] * r, p[1] * r, z + 2.8), (p[0] * 4, p[1] * 4, z + 11.8), 0.25, 0.4)
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        f = k.to(m[0] * r, m[1] * r, z, math.degrees(math.atan2(m[1], m[0])) + 90)
        w = r * math.sin(math.pi / n)
        f.ghost().prism(("enamel_red", "enamel_cream")[i % 2], [(-w, 0.4), (0, -0.9), (w, 0.4), (w, 3.6), (0, 4.4), (-w, 3.6)], "y", -0.3, 0.1)
        g.ball("bulb" if i % 3 else "bulb_off", m[0] * (r + 0.5), m[1] * (r + 0.5), z + 1.8, 0.34, 6, 4)
    g.lathe("gold_old", 0, 0, [(4.4, z + 11.6), (4.4, z + 13), (2, z + 15), (0.4, z + 17), (0.3, z + 21), (0, z + 21.4)], 16)
    g.lathe("floor_wood", 0, 0, [(5, z), (r - 0.4, z)], 28)
    g.lathe("floor_wood", 0, 0, [(r - 0.4, z + 0.3), (5, z + 0.3)], 28)
    for ring, count, off in ((18.4, 14, 0), (12.4, 9, 12)):
        for i in range(count):
            a = off + i * 360 / count
            q = k.to(0, 0, 1.2, a).to(ring, 0, 0, 0)
            if (i, count) in ((3, 14), (9, 14), (5, 9)):
                q.ghost().rod("gold_old", (0, 0, 0), (0, 0, 14), 0.14, sides=6)
                continue
            q.put("Horse" if i % 5 != 4 else "RocketRide", 0, 0, 0 if i % 5 == 4 else 0, 0)
    k.to(24, -16, 0, 30).tilt(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0.9], [0, 0, 0, 1.0]])).put("Horse", 0, 0, 0)
    k.light(0, 14, 12, (1, 0.85, 0.6), 2, 36)
    k.light(0, -14, 12, (1, 0.85, 0.6), 1.4, 36)
    shell.loot(k, "MilitaryCrate", 8.6, 3, 1.2, 70)
    for i in range(16):  # A low fence around, with four ways in
        if i % 4 == 0:
            continue
        a, b = math.radians(i * 22.5 - 11.25), math.radians(i * 22.5 + 11.25)
        parts.rail(k, [((r + 5) * math.cos(a), (r + 5) * math.sin(a)), ((r + 5) * math.cos(b), (r + 5) * math.sin(b))], 0, 3, "enamel_teal", 2, 6)


def bumpers(k):
    """A pavilion with a floor of steel, where the cars ran into each other. 70 by 52."""
    w, d, h = 70, 52, 14
    k.box("floor_stage", 0, 0, -0.3, w, d, 0.9)
    k.ghost().box("steel_grey", 5, 5, 0.9, w - 5, d - 5, 0.96)
    for a, b in (((4, 4), (w - 4, 4)), ((w - 4, 4), (w - 4, d - 4)), ((w - 4, d - 4), (4, d - 4)), ((4, d - 4), (4, 4))):
        length = math.dist(a, b)
        k.wall("p_yellow", a, b, 0.9, 2.2, 0.8, [(length / 2 - 4, length / 2 + 4, 0, 9)] if a[1] == b[1] else [])
        k.ghost().wall("tyre", a, b, 1.2, 1.9, 1.4, [(length / 2 - 4, length / 2 + 4, 0, 9)] if a[1] == b[1] else [])
    for x in (1.4, w / 3, 2 * w / 3, w - 1.4):
        for y in (1.4, d - 1.4):
            k.box("enamel_teal", x - 0.6, y - 0.6, 0.9, x + 0.6, y + 0.6, h)
    k.box("roof_sheet", -2, -2, h, w + 2, d + 2, h + 0.8)
    k.ghost().box("steel_grey", 4, 4, h - 0.7, w - 4, d - 4, h - 0.6)
    for y in (12, 26, 40):
        k.ghost().box("steel_dark", 3, y - 0.3, h - 0.6, w - 3, y + 0.3, h)
    g = k.ghost()
    for yaw, m, length in ((0, (w / 2, -2.2), w), (180, (w / 2, d + 2.2), w), (90, (w + 2.2, d / 2), d), (-90, (-2.2, d / 2), d)):
        q = k.to(*m, 0, yaw)
        q.ghost().box("enamel_red", -length / 2 - 2, -0.5, h - 1, length / 2 + 2, 0, h + 5)
        N.bulbs(q, [(-length / 2, h - 0.4), (length / 2, h - 0.4)], 2, 0.28, int(yaw) + 3, 0.5, -0.6)
        N.bulbs(q, [(-length / 2, h + 4.4), (length / 2, h + 4.4)], 2, 0.28, int(yaw) + 5, 0.5, -0.6)
        if length == w:
            N.letters(q, "BUMPER CARS", 0, h + 0.6, 3.2, "cyan", "ROCK", 0.8, 3, y=-0.7)
    rng = np.random.default_rng(5)
    for i, (x, y) in enumerate(((16, 14), (26, 34), (40, 16), (44, 24), (56, 38), (14, 40), (58, 14))):
        k.put(f"Bumper{i % 4}", x, y, 0.75, rng.uniform(0, 360))
    k.to(34, 26, 3.4).tilt(kit.turn(30) @ np.array([[0.3, 0, 0.95, 0], [0, 1, 0, 0], [-0.95, 0, 0.3, 0], [0, 0, 0, 1.0]])).put("Bumper1", 0, 0, -1)
    for x in (18, 52):
        for y in (14, 38):
            k.put("PanelLamp", x, y, h - 0.7)
            k.light(x, y, h - 2, (0.8, 0.95, 1), 1.3, 30)
    b = k.to(w + 7, 10, 0)
    b.put("TicketBooth", 0, 0)
    shell.loot(k, "ToolCart", 9, 8, 0.9, 20)
    shell.loot(k, "BunkChest", 60, 44, 0.9, 100)
    parts.ladder(k, -2.8, 20, 0, h + 0.8, -90)
    shell.loot(k, "AmmoBox", 50, 30, h + 0.8, 10)


def manor(k):
    """Blackwood Manor, the house of fear: crooked, of dark boards, with a tower. 64 by 50."""
    w, d = 64, 50
    s = shell.Shell(k, w, d, (0, 14, 28), lambda n, side: "stucco_night", 1.0, 111, )
    s.stairwell(0, 27, 1, 2, "paper_wine", "Escalera", True, skin="wood_dark")
    hall = s.room(1, "Recibidor", 22, 0, 42, 27, "paper_wine", "parquet", "ceil_dark", (0, 0), dado="panel_wood")
    left = s.room(1, "Comedor de los ausentes", 0, 0, 22, 27, "paper_night", "parquet", "ceil_dark", (0, 0), dado="panel_wood")
    maze = s.room(1, "Laberinto", 12, 27, w, d, "stucco_night", "carpet_wine", "ceil_dark", (0, 0), skirt=None)
    trick = s.room(1, "Taller de los sustos", 42, 0, w, 27, "plaster_worn", "floor_wood", "ceil", (2, 1), "Downlight")
    land = s.room(2, "Rellano", 0, 14, 22, 27, "paper_wine", "parquet", "ceil_dark", (0, 0))
    lib = s.room(2, "Biblioteca", 22, 0, w, 27, "paper_night", "carpet_wine", "ceil_dark", (0, 0), dado="panel_wood")
    bed = s.room(2, "Alcoba", 12, 27, 42, d, "paper_violet", "parquet", "ceil_dark", (0, 0), dado="panel_wood")
    doll = s.room(2, "Cuarto de los juguetes", 42, 27, w, d, "paper_pink", "parquet", "ceil_dark", (0, 0))
    nook = s.room(2, "Mirador", 0, 0, 22, 14, "paper_wine", "parquet", "ceil_dark", (0, 0))
    s.door(1, "x", 0, 32, 9, 11, "DoorWood", 70, True, trim="wood_dark")
    s.door(1, "y", 22, 14, 6, 9.4, "DoorWood", 60)
    s.door(1, "y", 42, 19, 5.4, 9, "DoorWood", 80)
    s.door(1, "x", 27, 32, 7, 9.4, None)
    s.door(1, "x", 27, 6, 5.4, 9, "DoorWood", 80)
    s.door(1, "x", 0, 53, 5.4, 9, "DoorGrey", 60)
    s.door(1, "y", w, 45, 6, 9.4, "DoorWood", 65)
    s.door(2, "x", 27, 6, 5.2, 8.6, None)
    s.door(2, "y", 22, 20, 5.4, 9, "DoorWood", 70)
    s.door(2, "x", 14, 11, 6, 9, None)
    s.door(2, "x", 27, 32, 5.4, 9, "DoorWood", 80)
    s.door(2, "y", 42, 38, 5.4, 9, "DoorWood", 65)
    for n in (1, 2):
        for i, (axis, line, c) in enumerate((("x", 0, 11), ("x", 0, 26 if n == 2 else 25.0), ("x", 0, 46 if n == 2 else 61), ("y", 0, 7), ("y", w, 12), ("x", d, 28), ("x", d, 50))):
            if n == 1 and i in (1, 2):
                continue
            s.window(n, axis, line, c, 5.6, 8, 2.6, (3, 2, 1, 3, 2, 3, 1)[(i + n) % 7], 2, 3, "wood_dark")
    s.build("roof_tar", 1, "wood_dark")
    c = s.inside(hall)
    c.put("Chandelier", 10, 13, 12.6, 0, 0.7)
    fit.put(s, hall, "E", 8, "Painting2", z=7)
    fit.put(s, hall, "W", 24, "Painting0", z=7)
    c.put("RoundTable", 5, 22)
    c.put("TableLamp", 5, 22, 3)
    c = s.inside(left)
    c.box("wood_dark", 6, 5, 2.7, 15, 21, 3.2)
    for a in (7, 14):
        for b in (6, 20):
            c.box("wood_dark", a - 0.4, b - 0.4, 0, a + 0.4, b + 0.4, 2.7)
    for i, b in enumerate((8, 13, 18)):
        c.put("BanquetChair", 4.4, b, 0, 90 + i * 9)
        c.put("BanquetChair", 16.8, b, 0, -90 - i * 7) if i != 1 else c.put("CakeStand", 10.5, 13, 3.2)
    c.put("ChandelierOff", 10.5, 13, 12.6, 0, 0.7)
    fit.loot(s, left, "S", 18.6, "BunkChest")
    # A maze of panels
    c = s.inside(maze)
    for x0, y0, x1, y1 in ((9, 0, 9, 15), (17, 7, 17, 23), (17, 7, 25.6, 7), (25.6, 7, 25.6, 16), (34, 0, 34, 14), (34, 14, 42, 14), (42, 7, 42, 14)):
        c.wall("panel_wood", (x0, y0), (x1, y1), 0, 11, 0.8)
    for i, (x, y, yaw) in enumerate(((3, 21.4, 0), (21.4, 7.5, 180), (38, 14.5, 180), (49, 21.8, 0))):
        c.to(x, y, 0, yaw).ghost().box("mirror", -1.8, -0.25, 1, 1.8, -0.1, 9)
        c.to(x, y, 0, yaw).ghost().box("gold_old", -2.1, -0.12, 0.7, 2.1, 0, 9.3)
    c.light(13, 12, 9, (0.6, 0.3, 1), 1.3, 26)
    c.light(38, 8, 9, (0.3, 1, 0.5), 1.2, 26)
    for x, y in ((13, 12), (38, 8)):
        c.put("GlobeOff", x, y, 12.6)
    fit.loot_free(s, maze, 21.4, 10.4, "MilitaryCrate", 0)
    fit.loot_free(s, maze, 38, 11, "WoodenCrate", 0)
    c = s.inside(trick)
    fit.put(s, trick, "N", 14, "Workbench", off=1.9)
    fit.put(s, trick, "E", 22, "WallShelf", z=3)
    fit.loot(s, trick, "W", 5, "Locker")
    fit.loot(s, trick, "E", 5, "FilingCabinet")
    c.put("SpeakerStack", 5, 25.8)
    # Upstairs
    for i, a in enumerate((6, 13, 30, 37)):
        fit.put(s, lib, "S" if i % 3 else "S", a, "Bookcase") if i in (1,) else fit.put(s, lib, "E", (4, 9, 15, 22)[i], "Bookcase")
    c = s.inside(lib)
    c.put("ArmSeat", 14, 14, 0, 130)
    c.put("FloorLamp", 18, 17)
    c.put("CoffeeTable", 18, 12, 0, 40)
    c.put("GrandPiano", 27, 12, 0, 20)
    fit.loot(s, lib, "N", 20, "WeaponCabinet")
    fit.rubble(s, lib, 7, 14, "ceil")
    fit.put(s, bed, "N", 20, "HotelBed1")
    fit.put(s, bed, "N", 13.6, "Nightstand")
    fit.put(s, bed, "W", 5, "Wardrobe")
    fit.loot(s, bed, "E", 18, "WallMedkit")
    fit.put(s, doll, "N", 15, "PlushShelf")
    fit.put(s, doll, "E", 7, "PlushShelf")
    s.inside(doll).put("RocketRide", 6, 6, 0, 30)
    fit.loot(s, doll, "S", 14, "WoodenCrate")
    s.inside(nook).put("RoundTable", 11, 6)
    fit.loot(s, nook, "E", 5, "AmmoBox")
    # The roof: slopes with their holes, a tower, dead dormers
    g = k.ghost()
    z = 28
    for e in (0, 1):
        for i in range(5):
            if (e, i) == (1, 3):
                continue
            a, b = 14 + i * 10.2, 14 + (i + 1) * 10.2
            f = k if e == 0 else k.to(a + b, d, 0, 180)
            shell.slope(f, "roof_tile", a, b, -2, z + 0.4, d / 2, z + 17, 0.6)
    for i in range(6):
        x = 14 + i * 10.2
        for e in (0, 1):
            y = -1 if e == 0 else d + 1
            g.beam("wood_dark", (x, y, z + 0.6), (x, d / 2, z + 16.6), 0.5, 0.7)
    for x in (14.4, 64.6):
        g.prism("wood_dark", [(-1, z), (d + 1, z), (d / 2, z + 16)], "x", x - 0.3, x + 0.3)
    t = k.to(4, 3, 0)
    t = k.to(8, 8, z)
    T.turret(t, 7.6, (), 15, "wood_dark", "panel_wood", ((3, 0, 3.6, 8),), [(q, 0, 2.4, 6, 4) for q in (0, 6, 9)], trim="gold_old", ladder=False)
    T.cone(t, 9, 15, 20, "enamel_violet", 300, 100, ball="cloth_green")
    shell.loot(t, "MilitaryCrate", 0, -3, 0, 0)
    # The front: a porch and its name
    f = k.to(32, -1)
    f.box("floor_wood", -14, -10, -0.5, 14, 0, 0.0)
    for i, x in enumerate((-13, -5.6, 5.6, 13)):
        f.box("wood_dark", x - 0.4, -9.4, 0, x + 0.4, -8.6, 11 - (0.6 if i == 3 else 0))
    f.ghost().hexa("roof_tile", [(-15, -11, 10.6), (15, -11, 9.8), (15, 0, 13), (-15, 0, 13.4)], [(-15, -11, 11.2), (15, -11, 10.4), (15, 0, 13.6), (-15, 0, 14)])
    f.collide(-15, -11, 10.6, 15, 0, 13)
    f.ghost().box("enamel_dark", -13.6, -11.6, 11.4, 13.6, -11, 18.4)
    for x in (-10, 10):
        f.ghost().beam("steel_dark", (x, -11, 17), (x, -1, 14), 0.3)
    N.letters(f, "BLACKWOOD", 0, 15, 3, "lime", "PLAYBILL", 0.8, 5, y=-11.7)
    N.letters(f, "MANOR", 0, 11.9, 2.6, "violet", "PLAYBILL", 0.8, 7, y=-11.7)
    k.put("TicketBooth", 58, -14, 0, 0)
    for x, y, yaw in ((-8, 12, 20), (72, 20, -30), (70, 44, 10)):
        tree(k.to(x, y, 0, yaw))
    return s


def tree(k):
    """Dead, with its branches."""
    g = k.ghost()
    g.rod("bark", (0, 0, -0.3), (0.6, 0.3, 9), 1.0, 0.6, 8)
    g.rod("bark", (0.6, 0.3, 8.8), (-0.6, 1, 16), 0.6, 0.22, 7)
    for a, z, r, up in ((20, 7, 6, 4), (140, 8, 5.4, 5), (250, 9, 6, 3), (310, 12, 4, 4), (80, 13, 3.6, 3)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        g.rod("bark", (0.4, 0.3, z), (c * r, s * r, z + up), 0.36, 0.14, 6)
        g.rod("bark", (c * r * 0.6, s * r * 0.6, z + up * 0.6), (c * r + s * 2, s * r - c * 2, z + up * 1.5), 0.2, 0.06, 5)
    k.collide(-0.9, -0.9, 0, 1.1, 1.1, 14)


def drop(k):
    """The tower that drops: a mast of steel with its ring of seats stuck half way. One goes up inside."""
    h = 118
    q = 3.2
    k.box("limestone", -12, -12, -0.4, 12, 12, 1)
    g = k.ghost()
    for x in (-q, q):
        for y in (-q, q):
            k.box("enamel_red" , x - 0.5, y - 0.5, 1, x + 0.5, y + 0.5, h)
    n = 14
    for i in range(n):
        z0, z1 = 1 + (h - 1) * i / n, 1 + (h - 1) * (i + 1) / n
        for a, b in (((-q, -q), (q, -q)), ((q, -q), (q, q)), ((q, q), (-q, q)), ((-q, q), (-q, -q))):
            if (a, i) != ((-q, -q), 0):
                g.beam("enamel_cream", (*a, z0), (*b, z1), 0.35)
            g.beam("enamel_cream", (*a, z1), (*b, z1), 0.4)
    for z0, z1 in ((1, 40), (40, 80), (80, h)):
        parts.ladder(k, 0, q - 1.0, z0, z1, 0)
    # Rests on the way up: half floors
    for i, z in enumerate((40, 80)):
        k.box("walk", -q, -q, z - 0.3, q, -0.8, z)
        for x0, x1 in ((-q, -1.5), (1.5, q)):
            k.box("walk", x0, -0.8, z - 0.3, x1, q, z)
        shell.loot(k, ("AmmoBox", "WoodenCrate")[i], 0, -2.1, z, 0)
    k.box("walk", -7, -7, h - 0.4, 7, -0.2, h)
    k.box("walk", -7, 4, h - 0.4, 7, 7, h)
    k.box("walk", -7, -0.2, h - 0.4, -1.8, 4, h)
    k.box("walk", 1.8, -0.2, h - 0.4, 7, 4, h)
    parts.rail(k, [(-6.8, -6.8), (6.8, -6.8), (6.8, 6.8), (-6.8, 6.8), (-6.8, -6.8)], h, 3.6, "enamel_yellow", 3, 5)
    shell.loot(k, "MilitaryCrate", -3.6, -4.6, h, 0)
    shell.loot(k, "WeaponCabinet", 3.8, -5, h, 180)
    for x, y in ((-6.4, 0), (6.4, 0), (0, -6.4), (0, 6.4)):
        g.beam("steel_dark", (x, y, h - 0.4), (x * 0.5, y * 0.5, h - 8), 0.5)
    for a in range(4):
        f = k.to(0, 0, 0, a * 90).to(0, -7.2)
        N.tube(f, ("pink", "amber")[a % 2], N.star(0, h + 9, 6, 0.42), 0.3, a != 1, True, 1.0, True)
        f.ghost().beam("steel_dark", (0, 0.8, h - 0.4), (0, 0.8, h + 7), 0.4)
        for i, c in enumerate("COMETFALL"[::1]):
            N.letters(k.to(0, 0, 0, a * 90).to(0, -q - 0.6), c, 0, 100 - i * 6.6, 4.4, "cyan", "ROCK", 0.8, a * 9 + i, y=-0.1) if a in (1, 2) else None
    # The ring of seats, that stayed at one side
    z = 26
    m = k.to(0, 0, z).tilt(np.array([[1, 0, 0.05, 0], [0, 1, 0.04, 0], [-0.05, -0.04, 1, 0], [0, 0, 0, 1.0]]))
    shapes_ring = [(4.6, 0), (6.4, 0), (6.4, 5), (4.6, 5), (4.6, 0)]
    m.ghost().lathe("enamel_teal", 0, 0, shapes_ring, 16)
    for i in range(12):
        c = m.to(0, 0, 0, i * 30)
        c.ghost().box("vinyl_red", 6.4, -1.3, 0.4, 8.6, 1.3, 1.0)
        c.ghost().box("vinyl_red", 6.4, -1.3, 1.0, 7.0, 1.3, 5)
        if i % 4:
            c.ghost().beam("enamel_yellow", (6.8, -0.9, 4.8), (8.8, -0.9, 2.4), 0.25)
            c.ghost().beam("enamel_yellow", (6.8, 0.9, 4.8), (8.8, 0.9, 2.4), 0.25)
    for a, b, c, d in ((-6.4, -6.4, 6.4, -3.9), (-6.4, 3.9, 6.4, 6.4), (-6.4, -3.9, -3.9, 3.9), (3.9, -3.9, 6.4, 3.9)):
        m.collide(a, b, 0, c, d, 5)
    k.put("TicketBooth", -20, -8, 0, 0)
    parts.rail(k, [(-12, -12), (-3, -12)], 1, 3, "enamel_teal", 2, 5)
    parts.rail(k, [(3, -12), (12, -12), (12, 12), (-12, 12), (-12, -12)], 1, 3, "enamel_teal", 2, 5)
    parts.stairs(k.to(0, -14.4, 0), 6, 1, 2.4, "limestone", rails=(False, False), step=0.6)


def swings(k):
    """Flying chairs: a mast with a wide hat."""
    g = k.ghost()
    g.lathe("floor_stage", 0, 0, [(17, 0), (17, 0.7), (0, 0.7)], 24)
    k.collide(-15, -8, 0, 15, 8, 0.7)
    k.collide(-8, -15, 0, 8, 15, 0.7)
    k.collide(-12, -12, 0, 12, 12, 0.7)
    g.lathe("enamel_cream", 0, 0, [(4, 0.7), (4, 6), (2.2, 9), (1.8, 26), (2.4, 28)], 14)
    k.collide(-3.4, -3.4, 0.7, 3.4, 3.4, 8)
    k.collide(-1.6, -1.6, 8, 1.6, 1.6, 26)
    c = k.to(0, 0, 27).tilt(np.array([[1, 0, 0.12, 0], [0, 1, 0, 0], [-0.12, 0, 1, 0], [0, 0, 0, 1.0]]))
    r = 15
    n = 20
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p, q = (math.cos(a), math.sin(a)), (math.cos(b), math.sin(b))
        shell.both(c, ("cloth_blue", "cloth_white")[i % 2], [(p[0] * r, p[1] * r, 0), (q[0] * r, q[1] * r, 0), (0, 0, 7)], [(0, 1, 2)])
        m = c.to((p[0] + q[0]) / 2 * r, (p[1] + q[1]) / 2 * r, 0, math.degrees((a + b) / 2) + 90)
        m.ghost().box(("enamel_yellow", "enamel_red")[i % 2], -2.36, -0.2, -1.6, 2.36, 0.1, 0.6)
        m.ghost().ball("bulb" if i % 3 else "bulb_off", 0, -0.35, -0.5, 0.3, 6, 4)
        c.ghost().beam("steel_dark", (0, 0, -0.3), (p[0] * r, p[1] * r, -0.3), 0.4)
        if i not in (4, 11, 12):
            x, y = p[0] * 13.4, p[1] * 13.4
            k.put("Swing", x, y, 26.6 - 0.12 * x, math.degrees(a))
    c.ghost().rod("gold_old", (0, 0, 6.6), (0, 0, 11), 0.3, 0.05, 6)
    for i in range(12):
        if i in (0, 6):
            continue
        a, b = math.radians(i * 30 - 15), math.radians(i * 30 + 15)
        parts.rail(k, [(20 * math.cos(a), 20 * math.sin(a)), (20 * math.cos(b), 20 * math.sin(b))], 0, 3, "enamel_teal", 2, 6)
    shell.loot(k, "WoodenCrate", 7, 6, 0.7, 40)


def bigtop(k):
    """The big tent: its stage in the middle, steps of boards around, and half its cloth gone. Its door is to the west."""
    r, h, n = 40, 13, 24
    g = k.ghost()
    shapes.disc(g, "parquet", 0, 0, 14, 0.25, 1, 0, 28)
    for i in range(n):
        a0, a1 = 360 * i / n, 360 * (i + 1) / n
        p, q = [(math.cos(math.radians(t)), math.sin(math.radians(t))) for t in (a0, a1)]
        mat = ("cloth_pink", "cloth_white")[i % 2] if (i // 2) % 4 != 9 else "cloth_yellow"
        open_ = i in (11, 12)
        k.box("beam_wood", p[0] * r - 0.4, p[1] * r - 0.4, -0.3, p[0] * r + 0.4, p[1] * r + 0.4, h)
        if not open_ and i not in (3, 18):
            shell.both(k, mat, [(p[0] * r, p[1] * r, 0), (q[0] * r, q[1] * r, 0), (q[0] * r, q[1] * r, h), (p[0] * r, p[1] * r, h)], [(0, 1, 2, 3)])
            f = k.to((p[0] + q[0]) / 2 * r, (p[1] + q[1]) / 2 * r, 0, (a0 + a1) / 2)
            w = r * math.sin(math.pi / n)
            f.collide(-0.3, -w, 0, 0.3, w, h)
        mid = 21
        torn = i in (3, 4, 5, 15)
        if not torn:
            shell.both(k, mat, [(p[0] * (r + 1), p[1] * (r + 1), h - 0.4), (q[0] * (r + 1), q[1] * (r + 1), h - 0.4), (q[0] * mid, q[1] * mid, h + 13), (p[0] * mid, p[1] * mid, h + 13)], [(0, 1, 2, 3)])
        if i not in (4, 5):
            shell.both(k, mat, [(p[0] * mid, p[1] * mid, h + 13), (q[0] * mid, q[1] * mid, h + 13), (q[0] * 1.6, q[1] * 1.6, h + 33), (p[0] * 1.6, p[1] * 1.6, h + 33)], [(0, 1, 2, 3)])
        if i % 2 == 0:
            g.beam("beam_wood", (p[0] * r, p[1] * r, h - 0.6), (p[0] * mid, p[1] * mid, h + 12.8), 0.4)
            g.beam("beam_wood", (p[0] * mid, p[1] * mid, h + 12.8), (p[0], p[1], h + 32.6), 0.35)
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        f = k.to(m[0] * (r + 1), m[1] * (r + 1), 0, (a0 + a1) / 2 + 90)
        w = (r + 1) * math.sin(math.pi / n)
        shell.both(f, "cloth_yellow", [(-w, 0, h - 0.4), (w, 0, h - 0.4), (w, 0, h - 1.4), (0, 0, h - 2.8), (-w, 0, h - 1.4)], [(0, 1, 2, 3, 4)])
    for a in (45, 135, 225, 315):
        x, y = 21 * math.cos(math.radians(a)), 21 * math.sin(math.radians(a))
        k.box("steel_dark", x - 0.5, y - 0.5, -0.3, x + 0.5, y + 0.5, h + 13)
        g.beam("steel_dark", (x, y, h + 9), (0, 0, h + 31), 0.4)
    # The ring, and the steps with their boards
    for i in range(20):
        a = math.radians(i * 18 + 9)
        if i in (9, 10, 0):
            continue
        f = k.to(14 * math.cos(a), 14 * math.sin(a), 0, math.degrees(a))
        f.box(("enamel_red", "enamel_yellow")[i % 2], -0.8, -2.25, -0.2, 0.8, 2.25, 1.7)
    for s in range(12):
        a = s * 30
        if s in (6,):
            continue
        f = k.to(0, 0, 0, a)
        for j in range(4):
            x0 = 23.4 + j * 3.4
            w = x0 * math.tan(math.radians(15)) - 1.2
            if (s * 5 + j) % 13 == 4:
                continue
            f.box("ply", x0, -w, 1.6 + j * 1.8 - 0.4, x0 + 3.4, w, 1.6 + j * 1.8)
            for y in (-w + 0.6, w - 0.6):
                f.ghost().box("beam_wood", x0 + 0.2, y - 0.3, 0, x0 + 0.8, y + 0.3, 1.2 + j * 1.8)
                f.ghost().box("beam_wood", x0 + 2.6, y - 0.3, 0, x0 + 3.2, y + 0.3, 1.2 + j * 1.8)
    k.put("MicStand", 0, 0, 0.2)
    k.put("BanquetChair", 5, 4, 0.2, 200)
    b = k.to(3, -6, 0.2)  # A ball and a drum of the show
    b.ghost().ball("p_red", 0, 0, 2.2, 2.2, 14, 8)
    b.collide(-1.6, -1.6, 0, 1.6, 1.6, 4)
    b.drum("enamel_teal", -8, 3, 0, 2.6, 2.4, 14)
    for a, n_ in ((60, "SpotOn"), (240, "Spot"), (150, "SpotOn")):
        x, y = 21 * math.cos(math.radians(a - 15)), 21 * math.sin(math.radians(a - 15))
    k.light(0, 0, 24, (1, 0.8, 0.55), 2.4, 60)
    shell.loot(k, "MilitaryCrate", -2, 9, 0.2, 20)
    shell.loot(k, "BunkChest", 12, 17, 0, 70)
    f = k.to(-r - 1.6, 0, 0, -90)
    for x in (-8, 8):
        f.box("enamel_red", x - 0.7, -0.7, -0.3, x + 0.7, 0.7, 19)
    f.ghost().box("enamel_dark", -10, -0.8, 13.4, 10, 0.5, 20)
    N.letters(f, "BIG TOP", 0, 14.4, 4.4, "amber", "PLAYBILL", 0.85, 5, y=-0.9)
    N.bulbs(f, N.rect(19.4, 6.2, 0, 13.6), 1.5, 0.26, 5, 0.5, -0.9)


def stall(k, name, color, kind, i):
    """One of the games or of the food: 14 by 9, open to -y."""
    a, b = CLOTHS[i % 4], "cloth_white"
    k.box("floor_wood", -7, -4.5, -0.3, 7, 4.5, 0.5)
    for x in (-6.7, 6.7):
        for y in (-4.2, 4.2):
            k.box("beam_wood", x - 0.3, y - 0.3, 0.5, x + 0.3, y + 0.3, 10 if y < 0 else 11.5)
    k.box("ply", -7, 4.2, 0.5, 7, 4.5, 11)
    for e in (-6.85, 6.85):
        k.box("ply", e - 0.15, 1.6, 0.5, e + 0.15, 4.2, 10)
    k.box(("board_red", "p_teal", "p_yellow")[i % 3], -6.4, -4.4, 0.5, 6.4, -3.0, 3.9)
    k.ghost().box("ply", -6.6, -4.7, 3.9, 6.6, -2.7, 4.15)
    n = 8
    for j in range(n):
        x0, x1 = -7.4 + 14.8 * j / n, -7.4 + 14.8 * (j + 1) / n
        if (i * 3 + j) % 13 == 5:
            continue
        shell.both(k, a if j % 2 else b, [(x0, -7, 9.2), (x1, -7, 9.2), (x1, 4.8, 12), (x0, 4.8, 12)], [(0, 1, 2, 3)])
        shell.both(k, a if j % 2 else b, [(x0, -7, 9.2), (x1, -7, 9.2), (x1, -7, 8), ((x0 + x1) / 2, -7, 7.4), (x0, -7, 8)], [(0, 1, 2, 3, 4)])
    k.collide(-7.4, -7, 10, 7.4, 4.8, 11.4)
    k.ghost().box("enamel_dark", -6.6, -5.2, 11.2, 6.6, -4.8, 14.4)
    for x in (-5.6, 5.6):
        k.ghost().beam("beam_wood", (x, -4.8, 13.4), (x, 0, 11), 0.25)
        k.ghost().beam("beam_wood", (x, -5, 11.4), (x, -4.2, 9.8), 0.3)
    N.letters(k, name, 0, 11.7, 2.1, color, "ROCK", 0.85, i, y=-5.3)
    if kind == "ducks":
        for z in (5.4, 8):
            k.ghost().box("wood_dark", -6.4, 3, z - 0.3, 6.4, 3.6, z)
            for x in np.arange(-5, 5.5, 2.4):
                if (x * 3 + z) % 4 > 0.8:
                    k.ghost().prism("p_yellow", [(x - 0.8, z), (x + 0.8, z), (x + 1, z + 0.8), (x + 0.2, z + 0.8), (x + 0.1, z + 1.5), (x - 0.7, z + 1.5), (x - 1.0, z + 1.1), (x - 0.6, z + 0.8)], "y", 3.1, 3.3)
    elif kind == "plush":
        k.put("PlushShelf", 0, 4.2, 0.5)
    elif kind == "bottles":
        for x in (-4, 0, 4):
            k.box("wood_dark", x - 1.6, 2, 0.5, x + 1.6, 4, 4)
            for u, z in ((-0.8, 4), (0, 4), (0.8, 4), (-0.4, 5.2), (0.4, 5.2)):
                if (x, u) != (0, 0.4):
                    k.ghost().rod("enamel_cream", (x + u, 3, z), (x + u, 3, z + 1.15), 0.34, 0.2, 8)
    elif kind == "balloons":
        rng = np.random.default_rng(i)
        for x in np.arange(-5.4, 6, 1.5):
            for z in np.arange(4.4, 10, 1.6):
                if rng.random() < 0.6:
                    k.ghost().ball(("p_red", "p_yellow", "p_teal", "p_pink")[rng.integers(4)], x, 3.8, z, 0.62, 7, 5)
    elif kind == "food":
        k.put("Oven", -4, 4.2, 0.5)
        k.put("DrinkFridge", 4.4, 4.2, 0.5)
        k.put("SodaFountain", 3, -3, 4.15, 0)
    elif kind == "ice":
        k.put("IceBox", -4.6, 4.2, 0.5)
        k.put("Cone0", 0, 0, 12.6, 0, 0.8)
        k.put("KitchenSink", 2.4, 4.2, 0.5)


def stalls(k):
    row = (("DUCK HUNT", "amber", "ducks"), ("LUCKY BEAR", "pink", "plush"), ("BOTTLE UP", "cyan", "bottles"), ("POP IT", "lime", "balloons"))
    for i, y in enumerate((304, 286, 268, 250)):
        a, b = row[i], row[(i + 2) % 4]
        stall(k.to(GATE - 27, y, 0, 90), *a, i)
        stall(k.to(GATE + 27, y - 1, 0, -90), *b, i + 5)
        if i % 2:
            shell.loot(k, "WoodenCrate" if i == 1 else "BunkChest", GATE - 27.4, y - 4 if i > 1 else y, 0.5, 90)
        else:
            shell.loot(k, "AmmoBox" if i else "MilitaryCrate", GATE + 27.6, y - 1, 0.5, 90)
    for i, (x, y, yaw, n) in enumerate(((270, 226, 180, ("HOT DOGS", "red", "food")), (292, 226, 180, ("SODA POP", "cyan", "food")), (128, 218, 180, ("ICE CREAM", "pink", "ice")), (150, 218, 180, ("CORN DOGS", "amber", "food")))):
        stall(k.to(x, y, 0, yaw), *n, i + 10) if yaw == 0 else stall(k.to(x, y, 0, 0), *n, i + 10)
    shell.loot(k, "VendingMachine", 281, 228, 0, 0)
    for x, y in ((262, 208), (278, 212), (296, 208), (126, 204), (146, 206)):
        k.put("PicnicTable", x, y, 0, x % 20)
    for x, y, n in ((270, 206, 1), (288, 206, 2), (136, 205, 0)):
        k.put(f"Parasol{n}", x, y)


def office(k):
    """Of who ran the fair: tickets, first aid, a room to rest and the store of the costumes. 66 by 36."""
    w, d = 66, 36
    s = shell.Shell(k, w, d, (0, 15), lambda n, side: "stucco_yellow", 1.0, 121)
    s.stairwell(0, 13, 1, 1, "paper_white", "Escalera", True, skin="stucco_yellow")
    desk = s.room(1, "Administración", 12, 0, 40, 20, "paper_cream", "lino", "ceil", (3, 2), "Downlight")
    aid = s.room(1, "Primeros auxilios", 40, 0, w, 20, "tile_white", "tile_floor", "ceil", (3, 2), "Downlight", skirt=None)
    rest = s.room(1, "Descanso del personal", 12, 20, 40, d, "plaster_green", "lino", "ceil", (3, 1), "Downlight")
    wear = s.room(1, "Almacén de disfraces", 40, 20, w, d, "plaster_worn", "floor_wood", "ceil", (3, 1), "Downlight")
    way = s.room(1, "Paso", 0, 0, 12, 13, "paper_cream", "lino", "ceil", (1, 1), "Downlight")
    s.door(1, "x", 0, 26, 7, 9.4, "DoorWhite", 70, True)
    s.door(1, "x", 0, 53, 7, 9.4, "DoorWhite", 65, True)
    s.door(1, "y", 12, 6, 5.4, 9, "DoorWood", 75)
    s.door(1, "x", 13, 6, 5.4, 9, "DoorGrey", 75)
    s.door(1, "x", 20, 26, 5.4, 9, "DoorWood", 75)
    s.door(1, "y", 40, 10, 5.4, 9, "DoorWood", 75)
    s.door(1, "y", 40, 28, 5.4, 9, "DoorWood", 75)
    s.door(1, "x", d, 58, 6, 9.4, "DoorGrey", 60)
    for i, c in enumerate((17, 35, 45, 61)):
        s.window(1, "x", 0, c, 6, 6, 3.4, i % 4, 2, 1)
    s.window(1, "x", d, 26, 14, 6, 3.4, 2, 3, 1)
    s.build("roof_tar", 2.4, "limestone")
    fit.put(s, desk, "N", 7, "OfficeDesk", off=4.4)
    s.inside(desk).put("Chair", 7, 17.6)
    fit.loot(s, desk, "N", 20, "FilingCabinet")
    fit.loot(s, desk, "E", 17, "WeaponCabinet")
    fit.put(s, aid, "N", 6, "HospitalBed")
    fit.put(s, aid, "N", 12, "HospitalBed")
    fit.put(s, aid, "E", 8, "MedShelf")
    fit.loot(s, aid, "N", 20, "WallMedkit")
    s.inside(aid).put("DripStand", 9, 17)
    fit.put(s, rest, "W", 8, "Couch")
    fit.put(s, rest, "N", 24, "Fridge")
    fit.put(s, rest, "N", 7, "Television")
    s.inside(rest).put("RoundTable", 14, 8)
    fit.loot(s, rest, "S", 22, "Locker")
    fit.loot(s, rest, "S", 25, "Locker")
    c = s.inside(wear)
    c.put("CostumeRail", 8, 5)
    c.put("CostumeRail", 16, 5)
    fit.put(s, wear, "N", 7, "PlushShelf")
    fit.put(s, wear, "E", 9, "WallShelf", z=2)
    fit.loot(s, wear, "S", 21, "WoodenCrate")
    N.letters(k.to(33, -1), "STAFF ONLY", 0, 11.6, 2.2, "amber", "ROCK", 0.8, 3, y=-0.3)
    k.put("Generator", 14, 47)
    k.put("Container2", 44, 47, 0, 3)
    return s


def build(k):
    library(k.store)
    x, y, w, d = P.LOTS["fair"]
    k = k.of("Dusty's Fun Fair").to(x, y, 0)
    ground(k.of("Dusty's Fun Fair suelo"))
    gate(k.of("Dusty's Fun Fair puerta"))
    carousel(k.of("Carrusel").to(*PLAZA))
    bumpers(k.of("Autos de choque").to(60, 226))
    a = manor(k.of("Blackwood Manor").to(108, 158, 0, 180))
    drop(k.of("Torre de caída").to(288, 142))
    swings(k.of("Sillas voladoras").to(144, 142))
    bigtop(k.of("Carpa grande").to(430, 186))
    stalls(k.of("Puestos de la feria"))
    b = office(k.of("Oficinas de la feria").to(256, 268))
    return a, b
