"""The bridge that hangs over the canyon, from the corner of the west to the field of the other plateau. Cars can cross it: what fell leaves a lane open.
Its frame: y goes along it, from the city; x to its right; z = 0 is the ground of both sides."""

import math

import numpy as np

import neon as N
import parts
import plan as P
import shapes
import shell

LONG = P.BRIDGE[3]
HALF = 13.0  # Of the deck: two lanes of 10 and a path of 3 at each side
TOWERS = ((60, -78), (262, -120))  # Where they are, and how deep they go
HIGH, LOW, SIDE = 52.0, 6.0, 14.6  # Of the cables: over the towers, in the middle, and how far they are from the middle
RED = "enamel_red"
HOLE = (2.4, 176, 12.4, 188)  # What fell of the right lane


def cable(t):
    """How high the cables are over the deck."""
    a, b = TOWERS[0][0], TOWERS[1][0]
    if t <= a:
        return 1.5 + (HIGH - 1.5) * (t + 6) / (a + 6) - 3.2 * math.sin(math.pi * (t + 6) / (a + 6))
    if t >= b:
        u = (LONG + 2 - t) / (LONG + 2 - b)
        return 1.5 + (HIGH - 1.5) * u - 3.6 * math.sin(math.pi * u)
    u = (t - (a + b) / 2) / ((b - a) / 2)
    return LOW + (HIGH - LOW) * u * u


def deck(k):
    g = k.ghost()
    n = 28
    step = LONG / n
    hx0, hy0, hx1, hy1 = HOLE
    for i in range(n):
        a, b = i * step, (i + 1) * step
        cuts = sorted({a, b, *[q for q in (hy0, hy1) if a < q < b]})
        for p, q in zip(cuts, cuts[1:]):
            spans = [(-10, hx0), (hx1, 10)] if p >= hy0 - 0.01 and q <= hy1 + 0.01 else [(-10, 10)]
            for x0, x1 in spans:
                if x1 > x0:
                    k.box("road", x0, p, -1, x1, q, 0.05)
        for e in (-1, 1):  # The paths of those that walk
            k.box("sidewalk", *((-HALF, a, -1, -10, b, 0.55) if e < 0 else (10, a, -1, HALF, b, 0.55)))
        g.box(RED, -HALF - 1.6, a - 0.4, -2.6, HALF + 1.6, a + 0.4, -1)  # Beam across
        for e in (-1, 1):  # The truss at each side, under the deck
            x = e * HALF
            g.beam(RED, (x, a, -1.4), (x, b, -1.4), 0.8)
            g.beam(RED, (x, a, -7.4), (x, b, -7.4), 0.8)
            g.beam("angle_rust", (x, a, -1.6), (x, a, -7.2), 0.5)
            g.beam("angle_rust", (x, a if i % 2 else b, -7.2), (x, b if i % 2 else a, -1.6), 0.5)
        g.beam("angle_rust", (-HALF, a, -7.4), (HALF, a, -7.4), 0.4)
        g.beam("angle_rust", (-HALF, a, -7.4), (HALF, b, -7.4), 0.3)
    for x in (-6, 0, 6):
        g.box("angle_rust", x - 0.4, 0, -2.4, x + 0.4, LONG, -1)
    parts.dashed(g, "paint_amber", (0, 4), (0, LONG - 4), 0.5, 9, 9, 0.08)
    for x in (-9.5, 9.5):
        for a, b in ((2, hy0 - 2), (hy1 + 2, LONG - 2)):
            parts.line(g, "paint_white", (x, a), (x, b), 0.4, 0.08)
    for e in (-1, 1):
        for a, b in ((0, 58), (64, 150 if e > 0 else 258), *(((162, 258),) if e > 0 else ()), (266, LONG)):
            parts.rail(k, [(e * (HALF - 0.3), a), (e * (HALF - 0.3), b)], 0.55, 3.8, RED, 3, 8)
    # The hole, with the bars of its edges and something that warns
    rng = np.random.default_rng(14)
    for i in range(9):
        x = hx0 + 0.6 + i * (hx1 - hx0 - 1) / 8
        for y, e in ((hy0, 1), (hy1, -1)):
            g.rod("rusty", (x, y, -0.5), (x + rng.uniform(-0.5, 0.5), y + e * rng.uniform(0.8, 2.6), -rng.uniform(0.3, 1.8)), 0.1, sides=5)
    for y, yaw in ((hy0 - 7, 6), (hy1 + 7, -8)):
        k.put("Barrier", 7.4, y, 0.05, yaw)
        for x in (4, 7, 10):
            k.put("Cone", x, y + (-3 if yaw > 0 else 3), 0.05)


