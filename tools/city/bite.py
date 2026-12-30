"""What the explosion and the years took from the buildings: they are made whole, and here a piece with an uneven edge is cut out of them.

A region is a list of convex bodies, each a list of planes (nx, ny, nz, d) with what is inside at n . p <= d. Solids that cross one are cut by its
planes, and get a face of broken concrete there; what is wholly inside goes away.
"""

import math

import numpy as np

import kit
import shapes

HARD = ("office", "stucco", "stone", "brick", "wall", "smooth", "granite", "travertine", "plaster", "facade", "concrete", "slab", "spandrel", "paper_", "marble", "terracotta")
THIN = ("glass", "ceiling", "PanelLamp")


def blob(rng, centre, radii, sides=9, up=False):
    """A body with random faces around a point. up: nothing is over it, for no floor to be left in the air."""
    planes = []
    turn = rng.uniform(0, 6.28)
    for i in range(sides):
        a = turn + 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / sides
        n = np.array([math.cos(a), math.sin(a), rng.uniform(-0.35, 0.35)])
        n /= np.linalg.norm(n)
        planes.append((*n, n @ centre + np.linalg.norm(n * radii) * rng.uniform(0.75, 1.1)))
    n = np.array([rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), -1])
    n /= np.linalg.norm(n)
    planes.append((*n, n @ centre + np.linalg.norm(n * radii) * rng.uniform(0.8, 1)))
    if not up:
        n = np.array([rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 1])
        n /= np.linalg.norm(n)
        planes.append((*n, n @ centre + np.linalg.norm(n * radii) * rng.uniform(0.8, 1)))
    return np.array(planes)


def corner(seed, x, y, z, r, high, pieces=9):
    """A corner that fell: from z up, wider the higher it is. x, y, z of the lowest point, r how far it reaches at `high` over it."""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(pieces):
        t = (i + rng.uniform(0, 0.8)) / pieces
        a = rng.uniform(0, 6.28)
        reach = r * (0.35 + 0.65 * t)
        out.append(blob(rng, np.array([x + math.cos(a) * reach * 0.35, y + math.sin(a) * reach * 0.35, z + high * t + reach * 0.5]), np.array([reach * 0.8, reach * 0.8, reach * 0.5]), up=True))
    return out


def crater(seed, x, y, z, r, pieces=5):
    """A hole made by something that hit it."""
    rng = np.random.default_rng(seed)
    return [blob(rng, np.array([x, y, z]) + rng.normal(0, 0.35, 3) * r, np.array([r, r, r]) * rng.uniform(0.5, 0.85, 3)) for _ in range(pieces)]


def _cut(points, faces, plane, keep_inside):
    """The part of a convex solid at one side of a plane, or None. Its new face is the last one, if there is a cut."""
    n, d = plane[:3], plane[3]
    s = points @ n - d
    if not keep_inside:
        s = -s
    if (s <= 1e-6).all():
        return points, faces, False
    if (s >= -1e-6).all():
        return None
    pts, index, made, out, rim = [], {}, {}, [], []

    def old(i):
        if i not in index:
            index[i] = len(pts)
            pts.append(points[i])
        return index[i]

    def cross(i, j):
        key = (min(i, j), max(i, j))
        if key not in made:
            t = s[i] / (s[i] - s[j])
            made[key] = len(pts)
            pts.append(points[i] + (points[j] - points[i]) * t)
        return made[key]

    for f in faces:
        g = []
        for a, b in zip(f, (*f[1:], f[0])):
            if s[a] <= 0:
                g.append(old(a))
            if (s[a] < 0 < s[b]) or (s[b] < 0 < s[a]):
                g.append(cross(a, b))
        if len(g) >= 3:
            out.append(tuple(g))
    pts = np.array(pts)
    rim = list(made.values())
    if len(rim) >= 3:
        c = pts[rim].mean(0)
        u = pts[rim[0]] - c
        u /= max(np.linalg.norm(u), 1e-9)
        m = n if keep_inside else -n
        v = np.cross(m, u)
        order = sorted(rim, key=lambda i: math.atan2((pts[i] - c) @ v, (pts[i] - c) @ u))
        out.append(tuple(order))
        return pts, out, True
    return pts, out, False


