"""The field: the sand, and the obstacles that give cover. LAYOUT is the only list to touch to move them, take them out or add others.

Each one is put twice, the second time turned half a turn around the middle: both teams find exactly the same field.
"""

import math

import numpy as np
from mathutils import noise

import kit
import plan as P
import ring
import rocks
import wrecks

Arc = ring.Ring

# What, x, y, and how much it is turned. The team of the west comes out at (-106, 0).
LAYOUT = [
    ("Pantalla", -84, 0, 0),
    ("Sacos", -55, -3, 90),
    ("Columna caída", -44, 27, 32),
    ("Bloques", -45, -31, 12),
    ("Pilar", -24, 25, 0),
    ("Pilar", -22, -29, 20),
    ("Empalizada", -72, 37, 68),
    ("Chapas", -69, -39, 112),
    ("Barreras", -58, 66, 38),
    ("Caballete", -92, -31, 70),
    ("Sacos", -90, 33, 100),
    ("Autobús", -42, -76, 24),
    ("Bloques bajos", -24, 79, -10),
    ("Pilar", -60, -62, 40),
    ("Pilar", -82, 60, 15),
    ("Auto 2", 6, 90, 12),
]
CENTRE = [("Estrado", 0, 0, 0)]  # In the middle there is one, that is alike from both sides.
BRIDGES = [("Arquería", 0, 52, 0)]  # Turned like the others, but alike to left and right too.


def stone(rng):
    return ("trav_worn", "trav_old", "ashlar_worn")[rng.integers(3)]


def courses(p, rng, x0, x1, y0, y1, heights, h=1.7, z=0.0, mat=None):
    """A wall of blocks along y. heights: how many courses each stretch has."""
    n = len(heights)
    w = (y1 - y0) / n
    for j in range(max(heights)):
        run = []
        for i, c in enumerate(heights):
            if c > j:
                run.append(i)
            if run and (c <= j or i == n - 1):
                a, b = y0 + run[0] * w, y0 + (run[-1] + 1) * w
                y = a
                shift = 0.5 if j % 2 else 0
                while y < b - 0.05:
                    e = min(b, y + (3.2 if y > a or not shift else 1.7) * rng.uniform(0.9, 1.1))
                    if b - e < 0.8:
                        e = b
                    d = rng.uniform(-0.08, 0.08, 2)
                    p.box(mat or stone(rng), x0 + d[0], y + 0.03, z + j * h, x1 + d[1], e - 0.03, z + (j + 1) * h, 0.14, solid=False)
                    y = e
                run = []
    start = 0
    for i in range(1, n + 1):
        if i == n or heights[i] != heights[start]:
            p.collide(x0, y0 + start * w, z - 1, x1, y0 + i * w, z + heights[start] * h)
            start = i
    p.box("core", x0 + 0.2, y0 + 0.2, -1.5, x1 - 0.2, y1 - 0.2, z + 0.2, solid=False)


