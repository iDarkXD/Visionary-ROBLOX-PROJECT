"""Halo Neon Works: where the signs of the whole city were bent and mended, and its yard of old signs."""

import math

import numpy as np

import fit
import neon as N
import parts
import plan as P
import shell


def shop(k):
    """The workshop, that looks to Dune Street. 64 along it by 56."""
    s = shell.Shell(k, 64, 56, (0, 18), "brick_paint", 1.0, 91)
    show = s.room(1, "Mostrador de Halo", 0, 0, 34, 20, "paper_night", "terrazzo_cream", "ceil_dark", (0, 0))
    office = s.room(1, "Dibujo", 34, 0, 64, 20, "paper_cream", "lino", "ceil", (2, 1), "Downlight", clear=13)
    work = s.room(1, "Taller de tubos", 0, 20, 48, 56, "block", "epoxy_dark", None, (3, 2), "Globe")
    store = s.room(1, "Almacén de tubos", 48, 20, 64, 56, "block", "epoxy_dark", None, (1, 2), "Globe")
    s.door(1, "x", 0, 17, 8, 10, "DoorWhite", 78, True, trim="enamel_red")
    s.door(1, "x", 20, 10, 7, 10, "DoorGrey", 75)
    s.door(1, "y", 34, 13, 5.4, 9, "DoorWood", 70)
    s.door(1, "y", 48, 30, 6, 10, "DoorGrey", 80)
    s.door(1, "x", 56, 20, 14, 13, None, trim="steel_red")
    s.window(1, "x", 0, 6.4, 9, 8, 2.4, 1, 2, 1, "enamel_red")
    s.window(1, "x", 0, 27.6, 9, 8, 2.4, 2, 2, 1, "enamel_red")
    for x in (41, 56):
        s.window(1, "x", 0, x, 9, 6, 4, 3 if x < 50 else 1, 2, 1, "enamel_red")
    for y in (28, 44):
        s.window(1, "y", 0, y, 10, 6, 6, 1, 3, 2, "steel_dark")
    s.build("roof_tar", 3)
    k.ghost().to(20, 56.5, 0, 180).box("shutter_old", -7, -0.6, 9.4, 7, -0.2, 13)
    c = s.inside(show)
    for i in range(3):
        c.put("Counter", 21.5, 6 + i * 4.8, 0, -90)
    for i, (w, z, n, on) in enumerate((("N", 8, "rocket", 1), ("N", 8, "fish", 0), ("W", 6, "heart", 1), ("W", 6, "tree", 1), ("E", 9, "sun", 1))):
        N.sprite(s.side(show, w, (20, 28, 6, 14, 6)[i]), n, 0, z, 5, -0.2, on)
    N.letters(s.side(show, "N", 26).to(0, -0.2), "OPEN", 0, 14, 2.4, "red", "BAUHAUS", 0.7, 2)
    fit.loot(s, show, "E", 18, "FilingCabinet")
    fit.office(s, office, "N", 3)
    fit.put(s, office, "E", 10, "Workbench", off=1.8)
    fit.put(s, office, "S", 9, "Painting1", z=7)
    fit.loot(s, office, "S", 20, "WeaponCabinet")
    fit.loot(s, office, "W", 4, "Locker")
    c = s.inside(work)
    for i, (x, y) in enumerate(((13, 14), (30, 16))):  # The tables where the tubes were bent, with what was on them.
        t = c.to(x, y, 0, (4, -5)[i])
        t.box("ply", -6, -3, 3.2, 6, 3, 3.6)
        for u in (-5, 5):
            for v in (-2.4, 2.4):
                t.box("beam_wood", u - 0.3, v - 0.3, 0, u + 0.3, v + 0.3, 3.2)
        flat = t.tilt(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 3.9], [0, 0, 0, 1]], float))
        N.tube(flat, "cyan" if i else "pink", N.star(-2.6, 0, 2.3), 0.13, i == 1, True)
        N.tube(flat, "amber", N.arc(3, 0, 1.9, 20, 320, 14), 0.13, False)
        t.ghost().lathe("steel_grey", 0.4, 2, [(0, 3.6), (0.5, 3.6), (0.4, 3.9), (0.16, 4), (0.16, 4.8), (0, 4.8)], 10)
    fit.put(s, work, "W", 26, "Workbench", off=1.8)
    fit.put(s, work, "N", 40, "HeavyRack")
    fit.put(s, work, "S", 30, "DrillPress", off=1.5)
    fit.loot(s, work, "S", 40, "ToolCart")
    fit.loot(s, work, "N", 6, "WoodenCrate")
    fit.loot(s, work, "W", 14, "WallMedkit")
    for i, n in enumerate(("star", "cactus")):
        N.sprite(s.side(work, "E", 26 if i else 3.2), n, 0, 9, 5, -0.2, i)
    c = s.inside(store)
    for j in range(2):  # Glass tubes, in racks
        for i in range(3):
            c.box("beam_wood", 13.4, 14 + j * 11, 2 + i * 2.6, 15.3, 23 + j * 11, 2.2 + i * 2.6)
            for q in range(5):
                c.ghost().rod(("tube_off", "neon_cyan", "p_pink")[(q + i + j) % 3], (13.7 + q * 0.32, 14.2 + j * 11, 2.36 + i * 2.6), (13.7 + q * 0.32, 22.8 + j * 11, 2.36 + i * 2.6), 0.13, sides=5)
        for q in (14, 23):
            c.box("beam_wood", 15, q + j * 11 - 0.2, 0, 15.4, q + j * 11 + 0.2, 8.4)
    fit.put(s, store, "W", 26, "OxygenTanks")
    fit.loot(s, store, "N", 8, "MilitaryCrate")
    fit.loot(s, store, "W", 20, "Locker")
    f = k.to(32, -1.1, 13)
    f.ghost().box("enamel_dark", -30, -0.7, 0, 30, 0, 6)
    N.letters(f, "HALO NEON WORKS", 0, 1.4, 4.2, "pink", "BAUHAUS", 0.85, 7, y=-0.75)
    N.tube(f.to(0, -0.75), "amber", N.arc(0, 9, 4.6, 0, 360, 20, 0.36), 0.2)
    f.ghost().beam("steel_dark", (0, 0.4, 5), (0, 0.4, 10.4), 0.3)
    return s


