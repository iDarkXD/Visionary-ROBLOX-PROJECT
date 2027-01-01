"""The Merry Mirage, the ship of the lagoon: a galleon of plaster and boards that one walks from its hold to its crow's nest. Frame: y from the stern to the
bow, the keel at z = KEEL, its deck at DECK."""

import math

import numpy as np

import neon as N
import parts
import shapes
import shell

KEEL, HOLD, DECK, QUARTER = -8.6, -2.6, 6.0, 15.0
LONG = 104
STEP = 8
HATCH = (-3.4, 56, 3.4, 72)
HOLE = (40, 52)  # Of the side of +x: the hull broke there.


def beam(y):
    """Half of its width on the deck."""
    if y < 26:
        return 10 + 3.2 * math.sin(y / 26 * math.pi / 2)
    if y < 58:
        return 13.2
    return max(0.4, 13.2 * math.cos((y - 58) / (LONG - 58) * math.pi / 2) ** 0.72)


def top(y):
    """Of the bulwark."""
    return DECK + 3.6 + (9 if y < 26 else 0) + (4.4 if y > 84 else 0)


def rib(y, e, h=None):
    b = beam(y)
    low = KEEL + max(0, (y - 78) / 26) ** 2 * 6
    return [(e * 0.3, y, low), (e * b * 0.62, y, low + 1.6), (e * b * 0.93, y, low + 5), (e * b * 1.04, y, 0.5), (e * b, y, DECK), (e * b * 0.97, y, h or top(y))]


def hull(k):
    ys = [0, 6, 12, 18, 25.9, 26.1, 33, 40, 46, 52, 58, 64, 70, 76, 83.9, 84.1, 90, 96, 100, LONG]
    mats = ("beam_wood", "beam_wood", "wood_dark", "wood_dark", "enamel_red")
    for e in (-1, 1):
        for a, b in zip(ys, ys[1:]):
            m = (a + b) / 2
            p, q = rib(a, e, top(m)), rib(b, e, top(m))
            for j in range(5):
                if e > 0 and (HOLE[0] <= a < HOLE[1] and j in (1, 2) or a == 33 and j == 4):
                    continue
                f = [p[j], q[j], q[j + 1], p[j + 1]]
                shell.both(k, mats[j], f, [(0, 1, 2, 3)])
            # What stops one: upright boards along its side
            length, yaw = math.dist(p[3][:2], q[3][:2]), math.degrees(math.atan2(q[3][1] - p[3][1], q[3][0] - p[3][0]))
            c = k.to(p[3][0], p[3][1], 0, yaw)
            if e > 0 and HOLE[0] <= a < HOLE[1]:
                c.collide(0, -0.4, 0.5, length, 0.4, top(m))
            elif not (e > 0 and a == 33):
                c.collide(0, -0.4, KEEL + 2, length, 0.4, top(m))
            else:  # Where the gangway comes in
                c.collide(0, -0.4, KEEL + 2, length, 0.4, DECK)
            k.ghost().beam("gold_old", p[5], q[5], 0.7, 0.5) if not (e > 0 and a == 33) else None
            k.ghost().beam("gold_old", p[4], q[4], 0.5, 0.4)
    # Its stern
    b = beam(0)
    k.ghost().prism("wood_dark", [(-b * 0.62, KEEL + 1.6), (b * 0.62, KEEL + 1.6), (b * 1.04, 0.5), (b, DECK), (b * 0.97, top(0)), (0, top(0) + 2.4), (-b * 0.97, top(0)), (-b, DECK), (-b * 1.04, 0.5)], "y", -0.6, 0)
    k.collide(-b, -0.8, KEEL, b, 0.2, top(0))
    g = k.ghost()
    for x in (-6, -2, 2, 6):
        g.box("gold_old", x - 1.5, -1.2, 7.2, x + 1.5, -0.5, 13)
        g.box("bulb" if x == 2 else "window_teal", x - 1.15, -1.25, 7.6, x + 1.15, -1.15, 12.6)
    g.box("gold_old", -b * 0.9, -1.3, 14, b * 0.9, -0.5, 15)
    g.to(0, -0.7).text("enamel_cream", "MERRY MIRAGE", 0, -0.1, 3.2, 1.9, font="PLAYBILL")
    for x in (-7, 7):
        g.beam("gold_old", (x, -0.4, top(0)), (x, -2, top(0) + 3), 0.3)
        g.lathe("bulb" if x < 0 else "bulb_off", x, -2, [(0, top(0) + 3), (0.8, top(0) + 3.4), (1.0, top(0) + 5.2), (0, top(0) + 6)], 8)
    for i, y in enumerate((34, 46, 62, 74)):  # Ports of the guns, all of wood
        for e in (-1, 1):
            if e > 0 and i == 1:
                continue
            x = e * beam(y) * 1.02
            g.box("enamel_red", x - 0.5, y - 1.3, 1.4, x + 0.5, y + 1.3, 4.2)
            g.rod("enamel_dark", (x - e * 1, y, 2.8), (x + e * 3.2, y, 2.9), 0.8, 0.6, 10)
    for y in range(4, 100, 8):  # Ribs inside
        for e in (-1, 1):
            if e > 0 and HOLE[0] < y < HOLE[1]:
                continue
            r = rib(y, e * 0.965, DECK)
            for a, c in zip(r[:5], r[1:5]):
                g.beam("beam_wood", a, c, 0.5, 0.6)
    rng = np.random.default_rng(3)
    for _ in range(12):  # Boards of the hole
        y = rng.uniform(*HOLE)
        z = rng.choice((-6.4, 0.4))
        x = beam(y) * (0.8 if z < 0 else 1.03)
        g.beam("wood_dark", (x, y, z), (x + rng.uniform(-1, 2), y + rng.uniform(-3, 3), z + (1 if z < 0 else -1) * rng.uniform(1, 2.6)), 0.25, 0.9)


