"""The surface of the roads: asphalt with its lines, patches, cracks, craters, what the land has left on it, and how one meets another."""

import math

import numpy as np

import kit
import shapes
from net import RING, net
import net as nets

CELL = 12.0  # Studs of a quad along the road.
CHUNK = 8  # Quads of a solid: kit.split puts them in blocks.
ZONE = 480.0
SKIRT = 4.0
TILE = 14.0


def zone(r, s):
    return f"{r.key} {int(s // ZONE) + 1:02d}"


def noise(seed):
    """A smooth line that wanders between -1 and 1."""
    rng = np.random.default_rng(seed)
    v = rng.uniform(-1, 1, 4096)

    def at(s, step):
        q = np.asarray(s, float) / step
        i = np.floor(q).astype(int)
        t = q - i
        t = t * t * (3 - 2 * t)
        return v[i % 4096] * (1 - t) + v[(i + 1) % 4096] * t

    return at


SEEDS = {}


def seed(key, more=0):
    return sum(ord(c) * 31**i for i, c in enumerate(key)) % 100003 + more


def strips(r):
    """The lanes: (from, to, material, where its line is). Dashed ones are (…, "dash")."""
    if r.cls == "highway":
        out = []
        for a, b, m, line, dash in ((3, 12, "yellow", 5, False), (12, 26, "white", 19, True), (26, 41, "white", 33, False)):
            out += [(a, b, m, line, dash), (-b, -a, m, -line, dash)]
        return sorted(out)
    if r.cls == "ramp":
        return [(-9, 0, "yellow", -7.5, False), (0, 9, "white", 6.5, False)]
    return [(-16, -7, "white", -14, False), (-7, 7, "yellow", 0, r.key in ("R2", "R4", "R13", "R20", "R22")), (7, 16, "white", 14, False)]


# How old each road is (0 to 1): what decides its wear. The ones of the militia were the last to be looked after.
AGE = {"A1": 0.45, "A1a": 0.55, "A1b": 0.45, "A2a": 0.4, "A2": 0.35, "R1": 0.45, "R3": 0.5, "R5": 0.5, "R12": 0.6, "R11": 0.65, "R22": 0.8, "R20": 0.7, "R21": 0.75, "R23": 0.6, "R4": 0.85, "R14": 0.7, "R16": 0.75, "R6": 0.6, "R7": 0.6}


def wear(r, s):
    n = noise(seed(r.key))
    v = AGE.get(r.key, 0.6) + n(s, 170) * 0.33
    return 1 if v < 0.36 else 2 if v < 0.72 else 3


# Craters: road: [(s, lat, radius)]. The rest of the damage comes by itself.
CRATERS = {
    "A2a": [(560, 19, 9), (640, -26, 11), (1180, 22, 8), (1630, -19, 10), (2010, 12, 12)],
    "A2": [(300, -20, 10), (880, 25, 9), (1290, 14, 8)],
    "R1": [(330, 5, 8), (690, -8, 9)],
    "R16": [(1500, -6, 8), (2330, 7, 9)],
    "R3": [(420, 8, 8), (900, -7, 7)],
    "A1": [(520, 24, 9), (1750, -21, 10), (4480, 20, 9), (6700, -24, 10)],
    "R5": [(700, 8, 7), (2350, -7, 8)],
    "R12": [(3700, 6, 8)],
    "R22": [(2500, -8, 9)],
    "R4": [(620, 7, 7)],
}


def cells(r):
    """Where the quads begin and end along it."""
    n = max(2, round((r.end - r.start) / CELL))
    return np.linspace(r.start, r.end, n + 1)