def stub(p, rng, x, y, r0, r1, z0, z1, sides=16, mat="trav_worn"):
    """The shaft of a column that broke: its top is uneven and leans to a side."""
    a = np.arange(sides) * 2 * math.pi / sides
    lean, side = rng.uniform(0.5, 1.1), rng.uniform(0, 6.28)
    top = z1 + lean * np.cos(a - side) + rng.uniform(-0.35, 0.35, sides)
    pts = [(x + r0 * math.cos(t), y + r0 * math.sin(t), z0) for t in a] + [(x + r1 * math.cos(t), y + r1 * math.sin(t), h) for t, h in zip(a, top)]
    pts += [(x + r1 * 0.55 * math.cos(t), y + r1 * 0.55 * math.sin(t), z1 + 0.5 * lean * math.cos(t - side) + rng.uniform(-0.5, 0.2)) for t in a] + [(x, y, z1 - 0.2)]
    n = sides
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)]
    faces += [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
    p.mesh(mat, pts, faces)


def props(store):
    rng = np.random.default_rng(17)
    new = lambda name: kit.prop(store, name)

    p = new("Pantalla")  # A stretch of wall before each gate: who comes out is not seen from the field, and has two ways to go.
    courses(p, rng, -1.6, 1.6, -15, 15, [3, 4, 5, 6, 6, 6, 6, 5, 6, 4, 4, 2])
    for y in (-10, 10):
        p.box("trav_old", -2.4, y - 1.4, -1, 2.4, y + 1.4, 6.6, 0.15)
    for x, y in ((3.6, -12), (-3.4, 13), (3.2, 9)):
        s = rng.uniform(1.2, 2)
        rocks.put(p, "ashlar_worn", rocks.chip(rng, (s * 1.3, s, s)), (x, y, s * 0.35), rocks.yaw(rng))

    p = new("Sacos")  # Low cover: one stands behind it and shoots over it, or crouches. 13 long, along x.
    for j in range(4):
        n = 6 if j % 2 else 7
        for row in (-0.62, 0.62):
            for i in range(n):
                x = (i - (n - 1) / 2) * 1.92
                bend = -0.045 * x * x + 1
                q = p.to(x, bend + row, j * 0.86, -math.degrees(math.atan(0.09 * x)) + rng.uniform(-4, 4))
                bag(q, rng)
    for i in range(5):
        x = (i - 2) * 2.62
        q = p.to(x, -0.045 * x * x + 1, 0, -math.degrees(math.atan(0.09 * x)))
        q.collide(-1.4, -1.2, -0.5, 1.4, 1.2, 3.5)

    p = new("Columna caída")  # Three drums of a giant column and its capital: full cover, 5.8 high, along x.
    x = -15.5
    for i, (long, gap, turn) in enumerate(((9.4, 1.0, 0), (8.2, 2.6, 5), (7.0, 1.0, -7))):
        q = p.to(x + long / 2, rng.uniform(-0.5, 0.5), 2.95, turn)
        r = 3.1 - i * 0.12
        flutes = 20
        ring_ = []
        for j in range(flutes * 2):
            a = math.pi * j / flutes
            ring_.append((r if j % 2 else r - 0.24, a))
        m = len(ring_)
        pts = [(e * long / 2, c * math.cos(a), c * math.sin(a)) for e in (-1, 1) for c, a in ring_]
        faces = [(j, (j + 1) % m, m + (j + 1) % m, m + j)[::-1] for j in range(m)]
        uv = [[(b * 0.98, a_) for a_, b in ((-long / 2, j), (-long / 2, j + 1), (long / 2, j + 1), (long / 2, j))][::-1] for j in range(m)]
        faces += [tuple(range(m)), tuple(range(m, 2 * m))[::-1]]
        n = [pts[f] for f in range(m)]
        uv += [[(c[1], c[2]) for c in n], [(c[1], c[2]) for c in n][::-1]]
        # The ends look outwards: the first one to -x.
        faces[m], uv[m] = faces[m][::-1], uv[m][::-1]
        faces[m + 1], uv[m + 1] = faces[m + 1][::-1], uv[m + 1][::-1]
        q.mesh("trav_worn" if i != 1 else "trav_old", pts, [f[::-1] for f in faces[:m]] + faces[m:], [u[::-1] for u in uv[:m]] + uv[m:])
        q.collide(-long / 2, -r * 0.8, -3.4, long / 2, r * 0.8, r * 0.8)
        q.collide(-long / 2, -r * 0.55, -3.4, long / 2, r * 0.55, r * 0.97)
        x += long + gap
    q = p.to(x + 2.4, 1.0, 0, 24)
    q.box("trav_worn", -0.9, -3.6, -0.5, 0.9, 3.6, 5.6, 0.25)
    q.rod("trav_worn", (0.8, 0, 2.6), (3.0, 0, 2.6), 3.3, 2.8, 14)
    q.collide(0.8, -2.5, -0.5, 3.0, 2.5, 4.9)
    for i in range(6):
        s = rng.uniform(0.7, 1.6)
        rocks.put(p, "trav_worn", rocks.chip(rng, (s, s, s)), (rng.uniform(-14, 14), rng.choice([-1, 1]) * rng.uniform(3.6, 5), s * 0.25), rocks.yaw(rng))

    p = new("Bloques")  # Blocks of the building: one can climb them, by the low one, to shoot from 9 of height.
    for x, y, w, d, h, t in ((-3.4, 1.2, 6.6, 6.0, 5.2, 4), (3.7, 2.2, 6.2, 5.0, 4.6, -9), (1.0, -4.2, 5.4, 4.2, 2.6, 14)):
        q = p.to(x, y, 0, t)
        q.box(stone(rng), -w / 2, -d / 2, -1, w / 2, d / 2, h, 0.3)
        q.box("trav_worn", -w / 2 + 1, -d / 2 + 1, h - 0.05, w / 2 - 1, d / 2 - 1, h + 0.03, solid=False)
    q = p.to(-1.6, 2.0, 5.2, 22)
    q.box("ashlar_worn", -2.4, -2.0, -0.55, 2.4, 2.0, 3.4, 0.28)

    p = new("Bloques bajos")
    for x, y, w, d, h, t in ((-4.6, 0, 6.4, 4.6, 5.6, 6), (2.0, 1.0, 5.2, 4.4, 3.4, -8), (7.4, -0.6, 4.2, 5.4, 6.2, 12)):
        p.to(x, y, 0, t).box(stone(rng), -w / 2, -d / 2, -1, w / 2, d / 2, h, 0.3)

    p = new("Pilar")  # Cover for one.
    p.box("trav_old", -3.0, -3.0, -1, 3.0, 3.0, 1.0, 0.18)
    p.lathe("trav_worn", 0, 0, [(2.7, 1.0), (2.8, 1.5), (2.4, 2.0), (2.2, 2.5)], 16)
    stub(p, rng, 0, 0, 2.2, 2.05, 2.5, 11.4)
    p.collide(-2.0, -2.0, 1, 2.0, 2.0, 11)
    rocks.put(p, "trav_worn", rocks.chip(rng, (2.4, 1.9, 1.7)), (3.9, 2.4, 0.6), rocks.yaw(rng))
    rocks.put(p, "trav_worn", rocks.chip(rng, (1.5, 1.2, 1.1)), (3.0, 4.2, 0.35), rocks.yaw(rng))

    p = new("Empalizada")  # Boards with two slits to look, and shoot, through. 15 long, along x.
    for x in (-7.2, -2.4, 2.4, 7.2):
        p.box("wood_beam", x - 0.4, -0.4, -1.5, x + 0.4, 0.4, 8.6, 0.06)
        p.beam("wood_beam", (x, 0.3, 6.2), (x, 4.0, 0), 0.5)
        p.box("wood_beam", x - 0.5, 3.4, -0.6, x + 0.5, 4.5, 0.35, solid=False)
    for x0, x1, slit in ((-7.2, -2.4, True), (-2.4, 2.4, False), (2.4, 7.2, True)):
        z = 0.15
        while z < 8:
            if slit and 4.2 < z < 5.3:
                z = 5.5
                continue
            h = min(rng.uniform(0.95, 1.3), 4.25 - z if slit and z < 4.2 and z + 1.3 > 4.25 else 9)
            if h > 0.3:
                p.box(("wood_plank", "wood_grey")[rng.integers(2)], x0 - rng.uniform(0, 0.5), -0.72, z, x1 + rng.uniform(0, 0.5), -0.4, z + h - 0.05, 0.04, solid=False)
            z += h
        if slit:
            p.collide(x0, -0.72, 0, x1, -0.35, 4.25)
            p.collide(x0, -0.72, 5.5, x1, -0.35, 8.2)
        else:
            p.collide(x0, -0.72, 0, x1, -0.35, 8.2)

    p = new("Chapas")  # Sheets of iron over a frame, with tyres at their foot. 13 long, along x.
    for x in (-6, -2, 2, 6):
        p.box("steel_frame", x - 0.25, -0.25, -1.5, x + 0.25, 0.25, 7.4, solid=False)
        p.beam("steel_frame", (x, 0.2, 5.6), (x, 3.4, 0), 0.35)
        p.box("concrete_old", x - 0.7, 2.8, -0.5, x + 0.7, 4.2, 0.5, 0.08)
    for i, (x, h, mat) in enumerate(((-4.9, 7.6, "sheet_rust"), (-1.7, 6.7, "sheet_zinc"), (1.6, 7.9, "sheet_teal"), (4.8, 7.0, "sheet_rust"))):
        p.to(x, -0.36 - 0.1 * (i % 2), 0, 0).box(mat, -1.75, -0.07, 0.05, 1.75, 0.07, h, solid=False)
    for z in (1.4, 5.4):
        p.box("steel_frame", -6.4, 0.2, z, 6.4, 0.5, z + 0.35, solid=False)
    p.collide(-6.6, -0.5, 0, 6.6, 0.3, 7.2)
    for x, y, n in ((-5, -2.0, 3), (-1.9, -2.2, 2), (4.6, -2.0, 3)):
        for i in range(n):
            z = i * 1.0
            p.lathe("tyre", x + rng.uniform(-0.1, 0.1), y, [(0.75, z + 0.1), (1.35, z), (1.5, z + 0.25), (1.5, z + 0.75), (1.35, z + 1.0), (0.75, z + 0.9), (0.75, z + 0.1)], 14)
        p.collide(x - 1.3, y - 1.3, -0.5, x + 1.3, y + 1.3, n * 1.0)

    p = new("Barreras")  # Concrete barriers, one behind the other. Low cover.
    for x, y, t in ((-3.6, 0.0, 3), (4.0, 3.2, -6)):
        q = p.to(x, y, 0, t)
        q.prism("concrete_old", [(-1.5, -0.8), (1.5, -0.8), (1.5, 0.5), (0.75, 1.5), (0.5, 3.7), (-0.5, 3.7), (-0.75, 1.5), (-1.5, 0.5)], "x", -5, 5)
        q.collide(-5, -1.5, -0.8, 5, 1.5, 0.9)
        q.collide(-5, -0.7, 0.9, 5, 0.7, 3.7)

    p = new("Caballete")  # Spikes: one does not go through, but sees and shoots through. 11 long, along x.
    p.rod("wood_beam", (-5.6, 0, 1.9), (5.6, 0, 1.9), 0.42, sides=8)
    for i in range(10):
        x = -4.9 + i * 1.09
        e = 1 if i % 2 else -1
        a, b = np.array([x, -e * 1.75, -0.25]), np.array([x, e * 2.1, 4.4])
        p.rod("wood_plank", a, b, 0.24, sides=6)
        p.rod("wood_plank", b, b + (b - a) * 0.2, 0.24, 0.02, sides=6)
    for x in (-5.2, 5.2):
        p.rod("iron_plain", (x - 0.12, 0, 1.9), (x + 0.12, 0, 1.9), 0.5, sides=8)
    p.collide(-5.5, -1.6, 0, 5.5, 1.6, 2.6)

    wrecks.bus(new("Autobús"), rng)
    bridge(new("Arquería"), rng)
    dais(new("Estrado"), rng)


def bag(q, rng):
    """A sack of sand: 2 x 1.2 x 0.9, a bit flattened."""
    n = 10
    rows = ((-1.0, 0.18, 0.5), (-0.78, 0.5, 0.86), (0, 0.6, 1.0), (0.78, 0.5, 0.86), (1.0, 0.18, 0.5))
    pts = []
    for x, y, h in rows:
        for i in range(n):
            a = 2 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            pts.append((x, math.copysign(abs(c) ** 0.7, c) * y, 0.44 + math.copysign(abs(s) ** 0.7, s) * 0.46 * h))
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)[::-1] for j in range(4) for i in range(n)]
    faces += [tuple(range(n))[::-1], tuple(range(4 * n, 5 * n))]
    q.mesh("bag", pts, faces)