def decks(k):
    ys = list(range(0, 101, 4)) + [LONG - 1]
    hx0, hy0, hx1, hy1 = HATCH
    for a, b in zip(ys, ys[1:]):
        p, q = beam(a) * 0.98, beam(b) * 0.98
        m = min(p, q)
        for z, mat, low in ((DECK, "floor_wood", 0), (HOLD, "wood_old", 0)):
            if z == HOLD and a > 88:
                continue
            u, v = (p, q) if z == DECK else (p * 0.95, q * 0.95)
            cut = z == DECK and hy0 <= a < hy1
            for e in (-1, 1):
                x0 = e * (hx1 if cut else 0)
                pts = [(x0, a), (e * u, a), (e * v, b), (x0, b)]
                if e < 0:
                    pts.reverse()
                k.ghost().prism(mat, pts, "z", z - 0.6, z)
                k.collide(min(x0, e * min(u, v)), a, z - 0.6, max(x0, e * min(u, v)), b, z)
    # Quarterdeck, with the cabin of the captain below, and forecastle
    for y0, y1, z in ((0, 26, QUARTER), (84, 100, DECK + 4.4)):
        ys = np.linspace(y0, y1, 6)
        for a, b in zip(ys, ys[1:]):
            p, q = beam(a) * 0.98, beam(b) * 0.98
            k.ghost().prism("floor_wood", [(-p, a), (p, a), (q, b), (-q, b)], "z", z - 0.6, z)
            k.collide(-min(p, q), a, z - 0.6, min(p, q), b, z)
    w = beam(26)
    k.wall("panel_wood", (-w, 26), (w, 26), DECK, QUARTER - 0.6, 0.5, [(w - 2.7, w + 2.7, DECK, DECK + 8)])
    parts.frame(k.to(0, 26, DECK), 5.4, 8, 0.6, "gold_old", t=0.35)
    k.put("DoorWood", -2.5, 26, DECK, 78, 0.94, tag="door")
    f = beam(84) * 0.99
    k.wall("panel_wood", (-f, 84), (f, 84), DECK, DECK + 3.8, 0.5)
    for e in (-1, 1):  # Steps to both
        parts.stairs(k.to(e * 9.2, 38.5, DECK, 180), 4, QUARTER - DECK, 12.2, "wood_old", "wood_dark", "open", rail_mat="wood_dark")
    parts.stairs(k.to(0, 78.2, DECK), 4, 4.4, 5.8, "wood_old", "wood_dark", "open", rail_mat="wood_dark")
    parts.rail(k, [(-7, 26), (7, 26)], QUARTER, 3.4, "wood_dark", 2, 4)
    for a, b in ((-f + 0.6, -2.3), (2.3, f - 0.6)):
        parts.rail(k, [(a, 84.2), (b, 84.2)], DECK + 4.4, 3.4, "wood_dark", 2, 4)
    # Down to the hold
    parts.stairs(k.to(0, hy1 - 1.5, HOLD, 180), 4.6, DECK - HOLD, hy1 - hy0 - 1.5, "wood_old", "wood_dark", "open", rail_mat="wood_dark")
    parts.rail(k, [(hx0, hy0 + 0.1), (hx0, hy1), (hx1, hy1), (hx1, hy0 + 0.1)], DECK, 3.4, "wood_dark", 2, 5)


