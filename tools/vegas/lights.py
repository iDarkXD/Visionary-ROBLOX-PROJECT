"""The covered part of Comet Boulevard, between the roundabout and the arena: a vault of thousands of lights over the whole street. Half of it is dark, and a
piece of it fell on the cars. A ladder goes up to the walkway over it."""

import math

import numpy as np

import neon as N
import parts
import plan as P
import shapes
import shell

X0, X1 = 528, 670
BAYS = 10
HALF, SPRING, RISE = 43.5, 27, 21  # Of the vault: half of its span, where it begins and how much it goes up.
STEPS = 18  # Pieces across.
GONE = {(6, j) for j in range(9, 16)} | {(7, j) for j in range(10, 15)} | {(2, 3), (4, 13), (8, 5), (1, 14)}  # Panels that are not there any more.


def at(j, out=0.0):
    """A point across the vault, from the south (j = 0) to the north."""
    a = math.pi * (1 - j / STEPS)
    return (HALF + out) * math.cos(a), SPRING + (RISE + out) * math.sin(a)


def picture(u, v):
    """The colour of a light: u along the street and v across, both 0 to 1. A sky of waves with a comet."""
    d = math.hypot((u - 0.62) * 2.2, v - 0.52)
    if d < 0.1:
        return "neon_white"
    if u < 0.62 and abs(v - 0.52 - (0.62 - u) * 0.25) < 0.03 + (0.62 - u) * 0.16:
        return ("neon_amber", "neon_pink", "neon_violet")[min(2, int((0.62 - u) * 5))]
    w = math.sin(u * 17 + math.sin(v * 7) * 1.8) + math.sin(v * 13 - u * 5)
    return "neon_cyan" if w > 1.0 else "neon_blue" if w > 0.35 else "neon_violet" if w < -1.35 else None


