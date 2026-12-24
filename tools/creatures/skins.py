"""The body of the game (src/shared/Body.lua): 15 clean blocks, with a skin that is drawn in their texture.

Everything is drawn at rest, in studs: `h` across the face of a block (arms and legs: from their middle,
outwards at the front; the head: along its curve) and `z` up from the ground. The front is -Y.
"""
import math

import numpy as np

from kit import F32, Paint, V, fbm, noise, rgb, ridge, smooth

SIDES = (("Right", -1), ("Left", 1))
# centre, half size: those of the animator's files.
PARTS = {"UpperTorso": ((0, 0, 3.2), (1, 0.5, 0.8)), "LowerTorso": ((0, 0, 2.2), (1, 0.5, 0.2)), "Head": ((0, 0, 4.5), (0.6, 0.6, 0.6))}
for _n, _s in SIDES:
    PARTS.update({_n + "UpperArm": ((1.5 * _s, 0, 3.369), (0.5, 0.5, 0.584)), _n + "LowerArm": ((1.5 * _s, 0, 2.776), (0.493, 0.492, 0.526)), _n + "Hand": ((1.5 * _s, 0, 2.15), (0.485, 0.485, 0.15)),
                  _n + "UpperLeg": ((0.5 * _s, 0, 1.579), (0.5, 0.5, 0.608)), _n + "LowerLeg": ((0.5 * _s, 0, 0.799), (0.493, 0.492, 0.597)), _n + "Foot": ((0.5 * _s, 0, 0.15), (0.485, 0.485, 0.15))})
NAMES = list(PARTS)
FRONT, BACK, OUT, IN, TOP, BOTTOM = range(6)
TORSO, HEAD, RARM, LARM, RLEG, LLEG = range(6)
ARMS, LEGS = (RARM, LARM), (RLEG, LLEG)
BEVEL = 0.055
R_HEAD, ROUND = 0.6, 0.2


def limb(part):
    if part == "Head":
        return HEAD
    if "Torso" in part:
        return TORSO
    return (RARM if "Arm" in part or "Hand" in part else RLEG) + (1 if part.startswith("Left") else 0)


# ------------------------------------------------------------------------------------------------ Shape
def _axes(face):
    """Normal, and where u and v of the face go."""
    return {FRONT: (V(0, -1, 0), V(1, 0, 0), V(0, 0, 1)), BACK: (V(0, 1, 0), V(-1, 0, 0), V(0, 0, 1)), OUT: (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)),
            IN: (V(-1, 0, 0), V(0, -1, 0), V(0, 0, 1)), TOP: (V(0, 0, 1), V(1, 0, 0), V(0, 1, 0)), BOTTOM: (V(0, 0, -1), V(1, 0, 0), V(0, -1, 0))}[face]


def _box_at(half, face, u, v):
    """Places and normals of a block with round edges. u, v: studs from the middle of the face. OUT is +X here."""
    n, a, b = _axes(face)
    h = np.asarray(half, float)
    q = n * h + u[..., None] * a + v[..., None] * b
    r = min(BEVEL, h.min() * 0.6)
    c = np.clip(q, -(h - r), h - r)
    d = q - c
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    return c + d * r, d


def _head_at(face, u, v):
    if face in (TOP, BOTTOM):
        s = 1 if face == TOP else -1
        return np.stack([u, v * s, np.full(u.shape, R_HEAD * s)], -1), np.broadcast_to(V(0, 0, s), u.shape + (3,)).copy()
    a = u / R_HEAD
    L, half = ROUND * math.pi / 2, R_HEAD - ROUND
    t = np.clip((np.abs(v) - half) / ROUND, 0, math.pi / 2) * np.sign(v)
    r = R_HEAD - ROUND + ROUND * np.cos(t)
    z = np.clip(v, -half, half) + ROUND * np.sin(t)
    out = np.stack([np.sin(a), -np.cos(a)], -1)
    return np.concatenate([out * r[..., None], z[..., None]], -1), np.concatenate([out * np.cos(t)[..., None], np.sin(t)[..., None]], -1)


def faces(part):
    """[(face, half width, half height)] of a part."""
    if part == "Head":
        q = R_HEAD - ROUND
        return [(FRONT, math.pi * R_HEAD, q + ROUND * math.pi / 2), (TOP, q, q), (BOTTOM, q, q)]
    x, y, z = PARTS[part][1]
    return [(FRONT, x, z), (BACK, x, z), (OUT, y, z), (IN, y, z), (TOP, x, y), (BOTTOM, x, y)]