def sail(k, y, z0, z1, w0, w1, belly, seed, mat="cloth_sand"):
    """A torn sail between two yards, that looks to the bow."""
    rng = np.random.default_rng(seed)
    n, m = 7, 5
    at = lambda i, j: ((-1 + 2 * i / n) * (w0 + (w1 - w0) * j / m), y + belly * math.sin(math.pi * j / m) * math.sin(math.pi * (0.15 + 0.7 * i / n)), z0 + (z1 - z0) * j / m)
    for i in range(n):
        for j in range(m):
            if rng.random() < (0.34 if j < 2 else 0.08):
                continue
            q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
            if j == 0 or rng.random() < 0.15:  # Its lower edge hangs in rags
                q[0], q[1] = tuple(np.array(q[0]) + (0, 0, rng.uniform(0, 3))), tuple(np.array(q[1]) + (0, 0, rng.uniform(0, 3)))
            shell.both(k, mat, q, [(0, 1, 2, 3)])


def masts(k):
    g = k.ghost()
    for i, (y, high, r, yards) in enumerate(((18, 58, 0.8, ((28, 13), (48, 9))), (50, 82, 1.1, ((24, 18), (48, 14), (70, 9))), (76, 68, 0.95, ((22, 15), (44, 12), (61, 8))))):
        base = QUARTER if i == 0 else KEEL
        broken = i == 2
        end = 52 if broken else high
        k.ghost().rod("wood_dark", (0, y, KEEL), (0, y, end), r, r * 0.55, 10)
        k.collide(-r * 0.8, y - r * 0.8, KEEL, r * 0.8, y + r * 0.8, end)
        for j, (z, w) in enumerate(yards):
            if broken and z > end:
                continue
            tilt = 1.6 if (i + j) % 3 == 1 else 0
            g.rod("wood_dark", (-w, y + r + 0.4, z - tilt), (w, y + r + 0.4, z + tilt), 0.45, 0.45, 8)
            if j and not (broken and j > 1):
                z0, w0 = yards[j - 1]
                sail(k, y + r + 0.6, z0 + 0.8, z - 0.5, w0 * 0.92, w * 0.9, 3.4, i * 10 + j, "cloth_sand" if (i + j) % 2 else "cloth_white")
        for e in (-1, 1):  # What holds it at the sides
            for q in (-2.5, 2.5):
                b = beam(y + q)
                g.rod("steel_dark", (e * b, y + q, top(y) - 0.4), (e * r, y, end * 0.72), 0.12, sides=4)
            for h in range(1, 7):
                b, t = beam(y), h / 9
                z = (top(y) - 0.4) * (1 - t) + end * 0.72 * t
                x = e * (b * (1 - t) + r * t)
                g.rod("steel_dark", (x, y - 2.5 * (1 - t), z), (x, y + 2.5 * (1 - t), z), 0.08, sides=4)
    # The top of the first mast that fell over the deck
    g.rod("wood_dark", (-1, 78, 52), (5.5, 88, 41), 0.5, 0.35, 8)
    g.rod("wood_dark", (-9, 60, DECK + 0.7), (6, 50, DECK + 1.1), 0.5, 0.4, 8)
    # Crow's nest, with its ladder
    z = 42
    k.to(0, 50, z).ghost().lathe("wood_dark", 0, 0, [(0, -1.6), (3.0, -1.4), (4.6, -0.6), (5, 3.2)], 12)
    k.to(0, 50, z).ghost().lathe("wood_old", 0, 0, [(4.7, 3.2), (4.3, 0), (0, 0)], 12)
    c = k.to(0, 50, z)
    c.collide(-3.2, -3.2, -0.8, 3.2, 3.2, 0)
    for i in range(8):
        if i != 6:
            c.to(0, 0, 0, i * 45).collide(4.4, -1.9, 0, 4.9, 1.9, 3.2)
    parts.ladder(k, 0, 50 - 1.5, DECK, z, 0, False, "wood_dark")
    shell.loot(c, "AmmoBox", 0, 2.6, 0, 90)
    for y, h, mat in ((18, 58, "cloth_pink"), (50, 82, "cloth_yellow")):
        for e in (0, 1):
            pts = [(0.1, h - 0.4), (8, h - 2), (0.1, h - 3.8)]
            g.to(0, y, 0, 90).prism(mat, pts if e else pts[::-1], "y", 0.06 * e, 0.06 * e + 0.05)
    g.rod("wood_dark", (0, 94, DECK + 4), (0, 126, DECK + 15), 0.8, 0.35, 9)  # Bowsprit
    N.tube(k.to(0, 113, DECK + 11.2), "amber", N.star(0, 0, 2.6), 0.22, True, True)
    g.rod("steel_dark", (0, 124, DECK + 14.3), (0, 76, 50), 0.12, sides=4)
    g.rod("steel_dark", (0, 50, 78), (0, 76, 51), 0.12, sides=4)
    g.rod("steel_dark", (0, 18, 56), (0, 50, 66), 0.12, sides=4)


