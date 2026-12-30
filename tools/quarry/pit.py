"""The pit: five steps of red rock that machines cut, their rubble, and the haul road that goes down around them."""

import math

import numpy as np

import base  # noqa: F401
import plan
from field import Rock, box_uv, cells, noise, simplify, skin, smooth

STEP = 1.6
NAMES = ["wall_red", "wall_deep", "wall_gold", "wall_pale", "scree", "dirt", "haul", "dirt_dark", "desert", "mud"]
SUMP = plan.SUMP


def feet(angle, x, y):
    """How far from the middle the foot of each face is, from the upper one."""
    portal = math.atan2(plan.PORTAL[1], plan.PORTAL[0])
    away = np.abs((angle - portal + math.pi) % (2 * math.pi) - math.pi)
    # The way that the mouth of the mine needs: a wider bottom, and a wall twice as high over it.
    floor = plan.FLOOR + 10 * smooth(1.1, 0.2, away) + noise(3, 34, x, y) * 4
    berm = (plan.RIM - plan.SLOPE * plan.STEPS - floor) / (plan.STEPS - 1)
    out = []
    for i in range(plan.STEPS):
        k = plan.STEPS - 1 - i
        r = floor + (berm + plan.SLOPE) * k
        if k:
            r = r + noise(20 + i, 62, x, y) * 9 + noise(30 + i, 21, x, y) * 2.4
        out.append(r)
    high = smooth(0.62, 0.34, away)
    out[3] = out[3] * (1 - high) + (out[4] + 8) * high
    return out


def crag(x, y, z, angle, r):
    """How much the rock comes out of its face: layers, blocks between cracks, and bigger lumps."""
    lean = z + noise(41, 80, x, y) * 5
    along = angle * 150 + noise(42, 24, x, y) * 5
    layer = np.floor(lean / 3.1 + noise(43, 9, x, y) * 0.25)
    tone = cells(44, layer)
    block = cells(45, np.floor(along / 8.5 + cells(46, layer) * 3), np.floor(lean / 6.2))
    small = cells(47, np.floor(along / 4.1 + tone * 2), layer)
    return tone * 0.9 + block * 2.1 + small * 0.9 + noise(48, (19, 19, 13), x, y, z) * 3.0 + noise(49, 5, x, y, z) * 0.5


def land(x, y):
    """The ground around the pit, that is almost flat."""
    r = np.hypot(x, y)
    return (noise(5, 26, x, y) * 0.7 + noise(6, 9, x, y) * 0.25) * smooth(plan.EDGE, plan.EDGE - 30, r) * smooth(16, 26, np.abs(y) + (x < 200) * 99)


def field(xs, ys, zs):
    x, y = np.meshgrid(xs, ys, indexing="ij")
    r, angle = np.hypot(x, y), np.arctan2(y, x)
    toes = feet(angle, x, y)
    side, along, high = plan.HAUL.beside(x, y)
    ground = land(x, y)
    rough = (noise(7, 15, x, y) * 0.5 + noise(8, 5, x, y) * 0.2).astype(np.float32)
    heap = np.clip(noise(9, 19, x, y) * 1.2 + 0.35, 0, 1) * 5.5  # Rubble at the foot of the faces.
    puddle = smooth(plan.FLOOR, 0, np.hypot(x - SUMP[0], y - SUMP[1]) * plan.FLOOR / SUMP[2]) * 2.6
    x3, y3, z3 = x[:, :, None], y[:, :, None], zs[None, None, :]
    out = crag(x3, y3, z3, angle[:, :, None], r[:, :, None]).astype(np.float32)
    portal = smooth(24, 14, np.hypot(y - plan.PORTAL[1], (x - plan.PORTAL[0]) * 0.6))[:, :, None] * smooth(-50, -62, z3)
    out = out * (1 - 0.75 * portal)
    air = z3 - ground[:, :, None]
    for i, toe in enumerate(toes):
        foot = -plan.RISE * (i + 1)
        inside = (toe - r)[:, :, None] + (z3 - foot) * plan.SLOPE / plan.RISE
        clear = smooth(20, 34, np.abs(side)) * smooth(18, 30, np.hypot(x - plan.PORTAL[0], y - plan.PORTAL[1]))
        talus = np.maximum(0, heap * clear - np.maximum(toe - r, 0) * 0.62) + rough
        if i == plan.STEPS - 1:
            talus = talus - puddle
        level = z3 - foot - talus[:, :, None]
        air = np.maximum(air, np.minimum(inside - out, level))
    solid = -air
    # The road: what it needs under it, and what it cuts. It has a bank of earth at the side of the drop.
    dz = z3 - (high + rough * 0.4)[:, :, None]
    lat = np.abs(side)[:, :, None]
    solid = np.maximum(solid, np.minimum(-dz, plan.HALF + 1.5 - dz * 1.15 - lat + out * 0.4))
    solid = np.minimum(solid, -np.minimum(dz, plan.HALF + dz * 0.32 - lat - out * 0.5))
    near = np.min([np.abs(high + plan.RISE * (i + 1)) for i in range(plan.STEPS)], axis=0)
    bank = smooth(1.8, 3.4, near) * smooth(-2.5, -5, high) * smooth(-0.35, 0.0, noise(10, 26, x, y) + 0.25)
    ridge = 2.9 * bank * np.clip(1.25 - np.abs(side + plan.HALF - 1.6) / 2.6, 0, 1)
    solid = np.maximum(solid, np.where((bank > 0.05)[:, :, None], np.minimum(np.minimum(ridge[:, :, None] - dz, 6 + dz), (3.2 - np.abs(side + plan.HALF - 1.6))[:, :, None]), -9))
    # The mouth of the mine. Its frame (portal.py) hides where this skin and that of the galleries meet.
    u, v = y3 - plan.PORTAL[1], z3 - plan.L1
    mouth = np.minimum(np.minimum(9.4 - np.abs(u), 15.6 - v), np.minimum(v, plan.PORTAL[0] + 14 - x3))
    solid = np.minimum(solid, -np.where(v < 0.01, -1, mouth))
    return solid.astype(np.float32)


