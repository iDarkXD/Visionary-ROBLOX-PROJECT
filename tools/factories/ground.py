"""What is between the factories: the streets with their walks, the yards, the line of the trains, the fences and the wharf with its crane. Everything here is in the plan
of plan.py. The ground is 0, the walks are 0.45 and the rails are at the level of the streets, so that any vehicle goes over them."""

import math

import numpy as np

import base
import kit
import machines
import parts
import plan as P
import shapes
import shells as S
import works as W

X, Y, H = P.X, P.Y, P.KERB
DEEP = -1.1  # Where the slabs end below.
R = P.RAIL
A, B = P.SIDE_AT - 12, P.SIDE_AT + 12  # The edges of the streets of the north; those of the south are the same, negative.
A2, B2 = P.SIDE_AT - 20, P.SIDE_AT + 20
# Where vehicles go over a walk: the plots by street, as (from, to)
CUTS = {
    "main_n": [(-79, -45), (62, 94), (150, 182)], "main_s": [(-93, -59), (137, 171)],
    "kiln_s": [(165, 199)], "kiln_n": [(-189, -155), (103, 137)],
    "can_n": [], "can_s": [(-175, -141), (69, 103), (184, 250)],
    "mill_n_w": [], "mill_s_w": [(-300, -264)],
}


def props(store):
    if "Weeds" in store.props:
        return
    lamp = store.props["StreetLamp"]
    store.props["StreetLampOff"] = {**lamp, "solids": {("lamp_dead" if m.startswith("glow") else m): g for m, g in lamp["solids"].items()}, "lights": []}
    rng = np.random.default_rng(2)
    for n in range(3):
        p = kit.prop(store, f"Weeds{n}" if n else "Weeds")
        g = p.ghost()
        for _ in range(44):
            a, q, h = rng.uniform(0, 6.3), rng.uniform(0, 2.4) ** 1.0, rng.uniform(0.6, 2.1)
            x, y, t, w = math.cos(a) * q, math.sin(a) * q * 0.7, rng.uniform(0, 3.14), rng.uniform(0.06, 0.13)
            c, s = math.cos(t) * w, math.sin(t) * w
            e = rng.uniform(-0.5, 0.5, 2)
            g.mesh("dry_grass" if _ % 3 else "ivy", [(x - c, y - s, -0.05), (x + c, y + s, -0.05), (x + e[0], y + e[1], h)], [(0, 1, 2), (2, 1, 0)])
    p = kit.prop(store, "PowerPole")
    g = p.ghost()
    g.rod("timber_grey", (0, 0, -1), (0, 0, 32), 0.6, 0.42, 9)
    p.collide(-0.5, -0.5, 0, 0.5, 0.5, 32)
    for z, w in ((30.4, 4.4), (27.2, 3.4)):
        g.box("timber_grey", -w, -0.25, z, w, 0.25, z + 0.5)
        for s in (-1, 1):
            g.beam("iron_old", (s * w * 0.6, 0.1, z), (0, 0.1, z - 2), 0.14)
            g.rod("enamel_off", (s * (w - 0.4), 0, z + 0.5), (s * (w - 0.4), 0, z + 1.1), 0.22, 0.14, 7)
    p = kit.prop(store, "Bollard")
    g = p.ghost()
    g.lathe("iron_old", 0, 0, [(0, 0), (1.0, 0), (0.8, 0.4), (0.62, 0.6), (0.62, 1.7), (1.05, 2.0), (1.05, 2.4), (0.6, 2.7), (0, 2.75)], 14)
    p.collide(-0.7, -0.7, 0, 0.7, 0.7, 2.6)
    p = kit.prop(store, "BufferStop")  # It looks to -y
    g = p.ghost()
    for s in (-1, 1):
        g.beam("girder_red", (s * 2.4, 0, 0), (s * 2.4, 0, 5), 0.6, 0.6)
        g.beam("girder_rust", (s * 2.4, 5, 0), (s * 2.4, 0, 4.4), 0.5, 0.5)
        g.rod("iron_old", (s * 2.4, -0.3, 3.4), (s * 2.4, -1.3, 3.4), 0.7, sides=12)
    g.box("machine_red", -4, -0.5, 2.8, 4, -0.2, 4.2)
    for x in (-3, 0, 3):
        g.box("paint_white", x - 0.6, -0.56, 2.8, x + 0.6, -0.5, 4.2)
    p.collide(-3.4, -0.6, 0, 3.4, 2, 5)
    loco(store)


def loco(store):
    """The little engine that moved the wagons: 32 long along y, it looks to -y."""
    p = kit.prop(store, "Shunter")
    g = p.ghost()
    m, w = "machine_yellow", "steel_dark"
    for y in (-8, 0, 8):
        for x in (-2.4, 2.4):
            g.rod("rail_steel", (x - 0.3, y, 2.0), (x + 0.3, y, 2.0), 2.0, sides=20)
            g.rod(w, (x + 0.3 * np.sign(x), y, 2.0), (x + 0.7 * np.sign(x), y, 2.0), 0.5, sides=10)
        g.rod("rust_dark", (-2.4, y, 2), (2.4, y, 2), 0.35, sides=8)
    for x in (-3.1, 3.1):
        g.box("rust_dark", x - 0.25, -13, 2.4, x + 0.25, 13, 3.6)
        g.box("bed_steel", x * 1.06 - 0.15, -8, 1.8, x * 1.06 + 0.15, 8, 2.3)
    g.box(w, -4.6, -15, 3.6, 4.6, 15, 4.4)
    for y in (-15.4, 15.4):
        g.box("machine_red", -4.6, y - 0.4, 2.2, 4.6, y + 0.4, 4.6)
        g.box("iron_old", -0.5, y * 1.05 - 0.8, 2.9, 0.5, y * 1.05 + 0.8, 3.6)
    g.box(m, -2.9, -14, 4.4, 2.9, 2, 10.4, 0.3)
    for i in range(7):
        for x in (-2.95, 2.95):
            g.box(w, x - 0.05, -12.6 + i * 2, 5.4, x + 0.05, -11.4 + i * 2, 9.2)
    g.box(w, -2.2, -14.1, 5.2, 2.2, -13.95, 9.4)
    for x in (-2, 2):
        g.rod("beige", (x, -14.2, 9.9), (x, -13.9, 9.9), 0.4, sides=10)
    g.rod("rust", (0, -9, 10.4), (0, -9, 12), 0.5, sides=10)
    for x0, x1, y0, y1 in ((-4.2, -3.9, 2, 10), (3.9, 4.2, 2, 10)):
        g.box(m, x0, y0, 4.4, x1, y1 - 3.4, 8.6)
        g.box(m, x0, y0, 12.6, x1, y1, 13.6)
        for y in (y0, y0 + 4.2, y1 - 0.4):
            g.box(m, x0, y, 8.6 if y < y1 - 1 else 4.4, x1, y + 0.4, 12.6)
        g.box("glass_dirty", x0 + 0.1, y0 + 0.4, 8.6, x1 - 0.1, y0 + 4.2, 12.6)
    for y in (2, 9.7):
        g.box(m, -4.2, y, 4.4, 4.2, y + 0.3, 8.6)
        g.box(m, -4.2, y, 12.6, 4.2, y + 0.3, 13.6)
        for x in (-4.2, -0.2, 3.8):
            g.box(m, x, y, 8.6, x + 0.4, y + 0.3, 12.6)
        g.box("glass_dirty", -3.8, y + 0.1, 8.6, 3.8, y + 0.2, 12.6)
    g.prism(m, [(-4.7, 13.6), (4.7, 13.6), (3.4, 14.8), (-3.4, 14.8)], "y", 1.4, 10.6)
    g.box("machine_grey", -3.2, 2.4, 4.4, 3.2, 3.6, 8)
    g.box("cloth_green", -1, 6.4, 5.4, 1, 8.4, 6)
    g.box("steel_dark", -0.3, 7, 4.4, 0.3, 7.6, 5.4)
    for x in (-4.4, 4.4):
        g.rod("machine_yellow", (x, -14.6, 4.4), (x, -14.6, 8), 0.12, sides=6)
        g.rod("machine_yellow", (x, 14.6, 4.4), (x, 14.6, 8), 0.12, sides=6)
        g.box("deck_rust", x * 0.98 - 0.5, 12, 1.2, x * 0.98 + 0.5, 14, 1.35)
        for y in (12, 14):
            g.box("rust_dark", x * 0.98 - 0.1, y - 0.1, 1.2, x * 0.98 + 0.1, y + 0.1, 3.6)
    p.collide(-4.6, -15.6, 0, 4.6, 15.6, 4.4)
    p.collide(-2.9, -14, 4.4, 2.9, 2, 10.4)
    p.collide(-4.2, 2, 4.4, -3.9, 6.6, 13.6)
    p.collide(3.9, 2, 4.4, 4.2, 6.6, 13.6)
    p.collide(-4.2, 9.7, 4.4, 4.2, 10, 13.6)
    p.collide(-4.6, 1.4, 13.6, 4.6, 10.6, 14.6)


