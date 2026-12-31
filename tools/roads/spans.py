"""The bridges, the viaducts and the tunnel of the plateau. Every deck carries the asphalt of ways.py; here is what holds it."""

import math

import numpy as np

import kit
import net as nets
import plan
import shapes
from net import net
from ways import fix, ribbon, seed, tube, zone

STEP = 12.0
SLAB = 1.7  # Thickness of a deck.

# What each one is, by its road and more or less where it begins.
KINDS = {("A1a", 0): "concrete", ("A1", 3240): "concrete", ("R5", 1176): "truss", ("R6", 288): "over", ("R6", 1596): "arch", ("A1", 4990): "concrete", ("R19", 156): "truss", ("R25", 792): "bailey", ("R23", 2448): "concrete", ("R23", 2796): "trestle", ("R21", 960): "trestle"}


def kind_of(r, a):
    return min(((abs(a - s), v) for (k, s), v in KINDS.items() if k == r.key), default=(0, "concrete"))[1]


def floor(x, y):
    """The ground there, that is not levelled: where a pier stands."""
    return float(nets.graded(np.array([x]), np.array([y]))[0][0])


def frame(k, r, s, lat=0.0, z=0.0):
    """A kit with y back along the road, x to its LEFT... no: its x goes to the right and its y ahead."""
    x, y, h = r.at(s, lat)
    return k.of(zone(r, s)).to(x, y, h + z, r.yaw(s) - 180)


def deck(k, r, a, b, mat="bridge_wall", over=1.8, thick=SLAB):
    """The slab: its top is a little under the asphalt, and it goes out at both sides to hold the parapets."""
    w = r.half + over
    n = max(1, round((b - a) / STEP))
    ss = np.linspace(a, b, n + 1)
    for i in range(0, n, 4):
        t = ss[i : i + 5]
        rings = []
        for s in t:
            rings.append([tuple(r.at(s, l) + (0, 0, z)) for l, z in ((-w, 0.0), (-r.half + 0.02, 0.0), (-r.half + 0.02, -0.07), (r.half - 0.02, -0.07), (r.half - 0.02, 0.0), (w, 0.0), (w, -thick), (-w, -thick))])
        g = k.of(zone(r, t.mean()))
        tube(g, mat, rings)
        for q, p in zip(t, t[1:]):
            f = frame(k, r, (q + p) / 2)
            h = (p - q) / 2 + 0.1
            tilt(f, r.slope((q + p) / 2)).collide(-w, -h, -thick, w, h, 0)


def tilt(f, slope):
    c = 1 / math.hypot(1, slope)
    m = np.eye(4)
    m[1:3, 1:3] = [[c, -slope * c], [slope * c, c]]
    return f.tilt(m)


def along(k, r, a, b, lat, every, fn):
    """Calls fn(kit in the middle, half its length, s) for each piece of a line beside the road."""
    n = max(1, round((b - a) / every))
    ss = np.linspace(a, b, n + 1)
    for s0, s1 in zip(ss, ss[1:]):
        p, q = r.at(s0, lat), r.at(s1, lat)
        m = (p + q) / 2
        d = q - p
        f = k.of(zone(r, (s0 + s1) / 2)).to(*m, math.degrees(math.atan2(d[1], d[0])) - 90)
        fn(tilt(f, d[2] / math.hypot(d[0], d[1])), np.linalg.norm(d) / 2 + 0.02, (s0 + s1) / 2)


def parapet(k, r, a, b, side, style="concrete", breaks=()):
    """The wall or the rail at an edge of a deck. breaks: where something went through it."""
    rng = np.random.default_rng(seed(r.key, int(a) + side))
    lat = side * (r.half + 0.95)

    def concrete(f, h, s):
        if any(p < s < q for p, q in breaks):
            for _ in range(3):
                x, y = rng.uniform(-0.6, 0.6), rng.uniform(-h, h)
                f.ghost().rod("rebar", (x, y, -0.4), (x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.6, 0.6), rng.uniform(0.6, 1.8)), 0.08, sides=5)
            return
        f.box("bridge_wall" if rng.random() < 0.7 else "jersey_old", -0.75, -h, -0.3, 0.75, h, 3.0)
        f.ghost().box("bridge_wall", -0.95, -h, 3.0, 0.95, h, 3.4)
        f.ghost().rod("guard_old", (0, -h, 4.6), (0, h, 4.6), 0.2, sides=6, caps=False)
        f.ghost().box("guard_old", -0.18, -0.2, 3.4, 0.18, 0.2, 4.6)

    def steel(f, h, s):
        if any(p < s < q for p, q in breaks):
            f.ghost().beam("guard_old", (0, -h, 0), (side * 2.2, -h + 3, 1.6), 0.4)
            return
        g = f.ghost()
        g.box("girder_rust", -0.9, -h, -0.3, 0.9, h, 0.5)
        for z in (1.8, 3.1, 4.4):
            g.box("guard_old", -0.15, -h, z - 0.2, 0.15, h, z + 0.2)
        for y in (-h + 0.3, 0):
            g.box("girder_rust", -0.3, y - 0.25, 0.5, 0.3, y + 0.25, 4.7)
        f.collide(-0.4, -h, 0, 0.4, h, 4.6)

    along(k, r, a, b, lat, STEP, steel if style == "steel" else concrete)