def wagon(p, rng):
    """A war wagon that stayed on the field: 15 long, 8.6 high, along x. One shoots from inside, over its side."""
    p.box("wood_beam", -7, -2.2, 2.0, 7, -1.7, 2.7, 0.05, solid=False)
    p.box("wood_beam", -7, 1.7, 2.0, 7, 2.2, 2.7, 0.05, solid=False)
    p.box("wood_plank", -7, -2.9, 2.7, 7, 2.9, 3.05)
    for i in range(7):
        p.box("wood_beam", -6.8 + i * 2.2, -2.95, 2.45, -6.4 + i * 2.2, 2.95, 2.7, solid=False)
    for y, high in ((-2.9, 8.4), (2.9, 6.2)):
        s = 1 if y > 0 else -1
        for i in range(5):
            x = -6.7 + i * 3.35
            p.box("wood_beam", x - 0.25, min(y, y - s * 0.4), 2.5, x + 0.25, max(y, y - s * 0.4), high + 0.3, solid=False)
        z = 3.1
        while z < high - 0.2:
            p.box(("wood_plank", "wood_grey")[rng.integers(2)], -7, min(y, y + s * 0.25), z, 7, max(y, y + s * 0.25), z + 1.0, 0.04, solid=False)
            z += 1.06
        p.collide(-7, min(y, y + s * 0.3), 2.5, 7, max(y, y + s * 0.3), z)
    p.box("sheet_rust", -4.6, -3.24, 3.4, -1.2, -3.14, 7.6, solid=False)
    p.box("sheet_zinc", 0.6, -3.24, 3.9, 4.2, -3.14, 8.0, solid=False)
    p.box("wood_plank", 6.8, -2.9, 3.05, 7.1, 2.9, 7.0)
    for x in (-4.6, 4.6):
        p.rod("iron_plain", (x, -3.7, 2.1), (x, 3.7, 2.1), 0.26, sides=8)
        for y in (-3.75, 3.75):
            s = 1 if y > 0 else -1
            p.rod("wood_beam", (x, y - 0.35, 2.1), (x, y + 0.35, 2.1), 0.6, sides=10)
            n = 18
            for a, b, w, mat in ((1.72, 2.12, 0.24, "wood_beam"), (2.1, 2.24, 0.29, "iron_plain")):
                pts = [(x + r * math.cos(2 * math.pi * i / n), y + e * w, 2.1 + r * math.sin(2 * math.pi * i / n)) for i in range(n) for r, e in ((a, -1), (b, -1), (b, 1), (a, 1))]
                faces = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * ((i + 1) % n) + (j + 1) % 4, 4 * ((i + 1) % n) + j) for i in range(n) for j in range(4)]
                p.mesh(mat, pts, faces)
            for i in range(8):
                a = 2 * math.pi * i / 8
                p.beam("wood_plank", (x + 0.5 * math.cos(a), y, 2.1 + 0.5 * math.sin(a)), (x + 1.78 * math.cos(a), y, 2.1 + 1.78 * math.sin(a)), 0.26, up=(0, 1, 0))
            p.collide(x - 1.9, y - 0.35, -0.3, x + 1.9, y + 0.35, 4.0)
    # Steps to climb in, by its open end.
    for i in range(3):
        p.box("wood_grey", -7.6 - i * 1.1, -1.8, -0.5, -7.0 - i * 1.1 + 0.55, 1.8, 2.3 - i * 0.75, 0.05)
    p.collide(-7, -2.2, 0.0, 7, 2.2, 2.7)
    for x in (-3, 3):  # What is under it is shut: sacks and stones that they piled there.
        rocks.put(p, "core", rocks.chip(rng, (6.4, 3.6, 2.6), 16), (x, 0, 0.8), rocks.yaw(rng, 0.03))


