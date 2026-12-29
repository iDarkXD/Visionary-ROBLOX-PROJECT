"""What is between the tents: the fire, the kitchen, the vegetables, the workshop, what they took from the roads, and the lights."""

import math

import numpy as np

import chests
import common  # noqa: F401
import layout
import military
import response
import shapes
import vehicles
from timber import BARK, WORN, beam, block, board, cloth, deck, log, rope, strap

SHEETS = ("scrap_zinc", "scrap_rust", "scrap_green", "scrap_pale")


def fire(k, rng):
    """The big fire, and the trunks around it."""
    k = k.of("Campamento fogata").to(*layout.FIRE)
    g = k.ghost()
    shapes.disc(k, "land_burnt", 0, 0, 6.6, 0.05, 4, 0.2, 32)
    for i in range(15):
        a = 2 * math.pi * i / 15
        shapes.chunk(g, rng, "stone", math.cos(a) * 4.4, math.sin(a) * 4.4, 0, rng.uniform(1.0, 1.5), sink=0.2)
    shapes.heap(k, "land_burnt", (-3.7, -3.7, 3.7, 3.7), lambda u, v: max(0, 0.9 * (1 - math.hypot(u, v) / 3.6)), 1.2, 3, 0.15)
    for i in range(9):
        a = 2 * math.pi * i / 9 + rng.uniform(-0.2, 0.2)
        c, s = math.cos(a), math.sin(a)
        log(g, rng, "log_burnt", (c * 3.2, s * 3.2, 0.2), (-c * 0.35, -s * 0.35, 4.0 + rng.uniform(-0.4, 0.9)), 0.36, 0.26, 7)
        g.ball("glow_ember", math.cos(a + 0.35) * 1.7, math.sin(a + 0.35) * 1.7, 0.7, 0.5, 8, 5)
        tip = (-c * 0.1, -s * 0.1, 4.6 + 1.1 * (i % 3) / 2)
        g.rod("glow_fire", (c * 1.3, s * 1.3, 0.8), tip, 0.42, 0.02, 5)
    k.collide(-3, -3, 0, 3, 3, 3.4)
    k.light(0, 0, 6, (1, 0.5, 0.18), 3.0, 60)
    k.mark("Fire", 0, 0, 1, 0, size=6)
    for name, a, r in (("Trunk", 35, 12.4), ("Trunk", 88, 12), ("LogBench", 140, 11.6), ("Trunk", 190, 12.4), ("Stool", 222, 11), ("Stool", 236, 12.6), ("Trunk", 278, 12.2), ("LogBench", 322, 11.8)):
        q = math.radians(a)
        k.put(name, math.cos(q) * r, math.sin(q) * r, 0, a - 90)
    k.put("Cask", 14.6, -13.4)
    k.put("Basket", 12.0, -14.6)
    chests.put(k, "Plank", -14.8, 11.6, 0, 45)


def canopy(k, rng, x, y, front, back, mat, dip=1.5, n=2):
    """A canvas over posts: 2x by 2y, its low side at +y."""
    g = k.ghost()
    for i in range(n + 1):
        u = -x + 2 * x * i / n
        for v, h in ((-y, front), (y, back)):
            log(g, rng, BARK[i % 5], (u, v, -0.4), (u, v, h + 0.3), 0.42, 0.36, 8)
            block(k, (u, v, 0), (u, v, h), 0.8)
        log(g, rng, "log_pale", (u, -y - 1, front + (front - back) / (2 * y) - 0.35), (u, y + 1, back - (front - back) / (2 * y) - 0.35), 0.26, sides=7)
    for v, h in ((-y, front), (y, back)):
        log(g, rng, "log_pale", (-x - 1, v, h - 0.75), (x + 1, v, h - 0.75), 0.28, sides=7)
    m, w = 6 * n, 9
    grid = []
    for i in range(m + 1):
        t = i / m
        hang = abs(math.sin(math.pi * t * n))
        line = []
        for j in range(w + 1):
            q = j / w
            line.append((-x - 1.4 + (2 * x + 2.8) * t, -y - 1.6 + (2 * y + 3.2) * q, front + (back - front) * q + 0.02 - dip * hang * math.sin(math.pi * q) - 0.35 * hang * (j in (0, w))))
        grid.append(line)
    cloth(g, mat, grid, 0.09)
    k.collide(-x - 1, -y - 1, min(front, back) - 0.6, x + 1, y + 1, min(front, back) - 0.3)