def girders(k, r, a, b, lats, deep=5.0, mat="bridge_dark", w=2.6):
    """Beams under the deck."""
    for lat in lats:
        n = max(1, round((b - a) / 24))
        ss = np.linspace(a, b, n + 1)
        for s0, s1 in zip(ss, ss[1:]):
            g = k.of(zone(r, (s0 + s1) / 2))
            rings = [[tuple(r.at(s, lat + x) + (0, 0, z)) for x, z in ((-w / 2, -SLAB + 0.1), (w / 2, -SLAB + 0.1), (w / 2, -SLAB - deep), (-w / 2, -SLAB - deep))] for s in (s0, s1)]
            tube(g, mat, rings)


def abutment(k, r, s, way, deep=SLAB + 5, mat="pier"):
    """The wall where a bridge begins: way is 1 at its start, -1 at its end."""
    f = frame(k, r, s)
    w = r.half + 2.4
    x, y, z = r.at(s)
    low = min(floor(*r.at(np.clip(s + way * 16, 0, r.long), l)[:2]) for l in (-w, 0, w)) - z - 6
    low = min(low, -deep - 5)
    f.box(mat, -w, -way * 7, low, w, 0, -SLAB)  # Behind
    f.box("pier_dark", -w, 0, low, w, way * 3.2, -deep - 0.1)  # The step on which the beams rest.
    for q in (-1, 1):  # Its wings hold the earth.
        g = f.to(q * w, -way * 7, 0)
        out = [(0, -deep - 8), (0, 0.4), (-way * 20, 0.4), (-way * 20, -4.5)]
        g.prism(mat, out, "x", -0.8 if q > 0 else -0.6, 0.6 if q > 0 else 0.8)
        g.collide(-0.8, min(0, -way * 20), -6, 0.8, max(0, -way * 20), 0.4)


def pier(k, r, s, top, style="columns", w=None):
    """top: how much under the asphalt its cap ends."""
    f = frame(k, r, s)
    w = w or r.half
    z = r.at(s)[2]
    low = min(floor(*r.at(s, l)[:2]) for l in (-w, 0, w)) - z
    high = -top
    if style == "wall":
        ends = 2.0
        out = [(-w * 0.72, -ends), (w * 0.72, -ends), (w * 0.72 + ends, 0), (w * 0.72, ends), (-w * 0.72, ends), (-w * 0.72 - ends, 0)]
        f.prism("pier", out, "z", low - 6, high - 3.4)
        f.collide(-w * 0.72, -2, low - 6, w * 0.72, 2, high - 3)
        f.box("pier_dark", -w * 0.72 - 3.4, -3.4, low - 8, w * 0.72 + 3.4, 3.4, low + 0.8)
    else:
        n = 3 if w > 30 else 2
        for x in np.linspace(-w * 0.68, w * 0.68, n):
            here = floor(*r.at(s, x)[:2]) - z
            f.drum("pier", x, 0, here - 6, 2.9 if w > 30 else 2.3, high - 3 - here + 6, 14)
            f.box("pier_dark", x - 4.2, -4.2, here - 7, x + 4.2, 4.2, here + 0.7)
    out = [(-w - 0.5, high), (-w - 0.5, high - 2.2), (-w * 0.6, high - 4.4), (w * 0.6, high - 4.4), (w + 0.5, high - 2.2), (w + 0.5, high)]
    f.prism("bridge_wall", out, "y", -2.6, 2.6)
    f.collide(-w, -2.6, high - 4, w, 2.6, high)
    for x in np.linspace(-w * 0.8, w * 0.8, 5 if w > 30 else 3):  # What the beams rest on
        f.ghost().box("steel_dark", x - 1.2, -1.6, high, x + 1.2, 1.6, high + 0.45)


def supports(a, b, most):
    n = max(1, math.ceil((b - a) / most))
    return list(np.linspace(a, b, n + 1)[1:-1])


def joint(k, r, s):
    """A steel strip across the asphalt, where two pieces of deck meet."""
    g = k.of(zone(r, s)).ghost()
    pts = [tuple(r.at(s + d, l) + (0, 0, 0.05)) for l in (-r.half + 0.1, r.half - 0.1) for d in (-0.45, 0.45)]
    g.mesh("guard_old", pts, fix([(0, 1, 3, 2)], pts))