def bridge(p, rng):
    """What is left of an aqueduct: three arches to go through, and a way over them, with steps at both ends."""
    top, hw = 10, 4.2
    for x in (-13, 0, 13):
        q = p.to(x, 0, 0, 90)  # The arches look to -y and y.
        Arc.arch(q, "ashlar_old", -hw, hw, -6.5, 6.5, 0, top - 0.6, 0, 3.7, 4.2, 9, "trav_old", sides=(x == 13, x == -13), top=False)
        for f, way in ((-hw, -1), (hw, 1)):
            Arc.archivolt(q, "trav_worn", f, way, 0, 3.7, 4.2, 0.8, 0.25, 9)
    for x in (-19.5, -6.5, 6.5, 19.5):
        p.box("trav_old", x - 1.5, -hw - 0.6, -1.2, x + 1.5, hw + 0.6, 1.2, 0.12)
        p.box("trav_old", x - 1.1, -hw - 0.4, 1.2, x + 1.1, hw + 0.4, 9.2, 0.1, solid=False)
    p.box("trav_worn", -20.6, -hw - 0.8, top - 0.8, 20.6, hw + 0.8, top - 0.2, 0.15, solid=False)
    p.box("paving", -20, -hw, top - 0.6, 20, hw, top)
    for y in (-hw, hw):  # The parapets, with gaps by which one shoots, or jumps down.
        s = 1 if y > 0 else -1
        for x0, x1, h in ((-19.6, -14.6, 3.4), (-11.4, -5.2, 2.6), (-2.6, 2.6, 4.0), (5.2, 11.4, 2.6), (14.6, 19.6, 3.4)):
            p.box("trav_worn", x0, min(y, y - s * 1.1), top, x1, max(y, y - s * 1.1), top + h, 0.15)
    for e in (-1, 1):
        for i in range(9):
            a, b = sorted((e * (20 + i * 1.7), e * (20 + (i + 1) * 1.7)))
            p.box(stone(rng), a, -3.4 + rng.uniform(-0.3, 0.3), -1, b, 3.4 + rng.uniform(-0.3, 0.3), top - 1 - i, 0.1)
        for y in (-3.9, 3.9):
            a, b = sorted((e * 20, e * 25))
            p.box("ashlar_worn", a, y - 0.6, -1, b, y + 0.6, 9.4, 0.15)
    for x, y in ((-10, -8), (12, 8.4), (3, -7.6), (-20, 7.8)):
        s = rng.uniform(1.4, 2.4)
        rocks.put(p, "ashlar_worn", rocks.chip(rng, (s * 1.4, s, s)), (x, y, s * 0.3), rocks.yaw(rng))


