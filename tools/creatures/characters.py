"""The zombies and the phases of the mutation of the players: the block body of the game (skins.py), living or dead skin and the clothes of the game (body.py).

Each one is a function (K, gore) that paints and returns its extra pieces: Extra objects, or ("mesh", piece of the game, part, options).
Without gore there is no blood, no open flesh and no bone: only dead skin, dirt and torn cloth.
"""
import math

import numpy as np

from body import AROUND, Extra, lerp
from kit import F32, V, noise, rgb, ridge, smooth, unit
from skins import ARMS, BACK, BOTTOM, FRONT, HEAD, IN, LARM, LEGS, LLEG, OUT, RARM, RLEG, SIDES, TOP, TORSO

FACES = (FRONT, BACK)


# ------------------------------------------------------------------------------------------ Extra pieces
def hair(color, low, seed=0, out=0.050, top=5.1, lock=0.020):
    """A skin over the head, whose lower edge is low(angle); angle 0 is the front."""
    n = 64
    a = np.linspace(-np.pi, np.pi, n, endpoint=False)
    rng = np.random.default_rng(abs(seed))
    z0 = np.array([low(t) for t in a]) + rng.uniform(-0.035, 0.035, n)
    w = 0.5 + 0.5 * np.sin(np.arange(n) * 2 * np.pi / 6.4 + 1.5 * np.sin(np.arange(n) * 0.7 + seed))
    c, r = rgb(*color), 0.24
    rows, cols = [], []

    def ring(rad, z, f):
        rows.append(np.stack([np.sin(a) * rad, -np.cos(a) * rad, z + 0 * a], 1))
        cols.append(c[None] * (np.zeros(n) + f)[:, None])
    R = 0.6 + out + lock * w
    ring(0.60, z0 + 0.03, 0.35)
    ring(R - 0.012, z0, 0.60)
    for k in np.linspace(0.15, 1, 6):
        ring(R, z0 + (top - 0.2 - z0) * k, 0.80 + 0.25 * k)
    for t in (22, 45, 68, 86):
        q = math.radians(t)
        ring((R - r + r * math.cos(q)) if t < 80 else 0.12, top - 0.2 + (0.2 + out) * math.sin(q), 1.1)
    return Extra("Hair", "Head", "hair").add(rows, cols)


def short(front=4.86, back=4.32, wide=0.8, wave=0.05, f=9):
    return lambda t: back + (front - back) * float(smooth(wide + 0.45, wide, abs(t))) + wave * math.sin(t * f)


def tube(E, pts, r, color, n=8, flat=1.0, glow=None):
    """r and colour for each point, or one for all."""
    pts = np.asarray(pts, float)
    r = np.broadcast_to(np.asarray(r, float), len(pts))
    color = np.asarray(color, float)
    color = np.repeat(color[None], len(pts), 0) if color.ndim == 1 else color
    rows = []
    for i, p in enumerate(pts):
        d = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        a = np.cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)); a = a / np.linalg.norm(a)
        b = np.cross(d, a)
        g = np.arange(n) / n * 2 * np.pi
        rows.append(p + (np.cos(g)[:, None] * a + np.sin(g)[:, None] * b * flat) * r[i])
    return E.add(rows, color, None if glow is None else np.repeat(np.asarray(glow, float)[:, None], n, 1))


def spike(E, p, d, r=0.09, bend=(0, 0, 0), color=(196, 178, 142), root=(104, 60, 46)):
    p, d, bend = V(*p), V(*d), V(*bend)
    t = np.array([-0.12, 0.05, 0.35, 0.7, 1.0])
    c = rgb(*root) + (rgb(*color) - rgb(*root)) * smooth(0.0, 0.5, t)[:, None]
    return tube(E, [p + d * k + bend * k * k for k in t], r * np.array([1.15, 1.0, 0.72, 0.38, 0.04]), c)


def lump(E, c, n, r, color, tip=None, glow=0.0, flat=0.55):
    """A swelling of the skin, never quite round."""
    c, n = V(*c), V(*n) / np.linalg.norm(n)
    a = np.cross(n, (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0)); a /= np.linalg.norm(a)
    b, m = np.cross(n, a), 18
    g = np.arange(m) / m * 2 * np.pi
    rng = np.random.default_rng(int(abs(c[0] * 971 + c[2] * 577 + c[1] * 331) * 10))
    p = rng.uniform(0, 6.28, 4)
    side = 1 + 0.13 * np.sin(g + p[0]) + 0.10 * np.sin(2 * g + p[1]) + 0.05 * np.sin(5 * g + p[2])
    lean = (a * math.cos(p[3]) + b * math.sin(p[3])) * r * 0.16
    tip = color if tip is None else tip
    rows, cols, gl = [], [], []
    for w, h, k in ((1.30, -0.10, 0), (1.16, 0.04, 0), (1.0, 0.20, 0.10), (0.92, 0.45, 0.30), (0.76, 0.72, 0.55), (0.52, 0.91, 0.80), (0.24, 0.99, 1.0), (0.05, 1.0, 1.0)):
        dent = 1 + 0.07 * np.sin(3 * g + p[1] + 4 * h) * (h > 0.1)
        rows.append(c + lean * max(h, 0) + (n * r * flat * h)[None] * (np.zeros(m) + dent)[:, None] + (np.cos(g)[:, None] * a + np.sin(g)[:, None] * b) * (r * w * side)[:, None])
        q = k ** 1.6
        cols.append(rgb(*color) * (0.45 + 0.55 * min(max(h, 0) * 4, 1)) * (1 - q) + rgb(*tip) * q)
        gl.append(np.full(m, glow * k ** 3))
    return E.add(rows, cols, gl)


def plate(E, c, n, down, w, h, thick, color, edge=None, bow=0.25, lift=0.0, point=0.4, seed=0):
    """A plate of horn or bone, with hard edges, a ridge and chips: middle, where it looks, which way is down, half its width and height."""
    c, n = V(*c), unit(V(*n))
    d = V(*down) - n * np.dot(V(*down), n)
    d = unit(d)
    a = np.cross(d, n)
    rng = np.random.default_rng(abs(seed))
    edge = np.asarray(color) * 0.45 if edge is None else edge
    x = np.array([-1, -0.86, -0.45, -0.10, 0.10, 0.45, 0.86, 1, 0.6, 0, -0.6])
    y = np.array([0.0, 0.62, 0.86, 1.16, 1.16, 0.86, 0.62, 0.0, -0.30, -0.30, -0.30])
    chip = np.concatenate([rng.uniform(-0.10, 0.10, 8), np.zeros(3)])
    thick = thick * 0.72
    rows, cols = [], []
    for k, t, f in ((0.0, 0.25, 0.80), (0.05, 0.75, 0.90), (0.22, 1.0, 1.0), (0.50, 1.0, 1.0), (0.76, 1.0, 1.0), (0.93, 0.95, 1.0), (1.0, 0.20, 0.97)):
        wide = w * f * (1 - point * max(0, (k - 0.40) / 0.60) ** 1.6) * (1 + 0.06 * rng.uniform(-1, 1) * (k > 0.1))
        px = x * wide
        out = y * thick * t - bow * (px / w) ** 2 * w * 0.5 + lift * k ** 1.3
        dz = (k * 2 - 1) * h + (chip * h * 1.3 - np.abs(x) * h * 0.30 * (point > 0.3)) * smooth(0.6, 1.0, k)
        rows.append(c + dz[:, None] * d + px[:, None] * a + out[:, None] * n)
        base = rgb(*color) * rng.uniform(0.85, 1.1) * (0.40 + 0.60 * float(smooth(0.0, 0.45, k)))
        q = np.array([0.55, 0, 0, 0, 0, 0, 0, 0.55, 1, 1, 1])
        ring = base * (1 - q)[:, None] + rgb(*edge) * q[:, None]
        ring[[1, 6]] = np.minimum(base * 1.45, 1)               # Worn at the edges and along the ridge.
        ring[[3, 4]] = np.minimum(base * 1.30, 1)
        if k > 0.9:
            ring[:8] = np.minimum(base * 1.5, 1) if k < 1 else rgb(*edge)
        cols.append(ring)
    return E.add(rows, cols)