def kinds(points, tris):
    p = points[tris].mean(1)
    n = np.cross(points[tris[:, 1]] - points[tris[:, 0]], points[tris[:, 2]] - points[tris[:, 0]])
    up = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-9)
    x, y, z = p.T
    side, along, high = plan.HAUL.beside(x, y)
    lean = z + noise(41, 80, x, y) * 5
    band = cells(51, np.floor(lean / 5.3))
    out = np.where(band > 0.62, 2, np.where(band < -0.45, 1, 0))
    out = np.where(np.abs(lean + 27) < 2.1, 3, out)  # Two layers go around the whole pit.
    out = np.where(np.abs(lean + 58) < 1.5, 3, out)
    out = np.where(up > 0.6, 4, out)
    out = np.where(up > 0.86, 5, out)
    flat = up > 0.8
    out = np.where(flat & (z < -plan.DEEP + 2.2), 7, out)
    out = np.where(flat & (np.abs(side) < plan.HALF - 1.5 + noise(52, 7, x, y)) & (np.abs(z - high) < 1.6), 6, out)
    out = np.where((up > 0.55) & (z > -2.2) & (np.abs(side) > plan.HALF), 8, out)
    out = np.where((np.hypot(x - SUMP[0], y - SUMP[1]) < SUMP[2] * 0.9 + noise(53, 6, x, y) * 3) & (z < -plan.DEEP + 1), 9, out)
    return out


def uv(p, n):
    """Walls are unrolled around the middle, for the layers of the stone to go on; the rest is seen from above."""
    out = p[:, :, :2].copy()
    wall = np.abs(n[:, 2]) < 0.62
    q = p[wall]
    a = np.arctan2(q[:, :, 1], q[:, :, 0])
    a = np.where(a - a[:, :1] > math.pi, a - 2 * math.pi, np.where(a - a[:, :1] < -math.pi, a + 2 * math.pi, a))
    ring = np.round(np.hypot(q[:, :, 0], q[:, :, 1]).mean(1) / 40) * 40
    out[wall] = np.stack([a * ring[:, None], q[:, :, 2]], 2)
    return out


def surface():
    e = plan.EDGE + 4
    xs = np.arange(-e, e + STEP, STEP, dtype=np.float32)
    zs = np.arange(-plan.DEEP - 7, 9, STEP, dtype=np.float32)
    f = field(xs, xs, zs)
    points, quads = skin(f, (xs[0], xs[0], zs[0]), STEP)
    middle = points[quads].mean(1)
    keep = (np.hypot(middle[:, 0], middle[:, 1]) < plan.EDGE) & (middle[:, 2] > zs[0] + 1) & ~((middle[:, 0] < plan.PORTAL[0] - 9) & (np.abs(middle[:, 1] - plan.PORTAL[1]) < 12) & (middle[:, 2] < -60))
    quads = quads[keep]
    used, quads = np.unique(quads, return_inverse=True)
    return points[used], quads.reshape(-1, 4), f, (xs, xs, zs)


def build(k):
    points, quads, f, axes = surface()
    points, tris = simplify(points, quads, 0.5, True)
    k.store.pit = (f, axes)
    Rock("Foso", points, tris, kinds(points, tris), NAMES, uv, tile=130, crisp=0.55)
    print("pit", len(tris))
