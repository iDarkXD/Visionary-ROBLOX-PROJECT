"""The camp of the Visionaries, inside the ruin: a wall of whatever stood up, and behind it what they took from the convoy.
Nothing is new, nothing is straight, and the eye is painted everywhere.
"""

import math

import numpy as np

import base
import clutter
import kit
import lib
import military
import plan
import response
import shapes
import vehicles

base.mats.TABLE.update({  # Sheets that have been out in the rain for years.
    "scrap_zinc": ("ChapaCorrugada_Zinc", "A39C90", 12),
    "scrap_pale": ("AceroCorten_BlancoTotal", "847C6E", 10),
    "scrap_rust": ("AceroCorten_BlancoTotal", "7E5B43", 10),
    "scrap_green": ("AceroCorten_BlancoTotal", "4C5A4B", 10),
})
SHEETS = ("scrap_zinc", "scrap_pale", "scrap_rust", "scrap_green", "wood_old", "rust")
PALLET = 0.72
W, D, GATE = 88, 78, 13  # Half of the camp, and half of its two ways in, at the east and at the west.


def leaning(degrees):
    """Turned around x: what stands leans towards +y."""
    a, m = math.radians(degrees), np.eye(4)
    m[1:3, 1:3] = [[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]
    return m


def fence(k, rng, long, low=8.5, high=13.5):
    """A wall of sheets along x from the origin, its outside at -y. One sheet over the edge of the next."""
    x = 0
    while x < long - 0.1:
        w = min(rng.uniform(3.2, 6.0), long - x)
        if long - x - w < 1.5:
            w = long - x
        h, mat = rng.uniform(low, high), SHEETS[rng.integers(len(SHEETS))]
        p = k.to(x + w / 2, rng.uniform(-0.12, 0.12)).tilt(leaning(rng.uniform(-3, 3))).ghost()
        a, b = rng.uniform(-0.5, 0.5, 2)
        u = w / 2 + 0.25
        p.hexa(mat, [(-u, -0.1, -0.4), (u, -0.1, -0.4), (u, 0.1, -0.4), (-u, 0.1, -0.4)], [(-u, -0.1, h + a), (u, -0.1, h + b), (u, 0.1, h + b), (-u, 0.1, h + a)])
        if rng.random() < 0.3:  # A patch.
            z = rng.uniform(2, h - 3)
            p.to(rng.uniform(-0.8, 0.8), -0.16, z, 0).box(SHEETS[rng.integers(len(SHEETS))], -1.4, -0.06, -1.2, 1.4, 0.04, 1.2)
        x += w
    k.collide(0, -0.45, 0, long, 0.45, low)
    g, n = k.ghost(), max(2, round(long / 8))
    for i in range(n + 1):  # What holds it, inside.
        x = 0.4 + (long - 0.8) * i / n
        g.box("wood_old", x - 0.25, 0.5, 0, x + 0.25, 1.0, low - 0.4)
        if 0 < i < n:
            g.beam("wood_old", (x, 4.0, 0), (x, 0.8, low * 0.72), 0.36)
    for z in (2.4, low - 1.6):
        g.beam("wood_old", (0.2, 0.65, z), (long - 0.2, 0.65, z + rng.uniform(-0.3, 0.3)), 0.3, 0.5)
    for _ in range(round(long / 4)):  # Bars, sharpened outwards.
        x, z = rng.uniform(1, long - 1), rng.uniform(4.5, low - 1)
        g.rod("rust", (x, 0.4, z), (x + rng.uniform(-0.6, 0.6), -3.0, z + rng.uniform(0.6, 1.8)), 0.12, 0.01, 6)


def shack(k, rng, w, d, front=9.4, back=7.8, floor=True):
    """A roof of sheets over three walls: it is open at -y. w x d, a person fits everywhere."""
    x, y = w / 2, d / 2
    for s in (-1, 1):
        side = k.to(s * x, -y if s > 0 else y, 0, 90 * s)
        fence_wall(side, rng, d, front if s > 0 else back, back if s > 0 else front)
    fence_wall(k.to(x, y, 0, 180), rng, w, back, back)
    g = k.ghost()
    for u in (-x, 0, x) if w > 16 else (-x, x):
        g.box("wood_old", u - 0.25, -y - 0.25, 0, u + 0.25, -y + 0.25, front)
        k.collide(u - 0.25, -y - 0.25, 0, u + 0.25, -y + 0.25, front)
        g.beam("wood_old", (u, -y - 1.2, front + 0.2), (u, y + 0.6, back), 0.4)
    g.beam("wood_old", (-x - 0.4, -y, front - 0.15), (x + 0.4, -y, front - 0.15), 0.4)
    u, rise = -x - 0.8, (back - front) / d
    while u < x + 0.7:
        q = min(rng.uniform(3.4, 5.4), x + 0.8 - u)
        a, b, t = -y - rng.uniform(1.2, 2.6), y + rng.uniform(0.6, 1.4), rng.uniform(0.42, 0.56)
        z = lambda v: front + (v + y) * rise + t
        g.hexa(SHEETS[rng.integers(4)], [(u - 0.2, a, z(a)), (u + q, a, z(a)), (u + q, b, z(b)), (u - 0.2, b, z(b))], [(u - 0.2, a, z(a) + 0.1), (u + q, a, z(a) + 0.1), (u + q, b, z(b) + 0.1), (u - 0.2, b, z(b) + 0.1)])
        u += q
    m = np.eye(4)
    m[1:3, 1:3] = [[math.cos(math.atan(rise)), -math.sin(math.atan(rise))], [math.sin(math.atan(rise)), math.cos(math.atan(rise))]]
    m[2, 3] = (front + back) / 2 + 0.5
    k.collide(-x, -y - 1, -0.1, x, y + 0.5, 0.2, m)
    for _ in range(3):  # Tyres and stones, so that the wind does not take it.
        v = rng.uniform(-y + 1, y - 1)
        shapes.chunk(g, rng, "coping_old", rng.uniform(-x + 1, x - 1), v, front + (v + y) * rise + 0.7, rng.uniform(0.5, 0.9))
    if floor:
        g.box("canvas_grey", -x + 0.5, -y + 0.4, 0, x - 0.5, y - 0.6, 0.05)
    g.rod("steel_dark", (0, 0, front - 0.6), (0, 0, front - 1.6), 0.05, sides=5)
    g.ball("glow", 0, 0, front - 1.9, 0.32, 10, 6)
    k.light(0, 0, front - 2.3, (1, 0.75, 0.45), 0.6, max(w, d) * 1.1)


def fence_wall(k, rng, long, h0, h1):
    """A side of a shack along x from the origin: its outside at -y."""
    g, x = k.ghost(), 0
    while x < long - 0.1:
        w = min(rng.uniform(3, 5.4), long - x)
        if long - x - w < 1.2:
            w = long - x
        z = lambda u: h0 + (h1 - h0) * u / long + 0.3
        y = rng.uniform(-0.06, 0.06)
        g.hexa(SHEETS[rng.integers(len(SHEETS))], [(x, y - 0.08, -0.2), (x + w + 0.1, y - 0.08, -0.2), (x + w + 0.1, y + 0.08, -0.2), (x, y + 0.08, -0.2)], [(x, y - 0.08, z(x)), (x + w + 0.1, y - 0.08, z(x + w)), (x + w + 0.1, y + 0.08, z(x + w)), (x, y + 0.08, z(x))])
        x += w
    k.collide(0, -0.2, 0, long, 0.2, min(h0, h1))


def post(k, rng, h=13):
    """A scaffold to watch from: 10 x 10, its ladder at +y, and it looks to -y."""
    g = k.ghost()
    for x in (-4.6, 4.6):
        for y in (-4.6, 4.6):
            g.rod("steel_light", (x, y, 0), (x, y, h + 9), 0.2, sides=8)
            k.collide(x - 0.25, y - 0.25, 0, x + 0.25, y + 0.25, h + 9)
    for z in (0.8, h / 2, h - 0.4):
        for a, b in (((-4.6, -4.6), (4.6, -4.6)), ((-4.6, 4.6), (4.6, 4.6)), ((-4.6, -4.6), (-4.6, 4.6)), ((4.6, -4.6), (4.6, 4.6))):
            if z == 0.8 and a[1] == b[1] == 4.6:
                continue
            g.rod("steel_light", (*a, z), (*b, z), 0.15, sides=6)
    for x in (-4.6, 4.6):
        g.rod("steel_light", (x, -4.6, 0.8), (x, 4.6, h / 2), 0.12, sides=6)
        g.rod("steel_light", (x, 4.6, h / 2), (x, -4.6, h - 0.4), 0.12, sides=6)
    for i in range(7):  # Planks, but where the ladder goes through.
        y = -5.2 + i * 1.2
        g.box("wood_old", -5.2 + rng.uniform(-0.6, 0), y + 0.04, h, 5.2 + rng.uniform(0, 0.6), y + 1.14, h + 0.25)
    k.collide(-5.2, -5.2, h, 5.2, 3.2, h + 0.25)
    g.box("wood_old", -5.2, 3.2, h, -1.4, 5.1, h + 0.25)
    g.box("wood_old", 1.4, 3.2, h, 5.2, 5.1, h + 0.25)
    k.collide(-5.2, 3.2, h, -1.4, 5.1, h + 0.25)
    k.collide(1.4, 3.2, h, 5.2, 5.1, h + 0.25)
    for a, b, yaw in ((-4.8, -4.9, 0), (4.9, -4.8, 90), (-4.9, 4.8, -90)):
        s = k.to(a, b, h, yaw).ghost()
        for i in range(2):
            z = rng.uniform(3.2, 4.2)
            s.box(SHEETS[rng.integers(3)], i * 4.8, -0.12 - 0.05 * i, 0.2, i * 4.8 + 4.9, 0.02 - 0.05 * i, z)
        k.to(a, b, h, yaw).collide(0, -0.2, 0.2, 9.6, 0.1, 3.4)
    p = [(-5.8, -6, h + 9.6), (5.8, -6, h + 9.2), (5.8, 5.6, h + 8.6), (-5.8, 5.6, h + 9.0)]
    g.hexa("scrap_zinc", p, [(x, y, z + 0.12) for x, y, z in p])
    for x in (-0.95, 0.95):
        g.rod("steel_light", (x, 5.0, 0), (x, 5.0, h + 3.4), 0.12, sides=6)
    for i in range(int(h / 1.1) + 1):
        g.rod("steel_light", (-0.95, 5.0, 0.8 + i * 1.1), (0.95, 5.0, 0.8 + i * 1.1), 0.08, sides=6)
    k.collide(-1, 4.9, 0, 1, 5.1, h)
    k.mark("Ladder", 0, 5.4, 0, 180, height=h)
    k.put("Chair", -2.6, 0.6, h + 0.25, 20)
    k.put("AmmoBox", 3, -2.8, h + 0.25, 10)
    k.mark("Lookout", 0, -2, h + 0.25, 180)


def banner(k, w, h, mat="flag_red", ink="paint_white", r=None):
    """A cloth that hangs from z = 0 down, with the eye. It looks to -y, and has the eye at its two faces."""
    g = k.ghost()
    n = 8
    at = lambda i, z, y: (-w / 2 + w * i / n, y, z)
    tail = (0, 1.1, 0.3, 1.5, 0.6, 1.8, 0.4, 1.2, 0.1)
    for y, turn in ((-0.03, False), (0.03, True)):
        pts = [at(i, 0, y) for i in range(n + 1)] + [at(i, -h + tail[i], y) for i in range(n + 1)]
        g.mesh(mat, pts, [((n + 1 + i, n + 2 + i, i + 1, i) if not turn else (i, i + 1, n + 2 + i, n + 1 + i)) for i in range(n)])
    r = r or w * 0.36
    clutter.eye(k, 0, -h * 0.45, r, ink, -0.06)
    clutter.eye(k.to(0, 0, 0, 180), 0, -h * 0.45, r, ink, -0.06)
    g.rod("wood_old", (-w / 2 - 0.5, 0, 0.1), (w / 2 + 0.5, 0, 0.1), 0.16, sides=6)


def props(store):
    if "Mattress" in store.props:
        return
    p = kit.prop(store, "Mattress")  # On the ground: 3.6 x 7.6.
    g = p.ghost()
    g.box("linen", -1.8, -3.8, 0, 1.8, 3.8, 0.75, 0.15)
    g.box("canvas_grey", -1.7, -3.6, 0.75, 1.75, 1.2, 0.92, 0.08)
    g.box("towel", -1.1, 2.2, 0.75, 1.1, 3.5, 1.15, 0.18)
    p = kit.prop(store, "FireBarrel")
    g = p.ghost()
    g.lathe("rust", 0, 0, [(0, 0), (1.15, 0), (1.15, 3.6), (1.0, 3.6), (1.0, 2.9), (0, 2.9)], 18)
    g.lathe("glow_ember", 0, 0, [(0.96, 2.94), (0, 3.05)], 14)
    for i in range(7):
        a = i * 0.9
        g.box("glow_ember", math.cos(a) * 1.16 - 0.12, math.sin(a) * 1.16 - 0.12, 0.8, math.cos(a) * 1.16 + 0.12, math.sin(a) * 1.16 + 0.12, 1.3)
        g.beam("burnt_dark", (math.cos(a) * 0.8, math.sin(a) * 0.8, 2.8), (-math.cos(a) * 0.3, -math.sin(a) * 0.3, 4.2), 0.22)
    p.collide(-1.1, -1.1, 0, 1.1, 1.1, 3.6)
    p.light(0, 0, 5, (1, 0.5, 0.18), 1.4, 26)
    p = kit.prop(store, "Log")  # To sit on: 8 long.
    p.ghost().rod("bark_dead", (-4, 0, 0.95), (4, 0, 0.95), 1.0, 0.9, 10)
    for x in (-4, 4):
        p.ghost().rod("wood_light", (x, 0, 0.95), (x + 0.02 * (1 if x > 0 else -1), 0, 0.95), 0.85, sides=10)
    p.collide(-4, -0.9, 0, 4, 0.9, 1.8)
    p = kit.prop(store, "CarSeat")  # Taken from a car: it is lower than a chair.
    g = p.ghost()
    g.box("ballistic_black", -1.3, -1.4, 0.2, 1.3, 1.1, 1.2, 0.2)
    g.hexa("ballistic_black", [(-1.2, 0.7, 1.0), (1.2, 0.7, 1.0), (1.2, 1.3, 1.0), (-1.2, 1.3, 1.0)], [(-1.0, 1.4, 4.0), (1.0, 1.4, 4.0), (1.0, 1.9, 4.0), (-1.0, 1.9, 4.0)])
    g.box("steel_dark", -1.2, -1.2, 0, 1.2, 1.0, 0.2)
    p.collide(-1.3, -1.4, 0, 1.3, 1.4, 1.2)
    lib.load(store, "Sofa", "Armchair", "Truck_2", "MilitaryCrate", "WoodenCrate", "AmmoBox", "Chair", "Bench", "ToolCart")


# ------------------------------------------------------------------------------- What it is made of


def around(k, rng):
    """The wall. The bus, the containers and the cars were already heavy: they only had to be pushed there."""
    s = k.store
    w = k.of("Campamento muro")

    def run(x, y, yaw, *parts):
        """Pieces one after another along a side: numbers are sheets of that length."""
        f, u = w.to(x, y, 0, yaw), 0
        for p in parts:
            if isinstance(p, (int, float)):
                fence(f.to(u, 0), rng, p)
                u += p
                continue
            name, long, turn, *more = p
            f.put(name, u + long / 2, 2.0, 0, turn + rng.uniform(-1.5, 1.5))
            for over, z, du in more:
                f.put(over, u + long / 2 + du, 2.0, z, turn + rng.uniform(-5, 5))
            u += long

    bus, red, blue = vehicles.charred(s, "Bus0"), vehicles.charred(s, "Car1"), "Car2"
    run(-W, -D, 0, 22, (bus, 43, 90), 16, ("Container0", 21, 0, ("Container2", 8.62, 0.3)), 24, ("Container1", 21, 0), 29)
    run(W, D, 180, 30, ("Container2", 21, 0), 26, ("Container0", 21, 0, ("Container1", 8.62, -0.3)), 34, ("Bus1", 43, -90), 1)
    run(W, -D, 90, 18, ("Container1", 21, 0), D - GATE - 39)
    run(W, GATE, 90, D - GATE - 40, (red, 19, 90), 21)
    run(-W, D, -90, 24, ("Container2", 21, 0), D - GATE - 45)
    run(-W, -GATE, -90, D - GATE - 42, (blue, 19, -90), 23)
    for s_ in (-1, 1):  # The ways in: two leaves of sheet, open, between two posts, with a cable and the eye over them.
        g = w.to(s_ * W, 0, 0, 90 * s_)
        for u in (-GATE, GATE):
            g.box("rust", u - 0.6, -0.6, 0, u + 0.6, 0.6, 18, 0.1)
            leaf = g.to(u, 0.8, 0.5, 90 - math.copysign(16, u))
            for i in range(3):
                leaf.ghost().box(SHEETS[(i + (u > 0)) % 4], i * 3.6, -0.1 - 0.04 * i, 0, i * 3.6 + 3.8, 0.1 - 0.04 * i, 9 + rng.uniform(-0.8, 0.8))
            for z in (1.4, 7.4):
                leaf.ghost().box("steel_dark", 0, 0.12, z, 11, 0.4, z + 0.4)
            leaf.collide(0, -0.2, 0, 11, 0.4, 9)
        g.box("rust", -GATE - 1, -0.4, 16.6, GATE + 1, 0.4, 17.4)
        banner(g.to(0, 0, 16.4), 7.4, 5.8)
        for u in (-9, 9):
            g.ghost().pipe("steel_dark", [(u, 0, 16.6), (u, 0, 14.4)], 0.05, 5)
            g.put("GasMask" if u < 0 else "Helmet", u, 0.2 if u < 0 else 0, 13.6, 0)
        g.mark("Gate", 0, 0, 0, 0, width=2 * GATE)
    for x, y, yaw, words, size in ((W + 0.6, -26, 90, "NO UNIFORMS PAST HERE", 1.5), (W + 0.6, 25.6, 90, "WE SAW IT COMING", 1.6), (-W - 0.6, 23.2, -90, "TURN BACK", 1.9)):
        q = w.to(x, y, 0, yaw)
        q.ghost().box("wood_old", -9.4 if x < 0 else -11, -0.1, 4.2, 9.4 if x < 0 else 11, 0.1, 7.4)
        q.text("paint_white", words, 0, -0.13, 5.1, size, font="HAND")
    # Trenches of tyres and wire before the gates, that make one go in slowly.
    for s_ in (-1, 1):
        for y in (-22, 22):
            w.put("Tyres", s_ * (W + 6), y, 0, 20)
        w.put("WireCoil", s_ * (W + 7), -30, 0, 90)
        w.put("WireCoil", s_ * (W + 7), 30, 0, 90)


def heart(k, rng):
    """The fire, and where they sit to listen."""
    k = k.of("Campamento centro")
    shapes.disc(k, "land_burnt", 0, 0, 17, 0.03, 4, 0.2, 40)
    shapes.soot(k, 0, 0, 8, 0.05, "soot", 9)
    g = k.ghost()
    for i in range(13):
        a = 2 * math.pi * i / 13
        shapes.chunk(k, rng, "coping_old", math.cos(a) * 4.2, math.sin(a) * 4.2, 0, rng.uniform(1.0, 1.5))
    shapes.heap(k, "land_burnt", (-3.6, -3.6, 3.6, 3.6), lambda u, v: max(0, 0.9 * (1 - math.hypot(u, v) / 3.6)), 1.2, 3, 0.15)
    for i in range(8):
        a = 2 * math.pi * i / 8 + rng.uniform(-0.2, 0.2)
        g.rod("burnt_dark", (math.cos(a) * 2.9, math.sin(a) * 2.9, 0.4), (-math.cos(a) * 0.3, -math.sin(a) * 0.3, 3.6 + rng.uniform(-0.4, 0.6)), 0.32, 0.22, 8)
        g.ball("glow_ember", math.cos(a + 0.4) * 1.5, math.sin(a + 0.4) * 1.5, 0.7, 0.45, 8, 5)
    k.collide(-3, -3, 0, 3, 3, 3)
    k.light(0, 0, 6, (1, 0.5, 0.18), 3.2, 55)
    k.mark("Fire", 0, 0, 1, 0, size=6)
    for name, a, r in (("Log", 40, 12), ("Log", 100, 12), ("CarSeat", 150, 11), ("CarSeat", 172, 11.4), ("Sofa", 215, 12), ("Log", 275, 12), ("CarSeat", 318, 11), ("Tyres", 345, 11)):
        q = math.radians(a)
        k.put(name, math.cos(q) * r, math.sin(q) * r, 0, a - 90)
    # The mast: what they believe in, where everybody sees it.
    m = k.to(0, 24)
    for i in range(3):
        m.drum("coping_old", 0, 0, i * 0.7, 3.2 - i * 0.8, 0.7, 8)
    m.ghost().rod("wood_old", (0, 0, 2), (0, 0, 27), 0.45, 0.3, 8)
    m.collide(-0.5, -0.5, 2, 0.5, 0.5, 27)
    m.ghost().rod("wood_old", (-6, -0.4, 24.6), (6, -0.4, 24.6), 0.25, sides=8)
    banner(m.to(0, -0.75, 24.4), 9, 11, r=3.3)
    for i, x in enumerate((-5.6, 5.6)):
        m.ghost().rod("linen", (x, -0.4, 24.4), (x, -0.4, 21.6), 0.04, sides=4)
        m.put("GasMask", x, -0.2, 20.7, 0)


def homes(k, rng):
    k = k.of("Campamento chozas")
    for i, (x, y, yaw, w, d) in enumerate(((-68, 58, 0, 18, 15), (-44, 60, 2, 16, 14), (66, 58, -2, 18, 15), (-70, -58, 180, 18, 15), (24, -61, 181, 16, 13))):
        h = k.to(x, y, 0, yaw)
        shack(h, rng, w, d)
        n = 0
        for u in np.arange(-w / 2 + 2.8, w / 2 - 2, 4.6):
            if n < (3, 2, 3, 3, 2)[i]:
                h.put("Mattress", u, d / 2 - 5.2, 0.05, rng.uniform(-4, 4))
            n += 1
        response.loot(h, ("WoodenCrate", "MilitaryCrate", "WoodenCrate", "MilitaryCrate", "WoodenCrate")[i], w / 2 - 3.2, -d / 2 + 3, 0.05, 90 if i % 2 == 0 else 80)
        response.dropped(h, rng, ("Cans", "Backpack1", "BoxOpen", "Duffel", "Helmet"), -w / 2 + 2, -d / 2 + 2, w / 2 - 5, d / 2 - 9.8, 3, 0.06)
        if i in (1, 3):
            clutter.eye(h.to(w / 2 + 0.16, 0, 0, 90), 0, 4.4, 2.2)
    for x, y in ((-55, 40), (50, 44), (-52, -44)):
        k.put("FireBarrel", x, y)
        k.mark("Fire", x, y, 3, 0, size=2)


def chief(k, rng):
    """The one who speaks: between two containers, under the canvas of a truck of the army."""
    k = k.of("Campamento jefe").to(8, 58)
    for s in (-1, 1):
        k.put(f"Container{1 + (s > 0)}", s * 16, 1, 0, 90)
    g = k.ghost()
    n = 6
    for i in range(n):  # The canvas, that hangs in the middle.
        z = lambda t: 13.4 - 2.2 * math.sin(math.pi * t)
        a, b = i / n, (i + 1) / n
        x0, x1 = -13 + 26 * a, -13 + 26 * b
        q = [(x0, -10, z(a)), (x1, -10, z(b)), (x1, 11, z(b) - 0.6), (x0, 11, z(a) - 0.6)]
        g.mesh("canvas", q + [(x, y, v + 0.1) for x, y, v in q], kit.BOX)
    for s in (-1, 1):
        for y in (-9.4, 0, 10.4):
            g.box("wood_old", s * 13 - 0.3, y - 0.3, 8.5, s * 13 + 0.3, y + 0.3, 13.3)
    fence_wall(k.to(11.8, 11, 0, 180), rng, 23.6, 10.2, 10.2)
    for x in (-3.3, 1.3):
        for y in (3.6, 7.9):
            k.put("Pallet", x + 1, y, 0, 0)
    k.put("Armchair", 0, 6.4, PALLET, 0)
    banner(k.to(0, 10.4, 9.9), 10, 7.4, r=3.0)
    k.put("FieldTable", 8.4, 7.6, 0, 0)
    k.put("FieldRadio", 8.4, 7.8, 2.95, 0)
    response.loot(k, "MilitaryCrate", -7.6, 8.4, 0, 0)
    k.put("MilitaryCrate", -7.6, 8.4, 3.0, 6)
    response.loot(k, "AmmoBox", -8.6, 4.6, 0, 80)
    k.put("DiningTable", -6.0, -3.4, 0, 90)
    k.to(-6.0, -3.4, 0, 90).put("MapSheet", 0, -1.3, 3.36, 0)
    for s in (-1, 1):
        k.put("Chair", -6 + s * 3.9, -3.4, 0, 90 * s)
    for s in (-1, 1):
        k.put("FireBarrel", s * 8.4, -12)
        k.mark("Fire", s * 8.4, -12, 3, 0, size=2)
    k.light(0, 2, 9.4, (1, 0.7, 0.4), 1.2, 30)
    k.mark("Leader", 0, 0, 0, 180)


def stolen(k, rng):
    """What was in the convoy of the road: the truck, and all that it carried, under a roof and counted."""
    k = k.of("Campamento botín")
    name = military.opened(k.store, "Truck_2")
    k.put(name, -30, -44, 0, 180)
    k.mark("Vehicle", -30, -44, 0, 180, model="Truck_2", state="ok", convoy="stolen")
    s = k.to(-6, -56, 0, 180)
    shack(s, rng, 26, 16, 10.6, 8.8)
    for x, y, z, a in ((-10, 5.4, 0, 0), (-4.4, 5.6, 0, 4), (-10, 5.4, 3.0, 5), (-4.6, 5.6, 3.0, -4), (1.4, 5.6, 0, 0)):
        if z:
            s.put("MilitaryCrate", x, y, z + 0.05, a)
        else:
            response.loot(s, "MilitaryCrate", x, y, 0.05, a)
    s.put("GunRack", 8.4, 5, 0.05, 0)
    s.mark("Container", 8.4, 5, 0, 0, prop="GunRack")
    for x, y, a in ((-10.8, -0.6, 90), (-10.8, 1.8, 80), (10.8, -0.4, 90)):
        response.loot(s, "AmmoBox", x, y, 0.05, a)
    s.put("CratePile", 10.2, -4.4, 0.05, 0)
    for x, y in ((-3, -3.6), (-0.2, -3.8), (3, -3.2)):
        s.put("Helmet", x, y, 0.05, 40 * x)
    for i in range(5):  # Fuel, out in the open and far from the fires.
        k.put("Jerrycan", -44 + i * 1.5, -33.4, 0, 90 + rng.uniform(-8, 8))
    for i in range(4):
        k.put("BarrelRust" if i % 2 else "Barrel", -46.4, -36.5 - i * 2.8, 0)
    k.mark("Container", -46, -40, 0, 0, prop="Fuel")


def workshop(k, rng):
    """Where they turn cars into something else."""
    k = k.of("Campamento taller")
    s = k.to(62, -56, 0, 180)
    shack(s, rng, 30, 18, 11.6, 9.4, False)
    s.put("ToolCart", -11, 5.6, 0, 0)
    s.put("EngineStand", 10.4, 4.6, 0, 0)
    s.put("Tyres", 11.4, -1.6, 0, 0)
    s.put("Tyres", -12, -1.4, 0, 30)
    s.put("FieldTable", -5.4, 6.4, 0, 0)
    s.put("Cans", -6.4, 6.4, 2.95, 0)
    s.put("HardHat1", -4, 6.6, 2.95, 50)
    p = s.to(1.6, -1.4, 0, 0)  # A pickup with plates over its windows, bars before it and the eye on its bonnet.
    p.put("Pickup0", 0, 0)
    p.mark("Vehicle", 0, 0, 0, 0, model="Pickup0", state="ok")
    g = p.ghost()
    for x in (-3.9, 3.9):
        g.box("rust", x - 0.08, -3.4, 3.7, x + 0.08, -0.2, 5.4)
    for x in np.arange(-3, 3.1, 1.2):
        g.rod("rust", (x, -8.6, 1.6), (x * 1.25, -11.6, 2.2), 0.16, 0.02, 6)
    g.box("rust", -3.8, -9.0, 1.2, 3.8, -8.6, 2.6)
    k.put("Car3", 26, -34, 0, 70)
    k.put("Tyres", 38, -36, 0, 0)
    gen = k.to(58, -22)
    gen.put("Generator", 0, 0)
    gen.mark("Generator", 0, 0, 0, 0)


def table(k, rng):
    """Where they eat."""
    k = k.of("Campamento cocina").to(48, 18)
    g = k.ghost()
    for x, y in ((-10, -8), (10, -8), (10, 8), (-10, 8)):
        g.rod("wood_old", (x, y, 0), (x, y, 11 if y < 0 else 9.6), 0.3, 0.25, 8)
        k.collide(x - 0.3, y - 0.3, 0, x + 0.3, y + 0.3, 9)
    n = 7
    pts = [(-11 + 22 * i / n, -9 + 18 * j / n, 10.8 - 1.3 * j / n - 1.6 * math.sin(math.pi * i / n) * math.sin(math.pi * j / n)) for j in range(n + 1) for i in range(n + 1)]
    m = len(pts)
    faces = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    g.mesh("car_blue", pts + [(x, y, z - 0.06) for x, y, z in pts], faces + [tuple(m + q for q in f[::-1]) for f in faces])
    for x in (-4.6, 4.6):
        k.put("DiningTable", x, 0, 0, 0)
        for y in (-3.6, 3.6):
            k.put("Bench", x, y, 0, 0 if y > 0 else 180)
    k.put("Cans", -4, 0, 3.36, 0)
    k.put("Cans", 5, 0.2, 3.36, 90)
    k.put("FireBarrel", 0, 11.6)
    k.mark("Fire", 0, 11.6, 3, 0, size=2)
    g.lathe("burnt_dark", 0, 11.6, [(0, 4.4), (1.0, 4.4), (1.2, 5.6), (1.1, 5.6), (0.9, 4.6), (0, 4.6)], 14)
    response.loot(k, "WoodenCrate", 7.4, 11.4, 0, 0)
    k.put("BarrelRust", -7, 11.6, 0)


def lights(k, rng):
    """A string of bulbs from post to post, fed by the generator that they took from the army."""
    k = k.of("Campamento luces")
    g = k.ghost()
    posts = [(70, -34), (38, -18), (26, 34), (-24, 34), (-30, -14), (-60, 16)]
    for x, y in posts:
        g.rod("wood_old", (x, y, 0), (x, y, 14), 0.32, 0.24, 8)
        k.collide(x - 0.35, y - 0.35, 0, x + 0.35, y + 0.35, 14)
    for (ax, ay), (bx, by) in zip(posts, posts[1:]):
        p = [(ax + (bx - ax) * t, ay + (by - ay) * t, 13.6 - 7.6 * t * (1 - t)) for t in np.linspace(0, 1, 9)]
        g.pipe("rubber", p, 0.06, 5)
        for q in p[1:-1:2]:
            g.ball("glow", q[0], q[1], q[2] - 0.4, 0.3, 8, 5)
        k.light(*p[4][:2], p[4][2] - 1, (1, 0.78, 0.5), 0.5, 26)


def build(k):
    props(k.store)
    x0, y0, x1, y1 = plan.rect("camp")
    k = k.to((x0 + x1) / 2, (y0 + y1) / 2)
    rng = np.random.default_rng(66)
    around(k, rng)
    for x, y, yaw in ((78, 24, 90), (-78, -24, -90)):
        post(k.of("Campamento vigía").to(x, y, 0, yaw), rng)
    homes(k, rng)
    chief(k, rng)
    stolen(k, rng)
    workshop(k, rng)
    table(k, rng)
    heart(k, rng)
    lights(k, rng)
    c = k.of("Campamento centro")
    response.dropped(c, rng, ("Cans", "Cans", "BoxOpen", "HardHat1", "GasMask", "Helmet", "Jerrycan"), -58, -28, 60, 38, 26)
