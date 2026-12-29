"""What the end of the world left on the coliseum: smoke, ash, rubble, plants that nobody cut, wrecks, and the repairs of those who came
after. What is on the sand is the same for both teams, and does not count as cover."""

import math

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import arena
import kit
import plan as P
import rocks
import wrecks


# -------------------------------------------------------------------- Plants

def leaf(rng, c, out, size):
    """A leaf at a point of a wall, that looks more or less outwards: its four corners."""
    n = np.array(out, float) + rng.normal(0, 0.45, 3)
    n /= np.linalg.norm(n)
    u = np.cross(n, (0, 0, 1)) + rng.normal(0, 0.3, 3)
    u -= n * (u @ n)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    s = size * rng.uniform(0.7, 1.3)
    c = np.array(c, float)
    return [c - v * s, c + u * s * 0.75, c + v * s, c - u * s * 0.75]


def leaves(p, mat, some):
    pts = [q for one in some for q in one]
    faces = []
    for i in range(len(some)):
        f = tuple(range(4 * i, 4 * i + 4))
        faces += [f, f[::-1]]
    p.mesh(mat, pts, faces)


def hanging(p, rng, mat, wide, long, n):
    """Stems that fall from an edge that is at 0, 0, 0; the wall is at -x."""
    some = []
    for i in range(n):
        y = -wide / 2 + wide * (i + rng.uniform(0.1, 0.9)) / n
        h = long * rng.uniform(0.25, 1) * (0.55 + 0.45 * math.sin(math.pi * (i + 0.5) / n))
        x = rng.uniform(0.12, 0.3)
        a, b, c = (-1.3, y + rng.uniform(-0.5, 0.5), 0.02), (x, y, 0.04), (x + rng.uniform(-0.05, 0.15), y + rng.uniform(-0.5, 0.5), -h)
        p.rod("bark_dead", a, b, 0.09, sides=4)
        p.rod("bark_dead", b, c, 0.09, 0.03, sides=4)
        for j in range(int(h / 0.62)):
            t = (j + rng.uniform(0, 0.8)) / (h / 0.62)
            q = np.array(b) * (1 - t) + np.array(c) * t
            some.append(leaf(rng, q + (0.05, rng.uniform(-0.18, 0.18), 0), (1, 0, 0), 0.62 - 0.25 * t))
        some += [leaf(rng, (rng.uniform(-1.1, 0), y + rng.uniform(-0.3, 0.3), 0.12), (0.2, 0, 1), 0.55) for _ in range(2)]
    leaves(p, mat, some)


def climbing(p, rng, mat, high, r=1.62):
    """A plant that climbs by a half column whose axis is at 0, 0: x outwards."""
    some = []
    for i in range(4):
        a, pts = rng.uniform(-1.1, 1.1), []
        for j in range(9):
            a = min(1.35, max(-1.35, a + rng.normal(0, 0.3)))
            pts.append(((r + 0.05) * math.cos(a), (r + 0.05) * math.sin(a), high * (1 - 0.13 * i) * j / 8 - 0.3))
        for q, s in zip(pts, pts[1:]):
            p.rod("bark_dead", q, s, 0.13, 0.1, sides=4)
            for _ in range(int(np.linalg.norm(np.subtract(s, q)) * 2.6)):
                t = rng.random()
                c = np.array(q) * (1 - t) + np.array(s) * t
                d = c[:2] / np.linalg.norm(c[:2])
                b = rng.normal(0, 0.24)
                d = np.array([d[0] * math.cos(b) - d[1] * math.sin(b), d[0] * math.sin(b) + d[1] * math.cos(b)])
                some.append(leaf(rng, (*(d * (r + 0.06)), c[2] + rng.uniform(-0.3, 0.3)), (*d, 0), 0.6))
    leaves(p, mat, some)


