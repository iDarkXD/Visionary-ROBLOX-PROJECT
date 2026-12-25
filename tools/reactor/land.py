"""The ground of the plant: yards, roads with their paint, the burnt land around reactor 2 and the zone of the boss."""

import math

import numpy as np

import base
import canal
import kit
import parts
import plan
import shapes

R = plan.ROAD / 2
TOP = 0.12  # The roads are over the ash, for them to be seen.
SLAB = 0.08
X0, Y0, X1, Y1 = plan.FENCE
EVERYTHING = (X0 - plan.MARGIN, Y0 - plan.MARGIN, X1 + plan.MARGIN, Y1 + plan.MARGIN)


def rects_of_roads():
    out = []
    for road in plan.ROADS:
        for (ax, ay), (bx, by) in zip(road, road[1:]):
            out.append((min(ax, bx) - R, min(ay, by) - R, max(ax, bx) + R, max(ay, by) + R))
    return out


ROADS = rects_of_roads()
YARDS = {
    "asphalt_old": [plan.rect("parking"), plan.rect("visitors"), (400, -240, 500, -213), (150, -252, 190, -213)],
    "yard": [
        (303, -187, 752, 226), (40, 14, 277, 246), (-60, 210, 20, 290), (-10, -50, 277, 14), (-100, -187, 277, -50),
        (-440, -176, -220, 240), (-625, -30, -495, 250), (430, 380, 730, 720), (365, 226, 630, 350),
    ],
    "gravel": [(436, 386, 724, 614)],
}
LAWNS = [(315, -172, 440, -20), (610, -40, 740, 10), (506, -20, 590, 26), (315, 0, 336, 26)]  # Dry grass inside the yards.


def inside_buildings():
    return [plan.rect(k) for k in plan.BUILDINGS if k in ("main", "reactor1", "reactor2")]


def tiles(k, mat, rects, z, most=240):
    for x0, y0, x1, y1 in rects:
        n, m = max(1, math.ceil((x1 - x0) / most)), max(1, math.ceil((y1 - y0) / most))
        for i in range(n):
            for j in range(m):
                k.box(mat, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m, -2, x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * (j + 1) / m, z)


def ground(k):
    k = k.of("Terreno")
    taken = inside_buildings() + [canal.HOLE]
    tiles(k, "asphalt", base.grounds.cover(ROADS, taken), TOP)
    taken = taken + ROADS
    tiles(k, "asphalt_old", base.grounds.cover(YARDS["asphalt_old"], taken), SLAB)
    taken = taken + YARDS["asphalt_old"]
    tiles(k, "gravel", base.grounds.cover(YARDS["gravel"], taken), SLAB)
    taken = taken + YARDS["gravel"]
    tiles(k, "land", base.grounds.cover(LAWNS, taken), 0.02)
    taken = taken + LAWNS
    tiles(k, "yard", base.grounds.cover(YARDS["yard"], taken), SLAB)
    taken = taken + YARDS["yard"]
    burnt = [(X0, -290, -110, Y1)]
    tiles(k, "land_grey", base.grounds.cover(burnt, taken), 0)
    tiles(k, "land", base.grounds.cover([EVERYTHING], taken + burnt), 0)
    # Curbs, on both sides of the roads of the clean part.
    wide = [(a - 1.4, b - 1.4, c + 1.4, d + 1.4) for a, b, c, d in ROADS]
    ways = [(-900, -190, -100, 800), (318, -560, 362, -400), (590, -190, 770, 420), *YARDS["asphalt_old"], (450, -190, 490, 60)]
    for a, b, c, d in base.grounds.cover(wide, ROADS + ways):
        k.box("coping", a, b, -0.1, c, d, 0.45)


