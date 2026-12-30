"""Broken stones: chips with flat faces, and heaps of them."""

import math

import bmesh
import numpy as np


def turned(rng):
    """Any turn at all."""
    q = rng.normal(size=4)
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def hull(points):
    b = bmesh.new()
    for p in points:
        b.verts.new(p)
    out = bmesh.ops.convex_hull(b, input=list(b.verts))
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
    bmesh.ops.dissolve_limit(b, angle_limit=math.radians(9), verts=list(b.verts), edges=list(b.edges))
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


def chip(rng, size, many=12, square=0.7):
    """A broken block. square: 0 like a ball, 1 like a box."""
    p = rng.normal(size=(many, 3))
    p /= np.linalg.norm(p, axis=1)[:, None]
    q = p / np.abs(p).max(1)[:, None]
    p = p * (1 - square) + q * square
    p *= rng.uniform(0.8, 1, (many, 1))
    return hull(p * np.array(size, float) / 2)


def put(k, mat, shape, at=(0, 0, 0), turn=None, solid=False, bed=None):
    """bed: the height of the ground that it has to be sunk in."""
    p, f = shape
    if turn is not None:
        p = p @ np.asarray(turn).T
    p = p + np.array(at, float)
    if bed is not None:
        p[:, 2] -= max(0, p[:, 2].min() - bed + 0.1)
    k.mesh(mat, p, f)
    if solid:
        low, high = p.min(0), p.max(0)
        c, h = (low + high) / 2, (high - low) / 2 * 0.82
        k.collide(*(c - h), *(c + h))


def yaw(rng, lean=0.12):
    """A turn that leaves the stone lying."""
    a, b, c = rng.uniform(0, 2 * math.pi), rng.normal(0, lean), rng.normal(0, lean)
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, cc, -sc], [0, sc, cc]])


def heap(k, rng, at, wide, deep, high, mats=("ashlar_worn", "trav_worn", "core"), many=40, turn=0.0, big=5.0, solid=True):
    """A mound of fallen stones: a low body of rubble with blocks half sunk in it."""
    x0, y0, z0 = at
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    n, m = 12, 5
    points, faces = [(x0, y0, z0 + high * 0.8)], []
    rough = rng.uniform(0.82, 1.12, (m + 1, n))
    for j in range(1, m + 1):
        t = j / m
        for i in range(n):
            a = 2 * math.pi * i / n
            q = t * rough[j, i]
            u, v = math.cos(a) * wide / 2 * q, math.sin(a) * deep / 2 * q
            h = high * 0.8 * (1 - t) ** 1.15 * rng.uniform(0.8, 1.15) if j < m else -0.6
            points.append((x0 + u * c - v * s, y0 + u * s + v * c, z0 + h))
    faces += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(m - 1):
        a, b = 1 + j * n, 1 + (j + 1) * n
        faces += [(a + i, b + i, b + (i + 1) % n, a + (i + 1) % n) for i in range(n)]
    k.mesh("rubble", points, faces)
    for i in range(many):
        t, a = 0.94 * rng.uniform(0, 1) ** 0.6, rng.uniform(0, 2 * math.pi)
        u, v = math.cos(a) * wide / 2 * t, math.sin(a) * deep / 2 * t
        size = rng.uniform(0.3, 1) ** 1.6 * big
        shape = chip(rng, (size * rng.uniform(1, 1.7), size, size * rng.uniform(0.6, 0.95)))
        z = high * 0.8 * (1 - t) ** 1.15
        put(k, mats[rng.integers(len(mats))], shape, (x0 + u * c - v * s, y0 + u * s + v * c, z0 + z - size * 0.24), yaw(rng, 0.35))
    if solid:  # Steps of a mound: whoever runs can climb it.
        for f, h in ((0.92, 0.16), (0.68, 0.36), (0.42, 0.6), (0.2, 0.82)):
            q = k.to(x0, y0, z0, turn)
            q.collide(-wide / 2 * f * 0.8, -deep / 2 * f * 0.8, -0.5, wide / 2 * f * 0.8, deep / 2 * f * 0.8, high * h)
