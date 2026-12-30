"""The Great Comet, a wheel of 14 cabins on the island of the roundabout. It lost a piece of its ring and three cabins; one can climb to its axle."""

import math

import numpy as np

import neon as N
import parts
import plan as P
import shapes
import shell

HUB, R, N_ = 80, 62, 14
GONE = (2, 3, 11)  # Cabins that are not on it any more.
BROKEN = (2, 3)  # Pieces of the ring that fell.
COLORS = ("enamel_red", "enamel_teal", "enamel_yellow", "enamel_pink", "enamel_blue")


def cabin(k, color, door=True):
    """Hangs from the origin."""
    g = k.ghost()
    for e in (-1, 1):
        g.beam("steel_dark", (e * 2.6, 0, 0), (e * 2.6, 0, -3.2), 0.3)
    g.lathe(color, 0, 0, [(3.9, -3.7), (0.4, -2.2), (0, -2.2)], 8, 22.5)
    g.lathe(color, 0, 0, [(0, -10.4), (3.2, -10.4), (3.7, -9.8), (3.7, -7)], 8, 22.5)
    g.lathe(color, 0, 0, [(3.45, -7), (3.45, -9.7), (0, -9.7)], 8, 22.5)
    g.lathe(color, 0, 0, [(0, -3.6), (3.9, -3.7)], 8, 22.5)
    g.lathe("chrome_old", 0, 0, [(3.7, -7), (3.45, -7)], 8, 22.5)
    for i in range(8):
        a = math.radians(22.5 + i * 45)
        g.beam("steel_dark", (3.6 * math.cos(a), 3.6 * math.sin(a), -7), (3.6 * math.cos(a), 3.6 * math.sin(a), -3.6), 0.22)
    for s in (-1, 1):
        g.box("vinyl_red", -1.0, s * 1.4 - (0 if s > 0 else 1.6), -8.6, 1.0, s * 1.4 + (1.6 if s > 0 else 0), -8.2)
    k.collide(-3.4, -3.4, -10.4, 3.4, 3.4, -9.7)