def surface(k, r):
    if r.cls == "track":
        return track(k, r)
    ss = cells(r)
    lanes = strips(r)
    lines = sorted({v for q in lanes for v in q[:2]})
    bite = noise(seed(r.key, 7))
    old = AGE.get(r.key, 0.6)
    out = {}

    def edge(s, side):
        """How much of its border has fallen, or belongs to the highway that a ramp leaves."""
        if r.cls == "ramp":
            return min(17.9, float(np.interp(s, r.s, r.clip))) if side == r.clip_side else 0.0
        if r.on("bridge", s) or r.on("tunnel", s) or not r.open(s, side, 20) or s - r.start < 30 or r.end - s < 30:
            return 0.0
        v = bite(s + side * 5000, 26) * 0.6 + bite(s + side * 9000, 11) * 0.4
        return max(0.0, v - (0.62 - old * 0.6)) * (5.5 if r.cls == "road" else 4)

    gone = {}  # (cell, strip) that a crater takes.
    pits = []
    for s, lat, rad in CRATERS.get(r.key, ()):
        i0, i1 = np.searchsorted(ss, s - rad * 1.15) - 1, np.searchsorted(ss, s + rad * 1.15)
        j = [q for q, (a, b, *_) in enumerate(lanes) if a < lat + rad * 1.05 and b > lat - rad * 1.05]
        if i0 < 2 or i1 > len(ss) - 3 or r.on("bridge", s) or r.on("tunnel", s):
            continue
        for i in range(i0, i1):
            for q in j:
                gone[(i, q)] = True
        pits.append((s, lat, rad, i0, i1, lanes[j[0]][0], lanes[j[-1]][1]))
    level = [wear(r, s) for s in ss]
    for i in range(1, len(level) - 1):  # No single quad of another age.
        if level[i - 1] == level[i + 1]:
            level[i] = level[i - 1]
    for q, (a, b, mat, line, dash) in enumerate(lanes):
        i = 0
        while i < len(ss) - 1:
            if (i, q) in gone:
                i += 1
                continue
            m = f"{mat}_{level[i]}"
            on = not dash or (i % 3 == 0 and r.cls == "highway") or (r.cls == "road" and i % 2 == 0)
            if not on:
                m = f"tar_{level[i]}"
            j = i + 1
            while j < len(ss) - 1 and j - i < CHUNK and (j, q) not in gone and level[j] == level[i] and (not dash or not on and ((j % 3 != 0) if r.cls == "highway" else (j % 2 != 0))) and int(ss[j] // ZONE) == int(ss[i] // ZONE):
                j += 1
            t = ss[i : j + 1]
            left = np.array([a + (edge(s, -1) if q == 0 else 0) for s in t])
            right = np.array([b - (edge(s, 1) if q == len(lanes) - 1 else 0) for s in t])
            if r.cls == "ramp":
                left, right = np.maximum(a, [-r.half + edge(s, -1) for s in t]), np.minimum(b, [r.half - edge(s, 1) for s in t])
                left, right = np.minimum(left, b), np.maximum(right, a)
                if (right - left).max() < 0.05:
                    i = j
                    continue
            ribbon(k.of(zone(r, (t[0] + t[-1]) / 2)), m, r, t, left, right, line)
            i = j
    # The sides of the slab.
    for side in (-1, 1):
        cut = [i for i in range(len(ss)) if not r.open(ss[i], side)]
        run = []
        for i in range(len(ss)):
            here = i not in cut
            if here:
                run.append(ss[i])
            if run and (not here or i == len(ss) - 1 or len(run) > CHUNK):
                if len(run) > 1:
                    skirt(k.of(zone(r, run[0])), r, np.array(run), np.array([side * (r.half - edge(s, side)) for s in run]), side)
                run = [ss[i]] if here else []
    if r.cls == "highway":
        median(k, r, ss)
    for pit in pits:
        crater(k, r, *pit, ss)
    marks(k, r)


def ribbon(k, mat, r, ss, left, right, line=0.0, lift=0.0, tile=TILE):
    """A strip of the road between two edges. The texture has its line where `line` is."""
    n = len(ss)
    a, b = r.at(ss, left), r.at(ss, right)
    pts = np.vstack([a, b]) + (0, 0, lift)
    faces = [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)]
    uv = lambda v: (tile / 2 + ((left if v < n else right)[v % n] - line), ss[v % n])
    k.ghost().mesh(mat, pts, faces, [[uv(v) for v in f] for f in faces])


