"""The minerals. Each has four shapes, that are told apart by their form and not only by their colour:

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
    # Those of the second part of the mine
    "Salt": ("Sal", "Common", "conservar comida y sueros"),
    "Tin": ("Estaño", "Common", "soldadura y latas"),
    "Saltpeter": ("Salitre", "Uncommon", "pólvora, con carbón y azufre"),
    "Zinc": ("Zinc", "Uncommon", "latón de los casquillos"),
    "Bauxite": ("Bauxita", "Uncommon", "aluminio: cuerpos de armas y accesorios"),
    "Lithium": ("Litio", "Rare", "baterías"),
    "Silver": ("Plata", "Rare", "electrónica, medicina y venta"),
    "Cobalt": ("Cobalto", "Rare", "herramientas y baterías mejores"),
    "Obsidian": ("Obsidiana", "Rare", "filos"),
    "Amethyst": ("Amatista", "Epic", "venta y adornos"),
    "Titanium": ("Titanio", "Epic", "blindaje y piezas ligeras"),
    "Emerald": ("Esmeralda", "Epic", "venta y ópticas"),
    "Ruby": ("Rubí", "Legendary", "láseres"),
    "Diamond": ("Diamante", "Mythic", "brocas, y lo más caro de la mina"),
}
HOST = {"Coal": "ore_host_dark", "Iron": "ore_host_warm", "Copper": "ore_host_warm", "Sulfur": "ore_host", "Lead": "ore_host_dark", "Quartz": "ore_host", "Gold": "ore_host_warm", "Uranium": "ore_host_dark",
    "Salt": "ore_host_pale", "Tin": "ore_host_warm", "Saltpeter": "ore_host", "Zinc": "ore_host", "Bauxite": "ore_host_ochre", "Lithium": "ore_host_pale", "Silver": "ore_host_dark", "Cobalt": "ore_host", "Obsidian": "ore_host_dark",
    "Amethyst": "ore_host", "Titanium": "ore_host_pale", "Emerald": "ore_host_dark", "Ruby": "ore_host_pale", "Diamond": "ore_host_blue"}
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
            stone.bead(k, "hematite" if (i + j) % 4 else "hematite_red", q, big * rng.uniform(0.34, 0.6), 2 if s > 0.5 and (j < 5 or s != SEAM) else 1)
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


def solid(k, mat, p, axis, spin, rings):
    """Closed by its two ends: rings of (sides, radius, height) of the same number of sides."""
    m = stone.frame(axis, spin)
    n = rings[0][0]
    points, faces = [], []
    for sides, r, h in rings:
        points += [(math.cos(a) * r, math.sin(a) * r, h) for a in np.arange(sides) * 2 * math.pi / sides]
    for j in range(len(rings) - 1):
        faces += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    last = (len(rings) - 1) * n
    faces += [tuple(range(n))[::-1], tuple(range(last, last + n))]
    k.mesh(mat, np.array(points) @ m.T + p, faces)


def salt(k, rng, host, s, toward):
    """Clear cubes, all turned the same way, one over another as steps."""
    turn = stone.frame(spread(rng, toward, 0.35, 0.2), rng.uniform(0, 1.5))
    for i, (p, d) in enumerate(stone.on(host, rng, 15 if s > 0.5 else 7, toward, 0.2, 0.75 * s)):
        big = rng.uniform(0.75, 1.75) * s
        stone.cube(k, "salt" if i % 3 else "salt_deep", p + d * big * 0.2, big, turn, 0.03)
        for j in range(3):
            side = turn @ np.array([rng.choice((-0.5, 0.5)), rng.choice((-0.5, 0.5)), rng.choice((-0.35, 0.5))])
            stone.cube(k, "salt", p + d * big * 0.2 + side * big, big * rng.uniform(0.35, 0.6), turn, 0.03)
    for p, d in stone.on(host, rng, 14, toward, 0.0, 0.7 * s):
        stone.put(k, "salt_deep", stone.chip(rng, np.array((1.7, 1.4, 0.4)) * s, 12, 0.5), p, stone.frame(d))


def tin(k, rng, host, s, toward):
    """Short dark crystals of eight sides that shine, with drops of white metal."""
    for i, (p, d) in enumerate(stone.on(host, rng, 22 if s > 0.5 else 11, toward, 0.2, 0.62 * s)):
        big = rng.uniform(0.5, 1.0) * s
        solid(k, "cassiterite", p, spread(rng, d, 0.4), rng.uniform(0, 6), ((8, big * 0.5, -0.3 * big), (8, big * 0.72, 0.15 * big), (8, big * 0.72, 0.75 * big), (8, big * 0.22, 1.35 * big)))
    for p, d in stone.on(host, rng, 11 if s > 0.5 else 6, toward, 0.2, 0.9 * s):
        for _ in range(3):
            stone.bead(k, "tin_bright", p + rng.normal(size=3) * 0.24 * s + d * 0.1 * s, rng.uniform(0.18, 0.4) * s, 2, (1, 1, 0.8))


def saltpeter(k, rng, host, s, toward):
    """White hair of needles over a crust, as it grows on the walls of dry caves."""
    for i, (p, d) in enumerate(stone.on(host, rng, 12 if s > 0.5 else 6, toward, 0.2, 1.15 * s)):
        stone.put(k, "saltpeter", stone.lump(rng, np.array((1.7, 1.5, 0.7)) * s * rng.uniform(0.7, 1.2), 2, 0.5, 2), p, stone.frame(d))
        for _ in range(20 if s > 0.5 else 11):
            a = spread(rng, d, 0.62)
            q = p + a * rng.uniform(0.7, 1.9) * s
            k.rod("saltpeter", p, q, 0.075 * s, 0.015 * s, 4, False)


def zinc(k, rng, host, s, toward):
    """Pyramids of three sides with the colour of burnt honey."""
    for i, (p, d) in enumerate(stone.on(host, rng, 24 if s > 0.5 else 12, toward, 0.2, 0.6 * s)):
        big = rng.uniform(0.7, 1.35) * s
        solid(k, "sphalerite" if i % 3 else "sphalerite_dark", p, spread(rng, d, 0.35), rng.uniform(0, 6), ((3, big * 0.55, -0.35 * big), (3, big * 0.95, 0.05 * big), (3, big * 0.12, 1.15 * big)))
    for p, d in stone.on(host, rng, 9, toward, 0.0, 0.9 * s):
        stone.put(k, "sphalerite_dark", stone.chip(rng, np.array((1.4, 1.2, 0.5)) * s, 11, 0.3), p, stone.frame(d))


def bauxite(k, rng, host, s, toward):
    """Clay in lumps, full of round grains of another red."""
    for i, (p, d) in enumerate(stone.on(host, rng, 7 if s > 0.5 else 4, toward, 0.25, 1.35 * s)):
        body = stone.lump(rng, np.array((2.5, 2.2, 1.5)) * s * rng.uniform(0.8, 1.2), 2, 0.25, 3)
        m = stone.frame(d)
        stone.put(k, "bauxite", body, p, m)
        for q, e in stone.on(body, rng, 13 if s > 0.5 else 8, (0, 0, 1), 0.05, 0.36 * s):
            stone.bead(k, "bauxite_red", p + m @ (q - e * 0.05 * s), rng.uniform(0.17, 0.33) * s, 2 if s > 0.5 else 1)


def lithium(k, rng, host, s, toward):
    """Books of thin leaves of mica, of a pale purple."""
    for i, (p, d) in enumerate(stone.on(host, rng, 15 if s > 0.5 else 8, toward, 0.2, 0.8 * s)):
        axis = spread(rng, np.cross(d, rng.normal(size=3)), 0.35)
        big, spin = rng.uniform(0.6, 1.05) * s, rng.uniform(0, 6)
        for j in range(6):
            r = big * rng.uniform(0.72, 1.05)
            h = j * 0.17 * s
            solid(k, "lepidolite_deep" if j % 3 == 2 else "lepidolite", p + d * big * 0.4 + rng.normal(size=3) * 0.05 * s, axis, spin + rng.uniform(-0.08, 0.08), ((6, r, h), (6, r, h + 0.12 * s)))


def silver(k, rng, host, s, toward):
    """Wires of white metal that come out of the stone and bend, and black leaves."""
    for i, (p, d) in enumerate(stone.on(host, rng, 13 if s > 0.5 else 7, toward, 0.2, 0.85 * s)):
        stone.put(k, "silver_dark", stone.lump(rng, np.array((1.2, 1.0, 0.5)) * s, 1, 0.4, 2), p, stone.frame(d))
        for _ in range(3 if s > 0.5 else 2):
            q, a, r = p, spread(rng, d, 0.35), rng.uniform(0.11, 0.19) * s
            bend = rng.normal(size=3) * 0.42
            for j in range(6):
                n = q + a * rng.uniform(0.28, 0.42) * s
                k.rod("silver", q, n, r * (1 - j * 0.12), r * (1 - (j + 1) * 0.12), 5)
                a = a + bend * (0.5 + j * 0.16)
                a, q = a / np.linalg.norm(a), n
    for p, d in stone.on(host, rng, 9, toward, 0.2, 1.0 * s):
        stone.put(k, "silver", stone.chip(rng, np.array((0.9, 0.7, 0.3)) * s, 11, 0.3), p, stone.frame(d))


def cobalt(k, rng, host, s, toward):
    """Fans of blue blades, that open from a point."""
    for i, (p, d) in enumerate(stone.on(host, rng, 9 if s > 0.5 else 5, toward, 0.25, 1.35 * s)):
        m = stone.frame(d, rng.uniform(0, 6))
        for j in range(13 if s > 0.5 else 8):
            a = j * 2.4
            lean = 0.25 + 0.95 * math.sqrt(j / 13)
            axis = m @ np.array((math.cos(a) * math.sin(lean), math.sin(a) * math.sin(lean), math.cos(lean)))
            long = rng.uniform(0.95, 1.6) * s
            stone.crystal(k, "cobalt" if j % 3 else "cobalt_deep", p - d * 0.15 * s, axis, long, 0.24 * s, rng, 4, 0.25, 0.4, 0.4)
    for p, d in stone.on(host, rng, 8, toward, 0.0, 0.9 * s):
        stone.put(k, "cobalt_deep", stone.chip(rng, np.array((1.3, 1.1, 0.35)) * s, 12, 0.3), p, stone.frame(d))


def obsidian(k, rng, host, s, toward):
    """Great blades of black glass, sharp."""
    t = np.array(toward, float)
    for i, (p, d) in enumerate(stone.on(host, rng, 15 if s > 0.5 else 8, toward, 0.2, 0.8 * s)):
        axis = spread(rng, d + t * 0.5, 0.35, 0.25)
        long = rng.uniform(1.5, 3.6) * s
        m = stone.frame(axis, rng.uniform(0, 6))
        w, thick = long * rng.uniform(0.2, 0.3), long * rng.uniform(0.09, 0.14)
        line = ((-0.12, 0.7), (0.25, 1.0), (0.62, 0.72), (1.0, 0.03))
        points, faces = [], []
        for h, r in line:
            off = rng.uniform(-0.12, 0.12) * w
            points += [(-w * r + off, 0, h * long), (off, -thick * r, h * long), (w * r + off, 0, h * long), (off * 0.4, thick * r, h * long)]
        for j in range(3):
            faces += [(j * 4 + a, j * 4 + (a + 1) % 4, j * 4 + 4 + (a + 1) % 4, j * 4 + 4 + a) for a in range(4)]
        faces += [(3, 2, 1, 0), (12, 13, 14, 15)]
        k.mesh("obsidian" if i % 3 else "obsidian_edge", np.array(points) @ m.T + p, faces)
    for p, d in stone.on(host, rng, 12, toward, 0.0, 0.7 * s):
        stone.put(k, "obsidian_edge", stone.chip(rng, np.array((1.3, 1.0, 0.6)) * s, 10, 0.15), p, stone.turned(rng))


def amethyst(k, rng, host, s, toward):
    """An open geode: a bowl of stone, full of purple points."""
    p, d = max(stone.on(host, rng, 24, toward, 0.5), key=lambda q: q[0] @ np.array(toward, float))
    middle = p * 0.55 + host[0].mean(0) * 0.45 + np.array(toward, float) * 0.9 * s
    m = stone.frame(toward, 0.4)
    big = 2.35 * s
    rings = [(1.02, 0.55), (1.2, 0.72), (1.12, 0.86), (0.9, 0.8), (0.72, 0.45), (0.4, 0.2), (0.0, 0.12)]
    n = 18
    wave = 1 + 0.1 * np.sin(np.arange(n) * 2 * math.pi / n * 3 + rng.uniform(0, 6)) + rng.uniform(-0.04, 0.04, n)
    at = lambda a, r, h: middle + m @ np.array((math.cos(a) * r * big, math.sin(a) * r * big * 0.86, h * big))
    points = [at(j * 2 * math.pi / n, r * wave[j], h) for r, h in [(0.9, -0.55)] + rings for j in range(n)]
    for i in range(len(rings)):
        part = points[i * n : i * n + 2 * n]
        faces = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
        k.mesh(HOST["Amethyst"] if i < 2 else "ore_host_pale" if i < 4 else "amethyst_pale", part, faces if i < len(rings) - 1 else [f for f in faces])
    for j in range(64 if s > 0.5 else 30):
        r = 0.86 * math.sqrt((j + 0.5) / (64 if s > 0.5 else 30))
        a = j * 2.4
        root = at(a, r * 0.95, 0.12 + 0.62 * r * r)
        axis = m @ np.array((-math.cos(a) * r * 0.75, -math.sin(a) * r * 0.75, 1.0)) + rng.normal(size=3) * 0.12
        axis /= np.linalg.norm(axis)
        stone.crystal(k, "amethyst" if j % 4 else "amethyst_pale", root - axis * 0.2 * s, axis, rng.uniform(0.65, 1.25) * s, rng.uniform(0.2, 0.3) * s, rng, 6, 0.42, 0.95)
    for q, e in stone.on(host, rng, 12, toward, 0.0, 0.9 * s):
        stone.crystal(k, "amethyst", q - e * 0.1 * s, spread(rng, e, 0.3), rng.uniform(0.5, 0.9) * s, 0.19 * s, rng)


def titanium(k, rng, host, s, toward):
    """Bars of blue metal that cross each other at the same angles, as a grid."""
    for i, (p, d) in enumerate(stone.on(host, rng, 6 if s > 0.5 else 4, toward, 0.3, 1.6 * s)):
        m = stone.frame(spread(rng, d, 0.2), rng.uniform(0, 6))
        for j in range(10 if s > 0.5 else 7):
            a = (j % 3) * math.pi / 3
            u = np.array((math.cos(a), math.sin(a), rng.uniform(0.0, 0.22)))
            v = np.array((-math.sin(a), math.cos(a), 0))
            c = p + m @ (v * rng.uniform(-0.75, 0.75) * s + np.array((0, 0, rng.uniform(0.12, 0.62) * s)))
            long, r = rng.uniform(1.6, 2.9) * s, rng.uniform(0.14, 0.27) * s
            axis = m @ (u / np.linalg.norm(u))
            solid(k, "titanium" if j % 4 else "titanium_gold", c - axis * long / 2, axis, 0.4, ((4, r * 0.4, 0), (4, r, r), (4, r, long - r), (4, r * 0.4, long)))
    for p, d in stone.on(host, rng, 12, toward, 0.0, 0.8 * s):
        stone.put(k, "titanium", stone.chip(rng, np.array((1.0, 0.8, 0.5)) * s, 10, 0.5), p, stone.turned(rng))


def emerald(k, rng, host, s, toward):
    """Green columns of six sides that end flat, over a patch of white."""
    t = np.array(toward, float)
    for p, d in stone.on(host, rng, 13, toward, 0.2, 0.7 * s):
        stone.put(k, "ore_host_pale", stone.chip(rng, np.array((1.7, 1.4, 0.6)) * s, 12, 0.3), p, stone.frame(d))
    for i, (p, d) in enumerate(stone.on(host, rng, 17 if s > 0.5 else 9, toward, 0.25, 0.72 * s)):
        long, r = rng.uniform(0.9, 2.5) * s, rng.uniform(0.25, 0.52) * s
        solid(k, "emerald" if i % 4 else "emerald_deep", p - d * 0.2 * s, spread(rng, d + t * 0.4, 0.3, 0.1), rng.uniform(0, 1), ((6, r, 0), (6, r, long - r * 0.18), (6, r * 0.8, long)))


def ruby(k, rng, host, s, toward):
    """Red barrels of six sides, thick, and flat plates of the same."""
    for i, (p, d) in enumerate(stone.on(host, rng, 15 if s > 0.5 else 8, toward, 0.25, 0.85 * s)):
        big = rng.uniform(0.6, 1.1) * s
        high = big * (rng.uniform(1.3, 1.9) if i % 3 else rng.uniform(0.45, 0.6))
        axis = spread(rng, d, 0.45)
        solid(k, "ruby" if i % 4 else "ruby_deep", p + d * big * 0.25 - axis * high * 0.4, axis, rng.uniform(0, 1), ((6, big * 0.42, 0), (6, big * 0.72, high * 0.5), (6, big * 0.42, high)))
    for p, d in stone.on(host, rng, 10, toward, 0.0, 0.9 * s):
        stone.put(k, "ruby_deep", stone.chip(rng, np.array((0.7, 0.6, 0.5)) * s, 9, 0.3), p, stone.turned(rng))


def diamond(k, rng, host, s, toward):
    """Few stones, big and clear: two pyramids by their base."""
    for i, (p, d) in enumerate(stone.on(host, rng, 12 if s > 0.5 else 7, toward, 0.3, 1.0 * s)):
        big = (rng.uniform(1.0, 1.35) if i < 4 else rng.uniform(0.4, 0.7)) * s
        axis = spread(rng, d, 0.4)
        solid(k, "diamond" if i % 3 else "diamond_light", p + d * big * 0.25 - axis * big * 0.78, axis, rng.uniform(0, 1), ((4, big * 0.05, 0), (4, big * 0.72, big * 0.72), (4, big * 0.72, big * 0.8), (4, big * 0.05, big * 1.52)))
        for j in range(5):
            a = j * 1.257 + rng.uniform(-0.2, 0.2)
            q = p + stone.frame(d) @ np.array((math.cos(a) * big * 0.75, math.sin(a) * big * 0.75, 0))
            stone.put(k, HOST["Diamond"], stone.chip(rng, np.array((0.8, 0.7, 0.6)) * big, 10), q, stone.turned(rng))


def _flat(shape, turn, at):
    return shape[0] @ turn.T + at, shape[1]


GROW = {"Coal": coal, "Iron": iron, "Copper": copper, "Sulfur": sulfur, "Lead": lead, "Quartz": quartz, "Gold": gold, "Uranium": uranium,
    "Salt": salt, "Tin": tin, "Saltpeter": saltpeter, "Zinc": zinc, "Bauxite": bauxite, "Lithium": lithium, "Silver": silver, "Cobalt": cobalt, "Obsidian": obsidian, "Amethyst": amethyst, "Titanium": titanium, "Emerald": emerald, "Ruby": ruby, "Diamond": diamond}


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
    seams(store)


SEAMS = ("Coal", "Iron", "Gold")
SEAM = 0.92  # The size of their mineral, that is simpler: there are many.


def seams(store):
    """Ore<Name>Seam0..2 and Ore<Name>SeamSpent: a piece of a band that runs along a wall, longer than it is high. They are put every 6.3."""
    for i, name in enumerate(SEAMS):
        host = HOST[name]
        for j in range(4):
            rng = np.random.default_rng(500 + i * 10 + j)
            p = kit.prop(store, f"Ore{name}Seam{'Spent' if j == 3 else j}")
            g = p.ghost()
            body = stone.lump(rng, (9.6, 2.5 if j < 3 else 1.8, 4.6), 3, 0.2, 9)
            stone.put(g, host, body)
            for a in range(8):  # The stone over it and under it.
                x = -4.2 + (a % 4) * 2.7 + rng.uniform(-0.4, 0.4)
                stone.put(g, host, stone.chip(rng, rng.uniform((1.8, 1.3, 1.0), (3.0, 1.9, 1.7)), 13), (x, 0, 2.2 if a < 4 else -2.2), stone.turned(rng))
            if j == 3:
                for q, d in stone.on(body, rng, 14, OUT, 0.3, 0.9):
                    stone.put(g, "mine_dark", stone.chip(rng, (1.3, 0.5, 1.2), 10, 0.2), q, stone.frame(d, rng.uniform(0, 6)))
                for q, d in stone.on(body, rng, 7, OUT, 0.3, 1.1):
                    grow_bit(g, name, rng, stone.chip(rng, (0.7, 0.7, 0.5), 10), q)
            else:
                for e in (-2.3, 2.3):  # Its mineral, from end to end.
                    half = stone.lump(rng, (5.4, 2.7, 3.9), 2, 0.2, 6)
                    GROW[name](g, rng, (half[0] + (e, 0, 0), half[1]), SEAM, OUT)
            p.collide(-3.6, -1.4, -2.0, 3.6, 1, 2.0)


def grow_bit(g, name, rng, bit, at):
    first = {"Coal": "coal_shine", "Iron": "hematite", "Copper": "copper_ore", "Sulfur": "sulfur", "Lead": "galena", "Quartz": "quartz", "Gold": "gold", "Uranium": "glow_uranium_deep",
        "Salt": "salt", "Tin": "cassiterite", "Saltpeter": "saltpeter", "Zinc": "sphalerite", "Bauxite": "bauxite_red", "Lithium": "lepidolite", "Silver": "silver", "Cobalt": "cobalt", "Obsidian": "obsidian", "Amethyst": "amethyst", "Titanium": "titanium", "Emerald": "emerald", "Ruby": "ruby", "Diamond": "diamond"}[name]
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
