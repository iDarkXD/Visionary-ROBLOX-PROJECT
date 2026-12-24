"""A skin with matter: living or dead flesh, the clothes of the game over it, tears, dirt and blood, all with their relief.

What is drawn has a colour, a shine and a height (`high`, in studs), from which the normal map comes.
"""
import math

import numpy as np

import wear
from kit import F32, fbm, noise, rgb, ridge, smooth
from skins import ARMS, BACK, BOTTOM, FRONT, HEAD, IN, LARM, LEGS, LLEG, NAMES, OUT, RARM, RLEG, TOP, TORSO, Skin

AROUND = (FRONT, BACK, OUT, IN)
CLOTH = 0.030                                   # How much the clothes stand out of the skin.
lerp = lambda a, b, t: a + (b - a) * t


class Body(Skin):
    # ---- Layers: to go back to what was under.
    def snap(self):
        return [a.copy() for a in (self.color, self.rough, self.metal, self.glow, self.bump, self.high)]

    def back(self, was, m):
        """What was there before, where the mask says."""
        m = np.clip(m, 0, 1).astype(F32)
        for a, b in zip((self.color, self.rough, self.metal, self.glow, self.bump, self.high), was):
            a += (b - a) * (m if a.ndim == 1 else m[:, None])

    def rise(self, m, h):
        self.high += np.clip(m, 0, 1).astype(F32) * F32(h)

    def groove(self, m, dark=0.6, deep=0.008):
        self.shade(m, dark)
        self.rise(m, -deep)

    # ---- Flesh.
    def flesh(self, m, tone, dead=0.5, seed=0, veins=1.0):
        c = rgb(*tone)
        grey = np.full(3, c.mean(), F32) * np.array([1.0, 1.04, 0.88], F32)
        c = c + (grey - c) * F32(0.50 * dead)
        self.coat(m, c, 0.52, 0)
        self.bump += (np.array([0, 0, 1], F32) - self.bump) * np.clip(m, 0, 1)[:, None]
        big, mid = self.n(1.5, 3, seed + 1), self.n(5, 3, seed + 2)
        self.shade(m * smooth(-0.1, 0.5, big) * 0.7, 0.80)
        self.shade(m * smooth(0.05, 0.5, -big) * 0.6, 1.16)
        self.coat(m * smooth(0.0, 0.6, mid) * 0.30, c * np.array([1.05, 0.72, 0.68], F32))       # Blotches of blood under it.
        self.coat(m * smooth(0.05, 0.6, -mid) * 0.30, c * np.array([0.86, 0.94, 0.80], F32))
        if dead:
            livid = smooth(0.05, 0.45, self.n(2.1, 4, seed + 3))
            self.coat(m * dead * 0.55 * livid, c * np.array([0.60, 0.48, 0.60], F32))
            self.coat(m * dead * 0.35 * smooth(0.15, 0.5, self.n(3.1, 3, seed + 4)), c * np.array([0.85, 0.92, 0.55], F32))
        pores = noise(self.x, self.y, self.z, 62, seed + 7)
        fine = self.r((13, 13, 13), 1, seed + 8, 0.02)
        self.shade(m * smooth(0.1, 0.8, pores) * 0.6, 0.86)
        self.shade(m * smooth(0.88, 1.0, fine) * 0.35, 0.80)
        self.high += m * (-0.0016 * pores - 0.0030 * smooth(0.86, 1.0, fine) + 0.006 * mid + 0.012 * big).astype(F32)
        self.rough += m * (0.10 * mid - 0.05 * pores).astype(F32)
        if veins:
            v = smooth(0.945, 0.992, self.r((2.3, 2.3, 1.5), 2, seed + 6, 0.13))
            self.coat(m * v * veins * (0.18 + 0.50 * dead), c * np.array([0.42, 0.40, 0.52], F32))
            self.rise(m * v * veins, 0.006)
        self.shade(m * smooth(0.12, 0.0, self.edge) * 0.8, 0.86)

    def hands(self, nails=(120, 100, 80), dirt=0.6):
        """Fingers and thumbs, at the end of the arms."""
        side = self.on(ARMS, (OUT, IN))
        for h in (-0.245, 0.0, 0.245):
            l = side * self.line([(h, 1.9), (h, 2.24)], 0.016)
            self.shade(side * np.clip(self.line([(h, 1.9), (h, 2.24)], 0.05), 0, 1) * 0.5, 0.80)
            self.groove(l, 0.42, 0.020)
        for h in (-0.37, -0.12, 0.12, 0.37):
            for z in (2.24, 2.13):              # Knuckles.
                k = self.on(ARMS, OUT) * smooth(1, 0.2, np.sqrt(((self.h - h) / 0.10) ** 2 + ((self.z - z) / 0.035) ** 2))
                self.rise(k, 0.012); self.shade(k * 0.5, 1.18)
            n = self.on(ARMS, OUT) * self.box(h, 2.045, 0.062, 0.034, 0.02)
            self.coat(n, rgb(*nails), 0.35)
            self.rise(n, 0.008)
        thumb = [(-0.17, 1.9), (-0.17, 2.18), (-0.33, 2.30)]
        self.groove(self.on(ARMS, FRONT) * self.line(thumb, 0.016), 0.42, 0.020)
        end = self.on(ARMS, AROUND + (BOTTOM,))
        self.coat(end * smooth(2.40, 2.0, self.z + 0.12 * self.n(5, 3, 61)) * dirt * 0.7, rgb(62, 46, 36))

    # ---- Clothes.
    def wear(self, piece, tint=None, skip=(), flat=None, where=None, variant=None, dark=1.0):
        """A piece of the game. tint: {part of the name of a material: its colour}; flat: a plain colour, with only the relief of the piece."""
        d = wear.project(self, piece, variant, tuple(skip))
        names = [str(n) for n in d["names"]]
        col = np.stack([wear.tint_of(n) for n in names])
        for k, c in (tint or {}).items():
            for i, n in enumerate(names):
                if k in n:
                    col[i] = rgb(*c)
        ok = np.array([not any(s in n for s in skip) for n in names])
        hit, mat = d["hit"].astype(bool), d["mat"]
        m = (hit & ok[mat]).astype(F32)
        if where is not None:
            m = m * where
        base = d["base"].astype(F32)
        out = d["out"].astype(F32)
        if flat is not None:                    # Its shadows, without what is printed on it.
            main = np.array(["Main" in n for n in names])[mat] & hit
            o = np.where(hit, np.clip(out, -0.05, 0.2), 0.06).astype(F32)
            deep = o - self.blur(o, 0.09)
            up = d["normal"][:, 1].astype(F32)
            s = np.clip(0.80 + deep * 7 + up * 0.12, 0.30, 1.08)
            base = np.where(main[:, None], s[:, None], base)
            for i, n in enumerate(names):
                if "Main" in n:
                    col[i] = rgb(*flat)
        self.coat(m, base * col[mat] * F32(dark))
        self.rough += (d["rough"].astype(F32) - self.rough) * m
        self.metal += (d["metal"].astype(F32) - self.metal) * m
        self.glow *= 1 - m
        self.bump += (d["normal"].astype(F32) - self.bump) * m[:, None]
        self.high += (F32(CLOTH) - self.high) * m
        # The ends of the blocks, that are seen when a joint bends.
        for i, part in enumerate(NAMES):
            own = self.part == i
            side, ends = own & np.isin(self.face, AROUND), own & np.isin(self.face, (TOP, BOTTOM))
            if part != "Head" and side.any() and m[side].mean() > 0.55:
                e = ends & (m < 0.5)
                self.color[e] = np.median(self.color[side & (m > 0.5)], 0) * 0.7
                self.rough[e] = 0.85
                m[e] = 1
        return m

    def weave(self, m, f=60, amount=0.10):
        """Threads, for the cloth that is drawn."""
        a, b = np.mod((self.h + self.z) * F32(f), 1) - 0.5, np.mod((self.h - self.z) * F32(f), 1) - 0.5
        self.shade(m * (np.abs(a) < 0.18) * amount * 4, 0.80)
        self.high += (m * 0.0012 * (np.cos(a * 6.283) + 0.4 * np.cos(b * 6.283))).astype(F32)

    def sew(self, m, pts, light=1.5, w=0.007):
        """Stitches."""
        s = m * self.line(pts, w) * (np.mod((self.h * 1.0 + self.z * 1.02) * F32(17), 1) < 0.62)
        self.shade(s, light)
        self.rise(s, 0.004)
        self.rise(m * self.line(pts, w * 2.4), -0.004)

    def tear(self, was, where, amount, seed=0, f=1.8, q=None):
        """Torn cloth: what was under it, a shadow and loose threads. Returns the hole."""
        if q is None:
            q = fbm(self.x, self.y, self.z, f, 3, seed) - F32(0.56 - 0.36 * amount)
        thread = noise(self.x * F32(34), self.y * F32(34), self.z * F32(5), 1, seed + 4) if seed % 2 else noise(self.x * F32(5), self.y * F32(5), self.z * F32(34), 1, seed + 4)
        q = q + F32(0.05) * noise(self.x, self.y, self.z, 11, seed + 5)
        hole = where * self.step((q - 0.045 * np.maximum(thread, 0)) * 0.45)
        self.shade(where * smooth(-0.10, 0.0, q) * smooth(0.0, 0.5, thread) * 0.7, 1.5)         # Worn, pale threads at the edge.
        self.back(was, hole)
        self.shade(hole * smooth(0.13, 0.0, q), 0.38)
        return hole

    def ends(self, was, limbs, z, amp=0.14, seed=0):
        """The cloth ends there, in tatters."""
        q = z + F32(amp) * noise(self.x, self.y, self.z * 0, 3.2, seed) + F32(amp * 0.6) * noise(self.x, self.y, self.z * 0, 9, seed + 1) - self.z
        return self.tear(was, self.on(limbs), 0, seed, q=q)

    # ---- Dirt and blood.
    def grime(self, m, amount=0.5, seed=60, color=(58, 47, 35)):
        a = self.n(1.4, 4, seed)
        self.coat(m * amount * smooth(-0.05, 0.55, a) * 0.75, rgb(*color), 0.85)
        self.coat(m * amount * smooth(0.18, 0.50, self.n(7, 3, seed + 1)) * smooth(-0.3, 0.3, a) * 0.6, rgb(*color) * 0.6, 0.9)
        self.shade(m * amount * smooth(0.10, 0.0, self.edge) * 0.5, 0.75)
        low = self.on(LEGS) * smooth(1.05, 0.0, self.z + 0.40 * self.n(2.6, 3, seed + 2))
        self.coat(m * low * min(amount * 1.6, 1) * 0.8, rgb(66, 54, 40), 0.92)

    def blood(self, m, fresh=0.6):
        m = np.clip(m, 0, 1)
        dry = 0.55 + 0.45 * smooth(-0.35, 0.35, self.n(4.5, 3, 90))
        self.coat(smooth(0.0, 0.45, m) * 0.80 * dry, rgb(86, 20, 14), 0.62)
        self.coat(smooth(0.50, 0.95, m) * 0.92 * dry, rgb(58, 6, 5), 0.62 - 0.36 * fresh)
        self.rise(smooth(0.55, 0.9, m) * dry * fresh, 0.006)

    def bite(self, m, h, z, r, seed=0):
        """An open wound."""
        d = np.sqrt((self.h - F32(h)) ** 2 + (self.z - F32(z)) ** 2) / F32(r)
        d = d + 0.35 * noise(self.x, self.y, self.z, 1.6 / r, seed) + 0.12 * noise(self.x, self.y, self.z, 5 / r, seed + 1)
        self.coat(m * smooth(1.75, 1.0, d) * 0.75, rgb(96, 34, 42))
        self.rise(m * smooth(1.35, 1.0, d), 0.018)
        i = m * smooth(1.04, 0.94, d)
        fiber = self.r((8, 8, 3.2), 2, seed + 2, 0.05)
        self.coat(i, rgb(104, 20, 16), 0.24, 0)
        self.bump += (np.array([0, 0, 1], F32) - self.bump) * i[:, None]
        self.coat(i * smooth(0.55, 0.15, fiber) * 0.8, rgb(150, 46, 34))
        self.coat(i * smooth(0.80, 0.98, fiber) * 0.9, rgb(36, 5, 5))
        self.coat(i * smooth(0.30, 0.55, self.n(6, 3, seed + 3)) * 0.6, rgb(190, 142, 92))     # Fat.
        self.coat(m * smooth(0.80, 0.98, d) * (d < 1.06) * 0.9, rgb(34, 6, 6))
        self.high += (i * (-0.050 * smooth(1.0, 0.6, d) - 0.014 * smooth(0.5, 1.0, fiber))).astype(F32)

    def bones(self, m, pts, r=0.035):
        """A bone that shows, along some points."""
        d = np.full(len(self.h), 9, F32)
        for p, q in zip(pts, pts[1:]):
            d = np.minimum(d, self._to(*p, *q))
        k = np.clip(1 - (d / F32(r)) ** 2, 0, 1)
        a = m * self.step(F32(r) - d)
        self.shade(m * smooth(r * 2.2, r, d) * (1 - a), 0.45)
        self.coat(a, rgb(196, 176, 136) * (0.45 + 0.65 * np.sqrt(k))[:, None], 0.45)
        self.coat(a * smooth(0.0, 0.5, self.n(6, 3, 77)) * 0.5, rgb(104, 46, 32))
        self.high += (a * 0.05 * np.sqrt(k)).astype(F32)

    # ---- The face.
    def features(self, tone, dead=1.0, seed=0, eyes=0.215, z=4.63):
        """Sockets, brows, cheeks and the wrinkles of a face that has dried up."""
        f = self.on(HEAD, FRONT)
        for s in (-1, 1):
            e = np.sqrt(((self.h - eyes * s) / 0.165) ** 2 + ((self.z - z) / 0.125) ** 2) + 0.10 * self.n(6, 2, seed)
            self.rise(f * smooth(1.25, 0.2, e), -0.045 * dead)
            self.shade(f * smooth(1.25, 0.45, e) * dead, 0.62)
            self.coat(f * smooth(1.5, 0.5, e) * 0.45 * dead, rgb(84, 38, 44))
            brow = f * smooth(1, 0.1, np.sqrt(((self.h - 0.21 * s) / 0.19) ** 2 + ((self.z - (z + 0.13) - 0.25 * (self.h * s - 0.21)) / 0.055) ** 2))
            self.rise(brow, 0.030 * dead); self.shade(brow * 0.6, 1.18)
            cheek = f * smooth(1, 0.1, np.sqrt(((self.h - 0.34 * s) / 0.16) ** 2 + ((self.z - 4.43) / 0.075) ** 2))
            self.rise(cheek, 0.022 * dead); self.shade(cheek * 0.5, 1.15)
            hollow = f * smooth(1, 0.1, np.sqrt(((self.h - 0.36 * s) / 0.14) ** 2 + ((self.z - 4.27) / 0.11) ** 2))
            self.rise(hollow, -0.022 * dead); self.shade(hollow * dead, 0.72)
            for p in ([(0.08, z + 0.03), (0.10, z - 0.10), (0.21, z - 0.21), (0.27, z - 0.34)], [(0.16, z - 0.12), (0.26, z - 0.13), (0.35, z - 0.09)], [(0.35, z + 0.02), (0.42, z + 0.05), (0.48, z + 0.03)], [(0.35, z - 0.02), (0.43, z - 0.04)],
                      [(0.04, z + 0.12), (0.055, z + 0.20), (0.04, z + 0.27)]):
                q = [(a * s, b) for a, b in p]
                self.shade(f * self.line(q, 0.030) * 0.35 * dead, 0.80)
                self.groove(f * self.line(q, 0.009, True) * dead, 0.50, 0.010)
        for i in range(3):                      # The forehead.
            y = z + 0.215 + 0.062 * i
            self.groove(f * self.line([(-0.26 + 0.03 * i, y), (-0.1, y + 0.018), (0.1, y + 0.012), (0.25 - 0.02 * i, y - 0.006)], 0.007) * dead * 0.8, 0.66, 0.008)

    def eyes(self, color=(255, 196, 52), glow=1.2, w=0.088, t=0.062, slant=20, z=4.63, x=0.215, sides=(-1, 1)):
        f = self.on(HEAD, FRONT)
        for s in sides:
            c, q = math.cos(math.radians(slant * s)), math.sin(math.radians(slant * s))
            a, b = self.h - F32(x * s), self.z - F32(z)
            u, v = a * c + b * q, b * c - a * q
            lid = np.sqrt((u / F32(w)) ** 2 + ((v + F32(t * 0.35)) / F32(t * 1.25)) ** 2)
            cut = F32(t * 0.42) - v
            self.coat(f * smooth(2.0, 1.0, lid) * 0.30 * (glow > 0), rgb(*color) * 0.8)
            self.coat(f * self.step((1.30 - lid) * F32(t)) * self.step(F32(t * 0.75) - v), rgb(20, 9, 9), 0.3)
            m = f * self.step((1 - lid) * F32(t)) * self.step(cut)
            r = np.sqrt((u / F32(t * 0.95)) ** 2 + ((v + F32(t * 0.15)) / F32(t * 0.95)) ** 2)
            self.coat(m, rgb(*color) * 0.62, 0.15)
            self.coat(m * smooth(0.95, 0.45, r), np.minimum(rgb(*color) * 1.25 + 0.03, 1))
            self.coat(m * smooth(0.90, 1.0, self.r((10, 10, 10), 1, 5, 0.04)) * smooth(0.5, 1.1, r) * 0.7, rgb(120, 20, 10))
            self.coat(m * smooth(0.30, 0.20, r) * 0.55, rgb(*color) * 0.25)
            self.bump += (np.array([0, 0, 1], F32) - self.bump) * m[:, None]
            self.high += (m * 0.028 * np.sqrt(np.clip(1.05 - lid ** 2, 0, 1))).astype(F32)
            self.glow = np.maximum(self.glow * (1 - m), m * F32(glow) * (0.35 + 0.65 * smooth(1.1, 0.3, r)))
            self.rise(f * smooth(0.028, 0.0, np.abs(v - F32(t * 0.52))) * (np.abs(u) < w * 1.2), 0.016)

    def mouth(self, h=0.0, z=4.27, w=0.18, t=0.080, sad=0.35, teeth=6, seed=0, tooth=(196, 174, 128), gore=True, ragged=0.20):
        f = self.on(HEAD, FRONT)
        a = self.h - F32(h)
        b = self.z - F32(z) + F32(sad) * a * a / F32(w)
        q = np.sqrt((a / F32(w)) ** 2 * 0.9 + (b / F32(t)) ** 2) + ragged * noise(self.h, self.h * 0, self.z, 15, seed) + 0.4 * ragged * noise(self.h, self.h * 0, self.z, 40, seed + 1)
        self.shade(f * smooth(2.1, 1.0, q) * 0.8, 0.55)
        lip = f * smooth(1.42, 1.18, q) * smooth(0.95, 1.08, q)
        self.coat(lip * 0.85, rgb(112, 34, 32) if gore else rgb(96, 62, 58), 0.32 if gore else 0.5)
        self.rise(lip, 0.016)
        m = f * self.step((1 - q) * F32(t))
        self.coat(m, rgb(22, 7, 7), 0.4)
        self.rise(m, -0.040)
        gum = m * smooth(0.62, 0.92, q)
        self.coat(gum * 0.8, rgb(104, 30, 32) if gore else rgb(82, 48, 50), 0.25)
        rng = np.random.default_rng(seed)
        for x in np.linspace(-0.78, 0.78, teeth):
            for up in (1, -1):
                if rng.random() < (0.16 if up > 0 else 0.42):
                    continue
                l, k, tw = t * rng.uniform(0.62, 0.98) * (1 if up > 0 else 0.7), rng.uniform(0.6, 1.0), w / teeth * rng.uniform(0.72, 0.90)
                cx = a - F32(x * w + 0.012 * rng.uniform(-1, 1)) - b * F32(rng.uniform(-0.15, 0.15))
                root = F32(t) * np.sqrt(np.maximum(1 - (a / w) ** 2 * 0.9, 0))
                d = np.maximum(np.abs(cx) - F32(tw) * (0.80 + 0.2 * smooth(0, l, root - up * b)), root - up * b - F32(l))
                c = m * self.step(-d)
                self.coat(c, rgb(*tooth) * F32(k) * (0.55 + 0.45 * np.clip(-d / (tw * 0.6), 0, 1))[:, None], 0.25)
                self.coat(c * smooth(l * 0.55, 0.0, root - up * b) * 0.8, rgb(92, 48, 26))
                self.high += (c * (0.034 + 0.016 * np.clip(-d / (tw * 0.6), 0, 1))).astype(F32)