def build(k):
    machines.props(k.store)
    props(k.store)
    streets(k.of("Calles"))
    walks(k.of("Aceras"))
    yards(k.of("Patios"))
    railway(k.of("Vía"))
    wharf(k.of("Muelle"))
    fences(k.of("Cercas"))
    poles(k.of("Postes"))
    wrecks(k.of("Vehículos"))
    green(k.of("Hierbas"))


# ------------------------------------------------------------------------------------------------ Streets

PIT = (-136, A + 0.0, -112, A + 12.4)  # Where Kiln Street sank: over a drain that burst.


def streets(k):
    k.box("asphalt", -X, -16, DEEP, X, 16, 0)
    for s in (-1, 1):
        a, b = sorted((s * 16, s * Y))
        k.box("asphalt_old", -14, a, DEEP, 14, b, 0)
        for x0, x1 in ((-X, -14), (14, X)):
            y0, y1 = sorted((s * A, s * B))
            holes = [PIT] if s > 0 and x0 < 0 else []
            parts.plate(k, "asphalt_old" if s > 0 else "asphalt", x0, y0, x1, y1, DEEP, 0, holes)
    pit(k)
    g = k.ghost()
    rng = np.random.default_rng(1)
    # Paint: a line in the middle that is almost gone, and where one walks across
    free = lambda v, lines: all(abs(v - l) > w for l, w in lines)
    for x in np.arange(-X + 4, X - 6, 12):
        if free(x + 3, ((0, 28), (R, 13))) and rng.random() < 0.8:
            g.box("machine_yellow", x, -0.3, 0, x + 6, 0.3, 0.03)
        for s in (-1, 1):
            if free(x + 3, ((0, 28), (R, 13))) and rng.random() < 0.55 and not (s > 0 and PIT[0] - 6 < x < PIT[2] + 6):
                g.box("paint_white", x, s * P.SIDE_AT - 0.25, 0, x + 5, s * P.SIDE_AT + 0.25, 0.03)
    for y in np.arange(-Y + 4, Y - 6, 12):
        if free(y + 3, ((0, 30), (-P.SIDE_AT, 26), (P.SIDE_AT, 26))) and rng.random() < 0.7:
            g.box("paint_white", -0.25, y, 0, 0.25, y + 5, 0.03)
    for x0 in (-22.5, 16.5):  # Over Foundry Road, at both sides of the crossing
        for i in range(10):
            if rng.random() < 0.82:
                g.box("paint_white", x0, -14.6 + i * 3.1, 0, x0 + 6, -13.1 + i * 3.1, 0.03)
    for y0 in (17.5, -23.5):
        for i in range(8):
            if rng.random() < 0.78:
                g.box("paint_white", -11.8 + i * 3.1, y0, 0, -10.3 + i * 3.1, y0 + 6, 0.03)
    # Patches, cracks and holes. Nothing of it is deep: it is what one sees
    spots = []
    for _ in range(34):
        x, y = rng.uniform(-X + 8, X - 8), rng.uniform(-13, 13)
        spots.append((x, y))
    for _ in range(26):
        spots.append((rng.uniform(-11, 11), rng.uniform(-Y + 8, Y - 8)))
    for _ in range(40):
        spots.append((rng.uniform(-X + 8, X - 8), rng.choice((-1, 1)) * P.SIDE_AT + rng.uniform(-9, 9)))
    for i, (x, y) in enumerate(spots):
        if PIT[0] - 5 < x < PIT[2] + 5 and PIT[1] - 5 < y < PIT[3] + 5:
            continue
        z = 0.035 + (i % 9) * 0.004
        kind = i % 5
        if kind == 0:  # A repair of another tar
            q = g.to(x, y, 0, float(rng.choice((0, 90))))
            q.box("asphalt_old" if abs(y) < 16 else "asphalt", -rng.uniform(3, 7), -rng.uniform(1.6, 3), 0, rng.uniform(3, 7), rng.uniform(1.6, 3), z)
        elif kind == 1:
            shapes.disc(g, "oil", x, y, rng.uniform(1.6, 3.6), z, i, 0.5, 24)
        elif kind == 2:
            shapes.disc(g, "puddle", x, y, rng.uniform(2, 5), z, i, 0.6, 28, rng.uniform(0.5, 1))
        else:  # The tar went: gravel, and pieces of it around
            r = rng.uniform(1.6, 3.8)
            shapes.disc(g, "gravel_dark", x, y, r, z, i, 0.55, 26)
            for _ in range(5):
                a = rng.uniform(0, 6.3)
                shapes.chunk(g, rng, "asphalt_old", x + math.cos(a) * r * 1.1, y + math.sin(a) * r * 1.1, 0, rng.uniform(0.4, 1.1), flatness=0.45)
    for x, y, s, words in ((25.4, 17.6, 0, "FOUNDRY RD"), (-25.4, -17.6, 180, "FOUNDRY RD"), (-15.4, A - 1.4, 0, "KILN ST"), (15.4, -A + 1.4, 180, "CANNERY ST")):
        c = k.to(x, y, H, s)
        c.ghost().rod("steel_light", (0, 0, -1), (0, 0, 11), 0.16, sides=7)
        c.collide(-0.2, -0.2, 0, 0.2, 0.2, 11)
        parts.sign(c, words, 0, -0.1, 10, 7.4, 1.5, 0, "steel_green", "paint_white")
        parts.sign(c.to(0, 0, 0, 90), "MILL ST", 0, -0.1, 8.3, 5.6, 1.5, 0, "steel_green", "paint_white")


