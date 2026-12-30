"""The captured zombies, in cages outside the wall. They are the alarm of the camp: calm until they notice someone, and then they shake what makes noise.

Each cage is a zone of its own, to stand on the ground wherever the map has it. Who comes is at -y. The marks: CapturedZombie, where the zombie is,
and Alarm, from how far it notices a player. Between the bars there is room for a shot: who sees it first can silence it.
"""

import math

import numpy as np

import common  # noqa: F401
import kit  # noqa: F401
import layout
from timber import BARK, WORN, block, board, deck, log, rope, strap

HALF, FLOOR, HIGH = 5.0, 1.15, 8.6  # Of the cage: half its side, its floor and how high the bars go over it.


def tin(g, x, y, z, i, up=0.9):
    """A can that hangs from a wire."""
    g.rod("rubber", (x, y, z), (x, y, z - up), 0.04, sides=4)
    z -= up
    g.lathe(("scrap_zinc", "scrap_rust", "scrap_pale")[i % 3], x, y, [(0, z + 0.04), (0.3, z + 0.04), (0.3, z - 0.72), (0.24, z - 0.72), (0.24, z - 0.06), (0, z - 0.06)], 9)


def cage(k, rng, kind, radius=layout.ALARM):
    g = k.ghost()
    a, f, h = HALF, FLOOR, HIGH
    for x in (-3.4, 3.4):  # On two trunks, to drag it.
        log(g, rng, "log_dark", (x, -a - 2.0, 0.35), (x, a + 2.0, 0.35), 0.62, sides=9)
        strap(g, (x, -a - 1.2, 0.35), (0, 1, 0), 0.68, 0.4)
    deck(k, rng, -a - 0.3, -a - 0.3, a + 0.3, a + 0.3, f, w=1.5, along="x", over=0.05)
    q = k.to(0, 0, f)
    c = q.ghost()
    c.box("scrap_rust", -a + 0.4, -a + 0.4, -0.02, -0.05, a - 0.4, 0.07)
    c.box("scrap_pale", 0.05, -a + 0.4, -0.02, a - 0.4, a - 0.4, 0.07)
    for x in (-a, a):
        for y in (-a, a):
            log(c, rng, "log_dark", (x, y, -0.2), (x, y, h + 0.5), 0.5, 0.46, 8)
            block(q, (x, y, 0), (x, y, h), 0.9)
    n = 7
    sides = (((-a, -a), (a, -a)), ((a, -a), (a, a)), ((a, a), (-a, a)), ((-a, a), (-a, -a)))
    for s, (p, r) in enumerate(sides):
        p, r = np.array(p), np.array(r)
        for z in (0.5, 2.5, 6.4, h - 0.3):
            c.beam("strap", (*p, z), (*r, z), 0.26, 0.5)
        for i in range(1, n):
            v = p + (r - p) * i / n
            push = np.array((0.3 * math.sin(i * 2.6), -0.55 * math.sin(math.pi * i / n))) if s == 0 else np.zeros(2)  # It has pushed those of the front.
            for (v0, z0), (v1, z1) in (((v, 0), (v, 2.5)), ((v, 2.5), (v + push, 4.4)), ((v + push, 4.4), (v, 6.4)), ((v, 6.4), (v, h))) if s == 0 else (((v, 0), (v, h)),):
                c.rod("iron_old", (*v0, z0), (*v1, z1), 0.17, sides=6)
            block(q, (*v, 0), (*v, h), 0.4)
    for i in range(n + 1):
        x = -a + 2 * a * i / n
        c.rod("iron_old", (x, -a, h - 0.15), (x, a, h - 0.15), 0.15, sides=6)
    q.collide(-a, -a, h - 0.3, a, a, h)
    # The gate, behind: shut, with a bar across.
    for x in (-2.1, 2.1):
        c.beam("strap", (x, a + 0.28, 0.4), (x, a + 0.28, h - 0.6), 0.4, 0.24, up=(1, 0, 0))
    board(c, rng, "board_dark", (-3.2, a + 0.5, 3.3), (3.2, a + 0.5, 3.3), 0.9, 0.3, (0, 1, 0))
    c.box("iron_old", -0.7, a + 0.2, 2.5, 0.7, a + 0.75, 4.0, 0.06)
    # Half of a roof, and boards where it reached through.
    for i, m in enumerate(("scrap_zinc", "scrap_green", "scrap_rust")):
        x0, x1, z = -a - 0.6 + i * 3.75, -a - 0.6 + i * 3.75 + 3.9, h + 0.03 + 0.07 * (i % 2)
        c.hexa(m, [(x0, -0.6, z + 0.5), (x1, -0.6, z + 0.5), (x1, a + 1.0, z), (x0, a + 1.0, z)], [(x0, -0.6, z + 0.6), (x1, -0.6, z + 0.6), (x1, a + 1.0, z + 0.1), (x0, a + 1.0, z + 0.1)])
    log(c, rng, "log_pale", (-a - 0.4, -0.3, h + 0.25), (a + 0.4, -0.3, h + 0.25), 0.27, sides=7)
    for x, y0, y1, z in ((-a - 0.38, -3.6, 1.2, 1.6), (a + 0.38, -1.0, 4.0, 6.0), (a + 0.38, -3.8, 0.6, 2.2)):
        board(c, rng, WORN[int(rng.integers(5))], (x, y0, z), (x, y1, z + rng.uniform(-0.3, 0.3)), 1.1, 0.22, (1, 0, 0))
    q.put("Hay", -2.0, 2.9, 0.06, 0)
    # What sounds: a bell cut from a tank of gas, on the frame that it shakes...
    y = -a + 0.1
    for x in (-1.7, 1.7):
        log(c, rng, "log", (x, y, h - 0.6), (x, y, h + 4.0), 0.3, 0.27, 7, tip=0.5)
    log(c, rng, "log", (-2.3, y, h + 3.3), (2.3, y, h + 3.3), 0.28, sides=7)
    z = h + 2.75
    c.rod("iron_old", (0, y, z - 0.1), (0, y, h + 3.3), 0.1, sides=6)
    c.lathe("scrap_rust", 0, y, [(0, z), (0.45, z - 0.05), (0.8, z - 0.4), (0.86, z - 1.7), (0.95, z - 1.8), (0.85, z - 1.85), (0.72, z - 1.7), (0.68, z - 0.5), (0, z - 0.3)], 14)
    c.rod("iron_old", (0, y, z - 0.3), (0, y, z - 1.9), 0.07, sides=5)
    c.ball("iron_old", 0, y, z - 2.0, 0.22, 7, 4)
    # ...and cans on the wires that go from its bars to a post at each side.
    for s in (-1, 1):
        e = s * (a + 8.5)
        log(g, rng, BARK[2 + s], (e, -a - 1.0, -1.6), (e + s * 0.3, -a - 1.0, 9.4), 0.42, 0.34, 8, tip=0.8)
        block(k, (e, -a - 1.0, 0), (e, -a - 1.0, 9), 0.8)
        for j, (z0, z1) in enumerate(((f + 7.6, 8.4), (f + 4.3, 5.2))):
            p, r = np.array((s * a, -a - 0.3, z0)), np.array((e, -a - 1.0, z1))
            line = lambda t: p + (r - p) * t - np.array((0, 0, 0.7 * math.sin(math.pi * t)))
            for i in range(6):
                rope(g, line(i / 6), line((i + 1) / 6), 0.05)
            for i, t in enumerate((0.2, 0.4, 0.6, 0.8)):
                tin(g, *line(t), i + j, 0.45 + 0.25 * (i % 2))
        log(g, rng, "log_pale", (e, -a + 2.6, -0.5), (e, -a - 0.9, 6.0), 0.24, 0.2, 6)
    k.put("Torch", -a - 4.0, a - 1.0)
    k.mark("Fire", -a - 4.0, a - 1.0, 6.6, 0, size=1)
    q.mark("CapturedZombie", 0, 0.4, 0.07, 0, kind=kind)
    k.mark("Alarm", 0, 0, 0, 0, radius=radius, wakes="CapturedZombie", sound="bell and cans")


def build(k, rise=lambda x, y: 0.0):
    """rise: how high the ground is there."""
    for i, (x, y, yaw, kind) in enumerate(layout.ALARMS):
        cage(k.of(f"Campamento alarma {i + 1:02d}").to(x, y, rise(x, y), yaw), np.random.default_rng(300 + i), kind)


def show(k):
    import gear

    gear.props(k.store)
    cage(k, np.random.default_rng(1), "chillador")
