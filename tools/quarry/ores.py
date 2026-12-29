"""The eight minerals. Each has four shapes, that are told apart by their form and not only by their colour:

    Ore<Name>        a vein on a wall, about 7 wide: the wall is at y = 0 and it looks to -y. Its middle is at z = 0.
    Ore<Name>Rock    a stone on the floor, with the same mineral, that stands on z = 0.
    Ore<Name>Spent   what is left of the vein when it has been mined.
    Ore<Name>Piece   what the player picks up, a bit longer than one stud.
"""

import math

import numpy as np

import kit
import stone

# name: how it is called in the game, its rarity, and what it would be for with what there already is in CraftCatalog.
LIST = {
    "Coal": ("Carbón", "Common", "pólvora y fuego"),
    "Iron": ("Hierro", "Common", "chatarra, clavos y pernos"),
    "Copper": ("Cobre", "Common", "cable y casquillos"),
    "Sulfur": ("Azufre", "Uncommon", "pólvora"),
    "Lead": ("Plomo", "Uncommon", "balas y blindaje"),
    "Quartz": ("Cuarzo", "Rare", "electrónica y miras"),
    "Gold": ("Oro", "Epic", "electrónica y venta"),
    "Uranium": ("Uranio", "Legendary", "objetos únicos; irradia"),
}
HOST = {"Coal": "ore_host_dark", "Iron": "ore_host_warm", "Copper": "ore_host_warm", "Sulfur": "ore_host", "Lead": "ore_host_dark", "Quartz": "ore_host", "Gold": "ore_host_warm", "Uranium": "ore_host_dark"}
OUT = np.array((0, -1.0, 0))


def spread(rng, d, much, up=0.0):
    v = np.array(d, float) + rng.normal(size=3) * much + (0, 0, up)
    return v / np.linalg.norm(v)


def coal(k, rng, host, s, toward):
    """Black layers that break in blocks, some of them bright."""
    n = 26 if s > 0.5 else 12
    for i, (p, d) in enumerate(stone.on(host, rng, n, toward, 0.25, 0.42 * s)):
        size = np.array((rng.uniform(1.0, 2.1), rng.uniform(0.8, 1.5), rng.uniform(0.45, 0.95))) * s
        tilt = stone.frame((rng.normal() * 0.13, rng.normal() * 0.13, 1), rng.uniform(-0.35, 0.35))
        stone.put(k, "coal_shine" if i % 3 == 0 else "coal", stone.chip(rng, size, 14, 0.88), p + d * 0.12 * s, tilt)


def iron(k, rng, host, s, toward):
    """Heaps of round beads, dark and red, as kidney ore grows."""
    for i, (p, d) in enumerate(stone.on(host, rng, 5 if s > 0.5 else 3, toward, 0.3, 1.5 * s)):
        m = stone.frame(d)
        big = rng.uniform(0.62, 0.95) * s
        stone.bead(k, "hematite", p + d * 0.05 * s, big, 2)
        for j in range(13):
            a, r = j * 2.4 + rng.uniform(-0.3, 0.3), big * 0.42 * math.sqrt(j + 1)
            q = p + m @ np.array((math.cos(a) * r, math.sin(a) * r, big * 0.55 - r * 0.42))
            stone.bead(k, "hematite" if (i + j) % 4 else "hematite_red", q, big * rng.uniform(0.34, 0.6), 2 if s > 0.5 else 1)
    for p, d in stone.on(host, rng, 9, toward, 0.1, 0.8 * s):
        stone.put(k, "hematite_red", stone.chip(rng, np.array((1.5, 1.1, 0.7)) * s * rng.uniform(0.7, 1.2), 12), p, stone.turned(rng))