def pit(k):
    """Kiln Street over a drain: a hole of 24 by 12 with its slabs inside. A lane is left at its north."""
    x0, y0, x1, y1 = PIT
    noise = shapes.Noise(4, (7, 0.5), (3, 0.3))

    def deep(x, y):
        u = min(x - x0, x1 - x, y1 - y, (y - y0) + 1.0)
        return -6.2 * min(1, max(0, u) / 4.2) ** 0.8 + (noise(x + y * 1.7) * 0.7 if u > 0.4 else 0)

    n, m = 16, 9
    pts = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m) for j in range(m + 1) for i in range(n + 1)]
    v = [(x, y, 0.0 if x in (x0, x1) or y == y1 else min(0, deep(x, y))) for x, y in pts]
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
    k.ghost().mesh("mud", v, f)
    k.box("concrete_dark", x0, y0 - 0.6, -7.4, x1, y0, DEEP)
    k.collide(x0, y0, -9, x1, y1, -6)
    for i in range(1, 5):  # Steps of the slope, for those who fall in
        a = i * 1.0
        z = -6.2 * (min(1, (a - 0.5) / 4.2) ** 0.8)
        k.collide(x0 + a - 1, y0, -9, x0 + a, y1, z)
        k.collide(x1 - a, y0, -9, x1 - a + 1, y1, z)
        k.collide(x0, y1 - a, -9, x1, y1 - a + 1, z)
    rng = np.random.default_rng(8)
    for x, y, a, s in ((-131, 203.4, 14, 5), (-119, 207, -10, 6), (-126, 202.6, 30, 4)):
        shapes.slab_piece(k, rng, "asphalt_old", x, y, -5.4, s, s * 0.8, 1.0, a, True, 0)
    k.ghost().rod("concrete_old", (x0 + 4.4, y0 + 3, -4.6), (x0 + 11, y0 + 4, -5.2), 1.7, sides=16)
    k.ghost().rod("concrete_old", (x1 - 3.4, y0 + 4, -4.2), (x1 - 9, y0 + 3.4, -5.4), 1.7, sides=16)
    k.ghost().box("puddle", x0 + 5, y0 + 0.6, -5.4, x1 - 5, y1 - 5, -5.35)
    k.put("Car1", -121, 205.4, -4.4, 80)
    for x, y, a in ((x0 - 3, y0 + 7, 88), (x0 - 5.6, y0 + 3, 86), (x1 + 3, y0 + 7, 95)):
        k.put("Barrier", x, y, 0, a)
    for x in (-134, -128, -122, -115):
        k.put("Cone", x, y1 + 1.4, 0, 0)


# ------------------------------------------------------------------------------------------------ Walks


def walk(k, axis, l0, l1, a, b, road, cuts=(), seed=0):
    """A walk that runs along that axis from a to b, between l0 and l1. road: at which of the two the street is. cuts: where vehicles go over it."""
    rng = np.random.default_rng(seed + round(abs(a) * 7 + abs(l0)))

    def box(mat, u0, v0, u1, v1, z0, z1, solid=True):
        q = (u0, v0, z0, u1, v1, z1) if axis == "x" else (v0, u0, z0, v1, u1, z1)
        k.box(mat, *q, solid=solid)

    edge = 0.9
    r0, r1 = (l0, l0 + edge) if road == l0 else (l1 - edge, l1)
    w0, w1 = (l0 + edge, l1) if road == l0 else (l0, l1 - edge)
    at = a
    for c, d in sorted(cuts) + [(b, b)]:
        lo, hi = at, min(c, b)
        if hi > lo + 0.1:
            box("walk", lo, w0, hi, w1, DEEP, H)
            box("kerb", lo, r0, hi, r1, DEEP, H + 0.04)
            for _ in range(int((hi - lo) / 34)):  # Slabs that roots or tracked vehicles lifted
                u, v = rng.uniform(lo + 3, hi - 3), rng.uniform(w0 + 2.2, w1 - 2.2)
                x, y = (u, v) if axis == "x" else (v, u)
                g = k.to(x, y, 0, 0).ghost()
                shapes.disc(g, "dirt", 0, 0, 2.6, H + 0.03, _ + seed, 0.4, 18)
                h = rng.uniform(0.25, 0.7)
                g.to(0, 0, 0, rng.uniform(-12, 12)).hexa("walk", [(-2, -1.6, H - 0.2), (2, -1.6, H - 0.2), (2, 1.6, H - 0.2), (-2, 1.6, H - 0.2)], [(-2, -1.6, H + 0.1), (2, -1.6, H + 0.1), (2, 1.6, H + h), (-2, 1.6, H + h)])
        if d > c:
            box("yard", c, l0, d, l1, DEEP, 0.03)
            for u, s in ((c, 1), (d, -1)):  # Its sides come down
                p = [(u, l0), (u + s * 2.2, l0), (u + s * 2.2, l1), (u, l1)]
                if (s < 0) != (axis == "y"):
                    p = p[::-1]
                if axis == "y":
                    p = [(y, x) for x, y in p]
                top = {u: H, u + s * 2.2: 0.05}
                k.hexa("walk", [(*q, -0.2) for q in p], [(*q, top[q[0] if axis == "x" else q[1]]) for q in p], solid=False)
        at = d


def walks(k):
    walk(k, "x", 16, 26, -X, -14, 16, CUTS["main_n"][:1])
    walk(k, "x", 16, 26, 14, 24, 16)
    walk(k, "x", 16, 26, 46, 262, 16, CUTS["main_n"][1:])
    walk(k, "x", -26, -16, -X, -14, -16, CUTS["main_s"][:1])
    walk(k, "x", -26, -16, 14, 24, -16)
    walk(k, "x", -26, -16, 46, X, -16, CUTS["main_s"][1:])
    for s, near, far in ((1, "kiln_s", "kiln_n"), (-1, "can_n", "can_s")):
        for name, l, road in ((near, A2, A), (far, B, B)):
            l0, l1 = (l, l + 8) if s > 0 else (-l - 8, -l)
            for a, b in ((-X, -14), (14, 24), (46, 262 if s > 0 else X)):
                walk(k, "x", l0, l1, a, b, s * road, [c for c in CUTS[name] if a < c[0] < b], 3)
        for x0, x1, road in ((-24, -14, -14), (14, 24, 14)):
            for a, b in ((26, A2), (B2, Y)):
                a, b = sorted((s * a, s * b))
                walk(k, "y", x0, x1, a, b, road, [c for c in CUTS["mill_s_w"] if x0 < 0 and a < c[0] < b], 5)


# ------------------------------------------------------------------------------------------------ Yards


def yards(k):
    """The ground of each plot, of what it was given; and what the years left on it."""
    kinds = {"steel": ("yard_dark", "oil"), "cement": ("yard", "cement"), "cars": ("asphalt_old", "oil"), "arms": ("yard", "dirt"), "chemical": ("yard", "rust_stain"),
             "cannery": ("yard", "puddle"), "mill": ("yard_dark", "dirt"), "sawmill": ("gravel_grey", "sawdust")}
    for i, (name, (mat, spot)) in enumerate(kinds.items()):
        x0, y0, x1, y1 = P.PLOTS[name]
        k.box(mat, x0, y0, DEEP, x1, y1, 0)
        rng = np.random.default_rng(20 + i)
        g = k.ghost()
        for j in range(26):
            z = 0.015 + (j % 8) * 0.004
            m = (spot, "dirt", "puddle", "gravel_dark", "rust_stain")[j % 5]
            r = rng.uniform(3, 9) if m in ("dirt", "gravel_dark") else rng.uniform(2, 6)
            x, y = rng.uniform(x0 + 13, x1 - 13), rng.uniform(y0 + 13, y1 - 13)
            if m == "gravel_dark":  # By the edges
                x = x0 + 12 if j % 2 else x1 - 12
            shapes.disc(g, m, x, y, min(r, 9), z, i * 40 + j, 0.45, 28, rng.uniform(0.6, 1))
    k.box("yard", 262, 16, DEEP, 270, A2, 0)  # The way to the wharf
    k.box("yard", 262, A2, DEEP, 270, A, 0)
    k.box("walk", -X, -Y, DEEP, -262, -B2, 0)
    for a, b in ((-Y, -B2), (-A2, -26), (26, A2), (B2, Y)):
        if a != -Y:
            k.box("gravel_grey", -X, a, DEEP, -262, b, 0)
        if a != 26:
            k.box("gravel_grey", 262, a, DEEP, X, b, 0)


