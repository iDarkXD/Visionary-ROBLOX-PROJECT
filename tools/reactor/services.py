"""What joins the machines with the rest: the exhausts of the generators and their fuel, the bars that take the current of the
turbines to the substation, and the hatch and the crane by which a turbine can be taken out. All in the axes of the main building."""

import math

import numpy as np

import base  # noqa: F401
import kit
import mainbuilding
import outdoors
import parts
import plan
import shapes
from land import SLAB

A, B, T = mainbuilding.A, mainbuilding.B, mainbuilding.T
F3 = mainbuilding.level(3)
TOP = mainbuilding.level(plan.FLOORS + 1)
UP = 0.06
OUT = B + T  # The outer face of the north wall.


def exhausts(k):
    """Of the three engines: under the ceiling to the north wall, and up by it to over the roof."""
    g = k.of("Escapes de los generadores").ghost()
    for i, x in enumerate(plan.EXHAUSTS):
        e = 38 + i * 30 + 1
        z = F3 + 12.0
        g.rod("steel_dark", (e, 62.9, z - 0.9), (e, 62.9, z - 0.3), 0.9, sides=14)
        g.pipe("rust", [(e, 62.9, z - 0.6), (e, 62.9, z), (x, 62.9, z), (x, OUT + 2.6, z), (x, OUT + 2.6, TOP + 13)], 1.25, 14)
        g.box("steel_dark", x - 1.7, B - 0.2, z - 1.7, x + 1.7, B, z + 1.7)  # Where it goes through the wall.
        g.box("steel_dark", x - 1.7, OUT, z - 1.7, x + 1.7, OUT + 0.3, z + 1.7)
        g.rod("steel_light", (x, OUT + 2.6, z + 5), (x, OUT + 2.6, z + 15), 1.75, sides=18)  # The silencer.
        for h in np.arange(z + 4, TOP + 4, 9):
            g.box("steel_dark", x - 1.6, OUT, h, x + 1.6, OUT + 3.9, h + 0.4)
        c = g.to(x, OUT + 2.6, TOP + 13)
        c.lathe("steel_light", 0, 0, [(1.25, -0.4), (1.5, 0), (1.5, 0.6), (1.1, 0.6)], 16)
        for a in (0.5, 2.6, 4.7):
            c.rod("steel_dark", (math.cos(a) * 1.2, math.sin(a) * 1.2, 0.5), (math.cos(a) * 1.2, math.sin(a) * 1.2, 2.35), 0.1, sides=5)
        c.lathe("steel_light", 0, 0, [(0, 3.1), (2.2, 2), (2.1, 1.9), (0, 2.7)], 16)  # So that rain does not go in.
        shapes.stain(g.to(x, OUT, 0, 180), "rust_run", 0, z - 6, 1.6, 5, 5100 + i, -0.05)