def skirt(k, r, ss, lat, side):
    n = len(ss)
    a = r.at(ss, lat)
    pts = np.vstack([a, a - (0, 0, SKIRT)])
    faces = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    if side > 0:
        faces = [f[::-1] for f in faces]
    k.ghost().mesh("tar_edge", pts, faces, [[(ss[v % n], 0 if v < n else -SKIRT) for v in f] for f in faces])


def median(k, r, ss):
    """Between both ways: a concrete barrier on its base, with what broke it."""
    rng = np.random.default_rng(seed(r.key, 3))
    for i in range(0, len(ss) - 1, 4):
        t = ss[i : i + 5]
        ribbon(k.of(zone(r, t[0])), "slab", r, t, np.full(len(t), -3.0), np.full(len(t), 3.0), 0, 0.0)
    crossing = [(a, b) for a, b, _ in r.mouths] + GAPS.get(r.key, [])
    s = r.start + 8
    while s + 20 < r.end - 6:
        if any(a - 4 < s + 20 and s < b + 4 for a, b in crossing):
            s += 5
            continue
        pit = any(abs(s + 10 - c) < q + 8 and abs(l) < q + 8 for c, l, q in CRATERS.get(r.key, ()))
        dice = rng.random()
        g = k.of(zone(r, s + 10))
        if pit or dice < 0.045:
            pass
        elif dice < 0.1:  # Pushed by a vehicle.
            x, y, z = r.at(s + 10, rng.uniform(-3, 3))
            jersey(g.to(x, y, z, r.yaw(s + 10) + rng.uniform(-38, 38)), 18, "jersey_old")
        else:
            length = 19.6
            pts = [r.at(s + q) for q in (0, length / 2, length)]
            ring = lambda c, q: [tuple(c + np.array([*(np.array([r.way(s + q)[1], -r.way(s + q)[0]]) * x), z])) for x, z in ((-1.5, 0), (-1.5, 0.5), (-0.5, 1.9), (-0.4, 4.2), (0.4, 4.2), (0.5, 1.9), (1.5, 0.5), (1.5, 0))]
            tube(g, "jersey" if dice < 0.6 else "jersey_old", [ring(c, q) for c, q in zip(pts, (0, length / 2, length))])
            a, b = pts[0], pts[-1]
            q = g.to(*r.at(s + 10), r.yaw(s + 10))
            q.collide(-0.9, -10, -0.4, 0.9, 10, 4.2)
        s += 20


# Where a highway can be crossed: where the militia opened it, for its convoys to turn.
GAPS = {"A1": [(980, 1030), (3000, 3060), (4300, 4350)], "A2a": [(760, 810), (1930, 1990)], "A2": [(620, 670)]}


def tube(g, mat, rings):
    """A solid along rings of points that go around it, all alike."""
    n = len(rings[0])
    pts = [p for q in rings for p in q]
    faces = []
    for i in range(len(rings) - 1):
        a, b = i * n, (i + 1) * n
        faces += [(a + j, a + (j + 1) % n, b + (j + 1) % n, b + j) for j in range(n)]
    faces += [tuple(range(n))[::-1], tuple(range(len(pts) - n, len(pts)))]
    p = np.array(pts)
    a, b, c = p[list(faces[0][:3])]
    if np.dot(np.cross(b - a, c - a), a - p[:n].mean(0)) < 0:
        faces = [f[::-1] for f in faces]
    g.ghost().mesh(mat, pts, faces)


def jersey(g, long, mat="jersey"):
    """One alone, along y."""
    outline = [(-1.5, 0), (1.5, 0), (1.5, 0.5), (0.5, 1.9), (0.4, 4.2), (-0.4, 4.2), (-0.5, 1.9), (-1.5, 0.5)]
    g.ghost().prism(mat, outline, "y", -long / 2, long / 2)
    g.collide(-0.9, -long / 2, 0, 0.9, long / 2, 4.2)