# ------------------------------------------------------------------------------------------------ Trains


def railway(k):
    spans = ((-Y, -B), (-A, -16), (16, A), (B, Y))
    for a, b in spans:
        k.box("gravel_dark", 24, a, DEEP, 46, b, -0.5)
    g = k.ghost()
    rng = np.random.default_rng(3)
    for y in np.arange(-Y + 3, Y - 4, 3.4):
        if any(a + 1 < y < b - 1 for a, b in spans) and rng.random() < 0.96:
            g.to(R, y, 0, rng.uniform(-2, 2)).box("timber_grey", -4.4, -0.7, -0.6, 4.4, 0.7, -0.32)
    for s in (-1, 1):
        for a in np.arange(-Y + 2, Y - 2, 49.75):
            g.box("rail_steel", R + s * 2.4 - 0.2, a, -0.32, R + s * 2.4 + 0.2, a + 49.6, 0.04)
        k.collide(R + s * 2.4 - 0.2, -Y + 2, -0.5, R + s * 2.4 + 0.2, Y - 2, 0.04)
    for y0, y1 in ((-16, 16), (A, B), (-B, -A)):  # Crossings: timbers by the rails, and their crosses
        for a, b in ((-2.1, 2.1), (-4.6, -2.7), (2.7, 4.6)):
            g.box("timber_grey", R + a, y0, 0, R + b, y1, 0.035)
        for x, y, t in ((R - 9, y0 - 2, 90), (R + 9, y1 + 2, -90)):
            c = k.to(x, y, -0.5, t)
            c.ghost().rod("steel_light", (0, 0, 0), (0, 0, 13), 0.22, sides=8)
            c.collide(-0.25, -0.25, 0, 0.25, 0.25, 13)
            for d in (-1, 1):
                c.ghost().beam("paint_white", (-2.6, -0.3, 11.4 - d * 1.5), (2.6, -0.3, 11.4 + d * 1.5), 0.8, 0.1, up=(0, 1, 0))
            c.ghost().box("paint_black", -1.8, -0.6, 7.6, 1.8, -0.2, 8.8)
            for d in (-1.1, 1.1):
                c.ghost().rod("lamp_dead" if d < 0 else "machine_red", (d, -0.7, 8.2), (d, -0.5, 8.2), 0.45, sides=12)
    S.put(k, ("BufferStop", R, Y - 3, 0, 0), ("WagonHopper", R, 118, 0.04, 0), ("WagonHopper", R, 160.6, 0.04, 180), ("Shunter", R, 262, 0.04, 0), ("WagonFlat", R, 300, 0.04, 0), ("WagonHopper", R, 342.6, 0.04, 0),
          ("WagonTanker", R, -54, 0.04, 0), ("WagonTanker", R, -96.6, 0.04, 180), ("WagonBoxcar", R, -262, 0.04, 0), ("WagonBoxcar", R, -304.6, 0.04, 180), ("WagonFlat", R, -347.2, 0.04, 0))
    for i in range(3):
        k.put("Coil", R, 288 + i * 9, 4.34, 90)
    # The wagon that left the rails: it leans on its side
    a, t = math.radians(7), math.radians(-7)
    lean = np.eye(4)
    lean[:3, :3] = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])
    k.to(R - 1.2, -156, -0.55, math.degrees(a)).tilt(lean).put("WagonBoxcar", 0, 0, 0.3, 0)
    for i in range(4):
        k.put("Bale" if "Bale" in k.store.props else "WoodenCrate", R + 7.4 - (i % 2) * 0.6, -179 - i * 5, -0.5, 20 * i)
    S.mound(k, 5, R - 5.8, -139, 4, 1.3, "gravel_dark", -0.5, False)


# ------------------------------------------------------------------------------------------------ Wharf


def wharf(k):
    """x 262..306, y 60..224: on piles over the river. Its crane took the ore out of the barges; the rails are for it."""
    x0, y0, x1, y1 = P.WHARF[0], P.WHARF[1], P.WHARF[2], B
    gone = (290, 180, x1, 200)
    parts.plate(k, "concrete_old", x0, y0, x1, y1, -1.5, 0, [gone])
    rng = np.random.default_rng(4)
    g = k.ghost()
    k.box("concrete_dark", x0 - 1.4, 16, -16, x0, y1, DEEP)  # The wall of the bank
    k.box("concrete_dark", x0, 17, -16, 284, y0, DEEP)
    k.box("yard", x0, 17, DEEP, 284, y0, 0)
    for y in np.arange(y0 + 5, y1, 15.4):
        g.box("concrete_dark", x0, y - 0.9, -3.2, x1 - (16 if gone[1] < y < gone[3] else 0), y + 0.9, -1.5)
        for x in (276, 286, 296, 304.6):
            if x > 290 and gone[1] < y < gone[3]:
                k.box("concrete_bad", x - 1, y - 1, -18, x + 1, y + 1, -5.5 + (x - 296) * 0.1)
                continue
            k.box("concrete_bad", x - 1, y - 1, -18, x + 1, y + 1, -3.2)
    edge = shapes.ragged(4, [(gone[0], gone[1], True), (x1, gone[1], False), (x1, gone[3], True), (gone[0], gone[3], True)], 0.9, 1.8)
    n = len(edge)  # Its broken lip: what is left of the slab with its bars
    for i in range(0, n - 1):
        (a, b), (c, d) = edge[i], edge[i + 1]
        if a > x1 - 1 and c > x1 - 1:
            continue
        g.rod("rust_dark", (a, b, -0.7), (a + (298 - a) * 0.16, b + (190 - b) * 0.16, -1.1 - rng.uniform(0, 0.9)), 0.08, sides=4)
    for x, y, s, t in ((298, 186, 7, 24), (301, 195, 6, -30), (294, 194, 5, 14)):
        shapes.slab_piece(k, rng, "concrete_bad", x, y, -7.2, s, s, 1.4, t, True, 4)
    # Its edge: a kerb with gaps, bollards, ladders and tyres
    for a in np.arange(y0 + 1, y1 - 8, 12):
        if gone[1] - 11 < a < gone[3]:
            continue
        k.box("kerb", x1 - 1.2, a, 0, x1, a + 10, 0.9)
        g.box("machine_yellow", x1 - 1.24, a + 0.2, 0.62, x1 + 0.03, a + 9.8, 0.92)
        c = g.to(x1 + 0.7, a + 5, -2.4, 90)
        for i in range(10):
            t0, t1 = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
            c.rod("rubber", (math.cos(t0) * 1.3, 0, math.sin(t0) * 1.3), (math.cos(t1) * 1.3, 0, math.sin(t1) * 1.3), 0.5, sides=7, caps=False)
        g.rod("iron_old", (x1 + 0.7, a + 5, -1.1), (x1 - 0.1, a + 5, -0.1), 0.08, sides=4)
    for y in (72, 98, 166, 212):
        k.put("Bollard", x1 - 3, y, 0, 0)
    for y in (86, 172):
        parts.ladder(k.to(x1 + 0.2, y, 0, 90), 0, 0, -9, 0.4)
    parts.rail(k, [(284, 17), (284, y0), (x1, y0), (x1, y0 + 1)], 0, mat="machine_yellow")
    parts.rail(k, [(290, gone[1] - 1), (x1 - 1.4, gone[1] - 1)], 0, mat="machine_yellow")
    for y, a in ((183.6, 86), (194.2, 93)):
        k.put("Barrier", 288, y, 0, a)
    parts.rail(k, [(x0 + 0.4, y1 - 0.4), (x1, y1 - 0.4)], 0, mat="machine_yellow")
    crane(k.of("Muelle grúa"))
    barge(k.of("Barcaza"))
    boat(k.of("Lancha hundida"))
    # Ore that was waiting, and goods for the south
    S.mound(k, 5, 281, 150, 8, 6, "ore", 0)
    S.mound(k, 8, 280.6, 168, 6.6, 4, "coal", 0)
    S.put(k, ("Container0", 270.6, 85, 0, 90), ("Container1", 279.4, 85.6, 0, 90), ("Container2", 270.6, 85, 8.9, 90), ("Container1", 281, 212.6, 0, 90), ("Container0", 290.2, 212.6, 0, 90), ("Forklift", 283, 106, 0, 200),
          ("PipeStack", 267.4, 110, 0, 90), ("BoxPallet", 277, 101, 0, 0), ("BoxPallet", 275, 111, 0, 4), ("Barrel", 274, 116, 0, 0), ("Barrel", 276.6, 116.6, 0, 0), ("Truck_4", 283.4, 129, 0, 184), ("StreetLampOff", 267.6, 68, 0, 90), ("StreetLamp", 267.6, 128, 0, 90), ("StreetLampOff", 267.6, 180, 0, 90), ("StreetLamp", 264, 222, 0, 90))