def dais(p, rng):
    """The middle: a platform with an obelisk, that cuts the view from gate to gate. High ground, but open to all sides."""
    r, h = 15, 4
    corner = lambda q, i: (q * math.cos(math.pi * (i + 0.5) / 4), q * math.sin(math.pi * (i + 0.5) / 4))
    p.prism("ashlar_old", [corner(r, i) for i in range(8)], "z", -1.2, h - 0.6)
    p.prism("trav_old", [corner(r + 0.6, i) for i in range(8)], "z", h - 0.6, h - 0.15)
    p.prism("trav_old", [corner(r + 0.7, i) for i in range(8)], "z", -1.0, 0.9)
    p.prism("mosaic", [corner(r + 0.3, i) for i in range(8)], "z", h - 0.15, h)
    f = r * math.cos(math.pi / 8)
    for a in (0, 45, 90, 135):
        q = p.to(0, 0, 0, a)
        s = r * math.sin(math.pi / 8)
        q.collide(-f, -s, -1, f, s, h)
    for e in (-1, 1):  # Steps at the north and at the south; elsewhere one has to jump.
        for i in range(4):
            y0, y1 = sorted((e * (f - 0.2), e * (f + 1.7 * (4 - i))))
            p.box("trav_worn", -5.5, y0, -0.8, 5.5, y1, i + 0.9, 0.08)
        for x in (-6.3, 6.3):
            y0, y1 = sorted((e * (f - 0.6), e * (f + 5)))
            p.box("trav_old", x - 0.8, y0, -1, x + 0.8, y1, 4.8, 0.15)
        x0, x1 = sorted((e * (f - 1.2), e * (f - 3.0)))
        p.box("trav_worn", x0, -4.2, h, x1, 4.2, h + 3.0, 0.2)  # Low cover before each team.
    p.box("trav_old", -4.6, -4.6, h, 4.6, 4.6, h + 1.0, 0.15)
    p.box("marble_dark", -3.9, -3.9, h + 1, 3.9, 3.9, h + 6.0, 0.12)
    p.box("trav_old", -4.4, -4.4, h + 6, 4.4, 4.4, h + 7.0, 0.2)
    z0, z1 = h + 7, h + 22  # It was twice as high: the rest lies at both sides.
    a, b = 2.9, 2.35
    p.hexa("panel_red", [(-a, -a, z0), (a, -a, z0), (a, a, z0), (-a, a, z0)], [(-b, -b, z1), (b, -b, z1 + 3.0), (b, b, z1 + 0.6), (-b, b, z1 - 3.2)])
    rng = np.random.default_rng(8)
    for e in (1, -1):
        q = p.to(0, 0, 0, 0 if e > 0 else 180).to(19.6, 9.5, 0, 63)
        q.hexa("panel_red", [(-5, -1.9, -0.6), (4.4, -1.6, -0.6), (5.2, 1.6, -0.6), (-4.4, 1.9, -0.6)], [(-4.2, -1.9, 3.2), (5.0, -1.6, 2.5), (4.2, 1.6, 2.7), (-5.2, 1.9, 3.5)])
        q.box("bronze", 1.6, -1.85, -0.5, 2.4, 1.85, 3.1, 0.06, solid=False)
        s = np.random.default_rng(3)
        for x, y in ((-7.4, 1.0), (-6.6, -2.0), (7.0, 0.6)):
            rocks.put(q, "panel_red", rocks.chip(s, (1.7, 1.4, 1.2)), (x, y, 0.35), rocks.yaw(s))
    for i, z in enumerate((z0 + 0.6, z0 + 9)):  # Bronze bands that hold it.
        t = a - (a - b) * (z - z0) / (z1 - z0) + 0.14
        p.box("bronze", -t, -t, z, t, t, z + 0.8, 0.06, solid=False)
    for i in range(4):  # Four columns, each broken at its height; turned half a turn they are other two.
        high = (8.0, 3.8)[i % 2]
        x, y = 10.0 * math.cos(math.pi * (i + 0.5) / 2), 10.0 * math.sin(math.pi * (i + 0.5) / 2)
        p.box("trav_old", x - 1.5, y - 1.5, h, x + 1.5, y + 1.5, h + 0.8, 0.1)
        p.lathe("trav_worn", x, y, [(1.3, h + 0.8), (1.35, h + 1.1), (1.1, h + 1.4)], 12)
        stub(p, np.random.default_rng(i % 2 + 5), x, y, 1.1, 1.0, h + 1.4, h + high, 12)
        p.collide(x - 0.95, y - 0.95, h + 0.8, x + 0.95, y + 0.95, h + high)


