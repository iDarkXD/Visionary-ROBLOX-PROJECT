"""What the end of the world left in the towns: wrecks, heaps of rubbish and of rubble, barricades, camps and houses of which little stands."""

import math

import numpy as np

import buildings as B
import house
import kit
import shapes
import skin


def rim(p, x, y, z, r=0.85, wide=0.35, tyre=False):
    e = 1 if y > 0 else -1
    p.rod("car_burnt", (x, y - e * wide, z), (x, y + e * wide, z), r, sides=12)
    p.rod("rusty", (x, y + e * wide, z), (x, y + e * (wide + 0.06), z), r * 0.6, sides=8)
    if tyre:
        n, a, b = 14, r * 0.9, r * 1.4
        pts = [(x + q * math.cos(2 * math.pi * i / n), y + s * wide * 1.2, z + q * math.sin(2 * math.pi * i / n)) for i in range(n) for q, s in ((a, -1), (b, -1), (b, 1), (a, 1))]
        p.mesh("tyre", pts, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * ((i + 1) % n) + (j + 1) % 4, 4 * ((i + 1) % n) + j) for i in range(n) for j in range(4)])


def wreck(p, body, rng, tyres=(False, False, True, False), trim="car_burnt"):
    """A car without glass, along x, that looks to +x: that of the coliseum (tools/coliseum/wrecks.py)."""
    w = 3.0
    arch = lambda c, r: [(c - r * math.cos(math.pi * i / 6), 0.75 + r * math.sin(math.pi * i / 6)) for i in range(7)]
    side = [(-7.1, 0.75), *arch(-4.5, 1.25), *arch(4.5, 1.25), (7.1, 0.75), (7.25, 1.7), (7.0, 2.35), (2.4, 2.85), (-4.8, 2.95), (-7.1, 2.7)]
    q = p.ghost()
    for e in (-1, 1):
        a, b = sorted((e * w, e * (w - 0.28)))
        # In pieces that are not hollow, so that the arches of the wheels stay open
        top = lambda x: 2.7 + 0.25 * (x + 7.1) / 2.3 if x < -4.8 else 2.95 - 0.1 * (x + 4.8) / 7.2 if x < 2.4 else 2.85 - 0.5 * (x - 2.4) / 4.6
        cuts = [-7.1, *[c for c, _ in arch(-4.5, 1.25)], *[c for c, _ in arch(4.5, 1.25)], 7.1]
        low = [0.75, *[z for _, z in arch(-4.5, 1.25)], *[z for _, z in arch(4.5, 1.25)], 0.75]
        for x0, x1, z0, z1 in zip(cuts, cuts[1:], low, low[1:]):
            q.hexa(body, [(x0, a, z0), (x1, a, z1), (x1, b, z1), (x0, b, z0)], [(x0, a, top(x0)), (x1, a, top(x1)), (x1, b, top(x1)), (x0, b, top(x0))])
        for x, t in ((-4.5, 0), (4.5, 1)):
            rim(q, x, e * (w - 0.45), 0.8, tyre=tyres[t * 2 + (e > 0)])
        for x in (-3.7, -0.3):
            q.box(trim, x - 0.3, e * w - 0.05, 2.1, x + 0.3, e * w + 0.05, 2.25)
        for x in (-1.0, 2.3):
            q.box(trim, x - 0.04, e * w - 0.02, 0.9, x + 0.04, e * w + 0.02, 2.8)
        for x0, x1 in ((2.3, 0.9), (-1.0, -1.0), (-4.7, -3.6)):
            q.beam(body, (x0, e * (w - 0.2), 2.8), (x1, e * (w - 0.55), 4.5), 0.24)
    q.box(trim, -6.9, -w + 0.2, 0.7, 6.9, w - 0.2, 1.0)
    q.box(body, 6.85, -w + 0.1, 0.8, 7.2, w - 0.1, 2.3, 0.08)
    q.box(body, -7.1, -w + 0.1, 0.8, -6.8, w - 0.1, 2.65, 0.08)
    q.box(trim, 7.15, -w - 0.05, 0.85, 7.5, w + 0.05, 1.35, 0.08)
    q.box(trim, -7.45, -w - 0.05, 0.85, -7.05, w + 0.05, 1.35, 0.08)
    for y in (-2.2, 2.2):
        q.rod(trim, (7.15, y, 1.85), (7.3, y, 1.85), 0.34, sides=8)
    q.box(trim, 2.2, -w + 0.2, 0.9, 2.45, w - 0.2, 2.85)
    q.box(trim, -4.9, -w + 0.2, 0.9, -4.65, w - 0.2, 2.9)
    d = rng.uniform(0.25, 0.7)
    q.hexa(body, [(2.45, -w + 0.2, 2.7), (6.9, -w + 0.2, 2.25), (6.9, w - 0.2, 2.25), (2.45, w - 0.2, 2.7)], [(2.45, -w + 0.2, 2.86), (6.9, -w + 0.2, 2.4 + d), (6.9, w - 0.2, 2.4 + d * 0.4), (2.45, w - 0.2, 2.86)])
    q.hexa(body, [(-7.0, -w + 0.2, 2.6), (-4.7, -w + 0.2, 2.8), (-4.7, w - 0.2, 2.8), (-7.0, w - 0.2, 2.6)], [(-7.0, -w + 0.2, 2.76), (-4.7, -w + 0.2, 2.96), (-4.7, w - 0.2, 2.96), (-7.0, w - 0.2, 2.76)])
    s = rng.uniform(0.15, 0.35)
    q.hexa(body, [(-3.8, -w + 0.4, 4.4), (1.1, -w + 0.4, 4.4), (1.1, w - 0.4, 4.4 - s), (-3.8, w - 0.4, 4.4)], [(-3.8, -w + 0.4, 4.65), (1.1, -w + 0.4, 4.62), (1.1, w - 0.4, 4.62 - s), (-3.8, w - 0.4, 4.65)])
    for x in (-3.0, 0.3):
        for y in (-1.35, 1.35):
            q.box(trim, x - 0.7, y - 0.9, 0.95, x + 0.7, y + 0.9, 1.7, 0.1)
            q.beam(trim, (x - 0.6, y, 1.5), (x - 1.0, y, 3.4), 1.5, 0.25)
    p.collide(-7.2, -w, -0.5, 7.2, w, 2.75)
    p.collide(-4.0, -w + 0.3, 4.3, 1.4, w - 0.3, 4.65)