def copper(k, rng, host, s, toward):
    """Bright branches of native copper over a green crust."""
    for p, d in stone.on(host, rng, 12, toward, 0.15, 0.9 * s):
        stone.put(k, "malachite", stone.lump(rng, np.array((1.9, 1.9, 0.75)) * s * rng.uniform(0.7, 1.25), 2, 0.3, 3), p, stone.frame(d))

    def branch(p, d, long, r, left):
        q = p + d * long
        k.rod("copper_ore", p, q, r, r * 0.72, 6)
        stone.bead(k, "copper_ore", q, r * rng.uniform(1.05, 1.7), 1, rng.uniform(0.8, 1.2, 3))
        if left:
            for _ in range(2 if rng.random() < 0.8 else 3):
                branch(q, spread(rng, d, 0.55), long * rng.uniform(0.62, 0.85), r * 0.74, left - 1)

    for p, d in stone.on(host, rng, 7 if s > 0.5 else 4, toward, 0.35, 1.1 * s):
        branch(p - d * 0.2 * s, spread(rng, d, 0.25, 0.25), rng.uniform(0.6, 0.95) * s, 0.24 * s, 2)
        stone.put(k, "copper_ore", stone.lump(rng, np.array((1.1, 1.0, 0.8)) * s, 2, 0.4, 2), p, stone.turned(rng))


def sulfur(k, rng, host, s, toward):
    """Yellow crystals with two points, close to each other."""
    for i, (p, d) in enumerate(stone.on(host, rng, 26 if s > 0.5 else 13, toward, 0.2, 0.5 * s)):
        big = rng.uniform(0.6, 1.0) if i < 8 else rng.uniform(0.32, 0.6)
        stone.double(k, "sulfur" if i % 4 else "sulfur_deep", p - d * 0.15 * s, spread(rng, d, 0.42, 0.15), big * 2.5 * s, big * 0.85 * s, rng)
    for p, d in stone.on(host, rng, 12, toward, 0.0, 0.6 * s):
        stone.put(k, "sulfur_deep", stone.chip(rng, np.array((1.3, 1.1, 0.5)) * s, 12, 0.3), p, stone.frame(d))


def lead(k, rng, host, s, toward):
    """Cubes that grow one into another, with the shine of metal."""
    for i, (p, d) in enumerate(stone.on(host, rng, 9 if s > 0.5 else 5, toward, 0.3, 0.95 * s)):
        turn = stone.turned(rng)
        big = rng.uniform(1.0, 1.75) * s
        stone.cube(k, "galena", p + d * big * 0.18, big, turn, 0.07)
        for j in range(4):
            side = turn @ rng.permutation(np.array((rng.choice((-1, 1)) * 0.5, rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4))))
            stone.cube(k, "galena_dark" if j % 2 else "galena", p + d * big * 0.18 + side * big, big * rng.uniform(0.3, 0.62), turn, 0.07)


def quartz(k, rng, host, s, toward):
    """A bunch of six sided points."""
    t = np.array(toward, float)
    many = 17 if s > 0.5 else 9
    middle = stone.on(host, rng, 1, toward, 0.85)[0][0]
    for i, (p, d) in enumerate(stone.on(host, rng, many, toward, 0.25, 0.45 * s)):
        near = max(0.0, 1 - np.linalg.norm(p - middle) / (3.2 * s))
        long = (1.3 + 3.6 * near * rng.uniform(0.7, 1.1)) * s
        axis = spread(rng, d * 0.6 + t * 0.7 + (p - middle) / (3.4 * s), 0.12, 0.12)
        stone.crystal(k, "quartz" if i % 5 else "quartz_rose", p - axis * 0.3 * s, axis, long, (0.17 + 0.115 * long / s) * s, rng)
    for p, d in stone.on(host, rng, 22, toward, 0.1, 0.4 * s):
        stone.crystal(k, "quartz", p - d * 0.1 * s, spread(rng, d, 0.35), rng.uniform(0.4, 0.85) * s, 0.17 * s, rng)


