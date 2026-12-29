"""Around the building: the paving, the stones that marked its limit, what fell from the front, and the fires."""

import math

import numpy as np

import kit
import plan as P
import ring
import rocks


def props(store):
    p = kit.prop(store, "Pebetero")  # A bronze bowl with fire on a stone foot.
    p.box("trav_old", -1.6, -1.6, -1, 1.6, 1.6, 0.8, 0.12)
    p.box("trav_old", -1.1, -1.1, 0.8, 1.1, 1.1, 4.4, 0.1)
    p.box("trav_old", -1.45, -1.45, 4.4, 1.45, 1.45, 5.0, 0.1)
    p.lathe("bronze", 0, 0, [(0.0, 5.0), (0.7, 5.0), (0.45, 5.5), (0.9, 5.9), (1.9, 6.7), (2.05, 7.2), (1.85, 7.2), (1.0, 6.5), (0.0, 6.4)], 14)
    rng = np.random.default_rng(2)
    for i in range(9):
        a, r = i * 2.4, 0.25 + 0.14 * i
        rocks.put(p, "soot_solid", rocks.chip(rng, (0.9, 0.7, 0.6), 9, 0.3), (r * math.cos(a), r * math.sin(a), 6.75), rocks.turned(rng))
    for i in range(7):
        a, r, h = i * 0.9, 0.75 * (i > 0), 2.6 - 0.22 * i
        x, y = r * math.cos(a), r * math.sin(a)
        p.lathe("glow_fire", x, y, [(0.0, 6.6), (0.42, 7.0), (0.34, 7.0 + h * 0.4), (0.0, 7.0 + h)], 6)
    p.light(0, 0, 9, (1, 0.5, 0.18), 1.4, 40)
    p = kit.prop(store, "Mojón")  # Those that stand around the building of Rome.
    p.lathe("trav_worn", 0, 0, [(1.0, -1.5), (0.95, 3.6), (0.75, 4.3), (0.35, 4.6), (0.0, 4.65)], 10)
    p.collide(-0.8, -0.8, -1, 0.8, 0.8, 4.6)


def drum(k, x, y, z, yaw, r, long, rng, mat="trav_worn"):
    """A piece of a fallen column."""
    q = k.to(x, y, z + r * 0.94, yaw)
    q.rod(mat, (-long / 2, 0, 0), (long / 2, 0, 0), r, r * 0.96, 14)
    q.collide(-long / 2, -r * 0.85, -r * 0.9, long / 2, r * 0.85, r * 0.85)


def build(k):
    props(k.store)
    rng = np.random.default_rng(9)
    for b in range(P.BAYS):
        n = b // 10 + 1
        q = ring.ring(k, 232, P.angle(b), f"Plaza {n:02d}")
        w = 232 * math.radians(P.STEP) / 2
        fell = P.left(b) < 2
        for x0, x1 in ((221.5, 229.4), (229.6, 237.6), (237.8, P.SQUARE)):
            for y0, y1 in ((-w, 0), (0, w)):
                if x1 > 240 and rng.random() < 0.22 or fell and rng.random() < 0.3:
                    continue
                q.box("paving_out", x0, y0 + 0.06, -2.5, x1 - rng.uniform(0, 0.1), y1 - 0.06, 0.12 + rng.uniform(-0.05, 0.06), solid=False)
        q.collide(221.5, -w, -2.5, 237, w, 0.12)
        if b % 2 == 0 and not fell and b % 20:
            ring.place(k.of(f"Plaza {n:02d}"), "Mojón", 243, P.angle(b))
    for b in (0, 40, 20 + 0, 60):
        if P.left(b) < 3:
            continue
        for e in (-1.5, 1.5):
            ring.place(k.of("Plaza fuegos"), "Pebetero", 226, P.angle(b + e))
    # What fell of the front, with the ways to the arches that are left through it
    for i, (r, d, w, deep, h, many) in enumerate((
        (222, 131, 40, 22, 11, 70), (226, 119, 34, 20, 8, 55), (221, 107, 26, 18, 9, 45), (238, 126, 24, 16, 5, 34), (240, 112, 20, 14, 4, 26),
        (222, 143, 18, 14, 5, 28), (204, 124, 16, 9, 5, 20), (205, 103.5, 12, 8, 4, 16),
    )):
        x, y = P.polar(r, d)
        rocks.heap(k.of("Derrumbe"), rng, (x, y, 0), w, deep, h, many=many, turn=d + 90, big=6.5)
    q = k.of("Derrumbe")
    for r, d, yaw, rad, long in ((236, 137, 20, 1.55, 9), (246, 121, 75, 1.5, 11), (243, 106, 140, 1.5, 7), (231, 100, 50, 1.55, 5), (248, 131, 160, 1.45, 8)):
        x, y = P.polar(r, d)
        drum(q, x, y, 0, yaw, rad, long, rng)
    for i in range(46):
        d, r = rng.uniform(94, 150), rng.uniform(216, 262)
        s = rng.uniform(0.35, 1) ** 1.5 * 4.6
        x, y = P.polar(r, d)
        rocks.put(q, ("ashlar_worn", "trav_worn", "core")[rng.integers(3)], rocks.chip(rng, (s * 1.4, s, s * 0.8)), (x, y, s * 0.28), rocks.yaw(rng), solid=s > 1.6, bed=0)