def towers(k):
    for j, (t, deep) in enumerate(TOWERS):
        f = k.to(0, t)
        for e in (-1, 1):
            k.box("core", e * 17 - 6, t - 7, deep - 6, e * 17 + 6, t + 7, deep + 16)
            k.ghost().box("coping", e * 17 - 6.5, t - 7.5, deep + 16, e * 17 + 6.5, t + 7.5, deep + 17)
            for z0, z1, q in ((deep + 16, -8, 2.6), (-8, HIGH, 2.1)):
                x = e * 17.4
                n = max(1, round((z1 - z0) / 30))
                for i in range(n):
                    f.box(RED, x - q, -q, z0 + (z1 - z0) * i / n, x + q, q, z0 + (z1 - z0) * (i + 1) / n)
            f.ghost().box("steel_dark", e * SIDE - 1.4, -3, HIGH, e * SIDE + 1.4, 3, HIGH + 1.6)  # The saddle of the cable
            f.box(RED, min(e * SIDE - e * 1.5, e * 19.6), -2.6, HIGH - 1, max(e * SIDE - e * 1.5, e * 19.6), 2.6, HIGH)
        g = f.ghost()
        for z in (deep + 30, -14, 24, HIGH - 5):  # What joins its legs; one passes under the third
            if z > -10 or z > deep + 20:
                f.box(RED, -15.4, -1.3, z, 15.4, 1.3, z + 3.4)
        for z0, z1 in ((deep + 33.4, -14), (27.4, HIGH - 5)):
            n = max(1, round((z1 - z0) / 32))
            for i in range(n):
                a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
                g.beam(RED, (-15.4, 0, a), (15.4, 0, b), 1.1)
                g.beam(RED, (15.4, 0, a), (-15.4, 0, b), 1.1)
        # The walkway between its tops, with its ladder from the path
        f.box("grate", -15.3, -3, HIGH - 1.4, 15.3, 3, HIGH - 1)
        for y in (-2.9, 2.9):
            for a, b in ((-15, 9.2), (13.6, 15)) if y < 0 else ((-15, 15),):
                parts.rail(f, [(a, y), (b, y)], HIGH - 1, 3.5, RED, 2, 6)
        parts.ladder(f, 11.4, -3.2, 0.55, HIGH - 1, 0, False, "steel_dark")
        shell.loot(f, ("MilitaryCrate", "AmmoBox")[j], -9, 0.6, HIGH - 1, 10)
        f.ghost().rod("steel_dark", (0, 0, HIGH - 1.6), (0, 0, HIGH + 10), 0.25, sides=6)
        f.ghost().ball("neon_red" if j else "enamel_red", 0, 0, HIGH + 10.4, 0.9, 10, 8)