def build(k):
    k = k.of("Noria").to(P.HUB, 0)
    g = k.ghost()
    # Island
    shapes.ring(k, "kerb", 0, 0, P.ISLAND - 1.4, P.ISLAND, -0.6, 0.9, 48)
    shapes.ring(k, "sidewalk_red", 0, 0, 0.01, P.ISLAND - 1.4, -0.6, 0.6, 24)
    k.collide(-20, -20, -0.6, 20, 20, 0.6)
    for a in range(8):
        k.to(0, 0, 0, a * 45).collide(-P.ISLAND + 1, -11, -0.6, P.ISLAND - 1, 11, 0.6)
    # Legs
    for e in (-1, 1):
        for s in (-1, 1):
            a, b = np.array((e * 10, s * 21, 0.6)), np.array((e * 6.4, s * 1.4, HUB))
            k.beam("enamel_cream", a, b, 1.9, 1.9)
            k.block("limestone", *a[:2], 0.6, 5, 5, 2.4)
            for i in range(1, 6):
                p, q = a + (b - a) * i / 6, a * (1, -1, 1) + (b * (1, -1, 1) - a * (1, -1, 1)) * i / 6
                if s > 0:
                    g.beam("enamel_cream", p, q, 0.7)
        k.beam("enamel_cream", (e * 6.4, 0, HUB - 3), (e * 6.4, 0, HUB + 3), 5)
    g.rod("steel_dark", (-8, 0, HUB), (8, 0, HUB), 1.7, sides=14)
    for e in (-1, 1):
        g.rod("enamel_red", (e * 3.4, 0, HUB), (e * 4.4, 0, HUB), 5, sides=20)
    at = lambda t, r, x: (x, r * math.cos(t), HUB + r * math.sin(t))
    turn = math.radians(-90)  # A cabin is at the bottom, by its platform.
    step = 2 * math.pi / N_
    for i in range(N_):
        t0, t1 = turn + i * step, turn + (i + 1) * step
        tm = (t0 + t1) / 2
        for e in (-1, 1):
            x = e * 3.2
            if i not in BROKEN:
                for a, b in ((t0, tm), (tm, t1)):
                    g.beam("enamel_cream", at(a, R, x), at(b, R, x), 0.8)
                    g.beam("enamel_cream", at(a, R - 5, x), at(b, R - 5, x), 0.45)
                    g.beam("steel_white", at(a, R - 5, x), at(b, R, x), 0.3)
                    N.tube(k.to(e * 3.75, 0, 0, 90 if e > 0 else -90), ("pink", "cyan", "amber")[i % 3], [(e * (R - 0.4) * math.cos(q), HUB + (R - 0.4) * math.sin(q)) for q in (a, b)], 0.2, i % 5 != 1)
            if i not in (BROKEN[1],):
                g.beam("steel_white", at(t0, 4, e * 3.9), at(t0, R, x), 0.38)
        if i not in BROKEN or i - 1 not in BROKEN:
            g.beam("steel_white", at(t0, R, -3.2), at(t0, R, 3.2), 0.5)
        if i not in GONE:
            cabin(k.to(0, R * math.cos(t0), HUB + R * math.sin(t0)), COLORS[i % 5])
    for e in (-1, 1):  # Stars of tubes on both faces
        f = k.to(e * 4.6, 0, HUB, 90 if e > 0 else -90)
        N.tube(f, "amber", N.star(0, 0, 20), 0.36, True, True)
        N.tube(f, "pink", N.star(0, 0, 13), 0.3, e > 0, True)
        N.letters(f.to(0, -0.4), "COMET", 0, -1.2, 3.4, "white", "BROADWAY", 0.8, 3, root=0.8)
    # Pieces and cabins that fell on the road and on the pavement
    rng = np.random.default_rng(6)
    for x, y, yaw, lean, c in ((-6, 47, 30, 74, 2), (24, 55, 100, -98, 3), (12, -51, 10, 88, 1)):
        a = math.radians(lean)
        m = np.eye(4)
        m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
        cabin(k.to(x, y, 3.6, yaw).tilt(m).to(0, 0, 7), COLORS[c])
        shell.debris(k, x - 7, y - 6, x + 7, y + 6, 8, int(x + 20), "core", (0.4, 1.4), 0.02)
    p = k.to(6, 50, 1.4, 24)
    for e in (-1, 1):
        for i in range(4):
            a, b = [math.radians(60 + q * 13) for q in (i, i + 1)]
            u, v = [((R - 14) * math.cos(q), (R - 14) * math.sin(q) - 46, 0.6 + e * 0.8) for q in (a, b)]
            p.ghost().beam("enamel_cream", u, v, 0.8)
            p.ghost().beam("steel_white", (u[0], u[1] - 4.6, u[2]), v, 0.35)
    # Where one got on: a platform under the lowest cabin, with stairs from both sides.
    z = HUB - R - 10.6
    k.box("floor_stage", 4.2, -8, z - 0.8, 14, 8, z)
    for x in (5, 13.4):
        for y in (-7.4, 7.4):
            k.box("enamel_teal", x - 0.4, y - 0.4, 0.6, x + 0.4, y + 0.4, z - 0.8)
    parts.stairs(k.to(11, -8 - 9, 0.6), 5, z - 0.6, 9, "deck", kind="open", rail_mat="enamel_teal")
    parts.rail(k, [(14, -8), (14, 8), (4.4, 8), (4.4, 4)], z, 3.6, "enamel_teal")
    parts.rail(k, [(8, -8), (4.4, -8), (4.4, -4)], z, 3.6, "enamel_teal")
    shell.loot(k, "MilitaryCrate", 11, 4.6, z, 0)
    b = k.to(-15, 16, 0.6)  # Tickets and the levers
    b.box("board_red", -4, -4, 0, 4, 4, 3.6)
    for u, v in ((-3.7, -3.7), (3.7, -3.7), (3.7, 3.7), (-3.7, 3.7)):
        b.box("enamel_cream", u - 0.3, v - 0.3, 3.6, u + 0.3, v + 0.3, 8)
    b.ghost().hexa("enamel_red", [(-5, -5, 8), (5, -5, 8), (5, 5, 8), (-5, 5, 8)], [(-0.5, -0.5, 11.4), (0.5, -0.5, 11.4), (0.5, 0.5, 11.4), (-0.5, 0.5, 11.4)])
    N.letters(b.to(-5.1, 0, 0, -90), "THE GREAT COMET", 0, 8.2, 1.2, "amber", "BROADWAY", 0.8, 2)
    shell.loot(k, "ToolCart", -14, -14, 0.6, 90)
    # The ladder inside a mast, to the deck of the axle: one can see the whole city from there.
    x = -10.4
    shapes.lattice(k.to(x - 2.6, 0), 1.9, 1.9, 0.6, HUB - 6, 12, ("enamel_cream", "enamel_cream"), 0.35, 0.18)
    k.collide(x - 4.6, -1.9, 0.6, x - 4.3, 1.9, HUB - 6)
    for y in (-1.9, 1.9):
        k.collide(x - 4.6, y - 0.1, 9, x - 0.7, y + 0.1, HUB - 6)
    parts.ladder(k, x - 3.4, 0, 0.6, HUB - 6 + 3, 90)
    top = HUB - 6
    parts.plate(k, "deck", x - 5, -5, x + 1.4, 5, top - 0.5, top, [(x - 4.4, -1.9, x - 0.9, 1.9)])
    parts.rail(k, [(x + 1.2, -5), (x - 5, -5), (x - 5, 5), (x + 1.2, 5)], top, 3.6, "enamel_teal")
    shell.loot(k, "AmmoBox", x - 0.4, 3.6, top, 90)
    shell.loot(k, "MilitaryCrate", x - 2.4, -3.4, top, 0)
    for a in (40, 176, 215, 320):
        k.put("LamppostOn" if a < 200 else "Lamppost", 25 * math.cos(math.radians(a)), 25 * math.sin(math.radians(a)), 0.6, a)
    for a in (90, 160, 272, 340):
        k.put("PlazaBench", 24 * math.cos(math.radians(a)), 24 * math.sin(math.radians(a)), 0.6, a + 90)
    for a in (62, 185, 236):
        k.put("Agave", 26 * math.cos(math.radians(a)), 26 * math.sin(math.radians(a)), 0.6, a)