def sand(k):
    """The sand: it rises a little against the walls and under what stands on it, and waves elsewhere."""
    q = k.of("Arena").ghost()
    spots = [(x * s, y * s) for name, x, y, _ in LAYOUT + BRIDGES for s in (1, -1)]
    n, rings = 120, 34
    pts, faces = [(0, 0, 0.05)], []
    for j in range(1, rings + 1):
        r = (P.FIELD + 1.0) * j / rings
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = r * math.cos(a), r * math.sin(a)
            h = 0.12 + 0.16 * noise.noise((x / 16, y / 16, 0.4)) + 0.07 * noise.noise((x / 5, y / 5, 2.2))
            h += 0.75 * max(0, (r - 103) / 8) ** 2 * (0.7 + 0.5 * noise.noise((x / 9, y / 9, 5))) * (0 if abs(y) < 9 and abs(x) > 90 else 1)
            pts.append((x, y, max(0.0, h)))
    faces += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(rings - 1):
        a, b = 1 + j * n, 1 + (j + 1) * n
        faces += [(a + i, b + i, b + (i + 1) % n, a + (i + 1) % n) for i in range(n)]
    q.mesh("sand", pts, faces)
    k.of("Arena").collide(-P.FIELD, -P.FIELD, -3, P.FIELD, P.FIELD, 0.08)
    rng = np.random.default_rng(31)
    for i in range(130):
        r, a = P.FIELD * math.sqrt(rng.uniform(0.02, 0.92)), rng.uniform(0, 6.283)
        s = rng.uniform(0.2, 0.75)
        rocks.put(q, ("trav_worn", "ashlar_worn")[i % 2], rocks.chip(rng, (s * 1.3, s, s * 0.8), 9), (r * math.cos(a), r * math.sin(a), 0.1 + s * 0.15), rocks.yaw(rng))


def placed():
    """Every obstacle: name, x, y, turn, number."""
    out = [(*c, "0") for c in CENTRE]
    for i, (name, x, y, t) in enumerate(BRIDGES + LAYOUT):
        out += [(name, x, y, t, f"{i + 1}a"), (name, -x, -y, t + 180, f"{i + 1}b")]
    return out


def build(k):
    props(k.store)
    sand(k)
    for name, x, y, t, number in placed():
        k.of("Obstáculos").put(name, x, y, 0, t, 1, f"Obstacle{number}")