def props(store):
    if "Wreck0" in store.props:
        return
    rng = np.random.default_rng(77)
    for i, (body, tyres) in enumerate((("car_rust", (False, False, True, False)), ("car_burnt", (False,) * 4), ("car_blue", (True, False, False, True)), ("car_white", (False, True, False, False)), ("car_green", (True, False, True, True)), ("car_tan", (False, False, False, True)))):
        wreck(kit.prop(store, f"Wreck{i}"), body, rng, tyres)
    for i in range(3):  # Bags of rubbish, boxes and tins against a wall
        p = kit.prop(store, f"Trash{i}")
        g = p.ghost()
        for j in range(5 + i):
            x, y, r = rng.uniform(-2.4, 2.4), rng.uniform(-1.1, 1.1), rng.uniform(0.7, 1.15)
            g.ball(("bag_black", "bag_black", "bag_white")[j % 3], x, y, r * 0.62, r, 9, 6)
            g.rod(("bag_black", "bag_black", "bag_white")[j % 3], (x, y, r * 1.4), (x + 0.1, y, r * 1.4 + 0.45), 0.13, 0.26, 6)
        for j in range(3):
            x, y = rng.uniform(-3, 3), rng.uniform(-1.8, -0.8)
            q = g.to(x, y, 0, rng.uniform(0, 180))
            q.box("cardboard", -0.8, -0.6, 0, 0.8, 0.6, rng.uniform(0.1, 1.0), 0.03)
        for j in range(8):
            x, y = rng.uniform(-3.4, 3.4), rng.uniform(-2.4, 1)
            g.rod(("enamel_red", "galva_old", "bottle_green")[j % 3], (x, y, 0.16), (x + rng.uniform(-0.4, 0.4), y + 0.3, 0.16), 0.15, sides=6)
        p.collide(-2.6, -1.2, 0, 2.6, 1.3, 1.3)
    for i in range(3):  # Papers and leaves that the wind left: flat
        g = kit.prop(store, f"Litter{i}").ghost()
        for j in range(12):
            x, y, a, w = rng.uniform(-4, 4), rng.uniform(-3, 3), rng.uniform(0, 6.28), rng.uniform(0.3, 0.65)
            u, v = np.array([math.cos(a), math.sin(a), 0]) * w, np.array([-math.sin(a), math.cos(a), 0]) * w * 0.75
            c = np.array([x, y, 0.09 + 0.004 * j])
            g.mesh(("paper", "paper_old", "cardboard")[j % 3], [c - u - v, c + u - v, c + u + v + (0, 0, rng.uniform(0, 0.25)), c - u + v], [(0, 1, 2, 3), (3, 2, 1, 0)])
    for i in range(3):  # Broken boards
        p = kit.prop(store, f"Planks{i}")
        g = p.ghost()
        for j in range(8):
            l = rng.uniform(1.6, 5.5)
            q = g.to(rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 1.6), 0.02 + 0.09 * j, rng.uniform(0, 180))
            q.box(("deck_wood", "stud_old", "lap_grey")[(i + j) % 3], -l / 2, -0.3, 0, l / 2, 0.3, 0.17)
    for i in range(2):  # Bricks and plaster
        g = kit.prop(store, f"Bricks{i}").ghost()
        for j in range(22):
            r, a = 2.6 * rng.random() ** 0.7, rng.uniform(0, 6.28)
            shapes.chunk(g, rng, ("brick_old", "brick_old", "footing", "rubble")[j % 4], r * math.cos(a), r * math.sin(a), max(0, 0.7 - r * 0.3), rng.uniform(0.4, 1.0))