def surface(part, face, u, v):
    c, h = PARTS[part]
    P, N = _head_at(face, u, v) if part == "Head" else _box_at(h, face, u, v)
    return P + V(*c), N


def layout(size, pad=4):
    """Where each face goes in the texture: { (part, face) = (x, y, w, h) } in pixels, and pixels per stud."""
    items = [(p, f, a * 2, b * 2) for p in NAMES for f, a, b in faces(p)]
    items.sort(key=lambda q: -q[3])

    def pack(ppu):
        x = y = row = 0
        out = {}
        for p, f, a, b in items:
            w, h = int(round(a * ppu)), int(round(b * ppu))
            if x + w + 2 * pad > size:
                x, y, row = 0, y + row, 0
            if y + h + 2 * pad > size or w + 2 * pad > size:
                return None
            out[p, f] = (x + pad, y + pad, w, h)
            x, row = x + w + 2 * pad, max(row, h + 2 * pad)
        return out
    ppu = size / 6.0
    while pack(ppu) is None:
        ppu *= 0.99
    return pack(ppu), ppu


def body_mesh(part, rects, size, steps=2):
    """Vertices, normals, quads and the texture coordinates of each corner of a part."""
    P, N, Q, U, base = [], [], [], [], 0
    for face, a, b in faces(part):
        x, y, w, h = rects[part, face]
        if part == "Head" and face == FRONT:
            us = np.linspace(-a, a, 33)
            L = ROUND * math.pi / 2
            vs = np.concatenate([np.linspace(-b, -b + L, 5), np.linspace(b - L, b, 5)])
        elif part == "Head":                    # A disc.
            g = np.linspace(-np.pi, np.pi, 33)
            pu, pv = np.append(np.sin(g) * a, 0), np.append(-np.cos(g) * a * (1 if face == TOP else -1), 0)
            p, n = surface(part, face, pu, pv)
            i = np.arange(32)
            tri = np.stack([i, i + 1, i * 0 + 33, i * 0 + 33], 1) if face == TOP else np.stack([i, i + 1, i * 0 + 33, i * 0 + 33], 1)
            uv = np.stack([(x + (pu / a + 1) / 2 * w) / size, (y + (pv / a + 1) / 2 * h) / size], 1)
            P.append(p); N.append(n); Q.append(tri + base); U.append(uv)
            base += len(p)
            continue
        else:
            r = min(BEVEL, min(PARTS[part][1]) * 0.6)
            e = r - r * np.tan(np.linspace(math.pi / 4, 0, steps + 1))
            us = np.concatenate([-a + e, (a - e)[::-1]])
            vs = np.concatenate([-b + e, (b - e)[::-1]])
        gu, gv = np.meshgrid(us, vs, indexing="ij")
        p, n = surface(part, face, gu.ravel(), gv.ravel())
        m = len(vs)
        i, j = (q.ravel() for q in np.meshgrid(np.arange(len(us) - 1), np.arange(m - 1), indexing="ij"))
        Q.append(np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1], 1) + base)
        U.append(np.stack([(x + (gu.ravel() / a + 1) / 2 * w) / size, (y + (gv.ravel() / b + 1) / 2 * h) / size], 1))
        P.append(p); N.append(n)
        base += len(p)
    return np.concatenate(P), np.concatenate(N), np.concatenate(Q), np.concatenate(U)


