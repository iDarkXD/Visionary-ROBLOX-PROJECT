"""Shells and walls that can end in a broken edge, and what is made with them."""

import math

import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

import base
import kit


class Noise:
    """The outline of a break: big steps, with smaller ones over them. Always the same for the same seed."""

    def __init__(self, seed, *layers, around=None):
        """layers: (how far between steps, how much). around: length after which it starts again."""
        rng = np.random.default_rng(seed)
        self.around, self.layers = around, []
        for step, much in layers:
            n = max(3, round(around / step)) if around else 512
            self.layers.append((around / n if around else step, much, rng.uniform(-1, 1, n), n))

    def __call__(self, s):
        total = 0.0
        for step, much, values, n in self.layers:
            q = s / step
            i = math.floor(q)
            t = min(1, max(0, (q - i - 0.3) / 0.4))  # Flat, and then a quick change: concrete breaks in steps.
            total += much * (values[i % n] * (1 - t) + values[(i + 1) % n] * t)
        return total


def sheet(k, mat, inside, edge, point, ss, low, high, rows=1, along=1.0, open_ends=(True, True), rim=None, up=1.0):
    """A thick skin between two edges. point(s, z, side): where it is, with side 0 (outside) or 1 (inside), and s to the
    right as seen from outside. low, high: its edges at each s. rim: material of the upper edge. along, up: studs of a unit of s and of z."""
    n = len(ss)
    outer, inner, uv_at = [], [], []
    for j in range(rows + 1):
        for i, s in enumerate(ss):
            z = low[i] + (high[i] - low[i]) * j / rows
            outer.append(point(s, z, 0))
            inner.append(point(s, z, 1))
            uv_at.append((s * along, z * up))
    # Outside and inside are apart, for each to have its material; both are closed enough to be seen from anywhere.
    quads = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(rows) for i in range(n - 1)]
    k.mesh(mat, outer, quads, [[uv_at[v] for v in q] for q in quads])
    back = [q[::-1] for q in quads]
    k.mesh(inside, inner, back, [[uv_at[v] for v in q] for q in back])

    def strip(a, b, m):
        """The faces between two lines of points."""
        some = [(i, i + 1, len(a) + i + 1, len(a) + i) for i in range(len(a) - 1)]
        k.mesh(m, a + b, some)

    top = rows * n
    strip(outer[top : top + n], inner[top : top + n], rim or edge)
    strip(inner[:n], outer[:n], edge)
    if open_ends[0]:
        strip([inner[j * n] for j in range(rows + 1)][::-1], [outer[j * n] for j in range(rows + 1)][::-1], edge)
    if open_ends[1]:
        strip([outer[j * n + n - 1] for j in range(rows + 1)][::-1], [inner[j * n + n - 1] for j in range(rows + 1)][::-1], edge)


