"""What the mercenaries made with wood or brought from somewhere: furniture, lamps, sacks, casks and the fires. Each is a prop."""

import math

import numpy as np

import common  # noqa: F401
import furniture
import kit
import shapes
from timber import BARK, WORN, beam, board, cloth, log, strap, tilt


def props(store):
    if "Stool" in store.props:
        return
    rng = np.random.default_rng(77)

    def new(name):
        p = kit.prop(store, name)
        return p, p.ghost()

    # ---------------------------------------------------------------- To sit, to sleep and to eat
    p, g = new("Stool")  # A slice of a trunk.
    log(g, rng, "log_dark", (0, 0, 0), (0, 0, 1.9), 0.95, 0.88, 10)
    p.collide(-0.7, -0.7, 0, 0.7, 0.7, 1.9)
    p, g = new("Blanket")  # Rolled, 2.6 long.
    g.rod("cloth_grey", (-1.3, 0, 0.42), (1.3, 0, 0.42), 0.42, sides=12)
    for x in (-0.7, 0.7):
        g.rod("hide_dark", (x - 0.08, 0, 0.42), (x + 0.08, 0, 0.42), 0.45, sides=12)
    for i, (sheet, over) in enumerate((("cloth_grey", "fur"), ("burlap", "tent_olive"), ("cloth_teal", "fur_dark"))):
        p, g = new(f"Bunk{i}")  # A bed of trunks: 3.8 x 8, its head at +y.
        for x in (-1.75, 1.75):
            log(g, rng, "log_pale", (x, -4.1, 1.25), (x, 4.1, 1.25), 0.24, sides=7)
            for y in (-3.8, 3.8):
                log(g, rng, "log", (x, y, 0), (x, y, 2.6 if y > 0 else 2.0), 0.3, sides=7)
        for y, z in ((-3.8, 1.75), (3.8, 1.75), (3.8, 2.35)):
            log(g, rng, "log_pale", (-1.9, y, z), (1.9, y, z), 0.18, sides=6)
        for j in range(7):
            y = -3.4 + j * 1.13
            board(g, rng, "board", (-1.75, y, 1.4), (1.75, y, 1.4), 0.8, 0.14)
        g.box("burlap", -1.55, -3.7, 1.46, 1.55, 3.6, 1.98, 0.2)
        g.box(sheet, -1.15, 2.2, 1.95, 1.15, 3.4, 2.4, 0.2)
        n, grid = 7, []
        for a in range(n):
            t = a / (n - 1) * 2 - 1
            drop = max(0, abs(t) - 0.78) / 0.22
            grid.append([(t * 1.72 - (t * 0.06 if drop else 0), -3.75 + 5.6 * b / 6, 2.1 - drop * 0.75 + 0.07 * math.sin(a * 2 + b * 1.7 + i)) for b in range(7)])
        cloth(g, over, grid, 0.1)
        p.collide(-1.9, -4, 0, 1.9, 4, 2.0)
    p, g = new("Bedroll")  # On the ground: 3 x 7.4.
    g.box("straw", -1.6, -3.8, 0, 1.6, 3.8, 0.22, 0.08)
    g.box("tent_olive", -1.45, -3.7, 0.2, 1.45, 3.7, 0.5, 0.14)
    g.box("fur", -1.5, -3.4, 0.45, 1.5, 0.9, 0.66, 0.1)
    g.box("cloth_grey", -0.95, 2.5, 0.48, 0.95, 3.5, 0.9, 0.16)
    p, g = new("PlankTable")  # 8 x 3.4.
    for i in range(3):
        board(g, rng, WORN[i], (-4, -1.13 + i * 1.13, 2.95), (4 + rng.uniform(-0.2, 0.2), -1.13 + i * 1.13, 2.95), 1.08, 0.24)
    for x in (-3, 3):
        board(g, rng, "board_dark", (x, -1.55, 2.68), (x, 1.55, 2.68), 0.5, 0.3)
        for s in (-1, 1):
            log(g, rng, "log_pale", (x, s * 1.6, 0), (x, -s * 0.9, 2.6), 0.22, sides=6)
    log(g, rng, "log_pale", (-3, 0.0, 1.45), (3, 0.0, 1.45), 0.16, sides=6)
    p.collide(-4, -1.6, 0, 4, 1.6, 3.05)
    p, g = new("LogBench")  # Half a trunk on two feet: 7 long.
    board(g, rng, "board", (-3.5, 0, 1.55), (3.5, 0, 1.55), 1.35, 0.4)
    for x in (-2.6, 2.6):
        for s in (-1, 1):
            log(g, rng, "log_pale", (x, s * 0.62, 0), (x, s * 0.3, 1.4), 0.17, sides=6)
    p.collide(-3.5, -0.65, 0, 3.5, 0.65, 1.75)
    p, g = new("Trunk")  # To sit on around the fire: 9 long.
    log(g, rng, "log_dark", (-4.5, 0, 0.95), (4.5, 0, 0.92), 1.02, 0.95, 11)
    for x in (-3, 3):
        for s in (-1, 1):
            g.hexa("log_burnt", [(x - 0.4, s * 0.7 - 0.25, 0), (x + 0.4, s * 0.7 - 0.25, 0), (x + 0.4, s * 0.7 + 0.45 * s + 0.25, 0), (x - 0.4, s * 0.7 + 0.45 * s + 0.25, 0)] if s > 0 else [(x - 0.4, -1.4, 0), (x + 0.4, -1.4, 0), (x + 0.4, -0.45, 0), (x - 0.4, -0.45, 0)],
                   [(x - 0.3, s * 0.75 - 0.2, 0.42), (x + 0.3, s * 0.75 - 0.2, 0.42), (x + 0.3, s * 0.75 + 0.2, 0.42), (x - 0.3, s * 0.75 + 0.2, 0.42)])
    p.collide(-4.5, -0.9, 0, 4.5, 0.9, 1.85)
    # ---------------------------------------------------------------- To keep things
    for v in range(2):
        p, g = new(f"WoodShelf{v}")  # 7 x 2, its back at y = 0: with what each one has.
        for x in (-3.4, 0, 3.4):
            for y in (-1.8, -0.2):
                log(g, rng, "log_pale", (x, y, 0), (x, y, 7.4), 0.17, sides=6)
        levels = (0.6, 2.8, 5.0, 7.0)
        for z in levels:
            for y in (-1.5, -0.95, -0.4):
                board(g, rng, WORN[rng.integers(5)], (-3.7, y, z), (3.7, y, z), 0.52, 0.16)
        log(g, rng, "log_pale", (-3.4, 0.0, 0.8), (3.4, 0.0, 6.8), 0.11, sides=5)
        for i, z in enumerate(levels[:3]):
            x = -3.0
            while x < 2.7:
                what = rng.integers(6)
                w = (1.1, 0.5, 0.9, 0.55, 1.3, 0.7)[what]
                c, t = x + w / 2, z + 0.08
                if what == 0:
                    g.box("ammo" if v else "board", c - 0.5, -1.5, t, c + 0.5, -0.4, t + 0.8, 0.05)
                elif what == 1:
                    for y in (-1.4, -0.85, -0.35):
                        g.rod(("steel_red", "steel_light", "brass_old")[rng.integers(3)], (c, y, t), (c, y, t + 0.62), 0.22, sides=8)
                elif what == 2:
                    g.lathe("burlap", c, -0.95, [(0, 0), (0.4, 0.0), (0.48, 0.35), (0.38, 0.8), (0.12, 1.0), (0.2, 1.15), (0, 1.15)] and [(0.0, t), (0.4, t), (0.48, t + 0.35), (0.38, t + 0.8), (0.12, t + 1.0), (0.2, t + 1.15), (0, t + 1.12)], 9)
                elif what == 3:
                    g.rod("clay", (c, -1.0, t), (c, -1.0, t + 0.95), 0.26, 0.2, 9)
                elif what == 4:
                    g.box("card" if v else "canvas_grey", c - 0.6, -1.55, t, c + 0.6, -0.35, t + 0.95, 0.06)
                else:
                    g.rod("steel_olive", (c, -1.0, t), (c, -1.0, t + 1.05), 0.3, sides=9)
                x += w + rng.uniform(0.08, 0.5)
        p.collide(-3.7, -1.9, 0, 3.7, 0, 7.4)
    p, g = new("Cask")  # A barrel of staves.
    prof = [(0, 0.12), (0.98, 0.12), (1.0, 0), (1.08, 0), (1.3, 0.95), (1.36, 1.6), (1.3, 2.25), (1.08, 3.2), (1.0, 3.2), (0.98, 3.05), (0, 3.05)]
    m = 14
    for i in range(m):
        a0, a1 = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m
        pts = [(math.cos(a) * r, math.sin(a) * r, z) for r, z in prof[3:8] for a in (a0, a1)]
        s = mats_scale("board")
        u = lambda z, e: (z + i * 1.9, (0.035 + 0.2 * (i % 5) + 0.06 * e) * s)
        g.mesh(("board", "board_dark", "board")[i % 3], pts, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(4)], [[u(prof[3 + j][1], 0), u(prof[3 + j][1], 1), u(prof[4 + j][1], 1), u(prof[4 + j][1], 0)] for j in range(4)])
    g.lathe("board_dark", 0, 0, [(0, 3.05), (0.98, 3.05), (1.0, 3.2), (1.08, 3.2)][::-1], m)
    for z, r in ((0.3, 1.17), (0.95, 1.33), (2.25, 1.33), (2.9, 1.17)):
        g.lathe("strap", 0, 0, [(r - 0.05, z - 0.13), (r + 0.02, z - 0.13), (r + 0.02, z + 0.13), (r - 0.05, z + 0.13)], m)
    p.collide(-1.05, -1.05, 0, 1.05, 1.05, 3.2)
    p, g = new("Sack")
    g.lathe("burlap", 0, 0, [(0, 0), (0.8, 0), (1.0, 0.4), (0.95, 1.1), (0.7, 1.7), (0.24, 1.98), (0.2, 2.1), (0.42, 2.4), (0, 2.34)], 11)
    p.collide(-0.7, -0.7, 0, 0.7, 0.7, 2.0)
    p, g = new("SackPile")  # Lying ones: 5 x 3.
    for x, y, z, a in ((-1.3, 0, 0, 4), (1.3, 0.1, 0, -6), (0, 0.05, 0.92, 3)):
        q = g.to(x, y, z, a)
        q.loft("burlap", [[(-1.15, -1.1, 0), (1.15, -1.1, 0), (1.15, 1.1, 0), (-1.15, 1.1, 0)], [(-1.3, -1.3, 0.45), (1.3, -1.3, 0.45), (1.3, 1.3, 0.45), (-1.3, 1.3, 0.45)], [(-0.95, -0.95, 0.95), (0.95, -0.95, 0.95), (0.95, 0.95, 0.95), (-0.95, 0.95, 0.95)]])
    p.collide(-2.5, -1.2, 0, 2.5, 1.2, 1.8)
    p, g = new("Basket")
    g.lathe("rope", 0, 0, [(0, 0), (0.75, 0), (1.05, 1.3), (1.12, 1.35), (0.98, 1.35), (0.72, 0.9), (0, 0.9)], 12)
    for i in range(9):
        a, r = i * 2.4, 0.2 + 0.055 * i
        g.ball(("tomato", "melon", "leafy_dark")[i % 3], math.cos(a) * r, math.sin(a) * r, 1.05, 0.27, 7, 4)
    # ---------------------------------------------------------------- Light and fire
    p, g = new("Lantern")  # It hangs from the point (0, 0, 2.2).
    g.rod("iron_old", (0, 0, 0), (0, 0, 0.14), 0.4, sides=8)
    g.rod("glow_lamp", (0, 0, 0.2), (0, 0, 0.85), 0.24, sides=8)
    for a in range(4):
        u, v = 0.33 * math.cos(math.pi / 2 * a + 0.78), 0.33 * math.sin(math.pi / 2 * a + 0.78)
        g.rod("iron_old", (u, v, 0.1), (u, v, 0.98), 0.035, sides=5)
    g.rod("iron_old", (0, 0, 0.95), (0, 0, 1.3), 0.44, 0.12, sides=8)
    g.rod("iron_old", (0, 0, 1.3), (0, 0, 2.25), 0.04, sides=5)
    p.light(0, 0, -0.35, (1, 0.72, 0.4), 0.7, 24)
    p, g = new("Torch")  # A post with an iron basket: 7.4 high.
    log(g, rng, "log_dark", (0, 0, -0.4), (0, 0, 6.2), 0.3, 0.24, sides=7)
    g.rod("strap", (0, 0, 5.9), (0, 0, 6.25), 0.34, sides=8)
    for a in range(6):
        c, s = math.cos(a * math.pi / 3), math.sin(a * math.pi / 3)
        g.rod("iron_old", (c * 0.26, s * 0.26, 6.1), (c * 0.62, s * 0.62, 7.3), 0.06, sides=5)
    g.lathe("iron_old", 0, 0, [(0.6, 7.0), (0.66, 7.0), (0.66, 7.16), (0.6, 7.16)], 12)
    embers(g, rng, 0, 0, 6.35, 0.42, 6)
    p.collide(-0.35, -0.35, 0, 0.35, 0.35, 7)
    p.light(0, 0, 8.3, (1, 0.55, 0.22), 1.1, 30)
    p, g = new("Brazier")  # Half a drum on three legs.
    g.lathe("burnt", 0, 0, [(0, 1.7), (0.9, 1.8), (1.35, 2.6), (1.4, 3.0), (1.28, 3.0), (1.2, 2.75), (0, 2.75)], 14)
    for a in range(3):
        c, s = math.cos(a * 2.1), math.sin(a * 2.1)
        g.rod("iron_old", (c * 1.35, s * 1.35, 0), (c * 0.85, s * 0.85, 2.0), 0.1, sides=6)
    embers(g, rng, 0, 0, 2.7, 0.95, 8)
    p.collide(-1.1, -1.1, 0, 1.1, 1.1, 3)
    p.light(0, 0, 4.6, (1, 0.5, 0.18), 1.3, 30)
    p, g = new("Stove")  # Of an old drum, with its pipe: it goes up to 15.
    g.rod("burnt", (0, -1.5, 1.7), (0, 1.5, 1.7), 1.05, sides=14)
    for y in (-1.1, 1.1):
        for x in (-0.6, 0.6):
            g.rod("iron_old", (x, y, 0.9), (x * 1.3, y, 0), 0.1, sides=6)
    g.rod("iron_old", (0, -1.56, 1.7), (0, -1.5, 1.7), 0.72, sides=12)
    g.box("glow_ember", -0.36, -1.6, 1.4, 0.36, -1.54, 1.85)
    g.rod("burnt_dark", (0, 0.9, 2.6), (0, 0.9, 15.5), 0.3, sides=9)
    g.rod("burnt_dark", (0, 0.9, 15.7), (0, 0.9, 16.2), 0.62, 0.1, sides=9)
    for a in (0, 2.1, 4.2):
        g.rod("burnt_dark", (math.cos(a) * 0.28, 0.9 + math.sin(a) * 0.28, 15.4), (math.cos(a) * 0.28, 0.9 + math.sin(a) * 0.28, 15.8), 0.04, sides=4)
    g.lathe("burnt", 0.1, 0.0, [(0, 2.72), (0.45, 2.72), (0.5, 3.3), (0.42, 3.3), (0, 2.9)], 10)
    g.box("stone_dark", -1.7, -2.2, 0, 1.7, 1.9, 0.08)
    p.collide(-1.0, -1.5, 0, 1.0, 1.5, 2.8)
    p.light(0, -2.6, 2.0, (1, 0.5, 0.18), 0.6, 14)
    p, g = new("Candles")
    for x, y, h in ((0, 0, 0.8), (0.4, 0.15, 0.5), (-0.3, 0.3, 0.35)):
        g.rod("cream", (x, y, 0), (x, y, h), 0.13, sides=7)
        g.ball("glow_lamp", x, y, h + 0.1, 0.07, 6, 4, squash=1.8)
    g.rod("iron_old", (0.05, 0.12, 0), (0.05, 0.12, 0.04), 0.62, sides=10)
    p.light(0, 0, 1.5, (1, 0.7, 0.35), 0.35, 11)
    # ---------------------------------------------------------------- Work
    p, g = new("WoodPile")  # Split logs between two pairs of stakes: 9 x 3.
    for x in (-4.4, 4.4):
        for y in (-0.8, 0.8):
            log(g, rng, "log_pale", (x, y, 0), (x + 0.1, y, 4.4), 0.17, sides=6)
    for z in range(6):
        for i in range(14 - z % 2):
            x = -4.0 + (i + 0.5 * (z % 2)) * 0.61
            log(g, rng, BARK[rng.integers(5)], (x, -1.4 + rng.uniform(-0.15, 0.15), 0.32 + z * 0.55), (x, 1.4 + rng.uniform(-0.15, 0.15), 0.32 + z * 0.55), 0.32, 0.3, 6)
    p.collide(-4.5, -1.4, 0, 4.5, 1.4, 3.6)
    p, g = new("ChopBlock")
    log(g, rng, "log_dark", (0, 0, 0), (0, 0, 1.7), 1.25, 1.15, 11)
    g.rod("log_pale", (0.1, -0.1, 1.95), (1.9, 0.5, 3.6), 0.1, sides=6)
    g.hexa("steel_dark", [(-0.35, -0.16, 1.55), (0.0, -0.05, 1.55), (0.0, -0.02, 1.55), (-0.35, -0.13, 1.55)], [(-0.2, -0.32, 2.35), (0.5, -0.08, 2.35), (0.44, 0.1, 2.35), (-0.26, -0.14, 2.35)])
    for x, y, a in ((2.2, 1.4, 20), (1.8, -1.8, 80), (-2.1, 0.8, 130), (-1.6, -1.9, 45)):
        q = g.to(x, y, 0, a)
        q.prism("log_pale", [(-0.45, 0), (0.45, 0), (0, 0.55)], "x", -0.8, 0.8)
    p.collide(-1, -1, 0, 1, 1, 1.7)
    p, g = new("HideRack")  # A skin that dries in a frame.
    for x in (-2.4, 2.4):
        log(g, rng, "log_pale", (x, 0, -0.3), (x * 0.95, 0, 6.6), 0.2, sides=6)
        log(g, rng, "log_pale", (x, 1.9, 0), (x * 0.96, 0.1, 5.2), 0.15, sides=6)
    for z in (0.8, 6.1):
        log(g, rng, "log_pale", (-2.9, 0, z), (2.9, 0, z), 0.17, sides=6)
    pts = [(-1.7, 1.5), (-1.0, 1.3), (0, 1.75), (1.0, 1.3), (1.7, 1.5), (1.45, 2.6), (1.5, 4.0), (1.85, 5.3), (0.9, 5.2), (0, 5.55), (-0.9, 5.2), (-1.85, 5.3), (-1.5, 4.0), (-1.45, 2.6)]
    g.prism("hide", pts, "y", -0.05, 0.05)
    for (x, z), (u, v) in (((-1.7, 1.5), (-2.36, 0.9)), ((1.7, 1.5), (2.36, 0.9)), ((-1.85, 5.3), (-2.3, 6.0)), ((1.85, 5.3), (2.3, 6.0)), ((0, 5.55), (0, 6.1)), ((-1.5, 4.0), (-2.32, 4.0)), ((1.5, 4.0), (2.32, 4.0)), ((0, 1.75), (0, 0.85))):
        g.rod("rope", (x, 0, z), (u, 0, v), 0.04, sides=4)
    p.collide(-2.6, -0.3, 0, 2.6, 0.3, 6.4)
    p, g = new("Easel")  # For long weapons: a rail and a foot, two sides, 7 long.
    for x in (-3.3, 3.3):
        for s in (-1, 1):
            log(g, rng, "log_pale", (x, s * 1.35, 0), (x, -s * 0.12, 4.9), 0.17, sides=6)
    for s in (-1, 1):
        board(g, rng, "board_dark", (-3.6, s * 0.98, 1.3), (3.6, s * 0.98, 1.3), 0.7, 0.18)
        board(g, rng, "board_dark", (-3.6, s * 0.36, 3.5), (3.6, s * 0.36, 3.5), 0.4, 0.18, (0, 1, 0))
        for i in range(5):
            q = g.to(-2.6 + i * 1.3, 0, 0, 0 if s > 0 else 180)
            q = (g.to(-2.6 + i * 1.3, s * 0.93, 1.42, 180 if s > 0 else 0)).tilt(tilt(-13)).tilt(tilt(-90, "y"))
            furniture.rifle(q, 2.2, 0.0, 0.0, 4.6 + 0.5 * (i % 2), i, "steel_dark", ("wood_dark", "plastic_dark")[(i + (s > 0)) % 2])
    p.collide(-3.6, -1.3, 0, 3.6, 1.3, 4.9)
    p, g = new("StrawTarget")  # A bale of straw with plain rings, for the bows and the knives.
    for x in (-1.6, 1.6):
        log(g, rng, "log_pale", (x, 0.5, -0.3), (x, 0.5, 6.4), 0.2, sides=6)
        log(g, rng, "log_pale", (x, 2.6, 0), (x, 0.6, 5.0), 0.16, sides=6)
    g.rod("straw", (0, 0.4, 3.9), (0, -0.55, 3.9), 2.0, sides=20)
    for r, m, y in ((1.5, "cloth_ochre", -0.57), (0.95, "straw", -0.59), (0.45, "cloth_wine", -0.61)):
        g.rod(m, (0, -0.5, 3.9), (0, y, 3.9), r, sides=20)
    p.collide(-2, -0.5, 0, 2, 0.6, 6)
    p, g = new("Hay")  # A bale: 4 x 2 x 2.
    g.box("straw", -2, -1, 0, 2, 1, 1.9, 0.12)
    for x in (-0.9, 0.9):
        g.box("rope", x - 0.05, -1.03, -0.0, x + 0.05, 1.03, 1.93)
    p.collide(-2, -1, 0, 2, 1, 1.9)
    for i, (m, e) in enumerate((("rug", "rug_edge"), ("cloth_teal", "rug_edge"), ("fur_dark", "fur"))):
        p, g = new(f"Rug{i}")  # 10 x 6.
        g.box(e, -5, -3, 0, 5, 3, 0.07)
        g.box(m, -4.6, -2.6, 0.02, 4.6, 2.6, 0.1)
    p, g = new("WheelLamp")  # A wheel of a cart with lamps: it hangs from (0, 0, 7).
    n = 18
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        board(g, rng, "board_dark", (math.cos(a) * 3.4, math.sin(a) * 3.4, 0), (math.cos(b) * 3.4, math.sin(b) * 3.4, 0), 0.5, 0.45)
    for i in range(4):
        a = math.pi * i / 4
        board(g, rng, "board", (math.cos(a) * -3.3, math.sin(a) * -3.3, 0), (math.cos(a) * 3.3, math.sin(a) * 3.3, 0), 0.34, 0.26)
    g.rod("strap", (0, 0, -0.35), (0, 0, 0.35), 0.62, sides=10)
    for i in range(4):
        a = math.pi / 2 * i + 0.4
        g.rod("iron_old", (math.cos(a) * 3.35, math.sin(a) * 3.35, 0.15), (0, 0, 5), 0.06, sides=5)
    g.rod("iron_old", (0, 0, 4.9), (0, 0, 7.05), 0.09, sides=6)
    for i in range(8):
        a = math.pi / 4 * i + 0.1
        x, y = math.cos(a) * 3.4, math.sin(a) * 3.4
        g.rod("iron_old", (x, y, 0.2), (x, y, 0.32), 0.3, sides=8)
        g.rod("cream", (x, y, 0.3), (x, y, 0.85), 0.14, sides=7)
        g.ball("glow_lamp", x, y, 0.98, 0.1, 6, 4, squash=1.8)
    p.light(0, 0, -1.2, (1, 0.7, 0.38), 1.6, 44)