def rubble(k, x, y, rx, ry, high, seed=1, mat="rubble", extra=("Planks0", "Bricks0")):
    n = shapes.Noise(seed, (3, 0.7), (1.4, 0.3))
    shapes.heap(k, mat, (x - rx, y - ry, x + rx, y + ry), lambda a, b: max(0, high * (1 - ((a - x) / rx) ** 2 - ((b - y) / ry) ** 2) * (1 + 0.4 * n(a + b + 9))), max(1.0, min(rx, ry) / 4), seed, 0.18, 0)
    rng = np.random.default_rng(seed)
    for i in range(max(2, int(rx * ry / 9))):
        a, r = rng.uniform(0, 6.283), rng.uniform(0.2, 0.85)
        px, py = x + rx * r * math.cos(a), y + ry * r * math.sin(a)
        k.put(extra[i % len(extra)], px, py, max(0, high * (1 - r * r)) - 0.1, rng.uniform(0, 360))


def barricade(k, seed=1, long=24):
    """Across a street, along x: a wreck, pallets, barrels, tyres and sandbags. Somebody defended this, and lost."""
    rng = np.random.default_rng(seed)
    k.put("Wreck0" if seed % 2 else "Wreck3", -long * 0.22, 0, 0.02, rng.uniform(-12, 12))
    x = long * 0.12
    for i, (name, w) in enumerate((("Sandbags", 7), ("Barrel", 3), ("Tyres", 4.6), ("BarrelRust", 3))):
        if name in k.store.props:
            k.put(name, x + w / 2, rng.uniform(-0.6, 0.6), 0.02, 0 if name == "Sandbags" else rng.uniform(0, 360))
            x += w
    g = k.ghost()
    for i in range(5):  # Sharp stakes to the outside
        a = -long / 2 + 1.5 + i * long / 5
        g.beam("stud_old", (a, -2.2, 0), (a + rng.uniform(-0.5, 0.5), -5.0, 3.6), 0.34)
        g.beam("stud_old", (a + 0.4, -4.9, 0), (a - 0.3, -3.2, 2.4), 0.3)
    k.put("Litter0", 4, 5, 0.02, 40)


def camp(k, seed=1, cloth="tarp_green"):
    """Where somebody slept: a cloth over some posts, a mattress, a barrel with fire. 12 x 10, its middle at the origin."""
    rng = np.random.default_rng(seed)
    g = k.ghost()
    for x, y, z in ((-5, -3.5, 6.6), (5, -3.5, 6.2), (-5, 4, 4.2), (5, 4, 4.4)):
        k.rod("stud_old", (x, y, -0.6), (x, y, z), 0.2, 0.16, 6)
    n, pts = 8, []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n, j / n
            z = (6.5 * (1 - v) + 4.2 * v) - 1.3 * math.sin(math.pi * u) * math.sin(math.pi * v) + rng.uniform(-0.05, 0.05)
            pts.append((-5.2 + 10.4 * u, -3.8 + 8.2 * v, z))
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    g.mesh(cloth, pts, f + [q[::-1] for q in f])
    k.put("Mattress", -2.6, 1.2, 0.05, 6)
    k.put("FireBarrel", 1.5, -7.5, 0.02, 0)
    k.put("Log", -3.5, -7.5, 0.02, 70)
    k.put("Lantern", 0.4, 2.4, 0.02, 20)
    k.put("WoodenCrate", 3.2, 2.0, 0.02, 8, 1, "loot")
    k.mark("Container", 3.2, 2.0, 0.02, 8, prop="WoodenCrate")
    k.put("Litter1", 0, -3, 0.02, 100)