# ----------------------------------------------------------------------------------------------- Drawing
class Skin(Paint):
    """The texture of a body, seen as places of it. Masks are arrays of 0..1, one number for each pixel."""

    def __init__(self, size=1024):
        self.size = size
        self.rects, self.ppu = layout(size)
        self.soft = 0.8 / self.ppu
        idx, Ps, Ns, Ls, Fs, Hs, E, Ps_, Ts = [], [], [], [], [], [], [], [], []
        self.where, base = {}, 0                # { (part, face) = (first pixel, last, wide, high) }
        pad = 4
        for (part, face), (x, y, w, h) in self.rects.items():
            a, b = next((a, b) for f, a, b in faces(part) if f == face)
            px, py = np.meshgrid(np.arange(x - pad, x + w + pad), np.arange(y - pad, y + h + pad))
            u = np.clip(((px + 0.5 - x) / w * 2 - 1), -1, 1).ravel() * a
            v = np.clip(((py + 0.5 - y) / h * 2 - 1), -1, 1).ravel() * b
            P, N = surface(part, face, u, v)
            idx.append((py * size + px).ravel())
            Ps.append(P); Ns.append(N)
            l = limb(part)
            n = len(u)
            t = np.stack([np.cos(u / R_HEAD), np.sin(u / R_HEAD), u * 0], 1) if part == "Head" and face == FRONT else np.broadcast_to(_axes(face)[1], P.shape)
            t = t - N * (t * N).sum(1, keepdims=True)
            Ts.append(t / np.linalg.norm(t, axis=1, keepdims=True))
            self.where[part, face] = (base, base + n) + px.shape[::-1]
            base += n
            Ls.append(np.full(n, l)); Fs.append(np.full(n, face)); Ps_.append(np.full(n, NAMES.index(part)))
            c = PARTS[part][0]
            if l == HEAD:
                hh = u
            elif l == TORSO:
                hh = P[:, 0] if face in (FRONT, BACK, TOP, BOTTOM) else P[:, 1]
            else:
                hh = (P[:, 0] - c[0]) * (1 if l in (LARM, LLEG) else -1) if face in (FRONT, BACK, TOP, BOTTOM) else P[:, 1]
            Hs.append(hh)
            E.append(np.minimum(a - np.abs(u), 9))
        P, N = np.concatenate(Ps).astype(F32), np.concatenate(Ns).astype(F32)
        super().__init__(P, N)
        self.idx, self.limb, self.face, self.part = np.concatenate(idx), np.concatenate(Ls), np.concatenate(Fs), np.concatenate(Ps_)
        # For arms and legs of the right side, OUT and IN are the other way round.
        swap = np.isin(self.limb, (RARM, RLEG)) & np.isin(self.face, (OUT, IN))
        self.face = np.where(swap, OUT + IN - self.face, self.face)
        self.h, self.edge = np.concatenate(Hs).astype(F32), np.concatenate(E).astype(F32)
        self.rough[:] = 0.8
        self.T = np.concatenate(Ts).astype(F32)
        self.bump = np.zeros((len(P), 3), F32)  # The relief of the cloth, as a normal.
        self.bump[:, 2] = 1
        self.high = np.zeros(len(P), F32)       # The relief that is drawn, in studs.

    # ---- Where.
    def on(self, limbs=None, faces=None, z=None):
        m = np.ones(len(self.x), F32)
        if limbs is not None:
            m *= np.isin(self.limb, np.atleast_1d(limbs))
        if faces is not None:
            m *= np.isin(self.face, np.atleast_1d(faces))
        if z is not None:
            m = m * self.step(self.z - F32(z[0])) * self.step(F32(z[1]) - self.z)
        return m

    def step(self, d):
        """0 to 1 as it goes over 0, as sharp as the pixels allow."""
        return np.clip(d / F32(self.soft) * 0.5 + 0.5, 0, 1)

    def box(self, h, z, w, t, r=0.0, tilt=0.0):
        """Middle, half its width and height."""
        a, b = self.h - F32(h), self.z - F32(z)
        if tilt:
            c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            a, b = a * c + b * s, b * c - a * s
        a, b = np.abs(a) - F32(w - r), np.abs(b) - F32(t - r)
        d = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - F32(r)
        return self.step(-d)

    def oval(self, h, z, w, t, rough=0.0, seed=0, f=9):
        q = np.sqrt(((self.h - F32(h)) / F32(w)) ** 2 + ((self.z - F32(z)) / F32(t)) ** 2)
        if rough:
            q = q + rough * noise(self.x, self.y, self.z, f, seed)
        return self.step((1 - q) * F32(min(w, t)))

    def poly(self, pts):
        """Inside of a shape with corners."""
        inside, best = np.zeros(len(self.h), bool), np.full(len(self.h), 9, F32)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            best = np.minimum(best, self._to(x0, y0, x1, y1))
            c = (self.z < y0) != (self.z < y1)
            if y0 != y1:
                inside ^= c & (self.h < (x1 - x0) * (self.z - y0) / (y1 - y0) + x0)
        return self.step(np.where(inside, best, -best))

    def _to(self, x0, y0, x1, y1):
        dx, dy = x1 - x0, y1 - y0
        a, b = self.h - F32(x0), self.z - F32(y0)
        t = np.clip((a * F32(dx) + b * F32(dy)) / F32(max(dx * dx + dy * dy, 1e-9)), 0, 1)
        return np.sqrt((a - t * F32(dx)) ** 2 + (b - t * F32(dy)) ** 2)

    def line(self, pts, w=0.012, taper=False):
        best = np.zeros(len(self.h), F32)
        n = len(pts) - 1
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            best = np.maximum(best, self.step(F32(w * (1 - 0.8 * i / n if taper else 1)) - self._to(*p, *q)))
        return best

    # ---- What.
    def fill(self, m, color, rough=None, metal=None):
        self.coat(m, rgb(*color) if not isinstance(color, np.ndarray) else color, rough, metal)

    def seam(self, m, pts, dark=0.55, stitch=True):
        """A seam: a dark line, with its stitches at one side."""
        self.shade(m * self.line(pts, 0.010), dark)
        if stitch:
            q = [(a + 0.030, b) if abs(pts[-1][0] - pts[0][0]) < abs(pts[-1][1] - pts[0][1]) else (a, b - 0.030) for a, b in pts]
            t = np.mod((self.h + self.z) * F32(16), 1.0) < 0.6
            self.shade(m * self.line(q, 0.006) * t, 1.35)

    def fabric(self, m, color, seed=0, folds=1.0, wear=0.5, dirt=0.4, along=False):
        """Cloth with soft painted folds: `along`, those of trousers."""
        c = rgb(*color)
        self.coat(m, c, 0.88, 0)
        self.shade(m * smooth(-0.1, 0.5, self.n(1.3, 3, seed)) * 0.5, 0.82)
        f = (3.6, 3.6, 0.9) if along else (1.5, 1.5, 3.0)
        a = noise(self.x + 0.35 * self.z * (not along), self.y, self.z, f, seed + 3)
        b = noise(self.x + 0.35 * self.z * (not along), self.y, self.z - F32(0.05), f, seed + 3)
        e = noise(self.x, self.y, self.z, (7, 7, 2) if along else (3.4, 3.4, 6.5), seed + 5)
        self.shade(m * folds * smooth(0.10, 0.75, -a + 0.25 * e), 0.66)
        self.shade(m * folds * smooth(0.15, 0.80, a + 0.25 * e), 1.28)
        self.shade(m * smooth(0.09, 0.0, self.edge) * 0.8, 0.84)
        self.shade(m * wear * smooth(0.25, 0.6, self.n(9, 3, seed + 7)) * 0.5, 1.22)
        w = fbm(self.x, self.y, self.z, 38, 1, seed + 9)            # The weave.
        self.shade(m * np.abs(w) * 0.5, 0.86)
        self.coat(m * dirt * smooth(0.05, 0.6, self.n(1.1, 4, seed + 11) + 0.10), rgb(74, 62, 48))

    def flesh(self, m, tone, dead=0.5, seed=0):
        """A natural skin: a tone, and how dead it is."""
        c = rgb(*tone)
        grey = np.full(3, c.mean(), F32) * np.array([0.98, 1.06, 0.90], F32)
        c = c + (grey - c) * F32(0.55 * dead)
        self.coat(m, c, 0.62, 0)
        self.shade(m * smooth(-0.1, 0.5, self.n(1.6, 3, seed + 1)) * 0.6, 0.86)
        self.shade(m * smooth(0.05, 0.5, self.n(2.4, 3, seed + 2)) * 0.5, 1.14)
        if dead:
            self.coat(m * dead * 0.45 * smooth(0.10, 0.5, self.n(2.0, 3, seed + 3)), c * np.array([0.72, 0.62, 0.74], F32))
            v = self.r((2.6, 2.6, 1.8), 2, seed + 6, 0.14)
            self.coat(m * dead * 0.40 * smooth(0.955, 0.99, v), c * np.array([0.48, 0.45, 0.55], F32))
        self.shade(m * smooth(0.10, 0.0, self.edge) * 0.7, 0.88)

    def hand(self, tone_shade=0.62):
        """Fingers, at the end of the arms."""
        m = self.on(ARMS, (FRONT, BACK, OUT, IN))
        out = self.on(ARMS, (OUT, IN))
        for h in (-0.245, 0.0, 0.245):
            self.shade(out * self.line([(h, 1.9), (h, 2.21)], 0.011), tone_shade)
        self.shade(self.on(ARMS, FRONT) * self.line([(-0.16, 1.9), (-0.16, 2.16), (-0.30, 2.27)], 0.011), tone_shade)
        self.shade(m * smooth(2.12, 1.98, self.z) * 0.5, 0.80)

    def hem(self, limbs, z, depth=0.05, faces=(FRONT, BACK, OUT, IN), stitch=True):
        """The end of a sleeve: a shadow under it, and a stitched border."""
        m = self.on(limbs, faces)
        self.shade(m * smooth(z - 0.075, z, self.z) * (self.z < z), 0.62)
        self.shade(m * (self.z >= z) * self.step(F32(0.013) - np.abs(self.z - F32(z + depth))), 0.66)
        self.shade(m * (self.z >= z) * smooth(z + 0.022, z, self.z), 1.25)

    def holes(self, m, amount, seed=0, f=1.7):
        """Where the cloth is torn. Draw what is under it with this mask, and then its border with `torn`."""
        q = fbm(self.x, self.y, self.z, f, 3, seed) + 0.10 * noise(self.x, self.y, self.z, 11, seed + 4)
        return m * self.step((q - F32(0.56 - 0.35 * amount)) * 0.5), q - F32(0.56 - 0.35 * amount)

    def torn(self, m, q):
        self.shade(m * (q < 0) * smooth(-0.045, -0.0, q), 1.28)
        self.shade(m * (q > 0) * smooth(0.09, 0.0, q), 0.50)

    def boots(self, high=0.62, color=(70, 52, 40), limbs=LEGS, laces=True):
        m = self.on(limbs, None, (-1, high))
        self.fill(m, color, 0.55)
        self.shade(m * smooth(0.0, 0.5, self.n(3, 3, 31)), 0.75)
        self.shade(m * smooth(0.2, 0.5, self.n(6, 3, 33)) * 0.6, 1.35)
        self.fill(self.on(limbs, None, (-1, 0.085)), (32, 30, 29), 0.9)
        self.shade(self.on(limbs, None, (0.085, 0.11)), 0.55)
        f = self.on(limbs, FRONT)
        self.shade(f * self.line([(-0.36, 0.11), (-0.33, 0.26), (0.33, 0.26), (0.36, 0.11)], 0.012), 0.55)
        self.shade(self.on(limbs, None, (high - 0.10, high)), 0.80)
        self.shade(self.on(limbs, (FRONT, BACK, OUT, IN)) * self.step(F32(0.010) - np.abs(self.z - F32(high - 0.10))), 0.55)
        if laces:
            for i, z in enumerate(np.arange(0.32, high - 0.12, 0.075)):
                self.fill(f * self.line([(-0.12, z), (0.12, z + 0.03)], 0.012), (150, 140, 118), 0.8)

    def belt(self, z=2.24, color=(54, 40, 30), buckle=(178, 144, 78), t=0.065):
        m = self.on(TORSO, (FRONT, BACK, OUT, IN), (z - t, z + t))
        self.fill(m, color, 0.5)
        self.shade(self.on(TORSO, (FRONT, BACK, OUT, IN)) * self.step(F32(0.008) - np.abs(np.abs(self.z - F32(z)) - F32(t - 0.018))), 1.5)
        self.shade(self.on(TORSO, (FRONT, BACK, OUT, IN), (z - t - 0.05, z - t)), 0.68)
        f = self.on(TORSO, FRONT)
        self.fill(f * self.box(0, z, 0.105, 0.078, 0.02), buckle, 0.35, 0.7)
        self.fill(f * self.box(0, z, 0.065, 0.042, 0.01), color, 0.5, 0)
        self.fill(f * self.box(0.02, z, 0.05, 0.010), buckle, 0.35, 0.7)
        for x in (-0.62, 0.62, -0.30, 0.30):
            self.fill(self.on(TORSO, (FRONT, BACK)) * self.box(x, z, 0.030, t + 0.02, 0.01), (60, 52, 44))

    def blood(self, m, fresh=0.6):
        wet = 0.60 + 0.40 * smooth(-0.35, 0.35, self.n(4.5, 3, 90))        # The cloth shows through it.
        self.coat(smooth(0.0, 0.5, m) * 0.72 * wet, rgb(82, 24, 18), 0.6)
        self.coat(smooth(0.55, 1.0, m) * 0.80 * wet, rgb(78, 9, 8), 0.6 - 0.25 * fresh)

    def splat(self, m, h, z, r, run=0.0, seed=0):
        """A stain of blood, with what runs down from it."""
        q = np.sqrt((self.h - F32(h)) ** 2 + (self.z - F32(z)) ** 2) / F32(r) + 0.55 * noise(self.h, self.h * 0, self.z, 5.5 / max(r, 0.2) * 0.3, seed) + 0.22 * noise(self.h, self.h * 0, self.z, 17, seed + 1)
        out = smooth(1.08, 0.70, q)
        dots = noise(self.h, self.h * 0, self.z, 15, seed + 2)
        out = np.maximum(out, smooth(0.70, 0.78, dots) * smooth(1.9, 1.2, q) * 0.9)
        if run:
            col = noise(self.h, self.h * 0, self.h * 0, 9, seed + 3)
            low = z - r * 0.5 - run * smooth(-0.1, 0.8, col)
            out = np.maximum(out, smooth(0.12, 0.30, col) * (np.abs(self.h - F32(h)) < r * 0.85) * self.step(self.z - low) * (self.z < z))
        self.blood(m * out)

    def bite(self, m, h, z, r, seed=0):
        """An open wound, drawn."""
        self.coat(m * self.oval(h, z, r * 1.5, r * 1.35, 0.30, seed, 5) * 0.75, rgb(92, 40, 48))
        self.coat(m * self.oval(h, z, r * 1.08, r, 0.35, seed, 7), rgb(50, 10, 10), 0.55)
        self.coat(m * self.oval(h, z + 0.01, r * 0.86, r * 0.76, 0.35, seed, 7), rgb(112, 26, 22), 0.5)
        inner = m * self.oval(h, z, r * 0.80, r * 0.70, 0.35, seed, 7)
        self.coat(inner * smooth(0.80, 0.97, self.r((9, 9, 5), 2, seed, 0.06)) * 0.8, rgb(60, 9, 9))
        self.coat(inner * smooth(0.15, 0.5, self.n(8, 2, seed + 3)) * 0.5, rgb(150, 58, 46))

    # ---- The face: `h` along the curve of the head, its middle at z = 4.5.
    def eyes(self, color=(255, 200, 60), glow=1.3, w=0.085, t=0.060, slant=20, z=4.63, x=0.215, socket=0.75, tone=(52, 34, 34), sides=(-1, 1)):
        f = self.on(HEAD, FRONT)
        for s in sides:
            self.coat(f * smooth(1.0, 0.25, np.sqrt(((self.h - x * s) / 0.20) ** 2 + ((self.z - z) / 0.155) ** 2) + 0.12 * self.n(5, 2, 3)) * socket, rgb(*tone))
            c, q = math.cos(math.radians(slant * s)), math.sin(math.radians(slant * s))
            a, b = (self.h - F32(x * s)), (self.z - F32(z))
            v = b * c - a * q
            u = a * c + b * q
            lid = np.sqrt((u / F32(w)) ** 2 + ((v + F32(t * 0.35)) / F32(t * 1.25)) ** 2)
            m = f * self.step((1 - lid) * F32(t)) * self.step(F32(t * 0.42) - v)
            self.coat(f * smooth(1.7, 0.9, lid) * 0.35 * (glow > 0), rgb(*color))
            self.coat(f * self.step((1.28 - lid) * F32(t)) * self.step(F32(t * 0.72) - v), rgb(16, 11, 11), 0.6)
            self.coat(m, rgb(*color), 0.3)
            self.coat(m * smooth(0.75, 0.2, lid), np.minimum(rgb(*color) * 1.3 + 0.05, 1))
            self.glow = np.maximum(self.glow, m * F32(glow))
            self.shade(f * self.line([((x - 0.13) * s, z + 0.045), (x * s, z + 0.105), ((x + 0.14) * s, z + 0.155)], 0.017), 0.45)
            for i, (dx, dz, l) in enumerate(((0.12, 0.02, 0.16), (0.09, -0.08, 0.13), (0.02, -0.10, 0.12))):     # Cracks round it.
                p = [((x + dx) * s, z + dz), ((x + dx + 0.45 * l) * s, z + dz + (0.3 if i == 0 else -0.45) * l), ((x + dx + 0.6 * l) * s, z + dz + (0.8 if i == 0 else -1.0) * l)]
                self.shade(f * self.line(p, 0.0085, True), 0.42)

    def mouth(self, h=0.0, z=4.28, w=0.17, t=0.075, sad=0.35, teeth=5, seed=0, tooth=(204, 188, 148)):
        """Open, torn at its edges, with some teeth left."""
        f = self.on(HEAD, FRONT)
        a = self.h - F32(h)
        b = self.z - F32(z) + F32(sad) * a * a / F32(w)
        q = np.sqrt((a / F32(w)) ** 2 * 0.9 + (b / F32(t)) ** 2) + 0.20 * noise(self.h, self.h * 0, self.z, 15, seed)
        self.coat(f * smooth(1.75, 0.95, q) * 0.45, rgb(58, 34, 34))
        m = f * self.step((1 - q) * F32(t))
        self.coat(m, rgb(20, 10, 10), 0.5)
        rng = np.random.default_rng(seed)
        for i, x in enumerate(np.linspace(-0.74, 0.74, teeth)):
            for up in (1, -1):
                if rng.random() < (0.22 if up > 0 else 0.5):
                    continue
                l = t * rng.uniform(0.40, 0.68) * (1 if up > 0 else 0.75)
                k = self.step(F32(w / teeth * 0.56) - np.abs(a - F32(x * w + 0.01 * up))) * self.step(up * b - F32(t - l) * np.sqrt(np.maximum(1 - (a / w) ** 2, 0)) + 0.012)
                self.coat(m * k, rgb(*tooth) * F32(rng.uniform(0.6, 1.0)), 0.4)

    def human_face(self, eye=(40, 30, 28)):
        f = self.on(HEAD, FRONT)
        for s in (-1, 1):
            self.coat(f * self.oval(0.20 * s, 4.61, 0.055, 0.095), rgb(*eye), 0.3)
            self.coat(f * self.oval(0.20 * s + 0.018, 4.65, 0.016, 0.024), rgb(236, 232, 226), 0.3)
            self.shade(f * self.line([(0.11 * s, 4.775), (0.20 * s, 4.80), (0.30 * s, 4.775)], 0.020), 0.45)
        self.shade(f * self.line([(-0.12, 4.325), (-0.05, 4.305), (0.06, 4.305), (0.13, 4.33)], 0.013), 0.42)

    # ---- To files.
    def charts(self, a, f):
        """f(picture) for each face, laid out as one."""
        out = np.empty_like(a)
        for b, e, w, h in self.where.values():
            out[b:e] = f(a[b:e].reshape((h, w) + a.shape[1:])).reshape(a[b:e].shape)
        return out

    def blur(self, a, studs):
        """Three boxes, one after the other."""
        n = max(int(round(studs * self.ppu / 1.7)), 1)

        def one(m):
            for ax in (0, 1) * 3:
                q = np.moveaxis(m, ax, 0)
                c = np.cumsum(np.concatenate([np.repeat(q[:1], n + 1, 0), q, np.repeat(q[-1:], n, 0)]).astype(np.float64), 0)
                m = np.moveaxis(((c[2 * n + 1:] - c[:-2 * n - 1]) / (2 * n + 1)).astype(F32), 0, ax)
            return m
        return self.charts(a.astype(F32), one)

    def relief(self):
        """The normal of each pixel, with all that has been drawn."""
        g = np.zeros((len(self.high), 2), F32)
        for b, e, w, h in self.where.values():
            m = self.high[b:e].reshape(h, w)
            g[b:e] = np.stack([np.gradient(m, axis=1), np.gradient(m, axis=0)], -1).reshape(-1, 2) * F32(self.ppu)
        g = np.clip(g, -2.5, 2.5)
        n = np.stack([self.bump[:, 0] / self.bump[:, 2] - g[:, 0], self.bump[:, 1] / self.bump[:, 2] - g[:, 1], np.ones(len(g), F32)], 1)
        return n / np.linalg.norm(n, axis=1, keepdims=True)

    def image(self, what="color"):
        """(size, size, 3) or one number for each pixel; sRGB for the colour."""
        n = self.size * self.size
        if what == "color":
            c = np.clip(self.color, 0, 1)
            c = np.where(c > 0.0031308, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055, c * 12.92)
            out = np.zeros((n, 3), F32)
            out[self.idx] = c
            return out.reshape(self.size, self.size, 3)
        if what == "normal":
            out = np.full((n, 3), 0.5, F32)
            out[:, 2] = 1
            out[self.idx] = self.relief() * 0.5 + 0.5
            return out.reshape(self.size, self.size, 3)
        out = np.zeros(n, F32)
        out[self.idx] = getattr(self, what)
        return out.reshape(self.size, self.size)
