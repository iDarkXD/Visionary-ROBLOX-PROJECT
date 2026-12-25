"""The water of reactor 1, to be read at a glance: the pool of its tower, the intake, Pump House 1, the turbines, and back to the
tower. Blue rings: cold. Red rings: hot. In the axes of the plant."""

import math

import numpy as np

import base  # noqa: F401
import houses
import kit
import mainbuilding
import parts
import plan
import shapes
import towers
from land import SLAB

UP = 0.06
PX, PY, W, D = plan.PUMPS1
HIGH = 22.0  # Of the pipes over the road: a truck goes by under them.
COLD, HOT = 256.0, 263.0  # The x of both along the road.
WALL = plan.BUILDINGS["main"][2] - mainbuilding.A - mainbuilding.T  # The west face of the main building.
IN, BACK = (plan.BUILDINGS["main"][3] + plan.COOLING[k] for k in ("cold", "hot"))
F3 = mainbuilding.level(3)
R = 1.7


def ring(g, a, b, at, mat, r=R):
    """A band of colour around a pipe that goes from a to b, at a part of it."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    p = a + (b - a) * at
    g.rod(mat, tuple(p - d * 0.9), tuple(p + d * 0.9), r + 0.09, sides=18)
    g.rod("steel_dark", tuple(p + d * 1.6), tuple(p + d * 2.1), r + 0.4, sides=18)  # And a joint next to it.


def line(k, path, mat, band, r=R, every=22):
    """A pipe with its bands and what stops a shot."""
    g = k.ghost()
    g.pipe(mat, path, r, 18)
    for a, b in zip(path, path[1:]):
        a, b = np.array(a, float), np.array(b, float)
        long = np.linalg.norm(b - a)
        n = int(long // every) + 1 if long > 9 else 0
        for i in range(n):
            ring(g, a, b, (i + 0.5) / n, band, r)
        lo, hi = np.minimum(a, b) - r * 0.9, np.maximum(a, b) + r * 0.9
        if sum(abs(a - b) > 0.1) == 1:
            k.collide(*lo, *hi)


def label(k, words, x, y, z, yaw, band, r=R, w=20):
    """On the side of a pipe. (x, y) is its axis."""
    q = k.to(x, y, z, yaw)
    q.ghost().box("steel_dark", -w / 2, -r - 0.16, -1.2, w / 2, -r + 0.5, 1.2)
    parts.sign(q, words, 0, -r - 0.16, 0, w, 2.2, 0, band)


def trestle(k, a, b, top, w=1.0):
    """Two legs with a beam, that hold what goes over it. a, b: where the legs are."""
    g = k.ghost()
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    for p in (a, b):
        k.block("coping", *p, -0.4, 2.6, 2.6, 1.3, 0.12)
        g.beam("steel_grey", (*p, 0.9), (*p, top - 0.5), w)
        k.collide(p[0] - 0.6, p[1] - 0.6, 0, p[0] + 0.6, p[1] + 0.6, top)
    g.beam("steel_grey", (*(a - d * 0.8), top - 0.6), (*(b + d * 0.8), top - 0.6), 1.0, 1.2)
    for p, q in ((a, b), (b, a)):
        g.beam("steel_grey", (*p, 1.5), (*q, top - 1.4), 0.3)


def outside(k):
    g = k.ghost()
    tx, ty = plan.BUILDINGS["tower1"][2:4]
    # ---- The intake, at the edge of the pool, with its screen.
    r = towers.radius(towers.FOOT) + 8.4
    edge = [(x, ty - math.sqrt(r * r - (x - tx) ** 2)) for x in np.linspace(194, 216, 7)]
    out = [(194, 353), (216, 353), *edge[::-1]]
    k.prism("smooth", out, "z", -1, 5.4)
    g.prism("grate", [(196, 355), (214, 355), *[(min(max(x, 196), 214), y - 2) for x, y in edge[::-1]]], "z", 5.4, 5.55)
    for i, (a, b) in enumerate(zip(edge, edge[1:])):  # Bars, on the side of the water.
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        q = k.to(*m, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))).ghost()
        for u in (-1, 0, 1):
            q.box("rust", u * 1.2 - 0.12, 1.2, 0.4, u * 1.2 + 0.12, 1.6, 5.6)
    parts.rail(k, [(194.3, 361), (194.3, 353.3), (215.7, 353.3), (215.7, 374)], 5.4, 3.6, "steel_yellow")
    parts.ladder(k, 212.6, 352.6, 0, 5.4, 0)
    parts.sign(k, "INTAKE 1", 201.6, 353, 3.2, 11, 2.2, 0, "steel_navy")
    k.mark("Water", 205, 353, 0, 0, kind="cooling")
    top = PY + D / 2
    for x in (200, 210):
        line(k, [(x, 354, 3.4), (x, top - 1.2, 3.4)], "pipe_white", "plastic_blue", 1.5, 14)
        for y in (320, 334, 347):
            k.box("coping", x - 1.8, y - 0.9, -0.4, x + 1.8, y + 0.9, 2.2, 0.08)
    # ---- Cold: from the pumps, along the road, over it, and into the main building. Hot: the way back.
    e = PX + W / 2
    turn = WALL - 6
    line(k, [(e - 1, PY - 8, 13.3), (COLD, PY - 8, 13.3), (COLD, PY - 8, HIGH), (COLD, IN, HIGH), (turn, IN, HIGH), (turn, IN, F3 + 5), (WALL + 1.6, IN, F3 + 5)], "pipe_white", "plastic_blue")
    a = math.atan2(392 - ty, HOT - tx)
    u = np.array([math.cos(a), math.sin(a)])
    inner = np.array([tx, ty]) + u * (towers.radius(33) - 3)
    line(k, [(WALL + 1.6, BACK, F3 + 5), (turn, BACK, F3 + 5), (turn, BACK, HIGH), (HOT, BACK, HIGH), (HOT, 392, HIGH), (HOT, 392, 33), (*inner, 33)], "pipe_white", "plastic_red")
    g.rod("steel_dark", tuple([*(inner + u * 1.6), 33]), tuple([*(inner + u * 4.6), 33]), R + 0.7, sides=18)  # Where it goes through the shell.
    for y in (IN, BACK):
        g.box("steel_dark", WALL - 0.3, y - 2.6, F3 + 2.4, WALL, y + 2.6, F3 + 7.6)
    for y in (206, 236, 262, 296, 326, 356, 385):
        trestle(k, (COLD - 4.6 if y < 290 else HOT - 3.6, y), (HOT + 3.8, y), HIGH - R)
    for x in (270.5, 309, 333):
        trestle(k, (x, IN - 3.6), (x, BACK + 3.6), HIGH - R)
    label(k, "COLD WATER TO TURBINES  >", 290, IN, HIGH, 0, "steel_navy", w=26)
    label(k, "HOT WATER TO TOWER 1  >", 290, BACK, HIGH, 180, "steel_red", w=26)
    for y in (246, 340):
        label(k, "HOT WATER TO TOWER 1  >", HOT, y, HIGH, 90, "steel_red", w=24)
    label(k, "COLD WATER TO TURBINES  >", COLD, 222, HIGH, -90, "steel_navy", w=26)
    # What reactor 1 takes for itself, and gives back.
    east = plan.BUILDINGS["reactor1"][2] + 85
    line(k, [(COLD, 191, HIGH), (east - 0.5, 191, HIGH)], "pipe_white", "plastic_blue", 0.9, 12)
    line(k, [(east - 0.5, 196, HIGH + 5), (HOT, 196, HIGH + 5), (HOT, 196, HIGH)], "pipe_white", "plastic_red", 0.9, 12)
    for y, z in ((191, HIGH), (196, HIGH + 5)):
        g.box("steel_dark", east, y - 1.5, z - 1.5, east + 0.8, y + 1.5, z + 1.5)
    # ---- What the tower loses as steam comes from the tanks: over the road, and it falls in the pool.
    b = 2 * math.pi / 44  # Between two feet of its legs.
    px, py = tx + 126 * math.cos(b), ty + 126 * math.sin(b)
    line(k, [(400, 628, 3), (318, 628, 3), (318, py, 3), (318, py, 20), (270, py, 20), (270, py, 7.4), (px, py, 7.4), (px, py, 2.6)], "pipe_white", "plastic_blue", 1.1, 26)
    for y in np.arange(py + 14, 622, 24):
        k.box("coping", 316.4, y - 0.8, -0.4, 319.6, y + 0.8, 1.95, 0.08)
    for x in np.arange(334, 398, 21):
        k.box("coping", x - 0.8, 626.4, -0.4, x + 0.8, 629.6, 1.95, 0.08)
    for x in (308, 272.4):
        trestle(k, (x, py - 2.6), (x, py + 2.6), 20 - 1.1, 0.7)
    label(k, "WATER FROM TANKS  >", 290, py, 20, 180, "steel_navy", 1.1, 20)


def inside(k):
    """Three pumps between the pipe that comes from the pool and the one that goes to the turbines."""
    f = houses.house(k, PX, PY, W, D, 19, {
        "e": [(8, 12, 0, 13, "up")], "s": [(-16, 6, 0, 9.4, "door"), *[(x, 9, 8, 5, "win") for x in (2, 17)]],
        "w": [(8, 9, 8, 5, "win")], "n": [(22, 9, 8, 5, "win"), (-24, 6, 8, 5, "win")]},
        "two_tone", "clad", {"e": "PUMP HOUSE 1", "s": "PUMP HOUSE 1"}, ((0.2, 0.3),))
    g = f.ghost()
    houses.floor(f, "epoxy", -W / 2 + 0.7, -D / 2 + 0.7, W / 2 - 0.7, D / 2 - 0.7, None, 18.8, (3, 2), 0.3, 61)
    z = 3.1
    g.pipe("pipe_white", [(-20, 15.6, z), (14, 15.6, z)], 1.3, 16)  # What the three drink from.
    for x in (-15, -5):
        g.rod("pipe_white", (x, D / 2 - 0.4, z), (x, 15.6, z), 1.5, sides=16)
        g.box("steel_dark", x - 2.1, D / 2 - 1.1, z - 2.1, x + 2.1, D / 2 - 0.8, z + 2.1)
    f.collide(-21, 14.2, 1.7, 15, 17.2, 4.5)
    for i, x in enumerate((-18, -4, 10)):
        f.put("FeedPump", x, 4, UP, 90)
        f.mark("Machine", x, 4, UP, 90, kind="pump")
        g.rod("pipe_white", (x, 9.6, z), (x, 15.6, z), 0.95, sides=14)
        g.rod("plastic_blue", (x, 11.6, z), (x, 12.6, z), 1.05, sides=14)
        g.pipe("pipe_white", [(x, 7.1, 7.4), (x, 7.1, 13), (x, -8, 13)], 0.85, 12)
        g.rod("steel_red", (x, 2, 13.7), (x, 2, 15.2), 0.14, sides=6)
        shapes.spokes(g, "steel_red", x, 2, 15.13, 1.1)
        g.lathe("steel_red", x, 2, [(1.1, 15.0), (1.3, 15.15), (1.1, 15.3), (0.9, 15.15), (1.1, 15.0)], 18)
    g.pipe("pipe_white", [(-20, -8, 13), (W / 2 + 0.6, -8, 13)], R, 18)
    for x in (-11, 3, 20):
        ring(g, (x - 3, -8, 13), (x + 3, -8, 13), 0.5, "plastic_blue")
        g.box("steel_dark", x + 4 - 0.2, -8.2, 13, x + 4 + 0.2, -7.8, 18.9)
    g.box("steel_dark", W / 2 - 1.1, -10.6, 10.4, W / 2 - 0.8, -5.4, 15.6)
    for i, name in enumerate(("PanelMimic", "PanelDials", "PanelSwitches")):
        f.put(name, -W / 2 + 0.76, -13 + i * 6.02, UP, 90)
    f.put("Lever", -10.6, -D / 2 + 1.6, UP, 180)
    f.mark("Lever", -10.6, -D / 2 + 1.6, UP, 180, does="pump house 1")
    houses.floors.loot(f, "SupplyRack", 24, -D / 2 + 0.9, 180)
    houses.floors.loot(f, "ToolCart", 10, -D / 2 + 2.4, 180)
    for i in range(3):
        f.put("Barrel", 27, 17 - i * 2.8, UP)
    f.put("Extinguisher", W / 2 - 0.84, 0.4, 3.4, -90)
    houses.worn(f, 62, -24, -16, 26, 0, 5, 5)


def build(k):
    outside(k.of("Agua del reactor 1").to(0, 0, SLAB))
    inside(k.of("Casa de bombas 1"))
