"""The giant tent of the chief: a wide room to receive in, his own room behind walls of boards, and the cage with the best loot. Its door is at -y."""

import math

import numpy as np

import captives
import chests
import common  # noqa: F401
import kit  # noqa: F401
import layout
import war
from timber import BARK, WORN, block, board, cloth, deck, drape, log, rope, strap

W, L = layout.LEADER_SIZE
MASTS = (-36.0, -2.0, 32.0)
EDGE, TOP = 10.6, 38.0
SHEAR = 12.8  # From the middle to the foot of each trunk of a mast.
POST, POSTS = 20.0, (-48, -30, -12, 6, 24, 40, 51)  # The two rows inside.
BACK = 24.0  # Where the room to receive ends.
TABLE = -20.0  # Where the table of the map is.




def over(x, y, full=True):
    """How high the canvas of the giant tent is: it hangs from three masts, and from the posts of its edge."""
    line = min(max(y, MASTS[0]), MASTS[-1])
    near = min(abs(line - m) for m in MASTS)
    half = (MASTS[1] - MASTS[0]) / 2
    ridge = TOP - 4.6 * math.sin(math.pi / 2 * min(1, near / half)) ** 1.0 + (1.6 if abs(y - MASTS[1]) < half else 0) * (1 - near / half)
    e = L / 2 - MASTS[-1] if y > 0 else L / 2 + MASTS[0]
    q = min(1, math.hypot(x / (W / 2), (y - line) / e))
    # Square corners: towards the edge the distance is that of a rectangle.
    r = max(abs(x) / (W / 2), abs(y - line) / e)
    q = q + (r - q) * min(1, r) ** 3
    return EDGE + (ridge - EDGE) * (1 - q) ** 1.3


def leader(k, rng):
    big_roof(k, rng)
    big_wood(k, rng)
    big_walls(k, rng)
    porch(k, rng)
    hall(k, rng)
    k.mark("Tent", 0, 0, 0, 0, use="leader", wide=W, long=L)


def big_roof(k, rng):
    g = k.ghost()
    nx, ny = 16, 64
    lines = [-(W / 2 + 1.6), *np.linspace(-W / 2, W / 2, 2 * nx + 1), W / 2 + 1.6]
    ys = [-(L / 2 + 1.6), *np.linspace(-L / 2, L / 2, ny + 1), L / 2 + 1.6]

    def point(x, y):
        z = over(max(-W / 2, min(W / 2, x)), max(-L / 2, min(L / 2, y)))
        z -= 0.75 * max(0, abs(x) - W / 2) + 0.75 * max(0, abs(y) - L / 2)
        if abs(x) >= W / 2 - 0.01 or abs(y) >= L / 2 - 0.01:  # Between two posts the edge hangs.
            z -= 0.5 * abs(math.sin(math.pi * (y + L / 2) / (L / 10))) if abs(x) >= W / 2 - 0.01 else 0.5 * abs(math.sin(math.pi * (x + W / 2) / (W / 8)))
        return x, y, z + 0.1 * math.sin(x * 0.5 + y * 0.31)

    # In strips across, as it was sewn: some are of another canvas.
    colors = ["tent_leader", "tent_leader", "tent_leader_old", "tent_leader", "tent_leader", "tent_leader_old", "tent_leader", "tent_leader", "tent_brown", "tent_leader", "tent_leader", "tent_leader_old", "tent_leader"]
    n = len(ys) - 1
    cut = [round(n * i / len(colors)) for i in range(len(colors) + 1)]
    for (a, b), m in zip(zip(cut, cut[1:]), colors):
        grid = [[point(x, ys[j]) for j in range(a, b + 1)] for x in lines]
        cloth(g, m, grid, 0.12, uv=[[(x, ys[j]) for j in range(a, b + 1)] for x in lines], back="tent_leader_old")
    # Its hem, of torn cloth.
    e, f = W / 2 + 1.62, L / 2 + 1.62
    for (ax, ay), (bx, by) in (((-e, -f), (e, -f)), ((e, -f), (e, f)), ((e, f), (-e, f)), ((-e, f), (-e, -f))):
        long = math.hypot(bx - ax, by - ay)
        m = round(long / 1.9)
        d = np.array((bx - ax, by - ay)) / long
        out = np.array((d[1], -d[0])) * 0.05
        drop = [rng.uniform(0.75, 1.25) for _ in range(m + 1)]
        for i in range(m):
            p0, p1 = np.array((ax, ay)) + d * long * i / m, np.array((ax, ay)) + d * long * (i + 1) / m
            z0, z1 = point(*p0)[2], point(*p1)[2]
            c = p0 + (p1 - p0) * rng.uniform(0.35, 0.65)
            zc = (z0 + z1) / 2 - rng.uniform(1.0, 2.1)
            front = [(*(p0 + out), z0), (*(p0 + out), z0 - drop[i]), (*(c + out), zc), (*(p1 + out), z1 - drop[i + 1]), (*(p1 + out), z1)]
            rear = [(*(p0 - out), z0), (*(p0 - out), z0 - drop[i]), (*(c - out), zc), (*(p1 - out), z1 - drop[i + 1]), (*(p1 - out), z1)]
            g.mesh("tent_leader_old", front + rear, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)])
    # So that nobody goes through it.
    for side in (-1, 1):
        for x0, x1 in ((0, 8), (8, POST), (POST, 29), (29, W / 2)):
            z0, z1 = over(x0, 2) - 1.5, over(x1, 2) - 0.6
            block(k, (side * (x0 + x1) / 2, -L / 2 + 14, (z0 + z1) / 2), (side * (x0 + x1) / 2, L / 2 - 14, (z0 + z1) / 2), math.hypot(x1 - x0, z1 - z0), 0.3, (side * (z0 - z1), 0, x1 - x0))
    k.collide(-W / 2, -L / 2, EDGE, W / 2, -L / 2 + 14, EDGE + 0.6)
    k.collide(-W / 2, L / 2 - 14, EDGE, W / 2, L / 2, EDGE + 0.6)