def crane(k):
    """The great crane on its four legs, over the wharf and the barge; its grab hangs, open."""
    g = k.ghost()
    m, y, top = "machine_blue", 138, 34
    for x in (274.6, 301):
        g.box("rail_steel", x - 0.25, 64, 0, x + 0.25, 178, 0.35)
        for d in (-13, 13):
            k.box("machine_grey", x - 1.4, y + d - 3.4, 0.35, x + 1.4, y + d + 3.4, 2.4)
            for e in (-2, 2):
                g.rod("iron_old", (x - 0.4, y + d + e, 0.9), (x + 0.4, y + d + e, 0.9), 0.95, sides=14)
            g.steel(m, (x, y + d, 2.4), (x, y + d * 0.72, top), 1.8, 2.4, up=(1, 0, 0))
            k.collide(x - 0.9, y + d * 0.86 - 2.4, 2.4, x + 0.9, y + d * 0.86 + 2.4, top)
        g.beam(m, (x, y - 11.8, 15), (x, y + 11.8, 15), 1.2, 1.6)
        g.beam(m, (x, y - 12.4, 3), (x, y + 10.8, 15), 0.6)
        g.beam(m, (x, y - 10.4, 15), (x, y + 9.4, top), 0.6)
        g.beam(m, (x, y - 9.4, top), (x, y + 9.4, top), 1.6, 2)
    for d in (-9.4, 9.4):  # The two beams over the water, on which the trolley runs
        g.box(m, 266, y + d * 0.4 - 0.8, top, 338, y + d * 0.4 + 0.8, top + 2.6)
        k.collide(266, y + d * 0.4 - 0.8, top, 338, y + d * 0.4 + 0.8, top + 2.6)
        g.beam(m, (274.6, y + d, top), (301, y + d, top), 1.4, 1.8)
        g.beam(m, (301, y + d * 0.4, top + 2), (301, y, top + 17), 1.1)
        g.beam(m, (274.6, y + d * 0.4, top + 2), (301, y, top + 17), 0.7)
        g.rod("steel_dark", (301, y, top + 17), (334, y + d * 0.4, top + 2.6), 0.16, sides=5)
        g.rod("steel_dark", (301, y, top + 17), (318, y + d * 0.4, top + 2.6), 0.16, sides=5)
    for x in range(268, 339, 10):
        g.box(m, x - 0.4, y - 3.4, top + 0.4, x + 0.4, y + 3.4, top + 1.4)
    k.box("machine_cream", 267, y - 4.6, top + 2.6, 281, y + 4.6, top + 10)  # The house of the winches
    g.box("sheet_rust", 266.4, y - 5, top + 10, 281.6, y + 5, top + 10.5)
    g.box("machine_grey", 317, y - 4.6, top + 2.6, 323, y + 4.6, top + 4)
    for e in (-1, 1):
        g.rod("steel_dark", (320, y + e, top + 3), (320, y + e * 0.8, 17), 0.12, sides=5, caps=False)
    g.box("machine_yellow", 318.4, y - 1.8, 15.6, 321.6, y + 1.8, 17)
    for s in (-1, 1):  # The grab: two shells
        a, b = sorted((320 + s * 1.2, 320 + s * 1.8))
        c, d = sorted((320 + s * 3.4, 320 + s * 0.8))
        g.hexa("iron_old", [(a, y - 2.4, 8.6), (b, y - 2.4, 8.6), (b, y + 2.4, 8.6), (a, y + 2.4, 8.6)], [(c, y - 2.4, 13), (d, y - 2.4, 13), (d, y + 2.4, 13), (c, y + 2.4, 13)])
        g.beam("iron_old", (320 + s * 2.4, y, 12.8), (320 + s * 0.6, y, 15.8), 0.5, 1.6)
    c = k.to(301, y + 8, top - 7.4)  # The cabin, and how one goes up to it
    c.box("machine_grey", 1.2, -3, 0, 7.2, 3, 0.4)
    c.ghost().box("machine_grey", 1.2, -3, 6.6, 7.2, 3, 7.4)
    for a in (1.4, 7):
        for b in (-2.8, 2.8):
            c.ghost().box("machine_grey", a - 0.2, b - 0.2, 0.4, a + 0.2, b + 0.2, 6.6)
    c.box("machine_grey", 7.0, -3, 0.4, 7.2, 3, 2.6)
    c.ghost().box("glass_dirty", 7.05, -2.8, 2.6, 7.15, 2.8, 6.6)
    c.ghost().box("glass_dirty", 1.4, -2.95, 2.6, 7, -2.85, 6.6)
    c.box("machine_grey", 1.4, -3, 0.4, 7, -2.8, 2.6)
    c.put("Chair", 4.4, 0, 0.4, 90)
    parts.ladder(k.to(305.2, y + 11.2 + 0.0, 0, 180), 0, 0, 0, top - 7.0, cage=True)


def hull(k, mat, sections, z):
    """sections: (y, half of its width at the deck, half below, z of the bottom)"""
    v, f = [], []
    for y, w, b, low in sections:
        v += [(-w, y, z), (-b, y, low), (b, y, low), (w, y, z)]
    for i in range(len(sections) - 1):
        a, c = i * 4, i * 4 + 4
        for j in range(3):
            f.append((a + j, a + j + 1, c + j + 1, c + j))
    n = len(v) - 4
    f += [(3, 2, 1, 0), (n, n + 1, n + 2, n + 3)]
    k.ghost().mesh(mat, v, f)


