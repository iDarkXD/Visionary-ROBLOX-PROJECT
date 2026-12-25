"""Vehicles that the library of the bunker does not have: cars, buses, fire engines, ambulances and a forklift.

As those of the library, they look to -y and stand on z = 0; their right side is that of -x.
"""

import math

import numpy as np

import base
import kit
import shapes

base.mats.TABLE.update({
    "car_white": ("BunkerAceroNegro_BlancoTotal", "C9C7BE", 9),
    "car_red": ("BunkerAceroNegro_BlancoTotal", "7E2A22", 9),
    "car_blue": ("BunkerAceroNegro_BlancoTotal", "3C566E", 9),
    "car_green": ("BunkerAceroNegro_BlancoTotal", "4E5F4A", 9),
    "car_tan": ("BunkerAceroNegro_BlancoTotal", "A08B66", 9),
    "bus_yellow": ("BunkerAceroNegro_BlancoTotal", "C48A22", 9),
    "bus_white": ("BunkerAceroNegro_BlancoTotal", "C3C5BD", 9),
    "fire_red": ("BunkerAceroNegro_BlancoTotal", "A3241C", 9),
    "road_dust": ("ConcretoPulido_BlancoTotal", "9A8D74", 9),
})
base.mats.CLEAR["road_dust"] = 0.62
CARS = ("Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0")


def hull(g, mat, sections, lip=0.35):
    """A body along y. sections: (y, half width, low, high), from the front to the back."""
    rings = []
    for y, w, a, b in sections:
        m = a + (b - a) * 0.62
        rings.append([(w - lip, y, b), (w, y, m), (w - lip * 0.6, y, a), (-w + lip * 0.6, y, a), (-w, y, m), (-w + lip, y, b)])
    g.loft(mat, rings)


def wheel(g, x, y, r, w, hub="alloy", flat=False):
    """x is its outer face; it goes towards the middle."""
    s = 1 if x > 0 else -1
    z = r * (0.86 if flat else 1)
    g.rod("rubber", (x, y, z), (x - s * w, y, z), r, sides=16)
    g.rod(hub, (x, y, z), (x + s * 0.06, y, z), r * 0.6, sides=12)
    g.rod("steel_dark", (x + s * 0.06, y, z), (x + s * 0.12, y, z), r * 0.2, sides=8)


def arch(g, x, y, r):
    s = 1 if x > 0 else -1
    g.rod("plastic_dark", (x - s * 0.5, y, r), (x + s * 0.02, y, r), r * 1.22, sides=18)


