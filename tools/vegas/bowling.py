"""Rolling Thunder: ten lanes, with its shoes, its snack bar, its tables of billiards and the machines behind the pins."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell

W, D, H = 114, 150, 21


def build(k):
    x, y, w, d = P.LOTS["bowling"]
    k = k.of("Rolling Thunder").to(x + w - 2, y + d, P.KERB, 180)
    s = shell.Shell(k, W, D, (0, H), "brick_old", 1.1, 61)
    hall = s.room(1, "Bolera", 0, 0, 84, 138, "paper_violet", "carpet_star", "ceil_dark", (0, 0), skirt="p_violet")
    snack = s.room(1, "Cafetería", 84, 0, W, 40, "paper_cream", "terrazzo_pink", "ceil", (2, 2), "Globe", clear=16, dado="p_teal")
    pool = s.room(1, "Billares", 84, 40, W, 88, "paper_teal", "carpet_teal", "ceil", (0, 0), clear=16)
    wc = s.room(1, "Baños", 84, 88, W, 106, "tile_white", "tile_teal", "ceil", (2, 1), "Downlight", clear=13, skirt=None)
    office = s.room(1, "Oficina", 84, 106, W, 126, "paper_cream", "lino", "ceil", (1, 1), "Downlight", clear=13)
    way = s.room(1, "Taller", 84, 126, W, D, "block", "epoxy_dark", None, (2, 1), "Globe")
    back = s.room(1, "Máquinas de bolos", 0, 138, 84, D, "block", "epoxy_dark", None, (4, 1), "Globe")
    for c in (36, 48):
        s.door(1, "x", 0, c, 9, 11, "DoorWhite", 80 if c == 36 else 35, True, trim="chrome")
    s.door(1, "y", 84, 18, 14, 11, None, trim="chrome")
    s.door(1, "y", 84, 50, 10, 11, None, trim="chrome")
    s.door(1, "x", 40, 99, 8, 10, None, trim="chrome")
    s.door(1, "x", 88, 92, 5.6, 9.2, "DoorWhite", 70)
    s.door(1, "x", 106, 108, 5.4, 9.2, "DoorGrey", 75)
    s.door(1, "x", 126, 92, 5.4, 9.2, "DoorGrey", 75)
    s.door(1, "y", 84, 144, 6, 9.2, None, trim="steel_red")
    s.door(1, "y", W, 140, 6, 9.2, "DoorGrey", 60)
    for c in (10, 22, 62, 74):
        s.window(1, "x", 0, c, 9, 9, 3, (1, 2, 3, 1)[c % 4], 2, 2, "chrome")
    for c in (92, 106):
        s.window(1, "x", 0, c, 11, 9, 3, 1 + c % 2, 3, 1, "chrome")
    s.build("roof_tar", 3)
    c = s.inside(hall)
    # Lanes: 9 of 8.2, from y = 58 to the pins at y = 126.
    n, w_ = 9, 8.2
    x0 = (84 - n * w_) / 2
    c.box("floor_lane", x0 - 0.4, 44, 0, 84 - x0 + 0.4, 58, 0.5)
    c.ghost().box("p_violet", x0 - 0.4, 43.8, 0, 84 - x0 + 0.4, 44, 0.52)
    rng = np.random.default_rng(4)
    for i in range(n):
        a = x0 + i * w_
        m = a + w_ / 2
        c.box("floor_lane", m - 2.1, 58, 0, m + 2.1, 128, 0.5)
        for e in (-1, 1):
            c.ghost().box("p_black", m + e * 2.1, 58, 0, m + e * 3.0, 128, 0.12)
        c.ghost().box("panel_wood", a, 58, 0, a + 1.1, 126, 0.8)
        c.ghost().box("panel_wood", a + w_ - 1.1, 58, 0, a + w_, 126, 0.8)
        if i % 2 == 0:
            N.tube(c.to(0, 0, 0.9), ("violet", "cyan", "pink")[i % 3], [(a, 59, 0), (a, 125, 0)], 0.12, i not in (4,))
        for j in range(5):  # Arrows
            q = m - 1.4 + j * 0.7
            y_ = 72 + 1.2 * (2 - abs(j - 2))
            c.ghost().mesh("p_red", [(q - 0.18, y_, 0.53), (q + 0.18, y_, 0.53), (q, y_ + 1.2, 0.53)], [(0, 1, 2)])
        if i != 6:
            c.put("Pins", m, 122.6, 0.5)
        if rng.random() < 0.4:
            c.ghost().ball(("p_red", "p_blue", "p_teal")[i % 3], m + rng.uniform(-1.4, 1.4), rng.uniform(64, 116), 0.98, 0.48, 10, 7)
        if i % 2 == 0:
            c.put("BallReturn", a, 57.6, 0.5)
            f = c.to(a, 47, 15)
            f.ghost().rod("steel_dark", (-2, 0, 0), (-2, 0, 4.6), 0.07, sides=4)
            f.ghost().rod("steel_dark", (2, 0, 0), (2, 0, 4.6), 0.07, sides=4)
            f.put("WallScreen", 0, 0, -3)
    # The wall over the pins, with its storm.
    c.box("p_violet", 0.5, 121, 6.2, 83.5, 121.8, H - 1.4)
    g = c.ghost()
    for i, (a, e) in enumerate(((14, 1), (42, -1), (70, 1))):
        bolt = [(a, 18.6), (a + e * 3, 18.6), (a + e * 1.2, 13.6), (a + e * 4, 13.6), (a - e * 2.5, 6.8), (a - e * 0.4, 11.6), (a - e * 2.6, 11.6)]
        N.tube(c.to(0, 120.7), "amber", bolt, 0.2, i != 1, True)
    N.letters(c.to(28, 120.8), "THUNDER", 0, 10.4, 4.4, "cyan", "BAUHAUS", 0.8, 5)
    N.letters(c.to(57, 120.8), "ALLEY", 0, 10.4, 4.4, "cyan", "BAUHAUS", 0.8, 6)
    for i in range(6):
        c.to(7 + i * 14, 88 + (i % 2) * 14, H - 1.5).put("DownlightOff" if i % 3 else "Downlight", 0, 0)
    # Seats, tables, the desk of the shoes
    for i in range(5):
        q = 8 + i * 15.2
        c.put("PlasticSeats", q, 36.6, 0, 0)
        c.put("PlasticSeats", q, 41, 0, 180) if i % 2 else c.put("ScoreDesk", q, 41.6)
    for i in range(4):
        c.put("Desk", 8 + i * 5, 18, 0, 180)
    c.put("TillDesk", 13, 18, 4.25)
    c.put("ShoeRack", 13, 12, 0, 180)
    fit.machines(s, hall, "S", 55, 83, 5, 0.5, ("Arcade", "Arcade", "Racer"))
    fit.machines(s, hall, "E", 27, 42, 6, 0.5, ("Pinball",))
    fit.loot(s, hall, "W", 26, "Locker")
    fit.loot(s, hall, "W", 29, "Locker")
    fit.loot(s, hall, "S", 3, "VendingMachine")
    c.put("AirHockey", 62, 21, 0, 10)
    fit.rubble(s, hall, 5, 22, "ceil_dark", box=(4, 4, 80, 118))
    # Snack bar
    b = s.inside(snack)
    for i in range(4):
        b.put("Counter", 7 + i * 5, 32)
        b.put("BarStool", 7 + i * 5, 27.6)
    b.put("SodaFountain", 7, 31.8, 3.75)
    b.put("CakeStand", 21, 31, 3.75)
    fit.put(s, snack, "E", 7, "Booth")
    fit.put(s, snack, "E", 15, "Booth")
    b.put("RoundTable", 9, 10)
    for j in range(3):
        b.to(9, 10, 0, 40 + j * 120).put("DinerChair", 0, 2.8)
    fit.loot(s, snack, "E", 24, "VendingMachine")
    # Billiards
    b = s.inside(pool)
    for i, (px, py, a) in enumerate(((9, 14, 90), (21, 30, 84))):
        t = b.to(px, py, 0, a)
        t.box("panel_wood", -5, -2.8, 1.6, 5, 2.8, 3.2)
        t.ghost().box("cloth_green", -4.6, -2.4, 3.2, 4.6, 2.4, 3.24)
        for u, v, r, q in ((-5, -2.8, 5, -2.4), (-5, 2.4, 5, 2.8), (-5, -2.4, -4.6, 2.4), (4.6, -2.4, 5, 2.4)):
            t.ghost().box("panel_wood", u, v, 3.2, r, q, 3.55)
        for u in (-4, 4):
            for v in (-2, 2):
                t.box("panel_wood", u - 0.4, v - 0.4, 0, u + 0.4, v + 0.4, 1.6)
        for j in range(7):
            t.ghost().ball(("p_red", "p_yellow", "p_blue", "p_white", "p_green", "p_violet", "p_black")[j], rng.uniform(-4, 4), rng.uniform(-2, 2), 3.42, 0.17, 7, 5)
        t.ghost().rod("wood_light", (-3, 1.4, 3.4), (3.4, -0.6, 3.45), 0.07, 0.04, 5)
        b.put("Globe" if i else "GlobeOff", px, py, 15.75)
    fit.put(s, pool, "E", 10, "Couch")
    fit.put(s, pool, "E", 41, "Jukebox")
    fit.loot(s, pool, "W", 40, "WoodenCrate")
    fit.put(s, pool, "N", 22, "Painting1", z=8)
    fit.restroom(s, wc, "N", 9, 4)
    fit.loot(s, wc, "E", 7, "WallMedkit")
    fit.office(s, office, "N", 8)
    fit.loot(s, office, "W", 9, "WeaponCabinet")
    b = s.inside(way)
    fit.put(s, way, "N", 9, "Workbench", off=1.8)
    fit.put(s, way, "S", 21, "HeavyRack")
    fit.loot(s, way, "N", 20, "ToolCart")
    fit.loot(s, way, "N", 26, "MilitaryCrate")
    b = s.inside(back)
    for i in range(n):  # The machines that set the pins
        m = x0 + i * w_ + w_ / 2
        c.box("steel_grey", m - 3.2, 128, 0, m + 3.2, 134, 7.4)
        g.box("p_black", m - 2.9, 127.9, 0.5, m + 2.9, 128.05, 5.6)
        g.rod("rubber", (m - 3.3, 131, 5), (m - 3.5, 131, 5), 1.6, sides=14)
        g.box("steel_dark", m - 2.6, 129, 7.4, m + 2.6, 133, 8.6)
    fit.loot(s, back, "N", 10, "ToolCart")
    fit.loot(s, back, "N", 44, "WoodenCrate")
    front(k)
    yard(k)
    return (s,)


def front(k):
    g = k.ghost()
    # A canopy with waves of light and a ball that breaks ten pins, over the roof.
    k.box("enamel_violet", 24, -13, 13, 60, -1.1, 15.2)
    for i in range(3):
        N.tube(k.to(0, -13.2 - 0.02 * i), ("cyan", "pink", "amber")[i], [(24, 13.5 + i * 0.6), (60, 13.5 + i * 0.6)], 0.16, i != 2)
    for x in (26, 58):
        k.box("chrome_old", x - 0.4, -12.4, -0.6, x + 0.4, -11.6, 13)
    f = k.to(42, -1.4, H + 2)
    f.ghost().box("enamel_violet", -40, 0, 0, 40, 0.7, 15)
    N.letters(f, "ROLLING", -2, 8.2, 6, "cyan", "MAGNETO", 0.8, 3, y=-0.05)
    N.letters(f, "THUNDER", 6, 1.6, 6, "amber", "MAGNETO", 0.75, 4, y=-0.05)
    N.bulbs(f.to(0, -0.1), N.rect(78, 13.6, 0, 0.7), 2, 0.3, 5)
    for q in (-34, -12, 12, 34):
        f.ghost().beam("steel_dark", (q, 0.8, 12), (q, 9, -2), 0.4)
    b = f.to(-30, -1, 9)
    b.ghost().ball("enamel_red", 0, 0, 0, 6.4, 20, 12)
    for a, z in ((-1.2, 2), (1.2, 2.4), (0.2, 0.2)):
        b.ghost().rod("p_black", (a, -6.0, z), (a, -5.6, z), 0.55, sides=10)
    rng = np.random.default_rng(3)
    for i, (x, z, t) in enumerate(((24, 18, 10), (29, 14, 40), (33, 21, -30), (36, 10, 65))):
        q = f.to(x, -1, z)
        a = math.radians(t)
        m = np.eye(4)
        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        q.tilt(m).ghost().lathe("p_white", 0, 0, [(0, -5), (0.7, -5), (1.35, -2.4), (0.55, 1.6), (0.85, 3), (0, 4)], 12)
        q.tilt(m).ghost().rod("p_red", (0, 0, 1.2), (0, 0, 1.7), 0.72, sides=12)
        q.ghost().beam("steel_dark", (0, 0.6, 0), (0, 1.2, -z + 12 if z > 14 else -2), 0.3)
    for i in range(4):
        N.tube(f.to(0, -1), "pink", [(-52 - i, 6 + i * 2.6), (-39 - i, 6 + i * 2.6)], 0.18, i != 2, False, 1)
        f.ghost().beam("steel_dark", (-52 - i, 0, 6 + i * 2.6), (-38, 0, 6 + i * 2.6), 0.15)


def yard(k):
    """Behind: where the lorries unloaded."""
    y0 = D + 1.2
    parts.plate(k, "asphalt", 0, y0, W, 206, -0.6, 0)
    k.put("Dumpster", 12, 158, 0, 180)
    k.put("Dumpster", 22, 158.4, 0, 174)
    k.put("Trashbags", 30, 156)
    k.put("Container1", 90, 172, 0, 8)
    k.put("Pickup0", 60, 180, 0, 70)
    k.put("Tyres", 40, 160)
    shell.loot(k, "WoodenCrate", 100, 160, 0, 20)
    for i in range(6):
        parts.line(k, "paint_old", (14 + i * 12, 186), (14 + i * 12, 204), 0.5, 0.02)
    k.put("Car1", 32, 194, 0, 4)
    shell.dune(k, 70, 184, W, 206, 5, (0, 1), 7)