def tuft(p, rng, n, high, spread):
    """Dry grass."""
    pts, faces = [], []
    for i in range(n):
        a, r = rng.uniform(0, 6.283), spread * rng.random()
        c = np.array([r * math.cos(a), r * math.sin(a), -0.15])
        lean = np.array([math.cos(a), math.sin(a), 0]) * rng.uniform(0.15, 0.55)
        t = rng.uniform(0, 6.283)
        u = np.array([math.cos(t), math.sin(t), 0]) * rng.uniform(0.06, 0.13)
        h = high * rng.uniform(0.5, 1)
        k = len(pts)
        pts += [c - u, c + u, c + lean * h * 0.4 + u * 0.7 + (0, 0, h * 0.6), c + lean * h * 0.4 - u * 0.7 + (0, 0, h * 0.6), c + lean * h + (0, 0, h)]
        for f in ((k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)):
            faces += [f, f[::-1]]
    p.mesh("weed", pts, faces)
    p.rod("weed", (0, 0, -0.2), (0, 0, 0.12), spread * 0.75, 0.1, 6)


def bush(p, rng):
    some = []
    for i in range(9):
        a, t = i * 2.4, rng.uniform(0.3, 1.1)
        q = np.array([math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t)]) * rng.uniform(2.0, 3.4)
        p.rod("bark_dead", (0, 0, -0.3), q, 0.12, 0.04, 4)
        for _ in range(9):
            s = rng.uniform(0.4, 1.05)
            some.append(leaf(rng, q * s + rng.normal(0, 0.22, 3), q / 3, 0.42))
    leaves(p, "ivy_dry", some)


def tree(p, rng, high):
    """A tree that died and stands."""
    def branch(a, d, long, r, left):
        d = d / np.linalg.norm(d)
        b = a + d * long
        p.rod("bark_dead", a, b, r, r * 0.68, 7 if left > 2 else 5)
        if not left:
            return
        for i in range(2 if left < 3 else 3):
            e = d + rng.normal(0, 0.55, 3) + (0, 0, 0.12)
            branch(b - d * 0.05, e, long * rng.uniform(0.6, 0.85), r * 0.66, left - 1)
    branch(np.array([0, 0, -1.0]), np.array([0.08, 0.05, 1.0]), high * 0.42, high * 0.035, 4)
    p.collide(-high * 0.03, -high * 0.03, -1, high * 0.03, high * 0.03, high * 0.4)


# -------------------------------------------------------------------- Things of people

