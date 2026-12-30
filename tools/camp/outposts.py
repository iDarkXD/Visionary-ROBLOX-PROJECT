"""The towers to watch from, of trunks, with their stairs inside; and the bridge over the west gate.

A tower looks to -y. Its floor is at HIGH, and it is reached by four flights of stairs that go back and forth between its legs.
"""

import math

import numpy as np

import chests
import common  # noqa: F401
import kit
import mats
from timber import BARK, WORN, beam, block, board, cloth, deck, joint, log, strap, tilt

FLIGHT, RUN = 7.0, 8.0  # What a flight of stairs goes up, and along.
HIGH = 4 * FLIGHT
HALF = 9.0  # Of the platform.
SCRAP = ("scrap_zinc", "scrap_rust", "scrap_green", "scrap_pale", "scrap_red")


def flight(k, rng, x0, x1, y0, y1, z0, z1, rail=None):
    """Stairs of boards along x, from (x0, z0) to (x1, z1), between y0 and y1. rail: the side, y0 or y1, that has one."""
    g = k.ghost()
    n = round(abs(z1 - z0))
    way = 1 if x1 > x0 else -1
    run = abs(x1 - x0)
    for y in (y0 + 0.16, y1 - 0.16):
        board(g, rng, "board_dark", (x0, y, z0 - 0.35), (x1, y, z1 - 0.35), 0.9, 0.26, (0, 1, 0))
    for i in range(n):
        x, z = x0 + way * run * (i + 0.5) / n, z0 + (z1 - z0) * (i + 1) / n
        w = run / n + 0.12
        board(g, rng, WORN[rng.integers(len(WORN))], (x, y0 - 0.05, z - 0.1), (x, y1 + 0.05, z - 0.1), w, 0.2)
    long = math.hypot(run, z1 - z0)
    a, b = np.array((x0 - way * 0.2, (y0 + y1) / 2, z0 + 0.35)), np.array((x1, (y0 + y1) / 2, z1 - 0.12))
    block(k, a, b, y1 - y0, 0.3)
    if rail is not None:
        s = 0.12 if rail == y1 else -0.12
        for t in (0.06, 0.5, 0.94):
            x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            log(g, rng, "log_pale", (x, rail + s, z - 0.4), (x, rail + s, z + 3.6), 0.17, sides=6)
        for h in (1.9, 3.4):
            log(g, rng, "log_pale", (x0, rail + s, z0 + h), (x1, rail + s, z1 + h), 0.14, 0.13, sides=6)
        m = np.array((0, s, 1.8))
        block(k, np.array((x0, rail, z0)) + m, np.array((x1, rail, z1)) + m, 0.25, 3.4)
    return long


def railing(k, rng, a, b, z, high=3.5, solid=True):
    """Two bars between posts, along a line of the ground."""
    a, b = np.array(a, float), np.array(b, float)
    g, long = k.ghost(), np.linalg.norm(b - a)
    n = max(1, round(long / 5))
    for i in range(n + 1):
        p = a + (b - a) * i / n
        log(g, rng, "log_pale", (*p, z - 0.3), (*p, z + high + rng.uniform(0.05, 0.3)), 0.2, 0.17, sides=6)
    for h in (high * 0.52, high - 0.15):
        log(g, rng, "log_pale", (*a, z + h), (*b, z + h + rng.uniform(-0.08, 0.08)), 0.15, sides=6)
    if solid:
        c = (0, 0, 1)
        block(k, (*a, z + high / 2), (*b, z + high / 2), 0.3, high, c)