def cables(k):
    g = k.ghost()
    rng = np.random.default_rng(5)
    for e in (-1, 1):
        ts = np.concatenate([np.linspace(-6, TOWERS[0][0], 8), np.linspace(TOWERS[0][0], TOWERS[1][0], 27)[1:], np.linspace(TOWERS[1][0], LONG + 2, 9)[1:]])
        for a, b in zip(ts, ts[1:]):
            g.rod("steel_dark", (e * SIDE, a, cable(a) + (1.4 if a in (60, 262) else 0)), (e * SIDE, b, cable(b) + (1.4 if b in (60, 262) else 0)), 0.62, 0.62, 8)
        for i, t in enumerate(np.arange(8, LONG - 4, 8)):
            if min(abs(t - q) for q, _ in TOWERS) < 4:
                continue
            z = cable(t)
            if e > 0 and 150 < t < 204 and rng.random() < 0.75:  # They broke, and hang
                g.rod("rusty", (e * SIDE, t, z), (e * SIDE + rng.uniform(0, 0.8), t + rng.uniform(-1.4, 1.4), max(z * 0.3, -1)), 0.16, 0.12, 5)
                continue
            g.rod("steel_dark", (e * SIDE, t, z), (e * SIDE, t, -1.4), 0.17, 0.17, 5)
            g.ball("steel_dark", e * SIDE, t, z, 0.95, 6, 4)
        for t, x in ((-6, 0), (LONG + 2, 0)):  # Where they hold on to the ground
            k.box("core", e * SIDE - 3, t - 5, -2 if t < 0 else -6, e * SIDE + 3, t + 4, 3)
            g.box("coping", e * SIDE - 3.4, t - 5.4, 3, e * SIDE + 3.4, t + 4.4, 3.5)


def things(k):
    """Those that did not get to cross."""
    for x, y, n, yaw in ((-5, 20, "Car1", 4), (5.4, 70, "Wagon0", 176), (-5.6, 102, "Wreck1", 97), (-5, 226, "Car4", -6), (5, 268, "Car2", 170), (5.4, 306, "Wreck2", 84)):
        k.put(n, x, y, 0.05, yaw)
    k.put("WreckBus", 5.6, 150, 0.05, 93)
    for x, y, n in ((-1, 34, "Suitcase0"), (1, 84, "SuitcaseOpen"), (-8, 130, "Backpack0"), (0, 232, "Suitcase2"), (-11.4, 200, "BoxOpen"), (11.4, 70, "Backpack1")):
        k.put(n, x, y, 0.55 if abs(x) > 10 else 0.05, x * 31 + y)
    for x, y, n, yaw in ((-8, 34, "WoodenCrate", 12), (8.6, 212, "MilitaryCrate", 70), (-8.4, 280, "AmmoBox", 30)):
        shell.loot(k, n, x, y, 0.05, yaw)
    for y in range(14, LONG - 6, 34):
        for e in (-1, 1):
            if (y // 34 + e) % 3 and (e, y) != (1, 150):
                k.put("StreetLamp", e * 11.4, y, 0.55, 90 if e < 0 else -90) if min(abs(y - q) for q, _ in TOWERS) > 5 else None
    shapes.soot(k, -5, 107, 5, 0.09, seed=8)
    shell.dune(k, -10, LONG - 26, -3, LONG - 4, 1.8, (-1, 0), 6, z=0.05)


def sign(k):
    """At the side of the city, over the road."""
    f = k.to(0, TOWERS[0][0] - 1.4, 23.2)
    f.ghost().box("enamel_teal", -14.6, -0.5, 0, 14.6, 0, 5)
    N.letters(f, "CANYON BRIDGE", 0, 1.4, 2.3, "white", "ROCK", 0.8, 7, y=-0.6)
    f = k.to(0, TOWERS[1][0] + 1.4, 23.2, 180)
    f.ghost().box("enamel_teal", -14.6, -0.5, 0, 14.6, 0, 5)
    N.letters(f, "LOST VEGAS", 0, 1.4, 2.3, "pink", "ROCK", 0.8, 2, y=-0.6)


def frame(k):
    x, y, a, _ = P.BRIDGE
    return k.to(x, y, 0, a - 90)


def build(k):
    k = frame(k).of("Puente del cañón")
    deck(k.of("Puente del cañón tablero"))
    towers(k.of("Puente del cañón torres"))
    cables(k.of("Puente del cañón cables"))
    things(k)
    sign(k)
