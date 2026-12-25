"""The six barracks: two rows of six beds, a chest at the foot of each one, nightstands at their sides and lockers at the back.
And what they share: the mess hall with its kitchen, and two blocks with toilets, showers and sinks."""

import math

import numpy as np

import damage
import kit
import lib
import parts

W, D = 46, 92  # Outside.
HIGH, RIDGE = 15, 23
MESS = (46, 50)
WASH = (36, 30)
MESS_X, WASH_X = -347, (-471, -223)  # Between the paths that go to the barracks,
FRONT = -144  # with their front to the barracks: they look to the north.


def props(store):
    p = kit.prop(store, "MilitaryBed")  # Its head is at y = 0 and it goes to -y. 4 x 8.4.
    g = p.ghost()
    for y, h in ((-0.15, 4.6), (-8.25, 3.4)):
        for x in (-1.9, 1.9):
            g.rod("steel_olive", (x, y, 0), (x, y, h), 0.14, sides=8)
            g.ball("steel_olive", x, y, h, 0.19, 8, 4)
        for z in (h - 0.35, h * 0.62, 1.55):
            g.rod("steel_olive", (-1.9, y, z), (1.9, y, z), 0.1, sides=6, caps=False)
        for i in range(1, 6):
            x = -1.9 + 3.8 * i / 6
            g.rod("steel_olive", (x, y, 1.55), (x, y, h - 0.35), 0.06, sides=5, caps=False)
    for x in (-1.85, 1.85):
        g.box("steel_olive", x - 0.09, -8.2, 1.4, x + 0.09, -0.2, 1.8)
    for i in range(9):
        y = -0.8 - i * 0.85
        g.box("steel_olive", -1.85, y - 0.12, 1.5, 1.85, y + 0.12, 1.58)
    g.box("linen", -1.8, -8.05, 1.6, 1.8, -0.3, 2.45, 0.22)
    # A blanket that falls at the sides, with the fold of the sheet; and the pillow.
    line = [(-2.02, 1.35), (-2.0, 2.3), (-1.75, 2.62), (1.75, 2.62), (2.0, 2.3), (2.02, 1.35), (1.94, 1.35), (1.9, 2.26), (1.7, 2.5), (-1.7, 2.5), (-1.9, 2.26), (-1.94, 1.35)]
    g.prism("ballistic", line[:6] + line[6:], "y", -8.1, -2.9)
    g.prism("linen", [(x * 1.012, z + 0.03 if z > 2.4 else z + 0.25) for x, z in line], "y", -2.95, -2.1)
    g.loft("linen", [[(-1.2, -1.75, 2.46), (1.2, -1.75, 2.46), (1.2, -0.5, 2.46), (-1.2, -0.5, 2.46)], [(-1.45, -1.95, 2.75), (1.45, -1.95, 2.75), (1.45, -0.35, 2.8), (-1.45, -0.35, 2.8)], [(-1.15, -1.7, 3.05), (1.15, -1.7, 3.05), (1.15, -0.5, 3.15), (-1.15, -0.5, 3.15)]])
    g.box("ballistic_grey", -1.4, -7.7, 2.62, 1.4, -6.5, 2.95, 0.14)  # Another one, folded.
    p.collide(-2, -8.35, 0, 2, 0, 2.7)
    p.collide(-2, -0.3, 2.7, 2, 0, 4.6)

    p = kit.prop(store, "BunkChest")  # As the last reference. Its front looks to -y.
    g = p.ghost()
    a, d = 2.15, 0.95
    g.loft("case", [[(-a + 0.12, -d + 0.1, 0.12), (a - 0.12, -d + 0.1, 0.12), (a - 0.12, d - 0.1, 0.12), (-a + 0.12, d - 0.1, 0.12)], [(-a, -d, 0.35), (a, -d, 0.35), (a, d, 0.35), (-a, d, 0.35)], [(-a, -d, 1.45), (a, -d, 1.45), (a, d, 1.45), (-a, d, 1.45)]])
    g.box("steel_dark", -a - 0.06, -d - 0.06, 1.42, a + 0.06, d + 0.06, 1.54)
    lid = [[(-a - 0.05, -d - 0.05, 1.54), (a + 0.05, -d - 0.05, 1.54), (a + 0.05, d + 0.05, 1.54), (-a - 0.05, d + 0.05, 1.54)], [(-a - 0.05, -d - 0.05, 1.86), (a + 0.05, -d - 0.05, 1.86), (a + 0.05, d + 0.05, 1.86), (-a - 0.05, d + 0.05, 1.86)], [(-a + 0.22, -d + 0.22, 2.06), (a - 0.22, -d + 0.22, 2.06), (a - 0.22, d - 0.22, 2.06), (-a + 0.22, d - 0.22, 2.06)]]
    g.loft("case", lid)
    for i in range(7):
        x = -1.8 + i * 0.6
        for s in (-1, 1):
            g.box("case", x - 0.12, s * d, 0.38, x + 0.12, s * (d + 0.07), 1.4)
    for x in (-1.5, -0.6, 0.6, 1.5):
        g.box("steel_dark", x - 0.17, -d - 0.16, 1.18, x + 0.17, -d - 0.03, 1.78, 0.04)
        g.box("steel_light", x - 0.09, -d - 0.2, 1.52, x + 0.09, -d - 0.14, 1.72)
    g.pipe("steel_dark", [(-0.32, -d - 0.05, 1.0), (-0.32, -d - 0.22, 0.92), (0.32, -d - 0.22, 0.92), (0.32, -d - 0.05, 1.0)], 0.05, 6)
    for s in (-1, 1):
        g.box("steel_dark", s * a, -0.4, 0.8, s * (a + 0.12), 0.4, 1.25, 0.04)
        for y in (-0.6, 0.6):
            g.box("steel_dark", s * (a - 0.35), y - 0.15, 0, s * (a - 0.05), y + 0.15, 0.14)
    g.box("steel_light", -0.5, -d - 0.02, 0.5, 0.5, -d + 0.02, 0.75)
    p.collide(-a, -d, 0, a, d, 2.05)

    p = kit.prop(store, "Nightstand")  # Its back is at y = 0.
    g = p.ghost()
    g.box("steel_olive", -0.95, -1.75, 0.35, 0.95, 0, 2.75, 0.06)
    g.box("wood_dark", -1.05, -1.85, 2.75, 1.05, 0, 2.9)
    for x in (-0.8, 0.8):
        for y in (-1.6, -0.15):
            g.box("steel_dark", x - 0.1, y - 0.1, 0, x + 0.1, y + 0.1, 0.35)
    for z, h in ((1.95, 0.68), (0.5, 1.3)):
        g.box("steel_green", -0.82, -1.82, z, 0.82, -1.74, z + h)
        g.box("steel_light", -0.25, -1.92, z + h - 0.22, 0.25, -1.82, z + h - 0.1)
    g.drum("steel_dark", 0.45, -0.5, 2.9, 0.3, 0.08, 12)
    g.rod("steel_dark", (0.45, -0.5, 2.95), (0.45, -0.35, 3.9), 0.05, sides=6)
    g.rod("steel_green", (0.45, -0.35, 4.1), (0.45, -0.75, 3.75), 0.14, 0.38, 12)
    g.box("card", -0.75, -1.4, 2.9, -0.15, -0.6, 3.05)
    g.drum("steel_olive", -0.55, -0.35, 2.9, 0.2, 0.42, 10)
    p.collide(-1, -1.85, 0, 1, 0, 2.9)

    p = kit.prop(store, "BarrackTable")
    g = p.ghost()
    for i in range(4):
        g.box("wood_light", -4, -1.65 + i * 0.84, 2.95, 4, -0.87 + i * 0.84, 3.2)
    for x in (-3.2, 3.2):
        g.beam("steel_dark", (x, -1.4, 0), (x, 1.2, 2.95), 0.25)
        g.beam("steel_dark", (x, 1.4, 0), (x, -1.2, 2.95), 0.25)
        for s in (-1, 1):
            g.box("steel_dark", x - 0.12, s * 2.6 - 0.12, 0, x + 0.12, s * 2.6 + 0.12, 1.75)
    for s in (-1, 1):
        g.box("wood_light", -4, s * 2.6 - 0.55, 1.75, 4, s * 2.6 + 0.55, 1.95)
    g.beam("steel_dark", (-3.2, 0, 1.5), (3.2, 0, 1.5), 0.2)
    g.drum("steel_olive", -1.8, 0.3, 3.2, 0.24, 0.5, 10)
    g.drum("steel_olive", 0.6, -0.4, 3.2, 0.24, 0.5, 10)
    for i in range(5):
        g.to(1.7 + i * 0.12, 0.3 - i * 0.1, 3.2, i * 22).box("linen", -0.18, -0.26, i * 0.01, 0.18, 0.26, 0.012 + i * 0.01)
    p.collide(-4, -1.65, 0, 4, 1.65, 3.2)
    for s in (-1, 1):
        p.collide(-4, s * 2.6 - 0.55, 0, 4, s * 2.6 + 0.55, 1.95)

    p = kit.prop(store, "AirUnit").ghost()  # Air conditioning, on a wall at +y.
    p.box("steel_white", -2.4, -1.9, 0, 2.4, 0, 3.4, 0.12)
    p.rod("steel_dark", (-0.7, -1.95, 1.7), (-0.7, -1.88, 1.7), 1.35, sides=20)
    for i in range(5):
        a = math.pi * i / 5
        p.beam("steel_light", (-0.7 - math.cos(a) * 1.35, -2.0, 1.7 - math.sin(a) * 1.35), (-0.7 + math.cos(a) * 1.35, -2.0, 1.7 + math.sin(a) * 1.35), 0.06, 0.06)
    p.box("vent_white", 1.0, -1.94, 0.4, 2.1, -1.88, 3)
    for x in (-1.8, 1.8):
        p.beam("steel_dark", (x, 0, -0.1), (x, -1.8, -0.1), 0.2)
        p.beam("steel_dark", (x, 0, -1.6), (x, -1.6, -0.1), 0.16)

    for i, name in enumerate(("Barrack", "Barrack 2")):
        barrack(kit.prop(store, name), i)