def big_wood(k, rng):
    g = k.ghost()
    import outposts

    for y in MASTS:
        top = over(0, y)
        if y == MASTS[-1]:
            log(g, rng, "log_dark", (0, y, -0.5), (0, y, top + 5.5), 0.95, 0.55, 11)
            block(k, (0, y, 0), (0, y, top), 1.6)
            for z in (2.5, 9, top - 1.2):
                strap(g, (0, y, z), (0, 0, 1), 1.0 - 0.012 * z, 0.45, sides=11)
            for a in range(4):  # Props that spread from it.
                c, s = math.cos(math.pi / 4 + a * math.pi / 2), math.sin(math.pi / 4 + a * math.pi / 2)
                q = (c * 7.5, y + s * 7.5)
                log(g, rng, "log_pale", (c * 0.6, y + s * 0.6, 11), (*q, over(*q) - 0.55), 0.34, 0.28, 7)
        else:  # Two trunks that cross at the top, so that the way to the seat stays free.
            for s in (-1, 1):
                foot, head = np.array((s * SHEAR, y + 0.42 * s, -0.4)), np.array((-s * 0.9, y + 0.42 * s, top + 4.2))
                log(g, rng, "log_dark", foot, head, 0.85, 0.5, 10, tip=0.8)
                cut = foot + (head - foot) * (top - 1) / (top + 4.6)
                block(k, (*foot[:2], 0), cut, 1.4)
                for t in (0.1, 0.35):
                    strap(g, foot + (head - foot) * t, head - foot, 0.9 - 0.35 * t, 0.42, sides=10)
            z = 13.5
            u = SHEAR + (-0.9 - SHEAR) * (z + 0.4) / (top + 4.6)
            log(g, rng, "log", (-u - 1.2, y, z), (u + 1.2, y, z), 0.42, 0.38, 8)
        g.lathe("strap", 0, y, [(2.0, top - 0.55), (2.0, top - 0.2), (0.9, top + 0.75), (0.7, top + 0.75)], 14)
        outposts.pennant(k, rng, 0, y, top + (5.2 if y == MASTS[-1] else 3.0), 5.0, "cloth_ochre" if y == MASTS[1] else "cloth_teal", 5.0, 2.4, 25)
    ys = POSTS
    along = lambda y: float(np.interp(y, ys, [over(POST, v) - 1.1 for v in ys]))
    for side in (-1, 1):  # Two rows of posts, and the trunks that go along over them.
        x = side * POST
        for y in ys:
            top = over(x, y) - 0.75
            log(g, rng, "log", (x, y, -0.4), (x, y, top), 0.62, 0.5, 9)
            block(k, (x, y, 0), (x, y, top), 1.0)
        for a, b in zip(ys, ys[1:]):
            log(g, rng, "log_pale", (x, a, over(x, a) - 1.1), (x, b, over(x, b) - 1.1), 0.36, 0.34, 7)
    for side in (-1, 1):  # The edge.
        n = 10
        for i in range(n + 1):
            y = -L / 2 + 0.4 + (L - 0.8) * i / n
            log(g, rng, "log_pale", (side * (W / 2 - 0.4), y, -0.4), (side * (W / 2 - 0.4), y, EDGE - 0.3), 0.36, 0.33, 7)
            log(g, rng, "log_pale", (side * (W / 2 - 0.2), y, EDGE - 2.6), (side * POST, y, along(y)), 0.24, 0.2, 6) if 0 < i < n else None
        log(g, rng, "log_pale", (side * (W / 2 - 0.4), -L / 2, EDGE - 0.75), (side * (W / 2 - 0.4), L / 2, EDGE - 0.75), 0.3, 0.3, 7)
        for y in (-L / 2 + 0.4, L / 2 - 0.4):
            for x in (W / 8, W / 4, W * 3 / 8):
                log(g, rng, "log_pale", (side * x, y, -0.4), (side * x, y, EDGE - 0.2), 0.36, 0.33, 7)
    for y in (-L / 2 + 0.4, L / 2 - 0.4):
        log(g, rng, "log_pale", (-W / 2, y, EDGE - 0.75), (W / 2, y, EDGE - 0.75), 0.3, 0.3, 7)
    for side in (-1, 1):  # Cords and stakes, as thick as a wrist.
        for i in range(11):
            y = -L / 2 + 0.4 + (L - 0.8) * i / 10
            e = side * (W / 2 + 8.4)
            rope(g, (side * (W / 2 + 1.3), y, EDGE - 1.2), (e, y, 0.8), 0.085)
            log(g, rng, "log", (e + side * 0.4, y, 1.7), (e - side * 0.4, y, -0.6), 0.32, 0.2, 7)