def fuel(k):
    """The diesel: a tank on the ground, inside a wall that would hold it if it leaked, and its pipe to the three engines."""
    k = k.of("Tanque de diésel")
    x0, y0, x1, y1 = plan.FUEL_TANK
    g = k.ghost()
    k.box("coping", x0 - 1, y0 - 0.6, 0, x1 + 1, y1 + 0.6, 0.5)
    for a, b, c, d in ((x0 - 1, y0 - 0.6, x1 + 1, y0), (x0 - 1, y1, x1 + 1, y1 + 0.6), (x0 - 1, y0, x0 - 0.4, y1), (x1 + 0.4, y0, x1 + 1, y1)):
        k.box("smooth", a, b, 0.5, c, d, 2.4)
        g.box("paint_yellow", a, b, 2.4, c, d, 2.44)
    y, r, z = (y0 + y1) / 2, 3.1, 4.9
    a, b = x0 + 2.4, x1 - 2.4
    g.rod("steel_grey", (a, y, z), (b, y, z), r, sides=32)
    for x, s in ((a, -1), (b, 1)):
        g.rod("steel_grey", (x, y, z), (x + s * 0.9, y, z), r, r * 0.6, 32)
    for x in np.linspace(a + 0.4, b - 0.8, 5):
        g.rod("steel_slate", (x, y, z), (x + 0.4, y, z), r + 0.12, sides=32)
    k.collide(a - 0.8, y - r, 1.6, b + 0.8, y + r, z + r)
    for x in (a + 5, b - 5):
        k.box("coping", x - 0.9, y - 2.9, 0.5, x + 0.9, y + 2.9, 2.9)
    w = k.to((a + b) / 2, y + r + 0.02, 0, 180)  # What it says is read from the road.
    w.text("paint_black", "DIESEL", 0, -0.05, 4.4, 2.0, font="STENCIL")
    g.rod("steel_yellow", (a + 3, y, z + r - 0.2), (a + 3, y, z + r + 0.9), 0.9, sides=16)  # Where it is filled, and where it breathes.
    g.pipe("steel_light", [(b - 3, y, z + r - 0.2), (b - 3, y, z + r + 4), (b - 2, y, z + r + 4), (b - 2, y, z + r + 3.2)], 0.25, 8)
    parts.ladder(k, a + 6, y1 - 0.35, 0.5, z + r - 0.6, 180)
    parts.sign(k.to(x0 - 1, y, 0, -90), "FLAMMABLE", 0, 0, 1.6, 5, 1.1, 0, "steel_red")
    k.mark("Fuel", (a + b) / 2, y, 0.5, 180, amount="large")
    # The pipe: along the foot of the wall, up by the pillar of x = 30, in, and under the ceiling with a drop to each engine.
    p = OUT + 1.9 + 0.5
    m = "steel_yellow"
    g.pipe(m, [(b + 0.2, y, 2.9), (x1 + 2.2, y, 2.9), (x1 + 2.2, p, 2.9), (30, p, 2.9), (30, p, F3 + 13.95), (30, 73.4, F3 + 13.95), (98 - 6, 73.4, F3 + 13.95)], 0.32, 8)
    k.collide(x1 + 1.8, p - 0.4, 2.5, 30.4, p + 0.4, 3.3)
    k.collide(x1 + 1.8, p, 2.5, x1 + 2.6, y + 0.4, 3.3)
    for x in (8, 16, 24):
        g.box("coping", x - 0.5, p - 0.6, 0, x + 0.5, p + 0.6, 0.6)
        g.box("steel_dark", x - 0.15, p - 0.2, 0.6, x + 0.15, p + 0.2, 2.7)
    for h in np.arange(9, F3 + 12, 9):
        g.box("steel_dark", 29.4, OUT + 1.8, h, 30.6, p + 0.45, h + 0.35)
    q = k.to(20, p, 2.9).ghost()  # A valve
    q.rod("steel_red", (-0.6, 0, 0), (0.6, 0, 0), 0.55, sides=12)
    q.rod("steel_red", (0, 0, 0.4), (0, 0, 1.5), 0.1, sides=6)
    q.rod("steel_red", (0, 0, 1.5), (0, 0, 1.65), 0.7, sides=14)
    for i in range(3):
        x = 38 + i * 30 - 6
        g.pipe(m, [(x, 73.4, F3 + 13.95), (x, 62, F3 + 13.95), (x, 62, F3 + UP + 6.7)], 0.25, 8)
        g.rod("steel_dark", (x, 62, F3 + UP + 6.7), (x, 62, F3 + UP + 7.3), 0.5, sides=12)


def phases(g, line, r=0.4, gap=1.1):
    """Three pipes, one for each phase. line: points (x, y, z, dx, dy, dz) with how each phase goes apart there."""
    for i, m in enumerate(("steel_light", "steel_light", "steel_light")):
        g.pipe(m, [(x + (i - 1) * gap * a, y + (i - 1) * gap * b, z + (i - 1) * gap * c) for x, y, z, a, b, c in line], r, 10)