def barrack(k, seed=0, size=(W, D), n=7, floor="wood_dark", lining="wood", backs=()):
    """The building, with its door at y = 0 looking to -y. n: bays of its long sides; backs: windows of its back wall."""
    g = k.ghost()
    W, D = size
    a, t = W / 2, 1.0
    RIDGE = HIGH + 8 * a / 23  # All the roofs fall the same.
    fall = (RIDGE - HIGH) / a
    k.box("slab", -a - 1.5, -1.5, -1, a + 1.5, D + 1.5, 0.5)
    g.box(floor, -a + t, t, 0.5, a - t, D - t, 0.56)
    # Long walls: concrete outside, plaster inside.
    step = D / n
    for s, start, end in ((1, (a, 0), (a, D)), (-1, (-a, D), (-a, 0))):
        yaw = 90 if s > 0 else -90
        holes = [((i + 0.5) * step - 3, (i + 0.5) * step + 3, 7.6, 12.2) for i in range(n)]
        f = k.to(*start, 0, yaw)
        f.wall("wall", (0, t * 0.3), (D, t * 0.3), 0.5, HIGH, t * 0.6, holes)
        f.wall("plaster", (0, t * 0.8), (D, t * 0.8), 0.5, HIGH, t * 0.4, holes, solid=False)
        fg = f.ghost()
        fg.box("wall_dark", 0, -0.18, 0.5, D, 0, 3.4)
        fg.box(lining, t, t, 0.56, D - t, t + 0.12, 4.6)
        fg.box("wood_dark" if lining == "wood" else "steel_light", t, t, 4.6, D - t, t + 0.25, 4.85)
        for i in range(n):
            x = (i + 0.5) * step
            fg.box("band", x - step / 2, -0.14, 12.7, x + step / 2, 0, 14.4)
            parts.window(fg.to(x, t * 0.4, 7.6), 6, 4.6, 3, 2)
            fg.box("coping", x - 3.4, -0.45, 7.2, x + 3.4, 0.1, 7.6)
        for i in range(n + 1):
            x = min(max(i * step, 0.8), D - 0.8)
            fg.prism("smooth", [(0.05, 0), (-1.3, 0), (-1.0, HIGH - 1), (0.05, HIGH - 1)], "x", x - 0.8, x + 0.8)
    # Short walls, with the door; the back one has another between the lockers.
    for y, sgn in ((0, 1), (D, -1)):
        f = k.to(0, y, 0, 0 if sgn > 0 else 180)
        w = 9 if sgn > 0 else 5.6
        h = 10.0
        holes = [(a - w / 2, a + w / 2, 0.5, h)]
        if sgn > 0:
            holes += [(a - 16, a - 9, 6, 11), (a + 9, a + 16, 6, 11)]
        else:
            holes += [(a - x - 3.5, a - x + 3.5, 7.6, 12.2) for x in backs]  # It runs backwards.
        f.wall("wall", (-a, t * 0.3), (a, t * 0.3), 0.5, HIGH, t * 0.6, holes)
        f.wall("plaster", (-a, t * 0.8), (a, t * 0.8), 0.5, HIGH, t * 0.4, holes, solid=False)
        fg = f.ghost()
        fg.prism("wall", [(-a, HIGH), (a, HIGH), (0, RIDGE)], "y", 0, t)
        f.collide(-a * 0.6, 0, HIGH, a * 0.6, t, HIGH + 4)
        fg.box("wall_dark", -a, -0.18, 0.5, -w / 2 - 0.6, 0, 3.4)
        fg.box("wall_dark", w / 2 + 0.6, -0.18, 0.5, a, 0, 3.4)
        fg.box("band", -a, -0.14, 12.7, a, 0, 14.4)
        fg.box("smooth", -w / 2 - 1.2, -0.5, 0.5, -w / 2, 1.2, h + 1)
        fg.box("smooth", w / 2, -0.5, 0.5, w / 2 + 1.2, 1.2, h + 1)
        fg.box("smooth", -w / 2 - 1.2, -0.5, h, w / 2 + 1.2, 1.2, h + 1.1)
        if sgn > 0:
            for x in (-12.5, 12.5):
                parts.window(f.to(x, t * 0.4, 6), 7, 5, 4, 2)
                fg.box("coping", x - 3.9, -0.45, 5.6, x + 3.9, 0.1, 6)
        else:
            for x in backs:
                parts.window(f.to(-x, t * 0.4, 7.6), 7, 4.6, 4, 2)
                fg.box("coping", -x - 3.9, -0.45, 7.2, -x + 3.9, 0.1, 7.6)
        fg.rod("vent", (0, -0.25, HIGH + 3.4), (0, -0.02, HIGH + 3.4), 1.7, sides=18)
        fg.rod("steel_dark", (0, -0.15, HIGH + 3.4), (0, 0.0, HIGH + 3.4), 2.0, sides=18)
        # Porch and steps.
        f.box("slab", -w / 2 - 3, -7, 0, w / 2 + 3, -1.5, 0.5)
        fg.wavy("corrugated_green", -w / 2 - 3.4, w / 2 + 3.4, -7.2, 0, lambda x: 12.1, 1.6, 0.3, 0.12, rise=1.1) if sgn > 0 else None
        if sgn > 0:
            for x in (-w / 2 - 2.6, w / 2 + 2.6):
                f.block("steel_green", x, -6.4, 0.5, 0.5, 0.5, 11.7)
                fg.beam("steel_green", (x, -6.4, 9.6), (x, -4, 12.2), 0.3)
            fg.box("steel_green", -w / 2 - 3.2, -6.7, 11.6, w / 2 + 3.2, -6.1, 12.1)
    # Roof
    for s in (-1, 1):
        r = k.to(0, D / 2, 0, 90 if s < 0 else -90).ghost()
        over = 2.4
        z0 = HIGH + 0.5 - fall * over
        cells = damage.sheets(r, "corrugated_green", -D / 2 - 2, D / 2 + 2, -a - over, 0, z0, 2.2, 0.32, 0.15, fall * (a + over), 40 + seed * 5 + s, 0.07)
        r.box("steel_light", -D / 2 - 2, -a - over - 0.6, z0 - 0.5, D / 2 + 2, -a - over, z0 + 0.05)
        for x in (-D / 2 + 2, D / 2 - 2):
            r.rod("steel_light", (x, -a - over - 0.3, z0 - 0.4), (x, -a - 0.5, z0 - 2.4), 0.2, sides=6)
            r.rod("steel_light", (x, -a - 0.5, z0 - 2.4), (x, -a - 0.5, 0.6), 0.2, sides=6)
        for x in (-D / 2 - 2, D / 2 + 1.7):
            r.beam("steel_dark", (x + 0.15, -a - over, z0 - 0.15), (x + 0.15, 0, RIDGE + 0.4), 0.3, 0.9)
        c = math.cos(math.atan(fall))
        m = np.eye(4)
        m[1:3, 1:3] = [[c, -c * fall], [c * fall, c]]
        m[1, 3], m[2, 3] = -a, HIGH + 0.4
        damage.roof_solid(r, m, -over, a / c, -0.4, 0.1, cells)
        r.mesh("wood_light", [(-D / 2 + 1, -a + 1, HIGH + fall), (D / 2 - 1, -a + 1, HIGH + fall), (D / 2 - 1, 0, RIDGE), (-D / 2 + 1, 0, RIDGE)], [(3, 2, 1, 0)])
    g.box("steel_green", -0.9, -2, RIDGE + 0.6, 0.9, D + 2, RIDGE + 1.1)
    for i in range(1, n):  # Wooden trusses.
        y = i * step
        g.box("wood_dark", -a + 0.6, y - 0.3, HIGH - 0.9, a - 0.6, y + 0.3, HIGH)
        for s in (-1, 1):
            g.beam("wood_dark", (s * (a - 0.8), y, HIGH + 0.0), (0, y, RIDGE - 0.6), 0.5, 0.7)
            g.beam("wood_dark", (s * a * 0.5, y, HIGH - 0.2), (0, y, HIGH + 4.6), 0.4, 0.4)
        g.beam("wood_dark", (0, y, HIGH - 0.2), (0, y, RIDGE - 0.6), 0.45)


