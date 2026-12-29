"""Bars, cells and cages: the tent of the prisoners and that of the zombies that they caught. Nobody is inside: the marks say where the game puts them."""

import math

import numpy as np

import chests
import common  # noqa: F401
import layout
import response
from timber import WORN, block, board, log



def bars(c, rng, a, b, h, gap=None, step=1.3, iron=False):
    """Bars from a to b, h high. gap: how wide the way in is, in its middle. iron: of steel, for what bites."""
    g = c.ghost()
    a, b = np.array(a, float), np.array(b, float)
    long = np.linalg.norm(b - a)
    d = (b - a) / long
    mid = a + d * long / 2
    n = round(long / step)
    for i in range(n + 1):
        s = long * i / n
        if gap and abs(s - long / 2) < gap / 2 - 0.02:
            continue
        p = a + d * s
        if iron and i % 4:
            g.rod("iron_old", (*p, 0), (*p, h), 0.15, sides=6)
        else:
            log(g, rng, "log_dark" if i % 4 == 0 else "log_pale", (*p, 0), (*p, h), 0.42 if i % 4 == 0 else 0.26, sides=6)
    runs = [(a, mid - d * gap / 2), (mid + d * gap / 2, b)] if gap else [(a, b)]
    for z in (0.5, h / 2, h - 0.45):
        for p, q in runs if z < h - 1 else [(a, b)]:
            if iron:
                g.beam("strap", (*p, z), (*q, z), 0.24, 0.42)
            else:
                log(g, rng, "log_pale", (*p, z), (*q, z), 0.24, sides=6)
    if gap:
        for s in (-1, 1):
            p = mid + d * s * gap / 2
            log(g, rng, "log_dark", (*p, 0), (*p, h), 0.34, sides=7)
    for p, q in runs:
        block(c, (*p, h / 2), (*q, h / 2), 0.5, h, (0, 0, 1))


def leaf(k, rng, w, h, iron=False):
    """The gate of a cell, from its hinge along x."""
    g = k.ghost()
    n = max(3, round(w / 1.1))
    for i in range(n):
        x = 0.25 + (w - 0.5) * i / (n - 1)
        if iron:
            g.rod("iron_old", (x, 0, 0.4), (x, 0, h), 0.14, sides=6)
        else:
            log(g, rng, "log_pale", (x, 0, 0.4), (x, 0, h), 0.22, sides=6)
    for z in (1.0, h / 2, h - 0.6):
        g.box("strap", 0, -0.32, z - 0.2, w, -0.12, z + 0.2)
    g.box("iron_old", w - 1.0, -0.5, h * 0.45, w, -0.1, h * 0.45 + 1.1, 0.05)
    k.collide(0, -0.3, 0.2, w, 0.3, h)


def cells(k, rng, x0, x1, ys, h, open_, iron=False):
    """Cells at both sides of a passage: fronts at x0, backs at x1. open_: which gates stay open. Gives (side, number, middle)."""
    out = []
    w = 3.8
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(ys, ys[1:])):
            p, q = ((s * x0, a), (s * x0, b))
            bars(k, rng, p, q, h, gap=w, iron=iron)
            mid = (a + b) / 2
            opened = (s, i) in open_
            leaf(k.to(s * x0 - s * (0.35 if opened else 0), mid - w / 2, 0, -90 + 4 * s if opened else 90), rng, w - 0.15, h - 0.9, iron)
            k.mark("CellDoor", s * x0, mid, 0, 90, open=opened)
            out.append((s, i, (s * (x0 + x1) / 2, mid)))
        for y in ys:
            bars(k, rng, (s * x0, y), (s * x1, y), h, iron=iron)
        bars(k, rng, (s * x1, ys[0]), (s * x1, ys[-1]), h, iron=iron)
        g = k.ghost()
        for y in np.arange(ys[0], ys[-1] + 0.1, 1.72):  # Its roof.
            if iron:
                g.rod("iron_old", (s * x0, y, h - 0.1), (s * x1, y, h - 0.1), 0.14, sides=6)
            else:
                log(g, rng, "log_pale", (s * x0, y, h - 0.05), (s * x1, y, h - 0.05), 0.2, sides=6)
        k.collide(min(s * x0, s * x1), ys[0], h - 0.1, max(s * x0, s * x1), ys[-1], h + 0.2)
    return out