def shell(k, w=40, d=30, seed=1, snow=0, base=1.2):
    """A house that burnt down: its chimney, its posts, pieces of its walls and what was of iron. Its origin is its south west corner."""
    rng = np.random.default_rng(seed)
    g = k.ghost()
    e = 0.5
    for a in ((-e, -e, w + e, 0.5), (-e, d - 0.5, w + e, d + e), (-e, 0.5, 0.5, d - 0.5), (w - 0.5, 0.5, w + e, d - 0.5)):
        k.box("footing", *a[:2], -1.0, *a[2:], base - 0.1)
    k.box("floor_old", 0.5, 0.5, base - 0.6, w - 0.5, d - 0.5, base - 0.04)
    k.collide(0.5, 0.5, -0.5, w - 0.5, d - 0.5, base - 0.6)
    shapes.flat(g, "soot", shapes.ragged(seed, [(1, 1, 1), (w - 1, 1, 1), (w - 1, d - 1, 1), (1, d - 1, 1)], 1.0), base - 0.04, base + 0.01)
    gate = (w * 0.32, w * 0.32 + 7)
    for i, (a, b) in enumerate((((0, 0), (w, 0)), ((w, 0), (w, d)), ((w, d), (0, d)), ((0, d), (0, 0)))):
        long = math.dist(a, b)
        f = k.to(a[0], a[1], 0, (0, 90, 180, -90)[i])
        n = shapes.Noise(seed * 9 + i, (9, 1.0), (3, 0.5))
        top = lambda s: max(0, min(10.5, 5.4 + 7.5 * n(s + 40) - 0.6))
        open_ = [gate] if i == 0 else [(long * 0.4, long * 0.4 + 7)] if i == 2 else []
        s = 0.2
        while s < long:  # The posts
            if not any(p < s < q for p, q in open_):
                t = min(11, top(s) + rng.uniform(0.6, 3.5))
                f.ghost().box("trim_burnt", s - 0.2, -0.2, base - 0.1, s + 0.2, 0.2, base + t)
            s += 2.6
        cells = np.arange(0, long, 2.6)
        for c in cells:  # And the boards between them, up to where the fire left them
            if any(p < c + 1.3 < q for p, q in open_):
                continue
            t = top(c + 1.3)
            z = 0
            while z < t:
                z1 = z + 1.0
                l = min(2.62, long - c)
                f.ghost().box("lap_burnt", c, -0.42 - rng.uniform(0, 0.08), base + z - 0.1, c + l, -0.2, base + z1 - 0.06)
                z = z1
            if t > 0.8:
                f.collide(c, -0.45, base - 0.2, min(long, c + 2.6), 0.2, base + z)
    house.steps(k, (gate[0] + gate[1]) / 2, -0.5, 0, 6.4, base, "slab_new")
    house.steps(k, w - w * 0.4 - 3.5, d + 0.5, 180, 6.4, base, "slab_new")
    x = w * 0.66
    house.chimney(k, x, d * 0.55, 4.2, 5.0, 24, "brick_soot", broken=True, seed=seed)
    k.box("brick_soot", x - 3.2, d * 0.55 - 3.4, base, x + 3.2, d * 0.55 - 2.4, base + 4.6)
    g.box("steel_dark", x - 1.7, d * 0.55 - 3.46, base + 0.05, x + 1.7, d * 0.55 - 3.4, base + 3.4)
    for i in range(9):  # Beams that fell
        x0, y0, a, l = rng.uniform(4, w - 4), rng.uniform(4, d - 4), rng.uniform(0, 6.28), rng.uniform(6, 11)
        x1, y1 = np.clip(x0 + l * math.cos(a), 1.2, w - 1.2), np.clip(y0 + l * math.sin(a), 1.2, d - 1.2)
        g.beam("trim_burnt", (x0, y0, base + 0.15), (x1, y1, base + rng.uniform(0.2, 1.4)), 0.42, 0.42)
    for i, (px, py, r) in enumerate(((w * 0.2, d * 0.7, 5), (w * 0.85, d * 0.3, 4.4), (w * 0.45, d * 0.45, 3.2))):
        shapes.heap(g, "ash", (px - r, py - r * 0.8, px + r, py + r * 0.8), lambda a, b, px=px, py=py, r=r: max(0, 1.1 * (1 - ((a - px) / r) ** 2 - ((b - py) / r / 0.8) ** 2)), 1.2, seed + i, 0.12, base)
        k.put(("Planks1", "Bricks0", "Bricks1")[i], px, py, base + 0.5, i * 70)
    back = d - 1.0
    for name, px, yaw in (("Bathtub", w * 0.12, 0), ("StoveHome", w * 0.24, 0), ("Washer", w * 0.88, 0)):
        k.put(name, px, back - 0.2, base, yaw)
    k.put("Safe", w - 1.0, d * 0.62, base, -90, 1, "loot")
    k.mark("Container", w - 1.0, d * 0.62, base, -90, prop="Safe")
    k.put("Trunk", 1.0, d * 0.35, base, 90, 1, "loot")
    k.mark("Container", 1.0, d * 0.35, base, 90, prop="Trunk")
    shapes.soot(k, w / 2, d / 2, max(w, d) * 0.72, 0.03, seed=seed)
    return None
