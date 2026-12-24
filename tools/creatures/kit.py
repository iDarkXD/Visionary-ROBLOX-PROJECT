"""Sculpting kit for the creatures of Visionary (zombies and player mutations).

Everything is modelled as signed distances (studs; the front is -Y, up is Z, the left arm is +X) in
layers: skin, cloth, bone, teeth... A layer is a list of operations that is evaluated only near its
surface, so fine detail is cheap in memory. Runs inside Blender's Python (numpy, openvdb).
"""
import math
from concurrent.futures import ThreadPoolExecutor

import numpy as np

F32 = np.float32
MARGIN = 0.16  # Distances are right up to here; farther away they are only "far".
FAR = 0.6


def V(*a):
    return np.array(a, dtype=np.float64)


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def frame(along, hint=(0, -1, 0)):
    """Columns: side, hint made square to `along`, along."""
    a = unit(along)
    h = np.asarray(hint, float)
    h = h - a * h.dot(a)
    if np.linalg.norm(h) < 1e-5:
        h = np.cross(a, (1, 0, 0))
    h = unit(h)
    return np.stack([np.cross(h, a), h, a], 1)


def rot(rx=0, ry=0, rz=0):
    rx, ry, rz = (math.radians(q) for q in (rx, ry, rz))
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


# ------------------------------------------------------------------------------------------- Noise
_T = np.random.default_rng(7).random((64, 64, 64)).astype(F32).ravel() * 2 - 1


def noise(x, y, z, f=1.0, seed=0):
    """Smooth value noise in -1..1. `f` is a number, or one for each axis."""
    fx, fy, fz = (f, f, f) if np.isscalar(f) else f
    o = seed * 17.137
    out = None
    ax = []
    for c, q, s in ((x, fx, 3.1), (y, fy, 5.7), (z, fz, 9.2)):
        t = c * F32(q) + F32(o + s + 200)
        i = np.floor(t)
        t = t - i
        ax.append((i.astype(np.int32) & 63, t * t * (3 - 2 * t)))
    (ix, u), (iy, v), (iz, w) = ax
    jx, jy, jz = (ix + 1) & 63, (iy + 1) & 63, (iz + 1) & 63
    ix, jx, iy, jy = ix * 4096, jx * 4096, iy * 64, jy * 64

    def mix(a, b, t):
        return a + (b - a) * t
    c00 = mix(_T[ix + iy + iz], _T[jx + iy + iz], u)
    c10 = mix(_T[ix + jy + iz], _T[jx + jy + iz], u)
    c01 = mix(_T[ix + iy + jz], _T[jx + iy + jz], u)
    c11 = mix(_T[ix + jy + jz], _T[jx + jy + jz], u)
    out = mix(mix(c00, c10, v), mix(c01, c11, v), w)
    return out


def fbm(x, y, z, f=1.0, octaves=4, seed=0, gain=0.5):
    total, amp, norm = 0, 1.0, 0.0
    f = np.array((f, f, f) if np.isscalar(f) else f, float)
    for o in range(octaves):
        total = total + amp * noise(x, y, z, tuple(f), seed + o * 3)
        norm += amp
        amp *= gain
        f = f * 2.03
    return total / norm


def ridge(x, y, z, f=1.0, octaves=2, seed=0, warp=0.0):
    """1 on thin lines (veins, creases), 0 away from them."""
    if warp:
        a, b = noise(x, y, z, f if np.isscalar(f) else f[0], seed + 40), noise(x, y, z, f if np.isscalar(f) else f[0], seed + 41)
        x, y, z = x + a * F32(warp), y + b * F32(warp), z + (a - b) * F32(warp * 0.7)
    return 1 - np.abs(fbm(x, y, z, f, octaves, seed))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------------------------------ Shapes