def yard(k):
    """The graveyard of signs: some stand, some lean, some lie on the sand. 110 by 100."""
    g = k.ghost()

    def lean(x, y, z, yaw, back=0, side=0):
        a, b = math.radians(back), math.radians(side)
        m, n = np.eye(4), np.eye(4)
        m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
        n[0, 0], n[0, 2], n[2, 0], n[2, 2] = math.cos(b), math.sin(b), -math.sin(b), math.cos(b)
        return k.to(x, y, z, yaw).tilt(n).tilt(m)

    # Big letters, on their feet: L O S T, that welcomed who came
    for i, (c, m, x, y, a, b) in enumerate((("L", "enamel_red", 14, 20, 10, 0), ("O", "enamel_yellow", 26, 23, -8, -14), ("S", "enamel_teal", 39, 20, 4, 0), ("T", "enamel_pink", 52, 24, -16, 9))):
        f = lean(x, y, 0, a, 0, b)
        f.text(m, c, 0, 0.9, 0, 15, font="COOPER", deep=1.8)
        w = N.advance(c, "COOPER") * 7.5 - 0.5
        N.box(f, "steel_dark", c, -w, 0.9, 0, 15, "COOPER", 1.79, 0.1)
        f.to(0, 1.1, 0, 180).text(m, c.translate({}), 0, 0, 0, 15, font="COOPER", deep=0) if c in "OT" else None
        N.bulbs(f.to(0, -1), [(-3, 1.5), (3, 1.5)], 1.4, 0.3, i)
        k.collide(x - 4, y - 1.2, 0, x + 4, y + 1.2, 11)
    # An arrow of bulbs, thrown over the sand
    f = lean(30, 52, 1.6, 30, -58)
    N.panel(f, "enamel_red", [(-13, 0), (4, 0), (4, 6), (-13, 6)])
    N.panel(f, "enamel_red", [(4, -4), (13, 3), (4, 10)])
    N.bulbs(f.to(0, -0.15), [(-12, 3), (11, 3)], 1.7, 0.34, 3)
    # A guitar, a cup of soda, a shoe of dance, a duck, a genie's lamp: what there was on the roofs.
    f = lean(80, 26, 0, -20, -8)
    for r, z in ((5.2, 5.4), (3.9, 12.2)):
        f.ghost().rod("enamel_yellow", (0, 0, z), (0, 1.2, z), r, sides=20)
        N.tube(f.to(0, -0.15), "amber", N.arc(0, z, r - 0.3, 0, 360, 20), 0.15, z < 8)
    f.ghost().box("wood_dark", -0.9, -0.3, 8, 0.9, 1, 28)
    f.ghost().box("wood_dark", -1.6, -0.3, 28, 1.6, 1, 32)
    f.ghost().rod("p_black", (0, -0.1, 10), (0, 0, 10), 1.5, sides=14)
    k.collide(76, 24.6, 0, 84, 28, 16)
    f = lean(94, 48, 0, 30, 6)
    f.ghost().lathe("p_white", 0, 0, [(0, 0), (3, 0), (4.4, 12), (4.6, 12), (4.6, 12.8), (0, 13.4)], 18)
    f.ghost().lathe("p_red", 0, 0, [(3.36, 3), (4.0, 8.4)], 18)
    f.ghost().rod("p_red", (0.6, 0, 13), (2.6, 0, 20), 0.35, sides=8)
    k.collide(90, 44, 0, 98, 52, 13)
    f = lean(62, 58, -0.6, 200)  # The duck
    f.ghost().ball("enamel_yellow", 0, 0, 4, 5, 16, 10, squash=0.72)
    f.ghost().ball("enamel_yellow", 0, -3.4, 9.4, 2.9, 14, 9)
    f.ghost().lathe("p_red", 0, -6.4, [(0, 8.6), (1.3, 8.8), (1.3, 9.2), (0, 9.6)], 10)
    for e in (-1, 1):
        f.ghost().ball("p_black", e * 1.5, -5.6, 10.4, 0.42, 8, 5)
    k.collide(58, 54, 0, 66, 63, 8)
    f = lean(16, 82, 0, 160)
    N.panel(f, "enamel_violet", N.arc(0, 7.5, 7.5, 0, 360, 20), 0, 1.2)
    N.tube(f.to(0, -0.15), "violet", N.arc(0, 7.5, 6.8, 0, 360, 22), 0.18, True)
    N.tube(f.to(0, -0.2), "amber", N.star(0, 7.5, 5.4), 0.2, True, True)
    k.collide(8, 81, 0, 24, 83, 14)
    f = lean(48, 84, 0, 176, 4)
    N.marquee(f.to(0, 0, 7), 24, 9, "GRAND REOPENING\nVERY SOON", "enamel_cream", seed=4)
    for x in (-10, 10):
        f.ghost().box("steel_dark", x - 0.5, 0, 0, x + 0.5, 1, 7)
    k.collide(35, 83, 0, 61, 85, 16)
    f = lean(84, 78, 0.4, 210, -70, 5)
    N.blade(f, 22, 6, "HOTEL", "enamel_teal", "red", "BAUHAUS", 8, 0.4)
    f = lean(70, 40, 0.3, 75, -84)
    N.panel(f, "enamel_blue", N.star(0, 5, 7)[0:1] + [(6, 2), (6, 9), (-6, 9), (-6, 2)])
    N.sprite(f, "car", 0, 2, 7, -0.15, False)
    k.put("Container0", 92, 93, 0, 3)
    shell.loot(k, "WoodenCrate", 40, 34, 0, 25)
    shell.loot(k, "MilitaryCrate", 74, 92, 0, -10)
    shell.loot(k, "AmmoBox", 60, 72, 0, 40)
    k.put("Forklift", 98, 66, 0, 40)
    for x, y in ((6, 50), (52, 42), (100, 12), (28, 68), (76, 62)):
        k.put("DryBush", x, y, 0, x * 7)
        k.put("Agave", x + 5, y + 4, 0, y)
    shell.dune(k, 4, 60, 34, 78, 3, (0, 1), 5)
    shell.dune(k, 66, 8, 104, 22, 2.6, (0.6, 0.8), 6)