# ------------------------------------------------------------------------------------------ Extra pieces
class Extra:
    """Small meshes over the body, made of rows of points, with a texture of their own."""

    def __init__(self, name, part, kind="bone", size=512, rough=0.6):
        self.name, self.part, self.kind, self.size, self.r, self.g = name, part, kind, size, rough, []

    def add(self, rows, colors, glow=None, closed=True, caps=True):
        rows = np.asarray(rows, float)
        colors = np.asarray(colors, float)
        if colors.ndim == 2:
            colors = np.repeat(colors[:, None], rows.shape[1], 1)
        glow = np.zeros(rows.shape[:2]) if glow is None else np.asarray(glow, float)
        if closed:
            rows, colors, glow = (np.concatenate([a, a[:, :1]], 1) for a in (rows, colors, glow))
        self.g.append((rows, colors, glow, caps))
        return self

    def build(self):
        """Vertices, quads, places in the texture and its pictures."""
        n, s = len(self.g), self.size
        P, Q, U, base = [], [], [], 0
        col, glow = np.zeros((s, s, 3), F32), np.zeros((s, s), F32)
        cols = max(1, int(math.ceil(math.sqrt(n / 2)))) if n > 1 else 1
        lines = int(math.ceil(n / cols))
        for k, (p, c, g, caps) in enumerate(self.g):
            r, m = p.shape[:2]
            x0, x1 = (k % cols) * s // cols, (k % cols + 1) * s // cols
            y0, y1 = (k // cols) * s // lines, (k // cols + 1) * s // lines
            gy, gx = np.meshgrid(np.linspace(-0.02, 1.02, y1 - y0) * (r - 1), np.linspace(-0.01, 1.01, x1 - x0) * (m - 1), indexing="ij")
            i, j = np.clip(gy.astype(int), 0, r - 2), np.clip(gx.astype(int), 0, m - 2)
            a, b = np.clip(gy - i, 0, 1), np.clip(gx - j, 0, 1)
            mix = lambda t, e: (t[i, j] * (1 - a)[e] * (1 - b)[e] + t[i + 1, j] * a[e] * (1 - b)[e] + t[i, j + 1] * (1 - a)[e] * b[e] + t[i + 1, j + 1] * a[e] * b[e])
            col[y0:y1, x0:x1] = mix(c, (..., None))
            glow[y0:y1, x0:x1] = mix(g, ...)
            fy, fx = (np.arange(r) / (r - 1) + 0.0192) / 1.0400, (np.arange(m) / (m - 1) + 0.0098) / 1.0200
            uv = np.stack(np.meshgrid((x0 + fx * (x1 - x0)) / s, (y0 + fy * (y1 - y0)) / s), -1).reshape(-1, 2)
            ii, jj = (q.ravel() for q in np.meshgrid(np.arange(r - 1), np.arange(m - 1), indexing="ij"))
            q = np.stack([ii * m + jj, ii * m + jj + 1, (ii + 1) * m + jj + 1, (ii + 1) * m + jj], 1)
            pts = [p.reshape(-1, 3)]
            extra = r * m
            qs = [q]
            if caps:
                for e in (0, r - 1):
                    pts.append(p[e].mean(0)[None]); uv = np.concatenate([uv, uv[e * m + m // 2][None]])
                    f = np.stack([np.arange(m - 1) + e * m + 1, np.arange(m - 1) + e * m, np.full(m - 1, extra), np.full(m - 1, extra)], 1)
                    qs.append(f if e == 0 else f[:, [1, 0, 2, 3]])
                    extra += 1
            P.append(np.concatenate(pts)); Q.append(np.concatenate(qs) + base); U.append(uv)
            base += extra
        v, u = np.meshgrid(np.arange(s) / s, np.arange(s) / s, indexing="ij")
        u, v, o = u.astype(F32).ravel(), v.astype(F32).ravel(), np.zeros(s * s, F32)
        rough = np.full(s * s, self.r, F32)
        if self.kind == "hair":
            a = noise(u * 150, v * 5 + 0.5 * noise(u * 9, v * 3, o, 1, 3), o, 1, 1) + 0.6 * noise(u * 60, v * 3, o, 1, 2)
            h = 0.0030 * a
            f = 1 + 0.55 * a + 0.25 * noise(u * 14, v * 2, o, 1, 4)
            rough = 0.55 - 0.12 * a
        elif self.kind == "flesh":
            a, b, w = fbm(u, v, o, 9, 4, 1), noise(u, v, o, 90, 2), smooth(0.90, 0.99, ridge(u, v, o, (7, 7, 1), 2, 3, 0.10))
            h = 0.010 * a + 0.0026 * b + 0.006 * w
            f = (1 + 0.75 * a + 0.18 * b) * (1 - 0.45 * w)
            rough = 0.44 + 0.25 * a
        else:
            a, b = fbm(u * 3, v, o, 7, 4, 1), smooth(0.965, 0.995, ridge(u, v, o, (13, 9, 1), 1, 2, 0.12)) * smooth(0.0, 0.3, fbm(u, v, o, 5, 2, 6))
            c = noise(u * 70, v * 6, o, 1, 8)
            h = 0.007 * a - 0.006 * b + 0.0014 * c
            f = (1 + 0.60 * a + 0.12 * noise(u, v, o, 120, 3) + 0.22 * c) * (1 - 0.55 * b)
            rough = self.r + 0.25 * a
        h = h.reshape(s, s)
        g = np.stack([-np.gradient(h, axis=1), -np.gradient(h, axis=0), np.full((s, s), 0.0045, F32)], -1)
        g /= np.linalg.norm(g, axis=-1, keepdims=True)
        c = np.clip(col * np.clip(f, 0.25, 1.9).reshape(s, s, 1), 0, 1)
        c = np.where(c > 0.0031308, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055, c * 12.92)
        return np.concatenate(P), np.concatenate(Q), np.concatenate(U), dict(color=c.astype(F32), normal=(g * 0.5 + 0.5).astype(F32), rough=np.clip(rough, 0.05, 1).reshape(s, s), glow=glow, metal=np.zeros((s, s), F32))