def kitchen(k, rng):
    k = k.of("Campamento cocina").to(*layout.KITCHEN)
    canopy(k, rng, 13, 8, 10.6, 9.2, "tent_grey", 1.3)
    g = k.ghost()
    for s in (-1, 1):
        k.put("PlankTable", s * 6.6, -3.4, 0, 0)
        k.put("LogBench", s * 6.6, -6.2, 0, 0)
    k.put("Cans", -7.6, -3.4, 3.08, 20)
    k.put("Candles", 5.2, -3.4, 3.08)
    k.put("Basket", 8.2, -3.2, 3.08)
    k.put("WoodShelf0", -8.6, 7.4, 0, 0)
    k.mark("Container", -8.6, 7.4, 0, 0, prop="WoodShelf")
    k.put("WoodShelf1", 8.6, 7.4, 0, 0)
    k.mark("Container", 8.6, 7.4, 0, 0, prop="WoodShelf")
    chests.put(k, "Scrap", 0, 6.2, 0, 0)
    k.put("SackPile", 18.0, 5.0, 0, 80)
    k.put("Cask", 17.6, 0.2)
    k.put("Cask", 17.8, -3.0)
    f = k.to(-19.5, -3)  # A hearth of stones, with bars of iron and a pot over it.
    fg = f.ghost()
    for i in range(3):
        for j in range(5):
            if i == 1 and j > 0 and j < 4:
                continue
            shapes.chunk(fg, rng, "stone_dark", (i - 1) * 1.6, (j - 2) * 1.35, 0, rng.uniform(1.6, 1.9), sink=0.1, flatness=0.9)
            shapes.chunk(fg, rng, "stone_dark", (i - 1) * 1.6, (j - 2) * 1.35, 0.95, rng.uniform(1.4, 1.7), sink=0.1, flatness=0.9)
    fg.box("land_burnt", -1.3, -2.4, 0, 1.3, 2.4, 0.5)
    fg.ball("glow_ember", 0, 0, 0.5, 1.0, 9, 5, squash=0.6)
    for i in range(4):
        fg.rod("glow_fire", (0.5 * math.cos(i * 1.7), 0.8 * math.sin(i * 1.7), 0.7), (0, 0.3 * (i - 1.5), 1.9), 0.25, 0.02, 5)
    for v in np.arange(-2.2, 2.3, 0.55):
        fg.rod("iron_old", (-2.1, v, 2.2), (2.1, v, 2.2), 0.1, sides=6)
    fg.lathe("iron_old", 0, 0.9, [(0, 2.28), (0.9, 2.28), (1.25, 2.9), (1.2, 3.8), (1.35, 3.9), (1.2, 3.95), (1.05, 3.8), (1.05, 3.3), (0, 3.3)], 14)
    fg.lathe("steel_dark", 0, -1.4, [(0, 2.28), (0.7, 2.28), (0.75, 3.0), (0.65, 3.0), (0.6, 2.45), (0, 2.45)], 12)
    f.collide(-2.4, -3.3, 0, 2.4, 3.3, 2.3)
    f.light(0, 0, 4.4, (1, 0.5, 0.18), 1.2, 26)
    f.mark("Fire", 0, 0, 1, 0, size=2)
    k.put("WoodPile", -19.4, 7.4, 0, 0)
    k.put("Lantern", -6.5, 0, 9.9 - 1.3 - 2.25 - 0.1)
    k.put("Lantern", 6.5, 0, 9.9 - 1.3 - 2.25 - 0.1)
    for s in (-1, 1):  # The bar that each lamp hangs from.
        log(g, rng, "log_pale", (s * 6.5, -8, 8.3), (s * 6.5, 8, 8.3), 0.2, sides=6)