def parapet(k, rng, a, b, z, high=3.6, loops=(), scrap=0.3):
    """A breast wall of split trunks along a line; its outside is at the right. loops: where it is lower, as (from, to) along it."""
    a, b = np.array(a, float), np.array(b, float)
    long = np.linalg.norm(b - a)
    g = k.to(a[0], a[1], z, math.degrees(math.atan2(*(b - a)[::-1]))).ghost()
    x = 0.0
    while x < long - 0.25:
        w = min(rng.uniform(0.95, 1.35), long - x)
        c = x + w / 2
        low = any(p <= c <= q for p, q in loops)
        h = (high * 0.62 if low else high) + rng.uniform(-0.2, 0.25)
        board(g, rng, WORN[rng.integers(len(WORN))], (c, 0, -0.7), (c + rng.uniform(-0.05, 0.05), 0, h), w - 0.05, 0.26, (0, 1, 0), rough=0.1)
        x += w
    for h in (0.5, high * 0.52):
        board(g, rng, "board_dark", (0, 0.24, h), (long, 0.24, h), 0.55, 0.24, (0, 1, 0))
    n = round(long * scrap / 3)
    for i in range(n):  # What they nailed over it.
        w, h = rng.uniform(2.2, 3.6), rng.uniform(1.6, 2.4)
        x = rng.uniform(w / 2, long - w / 2)
        m = SCRAP[rng.integers(len(SCRAP))]
        p = g.to(x, -0.17, rng.uniform(-0.2, 0.3), 0).tilt(tilt(rng.uniform(-5, 5), "y"))
        p.box(m, -w / 2, -0.07 - 0.04 * i, 0, w / 2, 0, h)
        for u in (-w / 2 + 0.2, w / 2 - 0.2):
            for v in (0.2, h - 0.2):
                p.ball("iron_old", u, -0.07 - 0.04 * i, v, 0.09, 6, 3)
    q = k.to(a[0], a[1], z, math.degrees(math.atan2(*(b - a)[::-1])))
    q.collide(0, -0.2, -0.6, long, 0.35, high * 0.62 if loops else high)
    if loops:
        cuts = [0.0] + [v for l in loops for v in l] + [long]
        for p, r in zip(cuts[::2], cuts[1::2]):
            if r - p > 0.1:
                q.collide(p, -0.2, high * 0.62, r, 0.35, high)


def shingle(f, rng, mat, q0, q1, at):
    """A row of boards of a slope, from its eaves at q0 to q1: it lies over the one below."""
    s, i = mats.scale(mat), int(rng.integers(100))
    v0, v1, u = (0.2 * (i % 5) + 0.035) * s, (0.2 * (i % 5) + 0.165) * s, i * 0.7
    b0, b1 = at(q0), at(q1) - 0.02
    p = [(-q0, -q0, b0), (q0, -q0, b0), (q1 + 0.12, -q1 + 0.12, b1), (-q1 - 0.12, -q1 + 0.12, b1), (-q0, -q0 - 0.02, b0 + 0.24), (q0, -q0 - 0.02, b0 + 0.24), (q1 + 0.12, -q1 + 0.12, b1 + 0.14), (-q1 - 0.12, -q1 + 0.12, b1 + 0.14)]
    v = [v0, v0, v1, v1, v0 + 0.01, v0 + 0.01, v1, v1]
    f.mesh(mat, p, kit.BOX, [[(u + p[j][0], v[j]) for j in q] if n < 2 else [(u + p[j][0], v0 + (0.2 if j > 3 else 0)) for j in q] for n, q in enumerate(kit.BOX)])


