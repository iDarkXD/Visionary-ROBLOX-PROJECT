"""The streets of what was added to the city: the boulevard up to the arena, the lane around it all, those of the houses and those of the fair and of the circuit.
It is part of streets.py, that builds it at its end."""

import math

import numpy as np

import neon as N
import parts
import plan as P
import shapes
import shell
from streets import D, IN, L, R, SR, W_, pave, strips

LANE, S = P.LANE, P.SMALL
EX, EY = P.FAR_X, P.FAR_Y
OLD = P.RIM_X  # The lane that was the edge in the east; the one of the south is at y = -P.RIM_Y.
TOP = -IN - 24  # -286: where the new ground of the south begins.
LOW = EY + LANE  # -644: and where it ends.


def ground(k):
    r = k.of("Avenida este")
    for a, b in strips(OLD + LANE, P.ENCORE - LANE, 90):
        pave(r, "road", a, -R, b, R, -0.6, 0)
    s = k.of("Calles nuevas")
    # The lane around, to the east and to the south
    for y0, y1 in ((IN, IN + 24), (-IN - 24, -IN)):
        for a, b in strips(OLD + LANE, EX - LANE, 140):
            pave(s, "road_new", a, y0, b, y1, -0.6, 0)
    for a, b in strips(LOW, IN + 24, 160):
        pave(s, "road_new", EX - LANE, a, EX + LANE, b, -0.6, 0)
    for a, b in strips(-504, EX + LANE, 160):
        pave(s, "road_new", a, EY - LANE, b, LOW, -0.6, 0)
    for a, b in strips(LOW, TOP, 130):
        pave(s, "road_new", OLD - LANE, a, OLD + LANE, b, -0.6, 0)
        pave(s, "road", D - SR, a, D + SR, b, -0.6, 0)
        pave(s, "road", P.JUNIPER - LANE, a, P.JUNIPER + LANE, b, -0.6, 0)
    for y0, y1 in ((-IN, IN),):
        for a, b in strips(y0, y1, 140):
            pave(s, "road", P.ENCORE - LANE, a, P.ENCORE + LANE, b, -0.6, 0)
    for x0, x1 in ((-504, D - SR), (D + SR, P.JUNIPER - LANE)):
        pave(s, "road", x0, P.SAGE - LANE, x1, P.SAGE + LANE, -0.6, 0)
    # What is between the streets
    for name, (x0, y0, x1, y1, mat) in P.ZONES.items():
        for a, b in strips(x0, x1, 150):
            for c, d in strips(y0, y1, 150):
                if name.startswith("Casas"):  # The street of the houses goes through them.
                    for e, f in ((c, min(d, P.SAGE - LANE)), (max(c, P.SAGE + LANE), d)):
                        if f - e > 0.1:
                            pave(k.of("Suelo nuevo"), mat, a, e, b, f, -0.6, -0.05)
                else:
                    pave(k.of("Suelo nuevo"), mat, a, c, b, d, -0.6, -0.05)
    # Pavements: wide ones in the avenue, narrow ones in the rest
    w = k.of("Aceras nuevas")
    for y0, y1 in ((R, W_), (-W_, -R)):
        for a, b in strips(OLD + LANE, P.ENCORE - LANE, 90):
            pave(w, "sidewalk", a, y0, b, y1, -0.6, P.KERB)
    walk = lambda x0, y0, x1, y1: [pave(w, "sidewalk", a, c, b, d, -0.6, P.KERB) for a, b in strips(x0, x1, 150) for c, d in strips(y0, y1, 150)]
    for x0, x1 in ((OLD + LANE, P.ENCORE - LANE),):  # The two blocks of the hotels
        for e in (1, -1):
            y0, y1 = sorted((e * W_, e * IN))
            walk(x0, y0, x0 + S, y1)
            walk(x1 - S, y0, x1, y1)
            c, d = sorted((e * (IN - S), e * IN))
            walk(x0 + S, c, x1 - S, d)
    x0, x1 = P.ENCORE + LANE, EX - LANE
    walk(x0, -IN, x0 + S, IN)
    walk(x1 - S, -IN, x1, IN)
    for c, d in ((-IN, -IN + S), (IN - S, IN)):
        walk(x0 + S, c, x1 - S, d)
    # Around each block of the south
    for x0, x1, c, d in ((-504, D - SR, P.SAGE + LANE, TOP), (-504, D - SR, LOW, P.SAGE - LANE), (D + SR, P.JUNIPER - LANE, P.SAGE + LANE, TOP), (D + SR, P.JUNIPER - LANE, LOW, P.SAGE - LANE),
                         (P.JUNIPER + LANE, OLD - LANE, LOW, TOP), (OLD + LANE, EX - LANE, LOW, TOP)):
        walk(x0, d - S, x1, d)
        walk(x0, c, x1, c + S)
        if x0 > -500:
            walk(x0, c + S, x0 + S, d - S)
        walk(x1 - S, c + S, x1, d - S)


