"""The Juggernaut: the suit of the game, piece by piece, after many years on a body that is no longer a person's."""
import os

import bpy
import numpy as np
from mathutils import Matrix

import wear
from body import AROUND, Extra
from kit import F32, fbm, noise, rgb, ridge, smooth
from skins import ARMS, BACK, FRONT, HEAD, LARM, LEGS, RARM, TORSO

FILE = "1_Trajes_completos/Juggernaut.blend"
SUIT = "Juggernaut_Plomo_y_negro"
BLOODY = ("Gloves", "ArmGuard", "Shoulder", "Vest", "ChestPanel", "Apron", "Helmet", "Mask", "LegArmor", "Boots", "MagPouch")


def part_of(name, x, z):
    """The block of the body that carries a piece. x, z in the space of the suits, from the middle of its owner."""
    for p in ("UpperTorso", "LowerTorso", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot"):
        if p in name:
            return p
    side = "Right" if x > 0 else "Left"
    for k, p in (("Shoulder", side + "UpperArm"), ("ArmGuard", side + "LowerArm"), ("Holster", "RightUpperLeg"), ("BattleBelt", "LowerTorso"), ("GrenadeRow", "LowerTorso"), ("Headset", "Head"), ("Mask", "Head"), ("Helmet", "Head")):
        if k in name:
            return p
    return "UpperTorso"


def used(path, gore, size=1024):
    """The picture of a piece with scratches, dust, rust and blood."""
    stem = os.path.splitext(os.path.basename(path))[0]
    seed, bloody = len(stem) + ord(stem[5]), any(k in stem for k in BLOODY)
    key = stem + ("_Usado" if gore else "_Usado_SinGore")
    old = bpy.data.images.get(key)
    if old:
        return old
    kept = os.path.join(os.environ.get("VISIONARY_CACHE", ""), key + "_v3.png")     # Painted once, then read again.
    if os.environ.get("VISIONARY_CACHE") and os.path.exists(kept):
        new = bpy.data.images.load(kept)
        new.name, new["de"] = key, path
        return new
    a = wear.pixels(path, True)
    k = max(a.shape[0] // size, 1)
    if k > 1:
        a = a.reshape(a.shape[0] // k, k, a.shape[1] // k, k, 3).mean((1, 3))
    h, w = a.shape[:2]
    v, u = np.meshgrid(np.arange(h) / h, np.arange(w) / w, indexing="ij")
    u, v, o = u.ravel().astype(F32), v.ravel().astype(F32), np.zeros(h * w, F32) + F32(seed)
    a = a.reshape(-1, 3).astype(F32)

    def coat(m, c):
        a[:] = a + (np.asarray(c, F32) - a) * np.clip(m, 0, 1)[:, None]
    big, mid, fine = fbm(u, v, o, 3, 4, 1), fbm(u, v, o, 11, 3, 2), noise(u, v, o, 80, 3)
    light = float(np.median(a))
    a *= (0.92 + 0.35 * big + 0.12 * fine)[:, None]
    coat(smooth(0.0, 0.5, big) * 0.45, rgb(118, 102, 80) * max(min(light * 3, 1), 0.55))      # Dust.
    coat(smooth(0.18, 0.45, mid - 0.4 * big) * 0.60, rgb(40, 32, 25))
    s = smooth(0.975, 0.997, ridge(u, v * 0.35, o, 16, 1, 4, 0.10)) * smooth(0.0, 0.3, fbm(u, v, o, 5, 2, 5))
    coat(s * 0.6, np.minimum(np.median(a, 0) * 3.0 + 0.05, 1))
    coat(smooth(0.30, 0.50, fbm(u, v, o, 7, 4, 6)) * 0.70, rgb(112, 62, 34))                   # Rust and mud.
    if gore and bloody:
        b = fbm(u, v, o, 8, 5, 7) + 0.30 * noise(u, v, o, 46, 8) + 0.10 * noise(u, v, o, 120, 9)
        coat(smooth(0.20, 0.30, b) * 0.80, rgb(78, 15, 11))
        coat(smooth(0.30, 0.42, b) * 0.90, rgb(44, 5, 5))
    c = np.clip(a, 0, 1)
    c = np.where(c > 0.0031308, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055, c * 12.92)
    new = bpy.data.images.new(key, w, h)
    new["de"] = path
    px = np.ones((h * w, 4), F32)
    px[:, :3] = c
    new.pixels.foreach_set(px.ravel())
    new.update()
    if os.environ.get("VISIONARY_CACHE"):
        mine = "%s.%d.png" % (kept, os.getpid())      # Whole or not at all: other builds may be reading.
        new.filepath_raw, new.file_format = mine, "PNG"
        new.save()
        os.replace(mine, kept)
        new.filepath_raw = kept
    return new


def load(gore, drop=(), glass=(120, 8, 6), glow=0.12):
    """[(object, block that carries it, its place in the space of the suits)]"""
    with bpy.data.libraries.load(os.path.join(wear.ROOT, FILE)) as (a, b):
        b.collections = [SUIT]
    c = b.collections[0]
    axis = next(o for o in c.objects if o.type == "EMPTY")
    out, done = [], set()
    for o in list(c.objects):
        if o.type != "MESH":
            continue
        own = o.matrix_parent_inverse @ o.matrix_basis if o.parent else Matrix.Translation(-axis.location) @ o.matrix_basis
        # Its place from the axis, that stands on the ground at z = -300.
        P = np.array([own @ v.co for v in list(o.data.vertices)[::7]])
        x, z = P[:, 0].mean(), P[:, 2].mean() - 300
        name = o.name.replace("Juggernaut", "")
        part = part_of(name, x, z)
        if any(all(k in name + " " + part for k in d.split("&")) for d in drop):
            continue
        for m in [q.material for q in o.material_slots]:        # Each colour of the suit is a material of the object.
            if m.name in done:
                continue
            done.add(m.name)
            t = m.node_tree
            mix = next(n for n in t.nodes if n.type == "MIX")
            q = mix.inputs[6].links[0].from_node
            q.image = used(os.path.normpath(bpy.path.abspath(q.image.filepath, library=q.image.library)), gore)
            b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
            if "Mask_Glass" in m.name and glass:
                mix.inputs[7].default_value = (*rgb(*glass).tolist(), 1)
                b.inputs["Emission Color"].default_value = (*rgb(*glass).tolist(), 1)
                b.inputs["Emission Strength"].default_value = glow
        out.append((o, part, Matrix.Translation((0, 0, -300)) @ own))
    return out


def lava(K, m, seed, glow=1.6):
    """Cracks with fire inside."""
    c = K.r((2.6, 2.6, 2.6), 2, seed, 0.12)
    K.coat(m * smooth(0.72, 0.93, c) * 0.8, rgb(40, 8, 6))
    K.rise(m * smooth(0.80, 0.97, c), -0.030)
    q = m * smooth(0.950, 0.985, c)
    K.coat(q, rgb(255, 92, 24), 0.3)
    K.glow = np.maximum(K.glow, q * F32(glow))


def juggernaut(K, gore=True):
    tone = (122, 126, 86)
    K.flesh(K.on(), tone, 0.9, 300, 1.5)
    K.coat(K.on((TORSO,) + tuple(ARMS) + tuple(LEGS)), rgb(24, 25, 28), 0.85)       # Under the suit.
    K.features(tone, 1.2, 19)
    K.eyes((255, 60, 30), 2.0)
    E = Extra("Ojos", "Head", "bone", 128)      # What shines behind the glass.
    from characters import tube
    for s in (-1, 1):
        tube(E, [(0.36 * s, -0.735, 4.70), (0.27 * s, -0.775, 4.655), (0.17 * s, -0.795, 4.615), (0.10 * s, -0.800, 4.590)], [0.006, 0.034, 0.038, 0.006], rgb(255, 52, 24), 8, 1.0, [3, 4, 4, 3])
    return [("suit", gore, ()), E]


def enojado(K, gore=True):
    """In a rage: half of the suit is gone, and what was inside comes out."""
    from characters import lump, plate, spike
    tone = (126, 62, 50)
    K.flesh(K.on(), tone, 0.35, 310, 2.0)
    q = smooth(-0.1, 0.5, noise(K.x, K.y, K.z, 14, 312))
    K.high += (q * 0.022).astype(F32)
    K.shade(smooth(0.4, 0.0, q) * 0.6, 0.55)
    lava(K, K.on((LARM, HEAD, TORSO)), 314)
    K.coat(K.on((RARM,) + tuple(LEGS)), rgb(24, 25, 28), 0.85)
    K.hands((38, 28, 26))
    K.features(tone, 1.4, 21)
    K.eyes((255, 110, 30), 2.2, 0.095, 0.070, 28, z=4.68)
    if gore:
        K.splat(K.on(HEAD, FRONT), 0.0, 4.12, 0.20, 0.1, 315)
        K.splat(K.on(LARM, AROUND), 0.0, 2.15, 0.45, 0.0, 316)
    K.mouth(0.0, 4.32, 0.27, 0.125, 0.20, 8, 47, gore=gore)
    out = [("suit", gore, ("Mask", "Helmet", "Collar", "Headset", "Jacket&LeftUpperArm", "Jacket&LeftLowerArm", "ArmGuard&LeftLowerArm", "Gloves&Left", "Shoulder&LeftUpperArm", "Apron", "AmmoBelt", "MedPouch", "LegArmor&LeftLowerLeg"))]
    bone, dark = (150, 126, 96), (60, 28, 22)
    E = Extra("Hombro", "LeftUpperArm", "bone", 1024, 0.5)
    plate(E, (1.58, 0, 3.98), (0.3, 0, 1), (1, 0, -0.1), 0.56, 0.50, 0.24, bone, dark, 0.22, 0.03, 0.25, 320)
    for i in range(3):
        plate(E, (2.05, 0, 3.66 - 0.26 * i), (1, 0, 0.35), (0.2, 0, -1), 0.54 - 0.05 * i, 0.26, 0.20, bone, dark, 0.25, 0.12, 0.3, 321 + i)
    for y, l in ((-0.36, 0.5), (0.0, 0.72), (0.36, 0.5)):
        spike(E, (1.70, y, 4.12), (0.22, y * 0.3, l), 0.15, (0.22, 0, 0), bone, dark)
    F = Extra("Antebrazo", "LeftLowerArm", "bone", 512, 0.5)
    for i in range(3):
        spike(F, (1.95, 0.30 - 0.30 * i, 2.95 - 0.22 * i), (0.44, 0.10, 0.10), 0.13, (0.10, 0, 0.16), bone, dark)
    G = Extra("Garras", "LeftHand", "bone", 512, 0.4)
    for y in (-0.36, -0.12, 0.12, 0.36):
        spike(G, (1.86, y, 2.03), (0.08, -0.04, -0.46), 0.085, (-0.16, 0, 0), (70, 52, 42), (34, 18, 16))
    L = Extra("Bultos", "LeftUpperArm", "flesh")
    for c, n, r in (((1.60, -0.5, 3.60), (0, -1, 0), 0.22), ((1.78, -0.5, 3.30), (0, -1, 0), 0.15), ((1.36, -0.5, 3.32), (0, -1, 0), 0.13), ((1.55, 0.5, 3.5), (0, 1, 0), 0.22)):
        lump(L, c, n, r, (112, 44, 36), (255, 120, 40), 0.8, 0.6)
    H = Extra("Cuernos", "Head", "bone", 512, 0.5)
    for s in (-1, 1):
        plate(H, (0.27 * s, -0.56, 4.90), (0.45 * s, -1, 0.35), (-0.25 * s, 0, -1), 0.26, 0.12, 0.12, bone, dark, 0.4, 0.02, 0.2, 340 + s)
        spike(H, (0.46 * s, -0.20, 4.96), (0.22 * s, -0.10, 0.26), 0.13, (0.02 * s, -0.12, 0.24), bone, dark)
        spike(H, (0.52 * s, 0.14, 4.90), (0.20 * s, 0.06, 0.16), 0.10, (0.02 * s, 0.02, 0.18), bone, dark)
    for i in range(3):
        spike(H, (0, 0.02 + 0.24 * i, 5.05 - 0.05 * i), (0, 0.10, 0.22), 0.10, (0, 0.12, 0), bone, dark)
    return out + [E, F, G, L, H]