def crater(k, r, s, lat, rad, i0, i1, a, b, ss):
    """A hole that a shell made: the asphalt broken around it, and the earth under it. One can drive by its side."""
    rng = np.random.default_rng(int(s * 7 + rad * 13))
    g = k.of(zone(r, s)).ghost()
    border = [(ss[i], a) for i in range(i0, i1)] + [(ss[i1], a + (b - a) * t) for t in (0, 0.33, 0.66)] + [(ss[i], b) for i in range(i1, i0, -1)] + [(ss[i0], b + (a - b) * t) for t in (0, 0.33, 0.66)]
    border = [(p, q) for p, q in border]
    fine = []
    for (p, q), (u, v) in zip(border, border[1:] + border[:1]):
        m = max(1, round(math.hypot(u - p, v - q) / 5))
        fine += [(p + (u - p) * t / m, q + (v - q) * t / m) for t in range(m)]
    n = len(fine)
    low = lambda s, l: float(np.interp(s, ss, r.at(ss)[:, 2]))  # On the chord of the quads around it.
    rim, lip, deep, floor = [], [], [], []
    for p, q in fine:
        ang = math.atan2(q - lat, p - s)
        e = rad * rng.uniform(0.82, 1.12)
        far = math.hypot(p - s, q - lat)
        e = min(e, far * 0.9)
        rim.append((s + math.cos(ang) * e, lat + math.sin(ang) * e))
        deep.append((s + math.cos(ang) * e * 0.93, lat + math.sin(ang) * e * 0.93))
        floor.append((s + math.cos(ang) * e * 0.45, lat + math.sin(ang) * e * 0.45))
    put = lambda some, z, jitter=0.0: [tuple(r.at(p, q) * (1, 1, 0) + (0, 0, low(p, q) + z + rng.uniform(-jitter, jitter))) for p, q in some]
    outer, ring = put(fine, 0), put(rim, 0.0)
    ring = [(x, y, z + rng.uniform(-0.05, 0.5)) for x, y, z in ring]  # The blast lifted its edge.
    quads = lambda n: [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    turn = lambda f, pts: fix(f, pts)
    uv = lambda some: lambda f: [(some[v][1], some[v][0]) for v in f]
    pts = outer + ring
    f = turn(quads(n), pts)
    g.mesh(f"tar_{wear(r, s)}", pts, f, [uv(fine + rim)(q) for q in f])
    d = put(deep, -1.1, 0.25)
    pts = ring + d
    g.mesh("tar_edge", pts, turn(quads(n), pts))
    h = put(floor, -rad * 0.34, 0.4)
    pts = d + h + [tuple(r.at(s, lat) * (1, 1, 0) + (0, 0, low(s, lat) - rad * 0.42))]
    f = quads(n) + [(n + i, 2 * n, n + (i + 1) % n) for i in range(n)]
    burnt = r.key in ("A2a", "A2", "R1", "R16")
    g.mesh("crater_burnt" if burnt else "crater_earth", pts, turn(f, pts))
    for _ in range(int(rad * 1.6)):  # What it threw.
        ang, e = rng.uniform(0, 6.28), rad * rng.uniform(1.05, 1.9)
        p, q = s + math.cos(ang) * e, lat + math.sin(ang) * e
        if abs(q) < r.half - 1:
            x, y, z = r.at(p, q)
            shapes.chunk(g, rng, "tar_edge" if rng.random() < 0.6 else "rubble", x, y, z, rng.uniform(0.8, 2.4), flatness=0.5)
    soot(g, r, s, lat, rad * 1.5, seed=int(s))


def fix(faces, pts):
    """The faces that look down are turned."""
    p = np.array(pts)
    out = []
    for f in faces:
        a, b, c = p[list(f[:3])]
        out.append(f if np.cross(b - a, c - a)[2] >= 0 else f[::-1])
    return out


def decal(g, mat, r, s, lat, outline, lift):
    """A flat patch: outline as (along, across) around a point. It follows the road."""
    c = r.at(s, lat)
    pts = [tuple(c + (0, 0, lift))] + [tuple(r.at(s + p, lat + q) + (0, 0, lift)) for p, q in outline]
    n = len(outline)
    f = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]
    g.ghost().mesh(mat, pts, fix(f, pts))