def big_walls(k, rng):
    g = k.ghost()
    x = W / 2 - 0.05

    def run(a, b, m=None):
        """A piece of wall from a to b, given as (x, y): the outside is at its right."""
        a, b = np.array(a, float), np.array(b, float)
        long = np.linalg.norm(b - a)
        d = (b - a) / long
        out = np.array((d[1], -d[0]))
        n = max(2, round(long / 1.25))
        grid = []
        for i in range(n + 1):
            p = a + d * long * i / n
            grid.append([(*(p + out * (0.16 * math.sin(i * 1.7) + 0.35 * (1 - j / 7) ** 2)), (EDGE - 0.25) * j / 7 - 0.1 * (j == 0)) for j in range(8)])
        cloth(g, m or "tent_leader", grid, 0.1, back="tent_inside")
        block(k, (*a, EDGE / 2), (*b, EDGE / 2), 0.5, EDGE, (0, 0, 1))
        for i in range(max(1, round(long / 2.4))):
            p = a + d * long * (i + rng.uniform(0.2, 0.8)) / max(1, round(long / 2.4)) + out * 0.9
            common.shapes.chunk(g, rng, "stone", p[0], p[1], 0, rng.uniform(0.8, 1.4), sink=0.15)

    y = L / 2 - 0.05
    n = 4
    for i in range(n):
        a, b = -y + 2 * y * i / n, -y + 2 * y * (i + 1) / n
        run((x, a), (x, b), "tent_leader_old" if i == 2 else None)
        run((-x, b), (-x, a), "tent_leader_old" if i == 1 else None)
    run((x, y), (0, y))
    run((0, y), (-x, y))
    run((-x, -y), (-6.6, -y))
    run((6.6, -y), (x, -y))
    for side in (-1, 1):  # The way in: two heavy curtains.
        a, b = (side * 6.4, -y - 0.5), (side * 10.6, -y - 0.75)
        drape(g, rng, "cloth_wine", *((a, b) if side > 0 else (b, a)), 0.12, EDGE - 0.35, tie=4.6, folds=4, deep=0.35, squeeze=0.5, side=1 if side > 0 else -1)
        g.box("cloth_ochre", side * 9.3 - 1.0, -y - 1.2, 4.45, side * 9.3 + 1.0, -y - 0.1, 4.75)