def _minus(points, faces, body):
    """A convex solid without a convex body: the pieces that are left, each with whether its last face is broken; None if nothing changes."""
    low, high = points.min(0), points.max(0)
    for p in body:  # Wholly on the outer side of a plane
        q = np.where(p[:3] > 0, low, high)
        if p[:3] @ q >= p[3] - 1e-6:
            return None
    pieces = []
    rest = (points, faces)
    for p in body:
        outside = _cut(rest[0], rest[1], p, False)
        if outside and len(outside[1]) >= 4:
            size = np.ptp(outside[0], 0)
            if size.max() > 0.25:
                pieces.append(outside)
        rest = _cut(rest[0], rest[1], p, True)
        if rest is None:
            return pieces if pieces else None
    return pieces


def _box_of(bodies):
    """A generous box around each body, by its own planes: sampled, as they are few."""
    out = []
    for b in bodies:
        lo, hi = np.full(3, -1e9), np.full(3, 1e9)
        # Vertices: where three planes meet, inside of the others.
        pts = []
        m = len(b)
        for i in range(m):
            for j in range(i + 1, m):
                for q in range(j + 1, m):
                    a = b[[i, j, q], :3]
                    if abs(np.linalg.det(a)) < 1e-4:
                        continue
                    v = np.linalg.solve(a, b[[i, j, q], 3])
                    if (b[:, :3] @ v <= b[:, 3] + 1e-3).all():
                        pts.append(v)
        if pts:
            lo, hi = np.min(pts, 0), np.max(pts, 0)
            if not (b[:, 2] > 0.5).any():
                hi[2] = 1e9
                spread = 40
                lo[:2], hi[:2] = lo[:2] - spread, hi[:2] + spread
        out.append((lo, hi))
    return out


def inside(bodies, p):
    return any((b[:, :3] @ p <= b[:, 3]).all() for b in bodies)


def bite(k, zones, bodies, seed=0, bars=0.5, edge="core"):
    """Cuts the bodies, that are in the frame of k, out of everything in those zones. Returns how many solids it changed."""
    store, rng = k.store, np.random.default_rng(seed)
    r, t = k.m[:3, :3], k.m[:3, 3]
    world = []
    for b in bodies:
        n = b[:, :3] @ r.T
        world.append(np.column_stack([n, b[:, 3] + n @ t]))
    around = _box_of(world)
    changed = 0
    rebars = []
    for zone in [z for z in list(store.solids) if any(z.startswith(q) for q in zones)]:
        fresh = []
        for mat, group in store.solids[zone].items():
            keep = []
            for solid in group:
                local, points, faces, uv = solid
                low, high = points.min(0), points.max(0)
                near = [b for b, (lo, hi) in zip(world, around) if (low < hi).all() and (high > lo).all()]
                if not near:
                    keep.append(solid)
                    continue
                if len(points) > 24 or len(points) < 8:  # Not a plain convex solid: it stays or goes.
                    if not inside(near, points.mean(0)):
                        keep.append(solid)
                    else:
                        changed += 1
                    continue
                pieces, touched = [(points, faces, False)], False
                for b in near:
                    after = []
                    for q in pieces:
                        m = _minus(q[0], q[1], b)
                        if m is None:
                            if inside([b], q[0].mean(0)) and all(inside([b], v) for v in q[0]):
                                touched = True
                                continue
                            after.append(q)
                        else:
                            touched = True
                            after += m
                    pieces = after
                if not touched:
                    keep.append(solid)
                    continue
                changed += 1
                shift = local[0] - (points[0] - t) @ r if len(local) else 0
                hard = mat.startswith(HARD)
                for pts, fs, broken in pieces:
                    own = (pts - t) @ r + shift
                    if broken and hard:
                        keep.append((own, pts, fs[:-1], None))
                        fresh.append((edge, (own, pts, [fs[-1]], None)))
                        size = np.ptp(pts, 0)
                        if min(size) > 0.7 and rng.random() < bars and max(size) > 2:
                            rebars.append((zone, pts[list(fs[-1])], pts.mean(0)))
                    else:
                        keep.append((own, pts, fs, None))
            store.solids[zone][mat] = keep
        for mat, s in fresh:
            store.solids[zone][mat].append(s)
        for mat in [m for m, g in store.solids[zone].items() if not g]:
            del store.solids[zone][mat]
    for zone, face, middle in rebars:
        g = kit.Kit(store, zone, None, None, False)
        c = face.mean(0)
        out = c - middle
        if np.linalg.norm(out) < 0.3:
            continue
        out /= np.linalg.norm(out)
        for _ in range(rng.integers(1, 4)):
            w = rng.dirichlet(np.ones(len(face)))
            p = w @ face
            shapes.bar(g, rng, p, p + 1e-3, out, (0.8, 3.0), 0.08)

    def gone(p):
        return inside(world, p)

    store.instances = [i for i in store.instances if not (any((i[0] or "").startswith(q) for q in zones) and gone(i[2][:3, 3] + (0, 0, 0.3)))]
    left = []
    for c in store.colliders:
        if any(c[0].startswith(q) for q in zones):
            left += [(c[0], *q) for q in _less(c[1], c[2], c[3], world, around)]
        else:
            left.append(c)
    store.colliders = left
    store.lights = [i for i in store.lights if not (any(i[0].startswith(q) for q in zones) and gone(i[1]))]
    store.marks = [i for i in store.marks if not (any((i[0] or "").startswith(q) for q in zones) and gone(i[2][:3, 3] + (0, 0, 0.5)))]
    return changed