def furnish(k, number):
    """What each barrack has inside. The same frame as the building."""
    lib.load(k.store, "Locker", "Chair", "WallMedkit")
    a = W / 2
    f = 0.56
    for s in (-1, 1):
        for i in range(6):
            y = 18 + i * 11
            wall = s * (a - 1.35)
            yaw = 90 * -s
            k.put("MilitaryBed", wall, y, f, yaw)
            k.put("BunkChest", s * (a - 1.35 - 9.75), y, f, yaw + 0, tag="loot")
            k.mark("Container", s * (a - 1.35 - 9.75), y, f, yaw, prop="BunkChest")
            k.put("Nightstand", wall, y - 3.6, f, yaw)
            k.mark("Container", wall, y - 3.6, f, yaw, prop="Nightstand")
        k.put("Nightstand", wall, 18 + 5 * 11 + 3.6, f, yaw)
        k.mark("Container", wall, 18 + 5 * 11 + 3.6, f, yaw, prop="Nightstand")
        for i in range(6):
            x = s * (4.6 + i * 2.45 + 0.4)
            k.put("Locker", x, D - 2.5, f, 0, tag="loot")
            k.mark("Container", x, D - 2.5, f, 0, prop="Locker")
        k.put("Extinguisher", s * 7.2, 1.05, 2.4, 180)
        k.put("BunkerLamp", s * 7.4, -0.0, 10.4, 0)
    k.put("WallMedkit", 19.5, 1.7, 5, 180, tag="loot")
    k.mark("Container", 19.5, 1.7, 5, 180, prop="WallMedkit")
    g = k.ghost()
    g.box("wood_light", -21, 1.0, 5, -17.6, 1.12, 8)
    for i, (x, z, m) in enumerate(((-20.4, 6.6, "linen"), (-19.2, 6.4, "steel_yellow"), (-18.3, 6.8, "linen"), (-20.1, 5.3, "linen"), (-18.8, 5.3, "plastic_blue"))):
        g.box(m, x - 0.35, 1.12, z, x + 0.35, 1.15, z + 0.95)
    k.put("BarrackTable", 0, 24, f, 90)
    k.put("BarrackTable", 0, 62, f, 90)
    for y in (12, 28, 44, 60, 76):
        for x in (-10, 10):
            k.put("TubeLamp", x, y, HIGH - 1.6, 90)
    parts.doorway(k.to(0, 0.5, 0.5), 9, 9.5, 1, "Door", 100, both=True)
    parts.doorway(k.to(0, D - 0.5, 0.5, 180), 5.6, 9.5, 1, "DoorGrey", 0)
    parts.sign(k, f"BARRACK {number}", 0, -6.7, 13.6, 13, 2.2, 0, "steel_green", "paint_white")
    for s in (-1, 1):
        k.ghost().beam("steel", (s * 5, -6.3, 12), (s * 5, -6.3, 13.4), 0.3)
    parts.sign(k, str(number), -19, -0.05, 9, 4, 4, 0, "band", "paint_white", 3.2, False, "STENCIL")
    for i in (1, 5):  # Under a window, between two pillars.
        k.put("AirUnit", a, (i + 0.5) * D / 7, 3.5, 90)
    k.put("Conduit", 12, D + 0.05, 1.2, 180)
    k.put("Sandbags", -15.4, -4.4, 0)
    k.put("Sandbags", 15.4, -4.4, 0)
    k.put("Bin", 8.9, -1.4, 0.02)


