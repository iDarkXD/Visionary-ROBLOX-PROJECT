"""The parking of Comet Boulevard: three floors and a roof, joined by ramps where a car fits. Somebody closed the highest one and lived in it."""

import math

import numpy as np

import fit
import neon as N
import parts
import plan as P
import shapes
import shell

W, D, H, LEVELS = 87, 170, 13, 4
RAMP = (31.5, 45, 55.5, 125)  # The same place in each floor: up towards the back, and back around by the sides.


def build(k):
    x, y, w, d = P.LOTS["garage"]
    k = k.of("Estacionamiento").to(x + w - 1, y + d, P.KERB, 180)
    g = k.ghost()
    a, b, c, e = RAMP
    for n in range(LEVELS):
        z = n * H
        if n == 0:
            parts.plate(k, "slab", 0, 0, W, D, -1.6, 0)
            k.hexa("slab", [(34, -4, -1.6), (80, -4, -1.6), (80, 0, -1.6), (34, 0, -1.6)], [(34, -4, -0.6), (80, -4, -0.6), (80, 0, 0), (34, 0, 0)])
        else:
            parts.plate(k, "slab", 0, 0, W, D, z - 1.2, z, [RAMP] + ([(66, 134, 80, 150)] if n == 2 else []))
        if n < LEVELS - 1:
            low, high = z - 1.2, z + H - 1.2
            k.hexa("asphalt", [(a, b, low), (c, b, low), (c, e, high), (a, e, high)], [(a, b, z), (c, b, z), (c, e, z + H), (a, e, z + H)])
            for q in (a + 0.3, c - 0.3):
                k.hexa("kerb", [(q - 0.3, b, z), (q + 0.3, b, z), (q + 0.3, e, z + H), (q - 0.3, e, z + H)], [(q - 0.3, b, z + 1), (q + 0.3, b, z + 1), (q + 0.3, e, z + H + 1), (q - 0.3, e, z + H + 1)])
            for t in (0.25, 0.5, 0.75):
                arrow(g, (a + c) / 2, b + (e - b) * t, z + H * t + 0.06, H / (e - b))
        # Walls of half height around, columns, and rails at the hole of the ramp
        holes = {0: [(34, 80, -2, 12)]}
        for i, (p, q) in enumerate((((0, 0.5), (W, 0.5)), ((W - 0.5, 1), (W - 0.5, D - 1)), ((W, D - 0.5), (0, D - 0.5)), ((0.5, D - 1), (0.5, 1)))):
            gap = holes.get(i, []) if n == 0 else []
            if i == 1:  # To the stairs; on the roof, to their landing.
                gap = [(13.5, 18.5, 0, 9)] if n < 3 else [(6, 11, 0, 9)]
            k.wall("tower" if n % 2 else "tower_old", p, q, z - 1.2 if n else -1.6, z + 4, 1, [(u, v, -2, z + 9) for u, v, _, _ in gap] if gap else [])
        if n:
            for q in (a - 0.3, c + 0.3):
                parts.rail(k, [(q, b), (q, e)], z, 3.8, "enamel_yellow", 3, 8, 0.15)
            if n == LEVELS - 1:
                parts.rail(k, [(a, b - 0.3), (c, b - 0.3)], z, 3.8, "enamel_yellow", 3, 8, 0.15)
        if n < LEVELS - 1:
            for i in range(6):
                for q in (0.9, 30.4, 56.6, W - 0.9):
                    k.block("tower_old", q, 6 + i * 31.5, z, 1.7, 2.4, H - 1.2)
            for i in range(5):
                for q in (16, 71):
                    k.put("PanelLamp", q, 20 + i * 32, z + H - 1.2, 0)
                    if (i * 3 + n + q) % 5 == 0:
                        k.light(q, 20 + i * 32, z + H - 2, (1, 0.9, 0.7), 1.2, 30)
        # Places for cars at both sides
        for i in range(15):
            for q, s in ((1.2, 1), (W - 1.2, -1)):
                yy = 10 + i * 10.6
                if not (s < 0 and yy < 26):
                    parts.line(k, "paint_old", (q, yy), (q + s * 17, yy), 0.45, z + 0.03)
        for q in (24, 63):
            for t in (40, 90, 140):
                arrow(g, q, t, z + 0.05, 0, 0 if q > 40 else 180)
    cars(k)
    camp(k)
    front(k)
    tower(k.to(W, 13))
    # Behind the stairs, down to the back
    shell.dune(k, 2, 150, 28, 168, 5, (0, 1), 6)
    return ()


def arrow(g, x, y, z, slope=0, yaw=0):
    f = g.to(x, y, z, yaw)
    f.mesh("paint_old", [(px, py, py * slope) for px, py in ((-0.5, -4), (0.5, -4), (0.5, 1), (-0.5, 1), (-1.7, 1), (1.7, 1), (0, 4))], [(0, 1, 2, 3), (4, 5, 6)])