def prison(k, rng, x, y):
    """Six cells. By the door, the table of the one who guards and what was taken from the prisoners."""
    ys = np.linspace(-y + 12.6, y - 0.6, 4)
    for s, i, (u, v) in cells(k, rng, 3.9, x - 0.5, ys, 7.0, {(1, 0), (-1, 2)}):
        k.put("Bedroll" if (s + i) % 2 else "Hay", u + s * 2.0, v, 0, 0 if (s + i) % 2 else 90)
        if (s, i) != (1, 0):
            k.mark("Prisoner", u, v, 0, 90 * s)
        k.put("Stool", u - s * 1.6, v + 3.4, 0, 30 * i)
    k.put("PlankTable", -x + 2.2, -y + 5.6, 0, 90)
    k.put("Candles", -x + 2.2, -y + 7.6, 3.08)
    k.put("Cans", -x + 2.0, -y + 4.2, 3.08, 50)
    k.put("Stool", -x + 5.4, -y + 5.6, 0, 0)
    g = k.ghost()
    board(g, rng, "board_grey", (-x + 0.35, -y + 3.2, 5.8), (-x + 0.35, -y + 8.0, 5.8), 1.5, 0.22, (1, 0, 0))  # The keys, and the irons.
    for i in range(6):
        v = -y + 3.7 + i * 0.76
        g.rod("iron_old", (-x + 0.35, v, 6.1), (-x + 0.75, v, 6.1), 0.06, sides=5)
        g.box("brass_old", -x + 0.6, v - 0.09, 5.2 + 0.1 * (i % 3), -x + 0.72, v + 0.09, 6.12)
    log(g, rng, "log_pale", (-x + 0.3, -y + 5.6, 0), (-x + 0.3, -y + 5.6, 6.4), 0.2, sides=6)
    k.put("WoodShelf1", x - 0.2, -y + 4.6, 0, -90)
    k.mark("Container", x - 0.2, -y + 4.6, 0, -90, prop="WoodShelf")
    chests.put(k, "Plank", 7.2, -y + 1.6, 0, 180)
    for u, n in ((-7.4, "Backpack0"), (-5.2, "Duffel")):
        k.put(n, u, -y + 1.3, 0, 10)
    k.mark("Guard", 0, -y + 6, 0, 180)


KINDS = ("comun", "corredor", "chillador", None, "escupidor", "semi")