def blade(length=1.0, color=(206, 194, 168)):
    """The sword that comes out of the back of the left hand, along the forearm."""
    top, tip = 2.90, 2.90 - lerp(1.35, 2.55, length)
    rows, cols, glow = [], [], []
    for k in np.linspace(0, 1, 22):
        w = lerp(0.12, 0.17, length) + 0.10 * length * math.sin(min(k * 1.5, 1) * math.pi * 0.5)
        if k > 0.62:
            w *= max(1 - ((k - 0.62) / 0.38) ** 1.5, 0.02)
        t = 0.066 * (1 - 0.55 * k) + 0.004
        y, z, x = -0.06 * math.sin(k * 2.6) + 0.10 * k * k, top + (tip - top) * k, 2.06
        saw = 1 + 0.10 * (abs((k * 11) % 1 - 0.3)) * (0.15 < k < 0.8)
        rows.append([(x - t, y - w * 0.25, z), (x, y - w, z), (x + t, y - w * 0.25, z), (x + t * 0.5, y + 0.02, z), (x + t, y + w * 0.35, z), (x, y + w * 0.9 * saw, z), (x - t, y + w * 0.35, z), (x - t * 0.5, y + 0.02, z)])
        c = rgb(96, 30, 28) + (rgb(*color) - rgb(96, 30, 28)) * float(smooth(0.08, 0.45, k))
        ring = np.repeat(c[None], 8, 0)
        ring[[1, 5]] = np.minimum(c * 1.3, 1)
        ring[[3, 7]] = rgb(150, 30, 18) * (1.0 - 0.6 * k)
        cols.append(ring)
        g = np.zeros(8); g[[3, 7]] = 1.3 * (1 - k) ** 1.2
        glow.append(g)
    return Extra("Blade", "LeftHand", "bone", rough=0.36).add(rows, cols, glow)


def sheath(size=1.0):
    """What the sword comes out of: two ridges of flesh at the back of the forearm."""
    E = Extra("Sheath", "LeftLowerArm", "flesh")
    for s in (-1, 1):
        for j, (o, z0, z1) in enumerate(((0.235, 3.28, 2.14), (0.33, 3.05, 2.35))):
            k = np.linspace(0, 1, 9)
            r = (0.105 if j == 0 else 0.060) * size * np.sin(np.pi * np.clip(k, 0.04, 0.96)) ** 0.6
            tube(E, np.stack([2.0 + 0.3 * r, s * (o + 0.02 * np.sin(k * 9)), z0 + (z1 - z0) * k], 1), r, rgb(118, 44, 40)[None] * (0.7 + 0.5 * np.sin(k * 14)[:, None] ** 2))
    return E


# ------------------------------------------------------------------------------------------------ Clothes
TEE = dict(skip=("Pens", "Metal", "Card"))


def neck(K, was, depth=0.27):
    """A round neck."""
    d = 1 - np.sqrt((K.h / F32(0.37)) ** 2 + ((K.z - F32(4.05)) / F32(depth)) ** 2)
    f = K.on(TORSO, FRONT)
    K.shade(f * smooth(-0.22, -0.02, d) * (d < 0), 0.80)
    K.sew(f, [(0.41 * math.sin(a), 4.05 - (depth + 0.04) * math.cos(a)) for a in np.linspace(-1.3, 1.3, 14)], 0.7)
    K.back(was, f * K.step(d * 0.3))
    K.shade(f * K.step(d * 0.3) * smooth(0.25, 0.0, d), 0.5)


def tie(K, color):
    f = K.on(TORSO, FRONT)
    for p, c in (([(-0.045, 3.67), (0.065, 3.67), (0.075, 2.80), (-0.045, 2.62), (-0.150, 2.80)], 1.0), ([(-0.085, 3.84), (0.105, 3.84), (0.07, 3.66), (-0.05, 3.66)], 1.2)):
        m = f * K.poly(p)
        K.shade(f * K.poly([(a + 0.03, b - 0.04) for a, b in p]), 0.45)
        K.back((np.repeat((rgb(*color) * c)[None], len(K.x), 0).astype(F32), np.full(len(K.x), 0.5, F32), K.metal * 0, K.glow * 0, np.array([[0, 0, 1]], F32) + 0 * K.bump, np.full(len(K.x), 0.055, F32)), m)
        K.shade(m * (np.mod((K.h + K.z) * F32(9), 1.0) < 0.16), 1.9)
        K.shade(m * smooth(0.0, 0.6, noise(K.h * 9, K.z * 2, K.h * 0, 1, 5)), 0.62)
        K.shade(m * K.line(p + p[:1], 0.016), 0.6)
        K.weave(m, 44, 0.12)


def patch(K, m, h, z, w, t, color):
    """A piece of cloth sewn over another."""
    a = m * K.box(h, z, w, t, 0.02)
    K.shade(m * K.box(h, z - 0.015, w + 0.02, t + 0.02, 0.03), 0.6)
    K.coat(a, rgb(*color), 0.9)
    K.rise(a, 0.010)
    K.weave(a, 40, 0.12)
    K.shade(a * smooth(0, 0.5, K.n(4, 3, 9)), 0.75)
    e = 0.03
    K.sew(a, [(h - w + e, z - t + e), (h + w - e, z - t + e), (h + w - e, z + t - e), (h - w + e, z + t - e), (h - w + e, z - t + e)], 1.7)


def mess(K, seed, face=True, chest=0.28, arms=0.32):
    """The blood of one that has eaten."""
    f = K.on(TORSO, FRONT)
    if face:
        K.splat(K.on(HEAD, FRONT), 0.02, 4.12, 0.18, 0.10, seed)
    if chest:
        K.splat(f, 0.04, 3.74, chest, 0.60, seed + 1)
    if arms:
        K.splat(K.on(ARMS, AROUND), 0.0, 2.10, arms, 0.0, seed + 2)
        K.blood(K.on(ARMS, BOTTOM) * smooth(-0.1, 0.35, K.n(2.4, 3, seed + 3)))


def bare_feet(K, nails=(64, 50, 40)):
    f = K.on(LEGS, FRONT)
    for i, h in enumerate((-0.40, -0.22, -0.02, 0.18, 0.38)):
        if i:
            K.groove(f * K.line([(h - 0.10, -0.1), (h - 0.10, 0.20)], 0.015), 0.42, 0.018)
        n = f * K.box(h, 0.085, 0.052, 0.040, 0.02)
        K.coat(n, rgb(*nails), 0.4)
        K.rise(n, 0.008)


# ------------------------------------------------------------------------------------------------ Zombies
def oficinista(K, gore=True):
    """The common zombie: he was on his way to the office."""
    tone = (200, 152, 118)
    K.flesh(K.on(), tone, 0.75)
    K.hands()
    was = K.snap()
    K.wear("FlannelShirt", flat=(176, 180, 180), tint={"Buttons": (120, 116, 106)})
    tie(K, (122, 30, 34))
    under = K.snap()
    K.wear("DressPants")
    K.wear("DressShoes", tint={"Main": (54, 34, 24), "Laces": (30, 22, 18)})
    K.grime(K.on(TORSO) + K.on(ARMS) + K.on(LEGS), 0.55)
    K.tear(was, K.on(RARM, AROUND) * smooth(2.55, 2.65, K.z) * smooth(3.95, 3.85, K.z), 0.52, 21)
    K.tear(was, K.on(TORSO, FACES) * (K.z < 3.4) * (K.z > 2.42) * (np.abs(K.x) > 0.25), 0.42, 23)
    K.tear(was, K.on(LLEG, AROUND) * (K.z < 1.6) * (K.z > 0.35), 0.55, 25)
    K.ends(was, LARM, 2.84, 0.16, 4)
    K.features(tone, 1.0)
    K.eyes()
    if gore:
        mess(K, 5)
        K.bite(K.on(LARM, FRONT), 0.06, 2.62, 0.15, 8)
        K.bite(K.on(TORSO, FRONT), 0.60, 2.86, 0.17, 12)
        K.splat(K.on(TORSO, FRONT), 0.60, 2.70, 0.24, 0.35, 9)
    K.mouth(0.0, 4.27, seed=3, gore=gore)
    return [hair((58, 40, 28), short(), 2)]


