"""The inside of the mine: galleries, rooms, the ramp and the shaft between its two levels, all in one skin of rock."""

import math

import numpy as np

import base  # noqa: F401
import plan
from field import Rock, Way, blend, box_uv, cells, noise, simplify, skin, smooth

STEP = 1.5
NAMES = ["mine_rock", "mine_dark", "mine_deep", "mine_wet", "mine_floor", "mine_gravel", "mine_roof", "mine_salt", "mine_abyss", "mine_floor_deep", "mine_floor_salt"]
WAYS = {name: Way(points) for name, (points, _, _) in plan.WAYS.items()}
START = plan.PORTAL[0] - 9.0  # The skin of the pit goes up to here (see portal.py).


def crag(x, y, z):
    lean = z + noise(61, 60, x, y) * 6
    layer = np.floor(lean / 3.4)
    block = cells(62, np.floor(x / 5.2 + cells(63, layer) * 2), np.floor(y / 5.2 + cells(64, layer) * 2), layer)
    return block * 0.8 + noise(65, (13, 13, 10), x, y, z) * 1.9 + noise(66, 5.5, x, y, z) * 0.8


def floor_at(name, s):
    return WAYS[name].at(s)[0]


def air(xs, ys, zs):
    """More than zero where one can be."""
    x, y = np.meshgrid(xs, ys, indexing="ij")
    z = zs[None, None, :]
    rough = crag(x[:, :, None], y[:, :, None], z).astype(np.float32)
    ground = (noise(67, 9, x, y) * 0.32 + noise(68, 3.4, x, y) * 0.12).astype(np.float32)
    dips = {}
    lake, radii, level = plan.LAKE
    dips["Catedral"] = smooth(1.15, 0.5, np.hypot((x - lake[0]) / radii[0], (y - lake[1]) / radii[1]) + noise(69, 14, x, y) * 0.2 + noise(70, 6, x, y) * 0.08) * 7.5
    for room, (side, off, deep, high, down) in plan.SHORES.items():
        inland = (y - plan.ROOMS[room][0][1]) * side - off + noise(69, 24, x, y) * 9 + noise(70, 11, x, y) * 5 + noise(73, 5, x, y) * 2
        dips[room] = smooth(high, down, inland) * deep
    for room, dip in dips.items():  # A slope that is all even would cut the water in a straight line.
        dips[room] = dip + smooth(0.2, 2.0, dip) * smooth(9, 4.5, dip) * (noise(74, 7.5, x, y) * 1.3 + noise(75, 3.6, x, y) * 0.6)
    out = np.full((len(xs), len(ys), len(zs)), -30.0, np.float32)

    def add(body, low, where, soft=5.0):
        """body: how far inside of walls and roof; low: the floor there."""
        i0, i1, j0, j1, k0, k1 = where
        b = np.minimum(body + rough[i0:i1, j0:j1, k0:k1], (z[:, :, k0:k1] - low))
        out[i0:i1, j0:j1, k0:k1] = -blend(-out[i0:i1, j0:j1, k0:k1], -b, 2.5)

    def window(x0, x1, y0, y1, z0, z1):
        a = [int(np.clip(np.searchsorted(v, q), 0, len(v))) for v, q in ((xs, x0), (xs, x1), (ys, y0), (ys, y1), (zs, z0), (zs, z1))]
        return a

    for name, (_, half, high) in plan.WAYS.items():
        w = WAYS[name]
        p = w.p
        e = half + 9
        i = window(p[:, 0].min() - e, p[:, 0].max() + e, p[:, 1].min() - e, p[:, 1].max() + e, p[:, 2].min() - 6, p[:, 2].max() + high + 8)
        q = slice(i[0], i[1]), slice(i[2], i[3])
        side, along, low = w.beside(x[q], y[q])
        wide = half + noise(80, 22, x[q], y[q]) * 0.8
        v = z[:, :, i[4] : i[5]] - low[:, :, None]
        lat = np.abs(side)[:, :, None]
        spring = high - half * 0.8  # Where the vault starts.
        body = np.where(v < spring, wide[:, :, None] - lat, wide[:, :, None] - np.hypot(lat, (v - spring) * wide[:, :, None] / (half * 0.8)))
        add(body, (low + ground[q])[:, :, None], i)
    for name, (middle, radii, high) in plan.ROOMS.items():
        e = 9
        i = window(middle[0] - radii[0] - e, middle[0] + radii[0] + e, middle[1] - radii[1] - e, middle[1] + radii[1] + e, middle[2] - 24, middle[2] + high + 8)
        q = slice(i[0], i[1]), slice(i[2], i[3])
        u, v = (x[q] - middle[0]) / radii[0], (y[q] - middle[1]) / radii[1]
        flat = np.sqrt(np.sqrt(u**4 + v**4) * 0.5 + np.hypot(u, v) ** 2 * 0.5)[:, :, None]  # Between round and square.
        up = np.maximum(z[:, :, i[4] : i[5]] - middle[2], 0) / high
        lump = noise(81, 20, x[q], y[q])[:, :, None] * 2.2
        body = (1 - (flat**2.4 + up**2.6) ** (1 / 2.4)) * min(*radii, high) + lump
        for dx, dy, r in plan.PILLARS.get(name, ()):
            off = np.hypot(x[q] - middle[0] - dx, y[q] - middle[1] - dy)[:, :, None]
            body = np.minimum(body, off - r - (np.abs(up - 0.4) * 1.6) ** 3 * 3)
        low = middle[2] + ground[q]
        if name in dips:
            low = low - dips[name][q]
        add(body, low[:, :, None], i)
    # The shaft, straight and cut by hand.
    cx, cy, half = plan.SHAFT
    lat = np.maximum(np.abs(x - cx), np.abs(y - cy))[:, :, None]
    b = np.minimum(np.minimum(half + rough * 0.35 - lat, z - plan.L2 - ground[:, :, None]), plan.L1 + 27 - z)
    out = -np.minimum(-out, -b.astype(np.float32))
    for (ex, ey, half), foot, head in ((plan.LADDER, plan.L2, plan.L1), (plan.ESCAPE, plan.L3, plan.L2)):
        lat = np.maximum(np.abs(x - ex), np.abs(y - ey))[:, :, None]
        b = np.minimum(np.minimum(half + rough * 0.3 - lat, z - foot - ground[:, :, None]), head + 4 - z)
        out = -np.minimum(-out, -b.astype(np.float32))
    # A pit between the rails and the cage would be a trap: the floor of the upper station has only the hole of the shaft.
    return out