def antlers(k, at, s):
    """Of a big deer, on a piece of wood."""
    g = k.ghost()
    at = np.array(at, float)
    g.box("board_dark", at[0] - 0.55 * s, at[1] - 0.18, at[2] - 0.6 * s, at[0] + 0.55 * s, at[1] + 0.18, at[2] + 0.6 * s, 0.05)
    for u in (-1, 1):
        p = [at + np.array((u * x, y, z)) * s for x, y, z in ((0.2, -0.2, 0.3), (1.0, -0.5, 0.9), (2.1, -0.65, 1.7), (2.7, -0.5, 2.9), (2.6, -0.3, 4.0))]
        for i, (a, b) in enumerate(zip(p, p[1:])):
            g.rod("horn", a, b, (0.2 - 0.035 * i) * s, (0.165 - 0.035 * i) * s, sides=6)
        for i, (x, y, z) in enumerate(((-0.1, -0.5, 1.5), (0.1, -0.5, 1.7), (-0.9, -0.3, 1.5))):
            g.rod("horn", p[i + 1], p[i + 1] + np.array((u * x, y, z)) * s, 0.12 * s, 0.03, sides=5)


def porch(k, rng):
    """A roof before the door, over a floor of boards, with a fire at each side."""
    q = k.to(0, -L / 2)
    g = q.ghost()
    deck(q, rng, -11, -15, 11, -0.6, 0.55, w=1.4, along="x")
    for x in (-10, 0, 10):
        log(g, rng, "log", (x, -15.0, 0.12), (x, -0.6, 0.12), 0.3, sides=7)
    board(g, rng, "board_dark", (-8, -15.9, 0.18), (8, -15.9, 0.18), 1.5, 0.3)
    for s in (-1, 1):
        x = s * 9.6
        log(g, rng, "log_dark", (x, -13.6, -0.5), (x, -13.6, 13.5), 0.75, 0.62, 10, tip=1.4)
        block(q, (x, -13.6, 0), (x, -13.6, 12), 1.2)
        for z in (3.2, 9.8):
            strap(g, (x, -13.6, z), (0, 0, 1), 0.82, 0.4)
        # A plate of a car on each, and the horns over the way.
        g.box("scrap_rust" if s > 0 else "scrap_green", x - 1.45, -14.5, 4.4, x + 1.45, -14.2, 8.4, 0.06)
        for u, z in ((-1.1, 4.8), (1.1, 4.8), (-1.1, 8.0), (1.1, 8.0)):
            g.rod("iron_old", (x + u, -14.63, z), (x + u, -14.45, z), 0.13, sides=6)
        for i in range(4):
            u = s * (12.4 + i * 1.5)
            log(g, rng, BARK[i % 5], (u, -2.0 + 0.2 * (i % 2), -0.5), (u + s * 0.3, -5.0, 6.0 + 0.7 * (i % 3)), 0.42, 0.34, 7, tip=1.3)
        q.put("Torch", s * 13.4, -14.6, 0, 0)
        q.mark("Fire", s * 13.4, -14.6, 7, 0, size=1)
    log(g, rng, "log", (-11.6, -13.6, 11.5), (11.6, -13.6, 11.5), 0.52, 0.48, 9)
    antlers(q, (0, -14.2, 11.9), 1.25)
    grid = []
    for i in range(15):
        t = i / 14
        u = -11.8 + 23.6 * t
        line = []
        for j in range(9):
            v = j / 8
            z = 12.15 + (EDGE - 0.1 - 12.15) * v - 1.35 * math.sin(math.pi * v) * (0.6 + 0.4 * math.sin(math.pi * t))
            line.append((u, -15.2 + 14.9 * v, z - (0.9 if j == 0 else 0)))
        grid.append(line)
    cloth(g, "tent_ochre", grid, 0.1)
    for s in (-1, 1):  # Two long cloths, of one colour.
        w = 3.4
        rows = [[(s * 16.8 - w / 2 + w * i / 6, -0.75 - 0.12 * math.sin(i * 1.7 + j), EDGE - 1.5 - 6.2 * j / 6 - (0.8 * abs(math.sin(i * 1.9)) if j == 6 else 0)) for j in range(7)] for i in range(7)]
        cloth(g, "cloth_teal", rows, 0.05, flip=True)
        board(g, rng, "board_dark", (s * 16.8 - 2.1, -0.75, EDGE - 1.45), (s * 16.8 + 2.1, -0.75, EDGE - 1.45), 0.4, 0.25)
        g.rod("iron_old", (s * 16.8, -0.7, EDGE - 1.45), (s * 16.8, 0.6, EDGE - 1.0), 0.09, sides=6)


