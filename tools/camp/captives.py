"""Bars and cells: the tent of the prisoners. Nobody is inside: the marks say where the game puts them."""

import math

import numpy as np

import chests
import common  # noqa: F401
import layout
from timber import block, board, log



def bars(c, rng, a, b, h, gap=None, step=1.3):
    """Bars from a to b, h high. gap: how wide the way in is, in its middle."""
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
        log(g, rng, "log_dark" if i % 4 == 0 else "log_pale", (*p, 0), (*p, h), 0.42 if i % 4 == 0 else 0.26, sides=6)
    runs = [(a, mid - d * gap / 2), (mid + d * gap / 2, b)] if gap else [(a, b)]
    for z in (0.5, h / 2, h - 0.45):
        for p, q in runs if z < h - 1 else [(a, b)]:
            log(g, rng, "log_pale", (*p, z), (*q, z), 0.24, sides=6)
    if gap:
        for s in (-1, 1):
            p = mid + d * s * gap / 2
            log(g, rng, "log_dark", (*p, 0), (*p, h), 0.34, sides=7)
    for p, q in runs:
        block(c, (*p, h / 2), (*q, h / 2), 0.5, h, (0, 0, 1))


def leaf(k, rng, w, h):
    """The gate of a cell, from its hinge along x."""
    g = k.ghost()
    n = max(3, round(w / 1.1))
    for i in range(n):
        x = 0.25 + (w - 0.5) * i / (n - 1)
        log(g, rng, "log_pale", (x, 0, 0.4), (x, 0, h), 0.22, sides=6)
    for z in (1.0, h / 2, h - 0.6):
        g.box("strap", 0, -0.32, z - 0.2, w, -0.12, z + 0.2)
    g.box("iron_old", w - 1.0, -0.5, h * 0.45, w, -0.1, h * 0.45 + 1.1, 0.05)
    k.collide(0, -0.3, 0.2, w, 0.3, h)


def cells(k, rng, x0, x1, ys, h, open_):
    """Cells at both sides of a passage: fronts at x0, backs at x1. open_: which gates stay open. Gives (side, number, middle)."""
    out = []
    w = 3.8
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(ys, ys[1:])):
            p, q = ((s * x0, a), (s * x0, b))
            bars(k, rng, p, q, h, gap=w)
            mid = (a + b) / 2
            opened = (s, i) in open_
            leaf(k.to(s * x0 - s * (0.35 if opened else 0), mid - w / 2, 0, -90 + 4 * s if opened else 90), rng, w - 0.15, h - 0.9)
            k.mark("CellDoor", s * x0, mid, 0, 90, open=opened)
            out.append((s, i, (s * (x0 + x1) / 2, mid)))
        for y in ys:
            bars(k, rng, (s * x0, y), (s * x1, y), h)
        bars(k, rng, (s * x1, ys[0]), (s * x1, ys[-1]), h)
        g = k.ghost()
        for y in np.arange(ys[0], ys[-1] + 0.1, 1.72):  # Its roof.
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


def show(k):
    import gear
    import tents

    gear.props(k.store)
    chests.props(k.store)
    tents.tent(k, np.random.default_rng(5), **layout.PRISON)