def barge(k):
    """Of ore, 72 by 22, tied to the wharf; half of it is still full. Its deck is at -1."""
    q = k.to(319, 136)
    deck = -1.0
    hull(q, "rust_red", [(-36, 9.4, 7, -4.6), (-31, 11, 10.4, -9), (31, 11, 10.4, -9), (36, 9.4, 7, -4.6)], deck)
    hold = [(-8, -26, 8, -1), (-8, 1, 8, 24)]
    parts.plate(q, "deck_rust", -11, -31, 11, 31, deck - 0.2, deck + 0.05, hold)
    for y0, y1 in ((-36, -31), (31, 36)):
        q.box("deck_rust", -9.6, y0, deck - 0.2, 9.6, y1, deck + 0.05)
    q.collide(-11, -34, -9, 11, 34, -8.4)
    for s in (-1, 1):
        q.collide(s * 11, -31, -9, s * 8, 31, deck)
        q.box("rust_red", s * 10.7 - 0.2, -31, deck, s * 10.7 + 0.2, 31, deck + 1.2)
    q.collide(-8, -1, -9, 8, 1, deck)
    for n, (x0, y0, x1, y1) in enumerate(hold):
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            q.wall("rust", a, b, -8.4, deck + 2.6, 0.5)
        shapes.heap(q, "ore", (x0, y0, x1, y1), (lambda x, y: 6.6 + 1.6 * math.cos(x / 4)) if n else (lambda x, y: 5.4 + 1.6 * max(0, (y + 26) / 25) ** 2 + 0.4 * math.cos(x)), 2.4, n, 0.3, -8.4)
        q.collide(x0, y0, -8.4, x1, y1, -2.6 if n else -3.0)
    parts.ladder(q.to(-7.4, -14, 0, 90), 0, 0, -3.4, deck + 2.8)
    # The house at its north end
    h = q.to(0, 28.4, deck)
    h.wall("machine_cream", (-6, -2.6), (6, -2.6), 0, 9, 0.4, [(1, 5.6, 0, 7.4), (7, 10.4, 3.6, 7)])
    h.wall("machine_cream", (6, -2.6), (6, 5.6), 0, 9, 0.4, [(2, 6, 3.6, 7)])
    h.wall("machine_cream", (6, 5.6), (-6, 5.6), 0, 9, 0.4, [(3, 9, 3.6, 7)])
    h.wall("machine_cream", (-6, 5.6), (-6, -2.6), 0, 9, 0.4, [(2, 6, 3.6, 7)])
    h.box("deck_rust", -6.8, -3.4, 9, 6.8, 6.4, 9.4)
    S.put(h, ("Locker", 4.6, 4.2, 0, 0), ("Barrel", -4.4, 4, 0, 0))
    for x, y in ((-9.6, -29), (-9.6, 29), (9.6, -29)):
        q.put("Bollard", x, y, deck, 0, 0.7)
    for (a, b), y in (((-9.6, -29), 98), ((-9.6, 29), 166)):  # What ties it to the wharf
        p0, p1 = np.array([a, b, deck + 1.4]), np.array([303 - 319, y - 136, 1.6])
        pts = [tuple(p0 + (p1 - p0) * i / 6 - np.array([0, 0, 1.1 * math.sin(math.pi * i / 6)])) for i in range(7)]
        q.ghost().pipe("timber_grey", pts, 0.18, 6)
    # A plank to come aboard
    d = k.to(306, 116)
    for i in range(3):
        d.ghost().hexa("plank", [(-0.6, -1.6 + i * 1.1, 0.1), (5.4, -1.6 + i * 1.1, deck + 0.05), (5.4, -0.6 + i * 1.1, deck + 0.05), (-0.6, -0.6 + i * 1.1, 0.1)], [(-0.6, -1.6 + i * 1.1, 0.35), (5.4, -1.6 + i * 1.1, deck + 0.3), (5.4, -0.6 + i * 1.1, deck + 0.3), (-0.6, -0.6 + i * 1.1, 0.35)])
    for i in range(4):
        d.collide(-0.6 + i * 1.5, -1.6, deck - 0.4, 0.9 + i * 1.5, 1.7, 0.3 - i * 0.33)


def boat(k):
    """A launch that went down by the broken end of the wharf: its bow is out of the water."""
    a = math.radians(-17)
    m = np.eye(4)
    m[:3, :3] = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    q = k.to(317, 206, -5.4, 14).tilt(m)
    hull(q, "machine_blue", [(-17, 0.4, 0.2, -1), (-11, 4, 1.6, -4.4), (-3, 5.6, 3, -5.4), (12, 5.4, 3.4, -5.4), (15, 5.0, 3.2, -4.4)], 1.2)
    g = q.ghost()
    g.mesh("deck_rust", [(-0.4, -17, 1.15), (0.4, -17, 1.15), (4, -11, 1.15), (5.6, -3, 1.15), (5.4, 12, 1.15), (5, 15, 1.15), (-5, 15, 1.15), (-5.4, 12, 1.15), (-5.6, -3, 1.15), (-4, -11, 1.15)], [(0, 1, 2, 9), (9, 2, 3, 8), (8, 3, 4, 7), (7, 4, 5, 6)])
    q.collide(-4.6, -11, -4, 4.6, 15, 1.2)
    q.collide(-1.6, -17, -1, 1.6, -11, 1.2)
    for x0, y0, x1, y1 in ((-3.6, -3, 3.6, -2.6), (-3.6, 5, 3.6, 5.4), (-3.6, -2.6, -3.2, 5), (3.2, -2.6, 3.6, 5)):
        q.box("machine_cream", x0, y0, 1.2, x1, y1, 4.6)
        g.box("machine_cream", x0, y0, 7.4, x1, y1, 8.2)
    for x in (-3.4, 3.4):
        for y in (-2.8, 1.2, 5.2):
            g.box("machine_cream", x - 0.2, y - 0.2, 4.6, x + 0.2, y + 0.2, 7.4)
    q.box("machine_cream", -4.2, -3.8, 8.2, 4.2, 6, 8.6)
    g.rod("rust", (0, 8, 1.2), (0, 8, 8), 0.8, sides=12)


# ------------------------------------------------------------------------------------------------ Fences


def panels(k, path, seed=1, h=8, gone=(), lean=()):
    """Slabs of concrete between posts, as those of the factories of before. Some fell, others lean."""
    n = 0
    for a, b in zip(path, path[1:]):
        long = math.dist(a, b)
        c = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        m = max(1, round(long / 9))
        w = long / m
        for i in range(m + 1):
            c.box("concrete_old", i * w - 0.45, -0.5, -0.6, i * w + 0.45, 0.5, h + 0.4)
        for i in range(m):
            q = c.to((i + 0.5) * w, 0)
            if n in gone:
                rng = np.random.default_rng(seed + n)
                shapes.slab_piece(q, rng, "wall_old", 0, 3.2, 0, w - 1.6, 4, 0.5, 4, False, 3)
                q.collide(-w / 2 + 1, 1.2, 0, w / 2 - 1, 5.2, 0.6)
            else:
                t = q if n not in lean else q.tilt(pitch(9))
                t.box("wall_old", -w / 2 + 0.4, -0.2, -0.4, w / 2 - 0.4, 0.2, h)
                for z in (0.6, 3.2, 5.8):
                    t.ghost().box("wall_old", -w / 2 + 1.2, -0.34, z, w / 2 - 1.2, 0.34, z + 1.8)
            n += 1