def granjero(K, gore=True):
    """From the farms round the town: overalls over a checked shirt."""
    tone, blue = (142, 98, 68), (62, 82, 112)
    K.flesh(K.on(), tone, 0.55, 40)
    K.hands((96, 78, 60))
    was = K.snap()
    K.wear("FlannelShirt", dark=0.80)
    shirt = K.snap()
    K.wear("DressPants", flat=blue, skip=("Belt", "Metal", "Buttons"))
    f, b = K.on(TORSO, FRONT), K.on(TORSO, BACK)
    bib = [(-0.52, 3.50), (0.52, 3.50), (0.62, 2.95), (1.05, 2.62), (1.05, 1.9), (-1.05, 1.9), (-1.05, 2.62), (-0.62, 2.95)]
    rear = [(-0.30, 3.30), (0.30, 3.30), (1.05, 2.62), (1.05, 1.9), (-1.05, 1.9), (-1.05, 2.62)]
    w = np.maximum(np.maximum(f * K.poly(bib), b * K.poly(rear)), K.on(TORSO, (OUT, IN), (1.9, 2.62)))
    low = np.maximum(f * K.poly([(x * 1.04, z + 0.03 - (0.05 if i in (0, 1) else 0)) for i, (x, z) in enumerate(bib)]), b * K.poly(rear))
    for s in (-1, 1):
        for g, p in ((f, [(0.42 * s, 3.45), (0.50 * s, 4.1)]), (b, [(0.18 * s, 3.25), (0.50 * s, 4.1)])):
            low = np.maximum(low, g * K.line([(x + 0.02, z) for x, z in p], 0.13))
            w = np.maximum(w, g * K.line(p, 0.10))
        w = np.maximum(w, K.on(TORSO, TOP) * K.step(0.10 - np.abs(K.x - 0.50 * s)))
    K.shade(low * (1 - w), 0.42)
    a = noise(K.x + 0.35 * K.z, K.y, K.z, (1.5, 1.5, 3.2), 46)
    K.coat(w, rgb(*blue) * (0.80 + 0.45 * a)[:, None], 0.86, 0)
    K.bump += (np.array([0, 0, 1], F32) - K.bump) * w[:, None]
    K.high += (0.055 + 0.030 * a - K.high) * w
    denim = np.maximum(w, K.on(LEGS) + K.on(TORSO, None, (0, 2.4)))
    K.weave(denim, 46, 0.14)
    K.shade(denim * smooth(0.0, 0.5, noise(K.h * 30, K.z * 3, K.y, 1, 47)) * 0.5, 1.35)
    K.shade(denim * smooth(0.55, 0.1, np.sqrt((K.h / 0.42) ** 2 + ((K.z - 1.35) / 0.6) ** 2)) * K.on(LEGS, FRONT) * 0.7, 1.45)
    e = [(x * 0.95, z - 0.04) for x, z in bib[:4]] + [(-0.98, 2.60), (-0.59, 2.93), (-0.494, 3.46)]
    K.sew(f, e[:4], 2.2)
    K.sew(f, e[4:], 2.2)
    K.sew(f, [(-0.494, 3.46), (0.494, 3.46)], 2.2)
    K.sew(f + b, [(-1, 2.44), (1, 2.44)], 2.2)
    K.groove(f + b, 1, 0)
    K.groove((f + b) * K.line([(-1, 2.41), (1, 2.41)], 0.012), 0.55, 0.012)
    m = f * K.box(0, 3.16, 0.27, 0.18, 0.02)
    K.shade(f * K.box(0, 3.145, 0.30, 0.20, 0.03) * (1 - m), 0.55)
    K.rise(m, 0.012)
    K.sew(f, [(-0.24, 3.32), (-0.24, 3.01), (0.24, 3.01), (0.24, 3.32)], 2.2)
    K.sew(f, [(-0.26, 3.30), (0.26, 3.30)], 2.2)
    for s in (-1, 1):                           # Brass.
        K.shade(f * K.box(0.43 * s, 3.405, 0.095, 0.095, 0.02), 0.45)
        m = f * K.box(0.43 * s, 3.42, 0.078, 0.078, 0.02) * (1 - K.box(0.43 * s, 3.42, 0.046, 0.040, 0.01))
        o = f * K.oval(0.82 * s, 2.53, 0.038, 0.038)
        K.shade(f * K.oval(0.83 * s, 2.515, 0.05, 0.05), 0.5)
        K.coat(np.maximum(m, o), rgb(172, 132, 66), 0.34, 0.9)
        K.rise(np.maximum(m, o), 0.022)
    patch(K, K.on(RLEG, FRONT), 0.02, 1.12, 0.27, 0.22, (104, 88, 66))
    K.wear("HunterBoots")
    K.grime(K.on(TORSO) + K.on(ARMS) + K.on(LEGS), 0.75, 64)
    K.tear(was, K.on(LARM, AROUND) * (K.z > 2.45), 0.50, 51)
    K.tear(was, K.on(RARM, AROUND) * (K.z > 2.45), 0.34, 53)
    K.tear(was, K.on(LLEG, AROUND) * (K.z < 1.95) * (K.z > 0.72), 0.45, 55)
    K.features(tone, 1.0, 3)
    K.eyes(slant=16)
    if gore:
        mess(K, 11, chest=0.26)
        K.bite(K.on(LARM, OUT), 0.0, 3.35, 0.19, 14)
    K.mouth(0.02, 4.27, 0.19, 0.088, 0.45, 6, 9, gore=gore)
    return [("mesh", "HunterHat", "Head", dict(tint={"Main": (112, 92, 62)}))]


def enfermera(K, gore=True):
    """From the hospital: the last to leave it."""
    tone = (214, 166, 136)
    K.flesh(K.on(), tone, 0.85, 90)
    K.hands()
    was = K.snap()
    K.wear("ScrubPants")
    K.wear("ScrubTop")
    K.wear("Clogs", tint={"Main": (176, 178, 172)})
    K.grime(K.on(TORSO) + K.on(ARMS) + K.on(LEGS), 0.5, 94)
    K.tear(was, K.on(TORSO, FACES) * (K.z < 3.2) * (K.z > 2.45), 0.44, 91)
    K.tear(was, K.on(RLEG, AROUND) * (K.z < 1.9) * (K.z > 0.4), 0.55, 93)
    K.ends(was, LARM, 3.36, 0.14, 95)
    K.features(tone, 1.0, 9)
    K.eyes(slant=14)
    if gore:
        mess(K, 96, chest=0.30)
        K.bite(K.on(RARM, FRONT), 0.0, 2.86, 0.16, 97)
        K.splat(K.on(TORSO, FRONT), -0.5, 2.75, 0.30, 0.4, 98)
        K.splat(K.on(RLEG, FRONT), 0.0, 1.6, 0.24, 0.3, 99)
    K.mouth(0.0, 4.27, 0.17, 0.085, 0.35, 6, 15, gore=gore)
    c = (112, 62, 34)
    E = hair(c, lambda t: 3.99 + 0.86 * float(smooth(1.05, 0.62, abs(t - 0.12))) + 0.03 * math.sin(t * 11), 5, 0.06)
    tube(E, [(0, 0.60, 4.80), (0, 0.78, 4.78), (0, 0.90, 4.62), (0, 0.88, 4.36), (0, 0.80, 4.10)], [0.12, 0.17, 0.17, 0.12, 0.03], rgb(*c))
    return [E]