def mats_scale(name):
    import mats

    return mats.scale(name)


def embers(g, rng, x, y, z, r, n):
    """Burning wood in a basket."""
    g.ball("glow_ember", x, y, z, r * 0.85, 9, 4, squash=0.5)
    for i in range(n):
        a = i * 2.4 + rng.uniform(-0.3, 0.3)
        c, s = math.cos(a), math.sin(a)
        g.beam("burnt_dark" if i % 2 else "glow_fire", (x + c * r * 0.75, y + s * r * 0.75, z), (x - c * r * 0.35, y - s * r * 0.35, z + r * rng.uniform(0.8, 1.35)), 0.16 + 0.1 * r)


def show(k):
    import chests

    props(k.store)
    chests.props(k.store)
    names = ["Stool", "Blanket", "Bunk0", "Bunk1", "Bunk2", "Bedroll", "PlankTable", "LogBench", "Trunk", "WoodShelf0", "WoodShelf1", "Cask", "Sack", "SackPile", "Basket", "Lantern", "Torch", "Brazier", "Stove", "Candles",
             "WoodPile", "ChopBlock", "HideRack", "Easel", "StrawTarget", "Hay", "Rug0", "Rug1", "WheelLamp"]
    for i, n in enumerate(names):
        k.put(n, i % 10 * 10, -(i // 10) * 14, 0)


def towershow(k):
    import chests
    import outposts

    props(k.store)
    chests.props(k.store)
    rng = np.random.default_rng(3)
    outposts.tower(k, rng, 0)