def props(store):
    rng = np.random.default_rng(51)
    new = lambda name: kit.prop(store, name)
    for i in range(3):
        hanging(new(f"Hiedra colgante {i + 1}"), rng, ("ivy", "ivy_dry", "ivy")[i], (9, 12, 7)[i], (13, 8, 17)[i], (10, 12, 8)[i])
    for i in range(2):
        climbing(new(f"Hiedra {i + 1}").ghost(), rng, ("ivy", "ivy_dry")[i], (19, 16)[i])
    for i in range(3):
        tuft(new(f"Maleza {i + 1}").ghost(), rng, (9, 13, 7)[i], (1.7, 2.4, 1.1)[i], (0.5, 0.8, 0.35)[i])
    bush(new("Matorral").ghost(), rng)
    for i in range(2):
        tree(new(f"Árbol seco {i + 1}"), rng, (24, 17)[i])
    p = new("Tablas")  # Boards nailed across an arch, from the face of the wall: x outwards, z from its sill.
    for i in range(6):
        z, t = 1.2 + i * 2.05 + rng.uniform(-0.2, 0.2), rng.uniform(-0.55, 0.55)
        if i == 3:
            continue
        p.beam(("wood_plank", "wood_grey")[i % 2], (0.12 + 0.1 * (i % 2), -5.7, z - t), (0.12 + 0.1 * (i % 2), 5.7, z + t), 0.18, 1.35, up=(0, 0, 1))
    p.box("sheet_rust", 0.24, -3.4, 5.6, 0.36, 1.6, 10.4, solid=False)
    p = new("Tambor")
    drum(p, "rusty")
    p = new("Tambor caído")
    p.tilt(np.array([[0, 0, 1, -1.9], [0, 1, 0, 0], [-1, 0, 0, 1.22], [0, 0, 0, 1]], float)).lathe("car_blue", 0, 0, DRUM, 14)
    p.collide(-1.9, -1.0, -0.3, 1.9, 1.0, 2.3)
    p = new("Tambor con fuego")
    drum(p, "car_burnt")
    for i in range(6):
        a, r, h = i * 1.05, 0.55 * (i > 0), 2.2 - 0.2 * i
        x, y = r * math.cos(a), r * math.sin(a)
        p.lathe("glow_fire", x, y, [(0.0, 3.2), (0.38, 3.7), (0.3, 3.8 + h * 0.4), (0.0, 3.8 + h)], 6)
    p.light(0, 0, 5.6, (1, 0.5, 0.18), 1.2, 34)
    p = new("Barricada")  # 15 long, along y; it looks to +x.
    for y in (-6.6, -2.2, 2.2, 6.6):
        p.box("rusty", -0.25, y - 0.22, -1, 0.2, y + 0.22, 6.6, solid=False)
        p.beam("rusty", (-0.1, y, 5.0), (-3.4, y, 0.0), 0.35)
    for i, (y, w, h, mat) in enumerate(((-5.4, 4.3, 6.0, "sheet_rust"), (-1.4, 4.4, 5.2, "sheet_zinc"), (2.6, 4.2, 6.4, "car_white"), (6.0, 3.3, 5.0, "sheet_rust"))):
        p.box(mat, 0.18 + 0.09 * (i % 2), y - w / 2, 0.0, 0.3 + 0.09 * (i % 2), y + w / 2, h, solid=False)
    for z in (1.4, 3.8):
        p.box("wood_beam", -0.55, -7.2, z, -0.2, 7.2, z + 0.5, solid=False)
    p.collide(-0.5, -7.6, -0.5, 0.45, 7.6, 5.4)
    for i in range(5):
        for j in range(3 if i % 2 else 2):
            arena.bag(p.to(1.5 + 0.1 * (j % 2), -5.6 + i * 1.95 + 0.9 * (j % 2), j * 0.86, 90 + rng.uniform(-6, 6)), rng)
    p.collide(0.4, -6.6, -0.5, 2.2, 3.4, 2.0)
    p = new("Refugio")  # A cloth over poles, against whatever: where someone slept.
    for x, y, z in ((-4, -3, 6.4), (4, -3, 6.0), (-4, 3, 4.2), (4, 3, 3.8)):
        p.rod("wood_mast", (x, y, -0.5), (x, y, z), 0.2, sides=6)
    top = [(-4.8, -3.6, 6.4), (0, -3.6, 5.5), (4.8, -3.6, 6.0), (-4.8, 0, 5.0), (0, 0, 4.3), (4.8, 0, 4.7), (-4.8, 3.8, 3.9), (0, 3.8, 3.2), (4.8, 3.8, 3.5)]
    q = [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 7, 6), (4, 5, 8, 7)]
    p.mesh("sail_old", top, q)
    p.mesh("sail_old", [(x, y, z - 0.05) for x, y, z in top], [f[::-1] for f in q])
    p.box("cloth_gold", -2.6, -1.4, 0, 1.0, 0.6, 0.35, 0.12, solid=False)
    p.box("wood_plank", 2.0, -1.2, -0.1, 3.6, 0.6, 1.5, 0.05)


DRUM = [(0.0, 0.05), (1.12, 0.05), (1.2, 0.0), (1.2, 1.2), (1.27, 1.28), (1.2, 1.36), (1.2, 2.4), (1.27, 2.48), (1.2, 2.56), (1.2, 3.7), (1.1, 3.7), (1.1, 3.35), (0.0, 3.35)]


def drum(p, mat):
    p.lathe(mat, 0, 0, DRUM, 14)
    p.collide(-1.05, -1.05, -0.3, 1.05, 1.05, 3.6)


# -------------------------------------------------------------------- Smoke and ash