def concrete(k, r, a, b, breaks=((), ())):
    lats = np.linspace(-r.half + 5, r.half - 5, 7 if r.half > 30 else 4)
    first, last = a <= 1, b >= r.long - 1
    deck(k, r, a, b)
    girders(k, r, a + (0 if first else 1.5), b, lats)
    if not first:
        abutment(k, r, a, 1)
    if not last:
        abutment(k, r, b, -1)
    here = supports(a, b, 74)
    under = [r.near(*o.at(o.crosses[0][1])[:2])[0] for o in net().roads.values() if o.key == "R7" and r.key == "A1" and a > 4500]
    if under:  # A road goes under it.
        here = [under[0] - 27, under[0] + 27]
    for s in here:
        pier(k, r, s, SLAB + 5.45, "columns" if r.half > 30 else "wall")
    for s in [a, *here, b]:
        if 2 < s < r.long - 2:
            joint(k, r, s)
    for side, q in zip((-1, 1), breaks):
        parapet(k, r, a, b, side, "concrete", q)


def over(k, r, a, b):
    """Over the highway: a pier in its median and one at each side of it, square to the highway."""
    on, s0, _ = next(c for c in r.crosses if a < c[1] < b)
    main = net().roads[on]
    lats = np.linspace(-r.half + 4, r.half - 4, 4)
    deck(k, r, a, b)
    girders(k, r, a + 1.5, b - 1.5, lats, 3.6, "bridge_dark", 2.2)
    abutment(k, r, a, 1, SLAB + 3.6)
    abutment(k, r, b, -1, SLAB + 3.6)
    angle = abs(np.dot(r.way(s0), (main.way(main.near(*r.at(s0)[:2])[0])[1], -main.way(main.near(*r.at(s0)[:2])[0])[0])))
    off = (main.half + 5) / max(angle, 0.5)
    for s in (s0 - off, s0 + off):
        if a + 10 < s < b - 10:
            pier(k, r, s, SLAB + 4.05, "columns")
    x, y, z = r.at(s0)
    m, _ = main.near(x, y)
    f = k.of(zone(r, s0)).to(*main.at(m), main.yaw(m) - 180)
    high = z - main.at(m)[2] - SLAB - 4.05
    for y in (-r.half * 0.7, 0, r.half * 0.7):
        f.drum("pier", 0, y, -5, 1.9, high - 2.4 + 5, 12)
    f.box("bridge_wall", -2, -r.half, high - 2.6, 2, r.half, high)
    for y in np.linspace(-r.half + 3, r.half - 3, 4):
        f.ghost().box("steel_dark", -1.2, y - 1.2, high, 1.2, y + 1.2, high + 0.5)
    for side in (-1, 1):
        parapet(k, r, a, b, side, "concrete", ((s0 + 20, s0 + 33),) if side > 0 and r.key == "R6" else ())


def truss(k, r, a, b, mat="girder", high=25.0, panel=15.0):
    """Two big steel sides, joined over the road: 24 of free height. """
    w = r.half + 3.4
    deck(k, r, a, b, "bridge_dark", 2.0, 1.2)
    n = max(4, round((b - a) / panel))
    n += n % 2
    ss = np.linspace(a, b, n + 1)
    rng = np.random.default_rng(seed(r.key))
    low, top = -2.6, high
    at = lambda s, l, z: r.at(s, l) + (0, 0, z)
    m = lambda: "girder_rust" if rng.random() < 0.3 else mat
    for i in range(n + 1):
        g = k.of(zone(r, ss[i])).ghost()
        g.beam("girder_rust", at(ss[i], -w - 1, -2.6), at(ss[i], w + 1, -2.6), 1.4, 2.4)  # Under the deck
        for q in (-1, 1):
            if 0 < i < n:
                g.beam(m(), at(ss[i], q * w, low), at(ss[i], q * w, top), 1.1, 0.9)
            if i < n:
                g.beam(m(), at(ss[i], q * w, low), at(ss[i + 1], q * w, low), 1.7, 1.9)
                if 0 < i < n - 1:
                    g.beam(m(), at(ss[i], q * w, top), at(ss[i + 1], q * w, top), 1.7, 1.7)
                up = i % 2 == 0
                if i == 0:
                    g.beam(mat, at(ss[0], q * w, low), at(ss[1], q * w, top), 1.8, 1.7)
                elif i == n - 1:
                    g.beam(mat, at(ss[n], q * w, low), at(ss[n - 1], q * w, top), 1.8, 1.7)
                else:
                    g.beam(m(), at(ss[i], q * w, low if up else top), at(ss[i + 1], q * w, top if up else low), 1.0, 0.8)
                h = (ss[i + 1] - ss[i]) / 2
                frame(k, r, ss[i] + h, q * w).collide(-0.9, -h, -3, 0.9, h, 4)
        if 0 < i < n:  # Over the road
            g.beam(m(), at(ss[i], -w, top), at(ss[i], w, top), 1.0, 1.4)
            for q in (-1, 1):
                g.beam(m(), at(ss[i], q * w, top - 5), at(ss[i], q * (w - 6), top), 0.7)
            if i < n - 1:
                g.beam(m(), at(ss[i], -w, top), at(ss[i + 1], w, top), 0.6)
                g.beam(m(), at(ss[i], w, top), at(ss[i + 1], -w, top), 0.6)
    abutment(k, r, a, 1, 4.0)
    abutment(k, r, b, -1, 4.0)
    if b - a > 110:
        for s in supports(a, b, 70):
            pier(k, r, s, 4.0, "wall", w + 1)
    for side in (-1, 1):
        parapet(k, r, a, b, side, "steel", ((b - 40, b - 28),) if side < 0 and r.key == "R5" else ())
    for s, way in ((ss[1], 1), (ss[n - 1], -1)):  # How high one can be.
        g = frame(k, r, s, 0, top - 2.4).ghost()
        g.box("sign_yellow", -6, -way * 0.9, -1.6, 6, -way * 0.7, 1.2)
        g.to(0, -way * 0.95, -0.85, 0 if way > 0 else 180).text("sign_black", "MAX 22", 0, 0, 0, 1.7)


