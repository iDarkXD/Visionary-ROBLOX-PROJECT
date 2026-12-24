"""The simple zombies: a bare body that takes any clothes of the game, and ONE feature for each kind, where the clothes do not hide it.

The detail is that of the clothes. The eyes do not shine and the skin is yellowish (iDark, 2026-12-23).
"""
import math

import numpy as np

from body import AROUND, Extra
from characters import hair, lump, short, spike
from kit import F32, rgb, smooth
from skins import ARMS, BACK, BOTTOM, FRONT, HEAD, LARM, LEGS, LLEG, OUT, IN, SIDES, TORSO, Skin

DEAD = (206, 164, 92)
SHORTS = (58, 60, 66)


def base(K, tone=DEAD, dead=0.8, seed=0):
    """Skin, hands, feet and a pair of shorts, for the few that have nothing on."""
    K.flesh(K.on(), tone, 0.55 * dead, seed, 0.30 * dead)
    K.high *= F32(0.6)                          # A calm skin: the detail is for the clothes.
    if dead:
        K.features(tone, 0.75, seed)
    Skin.hand(K)
    K.coat(K.on(ARMS, AROUND + (BOTTOM,)) * smooth(2.32, 1.95, K.z + 0.10 * K.n(4, 2, 61)) * 0.45, rgb(70, 52, 42))
    f = K.on(LEGS, FRONT)
    for h in (-0.32, -0.12, 0.08, 0.28):
        K.shade(f * K.line([(h, -0.1), (h, 0.16)], 0.011), 0.60)
    m = np.maximum(K.on(LEGS) * K.step(K.z - 1.42), K.on(TORSO) * K.step(2.30 - K.z))
    Skin.fabric(K, m, SHORTS, 7, 0.8, 0.3, 0.5, True)
    K.high += (0.02 * m).astype(F32)


def face(K, iris=(120, 92, 44), w=0.082, t=0.050, slant=24, sides=(-1, 1), look="pupila"):
    """Two dead eyes in dark sockets, that do not shine. look: pupila; nublado (white, with no pupil); hundido (a dark hollow with a point in it)."""
    f = K.on(HEAD, FRONT)
    for s in sides:
        q = np.sqrt(((K.h - 0.215 * s) / 0.17) ** 2 + ((K.z - 4.62) / 0.135) ** 2)
        K.coat(f * smooth(1.0, 0.30, q) * 0.85, rgb(50, 30, 24))
        c, n = math.cos(math.radians(slant * s)), math.sin(math.radians(slant * s))
        a, b = K.h - F32(0.215 * s), K.z - F32(4.62)
        u, v = a * c + b * n, b * c - a * n
        d = np.sqrt((u / F32(w)) ** 2 + ((v + F32(t * 0.35)) / F32(t * 1.25)) ** 2)
        m = f * K.step((1 - d) * F32(t)) * K.step(F32(t * 0.42) - v)
        K.coat(f * K.step((1.28 - d) * F32(t)) * K.step(F32(t * 0.78) - v), rgb(22, 13, 11), 0.4)
        K.shade(f * K.line([((0.215 - 0.13) * s, 4.62 + 0.030), (0.215 * s, 4.62 + 0.090), ((0.215 + 0.14) * s, 4.62 + 0.140)], 0.018), 0.40)
        if look == "hundido":
            K.coat(m, rgb(30, 18, 14), 0.25)
            K.coat(m * smooth(1.0, 0.7, np.sqrt(u ** 2 + v ** 2) / F32(0.024)), rgb(214, 196, 150), 0.25)
            continue
        K.coat(m, rgb(186, 170, 126) if look == "pupila" else rgb(196, 192, 176), 0.3)
        K.coat(m * smooth(0.45, 1.0, d) * 0.75, rgb(112, 58, 40))
        r = np.sqrt(u ** 2 + (v - F32(t * 0.05)) ** 2) / F32(t)
        if look == "nublado":
            K.coat(m * smooth(0.95, 0.70, r) * 0.45, rgb(150, 150, 140), 0.25)
            continue
        K.coat(m * smooth(0.86, 0.74, r), rgb(*iris), 0.25)
        K.coat(m * smooth(0.36, 0.26, r), rgb(24, 18, 14), 0.2)