def paint(k):
    g = k.of("Avenida este").ghost()
    for y in (-18, 18):
        parts.dashed(g, "paint_old", (OLD + LANE + 4, y), (P.ENCORE - LANE - 4, y), 0.6, 9, 11, 0.03)
    for y in (-6.4, 6.4):
        parts.line(g, "paint_amber", (OLD + LANE + 8, y), (P.ENCORE - LANE - 8, y), 0.4, 0.03)
    h = k.of("Calles nuevas").ghost()
    for x, y0, y1 in ((EX, -640, 258), (OLD, -640, -290), (D, -640, -480), (D, -450, -290), (P.JUNIPER, -640, -290), (P.ENCORE, -258, -36), (P.ENCORE, 36, 258)):
        for a, b in strips(y0, y1, 200):
            parts.dashed(h, "paint_amber", (x, a), (x, b), 0.5, 9, 13, 0.03)
    for y, x0, x1 in ((P.RIM_Y, 518, 906), (-P.RIM_Y, 518, 906), (EY, -500, 906), (P.SAGE, -500, D - 20), (P.SAGE, D + 20, P.JUNIPER - 16)):
        for a, b in strips(x0, x1, 200):
            parts.dashed(h, "paint_amber", (a, y), (b, y), 0.5, 9, 13, 0.03)
    rng = np.random.default_rng(14)
    for x in (522, 664):  # Where one crossed on foot
        for i in range(12):
            y = -27.5 + i * 5
            if rng.random() < 0.8 and abs(y) > 5.4:
                g.box("paint_amber", x - 2.6, y - 0.8, 0, x + 2.6, y + 0.8, 0.03)
    for i in range(10):  # In front of the gate of the fair
        if rng.random() < 0.85:
            h.box("paint_amber", 140 + i * 2.4, -284, 0, 141.2 + i * 2.4, -264, 0.03)


