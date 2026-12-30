"""The table of the chief: the map of the game over it, the pieces that they move on it, the cords of the routes and the lamp above. Each is a prop."""

import math

import numpy as np

import common  # noqa: F401
import kit
from timber import WORN, beam, board, log, strap  # noqa: F401
from warmap import DRAWING, PLACES, TOWN

A, B = 8.7, 6.75  # Half of the table.
MX, MY = 7.8, 5.85  # Half of the map: 4 by 3, as it is drawn.
TOP = 3.1


def on(p):
    """A point of the drawing of the map, on the table."""
    return (p[0] / DRAWING[0] * 2 - 1) * MX, (1 - p[1] / DRAWING[1] * 2) * MY


def props(store):
    if "ChiefTable" in store.props:
        return
    rng = np.random.default_rng(41)
    p = kit.prop(store, "ChiefTable")  # 17.4 x 13.5, and at its east a wing for the radio.
    g = p.ghost()
    for x in (-7.3, 0, 7.3):
        for s in (-1, 1):
            log(g, rng, "log_dark", (x, s * 5.2, 0), (x, s * 5.2, 2.7), 0.62, 0.56, 10)
            strap(g, (x, s * 5.2, 2.2), (0, 0, 1), 0.63)
        log(g, rng, "log_dark", (x, -6.3, 2.45), (x, 6.3, 2.45), 0.34, 0.34, 8)
        log(g, rng, "log", (x, -5.2, 0.75), (x, 5.2, 0.75), 0.24, 0.24, 7)
    for s in (-1, 1):
        log(g, rng, "log", (-7.3, s * 5.2, 1.0), (7.3, s * 5.2, 1.0), 0.24, 0.24, 7)
    n = 12
    for i in range(n):
        y = -B + (i + 0.5) * 2 * B / n
        board(g, rng, WORN[i % len(WORN)], (-A, y, TOP - 0.16), (A, y, TOP - 0.16), 2 * B / n - 0.05, 0.32)
    for s in (-1, 1):  # The rim.
        board(g, rng, "board_dark", (-A, s * (MY + 0.5), TOP + 0.09), (A, s * (MY + 0.5), TOP + 0.09), 0.8, 0.2)
        board(g, rng, "board_dark", (s * (MX + 0.5), -MY - 0.1, TOP + 0.09), (s * (MX + 0.5), MY + 0.1, TOP + 0.09), 0.8, 0.2)
        for t in (-1, 1):
            g.box("strap", min(s * (A + 0.04), s * (A - 1.3)), min(t * (B + 0.04), t * (B - 0.34)), TOP - 0.3, max(s * (A + 0.04), s * (A - 1.3)), max(t * (B + 0.04), t * (B - 0.34)), TOP + 0.22)
    g.mesh("pic_warmap", [(-MX, -MY, TOP + 0.02), (MX, -MY, TOP + 0.02), (MX, MY, TOP + 0.02), (-MX, MY, TOP + 0.02)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]])
    p.collide(-A, -B, 2.1, A, B, TOP + 0.05)
    for x in (-7.3, 0, 7.3):
        for s in (-1, 1):
            p.collide(x - 0.55, s * 5.2 - 0.55, 0, x + 0.55, s * 5.2 + 0.55, 2.2)
    # The wing.
    for i in range(2):
        board(g, rng, WORN[i + 1], (A + 0.6 + i * 1.12, -2.6, TOP - 0.3), (A + 0.6 + i * 1.12, 2.6, TOP - 0.3), 1.08, 0.24)
    for s in (-1, 1):
        log(g, rng, "log", (A + 1.8, s * 2.2, 0), (A + 1.8, s * 2.2, TOP - 0.42), 0.2, sides=7)
        log(g, rng, "log", (A - 1.2, s * 2.2, TOP - 0.62), (A + 2.1, s * 2.2, TOP - 0.62), 0.2, sides=7)
    for x, y in ((A + 0.7, -1.9), (A + 1.5, -2.1)):  # Two mugs and a notebook.
        g.lathe("iron_old", x, y, [(0, TOP - 0.18), (0.19, TOP - 0.18), (0.21, TOP + 0.24), (0.17, TOP + 0.24), (0.16, TOP), (0, TOP)], 10)
    g.box("hide_dark", A + 0.75, -1.45, TOP - 0.18, A + 1.65, -0.75, TOP - 0.08)
    g.box("cream", A + 0.79, -1.41, TOP - 0.08, A + 1.61, -0.79, TOP - 0.03)
    p.collide(A, -2.6, 2.4, A + 2.3, 2.6, TOP - 0.18)
    # Under it, other maps in rolls.
    for y in (-3.0, -1.0, 1.0, 3.0):
        board(g, rng, WORN[1], (-7.3, y, 1.05), (0.0, y, 1.05), 1.7, 0.16)
    for i in range(9):
        x, r = -6.2 + 0.62 * i, 0.2 + 0.05 * (i % 3)
        y = rng.uniform(-0.5, 0.5)
        g.rod(("cream", "burlap", "hide")[i % 3], (x, y - 2.2, 1.13 + r), (x + rng.uniform(-0.1, 0.1), y + 2.2, 1.13 + r), r, sides=9)
        g.rod("cloth_wine", (x, y - 0.1, 1.13 + r), (x, y + 0.1, 1.13 + r), r + 0.02, sides=9)

    # ---------------------------------------------------------------- On the map
    p = kit.prop(store, "WarPieces")  # On the same origin as the table.
    g = p.ghost()
    z = TOP + 0.02
    spots = {name: on(at) for name, at in PLACES.items()} | {"Town": on(TOWN)}

    def soldier(x, y, mat, h=0.42):
        """A turned piece: a troop."""
        g.lathe(mat, x, y, [(0, z), (0.17, z), (0.17, z + 0.07), (0.08, z + 0.13), (0.06, z + h * 0.7), (0.11, z + h * 0.8), (0.08, z + h), (0, z + h + 0.03)], 8)

    def flag(x, y, mat, h=1.0):
        g.rod("iron_old", (x, y, z), (x, y, z + h), 0.022, sides=5)
        g.rod("log_dark", (x, y, z), (x, y, z + 0.07), 0.13, sides=8)
        a, b = (x + 0.02, y, z + h), (x + 0.02, y, z + h - 0.36)
        for s in (-1, 1):  # Each of its faces.
            points = [(u, v + s * 0.008, w) for u, v, w in (a, b, (x + 0.52, y - 0.07, z + h - 0.18))]
            g.mesh(mat, points[::-s], [(0, 1, 2)], [[(0, 0), (0, 0.1), (0.15, 0.05)][::-s]])

    def cord(line, mat):
        """From nail to nail, over the map."""
        q = [on(v) for v in line]
        for x, y in q:
            g.rod("iron_old", (x, y, z), (x, y, z + 0.2), 0.03, sides=5)
            g.rod("brass_old", (x, y, z + 0.2), (x, y, z + 0.24), 0.07, sides=7)
        for (a, b), (c, d) in zip(q, q[1:]):
            g.rod(mat, (a, b, z + 0.15), (c, d, z + 0.15), 0.028, sides=5)

    # What they carved of the places.
    x, y = spots["PowerPlant"]
    for s in (-1, 1):
        g.lathe("log_pale", x + s * 0.24, y + 0.08, [(0, z), (0.21, z), (0.13, z + 0.36), (0.16, z + 0.54), (0, z + 0.54)], 10)
    x, y = spots["City"]
    for i in range(4):
        for j in range(3):
            h = (0.3, 0.62, 0.42, 0.8, 0.24)[(i * 2 + j * 3) % 5]
            g.box(("board", "board_grey", "board_dark")[(i + j) % 3], x - 0.5 + i * 0.27, y - 0.3 + j * 0.27, z, x - 0.31 + i * 0.27, y - 0.11 + j * 0.27, z + h)
    x, y = spots["Pyramid"]
    g.loft("log_pale", [[(x - 0.32, y - 0.32, z), (x + 0.32, y - 0.32, z), (x + 0.32, y + 0.32, z), (x - 0.32, y + 0.32, z)], [(x - 0.02, y - 0.02, z + 0.42), (x + 0.02, y - 0.02, z + 0.42), (x + 0.02, y + 0.02, z + 0.42), (x - 0.02, y + 0.02, z + 0.42)]])
    x, y = spots["RadioTower"]
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        g.rod("iron_old", (x + 0.17 * math.cos(a), y + 0.17 * math.sin(a), z), (x, y, z + 0.8), 0.025, sides=5)
    for name, r, h in (("Town", 0.36, 0.24), ("Coliseum", 0.3, 0.3)):  # Rings of little blocks.
        x, y = spots[name]
        for i in range(10):
            a = 2 * math.pi * i / 10
            g.to(x + r * math.cos(a), y + r * math.sin(a), z, math.degrees(a)).ghost().box("log_red" if name == "Town" else "log_pale", -0.05, -0.1, 0, 0.05, 0.1, h)
    # Theirs, in ochre, and what is against them, in wine.
    x, y = spots["Camp"]
    for a, b in ((-0.62, 0.1), (-0.5, 0.42), (-0.16, 0.5), (0.2, 0.52), (0.54, 0.38), (0.66, 0.06)):
        soldier(x + a, y + b, "cloth_ochre")
    flag(x + 0.02, y + 0.2, "cloth_ochre", 1.25)
    for name, some in (("PowerPlant", ((0.72, 0.05), (0.95, 0.3), (1.05, -0.08))), ("RadioTower", ((-0.5, 0.1), (-0.75, -0.1), (-0.72, 0.3)))):
        for a, b in some:
            soldier(spots[name][0] + a, spots[name][1] + b, "cloth_ochre")
    for name, some in (("Town", ((-0.7, 0.1), (-0.6, 0.42), (0.7, 0.15), (0.62, 0.45))), ("Airfield", ((-0.5, 0.35), (-0.15, 0.45), (0.5, 0.35))), ("City", ((-0.95, 0.2), (0.95, 0.3))), ("Bunker", ((-0.4, 0.3), (0.4, 0.3)))):
        for a, b in some:
            soldier(spots[name][0] + a, spots[name][1] + b, "cloth_wine")
    for name, m in (("Airfield", "cloth_wine"), ("Town", "cloth_wine"), ("Coliseum", "cloth_teal"), ("Junkyard", "cloth_teal"), ("Quarry", "cloth_ochre"), ("Bunker", "cloth_wine")):
        flag(spots[name][0], spots[name][1], m)
    # The routes by land: to the city, and to the junkyard by the coliseum.
    cord([(1540, 250), (1378, 330), (1312, 492), (1200, 430), (960, 385), (725, 405), (655, 500), (645, 640)], "cloth_wine")
    cord([(1345, 560), (1500, 742), (1780, 716), (1960, 700), (2035, 830), (1880, 1010), (1800, 1100)], "cloth_ochre")
    # To work with it: the rake, a ruler, the compass, and a knife through the edge of the map.
    q = g.to(-1.2, -4.9, z, 4)
    q.rod("log_pale", (-3.2, 0, 0.09), (2.9, 0, 0.09), 0.06, sides=7)
    q.box("board_dark", 2.8, -0.55, 0, 2.95, 0.55, 0.26)
    q = g.to(4.2, -5.2, z, -14)
    q.box("brass_old", -1.2, -0.13, 0, 1.2, 0.13, 0.04)
    q = g.to(6.6, -4.3, z, 35)
    for s in (-1, 1):
        q.rod("brass_old", (0, 0.6, 0.07), (s * 0.32, -0.6, 0.04), 0.035, 0.015, sides=5)
    q.rod("brass_old", (0, 0.6, 0.02), (0, 0.6, 0.14), 0.09, sides=8)
    q = g.to(-7.2, 5.25, z, 20)
    q.hexa("steel_light", [(-0.02, -0.01, 0), (0.02, -0.01, 0), (0.02, 0.01, 0), (-0.02, 0.01, 0)], [(-0.09, -0.02, 0.6), (0.17, -0.02, 0.6), (0.17, 0.02, 0.6), (-0.09, 0.02, 0.6)])
    q.box("brass_old", -0.16, -0.05, 0.6, 0.24, 0.05, 0.66)
    q.rod("hide_dark", (0.04, 0, 0.66), (0.05, 0, 1.08), 0.06, sides=7)

    # ---------------------------------------------------------------- Above
    p = kit.prop(store, "WarLamp")  # A trunk with three lamps under shades of scrap: it hangs from (0, 0, 9), its lamps end at -1.6.
    g = p.ghost()
    log(g, rng, "log_dark", (-6.0, 0, 0), (6.0, 0, 0), 0.36, 0.34, 9)
    for x in (-4.6, 4.6):
        strap(g, (x, 0, 0), (1, 0, 0), 0.4)
        g.rod("iron_old", (x, 0, 0.3), (0, 0, 6.2), 0.06, sides=5)
    g.rod("iron_old", (0, 0, 6.1), (0, 0, 9.05), 0.09, sides=6)
    for x, m in ((-4.4, "scrap_rust"), (0, "scrap_green"), (4.4, "scrap_rust")):
        g.rod("iron_old", (x, 0, -0.3), (x, 0, -0.8), 0.05, sides=5)
        out = [(0.16, -0.75), (0.3, -0.85), (1.15, -1.5), (1.15, -1.56)]
        g.lathe(m, x, 0, out[::-1], 14)
        g.lathe("scrap_pale", x, 0, [(0.1, -0.85), (0.27, -0.92), (1.12, -1.55)], 14)
        g.ball("glow_lamp", x, 0, -1.12, 0.24, 9, 6)
        p.light(x, 0, -1.7, (1, 0.76, 0.46), 0.7, 26)


def table(k):
    """The table with everything that is on it."""
    k.put("ChiefTable", 0, 0)
    k.put("WarPieces", 0, 0)
    k.put("FieldRadio", A + 1.1, 1.1, TOP - 0.18, 90)
    for x, y in ((-A + 0.55, -B + 0.6), (A - 0.55, B - 0.6)):
        k.put("Candles", x, y, TOP + 0.21, 40 * x)
    k.mark("WarTable", 0, -B, TOP, 0, wide=2 * A, long=2 * B)  # At its south edge: from there the map is read.


def show(k):
    import gear

    gear.props(k.store)
    props(k.store)
    table(k)