def kitchen_props(store):
    p = kit.prop(store, "Range")  # Stoves with their oven, and the hood over them: 8 x 3.4, with its back at y = 0.
    g = p.ghost()
    g.box("alloy", -4, -3.2, 0.4, 4, 0, 3.4)
    g.box("steel_dark", -3.9, -3.0, 0, 3.9, -0.1, 0.4)
    g.box("iron", -3.9, -3.1, 3.4, 3.9, -0.3, 3.52)
    g.box("alloy", -4, -0.3, 3.4, 4, 0, 5.2)
    for s in (-1, 1):
        g.box("steel_dark", s * 0.2, -3.26, 0.8, s * 3.7, -3.2, 2.5)
        g.rod("alloy", (s * 0.5, -3.42, 2.3), (s * 3.4, -3.42, 2.3), 0.07, sides=6)
        for u in (0.5, 3.4):
            g.rod("alloy", (s * u, -3.42, 2.3), (s * u, -3.2, 2.3), 0.05, sides=5)
    for x in (-3, -1, 1, 3):
        g.rod("steel_dark", (x, -3.34, 2.95), (x, -3.2, 2.95), 0.18, sides=10)
        for y in (-2.4, -1.1):
            g.rod("steel_dark", (x, y, 3.52), (x, y, 3.62), 0.55, sides=14)
    g.drum("alloy", -3, -1.1, 3.62, 0.72, 1.3, 16)
    g.drum("alloy", 1, -1.1, 3.62, 0.8, 1.0, 16)
    g.rod("alloy", (1, -2.4, 3.62), (1, -2.4, 3.85), 0.6, 0.72, 16)
    g.beam("steel_dark", (1, -3.0, 3.78), (1.3, -4.1, 3.95), 0.14, 0.08)
    # The hood, that hangs from the wall.
    g.hexa("alloy", [(-4.2, -3.6, 8.2), (4.2, -3.6, 8.2), (4.2, 0, 8.2), (-4.2, 0, 8.2)], [(-1.4, -1.8, 10.6), (1.4, -1.8, 10.6), (1.4, 0, 10.6), (-1.4, 0, 10.6)])
    g.box("alloy", -4.2, -3.6, 7.7, 4.2, 0, 8.2)
    g.box("vent", -3.8, -3.2, 7.66, 3.8, -0.3, 7.72)
    g.box("duct", -1.1, -1.6, 10.6, 1.1, 0, 12.6)
    p.collide(-4, -3.3, 0, 4, 0, 3.5)
    p.collide(-4.2, -3.6, 7.7, 4.2, 0, 10.6)

    p = kit.prop(store, "SteelCounter")  # 8 x 3, with its back at y = 0.
    g = p.ghost()
    g.box("alloy", -4, -3, 2.95, 4, 0, 3.15)
    g.box("alloy", -3.9, -2.8, 0.7, 3.9, -0.1, 0.82)
    for x in (-3.8, 3.8):
        for y in (-2.8, -0.2):
            g.rod("alloy", (x, y, 0), (x, y, 2.95), 0.1, sides=8)
    for x, h, m in ((-3, 1.2, "alloy"), (-1.5, 0.9, "alloy"), (1.8, 1.1, "plastic_white")):
        g.drum(m, x, -1.4, 0.82, 0.65, h, 14)
    g.box("wood_light", -3.4, -2.6, 3.15, -1.6, -1.4, 3.25)
    g.box("alloy", -3.1, -2.1, 3.25, -2.0, -1.95, 3.28)
    g.drum("alloy", 2.6, -1.1, 3.15, 0.6, 0.7, 14)
    g.drum("plastic_white", 0.6, -0.9, 3.15, 0.5, 0.35, 14)
    p.collide(-4, -3, 0, 4, 0, 3.15)

    p = kit.prop(store, "KitchenSink")  # The same size, with two deep basins and their tap.
    g = p.ghost()
    for x0, x1 in ((-4, -3.4), (-0.2, 0.2), (3.4, 4)):
        g.box("alloy", x0, -3, 2.95, x1, 0, 3.15)
    for y0, y1 in ((-3, -2.6), (-0.7, 0)):
        g.box("alloy", -4, y0, 2.95, 4, y1, 3.15)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.2, s * 3.4))
        g.box("alloy", x0, -2.6, 1.6, x1, -0.7, 1.7)
        for u0, v0, u1, v1 in ((x0, -2.6, x0 + 0.06, -0.7), (x1 - 0.06, -2.6, x1, -0.7), (x0, -2.6, x1, -2.54), (x0, -0.76, x1, -0.7)):
            g.box("alloy", u0, v0, 1.7, u1, v1, 3.0)
        g.rod("alloy", (s * 1.8, -1.6, 1.6), (s * 1.8, -1.6, 0.3), 0.14, sides=8)
        g.pipe("alloy", [(s * 1.8, -0.35, 3.15), (s * 1.8, -0.35, 4.6), (s * 1.8, -1.3, 4.6), (s * 1.8, -1.3, 4.2)], 0.09, 8)
    for x in (-3.8, 3.8):
        for y in (-2.8, -0.2):
            g.rod("alloy", (x, y, 0), (x, y, 2.95), 0.1, sides=8)
    g.rod("alloy", (-1.8, -1.6, 0.4), (1.8, -1.6, 0.4), 0.14, sides=8)
    g.box("alloy", -4, -0.12, 3.15, 4, 0, 4.0)
    p.collide(-4, -3, 0, 4, 0, 3.15)

    p = kit.prop(store, "Fridge")  # Two doors: 5 x 3, lower than the windows.
    g = p.ghost()
    g.box("alloy", -2.5, -2.8, 0.3, 2.5, 0, 7.0, 0.05)
    g.box("steel_dark", -2.4, -2.6, 0, 2.4, -0.1, 0.3)
    for s in (-1, 1):
        g.box("alloy", s * 0.05, -2.98, 0.6, s * 2.42, -2.8, 6.3)
        g.rod("steel_dark", (s * 0.35, -3.12, 3.0), (s * 0.35, -3.12, 4.6), 0.07, sides=6)
        for z in (3.1, 4.5):
            g.rod("steel_dark", (s * 0.35, -3.12, z), (s * 0.35, -2.98, z), 0.05, sides=5)
    g.box("vent", -2.2, -2.86, 6.42, 2.2, -2.8, 6.9)
    p.collide(-2.5, -3, 0, 2.5, 0, 7)

    p = kit.prop(store, "PantryShelf")  # 8 x 2.2, lower than the windows too.
    g = p.ghost()
    for x in (-3.9, 3.9):
        for y in (-2.0, -0.12):
            g.box("alloy", x - 0.1, y - 0.1, 0, x + 0.1, y + 0.1, 7.0)
    for z in (0.5, 2.7, 4.9):
        g.box("alloy", -4, -2.1, z, 4, 0, z + 0.12)
    for i in range(3):  # Sacks, tins and boxes
        g.box("sandbag", -3.7 + i * 1.9, -1.9, 0.62 , -2.0 + i * 1.9, -0.3, 1.7, 0.3)
    g.box("card", 2.2, -1.9, 0.62, 3.7, -0.4, 2.0)
    for i in range(7):
        for j in range(2):
            g.drum(("alloy", "steel_red", "steel_green")[(i + j) % 3], -3.5 + i * 0.62, -1.6 + j * 0.8, 2.82, 0.27, 0.8, 10)
    g.box("card", 1.2, -1.9, 2.82, 2.6, -0.3, 4.2)
    g.box("plastic_blue", 2.8, -1.9, 2.82, 3.8, -0.4, 3.9, 0.06)
    for i in range(4):
        g.box(("plastic_white", "card")[i % 2], -3.7 + i * 1.9, -1.8, 5.02, -2.2 + i * 1.9, -0.3, 6.1 + 0.25 * (i % 2))
    p.collide(-4, -2.1, 0, 4, 0, 6.6)

    p = kit.prop(store, "ServingLine")  # Where the food is given: 16 long. Those who eat pass at -y, with a rail for their trays.
    g = p.ghost()
    g.box("alloy", -8, -1.4, 0.4, 8, 1.4, 3.2)
    g.box("steel_dark", -7.9, -1.3, 0, 7.9, 1.3, 0.4)
    g.box("alloy", -8, -1.5, 3.2, 8, 1.5, 3.35)
    for y in (-2.0, -2.4, -2.8):
        g.rod("alloy", (-8, y, 3.0), (8, y, 3.0), 0.07, sides=6)
    for x in (-7, -2.4, 2.4, 7):
        g.beam("alloy", (x, -1.4, 2.7), (x, -2.85, 2.94), 0.12)
    for i, m in enumerate(("steel_dark", "earth", "steel_dark", "sandbag", "steel_dark")):  # Most of the pans are empty.
        x = -5.6 + i * 2.5
        g.box("steel_dark", x - 1.05, -0.9, 3.35, x + 1.05, 0.9, 3.37)
        g.box(m, x - 0.95, -0.8, 3.37, x + 0.95, 0.8, 3.4)
    for x in (-7.6, 0, 7.6):
        g.rod("alloy", (x, 0.2, 3.35), (x, 0.2, 5.6), 0.09, sides=8)
        g.beam("alloy", (x, 0.2, 5.55), (x, -1.4, 5.0), 0.1)
    g.hexa("glass_dark", [(-7.7, -1.5, 4.95), (7.7, -1.5, 4.95), (7.7, 0.3, 5.6), (-7.7, 0.3, 5.6)], [(-7.7, -1.5, 5.02), (7.7, -1.5, 5.02), (7.7, 0.3, 5.67), (-7.7, 0.3, 5.67)])
    for i in range(6):  # Trays
        g.box("plastic_dark", 6.7, -1.3, 3.36 + i * 0.09, 7.9, -0.1, 3.42 + i * 0.09)
    p.collide(-8, -1.5, 0, 8, 1.5, 3.35)
    p.collide(-8, -2.85, 2.7, 8, -1.5, 3.1)


