"""Three standard barracks, with eight beds each. In the first one nobody has been since; in the second one somebody lived; the third one burnt in part."""

import math

import numpy as np

import antenna
import barracks
import base  # noqa: F401
import kit
import parts
import plan as P
import rooms
import shapes
import shell

W, D = P.BARRACK
BAYS = 5
F = 0.56


def glass(seed, chances):
    """What takes the place of parts.window while a barrack is built: its windows do not have all of their glass."""
    rng = np.random.default_rng(seed)

    def window(k, w, h, cols, rows, **_):
        shell.glazing(k, w, h, int(rng.choice(4, p=chances)), int(rng.integers(999)), cols, rows)

    return window


def common(k, number):
    a = W / 2
    parts.doorway(k.to(0, 0.5, 0.5), 9, 9.5, 1, "Door", 96, both=True)
    parts.doorway(k.to(0, D - 0.5, 0.5, 180), 5.6, 9.5, 1, "DoorGrey", 30 if number == 2 else 0)
    parts.sign(k, f"BARRACK {number}", 0, -6.7, 13.6, 13, 2.2, 0, "steel_navy", "paint_white")
    for s in (-1, 1):
        k.ghost().beam("steel", (s * 5, -6.3, 12), (s * 5, -6.3, 13.4), 0.3)
        k.put("BunkerLamp", s * 7.4, 0, 10.4, 0)
        k.put("Extinguisher", s * 7.2, 1.05, 2.4, 180)
        k.put("AirUnit", s * a, 1.5 * D / BAYS, 3.5, 90 * s)
        antenna.icicles(k, number * 7 + s, (s * (a + 2.6), -1), (s * (a + 2.6), D + 1), barracks.HIGH - 0.4, 30, (0.4, 2.0))
        # Snow on the roof: a sheet over the lower half of each slope
        fall = 8 / 23
        z = lambda x: barracks.HIGH + 0.95 + (a - x) * fall
        noise = shapes.Noise(number * 3 + s, (9, 2.6), (3.6, 1.4))
        n = 16
        pts = []
        for i in range(n + 1):
            y = -1.6 + (D + 3.2) * i / n
            x1 = 6.4 + noise(y + 40)
            pts += [(s * (a + 2.5), y, z(a + 2.5)), (s * (a + 2.3), y, z(a + 2.3) + 0.55), (s * (x1 + 1), y, z(x1 + 1) + 0.5), (s * x1, y, z(x1) - 0.1)]
        faces = [(4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j) for i in range(n) for j in range(3)] + [(0, 1, 2, 3), (4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n)]
        k.ghost().mesh("snow", pts, [f[::-1] for f in faces] if s < 0 else faces)
    k.put("Conduit", 11, D + 0.05, 1.2, 180)
    k.put("WallMedkit", 14.6, 1.7, 5, 180, tag="loot")
    k.mark("Container", 14.6, 1.7, 5, 180, prop="WallMedkit")


def beds(k, number):
    a = W / 2
    rng = np.random.default_rng(number)
    for s in (-1, 1):
        wall, yaw = s * (a - 1.35), -90 * s
        for i in range(4):
            y = 14.4 + i * 11.4
            if number == 3 and s > 0 and i in (1, 2):
                rooms.tip(k, "MilitaryBed", wall - s * 3, y + 2.4, F + 2.1, yaw + 14 * i, "y", 92 if i == 1 else -92)
                continue
            move = rng.uniform(-1, 1) * (0.5 if number == 1 else 1)
            k.put("MilitaryBed", wall, y, F, yaw + move * 3)
            if number == 2 or rng.random() < 0.75:
                k.put("BunkChest", wall - s * 9.75, y + move, F, yaw + move * 9, tag="loot")
                k.mark("Container", wall - s * 9.75, y + move, F, yaw + move * 9, prop="BunkChest")
            k.put("Nightstand", wall, y - 3.6, F, yaw)
            k.mark("Container", wall, y - 3.6, F, yaw, prop="Nightstand")
        for i in range(5):
            x = s * (5.0 + i * 2.45)
            if number == 3 and s > 0 and i == 1:
                rooms.tip(k, "Locker", x, D - 5.2, F + 1.4, 0, "x", 90)
                continue
            rooms.put(k, ("Locker", x, D - 2.5, F, 0))
    for y in (11, 28, 45) if number < 3 else (11,):
        for x in (-8, 8):
            k.put("TubeLamp" if (x < 0) == (number == 2) and y != 28 else "TubeLampOff", x, y, barracks.HIGH - 1.6, 90)