def dusty(g, x0, y0, x1, y1, z, seed):
    shapes.disc(g, "road_dust", (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.42, z, seed, 0.4, 18, (y1 - y0) / (x1 - x0))


def car(store, name, mat, kind, seed):
    p = kit.prop(store, name)
    g = p.ghost()
    top = 3.35
    back = {"sedan": 6.4, "wagon": 8.3, "pickup": 2.6}[kind]
    hull(g, mat, [(-8.6, 3.2, 1.2, 2.45), (-8.1, 3.6, 0.95, 2.75), (-3.2, 3.75, 0.9, top), (back if kind != "pickup" else 2.6, 3.75, 0.9, top + 0.1), (8.2, 3.7, 0.95, top + (0.05 if kind != "sedan" else -0.05)), (8.7, 3.35, 1.25, top - 0.4)])
    # The cabin: dark inside, glass, posts and roof.
    f0, f1 = -3.3, -0.9
    b0, b1 = back, {"sedan": 4.2, "wagon": 7.4, "pickup": 2.2}[kind]
    low = [(-3.45, f0, top), (3.45, f0, top), (3.45, b0, top), (-3.45, b0, top)]
    high = [(-2.85, f1, 5.5), (2.85, f1, 5.5), (2.85, b1, 5.5), (-2.85, b1, 5.5)]
    shrink = lambda q, e: [(x * (1 - e), y + (0.3 if y == q[0][1] else -0.3), z) for x, y, z in q]
    g.mesh("glass_dark", low + high, kit.BOX)
    g.mesh("plastic_dark", shrink(low, 0.06) + [(x, y, 4.3) for x, y, z in shrink(low, 0.16)], kit.BOX)
    g.box(mat, -2.95, f1 - 0.1, 5.45, 2.95, b1 + 0.1, 5.72, 0.12)
    for s in (-1, 1):
        for a, b in ((low[0], high[0]), (low[3], high[3])):
            g.beam(mat, (s * abs(a[0]), a[1], a[2]), (s * abs(b[0]), b[1], b[2]), 0.28)
        for y in ((1.5,) if kind != "wagon" else (1.5, 5.0)):
            if y < b1:
                g.beam(mat, (s * 3.46, y, top), (s * 2.88, y, 5.5), 0.3, 0.22)
        for y in (-2.6, 1.5, 5.2):  # Doors and their handles
            if y < b0:
                g.box("plastic_dark", s * 3.70, y - 0.03, 1.3, s * 3.77, y + 0.03, top)
        for y in (0.9, 4.6):
            if y < b0:
                g.box("steel_light", s * 3.55, y, 2.95, s * 3.82, y + 0.45, 3.05)
        g.box("plastic_dark", s * 3.6, -2.7, 3.4, s * 4.2, -2.4, 3.85, 0.05)
        g.box("plastic_white", s * 2.0, -8.68, 1.85, s * 3.0, -8.3, 2.35, 0.05)
        g.box("plastic_red", s * 2.3, 8.4, 2.2, s * 3.2, 8.76, 2.75, 0.05)
        for y in (-5.4, 5.4):
            arch(g, s * 3.76, y, 1.3)
            wheel(g, s * 3.8, y, 1.3, 1.0, "alloy" if seed % 2 else "steel_grey", (seed, s, y) in ((2, 1, 5.4), (4, -1, -5.4), (1, 1, -5.4)))
    g.box("steel_dark", -1.7, -8.66, 1.6, 1.7, -8.4, 2.3)
    for y, e in ((-8.75, 0.35), (8.45, 0.4)):
        g.box("plastic_dark", -3.3, y, 1.0, 3.3, y + e, 1.5, 0.08)
    g.box("paint_white", -0.8, 8.84, 1.05, 0.8, 8.9, 1.45)
    if kind == "pickup":
        g.box("plastic_dark", -3.2, 3.0, top - 0.02, 3.2, 8.2, top + 0.1)
        for s in (-1, 1):
            g.box(mat, s * 3.2, 2.8, top, s * 3.6, 8.4, top + 0.9, 0.05)
        g.box(mat, -3.4, 8.1, top - 0.2, 3.4, 8.4, top + 0.9, 0.05)
    p.collide(-3.75, -8.6, 0, 3.75, 8.7, top)
    p.collide(-3.2, f0 + 1, top, 3.2, b0 - (1 if kind == "sedan" else 0.2), 5.7)


def bus(store, name, mat, sign, seed):
    """40 long, its front door is open and one can walk along it."""
    p = kit.prop(store, name)
    g = p.ghost()
    W, F, T, L = 5.2, 2.4, 12.2, 20
    g.box("steel_dark", -W + 0.2, -L + 0.3, 1.2, W - 0.2, L - 0.3, F)
    p.collide(-W, -L, 1.0, W, L, F)
    g.box("rubber", -W + 0.2, -L + 0.4, F, W - 0.2, L - 0.4, F + 0.06)
    door = (-17.6, -13.4)
    for s in (-1, 1):
        for a, b in ((((-L, door[0]), (door[1], L)) if s < 0 else ((-L, L),))):
            g.box(mat, s * (W - 0.22), a, 1.3, s * W, b, 5.6)
            g.box("bus_white", s * (W - 0.22), a, 9.6, s * W, b, 11)
            p.collide(s * (W - 0.25), a, 1.3, s * W, b, 11)
            g.box("steel_dark", s * W, a, 5.3, s * (W + 0.05), b, 5.6)
            g.box("steel_dark", s * W, a, 1.3, s * (W + 0.05), b, 1.6)
        n = 8
        y0 = door[1] if s < 0 else -17.6
        for i in range(n + 1):
            y = y0 + (L - 0.6 - y0) * i / n
            g.box("bus_white", s * (W - 0.24), y - 0.22, 5.6, s * (W - 0.02), y + 0.22, 9.6)
            if i < n and (i * 3 + seed) % 7:
                g.box("glass_dark", s * (W - 0.16), y + 0.22, 5.6, s * (W - 0.08), y0 + (L - 0.6 - y0) * (i + 1) / n - 0.22, 9.6)
        for y in (-11.4, 11.4):
            arch(g, s * (W + 0.03), y, 1.75)
            wheel(g, s * (W + 0.1), y, 1.75, 1.3, "steel_grey", seed == 1 and s < 0)
        g.box("plastic_white", s * 3.1, -L - 0.12, 2.5, s * 4.5, -L, 3.4, 0.05)
        g.box("plastic_red", s * 3.6, L, 3.0, s * 4.5, L + 0.12, 4.2, 0.05)
        g.beam("steel_dark", (s * 4.6, -L, 9.6), (s * 5.6, -L - 1.2, 9.2), 0.12)
        g.box("plastic_dark", s * 5.3, -L - 1.4, 7.0, s * 5.9, -L - 1.1, 9.2, 0.08)
    g.box(mat, -W, -L - 0.1, 1.3, W, -L + 0.2, 5.0)  # The front, with its big glass,
    g.box("bus_white", -W, -L - 0.1, 10.0, W, -L + 0.2, T - 0.4)
    g.box("glass_dark", -W + 0.35, -L - 0.02, 5.0, W - 0.35, -L + 0.08, 10.0)
    for x in (-W, W - 0.35):
        g.box("bus_white", x, -L - 0.1, 5.0, x + 0.35, -L + 0.2, 10.0)
    p.collide(-W, -L - 0.1, 1.3, W, -L + 0.2, 11)
    g.box("steel_dark", -3.8, -L - 0.2, 10.3, 3.8, -L - 0.1, 11.5)
    g.text("glow_amber", sign, 0, -L - 0.2, 10.55, 0.95 if len(sign) < 9 else 0.72)
    g.box("steel_dark", -2.2, -L - 0.14, 1.9, 2.2, -L - 0.08, 3.6)
    g.box(mat, -W, L - 0.2, 1.3, W, L + 0.02, 6.4)  # and the back.
    g.box("bus_white", -W, L - 0.2, 9.6, W, L + 0.02, T - 0.4)
    g.box("glass_dark", -W + 0.3, L - 0.14, 6.4, W - 0.3, L - 0.04, 9.6)
    for x in (-W, W - 0.3):
        g.box("bus_white", x, L - 0.2, 6.4, x + 0.3, L + 0.02, 9.6)
    g.box("vent", -3, L, 1.9, 3, L + 0.06, 3.6)
    p.collide(-W, L - 0.2, 1.3, W, L, 11)
    for y in (-L - 0.35, L):
        g.box("plastic_dark", -W - 0.05, y, 1.0, W + 0.05, y + 0.35, 1.9, 0.08)
    g.hexa("bus_white", [(-W, -L - 0.1, 11), (W, -L - 0.1, 11), (W, L, 11), (-W, L, 11)], [(-W + 0.9, -L + 0.4, T), (W - 0.9, -L + 0.4, T), (W - 0.9, L - 0.4, T), (-W + 0.9, L - 0.4, T)])
    p.collide(-W, -L, 11, W, L, T)
    for y in (-9, 9):
        g.box("vent_white", -1.8, y - 2, T, 1.8, y + 2, T + 0.7, 0.1)
    dusty(g, -3.6, -6, 3.6, 6, T + 0.02, seed)
    # The door: two leaves folded inside, and its step.
    for y in (door[0] + 0.15, door[1] - 0.15):
        g.box("steel_dark", -W + 0.2, y - 0.1, F, -W + 1.7, y + 0.1, 9.6)
        g.box("glass_dark", -W + 0.35, y - 0.13, 5.0, -W + 1.55, y + 0.13, 9.2)
    p.box("steel_dark", -W - 0.02, door[0] + 0.3, 1.0, -W + 1.2, door[1] - 0.3, 1.35)
    # Inside: who drives, seats at both sides, bars to hold.
    seat = lambda x, y, m: (g.box(m, x - 1.0, y - 0.9, F + 1.3, x + 1.0, y + 0.8, F + 1.75, 0.1), g.box(m, x - 1.0, y + 0.55, F + 1.6, x + 1.0, y + 0.95, F + 4.4, 0.12), g.box("steel_dark", x - 0.12, y - 0.3, F, x + 0.12, y + 0.3, F + 1.3))
    seat(3.1, -15.6, "leather")
    g.rod("steel_dark", (3.1, -18.6, F + 1.4), (3.1, -17.4, F + 2.9), 0.1, sides=8)
    g.rod("rubber", (3.1, -17.45, F + 2.8), (3.1, -17.3, F + 3.0), 0.8, sides=16)
    g.box("plastic_dark", 0.6, -L + 0.2, F, W - 0.3, -18.4, F + 2.4, 0.15)
    for i in range(8):
        y = -9.4 + i * 3.6
        for x in (-3.9, -1.95, 1.95, 3.9):
            seat(x, y, "blue_cloth")
    for s in (-1, 1):
        p.collide(s * 1.0, -10.4, F, s * W, 17.2, F + 1.9)
        g.rod("steel_yellow", (s * 1.2, -11.5, 10.2), (s * 1.2, 17, 10.2), 0.08, sides=8)
        for y in (-11.5, 2, 17):
            g.rod("steel_yellow", (s * 1.2, y, F), (s * 1.2, y, 11), 0.08, sides=8)


def windows(g, x, y0, y1, z0, z1, glass="glass_dark"):
    for s in (-1, 1):
        g.box(glass, s * (x - 0.05), y0, z0, s * (x + 0.03), y1, z1)


def fire_engine(store):
    p = kit.prop(store, "FireEngine")
    g = p.ghost()
    W, M = 4.9, "fire_red"
    g.box("steel_dark", -3.6, -13.4, 1.3, 3.6, 14, 2.4)
    hull(g, M, [(-14.6, W - 0.35, 1.7, 9.0), (-14.0, W, 1.5, 9.8), (-4.6, W, 1.5, 9.9)], 0.45)  # The cabin, for six.
    g.box("bus_white", -W + 0.25, -13.8, 9.85, W - 0.25, -4.8, 10.05)
    g.mesh("glass_dark", [(-W + 0.55, -14.68, 5.6), (W - 0.55, -14.68, 5.6), (W - 0.7, -14.55, 8.6), (-W + 0.7, -14.55, 8.6)], [(0, 1, 2, 3)])
    windows(g, W, -13.2, -9.8, 5.7, 8.7)
    windows(g, W, -9.0, -5.6, 5.7, 8.7)
    for s in (-1, 1):
        for y in (-13.5, -9.4, -5.2):
            g.box("steel_dark", s * W, y - 0.04, 2.2, s * (W + 0.03), y + 0.04, 8.9)
        for y in (-10.4, -6.2):
            g.box("steel_light", s * W, y, 4.9, s * (W + 0.12), y + 0.6, 5.1)
        g.box("paint_white", s * W, -14, 3.6, s * (W + 0.03), -4.6, 4.3)
        g.box("paint_white", s * W, -4.2, 3.0, s * (W + 0.03), 14, 3.5)
        g.box("plastic_white", s * 3.0, -14.75, 2.8, s * 4.2, -14.5, 3.7, 0.05)
        for i in range(4):  # Shutters of the lockers with the tools.
            y = -3.9 + i * 4.45
            for j in range(9):
                g.box("steel_light" if j % 2 else "alloy", s * (W - 0.02), y + 0.15, 4.2 + j * 0.48, s * (W + 0.05), y + 4.2, 4.2 + j * 0.48 + 0.44)
            g.box("steel_dark", s * W, y + 1.6, 4.3, s * (W + 0.14), y + 2.8, 4.5)
        for y in (-10.6, 6.6, 10.6):
            arch(g, s * (W + 0.02), y, 1.8)
            wheel(g, s * (W + 0.1), y, 1.8, 1.4, "steel_light")
        g.beam("steel_dark", (s * 4.6, -14.2, 8.6), (s * 5.7, -15, 8.4), 0.12)
        g.box("plastic_dark", s * 5.4, -15.2, 6.4, s * 6.0, -14.9, 8.4, 0.08)
        g.box("plastic_blue", s * 1.0, -12.6, 10.05, s * 3.9, -11.6, 10.75, 0.1)
    g.box(M, -W, -4.2, 2.2, W, 11.9, 8.8, 0.1)
    for s in (-1, 1):  # Its back: a locker for the pump and the reel, between two columns.
        g.box(M, s * 2.5, 11.9, 2.2, s * W, 14, 8.8, 0.06)
    g.box(M, -2.5, 11.9, 7.9, 2.5, 14, 8.8)
    g.box(M, -2.5, 11.9, 2.2, 2.5, 14, 2.9)
    g.box("steel_light", -W - 0.05, -4.6, 1.6, W + 0.05, -4.2, 9.2)
    g.box("plate", -W + 0.1, -4.2, 8.8, W - 0.1, 14, 8.95)
    g.box("steel_dark", -2.4, -14.72, 2.2, 2.4, -14.5, 4.9)
    g.text("paint_white", "FIRE", 0, -14.64, 5.0, 0.7)
    for a in (90, -90):
        g.to(0, 0, 0, a).text("paint_white", "FIRE  RESCUE", 5.0 if a > 0 else -5.0, -W - 0.06, 9.0 - 0.78, 0.55)
    for z, y in ((1.5, -15.3), (1.5, 14)):
        g.box("steel_light", -W - 0.05, y, z - 0.2, W + 0.05, y + 0.8, z + 0.7, 0.1)
    for s in (-1, 1):  # The ladder, on its cradle.
        g.box("steel_light", s * 1.5 - 0.12, -12, 11.3, s * 1.5 + 0.12, 15.4, 11.9)
    for i in range(22):
        g.rod("steel_light", (-1.5, -11.4 + i * 1.25, 11.6), (1.5, -11.4 + i * 1.25, 11.6), 0.09, sides=6)
    g.drum("steel_red", 0, 9.5, 8.95, 1.9, 1.5, 18, solid=False)
    g.box("steel_red", -1.9, 8.6, 10.4, 1.9, 10.4, 11.3, 0.1)
    g.box("steel_dark", -1.7, -4.9, 10.05, 1.7, -4.5, 11.3)
    g.box("steel_dark", -1.5, -4.9, 9.8, 1.5, -4.5, 10.1)
    back = 14
    g.box("steel_dark", -2.5, 11.9, 2.9, 2.5, 11.96, 7.9)
    g.rod("steel_dark", (-1.75, 13.1, 4.5), (1.75, 13.1, 4.5), 0.18, sides=8)  # The reel lies across, with its hose around.
    g.rod("linen", (-1.35, 13.1, 4.5), (1.35, 13.1, 4.5), 0.78, sides=18)
    for i in range(7):
        g.rod("linen", (-1.33 + i * 0.38, 13.1, 4.5), (-1.33 + i * 0.38 + 0.34, 13.1, 4.5), 0.84 + i % 2 * 0.05, sides=18)
    for s in (-1, 1):
        g.rod("steel_red", (s * 1.4, 13.1, 4.5), (s * 1.52, 13.1, 4.5), 1.08, sides=20)
        g.box("steel_dark", s * 1.75, 12.9, 2.9, s * 1.95, 13.3, 4.7)
    g.box("steel_slate", -2.45, 12.0, 5.95, 2.45, 13.3, 6.1)  # Over it, the panel of the pump.
    g.box("alloy", -2.3, 12.0, 6.15, 2.3, 12.4, 7.75)
    for i, x in enumerate((-1.6, -0.55, 0.5)):
        g.rod("steel_dark", (x, 12.4, 7.15), (x, 12.5, 7.15), 0.36, sides=14)
        g.rod("plastic_white", (x, 12.5, 7.15), (x, 12.53, 7.15), 0.29, sides=14)
    for x in (-1.7, -0.9, -0.1, 0.7, 1.5):
        g.rod("steel_red", (x, 12.4, 6.45), (x, 12.7, 6.45), 0.13, sides=8)
    for i in range(3):  # Its shutter, up.
        g.box("alloy", -2.45, back - 0.35, 7.9 - 0.34 * (i + 1), 2.45, back - 0.2, 7.9 - 0.34 * i - 0.04)
    for s in (-1, 1):
        for z, m in ((3.0, "plastic_red"), (3.75, "plastic_orange"), (4.5, "plastic_white")):  # Lights, one over the other,
            g.box("steel_dark", s * 4.0, back, z - 0.04, s * 4.72, back + 0.06, z + 0.66)
            g.box(m, s * 4.06, back + 0.06, z + 0.02, s * 4.66, back + 0.14, z + 0.6, 0.04)
        g.box("plastic_blue", s * 4.0, back, 8.0, s * 4.7, back + 0.2, 8.5, 0.05)
        for i in range(6):  # and stripes, to be seen from behind.
            z = 5.4 + i * 0.42
            g.hexa("steel_yellow" if i % 2 else "paint_white", [(s * 2.7, back, z), (s * 4.7, back, z - 0.5), (s * 4.7, back + 0.03, z - 0.5), (s * 2.7, back + 0.03, z)][:: s], [(s * 2.7, back, z + 0.4), (s * 4.7, back, z - 0.1), (s * 4.7, back + 0.03, z - 0.1), (s * 2.7, back + 0.03, z + 0.4)][:: s])
        g.pipe("steel_light", [(s * 2.62, back, 3.2), (s * 2.62, back + 0.3, 3.2), (s * 2.62, back + 0.3, 6.8), (s * 2.62, back, 6.8)], 0.07, 6)
        g.box("steel_dark", s * 2.9, back + 0.8, 1.35, s * 3.3, back + 1.05, 1.75)
        g.box("steel_yellow", s * 3.6, back + 0.8, 1.45, s * 4.8, back + 0.84, 2.0)
        g.box("steel_yellow", s * 3.6, -15.34, 1.45, s * 4.8, -15.3, 2.0)
        g.box("steel_dark", s * 2.9, -14.78, 2.7, s * 4.3, -14.5, 3.8, 0.04)
        g.box("plastic_orange", s * 4.3, -14.7, 2.9, s * 4.65, -14.4, 3.6, 0.04)
    g.box("plate", -W, back, 2.18, W, back + 0.8, 2.26)
    for y, a in ((back + 0.82, 180), (-15.32, 0)):  # The plates.
        q = g.to(0, y, 1.72, a)
        q.box("plastic_white", -0.95, -0.05, -0.3, 0.95, 0, 0.3)
        q.text("paint_black", "FD 0271", 0, -0.06, -0.16, 0.36)
    for z in (2.7, 3.2, 3.7, 4.2):
        g.box("steel_light", -2.1, -14.76, z, 2.1, -14.72, z + 0.16)
    p.collide(-W, -14.6, 0, W, 14.3, 10)
    p.collide(-1.7, -12, 10, 1.7, 15.4, 12)


def ambulance(store):
    p = kit.prop(store, "Ambulance")
    g = p.ghost()
    W, M = 4.2, "bus_white"
    g.box("steel_dark", -3.2, -9.6, 1.1, 3.2, 10.4, 2.0)
    hull(g, M, [(-10.6, W - 0.6, 1.5, 4.0), (-10.0, W - 0.25, 1.3, 4.6), (-7.0, W - 0.1, 1.2, 5.3), (-2.2, W - 0.1, 1.2, 5.4)], 0.3)
    low = [(-3.8, -7.0, 5.3), (3.8, -7.0, 5.3), (3.8, -2.2, 5.4), (-3.8, -2.2, 5.4)]
    high = [(-3.3, -4.8, 8.2), (3.3, -4.8, 8.2), (3.3, -2.2, 8.2), (-3.3, -2.2, 8.2)]
    g.mesh("glass_dark", low + high, kit.BOX)
    g.box(M, -3.4, -5.0, 8.1, 3.4, -2.2, 8.5, 0.1)
    # The box: open at the back, with its stretcher inside.
    for s in (-1, 1):
        p.box(M, s * (W - 0.2), -2.2, 1.8, s * W, 10.4, 9.8)
        g.box("plastic_orange", s * W, -2.2, 4.4, s * (W + 0.03), 10.4, 5.3)
        g.box("car_blue", s * W, -2.2, 5.45, s * (W + 0.03), 10.4, 5.75)
        g.box("plastic_blue", s * 0.6, -4.4, 8.5, s * 2.8, -3.6, 9.1, 0.1)
        for y in (-6.6, 6.4):
            arch(g, s * (W + 0.02), y, 1.5)
            wheel(g, s * (W + 0.08), y, 1.5, 1.1, "steel_light")
        g.box("plastic_white", s * 2.4, -10.68, 2.6, s * 3.4, -10.3, 3.3, 0.05)
        g.box("plastic_dark", s * 3.55, -6.6, 5.6, s * 4.7, -6.3, 6.6, 0.05)
        q = g.to(s * (W - 0.05), 10.4, 0, s * 105 - (0 if s > 0 else 0))  # Its doors, open.
        x = -1 if s > 0 else 1
        q.box(M, 0, -0.08, 2.0, x * 3.9, 0.08, 9.6)
        q.box("glass_dark", x * 0.8, -0.1, 6.2, x * 3.2, 0.1, 8.6)
    p.box(M, -W, -2.2, 9.6, W, 10.4, 9.9)
    p.box(M, -W, -2.3, 1.8, W, -2.1, 9.8)
    p.box("epoxy_white", -W + 0.2, -2.1, 1.8, W - 0.2, 10.4, 2.1)
    g.box("steel_white", -W + 0.2, -1.8, 5.8, -W + 1.6, 8.5, 9.2)
    g.box("steel_white", W - 1.8, -1.8, 2.1, W - 0.2, 8.6, 3.6)
    for x in (-1.6, 0.6):
        g.box("steel_light", x - 0.1, 0, 2.1, x + 0.1, 7, 3.6)
    g.box("linen", -2.0, -0.4, 3.6, 1.0, 7.4, 4.1, 0.15)
    g.box("glow_cold", -0.8, 1, 9.5, 0.8, 7, 9.6)
    p.light(0, 5, 8.6, (0.9, 0.97, 1), 0.4, 14)
    for a in (90, -90):
        g.to(0, 0, 0, a).text("steel_navy", "AMBULANCE", 4.2 if a > 0 else -4.2, -W, 7.4, 1.1)
    g.box("plastic_dark", -W + 0.2, -10.95, 1.1, W - 0.2, -10.5, 1.9, 0.08)
    g.box("steel_dark", -W, 10.4, 1.2, W, 11.2, 1.7)
    p.collide(-W + 0.2, -10.6, 0, W - 0.2, -2.2, 8.2)
    p.collide(-W, -2.2, 0, W, 10.4, 2.1)


def forklift(store):
    p = kit.prop(store, "Forklift")  # 11 long with its forks: they are at -y.
    g = p.ghost()
    g.box("steel_yellow", -1.9, -1.6, 0.8, 1.9, 4.0, 3.0, 0.2)
    g.box("steel_dark", -2.0, 2.6, 0.7, 2.0, 4.4, 3.8, 0.3)
    g.box("leather", -0.9, 0.7, 3.0, 0.9, 2.3, 3.4, 0.1)
    g.box("leather", -0.9, 2.1, 3.3, 0.9, 2.5, 5.0, 0.12)
    g.rod("steel_dark", (0, -1.2, 3.0), (0, -0.4, 4.4), 0.09, sides=8)
    g.rod("rubber", (0, -0.45, 4.3), (0, -0.35, 4.5), 0.6, sides=14)
    for s in (-1, 1):
        for a, b in (((s * 1.8, -1.5, 3.0), (s * 1.6, -1.1, 7.8)), ((s * 1.8, 3.8, 3.4), (s * 1.6, 3.0, 7.8))):
            g.beam("steel_dark", a, b, 0.22)
        g.box("steel_dark", s * 1.1 - 0.18, -2.3, 0.3, s * 1.1 + 0.18, -1.8, 8.6)
        g.box("steel_light", s * 0.9 - 0.28, -6.2, 0.35, s * 0.9 + 0.28, -2.3, 0.55)
        g.box("steel_light", s * 0.9 - 0.28, -2.6, 0.35, s * 0.9 + 0.28, -2.3, 3.0)
        for y, r in ((-0.9, 1.05), (3.0, 0.85)):
            wheel(g, s * 2.15, y, r, 0.8, "steel_yellow")
    for z in (0.8, 2.6):
        g.box("steel_dark", -1.6, -2.45, z, 1.6, -2.2, z + 0.35)
    g.box("steel_dark", -1.3, -2.3, 8.3, 1.3, -1.8, 8.6)
    for s in (-1, 1):  # Its roof: two rails on the posts, and the bars.
        g.box("steel_dark", s * 1.6 - 0.11, -1.15, 7.66, s * 1.6 + 0.11, 3.1, 7.8)
    for i in range(6):
        g.box("steel_dark", -1.7, -1.1 + i * 0.8, 7.75, 1.7, -0.9 + i * 0.8, 7.9)
    g.box("plastic_orange", -0.3, 3.0, 7.9, 0.3, 3.5, 8.4, 0.08)
    p.collide(-2.1, -2.4, 0, 2.1, 4.4, 7.8)
    p.collide(-1.2, -6.2, 0.2, 1.2, -2.4, 0.6)


def charred(store, name):
    """The same one after it burnt: no glass, no paint."""
    new = f"{name} calcinado"
    if new in store.props:
        return new
    old, solids = store.props[name], {}
    for mat, group in old["solids"].items():
        if mat.startswith(("glass", "glow")) or mat == "road_dust":
            continue
        to = "burnt_dark" if mat in ("rubber", "plastic_dark", "steel_dark", "leather", "blue_cloth") else "burnt"
        solids.setdefault(to, []).extend(group)
    store.props[new] = {**old, "solids": solids, "lights": []}
    return new


def props(store):
    if "Forklift" in store.props:
        return
    for i, (name, mat, kind) in enumerate((("Car0", "car_white", "sedan"), ("Car1", "car_red", "sedan"), ("Car2", "car_blue", "sedan"), ("Car3", "car_green", "sedan"), ("Car4", "car_tan", "sedan"), ("Wagon0", "car_blue", "wagon"), ("Wagon1", "car_white", "wagon"), ("Pickup0", "car_red", "pickup"))):
        car(store, name, mat, kind, i)
    bus(store, "Bus0", "bus_yellow", "EVACUATION", 0)
    bus(store, "Bus1", "car_green", "SPECIAL", 1)
    fire_engine(store)
    ambulance(store)
    forklift(store)


def show(k):
    props(k.store)
    for i, n in enumerate(CARS):
        k.put(n, i * 11, 0, 0, 0)
    for i, n in enumerate(("Bus0", "Bus1", "FireEngine", "Ambulance", "Forklift")):
        k.put(n, i * 18, 40, 0, 0)
    k.put(charred(k.store, "Bus0"), 95, 40)