def roof(k, rng, half, z, rise, mat=None, over=2.0):
    """Four slopes of boards over a square, from z at its eaves; mat: sheets that cover part of it."""
    g = k.ghost()
    e = half + over
    slope = rise / e
    at = lambda q: z + rise - q * slope
    for a in range(4):
        s = k.to(0, 0, 0, 90 * a)
        f = s.ghost()
        n = 7
        for i in range(n):  # From the eaves up: each row over the one below.
            q0, q1 = e * (1 - i / n), e * (1 - (i + 1) / n)
            m = WORN[rng.integers(len(WORN))]
            lift = 0.12
            shingle(f, rng, m, q0, q1, at)
        f_ = math.atan(slope)
        m = np.eye(4)
        m[1:3, 1:3] = [[math.cos(f_), -math.sin(f_)], [math.sin(f_), math.cos(f_)]]
        m[1, 3], m[2, 3] = -e, z
        long = e / math.cos(f_)
        s.collide(-e * 0.8, 0, -0.1, e * 0.8, long * 0.5, 0.25, m)
        s.collide(-e * 0.4, long * 0.5, -0.1, e * 0.4, long, 0.25, m)
        log(f, rng, "log_dark", (-e - 0.2, -e - 0.2, at(e) + 0.1), (0, 0, at(0) + 0.1), 0.26, 0.2, sides=6)
        log(f, rng, "log_pale", (-half - 0.8, -half, z + over * slope - 0.32), (half + 0.8, -half, z + over * slope - 0.32), 0.26, sides=7)
        if mat and a in (0, 1):  # A sheet where it leaked.
            w0, w1 = 3.2 - a, 6.0 - a
            q0, q1 = e - 0.3, e * 0.38
            f.hexa(mat, [(-w0, -q0, at(q0) + 0.25), (w1 - 1.5, -q0, at(q0) + 0.25), (w1 - 3.2, -q1, at(q1) + 0.25), (-w0 + 1.4, -q1, at(q1) + 0.25)],
                   [(-w0, -q0, at(q0) + 0.33), (w1 - 1.5, -q0, at(q0) + 0.33), (w1 - 3.2, -q1, at(q1) + 0.33), (-w0 + 1.4, -q1, at(q1) + 0.33)])
    g.ball("log_dark", 0, 0, z + rise + 0.15, 0.4, 8, 4)


def pennant(k, rng, x, y, z, high, mat="cloth_ochre", w=3.6, h=1.9, yaw=0):
    """A plain worn cloth on a pole."""
    g = k.to(x, y, z, yaw).ghost()
    log(g, rng, "log_pale", (0, 0, 0), (0, 0, high), 0.15, 0.09, sides=6)
    grid = []
    for i in range(9):
        t = i / 8
        end = 0.45 * math.sin(i * 2.1) * (t > 0.95)
        grid.append([(0.1 + w * t, 0.22 * math.sin(4.4 * t + 0.6) * t, high - 0.15 - h * (1 - 0.35 * t) * j / 3 - 0.32 * t + end * 0.3) for j in range(4)])
    cloth(g, mat, grid, 0.05)