def hall(k, rng):
    """From the door: the room where he receives, with the table of the map and his seat. Behind, his own room and the cage with the best loot."""
    g = k.ghost()
    deck(k, rng, -W / 2 + 0.7, -L / 2 + 0.3, W / 2 - 0.7, L / 2 - 0.7, 0.3, w=1.7, along="x", over=0)
    f = k.to(0, 0, 0.3)
    for y in (-51, -40.6, -30.2, -9.4):
        f.put("Rug0", 0, y, 0, 90)
    z = over(0, 9.0) - 0.3
    f.put("WheelLamp", 0, 9.0, z - 0.45 - 7.0 - 5.0)
    g.rod("iron_old", (0, 9.0, z - 5.3), (0, 9.0, z + 0.2), 0.09, sides=6)
    # The council: the map of the game on one great table, and its lamp.
    war.props(k.store)
    t = f.to(0, TABLE)
    war.table(t)
    z = over(0, TABLE) - 0.3
    f.put("WarLamp", 0, TABLE, 12.6)
    g.rod("iron_old", (0, TABLE, 12.9 + 9.0), (0, TABLE, z + 0.5), 0.09, sides=6)
    for x, y in ((-5.6, -8.3), (5.6, -8.3), (-5.4, 8.2), (5.4, 8.2), (war.A + 4.0, 1.1)):
        t.put("Stool", x, y, 0, 30 * x)
    t.put("LogBench", -war.A - 1.9, 0, 0, 90)
    # The seat, on two steps, before the curtain.
    d = f.to(0, 14.0)
    dg = d.ghost()
    for w, l, z in ((26, 14, 0.9), (20, 9.6, 1.8)):
        deck(d, rng, -w / 2, -l + 7.5, w / 2, 7.5, z, w=1.2, along="x", over=0)
        for v in (-l + 7.55, 7.4):
            board(dg, rng, "board_dark", (-w / 2, v, z - 0.5), (w / 2, v, z - 0.5), 0.85, 0.16, (0, 1, 0))
        for u in (-w / 2 + 0.05, w / 2 - 0.05):
            board(dg, rng, "board_dark", (u, -l + 7.5, z - 0.5), (u, 7.5, z - 0.5), 0.85, 0.16, (1, 0, 0))
    d.put("Rug2", 0, 2.6, 1.8, 0)
    throne(d.to(0, 3.8, 1.9), rng)
    for s in (-1, 1):
        d.put("Brazier", s * 15.4, 1.0, 0, 0)
        d.mark("Fire", s * 15.4, 1.0, 3, 0, size=1)
    chests.put(d, "Leader", -6.4, 4.4, 1.8, 0, level="Epic")
    chests.put(d, "Long", 7.0, 4.6, 1.8, 0, level="Rare")
    d.mark("Leader", 0, -2.6, 1.8, 180)
    # The curtain behind the seat, from post to post.
    for a, b, m in ((-19.2, -12.6, "cloth_teal"), (-12.8, -5.2, "cloth_wine"), (-5.4, 5.4, "cloth_ochre"), (5.2, 12.8, "cloth_wine"), (12.6, 19.2, "cloth_teal")):
        drape(g, rng, m, (a, BACK - 0.6), (b, BACK - 0.6), 0.35, 14.6, folds=5, deep=0.42)
    log(g, rng, "log_pale", (-POST - 0.6, BACK - 0.6, 14.8), (POST + 0.6, BACK - 0.6, 14.8), 0.32, 0.32, 8)
    k.collide(-19.4, BACK - 0.9, 0.3, 19.4, BACK - 0.3, 14)
    screen(f, rng, POST + 0.8, POST + 9.4)
    # The two sides of the room.
    for s in (-1, 1):
        for y in (-46, -35):
            f.put("Easel" if s < 0 else "PlankTable", s * 27.5, y, 0, 90)
            if s < 0:
                f.mark("Container", s * 27.5, y, 0, 90, prop="Easel")
            else:
                for u in (-2.75, 2.75):
                    f.put("LogBench", s * 27.5 + u, y, 0, 90)
                f.put("Cans" if y < -40 else "Candles", 27.4, y + 1.2, 3.08, 40)
        for i, y in enumerate((-46, -36)):
            f.put(f"WoodShelf{i}", s * (W / 2 - 1.4), y, 0, -90 * s)
            f.mark("Container", s * (W / 2 - 1.4), y, 0, -90 * s, prop="WoodShelf")
        chests.put(f, "Scrap" if s > 0 else "Plank", s * (W / 2 - 2.6), -26.5, 0, 90 * s)
        for x, y in ((36.6, -19.6), (36.4, -16.7), (33.8, -18.2)):
            f.put("Cask", s * x, y)
        for y in (-39, -21, -3, 15):  # Lamps from the trunks over the posts.
            f.put("Lantern", s * POST, y, along(y) - 0.3 - 0.35 - 2.2)
    chests.put(f, "Long", 36.2, 2.0, 0, 90, level="Rare")
    chests.put(f, "Long", -36.2, 0.0, 0, -90, level="Rare")
    f.put("MilitaryCrate", -36.0, 9.6, 0, 88)
    f.mark("Container", -36.0, 9.6, 0, 88, prop="MilitaryCrate")
    f.put("Sofa", 34.2, -9.4, 0, -90)
    f.put("HideRack", -36.6, -8.6, 0, 90)
    private(f, rng)
    cage(f, rng)