def outside(k, words, size, number=None):
    """Doors, lamps and name of a building made with barrack(), as those of the barracks."""
    W, D = size
    parts.doorway(k.to(0, 0.5, 0.5), 9, 9.5, 1, "Door", 100, both=True)
    parts.doorway(k.to(0, D - 0.5, 0.5, 180), 5.6, 9.5, 1, "DoorGrey", 70)
    parts.sign(k, words, 0, -6.7, 13.6, 13, 2.2, 0, "steel_green", "paint_white")
    for s in (-1, 1):
        k.ghost().beam("steel", (s * 5, -6.3, 12), (s * 5, -6.3, 13.4), 0.3)
        k.put("Extinguisher", s * 7.2, 1.05, 2.4, 180)
        k.put("BunkerLamp", s * 7.4, -0.0, 10.4, 0)
    k.put("Bin", 8.9, -1.4, 0.02)


def mess(k):
    """Where the six barracks eat: twelve tables, and the kitchen behind a wall with its serving hatch."""
    W, D = MESS
    f = 0.56
    outside(k, "MESS HALL", MESS)
    for x in (-17.9, -9.4, 9.4, 17.9):
        for y in (7.4, 16.8, 26.2):
            k.put("BarrackTable", x, y, f, 90)
    # The wall between both, with the hatch and a door.
    wall = 34.2
    k.wall("plaster", (-22, wall), (22, wall), 0.5, HIGH, 0.6, [(3.6, 20.4, 3.4, 9.0), (28.2, 33.8, 0.5, 9.5)])
    g = k.ghost()
    g.box("steel_light", -18.6, wall - 0.5, 8.9, -1.4, wall + 0.5, 9.2)
    for x in (-18.5, -1.5):
        g.box("steel_light", x - 0.12, wall - 0.45, 3.4, x + 0.12, wall + 0.45, 9.0)
    k.put("ServingLine", -10, wall - 1.1, f)
    parts.doorway(k.to(9, wall, 0.5), 5.6, 9, 0.6, "DoorWhite", 75)
    parts.sign(k, "KITCHEN", 9, wall - 0.3, 10.8, 5.6, 1.2, 0, "steel_navy")
    parts.sign(k, "TODAY  -  RATIONS ONLY", -10, wall - 0.3, 10.8, 13, 1.6, 0, "steel_green")
    # Kitchen: y 34.5..49
    for x in (-17.4, -8.8):
        k.put("Range", x, D - 1, f, 0)
        g.rod("steel_light", (x, D - 1.8, 13), (x, D + 0.5, 13), 0.7, sides=14)  # The smoke, out by the back.
        g.lathe("steel_light", x, D + 0.7, [(0, 12), (0.75, 12), (0.75, 20.5), (0, 20.5)], 14)
        g.lathe("steel_dark", x, D + 0.7, [(0, 20.9), (1.2, 20.9), (0, 21.7)], 14)
        for a in (0, 120, 240):
            q = g.to(x, D + 0.7, 0, a)
            q.box("steel_dark", 0.6, -0.05, 20.2, 0.72, 0.05, 21.0)
        g.box("steel_dark", x - 0.8, D - 0.1, 16.4, x + 0.8, D + 0.2, 16.7)
    k.put("KitchenSink", 8.8, D - 1, f, 0)
    k.put("SteelCounter", 17.4, D - 1, f, 0)
    for y in (40.6, 46.0 - 0.1):
        k.put("Fridge", 21.85, y - 0.6, f, -90) if y < 42 else None
    k.put("PantryShelf", -21.85, 39.4, f, 90)
    for x in (-13.2, -4.8):  # A table to work at, in the middle.
        k.put("SteelCounter", x, 41.8, f, 0)
    lib.load(k.store, "WoodenCrate")
    k.put("WoodenCrate", 16.4, 37.2, f, 0, tag="loot")
    k.mark("Container", 16.4, 37.2, f, 0, prop="WoodenCrate")
    k.put("Extinguisher", 4.2, D - 1.05, 2.4, 0)
    k.put("Bin", 13.4, 36, f)
    for y in (9, 22, 41):
        for x in (-10, 10):
            k.put("TubeLamp", x, y, HIGH - 1.6, 90)
    k.put("Conduit", 12, D + 0.05, 1.2, 180)
    k.put("Pallet", 13, D + 4.4, 0, 0)
    for x, y in ((-6.6, D + 5.4), (-9.4, D + 5.2)):
        k.put("Barrel", x, y, 0)