def bars(k):
    """From each generator to its transformer: closed bars inside the building, wires over the workshops."""
    k = k.of("Barras de las turbinas")
    g = k.ghost()
    low, high, face = F3 + 13.5, F3 + 14.5, OUT + 1.2
    ends = TOP + 6.6
    one, two = plan.BUSBARS
    phases(g, [(-34, -46, F3 + 12.5, 1, 0, 0), (-34, -46, low, 1, 0, 0), (-34, -30.6, low, 1, 0, 0), (-34, -26, high, 1, 0, 0), (-56.3, -12, high, 0.9, 0, 0), (-56.3, 38, high, 0.9, 0, 0), (one, 56, high, 1, 0, 0), (one, face, high, 1, 0, 0), (one, face, ends, 1, 0, 0), (one, 74, ends, 4.4, 0, 0)])
    phases(g, [(78, -46, F3 + 12.5, 1, 0, 0), (78, -46, low, 1, 0, 0), (78, -30.6, low, 1, 0, 0), (78, -27.6, high, 1, 0, 0), (78, -24.4, high, 1, 1, 0), (11, -24.4, high, 1, 1, 0), (11, face, high, 1, 0, 0), (two, face, high + 5, 1, 0, 0), (two, face, ends, 1, 0, 0), (two, 74, ends, 4.4, 0, 0)])
    for x, y in ((-34, -46), (78, -46)):
        g.box("steel_yellow", x - 2.4, y - 1, F3 + 12.5, x + 2.4, y + 1, F3 + 13.0)
    for x, y, w, d in ((-56.3, -4, 2.2, 0.15), (-56.3, 26, 2.2, 0.15), (one, 62, 2.2, 0.15), (11, -8, 2.2, 0.15), (11, 30, 2.2, 0.15), (11, 58, 2.2, 0.15), (60, -24.4, 0.15, 2.2), (30, -24.4, 0.15, 2.2)):  # What they hang from.
        g.box("steel_dark", x - w, y - d, high + 0.35, x + w, y + d, F3 + 15.2)
        g.box("steel_dark", x - w, y - d, high - 0.6, x + w, y + d, high - 0.4)
    for x, x_in in ((one, one), (two, 11)):
        g.box("steel_dark", x_in - 2.1, B - 0.15, high - 0.9, x_in + 2.1, B, high + 0.65)
        g.box("steel_dark", x_in - 2.1, OUT, high - 0.9, x_in + 2.1, OUT + 0.3, high + 0.9)
        for h in np.arange(high + 9, TOP + 2, 8):
            g.box("steel_dark", x - 2.1, OUT, h, x + 2.1, face + 0.5, h + 0.35)
        # At the edge of the roof: insulators, and a portal from where the wires leave.
        r = k.to(x, 72, TOP)
        for s in (-1, 1):
            shapes.lattice(r.to(s * 9, 0), 0.9, 0.9, 0, 18, 5, ("steel_light", "steel_light"), 0.35, 0.16)
            r.box("coping", s * 9 - 1.4, -1.4, 0, s * 9 + 1.4, 1.4, 0.8)
            r.collide(s * 9 - 1.1, -1.1, 0, s * 9 + 1.1, 1.1, 18)
        for z in (15.4, 17.4):
            r.ghost().beam("steel_light", (-9, 0, z), (9, 0, z), 0.5)
        for i in range(6):
            r.ghost().beam("steel_light", (-9 + i * 3, 0, 15.4 if i % 2 else 17.4), (-6 + i * 3, 0, 17.4 if i % 2 else 15.4), 0.2)
        r.box("steel_grey", -8, 0.9, 5.4, 8, 3.2, 5.9)
        for s in (-1, 1):
            r.box("steel_grey", s * 7 - 0.3, 1.6, 0, s * 7 + 0.3, 2.2, 5.4)
        for i in (-1, 0, 1):
            u = i * 4.84
            outdoors.insulator(r.ghost(), u, 2, 6.4, 3.4, 0.6, "leather_brown")
            r.ghost().rod("copper", (u, 2, 9.8), (u, 2, 10.5), 0.14, sides=6)
            outdoors.insulator(r.ghost(), u, 0, 12.2, 3.0)
            outdoors.wire(r.ghost(), (u, 2, 10.5), (u, 0, 12.2), 0.1)
    # Over the workshops, to a portal at each transformer.
    mx, my = plan.BUILDINGS["main"][2:4]
    w = k.to(-mx, -my)  # In those of the plant.
    for n, (x, to) in enumerate(((one, 482), (two, 548))):
        y, h = 372, 60
        q = w.to(to, y, SLAB)
        for s in (-1, 1):
            shapes.lattice(q.to(s * 16, 0), 2.4, 0.9, 0, h, 11, ("steel_light", "steel_light"), 0.5, 0.22)
            q.box("coping", s * 16 - 3.2, -3.2, -1, s * 16 + 3.2, 3.2, 0.8)
            q.collide(s * 16 - 2.2, -2.2, 0, s * 16 + 2.2, 2.2, 40)
        for v in (-0.9, 0.9):
            for z in (h - 3.4, h - 1.2):
                q.ghost().beam("steel_light", (-16, v, z), (16, v, z), 0.4)
            for i in range(10):
                q.ghost().beam("steel_light", (-16 + i * 3.2, v, h - (3.4 if i % 2 else 1.2)), (-12.8 + i * 3.2, v, h - (1.2 if i % 2 else 3.4)), 0.2)
        for s in (-1, 1):
            q.ghost().box("steel_dark", s * 16 - 3.8, -2.5, 6.6, s * 16 + 3.8, -2.3, 8.2)
            parts.sign(q.to(s * 16, -2.5), f"UNIT 1  TG-{n + 1}", 0, 0, 7.4, 7.4, 1.4, 0, "steel_navy")
        for i in (-1, 0, 1):
            u = i * 8
            outdoors.insulator(q.ghost(), u, 0, h - 7.4, 4.0)
            e = (to + u, y, SLAB + h - 7.4)
            outdoors.wire(w.ghost(), (mx + x + i * 4.84, my + 72, TOP + 12.2), e, 3.2)
            outdoors.wire(w.ghost(), e, (to + i * 3.8, 440 - 3.2, SLAB + 14.4), 1.2)
        w.mark("Pylon", to, y, 0, 0, circuit=f"TG-{n + 1}")