def build(k):
    k = k.of("Bóveda de luces")
    g = k.ghost()
    wide = (X1 - X0) / BAYS
    for i in range(BAYS + 1):
        x = X0 + i * wide
        for e in (-1, 1):
            k.box("limestone_dark", x - 1.7, e * HALF - 1.7, P.KERB, x + 1.7, e * HALF + 1.7, 4.2, 0.15)
            g.lathe("enamel_teal", x, e * HALF, [(1.15, 4.2), (0.85, 5.4), (0.75, SPRING - 3), (1.2, SPRING - 1), (1.2, SPRING)], 10)
            k.collide(x - 0.8, e * HALF - 0.8, 4.2, x + 0.8, e * HALF + 0.8, SPRING)
            for s in (-1, 1):
                if X0 < x + s * 4 < X1:
                    g.beam("enamel_teal", (x, e * HALF, SPRING - 6), (x + s * 4.5, e * HALF, SPRING - 0.5), 0.35)
            if i % 2 == 0:
                N.tube(k.to(x, e * (HALF - 1.0), 0, 180 if e > 0 else 0), ("pink", "amber", "cyan")[i // 2 % 3], [(0, 6), (0, SPRING - 4)], 0.2, i % 4 == 0)
        for j in range(STEPS):  # The arches
            if (i, j) in ((7, 11), (7, 12), (7, 13)):
                continue
            (y0, z0), (y1, z1) = at(j, 0.9), at(j + 1, 0.9)
            (a0, b0), (a1, b1) = at(j, 2.7), at(j + 1, 2.7)
            g.beam("enamel_teal", (x, y0, z0), (x, y1, z1), 0.5, 0.35)
            g.beam("enamel_teal", (x, a0, b0), (x, a1, b1), 0.4, 0.3)
            g.beam("steel_dark", (x, y0, z0), (x, a1, b1), 0.2)
    for j in range(0, STEPS + 1, 3):  # Bars along the street
        y, z = at(j, 0.9)
        cut = [(X0, X1)] if j not in (12,) else [(X0, X0 + 6 * wide), (X0 + 8 * wide, X1)]
        for a, b in cut:
            g.beam("enamel_teal", (a, y, z), (b, y, z), 0.45, 0.45)
    # Panels: dark sheets, and over them the lights as squares that look down
    m = 5  # Rows of lights in each panel along the street
    for i in range(BAYS):
        dead = i in (0, 5, 8)
        for j in range(STEPS):
            if (i, j) in GONE:
                continue
            (y0, z0), (y1, z1) = at(j, 0.35), at(j + 1, 0.35)
            a, b = X0 + i * wide + 0.15, X0 + (i + 1) * wide - 0.15
            (u0, v0), (u1, v1) = at(j, 0.8), at(j + 1, 0.8)
            g.mesh("enamel_dark", [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1), (a, u0, v0), (b, u0, v0), (b, u1, v1), (a, u1, v1)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
            rng = np.random.default_rng(i * 40 + j)
            for q in range(m):
                for h in range(2):
                    color = picture((i + (q + 0.5) / m) / BAYS, (j + (h + 0.5) / 2) / STEPS)
                    if color is None:
                        continue
                    if dead or rng.random() < 0.13:
                        color = "tube_off"
                    c, d = a + (b - a) * (q + 0.12) / m, a + (b - a) * (q + 0.88) / m
                    (p0, r0), (p1, r1) = at(j + (h + 0.12) / 2, 0.22), at(j + (h + 0.88) / 2, 0.22)
                    g.mesh(color, [(c, p0, r0), (d, p0, r0), (d, p1, r1), (c, p1, r1)], [(0, 3, 2, 1)])
        if not dead:
            k.light(X0 + (i + 0.5) * wide, 0, 40, (0.6, 0.7, 1), 1.4, 60)
    fallen(k, wide)
    walkway(k, wide)
    ends(k)
    kiosks(k)


def fallen(k, wide):
    """The piece that came down on the lanes of the north side."""
    rng = np.random.default_rng(9)
    f = k.to(X0 + 6.7 * wide, 16, 0)
    for i, (x, y, z, yaw, lean) in enumerate(((-8, 2, 3.0, 15, 24), (4, -3, 1.4, -20, 12), (9, 6, 4.2, 50, 38), (-2, 9, 2.0, 80, 17))):
        a = math.radians(lean)
        m = np.eye(4)
        m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
        q = f.to(x, y, z, yaw).tilt(m)
        q.box("enamel_dark", -6.5, -3.6, 0, 6.5, 3.6, 0.45)
        for u in range(6):
            for v in range(3):
                if rng.random() < 0.7:
                    q.ghost().box("tube_off" if rng.random() < 0.8 else "neon_cyan", -5.9 + u * 2, -3 + v * 2.1, 0.45, -4.4 + u * 2, -1.4 + v * 2.1, 0.5)
        q.ghost().beam("enamel_teal", (-7, 3.9, 0.2), (8, 3.9, 0.2), 0.5)
    for i in range(6):
        p = rng.uniform((-14, -8, 0.3), (14, 12, 1), 3)
        f.ghost().beam("enamel_teal", p, p + rng.uniform((-7, -6, 0), (7, 6, 3.4), 3), 0.45)
    shell.debris(f, -14, -9, 14, 12, 20, 4, "enamel_dark", (0.3, 1.1))
    for y, z in (at(9, 0.4), at(15, 0.4)):  # Cables that hang from the edge
        for i in range(5):
            x = X0 + (6 + i * 0.45) * wide
            k.ghost().rod("steel_dark", (x, y, z + 0.8), (x + rng.uniform(-1.5, 1.5), y + rng.uniform(-1, 1), z - rng.uniform(4, 12)), 0.09, sides=5)
    shell.loot(f, "MilitaryCrate", 14, 1, 0, 60)


def walkway(k, wide):
    """Along the ridge, for those who changed the lights. It is reached by a ladder with a cage at the south side, near the arena, that goes up by the arch."""
    z = SPRING + RISE + 4.6
    gap = (X0 + 6.9 * wide, X0 + 7.6 * wide)
    for a, b in ((X0, gap[0]), (gap[1], X1)):
        for p, q in [(a + (b - a) * i / 2, a + (b - a) * (i + 1) / 2) for i in range(2)]:
            k.box("deck", p, -2.6, z - 0.4, q, 2.6, z)
    m = (X0 + 6.7 * wide, X0 + 7.8 * wide)
    k.box("ply", m[0], -1.8, z, m[1], 1.8, z + 0.3)  # Somebody put a plank where the walkway fell.
    for e in (-2.5, 2.5):
        for a, b in ((X0, gap[0] - 0.4), (gap[1] + 0.4, X1)):
            if e < 0:
                for p, q in ((a, min(b, X1 - 9)),) if b == X1 else ((a, b),):
                    parts.rail(k, [(p, e), (q, e)], z, 3.6, "enamel_yellow", 2, 9)
            else:
                parts.rail(k, [(a, e), (b, e)], z, 3.6, "enamel_yellow", 2, 9)
    for x in (X0, X1):
        parts.rail(k, [(x, -2.5), (x, 2.5)], z, 3.6, "enamel_yellow", 2)
    for i in range(BAYS + 1):
        x = X0 + i * wide
        for e in (-1, 1):
            k.ghost().beam("steel_dark", (x, e * 2.2, z - 0.4), (x, e * 4, SPRING + RISE + 2.4), 0.3)
    # A bridge from the ridge to the mast of the ladder, that is at the south pavement
    x, y = X1 - 5, -HALF - 3.2
    shapes.lattice(k.to(x, y), 1.9, 1.9, P.KERB, z, 9, ("enamel_yellow", "enamel_yellow"), 0.3, 0.16)
    parts.ladder(k, x, y + 1.2, P.KERB, z + 3, 0)
    for s in (-1.9, 1.9):
        k.collide(x + s - 0.1, y - 1.9, 9, x + s + 0.1, y + 1.9, z)
    k.box("deck", x - 2.4, y + 1.5, z - 0.4, x + 2.4, -2.6, z)
    for s in (-2.4, 2.4):
        parts.rail(k, [(x + s, y + 1.6), (x + s, -2.8)], z, 3.6, "enamel_yellow", 2, 9)
        k.ghost().beam("steel_dark", (x + s, y + 1.5, z - 0.8), (x + s, -2.6, z - 0.8), 0.4, 0.9)
    for q in (-34, -20):
        d = math.sqrt(1 - (q / (HALF + 2.7)) ** 2) * (RISE + 2.7) + SPRING
        for s in (-2.4, 2.4):
            k.ghost().beam("steel_dark", (x + s, q, z - 0.8), (x + s, q, d - 2), 0.3)
    shell.loot(k, "MilitaryCrate", X0 + 3.6, 0, z, 90)
    shell.loot(k, "AmmoBox", X0 + 3.2 * wide, 1.4, z, 0)
    shell.loot(k, "ToolCart", X1 - 3.6, 0, z, 90)
    k.put("Backpack1", X0 + 8, 0.8, z, 30)


def ends(k):
    """The name, over both mouths."""
    for x, yaw, c in ((X0 - 1.2, -90, "amber"), (X1 + 1.2, 90, "pink")):
        f = k.to(x, 0, 0, yaw)
        pts = [(-(HALF + 1.6) * math.cos(math.pi * j / 24), SPRING + (RISE + 1.6) * math.sin(math.pi * j / 24)) for j in range(25)]
        N.tube(f, c, pts, 0.32, True, False, 1.4)
        N.bulbs(f, pts, 2.3, 0.32, int(x), 0.5, -0.22)
        f.ghost().box("enamel_blue", -23, 0.1, SPRING + 8, 23, 1.1, SPRING + 15.6, 0.3)
        for s in (-22, 22):
            f.ghost().beam("steel_dark", (s, 0.6, SPRING + 15), (s * 0.9, 1.2, SPRING + 19.5), 0.3)
        N.letters(f, "THE MILKY WAY", 0, SPRING + 9.9, 4.6, "cyan" if x < 600 else "amber", "BROADWAY", 0.8, 9, y=0)
        N.bulbs(f, N.rect(45, 6.6, 0, SPRING + 8.5), 1.8, 0.26, 7, 0.5, 0.0)


def kiosks(k):
    """Stalls on the pavements: juice, sun glasses, balloons without balloons."""
    for i, (x, e, words, color, cloth) in enumerate(((548, 1, "ICE JUICE", "p_teal", ("cloth_yellow", "cloth_white")), (592, -1, "SUNNIES", "p_pink", ("cloth_pink", "cloth_white")), (622, 1, "TOYS", "p_violet", ("cloth_blue", "cloth_yellow")))):
        f = k.to(x, e * 39, P.KERB, 0 if e > 0 else 180)
        f.box(color, -4, -3, 0, 4, 3, 3.6)
        f.ghost().box("chrome_old", -4.3, -3.3, 3.6, 4.3, 3.3, 3.85)
        for u in (-3.7, 3.7):
            for v in (-2.7, 2.7):
                f.ghost().box("chrome_old", u - 0.15, v - 0.15, 3.8, u + 0.15, v + 0.15, 9)
        n = 6
        for j in range(n):
            a, b = -5 + 10 * j / n, -5 + 10 * (j + 1) / n
            f.ghost().hexa(cloth[j % 2], [(a, -4.4, 8.6), (b, -4.4, 8.6), (b, 4.4, 8.6), (a, 4.4, 8.6)], [(a, -0.2, 11), (b, -0.2, 11), (b, 0.2, 11), (a, 0.2, 11)])
        f.ghost().box("enamel_dark", -3.6, -3.35, 0.9, 3.6, -3.05, 3.1)
        N.letters(f, words, 0, 1.3, 1.25, ("amber", "cyan", "lime")[i], "COOPER", 0.8, i, y=-3.4)
        if i == 0:
            f.put("SodaFountain", -2, 2.4, 3.85)
            f.put("Cans", 2, 0, 3.85)
        shell.loot(f, ("AmmoBox", "WoodenCrate", "BunkChest")[i], 6.6, 0, 0, 90)