def build(k):
    x, y, w, d = P.LOTS["signs"]
    k = k.of("Halo Neon Works")
    s = shop(k.to(x + w - 1.2, y + 24, P.KERB, 90))
    f = k.to(x, y).of("Halo Neon Works patio")
    parts.plate(f, "sand_red", 0, 0, 128, d, -0.4, 0.02)
    parts.plate(f, "asphalt", 128, 0, w, 24, -0.4, 0.02)
    parts.plate(f, "asphalt", 128, 88, w, d, -0.4, 0.02)
    yard(f.to(6, 2))
    # A fence of sheets with an open gate to the lane.
    for a, b in (((0, 0), (50, 0)), ((68, 0), (126, 0)), ((0, d), (0, 0)), ((w - 40, d), (0, d))):
        length = math.dist(a, b)
        n = round(length / 6)
        for i in range(n):
            if (i * 7 + int(length)) % 11 == 0:
                continue
            p, q = [tuple(a[j] + (b[j] - a[j]) * t / n for j in (0, 1)) for t in (i, i + 1)]
            f.wall(("shutter_old", "scrap", "shutter")[(i * 5 + int(length)) % 3], p, q, 0, 7 + (i * 3 % 4) * 0.4, 0.3)
    f.put("Pickup0", 150, 12, 0, 80)
    f.put("Dumpster", 146, 97, 0, 0)
    return (s,)