def fed(K, gore, seed):
    """With gore: the mouth and the hands of one that has eaten."""
    if gore:
        K.splat(K.on(HEAD, FRONT), 0.02, 4.17, 0.20, 0.14, seed)
        K.splat(K.on(ARMS, AROUND), 0.0, 2.08, 0.26, 0.0, seed + 2)


def comun(K, gore=True):
    base(K)
    face(K)
    fed(K, gore, 5)
    K.mouth(z=4.27, seed=3, gore=gore)
    return [hair((58, 42, 30), short(), 2)]


def corredor(K, gore=True):
    """Claws."""
    base(K, (204, 158, 90), 0.7, 20)
    face(K, (140, 40, 26), 0.092, 0.060, 27)
    fed(K, gore, 25)
    K.coat(K.on(ARMS, AROUND + (BOTTOM,)) * smooth(2.55, 1.95, K.z + 0.15 * K.n(3, 2, 21)) * 0.85, rgb(52, 32, 28))
    K.mouth(0.0, 4.26, 0.23, 0.085, 0.25, 7, 9, gore=gore)
    out = [hair((34, 28, 26), short(4.93, 4.55, 0.95, 0.06, 7), 4, 0.03, lock=0.012)]
    for n, s in SIDES:
        E = Extra("Claws" + n, n + "Hand", "bone", 256, 0.4)
        for y in (-0.34, -0.11, 0.12, 0.35):
            spike(E, (1.5 * s + 0.30 * s, y, 2.04), (0.10 * s, -0.10, -0.62), 0.085, (-0.20 * s, -0.06, 0), (112, 96, 76), (40, 26, 22))
        out.append(E)
    return out


def explosivo(K, gore=True):
    """A hump of gas that shines, over its back and its shoulder."""
    base(K, (210, 166, 84), 0.7, 40)
    face(K, (176, 96, 26))
    fed(K, gore, 45)
    K.mouth(seed=13, gore=gore)
    T, A, H = Extra("SacsTorso", "UpperTorso", "flesh"), Extra("SacsArm", "LeftUpperArm", "flesh"), Extra("SacsHead", "Head", "flesh", 256)
    skin, tip = (150, 104, 66), (255, 158, 44)
    for c, n, r in (((0.05, 0.50, 3.50), (0, 1, 0.25), 0.50), ((-0.50, 0.50, 3.28), (0, 1, 0), 0.34), ((0.60, 0.48, 3.62), (0.1, 1, 0.3), 0.36), ((0.42, 0.50, 3.02), (0, 1, 0), 0.32), ((-0.16, 0.50, 2.86), (0, 1, 0), 0.26), ((0.74, 0.04, 4.00), (0.1, 0.1, 1), 0.30)):
        lump(T, c, n, r, skin, tip, 1.3, 1.05)
    for c, n, r in (((1.44, 0.0, 3.93), (0.1, 0, 1), 0.46), ((1.98, 0.08, 3.66), (1, 0, 0.3), 0.28), ((1.62, -0.48, 3.66), (0, -1, 0.3), 0.30)):
        lump(A, c, n, r, skin, tip, 1.3, 1.05)
    lump(H, (0.52, 0.16, 4.28), (1, 0.2, 0), 0.20, skin, tip, 1.3, 0.8)
    return [T, A, H]