def _ell(x, y, z, c, r, R):
    px, py, pz = x - F32(c[0]), y - F32(c[1]), z - F32(c[2])
    if R is not None:
        px, py, pz = (px * F32(R[0, i]) + py * F32(R[1, i]) + pz * F32(R[2, i]) for i in range(3))
    a, b, c_ = px / F32(r[0]), py / F32(r[1]), pz / F32(r[2])
    k0 = np.sqrt(a * a + b * b + c_ * c_)
    a, b, c_ = a / F32(r[0]), b / F32(r[1]), c_ / F32(r[2])
    k1 = np.sqrt(a * a + b * b + c_ * c_)
    return np.where(k0 < 1e-3, F32(-min(r)), k0 * (k0 - 1) / np.maximum(k1, 1e-6))


def _tube(x, y, z, pts, rad):
    best = None
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        ba = b - a
        px, py, pz = x - F32(a[0]), y - F32(a[1]), z - F32(a[2])
        t = np.clip((px * F32(ba[0]) + py * F32(ba[1]) + pz * F32(ba[2])) / F32(max(ba.dot(ba), 1e-9)), 0, 1)
        qx, qy, qz = px - t * F32(ba[0]), py - t * F32(ba[1]), pz - t * F32(ba[2])
        d = np.sqrt(qx * qx + qy * qy + qz * qz) - (F32(rad[i]) + t * F32(rad[i + 1] - rad[i]))
        best = d if best is None else np.minimum(best, d)
    return best


def _box(x, y, z, c, h, R, r):
    px, py, pz = x - F32(c[0]), y - F32(c[1]), z - F32(c[2])
    if R is not None:
        px, py, pz = (px * F32(R[0, i]) + py * F32(R[1, i]) + pz * F32(R[2, i]) for i in range(3))
    a, b, c_ = np.abs(px) - F32(h[0] - r), np.abs(py) - F32(h[1] - r), np.abs(pz) - F32(h[2] - r)
    out = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2 + np.maximum(c_, 0) ** 2)
    return out + np.minimum(np.maximum(a, np.maximum(b, c_)), 0) - F32(r)


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / F32(k)
    return np.minimum(a, b) - h * h * F32(k * 0.25)


def smax(a, b, k):
    return -smin(-a, -b, k)


class Layer:
    def __init__(self, name):
        self.name, self.ops = name, []

    def _add(self, fn, lo, hi, k, mode):
        self.ops.append((fn, np.asarray(lo) - k - MARGIN, np.asarray(hi) + k + MARGIN, k, mode))
        return self

    def ell(self, c, r, R=None, k=0.05, mode="+"):
        c, r = np.asarray(c, float), np.asarray((r, r, r) if np.isscalar(r) else r, float)
        e = r if R is None else np.sqrt(((R * r) ** 2).sum(1))
        return self._add(lambda x, y, z: _ell(x, y, z, c, r, R), c - e, c + e, k, mode)

    def tube(self, pts, rad, k=0.05, mode="+"):
        pts = [np.asarray(p, float) for p in pts]
        rad = [rad] * len(pts) if np.isscalar(rad) else list(rad)
        lo = np.min([p - r for p, r in zip(pts, rad)], 0)
        hi = np.max([p + r for p, r in zip(pts, rad)], 0)
        return self._add(lambda x, y, z: _tube(x, y, z, pts, rad), lo, hi, k, mode)

    def box(self, c, h, R=None, r=0.02, k=0.02, mode="+"):
        c, h = np.asarray(c, float), np.asarray(h, float)
        e = h if R is None else np.abs(R) @ h
        return self._add(lambda x, y, z: _box(x, y, z, c, h, R, r), c - e, c + e, k, mode)

    def shape(self, fn, lo, hi, k=0.03, mode="+"):
        return self._add(fn, lo, hi, k, mode)

    def mod(self, fn, lo=(-99,) * 3, hi=(99,) * 3, deep=False):
        """fn(x, y, z, d) -> d, for what is near the surface (or, if `deep`, inside too)."""
        self.ops.append((fn, np.asarray(lo, float), np.asarray(hi, float), 0, "deep" if deep else "mod"))
        return self

    def over(self, other, offset, upto=None):
        """Starts as another layer (up to one of its operations), so much thicker."""
        n = len(other.ops) if upto is None else upto
        self.ops.append(((other, n, offset), V(-99, -99, -99), V(99, 99, 99), 0, "ref"))
        return self

    def eval(self, x, y, z, upto=None):
        d = np.full(x.shape, FAR, F32)
        if x.size == 0:
            return d
        lo, hi = V(x.min(), y.min(), z.min()), V(x.max(), y.max(), z.max())
        for fn, a, b, k, mode in self.ops[:upto]:
            if (a > hi).any() or (b < lo).any():
                if mode == "&":
                    d = np.maximum(d, F32(MARGIN))
                continue
            whole = (a <= lo).all() and (b >= hi).all()
            if mode == "ref":
                other, n, offset = fn
                e = other.eval(x, y, z, n)
                d = np.minimum(d, e - (offset(x, y, z) if callable(offset) else F32(offset)))
                continue
            if whole or x.size < 50000:
                s = slice(None)
            else:
                s = np.flatnonzero((x >= a[0]) & (x <= b[0]) & (y >= a[1]) & (y <= b[1]) & (z >= a[2]) & (z <= b[2]))
                if s.size == 0:
                    continue
            X, Y, Z, D = x[s], y[s], z[s], d[s]
            if mode in ("mod", "deep"):
                near = np.flatnonzero(D < 0.14 if mode == "deep" else np.abs(D) < 0.14)
                if near.size:
                    D = D.copy()
                    D[near] = fn(X[near], Y[near], Z[near], D[near])
                    d[s] = D
                continue
            e = fn(X, Y, Z).astype(F32)
            d[s] = smin(D, e, k) if mode == "+" else smax(D, -e, k) if mode == "-" else smax(D, e, k)
        return d