def inside(k):
    c = k.to(0, 0, DECK + 0.02)
    c.put("ChiefDesk", 0, 7.5)
    c.put("Chair", 0, 4.4)
    c.to(-9.6, 13, 0, 90).put("HotelBed0", 0, -0.4)
    c.to(10.2, 14, 0, -90).put("Bookcase", 0, 0)
    c.to(11, 21, 0, -90).put("Chest", 0, 0)
    c.put("Globe", 0, 15, QUARTER - DECK - 0.7)
    shell.loot(c, "BunkChest", -9, 22, 0, 80)
    shell.loot(c, "WeaponCabinet", 7.4, 2.6, 0, 180)
    c.ghost().box("carpet_wine", -6, 2, 0, 6, 24, 0.06)
    c = k.to(0, 0, HOLD)
    for x, y, n, a in ((-7, 20, "Barrel", 0), (-9, 24, "Barrel", 0), (-6.4, 27, "Barrel", 0), (8, 18, "CratePile", 10), (7, 28, "Pallet", 30), (-8, 36, "CratePile", 80), (-8, 48, "Tyres", 0), (-7, 76, "CratePile", 20), (7, 78, "Barrel", 0), (-4, 84, "Barrel", 0)):
        c.put(n, x, y, 0, a)
    for x, y, n, a in ((7.6, 36, "WoodenCrate", 15), (-9, 58, "MilitaryCrate", 90), (0, 10, "ToolCart", 0), (8.6, 66, "AmmoBox", 80), (0, 22, "WoodenCrate", 60)):
        shell.loot(c, n, x, y, 0, a)
    c.put("CotField", -8.4, 66, 0, 4)
    for y in (30, 64):
        k.put("GlobeOff", 7, y, DECK - 0.6)
    c = k.to(0, 0, DECK)
    for x, y, n, a in ((-9.6, 62, "Barrel", 0), (9.4, 70, "Barrel", 0), (-9, 47, "CratePile", 12), (4, 34, "Trashbags", 0), (9, 58, "WireCoil", 90)):
        c.put(n, x, y, 0, a)
    shell.loot(c, "WoodenCrate", -8, 72, 0, 30)
    q = k.to(0, 14, QUARTER)  # The wheel
    q.box("wood_dark", -0.8, -7.0, 0, 0.8, -6.2, 3.2)
    w = q.to(0, -5.9, 3.6).ghost()
    for i in range(8):
        a = math.radians(i * 45 + 10)
        w.beam("panel_wood", (0, 0, 0), (2.9 * math.cos(a), 0, 2.9 * math.sin(a)), 0.25)
        b = math.radians(i * 45 + 55)
        w.beam("gold_old", (2.2 * math.cos(a), 0, 2.2 * math.sin(a)), (2.2 * math.cos(b), 0, 2.2 * math.sin(b)), 0.35)
    shell.loot(k.to(0, 0, QUARTER), "MilitaryCrate", 6, 18, 0, 10)
    shell.loot(k.to(0, 0, DECK + 4.4), "AmmoBox", -3, 90, 0, 40)


def build(k):
    hull(k)
    decks(k)
    masts(k)
    inside(k)
    for y in (16, 40, 64, 84):  # Blocks under it, that keep it upright
        for e in (-1, 1):
            b = beam(y) * 0.75
            k.ghost().prism("core", [(e * b - 1.2, KEEL - 0.4), (e * b + 1.2, KEEL - 0.4), (e * b + 0.8, KEEL + 3.4), (e * b - 0.8, KEEL + 3.4)], "y", y - 1.2, y + 1.2)