def scars(k):
    """What the fire and the ash did to the land. Patches with uneven edges, one over the other."""
    k = k.of("Terreno quemado")
    bx, by = plan.BLAST
    rng = np.random.default_rng(3)
    shapes.disc(k, "ashes", bx, by, 355, 0.02, 1, 0.3, 96)
    shapes.disc(k, "land_burnt", bx, by, 262, 0.035, 2, 0.32, 90)
    shapes.disc(k, "ashes_dark", bx, by, 168, 0.05, 3, 0.36, 80)
    for i in range(34):  # Loose ones, farther each time.
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(280, 560)
        x, y = bx + math.cos(a) * r, by + math.sin(a) * r
        if X0 + 30 < x < 60 and Y0 + 30 < y < Y1 - 30:
            shapes.disc(k, ("ashes", "land_burnt", "land_grey")[i % 3], x, y, rng.uniform(14, 44), 0.022 + 0.0004 * i, 40 + i, 0.4, 26)
    n = 0
    for (ax, ay), (cx, cy), many in (((-106, -290), (-106, 720), 30), ((-640, -292), (-110, -292), 22), ((-830, -292), (-650, -292), 8)):
        for i in range(many):  # The edge between the good land and the dead one is not a line.
            t = (i + rng.uniform(0.1, 0.9)) / many
            x, y = ax + (cx - ax) * t + rng.uniform(-6, 16), ay + (cy - ay) * t + rng.uniform(-16, 6)
            n += 1
            shapes.disc(k, "land_grey", x, y, rng.uniform(20, 44), 0.004 + 0.0002 * n, 300 + n, 0.42, 28)
    for i in range(46):  # And bare earth all over the grass.
        x, y = rng.uniform(X0 - 60, X1 + 60), rng.uniform(Y0 - 60, Y1 + 60)
        if (x > -80 or y < -310) and not (-246 < x < -58 and y < -330):
            shapes.disc(k, "land_grey", x, y, rng.uniform(8, 30), 0.0165 + 0.0001 * i, 400 + i, 0.45, 24)
    # Over roads and yards: dust that let see what is under it, in rays from the reactor.
    for i in range(26):
        a = 2 * math.pi * i / 26 + rng.uniform(-0.1, 0.1)
        r = rng.uniform(95, 330)
        x, y = bx + math.cos(a) * r, by + math.sin(a) * r
        shapes.soot(k, x, y, rng.uniform(26, 62), 0.14 + 0.035 * (i % 3), "grime" if r > 190 else "soot", 90 + i)
    shapes.soot(k, bx, by - 110, 70, 0.3, "soot", 200, 0.7)


def paint(k):
    k = k.of("Marcas viales").to(0, 0, TOP)
    dash = lambda a, b: parts.dashed(k, "paint_yellow", a, b, 0.6, 7, 7)

    def edges(a, b):
        d = np.array(b, float) - np.array(a, float)
        d /= np.hypot(*d)
        n = np.array([-d[1], d[0]]) * (R - 1.4)
        for s in (-1, 1):
            parts.line(k, "paint_white", np.array(a) + n * s, np.array(b) + n * s, 0.5)

    for a, b in (((340, -530), (340, -430)), ((340, -396), (340, -220)), ((290, -180), (290, 715)), ((270, -200), (-76, -200)), ((320, -200), (310, -200)), ((362, -200), (448, -200)), ((492, -200), (745, -200)), ((765, -180), (765, 715)), ((310, 735), (745, 735)), ((270, 735), (-795, 735)), ((-815, 715), (-815, -180)), ((-104, -200), (-310, -200)), ((-350, -200), (-795, -200)), ((470, -180), (470, 14))):
        dash(a, b)
        edges(a, b)
    for x, y, vertical in ((340, -222, True), (290, -178, True), (470, -178, True), (268, -200, False), (448, -200, False), (492, -200, False)):
        for i in range(6):  # Where people cross.
            u = -10.4 + i * 3.9
            if vertical:
                k.ghost().box("paint_white", x + u, y - 3, 0.02, x + u + 2, y + 3, 0.05)
            else:
                k.ghost().box("paint_white", x - 3, y + u, 0.02, x + 3, y + u + 2, 0.05)
    for x, y, yaw, words in ((333.5, -300, 180, "EXIT"), (346.5, -404, 0, "STOP")):
        k.text("paint_white", words, x, y, 0.035, 4.6, yaw, flat=True)
    p = k.of("Marcas viales").to(0, 0, SLAB - TOP)
    for key, n, rows in (("parking", 20, 4), ("visitors", 6, 2)):
        a, b, c, e = plan.rect(key)
        for j in range(rows):
            y = b + (j + 0.5) * (e - b) / rows
            for i in range(n + 1):
                x = a + 4 + i * (c - a - 8) / n
                parts.line(p, "paint_white", (x, y - 11), (x, y + 11), 0.4)