class Sculpt:
    """Layers in one body. Where two meet, the outermost is seen."""

    def __init__(self):
        self.layers = {}

    def __getitem__(self, name):
        if name not in self.layers:
            self.layers[name] = Layer(name)
        return self.layers[name]

    def eval(self, x, y, z):
        d = np.full(x.shape, FAR, F32)
        for layer in self.layers.values():
            d = np.fmin(d, layer.eval(x, y, z))      # A bad number of a layer does not spoil the rest.
        return d

    def points(self, P, only=None, chunk=60000):
        """[(name, distances)] at points (n, 3), which are sorted by place to go faster."""
        P = np.asarray(P, F32)
        key = np.floor((P - P.min(0)) / 0.3).astype(np.int64)
        order = np.argsort(key[:, 0] * 10000 + key[:, 1] * 100 + key[:, 2] * 1000000, kind="stable")
        parts = [order[i:i + chunk] for i in range(0, len(order), chunk)]
        out = {}
        for name, layer in self.layers.items():
            if only and name not in only:
                continue
            d = np.empty(len(P), F32)

            def run(idx, d=d, layer=layer):
                d[idx] = layer.eval(P[idx, 0], P[idx, 1], P[idx, 2])
            with ThreadPoolExecutor(8) as pool:
                list(pool.map(run, parts))
            out[name] = d
        return out

    def normal(self, P, layer=None, e=0.012):
        P = np.atleast_2d(np.asarray(P, F32))
        step = np.concatenate([np.eye(3), -np.eye(3)]).astype(F32) * F32(e)
        Q = (P[None] + step[:, None]).reshape(-1, 3)
        d = (self.layers[layer] if layer else self).eval(*Q.T).reshape(6, -1)
        g = (d[:3] - d[3:]).T
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)

    def onto(self, P, layer="skin", steps=6):
        """Moves points to the surface of a layer. Returns them and their normals."""
        P = np.atleast_2d(np.asarray(P, F32)).copy()
        L = self.layers[layer]
        for _ in range(14):                     # Those that are far go to the axis of the body first.
            far = L.eval(*P.T) > 0.13
            if not far.any():
                break
            to = np.stack([P[far, 0] * 0, P[far, 1] * 0 + F32(0.03), P[far, 2]], 1) - P[far]
            P[far] += to / np.maximum(np.linalg.norm(to, axis=1, keepdims=True), 1e-6) * F32(0.08)
        for _ in range(steps):
            P -= self.normal(P, layer, 0.03) * np.clip(L.eval(*P.T), -0.12, 0.12)[:, None]
        return P, self.normal(P, layer, 0.03)

    def mesh(self, lo, hi, h, workers=8):
        """Vertices and quads of all the layers together."""
        import openvdb
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        B = 32
        size = B * h
        n = np.ceil((hi - lo) / size).astype(int)
        grid = openvdb.FloatGrid(4 * h)
        q = np.linspace(0, size, 8)
        qx, qy, qz = (g.ravel() for g in np.meshgrid(q, q, q, indexing="ij"))
        s = np.arange(B) * h
        sx, sy, sz = (g.ravel() for g in np.meshgrid(s, s, s, indexing="ij"))
        blocks = [(i, j, k) for i in range(n[0]) for j in range(n[1]) for k in range(n[2])]

        def run(b):
            o = lo + np.array(b) * size
            c = self.eval((qx + o[0]).astype(F32), (qy + o[1]).astype(F32), (qz + o[2]).astype(F32))
            if c.min() > size * 0.3 or c.max() < -size * 0.3:
                return b, c.max() < 0, None
            d = self.eval((sx + o[0]).astype(F32), (sy + o[1]).astype(F32), (sz + o[2]).astype(F32))
            return b, None, np.clip(d, -4 * h, 4 * h).reshape(B, B, B)
        with ThreadPoolExecutor(workers) as pool:
            for b, inside, d in pool.map(run, blocks):
                at = tuple(int(v) * B for v in b)
                if d is not None:
                    grid.copyFromArray(d, ijk=at)
                elif inside:
                    grid.fill(at, tuple(v + B - 1 for v in at), -4 * h, True)
        P, quads = grid.convertToQuads(0.0)
        P = P.astype(np.float64) * h + lo
        return P.astype(F32), quads.astype(np.int32)