def broken_wall(k, mat, a, b, z0, top, thick=1.5, holes=(), inside=None, edge="broken", step=1.6, rebar=None, solid=True, tall=9.0):
    """A wall from a to b whose upper edge is top(s), with s from a; outside is at its right. holes: (from, to, bottom, top)."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    long = float(np.hypot(*d))
    d /= long
    out = np.array([d[1], -d[0]])
    inside = inside or mat
    point = lambda s, z, side: (*(a + d * s + out * (thick / 2 if side == 0 else -thick / 2)), z)
    cuts = sorted({0.0, long, *[min(long, max(0, v)) for h in holes for v in h[:2]]})
    rng = np.random.default_rng(int(abs(a[0] * 7 + a[1] * 13 + b[0] * 3 + z0)) + 11)
    for u, v in zip(cuts, cuts[1:]):
        if v - u < 0.05:
            continue
        n = max(1, round((v - u) / step))
        ss = np.linspace(u, v, n + 1)
        tops = np.array([max(z0, top(s)) for s in ss])
        spans, low = [], z0
        for h in sorted((h for h in holes if h[0] < (u + v) / 2 < h[1]), key=lambda h: h[2]):
            if h[2] > low + 0.05:
                spans.append((low, h[2]))
            low = h[3]
        spans.append((low, 1e6))
        for lo, hi in spans:
            ends = np.minimum(tops, hi)
            keep = ends > lo + 0.4
            i = 0
            while i < n:  # Runs of columns that are still there.
                if not (keep[i] and keep[i + 1]):
                    i += 1
                    continue
                j = i
                while j < n and keep[j + 1]:
                    j += 1
                some = ss[i : j + 1]
                e = ends[i : j + 1]
                rows = max(1, round((e.max() - lo) / tall))
                sheet(k, mat, inside, edge, point, some, np.full(len(some), lo), e, rows)
                if solid:
                    # The collision, by pieces no longer than 7.
                    m = max(1, round((some[-1] - some[0]) / 7))
                    f = k.to(a[0], a[1], 0, math.degrees(math.atan2(d[1], d[0])))
                    for q in range(m):
                        x0, x1 = some[0] + (some[-1] - some[0]) * q / m, some[0] + (some[-1] - some[0]) * (q + 1) / m
                        inn = e[(some >= x0 - 0.01) & (some <= x1 + 0.01)]
                        f.collide(x0, -thick / 2, lo, x1, thick / 2, float(np.mean(inn)) if len(inn) else float(e.mean()))
                if rebar:
                    for q in range(len(some) - 1):
                        if e[q] < hi - 0.1 and rng.random() < rebar:
                            bar(k, rng, point((some[q] + some[q + 1]) / 2, (e[q] + e[q + 1]) / 2, 0), point((some[q] + some[q + 1]) / 2, (e[q] + e[q + 1]) / 2, 1))
                i = j


def bar(k, rng, p, q, up=(0, 0, 1), long=(0.8, 3.2), r=0.09):
    """A steel bar that comes out of a break, between the two faces, bent."""
    p, q, up = np.array(p, float), np.array(q, float), np.array(up, float)
    at = p + (q - p) * rng.uniform(0.2, 0.8)
    l = rng.uniform(*long)
    a = at - up * 2.2
    b = at + up * l * 0.5 + rng.normal(0, 0.12, 3)
    c = b + up * l * 0.45 + rng.normal(0, 0.3 * l, 3)
    k.rod("rebar", a, b, r, sides=5)
    k.rod("rebar", b, c, r, sides=5)


def flat(k, mat, outline, z0, z1, solid=False, under=None):
    """A slab of any outline, even with inward corners. The game gets triangles that do not cross."""
    pts = [tuple(p) for p in outline]
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    if area < 0:
        pts.reverse()
    n = len(pts)
    tris = [t for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in pts]])]
    good = []
    for t in tris:
        (ax, ay), (bx, by), (cx, cy) = (pts[i] for i in t)
        good.append(tuple(t) if (bx - ax) * (cy - ay) - (cx - ax) * (by - ay) > 0 else tuple(t)[::-1])
    k.mesh(mat, [(x, y, z1) for x, y in pts], good)
    if z1 - z0 > 0.02:
        k.mesh(under or mat, [(x, y, z0) for x, y in pts], [t[::-1] for t in good])
        k.mesh(under or mat, [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def ragged(seed, corners, rough, step=3.0):
    """The outline of a polygon, some of whose sides are broken. corners: (x, y, whether the side that starts there is)."""
    noise = Noise(seed, (9, 0.6), (3.5, 0.4), (1.7, 0.18))
    out, s = [], 0.0
    for (x0, y0, broken), (x1, y1, _) in zip(corners, corners[1:] + corners[:1]):
        out.append((x0, y0))
        d = np.array([x1 - x0, y1 - y0], float)
        l = np.hypot(*d)
        if broken and l > step * 2:
            d /= l
            side = np.array([-d[1], d[0]])
            n = int(l / step)
            for i in range(1, n):
                q = np.array([x0, y0]) + d * l * i / n + side * noise(s + l * i / n) * rough
                out.append(tuple(q))
        s += l
    return out


def disc(k, mat, x, y, r, z, seed=0, rough=0.0, sides=64, stretch=1.0):
    """A patch on the ground, round or with an uneven edge."""
    noise = Noise(seed, (r * 0.7, 0.6), (r * 0.22, 0.4), around=2 * math.pi * r) if rough else (lambda s: 0)
    pts = [(x, y, z)]
    for i in range(sides):
        a = 2 * math.pi * i / sides
        q = r * (1 + rough * noise(a * r))
        pts.append((x + math.cos(a) * q, y + math.sin(a) * q * stretch, z))
    k.ghost().mesh(mat, pts, [(0, i + 1, (i + 1) % sides + 1) for i in range(sides)])


def ring(k, mat, x, y, r0, r1, z0, z1, sides=64, start=0, sweep=360, solid=False):
    """A round walkway, or a piece of it. r0 < r1."""
    n = max(1, round(sides * sweep / 360))
    whole = sweep >= 360
    for i in range(n):
        a, b = (math.radians(start + sweep * q / n) for q in (i, i + 1))
        p = [(x + math.cos(t) * r, y + math.sin(t) * r) for t, r in ((a, r0), (a, r1), (b, r1), (b, r0))]
        lo, hi = [(*q, z0) for q in p], [(*q, z1) for q in p]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)]
        if not whole and i == 0:
            faces.append((0, 1, 5, 4))
        if not whole and i == n - 1:
            faces.append((2, 3, 7, 6))
        k.mesh(mat, lo + hi, faces)
        if solid:
            m = (a + b) / 2
            w = (r0 + r1) / 2
            q = k.to(x + math.cos(m) * w, y + math.sin(m) * w, 0, math.degrees(m))
            half = (r1 * (b - a)) / 2
            q.collide(-(r1 - r0) / 2, -half, z0, (r1 - r0) / 2, half, z1)


def round_rail(k, x, y, r, z, high=3.6, every=9.0, start=0, sweep=360, mat="steel", solid=True, gaps=()):
    """A railing around a circle. gaps: angles from and to without it."""
    n = max(4, round(math.radians(sweep) * r / every))
    at = lambda i: math.radians(start + sweep * i / n)
    for i in range(n):
        m = math.degrees((at(i) + at(i + 1)) / 2) % 360
        if any(a <= m <= b or a <= m - 360 <= b for a, b in gaps):
            continue
        p, q = ((x + math.cos(t) * r, y + math.sin(t) * r) for t in (at(i), at(i + 1)))
        import parts

        parts.rail(k, [p, q], z, high, mat, 2, every * 2, 0.13, solid)


def trefoil(k, ink, x, y, r, m=None, z=0.0):
    """The sign of radiation, flat: x to the right and y up in the frame m."""
    g = (k.tilt(m) if m is not None else k).ghost()
    n = 8
    for i in range(3):
        a0 = math.radians(60 + i * 120)
        some = [a0 + math.radians(60) * j / n for j in range(n + 1)]
        pts = [(x + math.cos(t) * q * r, y + math.sin(t) * q * r, z) for q in (0.3, 1) for t in some]
        g.mesh(ink, pts, [(j, n + 1 + j, n + 2 + j, j + 1) for j in range(n)])
    pts = [(x + math.cos(t) * r * 0.19, y + math.sin(t) * r * 0.19, z) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    g.mesh(ink, pts, [tuple(range(16))])


def plaque(k, x, y, z, yaw, r, back="paint_yellow", ink="paint_black", tri=False):
    """A round sign of radiation on a wall that is behind it (+y)."""
    q = k.to(x, y, z, yaw)
    g = q.ghost()
    g.rod(ink, (0, 0, 0), (0, -0.1, 0), r * 1.08, sides=32)
    g.rod(back, (0, -0.1, 0), (0, -0.2, 0), r, sides=32)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2] = (1, 0, 0), (0, 0, 1), (0, -1, 0)
    trefoil(q, ink, 0, 0, r * 0.86, m, 0.23)


def lattice(k, half0, half1, z0, z1, n, mat=("steel_red", "steel_white"), w=0.7, brace=0.4, square=True, solid=False):
    """A square tower of angles, that gets narrower, with n floors."""
    at = lambda i: (half0 + (half1 - half0) * i / n, z0 + (z1 - z0) * i / n)
    g = k.ghost()
    for i in range(n):
        (r, z), (s, v) = at(i), at(i + 1)
        p = [(r, r, z), (-r, r, z), (-r, -r, z), (r, -r, z)]
        q = [(s, s, v), (-s, s, v), (-s, -s, v), (s, -s, v)]
        m = mat[i % len(mat)]
        for j in range(4):
            g.beam(m, p[j], q[j], w)
            g.beam(m, p[j], q[(j + 1) % 4], brace)
            g.beam(m, p[(j + 1) % 4], q[j], brace)
            g.beam(m, q[j], q[(j + 1) % 4], brace * 1.2)


def around_hole(k, mat, under, edge, inner, outer, z0, z1, angles):
    """A slab with a round hole, or a broken one. inner(a), outer(a): how far from the origin it begins and ends."""
    n = len(angles)
    whole = abs(angles[-1] - angles[0] - 2 * math.pi) < 1e-6
    p = [(math.cos(a) * r, math.sin(a) * r) for a in angles for r in (inner(a), max(inner(a) + 0.2, outer(a)))]
    lo, hi = [(*q, z0) for q in p], [(*q, z1) for q in p]
    k.mesh(mat, hi, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)])
    k.mesh(under, lo, [(2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i) for i in range(n - 1)])
    m = 2 * n
    k.mesh(edge, lo + hi, [(2 * i + 1, 2 * i + 3, m + 2 * i + 3, m + 2 * i + 1) for i in range(n - 1)] + [(2 * i + 2, 2 * i, m + 2 * i, m + 2 * i + 2) for i in range(n - 1)] + ([] if whole else [(0, 1, m + 1, m), (2 * n - 1, 2 * n - 2, m + 2 * n - 2, m + 2 * n - 1)]))


def square(half, a):
    """How far the side of a square is in a direction."""
    return half / max(abs(math.cos(a)), abs(math.sin(a)))


def heap(k, mat, outline, height, step=4.0, seed=0, rough=0.5, z=0.0):
    """A hill of rubble: height(x, y) over the ground inside a box (x0, y0, x1, y1)."""
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = outline
    nx, ny = max(2, round((x1 - x0) / step)), max(2, round((y1 - y0) / step))
    pts = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            if 0 < i < nx and 0 < j < ny:
                x, y = x + rng.uniform(-0.3, 0.3) * step, y + rng.uniform(-0.3, 0.3) * step
            h = height(x, y)
            pts.append((x, y, z + (h + rng.uniform(-rough, rough) * min(1, h / 3) if h > 0.02 else -0.3)))
    w = nx + 1
    faces = []
    for j in range(ny):
        for i in range(nx):
            q = (j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i)
            if max(pts[v][2] for v in q) > z:
                faces += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if (i + j) % 2 else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
    if faces:
        k.ghost().mesh(mat, pts, faces)


def chunk(k, rng, mat, x, y, z, size, solid=False, sink=0.1, flatness=0.7, deep=0.0):
    """A piece of concrete on a floor at z. deep: how much of its size its base goes under, for the slopes."""
    s = size * rng.uniform(0.55, 1.0, 3) * (1, 1, flatness)
    p = np.array([[a, b, c] for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float) * s / 2
    p *= rng.uniform(0.62, 1.12, p.shape)
    tilt, spin = rng.uniform(5, 28), rng.uniform(0, 360)
    p = p @ base.breakage.rotation(rng.normal(size=3), tilt).T @ base.breakage.rotation((0, 0, 1), spin).T
    p += (x, y, z - p[:, 2].min() - sink * size)
    p[:4, 2] = np.minimum(p[:4, 2], z - max(0.04, deep * size))  # Its whole lower side is in the ground: on one corner it looked in the air.
    k.mesh(mat, p, kit.BOX)
    if solid:
        k.collide(*(p.min(0) * 0.88 + p.mean(0) * 0.12), *(p.max(0) * 0.88 + p.mean(0) * 0.12))


def slab_piece(k, rng, mat, x, y, z, w, d, t, tilt=None, solid=True, bars=5):
    """A big flat piece of floor or wall, broken all around, that leans on the ground."""
    n = 14
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        r = 1 / max(abs(c), abs(s)) * rng.uniform(0.72, 1.0)
        pts.append((c * r * w / 2, s * r * d / 2))
    tilt = rng.uniform(6, 30) if tilt is None else tilt
    m = np.eye(4)
    a = rng.uniform(0, 2 * math.pi)
    m[:3, :3] = base.breakage.rotation((0, 0, 1), rng.uniform(0, 360)) @ base.breakage.rotation((math.cos(a), math.sin(a), 0), tilt)
    low = min((m[:3, :3] @ np.array([*p, 0]))[2] for p in pts)
    m[:3, 3] = (x, y, z - low - 0.2 * max(w, d) * math.sin(math.radians(tilt)) - 0.1)  # Its low end is well in the ground.
    f = k.tilt(m)
    flat(f.ghost(), mat, pts, 0, t, under="broken")
    for _ in range(bars):
        i = rng.integers(n)
        p = np.array([*pts[i], t / 2])
        u = p / np.linalg.norm(p) * (1, 1, 0)
        bar(f.ghost(), rng, p - (0, 0, t / 3), p + (0, 0, t / 3), u, (0.8, 2.6), 0.1)
    if solid:
        f.collide(-w * 0.4, -d * 0.4, 0, w * 0.4, d * 0.4, t)
    if tilt > 5:  # Something is under the side that is up.
        own = np.random.default_rng(int(abs(x * 7 + y * 13)) + 3)
        high = m[:3, :3].T @ (0, 0, 1)
        high = high[:2] / np.linalg.norm(high[:2])
        across = np.array([-high[1], high[0]])
        reach = 0.27 / max(abs(high[0]) / w, abs(high[1]) / d)
        wide = 0.27 / max(abs(across[0]) / w, abs(across[1]) / d)
        for s in (-0.8, 0.1, 0.9):  # What it pushed up where it went in.
            p = m[:3, :3] @ (*(-high * reach * 1.3 + across * wide * s), 0) + m[:3, 3]
            chunk(k, own, "rubble", p[0], p[1], z, own.uniform(1.4, 2.8))
        for s in (-1, -0.2, 0.7):
            p = high * reach * own.uniform(0.8, 1) + across * wide * s
            at = m[:3, :3] @ (*p, 0) + m[:3, 3]
            up = at[2] - z
            if up > 0.5:
                e = min(up * 1.25 + 0.4, 0.3 * min(w, d))
                pts = np.array([[a, b, c] for c in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float) * (e * 0.6, e * 0.6, 1) * own.uniform(0.75, 1.1, (8, 3))
                pts[:4, 2], pts[4:, :2] = -0.3, pts[4:, :2] * 0.7
                pts[4:] = [(q[0], q[1], (m[:3, :3] @ (*(p + (m[:3, :3].T @ (q[0], q[1], 0))[:2]), 0))[2] + m[2, 3] - z + 0.25) for q in pts[4:]]
                k.ghost().mesh("rubble", pts + (at[0], at[1], z), kit.BOX)


def spokes(g, mat, x, y, z, r, n=2, w=0.09):
    """What joins the wheel of a valve with its stem."""
    for i in range(n):
        c, s = math.cos(math.pi * i / n) * r, math.sin(math.pi * i / n) * r
        g.beam(mat, (x - c, y - s, z), (x + c, y + s, z), w)


def footing(k, mat, x, y, z0, z1, r, seed=0):
    """A block of rubble from the ground to what rests on it."""
    own = np.random.default_rng(seed)
    p = np.array([[a, b, c] for c in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float) * (r, r, 1) * own.uniform(0.8, 1.15, (8, 3))
    p[4:, :2] *= 0.62
    p[:4, 2], p[4:, 2] = z0, z1 + own.uniform(-0.05, 0.25, 4)
    k.ghost().mesh(mat, p + (x, y, 0), kit.BOX)
    k.collide(x - r * 0.7, y - r * 0.7, z0, x + r * 0.7, y + r * 0.7, z1)


def over(store, zone, mats):
    """The height of a surface that is already built: z(x, y), or nothing out of it."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    pts, faces = [], []
    for mat in mats:
        for _, w, f, _ in store.solids[zone].get(mat, ()):
            faces += [tuple(v + len(pts) for v in q) for q in f]
            pts += w.tolist()
    tree = BVHTree.FromPolygons(pts, faces)

    def z(x, y):
        hit = tree.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1)))[0]
        return None if hit is None else hit[2]

    return z