def chillador(K, gore=True):
    """All mouth: it does not see, it screams."""
    base(K, (222, 192, 132), 0.9, 60)
    f = K.on(HEAD, FRONT)
    for s in (-1, 1):                           # Eyes that have closed for good.
        q = np.sqrt(((K.h - 0.22 * s) / 0.15) ** 2 + ((K.z - 4.76) / 0.085) ** 2)
        K.coat(f * smooth(1.0, 0.3, q) * 0.65, rgb(76, 48, 52))
        K.shade(f * K.line([(0.11 * s, 4.755), (0.22 * s, 4.735), (0.33 * s, 4.77)], 0.013), 0.25)
    fed(K, gore, 65)
    K.mouth(0.0, 4.34, 0.26, 0.21, 0.05, 9, 35, gore=gore)
    T = Extra("Throat", "Head", "flesh", 256)   # It swells before the scream.
    c, tip = ((150, 62, 58), (214, 104, 92)) if gore else ((150, 122, 114), (190, 156, 146))
    lump(T, (0, -0.46, 3.99), (0, -1, -0.25), 0.34, c, tip, 0.0, 0.85)
    lump(T, (-0.30, -0.40, 4.02), (-0.5, -1, -0.2), 0.20, c, tip, 0.0, 0.8)
    lump(T, (0.30, -0.40, 4.02), (0.5, -1, -0.2), 0.20, c, tip, 0.0, 0.8)
    return [T]


def escupidor(K, gore=True):
    """Two bags of acid at the sides of its jaw, like those of a toad."""
    base(K, (184, 170, 84), 0.7, 80)
    face(K, (92, 128, 40))
    fed(K, gore, 85)
    f = K.on(HEAD, FRONT)
    acid = rgb(150, 230, 50)
    run = f * np.maximum(K.box(0.02, 4.08, 0.10, 0.17, 0.05), np.maximum(K.box(-0.11, 4.14, 0.028, 0.12, 0.02), K.box(0.14, 4.11, 0.030, 0.14, 0.02)))
    K.mouth(0.0, 4.29, 0.17, 0.085, 0.3, 5, 41, gore=gore)
    K.coat(run, acid, 0.15)
    K.coat(f * K.oval(0.0, 4.27, 0.11, 0.040), acid, 0.15)
    K.rise(run, 0.02)
    K.glow = np.maximum(K.glow, np.maximum(run, f * K.oval(0.0, 4.27, 0.11, 0.040)) * 0.6)
    H = Extra("Sacs", "Head", "flesh")
    for s in (-1, 1):
        lump(H, (0.44 * s, -0.32, 4.18), (0.85 * s, -0.75, -0.10), 0.33, (118, 126, 70), (170, 240, 70), 0.9, 1.05)
        lump(H, (0.56 * s, 0.06, 4.14), (1.0 * s, 0.1, -0.10), 0.22, (118, 126, 70), (170, 240, 70), 0.9, 0.9)
    return [H]


def semi(K, gore=True):
    """Half of it is still a person: the line goes down its face, and its left arm is lost."""
    live = (208, 158, 126)
    base(K, live, 0.0, 100)
    was = K.snap()
    base(K, (200, 164, 88), 0.8, 104)
    side = K.x + 0.10 * K.n(3.0, 2, 113)
    part = np.where(np.isin(K.limb, LEGS), -1, side)
    K.back(was, smooth(0.02, -0.02, part))
    e = K.on((HEAD, TORSO)) * (K.z > 2.31) * smooth(0.07, 0.0, np.abs(side))
    K.coat(e * 0.6, rgb(120, 40, 46) if gore else rgb(112, 78, 74))
    now = K.snap()
    Skin.human_face(K)
    human = K.snap()
    K.back(now, K.on())
    face(K, sides=(1,))
    K.mouth(seed=21, gore=gore)
    K.back(human, K.on(HEAD, FRONT) * smooth(0.02, -0.02, side))
    if gore:
        K.splat(K.on(LARM, AROUND), 0.0, 2.08, 0.26, 0.0, 117)
    return [hair((58, 40, 28), short(4.86, 4.36, 0.85), 8)]


ALL = dict(comun=comun, corredor=corredor, explosivo=explosivo, chillador=chillador, escupidor=escupidor, semi=semi)