def semi(K, gore=True):
    """Half converted: the right side is still that of a person."""
    live, dead = (204, 152, 120), (150, 148, 112)
    K.flesh(K.on(), live, 0.0, 110, 0.3)
    was = K.snap()
    K.flesh(K.on(), dead, 0.9, 112, 1.6)
    side = K.x + 0.34 * K.n(3.0, 3, 113) + 0.10 * K.n(9, 2, 114)
    K.back(was, smooth(0.03, -0.03, side))
    edge = K.on((HEAD, TORSO)) * smooth(0.10, 0.0, np.abs(side))
    K.coat(edge * 0.55, rgb(112, 34, 44) if gore else rgb(110, 74, 74))
    v = smooth(0.93, 0.985, K.r((2.6, 2.6, 1.7), 2, 115, 0.15)) * smooth(-0.55, 0.0, side)
    K.coat(K.on((HEAD, TORSO, LARM)) * v * 0.8, rgb(66, 30, 50))
    K.rise(v, 0.007)
    K.hands(dirt=0.3)
    was = K.snap()
    K.wear("SoftshellJacket", tint={"Main": (78, 84, 62), "Trim": (44, 46, 38)})
    K.wear("DressPants", flat=(92, 84, 70))
    K.wear("PatrolBoots")
    K.grime(K.on(TORSO) + K.on(ARMS) + K.on(LEGS), 0.45, 116)
    K.ends(was, LARM, 3.30, 0.16, 117)
    K.tear(was, K.on(TORSO, FACES) * (K.x > 0.15) * (K.z > 2.45), 0.55, 119)
    K.tear(was, K.on(LLEG, AROUND) * (K.z < 1.9) * (K.z > 0.7), 0.55, 121)
    if gore:
        K.bite(K.on(LARM, FRONT), 0.0, 2.98, 0.14, 122)
        K.splat(K.on(TORSO, FRONT), 0.55, 3.3, 0.26, 0.4, 123)
    a = K.on(LARM, AROUND)                      # The bandage that did not help.
    for i in range(5):
        z = 2.34 + 0.095 * i + 0.05 * np.sin(K.h * 5 + i * 1.7) + 0.02 * K.n(3, 2, 124 + i)
        d = np.abs(K.z - z)
        K.shade(a * smooth(0.085, 0.055, d) * (d > 0.058), 0.45)
        m = a * K.step(0.058 - d)
        K.coat(m, rgb(178, 166, 140), 0.92)
        K.bump += (np.array([0, 0, 1], F32) - K.bump) * m[:, None]
        K.high += (0.045 + 0.004 * i - K.high) * m
        K.weave(m, 50, 0.2)
        K.shade(m * smooth(0.035, 0.058, d), 0.7)
        K.coat(m * smooth(0.0, 0.5, K.n(4, 3, 131)) * 0.55, rgb(112, 88, 58))
    if gore:
        K.blood(a * smooth(1.2, 0.5, np.sqrt((K.h / 0.26) ** 2 + ((K.z - 2.52) / 0.20) ** 2) + 0.4 * K.n(5, 3, 132)) * 0.8, 0.2)
    left = smooth(-0.05, 0.05, side)
    now = K.snap()
    K.features(dead, 1.0, 5)
    K.eyes(sides=(1,))
    K.mouth(0.0, 4.27, 0.18, 0.075, 0.30, 6, 21, gore=gore)
    K.back(now, 1 - left)
    f = K.on(HEAD, FRONT) * (1 - left)
    for g, c, r in ((K.oval(-0.205, 4.62, 0.074, 0.056), (214, 204, 192), 0.2), (K.oval(-0.205, 4.62, 0.042, 0.044), (74, 96, 104), 0.12), (K.oval(-0.205, 4.62, 0.020, 0.021), (10, 10, 12), 0.1), (K.oval(-0.190, 4.638, 0.010, 0.010), (240, 240, 236), 0.1)):
        K.coat(f * g, rgb(*c), r)
    K.groove(f * K.line([(-0.12, 4.60), (-0.16, 4.665), (-0.22, 4.682), (-0.285, 4.64)], 0.012), 0.35, 0.010)
    K.shade(f * K.line([(-0.13, 4.59), (-0.21, 4.555), (-0.28, 4.60)], 0.009), 0.55)
    K.coat(f * K.line([(-0.10, 4.755), (-0.20, 4.80), (-0.31, 4.765)], 0.024) * 0.85, rgb(52, 36, 26))
    K.groove(f * K.line([(-0.17, 4.285), (-0.06, 4.275), (0.05, 4.28)], 0.012), 0.40, 0.010)
    K.shade(f * K.line([(-0.15, 4.245), (-0.02, 4.235)], 0.022) * 0.5, 1.2)
    return [hair((52, 36, 26), short(4.86, 4.36, 0.85), 8)]


def corredor(K, gore=True):
    """The runner: all legs. What is left of a sports kit."""
    tone, raw = (186, 134, 104), (100, 32, 27) if gore else (112, 78, 66)
    K.flesh(K.on(), tone, 0.8, 140, 1.4)
    fiber = ridge(K.x, K.y, K.z, (7, 7, 1.5), 2, 141, 0.05)
    m = K.on(LEGS) * smooth(1.60, 1.45, K.z + 0.15 * K.n(2.5, 3, 142))      # Legs of bare muscle.
    m = np.maximum(m, K.on(ARMS) * smooth(2.75, 2.5, K.z + 0.25 * K.n(2.5, 3, 143)))
    K.coat(m, rgb(*raw), 0.30 if gore else 0.55)
    K.coat(m * smooth(0.55, 0.1, fiber) * 0.8, rgb(*raw) * 1.9)
    K.coat(m * smooth(0.80, 0.98, fiber) * 0.85, rgb(*raw) * 0.22)
    K.coat(m * smooth(0.25, 0.6, noise(K.x, K.y, K.z, (3, 3, 1), 144)) * 0.6, rgb(196, 168, 140) if gore else rgb(150, 122, 104))
    K.high += (m * (0.022 * (1 - fiber) - 0.010)).astype(F32)
    K.hands((40, 32, 28), 0.3)
    bare_feet(K, (40, 32, 28))
    was = K.snap()
    K.wear("ScrubPants", tint={"Main": (44, 46, 52), "Trim": (120, 120, 120), "Cord": (170, 170, 164)})
    for s in (0.40, 0.33):
        K.coat(K.on(LEGS, OUT) * K.line([(s - 0.36, 1.2), (s - 0.36, 2.2)], 0.020), rgb(190, 188, 182))
    K.wear("ScrubTop", tint={"Main": (142, 36, 32), "Trim": (96, 24, 22)}, where=K.on(TORSO), **TEE)
    f = K.on(TORSO, FRONT)
    for p in ([(-0.26, 3.36), (0.02, 3.36), (-0.14, 2.72)], [(0.14, 3.32), (0.26, 3.40), (0.26, 2.72)]):     # 71
        K.coat(f * K.line(p, 0.048), rgb(196, 188, 174), 0.8)
        K.rise(f * K.line(p, 0.048), 0.005)
    K.grime(K.on(TORSO) + K.on(ARMS) + K.on(LEGS), 0.6, 145)
    K.ends(was, LEGS, 1.42, 0.16, 146)
    K.tear(was, K.on(TORSO, FACES) * (K.z > 2.42), 0.50, 147)
    K.tear(was, K.on(TORSO, FACES + (OUT, IN, TOP)) * (np.abs(K.x) > 0.62) * (K.z > 3.0), 0, 149, q=np.abs(K.x) - 0.74 - 0.05 * (4 - K.z))
    K.features(tone, 1.25, 7)
    K.eyes((255, 150, 40), slant=26)
    if gore:
        mess(K, 150, arms=0.0)
        K.bones(K.on(LEGS, FRONT), [(-0.05, 1.05), (0.03, 0.75), (0.0, 0.42)], 0.050)
        K.bite(K.on(TORSO, FRONT), 0.52, 2.85, 0.15, 153)
    K.mouth(0.0, 4.25, 0.24, 0.115, 0.30, 8, 25, gore=gore)
    E = Extra("Claws", "x", "bone", rough=0.4)
    out = [hair((40, 30, 24), short(4.93, 4.55, 0.95, 0.06, 7), 4, 0.03, lock=0.012)]
    for n, s in SIDES:
        E = Extra("Claws" + n, n + "Hand", "bone", 256, 0.4)
        for y in (-0.36, -0.12, 0.12, 0.36):
            spike(E, (1.5 * s + 0.36 * s, y, 2.02), (0.05 * s, -0.04, -0.36), 0.055, (-0.10 * s, 0, 0), (88, 74, 58), (44, 28, 24))
        out.append(E)
    return out


