"""The machines of all the factories: props that are put many times. They stand on z = 0 and, unless it is said, who works with them is at -y."""

import math

import numpy as np

import base  # noqa: F401
import kit
import parts
import shapes


def legs(g, mat, x, y, h, w=0.4):
    for a in (-x, x):
        for b in (-y, y):
            g.box(mat, a - w / 2, b - w / 2, 0, a + w / 2, b + w / 2, h)


def wheel(g, mat, x, y, z, r, axis="x", spokes=3, w=0.09):
    """A hand wheel: x says that its axle is along x."""
    n = 14
    at = lambda a: {"x": (x, y + math.cos(a) * r, z + math.sin(a) * r), "y": (x + math.cos(a) * r, y, z + math.sin(a) * r), "z": (x + math.cos(a) * r, y + math.sin(a) * r, z)}[axis]
    for i in range(n):
        g.rod(mat, at(2 * math.pi * i / n), at(2 * math.pi * (i + 1) / n), w, sides=5, caps=False)
    for i in range(spokes):
        g.rod(mat, at(math.pi * i / spokes), at(math.pi * i / spokes + math.pi), w * 0.8, sides=5)


def motor(g, x, y, z, r=0.8, long=2.2, axis="x", mat="machine_blue"):
    d = np.array({"x": (1, 0, 0), "y": (0, 1, 0)}[axis], float)
    c = np.array((x, y, z), float)
    g.rod(mat, c - d * long / 2, c + d * long / 2, r, sides=14)
    g.rod("steel_dark", c - d * (long / 2 + 0.3), c - d * long / 2, r * 0.8, sides=14)
    g.rod("bed_steel", c + d * long / 2, c + d * (long / 2 + 0.7), r * 0.25, sides=8)
    g.box(mat, x - r * 0.8, y - r * 0.8, z - r * 1.15, x + r * 0.8, y + r * 0.8, z - r * 0.6)
    g.box("machine_grey", x - r * 0.45, y - r * 0.45, z + r * 0.8, x + r * 0.45, y + r * 0.45, z + r * 1.35)


def console(g, x, y, z=0, mat="machine_grey", yaw=0):
    """A box with buttons, on a foot."""
    q = g.to(x, y, z, yaw)
    q.box(mat, -0.2, -0.2, 0, 0.2, 0.2, 3)
    q.hexa(mat, [(-0.8, -0.6, 3), (0.8, -0.6, 3), (0.8, 0.5, 3), (-0.8, 0.5, 3)], [(-0.8, -0.3, 4), (0.8, -0.3, 4), (0.8, 0.5, 4.6), (-0.8, 0.5, 4.6)])
    for i, m in enumerate(("plastic_red", "first_aid", "steel_dark", "plastic_dark")):
        a = -0.5 + i * 0.34
        q.rod(m, (a, 0.05, 4.2), (a, -0.05, 4.42), 0.11, sides=8)