def ragged(rng, a, b, n=12, rough=0.25):
    return [(math.cos(t) * a * (1 + rng.uniform(-rough, rough)), math.sin(t) * b * (1 + rng.uniform(-rough, rough))) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def soot(g, r, s, lat, rad, seed=0):
    rng = np.random.default_rng(seed)
    decal(g, "soot", r, s, lat, ragged(rng, rad, min(rad, r.half - abs(lat) - 0.5) if r.half - abs(lat) > 3 else 3, 16, 0.3), 0.05)


def crack(g, r, rng, s, lat, long, ang, wide=0.35):
    """It goes on with turns, and gets thinner."""
    p, q = s, lat
    left, right = [], []
    steps = max(3, int(long / 3.2))
    for i in range(steps + 1):
        w = wide * (1 - (i / steps) ** 2) * rng.uniform(0.6, 1.2) + 0.03
        left.append((p - math.sin(ang) * w, q + math.cos(ang) * w))
        right.append((p + math.sin(ang) * w, q - math.cos(ang) * w))
        ang += rng.uniform(-0.55, 0.55)
        p, q = p + math.cos(ang) * 3.2, q + math.sin(ang) * 3.2
        if abs(q) > r.half - 1.2 or not r.start + 2 < p < r.end - 2:
            break
    n = len(left)
    if n < 3:
        return
    pts = [tuple(r.at(a, b) + (0, 0, 0.045)) for a, b in left + right]
    f = [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)]
    g.ghost().mesh("road_crack", pts, fix(f, pts))


COVER = {  # land: what it leaves on the asphalt, how much of it
    "Desert": (("sand_dune", 1.0),), "Canyon": (("sand_red", 0.9),), "Savanna": (("sand_dune", 0.35), ("leaves_dry", 0.35)), "Snow": (("snow", 1.5), ("snow", 1.2), ("snow_dirty", 0.6)),
    "Forest": (("leaves_dry", 0.8), ("moss", 0.35)), "Jungle": (("leaves_wet", 0.8), ("moss", 0.8), ("mud", 0.4)), "Meadow": (("leaves_dry", 0.35),), "Plains": (("leaves_dry", 0.25), ("mud", 0.2)),
    "Toxic": (("ash_drift", 0.5), ("mud", 0.3)), "Burnt": (("ash_drift", 1.3),), "Swamp": (("mud", 1.1), ("moss", 0.5)),
}


def drift(k, r, s, lat, long, wide, high, mat, rng, z=None):
    """A mound that the wind, or the water, has left: its edge goes under the ground."""
    n, rings = 18, 3
    pts = [tuple(r.at(s, lat) + (0, 0, high))]
    turn = rng.uniform(0, 6.28, 3)
    shape = [1 + 0.2 * math.sin(2 * v + turn[0]) + 0.14 * math.sin(3 * v + turn[1]) + 0.1 * math.sin(7 * v + turn[2]) + rng.uniform(-0.07, 0.07) for v in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    for j in range(1, rings + 1):
        t = j / rings
        for i in range(n):
            a = 2 * math.pi * i / n
            p, q = s + math.cos(a) * long * t * shape[i], lat + math.sin(a) * wide * t * shape[i]
            h = high * (1 - t * t) ** 1.3 * rng.uniform(0.85, 1.1) if j < rings else -0.12
            if abs(q) > r.half:
                h -= min(0.55, (abs(q) - r.half) * 0.4)
            pts.append(tuple(r.at(p, q) + (0, 0, h)))
    f = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]
    for j in range(rings - 1):
        a, b = 1 + j * n, 1 + (j + 1) * n
        f += [(a + i, b + i, b + (i + 1) % n, a + (i + 1) % n) for i in range(n)]
    k.of(zone(r, s)).ghost().mesh(mat, pts, fix(f, pts))