def pitch(d):
    a, m = math.radians(d), np.eye(4)
    m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    return m


def sheets(k, path, seed=1, h=8.4, mat="sheet_zinc_old", old="sheet_rust", gone=()):
    n = 0
    rng = np.random.default_rng(seed)
    for a, b in zip(path, path[1:]):
        long = math.dist(a, b)
        c = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        m = max(1, round(long / 10))
        w = long / m
        for i in range(m + 1):
            c.box("girder_rust", i * w - 0.25, -0.6, -0.6, i * w + 0.25, -0.1, h)
        for i in range(m):
            if n not in gone:
                q = c.to((i + 0.5) * w, 0, 0, 0)
                u = h - rng.uniform(0, 0.8)
                S_ = 7
                pts = []
                for j in range(S_ * 2 + 1):
                    x = -w / 2 + w * j / (S_ * 2)
                    pts.append((x, 0.16 if j % 2 else -0.1))
                v = [(x, y, 0.1) for x, y in pts] + [(x, y, u) for x, y in pts]
                f = [(j, j + 1, len(pts) + j + 1, len(pts) + j) for j in range(len(pts) - 1)]
                q.ghost().mesh(old if rng.random() < 0.35 else mat, v, f + [t[::-1] for t in f])
                q.collide(-w / 2, -0.2, 0, w / 2, 0.2, u)
            for z in (1.4, h - 1.6):
                c.ghost().box("girder_rust", i * w, -0.4, z, (i + 1) * w, -0.12, z + 0.35)
            n += 1


def mesh(k, path, words=None, gone=()):
    n = 0
    for a, b in zip(path, path[1:]):
        m = max(1, round(math.dist(a, b) / 24))
        for i in range(m):
            p, q = ([a[j] + (b[j] - a[j]) * t / m for j in (0, 1)] for t in (i, i + 1))
            if n in gone:
                c = k.to(*p, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))).tilt(pitch(-80))  # It lies on the ground
                base.grounds.fence(c.to(0, 0.3).ghost(), [(0.5, 0), (math.dist(p, q) - 0.5, 0)])
            else:
                base.grounds.fence(k, [tuple(p), tuple(q)], words if n == 1 else None)
            n += 1


def fences(k):
    s = P.PLOTS["steel"]
    panels(k, [(47, 191.4), (165, 191.4)], 1, gone=(4, 9), lean=(5,))
    panels(k, [(212, 191.4), (261, 191.4), (261, 154)], 2, gone=(3, 6))
    panels(k, [(261, 124), (261, 30)], 3, gone=(4,), lean=(5, 9))
    W.gate(k, 182, 188.6, 26, 180)
    sheets(k, [(100, 233), (47, 233), (47, 391), (261, 391), (261, 233), (150, 233)], 4, gone=(3, 13, 14, 27, 33, 44, 52))
    mesh(k, [(-261, 60), (-261, 191), (-32, 191)], "PRIVATE PROPERTY", gone=(3, 9))
    mesh(k, [(-261, 27), (-82, 27)], None, gone=(2,))
    mesh(k, [(-40, 27), (-25, 27), (-25, 100)], None)
    mesh(k, [(180, -27), (261, -27), (261, -191), (47, -191), (47, -120)], "DANGER", gone=(4, 10, 14))
    mesh(k, [(47, -27), (131, -27)], None, gone=(2,))
    mesh(k, [(261, -233), (261, -391), (47, -391), (47, -233), (60, -233)], "NO ENTRY", gone=(3, 7, 13))
    mesh(k, [(118, -233), (178, -233)], None)
    sheets(k, [(-180, -233), (-261, -233), (-261, -391), (-25, -391), (-25, -304)], 6, mat="plank", old="timber_grey", gone=(5, 14, 15, 31, 40))
    sheets(k, [(-25, -260), (-25, -233), (-128, -233)], 8, mat="plank", old="timber_grey", gone=(6,))
    # The names of the place, where the roads come in
    W.board(k, "WEST BANK", 252, 21, 90, 9, 6, "FACTORIES", 9, mat="steel_green")
    W.board(k, "WEST BANK", -252, -21, -90, 9, 6, "FACTORIES", 9, mat="steel_green")
    W.board(k, "WEST BANK", 19, -388, 0, 9, 6, "FACTORIES", 9, mat="steel_green")


# ------------------------------------------------------------------------------------------------ What stands along the streets


def poles(k):
    g = k.ghost()
    rng = np.random.default_rng(6)
    ys = [-386, -326, -270, -186, -128, -70, -28, 28, 86, 146, 188, 242, 300, 360]
    fell = 5  # The pole that broke
    for i, y in enumerate(ys):
        if i == fell:
            k.box("timber_grey", 25.4 - 0.6, y - 0.6, -1, 25.4 + 0.6, y + 0.6, 4)
            c = k.to(20, y + 2, H)
            c.ghost().rod("timber_grey", (1, 0, 0.6), (-1.5, 27, 0.5), 0.55, 0.42, 9)
            c.collide(-1.6, 0, 0, 1.4, 27, 1.0)
            c.ghost().beam("timber_grey", (-5.4, 24, 0.45), (2.6, 25.6, 0.45), 0.5, 0.5)
            continue
        k.put("PowerPole", 25.4, y, -0.5, 0)
    for a, b in zip(range(len(ys) - 1), range(1, len(ys))):
        for x, z in ((-4, 31), (4, 31), (-3, 27.8), (3, 27.8)):
            p, q = np.array([25.4 + x, ys[a], z]), np.array([25.4 + x, ys[b], z])
            if fell in (a, b):  # Its wires hang from the next one
                if a == fell:
                    p, q = q, p
                if x < 0:
                    d = np.sign(q[1] - p[1])
                    g.pipe("steel_dark", [tuple(p), (p[0], p[1] + d * 0.8, 16), (p[0] - 1, p[1] + d * 1.6, 2), (p[0] - 3, p[1] + d * 6, H + 0.1), (p[0] - 2, p[1] + d * 13, H + 0.1)], 0.07, 4)
                continue
            sag = 0.028 * abs(q[1] - p[1])
            g.pipe("steel_dark", [tuple(p + (q - p) * i / 6 - np.array([0, 0, sag * math.sin(math.pi * i / 6)])) for i in range(7)], 0.07, 4)
    n = 0
    spots = [(x, s * 17.6, 0 if s > 0 else 180) for x in (-232, -178, -122, -34, 58, 110, 198, 248) for s in (-1, 1)]
    spots += [(x, s, t) for x in (-236, -204, -80, 74, 150, 236) for s, t in ((A - 1.6, 180), (-A + 1.6, 0), (-B - 1.6, 180))]
    spots += [(s * 15.6, y, -90 if s > 0 else 90) for y in (-352, -250, -150, -74, 74, 150, 256, 330) for s in (-1, 1)]
    for i, (x, y, yaw) in enumerate(spots):
        if (x, round(y, 1)) in ((150, -198.4), (110, -17.6)):  # A fence fell there
            continue
        if any(abs(x - (a + b) / 2) < (b - a) / 2 + 1 for n_, cuts in CUTS.items() for a, b in cuts if (n_.startswith("main") and abs(y) < 20 and (y > 0) == n_.endswith("n")) or (n_ == "kiln_s" and A2 < y < A) or (n_ == "can_s" and -B2 < y < -B)):
            continue
        yaw_road = yaw
        if i % 9 == 4:  # Someone hit it: it fell on the walk
            c = k.to(x, y, H, yaw + 78)
            c.box("concrete_old", -0.9, -0.9, 0, 0.9, 0.9, 1.0)
            c.ghost().rod("steel_dark", (0, 0.8, 0.6), (0, 20, 0.45), 0.42, 0.28, 10)
            c.ghost().beam("steel_dark", (0, 19.8, 0.5), (0, 25, 0.7), 0.36)
            c.ghost().box("steel_dark", -0.8, 24.4, 0.1, 0.8, 27.4, 0.8)
            c.collide(-0.5, 0.8, 0, 0.5, 27, 0.9)
            continue
        k.put("StreetLamp" if i % 5 == 1 else "StreetLampOff", x, y, H, yaw_road)


