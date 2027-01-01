"""Splash Canyon: the water park, without water. Its frame: 360 by 157, north up; its gate looks to Mirage Street, in the east."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell
import turret as T
from reef import chute

LOT = P.LOTS["waterpark"]
WAVES, SPLASH = [(x0 - LOT[0], y0 - LOT[1], x1 - LOT[0], y1 - LOT[1]) for x0, y0, x1, y1 in P.SUNK["waterpark"]]
DEEP = 8.0
ROCK = (48, 78)
TOWER = (196, 128)
CASTLE = (272, 40)
TOP = 27.0  # Of the rock


def library(store):
    if "Floater0" in store.props:
        return
    for i, mat in enumerate(("p_yellow", "p_pink", "p_blue")):
        p = kit.prop(store, f"Floater{i}").ghost()
        out = [(2.0 + 0.72 * math.cos(a), 0.72 + 0.72 * math.sin(a)) for a in np.linspace(-math.pi, math.pi, 9)]
        p.lathe(mat, 0, 0, out, 16)
    p = kit.prop(store, "GuardChair")
    for x in (-1.7, 1.7):
        for y in (-1.7, 1.7):
            p.ghost().beam("steel_white", (x * 1.4, y * 1.4, 0), (x, y, 8), 0.35)
    p.collide(-2, -2, 0, 2, 2, 8)
    g = p.ghost()
    g.box("enamel_red", -2, -2, 7.8, 2, 2, 8.3)
    g.box("enamel_red", -2, 1.6, 8.3, 2, 2, 12)
    for h in (2, 4, 6):
        g.box("steel_white", -2.1, -2.3, h, 2.1, -2.0, h + 0.3)
    g.hexa("cloth_yellow", [(-3.4, -3.4, 14), (3.4, -3.4, 14), (3.4, 3.4, 14), (-3.4, 3.4, 14)], [(-0.2, -0.2, 16), (0.2, -0.2, 16), (0.2, 0.2, 16), (-0.2, 0.2, 16)])
    g.rod("steel_white", (0, 1.8, 8), (0, 1.8, 14.2), 0.16, sides=6)


def waves(k):
    """The pool of the waves: a beach of tile that goes down from the east to the wall of the machines."""
    k = k.of("Splash Canyon olas")
    x0, y0, x1, y1 = WAVES
    half, run, long = (y1 - y0) / 2, 84, x1 - x0
    f = k.to(x1, (y0 + y1) / 2, 0, 90)  # y goes to the west
    for a, b in ((0, 0.5), (0.5, 1)):
        shell.slope(f, "tile_teal" if a == 0 else "tile_pool", -half, half, run * a, -DEEP * a, run * b, -DEEP * b)
    f.box("tile_pool", -half, run, -DEEP - 1, half, long, -DEEP)
    for i in range(1, 8):
        b = i / 8
        f.ghost().box("tile_blue", -half, run * b - 0.5, -DEEP * b - 0.3, half, run * b + 0.5, -DEEP * b + 0.07)
    for p, q in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        k.wall("tile_white", p, q, -DEEP - 1, 0.25, 1.4)
        k.ghost().wall("tile_blue", p, q, 0.25, 0.5, 2.2)
    for i in range(6):  # Where the waves came from
        y = y0 + 8 + i * 12.8
        k.ghost().box("pit_dark", x0 + 0.6, y - 4, -DEEP + 0.6, x0 + 0.85, y + 4, -2)
        for j in range(5):
            k.ghost().box("steel_grey", x0 + 0.7, y - 3.8 + j * 1.9 - 0.15, -DEEP + 0.6, x0 + 1.05, y - 3.8 + j * 1.9 + 0.15, -2)
    shapes.disc(k.ghost(), "scum", x0 + 19, y0 + 30, 15, -DEEP + 0.07, 5, 0.3, 30, 1.3)
    shapes.disc(k.ghost(), "scum_dark", x0 + 21, y0 + 30, 9, -DEEP + 0.12, 6, 0.3, 24, 1.3)
    shell.dune(k, x0 + 3, y1 - 26, x0 + 34, y1 - 1, 5, (0, 1), 5, z=-DEEP)
    rng = np.random.default_rng(8)
    for i in range(9):
        k.put(f"Floater{i % 3}", x0 + rng.uniform(5, 32), y0 + rng.uniform(6, 50), -DEEP + 0.05, rng.uniform(0, 360))
    for x, y, n, a in ((x0 + 30, y0 + 10, "WoodenCrate", 20), (x0 + 12, y0 + 52, "MilitaryCrate", 70)):
        shell.loot(k, n, x, y, -DEEP, a)
    for a, b in (((x0 + 3, y0 - 1.6), (x1 - 34, y0 - 1.6)), ((x0 + 3, y1 + 1.6), (TOWER[0] - 5, y1 + 1.6)), ((TOWER[0] + 9, y1 + 1.6), (x1 - 12, y1 + 1.6))):
        parts.rail(k, [a, b], 0, 3.2, "steel_white", 2, 8)
    for y, yaw in ((y0 - 6, 180), (y1 + 6.4, 0)):
        k.put("GuardChair", x0 + 42, y, 0, yaw)
    for i in range(16):
        y = y0 + 4 + i * 4.8
        if i in (4, 5, 11):
            continue
        k.put("PoolChair", x1 + 5.6, y, 0, 90 + rng.uniform(-14, 14))
        if i % 3 == 1:
            k.put(f"Parasol{i % 9 // 3}", x1 + 11.6, y + 1)


def machines(k):
    """Behind the waves: the pumps. Its roof is a terrace, and carries the name."""
    x0, y0, _, y1 = WAVES
    w, d = 15.4, y1 - y0
    k = k.to(x0 - w - 0.9, y0, P.KERB).of("Splash Canyon bombas")
    s = shell.Shell(k, w, d, (0, 15), "stucco_teal", 0.9, 620)
    r = s.room(1, "Sala de bombas", 0, 0, w, 56, "metro_wall", "epoxy_dark", "ceil_dark", (1, 4), "Downlight")
    c = s.room(1, "Cuarto de cloro", 0, 56, w, d, "tile_white", "tile_floor", "ceil", (1, 2), "Downlight", skirt=None)
    s.door(1, "x", 0, 7.7, 7, 10, "DoorGrey", 70)
    s.door(1, "x", 56, 5, 6, 9.4, "DoorGrey", 65)
    s.door(1, "x", d, 7.7, 6, 9.4, "DoorGrey", 70)
    s.build("roof_tar", 3)
    f = s.inside(r)
    for i in range(4):
        y = (13.5, 29.5, 38, 46.5)[i]
        f.put("Generator" if i == 0 else "TankColumn", 9.6, y, 0, 90 if i == 0 else 0)
    for z, m in ((11.4, "p_blue"), (12.6, "p_green")):
        f.ghost().rod(m, (13.6, 1, z), (13.6, 54, z), 0.45, sides=8)
        for i in range(4):
            f.ghost().rod(m, (13.6, 6 + i * 13, z), (13.6, 6 + i * 13, 5), 0.32, sides=8)
    fit.loot(s, r, "W", 20, "Locker")
    fit.loot(s, r, "W", 36, "ToolCart")
    fit.put(s, c, "E", 12, "GearShelf")
    fit.loot(s, c, "W", 14, "WeaponCabinet")
    for a, b in ((11, 5), (11, 8), (4, 19)):
        f = s.inside(c)
        f.put("Barrel", a, b)
    parts.ladder(k, -1.1, 30, 0, 15, -90, False, "steel_white")
    shell.loot(k.to(0, 0, 15), "MilitaryCrate", 6, 60, 0, 30)
    shell.loot(k.to(0, 0, 15), "AmmoBox", 8, 14, 0, 70)
    f = k.to(w - 1.5, d / 2, 18, 90)
    g = f.ghost()
    top = [(-35 + i * 2.5, 9 + 2.6 * math.sin(i * 0.9)) for i in range(29)]
    for (a, za), (b, zb) in zip(top, top[1:]):  # A wave of sheet
        g.prism("enamel_blue", [(a, -3), (b, -3), (b, zb), (a, za)], "y", 0, 1)
        g.prism("p_white", [(a, za), (b, zb), (b, zb + 1), (a, za + 1)], "y", -0.3, 1.1)
    f.collide(-35, 0, -3, 35, 1, 9)
    N.letters(f, "SPLASH CANYON", 0, 0.4, 5.4, "cyan", "COOPER", 0.7, 12, y=-0.2)
    for x in (-30, -10, 10, 30):
        g.beam("steel_dark", (x, 1.2, 6), (x, 7, -3), 0.5)


def river(k):
    """A slow river around the rock: a round channel with low walls, broken here and there."""
    k = k.of("Splash Canyon río").to(*ROCK)
    shapes.ring(k.ghost(), "tile_pool", 0, 0, 31, 43, -0.3, 0.1, 48)
    for r0, r1, gaps in ((30, 31.2, ((-12, 12), (70, 82), (168, 192), (250, 262))), (42.8, 44, ((-10, 10), (100, 112), (172, 188), (300, 314)))):
        for (_, a), (b, _) in zip(gaps, gaps[1:] + ((gaps[0][0] + 360, 0),)):
            shapes.ring(k, "tile_white", 0, 0, r0, r1, 0, 2.4, 48, a, b - a, True)
            shapes.ring(k.ghost(), "tile_blue", 0, 0, r0 - 0.3, r1 + 0.3, 2.4, 2.8, 48, a, b - a)
    rng = np.random.default_rng(21)
    for i in range(11):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(34, 40)
        k.put(f"Floater{i % 3}", r * math.cos(a), r * math.sin(a), 0.12, rng.uniform(0, 360))
    shell.dune(k, -44, -14, -32, 14, 2.6, (-1, 0), 9)
    for a in (40, 130, 215, 330):
        t = math.radians(a)
        shapes.disc(k.ghost(), "scum", 37 * math.cos(t), 37 * math.sin(t), 4.6, 0.13, a, 0.3, 20)
    shell.loot(k, "WoodenCrate", 37 * math.cos(2.4), 37 * math.sin(2.4), 0.1, 50)


def rock(k):
    """The canyon: a hill of false rock with a cave, and a ladder up to where its water came out."""
    k = k.of("Splash Canyon roca").to(*ROCK)
    n, levels = 28, (-0.5, 5, 10, 16, 22, TOP)
    size = (27.6, 25.6, 24.4, 18.4, 17.0, 11.5)
    rng = np.random.default_rng(17)
    step = 2 * math.pi / n
    lobe = shapes.Noise(18, (6, 1.0), (2.3, 0.6), around=n)
    r = np.array([[q + (2.6 * lobe(i + j * 0.8) + rng.uniform(-1.2, 1.2)) * (0.4 if j == 5 else 1) for i in range(n)] for j, q in enumerate(size)])
    doors = {n - 1, 0, 1, 13, 14, 15}
    at = lambda rad, i, z: (rad * math.cos((i - 0.5) * step), rad * math.sin((i - 0.5) * step), z)
    hollow, roof = 14.0, 13.0
    for j in range(5):
        for i in range(n):
            if i in doors and j < 2:
                continue
            u = (i + 1) % n
            z0, z1 = levels[j], levels[j + 1]
            a, b, c, d = at(r[j, i], i, z0), at(r[j, u], i + 1, z0), at(r[j + 1, u], i + 1, z1), at(r[j + 1, i], i, z1)
            mid = tuple(np.mean([a, b, c, d], 0) * (1 + rng.uniform(-0.03, 0.05), 1 + rng.uniform(-0.03, 0.05), 1))
            k.ghost().mesh(("rock_warm", "rock_rust", "rock_warm", "rock_rust", "rock_warm")[j], [a, b, c, d, mid], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
            low = min(r[j, i], r[j, u], r[j + 1, i], r[j + 1, u])
            f = k.to(0, 0, 0, i * 360 / n)
            inner = hollow if j < 2 else 8
            for p, q in ((inner, (inner + low) / 2), ((inner + low) / 2, low)) if j < 2 else ((inner, low),):
                h = q * math.tan(step / 2)
                f.collide(p, -h, z0, q, h, z1)
    for i in range(n):  # Inside
        if i not in doors:
            shell.both(k, "rock_rust", [at(hollow, i, -0.5), at(hollow, i + 1, -0.5), at(hollow, i + 1, 10), at(hollow, i, 10)], [(0, 1, 2, 3)])
        shell.both(k, "rock_rust", [at(hollow, i, 10), at(hollow, i + 1, 10), at(7, i + 1, roof), at(7, i, roof)], [(0, 1, 2, 3)])
        if i in doors:  # The roof of the ways in
            shell.both(k, "rock_rust", [at(hollow, i, 10), at(hollow, i + 1, 10), at(r[2, (i + 1) % n], i + 1, 10), at(r[2, i % n], i, 10)], [(0, 1, 2, 3)])
    for i in (n - 1, 2, 13, 16):
        a, b, c = r[0, i % n], r[1, i % n], r[2, i % n]
        shell.both(k, "rock_rust", [at(hollow, i, -0.5), at(a, i, -0.5), at(b, i, 5), at(c, i, 10), at(hollow, i, 10)], [(0, 1, 2, 3, 4)])
    k.to(0, 0).ghost().lathe("sand", 0, 0, [(r[0].max(), -0.4), (30, 0.03), (0, 0.03)], n)
    # The shaft, and the top
    hole = (-2.6, 0.4, 2.6, 6.4)
    for a, b, c, d in ((-9, -9, hole[0], 11), (hole[2], -9, 9, 11), (hole[0], -9, hole[2], hole[1]), (hole[0], hole[3], hole[2], 11)):
        k.collide(a, b, roof, c, d, TOP)
        k.ghost().box("limestone_dark", a, b, roof - 0.4, c, d, roof)
    for p, q in (((hole[0], hole[1]), (hole[2], hole[1])), ((hole[2], hole[1]), (hole[2], hole[3])), ((hole[2], hole[3]), (hole[0], hole[3])), ((hole[0], hole[3]), (hole[0], hole[1]))):
        k.ghost().wall("limestone_dark", p, q, roof - 0.4, TOP, 0.3)
    f = k.to(0, 0, TOP)
    ring = [at(r[5, i], i, 0) for i in range(n)]
    square = [(hole[2], hole[1], 0), (hole[2], hole[3], 0), (hole[0], hole[3], 0), (hole[0], hole[1], 0)]
    which = lambda p: min(range(4), key=lambda q: math.dist((p[0] * 0.5, p[1] * 0.5 + 3), square[q][:2]))
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        u, v = which(a), which(b)
        shell.both(f, "limestone_old", [a, b, square[v], square[u]], [(0, 1, 2, 3)] if u != v else [(0, 1, 2)])
    parts.ladder(k, 0, 6, 0, TOP, 0, False, "steel_white")
    shapes.round_rail(k, 0, 0, 9.6, TOP, 3.2, 6, mat="wood_dark")
    f.ghost().lathe("tile_pool", 0, 0, [(0, 0.06), (3.0, 0.06)][::-1], 14)
    shell.loot(f, "MilitaryCrate", -5.6, -3, 0, 30)
    shell.loot(k, "WeaponCabinet", -4, -10.6, 0, 180)
    shell.loot(k, "WoodenCrate", 6, 8, 0, 40)
    k.put("CotField", 7, -7, 0, 50)
    k.put("FieldTable", -8, 6, 0, 60)
    for x in (-5, 5):
        k.put("Downlight", x, -4, roof - 0.45)
    for a in (60, 100, 150, 245, 290, 330):  # Loose rocks and plants at its foot
        t = math.radians(a)
        shapes.chunk(k, rng, "limestone_old", 28.4 * math.cos(t), 28.4 * math.sin(t), 0, 4, solid=False)
        k.put("Agave" if a % 20 else "DryBush", 26.8 * math.cos(t + 0.16) * 1.06, 26.8 * math.sin(t + 0.16) * 1.06, 0, a)


def slides(k):
    """The tower: five landings and four slides."""
    k = k.of("Splash Canyon toboganes")
    t = k.to(*TOWER)
    floors = (9, 18, 27, 36, 45)
    for x in (-7.6, 7.6):
        for y in (-7.6, 7.6):
            t.box("steel_white", x - 0.55, y - 0.55, 0, x + 0.55, y + 0.55, 52.6)
    for a, b in zip((0, *floors), floors):
        for x in (-7.6, 7.6):
            t.ghost().beam("steel_white", (x, -7.6, a + 0.4), (x, 7.6, b - 1), 0.28)
    for z in floors:
        parts.plate(t, "enamel_blue", -8.2, -8.2, 8.2, 8.2, z - 0.6, z, [(-7.2, -3.2, -2.7, 4.9)])
        parts.rail(t, [(-7.9, -7.9), (-7.9, 7.9)], z, mat="steel_white")
        parts.rail(t, [(-7.9, -7.9), (7.9 if z != 27 else -2.3, -7.9)], z, mat="steel_white")
        parts.rail(t, [(-7.9, 7.9), (1.4 if z == 45 else 7.9, 7.9)], z, mat="steel_white")
        for a, b in (((-7.9, -2.6), (2.6, 7.9)) if z == 45 else ((-7.9, 7.9),)):
            parts.rail(t, [(7.9, a), (7.9, b)], z, mat="steel_white")
    for z in (0, *floors[:-1]):  # One over the other: two that cross leave no room for the head
        parts.stairs(t.to(-4.9, -6.6, z), 4.4, 9, 11.4, "deck", "steel_white", "open", rail_mat="steel_white")
        parts.rail(t, [(-7.3, -3.4), (-2.5, -3.4), (-2.5, 0.6)] if z == 36 else [(-2.5, -3.4), (-2.5, 0.6)], z + 9, mat="steel_white")
    for i in range(8):
        a, b = math.radians(i * 45 + 22.5), math.radians(i * 45 + 67.5)
        if i != 3:
            shell.both(t, "enamel_yellow" if i % 2 else "enamel_red", [(0, 0, 60), (12.6 * math.cos(a), 12.6 * math.sin(a), 52.6), (12.6 * math.cos(b), 12.6 * math.sin(b), 52.6)], [(0, 1, 2)])
    N.tube(t.to(0, 0, 60), "amber", N.star(0, 3, 3), 0.25, True, True)
    # One that turns, and ends at its own pool
    pts = [(7.8, 0, 45.1), (12, 0.6, 44.4)]
    for i in range(27):
        a = math.radians(150 - i * 30)
        pts.append((25 + 11 * math.cos(a), -2 + 11 * math.sin(a), 43.4 - i * 1.02))
    pts += [(38, -19, 15.4), (46, -24, 12), (54, -28, 7.6), (62, -31, 3.0), (69, -34, -2.6), (74, -36, -5.6)]
    chute(t, pts, 2.3, "p_yellow", gap=(20,))
    # A fall, with its long way to stop
    fall = [(4.4, 7.8, 45.1), (4.2, 12, 44.5), (0.6, 16.4, 43.6), (-5, 18, 42.2), (-12, 18.2, 38), (-20, 18.2, 30), (-29, 18.2, 20), (-38, 18.2, 11), (-47, 18.2, 5), (-57, 18.2, 2), (-68, 18.2, 0.9), (-80, 18.2, 0.5), (-94, 18.2, 0.5)]
    chute(t, fall, 2.3, "p_blue")
    # Two that race into the pool of the waves
    for x, m, gap in ((0.2, "p_pink", ()), (5.4, "p_green", (3,))):
        chute(t, [(x, -7.8, 27.1), (x, -12, 26.6), (x, -19, 20), (x, -25, 18), (x, -33, 11), (x, -39, 9), (x, -47, 2.4), (x, -54, -3.0)], 2.3, m, gap=gap)
    for i in range(4):
        k.put(f"Floater{i % 3}", TOWER[0] - 14 - i * 0.4, TOWER[1] - 8 + i * 0.3, i * 1.42, i * 40)
    shell.loot(t, "AmmoBox", 3, 3, 45, 30)
    shell.loot(t, "WoodenCrate", 3.4, -4, 18, 10)
    k.put("MenuBoard", TOWER[0] - 4, TOWER[1] - 15, 0, 20)


def splash(k):
    """Where the slide that turns ends."""
    k = k.of("Splash Canyon poza")
    x0, y0, x1, y1 = SPLASH
    low = -6.5
    k.box("tile_pool", x0 - 0.6, y0 - 0.6, low - 1, x1 + 0.6, y1 + 0.6, low)
    for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        k.wall("tile_white", p, q, low - 1, 0.25, 1.3)
        k.ghost().wall("tile_blue", p, q, 0.25, 0.5, 2.0)
    parts.stairs(k.to(x1 - 15, y0 + 3.6, low, -90), 5, 6.5, 14, "tile_white", "tile_blue", rail_mat="steel_white")
    shapes.disc(k.ghost(), "scum", x0 + 14, y1 - 11, 7, low + 0.07, 3, 0.3, 24, 1.3)
    for i, (x, y) in enumerate(((8, 24), (30, 22), (22, 9))):
        k.put(f"Floater{i}", x0 + x, y0 + y, low + 0.05, i * 50)
    shell.loot(k, "MilitaryCrate", x1 - 8, y1 - 7, low, 25)
    for p, q in (((x0 + 2, y1 + 1.6), (x1 - 2, y1 + 1.6)), ((x0 + 2, y0 - 1.6), (x1 - 6, y0 - 1.6))):
        parts.rail(k, [p, q], 0, 3.2, "steel_white", 2, 8)


def castle(k):
    """For the small ones: two towers, a bridge, a bucket that poured and mushrooms that rained."""
    k = k.of("Splash Canyon castillo").to(*CASTLE)
    shapes.disc(k.ghost(), "tile_teal", 0, 0, 31, 0.05, 0, 0, 40)
    shapes.ring(k.ghost(), "tile_blue", 0, 0, 30, 31.5, 0, 0.14, 40)
    for i, (x, skin, door, hatch, cap) in enumerate(((-13, "stucco_pink", 0, 5, "enamel_violet"), (13, "stucco_yellow", 6, 0, "enamel_red"))):
        t = k.to(x, -8)
        T.turret(t, 6.4, (9,), 17, skin, "plaster_worn", ((9, 0, 4.4, 8), (door, 9, 3.3, 7.4), (3, 9, 3.3, 7.4)), ((7 if door == 0 else 10, 9, 1.8, 2.6, 3),), hatch=hatch, floor="p_blue", trim="p_white")
        T.cone(t, 7.4, 17, 11, cap, 360 if i else 270, 30)
        chute(t, [(0, 5.9, 9.1), (0, 9, 8.6), (0, 14, 6), (0, 19, 3.2), (0, 23, 1.2), (0, 27, 0.5)], 1.7, ("p_yellow", "p_blue")[i], posts=False)
        t.ghost().rod("steel_white", (0, 14, 0), (0, 14, 6), 0.35, sides=8)
    k.box("floor_wood", -7.2, -10.2, 8.4, 7.2, -5.8, 9.0)
    for y in (-10, -6):
        parts.rail(k, [(-6.9, y), (6.9, y)], 9, 3.2, "p_yellow", 2, 4.6)
    for x in (-6, 6):  # The bucket, over the bridge
        k.ghost().rod("steel_white", (x, -14, 0), (x, -14, 24), 0.45, sides=8)
        k.collide(x - 0.4, -14.4, 0, x + 0.4, -13.6, 24)
    k.ghost().rod("steel_white", (-6, -14, 23), (6, -14, 23), 0.3, sides=8)
    m = np.eye(4)
    c, s = math.cos(0.5), math.sin(0.5)
    m[1:3, 1:3], m[:3, 3] = [[c, -s], [s, c]], (0, -14, 23)
    b = k.ghost().tilt(m)
    b.lathe("p_red", 0, 0, [(2.2, -4.4), (3.5, 1.6)], 14)
    b.lathe("p_yellow", 0, 0, [(3.3, 1.5), (2.1, -4.0), (0, -4.0)], 14)
    b.lathe("p_red", 0, 0, [(0, -4.4), (2.2, -4.4)], 14)
    for x, y, h, cap in ((-22, 10, 9, "p_red"), (21, 12, 11, "p_green"), (2, 20, 8, "p_pink")):
        g = k.ghost()
        g.rod("p_white", (x, y, 0), (x, y, h), 0.8, 0.6, 10)
        k.collide(x - 0.7, y - 0.7, 0, x + 0.7, y + 0.7, h)
        g.lathe(cap, x, y, [(0.6, h - 0.8), (4.4, h - 0.6), (4, h + 1), (2.2, h + 2.2), (0, h + 2.6)], 16)
    shell.loot(k, "BunkChest", 12, -5.4, 9, 90)
    shell.loot(k, "WoodenCrate", -2, 8, 0.05, 25)
    k.put("Floater1", 8, 2, 0.06)
    k.put("DryBush", -8, 18, 0.06, 30)


def grill(k):
    """Something to eat."""
    w, d = 58, 30
    k = k.to(238, 121, P.KERB).of("Canyon Grill")
    s = shell.Shell(k, w, d, (0, 14), "stucco_yellow", 1.0, 640)
    hall = s.room(1, "Canyon Grill", 0, 0, 38, d, "paper_teal", "tile_teal", "ceil", (2, 1), "Globe", skirt="tile_blue")
    cook = s.room(1, "Cocina del parque", 38, 0, w, d, "tile_white", "tile_floor", "ceil", (1, 2), "Downlight", skirt=None)
    for c in (8, 28):
        s.door(1, "x", 0, c, 8, 10, None, trim="p_pink")
    s.door(1, "y", 38, 8, 5.4, 9, "DoorWhite", 70)
    s.door(1, "x", 0, 50, 5.4, 9, "DoorGrey", 60)
    s.window(1, "x", 0, 18, 9, 7, 3, 1, 3, 1, "p_pink")
    s.window(1, "y", 0, 15, 14, 7, 3, 2, 4, 1, "p_pink")
    s.build("roof_tar", 2.6)
    c = s.inside(hall)
    for i in range(3):
        c.put("Counter", 12 + i * 5, 23)
    c.put("SodaFountain", 13, 22.6, 3.85)
    for a, b in ((8, 12), (20, 13), (30, 11), (6, 20)):
        c.put("RoundTable", a, b)
        for q in (20, 140, 260):
            c.to(a, b, 0, q + a).put("DinerChair", 0, 2.9)
    fit.put(s, hall, "N", 32, "DrinkFridge")
    fit.loot(s, hall, "N", 4, "VendingMachine")
    for a, n in ((5, "Range"), (13.5, "KitchenSink")):
        fit.put(s, cook, "N", a, n)
    fit.put(s, cook, "E", 12, "Fridge")
    s.inside(cook).put("SteelCounter", 10, 14)
    fit.loot(s, cook, "W", 20, "WoodenCrate")
    fit.rubble(s, hall, 31, 12, "ceil")
    k.ghost().box("enamel_cream", 4, -1.8, 11, 34, -1, 16)
    N.letters(k, "CANYON GRILL", 19, 11.8, 3, "pink", "COOPER", 0.8, 5, y=-2)
    for i in range(3):
        k.put("PicnicTable", 8 + i * 13, -7.5, -P.KERB, i * 14)
    shell.loot(k.to(0, 0, 14), "AmmoBox", 30, 14, 0, 10)
    parts.ladder(k, -1.1, 25, 0, 14, -90, False, "steel_white")


def gate(k):
    """Changing rooms at one side, a shop at the other, and the turnstiles between them."""
    a = k.to(312, 12, P.KERB).of("Splash Canyon vestidores")
    s = shell.Shell(a, 40, 64, (0, 13), lambda n, side: "stucco_teal", 1.0, 650)
    hall = s.room(1, "Alquiler de flotadores", 0, 44, 40, 64, "tile_teal", "tile_white", "ceil", (2, 1), "Downlight", skirt="tile_blue")
    for i, (y, name, wall, seed) in enumerate(((22, "Vestidor norte", "tile_white", 1), (0, "Vestidor sur", "tile_teal", 2))):
        r = s.room(1, name, 0, y, 40, y + 22, wall, "tile_floor", "ceil", (2, 1), "Downlight", skirt=None)
        fit.restroom(s, r, "S", 2, 4, at=34)
        fit.put(s, r, "E", 10, "LockerBankOpen0" if i else "LockerBank")
        fit.put(s, r, "W", 14, "Shower")
        fit.loot(s, r, "N", 8, "Locker")
        s.inside(r).put("ChangingBench", 27, 12)
    s.door(1, "x", 44, 20, 6, 9, None, trim="tile_blue")
    s.door(1, "x", 22, 20, 6, 9, None, trim="tile_blue")
    for c, x in ((54, 40), (54, 0)):
        s.door(1, "y", x, c, 7, 10, "DoorWhite", 70, True)
    for y in (11, 33):
        s.window(1, "y", 40, y, 9, 3, 7.5, 1 if y < 20 else 2, 3, 1, "p_white")
    s.build("roof_tar", 2.6)
    c = s.inside(hall)
    for i in range(3):
        c.put("Counter", 13 + i * 5, 14.6)
    for i in range(6):
        c.put(f"Floater{i % 3}", 31, 16, i * 1.42, i * 30)
    c.put("Floater0", 25, 6, 0)
    fit.loot(s, hall, "S", 34, "VendingMachine")
    b = k.to(312, 112, P.KERB).of("Splash Canyon tienda")
    s = shell.Shell(b, 40, 36, (0, 13), "stucco_yellow", 1.0, 651)
    shop = s.room(1, "Tienda de recuerdos", 16, 0, 40, 36, "paper_pink", "tile_teal", "ceil", (1, 2), "Downlight")
    off = s.room(1, "Oficina", 0, 17, 16, 36, "paper_cream", "lino", "ceil", (1, 1), "Downlight")
    aid = s.room(1, "Primeros auxilios", 0, 0, 16, 17, "tile_white", "tile_floor", "ceil", (1, 1), "Downlight", skirt=None)
    s.door(1, "y", 40, 10, 7, 10, "GlassDoorSlim", 70, True, trim="p_pink")
    s.door(1, "x", 0, 26, 7, 10, "DoorWhite", 70, True)
    s.door(1, "y", 16, 26, 5.4, 9, "DoorWhite", 70)
    s.door(1, "y", 0, 9, 5.4, 9, "DoorWhite", 70)
    s.door(1, "x", 17, 11, 5.4, 9, "DoorWhite", 60)
    s.window(1, "y", 40, 24, 12, 7, 2.6, 1, 3, 1, "p_pink")
    s.window(1, "y", 0, 26, 7, 5, 3.6, 2, 2, 1, "p_white")
    s.build("roof_tar", 2.6)
    for i, x in enumerate((6, 17)):
        fit.put(s, shop, "N", x, f"ShopShelf{i}")
    c = s.inside(shop)
    c.put("TeeTable", 15, 20, 0, 10)
    c.put("HatStand", 6, 18)
    c.put("PostcardRack", 20, 6)
    c.put("Counter", 4, 10, 0, 90)
    fit.loot(s, shop, "W", 29, "BunkChest")
    fit.office(s, off, "N", 4)
    fit.loot(s, off, "W", 4, "FilingCabinet")
    c = s.inside(aid)
    c.put("Stretcher", 11.5, 6.4)
    fit.loot(s, aid, "S", 6, "WallMedkit")
    g = k.of("Splash Canyon entrada")
    for y in (80.5, 107.5):
        g.box("stucco_pink", 334, y - 2.6, 0, 340, y + 2.6, 27)
        g.ghost().box("tower_white", 333.4, y - 3.2, 27, 340.6, y + 3.2, 28)
        g.ghost().lathe("p_blue", 337, y, [(2.6, 28), (3.2, 30), (2, 33), (0, 35.4)], 14)  # A drop
    g.box("enamel_blue", 336, 83.1, 16, 338, 104.9, 26)
    for yaw, e in ((90, 1), (-90, -1)):
        f = g.to(337 + e, 94, 0, yaw)
        N.letters(f, "SPLASH", 0, 21.2, 3.6, "cyan", "COOPER", 0.8, 3, y=-0.1)
        N.letters(f, "CANYON", 0, 17, 3.4, "amber", "COOPER", 0.8, 4, y=-0.1)
        N.bulbs(f, N.rect(21, 9.2, 0, 16.4), 1.8, 0.28, 4, 0.5, -0.05)
    for y in (88, 100):
        g.put("TicketBooth", 343, y, 0, 90)
    for y in (85.6, 91, 96.4, 102):
        g.put("Turnstile", 328, y, 0, 90)
    for y0, y1 in ((77, 84), (103.6, 111.8)):
        parts.rail(g, [(328, y0), (328, y1)], 0, 3.4, "steel_white", 2, 4)


def fence(k):
    k = k.of("Splash Canyon muro")
    for p, q, holes in (((351, 1), (1, 1), [(170, 178, 0, 10)]), ((1, 1), (1, 156), []), ((1, 156), (351, 156), [(296, 304, 0, 10)]), ((351, 1), (351, 11.4), []), ((351, 148.6), (351, 156), [])):
        k.wall("stucco_teal", p, q, -0.6, 9, 1, holes)
        k.ghost().wall("p_white", p, q, 9, 9.6, 1.6, [(a, b, 9, 12) for a, b, _, _ in holes])
        n = int(math.dist(p, q) / 24)
        for i in range(n):  # Waves of paint
            c = k.to(p[0], p[1], 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))).to(12 + i * 24, 0)
            if not any(a - 12 < 12 + i * 24 < b + 12 for a, b, _, _ in holes):
                for e in (-0.56, 0.56):
                    c.ghost().box("enamel_blue", -9, min(e, e * 0.9), 2, 9, max(e, e * 0.9), 3.4)


def build(k):
    library(k.store)
    k = k.of("Splash Canyon").to(LOT[0], LOT[1])
    parts.plate(k, "terrazzo_cream", 0, 0, LOT[2], LOT[3], -0.6, 0.0, [WAVES, SPLASH])
    waves(k)
    machines(k)
    river(k)
    rock(k)
    slides(k)
    splash(k)
    castle(k)
    grill(k)
    gate(k)
    fence(k)
    rng = np.random.default_rng(33)
    for i, (x, y) in enumerate(((120, 8), (150, 8), (205, 8), (236, 10), (306, 8), (246, 76), (306, 76), (226, 104), (112, 104), (112, 130), (150, 118), (306, 118), (8, 20), (12, 140), (88, 12), (92, 142), (356, 30), (356, 60), (356, 130))):
        k.put(f"PalmTree{i % 4}", x, y, 0, i * 47)
        k.ghost().box("sand", x - 2.4, y - 2.4, 0, x + 2.4, y + 2.4, 0.1)
    for i in range(10):
        x = 124 + i * 9.6
        if i not in (3, 6):
            k.put("PoolChair", x, 10.6, 0, rng.uniform(-15, 15))
        if i % 3 == 0:
            k.put(f"Parasol{i // 3 % 3}", x + 4.6, 6.6)
    for x, y, n, yaw in ((230, 112, "Bin", 0), (310, 84, "Bin", 0), (254, 6, "PlazaBench", 180), (290, 6, "PlazaBench", 180), (310, 104, "PlazaBench", 90), (20, 8, "Trashbags", 0), (350, 84, "PlazaBench", 90), (118, 137, "Barrier", 90)):
        k.put(n, x, y, 0, yaw)
    for x, y, n, yaw in ((100, 110, "WoodenCrate", 30), (20, 150, "MilitaryCrate", 10), (300, 14, "AmmoBox", 50), (224, 150, "WoodenCrate", 0)):
        shell.loot(k, n, x, y, 0, yaw)
    for x, y, yaw in ((240, 60, 90), (108, 8, 0), (306, 66, 0), (224, 90, 0), (98, 120, 0), (10, 110, 90)):
        k.put("StreetLamp", x, y, 0, yaw)
    shell.dune(k, 2, 2, 40, 22, 4, (0, -1), 81)
    shell.dune(k, 2, 132, 50, 155, 4.5, (0, 1), 82)
    shell.dune(k, 260, 146, 292, 155, 3, (0, 1), 83)