def hatch(k):
    """In the east wall of the hall of the turbines, in line with both: a door as wide as a rotor needs, and the crane that takes it there."""
    y, w, h = plan.HATCH
    k = k.of("Compuerta de las turbinas")
    d = k.to(A, y, F3, 90)  # x along the wall, to the north; outside is -y.
    g = d.ghost()
    parts.frame(d.to(0, -T / 2), w, h, T, "steel_yellow", 0.7, 0.35)
    n = 11
    for i in range(n):
        a, b = 0.1 + (h - 0.8) * i / n, 0.1 + (h - 0.8) * (i + 1) / n
        g.box("steel_slate" if i % 2 else "steel_grey", -w / 2 + 0.6, -T / 2 - 0.2, a, w / 2 - 0.6, -T / 2 + 0.2, b - 0.04)
        g.box("steel_dark", -w / 2 + 0.6, -T / 2 - 0.3, b - 0.16, w / 2 - 0.6, -T / 2 + 0.3, b - 0.04)
    d.collide(-w / 2, -T / 2 - 0.3, 0, w / 2, -T / 2 + 0.3, h)
    d.mark("Shutter", 0, -T / 2, 0, 0, width=w, height=h, open=0)
    g.box("steel_slate", -7, -T / 2 - 0.36, 5.0, 7, -T / 2, 7.2)
    d.text("paint_yellow", "TURBINE HATCH", 0, -T / 2 - 0.36, 5.4, 1.9, font="STENCIL")
    parts.hatch(d, "paint_yellow", -w / 2 + 0.6, 0.6, w / 2 - 0.6, 5.4, UP + 0.02, 5, 1.4)
    g.box("coping", -w / 2 - 1.4, -T - 1.0, -1.2, w / 2 + 1.4, -T, -0.1)
    # The rails go out through the wall, so that the hook gets to the truck below.
    out = T + 16
    for s in (-1, 1):
        u = s * 14
        z0, z1 = 14.15, 15.1
        g.box("steel_yellow", u - 0.5, -out, z0, u + 0.5, 2 * A - 3, z1)
        g.box("steel_yellow", u - 0.9, -out, z0, u + 0.9, -T, z0 + 0.25)
        g.beam("steel_yellow", (u, -T, 24.5), (u, -out + 2, z1), 0.6)
        g.beam("steel_yellow", (u, -T, 5.6), (u, -out + 6, z0), 0.7)
        g.box("steel_dark", u - 1, -T - 0.4, 4.6, u + 1, -T, 6.6)
        g.box("steel_dark", u - 1, -T - 0.4, 23.6, u + 1, -T, 25.4)
        g.box("steel_red", u - 0.6, -out - 0.3, z0 - 0.4, u + 0.6, -out, z1 + 0.4)
        for v in np.arange(6, 2 * A - 6, 12):
            g.box("steel_dark", u - 0.25, v - 0.25, z1, u + 0.25, v + 0.25, 15.25)
    c = d.to(0, A)  # The bridge, flat because of the ceiling, stopped between both machines.
    q = c.ghost()
    for v in (-1.7, 1.7):
        q.box("steel_yellow", -13.4, v - 0.45, 14.2, 13.4, v + 0.45, 15.0)
    for s in (-1, 1):
        q.box("steel_dark", s * 13.4 - 0.5, -2.8, 13.9, s * 13.4 + 0.5, 2.8, 15.0)
    q.box("steel_red", -2, -1.2, 13.3, 2, 1.2, 14.6, 0.1)
    for v in (-0.5, 0.5):
        q.rod("steel_dark", (v, 0, 13.3), (v, 0, 10.2), 0.09, sides=5)
    q.box("steel_yellow", -0.9, -0.5, 9, 0.9, 0.5, 10.2, 0.1)
    q.rod("steel_dark", (0, 0, 9), (0, 0, 8.2), 0.25, sides=8)
    c.mark("Crane", 0, 0, 14, 0, moves="y", load="turbine")


def build(k):
    exhausts(k)
    fuel(k)
    bars(k)
    hatch(k)