def gold(k, rng, host, s, toward):
    """A vein of white quartz across the stone, with nuggets and leaves of gold in it."""
    lean = rng.uniform(0.25, 0.5)
    high = np.array((0, 0, 1.0)) if abs(toward[2]) < 0.5 else np.array((0, 1.0, 0.0))  # Across what one sees of the stone.
    all_ = stone.on(host, rng, 110, toward, 0.0, 0.1 * s)
    middle = float(np.median([p @ high for p, _ in all_]))
    line = sorted((q for q in all_ if abs(q[0] @ high - middle - q[0][0] * lean) < 0.62 * s), key=lambda q: q[0][0])[:26]
    for i, (p, d) in enumerate(line):
        stone.put(k, "quartz", stone.chip(rng, np.array((1.45, 1.05, 0.8)) * s * rng.uniform(0.7, 1.15), 12, 0.4), p, stone.frame(d, rng.uniform(0, 6)))
    for i, (p, d) in enumerate(line):
        if i % 3 == 2:
            continue
        q = p + d * 0.42 * s + rng.normal(size=3) * 0.16 * s
        for j in range(3):
            stone.put(k, "gold_bright" if j == 0 else "gold", stone.lump(rng, np.array((0.72, 0.6, 0.45)) * s * rng.uniform(0.6, 1.3), 1 if j else 2, 0.5, 2), q + rng.normal(size=3) * 0.24 * s, stone.turned(rng))
        if i % 4 == 0:
            axis = spread(rng, d, 0.35)
            stone.put(k, "gold_bright", stone.chip(rng, np.array((0.5, 0.09, 1.3)) * s, 14, 0.4), q + axis * 0.4 * s, stone.frame(axis, rng.uniform(0, 6)))


def uranium(k, rng, host, s, toward):
    """Black beads of pitchblende, with thin green plates that shine."""
    for i, (p, d) in enumerate(stone.on(host, rng, 5 if s > 0.5 else 3, toward, 0.25, 1.4 * s)):
        m = stone.frame(d)
        big = rng.uniform(0.6, 0.85) * s
        for j in range(12):
            a, r = j * 2.4, big * 0.4 * math.sqrt(j)
            stone.bead(k, "pitchblende", p + m @ np.array((math.cos(a) * r, math.sin(a) * r, big * 0.45 - r * 0.4)), big * rng.uniform(0.42, 0.7), 2 if s > 0.5 else 1)
    for i, (p, d) in enumerate(stone.on(host, rng, 26 if s > 0.5 else 14, toward, 0.2, 0.5 * s)):
        m = stone.frame(spread(rng, np.cross(d, rng.normal(size=3)), 0.3), rng.uniform(0, 6))
        w = rng.uniform(0.45, 1.05) * s
        shape = np.array((w, w, 0.16 * s))
        p = p + d * w * 0.42
        points = np.array([(x * (1 - c * 0.35), y * (1 - c * 0.35), z) for z, c in ((-0.5, 0), (0.5, 0)) for x, y in ((-0.5, -0.32), (-0.32, -0.5), (0.32, -0.5), (0.5, -0.32), (0.5, 0.32), (0.32, 0.5), (-0.32, 0.5), (-0.5, 0.32))]) * shape
        faces = [tuple(range(8))[::-1], tuple(range(8, 16))] + [(a, (a + 1) % 8, 8 + (a + 1) % 8, 8 + a) for a in range(8)]
        k.mesh("glow_uranium" if i % 3 else "glow_uranium_deep", points @ m.T + p, faces)
    for p, d in stone.on(host, rng, 7, toward, 0.0, 0.9 * s):
        k.mesh("glow_uranium_deep", *_flat(stone.chip(rng, np.array((1.2, 1.0, 0.22)) * s, 12, 0.2), stone.frame(d), p))


def _flat(shape, turn, at):
    return shape[0] @ turn.T + at, shape[1]


GROW = {"Coal": coal, "Iron": iron, "Copper": copper, "Sulfur": sulfur, "Lead": lead, "Quartz": quartz, "Gold": gold, "Uranium": uranium}