def tower(k, rng, seed=0, flag="cloth_ochre", loot="Scrap", sheet="scrap_zinc", patch=0.3, lamp=True):
    """An outpost. The first step is at x = -4, y = -2.4, and it is climbed from the side of -x."""
    g = k.ghost()
    foot = HALF + 1.6
    top = HIGH + 9.2
    corner = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    leg = lambda s, z: (s[0] * (foot + (HALF - 0.55 - foot) * z / HIGH), s[1] * (foot + (HALF - 0.55 - foot) * z / HIGH), z)
    for s in corner:
        log(g, rng, BARK[rng.integers(len(BARK))], leg(s, -0.6), leg(s, HIGH + 0.4), 0.78, 0.62, sides=9)
        block(k, leg(s, 0), leg(s, HIGH), 1.15)
        g.lathe("stone", s[0] * foot, s[1] * foot, [(1.5, -0.1), (1.35, 0.4), (0.75, 0.62)], 9, 13 * s[0])
        log(g, rng, "log_pale", (s[0] * (HALF - 0.5), s[1] * (HALF - 0.5), HIGH - 0.5), (s[0] * (HALF - 0.5), s[1] * (HALF - 0.5), top), 0.36, 0.3, sides=7)
        k.collide(s[0] * (HALF - 0.5) - 0.3, s[1] * (HALF - 0.5) - 0.3, HIGH, s[0] * (HALF - 0.5) + 0.3, s[1] * (HALF - 0.5) + 0.3, top)
    levels = (7.0, 14.0, 21.0, HIGH - 0.75)
    for n, z in enumerate(levels):  # What ties the legs, at each landing.
        for i in range(4):
            a, b = np.array(leg(corner[i], z - 0.5)), np.array(leg(corner[(i + 1) % 4], z - 0.5))
            d = (b - a) / np.linalg.norm(b - a) * 0.9
            log(g, rng, BARK[rng.integers(len(BARK))], a - d, b + d, 0.42, 0.38, sides=7)
        for s in corner:
            p = np.array(leg(s, z - 0.5))
            strap(g, p, np.array(leg(s, z)) - np.array(leg(s, z - 1)), 0.9 - 0.045 * n, 0.4, sides=9)
    for i in range(4):  # Crosses on its sides, but where one goes in.
        for lo, hi in ((0, 1), (1, 2), (2, 3)):
            z0, z1 = levels[lo] - 0.2, levels[hi] - 0.9
            if (i + lo) % 2 and i != 3:
                continue
            for a, b in ((i, (i + 1) % 4), ((i + 1) % 4, i)):
                p, q = np.array(leg(corner[a], z0)), np.array(leg(corner[b], z1))
                out = np.array([(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)][i], float) * (0.3 if a == i else -0.25)
                log(g, rng, "log_pale", p + out, q + out, 0.3, 0.26, sides=7)
    # The stairs, and their landings on beams that go from side to side.
    lanes = ((-4.5, -0.3), (0.3, 4.5))
    for i in range(4):
        up = i % 2 == 0
        flight(k, rng, -4 if up else 4, 4 if up else -4, *lanes[i % 2], i * FLIGHT, (i + 1) * FLIGHT, lanes[i % 2][0 if i % 2 == 0 else 1])
        if i < 3:
            z, s = (i + 1) * FLIGHT, 1 if up else -1
            deck(k, rng, min(s * 4, s * 8.2), -4.6, max(s * 4, s * 8.2), 4.6, z, along="y", w=1.05, over=0.1)
            for x in (4.2, 7.8):
                r = leg((1, 1), z)[1] + 0.2
                log(g, rng, "log", (s * x, -r, z - 0.42), (s * x, r, z - 0.42), 0.32, sides=7)
            for y in (-3.4, 0, 3.4):  # What its boards lie on.
                log(g, rng, "log_pale", (s * 3.9, y, z - 0.38), (s * 8.1, y, z - 0.38), 0.2, sides=6)
            for y in (-4.5, 4.5):
                railing(k, rng, (s * 4.3, y), (s * 8.1, y), z)
            railing(k, rng, (s * 8.1, -4.5), (s * 8.1, 4.5), z)
    # The platform.
    for x in (-HALF + 0.7, -4.6, 4.6, HALF - 0.7):
        log(g, rng, "log", (x, -HALF - 0.5, HIGH - 0.62), (x, HALF + 0.5, HIGH - 0.62), 0.4, sides=7)
    deck(k, rng, -HALF - 0.4, -HALF - 0.4, HALF + 0.4, HALF + 0.4, HIGH, hole=(-4.0, 0.15, 4.3, 4.65))
    railing(k, rng, (-3.8, 0.0), (4.5, 0.0), HIGH, 3.2)
    railing(k, rng, (4.5, 0.0), (4.5, 4.8), HIGH, 3.2)
    railing(k, rng, (-3.8, 4.8), (4.5, 4.8), HIGH, 3.2)
    for i in range(4):
        parapet(k.to(0, 0, 0, 90 * i), rng, (-HALF, -HALF - 0.05), (HALF, -HALF - 0.05), HIGH, loops=((5.2, 7.2), (10.8, 12.8)), scrap=patch)
    roof(k, rng, HALF - 0.5, top - 0.6, 5.0, sheet, 2.3)
    pennant(k, rng, 0, 0, top + 4.2, 6.5, flag, yaw=20 + 40 * seed)
    # What the one who watches has there.
    k.put("Stool", -5.6, -5.0, HIGH, 20)
    k.put("AmmoBox", 6.4, -5.8, HIGH, 80)
    k.put("Blanket", -5.9, 3.0, HIGH, 90)
    if loot:
        chests.put(k, loot, 6.4, 6.9, HIGH, 0)
    if lamp:
        log(g, rng, "log_pale", (-HALF + 0.5, -HALF + 0.5, top - 1.2), (HALF - 0.5, HALF - 0.5, top - 1.2), 0.2, sides=6)
        k.put("Lantern", 0, 0, top - 1.35 - 2.2)
    k.mark("Lookout", 0, -5.4, HIGH, 180)
    k.mark("Outpost", 0, 0, 0, 0, height=HIGH)