def wash(k):
    """Six toilets at one side, five showers at the other and the sinks in the middle."""
    W, D = WASH
    f = 0.56
    outside(k, "WASH BLOCK", WASH)
    a = W / 2 - 1.15
    for i in range(6):
        k.put(("ToiletStall", "ToiletStallOpen")[i % 3 == 1], -a, 2.7 + 2.1 + i * 4.2, f, 90)
    for i in range(5):
        k.put("Shower", a, 4.6 + i * 5.1, f, -90)
    k.wall("tile", (0, 9.6), (0, 20.4), 0.5, 8.4, 0.5)
    k.ghost().box("coping", -0.35, 9.5, 8.4, 0.35, 20.5, 8.6)
    for s in (-1, 1):
        k.put("Sinks", s * 0.25, 15, f, 90 * s)
    for y in (5, 25):
        for x in (-4, 4):
            k.put("TubeLamp", x, y, HIGH - 1.6, 90)
    k.put("Bin", 0, 22.4, f)
    k.put("Conduit", 12, D + 0.05, 1.2, 180)


def build(k):
    if "MilitaryBed" not in k.store.props:
        props(k.store)
    if "Range" not in k.store.props:
        kitchen_props(k.store)
        barrack(kit.prop(k.store, "BarrackMess"), 2, MESS, 4, "smooth", "wood", (13.1,))
        barrack(kit.prop(k.store, "BarrackWash"), 3, WASH, 3, "epoxy", "tile", ())
    k = k.of("Barracks")
    for i in range(6):
        b = k.to(-502 + i * 62, -128)
        b.put("Barrack 2" if i % 2 else "Barrack", 0, 0)
        furnish(b, i + 1)
    b = k.to(MESS_X, FRONT, 0, 180)
    b.put("BarrackMess", 0, 0)
    mess(b)
    for x in WASH_X:
        b = k.to(x, FRONT, 0, 180)
        b.put("BarrackWash", 0, 0)
        wash(b)


def one(k):
    props(k.store)
    k.put("Barrack", 0, 0)
    furnish(k, 1)