def marks(k, r):
    """Patches, cracks, oil, and what the land has brought."""
    rng = np.random.default_rng(seed(r.key, 11))
    old = AGE.get(r.key, 0.6)
    free = lambda s: not (r.on("tunnel", s))
    s = r.start + 15
    while s < r.end - 15:
        g = k.of(zone(r, s))
        lat = rng.uniform(-r.half + 4, r.half - 4)
        dice = rng.random()
        hole = any(abs(s - c) < q * 2.4 for c, _, q in CRATERS.get(r.key, ()))
        if abs(lat) < 5 and r.cls == "highway":
            lat = 9.0
        if hole:
            pass
        elif dice < 0.18:
            a, b = rng.uniform(4, 14), rng.uniform(2.5, 5)
            decal(g, "patch_new" if rng.random() < 0.6 else "patch_old", r, s, lat, [(-a, -b), (a, -b), (a, b), (-a, b)], 0.03)
        elif dice < 0.26:
            decal(g, "road_crack", r, s, lat, ragged(rng, rng.uniform(1.4, 3.2), rng.uniform(1.0, 2.2), 9), 0.04)
        else:
            crack(g, r, rng, s, lat, rng.uniform(10, 38) * (0.6 + old), rng.choice([0, math.pi / 2, 0.6, -0.9]) + rng.uniform(-0.4, 0.4), rng.uniform(0.15, 0.4))
        s += rng.uniform(9, 26) / (0.5 + old)
    s = r.start + 20
    while s < r.end - 20:
        x, y, _ = r.at(s)
        some = COVER[nets.biome(x, y)]
        mat, much = some[rng.integers(len(some))]
        if rng.random() < min(0.92, much * 0.8) and free(s) and not (r.on("bridge", s) and mat not in ("snow", "snow_dirty", "leaves_wet")):
            side = rng.choice([-1, 1])
            wide = rng.uniform(4, 11) * (0.6 + 0.5 * much)
            edge = r.half - rng.uniform(-1, wide * 0.45)
            if r.on("bridge", s):
                edge, wide = r.half - wide * 0.55 - 2, wide * 0.5
            if r.open(s, side, 30):
                high = rng.uniform(0.35, 0.9) * (1.6 if mat[:4] in ("sand", "snow") else 0.7 if mat[:4] in ("ash_",) else 0.42)
                drift(k, r, s, side * edge, rng.uniform(9, 26) * (0.7 + 0.4 * much), wide, high, mat, rng)
        if mat[:4] in ("snow", "sand") and rng.random() < 0.18 * much and free(s) and not r.on("bridge", s):  # A tongue that goes across: low, one drives over it.
            drift(k, r, s, rng.uniform(-0.3, 0.3) * r.half, rng.uniform(10, 20), r.half * 1.15, 0.5, mat, rng)
        s += rng.uniform(14, 34)


# ------------------------------------------------------------------------------- Tracks