COVER = {  # From the middle of the zone of the boss: x, y, turn; and of the walls, how long and how high. The burnt truck is in plan.CONVOY_FIRST.
    "walls": ((-34, 30, 28, 13, 6.2), (40, 34, -24, 14, 5.8), (-60, -6, 82, 12, 6.4), (-42, -52, -38, 13, 5.6)),
    "barriers": ((-30, -24, 60), (27, -62, 8), (62, 6, 100)),
}


def arena(k):
    """In front of the broken wall of reactor 2: wide and clear, with cover only around it."""
    x, y, w, d = plan.BUILDINGS["arena"][2:6]
    k = k.of("Zona del jefe")
    c = k.to(x, y)
    c.mark("BossSpawn", 0, 0, 0.2, 0, radius=70)
    rng = np.random.default_rng(17)
    for i in range(12):  # Slabs and barriers around, with four ways in.
        a = math.radians(i * 30 + 15)
        if math.degrees(a) in (75, 105) or i in (8, 9):
            continue
        u, v = math.cos(a) * 92, math.sin(a) * 78
        if i % 2:
            shapes.slab_piece(c, rng, "smooth_burnt", u, v, 0, rng.uniform(13, 19), rng.uniform(9, 13), 2.2, rng.uniform(14, 34))
        else:
            for j in (-1, 1):
                c.put("Barrier", u + j * -math.sin(a) * 6 + rng.uniform(-1, 1), v + j * math.cos(a) * 6, SLAB, math.degrees(a) + 90 + rng.uniform(-14, 14))
    # What one hides behind: pieces that fell in front of the wall, with 18 studs or more between them for who is big. None is in the
    # middle, nor between the way in, at the south, and the core, that has to be seen from there.
    seeds = np.random.default_rng(1703)
    for u, v, yaw, long, high in COVER["walls"]:
        c_ = c.to(u, v, 0, yaw)
        n = shapes.Noise(int(abs(u * 3 + v)), (5, 0.8), (2, 0.4))
        top = lambda s, n=n, h=high, l=long: h + n(s) - 1.6 * max(0, s / l - 0.72) / 0.28
        shapes.broken_wall(c_, "smooth_burnt", (-long / 2, 0), (long / 2, 0), -0.4, top, 1.8, rebar=0.5)
        for i in range(9):  # What came off it, at its foot.
            shapes.chunk(c_, seeds, ("rubble", "rubble_dark")[i % 2], seeds.uniform(-long / 2 - 1, long / 2 + 1), seeds.choice((-1, 1)) * seeds.uniform(1.4, 3.4), SLAB, seeds.uniform(0.6, 1.8))
        c.mark("Cover", u, v, SLAB, yaw, width=long)
    for u, v, yaw in COVER["barriers"]:
        c.put("Barrier", u, v, SLAB, yaw)
        c.put("Barrier", *(np.array([u, v]) + 10.4 * np.array([math.cos(math.radians(yaw + 24)), math.sin(math.radians(yaw + 24))])), SLAB, yaw + 38)
        c.mark("Cover", u, v, SLAB, yaw, width=18)
    for i in range(20):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(20, 74)
        shapes.chunk(c, rng, "rubble", math.cos(a) * r, math.sin(a) * r, SLAB, rng.uniform(0.5, 1.4))


def lamps(k):
    k = k.of("Alumbrado")
    for y in (-498, -368, -290, -222):
        k.put("StreetLamp", 340 - R - 3.4, y, 0, 90)
    for y in (-100, 0, 70, 215, 330, 440, 560, 670):
        k.put("StreetLamp", 290 + R + 3.6, y, 0, -90)
    for u in (560, 670, 215, 120, 20, -60):
        k.put("StreetLamp", u, -200 - R - 3.6, 0, 180)
    for y in (-90, 60, 200, 340, 470, 610):
        k.put("StreetLamp", 765 - R - 3.6, y, 0, 90)
    for u in (650, 520, 400, 180, 40, -80):
        k.put("StreetLamp", u, 735 - R - 3.6, 0, 0)
    for u, v, a in ((55, 30, 135), (262, 28, -135), (315, 34, 100), (740, 215, -45), (-470, -60, 80), (-190, -60, -80)):
        k.put("FloodMast", u, v, SLAB, a)


def build(k):
    ground(k)
    scars(k)
    paint(k)
    arena(k)
    lamps(k)