def along(y):
    """How high the trunks over the two rows of posts are."""
    return float(np.interp(y, POSTS, [over(POST, v) - 1.1 for v in POSTS]))


def screen(f, rng, a, b):
    """Trunks between the room and the way to the cage."""
    g = f.ghost()
    n = round((b - a) / 1.0)
    for i in range(n + 1):
        x = a + (b - a) * i / n
        log(g, rng, "log_pale", (x, BACK, -0.1), (x, BACK, 9.3 + 0.5 * (i % 2)), 0.48, 0.44, 7)
    for z in (2.0, 7.4):
        log(g, rng, "log_pale", (a - 0.4, BACK + 0.5, z), (b + 0.4, BACK + 0.5, z), 0.2, sides=6)
    f.collide(a - 0.5, BACK - 0.5, 0, b + 0.5, BACK + 0.6, 9)


def planks(f, rng, a, b, h, door=None, solid=True):
    """A wall of boards from a to b, its good side at its right. door: (from, to) along it."""
    a, b = np.array(a, float), np.array(b, float)
    long = np.linalg.norm(b - a)
    q = f.to(*a, 0, math.degrees(math.atan2(*(b - a)[::-1])))
    g = q.ghost()
    n = round(long / 1.25)
    w = long / n
    for i in range(n):
        x = (i + 0.5) * w
        low = -0.05
        if door and door[0] < x < door[1]:
            low = 8.2
        board(g, rng, WORN[int(rng.integers(5))], (x, 0, low), (x, 0, h + rng.uniform(-0.12, 0.12)), w - 0.05, 0.24, (0, 1, 0))
    for z in (1.0, h - 1.0):
        for u, v in ([(0, door[0]), (door[1], long)] if door and z < 8 else [(0, long)]):
            if v - u > 0.5:
                board(g, rng, "board_dark", (u, 0.24, z), (v, 0.24, z), 0.7, 0.26, (0, 1, 0))
    if door:
        for x in door:
            log(g, rng, "log_dark", (x, 0, -0.1), (x, 0, h + 0.2), 0.36, 0.34, 8)
        log(g, rng, "log_dark", (door[0] - 0.3, 0, 8.2), (door[1] + 0.3, 0, 8.2), 0.32, sides=8)
        q.collide(0, -0.25, 0, door[0], 0.35, h)
        q.collide(door[1], -0.25, 0, long, 0.35, h)
        q.collide(door[0], -0.25, 8.0, door[1], 0.35, h)
    else:
        q.collide(0, -0.25, 0, long, 0.35, h)
    return q