def track(k, r):
    """Of earth, with the ruts of the wheels and grass between them."""
    ss = cells(r)
    ss = np.linspace(r.start, r.end, max(2, round((r.end - r.start) / 8)) + 1)
    lat = np.array([-9.5, -7, -5.4, -3.4, -1.8, 0, 1.8, 3.4, 5.4, 7, 9.5])
    deep = np.array([-0.5, 0.0, 0.0, -0.42, -0.05, 0.12, -0.05, -0.42, 0.0, 0.0, -0.5])
    side = noise(seed(r.key, 5))
    rng = np.random.default_rng(seed(r.key, 6))
    for i in range(0, len(ss) - 1, 12):
        t = ss[i : i + 13]
        x, y, _ = r.at(t.mean())
        b = nets.biome(x, y)
        mat = {"Desert": "track_sand", "Canyon": "track_red", "Savanna": "track_sand", "Swamp": "track_mud", "Jungle": "track_mud"}.get(b, "track_earth")
        pts, uv = [], []
        for s in t:
            w = 1 + side(s, 40) * 0.12 if r.start + 20 < s < r.end - 20 else 1.0
            for l, d in zip(lat, deep):
                l = l * w + side(s, 33) * 0.6
                p = r.at(s, l)
                f = min(1, (s - r.start) / 16, (r.end - s) / 16)
                pts.append((p[0], p[1], p[2] + d * f * (1 + side(s * 1.7 + l * 40, 19) * 0.5)))
                uv.append((l, s))
        n = len(lat)
        faces = [(j * n + q, j * n + q + 1, (j + 1) * n + q + 1, (j + 1) * n + q) for j in range(len(t) - 1) for q in range(n - 1)]
        faces = fix(faces, pts)
        k.of(zone(r, t.mean())).ghost().mesh(mat, pts, faces, [[uv[v] for v in f] for f in faces])
    s = r.start + 12
    while s < r.end - 12:  # Stones and puddles of dry mud.
        x, y, _ = r.at(s)
        b = nets.biome(x, y)
        g = k.of(zone(r, s))
        if rng.random() < 0.6:
            q = rng.choice([-1, 1]) * rng.uniform(7.5, 11)
            x, y, z = r.at(s, q)
            shapes.chunk(g.ghost(), rng, "rock_red" if b == "Canyon" else "snow" if b == "Snow" else "rock", x, y, z - 0.3, rng.uniform(0.8, 2.6), flatness=0.8)
        some = COVER[b]
        mat, much = some[rng.integers(len(some))]
        if rng.random() < much * 0.6:
            drift(k, r, s, rng.choice([-1, 1]) * rng.uniform(6, 10), rng.uniform(6, 16), rng.uniform(3, 6), rng.uniform(0.25, 0.7), mat, rng)
        s += rng.uniform(9, 24)


# ------------------------------------------------------------------------------- Where they meet


def mouth(k, r, e, row0, far, corner, mat, seam=None):
    """From the slab of a road to the edge of another one, with round corners. row0(u, wide): the points of that edge; far: s on r of that edge."""
    n = 9
    us = np.linspace(-1, 1, 13)
    rows = []
    d0 = 1 if e == 0 else -1
    for i in range(n + 1):
        d = corner * i / n
        w = r.half + corner - math.sqrt(max(0.0, corner**2 - (corner - d) ** 2))
        a = r.at(far + d0 * d, us * w)
        if i == 0:
            first = row0(us * d0, w)
            move = first - a
        t = 1 - i / n
        rows.append(a + move * (t if i else 1) if i < n else a)
    pts = np.vstack(rows)
    m = len(us)
    faces = [(j * m + q, j * m + q + 1, (j + 1) * m + q + 1, (j + 1) * m + q) for j in range(n) for q in range(m - 1)]
    faces = fix(faces, pts)
    g = k.of(zone(r, far)).ghost()
    g.mesh(mat, pts, faces, [[(pts[v][0], pts[v][1]) for v in f] for f in faces])
    for q in (0, m - 1):  # Its sides
        line = [pts[j * m + q] for j in range(n + 1)]
        low = [p - np.array([0, 0, SKIRT]) for p in line]
        f = [(j, j + 1, n + 2 + j, n + 1 + j) for j in range(n)]
        g.mesh("tar_edge", line + low, f)
        g.mesh("tar_edge", line + low, [v[::-1] for v in f])
    return pts


def joints(k):
    for r, e, main, s, side, corner in net().joins:
        d0 = 1 if e == 0 else -1
        far = main.half if e == 0 else r.long - main.half
        end = r.at(far)
        # Whether its right is where the main one goes on.
        a, b = r.at(far, 5)[:2] - r.at(far, -5)[:2], np.array(main.way(s))
        way = 1 if a @ b > 0 else -1
        s0, _ = main.near(end[0], end[1])

        def row0(us, w):
            return main.at(s0 + way * us * d0 * w, np.full(len(us), side * main.half))

        mat = "track_earth" if r.cls == "track" else f"tar_{wear(main, s)}"
        mouth(k, r, e, row0, far, corner, mat)
        if r.cls == "road":  # Where one stops, at its lane.
            q = far + d0 * (corner + 4)
            lane = (1, 14) if e == 1 else (-14, -1)
            decal(k.of(zone(r, q)), "line_white", r, q, sum(lane) / 2, [(-1, -6.4), (1, -6.4), (1, 6.4), (-1, 6.4)], 0.05)