def arch(k, r, a, b):
    """An old one of stone: three arches."""
    w = r.half + 1.8
    n = 3
    mat, dark = "bridge_stone", "bridge_stone_dark"
    deck(k, r, a, b, "bridge_stone")
    ss = np.linspace(a, b, n + 1)
    for i in range(n):
        s0, s1 = ss[i] + (2.6 if i else 0), ss[i + 1] - (2.6 if i < n - 1 else 0)
        half = (s1 - s0) / 2
        c = (s0 + s1) / 2
        m = 12
        zc = r.at(c)[2]
        ang = np.linspace(math.pi, 0, m + 1)
        spring = min(floor(*r.at(c, l)[:2]) for l in (-w, w)) - zc
        rise = min(half * 0.75, -SLAB - 1.6 - spring - 2)
        base = -SLAB - 1.4 - rise
        curve = [(c + math.cos(t) * half, zc + base + math.sin(t) * rise) for t in ang]
        for side in (-1, 1):  # The faces: from the arch up to the deck.
            pts, uv = [], []
            for s, z in curve:
                pts += [tuple(np.array([*r.at(s, side * w)[:2], z])), tuple(r.at(s, side * w) - (0, 0, SLAB - 0.1))]
                uv += [(s, z), (s, r.at(s)[2])]
            f = [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(m)]
            f = f if side < 0 else [q[::-1] for q in f]
            # Its outside is seen; right of the road is where x grows in its frame.
            g = k.of(zone(r, c)).ghost()
            a0, b0, c0 = (np.array(pts[v]) for v in f[0][:3])
            out = np.array([r.way(c)[1], -r.way(c)[0], 0]) * side
            if np.cross(b0 - a0, c0 - a0) @ out < 0:
                f = [q[::-1] for q in f]
            g.mesh(mat, pts, f, [[uv[v] for v in q] for q in f])
            ringp = []
            for t in ang:  # The stones of the arch
                for e in (0, 1.9):
                    ringp.append(tuple(np.array([*r.at(c + math.cos(t) * (half + e), side * (w + 0.25))[:2], zc + base + math.sin(t) * (rise + e)])))
            f = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(m)]
            a0, b0, c0 = (np.array(ringp[v]) for v in f[0][:3])
            if np.cross(b0 - a0, c0 - a0) @ out < 0:
                f = [q[::-1] for q in f]
            g.mesh("bridge_stone_dark", ringp, f)
        pts = [tuple(np.array([*r.at(s, l)[:2], z])) for s, z in curve for l in (-w, w)]
        f = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(m)]
        p = np.array(pts)
        q = f[m // 2]
        if np.cross(p[q[1]] - p[q[0]], p[q[2]] - p[q[0]])[2] > 0:
            f = [v[::-1] for v in f]
        k.of(zone(r, c)).ghost().mesh(mat, pts, f)
        for e, s in ((-1, s0), (1, s1)):  # Down from where the arch begins.
            fr = frame(k, r, s)
            y0, y1 = (-2.6, 0) if e < 0 else (0, 2.6)
            z = r.at(s)[2]
            low = min(floor(*r.at(s, l)[:2]) for l in (-w, 0, w)) - z
            fr.box(mat, -w, y0, low - 6, w, y1, base + zc - z)
            fr.box(mat, -w, y0, base + zc - z, w, y1, -SLAB)
    for s in ss[1:-1]:  # The cutwaters
        z = r.at(s)[2]
        low = floor(*r.at(s)[:2]) - z
        fr = frame(k, r, s)
        for q in (-1, 1):
            fr.prism(dark, [(q * w, -2.7), (q * (w + 3.4), 0), (q * w, 2.7)], "z", low - 6, -9 if low < -14 else low + 3)
    abutment(k, r, a, 1, 4.0, mat)
    abutment(k, r, b, -1, 4.0, mat)
    rng = np.random.default_rng(5)

    def wall(side):
        def one(f, h, s):
            if side > 0 and b - 34 < s < b - 20:
                return
            top = 3.3 if rng.random() < 0.8 else rng.uniform(1.4, 2.8)
            f.box(mat, -0.8, -h, -0.3, 0.8, h, top)
            if top > 3:
                f.ghost().box("bridge_stone_dark", -1.05, -h, top, 1.05, h, top + 0.5)
        return one

    for side in (-1, 1):
        along(k, r, a, b, side * (r.half + 0.95), 9, wall(side))


def bailey(k, r, a, b):
    """Of concrete, with its middle blown up: the militia put panels of steel over the hole."""
    m0, m1 = a + 34, b - 30
    concrete_half(k, r, a, m0, True)
    concrete_half(k, r, m1, b, False)
    deck(k, r, m0 - 5, m1 + 5, "girder_dark", 0.6, 0.9)
    w = r.half + 1.6
    n = round((m1 - m0 + 10) / 5)
    ss = np.linspace(m0 - 5, m1 + 5, n + 1)
    for q in (-1, 1):
        for lane in (0, 1.1):
            for i in range(n):
                g = k.of(zone(r, ss[i])).ghost()
                at = lambda s, z: r.at(s, q * (w + lane)) + (0, 0, z)
                mat = "girder" if i % 3 else "steel_olive"
                for z in (-0.9, 5.6):
                    g.beam(mat, at(ss[i], z), at(ss[i + 1], z), 0.45)
                g.beam(mat, at(ss[i], -0.9), at(ss[i], 5.6), 0.4)
                mid = (ss[i] + ss[i + 1]) / 2
                for p, z in ((ss[i], 2.35), (ss[i + 1], 2.35)):
                    g.beam(mat, at(p, z), at(mid, 5.6), 0.28)
                    g.beam(mat, at(p, z), at(mid, -0.9), 0.28)
        along(k, r, m0 - 5, m1 + 5, q * (w + 0.5), 14, lambda f, h, s: f.collide(-0.9, -h, -0.9, 0.9, h, 5.6))
    for s in ss[::2]:
        k.of(zone(r, s)).ghost().beam("girder_dark", r.at(s, -w - 2) - (0, 0, 1.4), r.at(s, w + 2) - (0, 0, 1.4), 0.7, 1.0)
    for i in range(0, n, 1):  # Its floor: chequered plates, loose at their edges.
        t = np.array([ss[i] + 0.06, ss[i + 1] - 0.06])
        for l0, l1 in ((-r.half + 0.6, -0.1), (0.1, r.half - 0.6)):
            ribbon(k.of(zone(r, ss[i])), "girder_dark", r, t, np.full(2, l0), np.full(2, l1), 0, 0.09, 5)
    rng = np.random.default_rng(8)
    x, y, z = r.at((a + b) / 2)
    for _ in range(9):  # What fell in the river.
        s, l = rng.uniform(m0 + 4, m1 - 4), rng.uniform(-14, 14)
        x, y, _ = r.at(s, l)
        shapes.slab_piece(k.of(zone(r, s)), rng, "bridge_wall", x, y, floor(x, y) - 0.6, rng.uniform(6, 13), rng.uniform(5, 9), 1.6, rng.uniform(8, 26), bars=4)


def concrete_half(k, r, a, b, first):
    """What is left of the old deck, with its broken edge."""
    deck(k, r, a, b)
    girders(k, r, a, b, (-11, -4, 4, 11), 1.8, w=3.2)  # Low ones: the river is just under it since the city lowered its street.
    abutment(k, r, a if first else b, 1 if first else -1, SLAB + 1.8)
    pier(k, r, b - 5 if first else a + 5, SLAB + 2.25, "wall")
    for side in (-1, 1):
        parapet(k, r, a, b, side)
    rng = np.random.default_rng(int(a))
    s = b if first else a
    way = 1 if first else -1
    for i in range(9):
        l = rng.uniform(-r.half, r.half)
        x0, y0, z0 = r.at(s - way * 0.5, l)
        t = np.array([*r.way(s)]) * way
        long = rng.uniform(1.5, 5)
        g = k.of(zone(r, s)).ghost()
        g.rod("rebar", (x0, y0, z0 - 1.2), (x0 + t[0] * long, y0 + t[1] * long, z0 - 1.6 - rng.uniform(0, 1.8)), 0.11, sides=5)


def trestle(k, r, a, b):
    """The viaduct of the lorries: towers of steel over the canyon, and a truss under the road."""
    w = r.half - 3
    deep = 11.0
    first, last = a <= 1, b >= r.long - 40
    deck(k, r, a, b, "bridge_dark", 1.8, 1.4)
    n = max(2, round((b - a) / STEP))
    ss = np.linspace(a, b, n + 1)
    rng = np.random.default_rng(seed(r.key, 5))
    at = lambda s, l, z: r.at(s, l) + (0, 0, z)
    m = lambda: "girder_rust" if rng.random() < 0.45 else "girder_red"
    high = [r.at(s)[2] - min(floor(*r.at(s, l)[:2]) for l in (-w, w)) for s in ss]
    for i in range(n):
        g = k.of(zone(r, ss[i])).ghost()
        d = [min(deep, max(3.2, h - 3)) for h in (high[i], high[i + 1])]
        for q in (-1, 1):
            g.beam(m(), at(ss[i], q * w, -2.1), at(ss[i + 1], q * w, -2.1), 1.3, 1.5)
            g.beam(m(), at(ss[i], q * w, -d[0]), at(ss[i + 1], q * w, -d[1]), 1.2, 1.2)
            g.beam(m(), at(ss[i], q * w, -2.1), at(ss[i], q * w, -d[0]), 0.8)
            if i % 2:
                g.beam(m(), at(ss[i], q * w, -d[0]), at(ss[i + 1], q * w, -2.1), 0.8)
            else:
                g.beam(m(), at(ss[i], q * w, -2.1), at(ss[i + 1], q * w, -d[1]), 0.8)
        g.beam("girder_rust", at(ss[i], -r.half - 1.6, -1.9), at(ss[i], r.half + 1.6, -1.9), 0.8, 1.2)
        g.beam(m(), at(ss[i], -w, -d[0]), at(ss[i], w, -d[0]), 0.7)
        g.beam(m(), at(ss[i], -w, -d[0]), at(ss[i + 1], w, -d[1]), 0.55)
    if not first:
        abutment(k, r, a, 1, 4.4)
    if b < r.long - 1:
        abutment(k, r, b, -1, 4.4)
    s = a + 48
    while s < b - 26:
        h = min(r.at(s)[2] - floor(*r.at(s, l)[:2]) for l in (-w, w))
        if h > deep + 7:
            tower(k, r, s, w, deep, rng)
        elif h > 6:
            pier(k, r, s, min(deep, max(3.2, h - 3)) + 0.7, "wall", w)
        s += 72
    broken = {"R23": ((a + 300, a + 336),), "R21": ((a + 420, a + 444),)}.get(r.key, ())
    parapet(k, r, a, b, 1, "steel", broken)
    parapet(k, r, a, b, -1, "steel")


def tower(k, r, s, w, deep, rng):
    """Four legs that open towards the ground, with crosses."""
    half = 9.0  # Along the road
    f = frame(k, r, s)
    z = r.at(s)[2]
    m = lambda: "girder_rust" if rng.random() < 0.45 else "girder_red"
    grounds = {}
    top = -deep - 0.5
    foot = {}
    for i, qx in enumerate((-1, 1)):
        for j, qy in enumerate((-1, 1)):
            x, y = qx * w, qy * half
            for _ in range(3):  # Where the leg meets the ground.
                p = f.m[:3, :3] @ np.array([x, y, 0]) + f.m[:3, 3]
                low = floor(p[0], p[1]) - z
                lean = (top - low) / 9.0
                x, y = qx * (w + lean), qy * (half + lean * 0.55)
            foot[qx, qy] = np.array([x, y, low])
            f.box("pier", x - 3.2, y - 3.2, low - 7, x + 3.2, y + 3.2, low + 1.2)
    leg = lambda qx, qy, t: np.array([qx * w, qy * half, top]) * (1 - t) + foot[qx, qy] * t
    shortest = min(top - v[2] for v in foot.values())
    n = max(1, round(shortest / 17))
    g = f.ghost()
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for c in corners:
        for i in range(n):
            g.beam(m(), leg(*c, i / n), leg(*c, (i + 1) / n), 1.7)
        a, b = leg(*c, 0), leg(*c, 1)
        mid = (a + b) / 2
        f.collide(min(a[0], b[0]) - 0.6, min(a[1], b[1]) - 0.6, b[2] - 1, max(a[0], b[0]) + 0.6, max(a[1], b[1]) + 0.6, mid[2]) if abs(a[0] - b[0]) < 5 else f.collide(b[0] - 1.4, b[1] - 1.4, b[2] - 1, b[0] + 1.4, b[1] + 1.4, b[2] + 12)
    for i in range(n + 1):
        t = i / n * (1 if i < n else 0.985)
        for c, d in zip(corners, corners[1:] + corners[:1]):
            g.beam(m(), leg(*c, t), leg(*d, t), 0.9)
            if i < n:
                u = (i + 1) / n * (1 if i < n - 1 else 0.985)
                g.beam(m(), leg(*c, t), leg(*d, u), 0.6)
                if not (i == n - 1 and rng.random() < 0.2):
                    g.beam(m(), leg(*d, t), leg(*c, u), 0.6)
    for q in (-1, 1):  # The head
        g.beam("girder_dark", (q * w, -half - 1, top + 0.3), (q * w, half + 1, top + 0.3), 1.8, 1.4)


# ------------------------------------------------------------------------------- The tunnel


def tunnel(k, r, a, b):
    """Two tubes through the plateau. Its lamps are off but a few of emergency; half way there is a passage from one to the other."""
    inner = 1.9
    outer = r.half + 1.0
    prof = lambda q: [(q * inner, 0), (q * inner, 21), (q * (inner + 6), 27.5), (q * (outer - 6), 27.5), (q * outer, 21), (q * outer, 0)]
    n = round((b - a) / STEP)
    ss = np.linspace(a, b, n + 1)
    door = n // 2
    rng = np.random.default_rng(3)
    for q in (-1, 1):
        for i in range(0, n, 4):
            t = ss[i : i + 5]
            g = k.of(zone(r, t.mean())).ghost()
            for j, mat in enumerate(("tunnel_wall", "tunnel_wall", "tunnel_dark", "tunnel_wall", "tunnel_wall")):
                p0, p1 = prof(q)[j], prof(q)[j + 1]
                rows = [(p0, p1)] if j not in (0, 4) else [((p0[0], 0), (p0[0], 9)), ((p0[0], 9), (p0[0], 21))] if j == 0 else [((p1[0], 21), (p1[0], 9)), ((p1[0], 9), (p1[0], 0))]
                for u, v in rows:
                    tile = j in (0, 4) and max(u[1], v[1]) <= 9
                    for i0 in range(len(t) - 1):
                        if j == 0 and tile and door <= i + i0 < door + 1:
                            continue
                        pts = [tuple(r.at(s, l) + (0, 0, z)) for s in t[i0 : i0 + 2] for l, z in (u, v)]
                        f = [(0, 1, 3, 2)]
                        c = np.array(r.at(t[i0], q * 22) + (0, 0, 13))
                        p = np.array(pts)
                        if np.cross(p[1] - p[0], p[3] - p[0]) @ (c - p[0]) < 0:
                            f = [(2, 3, 1, 0)]
                        long = [t[i0 + (v2 // 2)] for v2 in range(4)]
                        up = [0, math.dist(u, v)] * 2
                        g.mesh("tunnel_tile" if tile else mat, pts, f, [[(long[w], up[w]) for w in f[0]]])
        for i in range(n):  # What stops who drives, the kerb where one walks, and the lamps.
            h = (ss[i + 1] - ss[i]) / 2 + 0.05
            f = frame(k, r, ss[i] + h)
            if i != door:
                f.collide(min(q * inner, q * (inner - 1.9)), -h, 0, max(q * inner, q * (inner - 1.9)), h, 22)
            f.collide(min(q * outer, q * (outer + 2)), -h, 0, max(q * outer, q * (outer + 2)), h, 22)
            f.collide(min(q * inner, q * outer), -h, 27, max(q * inner, q * outer), h, 28.5)
            f.box("kerb", min(q * outer, q * (outer - 2.6)), -h, -0.3, max(q * outer, q * (outer - 2.6)), h, 0.8)
            for l in (12, 32):
                x = q * l
                f.ghost().box("steel_dark", x - 0.9, -3, 26.7, x + 0.9, 3, 27.5)
                lit = rng.random() < 0.16
                f.ghost().box("glow_emergency" if lit else "radome_old", x - 0.7, -2.8, 26.55, x + 0.7, 2.8, 26.7)
                if lit:
                    f.light(x, 0, 24, (0.6, 1, 0.75), 0.8, 46)
            if i % 4 == 2:  # Cables, and the frames that hold the lining
                f.ghost().box("steel_dark", q * outer - q * 0.5, -0.4, 9, q * outer, 0.4, 21)
        for z in (10.5, 11.6, 12.4):
            for i in range(0, n, 2):
                g = k.of(zone(r, ss[i])).ghost()
                g.beam("cable", r.at(ss[i], q * (outer - 0.45)) + (0, 0, z), r.at(ss[min(n, i + 2)], q * (outer - 0.45)) + (0, 0, z), 0.4)
        for i in (n // 4, 3 * n // 4):  # A fan
            f = frame(k, r, ss[i], q * 22, 23.8).ghost()
            f.rod("steel_grey", (0, -5, 0), (0, 5, 0), 1.9, sides=14)
            f.rod("steel_dark", (0, -5.05, 0), (0, 5.05, 0), 1.5, sides=14)
            for x in (-1.2, 1.2):
                f.box("steel_dark", x - 0.15, -3, 1.3, x + 0.15, 3, 3.8)
    # The passage: through the wall between both.
    s = (ss[door] + ss[door + 1]) / 2
    h = (ss[door + 1] - ss[door]) / 2
    f = frame(k, r, s)
    f.ghost().box("tunnel_dark", -inner, -h, 8.9, inner, h, 9.05)
    for y in (-h, h):
        f.ghost().box("steel_yellow", -inner - 0.1, y - 0.3, 0, inner + 0.1, y + 0.3, 9)
    f.ghost().box("slab", -inner, -h, -0.4, inner, h, 0.02)
    f.collide(-inner, -h, -1, inner, h, 0.02)
    # What fell from the ceiling of one of the tubes: a lane is left.
    c = ss[int(n * 0.68)]
    for _ in range(26):
        p, l = c + rng.normal(0, 9), rng.uniform(24, 40)
        x, y, z = r.at(p, l)
        shapes.chunk(k.of(zone(r, p)), rng, "rubble" if rng.random() < 0.6 else "rock_red", x, y, z, rng.uniform(2, 8) * (1 if l > 28 else 0.5), solid=l > 28, flatness=0.75)
    portals(k, r, a, b)


def portals(k, r, a, b):
    """A wall of concrete with the two mouths; its wings hold the mountain."""
    inner, outer = 1.9, r.half + 1.0
    for s, way in ((a, 1), (b, -1)):
        f = frame(k, r, s)
        y0, y1 = (-1.5, 4.5) if way > 0 else (-4.5, 1.5)
        top, wide = 42, r.half + 16
        mat = "pier"
        f.box(mat, -inner, y0, -3, inner, y1, 28)
        for q in (-1, 1):
            f.box(mat, min(q * outer, q * wide), y0, -6, max(q * outer, q * wide), y1, 28)
            for x, l in ((inner, 6), (outer, -6)):  # Its corners
                out = [(q * x, 21), (q * x, 28), (q * (x + l), 28), (q * (x + l), 27.5)]
                f.prism(mat, out, "y", y0, y1)
        f.box(mat, -wide, y0, 27.5, wide, y1, top - 4)
        out = [(-wide, top - 4), (wide, top - 4), (wide - 14, top + 3), (-wide + 14, top + 3)]
        f.prism(mat, out, "y", y0, y1)
        front = y0 if way > 0 else y1
        d = -1 if way > 0 else 1
        f.ghost().box("bridge_wall", -wide - 0.4, min(front, front + d), 30, wide + 0.4, max(front, front + d), 31.4)
        for q in (-1, 1):
            f.ghost().box("bridge_wall", q * (outer + 3) - 1.2, min(front, front + d), -2, q * (outer + 3) + 1.2, max(front, front + d), 38)
            g = f.to(q * wide, front, 0)  # The wings, lower and lower.
            ends = [(0, -6), (0, top - 6), (d * 46, 8), (d * 46, -6)]
            g.prism(mat, ends, "x", -1.2, 1.2)
            g.collide(-1.2, min(0, d * 46), -6, 1.2, max(0, d * 46), 9)
        t = f.to(0, front + d * 0.1, 33.2, 0 if way > 0 else 180)
        t.text("sign_ink", "MESA TUNNEL", 0, 0, 0, 3.0, deep=0.25)
        t.text("sign_ink", "MAX 26", 22 if way > 0 else 22, 0, -4.4, 1.6, deep=0.25)


def banks(k):
    """The walls that hold the motorway while it comes down inside the city, from the end of its bridge."""
    r = net().roads["A1a"]
    a = r.structures[0][2] - 4
    (x, _), (hx, _) = plan.CITY_NOW[0]
    base = plan.CITY["height"]
    lat = r.half + nets.SHOULDER
    for side in (-1, 1):
        s = a
        while s < r.long and r.at(s, side * lat)[0] < x + hx + 10:
            f = frame(k, r, s + 5, side * lat)
            z = r.at(s + 5)[2]
            low, top = base - z - 4, 0.9
            q = sorted((0, side * 1.4))
            f.box("bridge_wall", q[0], -5.1, low, q[1], 5.1, top - 0.8)
            q = sorted((-side * 0.3, side * 1.8))
            f.box("pier_dark", q[0], -5.1, top - 0.8, q[1], 5.1, top)
            f.ghost().box("pier_dark", *sorted((side * 1.4, side * 1.7))[:1], -0.35, low, sorted((side * 1.4, side * 1.7))[1], 0.35, top - 0.8)
            s += 10


def build(k, only=None):
    for r in net().roads.values():
        if only and r.key not in only:
            continue
        for kind, a, b in r.structures:
            if kind == "tunnel":
                tunnel(k, r, a, b)
                continue
            what = kind_of(r, a)
            if what == "concrete":
                concrete(k, r, a, b, ((), ((a + 150, a + 174),)) if r.key == "A1a" else ((), ()))
            else:
                {"over": over, "truss": truss, "arch": arch, "bailey": bailey, "trestle": trestle}[what](k, r, a, b) if not (what == "truss" and r.key == "R19") else truss(k, r, a, b, "girder_red")
    if not only or "A1a" in only:
        banks(k)