def throne(k, rng):
    """A seat of a car on trunks, with the plates of others behind."""
    g = k.ghost()
    for x in (-1.9, 1.9):
        for y in (-1.3, 1.3):
            log(g, rng, "log_dark", (x, y, -0.1), (x, y, 3.6 if y < 0 else 7.6), 0.38, 0.34, 8, tip=0.0 if y < 0 else 0.9)
        log(g, rng, "log_dark", (x, -1.7, 3.55), (x, 1.5, 3.55), 0.36, 0.34, 8)
    board(g, rng, "board_dark", (-2.0, 0, 1.5), (2.0, 0, 1.5), 2.9, 0.35)
    g.box("hide_dark", -1.6, -1.4, 1.65, 1.6, 1.1, 2.35, 0.25)
    g.box("hide_dark", -1.6, 0.85, 2.2, 1.6, 1.45, 6.3, 0.25)
    g.box("fur", -1.75, -1.6, 2.3, 1.75, 0.9, 2.5, 0.1)
    for i, (a, l) in enumerate(((-62, 4.0), (-38, 5.2), (-15, 6.0), (15, 6.0), (38, 5.2), (62, 4.0))):  # Blades of a fan, or of a helicopter, around it.
        c, s = math.sin(math.radians(a)), math.cos(math.radians(a))
        p, q = np.array((c * 1.6, 1.72, 4.8 + s * 0.9)), np.array((c * l, 1.95, 4.8 + s * l))
        g.beam(("scrap_pale", "scrap_rust", "steel_dark")[i % 3], p, q, 0.85, 0.12, up=(0, 1, 0))
    antlers(k, (0, 1.35, 6.3), 0.8)
    k.collide(-2.2, -1.7, 0, 2.2, 1.9, 2.5)
    k.collide(-2.2, 0.8, 2.5, 2.2, 2.0, 7)