def pens(k, rng, x, y):
    """Six cages of steel on plates. One was not strong enough."""
    ys = np.linspace(-y + 12.4, y - 0.8, 4)
    h = 8.3
    g = k.ghost()
    for s in (-1, 1):
        a, b = sorted((s * 4.4, s * (x - 0.6)))
        for i, (u, v) in enumerate(zip(ys, ys[1:])):
            g.box(("scrap_rust", "scrap_pale", "scrap_green")[(i + (s > 0)) % 3], a - 0.2, u + 0.05, 0, b + 0.2, v - 0.05, 0.14 + 0.02 * i)
    for n, (s, i, (u, v)) in enumerate(cells(k, rng, 4.4, x - 0.6, ys, h, {(1, 0)}, iron=True)):
        kind = KINDS[n]
        if kind:
            k.mark("CapturedZombie", u, v, 0.18, -90 * s, kind=kind)
            for z in range(9):  # A chain from the roof to a plate: straight.
                w = (0.22, 0.09) if z % 2 else (0.09, 0.22)
                g.box("iron_old", u + s * 2.8 - w[0], v + 3.6 - w[1], 0.35 + z * 0.86, u + s * 2.8 + w[0], v + 3.6 + w[1], 1.3 + z * 0.86, 0.04)
            g.box("strap", u + s * 2.8 - 0.6, v + 3.0, 0.12, u + s * 2.8 + 0.6, v + 4.2, 0.4, 0.05)
        else:  # The one that got out: its bars, bent, and the boards that shut it now.
            for j in range(4):
                p = (s * 4.4 - s * 0.2, v - 1.6 + j * 1.0, 0.1)
                q = (s * 4.4 - s * (1.1 + 0.3 * (j % 2)), v - 2.2 + j * 1.4, 2.6 + 0.4 * j)
                g.rod("iron_old", p, q, 0.15, sides=6)
        k.put("Hay", u + s * 2.6, v - 3.6, 0.14, 0)
        for j in range(3):  # Boards that they nailed over the bars, for them not to see.
            if (n + j) % 2:
                w = 1.5 + j * 2.1
                board(g, rng, WORN[(n + j) % 5], (s * 4.0, v - 5.6, w), (s * 4.0, v - 2.3, w + 0.2), 1.1, 0.2, (1, 0, 0))
    o = k.to(0, -y - 2.6, -0.0)  # A gate of steel before the canvas, and plates against it.
    og = o.ghost()
    for s in (-1, 1):
        log(og, rng, "log_dark", (s * 5.4, 0, -0.5), (s * 5.4, 0, 11.4), 0.7, 0.6, 9, tip=1.0)
        block(o, (s * 5.4, 0, 0), (s * 5.4, 0, 11), 1.2)
        leaf(o.to(s * 4.7, 0, 0.1, -90 - 12 * s), rng, 4.6, 8.4, True)
        for i, m in enumerate(("scrap_rust", "scrap_pale") if s > 0 else ("scrap_green", "scrap_rust")):
            u, h = s * (8.3 + i * 4.3), 7.2 - i * 0.9
            a, b = u - 2.05, u + 2.05
            og.hexa(m, [(a, 0.6, 0), (b, 0.6, 0), (b, 0.75, 0), (a, 0.75, 0)], [(a, 1.35, h), (b, 1.35, h), (b, 1.5, h), (a, 1.5, h)])
        o.collide(min(s * 6.2, s * 14.6), 0.6, 0, max(s * 6.2, s * 14.6), 1.6, 6.5)
    log(og, rng, "log", (-6.6, 0, 9.6), (6.6, 0, 9.6), 0.45, 0.42, 8)
    f = -y + 5.4
    k.put("PlankTable", -x + 2.4, f, 0, 90)  # Where they are studied.
    k.put("Pills", -x + 2.4, f + 1.8, 3.08, 90)
    k.put("MapSheet", -x + 2.6, f - 1.2, 3.1, 90)
    k.put("Candles", -x + 1.8, f - 3.0, 3.08)
    k.put("Stool", -x + 5.8, f, 0, 0)
    k.put("WoodShelf1", x - 0.2, f - 0.6, 0, -90)
    k.mark("Container", x - 0.2, f - 0.6, 0, -90, prop="WoodShelf")
    chests.put(k, "Long", 8.6, -y + 1.6, 0, 180, level="Rare")
    response.loot(k, "MilitaryCrate", -7.7, -y + 2.0, 0, 2)
    for i in range(4):  # Poles with a fork, to keep them far.
        u = 5.6 + i * 0.55
        log(g, rng, "log_pale", (u, f + 5.9, 0), (u + 0.1, f + 6.65, 7.6), 0.11, sides=6)
        for t in (-0.3, 0.3):
            g.rod("iron_old", (u + 0.1, f + 6.64, 7.4), (u + 0.1 + t, f + 6.8, 8.6), 0.06, 0.02, 5)
    k.mark("Guard", 0, -y + 6, 0, 180)


def show(k):
    import gear
    import tents

    gear.props(k.store)
    chests.props(k.store)
    tents.tent(k, np.random.default_rng(5), **layout.PRISON)
    tents.tent(k.to(50, 0), np.random.default_rng(6), **layout.PENS)