def beds(k, rng):
    """The vegetables: earth between trunks. One with pumpkins, one with tomatoes on sticks, two with leaves."""
    k = k.of("Campamento huertos")
    for n, (x, y, long, what) in enumerate(((70, 38, 24, "melon"), (81, 38, 24, "leaf"), (92, 38, 24, "tomato"), (81, 18.5, 9, "leaf"))):
        b = k.to(x, y)
        g = b.ghost()
        w, l = 3.4, long / 2
        for s in (-1, 1):
            log(g, rng, BARK[n], (s * w, -l - 0.4, 0.35), (s * w, l + 0.4, 0.35), 0.5, 0.45, 8)
            log(g, rng, BARK[n + 1], (-w - 0.3, s * l, 0.42), (w + 0.3, s * l, 0.42), 0.45, 0.42, 8)
        shapes.heap(b, "soil", (-w, -l, w, l), lambda u, v: 0.62 + 0.22 * math.cos(u * 2 * math.pi / 2.25), 0.56, n, 0.08)
        b.collide(-w - 0.4, -l - 0.4, 0, w + 0.4, l + 0.4, 0.8)
        for i, u in enumerate((-2.25, 0, 2.25)):
            for v in np.arange(-l + 1.4, l - 0.8, 2.3 if what != "melon" else 3.4):
                v += rng.uniform(-0.25, 0.25)
                if what == "tomato":
                    g.rod("log_pale", (u, v, 0.2), (u + rng.uniform(-0.1, 0.1), v, 4.4), 0.08, sides=5)
                    for q in range(3):
                        g.ball("leafy", u + rng.uniform(-0.2, 0.2), v + rng.uniform(-0.2, 0.2), 1.5 + q * 0.95, 0.72 - 0.12 * q, 6, 4)
                    for q in range(3):
                        a = rng.uniform(0, 6.3)
                        g.ball("tomato", u + math.cos(a) * 0.46, v + math.sin(a) * 0.46, 1.4 + q * 0.8, 0.2, 6, 4)
                elif what == "melon":
                    if rng.random() < 0.7:
                        g.ball("melon", u + 0.3, v, 1.2, 0.78, 9, 5, squash=0.8)
                        g.rod("leafy_dark", (u + 0.3, v, 1.75), (u + 0.36, v, 2.1), 0.1, 0.05, 5)
                    leaves(g, rng, u - 0.5, v + 0.9, 0.75, 1.1, 5)
                else:
                    leaves(g, rng, u, v, 0.75, 0.95, 7)
                    g.ball("leafy", u, v, 1.05, 0.42, 7, 4)
        b.mark("Crop", 0, 0, 0, 0, kind=what)
    for a, b in (((62.5, 53.5), (99.5, 53.5)), ((62.5, 53.5), (62.5, 22)), ((99.5, 53.5), (99.5, 22))):  # A low fence at three sides.
        a, b = np.array(a), np.array(b)
        g, n = k.ghost(), max(2, round(np.linalg.norm(b - a) / 6))
        for i in range(n + 1):
            p = a + (b - a) * i / n
            log(g, rng, "log_pale", (*p, -0.4), (*p, 3.4), 0.24, 0.2, 6, tip=0.5)
        for z in (1.3, 2.6):
            log(g, rng, "log_pale", (*a, z), (*b, z), 0.14, sides=5)
        block(k, (*a, 1.5), (*b, 1.5), 0.4, 3, (0, 0, 1))
    k.put("Basket", 86.4, 25.0)
    k.put("Sack", 75.4, 25.2)
    k.put("Cask", 68, 20.4)


def leaves(g, rng, x, y, z, r, n):
    """Some leaves around a point, each a bent blade seen from both sides."""
    points, faces = [], []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.3, 0.3)
        c, s, q = math.cos(a), math.sin(a), r * rng.uniform(0.8, 1.15)
        m = len(points)
        points += [(x, y, z - 0.1), (x + c * q * 0.6 - s * q * 0.34, y + s * q * 0.6 + c * q * 0.34, z + 0.45 * r), (x + c * q * 1.05, y + s * q * 1.05, z + 0.3 * r), (x + c * q * 0.6 + s * q * 0.34, y + s * q * 0.6 - c * q * 0.34, z + 0.45 * r)]
        faces += [(m, m + 3, m + 2, m + 1), (m, m + 1, m + 2, m + 3)]
    g.mesh("leafy", points, faces)


