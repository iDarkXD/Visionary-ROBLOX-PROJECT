"""Loose stones, crystals and lumps: what the minerals and the rubble are made of."""

import math

import bmesh
import numpy as np

import kit


def turned(rng):
    """Any turn at all."""
    q = rng.normal(size=4)
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def frame(axis, spin=0.0):
    """Three directions, the third one along the axis."""
    axis = np.array(axis, float)
    axis /= np.linalg.norm(axis)
    u = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    c, s = math.cos(spin), math.sin(spin)
    return np.stack([u * c + v * s, v * c - u * s, axis], 1)


def hull(points):
    b = bmesh.new()
    for p in points:
        b.verts.new(p)
    out = bmesh.ops.convex_hull(b, input=list(b.verts))
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
    bmesh.ops.dissolve_limit(b, angle_limit=math.radians(9), verts=list(b.verts), edges=list(b.edges))
    b.normal_update()
    b.verts.index_update()
    p = np.array([v.co[:] for v in b.verts])
    f = [tuple(v.index for v in face.verts) for face in b.faces]
    b.free()
    middle = p.mean(0)
    good = []
    for face in f:
        q = p[list(face)]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        good.append(face if n @ (q.mean(0) - middle) > 0 else face[::-1])
    return p, good


def chip(rng, size, many=13, square=0.55):
    """A broken piece of stone, with flat faces. square: 0 like a ball, 1 like a box."""
    p = rng.normal(size=(many, 3))
    p /= np.linalg.norm(p, axis=1)[:, None]
    q = p / np.abs(p).max(1)[:, None]
    p = p * (1 - square) + q * square
    p *= rng.uniform(0.78, 1, (many, 1))
    return hull(p * np.array(size, float) / 2)


_balls = {}


def ico(level):
    if level not in _balls:
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=level, radius=1)
        b.verts.index_update()
        _balls[level] = np.array([v.co[:] for v in b.verts]), [tuple(v.index for v in f.verts) for f in b.faces]
        b.free()
    return _balls[level]


def lump(rng, size, level=3, rough=0.22, cuts=9):
    """A whole stone: round, with flat places where it broke."""
    p, f = ico(level)
    p = p.copy()
    for _ in range(cuts):
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        far = rng.uniform(0.62, 0.9)
        over = np.maximum(p @ n - far, 0)
        p -= n * over[:, None] * 0.92
    a = [rng.normal(size=3) * k for k in (2.2, 4.5, 8)]
    wave = sum(np.sin(p @ d + i) * w for i, (d, w) in enumerate(zip(a, (0.5, 0.3, 0.2))))
    p *= (1 + wave * rough * 0.5)[:, None]
    return p * np.array(size, float) / 2, f


def put(k, mat, shape, at=(0, 0, 0), turn=None):
    p, f = shape
    if turn is not None:
        p = p @ np.asarray(turn).T
    k.mesh(mat, p + np.array(at, float), f)


def crystal(k, mat, at, axis, long, r, rng, sides=6, tip=0.34, foot=0.75, flat=1.0):
    """A prism that ends in a point, a bit off its middle."""
    m = frame(axis, rng.uniform(0, 6.3))
    a = np.arange(sides) * 2 * math.pi / sides
    wide = r * rng.uniform(0.85, 1.12, sides) if sides > 4 else np.full(sides, r)
    ring = np.stack([np.cos(a) * wide, np.sin(a) * wide * flat], 1)
    high = long * (1 - tip) + r * rng.uniform(-0.25, 0.25, sides)
    p = [(*q * foot, 0) for q in ring] + [(*q, h) for q, h in zip(ring, high)] + [(*(rng.uniform(-0.18, 0.18, 2) * r), long)]
    f = [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)]
    f += [(sides + i, sides + (i + 1) % sides, 2 * sides) for i in range(sides)]
    k.mesh(mat, np.array(p) @ m.T + np.array(at, float), f)


def double(k, mat, at, axis, long, r, rng):
    """Two pyramids by their base, with their points cut, as sulfur grows."""
    m = frame(axis, rng.uniform(0, 6.3))
    p, f = [], []
    levels = ((-0.5, 0.12), (-0.40, 0.34), (0, 1.0), (0.40, 0.34), (0.5, 0.12))
    for h, w in levels:
        p += [(math.cos(a) * r * w, math.sin(a) * r * w * 0.8, (h + 0.42) * long) for a in (0, math.pi / 2, math.pi, math.pi * 1.5)]
    for j in range(len(levels) - 1):
        f += [(j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i) for i in range(4)]
    n = len(p)
    f += [(3, 2, 1, 0), (n - 4, n - 3, n - 2, n - 1)]
    k.mesh(mat, np.array(p) @ m.T + np.array(at, float), f)


def cube(k, mat, at, size, turn, cut=0.08):
    p = np.empty((24, 3))
    for i, (sx, sy, sz, axis) in enumerate(kit.CHAMFER_KEYS):
        for a, s in enumerate((sx, sy, sz)):
            d = 1 if s else -1
            p[i, a] = d * size / 2 * (1 if axis == a else 1 - cut * 2)
    k.mesh(mat, p @ np.asarray(turn).T + np.array(at, float), kit.CHAMFER)


def bead(k, mat, at, r, level=2, squash=(1, 1, 1)):
    p, f = ico(level)
    k.mesh(mat, p * r * np.array(squash) + np.array(at, float), f)


def on(shape, rng, many, toward=(0, -1, 0), least=0.35, apart=0.0, at=(0, 0, 0)):
    """Points of the skin of a stone that look to some side, with the direction in which each one looks."""
    p, f = shape
    tri = np.array([(g[0], g[i], g[i + 1]) for g in f for i in range(1, len(g) - 1)])
    a, b, c = p[tri[:, 0]], p[tri[:, 1]], p[tri[:, 2]]
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1)
    n = n / np.maximum(area, 1e-9)[:, None]
    t = np.array(toward, float) / np.linalg.norm(toward)
    ok = n @ t > least
    if not ok.any():
        ok = n @ t > -1
    weight = area * ok
    out = []
    for _ in range(many * 12):
        i = rng.choice(len(tri), p=weight / weight.sum())
        u, v = sorted(rng.random(2))
        q = a[i] * u + b[i] * (v - u) + c[i] * (1 - v)
        if all(np.linalg.norm(q - o) > apart for o, _ in out):
            out.append((q, n[i]))
        if len(out) == many:
            break
    return [(q + np.array(at, float), d) for q, d in out]