def flow(store):
    """What carries things: belts, rollers, buckets."""
    for name, long in (("Belt20", 20), ("Belt10", 10)):
        p = kit.prop(store, name)  # Along x, 3 wide; the belt is at 3.2
        g = p.ghost()
        a = long / 2
        for s in (-1, 1):
            g.box("machine_grey", -a, s * 1.55 - 0.12, 2.4, a, s * 1.55 + 0.12, 3.3)
        g.box("belt", -a, -1.4, 3.05, a, 1.4, 3.2)
        g.box("belt", -a, -1.4, 2.3, a, 1.4, 2.38)
        for x in (-a, a):
            g.rod("steel_dark", (x, -1.4, 2.76), (x, 1.4, 2.76), 0.44, sides=10)
        for i in range(int(long // 5) + 1):
            x = -a + 0.8 + (long - 1.6) * i / (long // 5)
            for s in (-1, 1):
                g.box("machine_grey", x - 0.15, s * 1.5 - 0.15, 0, x + 0.15, s * 1.5 + 0.15, 2.5)
            g.box("machine_grey", x - 0.1, -1.5, 1.0, x + 0.1, 1.5, 1.25)
        p.collide(-a, -1.6, 0, a, 1.6, 3.2)
    p = kit.prop(store, "Rollers20")  # Along x, 4 wide, its rollers at 2.6
    g = p.ghost()
    for s in (-1, 1):
        g.box("machine_yellow", -10, s * 2.1 - 0.15, 1.9, 10, s * 2.1 + 0.15, 2.7)
        for x in (-9, -3, 3, 9):
            g.box("machine_grey", x - 0.2, s * 2.1 - 0.2, 0, x + 0.2, s * 2.1 + 0.2, 1.9)
    for i in range(20):
        g.rod("bed_steel", (-9.5 + i, -1.95, 2.35), (-9.5 + i, 1.95, 2.35), 0.27, sides=7, caps=False)
    p.collide(-10, -2.2, 0, 10, 2.2, 2.6)


def tools(store):
    """Machines that cut, press and bend."""
    p = kit.prop(store, "Press")  # A stamping press: 9 x 7, 21 high
    g = p.ghost()
    for x in (-3.9, 3.9):
        for y in (-2.4, 2.4):
            g.box("machine_green", x - 0.9, y - 0.9, 0, x + 0.9, y + 0.9, 15.5, 0.12)
    g.box("machine_green", -5.2, -3.6, 15, 5.2, 3.6, 20.4, 0.25)
    g.box("machine_green", -5.0, -3.4, 0, 5.0, 3.4, 3.6, 0.2)
    g.box("bed_steel", -3, -2.6, 3.6, 3, 2.6, 4.6)
    g.box("bed_steel", -3, -2.6, 8.2, 3, 2.6, 9.2)
    g.box("machine_green", -2.9, -2.4, 9.2, 2.9, 2.4, 12.6, 0.15)
    for x in (-1.6, 1.6):
        g.rod("bright", (x, 0, 12.6), (x, 0, 15.2), 0.6, sides=12)
    g.rod("machine_yellow", (-5.2, 0, 17.6), (-6.6, 0, 17.6), 2.6, sides=22)
    g.rod("steel_dark", (-6.6, 0, 17.6), (-6.8, 0, 17.6), 0.8, sides=12)
    motor(g, 2.6, 1.2, 21.4, 0.9, 2.6)
    for x in (-3.1, 3.1):
        g.box("machine_yellow", x - 0.06, -3.4, 4.6, x + 0.06, -3.3, 9)
    g.box("machine_grey", 4.4, -2.2, 5.4, 6.2, 0.4, 9.2)
    for i in range(6):
        g.rod(("plastic_red", "first_aid", "steel_dark")[i % 3], (6.2, -1.7 + 0.6 * (i % 3), 8.3 - 0.8 * (i // 3)), (6.36, -1.7 + 0.6 * (i % 3), 8.3 - 0.8 * (i // 3)), 0.17, sides=8)
    p.collide(-5.2, -3.6, 0, 5.2, 3.6, 4.6)
    p.collide(-5.2, -3.6, 8.2, 5.2, 3.6, 20.4)
    for x in (-3.9, 3.9):
        p.collide(x - 1, -3.4, 4.6, x + 1, 3.4, 8.2)
    p = kit.prop(store, "PunchPress")  # Smaller: 5 x 5, 10 high
    g = p.ghost()
    g.box("machine_blue", -2.2, 0, 0, 2.2, 2.6, 9.4, 0.15)
    g.box("machine_blue", -2.2, -2.6, 0, 2.2, 0, 3.4, 0.12)
    g.box("machine_blue", -1.9, -2.6, 6.4, 1.9, 0, 9.4, 0.15)
    g.box("bed_steel", -1.8, -2.4, 3.4, 1.8, -0.1, 3.8)
    g.box("bed_steel", -0.8, -2.0, 5.0, 0.8, -0.6, 6.4)
    g.rod("machine_yellow", (2.2, 1.2, 7.4), (3.0, 1.2, 7.4), 1.7, sides=18)
    g.box("machine_grey", -2.9, -1.4, 4.6, -2.2, 0.4, 7)
    p.collide(-2.9, -2.6, 0, 3, 2.6, 9.4)
    p = kit.prop(store, "BigLathe")  # 16 long
    g = p.ghost()
    g.box("machine_green", -8, -1.6, 0, -4.6, 1.8, 6, 0.15)
    g.box("machine_green", 5.6, -1.4, 0, 7.8, 1.6, 2.6, 0.12)
    g.box("bed_steel", -4.6, -1.2, 1.9, 7.6, 1.2, 3.0)
    g.box("machine_green", -4.6, -0.9, 0.6, 5.6, 0.9, 1.9)
    g.box("machine_green", 5.4, -0.9, 3.0, 7.4, 0.9, 5.4, 0.12)
    g.rod("bright", (-4.6, 0, 4.5), (-3.8, 0, 4.5), 1.2, sides=16)
    g.rod("rust", (-3.8, 0, 4.5), (5.2, 0, 4.5), 0.55, sides=12)
    g.rod("bright", (5.0, 0, 4.5), (5.6, 0, 4.5), 0.3, 0.3, 8)
    g.box("machine_green", 0, -1.9, 3.0, 2.2, 1.5, 3.9, 0.08)
    g.box("bed_steel", 0.6, -1.2, 3.9, 1.6, -0.3, 4.6)
    wheel(g, "bright", 1.1, -2.1, 2.6, 0.6, "y")
    wheel(g, "bright", 7.6, 0, 4.4, 0.6, "x")
    for i in range(3):
        g.rod("steel_dark", (-7.2 + i * 0.9, -1.6, 4.8), (-7.2 + i * 0.9, -2.1, 4.8), 0.18, sides=8)
    p.collide(-8, -1.7, 0, -3.8, 1.8, 6)
    p.collide(-3.8, -1.7, 0, 7.8, 1.6, 4.2)
    p = kit.prop(store, "Mill")  # Of milling: 6 x 6
    g = p.ghost()
    g.box("machine_grey", -1.4, 0.4, 0, 1.4, 2.8, 9, 0.15)
    g.box("machine_grey", -2, -2.6, 0, 2, 2.8, 1.1, 0.12)
    g.box("machine_grey", -1.1, -1.8, 1.1, 1.1, 0.4, 3.6)
    g.box("bed_steel", -3.4, -2.2, 3.6, 3.4, 0.1, 4.3)
    g.box("machine_grey", -1.2, -2.2, 7.0, 1.2, 0.6, 9.4, 0.15)
    g.rod("bright", (0, -1.4, 5.0), (0, -1.4, 7.0), 0.45, 0.6, 12)
    motor(g, 0, 1.6, 10.2, 0.8, 2, "y", "machine_grey")
    wheel(g, "bright", -3.7, -1, 3.9, 0.7, "x")
    wheel(g, "bright", 0, -2.5, 2.6, 0.6, "y")
    g.box("machine_grey", 1.4, 0.6, 5, 2.2, 2.2, 7.6)
    p.collide(-2, -2.6, 0, 2, 2.8, 9.4)
    p.collide(-3.4, -2.2, 3, 3.4, 0.1, 4.3)
    p = kit.prop(store, "Robot")  # An arm on its base, folded towards -y
    g = p.ghost()
    g.box("steel_dark", -1.8, -1.8, 0, 1.8, 1.8, 0.8)
    g.rod("machine_orange", (0, 0, 0.8), (0, 0, 2.6), 1.5, 1.3, 16)
    g.box("machine_orange", -1.2, -0.9, 2.4, 1.2, 0.9, 4.4, 0.2)
    g.beam("machine_orange", (0, 0, 3.8), (0, 1.6, 9.2), 1.3, 1.5)
    g.rod("steel_dark", (-1.1, 0, 3.8), (1.1, 0, 3.8), 0.95, sides=14)
    g.rod("steel_dark", (-1.0, 1.6, 9.2), (1.0, 1.6, 9.2), 0.95, sides=14)
    g.beam("machine_orange", (0, 2.6, 9.7), (0, -4.6, 8.4), 1.1, 1.2)
    g.rod("steel_dark", (0, -4.4, 8.4), (0, -5.4, 7.6), 0.55, sides=10)
    g.beam("bed_steel", (0, -5.3, 7.8), (0, -5.9, 5.8), 0.5)
    g.pipe("rubber", [(0.7, 0.9, 5), (0.9, 2.6, 9.4), (0.8, 0, 10.2), (0.6, -4.2, 9.2)], 0.14, 6)
    p.collide(-1.8, -1.8, 0, 1.8, 2, 9)
    p = kit.prop(store, "Welder")  # On wheels, with its bottles
    g = p.ghost()
    g.box("machine_red", -1.1, -1.4, 0.5, 1.1, 0.9, 3.4, 0.12)
    for x in (-0.55, 0.55):
        g.lathe("steel_dark" if x < 0 else "machine_grey", x, 1.6, [(0, 0.4), (0.45, 0.45), (0.45, 3.9), (0.2, 4.5), (0.2, 4.9), (0, 4.9)], 10)
    g.box("steel_dark", -1.1, 0.9, 0.3, 1.1, 2.1, 0.5)
    for x in (-1.2, 1.2):
        g.rod("rubber", (x - 0.12, 1.4, 0.5), (x + 0.12, 1.4, 0.5), 0.5, sides=10)
        g.rod("rubber", (x - 0.12, -1, 0.25), (x + 0.12, -1, 0.25), 0.25, sides=8)
    g.pipe("rubber", [(0.7, -1.4, 1.2), (0.9, -2.0, 0.1), (2.4, -2.3, 0.1), (3.2, -1.2, 0.1)], 0.1, 5)
    p.collide(-1.2, -1.4, 0, 1.2, 2.1, 4.6)


def power(store):
    """What makes steam, air and current."""
    p = kit.prop(store, "Boiler")  # Lying: 20 long, its doors at -x; 9 across
    g = p.ghost()
    for x in (-6, 6):
        p.box("concrete_old", x - 1, -3.6, 0, x + 1, 3.6, 2.4)
    g.rod("machine_green", (-9, 0, 5.6), (9, 0, 5.6), 4.1, sides=26)
    for x in (-9, -3, 3, 9):
        g.rod("bed_steel", (x - 0.25, 0, 5.6), (x + 0.25, 0, 5.6), 4.25, sides=26)
    for x, s in ((-9.25, -1), (9.25, 1)):
        g.rod("iron_old", (x, 0, 5.6), (x + s * 0.5, 0, 5.6), 3.9, sides=26)
    for y in (-1.7, 1.7):
        g.rod("iron_brown", (-9.7, y, 4.6), (-10.3, y, 4.6), 1.35, sides=16)
        g.rod("steel_dark", (-10.3, y, 4.6), (-10.45, y, 4.6), 0.5, sides=10)
    for i in range(3):
        g.rod("bright", (-9.72, -1 + i, 7.8), (-9.95, -1 + i, 7.8), 0.42, sides=12)
        g.rod("paint_white", (-9.95, -1 + i, 7.8), (-9.98, -1 + i, 7.8), 0.34, sides=12)
    g.rod("pipe_grey", (3, 0, 9.4), (3, 0, 11.6), 0.9, sides=12)
    g.rod("pipe_red", (-3, 0, 9.4), (-3, 0, 11.45), 0.6, sides=10)
    wheel(g, "pipe_red", -3, 0, 11.4, 0.8, "z")
    g.box("deck", -8, 4.2, 5.6, 8, 6.2, 5.8)
    for x in (-7.8, 0, 7.8):
        g.box("girder", x - 0.15, 5.9, 0, x + 0.15, 6.1, 5.6)
    p.collide(-9.6, -3.9, 0, 9.6, 3.9, 9.4)
    p = kit.prop(store, "Compressor")  # 10 x 5
    g = p.ghost()
    g.box("machine_grey", -5, -2.2, 0, 5, 2.2, 0.7)
    g.rod("machine_blue", (-4.4, 0, 2.7), (2.4, 0, 2.7), 1.9, sides=18)
    motor(g, -1.6, 0, 6.0, 0.9, 2.4)
    g.box("machine_blue", 0.4, -1.1, 4.4, 2.4, 1.1, 6.9, 0.12)
    for y in (-0.5, 0.5):
        g.rod("machine_grey", (1.4, y, 6.9), (1.4, y, 8.1), 0.5, sides=10)
    g.rod("machine_red", (0.1, 0, 5.9), (0.3, 0, 5.9), 1.4, sides=16)
    g.box("machine_grey", 3, -1.8, 0.7, 4.8, 1.8, 6.4, 0.1)
    g.pipe("pipe_grey", [(-3.6, 0, 4.4), (-3.6, 0, 8), (-3.6, 2, 8)], 0.3, 8)
    p.collide(-5, -2.2, 0, 5, 2.2, 7)
    p = kit.prop(store, "Cabinets")  # Of electricity: 9 x 2.4, its back at y = 0
    g = p.ghost()
    for i in range(3):
        x = -4.5 + i * 3
        g.box("machine_grey", x + 0.03, -2.4, 0, x + 2.97, 0, 8.6, 0.06)
        g.box("machine_grey", x + 0.2, -2.5, 0.6, x + 2.8, -2.4, 8.2)
        g.box("steel_dark", x + 2.4, -2.62, 3.8, x + 2.6, -2.5, 5)
        for j in range(4):
            g.rod(("enamel_off", "beige_dark", "first_aid", "beige")[(i + j) % 4], (x + 0.7 + j * 0.45, -2.5, 6.9), (x + 0.7 + j * 0.45, -2.6, 6.9), 0.13, sides=8)
        g.box("crt", x + 0.6, -2.56, 5.4, x + 1.8, -2.5, 6.3)
        g.box("plate_yellow", x + 1.0, -2.53, 1.6, x + 1.9, -2.5, 2.5)
    p.collide(-4.5, -2.5, 0, 4.5, 0, 8.6)
    p = kit.prop(store, "CabinetOpen")  # One, looted: 3 x 2.4
    g = p.ghost()
    for a, b, c, d in ((-1.5, -2.4, -1.35, 0), (1.35, -2.4, 1.5, 0), (-1.5, -0.15, 1.5, 0)):
        g.box("machine_grey", a, b, 0, c, d, 8.6)
    g.box("machine_grey", -1.5, -2.4, 8.4, 1.5, 0, 8.6)
    g.box("machine_grey", -1.5, -2.4, 0, 1.5, 0, 0.2)
    g.to(1.45, -2.4, 0, -105).box("machine_grey", -2.9, -0.06, 0.2, 0, 0.06, 8.4)
    g.box("bed_steel", -1.2, -0.4, 0.8, 1.2, -0.15, 7.9)
    for i in range(5):
        g.box("beige_dark", -1, -0.9, 1.4 + i * 1.3, 0.2 + (i % 3) * 0.4, -0.4, 2.2 + i * 1.3)
        g.pipe(("pipe_red", "pipe_blue", "pipe_yellow")[i % 3], [(-0.9 + i * 0.4, -0.7, 1.6 + i), (-0.8 + i * 0.35, -1.6, 1.0 + i * 0.6), (-0.7 + i * 0.3, -2.4 - 0.3 * i, 0.12)], 0.07, 5)
    p.collide(-1.5, -2.4, 0, 1.5, 0, 8.6)
    p = kit.prop(store, "Pump")  # 6 x 3
    g = p.ghost()
    g.box("concrete_old", -3, -1.5, 0, 3, 1.5, 0.8)
    motor(g, -1.3, 0, 2.2, 0.95, 2.4)
    g.box("machine_blue", -2, -0.7, 0.8, -0.6, 0.7, 1.5)
    g.rod("bed_steel", (-0.4, 0, 2.2), (1, 0, 2.2), 0.2, sides=8)
    g.rod("pipe_blue", (0.9, 0, 2.2), (2.1, 0, 2.2), 1.35, sides=16)
    g.rod("pipe_blue", (1.5, 0, 3.2), (1.5, 0, 5), 0.55, sides=10)
    g.rod("bed_steel", (1.5, 0, 4.9), (1.5, 0, 5.15), 0.85, sides=12)
    g.rod("pipe_blue", (2.1, 0, 2.2), (3.3, 0, 2.2), 0.6, sides=10)
    p.collide(-3, -1.5, 0, 3, 1.5, 3.6)
    p = kit.prop(store, "Transformer")  # 11 x 8, 12 high
    g = p.ghost()
    p.box("concrete_old", -6, -4.4, -0.5, 6, 4.4, 0.7)
    p.box("tank_green", -4, -2, 0.7, 4, 2, 7.4, 0.15)
    for s in (-1, 1):
        for i in range(9):
            g.box("tank_green", -3.7 + i * 0.85, s * 2, 1.4, -3.5 + i * 0.85, s * 3.7, 6.8)
        g.rod("tank_green", (-3.8, s * 3, 6.6), (3.5, s * 3, 6.6), 0.25, sides=8)
    for x in (-2.4, 0, 2.4):
        for i in range(5):
            g.rod("ceramic", (x, 0, 7.4 + i * 0.65), (x, 0, 7.8 + i * 0.65), 0.55 - i * 0.05, sides=12)
        g.rod("copper", (x, 0, 7.4), (x, 0, 11.4), 0.18, sides=8)
    g.rod("tank_green", (-5.2, 1.2, 8.6), (5.2, 1.2, 8.6), 0.9, sides=14)
    for x in (-4, 4):
        g.box("tank_green", x - 0.2, 1, 7, x + 0.2, 1.4, 8.2)
    p.collide(-4, -3.7, 0.7, 4, 3.7, 7.4)


def goods(store):
    """What was made, or was going to be."""
    p = kit.prop(store, "SackPallet")
    for y in (-1.9, 0, 1.9):
        p.box("wood_old", -2.4, y - 0.18, 0, 2.4, y + 0.18, 0.45, solid=False)
    for i in range(6):
        p.box("wood_light", -2.4 + i * 0.86, -2.1, 0.45, -1.9 + i * 0.86, 2.1, 0.6, solid=False)
    rng = np.random.default_rng(2)
    for j in range(5):
        for a in range(2):
            for b in range(3):
                if j == 4 and (a, b) in ((0, 0), (1, 2)):
                    continue
                x, y = -1.15 + a * 2.3 + rng.uniform(-0.1, 0.1), -1.35 + b * 1.35 + rng.uniform(-0.08, 0.08)
                p.box("sack", x - 1.13, y - 0.66, 0.6 + j * 0.62, x + 1.13, y + 0.66, 1.26 + j * 0.62, 0.24, solid=False)
    p.collide(-2.4, -2.1, 0, 2.4, 2.1, 3.7)
    p = kit.prop(store, "BoxPallet")
    for y in (-1.9, 0, 1.9):
        p.box("wood_old", -2.4, y - 0.18, 0, 2.4, y + 0.18, 0.45, solid=False)
    p.box("wood_light", -2.4, -2.1, 0.45, 2.4, 2.1, 0.6, solid=False)
    for j in range(4):
        for a in range(3):
            for b in range(2):
                if j == 3 and (a, b) in ((0, 1), (2, 0)):
                    continue
                x, y = -1.55 + a * 1.55, -1.0 + b * 2.0
                p.box("card" if (a + b + j) % 3 else "paper_old", x - 0.75, y - 0.96, 0.6 + j * 1.3, x + 0.75, y + 0.96, 1.87 + j * 1.3, 0.04, solid=False)
    p.collide(-2.4, -2.1, 0, 2.4, 2.1, 5.6)
    p = kit.prop(store, "DrumPallet")
    for y in (-1.9, 0, 1.9):
        p.box("wood_old", -2.4, y - 0.18, 0, 2.4, y + 0.18, 0.45, solid=False)
    p.box("wood_light", -2.4, -2.1, 0.45, 2.4, 2.1, 0.6, solid=False)
    for i, (x, y) in enumerate(((-1.2, -1.05), (1.2, -1.05), (-1.2, 1.05), (1.2, 1.05))):
        p.lathe(("machine_blue", "machine_blue", "rust", "machine_blue")[i], x, y, [(0, 0.6), (1.0, 0.6), (1.04, 0.7), (0.99, 0.8), (0.99, 1.7), (1.05, 1.78), (0.99, 1.86), (0.99, 2.9), (1.05, 2.98), (0.99, 3.06), (0.99, 3.9), (1.03, 4.0), (0.92, 4.0), (0.92, 3.9), (0, 3.9)], 12)
    p.collide(-2.4, -2.1, 0, 2.4, 2.1, 4)
    p = kit.prop(store, "Coil")  # Of sheet, lying on its side: 5 across, 4 long, on wooden wedges; its axle is along y
    g = p.ghost()
    n = 24
    for r, a, m in ((2.6, -2, "bright"),):
        prof = [(1.05, -2), (2.6, -2), (2.6, 2), (1.05, 2), (1.05, -2)]
        pts = [(math.cos(2 * math.pi * i / n) * r_, y_, 2.72 + math.sin(2 * math.pi * i / n) * r_) for i in range(n) for r_, y_ in prof[:4]]
        faces = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * ((i + 1) % n) + (j + 1) % 4, 4 * ((i + 1) % n) + j) for i in range(n) for j in range(4)]
        g.mesh(m, pts, faces)
    for y in (-1.2, 1.2):
        g.rod("steel_dark", (0, y - 0.12, 2.72), (0, y + 0.12, 2.72), 2.64, sides=24, caps=False)
    for x in (-1.6, 1.6):
        g.box("wood_old", x - 0.35, -2, 0, x + 0.35, 2, 0.62)
    p.collide(-2.4, -2, 0, 2.4, 2, 5)
    p = kit.prop(store, "Billets")  # 14 long, along x
    g = p.ghost()
    for x in (-5, 0, 5):
        g.box("wood_old", x - 0.3, -3, 0, x + 0.3, 3, 0.5)
    rng = np.random.default_rng(4)
    for j in range(4):
        for i in range(5 - (j > 2) * 2):
            y = -2.4 + i * 1.2
            d = rng.uniform(-0.5, 0.5)
            g.box("rust" if (i + j) % 3 else "iron_brown", -7 + d, y - 0.5, 0.5 + j * 1.0, 7 + d, y + 0.5, 1.5 + j * 1.0, 0.06)
    p.collide(-7, -3, 0, 7, 3, 4.4)
    p = kit.prop(store, "PipeStack")
    g = p.ghost()
    for x in (-6, 6):
        g.box("wood_old", x - 0.3, -3.4, 0, x + 0.3, 3.4, 0.4)
    for j in range(3):
        for i in range(4 - j):
            y = -2.55 + j * 0.85 + i * 1.7
            g.rod("rust" if (i + j) % 2 else "rust_red", (-9, y, 1.25 + j * 1.47), (9, y, 1.25 + j * 1.47), 0.85, sides=12, caps=False)
            for x in (-9, 9):
                g.rod("paint_black", (x - 0.02, y, 1.25 + j * 1.47), (x + 0.02, y, 1.25 + j * 1.47), 0.8, sides=12)
    p.collide(-9, -3.3, 0, 9, 3.3, 3.4)
    p.collide(-9, -1.6, 3.4, 9, 1.6, 5)
    p = kit.prop(store, "GasBottles")  # In their cage: 5 x 3
    g = p.ghost()
    g.box("machine_yellow", -2.6, -1.4, 0, 2.6, 1.4, 0.3)
    for x in (-2.5, 2.5):
        for y in (-1.3, 1.3):
            g.box("machine_yellow", x - 0.12, y - 0.12, 0, x + 0.12, y + 0.12, 5.6)
    for z in (2.6, 5.4):
        for y in (-1.3, 1.3):
            g.box("machine_yellow", -2.5, y - 0.1, z, 2.5, y + 0.1, z + 0.2)
        for x in (-2.5, 2.5):
            g.box("machine_yellow", x - 0.1, -1.3, z, x + 0.1, 1.3, z + 0.2)
    for i in range(8):
        x, y = -1.8 + (i % 4) * 1.2, -0.6 + (i // 4) * 1.2
        if i == 5:
            continue
        g.lathe(("machine_grey", "machine_green", "machine_red")[i % 3], x, y, [(0, 0.3), (0.5, 0.3), (0.5, 4.2), (0.22, 4.8), (0.22, 5.2), (0, 5.2)], 10)
    p.collide(-2.6, -1.4, 0, 2.6, 1.4, 5.6)
    p = kit.prop(store, "Skip")  # A container for scrap: 14 x 7
    g = p.ghost()
    for s in (-1, 1):
        g.hexa("machine_orange", [(-5, s * 3.4 - 0.15, 0.4), (5, s * 3.4 - 0.15, 0.4), (5, s * 3.4 + 0.15, 0.4), (-5, s * 3.4 + 0.15, 0.4)], [(-7, s * 3.4 - 0.15, 5), (7, s * 3.4 - 0.15, 5), (7, s * 3.4 + 0.15, 5), (-7, s * 3.4 + 0.15, 5)])
        g.hexa("machine_orange", [(s * 5 - 0.15, -3.4, 0.4), (s * 5 + 0.15, -3.4, 0.4), (s * 5 + 0.15, 3.4, 0.4), (s * 5 - 0.15, 3.4, 0.4)], [(s * 7 - 0.15, -3.4, 5), (s * 7 + 0.15, -3.4, 5), (s * 7 + 0.15, 3.4, 5), (s * 7 - 0.15, 3.4, 5)])
        g.box("machine_orange", -7.1, s * 3.55 - 0.2, 4.7, 7.1, s * 3.55 + 0.2, 5.1)
        for x in (-3, 0, 3):
            g.box("machine_orange", x - 0.2, s * 3.6 - 0.15, 0.4, x + 0.2, s * 3.6 + 0.15, 4.8)
    g.box("machine_orange", -5, -3.4, 0, 5, 3.4, 0.5)
    g.hexa("rust_dark", [(-5, -3.3, 0.5), (5, -3.3, 0.5), (5, 3.3, 0.5), (-5, 3.3, 0.5)], [(-5.8, -3.3, 2.3), (5.8, -3.3, 2.3), (5.8, 3.3, 2.5), (-5.8, 3.3, 2.2)])
    rng = np.random.default_rng(9)
    for i in range(26):
        a, b = rng.uniform(-4.4, 4.4), rng.uniform(-2.4, 2.4)
        m = ("rust", "rust_dark", "car_rust", "machine_grey")[i % 4]
        d = rng.normal(0, 1, 3)
        d /= np.linalg.norm(d)
        c = np.array([a, b, rng.uniform(2.2, 2.5)])
        g.beam(m, c - d * rng.uniform(0.6, 1.8), c + d * rng.uniform(0.6, 1.8), rng.uniform(0.2, 1.3), rng.uniform(0.15, 0.5))
    p.collide(-6.4, -3.6, 0, 6.4, 3.6, 4.8)
    p = kit.prop(store, "HandTruck")  # A flat cart: 6 x 3
    g = p.ghost()
    g.box("plank", -3, -1.5, 1.1, 3, 1.5, 1.4)
    g.box("machine_red", -3.1, -1.6, 0.95, 3.1, 1.6, 1.12)
    for x in (-2.2, 2.2):
        for y in (-1.2, 1.2):
            g.rod("rubber", (x, y - 0.18, 0.48), (x, y + 0.18, 0.48), 0.48, sides=10)
    for y in (-1.3, 1.3):
        g.rod("machine_red", (3, y, 1.2), (3.3, y, 4.2), 0.1, sides=6)
    g.rod("machine_red", (3.3, -1.3, 4.2), (3.3, 1.3, 4.2), 0.1, sides=6)
    p.collide(-3.1, -1.6, 0, 3.3, 1.6, 1.4)


def yard(store):
    """Trains and lorries. They look to -y, as the others."""
    p = kit.prop(store, "Bogie")
    g = p.ghost()
    for y in (-3, 3):
        for x in (-2.4, 2.4):
            g.rod("rail_steel", (x - 0.25, y, 1.5), (x + 0.25, y, 1.5), 1.5, sides=18)
        g.rod("rust_dark", (-2.4, y, 1.5), (2.4, y, 1.5), 0.3, sides=8)
    for x in (-3, 3):
        g.box("rust_dark", x - 0.3, -4.4, 1.1, x + 0.3, 4.4, 2.2)
    g.box("rust_dark", -3, -0.8, 1.5, 3, 0.8, 2.8)
    for kind, mat in (("Hopper", "rust_red"), ("Flat", "rust_dark"), ("Boxcar", "tank_rust"), ("Tanker", "tank_grey")):
        p = kit.prop(store, "Wagon" + kind)  # 40 long, 10 wide, its floor at 4
        g = p.ghost()
        for y in (-13, 13):
            for dy in (-3, 3):
                for x in (-2.4, 2.4):
                    g.rod("rail_steel", (x - 0.25, y + dy, 1.5), (x + 0.25, y + dy, 1.5), 1.5, sides=16)
                g.rod("rust_dark", (-2.4, y + dy, 1.5), (2.4, y + dy, 1.5), 0.3, sides=8)
            for x in (-3, 3):
                g.box("rust_dark", x - 0.3, y - 4.4, 1.1, x + 0.3, y + 4.4, 2.2)
            g.box("rust_dark", -3, y - 0.8, 1.5, 3, y + 0.8, 3.2)
        g.box("rust_dark", -1, -20, 2.8, 1, 20, 3.8)
        for y in (-20, 20):
            g.box("rust_dark", -4.6, y - 0.4, 2.6, 4.6, y + 0.4, 4)
            g.box("iron_old", -0.5, y - 1.3, 2.9, 0.5, y + 1.3, 3.6)
        if kind == "Flat":
            g.box("plank", -4.8, -20, 3.8, 4.8, 20, 4.3)
            for y in range(-18, 19, 6):
                for x in (-4.9, 4.9):
                    g.box("rust", x - 0.2, y - 0.2, 3.4, x + 0.2, y + 0.2, 6.6)
            p.collide(-4.8, -20, 0, 4.8, 20, 4.3)
        elif kind == "Hopper":
            for s in (-1, 1):
                g.hexa(mat, [(s * 3 - 0.15, -14, 3.8), (s * 3 + 0.15, -14, 3.8), (s * 3 + 0.15, 14, 3.8), (s * 3 - 0.15, 14, 3.8)], [(s * 4.8 - 0.15, -19, 8), (s * 4.8 + 0.15, -19, 8), (s * 4.8 + 0.15, 19, 8), (s * 4.8 - 0.15, 19, 8)])
                g.box(mat, s * 4.8 - 0.15, -19, 8, s * 4.8 + 0.15, 19, 13)
                g.hexa(mat, [(-3, s * 14 - 0.15, 3.8), (3, s * 14 - 0.15, 3.8), (3, s * 14 + 0.15, 3.8), (-3, s * 14 + 0.15, 3.8)], [(-4.8, s * 19 - 0.15, 8), (4.8, s * 19 - 0.15, 8), (4.8, s * 19 + 0.15, 8), (-4.8, s * 19 + 0.15, 8)])
                g.box(mat, -4.8, s * 19 - 0.15, 8, 4.8, s * 19 + 0.15, 13)
                for i in range(9):
                    g.box("rust_dark", s * 4.95, -18 + i * 4.5 - 0.2, 7.6, s * 5.2, -18 + i * 4.5 + 0.2, 13.1)
                g.box("rust_dark", s * 4.8 - 0.35, -19.2, 12.9, s * 4.8 + 0.35, 19.2, 13.3)
            g.box(mat, -3, -14, 3.7, 3, 14, 3.9)
            shapes.heap(g, "ore", (-4.6, -18.8, 4.6, 18.8), lambda x, y: 10.2 + 1.5 * math.cos(x / 3) + 0.8 * math.sin(y / 3.4), 2.0, 3, 0.3)
            p.collide(-5, -19.2, 0, 5, 19.2, 13)
        elif kind == "Boxcar":
            for s in (-1, 1):
                for a, b in ((-20, -5), (5, 20)):
                    g.box(mat, s * 4.9 - 0.15, a, 3.8, s * 4.9 + 0.15, b, 15)
                g.box(mat, s * 4.9 - 0.15, -5, 13.6, s * 4.9 + 0.15, 5, 15)
                g.box(mat, -4.9, s * 20 - 0.15, 3.8, 4.9, s * 20 + 0.15, 15)
                for i in range(11):
                    y = -19.6 + i * 3.92
                    if abs(y) > 5:
                        g.box("rust_dark", s * 5.05, y - 0.18, 3.8, s * 5.25, y + 0.18, 15)
            g.box("rust", 5.1, -14.6, 4.2, 5.35, -5.2, 13.8)  # Its doors: one open, the other half
            g.box("rust", -5.35, -2, 4.2, -5.1, 7.4, 13.8)
            g.box("plank", -4.8, -20, 3.8, 4.8, 20, 4.1)
            n = 8
            arc = [(math.cos(math.pi * i / n) * 5.3, 15 + math.sin(math.pi * i / n) * 1.5) for i in range(n + 1)]
            g.prism(mat, [*arc], "y", -20.3, 20.3)
            p.collide(-5, -20, 0, 5, 20, 4.1)
            for s in (-1, 1):
                p.collide(s * 4.9 - 0.2, -20, 4, s * 4.9 + 0.2, -5, 15)
                p.collide(s * 4.9 - 0.2, 5, 4, s * 4.9 + 0.2, 20, 15)
                p.collide(-4.9, s * 20 - 0.2, 4, 4.9, s * 20 + 0.2, 15)
            p.collide(-5, -20, 15, 5, 20, 16.4)
        else:
            g.rod(mat, (0, -17.5, 8.8), (0, 17.5, 8.8), 4.6, sides=24)
            for s in (-1, 1):
                g.rod(mat, (0, s * 17.5, 8.8), (0, s * 19, 8.8), 4.6, 3.0, 24)
            for y in (-13, 0, 13):
                g.rod("rust_dark", (0, y - 0.25, 8.8), (0, y + 0.25, 8.8), 4.7, sides=24)
                g.box("rust_dark", -3.4, y - 0.7, 3.8, 3.4, y + 0.7, 5.4)
            g.rod(mat, (0, 0, 13), (0, 0, 14.6), 1.6, sides=16)
            g.box("deck_rust", -1.2, -6, 13.5, 1.2, 6, 13.65)
            parts.ladder(g.to(-4.74, 0, 0, 90), 0, 0, 2.6, 13.4)
            p.collide(-4.4, -18.6, 0, 4.4, 18.6, 12.8)
    lorry(store)


def lorry(store):
    """A tractor with its trailer, that is another prop. Tractor: 18 long; its plate is at 0, 5.6, 4.6. Trailers: 44 long, their front at y = 0."""
    for i, mat in enumerate(("lorry_red", "lorry_blue", "lorry_white")):
        p = kit.prop(store, f"Tractor{i}")
        g = p.ghost()
        g.box("steel_dark", -2.0, -9, 2.2, 2.0, 10, 3.4)
        g.hexa(mat, [(-4.3, -9.6, 2), (4.3, -9.6, 2), (4.3, -2, 2), (-4.3, -2, 2)], [(-4.3, -9.4, 7.2), (4.3, -9.4, 7.2), (4.3, -2, 7.2), (-4.3, -2, 7.2)])
        g.hexa(mat, [(-4.3, -9.4, 7.2), (4.3, -9.4, 7.2), (4.3, -2, 7.2), (-4.3, -2, 7.2)], [(-4.1, -8.2, 11.2), (4.1, -8.2, 11.2), (4.1, -2, 11.2), (-4.1, -2, 11.2)])
        g.hexa("glass_dark", [(-3.8, -9.5, 7.4), (3.8, -9.5, 7.4), (3.8, -9.3, 7.4), (-3.8, -9.3, 7.4)], [(-3.6, -8.5, 10.6), (3.6, -8.5, 10.6), (3.6, -8.3, 10.6), (-3.6, -8.3, 10.6)])
        g.box("steel_dark", -3.2, -9.75, 3.2, 3.2, -9.5, 6.6)
        for z in (3.7, 4.4, 5.1, 5.8):
            g.box(mat, -3, -9.85, z, 3, -9.7, z + 0.25)
        g.box("machine_grey", -4.5, -10.4, 1.4, 4.5, -9.4, 2.8, 0.15)
        for s in (-1, 1):
            g.box("beige", s * 3.6 - 0.55, -10.5, 1.8, s * 3.6 + 0.55, -10.35, 2.5)
            x = s * 4.32
            g.mesh("glass_dark", [(x, -8.3, 7.5), (x, -4.2, 7.5), (s * 4.17, -4.2, 10.4), (s * 4.17, -7.6, 10.4)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)])
            g.box("steel_dark", s * 4.3, -7.6, 1.4, s * 3.4, -4.4, 2.2)
            g.box("steel_dark", s * 4.1, -9.2, 7.6, s * 5.4, -8.9, 9.8)
            g.rod("alloy", (s * 3.9, -1.2, 3.4), (s * 3.9, -1.2, 12.2), 0.35, sides=10)
            g.rod("alloy", (s * 3.2, 0.2, 3.1), (s * 3.2, 3, 3.1), 1.0, sides=14)
            g.box("steel_dark", s * 1.9, -1.5, 3.0, s * 4.2, -0.9, 3.5)
            g.box("steel_dark", s * 1.9, 1.3, 2.7, s * 2.6, 1.8, 3.4)
            base.vehicles.wheel(g, s * 4.4, -6.2, 1.9, 1.3, "machine_grey", flat=i == 1 and s < 0)
            for y in (5.2, 9.2):
                base.vehicles.wheel(g, s * 4.4, y, 1.9, 2.2, "machine_grey")
        g.box("steel_dark", -2.4, 4, 3.4, 2.4, 8, 4.4)
        p.collide(-4.4, -10.4, 0.6, 4.4, -2, 11.2)
        p.collide(-4.4, -2, 0, 4.4, 10, 3.6)
    for kind in ("Box0", "Box1", "Flat", "Tank", "Tip"):
        p = kit.prop(store, "Trailer" + kind)
        g = p.ghost()
        g.box("steel_dark", -1.8, 0.6, 3.6, 1.8, 43, 4.6)
        g.box("steel_dark", -3.2, 42.8, 4.0, 3.2, 43.6, 4.6)
        for s in (-1, 1):
            for y in (32, 36.4, 40.8):
                base.vehicles.wheel(g, s * 4.4, y, 1.9, 2.0, "machine_grey", flat=y == 40.8)
            for y in (32, 36.4, 40.8):
                g.box("steel_dark", 0, y - 0.25, 1.65, s * 4.4, y + 0.25, 2.15)
                g.box("steel_dark", s * 1.4 - 0.2, y - 0.4, 2, s * 1.4 + 0.2, y + 0.4, 3.7)
            g.box("steel_dark", 0, 11, 3.5, s * 2.7, 11.5, 4)
            g.box("steel_dark", s * 2.6 - 0.25, 11, 0.2, s * 2.6 + 0.25, 11.5, 4)
            g.box("steel_dark", s * 2.6 - 0.7, 10.7, 0, s * 2.6 + 0.7, 11.8, 0.3)
        g.box("enamel_off", -4.2, 43.6, 3.2, 4.2, 43.8, 3.7)
        g.box("steel_dark", -4.4, 43.4, 3.6, 4.4, 43.95, 4.8)
        g.box("steel_dark", -4.2, 43.2, 2.2, 4.2, 43.6, 2.7)
        for s in (-1, 1):
            g.box("steel_dark", s * 3 - 0.2, 43.2, 2.4, s * 3 + 0.2, 43.6, 4.6)
        if kind[:3] == "Box":
            m = ("sheet_white", "sheet_cream")[int(kind[3])]
            for s in (-1, 1):
                g.box(m, s * 4.45 - 0.12, 0, 4.6, s * 4.45 + 0.12, 44, 14)
                for z in (4.5, 13.9):
                    g.box("alloy", s * 4.5 - 0.2, 0, z, s * 4.5 + 0.2, 44, z + 0.35)
            g.box(m, -4.4, 0, 4.6, 4.4, 0.24, 14)
            g.box("plank", -4.4, 0, 4.5, 4.4, 44, 4.75)
            g.box(m, -4.55, 0, 13.95, 4.55, 44, 14.2)
            for s, t in ((-1, 150 if kind == "Box0" else 95), (1, 0 if kind == "Box0" else 160)):  # Its leaves
                g.to(s * 4.4, 44, 0, s * -t if t else 0).box(m, 0 if s < 0 else -4.35, -0.12, 4.8, 4.35 if s < 0 else 0, 0.12, 13.9)
            p.collide(-4.5, 0, 0, 4.5, 44, 4.75)
            for s in (-1, 1):
                p.collide(s * 4.45 - 0.2, 0, 4.7, s * 4.45 + 0.2, 44, 14)
            p.collide(-4.5, 0, 4.7, 4.5, 0.3, 14)
            p.collide(-4.5, 0, 13.9, 4.5, 44, 14.3)
        elif kind == "Flat":
            g.box("plank", -4.5, 0, 4.6, 4.5, 44, 5)
            g.box("machine_red", -4.5, 0, 5, 4.5, 0.4, 9.4)
            p.collide(-4.5, 0, 0, 4.5, 44, 5)
        elif kind == "Tank":
            g.rod("stainless_old", (0, 1.5, 9), (0, 42.5, 9), 4.4, sides=26)
            for y, t, r in ((1.5, 0.4, 3.2), (42.5, 43.6, 3.2)):
                g.rod("stainless_old", (0, y, 9), (0, t, 9), 4.4, r, 26)
            for y in (8, 18, 28, 38):
                g.rod("alloy", (0, y - 0.15, 9), (0, y + 0.15, 9), 4.48, sides=26)
                g.box("steel_dark", -3, y - 0.5, 4.4, 3, y + 0.5, 5.8)
            g.box("deck", -1, 6, 13.4, 1, 38, 13.55)
            for y in (12, 22, 32):
                g.rod("stainless_old", (0, y, 13.2), (0, y, 14.2), 1.0, sides=14)
            p.collide(-4.2, 1, 0, 4.2, 43, 13.2)
        else:
            for s in (-1, 1):
                g.hexa("machine_grey", [(s * 3.6 - 0.15, 1, 4.6), (s * 3.6 + 0.15, 1, 4.6), (s * 3.6 + 0.15, 43, 4.6), (s * 3.6 - 0.15, 43, 4.6)], [(s * 4.4 - 0.15, 0, 10.4), (s * 4.4 + 0.15, 0, 10.4), (s * 4.4 + 0.15, 44, 10.4), (s * 4.4 - 0.15, 44, 10.4)])
                for i in range(8):
                    g.box("steel_dark", s * 4.5 - 0.15, 1.5 + i * 5.8, 4.8, s * 4.5 + 0.15, 2 + i * 5.8, 10.5)
            g.box("machine_grey", -3.6, 1, 4.5, 3.6, 43, 4.8)
            for y in (0.3, 43.4):
                g.box("machine_grey", -4.3, y, 4.6, 4.3, y + 0.3, 10.3)
            shapes.heap(g, "gravel_grey", (-4.2, 1, 4.2, 43), lambda x, y: 8.6 + 1.4 * math.cos(x / 2.6) + math.sin(y / 5), 2.2, 6, 0.3)
            p.collide(-4.4, 0, 0, 4.4, 44, 10)


def truck(k, tractor, trailer, x, y, z=0, yaw=0, bend=0):
    """Both together: x, y is the middle of the tractor's plate."""
    r = k.to(x, y, z, yaw)
    r.put(tractor, 0, -6, 0, 0)
    r.to(0, 0, 0, bend).put(trailer, 0, -2.2, 0, 0)


def props(store):
    if "Press" in store.props:
        return
    for part in (flow, tools, power, goods, yard):
        part(store)


def show(k):
    """All of them in rows, to look at them."""
    props(k.store)
    small = "Belt20 Belt10 Rollers20 Press PunchPress BigLathe Mill Robot Welder Boiler Compressor Cabinets CabinetOpen Pump Transformer SackPallet BoxPallet DrumPallet Coil Billets PipeStack GasBottles Skip HandTruck".split()
    for i, n in enumerate(small):
        k.put(n, (i % 8) * 24, -(i // 8) * 18, 0, 0)
    for i, n in enumerate(("WagonHopper", "WagonFlat", "WagonBoxcar", "WagonTanker")):
        k.put(n, i * 16, 50, 0, 0)
    for i, n in enumerate(("TrailerBox0", "TrailerFlat", "TrailerTank", "TrailerTip")):
        truck(k, f"Tractor{i % 3}", n, 80 + i * 18, 32)


build = show