def workshop(k, rng):
    """Where the cars are taken apart: one on trunks, without its wheels."""
    k = k.of("Campamento taller").to(*layout.WORKSHOP)
    canopy(k, rng, 15, 9.5, 12.2, 10.4, "tent_brown", 1.4)
    g = k.ghost()
    for v in (-5.6, 5.6):
        log(g, rng, "log_dark", (-9.6, v * 0.7, 0.55), (0.6, v * 0.7, 0.55), 0.6, sides=9)
    k.put("Car2", -4.5, 0, 0.86, 0)
    k.put("ToolCart", 4.4, 6.0, 0, 0)
    k.put("EngineStand", 9.2, 5.6, 0, 0)
    k.put("PlankTable", 11.6, -3.6, 0, 90)
    k.put("HardHat1", 11.6, -5.4, 3.08, 40)
    k.put("Cans", 11.6, -2.2, 3.08, 0)
    k.put("Tyres", -12.3, 6.4, 0, 0)
    k.put("Tyres", -12.3, -6.2, 0, 30)
    chests.put(k, "Scrap", 6.6, -6.6, 0, 180)
    for i, (x, h) in enumerate(((20.4, 5.0), (20.9, 4.2), (21.4, 5.6))):  # Sheets and doors against a frame.
        g.hexa(SHEETS[i], [(x - 0.06, -5 + i, 0), (x + 0.06, -5 + i, 0), (x + 0.06, 2 + i, 0), (x - 0.06, 2 + i, 0)], [(x - 1.0, -5 + i, h), (x - 0.88, -5 + i, h), (x - 0.88, 2 + i, h), (x - 1.0, 2 + i, h)])
    for v in (-5.6, 4.6):
        log(g, rng, "log_pale", (19.2, v, -0.4), (19.2, v, 4.9), 0.26, sides=7)
    log(g, rng, "log_pale", (19.2, -6.2, 4.0), (19.2, 5.2, 4.0), 0.24, sides=7)
    k.collide(18.9, -6, 0, 21.5, 5, 4.4)
    for i in range(4):
        k.put("BarrelRust" if "BarrelRust" in k.store.props else "Barrel", -21.4 + (i % 2) * 2.7, 2.4 + (i // 2) * 2.7)
    for i in range(3):
        k.put("Jerrycan", -21.6 + i * 1.8, -0.4, 0, 90 + rng.uniform(-8, 8))
    k.mark("Container", -20, 1, 0, 0, prop="Fuel")
    k.put("Lantern", 5.0, 0, 11.3 - 1.4 - 2.3 - 0.35)
    log(g, rng, "log_pale", (5.0, -9.5, 9.5), (5.0, 9.5, 9.5), 0.22, sides=6)


def looted(k, rng):
    """What came by road: a truck of the army still being unloaded, and cars."""
    k = k.of("Campamento botín")
    name = military.opened(k.store, "Truck_2")
    t = k.to(6, -84, 0, 62)
    t.put(name, 0, 0)
    t.mark("Vehicle", 0, 0, 0, 0, model="Truck_2", state="ok")
    for x, y, a in ((-3.4, 16.4, 4), (2.6, 16.8, -6), (0.2, 21.4, 88)):
        response.loot(t, "MilitaryCrate", x, y, 0, a)
    t.put("MilitaryCrate", -3.2, 16.5, 2.81, -3)
    t.put("CratePile", 11.6, 6, 0, 90)
    t.put("AmmoBox", -7.0, 13.0, 0, 30)
    t.mark("Container", -7.0, 13.0, 0, 30, prop="AmmoBox")
    k.put("Pickup0", -66, -74, 0, 14)
    k.mark("Vehicle", -66, -74, 0, 14, model="Pickup0", state="ok")
    k.put("WoodenCrate", -57, -76, 0, 12)
    k.mark("Container", -57, -76, 0, 12, prop="WoodenCrate")
    k.put("Wagon1", 34, -52, 0, -52)
    k.mark("Vehicle", 34, -52, 0, -52, model="Wagon1", state="broken")
    k.put(vehicles.charred(k.store, "Car1"), 112, -74, 0, 96)
    k.put("Container2", -48, 134, 0, 4)  # From a truck: they use it as a pantry that locks.
    chests.put(k, "Long", -31.8, 134.6, 0, 90, level="Rare")
    for x, y, a in ((-34, -118, 4), (-28.6, -117.6, -5), (-31.4, -113.8, 2)):  # What just arrived, by the south gate.
        response.loot(k, "WoodenCrate", x + 10, y + 4, 0, a)


def cage(k, rng):
    """For who does not pay. Empty."""
    c = k.of("Campamento jaula").to(-84, -46, 0, 20)
    g = c.ghost()
    x, y, h = 5.4, 4.6, 7.6
    deck(c, rng, -x - 0.3, -y - 0.3, x + 0.3, y + 0.3, 0.6, w=1.4, along="x", over=0.1)
    for v in (-y, 0, y):
        log(g, rng, "log_dark", (-x - 0.4, v, 0.2), (x + 0.4, v, 0.2), 0.3, sides=7)
    for a, b in (((-x, -y), (x, -y)), ((x, -y), (x, y)), ((x, y), (-x, y)), ((-x, y), (-x, -y))):
        a, b = np.array(a), np.array(b)
        n = round(np.linalg.norm(b - a) / 1.15)
        front = a[1] == b[1] == -y
        for i in range(n):
            p = a + (b - a) * i / n
            if front and abs(p[0]) < 2.4:
                continue
            log(g, rng, "log" if i else "log_dark", (*p, 0.5), (*p, h), 0.24 if i else 0.42, sides=6)
        for z in (h - 0.2,):
            log(g, rng, "log_pale", (*a, z), (*b, z), 0.28, sides=7)
        if front:
            for s in (-1, 1):
                log(g, rng, "log_pale", (s * x, -y, 3.6), (s * 2.5, -y, 3.6), 0.2, sides=6)
                log(g, rng, "log_dark", (s * 2.6, -y, 0.5), (s * 2.6, -y, h), 0.32, sides=7)
                c.collide(min(s * x, s * 2.5), -y - 0.3, 0.6, max(s * x, s * 2.5), -y + 0.3, h)
        else:
            log(g, rng, "log_pale", (*a, 3.6), (*b, 3.6), 0.2, sides=6)
            block(c, (*a, h / 2), (*b, h / 2), 0.5, h, (0, 0, 1))
    for i in range(9):
        u = -x + 2 * x * i / 8
        log(g, rng, "log_pale", (u, -y - 0.4, h + 0.15), (u, y + 0.4, h + 0.15), 0.2, sides=6)
    c.collide(-x, -y, h, x, y, h + 0.3)
    d = c.to(-2.4, -y - 0.25, 0.75, -112).ghost()
    for i in range(5):
        log(d, rng, "log_pale", (0.2 + i * 1.05, 0, 0), (0.2 + i * 1.05, 0, 6.4), 0.2, sides=6)
    for z in (0.8, 3.2, 5.8):
        d.box("strap", 0, -0.3, z - 0.18, 4.5, -0.16, z + 0.18)
    c.to(-2.4, -y - 0.25, 0.75, -112).collide(0, -0.3, 0, 4.6, 0.3, 6.4)
    board(g, rng, "board_grey", (0, -y - 1.5, 0.3), (0, -y - 0.2, 0.3), 3.6, 0.3)
    c.put("Bedroll", -3.4, 0.2, 0.6, 0)
    c.put("Sack", 4.0, 3.2, 0.6)


def water(k, rng):
    """The tank that they filled with the river: up high, for it to come down alone."""
    q = k.of("Campamento agua").to(64, -32)
    g = q.ghost()
    h = 13.0
    for x in (-1, 1):
        for y in (-1, 1):
            log(g, rng, BARK[(x + y) % 5], (x * 5.2, y * 5.2, -0.5), (x * 4.0, y * 4.0, h), 0.6, 0.5, 9)
            block(q, (x * 5.2, y * 5.2, 0), (x * 4.0, y * 4.0, h), 1.0)
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        a, b = np.array(a), np.array(b)
        log(g, rng, "log", (*a * 4.62, 6.3), (*b * 4.62, 6.3), 0.32, sides=7)
        log(g, rng, "log_pale", (*a * 4.62, 6.3), (*b * 4.05, 12.2), 0.24, sides=7)
        log(g, rng, "log", (*a * 4.1 - (b - a) * 0.4, h - 0.3), (*b * 4.1 + (b - a) * 0.4, h - 0.3), 0.42, sides=8)
    deck(q, rng, -5.6, -5.6, 5.6, 5.6, h + 0.32, w=1.4, along="x", over=0.2)
    n = 18  # Staves, with three hoops.
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        board(g, rng, WORN[(i * 3) % 5], (c * 4.35, s * 4.35, h + 0.3), (c * 4.1, s * 4.1, h + 8.3), 1.56, 0.32, (c, s, 0))
    for z, r in ((h + 1.5, 4.55), (h + 4.4, 4.47), (h + 7.2, 4.39)):
        g.lathe("strap", 0, 0, [(r - 0.12, z - 0.22), (r + 0.06, z - 0.22), (r + 0.06, z + 0.22), (r - 0.12, z + 0.22)], 24)
    g.lathe("scrap_zinc", 0, 0, [(0, h + 8.05), (4.9, h + 8.05), (4.9, h + 8.2), (0, h + 9.9)], 20)
    q.collide(-3.9, -3.9, h + 0.3, 3.9, 3.9, h + 9)
    g.pipe("iron_old", [(4.0, -2.0, h + 1.0), (5.9, -2.0, h + 1.0), (5.9, -2.0, 3.4), (7.4, -2.0, 3.4), (7.4, -2.0, 2.9)], 0.16, 7)
    log(g, rng, "log_pale", (5.9, -2.45, -0.4), (5.9, -2.45, 4.0), 0.22, sides=6)
    q.put("Cask", 7.6, -2.0)
    q.put("Cask", 7.8, 1.4)


def latrines(k, rng):
    """Three stalls of boards, far from the fire."""
    q = k.of("Campamento letrinas").to(142, -69, 0, -82)
    g = q.ghost()
    for i in range(4):
        x = -6.9 + i * 4.6
        for j in range(5):
            y = -2.2 + j * 1.05
            board(g, rng, WORN[(i + j) % 5], (x, y, -0.2), (x, y, 7.9 + 0.23 * j), 1.0, 0.2, (1, 0, 0))
        q.collide(x - 0.2, -2.7, 0, x + 0.2, 2.5, 7.8)
    for i in range(13):
        x = -6.55 + i * 1.09
        board(g, rng, WORN[(i * 3) % 5], (x, 2.55, -0.2), (x, 2.55, 8.9), 1.05, 0.2, (0, 1, 0))
    q.collide(-7, 2.3, 0, 7, 2.7, 8.8)
    a, b = np.array((0, -3.6, 7.65)), np.array((0, 3.4, 9.35))
    for i in range(3):
        u = -4.6 + 4.6 * i
        g.hexa(SHEETS[(i + 2) % 4], [(u - 2.5, a[1], a[2]), (u + 2.5, a[1], a[2]), (u + 2.5, b[1], b[2]), (u - 2.5, b[1], b[2])], [(u - 2.5, a[1], a[2] + 0.12 + 0.05 * i), (u + 2.5, a[1], a[2] + 0.12 + 0.05 * i), (u + 2.5, b[1], b[2] + 0.12 + 0.05 * i), (u - 2.5, b[1], b[2] + 0.12 + 0.05 * i)])
    for i in range(3):
        u = -4.6 + 4.6 * i
        board(g, rng, "board", (u - 2.1, 1.5, 1.6), (u + 2.1, 1.5, 1.6), 1.9, 0.25)
        board(g, rng, "board_dark", (u - 2.1, 0.6, 0.75), (u + 2.1, 0.6, 0.75), 1.5, 0.2, (0, 1, 0))
        g.lathe("log_pale", u, 1.5, [(0.42, 1.72), (0.75, 1.72), (0.75, 1.86), (0.42, 1.86)], 12)
        q.collide(u - 2.1, 0.5, 0, u + 2.1, 2.4, 1.75)
        d = q.to(u - 2.22, -2.7, 0.3, (-12, -100, -30)[i])
        for j in range(4):
            board(d.ghost(), rng, WORN[(i + 2 * j) % 5], (0.5 + j * 1.0, 0, 0), (0.5 + j * 1.0, 0, 6.6), 0.96, 0.18, (0, 1, 0))
        for z in (1.2, 5.4):
            board(d.ghost(), rng, "board_dark", (0, -0.17, z), (4.0, -0.17, z), 0.6, 0.18, (0, 1, 0))
        if i == 1:
            d.collide(0, -0.2, 0, 4, 0.2, 6.6)


def targets(k, rng):
    """Where they practise: straw on frames, with rings of nothing but paint."""
    q = k.of("Campamento práctica")
    for i, x in enumerate((68, 79, 90)):
        q.put("StrawTarget", x, 137 - i * 0.8, 0, -4 + 5 * i)
    for i in range(5):
        q.put("Hay", 62 + i * 8.4, 142.2 - i * 0.8, 0, -5)
    g = q.ghost()
    for x in (64, 74, 84, 94):
        log(g, rng, "log", (x, 118.5, -0.4), (x, 118.5, 3.2), 0.3, sides=7)
    log(g, rng, "log_pale", (63, 118.5, 3.3), (95, 118.5, 3.3), 0.3, sides=8)
    q.collide(63, 118.2, 0, 95, 118.8, 3.6)
    chests.put(q, "Long", 101, 121, 0, -84, level="Rare")


def clothes(k, rng):
    """Two lines with clothes and hides, and wood for the winter."""
    q = k.of("Campamento tendederos")
    for (ax, ay), (bx, by) in (((-62, 66), (-38, 74)), ((-60, 74.5), (-40, 81))):
        a, b = np.array((ax, ay, 7.6)), np.array((bx, by, 7.6))
        g = q.ghost()
        for p in (a, b):
            log(g, rng, "log_pale", (*p[:2], -0.4), (*p[:2], 8.2), 0.3, 0.24, 7)
            block(q, (*p[:2], 0), (*p[:2], 8), 0.6)
        line = lambda t: a + (b - a) * t - np.array((0, 0, 0.9 * math.sin(math.pi * t)))
        for i in range(8):
            rope(g, line(i / 8), line((i + 1) / 8), 0.05)
        d = (b - a) / np.linalg.norm(b - a)
        t = 0.09
        for i, m in enumerate(("cloth_grey", "cloth_teal", "hide", "tent_olive", "cloth_ochre")):
            w, h = rng.uniform(0.11, 0.15), rng.uniform(2.6, 4.4)
            grid = []
            for u in range(6):
                p = line(t + w * u / 5) + np.array((0, 0, 0.05))
                grid.append([tuple(p + np.array((-d[1], d[0], 0)) * (0.16 * math.sin(u * 1.5 + v) * v / 4) - np.array((0, 0, h * v / 4))) for v in range(5)])
            cloth(g, m, grid, 0.05)
            t += w + 0.025
    for x, y, a in ((-103, 21, 6), (-103.4, 24.6, 6), (-140, 98, 118)):
        q.put("WoodPile", x, y, 0, a)
    q.put("ChopBlock", -94, 22, 0, 20)
    for x, y, a in ((-150, -96, 90), (-150, -104, 92), (40, 142, 176)):
        q.put("Hay", x, y, 0, a)
    q.put("HideRack", 104, -98, 0, -84)
    q.put("HideRack", 104.4, -106, 0, -84)


def generator(k, rng):
    """An engine of a truck on trunks, that turns what gives light. Under a small roof."""
    g = k.ghost()
    for x in (-3.4, 3.4):
        for y in (-2.6, 2.6):
            log(g, rng, "log", (x, y, -0.4), (x, y, 7.4 if y < 0 else 6.4), 0.3, 0.26, 7)
        log(g, rng, "log_pale", (x, -3.4, 7.55), (x, 3.4, 6.25), 0.2, sides=6)
        block(k, (x, -2.6, 0), (x, -2.6, 7), 0.6)
        block(k, (x, 2.6, 0), (x, 2.6, 6.2), 0.6)
    for i, u in enumerate((-2.9, 0, 2.9)):
        z = 0.06 * (i % 2)
        p = [(u - 1.6, -3.6, 7.78 + z), (u + 1.6, -3.6, 7.78 + z), (u + 1.6, 3.6, 6.4 + z), (u - 1.6, 3.6, 6.4 + z)]
        g.hexa(SHEETS[i], p, [(a, b, c + 0.1) for a, b, c in p])
    for y in (-1.0, 1.0):
        log(g, rng, "log_dark", (-3.0, y, 0.4), (3.0, y, 0.4), 0.42, sides=8)
    g.box("scrap_green", -2.4, -1.0, 0.8, 0.3, 1.0, 2.6, 0.12)
    g.box("iron_old", -2.1, -0.7, 2.6, 0.0, 0.7, 3.2, 0.1)
    for i in range(4):
        g.rod("steel_dark", (-1.8 + i * 0.52, 0, 3.15), (-1.8 + i * 0.52, 0, 3.4), 0.17, sides=8)
    g.rod("iron_old", (0.3, 0, 1.7), (0.8, 0, 1.7), 0.3, sides=8)
    g.rod("scrap_rust", (0.8, 0, 1.75), (2.6, 0, 1.75), 0.92, sides=14)
    g.box("steel_dark", 0.9, -0.7, 0.8, 2.5, 0.7, 1.2)
    g.rod("steel_light", (2.6, 0, 1.75), (2.8, 0, 1.75), 0.5, sides=12)
    g.pipe("scrap_rust", [(-1.2, 1.0, 2.0), (-1.2, 1.5, 2.0), (-1.2, 1.5, 4.6)], 0.17, 7)
    k.collide(-2.6, -1.3, 0, 2.8, 1.6, 3.3)
    k.put("Jerrycan", -3.9, 0.6, 0, 80)
    k.mark("Generator", 0, 0, 0, 0)


def cover(k, rng):
    """Low walls of trunks: to stop who comes in by the gates, and for who fights in the open."""
    q = k.of("Campamento parapetos")
    for i, (x, y, yaw, long) in enumerate(((-118, 6, 82, 13), (-100, -28, 100, 13), (-58, -34, 70, 11), (-54, -62, 160, 12), (-22, -104, 12, 11), (46, 34, 84, 9), (52, -52, 40, 12), (90, -18, 95, 10), (-88, 40, 150, 11), (104, 30, 0, 9), (-6, 58, 90, 8))):
        f = q.to(x, y, 0, yaw)
        g = f.ghost()
        for s in (-1, 1):
            for u in (-1, 1):
                log(g, rng, "log_dark", (u * (long / 2 - 1.2), s * 0.78, -0.5), (u * (long / 2 - 1.2), s * 0.78, 4.1), 0.26, 0.24, 7, tip=0.5)
        for j in range(3):
            log(g, rng, BARK[(i + j) % 5], (-long / 2 + rng.uniform(-0.3, 0.3), 0, 0.55 + j * 1.06), (long / 2 + rng.uniform(-0.3, 0.3), 0, 0.55 + j * 1.06), 0.56, 0.53, 9)
        f.collide(-long / 2, -0.6, 0, long / 2, 0.6, 3.7)
        if i % 3 == 0:
            f.put("SackPile", 0, 2.4, 0, 0)
        elif i % 3 == 1:
            response.loot(f, "AmmoBox", 1.5, 1.9, 0, 12)


def lights(k, rng):
    """A generator, and a string of lamps from post to post around the fire."""
    q = k.of("Campamento luces")
    generator(q.to(-24, -46, 0, 100), rng)
    g = q.ghost()
    posts = [(-24, -36), (-30, -4), (-22, 24), (8, 27), (38, 20), (44, -10), (30, -34)]
    for x, y in posts:
        log(g, rng, BARK[int(x) % 5], (x, y, -0.5), (x, y, 14.4), 0.4, 0.3, 8)
        block(q, (x, y, 0), (x, y, 14), 0.8)
    for (ax, ay), (bx, by) in zip(posts, posts[1:]):
        p = [(ax + (bx - ax) * t, ay + (by - ay) * t, 13.6 - 7.6 * t * (1 - t)) for t in np.linspace(0, 1, 9)]
        g.pipe("rubber", p, 0.06, 5)
        for v in p[1:-1:2]:
            g.ball("glow_lamp", v[0], v[1], v[2] - 0.38, 0.34, 8, 5)
        q.light(*p[4][:2], p[4][2] - 1, (1, 0.72, 0.42), 0.5, 26)
    g.pipe("rubber", [(-24, -36, 13.6), (-23.7, -36.5, 7), (-23.4, -40, 0.1), (-23.6, -43.6, 0.1), (-23.6, -43.6, 1.6)], 0.07, 5)
    for x, y in ((-70, -22), (-104, -20), (-54, -120), (-28, -100), (60, 4), (96, -12), (-30, 52), (104, -58)):  # Torches along the ways.
        q.put("Torch", x, y)
        q.mark("Fire", x, y, 6.6, 0, size=1)


def scattered(k, rng):
    """Beside the doors of the tents, against their sides: what does not fit in."""
    q = k.of("Campamento alrededores")
    for i, (x, y, yaw, t) in enumerate(layout.TENTS):
        f = q.to(x, y, 0, yaw)
        s = 1 if i % 2 else -1
        some = (("Cask", "Sack"), ("CratePile", "Basket"), ("Trunk", "Cask"), ("SackPile", "Cask"))[i % 4]
        for j, name in enumerate(some):
            f.put(name, s * (7.4 if name != "Trunk" else 5.0) - s * 2.6 * j * (name != "SackPile"), -26.2 - (1.2 if name == "Trunk" else 0) - 0.4 * j, 0, 90 if name in ("CratePile",) else 0) if j == 0 else f.put(name, s * 12.2, -24.6, 0, 0)
        f.put("Stool", -s * 7.2, -25.4, 0, 0)
        f.mark("Guard", -s * 5.4, -26, 0, 180)
    for x, y, a in ((-172, -26, 90), (-172, 6, 90), (-47, -160, 0), (-30, -160, 0), (4, -30, 180), (22, 20, 180), (-70, -4, 90), (76, -56, 0)):
        q.mark("Guard", x, y, 0, a)


def build(k):
    rng = np.random.default_rng(1986)
    for make in (fire, kitchen, beds, workshop, looted, cage, water, latrines, targets, clothes, lights, cover, scattered):
        make(k, rng)


def show(k):
    import gear

    vehicles.props(k.store)
    gear.props(k.store)
    chests.props(k.store)
    build(k)