def furniture(k):
    k = k.of("Aceras nuevas")
    rng = np.random.default_rng(23)
    lamp = lambda x, y, yaw, on: k.put("LamppostOn" if on else "Lamppost", x, y, P.KERB, yaw)
    n = 0
    for x in range(536, 672, 44):
        for e in (1, -1):
            lamp(x, e * (R + 1.6), 90, n % 3 == 0)
            n += 1
    for y in range(-630, -290, 58):
        lamp(D + SR + 1.8, y, 0, n % 4 == 0)
        lamp(P.JUNIPER - LANE - 1.8, y + 20, 0, n % 4 == 2)
        lamp(OLD + LANE + 1.8, y + 10, 0, n % 4 == 1)
        n += 1
    for x in range(-480, 900, 62):
        if abs(x - D) > 24 and abs(x - P.JUNIPER) > 20 and abs(x - OLD) > 20:
            lamp(x, LOW + 1.8, 90, n % 4 == 0)
            if not 118 < x < 182 and not (x > 514 and x % 2):
                lamp(x + 8, TOP - 1.8, 90, n % 3 == 0)
        n += 1
    for x in (-470, -400, -340, -240, -180, -120):
        lamp(x, P.SAGE + LANE + 1.8, 90, x in (-400, -180))
    for y in range(-240, 262, 56):
        lamp(EX - LANE - 1.8, y, 0, y % 3 == 0)
        if abs(y) > 50:
            lamp(P.ENCORE - LANE - 1.8, y, 0, y % 3 == 1)
    for i, (x, y, yaw, name) in enumerate(((562, 36, 180, "PlazaBench"), (590, 35.6, 180, "NewsBoxes"), (634, 36, 180, "PlazaBench"), (570, -35.8, 0, "PhoneBox"), (612, -35, 0, "Planter"), (650, -36, 0, "PlazaBench"),
                                           (-200, -289, 0, "Hydrant"), (-350, -451, 0, "Hydrant"), (60, -289, 0, "NewsBoxes"), (230, -290, 0, "PlazaBench"), (560, -289, 0, "Hydrant"), (699, -200, 90, "PlazaBench"), (699, 200, 90, "NewsBoxes"))):
        k.put(name, x, y, P.KERB, yaw)
    for x, y, yaw in ((-306 - 1.8, -451, 180), (D + SR + 1.8, -451, 90), (OLD - 13.5, TOP - 2, -90), (P.ENCORE - 13.6, 33, 90), (P.ENCORE - 13.6, -33, 180)):
        k.put("TrafficLight", x, y, P.KERB, yaw)
    for x, y, a, b in ((D - SR - 2.6, TOP - 2.6, "DUNE ST", "COMET LANE"), (D - SR - 2.6, P.SAGE + LANE + 2.6, "DUNE ST", "SAGE LANE"), (P.JUNIPER - LANE - 2.6, TOP - 2.6, "JUNIPER ST", "COMET LANE"), (P.JUNIPER - LANE - 2.6, P.SAGE + LANE + 2.6, "JUNIPER ST", "SAGE LANE"), (P.ENCORE - LANE - 2.6, 44, "ENCORE ST", "COMET BLVD")):
        s = k.to(x, y, P.KERB)
        s.rod("steel_dark", (0, 0, 0), (0, 0, 11), 0.18, sides=6)
        for yaw, z, words in ((90, 10, a), (0, 8.4, b)):
            f = s.to(0, 0, z, yaw).ghost()
            f.box("enamel_teal", -3.4, -0.1, 0, 3.4, 0.1, 1.4)
            f.text("paint_white", words, 0, -0.11, 0.35, 0.95)
            f.to(0, 0, 0, 180).text("paint_white", words, 0, -0.11, 0.35, 0.95)
    for x, y in ((560, 12), (640, -20), (D, -380), (P.JUNIPER, -560), (OLD, -500), (300, EY), (EX, 60)):
        k.put("Manhole", x, y, 0)
    for x, y in ((D - 30, -300), (-110, -300), (-110, -478), (D + 24, -620)):
        k.put(("Trashbags", "Litter")[int(x) % 2], x, y, P.KERB if abs(y) < 292 else 0, rng.uniform(0, 360))