def one(k):
    k.put("BarrackTable", 0, 30, F, 90)
    k.put("Bin", 7.4, 3.4, F, 0)
    k.put("Suitcase1", -3, 8, F, 30)
    k.put("PaperSpill0", 2, 14, F, 0)
    k.put("PaperSpill1", -3, 46, F, 80)
    antenna.snow(k, 51, [(0, 3.4, 3.6, 2.2, F)])


def two(k):
    """The table in the middle, a stove made of a barrel and what they ate."""
    k.put("BarrackTable", 0, 24, F, 90)
    g = k.ghost()
    x, y = 0, 41
    k.box("slab", x - 2.2, y - 2.2, F, x + 2.2, y + 2.2, F + 0.3)
    k.put("Barrel", x, y, F + 0.3, 0)
    g.box("glow_fire", x - 0.45, y - 1.2, F + 1.1, x + 0.45, y - 1.12, F + 1.7)
    g.rod("rust", (x, y, F + 3.9), (x, y, 20.4), 0.5, sides=10)
    g.rod("rust", (x, y, 20.4), (x, y, 25), 0.55, sides=10)
    g.rod("rust", (x, y, 25.3), (x, y, 25.9), 1.0, 0.2, 10)
    for i in range(3):
        a = i * 2.1
        g.beam("rust", (x + math.cos(a) * 0.5, y + math.sin(a) * 0.5, 24.8), (x + math.cos(a) * 0.7, y + math.sin(a) * 0.7, 25.4), 0.12)
    k.light(x, y - 2.6, 3, (1, 0.5, 0.2), 0.9, 20)
    k.put("Cans", -2.8, 37, F, 0)
    k.put("Jerrycan", 3.4, 43, F, 40)
    k.put("BoxOpen", 3.6, 47, F, 10)
    k.put("Backpack1", -4, 44, F, 100)
    for i, (px, py) in enumerate(((3.4, 38), (3.0, 36.8), (3.9, 36.9))):  # Wood for it
        g.to(px, py, F, 20 + i * 50).box("wood_old", -1.3, -0.25, i * 0.3, 1.3, 0.25, i * 0.3 + 0.32)
    rooms.put(k, ("WoodenCrate", -10.4, 4.2, F, 180))


def three(k):
    """The fire came in by the east windows."""
    k.put("BarrackTable", -1, 24, F, 74)
    shapes.soot(k, 9, 27, 9, F + 0.03, seed=3)
    f = k.to(W / 2, 0, 0, 90)
    for x, z, w, h in ((19, 11, 9, 7), (32, 12, 10, 6), (24, 4, 12, 6)):
        shapes.stain(f, "soot", x, z, w, h, int(x), -0.24)
    rng = np.random.default_rng(3)
    for _ in range(14):  # What fell of its ceiling
        x, y = rng.uniform(2, 15), rng.uniform(17, 38)
        k.ghost().to(x, y, F, rng.uniform(0, 180)).box("burnt_dark", -rng.uniform(1, 2.6), -0.2, 0, rng.uniform(1, 2.6), 0.2, 0.3)
    k.put("Plate0", 4, 40, F, 20)
    k.put("Plate1", 9, 44, F, 100)
    k.put("Stretcher", -3, 40, F, 8)


def build(k):
    window = parts.window
    try:
        for i, (x, y) in enumerate(P.BARRACKS):
            b = k.to(x, y, 0, 180).of(f"Barrack {i + 1}")
            parts.window = glass(70 + i, ((0.5, 0.3, 0.15, 0.05), (0.25, 0.1, 0.05, 0.6), (0.1, 0.3, 0.55, 0.05))[i])
            barracks.barrack(b, i, P.BARRACK, BAYS, "wood_dark", "wood", (-11,) if i == 0 else ())
            q = b.of(f"Barrack {i + 1} Muebles")
            common(b, i + 1)
            beds(q, i + 1)
            (one, two, three)[i](q)
    finally:
        parts.window = window
