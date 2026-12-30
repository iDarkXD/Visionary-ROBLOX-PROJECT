"""What miners use: rails, timber, carts, tools, lamps, the cage of the shaft. And how a line of something follows a gallery."""

import math

import numpy as np

import kit
import ores
import parts
import stone

GAUGE = 2.05  # Half of what there is between the rails.
WARM = (1, 0.76, 0.46)


# ------------------------------------------------------------------------------- Along a way


def sweep(k, mat, way, s0, s1, outline, step=5.0, lift=0.0, closed=False, wave=None):
    """An outline (side, up) pushed along a way. The first points to the right; it is seen from above."""
    n = max(1, round((s1 - s0) / step))
    ss = np.linspace(s0, s1, n + 1)
    points = []
    for i, s in enumerate(ss):
        p, t = way.at(s)
        left = np.array((-t[1], t[0]))
        dx, dz = wave(i, n) if wave else (0, 0)
        points += [(p[0] + left[0] * (u + dx), p[1] + left[1] * (u + dx), p[2] + v + lift + dz) for u, v in outline]
    m = len(outline)
    faces, uv = [], []
    far = [0.0]
    for a, b in zip(outline, outline[1:] + outline[:1]):
        far.append(far[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    for i in range(n):
        for j in range(m if closed else m - 1):
            a, b = i * m + j, i * m + (j + 1) % m
            faces.append((a, b, b + m, a + m)[::-1])
            uv.append([(ss[i], far[j]), (ss[i], far[j + 1]), (ss[i + 1], far[j + 1]), (ss[i + 1], far[j])][::-1])
    if closed:
        faces += [tuple(range(m)), tuple(range(n * m, n * m + m))[::-1]]
        uv += [list(outline), list(outline)[::-1]]
    k.mesh(mat, points, faces, uv)


def block(x, z, w, h):
    return [(x + w / 2, z), (x - w / 2, z), (x - w / 2, z + h), (x + w / 2, z + h)]


def round_(x, z, r, sides=8):
    return [(x + math.cos(a) * r, z + math.sin(a) * r) for a in -np.arange(sides) * 2 * math.pi / sides]


def track(k, way, s0, s1, rng, bed=True, missing=0.04):
    """Rails on their sleepers, over a bed of gravel."""
    g = k.ghost()
    if bed:
        sweep(g, "mine_gravel", way, s0, s1, [(3.9, -0.5), (3.1, 0.24), (-3.1, 0.24), (-3.9, -0.5)], 4)
    for s in np.arange(s0 + 0.8, s1, 2.5):
        if rng.random() < missing:
            continue
        p, t = way.at(s)
        q = g.to(p[0], p[1], p[2], math.degrees(math.atan2(t[1], t[0])) + rng.uniform(-2.5, 2.5))
        q.box("sleeper", -0.42, -3.0 + rng.uniform(-0.2, 0.2), 0.08, 0.42, 3.0 + rng.uniform(-0.2, 0.2), 0.42, 0.05)
    for e in (-1, 1):
        x = e * GAUGE
        sweep(g, "rail", way, s0, s1, block(x, 0.42, 0.42, 0.08), 1.8, closed=True)
        sweep(g, "rail", way, s0, s1, block(x, 0.48, 0.12, 0.26), 1.8, closed=True)
        sweep(g, "rail_top", way, s0, s1, block(x, 0.7, 0.24, 0.1), 1.8, closed=True)


def stopper(k, way, s, forward=True):
    """Where a track ends."""
    p, t = way.at(s)
    q = k.to(p[0], p[1], p[2], math.degrees(math.atan2(t[1], t[0])) + (0 if forward else 180))
    for e in (-1, 1):
        q.beam("timber_dark", (0, e * GAUGE, 0), (0, e * GAUGE, 3.2), 0.7)
        q.beam("timber_dark", (-2.6, e * GAUGE, 0.3), (0, e * GAUGE, 2.6), 0.5)
    q.box("timber_dark", -0.45, -3, 2.2, 0.45, 3, 3.3, 0.06)
    q.ghost().box("red_paint", -0.52, -2.8, 2.4, -0.45, 2.8, 3.1)


# ------------------------------------------------------------------------------- Things


def log(g, mat, a, b, r, sides=10):
    """A round trunk, with the grain of its wood along it."""
    a, b = np.array(a, float), np.array(b, float)
    m = stone.frame(b - a)
    t = np.arange(sides) * 2 * math.pi / sides
    ring = (np.cos(t)[:, None] * m[:, 0] + np.sin(t)[:, None] * m[:, 1]) * r
    long = float(np.linalg.norm(b - a))
    points = np.vstack([a + ring, b + ring])
    w = 2 * math.pi * r / sides
    faces = [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)] + [tuple(range(sides))[::-1], tuple(range(sides, 2 * sides))]
    uv = [[(0, i * w), (0, (i + 1) * w), (long, (i + 1) * w), (long, i * w)] for i in range(sides)]
    flat = [(math.cos(q) * r, math.sin(q) * r) for q in t]
    g.mesh(mat, points, faces, uv + [flat[::-1], flat])


def bulb(g, x, y, z, on=True):
    g.rod("steel_dark", (x, y, z + 0.5), (x, y, z + 1.0), 0.2, 0.15, 8)
    g.ball("glow_lamp" if on else "bulb_glass", x, y, z, 0.42, 10, 6)
    for a in range(5):
        t = a * 2 * math.pi / 5
        c, s = math.cos(t), math.sin(t)
        for (r0, z0), (r1, z1) in (((0.2, 0.6), (0.62, 0.2)), ((0.62, 0.2), (0.62, -0.3)), ((0.62, -0.3), (0.1, -0.7))):
            g.rod("rail", (x + c * r0, y + s * r0, z + z0), (x + c * r1, y + s * r1, z + z1), 0.035, sides=4, caps=False)


def pick(g, x=0, y=0, z=0, yaw=0, lie=False):
    """A pickaxe that stands on its handle; lie: on the floor."""
    q = g.to(x, y, z, yaw)
    f = (lambda u, v: (u, 0.0, v)) if not lie else (lambda u, v: (u, v, 0.18))
    q.beam("wood_light", f(0, 0), f(0, 3.6), 0.2, 0.26)
    line = [(-1.7, 3.0), (-0.9, 3.42), (0, 3.55), (0.9, 3.42), (1.6, 3.05)]
    for (a, b), (c, d) in zip(line, line[1:]):
        q.beam("steel", f(a, b), f(c, d), 0.2, 0.3)


def shovel(g, x=0, y=0, z=0, yaw=0):
    q = g.to(x, y, z, yaw)
    q.rod("wood_light", (0, 0, 1.2), (0, 0, 4.4), 0.11, sides=6)
    q.rod("wood_light", (-0.45, 0, 4.4), (0.45, 0, 4.4), 0.1, sides=6)
    q.prism("rust", [(-0.6, 1.35), (0.6, 1.35), (0.62, 0.5), (0, 0), (-0.62, 0.5)][::-1], "y", -0.05, 0.05)


def cart(p, mat):
    """The body of an ore cart: along x, 6.4 long, its wheels on the rails at z = 0.8."""
    g = p.ghost()
    z = 0.8
    for x in (-1.7, 1.7):
        g.rod("steel_dark", (x, -GAUGE - 0.3, z + 0.62), (x, GAUGE + 0.3, z + 0.62), 0.14, sides=8)
        for e in (-1, 1):
            y = e * GAUGE
            g.rod("rail_top", (x, y - 0.14, z + 0.62), (x, y + 0.14, z + 0.62), 0.62, sides=16)
            g.rod("rail", (x, y - e * 0.28, z + 0.62), (x, y - e * 0.14, z + 0.62), 0.76, sides=16)
            g.rod("cart_dark", (x, y + e * 0.14, z + 0.62), (x, y + e * 0.3, z + 0.62), 0.24, sides=8)
    for y in (-1.35, 1.35):
        g.box("cart_dark", -3.2, y - 0.22, z + 0.72, 3.2, y + 0.22, z + 1.2, 0.04)
    g.box("cart_dark", -3.1, -1.5, z + 1.05, 3.1, 1.5, z + 1.3, 0.03)  # What its body stands on.
    for x in (-3.2, 3.2):
        g.box("cart_dark", x - 0.2, -1.6, z + 0.7, x + 0.2, 1.6, z + 1.25, 0.04)
        g.box("cart_dark", x - 0.12 + np.sign(x) * 0.36, -0.45, z + 0.75, x + 0.12 + np.sign(x) * 0.36, 0.45, z + 1.2, 0.06)
    low, high = z + 1.25, z + 4.5
    b, t = (2.6, 1.35), (3.1, 2.15)  # Half of its bottom and of its mouth.
    outer = [[(-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h)] for (w, d), h in ((b, low), (t, high))]
    s = 0.16
    inner = [[(-w + s, -d + s, h), (w - s, -d + s, h), (w - s, d - s, h), (-w + s, d - s, h)] for (w, d), h in ((b, low + s), (t, high))]
    g.mesh(mat, outer[0] + outer[1], [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    g.mesh("cart_dark", inner[0] + inner[1], [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)])
    for (x0, y0, x1, y1) in ((-t[0], -t[1], t[0], -t[1] + s), (-t[0], t[1] - s, t[0], t[1]), (-t[0], -t[1], -t[0] + s, t[1]), (t[0] - s, -t[1], t[0], t[1])):
        g.box("cart_dark", x0 - 0.12, y0 - 0.12, high - 0.32, x1 + 0.12, y1 + 0.12, high + 0.08)
    for x in (-1.5, 0, 1.5):
        for e in (-1, 1):
            g.beam("cart_dark", (x * 0.95, e * (b[1] + 0.06), low + 0.1), (x * 1.1, e * (t[1] + 0.06), high - 0.2), 0.3, 0.16, up=(1, 0, 0))
    p.collide(-3.2, -2.1, z, 3.2, 2.1, high)


def load(p, name, rng):
    """What a full cart carries."""
    g = p.ghost()
    # From the floor of the cart to its walls, that open upwards.
    wide = lambda z, a, b: a + (b - a) * (z - 2.05) / 3.25 - 0.19
    top = lambda u, v: 4.55 + 1.35 * math.sin(math.pi * u) ** 0.8 * math.sin(math.pi * v) ** 0.8
    heap, inner = stone.fill(rng, lambda z: (-wide(z, 2.6, 3.1), wide(z, 2.6, 3.1)), lambda z: wide(z, 1.35, 2.15), lambda x: 2.23, top, 14, 10, 0.16)
    host = "ore_host" if name == "Rock" else ores.HOST[name]
    stone.put(g, host, heap)
    if name == "Rock":
        for i in range(46):
            x, y = rng.uniform(-2.3, 2.3), rng.uniform(-1.4, 1.4)
            z = top(x / 5.6 + 0.5, y / 3.8 + 0.5) + rng.uniform(-0.3, 0.1)
            stone.put(g, "ore_host" if i % 3 else "mine_dark", stone.chip(rng, rng.uniform((0.8, 0.8, 0.7), (1.6, 1.5, 1.3)), 11), (x, y, z), stone.turned(rng))
        return
    for i in range(16):
        x, y = rng.uniform(-2.3, 2.3), rng.uniform(-1.4, 1.4)
        z = top(x / 5.6 + 0.5, y / 3.8 + 0.5) - 0.1
        stone.put(g, host, stone.chip(rng, rng.uniform((0.7, 0.7, 0.6), (1.4, 1.3, 1.1)), 11), (x, y, z), stone.turned(rng))
    ores.GROW[name](g, rng, inner, 0.62, (0, 0, 1))


def loco(p):
    """A battery locomotive, along x. It looks to +x."""
    g = p.ghost()
    z = 0.8
    for x in (-2.4, 2.4):
        for e in (-1, 1):
            g.rod("rail_top", (x, e * GAUGE - 0.16, z + 0.8), (x, e * GAUGE + 0.16, z + 0.8), 0.8, sides=18)
            g.rod("cart_dark", (x, e * (GAUGE + 0.16), z + 0.8), (x, e * (GAUGE + 0.4), z + 0.8), 0.3, sides=8)
    g.box("cart_dark", -5.2, -2.3, z + 0.7, 5.2, 2.3, z + 1.9, 0.1)
    for e in (-1, 1):  # Frames over the wheels.
        g.box("mustard_old", -5.3, e * 2.3 - 0.12, z + 0.5, 5.3, e * 2.3 + 0.12, z + 2.2, 0.05)
        for x in (-3.6, 0, 3.6):
            g.box("cart_dark", x - 0.7, e * 2.45 - 0.08, z + 1.1, x + 0.7, e * 2.45 + 0.08, z + 1.8, 0.04)
    g.box("mustard_old", -1.6, -2.0, z + 1.9, 4.9, 2.0, z + 4.4, 0.16)  # Batteries.
    g.box("steel_dark", -1.4, -1.8, z + 4.4, 4.7, 1.8, z + 4.55, 0.04)
    for x in np.linspace(-0.6, 3.9, 6):
        g.box("steel_dark", x - 0.1, -2.06, z + 2.4, x + 0.1, 2.06, z + 4.1)
    g.box("mustard_old", -5.2, -2.0, z + 1.9, -4.9, 2.0, z + 4.2, 0.05)
    for e in (-1, 1):  # The seat has a roof on four posts.
        g.box("mustard_old", -4.9, e * 2 - 0.1, z + 1.9, -1.6, e * 2 + 0.1, z + 3.3, 0.04)
        for x in (-4.95, -1.75):
            g.box("steel_dark", x - 0.12, e * 1.9 - 0.12, z + 3.2, x + 0.12, e * 1.9 + 0.12, z + 6.6)
    g.box("mustard_old", -5.3, -2.2, z + 6.6, -1.4, 2.2, z + 6.85, 0.06)
    g.box("leather", -4.5, -0.9, z + 1.9, -3.3, 0.9, z + 2.9, 0.12)
    g.box("leather", -4.8, -0.9, z + 2.9, -4.4, 0.9, z + 4.4, 0.12)
    g.box("steel_grey", -1.95, -1.4, z + 3.4, -1.6, 1.4, z + 4.6, 0.05)
    g.rod("steel_dark", (-2.1, 0.6, z + 4.0), (-2.5, 0.6, z + 4.8), 0.07, sides=6)
    g.ball("flag_red", -2.5, 0.6, z + 4.85, 0.15, 8, 4)
    for x, e in ((5.25, 1), (-5.25, -1)):
        g.rod("steel_dark", (x - e * 0.3, 0, z + 3.4), (x + e * 0.25, 0, z + 3.4), 0.5, 0.62, 14)
        g.rod("glow_lamp" if e > 0 else "bulb_glass", (x + e * 0.25, 0, z + 3.4), (x + e * 0.3, 0, z + 3.4), 0.5, sides=14)
        g.box("cart_dark", e * 4.9, -0.6, z + 1.0, x + 0.65 * e, 0.6, z + 1.7, 0.06)
    p.collide(-5.3, -2.3, z, 5.3, 2.3, z + 4.5)
    p.collide(-5.3, -2.2, z + 6.5, -1.4, 2.2, z + 6.9)
    g.light(8, 0, 4.2, WARM, 0.9, 30)


def lathe(store):
    """The lathe of the workshop, 8 long: two feet that go up to the bed, and all the rest on the bed."""
    p = kit.prop(store, "MineLathe")
    g = p.ghost()
    g.box("steel_dark", -4.1, -1.3, 0, -1.4, 1.3, 0.3, 0.05)
    g.box("steel_dark", 2.1, -1.3, 0, 4.1, 1.3, 0.3, 0.05)
    g.box("steel_green", -4, -1.2, 0.25, -1.5, 1.2, 5.0, 0.14)  # Foot and head in one.
    g.box("steel_green", 2.2, -1.2, 0.25, 4, 1.2, 2.5, 0.1)
    g.box("steel_green", -1.6, 0.75, 0.6, 2.3, 1.1, 2.5)  # The back, from foot to foot.
    g.box("steel_grey", -1.6, -1.35, 1.35, 2.3, 1.1, 1.55, 0.04)  # Tray of the chips.
    g.box("steel_green", -1.6, -1.05, 2.1, 4.05, 1.05, 3.0, 0.06)  # Bed, with its two rails.
    for y in (-0.72, 0.72):
        g.box("steel_light", -1.6, y - 0.16, 2.95, 4.0, y + 0.16, 3.14)
    g.box("steel_dark", -3.75, -1.24, 0.7, -1.75, -1.15, 2.3, 0.03)  # Door, name and buttons.
    g.box("steel_grey", -3.75, -1.24, 3.3, -2.4, -1.15, 4.6, 0.03)
    for i, mat in enumerate(("glow_red", "glow_green")):
        g.rod(mat, (-2.0, -1.15, 4.4 - i * 0.45), (-2.0, -1.28, 4.4 - i * 0.45), 0.13, sides=10)
    for x, z in ((-3.4, 4.2), (-2.75, 3.7)):
        g.rod("steel_dark", (x, -1.2, z), (x, -1.45, z), 0.2, sides=12)
        g.beam("steel_light", (x, -1.4, z), (x + 0.3, -1.45, z + 0.32), 0.09)
    g.rod("steel_dark", (-1.55, 0, 4.1), (-1.25, 0, 4.1), 0.62, sides=18)  # Chuck, its jaws and a bar in it.
    g.rod("steel_light", (-1.25, 0, 4.1), (-0.8, 0, 4.1), 0.7, sides=18)
    for i in range(3):
        a = i * 2 * math.pi / 3 + 0.5
        g.box("steel_dark", -0.85, math.cos(a) * 0.42 - 0.12, 4.1 + math.sin(a) * 0.42 - 0.12, -0.6, math.cos(a) * 0.42 + 0.12, 4.1 + math.sin(a) * 0.42 + 0.12)
    g.rod("steel_light", (-0.9, 0, 4.1), (2.15, 0, 4.1), 0.3, sides=12)
    g.box("steel_dark", 2.3, -0.95, 3.08, 3.7, 0.95, 3.45, 0.05)  # Tail, on the rails.
    g.box("steel_green", 2.45, -0.5, 3.4, 3.6, 0.5, 4.6, 0.12)
    g.rod("steel_light", (2.05, 0, 4.1), (2.5, 0, 4.1), 0.06, 0.24, sides=10)
    g.rod("steel_light", (3.55, 0, 4.1), (3.95, 0, 4.1), 0.1, sides=8)
    g.rod("steel_dark", (3.85, 0, 4.1), (3.97, 0, 4.1), 0.5, sides=16)
    g.box("steel_dark", 0.1, -1.2, 3.08, 1.3, 1.1, 3.42, 0.04)  # Carriage: over the bed and down its front.
    g.box("steel_green", 0.1, -1.42, 2.15, 1.3, -1.0, 3.35, 0.06)
    g.rod("steel_dark", (0.45, -1.4, 2.75), (0.45, -1.62, 2.75), 0.34, sides=16)
    g.box("steel_grey", 0.4, -1.1, 3.38, 1.0, 0.1, 3.68, 0.03)
    g.box("steel_dark", 0.5, -0.95, 3.64, 0.9, -0.5, 4.12, 0.03)
    g.beam("steel_light", (0.7, -0.7, 4.0), (0.62, -0.26, 4.05), 0.13)
    g.rod("steel_light", (-1.6, -1.2, 2.45), (3.95, -1.2, 2.45), 0.07, sides=8)  # Its screw.
    g.box("steel_dark", 3.75, -1.3, 2.3, 3.95, -1.0, 2.6)
    p.collide(-4.1, -1.35, 0, 4.1, 1.3, 4.7)


def library(store):
    ores.library(store)
    if "OreCart" in store.props:
        return
    lathe(store)
    rng = np.random.default_rng(9)
    cart(kit.prop(store, "OreCart"), "cart")
    cart(kit.prop(store, "OreCartGrey"), "steel_slate")
    for name in ("Rock", *ores.GROW):
        load(kit.prop(store, "Load" + name).ghost(), name, rng)
    for name in [n for n in store.props if n.startswith(("Load", "Ore")) and not n.startswith("OreCart")]:
        stone.gather(store.props[name])
    loco(kit.prop(store, "MineLoco"))

    p = kit.prop(store, "CageLamp").ghost()  # Hangs: its hook is at z = 0.
    p.rod("steel_dark", (0, 0, 0), (0, 0, -1.1), 0.05, sides=5)
    bulb(p, 0, 0, -2.0)
    p.light(0, 0, -2.8, WARM, 1.3, 34)
    p = kit.prop(store, "CageLampOff").ghost()
    p.rod("steel_dark", (0, 0, 0), (0, 0, -1.1), 0.05, sides=5)
    bulb(p, 0, 0, -2.0, False)

    p = kit.prop(store, "Lantern").ghost()
    p.drum("rust", 0, 0, 0, 0.42, 0.45, 12)
    p.drum("glow_lamp", 0, 0, 0.45, 0.24, 0.6, 10)
    for a in range(4):
        t = a * math.pi / 2 + 0.4
        p.rod("rust", (math.cos(t) * 0.38, math.sin(t) * 0.38, 0.4), (math.cos(t) * 0.3, math.sin(t) * 0.3, 1.15), 0.04, sides=4)
    p.drum("rust", 0, 0, 1.1, 0.36, 0.3, 12, 0.16)
    p.pipe("rust", [(-0.36, 0, 1.0), (-0.3, 0, 1.75), (0.3, 0, 1.75), (0.36, 0, 1.0)], 0.03, 4)
    p.light(0, 0, 1.6, WARM, 0.55, 18)

    p = kit.prop(store, "Helmet").ghost()
    p.ball("mine_yellow", 0, 0, 0, 0.62, 14, 5, 0, 90, 0.85)
    p.lathe("mine_yellow", 0, 0, [(0.5, 0.05), (0.8, 0.0), (0.8, 0.06), (0.55, 0.14)], 14)
    p.rod("steel_dark", (0, -0.5, 0.3), (0, -0.72, 0.32), 0.16, 0.2, 8)

    p = kit.prop(store, "PickLying").ghost()
    pick(p, lie=True)
    p = kit.prop(store, "ToolRack")  # On a wall at +y. 7 long.
    g = p.ghost()
    for z in (1.0, 3.6):
        g.box("timber", -3.6, -0.35, z, 3.6, -0.1, z + 0.45, 0.04)
    for x in (-3.3, 3.3):
        g.box("timber", x - 0.25, -0.2, 0, x + 0.25, 0, 5, 0.04)
    for i, x in enumerate((-2.6, -1.5, 1.6, 2.6)):
        (pick if i % 2 == 0 else shovel)(g, x, -0.6, 0.1, (-8, 5, 10, -4)[i])
    g.box("timber", -0.8, -1.1, 3.2, 1.0, -0.1, 3.35, 0.03)
    for i, x in enumerate((-0.4, 0.55)):
        q = g.to(x, -0.6, 3.35, i * 30)
        q.ball("mine_yellow", 0, 0, 0, 0.5, 12, 4, 0, 90, 0.85)
    p.collide(-3.6, -1.1, 0, 3.6, 0, 4.5)

    p = kit.prop(store, "PowderBox")  # Explosives. 3.2 x 2.2.
    g = p.ghost()
    for i in range(3):
        g.box("wood_light", -1.6, -1.1, 0.12 + i * 0.6, 1.6, 1.1, 0.66 + i * 0.6, 0.04)
    for x in (-1.3, 1.3):
        for e in (-1, 1):
            g.box("wood_old", x - 0.2, e * 1.16 - 0.06, 0, x + 0.2, e * 1.16 + 0.06, 1.95)
    g.text("paint_red", "EXPLOSIVES", 0, -1.13, 0.86, 0.44, font="STENCIL")
    p.collide(-1.6, -1.2, 0, 1.6, 1.2, 1.95)
    p = kit.prop(store, "PowderOpen")
    g = p.ghost()
    for a in ((-1.6, -1.1, 1.6, -0.95), (-1.6, 0.95, 1.6, 1.1), (-1.6, -1.1, -1.45, 1.1), (1.45, -1.1, 1.6, 1.1)):
        g.box("wood_light", a[0], a[1], 0.1, a[2], a[3], 1.4)
    g.box("wood_old", -1.6, -1.1, 0, 1.6, 1.1, 0.2)
    for i in range(6):
        for j in range(2):
            g.rod("flag_red", (-1.25 + i * 0.5, -0.85 + j * 0.9, 0.95 + rng.uniform(0, 0.15)), (-1.25 + i * 0.5, -0.05 + j * 0.9, 0.95 + rng.uniform(0, 0.15)), 0.2, sides=8)
    g.text("paint_red", "EXPLOSIVES", 0, -1.11, 0.5, 0.44, font="STENCIL")
    p.collide(-1.6, -1.1, 0, 1.6, 1.1, 1.4)

    p = kit.prop(store, "TimberPile")  # Logs for the galleries. 11 long, on x.
    g = p.ghost()
    for x in (-3.8, 3.8):
        g.box("timber_dark", x - 0.4, -3, 0, x + 0.4, 3, 0.5)
    for row, many in enumerate((4, 3, 2)):
        for i in range(many):
            y = (i - (many - 1) / 2) * 1.42
            log(g, "timber" if (i + row) % 2 else "timber_old", (-5.5 + rng.uniform(-0.4, 0.4), y, 1.2 + row * 1.22), (5.5 + rng.uniform(-0.4, 0.4), y, 1.2 + row * 1.22), 0.7)
    p.collide(-5.5, -2.8, 0, 5.5, 2.8, 1.9)
    p.collide(-5.5, -1.6, 1.9, 5.5, 1.6, 4.2)

    p = kit.prop(store, "Compressor")  # On two wheels, 9 long on x.
    g = p.ghost()
    g.box("mustard_old", -3.6, -1.9, 1.4, 3.4, 1.9, 4.9, 0.35)
    g.box("steel_dark", -3.7, -2.0, 1.2, 3.5, 2.0, 1.5, 0.05)
    for i in range(7):
        for e in (-1, 1):
            g.box("steel_dark", -2.9 + i * 0.42, e * 1.92 - 0.05, 2.1, -2.7 + i * 0.42, e * 1.92 + 0.05, 4.2)
    for e in (-1, 1):
        g.rod("tyre", (0, e * 2.0, 1.1), (0, e * 2.6, 1.1), 1.1, sides=18)
        g.rod("steel_grey", (0, e * 2.6, 1.1), (0, e * 2.66, 1.1), 0.55, sides=12)
        g.prism("mustard_old", [(-1.5, 1.4), (1.5, 1.4), (1.1, 2.5), (-1.1, 2.5)], "y", e * 1.95, e * 2.7)
    g.beam("steel_dark", (3.4, 0, 1.3), (6, 0, 1.0), 0.35)
    g.rod("steel_dark", (5.4, 0, 0), (5.4, 0, 1.3), 0.14, sides=6)
    g.rod("steel_dark", (-2.6, 0.9, 4.9), (-2.6, 0.9, 6.2), 0.22, sides=8)
    g.box("steel_grey", 1.2, -1.96, 2.4, 2.8, -1.9, 4.1, 0.03)
    for x in (1.6, 2.3):
        g.rod("linen", (x, -2.02, 3.6), (x, -1.95, 3.6), 0.28, sides=12)
    p.collide(-3.7, -2.6, 0, 3.5, 2.6, 4.9)

    p = kit.prop(store, "MineFan")  # Pushes air into the duct. Along x; its axis is at z = 0 and it hangs.
    g = p.ghost()
    g.rod("mustard_old", (-2.4, 0, 0), (2.4, 0, 0), 1.75, sides=20, caps=False)
    g.lathe("steel_dark", 0, 0, [(0.01, 0), (0.01, 0.01)], 6)
    for x in (-2.4, 0, 2.4):
        g.rod("steel_dark", (x - 0.14, 0, 0), (x + 0.14, 0, 0), 1.88, sides=20, caps=abs(x) < 1)
    g.rod("steel_dark", (2.0, 0, 0), (2.7, 0, 0), 0.5, 0.3, 10)
    for a in range(8):
        t = a * math.pi / 4
        g.beam("steel_grey", (2.2, math.cos(t) * 0.4, math.sin(t) * 0.4), (2.2, math.cos(t) * 1.65, math.sin(t) * 1.65), 0.5, 0.12, up=(1, 0.5, 0))
    for x in (-1.6, 1.6):
        g.rod("steel_dark", (x, 0, 1.7), (x, 0, 3.6), 0.09, sides=5)

    p = kit.prop(store, "RockDrill")  # On its leg, against a face at -y.
    g = p.ghost()
    g.rod("steel_light", (0, -4.6, 3.3), (0, -0.4, 3.3), 0.1, sides=8)
    g.box("mustard_old", -0.45, -0.6, 2.85, 0.45, 1.7, 3.75, 0.16)
    g.rod("steel_dark", (0, 1.7, 3.3), (0, 2.2, 3.3), 0.3, sides=10)
    g.rod("steel_dark", (-0.9, 1.9, 3.5), (0.9, 1.9, 3.5), 0.12, sides=6)
    g.rod("steel_dark", (0, 0.6, 3.0), (0.2, 3.4, 0.2), 0.2, 0.14, 8)
    g.rod("steel_light", (0.1, 2.0, 1.6), (0.2, 3.5, 0.0), 0.12, sides=6)
    g.pipe("rubber", [(0, 2.1, 3.1), (0.5, 3.0, 1.4), (1.2, 3.6, 0.2), (1.6, 6.5, 0.15), (2.6, 9.0, 0.15)], 0.13, 6)
    p.collide(-0.6, -1, 0, 0.6, 3.4, 3.8)

    p = kit.prop(store, "Pump")
    g = p.ghost()
    g.box("steel_dark", -2.2, -1.1, 0, 2.2, 1.1, 0.35, 0.05)
    g.rod("steel_green", (-1.9, 0, 1.3), (0.4, 0, 1.3), 0.85, sides=16)
    g.rod("steel_dark", (0.4, 0, 1.3), (1.6, 0, 1.3), 1.05, sides=16)
    g.pipe("rust", [(1.6, 0, 1.3), (2.6, 0, 1.3), (2.6, 0, 3.4)], 0.3)
    p.collide(-2.2, -1.1, 0, 2.6, 1.1, 2.3)

    p = kit.prop(store, "Hoist")  # The winch of the shaft: its drum is along x, the cable goes to -y.
    g = p.ghost()
    g.box("concrete_old", -4.6, -3.0, 0, 5.4, 3.0, 0.7, 0.1)
    g.rod("rope_steel", (-2.4, 0, 3.4), (2.4, 0, 3.4), 1.5, sides=22)
    for i in range(13):
        g.rod("rail", (-2.3 + i * 0.36, 0, 3.4), (-2.12 + i * 0.36, 0, 3.4), 1.6, sides=20)
    for e in (-1, 1):
        g.rod("mustard_old", (e * 2.4, 0, 3.4), (e * 2.7, 0, 3.4), 2.3, sides=24)
        g.prism("cart_dark", [(-2.0, 0.7), (2.0, 0.7), (0.6, 4.1), (-0.6, 4.1)], "x", e * 3.1 - 0.2, e * 3.1 + 0.2)
        g.rod("steel_dark", (e * 2.6, 0, 3.4), (e * 3.6, 0, 3.4), 0.4, sides=10)
    g.box("steel_green", 3.5, -1.3, 0.7, 5.2, 2.6, 3.0, 0.15)
    g.rod("steel_green", (4.35, -1.2, 3.4), (4.35, 2.4, 3.4), 0.95, sides=14)
    g.rod("steel_dark", (-3.7, -1.6, 0.7), (-3.9, -2.4, 4.4), 0.11, sides=6)
    g.ball("flag_red", -3.9, -2.4, 4.5, 0.24, 8, 4)
    p.collide(-4.6, -3, 0, 5.4, 3, 0.7)
    p.collide(-3.4, -2.2, 0.7, 5.2, 2.6, 5.4)

    p = kit.prop(store, "MineCage")  # 9 x 9 inside of the shaft, 10 high. Open at -y.
    g = p.ghost()
    g.box("plate", -4.4, -4.4, 0, 4.4, 4.4, 0.35)
    g.box("rust", -4.5, -4.5, 9.6, 4.5, 4.5, 9.9)
    for x in (-4.3, 4.3):
        for y in (-4.3, 4.3):
            g.box("mustard_old", x - 0.22, y - 0.22, 0, x + 0.22, y + 0.22, 9.9)
    for x in (-4.3, 4.3):
        for z in (1.3, 2.6, 4.0, 7.2):
            g.box("mustard_old", x - 0.08, -4.3, z, x + 0.08, 4.3, z + 0.3)
        for y in np.linspace(-3.4, 3.4, 9):
            g.box("rust", x - 0.05, y - 0.06, 0.3, x + 0.05, y + 0.06, 4.1)
    for z in (1.3, 2.6, 4.0, 7.2):
        g.box("mustard_old", -4.3, 4.22, z, 4.3, 4.38, z + 0.3)
    for x in np.linspace(-3.4, 3.4, 9):
        g.box("rust", x - 0.06, 4.25, 0.3, x + 0.06, 4.35, 4.1)
    for e in (-1, 1):
        g.beam("cart_dark", (e * 3.8, 0, 9.9), (0, 0, 13.2), 0.35)
    g.box("cart_dark", -0.5, -0.4, 12.8, 0.5, 0.4, 14.0, 0.08)
    p.collide(-4.4, -4.4, 0, 4.4, 4.4, 0.35)
    p.collide(-4.5, -4.5, 9.6, 4.5, 4.5, 9.9)
    p.collide(-4.4, -4.4, 0.3, -4.2, 4.4, 9.6)
    p.collide(4.2, -4.4, 0.3, 4.4, 4.4, 9.6)
    p.collide(-4.4, 4.2, 0.3, 4.4, 4.4, 9.6)

    for i in range(6):  # Loose stones, of the pit and of the mine.
        r = np.random.default_rng(40 + i)
        size = r.uniform((3.4, 3.0, 2.4), (5.2, 4.4, 3.6))
        for tail, mat in (("", "rock_red"), ("Grey", "mine_dark")):
            p = kit.prop(store, f"Boulder{tail}{i}")
            body = stone.lump(np.random.default_rng(50 + i), size, 3, 0.25, 12)
            stone.put(p.ghost(), mat, (body[0] + (0, 0, size[2] * 0.36), body[1]))
            p.collide(-size[0] * 0.4, -size[1] * 0.4, 0, size[0] * 0.4, size[1] * 0.4, size[2] * 0.76)
    for tail, mats_ in (("", ("rock_red", "wall_deep")), ("Grey", ("mine_dark", "ore_host"))):
        for i in range(3):
            r = np.random.default_rng(60 + i)
            p = kit.prop(store, f"Rubble{tail}{i}").ghost()
            for j in range(26):
                a, d = r.uniform(0, 6.3), abs(r.normal()) * 2.4
                s = r.uniform(0.4, 1.5) * (1.25 - min(d, 5) * 0.14)
                stone.put(p, mats_[j % 2], stone.chip(r, (s, s * 0.85, s * 0.7), 10), (math.cos(a) * d, math.sin(a) * d, s * 0.22), stone.frame((r.normal() * 0.3, r.normal() * 0.3, 1), a))


def show(k):
    library(k.store)
    g = k
    g.box("mine_floor", -60, -40, -1, 60, 40, 0)
    x = -44
    from field import Way

    way = Way([(-50, 0, 0), (0, 0, 0), (50, 6, 0)])
    track(k, way, 0, way.long, np.random.default_rng(1))
    for i, n in enumerate(("Rock", "Coal", "Iron", "Copper", "Quartz", "Gold", "Uranium")):
        k.put("OreCart" if i % 2 else "OreCartGrey", x + i * 7.4, 0, 0)
        k.put("Load" + n, x + i * 7.4, 0, 0)
    k.put("MineLoco", 16, 0.6, 0, 4)
    for i, n in enumerate(("ToolRack", "PowderBox", "PowderOpen", "TimberPile", "Compressor", "RockDrill", "Pump", "Hoist", "MineCage")):
        k.put(n, -42 + i * 10.5, -16, 0)
    for i, n in enumerate(("Lantern", "Helmet", "PickLying", "Boulder0", "Boulder3", "BoulderGrey1", "Rubble0", "RubbleGrey1")):
        k.put(n, -42 + i * 7, -28, 0)