def private(f, rng):
    """His room, at the west: walls of boards, a door that shuts, and what he did not share."""
    x0, x1, y0, y1, h = -W / 2 + 0.7, -5.5, BACK + 0.4, L / 2 - 0.9, 9.8
    q = planks(f, rng, (x0, y0), (x1, y0), h, door=(5.0, 10.0))
    planks(f, rng, (x1, y0), (x1, y1), h)
    d = q.to(5.22, 0.42, 0.15, 100)  # Its door, open to the inside.
    dg = d.ghost()
    dg.rod("iron_old", (0, 0, 0.8), (0, 0, 7.2), 0.2, sides=8)
    for i in range(4):
        board(dg, rng, ("board_red", "board_dark")[i % 2], (0.6 + i * 1.12, 0, 0), (0.6 + i * 1.12, 0, 7.8), 1.08, 0.26, (0, 1, 0))
    for z in (1.4, 6.4):
        dg.box("strap", -0.2, -0.26, z - 0.25, 4.2, -0.12, z + 0.25)
    dg.ball("brass_old", 4.1, -0.32, 3.9, 0.24, 8, 5)
    d.collide(0, -0.2, 0, 4.6, 0.2, 7.8)
    q.mark("Door", 7.5, 0, 0, 0, width=5.0, title="Leader room")
    g = f.ghost()
    b = f.to(-27.5, 50.3)  # The bed, with a roof of cloth.
    bg = b.ghost()
    for x in (-3.9, 3.9):
        for y in (-4.7, 4.7):
            log(bg, rng, "log_dark", (x, y, 0), (x, y, 9.0), 0.4, 0.34, 8, tip=0.6)
    for x in (-3.9, 3.9):
        board(bg, rng, "board_dark", (x, -4.7, 1.6), (x, 4.7, 1.6), 0.9, 0.3, (1, 0, 0))
        log(bg, rng, "log_dark", (x, -5.0, 8.2), (x, 5.0, 8.2), 0.22, sides=7)
    for y in (-4.7, 4.7):
        log(bg, rng, "log_dark", (-4.2, y, 8.2), (4.2, y, 8.2), 0.22, sides=7)
        board(bg, rng, "board_dark", (-3.9, y, 1.7), (3.9, y, 1.7), 1.0, 0.25, (0, 1, 0))
    for z in (2.9, 4.1, 5.3):
        board(bg, rng, "board_dark", (-3.9, 4.7, z), (3.9, 4.7, z), 1.15, 0.25, (0, 1, 0))
    n = 8
    cloth(bg, "cloth_wine", [[(-4.1 + 8.2 * i / n, -4.9 + 9.8 * j / n, 8.44 - 0.7 * math.sin(math.pi * i / n) * math.sin(math.pi * j / n)) for j in range(n + 1)] for i in range(n + 1)], 0.07)
    for x in (-1, 1):
        drape(bg, rng, "cloth_wine", (x * 3.95 - 0.6, 4.35), (x * 3.95 + 0.6, 4.35), 1.0, 8.1, folds=2, deep=0.2)
    bg.box("burlap", -3.65, -4.5, 1.3, 3.65, 4.5, 2.35, 0.25)
    bg.box("fur_dark", -3.85, -4.55, 2.25, 3.85, 1.8, 2.7, 0.18)
    for x in (-1.8, 1.8):
        bg.box("cloth_ochre", x - 1.4, 2.4, 2.3, x + 1.4, 4.2, 2.95, 0.25)
    b.collide(-4.0, -4.8, 0, 4.0, 4.8, 2.7)
    f.mark("Bed", -27.5, 50.3, 0, 0)
    chests.put(f, "Leader", -27.5, 43.2, 0, 0, level="Epic")
    f.put("Rug1", -25.0, 36.6, 0, 0)
    f.put("Cask", -21.4, 53.8)
    f.put("Candles", -21.4, 53.8, 3.05)
    f.put("PlankTable", -36.0, 37.4, 0, 90)
    f.put("Candles", -36.0, 40.3, 3.08)
    f.put("FieldRadio", -36.4, 35.9, 3.08, -90)
    f.put("MapSheet", -35.8, 38.0, 3.1, 90)
    f.put("Stool", -32.6, 37.4, 0, 0)
    f.put("WoodShelf0", -14.6, y1 - 0.4, 0, 0)
    f.mark("Container", -14.6, y1 - 0.4, 0, 0, prop="WoodShelf")
    f.put("Stove", -8.8, y1 - 2.6, 0, 0)
    f.put("WeaponCabinet", x1 - 1.7, 38.0, 0, -90)
    f.mark("Container", x1 - 1.7, 38.0, 0, -90, prop="WeaponCabinet")
    f.put("Sofa", -13.0, y0 + 2.4, 0, 180)
    f.put("Rug2", -13.0, 31.6, 0, 0)
    antlers(f, (-13.0, y0 + 0.65, 7.2), 0.75)
    f.put("Lantern", -POST, 33.0, along(33.0) - 0.3 - 0.35 - 2.2)
    f.put("Lantern", -POST, 45.0, along(45.0) - 0.3 - 0.35 - 2.2)
    f.to(-22, 40).light(0, 0, 8.6, (1, 0.7, 0.38), 0.8, 26)


def cage(f, rng):
    """At the east: bars of trunks and a gate, for what the chief keeps for himself."""
    c = f.to(22.0, 43.0)
    g = c.ghost()
    x, y, h = 11.0, 10.6, 8.6
    captives.bars(c, rng, (-x, -y), (x, -y), h, gap=5.2)
    captives.bars(c, rng, (x, -y), (x, y), h)
    captives.bars(c, rng, (x, y), (-x, y), h)
    captives.bars(c, rng, (-x, y), (-x, -y), h)
    captives.leaf(c.to(-2.6, -y, 0, -98), rng, 5.0, 7.2)
    c.mark("Gate", 0, -y, 0, 0, width=5.2, title="Cage")
    chests.put(c, "Leader", 0, 8.0, 0, 0, level="Legendary")
    chests.put(c, "Long", -8.9, 0.9, 0, -90, level="Rare")
    chests.put(c, "Long", 8.9, 1.6, 0, 90, level="Rare")
    chests.put(c, "Scrap", 8.6, -6.4, 0, 90)
    c.put("MilitaryCrate", -7.6, 8.2, 0, 0)
    c.mark("Container", -7.6, 8.2, 0, 0, prop="MilitaryCrate")
    c.put("SackPile", 7.4, 8.6, 0, 0)
    c.put("Lantern", 0, 0, h - 0.5 - 0.24 - 2.2)
    log(g, rng, "log_pale", (-x, 0, h - 0.45), (x, 0, h - 0.45), 0.24, sides=6)


def show(k):
    import gear

    gear.props(k.store)
    chests.props(k.store)
    leader(k, np.random.default_rng(8))