def stain(k, rng, x, y, z, r, tall=1.0, over=None):
    """Burnt ground: patches one over another, each with its own edge, darker in the middle. over: gives the height of the ground."""
    n, m = 26, 5
    a = np.arange(n) * 2 * math.pi / n
    for i, f in enumerate((1, 0.9, 0.8, 0.68, 0.55, 0.4)):
        mat = "grime" if i < 4 else "soot"
        edge = 1 + 1.5 * np.convolve(np.tile(rng.uniform(-0.45, 0.45, n), 3), np.ones(3) / 3, "same")[n : 2 * n]
        up = 0.05 + 0.015 * i
        pts = [(x, y)] + [(x + math.cos(t) * r * f * e * j / m, y + math.sin(t) * r * f * e * tall * j / m) for j in range(1, m + 1) for t, e in zip(a, edge)]
        pts = [(u, v, (over(u, v) if over else z) + up) for u, v in pts]
        faces = [(0, 1 + q, 1 + (q + 1) % n) for q in range(n)]
        for j in range(m - 1):
            b, c = 1 + j * n, 1 + (j + 1) * n
            faces += [(b + q, c + q, c + (q + 1) % n, b + (q + 1) % n) for q in range(n)]
        k.mesh(mat, pts, faces)


def ground(store):
    """The height of the sand at each point."""
    pts, faces, n = [], [], 0
    for _, w, f, _ in store.solids["Arena"]["sand"]:
        pts += w.tolist()
        faces += [tuple(v + n for v in g) for g in f]
        n += len(w)
    tree_ = BVHTree.FromPolygons(pts, faces)

    def over(x, y):
        r = math.hypot(x, y)
        f = min(1, (P.FIELD - 0.2) / r) if r else 1  # Under the wall, as at its foot.
        return tree_.ray_cast(Vector((x * f, y * f, 9)), Vector((0, 0, -1)))[0][2]

    return over


def build(k):
    props(k.store)
    rng = np.random.default_rng(52)
    front(k, rng)
    seats(k, rng)
    inside(k, rng)
    square(k, rng)
    field(k, rng)


def front(k, rng):
    plants = k.of("Vegetación fachada")
    for b in range(P.BAYS):
        left, th = P.left(b), P.angle(b)
        for floor in range(min(3, left)):
            z = P.FLOOR + (floor + 1) * P.STOREY
            green = 0.34 if not P.burnt(b) else 0.05
            if rng.random() < green:
                x, y = P.polar(P.OUT + 2.95, th + rng.uniform(-0.9, 0.9))
                plants.put(f"Hiedra colgante {rng.integers(1, 4)}", x, y, z + (0.7 if floor == 2 and left == 4 else 0), th)
            if floor == 0 and rng.random() < green * 1.3:
                x, y = P.polar(P.OUT + 0.05, th - P.STEP / 2)
                plants.put(f"Hiedra {rng.integers(1, 3)}", x, y, P.FLOOR, th - P.STEP / 2, 1)
        if 0 < left and b % 20 and rng.random() < 0.3:
            floor = int(rng.integers(1, 3))
            if left > floor and b not in (21, 33):
                x, y = P.polar(P.OUT, th)
                k.of("Tablas fachada").put("Tablas", x, y, P.FLOOR + floor * P.STOREY + 3.2, th)