def explosivo(K, gore=True):
    """It bursts: a fireman full of gas and pus."""
    tone = (168, 150, 98)
    K.flesh(K.on(), tone, 0.8, 160, 1.6)
    heat = K.on(TORSO, FRONT) * smooth(1.05, 0.3, np.sqrt((K.x / 0.75) ** 2 + ((K.z - 3.15) / 0.75) ** 2))
    cr = smooth(0.86, 0.98, K.r((3.2, 3.2, 3.2), 2, 161, 0.10))
    K.coat(heat * 0.6, rgb(176, 104, 40))
    K.coat(heat * cr, rgb(255, 176, 52), 0.3)
    K.glow = np.maximum(K.glow, heat * cr * 1.1)
    K.hands()
    was = K.snap()
    K.wear("FirefighterPants")
    K.wear("FirefighterJacket")
    K.wear("RubberBoots", tint={"Main": (44, 42, 40)})
    K.grime(K.on(TORSO) + K.on(ARMS) + K.on(LEGS), 0.7, 162, (40, 34, 28))
    d = np.sqrt((K.h / F32(0.62)) ** 2 + ((K.z - F32(3.15)) / F32(0.72)) ** 2) + 0.30 * K.n(2.6, 3, 163)
    K.tear(was, K.on(TORSO, FRONT), 0, 165, q=0.55 * (0.95 - d))
    K.tear(was, K.on(LARM, AROUND) * (K.z > 2.5), 0.60, 167)
    K.tear(was, K.on(RLEG, AROUND) * (K.z > 0.8) * (K.z < 1.9), 0.45, 169)
    K.features(tone, 1.0, 11)
    K.eyes((255, 170, 40), slant=12)
    if gore:
        mess(K, 170, chest=0, arms=0.28)
    K.mouth(0.0, 4.26, 0.20, 0.095, 0.4, 5, 31, gore=gore)
    rng = np.random.default_rng(12)
    out = []
    for name, part, at in (("SacsTorso", "UpperTorso", [((x, -0.50, z), (0, -1, 0), r) for x, z, r in ((0.02, 3.22, 0.27), (-0.34, 3.40, 0.17), (0.36, 3.46, 0.19), (0.33, 2.98, 0.20), (-0.30, 2.94, 0.21), (0.05, 2.72, 0.16), (-0.08, 3.62, 0.14), (0.56, 3.22, 0.11), (-0.54, 3.18, 0.12))]),
                           ("SacsHead", "Head", [((0.57, 0.10, 4.42), (1, 0.1, 0), 0.17), ((0.52, -0.22, 4.24), (1, -0.4, 0), 0.11), ((0.50, 0.26, 4.72), (1, 0.4, 0.2), 0.14), ((0.12, 0.1, 5.08), (0, 0, 1), 0.17), ((-0.18, -0.12, 5.08), (0, 0, 1), 0.11)]),
                           ("SacsArm", "LeftUpperArm", [((2.0, -0.12, 3.62), (1, 0, 0), 0.21), ((2.0, 0.22, 3.30), (1, 0, 0), 0.15), ((1.62, -0.5, 3.48), (0, -1, 0), 0.15), ((1.6, 0.0, 3.95), (0, 0, 1), 0.18)])):
        E = Extra(name, part, "flesh")
        for c, n, r in at:
            lump(E, c, n, r, (128, 84, 52), (240, 168, 56), rng.uniform(0.5, 1.0), 0.75)
        out.append(E)
    return out


def chillador(K, gore=True):
    """It cannot see, and calls the rest with its scream."""
    tone = (176, 164, 154)
    K.flesh(K.on(), tone, 0.95, 180, 2.0)
    K.hands((60, 50, 46))
    bare_feet(K)
    was = K.snap()
    K.wear("ScrubPants", tint={"Main": (134, 140, 140), "Trim": (120, 126, 126)})
    K.wear("SurgicalGown", tint={"Main": (168, 178, 176), "Trim": (140, 150, 150)})
    K.grime(K.on(TORSO) + K.on(ARMS) + K.on(LEGS), 0.85, 181, (62, 56, 40))
    K.ends(was, ARMS, 3.02, 0.22, 183)
    K.ends(was, LEGS, 0.80, 0.24, 185)
    K.tear(was, K.on(TORSO, FACES) * (K.z > 2.45), 0.46, 187)
    K.features(tone, 1.3, 13)
    f = K.on(HEAD, FRONT)
    for s in (-1, 1):                           # The eyes have closed for good.
        e = np.sqrt(((K.h - 0.215 * s) / 0.12) ** 2 + ((K.z - 4.63) / 0.075) ** 2)
        K.coat(f * smooth(1.3, 0.6, e) * 0.8, rgb(66, 40, 46))
        K.rise(f * smooth(1.0, 0.3, e), 0.030)
        K.groove(f * K.line([(0.10 * s, 4.615), (0.21 * s, 4.60), (0.33 * s, 4.635)], 0.012), 0.2, 0.014)
        for i in range(4):
            x = (0.13 + 0.055 * i) * s
            K.groove(f * K.line([(x, 4.575), (x + 0.006, 4.65)], 0.008), 0.25, -0.012)
        if gore:
            K.splat(f, 0.22 * s, 4.54, 0.06, 0.24, 188 + s)
    if gore:
        mess(K, 190, chest=0.34, arms=0.30)
    K.mouth(0.0, 4.26, 0.235, 0.190, 0.10, 8, 35, gore=gore)
    black = (30, 26, 28)
    E = hair(black, lambda t: 3.98 + 0.92 * float(smooth(0.80, 0.42, abs(t + 0.10))) + 0.04 * math.sin(t * 9), 9, 0.05)
    rng = np.random.default_rng(6)
    for x in (-0.62, -0.54, -0.47, -0.39, 0.38, 0.46, 0.54, 0.62):          # Locks that hang over the chest and the back.
        l, r = rng.uniform(0.6, 1.2), rng.uniform(0.075, 0.115)
        y = -0.62 + 0.35 * max(abs(x) - 0.45, 0)
        tube(E, [(x * 0.90, y + 0.24, 4.85), (x * 0.97, y + 0.06, 4.50), (x, y, 4.15), (x * 1.03, -0.60, 3.95), (x * rng.uniform(0.9, 1.1), -0.58, 3.95 - l * 0.5), (x * rng.uniform(0.85, 1.1), -0.555, 3.95 - l)], [r * 0.5, r, r, r, r * 0.8, 0.008], rgb(*black), 10, 0.42)
    for x in np.linspace(-0.5, 0.5, 7):
        l, r = rng.uniform(0.9, 1.35), rng.uniform(0.09, 0.12)
        tube(E, [(x, 0.48, 4.5), (x * 1.03, 0.62, 4.12), (x * 1.05, 0.61, 3.7), (x * rng.uniform(0.9, 1.1), 0.58, 3.95 - l)], [r * 0.7, r, r * 0.9, 0.01], rgb(*black), 8, 0.5)
    T = Extra("Throat", "UpperTorso", "flesh")
    c, tip = ((140, 50, 50), (196, 92, 80)) if gore else ((132, 104, 100), (168, 132, 122))
    for x, z, r in ((0, 3.84, 0.27), (-0.17, 3.68, 0.17), (0.18, 3.71, 0.18), (0.02, 3.58, 0.15)):
        lump(T, (x, -0.48, z), (0, -1, 0.25), r, c, tip, 0.0, 0.7)
    return [E, T]


def escupidor(K, gore=True):
    """My suggestion: it spits acid from afar. A cleaner whose suit did not hold."""
    tone, acid = (138, 152, 96), (150, 230, 50)
    K.flesh(K.on(), tone, 0.8, 200, 2.0)
    K.hands()
    was = K.snap()
    K.wear("HazmatPants", dark=0.85)
    K.wear("HazmatJacket", dark=0.85)
    K.wear("RubberBoots")
    K.wear("RubberGloves", where=K.on(RARM))
    K.grime(K.on(TORSO) + K.on(ARMS) + K.on(LEGS), 0.7, 201)
    K.tear(was, K.on(LARM, AROUND) * (K.z > 2.3), 0.60, 203)
    K.tear(was, K.on(LLEG, AROUND) * (K.z > 0.7) * (K.z < 1.9), 0.50, 205)
    h = K.tear(was, K.on(TORSO, FACES) * (K.z > 2.42) * (np.abs(K.x) > 0.2), 0.40, 207)
    f = K.on(TORSO, FRONT)
    q = np.sqrt((K.h / 0.36) ** 2 + ((K.z - 3.85) / 0.42) ** 2) + 0.35 * K.n(4, 3, 208)       # The acid that runs down the chest.
    run = noise(K.h, K.h * 0, K.h * 0, 8, 209)
    m = np.maximum(f * smooth(1.05, 0.85, q), f * smooth(0.10, 0.25, run) * (np.abs(K.h) < 0.42) * K.step(K.z - (3.4 - 0.9 * smooth(0, 0.8, run))))
    K.shade(f * smooth(1.5, 1.0, q) * 0.8, 0.45)
    K.coat(m, rgb(*acid) * (0.55 + 0.5 * K.n(5, 3, 210))[:, None], 0.12)
    K.rise(m, 0.018)
    K.glow = np.maximum(K.glow, m * 0.35)
    K.coat(K.on(LARM, AROUND + (BOTTOM,)) * smooth(2.4, 2.15, K.z + 0.2 * K.n(3, 3, 211)) * 0.85, rgb(*acid) * 0.6, 0.15)
    if gore:
        K.bite(K.on(LARM, FRONT), 0.0, 3.0, 0.16, 212)
        K.splat(K.on(LLEG, FRONT), 0.0, 1.5, 0.26, 0.3, 213)
    K.features(tone, 1.0, 15)
    K.eyes((190, 255, 70), 1.4)
    K.mouth(0.0, 4.27, seed=41, gore=gore)
    T = Extra("Sacs", "UpperTorso", "flesh")
    for c, n, r in (((0.0, 0.50, 3.45), (0, 1, 0), 0.34), ((-0.42, 0.50, 3.20), (0, 1, 0), 0.24), ((0.44, 0.50, 3.22), (0, 1, 0), 0.26), ((-0.30, 0.5, 3.74), (0, 1, 0.2), 0.20), ((0.36, 0.50, 3.74), (0, 1, 0.2), 0.18), ((0.05, 0.5, 2.92), (0, 1, 0), 0.20)):
        lump(T, c, n, r, (92, 104, 56), (176, 236, 76), 0.7, 0.7)
    A = Extra("SacsArm", "LeftUpperArm", "flesh")
    for c, n, r in (((2.0, 0.0, 3.55), (1, 0, 0), 0.19), ((1.6, -0.5, 3.62), (0, -1, 0), 0.15), ((2.0, -0.26, 3.28), (1, 0, 0), 0.12)):
        lump(A, c, n, r, (92, 104, 56), (176, 236, 76), 0.7, 0.7)
    return [("mesh", "GasMask", "Head", dict(tint={"Glass": (120, 220, 40)}, glow={"Glass": 0.7}, flat=("Glass",))), T, A]