def rotaries(k):
    for name, q in net().rotaries.items():
        ring(k, name, q)


def ring(k, name, q):
    (cx, cy), rad, z = q["at"], q["r"], q["z"]
    z0 = z
    g = k.of(name).ghost()
    n = int(2 * math.pi * rad / 11)
    n -= n % 3
    ang = [2 * math.pi * i / n for i in range(n + 1)]
    at = lambda a, lat: (cx + math.cos(a) * (rad + lat), cy + math.sin(a) * (rad + lat), z0)
    old = noise(seed(name))
    for a, b, mat, line, dash in ((-22, -8, "yellow", -20, False), (-8, 8, "white", 0, True), (8, 22, "white", 20, False)):
        i = 0
        while i < n:
            lv = 1 if old(i, 9) < -0.4 else 3 if old(i, 9) > 0.45 else 2
            on = not dash or i % 3 == 0
            j = i + 1
            while j < n and j - i < 8 and not dash:
                j += 1
            t = ang[i : j + 1]
            pts = [at(v, a) for v in t] + [at(v, b) for v in t]
            m = len(t)
            faces = fix([(p, m + p, m + p + 1, p + 1) for p in range(m - 1)], pts)
            uv = lambda v: (TILE / 2 + (a if v < m else b) - line, t[v % m] * rad)
            g.mesh(f"{mat if on else 'tar'}_{lv}", pts, faces, [[uv(v) for v in f] for f in faces])
            i = j
    free = lambda a: not any(abs((a - v + math.pi) % (2 * math.pi) - math.pi) < (r.half + c) / (rad + RING) for r, e, v, c in q["arms"])
    for lat, side in ((-22, -1), (22, 1)):
        for i in range(n):
            if side > 0 and not (free(ang[i]) and free(ang[i + 1])):
                continue
            p = [at(ang[i], lat), at(ang[i + 1], lat)]
            pts = p + [(x, y, v - SKIRT) for x, y, v in p]
            f = (0, 1, 3, 2) if side < 0 else (1, 0, 2, 3)
            g.mesh("tar_edge", pts, [f])
            if side > 0 or side < 0:  # The kerb
                e = lat + (1.2 if side > 0 else -1.2)
                a0, a1 = ang[i], ang[i + 1]
                lo = [at(a0, min(lat, e)), at(a0, max(lat, e)), at(a1, max(lat, e)), at(a1, min(lat, e))]
                g.mesh("kerb", [(x, y, v - 2) for x, y, v in lo] + [(x, y, v + 0.75) for x, y, v in lo], kit.BOX)
    for r, e, a, corner in q["arms"]:
        far = RING if e == 0 else r.long - RING
        end = r.at(far)
        a0 = math.atan2(end[1] - cy, end[0] - cx)
        d0 = 1 if e == 0 else -1
        right = r.at(far, 5)[:2] - r.at(far, -5)[:2]
        way = 1 if right @ (-math.sin(a0), math.cos(a0)) > 0 else -1

        def row0(us, w):
            return np.array([at(a0 + way * u * d0 * w / (rad + RING), RING) for u in us])

        mouth(k, r, e, row0, far, corner, "tar_2")
    rng = np.random.default_rng(seed(name, 2))
    for _ in range(int(rad / 3)):
        a, l = rng.uniform(0, 6.28), rng.uniform(-18, 18)
        x, y, _ = at(a, l)
        shapes.disc(g, "road_crack" if rng.random() < 0.6 else "patch_new", x, y, rng.uniform(1, 3.4), z0 + 0.04, int(rng.integers(999)), 0.5, 9)


def build(k, only=None):
    for r in net().roads.values():
        if only is None or r.key in only:
            surface(k, r)
    joints(k)
    rotaries(k)