def median(k):
    k = k.of("Mediana este")
    rng = np.random.default_rng(6)
    x0, x1 = OLD + LANE + 14, P.ENCORE - LANE - 14
    k.box("kerb", x0, -5, -0.4, x1, 5, 0.7, 0.12)
    k.box("sand", x0 + 0.7, -4.3, 0.7, x1 - 0.7, 4.3, 0.85, solid=False)
    for i in range(6):
        x = x0 + (x1 - x0) * (i + 0.5) / 6
        k.put(("Agave", "Cactus", "DryBush")[i % 3], x, rng.uniform(-2, 2), 0.7, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
        k.put("Planter", x + 8, 0, 0.8, 0) if i in (1, 4) else None


def cars(k):
    k = k.of("Coches nuevos")
    rng = np.random.default_rng(31)
    names = ("Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0", "Wreck0", "Wreck1", "Wreck2", "Wreck3")
    for i, (x, y, yaw) in enumerate(((540, 14, 184), (566, 25, 178), (597, 13, 184), (648, 24, 176), (556, -14, 6), (598, -25, -4), (652, -13, 20),
                                     (P.ENCORE + 5, 90, 92), (P.ENCORE - 6, 176, 270), (P.ENCORE + 5, -80, 84), (P.ENCORE - 5, -190, 262), (EX - 5, 120, 90), (EX + 5, -60, 272), (EX - 4, -330, 94), (EX + 5, -520, 268),
                                     (760, 279, 2), (840, 269, 184), (600, 270, 176), (580, -279, -3), (760, -269, 181), (860, -280, 6), (OLD - 5, -360, 90), (OLD + 5, -470, 280), (OLD - 4, -600, 86),
                                     (700, EY + 5, 2), (380, EY - 5, 181), (220, EY + 5, 8), (20, EY - 4, 176), (-160, EY + 5, -5), (-420, EY - 5, 183),
                                     (D + 6, -330, 92), (D - 7, -420, 268), (D + 7, -540, 84), (P.JUNIPER - 5, -400, 270), (P.JUNIPER + 5, -520, 96), (-450, P.SAGE + 5, 178), (-360, P.SAGE - 5, 3), (-150, P.SAGE + 5, 186))):
        n = names[rng.integers(len(names))]
        k.put(n, x, y, 0, yaw if n.startswith("Wreck") else yaw - 90)
    k.put("WreckBus", 470, EY + 3, 0, 16)
    k.put("Ambulance", D - 7, -486, 0, 175)
    k.put("Bus1", 740, -279, 0, 92)
    for x, y in ((575, -20), (OLD + 7, -420), (120, EY - 6), (-230, P.SAGE - 6), (EX + 6, 20)):
        for _ in range(3):
            k.put(("Suitcase0", "Suitcase2", "Backpack0", "BoxOpen", "SuitcaseOpen")[rng.integers(5)], x + rng.uniform(-5, 5), y + rng.uniform(-3, 3), 0, rng.uniform(0, 360))
        shapes.soot(k, x + 10, y + 3, 5, 0.03, seed=int(x + 900))
    for x, y, n, a in ((606, 27, "WoodenCrate", 20), (P.ENCORE + 8, -30, "MilitaryCrate", 80), (EX - 8, 200, "AmmoBox", 0), (OLD + 9, -320, "WoodenCrate", 70), (330, EY - 8, "MilitaryCrate", 4), (-120, EY + 8, "AmmoBox", 30), (-480, P.SAGE + 7, "WoodenCrate", 10)):
        shell.loot(k, n, x, y, 0, a)
    for x, y, a in ((P.JUNIPER - 5, -292, 0), (P.JUNIPER + 6, -291, 4)):  # The street of the fair was shut to cars.
        k.put("Barrier", x, y, 0, a)
    k.put("RoadBlock", EX, 236, 0, 0)


def sand(k):
    k = k.of("Arena nueva")
    for i, (x0, y0, x1, y1, h, lean) in enumerate(((904, 180, 934, 262, 4, (1, 0)), (910, -640, 934, -560, 5, (1, 0)), (560, -668, 680, -652, 3, (0, -1)), (100, -668, 220, -654, 2.6, (0, -1)), (-504, -668, -430, -650, 4, (0, -1)),
                                                     (D - 16, -640, D, -590, 2.6, (-1, 0)), (P.JUNIPER - 12, -350, P.JUNIPER, -300, 2, (-1, 0)), (520, 262, 640, 284, 3, (0, 1)), (OLD + 2, -640, OLD + 12, -570, 2.6, (1, 0)), (520, 16, 552, 31, 2.2, (0, 1)))):
        shell.dune(k, x0, y0, x1, y1, h, lean, i + 80)


def build(k):
    ground(k)
    paint(k)
    furniture(k)
    median(k)
    cars(k)
    sand(k)