# ------------------------------------------------------------------------------- The mutation of the players
PHASES = {"inicial": 0.10, "progresion": 0.28, "medio": 0.50, "avanzado": 0.72, "mutante": 1.0}
SICK = {None: (178, 118, 104), "segador": (134, 74, 64), "nocturno": (92, 102, 122), "coloso": (162, 136, 102)}
ROOT = {None: (84, 30, 46), "segador": (56, 14, 20), "nocturno": (30, 28, 54), "coloso": (74, 36, 36)}
IRIS = {None: (240, 150, 50), "segador": (255, 74, 40), "nocturno": (170, 255, 80), "coloso": (255, 156, 36)}
LUMP = {None: ((140, 74, 66), (182, 112, 94)), "segador": ((104, 40, 36), (168, 84, 68)), "nocturno": ((62, 70, 92), (134, 158, 176)), "coloso": ((132, 88, 56), (226, 176, 104))}


def mutant(K, branch, phase, gore=True, out=1.0, skin=None, iris=None, soft=0.0, eyes=None):
    """skin, iris: another colour for the infected skin, and eyes of that colour that do not shine. soft: 0 to 1, how much the cracks fade. eyes: a look of plain.face."""
    k = 1 - soft
    t = PHASES[phase]
    b = 0.0 if branch is None else {"medio": 0.30, "avanzado": 0.62, "mutante": 1.0}[phase]
    tone = (206, 154, 120)
    K.flesh(K.on(), tone, 0.0, 70, 0.35)
    human = K.snap()
    # The infected skin: it begins at the left hand, and takes the rest from there.
    K.flesh(K.on(), skin or SICK[branch], 0.35, 72, 1.2 * k)
    amount = smooth(0.15, 1.0, t)
    cl = smooth(0.40 - 0.42 * amount, 0.62 - 0.40 * amount, K.n(1.4, 3, 71) + 0.35 * np.exp(-((K.x - 1.9) ** 2) / 0.5))
    if t > 0.2:                                 # Clusters: skin that turns into beads.
        for f, h, s in ((13, 0.030, 73), (27, 0.012, 74)):
            q = smooth(-0.15, 0.60, noise(K.x, K.y, K.z, f, s))
            K.high += (cl * h * q * (1 - 0.5 * soft)).astype(F32)
            K.coat(cl * smooth(0.40, 0.05, q) * 0.70 * (1 - 0.5 * soft), rgb(*ROOT[branch]))
            K.coat(cl * smooth(0.55, 0.95, q) * 0.55, rgb(*LUMP[branch][1]), 0.32)
    if b > 0.5:                                 # And then, plates.
        cells = K.r((9.5, 9.5, 9.5), 1, 75, 0.03)
        K.groove(smooth(0.80, 0.97, cells) * (1 - cl) * k, 0.66, 0.010 * k)
    d = np.sqrt((K.x - 1.5) ** 2 + (K.y * 0.6) ** 2 + (K.z - 2.1) ** 2) + 0.40 * K.n(1.8, 3, 76) + 0.10 * K.n(6, 2, 77)
    far = {"inicial": 0.55, "progresion": 1.45, "medio": 2.1, "avanzado": 3.1, "mutante": 9.0}[phase]
    lost = smooth(far + 0.12, far - 0.12, d)
    if branch in ("segador", "nocturno"):       # The legs too.
        lost = np.maximum(lost, K.on(LEGS) * smooth(-0.1, 0.1, lerp(0.5, 2.3, b) - K.z + 0.4 * K.n(2, 3, 78)))
    K.back(human, 1 - lost)
    K.coat(smooth(far + 0.45, far, d) * (1 - lost) * 0.40, rgb(168, 74, 72))        # Inflamed at its edge.
    r = K.r((1.9, 1.9, 1.3), 2, 79, 0.16)
    root = smooth(0.955, 0.990, r) * smooth(far + lerp(0.9, 1.5, t), far + 0.1, d)
    K.shade(smooth(0.86, 0.96, r) * smooth(far + 1.0, far, d) * 0.4 * k, 0.75)
    K.coat(root * 0.9 * k, rgb(*ROOT[branch]), 0.35)
    K.rise(root, 0.014 * k)
    K.hands((70, 46, 40) if t > 0.4 else (196, 150, 126), 0.25 + 0.3 * t)
    if branch == "segador":
        o = K.on(LARM, OUT) * K.box(0, 2.60, lerp(0.09, 0.15, b), lerp(0.34, 0.60, b), 0.09)
        K.shade(K.on(LARM, OUT) * K.box(0, 2.60, 0.27, 0.70, 0.2), 0.7)
        K.coat(o, rgb(42, 8, 10), 0.25); K.rise(o, -0.045)
        g = o * smooth(-0.3, 0.3, K.n(5, 2, 86)) * smooth(0.14, 0.02, np.abs(K.h))
        K.coat(g, rgb(255, 80, 36)); K.glow = np.maximum(K.glow, g * 0.9)
        if b > 0.5:                             # Legs of bare muscle, made to run.
            fiber = ridge(K.x, K.y, K.z, (7, 7, 1.5), 2, 87, 0.05)
            m = K.on(LEGS) * smooth(1.0, 0.7, K.z + 0.3 * K.n(2.2, 3, 88)) * (0.55 + 0.45 * b)
            c = rgb(104, 34, 28) if gore else rgb(104, 62, 54)
            K.coat(m, c, 0.42); K.coat(m * smooth(0.55, 0.1, fiber) * 0.6, c * 1.6); K.coat(m * smooth(0.80, 0.98, fiber) * 0.8, c * 0.25)
            K.high += (m * 0.022 * (1 - fiber)).astype(F32)
    if b > 0.8:
        bare_feet(K, (48, 36, 32))
    was = K.snap()

    # ---- The clothes of a survivor, that last less and less.
    dirt = lerp(0.25, 0.65, t)
    K.wear("ParamedicPants", tint={"Main": (104, 88, 62), "Pads": (74, 62, 46), "Reflective": (96, 82, 58), "Buttons": (50, 44, 36)})
    K.wear("ScrubTop", tint={"Main": (84, 94, 62), "Trim": (62, 70, 46)}, **TEE)
    f = K.on(TORSO, FRONT)
    z = K.on(TORSO, AROUND) * K.step(0.075 - np.abs(K.z - 2.12))                    # A belt.
    K.shade(K.on(TORSO, AROUND) * smooth(0.13, 0.07, np.abs(K.z - 2.10)), 0.5)
    K.coat(z, rgb(58, 40, 27), 0.48); K.bump += (np.array([0, 0, 1], F32) - K.bump) * z[:, None]
    K.high += (0.05 - 0.010 * smooth(0.055, 0.075, np.abs(K.z - 2.12)) - K.high) * z
    K.shade(z * smooth(0, 0.5, K.n(8, 3, 50)), 0.7)
    m = f * K.box(0, 2.12, 0.115, 0.082, 0.02) * (1 - K.box(0, 2.12, 0.070, 0.045, 0.01))
    K.coat(m, rgb(150, 120, 72), 0.35, 0.9); K.rise(m, 0.02)
    if b < 0.8:
        K.wear("DesertBoots", dark=0.75)
    K.grime(K.on(TORSO) + K.on(ARMS) + K.on(LEGS), dirt, 51)
    tear = {"inicial": 0.0, "progresion": 0.30}.get(phase, lerp(0.38, 0.72, b))
    if tear:
        K.tear(was, K.on(TORSO, FACES) * (K.z > 2.45), tear, 81)
        K.tear(was, K.on(LEGS, AROUND) * (K.z > 0.72) * smooth(1.70, 1.55, K.z), tear * 0.9, 83)
        K.ends(was, LARM, {"progresion": 3.42}.get(phase, lerp(3.55, 3.95, b)), 0.12, 85)
    if b:
        K.ends(was, RARM, lerp(3.35, 3.70, b), 0.12, 89)
    if b > 0.8:
        K.ends(was, LEGS, {"segador": 1.22, "nocturno": 1.0, "coloso": 0.9}[branch], 0.24, 91)
    if branch == "nocturno" and b > 0.5:        # The back comes out of the shirt.
        K.tear(was, K.on(TORSO, BACK), 0, 93, q=0.5 * (1.15 - np.sqrt((K.h / 0.85) ** 2 + ((K.z - 3.3) / 0.85) ** 2) + 0.2 * K.n(3, 2, 94)))
    if branch == "coloso" and b > 0.8:
        K.tear(was, K.on(TORSO, FACES), 0, 95, q=0.5 * (K.z - 2.75 + 0.35 * K.n(2, 3, 96)))

    # ---- The face.
    if t < 0.4:
        g = K.on(HEAD, FRONT)
        eye = (74, 58, 40)
        for s in (-1, 1):
            bad = phase == "progresion" and s == 1          # The left eye is the first to change.
            K.shade(g * smooth(1.6, 0.4, np.sqrt(((K.h - 0.205 * s) / 0.13) ** 2 + ((K.z - 4.62) / 0.10) ** 2)) * (0.9 if bad else 0.45 + t), 0.62)
            for q, c, rr in ((K.oval(0.205 * s, 4.62, 0.076, 0.057), (190, 150, 140) if bad else (218, 208, 198), 0.2), (K.oval(0.205 * s, 4.62, 0.044, 0.046), IRIS[None] if bad else eye, 0.12), (K.oval(0.205 * s, 4.62, 0.020, 0.022), (10, 8, 8), 0.1), (K.oval(0.205 * s + 0.015, 4.638, 0.010, 0.010), (240, 240, 236), 0.1)):
                K.coat(g * q, rgb(*c), rr)
            if bad:
                K.glow = np.maximum(K.glow, g * K.oval(0.205 * s, 4.62, 0.044, 0.046) * 0.8)
            K.groove(g * K.line([(0.12 * s, 4.60), (0.16 * s, 4.667), (0.22 * s, 4.684), (0.287 * s, 4.64)], 0.012), 0.35, 0.010)
            K.shade(g * K.line([(0.13 * s, 4.59), (0.21 * s, 4.553), (0.28 * s, 4.60)], 0.009), 0.55)
            K.coat(g * K.line([(0.10 * s, 4.750), (0.20 * s, 4.795), (0.31 * s, 4.765)], 0.024) * 0.85, rgb(56, 38, 26))
        K.groove(g * K.line([(-0.15, 4.285), (-0.05, 4.272), (0.05, 4.272), (0.15, 4.285)], 0.012), 0.40, 0.010)
        K.shade(g * K.line([(-0.09, 4.235), (0.09, 4.235)], 0.024) * 0.5, 1.2)
    else:
        K.features(SICK[branch], lerp(0.5, 1.2, b) * (1 - 0.4 * soft), 17)
        if eyes:
            import plain
            plain.face(K, look=eyes)
        elif branch == "nocturno":
            K.eyes(iris or IRIS[branch], 0.0 if iris else lerp(0.9, 1.6, b), lerp(0.09, 0.125, b), lerp(0.07, 0.105, b), 22, x=0.225)
        else:
            K.eyes(iris or IRIS[branch], 0.0 if iris else lerp(0.8, 1.4, b), slant=22)
        K.mouth(0.0, 4.26, lerp(0.15, 0.23 if branch != "segador" else 0.19, b), lerp(0.040, 0.100, b), 0.25, 8 if branch == "nocturno" else 6, 45, gore=gore)
    if gore and t > 0.4:
        K.splat(K.on(ARMS, AROUND), 0.0, 2.12, lerp(0.15, 0.28, b), 0.0, 101)
        K.splat(f, 0.45, 3.30, lerp(0.14, 0.24, b), 0.35, 102)
        if branch == "segador" and b > 0.5:
            K.bite(K.on(LEGS, FRONT), 0.05, 0.98, lerp(0.10, 0.18, b), 103)

    # ---- What grows out of it.
    ex = [hair((66, 44, 30), short(4.86, 4.34, 0.85), 6)] if not (branch == "nocturno" and b > 0.8) else []
    c, tip = LUMP[branch]
    if t > 0.2:
        rng = np.random.default_rng(17)
        A = Extra("LumpsArm", "LeftUpperArm", "flesh")
        for i in range(int(3 + 9 * t)):
            s, u, z = i % 3, rng.uniform(-0.36, 0.36), rng.uniform(3.05, 3.85)
            p, n = (((2.0, u, z), (1, 0, 0)), ((1.5 + u, -0.5, z), (0, -1, 0)), ((1.5 + u, u * 0.8, 3.95), (0, 0, 1)))[s]
            lump(A, p, n, rng.uniform(0.05, 0.07 + 0.075 * t), c, tip, 0.25 * b)
        ex.append(A)
    if b > 0.5:
        A = Extra("LumpsHead", "Head", "flesh", 256)
        for p, n, r in (((0.58, 0.02, 4.22), (1, 0, 0), 0.11), ((0.52, -0.28, 4.10), (1, -0.5, 0), 0.08), ((0.55, 0.24, 4.38), (1, 0.4, 0), 0.10)):
            lump(A, p, n, r * lerp(0.7, 1.1, b), c, tip, 0.25 * b)
        B = Extra("LumpsTorso", "UpperTorso", "flesh")
        for x, z, r in ((0.80, 3.80, 0.12), (0.62, 3.70, 0.08), (0.86, 3.55, 0.09), (0.70, 3.86, 0.07)):
            lump(B, (x, -0.5, z), (0, -1, 0), r * lerp(0.7, 1.1, b), c, tip, 0.25 * b)
        ex += [A, B]
    if branch == "segador":
        ex.append(sheath(lerp(0.6, 1.0, b)))
        if out > 0:
            ex.append(blade(b))
        if b > 0.5:
            for n, s in SIDES:                  # Spurs behind the legs.
                E = Extra("Spurs" + n, n + "LowerLeg", "bone", 256)
                for i in range(int(1 + 2.2 * b)):
                    spike(E, (0.5 * s, 0.48, 1.08 - 0.26 * i), (0, (0.34 - 0.06 * i) * b, 0.10), 0.10, (0, 0, 0.16))
                ex.append(E)
    elif branch == "nocturno":
        horn, dark = (74, 78, 98), (30, 30, 42)
        S = Extra("Carapace", "UpperTorso", "bone", 1024, 0.40)
        n = int(2 + 2.2 * b)
        for i in range(n):                      # From the lowest up: each one covers the next.
            z = lerp(2.95, 2.72, b) + (3.72 - lerp(2.95, 2.72, b)) * i / max(n - 1, 1)
            for s in (-1, 1):
                plate(S, (0.40 * s * lerp(0.8, 1.1, b), 0.54 + 0.03 * i, z), (0.18 * s, 1, 0.12), (0.10 * s, 0, -1), lerp(0.30, 0.46, b), lerp(0.24, 0.34, b), 0.07 + 0.05 * b, horn, dark, 0.45, 0.10 + 0.05 * b, 0.45, 7 * i + s)
            plate(S, (0, 0.62 + 0.04 * i, z + 0.05), (0, 1, 0.10), (0, 0, -1), lerp(0.15, 0.24, b), lerp(0.22, 0.32, b), 0.09 + 0.07 * b, (96, 100, 122), dark, 0.5, 0.10, 0.6, 70 + i)
        if b > 0.5:
            for i in range(4):
                spike(S, (0, 0.72 + 0.03 * i, 2.95 + 0.27 * i), (0, 0.34 * b, 0.10), 0.09, (0, 0, 0.16), (168, 164, 158), dark)
        ex.append(S)
        E = Extra("Ears", "Head", "flesh", 256)
        for s in (-1, 1):
            q = V(0.55 * s, 0.04, 4.60)
            k = lerp(0.45, 1.0, b)
            tube(E, [q, q + V(0.12 * s, 0.05, 0.08) * k, q + V(0.24 * s, 0.13, 0.28) * k, q + V(0.30 * s, 0.22, 0.62) * k], [0.15 * k, 0.17 * k, 0.12 * k, 0.012], [rgb(*SICK[branch]) * v for v in (0.7, 1.0, 0.85, 0.5)], 10, 0.40)
        if b > 0.8:
            for i in range(5):                  # A crest instead of hair.
                a = 0.5 + i * 0.42
                spike(E, (0, -0.42 + 0.22 * i, 5.06 - 0.10 * (i == 4)), (0, 0.22, 0.22), 0.09, (0, 0.10, 0), (108, 112, 132), dark)
        ex.append(E)
        if out > 0:                             # The shield comes out of the forearm, as the sword does.
            H = Extra("Shield", "LeftLowerArm", "bone", 1024, 0.42)
            k = lerp(0.42, 1.0, b)
            for i, z in enumerate((-0.62, -0.12, 0.42)):
                for s in (-1, 1):
                    plate(H, (2.10 + 0.045 * i, 0.38 * s * k, 2.62 + z * k), (1, 0.30 * s, 0.05), (0, 0.16 * s, -1), 0.44 * k, 0.44 * k, 0.10, horn, dark, 0.35, 0.05, 0.35, 90 + 3 * i + s)
            for i, z in enumerate((-0.80, -0.20, 0.42)):
                plate(H, (2.21 + 0.045 * i, 0, 2.62 + z * k), (1, 0, 0.05), (0, 0, -1), 0.27 * k, 0.44 * k, 0.13, (104, 108, 130), dark, 0.5, 0.06, 0.55, 120 + i)
            if b > 0.5:
                for s in (-1, 1):
                    for z in (-0.75, -0.25, 0.25, 0.7):
                        spike(H, (2.10, 0.74 * s * k, 2.62 + z * k), (0.02, 0.26 * s * b, -0.05), 0.075, (0, 0, -0.10), (168, 164, 158), dark)
            ex.append(H)
        for n, s in SIDES:                      # Heavy legs.
            for part, zs in ((n + "LowerLeg", (0.42, 0.74, 1.04) if b > 0.5 else (0.95,)), (n + "UpperLeg", (1.42, 1.72) if b > 0.8 else ())):
                if zs:
                    E = Extra("Greaves" + part, part, "bone", 512, 0.42)
                    for i, z in enumerate(zs):
                        plate(E, (0.5 * s, -0.53 - 0.02 * i, z), (0, -1, 0.06), (0, 0, -1), 0.42, 0.22, 0.06 + 0.05 * b, horn, dark, 0.22, 0.07, 0.35, 130 + i)
                        if b > 0.8:
                            plate(E, (1.02 * s, 0, z), (s, 0, 0.06), (0, 0, -1), 0.40, 0.21, 0.09, horn, dark, 0.22, 0.05, 0.35, 140 + i)
                    ex.append(E)
    elif branch == "coloso":
        bone, dark = (184, 164, 126), (92, 58, 42)
        for n, s in SIDES:
            E = Extra("Shoulder" + n, n + "UpperArm", "bone", 1024, 0.55)
            for i in range(int(1 + 2.4 * b)):
                k = 1 - 0.10 * i
                plate(E, (1.5 * s + 0.50 * s + 0.03 * s, 0, 3.72 - 0.27 * i), (s, 0, 0.35), (0.2 * s, 0, -1), 0.52 * k * lerp(0.75, 1, b), 0.26, 0.10 + 0.10 * b, bone, dark, 0.25, 0.10, 0.30, 150 + i)
            plate(E, (1.56 * s, 0, 3.97), (0.25 * s, 0, 1), (s, 0, -0.1), 0.53 * lerp(0.75, 1, b), 0.46, 0.12 + 0.12 * b, bone, dark, 0.22, 0.03, 0.25, 160)
            if b > 0.5:
                for y in (-0.34, 0.0, 0.34):
                    spike(E, (1.72 * s, y, 4.10 + 0.05 * b), (0.16 * s, y * 0.2, 0.34 * b), 0.12, (0.14 * s, 0, 0))
            ex.append(E)
            E = Extra("Forearm" + n, n + "LowerArm", "bone", 512, 0.55)
            for i in range(int(1 + 2.2 * b)):
                plate(E, (2.01 * s, 0, 3.02 - 0.25 * i), (s, 0, 0.12), (0, 0, -1), 0.44 * lerp(0.75, 1.05, b), 0.20, 0.08 + 0.08 * b, bone, dark, 0.25, 0.08, 0.35, 170 + i)
            ex.append(E)
            if b > 0.8:
                E = Extra("Shin" + n, n + "LowerLeg", "bone", 512, 0.55)
                for i, z in enumerate((0.45, 0.80, 1.12)):
                    plate(E, (0.5 * s, -0.53, z), (0, -1, 0.10), (0, 0, -1), 0.40, 0.23, 0.13, bone, dark, 0.22, 0.08, 0.35, 180 + i)
                ex.append(E)
        E = Extra("Chest", "UpperTorso", "bone", 1024, 0.55)
        for i in range(int(1 + 3.2 * b) if b > 0.5 else 0):
            z = 3.72 - 0.29 * i
            for s in (-1, 1):
                plate(E, (0.42 * s, -0.53 - 0.02 * (3 - i), z), (0.12 * s, -1, 0.10), (-0.25 * s, 0, -1), 0.40 * lerp(0.8, 1.05, b), 0.20, 0.07 + 0.08 * b, bone, dark, 0.25, 0.07, 0.40, 190 + 2 * i + s)
        if b > 0.8:
            for i in range(4):
                spike(E, (0, 0.50, 2.85 + 0.30 * i), (0, 0.34, 0.12), 0.13, (0, 0, 0.14))
        if b > 0.5:
            ex.append(E)
        if b > 0.5:
            E = Extra("Brow", "Head", "bone", 512, 0.55)
            for s in (-1, 1):
                plate(E, (0.27 * s, -0.55, 4.86), (0.45 * s, -1, 0.35), (-0.25 * s, 0, -1), 0.24, 0.11, 0.09, bone, dark, 0.4, 0.02, 0.2, 200 + s)
                spike(E, (0.50 * s, -0.22, 4.92), (0.20 * s, -0.06, 0.20 * b), 0.12, (0.02 * s, -0.08, 0.20 * b))
            ex.append(E)
    return ex