def _less(c, r, s, bodies, around, least=2.4):
    """A collision without what was cut: halves until each piece is wholly in or out, or small."""
    e = np.abs(r) @ s / 2
    near = [(b, a) for b, a in zip(bodies, around) if (c - e < a[1]).all() and (c + e > a[0]).all()]
    if not near:
        return [(c, r, s)]
    corners = np.array([[x, y, z] for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)]) * s @ r.T + c
    if any((corners @ b[:, :3].T <= b[:, 3]).all() for b, _ in near):
        return []
    if all(any((corners @ p[:3] >= p[3]).all() for p in b) for b, _ in near):
        return [(c, r, s)]
    i = int(np.argmax(s))
    if s[i] <= least:
        return [] if inside([b for b, _ in near], c) else [(c, r, s)]
    size = s.copy()
    size[i] /= 2
    step = r[:, i] * size[i] / 2
    near_b, near_a = [b for b, _ in near], [a for _, a in near]
    return _less(c - step, r, size, near_b, near_a, least) + _less(c + step, r, size, near_b, near_a, least)


def rubble(k, seed, x, y, w, d, high, big=6, small=14, mats=("rubble", "core"), solid=True):
    """The hill of what fell, with big pieces of floor on it."""
    rng = np.random.default_rng(seed)

    def height(px, py):
        u, v = (px - x) / (w / 2), (py - y) / (d / 2)
        return max(0.0, 1 - math.hypot(u, v)) ** 0.8 * high

    shapes.heap(k, "rubble", (x - w / 2, y - d / 2, x + w / 2, y + d / 2), height, 3.2, seed, 0.9)
    for i in range(big):
        a, q = rng.uniform(0, 6.28), rng.uniform(0.1, 0.85)
        px, py = x + math.cos(a) * w / 2 * q, y + math.sin(a) * d / 2 * q
        shapes.slab_piece(k, rng, "office_grey", px, py, height(px, py), rng.uniform(5, 11), rng.uniform(4, 8), 1.1, solid=solid)
    for i in range(small):
        a, q = rng.uniform(0, 6.28), rng.uniform(0.2, 1.15)
        px, py = x + math.cos(a) * w / 2 * q, y + math.sin(a) * d / 2 * q
        shapes.chunk(k, rng, mats[i % len(mats)], px, py, height(px, py), rng.uniform(1.4, 3.8), solid=False, deep=0.2)
    if solid:
        n = 4
        for i in range(n):  # Steps of the hill, that one can climb
            f = 1 - i / n
            k.collide(x - w / 2 * f * 0.72, y - d / 2 * f * 0.72, 0, x + w / 2 * f * 0.72, y + d / 2 * f * 0.72, height(x + w / 2 * f * 0.72, y) + 0.3)