def seats(k, rng):
    """Rubble, burnt seats and plants among the seats. Nothing on the stairs."""
    for b, low, j in ((23, False, 5), (26, False, 3), (29, False, 5), (32, False, 6), (25, True, 4), (31, True, 5), (44, False, 6), (64, False, 5), (66, True, 4), (56, False, 6), (73, False, 6), (7, False, 6), (14, True, 5), (36, True, 5), (51, True, 4)):
        r, z = (P.LOWER + j * 4, P.TERRACE + j * 2) if low else (P.UPPER + j * 4, P.BALTEUS + (j - 1) * 2)
        x, y = P.polar(r + 1.5, P.angle(b))
        burnt = P.burnt(b) or P.near_blast(b) > 0.6
        rocks.heap(k.of(f"Escombros gradas {b // 10 + 1:02d}"), rng, (x, y, z + P.FLOOR), rng.uniform(8, 11), 9, 6.0, ("ashlar_burnt", "trav_burnt", "core") if burnt else ("ashlar_worn", "trav_worn", "core"), many=22, turn=P.angle(b) + 90, big=3.6)
    q = k.of("Vegetación gradas")
    for i in range(330):
        a, low = rng.uniform(0, 360), rng.random() < 0.5
        bay = round(a / P.STEP) % P.BAYS
        if bay in P.AISLES_HIGH or low and (bay % 20 in (0, 1, 19)) or P.burnt(bay) and rng.random() < 0.7:
            continue
        j = int(rng.integers(3 if low else 1, P.ROWS_LOW if low else P.ROWS_HIGH))
        r, z = (P.LOWER + 4 * j, P.TERRACE + 2 * (j + 1)) if low else (P.UPPER + 4 * j, P.BALTEUS + 2 * j)
        x, y = P.polar(r + 3.75, a)  # In the joint with the next row.
        q.put(f"Maleza {rng.integers(1, 4)}", x, y, z + P.FLOOR - 0.1, rng.uniform(0, 360), 1)
    for r, a, z, name in ((P.UPPER + 4 * 6 + 3, 139, P.BALTEUS + 12, "Árbol seco 2"), (P.UPPER + 4 * 5 + 3, 286, P.BALTEUS + 10, "Árbol seco 2")):
        q.put(name, *P.polar(r, a), z + P.FLOOR - 0.3, 40)
    for a in (28, 58, 122, 142, 204, 237, 262, 318, 343):  # From the wall of the upper seats
        q.put(f"Hiedra colgante {rng.integers(1, 3)}", *P.polar(P.UPPER - 0.5, a), P.BALTEUS + 2.8 + P.FLOOR, a + 180)
    for b in (7, 14, 26, 33, 47, 54, 66, 72):  # Over the wall of the field
        a = P.angle(b)
        q.put("Hiedra colgante 2", *P.polar(P.FIELD - 0.95, a), P.TERRACE + P.FLOOR, a + 180)


def inside(k, rng):
    """The galleries: what fell from the vaults, against the inner wall."""
    for b in range(P.BAYS):
        for floor in range(min(2, P.left(b))):
            if b % 20 in (0, 1, 19) or b in P.CORRIDORS or any(abs((P.angle(b) - s + 180) % 360 - 180) < 5 for s in P.STAIRS) or any(c - 1 <= b <= c + 3 for c in P.CLIMBS) or rng.random() < 0.55:
                continue
            x, y = P.polar(P.FRONT - 2.4, P.angle(b + 0.5))
            rocks.heap(k.of(f"Escombros galerías {b // 10 + 1:02d}"), rng, (x, y, P.FLOOR + floor * P.STOREY), rng.uniform(4.5, 6.5), 4.2, rng.uniform(2.0, 3.2), ("brick_old", "ashlar_worn", "core"), many=11, turn=P.angle(b + 0.5) + 90, big=1.7)
    q = k.of("Restos galerías")
    for b, name in ((4, "Tambor"), (13, "Tambor con fuego"), (24 + 12, "Tambor"), (47, "Tambor con fuego"), (55, "Tambor"), (67, "Tambor con fuego"), (74, "Tambor")):
        q.put(name, *P.polar(P.FRONT - 2.2, P.angle(b - 0.5)), P.FLOOR, rng.uniform(0, 360))