ALL = dict(oficinista=oficinista, granjero=granjero, enfermera=enfermera, semi=semi, corredor=corredor, explosivo=explosivo, chillador=chillador, escupidor=escupidor,
           inicial=lambda K, gore=True: mutant(K, None, "inicial", gore), progresion=lambda K, gore=True: mutant(K, None, "progresion", gore))
for _b in ("segador", "nocturno", "coloso"):
    for _f in ("medio", "avanzado", "mutante"):
        ALL[_b + "_" + _f] = lambda K, gore=True, b=_b, f=_f: mutant(K, b, f, gore)
        if _b != "coloso":
            ALL[_b + "_" + _f + "_guardada"] = lambda K, gore=True, b=_b, f=_f: mutant(K, b, f, gore, 0.0)

ALL["segador_mutante_amarillo"] = lambda K, gore=True: mutant(K, "segador", "mutante", gore, skin=(152, 98, 58), iris=(196, 160, 112))        # iDark asked to see it.
for _e in ("nublado", "pupila", "hundido"):
    ALL["segador_mutante_" + _e] = lambda K, gore=True, e=_e: mutant(K, "segador", "mutante", gore, skin=(152, 98, 58), soft=0.65, eyes=e)


def _suit(name):
    def f(K, gore=True):
        import suit
        return getattr(suit, name)(K, gore)
    return f


ALL["juggernaut"], ALL["jugger_enojado"] = _suit("juggernaut"), _suit("enojado")