# ------------------------------------------------------------------------------------------ Colour
def rgb(r, g, b):
    """sRGB 0..255 to linear."""
    c = np.array((r, g, b), float) / 255
    return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92).astype(F32)


class Paint:
    """The colour, roughness and glow of each vertex, laid coat over coat."""

    def __init__(self, P, N):
        self.P, self.N, n = P, N, len(P)
        self.x, self.y, self.z = P.T
        self.color = np.zeros((n, 3), F32)
        self.rough = np.full(n, 0.7, F32)
        self.glow = np.zeros(n, F32)
        self.metal = np.zeros(n, F32)

    def coat(self, mask, color, rough=None, metal=None):
        m = np.clip(mask, 0, 1).astype(F32)
        self.color += (np.asarray(color, F32) - self.color) * m[:, None]
        if rough is not None:
            self.rough += (F32(rough) - self.rough) * m
        if metal is not None:
            self.metal += (F32(metal) - self.metal) * m

    def shade(self, mask, factor):
        self.color *= (1 + (F32(factor) - 1) * np.clip(mask, 0, 1))[:, None]

    def n(self, f, octaves=3, seed=0):
        return fbm(self.x, self.y, self.z, f, octaves, seed)

    def r(self, f, octaves=2, seed=0, warp=0.0):
        return ridge(self.x, self.y, self.z, f, octaves, seed, warp)

    def near(self, c, r, soft=0.5, seed=0, ragged=0.25):
        """1 inside of an ellipsoid, with a ragged edge."""
        r = (r, r, r) if np.isscalar(r) else r
        q = np.sqrt(sum(((p - F32(o)) / F32(s)) ** 2 for p, o, s in zip((self.x, self.y, self.z), c, r)))
        q = q + ragged * self.n(7, 3, seed)
        return 1 - smooth(1 - soft, 1, q)