def square(k, rng):
    """Around the building: wrecks, barricades, and those who camped there. The ways from the town, to the snow and to the junkyard stay open."""
    q = k.of("Restos plaza")
    for name, r, a, yaw in (
        ("Auto 1", 234, 171, 60), ("Auto 2", 240, 189, 110), ("Auto 3", 238, 196.5, 15), ("Auto 4", 236, 214, 150), ("Auto 2", 250, 219, 70), ("Auto 1", 238, 241, 20), ("Auto 3", 246, 263, 95),
        ("Auto 4", 236, 283, 130), ("Auto 2", 240, 301, 40), ("Auto 1", 236, 329, 80), ("Auto 2", 242, 351, 60), ("Auto 3", 236, 9, 100), ("Auto 4", 244, 24, 10), ("Auto 1", 237, 52, 140), ("Auto 2", 240, 78, 30), ("Auto 3", 238, 155, 170),
    ):
        wx, wy = P.polar(r, a)
        q.put(name, wx, wy, 0.0, yaw)
        if name == "Auto 2":
            stain(k.of("Hollín plaza").ghost(), rng, wx, wy, 0.2, 9)
    for r, a, turn in ((230, 175, 8), (230, 185, -8), (231, 355, 10), (231, 5, -10), (230, 266, 5), (230, 275, -5)):
        q.put("Barricada", *P.polar(r, a), 0.1, a + turn)
    for r, a in ((227, 178), (227, 182.4), (227, 2.6), (228, 272)):
        q.put("Tambor con fuego", *P.polar(r, a), 0.1, 0)
    for r, a in ((226, 193), (228.5, 193.6), (227, 206), (229, 311), (226.5, 312), (227, 18), (228, 85)):
        q.put("Tambor", *P.polar(r, a), 0.1, a)
    for r, a, yaw in ((231, 194.6, 40), (233, 313, 100), (234, 20, 10), (230, 246, 70)):
        q.put("Tambor caído", *P.polar(r, a), 0.1, yaw)
    for r, a in ((229, 200), (229, 308), (229, 35)):
        q.put("Refugio", *P.polar(r, a), 0.1, a - 90)
    green = k.of("Vegetación plaza")
    for i in range(300):
        r, a = rng.uniform(221.5, 258), rng.uniform(0, 360)
        green.put(f"Maleza {rng.integers(1, 4)}", *P.polar(r, a), 0.05 if r < 246 else -0.2, rng.uniform(0, 360))
    for i in range(34):
        r, a = rng.uniform(233, 262), rng.uniform(0, 360)
        if min(abs((a - c + 180) % 360 - 180) for c in (0, 180, 270)) < 5:
            continue
        green.put("Matorral", *P.polar(r, a), 0.05 if r < 246 else -0.2, rng.uniform(0, 360))
    for r, a, i in ((250, 160, 1), (246, 205, 2), (254, 232, 1), (250, 292, 2), (252, 322, 1), (249, 42, 2), (252, 66, 1), (238, 98, 2), (254, 128, 1)):
        green.put(f"Árbol seco {i}", *P.polar(r, a), -0.2, a * 3)
    m = k.of("Restos plaza")  # A mast that came down, and rests on the front.
    for b, r, z in ((44, 240, 37), (72, 243, 40)):
        a = P.angle(b + 0.5)
        x, y = P.polar(r, a)
        u, v = P.polar(P.OUT + 1.75, a)
        m.rod("wood_mast", (x, y, -0.4), (u, v, z), 0.62, 0.4, 9)


def field(k, rng):
    """On the sand: all of it twice, turned, and too low or too thin to hide behind."""
    over = ground(k.store)
    q = k.of("Hollín arena").ghost()
    for x, y, r in ((-30, 8, 8), (-67, 14, 11), (-20, -58, 9), (-44, -76, 17), (6, 90, 11), (-79, -14, 7), (-8, 30, 6)):
        state = rng.bit_generator.state
        for e in (1, -1):
            stain(q, rng, e * x, e * y, 0, r, over=over)
    g = k.of("Vegetación arena")
    n = 0
    while n < 34:
        r, a = 108 * math.sqrt(rng.uniform(0.05, 1)), rng.uniform(0, 180)
        x, y = P.polar(r, a)
        if any(math.hypot(x - e * u, y - e * v) < 9 for _, u, v, _ in arena.LAYOUT for e in (1, -1)) and rng.random() < 0.5 or abs(y) < 9 and abs(x) > 80 or abs(abs(y) - 52) < 8 and abs(x) < 37 or r < 25:
            continue
        i, t = rng.integers(1, 4), rng.uniform(0, 360)
        for e in (1, -1):
            g.put(f"Maleza {i}", e * x, e * y, over(e * x, e * y), t + (0 if e > 0 else 180))
        n += 1
