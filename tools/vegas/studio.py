"""Silver Mesa Studios: three stages with their sets, a street of fronts, offices, costumes and the water tower. Its frame: 360 by 136, north up;
its gate looks to Mirage Street, in the east."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell
import turret as T

LOT = P.LOTS["studio"]
ROAD = (62, 80)  # From the gate to the west, in y.
CEIL = 36.0


def library(store):
    if "MovieCamera" in store.props:
        return
    p = kit.prop(store, "MovieCamera")
    g = p.ghost()
    for a in (90, 210, 330):
        t = math.radians(a)
        g.beam("steel_dark", (0, 0, 4.2), (2 * math.cos(t), 2 * math.sin(t), 0), 0.22)
    g.box("steel_dark", -0.5, -0.9, 4.2, 0.5, 1.3, 4.5)
    g.box("enamel_dark", -0.7, -1.2, 4.5, 0.7, 1.4, 6.1)
    g.rod("enamel_dark", (0, -1.2, 5.3), (0, -2.4, 5.3), 0.45, 0.6, 12)
    g.rod("window_dark", (0, -2.35, 5.3), (0, -2.45, 5.3), 0.5, 0.5, 12)
    for y in (-0.3, 1.1):
        g.rod("steel_grey", (-0.4, y, 6.8), (0.4, y, 6.8), 0.85, 0.85, 14)
    p.collide(-0.9, -1.4, 0, 0.9, 1.4, 6.4)
    p = kit.prop(store, "DirectorChair").ghost()
    for x in (-1.1, 1.1):
        p.beam("ply", (x, -0.9, 0), (x, 0.9, 2), 0.2)
        p.beam("ply", (x, 0.9, 0), (x, -0.9, 2), 0.2)
        p.box("ply", x - 0.12, -1, 2.9, x + 0.12, 0.9, 3.1)
        p.box("ply", x - 0.12, 0.7, 2, x + 0.12, 0.9, 4.9)
    p.box("cloth_blue", -1.1, -0.9, 2, 1.1, 0.9, 2.15)
    p.box("cloth_blue", -1.1, 0.72, 3.5, 1.1, 0.88, 4.8)
    p = kit.prop(store, "FilmLight")
    g = p.ghost()
    for a in (90, 210, 330):
        t = math.radians(a)
        g.beam("steel_dark", (0, 0, 2), (1.6 * math.cos(t), 1.6 * math.sin(t), 0), 0.16)
    g.rod("steel_dark", (0, 0, 1), (0, 0, 8), 0.14, sides=6)
    g.hexa("enamel_dark", [(-0.8, -1.5, 7.6), (0.8, -1.5, 7.6), (0.8, 0.9, 8), (-0.8, 0.9, 8)], [(-0.8, -1.5, 9.4), (0.8, -1.5, 9.4), (0.8, 0.9, 9.2), (-0.8, 0.9, 9.2)])
    g.box("tube_off", -0.65, -1.56, 7.8, 0.65, -1.5, 9.2)
    for e in (-1, 1):
        g.box("enamel_dark", min(e * 0.8, e * 1.7), -1.9, 7.7, max(e * 0.8, e * 1.7), -1.8, 9.3)
    p.collide(-0.4, -0.4, 0, 0.4, 0.4, 9)


def stage(k, n, w, d, skin, flip=False):
    """A stage: a great room without windows, with its gate to the road, a walkway below the roof and the lamps that hang from it.
    Its frame has the gate in the south; flip: it is turned already by who calls."""
    s = shell.Shell(k, w, d, (0, CEIL + 2), skin, 1.2, 700 + n)
    r = s.room(1, f"Foro {n}", 0, 0, w, d, "foam_wall", "floor_stage", "ceil_dark", (0, 0), skirt=None)
    s.door(1, "x", 0, 20, 20, 20, None, trim="steel_dark")
    s.door(1, "x", 0, w - 10, 5.6, 9, "DoorGrey", 75)
    s.door(1, "y", w, 14, 5.6, 9, "DoorGrey", 70)
    s.build("roof_tar", 3)
    g = k.ghost()
    # The leaf of its gate, on its rail
    g.box("steel_dark", 6, -1.9, 20.6, 54, -1.3, 21.4)
    k.box("cladding", 31, -1.9, 0.3, 51.4, -1.4, 20.5)
    for i in range(4):
        g.box("steel_dark", 31.2 + i * 6.6, -2.1, 0.3, 31.8 + i * 6.6, -1.9, 20.5)
    f = k.to(41.3, -2.2)
    f.ghost().rod("enamel_cream", (0, 0.1, 11), (0, -0.1, 11), 6, 6, 28)
    f.ghost().to(0, -0.12).text("enamel_red", str(n), 0, 0, 8.2, 7.4, font="COOPER")
    for x in (w - 10,):  # The lamp that says that they are filming
        k.ghost().box("steel_dark", x - 1.6, -1.2, 11, x + 1.6, -0.6, 12.6)
        k.ghost().box("neon_red" if n == 2 else "enamel_red", x - 1.4, -1.3, 11.2, x + 1.4, -1.2, 12.4)
    for i in range(int(w // 15)):  # Buttresses of its walls
        for y0, y1 in ((-0.9, 0), (d, d + 0.9)):
            if y0 < 0 and i * 15 + 3 < 56:
                continue
            x = i * 15 + 3
            if abs(x - (w - 10)) > 4:
                k.box(skin, x, y0, 0, x + 1.6, y1, CEIL)
    c = s.inside(r)
    z, a, b = 24.0, w - 2.4, d - 2.4
    for x0, y0, x1, y1 in ((0, 0, a, 4), (0, b - 4, a, b), (0, 4, 4, b - 4), (a - 4, 4, a, b - 4), (a / 2 - 2, 4, a / 2 + 2, b - 4)):
        c.box("grate", x0, y0, z - 0.4, x1, y1, z)
    for x0, x1 in ((4, a / 2 - 2), (a / 2 + 2, a - 4)):
        for p, q in (((x0, 4), (x1, 4)), ((x1, 4), (x1, b - 4)), ((x1, b - 4), (x0, b - 4)), ((x0, b - 4), (x0, 4))):
            if (p[0], q[0]) == (a - 4, a - 4):  # By where one arrives from the ladder
                parts.rail(c, [p, (p[0], b - 12)], z, 3.4, "steel_dark", 2, 8)
                parts.rail(c, [(p[0], b - 7), q], z, 3.4, "steel_dark", 2, 8)
            else:
                parts.rail(c, [p, q], z, 3.4, "steel_dark", 2, 8)
    parts.ladder(c, a - 4.4, b - 9.5, 0, z, -90, False, "steel_dark")
    for x in np.arange(8, a, 14):
        for y in (2, b - 2):
            c.ghost().rod("steel_dark", (x, y, z), (x, y, CEIL + 1), 0.16, sides=5)
    for i, x in enumerate(np.arange(10, a - 6, 9)):
        c.ghost().rod("steel_dark", (x, 4.4, z - 0.6), (x, b - 4.4, z - 0.6), 0.14, sides=5) if i % 2 else None
        for y in (3.2, b - 3.2):
            c.put("SpotOn" if (i + n) % 5 == 0 else "Spot", x, y, z - 0.4, 0 if y > 10 else 180)
    shell.loot(c, "MilitaryCrate", a / 2, 2.2, z, 0)
    shell.loot(c, "AmmoBox", 2, b - 8, z, 80)
    return s, r, c


def sky(c, x0, x1, z1, color="paper_night"):
    """A painted sky at the back (north)."""
    c.box("steel_dark", x0, 0.5, 0, x1, 0.8, z1)
    c.ghost().box(color, x0, 0.38, 0.1, x1, 0.5, z1)


def moon(k):
    """One: a moon of plaster with its rocket."""
    s, r, c = stage(k, 1, 92, 52, "stucco_old")
    f = c.to(0, 45.0)
    sky(f, 4.6, 62, 22)
    rng = np.random.default_rng(4)
    for _ in range(46):
        x, z = rng.uniform(6, 61), rng.uniform(3, 21)
        f.ghost().rod("bulb" if rng.random() < 0.5 else "bulb_off", (x, 0.38, z), (x, 0.25, z), rng.uniform(0.1, 0.22), sides=6)
    f.ghost().rod("enamel_teal", (46, 0.36, 14), (46, 0.1, 14), 5, 5, 28)
    f.ghost().rod("enamel_cream", (44.4, 0.12, 15.6), (44.4, 0.02, 15.6), 1.8, 1.8, 16)
    holes = [(17, 27, 6), (38, 20, 4.4), (10, 38, 4), (40, 36, 5.4)]

    def height(x, y):
        h = 1.1 + 0.5 * math.sin(x * 0.31) * math.cos(y * 0.27)
        for a, b, q in holes:
            t = math.hypot(x - a, y - b) / q
            h += 1.5 * math.exp(-((t - 1) * 3.2) ** 2) - (0.9 if t < 0.9 else 0)
        edge = min(x - 6, 62 - x, y - 15, 45 - y) / 5
        return max(0.0, h * min(1, max(0, edge)))

    shapes.heap(c, "cement", (6, 15, 62, 45), height, 2.4, 6, 0.05, 0.0)
    t = c.to(52, 29, 0.3)
    T.turret(t, 5.4, (), 14, "enamel_cream", "steel_grey", ((9, 0, 4.6, 8),), ((0, 7, 2, 2.4, 0), (4, 7, 2, 2.4, 0), (7, 7, 2, 2.4, 0)), floor="steel_grey", trim="enamel_red", ladder=False)
    T.cone(t, 5.8, 14, 8, "enamel_red", ball=False)
    for i in range(3):  # Its fins
        q = t.to(0, 0, 0, 30 + i * 120)
        q.prism("enamel_red", [(5.2, 9), (9.6, 2), (9.8, -0.4), (8.4, -0.4), (5.2, 3)], "y", -0.4, 0.4)
    t.put("HangarConsole", 0, 2.3, 0)
    shell.loot(t, "AmmoBox", -3.4, -1.2, 0, 90)
    for x, y, yaw, n in ((26, 12, 190, "MovieCamera"), (40, 11, 160, "MovieCamera"), (18, 12, 200, "FilmLight"), (47, 11.4, 150, "FilmLight"), (31, 10, 180, "DirectorChair"), (35, 9.4, 170, "DirectorChair")):
        c.put(n, x, y, 0, yaw)
    for x, y, n, yaw in ((74, 34, "FlightCase", 10), (77, 38, "FlightCase", 80), (80, 12, "CostumeRail", 90), (70, 44, "CratePile", 0), (67, 12, "WireCoil", 30)):
        c.put(n, x, y, 0, yaw)
    shell.loot(c, "ToolCart", 66, 34, 0, 0)
    shell.loot(c, "WoodenCrate", 84, 30, 0, 20)


def home(k):
    """Two: the living room of a comedy, with its kitchen and its public."""
    s, r, c = stage(k, 2, 92, 52, "stucco_old")
    g = c.to(8, 26)  # The set: 54 by 17, open to the south
    h = 11
    for p, q, holes, mat in (((0, 17), (54, 17), [(8, 13.4, 0, 9), (22, 30, 4, 9), (42, 48, 4, 8.4)], "paper_pink"), ((0, 0), (0, 17), [], "paper_teal"), ((34, 5), (34, 17), [(3, 8, 0, 9)], "paper_cream"), ((54, 17), (54, 0), [(5, 10.4, 0, 9)], "paper_cream")):
        g.wall(mat, p, q, 0, h, 0.5, holes)
    g.ghost().box("parquet", 0, 0, 0.02, 34, 17, 0.08)
    g.ghost().box("tile_teal", 34, 0, 0.02, 54, 17, 0.08)
    for x in np.arange(3, 54, 8):  # What holds it from behind
        if not 7 < x < 14.4:
            g.ghost().beam("ply", (x, 17.3, h - 1), (x, 21, 0.1), 0.4)
    g.ghost().box("cloth_green", 10, 1, 0.1, 30, 12, 0.14)
    for n, x, y, yaw in (("Couch", 20, 7, 180), ("Armchair", 11, 6, 120), ("CoffeeTable", 20, 2.9, 0), ("FloorLamp", 28.6, 12, 0), ("Bookcase", 18, 16.6, 0), ("Plant", 4, 14, 0), ("Painting1", 3.6, 16.7, 0)):
        if n == "Couch":
            yaw = 0
        g.put(n, x, y, 5.5 if n == "Painting1" else 0.1, yaw)
    g.to(50, 16.7).put("Fridge", 0, 0, 0.1)
    g.put("KitchenSink", 42.5, 16.6, 0.1)
    g.put("RoundTable", 44, 6, 0.1)
    for a in (40, 160, 280):
        g.to(44, 6, 0.1, a).put("DinerChair", 0, 2.9)
    shell.loot(g, "Locker", 36, 15.4, 0.1, 0)
    shell.loot(g, "WoodenCrate", 31, 2.2, 0.1, 12)
    f = c.to(0, 46.5)
    sky(f, 6, 64, 15, "enamel_teal")
    for x, yaw, n in ((18, 170, "MovieCamera"), (34, 185, "MovieCamera"), (50, 195, "MovieCamera"), (26, 175, "FilmLight"), (43, 185, "FilmLight")):
        c.put(n, x, 21, 0, yaw)
    for i in range(3):  # The public, in steps, at the east
        x = 70 + i * 5
        c.box("floor_stage", x, 8, 0, x + 5, 38, 1.2 * (i + 1))
        for j in range(3):
            c.to(x + 3.2, 13.6 + j * 9.6, 1.2 * (i + 1), -90).put("PlasticSeats", 0, 0) if (i, j) != (1, 2) else None
    N.letters(c.to(0, 4.2), "APPLAUSE", 40, 19, 2.6, "red", "ROCK", 0.9, 2, y=0)
    c.ghost().box("enamel_dark", 31, 4.3, 18.4, 49, 4.8, 22.4)
    c.put("DirectorChair", 30, 17, 0, 180)
    c.put("DirectorChair", 38, 16.4, 0, 200)
    shell.loot(c, "AmmoBox", 64, 42, 0, 30)


def town(k):
    """Three: a city of a few palms of height, its monster of rubber and a green wall."""
    s, r, c = stage(k, 3, 84, 50, "stucco_old")
    w = 81.6
    c.box("steel_dark", 4.6, 41.6, 0, 66, 42.2, 21)  # The green cyclorama
    c.ghost().box("p_green", 4.6, 41.4, 0, 66, 41.6, 21)
    c.ghost().box("p_green", 4.6, 36, 0.02, 66, 41.4, 0.1)
    rng = np.random.default_rng(12)
    c.box("floor_stage", 8, 13, 0, 62, 36, 1.2)
    c.ghost().box("asphalt", 8.4, 13.4, 1.2, 61.6, 35.6, 1.26)
    g = c.to(0, 0, 1.26)
    for i in range(8):
        for j in range(4):
            x, y = 10.4 + i * 6.4, 15 + j * 5.4
            if (i, j) in ((3, 1), (4, 1), (3, 2), (4, 2), (5, 2)):
                if rng.random() < 0.8:
                    shell.debris(g, x, y, x + 4, y + 3.6, 5, i * 9 + j, "core", (0.3, 1.0))
                continue
            h = rng.uniform(2.4, 7.4) * (1.25 if j > 2 else 0.9)
            m = ("tower_white", "tower_pink", "stucco_teal", "clad_light", "stucco_yellow")[int(rng.integers(5))]
            g.box(m, x, y, 0, x + 4.4, y + 3.6, h)
            for z in np.arange(0.8, h - 0.5, 1.1):  # Its windows, a band for each floor
                g.ghost().box("bulb" if rng.random() < 0.12 else "window_dark", x + 0.3, y - 0.04, z, x + 4.1, y, z + 0.55)
                g.ghost().box("window_dark", x - 0.04, y + 0.3, z, x, y + 3.3, z + 0.55)
                g.ghost().box("window_dark", x + 4.4, y + 0.3, z, x + 4.44, y + 3.3, z + 0.55)
    monster(c.to(34.6, 25.6, 1.3, 20))
    for x, y, yaw, n in ((20, 9, 190, "MovieCamera"), (36, 8.6, 180, "MovieCamera"), (28, 9, 180, "FilmLight"), (48, 9, 165, "FilmLight"), (42, 8.4, 180, "DirectorChair")):
        c.put(n, x, y, 0, yaw)
    for x, y, n, yaw in ((76, 7, "FlightCase", 90), (72, 26, "Workbench", 90), (70, 9, "CratePile", 0), (6.5, 24, "WireCoil", 90)):
        c.put(n, x, y, 0, yaw)
    shell.loot(c, "ToolCart", 70, 34, 0, 20)
    shell.loot(c, "WoodenCrate", 77, 20, 0, 40)


def monster(k):
    """A lizard of green rubber that stands over the little city. One can see the seam of its back."""
    g = k.ghost()

    def tube(mat, path, flat=1.0):
        """A round skin along a path of (point, radius)."""
        n, rings = 12, []
        pts = [np.array(p, float) for p, _ in path]
        for i, (p, (_, r)) in enumerate(zip(pts, path)):
            d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            d /= np.linalg.norm(d)
            side = np.cross(d, (1.0, 0, 0))
            side /= np.linalg.norm(side)
            rings.append([p + np.array((1.0, 0, 0)) * math.cos(t) * r * flat + side * math.sin(t) * r for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])
        faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(path) - 1) for j in range(n)]
        v = [tuple(q) for ring in rings for q in ring]
        shell.both(k, mat, v, faces)

    tube("foam_green", [((0, 15, 0.5), 0.15), ((0, 11, 0.9), 0.7), ((0, 7, 1.9), 1.5), ((0, 3.4, 4.2), 2.5), ((0, 0.8, 6.6), 3.1), ((0, -0.6, 9.4), 2.8), ((0, -0.9, 12.0), 1.9), ((0, -1.4, 14), 1.5), ((0, -2.2, 15.4), 1.7)])
    tube("foam_green", [((0, -0.6, 15.9), 0.9), ((0, -1.8, 16.0), 1.8), ((0, -3.6, 15.9), 1.5), ((0, -5.8, 15.5), 1.0), ((0, -6.4, 15.4), 0.5)], 0.95)
    tube("foam_green", [((0, -1.8, 14.5), 1.0), ((0, -3.6, 13.9), 1.0), ((0, -5.4, 13.5), 0.6), ((0, -5.8, 13.4), 0.2)], 1.1)
    for e in (-1, 1):
        g.ball("bulb", e * 1.25, -3.1, 16.7, 0.42, 8, 6)
        for i in range(5):
            g.beam("enamel_cream", (e * (0.9 - i * 0.06), -3.4 - i * 0.55, 14.9), (e * (0.9 - i * 0.06), -3.45 - i * 0.55, 14.4), 0.2, 0.2)
        tube("foam_green", [((e * 2.1, 0.8, 6.0), 1.7), ((e * 2.5, -0.6, 3.6), 1.3), ((e * 2.5, 0.2, 1.6), 0.9), ((e * 2.5, 0.1, 0.3), 1.0)])
        tube("foam_green", [((e * 2.5, 0.6, 0.45), 0.5), ((e * 2.5, -1.2, 0.45), 0.5), ((e * 2.5, -2.6, 0.3), 0.3)], 2.2)
        tube("foam_green", [((e * 2.1, -1.0, 11.4), 0.8), ((e * 2.9, -2.6, 10.4), 0.6), ((e * 2.7, -4.4, 11.0), 0.42)])
        for q in (-0.4, 0, 0.4):
            g.beam("enamel_cream", (e * 2.7 + q, -4.4, 11.0), (e * 2.7 + q * 1.3, -5.2, 10.7), 0.16)
    for i, (y, z, h) in enumerate(((-0.1, 15.8, 1.0), (0.9, 13.0, 1.4), (2.1, 11, 1.7), (3.6, 8.9, 1.9), (5.6, 5.6, 1.6), (8, 3.0, 1.2), (10.6, 1.5, 0.8))):
        g.prism("cloth_yellow", [(y - 0.9, z - 0.4), (y + 0.9, z - 0.9), (y + 1.0, z + h)], "x", -0.14, 0.14)
    k.collide(-3, -2.4, 0, 3, 4.5, 9)
    k.collide(-1.9, -6, 9, 1.9, 1.5, 17.4)


def street(k):
    """A street that has only fronts: behind them there are boards, and a walkway."""
    k = k.of("Silver Mesa calle")
    x0, x1, mid = 112, 202, 30
    parts.plate(k, "asphalt", x0, mid - 9, x1, mid + 9, -0.02, 0.05)
    for y0, y1 in ((mid - 14, mid - 9), (mid + 9, mid + 14)):
        k.box("sidewalk", x0, y0, 0, x1, y1, 0.5)
    fronts = (
        (((18, 20, "board_wall", "SALOON", "amber"), (14, 16, "board_red", "BANK", "lime"), (22, 24, "board_wall", "GENERAL STORE", "red"), (16, 18, "board_white", "BARBER", "cyan"), (18, 21, "board_red", "HOTEL", "pink")), mid + 14, 0),
        (((20, 28, "stucco_pink", "BAKERY", "amber"), (18, 33, "stucco_yellow", "BOOKS", "cyan"), (22, 27, "stucco_teal", "FLOWERS", "pink"), (26, 35, "stucco_night", "GRAND CINEMA", "violet")), mid - 14, 180),
    )
    for row, (houses, y, yaw) in enumerate(fronts):
        f = k.to(x0 if yaw == 0 else x1, y, 0.0, yaw)
        x = 1.0
        for i, (w, h, mat, words, color) in enumerate(houses):
            q = f.to(x, 0)
            low = [(w / 2 - 2.6, w / 2 + 2.6, 0, 9)]
            high = [(a, a + 3.6, b, b + 5) for b in np.arange(13.6, h - 6, 8) for a in np.arange(2, w - 4, (w - 7.6) / max(1, int(w // 8) - 0) if w > 12 else 6)]
            q.wall(mat, (0, 0), (w, 0), 0, h, 0.7, low + [(1.6, w / 2 - 3.8, 2.6, 8.4), (w / 2 + 3.8, w - 1.6, 2.6, 8.4)] + high)
            g = q.ghost()
            parts.frame(q.to(w / 2, 0), 5.2, 9, 0.9, "wood_dark", t=0.35)
            q.put("DoorWood", w / 2 - 2.5, 0, 0, -70 - i * 8, 0.92, tag="door")
            for a, b, c, d in high:
                g.box("window_dark" if (i + int(a)) % 3 else "glass", a, 0.05, c, b, 0.15, d)
                g.box("wood_dark", a - 0.3, -0.7, c - 0.4, b + 0.3, 0.4, c)
            g.box("wood_dark", 0, -0.9, h - 0.6, w, 0.5, h + 0.4)
            if row == 0 and i != 1:  # A porch
                g.hexa("roof_sheet", [(0.3, -5, 10.2), (w - 0.3, -5, 10.2), (w - 0.3, -0.3, 11.4), (0.3, -0.3, 11.4)], [(0.3, -5, 10.5), (w - 0.3, -5, 10.5), (w - 0.3, -0.3, 11.7), (0.3, -0.3, 11.7)])
                for a in (0.9, w - 0.9):
                    q.box("beam_wood", a - 0.3, -4.9, 0.5, a + 0.3, -4.3, 10.3)
            size = min(2.4, (w - 2) / len(words) * 1.25)
            N.letters(q.to(0, -0.5), words, w / 2, 11.9 if row == 0 else 10.2, size, color, "PLAYBILL" if row == 0 else "BROADWAY", 0.6, i, y=0)
            for a in (1, w - 1):  # What holds it
                g.beam("ply", (a, 0.5, h - 2), (a, 8.4, 0.1), 0.45)
                g.beam("ply", (a, 0.5, h / 2), (a, 5.0, 4.4), 0.35)
            x += w + 0.4
        if row == 1:  # Behind the cinema one goes up to its windows
            q = f.to(x - 26.4, 0.4)
            q.box("floor_wood", 1.6, 0.2, 12.6, 24.4, 4.6, 13)
            for a in (1.8, 13, 24.2):
                q.box("ply", a - 0.3, 4.1, 0, a + 0.3, 4.6, 12.6)
            parts.rail(q, [(1.6, 0.3), (1.6, 4.5), (17.6, 4.5)], 13, 3.3, "ply", 2, 6)
            parts.rail(q, [(20.4, 4.5), (24.4, 4.5), (24.4, 0.3)], 13, 3.3, "ply", 2, 6)
            parts.ladder(q.to(19, 4.9, 0), 0, 0, 0, 13, 180, False, "ply")
            shell.loot(q, "AmmoBox", 5, 2.4, 13, 20)
    for x, y, n, yaw in ((130, mid + 11, "Barrel", 0), (133, mid + 11.6, "Barrel", 0), (141, mid - 11, "PlazaBench", 180), (186, mid + 2, "Wagon0", 84), (168, mid + 3, "FloodMast", 0), (122, mid - 4, "MovieCamera", 250), (118, mid - 2, "DirectorChair", 240)):
        k.put(n, x, y, 0.5 if abs(y - mid) > 9 else 0.05, yaw)
    for x, y, n, yaw in ((145, mid + 11.6, "WoodenCrate", 10), (172, mid + 19, "MilitaryCrate", 60), (140, mid - 18, "WoodenCrate", 30)):
        shell.loot(k, n, x, y, 0.5 if abs(y - mid) < 14 else 0, yaw)


def offices(k):
    """Three floors: reception, those that write, those that cut the films and a small room to see them."""
    w, d = 58, 46
    k = k.to(290, 6, P.KERB).of("Silver Mesa oficinas")
    s = shell.Shell(k, w, d, (0, 14, 28, 42), lambda n, side: ("stucco_night", "tower_white", "tower_white")[n - 1], 1.0, 720)
    s.stairwell(0, d - 23, 1, 3, "paper_white", "Escalera", True, skin="tower_white")
    lobby = s.room(1, "Recepción del estudio", 12, 0, w, 24, "paper_teal", "marble_floor", "ceil", (3, 1), "Globe", dado="panel_wood")
    post = s.room(1, "Correo", 0, 0, 12, d - 23, "paper_cream", "lino", "ceil", (1, 1), "Downlight")
    see = s.room(1, "Sala de proyección", 12, 24, w, d, "velvet_violet", "carpet_wine", "ceil_dark", (2, 1), "Downlight", dark=0.5)
    s.door(1, "y", w, 12, 9, 10, "GlassDoorSlim", 75, True, trim="gold_old")
    s.door(1, "y", 12, 12, 6, 9.2, None, trim="gold_old")
    s.door(1, "x", d - 23, 6, 5.6, 9.2, None, trim="wood_dark")
    s.door(1, "x", 24, 46, 7, 9.4, "DoorWood", 75, True, trim="gold_old")
    s.door(1, "x", d, 20, 5.6, 9, "DoorGrey", 70)
    for n in (2, 3):
        s.room(n, f"Pasillo {n}", 0, 0, 12, d - 23, "paper_cream", "carpet_sand", "ceil", (1, 1), "Downlight")
        s.door(n, "x", d - 23, 6, 5.6, 9.2, None, trim="wood_dark")
        s.window(n, "y", 0, 11, 7, 6, 3.4, 1, 2, 1)
    a = s.room(2, "Guionistas", 12, 0, w, 23, "paper_gold", "carpet_old", "ceil", (3, 1), "Downlight")
    b = s.room(2, "Montaje", 12, 23, w, d, "foam_wall", "carpet_blue", "ceil_dark", (2, 1), "Downlight", dark=0.5)
    e = s.room(3, "Despacho de la directora", 12, 0, w, 27, "panel_wood", "parquet", "ceil", (2, 1), "Globe")
    m = s.room(3, "Sala de juntas", 12, 27, w, d, "paper_cream", "carpet_teal", "ceil", (2, 1), "Downlight")
    s.door(2, "y", 12, 12, 5.6, 9.2, "DoorWood", 70)
    s.door(2, "x", 23, 40, 5.6, 9.2, "DoorWood", 75)
    s.door(3, "y", 12, 12, 5.6, 9.2, "DoorWood", 70)
    s.door(3, "x", 27, 40, 5.6, 9.2, "DoorWood", 75)
    for n in (1, 2, 3):
        s.row(n, "x", 0, 14, w - 2, 4, w=8, h=7, sill=3)
        if n > 1:
            s.row(n, "y", w, 2, d - 2, 4, w=8, h=7, sill=3)
            s.row(n, "x", d, 14, w - 2, 3, w=8, h=6, sill=3.4) if n == 3 else None
    s.build("roof_tar", 3)
    c = s.inside(lobby)
    c.put("Reception", 14, 16, 0, 0)
    c.put("LobbySofa", 31, 12)
    for q in ((3, 3), (42, 3)):
        c.put("PotPalm", *q)
    for i, x in enumerate((8, 20)):
        fit.put(s, lobby, "N", x, f"Painting{i}", z=6)
    fit.loot(s, lobby, "W", 20, "FilingCabinet")
    fit.rubble(s, lobby, 3, 12, "ceil")
    fit.put(s, post, "W", 8, "GearShelf")
    fit.loot(s, post, "S", 6, "Locker")
    c = s.inside(see)
    c.ghost().box("enamel_dark", 0.3, 3, 3, 0.6, 17, 11.4)
    c.ghost().box("tower_white", 0.6, 3.5, 3.4, 0.7, 16.5, 11)
    for i in range(3):
        c.to(14 + i * 7, 10.2, 0, -90).put("TheatreSeats", 0, 0)
    c.put("FilmProjector", 40, 10, 0, -90)
    fit.loot(s, see, "N", 38, "BunkChest")
    for x in (9, 22, 35):
        fit.free(s, a, x, 12, "OfficeDesk", 0)
        fit.free(s, a, x + 0.6, 9.2, "Chair", 160 + x)
    fit.put(s, a, "E", 6, "Bookcase")
    fit.put(s, a, "N", 8, "Whiteboard")
    fit.loot(s, a, "N", 18, "FilingCabinet")
    fit.loot(s, a, "E", 15, "WallMedkit")
    for x in (10, 20):
        fit.put(s, b, "N", x, "Workstation", off=1.8)
    fit.put(s, b, "N", 32, "ReelShelf")
    fit.put(s, b, "W", 10, "ReelShelf")
    fit.free(s, b, 36, 10, "FilmProjector", 90)
    fit.loot(s, b, "E", 15, "WeaponCabinet")
    fit.free(s, e, 24, 17, "ChiefDesk", 0)
    fit.free(s, e, 24, 20.4, "Chair", 10)
    fit.put(s, e, "N", 8, "Bookcase")
    fit.put(s, e, "E", 20, "Couch")
    fit.free(s, e, 41, 4, "PotPalm")
    fit.loot(s, e, "S", 5, "WeaponCabinet")
    fit.free(s, m, 20, 9, "MeetingTable")
    for i in range(5):
        for y, yaw in ((4.0, 180), (14.0, 0)):
            if (i, yaw) != (2, 0):
                fit.free(s, m, 12 + i * 4, y, "Chair", yaw + i * 5)
    fit.loot(s, m, "E", 4, "Locker")
    fit.rubble(s, m, 8, 12, "ceil")
    z = k.to(0, 0, 42)
    shell.loot(z, "MilitaryCrate", 30, 10, 0, 15)
    z.put("AirUnit", 40, 34)
    z.put("Sandbags", 52, 20, 0, 90)
    f = k.to(w, d / 2, 0, 90)
    N.letters(f, "SILVER MESA", 0, 46.6, 4.4, "white", "BROADWAY", 0.8, 5, y=0.4)
    f.ghost().box("steel_dark", -20, 0.6, 45.6, 20, 1.0, 46.2)
    for x in (-18, 0, 18):
        f.ghost().beam("steel_dark", (x, 0.8, 42), (x, 0.8, 51), 0.35)


def wardrobe(k):
    """What they wore and what they used."""
    w, d = 66, 50
    k = k.to(222, 84, P.KERB).of("Silver Mesa utilería")
    s = shell.Shell(k, w, d, (0, 20), "cladding_old", 1.0, 730)
    hall = s.room(1, "Utilería", 0, 0, 40, d, "metro_wall", "epoxy_dark", "ceil_dark", (2, 3), "Downlight")
    robe = s.room(1, "Vestuario", 40, 0, w, 28, "paper_pink", "floor_wood", "ceil", (1, 2), "Globe")
    make = s.room(1, "Maquillaje", 40, 28, w, d, "tile_white", "tile_floor", "ceil", (1, 1), "Downlight", skirt=None)
    s.door(1, "x", 0, 14, 14, 15, None, trim="steel_dark")
    s.door(1, "x", 0, 53, 6, 9.2, "DoorWhite", 70)
    s.door(1, "y", 40, 20, 6, 9.2, None)
    s.door(1, "x", 28, 46, 6, 9.2, "DoorWhite", 75)
    s.door(1, "y", w, 40, 5.6, 9.2, "DoorWhite", 70)
    s.window(1, "y", w, 14, 12, 7, 3, 1, 3, 1)
    s.build("roof_tar", 2.6)
    c = s.inside(hall)
    for i, y in enumerate((16, 27, 38)):
        for x in (8, 20):
            c.put("Rack", x, y)
    for x, y, n, yaw in ((32, 14, "DirectorChair", 20), (33, 24, "RocketRide", 40), (32, 33, "PhoneBox", 180), (6, 46, "DrumSet", 180), (32, 42, "Jukebox", 0), (26, 46, "Barrel", 0), (5, 6, "Cactus", 0), (29, 6, "FlagStand", 0)):
        c.put(n, x, y, 0, yaw)
    shell.loot(c, "BunkChest", 15, 46, 0, 0)
    fit.loot(s, hall, "E", 8, "ToolCart")
    fit.loot(s, hall, "W", 32, "Locker")
    c = s.inside(robe)
    for i, (x, y) in enumerate(((8, 8), (8, 14), (8, 20), (18, 8), (18, 14))):
        c.put("CostumeRail", x, y, 0, (0, 8, -5, 3, 0)[i])
    c.put("HatStand", 21, 21)
    fit.put(s, robe, "S", 20, "ShoeRack")
    fit.loot(s, robe, "N", 18, "BunkChest")
    for x in (10, 16, 21.5):
        fit.put(s, make, "N", x, "MakeupTable")
        s.inside(make).put("BarStool", x, 15.6)
    fit.loot(s, make, "W", 15, "WallMedkit")
    fit.put(s, make, "S", 18, "Couch")
    N.letters(k.to(0, -0.9), "COSTUMES & PROPS", 42, 13.4, 2.6, "amber", "BROADWAY", 0.7, 9, y=0)
    k.ghost().box("enamel_dark", 23.6, -0.9, 12.6, 61, -0.6, 17.4)
    parts.ladder(k, w + 1.1, 25, 0, 20, 90, True, "steel_dark")
    shell.loot(k.to(0, 0, 20), "AmmoBox", 50, 20, 0, 40)
    k.put("Container1", -7, 26, -P.KERB, 90)


def water(k):
    """The tower of the water, that is seen from all the city. Its ladder goes up to the walkway."""
    k = k.of("Silver Mesa torre de agua").to(224, 30)
    shapes.lattice(k, 11, 8, 0, 62, 4, ("steel_dark", "steel_dark"), 1.1, 0.35)
    for x in (-11, 11):
        for y in (-11, 11):
            k.box("core", x - 2, y - 2, -0.3, x + 2, y + 2, 1)
            e = (math.copysign(1, x), math.copysign(1, y))
            for i in range(4):
                h = 11 - 3 * (i + 0.5) / 4
                k.collide(e[0] * h - 0.9, e[1] * h - 0.9, i * 15.5, e[0] * h + 0.9, e[1] * h + 0.9, (i + 1) * 15.5)
    g = k.ghost()
    shapes.ring(g, "grate", 0, 0, 0.5, 15, 61.6, 62, 24)
    for i in range(12):
        k.to(0, 0, 0, i * 30).collide(0 if i % 3 == 0 else 7, -4, 61.4, 15, 4, 62) if i != 9 else k.to(0, 0, 0, i * 30).collide(7, -4, 61.4, 12.6, 4, 62)
        k.to(0, 0, 0, i * 30).ghost().beam("steel_dark", (8, 0, 58), (14, 0, 61.6), 0.4)
    shapes.round_rail(k, 0, 0, 14.7, 62, 3.4, 6, mat="steel_dark", gaps=((262, 278),))
    g.lathe("enamel_cream", 0, 0, [(0, 61.9), (11, 63), (11, 82), (11.8, 82), (0, 91)], 28)
    g.lathe("steel_dark", 0, 0, [(11.05, 66), (11.3, 66), (11.3, 66.8), (11.05, 66.8)], 28)
    g.lathe("enamel_blue", 0, 0, [(11.06, 70), (11.12, 70), (11.12, 79), (11.06, 79)], 28)
    g.rod("steel_dark", (0, 0, 91), (0, 0, 97), 0.3, sides=6)
    for a in (0, 45, 90, 135):
        k.to(0, 0, 0, a).collide(-10.4, -4.3, 62, 10.4, 4.3, 86)
    g.rod("rusty", (0, 0, 0), (0, 0, 62), 1.1, 1.1, 10)
    k.collide(-1, -1, 0, 1, 1, 62)
    parts.ladder(k, 0, -15.1, 0, 62, 0, True, "steel_dark")
    for a in (0, 180):
        f = k.to(0, 0, 0, a)
        for j, t in enumerate("SILVER MESA"):
            if t != " ":
                f.to(0, 0, 0, (j - 5) * 11.4).to(0, -11.3).ghost().text("enamel_cream", t, 0, 0, 72, 5, font="BROADWAY")
    N.tube(k.to(0, 0, 97), "cyan", N.star(0, 2.4, 2.4), 0.24, True, True)
    shell.loot(k, "AmmoBox", 12.9, 3, 62, 80)


def trailers(k):
    """Where the stars rested: three caravans."""
    for i, (x, y, yaw, mat) in enumerate(((254, 7, 0, "clad_light"), (254, 24, 0, "enamel_cream"), (254, 41, 0, "clad_light"))):
        f = k.to(x, y, 1.6, yaw).of(f"Silver Mesa camerino {i + 1}")
        s = shell.Shell(f, 26, 11, (0, 9.4), mat, 0.6, 740 + i)
        r = s.room(1, f"Camerino {i + 1}", 0, 0, 26, 11, ("paper_pink", "paper_teal", "paper_gold")[i], "floor_wood", "ceil", (1, 1), "Downlight")
        s.door(1, "x", 0, 13, 4.6, 8, "DoorWhite", 78)
        for c in (5.5, 20.5):
            s.window(1, "x", 0, c, 5, 3.4, 3.8, 1 if i else 2, 2, 1)
        s.build("roof_sheet", 0)
        fit.put(s, r, "N", 7, "MakeupTable")
        fit.put(s, r, "N", 16, "Couch")
        fit.loot(s, r, "E", 4.5, ("Locker", "WeaponCabinet", "BunkChest")[i])
        fit.free(s, r, 3, 4, "BarStool")
        for a in (4, 21.4):
            f.ghost().rod("tyre", (a, 0.3, -0.6), (a, 1.1, -0.6), 1.1, 1.1, 14)
            f.ghost().rod("tyre", (a, 9.9, -0.6), (a, 10.7, -0.6), 1.1, 1.1, 14)
        f.ghost().box("steel_dark", 0.5, 0.6, -1, 25.5, 10.4, -0.2)
        for h, u in ((-0.75, 2.6), (-0.1, 1.3)):
            f.box("grate", 10.6, -u - 0.1, h - 0.5, 15.4, -0.3, h)
        N.tube(f.to(16.8, -0.3), "amber", N.star(0, 6.6, 0.9), 0.1, i == 1, True)


def gate(k):
    g = k.of("Silver Mesa entrada")
    y0, y1 = ROAD
    for y in (y0 - 3, y1 + 3):
        g.box("stucco_pink", 348, y - 3, 0, 354, y + 3, 30)
        g.ghost().box("tower_white", 347.4, y - 3.6, 30, 354.6, y + 3.6, 31)
        g.ghost().lathe("roof_tile", 351, y, [(5, 31), (0, 36)], 4, 45)
    g.box("stucco_pink", 349, y0, 19, 353, y1, 28)
    g.ghost().box("roof_tile", 348, y0, 28, 354, y1, 29)
    for yaw, e in ((90, 2), (-90, -2)):
        f = g.to(351 + e, (y0 + y1) / 2, 0, yaw)
        N.letters(f, "SILVER MESA", 0, 23.6, 2.5, "amber", "BROADWAY", 0.85, 3, y=-0.1)
        N.letters(f, "STUDIOS", 0, 20.1, 2.5, "white", "BROADWAY", 0.85, 6, y=-0.1)
    b = g.to(335, y1 + 0.8)  # The guard
    s = shell.Shell(b, 9, 9, (0, 9.6), "stucco_pink", 0.6, 751)
    r = s.room(1, "Caseta de vigilancia", 0, 0, 9, 9, "paper_cream", "lino", "ceil", (1, 1), "Downlight")
    s.door(1, "y", 0, 4.5, 4.4, 8, "DoorWhite", 75)
    s.window(1, "x", 0, 4.5, 5.4, 4, 3.4, 1, 2, 1)
    s.build("roof_tile", 0)
    fit.loot(s, r, "E", 5, "Locker")
    f = g.to(338, y1 - 0.6)  # The bar, that somebody left up
    f.box("steel_dark", -0.5, -0.5, 0, 0.5, 0.5, 3.6)
    m = np.eye(4)
    c, q = math.cos(1.1), math.sin(1.1)
    m[1:3, 1:3], m[:3, 3] = [[c, q], [-q, c]], (0, 0, 3.2)
    for i in range(5):
        f.ghost().tilt(m).box("stripe_red" if i % 2 else "stripe_white", -0.15, -3 * (i + 1), -0.2, 0.15, -3 * i, 0.2)


def fence(k):
    k = k.of("Silver Mesa muro")
    for p, q, holes in (((1, 135), (358, 135), [(214, 220, 0, 9)]), ((1, 1), (1, 135), []), ((358, 1), (1, 1), [(150, 156, 0, 9)]), ((358, 1), (358, 5.4), []), ((353, ROAD[1] + 6), (353, 134), [])):
        k.wall("stucco_pink", p, q, -0.6, 10, 1, holes)
        k.ghost().wall("roof_tile", p, q, 10, 10.7, 2, [(a, b, 10, 12) for a, b, _, _ in holes])


def build(k):
    library(k.store)
    k = k.of("Silver Mesa").to(LOT[0], LOT[1])
    parts.plate(k, "slab", 0, 0, LOT[2], LOT[3], -0.6, 0.0)
    parts.plate(k, "asphalt", 8, ROAD[0], LOT[2], ROAD[1], -0.02, 0.05)
    parts.plate(k, "asphalt", 292, ROAD[1], 352, 133, -0.02, 0.05)
    moon(k.to(8, 82, P.KERB).of("Silver Mesa foro 1"))
    home(k.to(112, 82, P.KERB).of("Silver Mesa foro 2"))
    town(k.to(92, 56, P.KERB, 180).of("Silver Mesa foro 3"))
    street(k)
    offices(k)
    wardrobe(k)
    water(k)
    trailers(k)
    gate(k)
    fence(k)
    g = k.ghost()
    for i in range(7):
        parts.line(g, "paint_white", (322 + 4, 90 + i * 6.6), (344, 90 + i * 6.6), 0.4, 0.07)
    for x, y, n, yaw in ((335, 99.6, "Car1", 90), (335, 119.4, "Car3", 268), (303, 112, "Truck_2", 0), (60, 71, "Forklift", 110), (180, 71, "Bus1", 86), (100, 68, "Barrier", 20), (240, 68, "FlightCase", 10), (246, 71, "FlightCase", 50), (106, 90, "Dumpster", 90), (216, 76, "Wreck1", 12), (286, 58, "Bin", 0), (284, 60, "Trashbags", 0), (30, 66, "CratePile", 20)):
        k.put(n, x, y, 0.05, yaw)
    for x, y, n, yaw in ((104, 120, "WoodenCrate", 20), (207, 100, "MilitaryCrate", 90), (284, 30, "WoodenCrate", 60), (20, 72, "AmmoBox", 10), (320, 128, "WoodenCrate", 0)):
        shell.loot(k, n, x, y, 0.05, yaw)
    for x, y, yaw in ((106, 80, 180), (208, 80, 180), (290, 80, 180), (100, 60, 0), (210, 60, 0)):
        k.put("StreetLamp", x, y, 0, yaw)
    for i, (x, y) in enumerate(((286, 8), (286, 54), (356, 8), (356, 56), (356, 90), (356, 124), (105, 8), (207, 8))):
        k.put(f"PalmTree{i % 4}", x, y, 0, i * 51)
    shell.dune(k, 2, 60, 24, 80, 4, (-1, 0), 91)
    shell.dune(k, 320, 124, 350, 134, 3, (0, 1), 92)