def soot(k, x, y, r, z=0.05, mat="soot", seed=0, stretch=1.0):
    """A burnt patch: darker in the middle, because its layers let see what is under them."""
    for i, f in enumerate((1, 0.8, 0.58, 0.36)):
        disc(k, mat, x, y, r * f, z + 0.012 * i, seed + i, 0.35, 28, stretch)


def stain(k, mat, x, z, w, h, seed=0, y=-0.03, rough=0.55):
    """A patch with an uneven edge on a wall: what is behind the paint that fell, rust or dirt. The wall is at +y."""
    noise = Noise(seed, (3.1, 0.8), (1.1, 0.5), around=20)
    n = 22
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        q = 1 + rough * noise(20 * i / n)
        pts.append((x + math.cos(a) * w / 2 * q, y, max(0.02, z + math.sin(a) * h / 2 * q)))
    k.ghost().mesh(mat, [(x, y, z), *pts], [(0, i + 1, (i + 1) % n + 1) for i in range(n)])


def groups(low, high, near=0.08):
    """Which boxes touch each other: a number for each one, the same for all those of a group."""
    root = np.arange(len(low))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    order = np.argsort(low[:, 0])
    a, b = low[order] - near, high[order]
    active = np.empty(0, int)
    for i in range(len(low)):
        active = active[b[active, 0] >= a[i, 0]]
        for j in active[((a[active, 1:] <= b[i, 1:]) & (b[active, 1:] >= a[i, 1:])).all(1)]:
            p, q = find(order[i]), find(order[j])
            if p != q:
                root[p] = q
        active = np.append(active, i)
    return np.array([find(i) for i in range(len(low))])