def cars(k):
    rng = np.random.default_rng(8)
    kinds = ("Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0")
    for n in range(LEVELS):
        for i in range(14):
            for q, s in ((10.4, 1), (W - 10.4, -1)):
                yy = 15.3 + i * 10.6
                if (s < 0 and yy < 30) or (n == 2 and yy > 118) or rng.random() > (0.42, 0.32, 0.25, 0.16)[n] or (n == 1 and s < 0 and 130 < yy < 155):
                    continue
                k.put(kinds[rng.integers(8)], q + rng.uniform(-0.6, 0.6), yy, n * H, 90 * s + rng.uniform(-5, 5))
    k.put("Car1", 62, 60, 0, 14)
    k.put("Pickup0", 74, 143, H, 40)  # It fell with the slab of the floor of above.
    for i in range(7):
        shapes.slab_piece(k, rng, "core", rng.uniform(67, 80), rng.uniform(134, 150), H + 0.6 + i * 0.5, rng.uniform(4, 7), rng.uniform(3, 5), 1, solid=i < 3)
    shell.debris(k, 62, 130, 84, 154, 24, 3, "core", (0.6, 2.6), H)
    shell.loot(k, "ToolCart", 40, 150, 0, 10)
    shell.loot(k, "WoodenCrate", 46, 164, 0, 0)
    shell.loot(k, "VendingMachine", 82, 166.6, 0, 0)
    shell.loot(k, "WoodenCrate", 44, 36, H, 30)
    shell.loot(k, "AmmoBox", 43, 163, H, 30)
    for q in ((30, 20), (57, 150), (18, 130)):
        k.put("Litter", *q, H * (q[0] % 3))


def camp(k):
    """On the third floor, at its back: tents, a wall of sandbags and doors, and beds."""
    f = k.to(0, 0, 2 * H)
    for i in range(3):
        f.put("Sandbags", 9 + i * 10.4, 128, 0, 0)
        if i != 1:
            f.put("Sandbags", 9 + i * 10.4, 127.6, 3.2, 3)
    f.put("Barrier", 62, 128, 0, 6)
    f.put("Tarp1", 14, 150, 0.02, 0)
    for i in range(3):
        f.put("CotField", 7 + i * 6, 156, 0, 4 * i)
    f.put("Tyres", 30, 135)
    f.put("Barrel", 26, 142)
    f.put("PicnicTable", 40, 146, 0, 85)
    f.put("Couch", 40, 163, 0, 0)
    f.put("WireCoil", 74, 160)
    shell.loot(f, "MilitaryCrate", 24, 164, 0, 0)
    shell.loot(f, "WeaponCabinet", 32, 167.4, 0, 0)
    shell.loot(f, "BunkChest", 7, 146, 0, 10)
    shell.loot(f, "Locker", 50, 167.4, 0, 0)
    f.put("Globe", 24, 148, H - 1.2)
    f.light(24, 148, 9, (1, 0.75, 0.5), 2, 40)
    # On the roof, a post of who watched the boulevard
    r = k.to(0, 0, 3 * H)
    r.put("Sandbags", 20, 4.4)
    r.put("Sandbags", 8, 4.4)
    shell.loot(r, "AmmoBox", 13, 8, 0, 20)
    shell.loot(r, "MilitaryCrate", 78, 160, 0, 90)
    for i in range(3):
        r.put("LamppostOn" if i == 1 else "Lamppost", 43, (18, 136, 160)[i], 0)


def front(k):
    N.blade(k.to(10, -3.4, 14), 34, 7, "PARK", "enamel_red", "amber", "COOPER", 3)
    k.ghost().beam("steel_dark", (10, -3, 20), (10, 1, 20), 0.5)
    k.ghost().beam("steel_dark", (10, -3, 38), (10, 1, 38), 0.5)
    f = k.to(57, -0.2, 9.6)
    f.box("enamel_dark", -23, -0.6, 0, 23, 0.8, 3.4)
    N.letters(f, "PUBLIC PARKING", 0, 0.8, 2.3, "amber", "BAUHAUS", 0.8, 2, y=-0.65)
    k.box("sidewalk", 55, 6, 0, 59, 18, 0.5)
    b = k.to(57, 14, 0.5)
    b.box("enamel_cream", -1.8, -3, 0, 1.8, 3, 3.6)
    b.ghost().box("glass", -1.7, -2.9, 3.6, 1.7, 2.9, 7)
    b.box("enamel_red", -2.3, -3.6, 7, 2.3, 3.6, 7.7)
    for s in (-1, 1):
        k.box("enamel_yellow", 57 + s * 3.4 - 0.6, 7, 0, 57 + s * 3.4 + 0.6, 8.2, 3.6)
    k.ghost().beam("red_band", (61, 7.6, 3.2), (77, 7.6, 8), 0.4)
    k.ghost().beam("red_band", (53, 7.6, 3.2), (38, 9.6, 1.0), 0.4)


def tower(k):
    """The stairs, in their own tower, with a door in each floor."""
    s = shell.Shell(k, 15, 23, [n * H for n in range(LEVELS)], "stucco_red", 0.8, 95)
    s.stairwell(1.5, 0, 1, 3, "paper_white", "Escalera del estacionamiento", True, skin="stucco_red")
    for n in range(1, 4):
        s.door(n, "y", 0, 4, 5, 9, None, trim=None)
        s.door(n, "y", 1.5, 4, 5, 9, "DoorGrey", 80, trim="steel_red")
        s.window(n, "x", 23, 7.5, 6, 5, 5, 1, 2, 2, "steel_dark")
        k.box("core", 0, 0, (n - 1) * H - 0.05, 1.5, 23, (n - 1) * H + 0.05)
    s.build("roof_tar", 0)
    # On the roof one comes out to the front, and there is a step to the parking.
    z = 3 * H
    k.box("core", -1, -7, z - 1.2, 15, 0, z)
    parts.rail(k, [(0.4, -6.6), (14.6, -6.6), (14.6, 0)], z, 3.6, "enamel_yellow")