def wrecks(k):
    """Who tried to leave. In every street a lorry can still go through."""
    char = lambda n: base.vehicles.charred(k.store, n)
    S.put(k,
          # Foundry Road, from the west to the bridge
          ("Wagon1", -181, 9.4, 0, 84), (char("Car0"), -211.4, -9.6, 0, -80), ("Car3", -193, -10.4, 0, -94), ("Bus1", -136, 9.6, 0, 97), ("Van_2" if "Van_2" in k.store.props else "Van_1", -98, -10.6, 0, -86), ("Pickup0", 84, 10.4, 0, 100),
          (char("Car4"), 118, -9.8, 0, 78), ("Car2", 131.6, -5.4, 0, 40), ("Wagon0", 206, 10, 0, 92), ("Truck_0", 236, -9.4, 0, -88),
          # Mill Street
          ("Car0", -8.6, 96, 0, 4), ("Wagon0", 8.8, 128, 0, 186), (char("Van_1"), 8.4, -92, 0, 172), ("Car4", -9.2, -132, 0, -6), ("Pickup0", 8.8, -286, 0, 180), ("Car1", -9, 268, 0, 10), ("Bus0", 6.4, 330, 0, 196),
          # Kiln Street and Cannery Street
          ("Car3", -216, A + 5, 0, 92), ("Van_1", -70, B - 5.4, 0, -88), (char("Wagon1"), 80, A + 5, 0, 82), ("Car0", 224, B - 5, 0, -96),
          ("Truck_4", -88, -A - 5.6, 0, 88), ("Car2", -214, -B + 5, 0, -90), (char("Car1"), 139, -A - 6.6, 0, 96), ("Wagon1", 158, -A - 5.4, 0, 90))
    # The jam at the bridge: it was closed with what there was
    S.put(k, ("Barrier", 254, 12.6, 0, 90), ("Barrier", 254, -13.4, 0, 94), ("RoadBlock", 246, 13, 0, 80), ("Sandbags", 250, -9.6, 0, 92), ("Cone", 249, 6.6, 0, 0), ("Cone", 250, -3.8, 0, 0), ("Sandbags", 257, 21, H, 90))
    S.put(k, ("Barrier", 0, 392, 0, 0), ("Barrier", 10.4, 392, 0, 4), ("Barrier", -10.4, 392, 0, -3), ("RoadBlock", 0, 387, 0, 6), ("Barrier", -252, B - 5, 0, 92), ("Barrier", -252, A + 6, 0, 86), ("Barrier", -252, -B + 5, 0, 90), ("Barrier", -252, -A - 5, 0, 90), ("Barrier", 262, -B + 5, 0, 90), ("Barrier", 262, -A - 5, 0, 90))
    g = k.ghost()
    for x, y, r in ((-211, -9.6, 9), (118, -9.8, 10), (8.4, -92, 9), (80, A + 5, 9), (140, -A - 5, 9)):
        shapes.soot(g, x, y, r, 0.085, seed=int(abs(x)))
    rng = np.random.default_rng(12)
    # Lorries by the kerb of the streets that saw most of them
    machines.truck(k, "Tractor2", "TrailerBox1", -224, 6 + 3.4, 0, 90, 0)
    k.put("Skip", 200, -A - 4.6, 0, 90)
    for i in range(70):  # Papers, planks and bricks along the kerbs
        s = rng.choice((-1, 1))
        x, y = ((rng.uniform(-X, X), s * rng.uniform(12.6, 15.6)) if i % 2 else (s * rng.uniform(10.8, 13.6), rng.uniform(-Y, Y)))
        if abs(x - R) < 12:
            continue
        if i % 4 == 0:
            shapes.chunk(g, rng, "rubble_brick" if i % 8 else "rubble", x, y, 0, rng.uniform(0.5, 1.5))
        else:
            g.to(x, y, 0.05 + (i % 7) * 0.006, rng.uniform(0, 360)).box("paper_old" if i % 3 else "paper_white", -0.45, -0.6, 0, 0.45, 0.6, 0.02)
    S.put(k, ("Bin", -20, 40, H, 0), ("Bin", 20.4, -36, H, 0), ("Bench", -21.4, 70, H, 90), ("Bench", 60, 23.6, H, 0), ("Skip", 18.6, 176, H, 90), ("Bin", 104, -23, H, 0))


def green(k):
    """What grows where nobody walks: along the kerbs, the fences and the rails."""
    rng = np.random.default_rng(9)
    names = ("Weeds", "Weeds1", "Weeds2")

    def line(a, b, z, every, off=0.8):
        n = int(math.dist(a, b) / every)
        for i in range(n):
            t = (i + rng.uniform(0.1, 0.9)) / n
            x, y = a[0] + (b[0] - a[0]) * t + rng.uniform(-off, off), a[1] + (b[1] - a[1]) * t + rng.uniform(-off, off)
            if rng.random() < 0.72:
                k.put(names[int(rng.integers(3))], round(x, 2), round(y, 2), z, float(rng.integers(0, 12) * 30), float(rng.choice((0.7, 1.0, 1.35))))

    for a, b in ((-Y, -B - 1), (-A + 1, -18), (18, A - 1), (B + 1, Y)):
        line((27.4, a), (27.4, b), -0.5, 9, 1.4)
        line((43, a), (43, b), -0.5, 9, 1.8)
        line((R, a), (R, b), -0.45, 17, 1.6)
    for path in (((-259, -389), (-28, -389)), ((-259, -389), (-259, -236)), ((258, -389), (258, -236)), ((50, -389), (256, -389)), ((-259, 30), (-259, 188)), ((-259, 236), (-259, 389)), ((-258, 389), (-30, 389)), ((50, 389), (258, 389)), ((258, 236), (258, 388)), ((50, -189), (258, -189)), ((258, -186), (258, -30)), ((-259, -186), (-259, -30)), ((-256, -189), (-28, -189)), ((-266, -190), (-266, 190)), ((266, -190), (266, -30))):
        line(*path, 0, 9, 1.2)
    for x0, x1 in ((-268, -96), (-44, -26), (96, 148)):
        line((x0, 23.2), (x1, 23.2), H, 12, 0.4)
    for i in range(14):
        x, y = ((-266, rng.uniform(-185, 185)) if i % 2 else (266, rng.uniform(-185, -40)))
        k.put("Shrub", x, y, 0, i * 40, 0.9 + (i % 3) * 0.2)