def kinds(points, tris):
    p = points[tris].mean(1)
    n = np.cross(points[tris[:, 1]] - points[tris[:, 0]], points[tris[:, 2]] - points[tris[:, 0]])
    up = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-9)
    x, y, z = p.T
    lean = z + noise(61, 60, x, y) * 6
    out = np.where(cells(82, np.floor(lean / 6.8)) > 0.1, 1, 0)
    out = np.where(z < -100 + noise(83, 30, x, y) * 8, np.where(cells(84, np.floor(lean / 6.8)) > 0.45, 1, 2), out)
    out = np.where(z < -168 + noise(86, 30, x, y) * 6, np.where(cells(87, np.floor(lean / 6.8)) > 0.35, 8, 2), out)
    m, r, _ = plan.ROOMS["Sal"]
    out = np.where((np.hypot((x - m[0]) / r[0], (y - m[1]) / r[1]) < 1.35) & (z > plan.L1 - 6), 7, out)
    for lake, radii, level in (plan.LAKE, *((plan.ROOMS[n][0], plan.ROOMS[n][1], plan.WATER) for n in plan.SHORES)):
        out = np.where((z > level - 18) & (z < level + 2.4 + noise(85, 8, x, y)) & (np.hypot((x - lake[0]) / radii[0], (y - lake[1]) / radii[1]) < 1.5), 3, out)
    beach = np.zeros(len(z), bool)
    for n in plan.SHORES:
        c, q, _ = plan.ROOMS[n]
        beach |= (np.hypot((x - c[0]) / q[0], (y - c[1]) / q[1]) < 1.12) & (z < plan.L3 + 2)
    out = np.where((up < -0.72) & (out != 7), 6, out)
    out = np.where((up > 0.55) & ~((out == 7) & (z > plan.L1 + 1.6)), 4, out)
    # A stone of the wall alone in the floor, or the other way, takes what is around it.
    edges = np.sort(np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), axis=1)
    _, key = np.unique(edges[:, 0].astype(np.int64) * len(points) + edges[:, 1], return_inverse=True)
    n = len(tris)
    owner = np.tile(np.arange(n), 3)
    for _ in range(4):
        ground = np.bincount(key, weights=out[owner] == 4)  # How many of both sides of each edge are floor
        around = sum((ground[key[i * n : (i + 1) * n]] - (out == 4)) for i in range(3))
        out = np.where((out != 4) & (around >= 2) & (up > -0.2), 4, out)
        out = np.where((out == 4) & (around <= 0), 0, out)
    salt = (np.hypot((x - m[0]) / r[0], (y - m[1]) / r[1]) < 1.04) & (z > plan.L1 - 6)
    return np.where(out == 4, np.where(beach | (z < plan.WATER - 6), 5, np.where(z < -170, 9, np.where(salt, 10, 4))), out)


def build(k):
    xs = np.arange(-696, 138, STEP, dtype=np.float32)
    ys = np.arange(-242, 312, STEP, dtype=np.float32)
    zs = np.arange(-247.5, -44, STEP, dtype=np.float32)
    f = -air(xs, ys, zs)
    points, quads = skin(f, (xs[0], ys[0], zs[0]), STEP)
    middle = points[quads].mean(1)
    quads = quads[(middle[:, 0] < START) | (middle[:, 2] < -100) | (middle[:, 1] > 100)]  # Out of its mouth, only what is under the pit and behind it.
    used, quads = np.unique(quads, return_inverse=True)
    points = points[used]
    shore = np.zeros(len(points), bool)  # Where water ends over the floor, that no big triangle cuts it straight.
    for lake, radii, level in (plan.LAKE, *((plan.ROOMS[n][0], plan.ROOMS[n][1], plan.WATER) for n in plan.SHORES)):
        shore |= (np.abs(points[:, 2] - level) < 2.4) & (np.hypot((points[:, 0] - lake[0]) / radii[0], (points[:, 1] - lake[1]) / radii[1]) < 1.6)
    points, tris = simplify(points, quads.reshape(-1, 4), 0.5, True, shore)
    k.store.mine = (f, (xs, ys, zs))
    Rock("Mina", points, tris, kinds(points, tris), NAMES, box_uv, tile=90, crisp=0.5)
    print("mine", len(tris))


def show(k):
    """Some lamps, to look at the rock alone."""
    for name, w in WAYS.items():
        for s in np.arange(10, w.long, 42):
            p = w.at(s)[0]
            k.light(p[0], p[1], p[2] + 9, (1, 0.78, 0.5), 1.0, 34)
    for name, (m, r, h) in plan.ROOMS.items():
        for dx in (-0.5, 0.5):
            k.light(m[0] + dx * r[0], m[1], m[2] + h * 0.6, (1, 0.8, 0.55), 1.2, 44)