def library(store):
    if "OreCoal" in store.props:
        return
    for i, (name, grow) in enumerate(GROW.items()):
        host = HOST[name]
        # The vein
        rng = np.random.default_rng(100 + i)
        p = kit.prop(store, "Ore" + name)
        g = p.ghost()
        body = stone.lump(rng, (7.4, 3.6, 6.2), 3, 0.2, 10)
        stone.put(g, host, body)
        for a in range(6):
            t = a * 1.05 + rng.uniform(-0.2, 0.2)
            stone.put(g, host, stone.chip(rng, rng.uniform((1.6, 1.4, 1.3), (2.9, 2.0, 2.2)), 13), (math.cos(t) * 3.2, -0.1, math.sin(t) * 2.6), stone.turned(rng))
        grow(g, rng, body, 1.0, OUT)
        p.collide(-3.2, -1.9, -2.7, 3.2, 1, 2.7)
        if name == "Uranium":
            g.light(0, -3.2, 0.5, (0.42, 1, 0.25), 0.7, 16)
        # On the floor
        rng = np.random.default_rng(200 + i)
        p = kit.prop(store, f"Ore{name}Rock")
        g = p.ghost()
        body = stone.lump(rng, (5.2, 4.6, 4.4), 3, 0.24, 10)
        body = body[0] + (0, 0, 1.25), body[1]
        stone.put(g, host, body)
        for a in range(5):
            t = a * 1.26 + rng.uniform(-0.3, 0.3)
            size = rng.uniform((0.8, 0.7, 0.6), (1.7, 1.5, 1.1))
            stone.put(g, host, stone.chip(rng, size, 12), (math.cos(t) * 2.9, math.sin(t) * 2.6, size[2] * 0.3), stone.frame((0, 0, 1), rng.uniform(0, 6)))
        grow(g, rng, body, 0.82, (0, -0.55, 0.85))
        p.collide(-2.2, -2, 0, 2.2, 2, 3.1)
        if name == "Uranium":
            g.light(0, -1.5, 4, (0.42, 1, 0.25), 0.6, 14)
        # Spent
        rng = np.random.default_rng(300 + i)
        p = kit.prop(store, f"Ore{name}Spent")
        g = p.ghost()
        body = stone.lump(rng, (7.0, 2.2, 5.8), 3, 0.32, 14)
        stone.put(g, host, body)
        for q, d in stone.on(body, rng, 12, OUT, 0.3, 0.9):  # Where the pick hit.
            stone.put(g, "mine_dark", stone.chip(rng, (1.3, 0.5, 1.2), 10, 0.2), q, stone.frame(d, rng.uniform(0, 6)))
        small = stone.on(body, rng, 5, OUT, 0.3, 1.2)
        tiny = np.random.default_rng(310 + i)
        for q, d in small:
            bit = stone.chip(tiny, (0.7, 0.7, 0.5), 10)
            grow_bit(g, name, tiny, bit, q)
        p.collide(-3, -1.1, -2.5, 3, 1, 2.5)
        # In the hand
        rng = np.random.default_rng(400 + i)
        p = kit.prop(store, f"Ore{name}Piece")
        g = p.ghost()
        body = stone.lump(rng, (1.15, 0.95, 0.8), 2, 0.25, 6)
        body = body[0] + (0, 0, 0.4), body[1]
        stone.put(g, host, body)
        grow(g, rng, body, 0.27, (0, -0.45, 0.9))


def grow_bit(g, name, rng, bit, at):
    first = {"Coal": "coal_shine", "Iron": "hematite", "Copper": "copper_ore", "Sulfur": "sulfur", "Lead": "galena", "Quartz": "quartz", "Gold": "gold", "Uranium": "glow_uranium_deep"}[name]
    stone.put(g, first, (bit[0] * 0.62, bit[1]), at, stone.turned(rng))


def show(k):
    """Each one in a corner of its own, 40 apart, for the sheet."""
    library(k.store)
    for i, name in enumerate(GROW):
        g = k.to(i * 40, 0)
        g.box("wall_dark", -20, 0.4, -1, 20, 2, 26)
        g.box("floor_dark", -20, -40, -1, 20, 0.4, 0)
        g.put("Ore" + name, -4.6, 0.3, 6.4)
        g.put(f"Ore{name}Spent", 5.4, 0.3, 6.4)
        g.put(f"Ore{name}Rock", -4.2, -8.2, 0)
        g.box("wall_dark", 2.6, -9.6, 0, 6.6, -6.2, 1.8, 0.15)
        g.put(f"Ore{name}Piece", 4.6, -8.0, 1.8, 20, 1.6)
