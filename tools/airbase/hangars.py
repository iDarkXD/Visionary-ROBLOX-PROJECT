"""Hangars: concrete pillars, windows with bars over steel braces, trusses, padded columns and corrugated doors."""

import math

import kit
import damage
import lib
import parts


def column(store, high=34):
    """As those of the second reference."""
    name = "PaddedColumn" if high == 34 else f"PaddedColumn {high}"
    if name in store.props:
        return name
    p = kit.prop(store, name)
    h = high - 34
    g = p.ghost()
    g.lathe("steel_green", 0, 0, [(0, 0), (2.3, 0), (2.45, 0.6), (2.5, 6), (2.3, 9.5), (1.85, 12.2), (1.6, 12.8), (0, 12.8)], 14)
    for i in range(7):
        a = 2 * math.pi * i / 7
        g.beam("paint_green", (math.cos(a) * 2.47, math.sin(a) * 2.47, 0.6), (math.cos(a) * 2.5, math.sin(a) * 2.5, 6), 0.16, 0.1, up=(math.cos(a), math.sin(a), 0))
    g.rod("steel_white", (0, 0, 12.6), (0, 0, 33 + h), 1.65, sides=16)
    for z in (14.2, 20.5 + h / 2, 27 + h):
        g.rod("steel_dark", (0, 0, z), (0, 0, z + 0.3), 1.8, sides=16)
        for i in range(3):
            a = 2 * math.pi * i / 3 + 0.4
            g.to(math.cos(a) * 1.7, math.sin(a) * 1.7, z, math.degrees(a)).box("steel_light", -0.15, -0.5, -0.7, 0.45, 0.5, 1.0, 0.12)
    g.lathe("steel_white", 0, 0, [(1.65, 31 + h), (2.3, 32.2 + h), (2.3, 33 + h), (0, 33 + h)], 16)
    g.box("coping", -2.2, -2.2, 33 + h, 2.2, 2.2, high)
    p.collide(-1.8, -1.8, 0, 1.8, 1.8, high)
    return name


def props(store):
    column(store)

    p = kit.prop(store, "CraneHook").ghost()  # Hangs from z = 0.
    p.box("steel_yellow", -1.8, -1.2, -1.4, 1.8, 1.2, 0)
    p.rod("steel_dark", (-1.2, 0, -1.4), (1.2, 0, -1.4), 0.8, sides=12)
    for x in (-0.6, 0.6):
        for i in range(9):
            z = -2 - i * 1.0
            p.box("steel_light", x - (0.22 if i % 2 else 0.08), -0.08 if i % 2 else -0.22, z - 0.65, x + (0.22 if i % 2 else 0.08), 0.08 if i % 2 else 0.22, z + 0.45)
    p.box("steel_yellow", -1.2, -0.55, -13.2, 1.2, 0.55, -10.4, 0.25)
    p.rod("steel_dark", (0, 0, -13.1), (0, 0, -14.2), 0.3, sides=8)
    arc = [(0, -14.2), (0.85, -14.9), (1.0, -15.9), (0.45, -16.8), (-0.45, -16.8), (-0.95, -16.0)]
    for (a, b), (c, d) in zip(arc, arc[1:]):
        p.rod("iron", (a, 0, b), (c, 0, d), 0.3, 0.26, 8)

    p = kit.prop(store, "Workbench")  # Looks to -y.
    g = p.ghost()
    g.box("wood_old", -5, -1.7, 3, 5, 1.7, 3.35)
    g.box("steel_dark", -5.05, -1.75, 2.8, 5.05, 1.75, 3.02)
    for x in (-4.6, 4.6):
        for y in (-1.4, 1.4):
            g.box("steel_green", x - 0.2, y - 0.2, 0, x + 0.2, y + 0.2, 2.8)
    g.box("steel_green", -4.8, -1.5, 0.7, 4.8, 1.5, 0.9)
    g.box("steel_red", 1.4, -1.6, 1.0, 4.4, 1.4, 2.8, 0.06)
    for z in (1.15, 1.7, 2.25):
        g.box("alloy", 1.6, -1.68, z, 4.2, -1.6, z + 0.45)
    g.box("steel_grey", -5, 1.5, 3.35, 5, 1.75, 8)
    for i in range(9):
        x = -4.3 + i * 1.05
        kind = i % 4
        if kind == 0:
            g.box("steel_light", x - 0.1, 1.38, 4.8, x + 0.1, 1.5, 6.6)
            g.box("steel_light", x - 0.25, 1.36, 6.5, x + 0.25, 1.5, 6.95)
        elif kind == 1:
            g.rod("plastic_red", (x, 1.35, 5.8), (x, 1.35, 6.7), 0.14, sides=6)
            g.rod("steel_light", (x, 1.35, 4.9), (x, 1.35, 5.8), 0.06, sides=6)
        elif kind == 2:
            g.box("wood_light", x - 0.08, 1.36, 4.7, x + 0.08, 1.5, 6.3)
            g.box("iron", x - 0.45, 1.3, 6.3, x + 0.45, 1.5, 6.7)
        else:
            g.rod("steel_light", (x, 1.45, 6.1), (x, 1.32, 6.1), 0.55, sides=12)
            g.rod("steel_dark", (x, 1.34, 6.1), (x, 1.3, 6.1), 0.35, sides=12)
    g.box("iron", -3.6, -1.3, 3.35, -2.6, 0.2, 3.9)
    g.box("iron", -3.7, -1.5, 3.9, -2.5, -0.9, 4.7)
    g.box("iron", -3.7, -0.5, 3.9, -2.5, 0.1, 4.7)
    g.rod("steel_light", (-3.1, -2.3, 4.1), (-3.1, -0.9, 4.1), 0.12, sides=6)
    g.box("card", -1.4, -0.4, 3.35, 0.4, 1, 4.4)
    g.rod("steel_olive", (1.4, 0.5, 3.35), (1.4, 0.5, 4.5), 0.4, sides=10)
    p.collide(-5, -1.7, 0, 5, 1.7, 3.35)
    p.collide(-5, 1.4, 3.35, 5, 1.75, 8)

    p = kit.prop(store, "Rack")  # Industrial shelves: 10 long, 3.2 deep, 11 high.
    g = p.ghost()
    for x in (-5, 5):
        for y in (-1.5, 1.5):
            g.box("steel_navy", x - 0.18, y - 0.18, 0, x + 0.18, y + 0.18, 11)
        for z in (0.6, 4.2, 7.8):
            g.beam("steel_navy", (x, -1.5, z), (x, 1.5, z + 2.8), 0.15)
    for z in (0.6, 4.1, 7.6, 10.8):
        for y in (-1.5, 1.5):
            g.box("plastic_orange", -5, y - 0.12, z, 5, y + 0.12, z + 0.45)
        g.box("grate", -4.9, -1.5, z + 0.36, 4.9, 1.5, z + 0.46)
    p.collide(-5, -1.6, 0, 5, 1.6, 11)

    p = kit.prop(store, "PartsRack")  # The same with parts of vehicles.
    g = p.ghost()
    for x in (-5, 5):
        for y in (-1.5, 1.5):
            g.box("steel_navy", x - 0.18, y - 0.18, 0, x + 0.18, y + 0.18, 11)
        for z in (0.6, 4.2, 7.8):
            g.beam("steel_navy", (x, -1.5, z), (x, 1.5, z + 2.8), 0.15)
    for z in (0.6, 4.1, 7.6, 10.8):
        for y in (-1.5, 1.5):
            g.box("plastic_orange", -5, y - 0.12, z, 5, y + 0.12, z + 0.45)
        g.box("grate", -4.9, -1.5, z + 0.36, 4.9, 1.5, z + 0.46)
    for i, x in enumerate((-3.6, -2.5, -1.4, -0.3)):  # Tyres standing.
        g.tilt(__import__("numpy").array([[0, 0, 1, x], [1, 0, 0, 0], [0, 1, 0, 2.62], [0, 0, 0, 1]], float)).lathe("tyre", 0, 0, [(0.8, -0.35), (1.35, -0.42), (1.55, -0.3), (1.55, 0.3), (1.35, 0.42), (0.8, 0.35), (0.8, -0.35)], 14)
    g.box("steel_grey", 1, -1.1, 1.06, 4.2, 1.1, 2.9, 0.2)
    for x in (1.5, 2.3, 3.1, 3.9):
        g.rod("steel_dark", (x - 0.1, 0, 2.9), (x - 0.1, 0, 3.4), 0.25, sides=8)
    for x in (-4, -2.6):
        g.rod("steel_light", (x, -1.1, 5.2), (x, 1.1, 5.2), 0.62, sides=12)
    g.box("card", -1.4, -1.1, 4.56, 0.6, 1, 6.1)
    g.box("card", 0.9, -1.2, 4.56, 2.4, 0.7, 5.8)
    g.box("plastic_blue", 2.8, -1.2, 4.56, 4.5, 1.1, 5.7, 0.1)
    for i in range(3):
        g.rod("copper", (-4.4, -0.8 + i * 0.8, 8.4), (0.2, -0.8 + i * 0.8, 8.4), 0.3, sides=8)
    g.box("plastic_red", 1, -1.1, 8.06, 2.6, 1.1, 9.2, 0.1)
    g.box("steel_olive", 2.9, -1.1, 8.06, 4.5, 1.1, 9.6, 0.1)
    p.collide(-5, -1.6, 0, 5, 1.6, 11)

    p = kit.prop(store, "HangarConsole")  # The desk with a slanted screen of the second reference.
    g = p.ghost()
    g.prism("steel_navy", [(-1.6, 0), (1.6, 0), (1.6, 6.4), (0.9, 6.4), (-0.2, 3.7), (-1.6, 3.4)], "x", -2.8, 2.8)
    g.box("steel_dark", -2.4, -1.68, 0.5, -0.1, -1.6, 3)
    g.box("steel_dark", 0.1, -1.68, 0.5, 2.4, -1.6, 1.6)
    g.box("steel_dark", 0.1, -1.68, 1.8, 2.4, -1.6, 3)
    ang = math.degrees(math.atan2(2.7, 1.1))
    k = g.to(0, -0.22, 3.72)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    q = [(-2.4, 0.08 * c + -0.09, 0.25), (2.4, 0.08 * c - 0.09, 0.25), (2.4, 0.95, 2.5), (-2.4, 0.95, 2.5)]
    k.mesh("pic_screen_vehicles", q, [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]])
    p.collide(-2.8, -1.6, 0, 2.8, 1.6, 6.4)

    p = kit.prop(store, "WheelStairs")  # Steps on wheels to go up to a cabin.
    parts.stairs(p.to(0, -4.5, 0), 3.4, 9, 8, "plate_yellow", "steel_yellow", "open", rail_mat="steel_yellow")
    p.box("plate_yellow", -1.7, 3.5, 8.8, 1.7, 6.5, 9)
    g = p.ghost()
    for x in (-1.6, 1.6):
        g.box("steel_yellow", x - 0.15, 6.2, 0.8, x + 0.15, 6.5, 12.4)
        g.box("steel_yellow", x - 0.15, 3.6, 0.8, x + 0.15, 3.9, 8.8)
        g.box("steel_yellow", x - 0.12, 3.6, 12.1, x + 0.12, 6.5, 12.4)
        g.box("steel_yellow", x - 0.15, -4.5, 0.8, x + 0.15, 6.5, 1.1)
        for y in (-3.8, 6):
            g.rod("tyre", (x - 0.2, y, 0.55), (x + 0.2, y, 0.55), 0.55, sides=12)


def door_leaf(store, name, w, h):
    """A leaf of a hangar door, from x = 0 to w: wide horizontal waves, bolts, a row of glass. As the fourth reference."""
    if name in store.props:
        return
    p = kit.prop(store, name)
    g = p.ghost()
    band = (h * 0.62, h * 0.62 + 3.2)
    g.box("steel_dark", 0, -0.5, 0.5, 0.6, 0.5, h)
    g.box("steel_dark", w - 0.6, -0.5, 0.5, w, 0.5, h)
    for z in (0.5, band[0] - 0.4, band[1], h - 0.6):
        g.box("steel_dark", 0, -0.5, z, w, 0.5, z + 0.5)
    for a, b in ((1, band[0] - 0.4), (band[1] + 0.5, h - 0.6)):
        n = max(1, round((b - a) / 3.4))
        s = (b - a) / n
        line = []
        for i in range(n):
            z = a + i * s
            line += [(-0.12, z), (-0.12, z + s * 0.3), (0.34, z + s * 0.45), (0.34, z + s * 0.85)]
            for x in (w * 0.08, w * 0.36, w * 0.64, w * 0.92):
                for d in (-1, 1):
                    g.rod("steel_light", (x, 0.12 * d, z + s * 0.15), (x, 0.32 * d, z + s * 0.15), 0.22, sides=8)
        line.append((-0.12, b))
        for d in (-1, 1):
            q = [(d * (y + 0.0) - (0.12 if d > 0 else -0.12) * 0, z) for y, z in line]
            pts = [(0.6, y, z) for y, z in q] + [(w - 0.6, y, z) for y, z in q]
            m = len(q)
            f = [(i, m + i, m + i + 1, i + 1) if d < 0 else (i, i + 1, m + i + 1, m + i) for i in range(m - 1)]
            g.mesh("corrugated_rust", pts, f)
    g.box("glass_dark", 0.6, -0.08, band[0], w - 0.6, 0.08, band[1] + 0.1)
    n = max(2, round((w - 1.2) / 5))
    for i in range(1, n):
        x = 0.6 + (w - 1.2) * i / n
        g.box("steel_dark", x - 0.15, -0.3, band[0], x + 0.15, 0.3, band[1])
    for x in (2.5, w - 2.5):
        g.rod("steel_dark", (x, -0.35, 0.5), (x, 0.35, 0.5), 0.48, sides=12)
    p.collide(0, -0.5, 0, w, 0.5, h)


def shell(k, w, d, title, high=34, ridge=46, bays=4, front=0.72, open_back=False):
    """The building, with its front at y = 0 looking to -y. Returns where its columns are along y."""
    s = k.store
    g = k.ghost()
    a, step = w / 2, d / bays
    gap = w * front
    slope = lambda x: high + (ridge - high) * (1 - abs(x) / a)
    k.box("slab", -a - 1, -1, -1, a + 1, d + 1, 0.0, solid=True)
    g.box("floor_dark", -a + 1.5, 0, 0, a - 1.5, d - 1.5, 0.04)
    # Side walls, by bays. Local x of each wall runs along it, with the outside at -y.
    sides = [((a, 0), (a, d), 90), ((-a, d), (-a, 0), -90)]
    if not open_back:
        sides.append(((a, d), (-a, d), 180))
    for start, end, yaw in sides:
        length = math.dist(start, end)
        n = max(2, round(length / step))
        u = length / n
        f = k.to(*start, 0, yaw)
        fg = f.ghost()
        for i in range(n):
            m = f.to((i + 0.5) * u, 0, 0)
            mg = m.ghost()
            b = u / 2
            half = min(b - 4, 9)
            m.wall("wall", (-b, 0.75), (b, 0.75), 0, high, 1.5, [(b - half, b + half, 17, 27)])
            mg.box("wall_dark", -b, -0.35, 0, b, 0.1, 4)
            for y, r in ((-0.05, -1), (1.55, 1)):  # Steel braces outside and inside.
                for z in (4.2, 14.2):
                    mg.box("steel_grey", -b + 2, y - (0.6 if r < 0 else 0), z, b - 2, y + (0.6 if r > 0 else 0), z + 0.9)
                mg.beam("steel_grey", (-b + 2.3, y + r * 0.3, 5), (b - 2.3, y + r * 0.3, 14.4), 0.7, 0.35, up=(0, 1, 0))
                mg.beam("steel_grey", (b - 2.3, y + r * 0.3, 5), (-b + 2.3, y + r * 0.3, 14.4), 0.7, 0.35, up=(0, 1, 0))
            mg.prism("coping", [(-0.9, 15.6), (0.05, 15.6), (0.05, 16.6), (-0.9, 16.3)], "x", -b + 1.9, b - 1.9)
            parts.window(m.to(0, 0.75, 17), half * 2, 10, 5, 4, glass="glass")
            # The overhang over the windows.
            mg.prism("wall_dark", [(0, 28), (-1, 28), (-2.4, 31), (-2.4, high + 0.6), (0, high + 0.6)], "x", -b, b)
        for i in range(n + 1):
            x = i * u
            pg = f.to(x, 0, 0)
            pg.ghost().prism("smooth", [(0.1, 0), (-3, 0), (-3, high - 3), (-2, high + 0.6), (0.1, high + 0.6)], "x", -1.9, 1.9)
            pg.collide(-1.9, -3, 0, 1.9, 0, high)
            pg.ghost().prism("smooth", [(1.4, 0), (2.8, 0), (2.8, high), (1.4, high)], "x", -1.6, 1.6)
            if i < n:
                pass
    # Front: two short walls, the lintel with the name, and the doors on two tracks.
    for sgn in (-1, 1):
        x0, x1 = sorted((sgn * gap / 2, sgn * a))
        k.box("wall", x0, 0, 0, x1, 1.6, high)
        g.box("wall_dark", x0, -0.35, 0, x1, 0, 4)
        g.box("band", x0, -0.12, 22, x1, 0, 26)
        g.box("smooth", sgn * gap / 2 - (1.6 if sgn < 0 else -0.0) - (0 if sgn < 0 else 0), -0.8, 0, sgn * gap / 2 + (0 if sgn < 0 else 1.6), 2, high)
    door = high - 5
    k.box("wall", -gap / 2, 0, door + 0.2, gap / 2, 1.6, high)
    g.box("steel", -a, 1.8, door - 0.2, a, 5, door + 0.8)
    g.box("steel_yellow", -gap / 2, -0.25, door + 0.2, gap / 2, 0, door + 1.2)
    # Gables: front and back.
    for y0, y1 in ((0, 1.6), (d - 1.6, d)):
        g.prism("wall", [(-a, high), (a, high), (0, ridge)], "y", y0, y1)
        k.collide(-a * 0.55, y0, high, a * 0.55, y1, high + (ridge - high) * 0.45)
    g.prism("band", [(-a, high), (a, high), (a, high + 0.3), (0, ridge + 0.3), (-a, high + 0.3)], "y", -0.35, 0)
    k.box("steel_dark", -w * 0.24, -0.9, high + 0.9, w * 0.24, -0.3, high + 7.4, solid=False)
    g.text("paint_white", title, 0, -0.9, high + 2.2, 5.2, font="STENCIL")
    for x in (-w * 0.2, 0, w * 0.2):
        g.beam("steel", (x, -0.4, high + 7.3), (x, -3, high + 9), 0.25)
        g.hexa("steel_dark", [(x - 0.9, -3.8, high + 8.4), (x + 0.9, -3.8, high + 8.4), (x + 0.9, -2.6, high + 8.9), (x - 0.9, -2.6, high + 8.9)], [(x - 0.7, -3.6, high + 9.1), (x + 0.7, -3.6, high + 9.1), (x + 0.7, -2.6, high + 9.5), (x - 0.7, -2.6, high + 9.5)])
        g.box("glow", x - 0.7, -3.5, high + 8.42, x + 0.7, -2.9, high + 8.5)
        k.light(x, -4, high + 6.5, power=0.9, reach=28)
    leafw = gap / 4
    name = f"HangarLeaf {leafw:.1f}"
    door_leaf(s, name, leafw + 0.5, door)
    for y in (2.6, 4.2):
        g.box("steel_light", -a + 1.6, y - 0.12, 0.02, a - 1.6, y + 0.12, 0.16)
    room = a - 1.6 - gap / 2  # What a leaf can hide behind the wall.
    for sgn, yaw in ((1, 0), (-1, 180)):
        x = gap / 2 + room - leafw - 0.5
        for y in (2.6, 4.2):
            k.put(name, sgn * x, y, 0.02, yaw, tag="hangar door")
            k.mark("SlidingGate", sgn * x, y, 0, yaw, gate=title, closed=-(x - (0 if y < 3 else leafw)), leaf=name, w=leafw, h=door)
    # The roof: two sheets, a gutter, vents, and what holds it.
    over = 3.5
    fall = (ridge - high) / a
    for sgn in (-1, 1):
        r = k.to(0, d / 2, 0, 90 if sgn < 0 else -90).ghost()
        # Here x runs along the hangar and y goes up to the ridge.
        z0 = high + 1.4 - fall * over
        cells = damage.sheets(r, "corrugated", -d / 2 - 2.5, d / 2 + 2.5, -a - over, 0, z0, 2.6, 0.45, 0.15, fall * (a + over), sum(map(ord, title)) * 2 + sgn)
        r.box("steel_light", -d / 2 - 2.5, -a - over - 0.9, z0 - 0.7, d / 2 + 2.5, -a - over, z0 + 0.1)
        ang = math.atan(fall)
        for x in (-d / 2 - 2.6, d / 2 + 2.3):
            r.beam("steel_dark", (x + 0.15, -a - over, z0 - 0.3), (x + 0.15, 0, ridge + 1.1), 0.4, 1.3)
        n = 5
        for i in range(1, n + 1):
            f = i / (n + 0.5)
            y = -a * (1 - f)
            r.box("steel_dark", -d / 2, y - 0.25, high + fall * a * f + 0.35, d / 2, y + 0.25, high + fall * a * f + 1.05)
        import numpy as np

        m = np.eye(4)
        c, q = math.cos(ang), math.sin(ang)
        m[1:3, 1:3] = [[c, -q], [q, c]]
        m[2, 3] = high + 1.6
        m[1, 3] = -a
        damage.roof_solid(r, m, -over, a / c, -0.5, 0.2, cells)
    g.box("steel_grey", -1.4, -2.5, ridge + 1.2, 1.4, d + 2.5, ridge + 1.9)
    for i in range(3):
        y = d * (i + 0.5) / 3
        g.rod("steel_light", (0, y, ridge + 1.6), (0, y, ridge + 4), 1.5, sides=14)
        g.lathe("steel_light", 0, y, [(0, ridge + 4), (2.3, ridge + 4), (2.3, ridge + 4.5), (0, ridge + 5.8)], 14)
    for i in range(bays + 1):
        y = max(2.4 + 3.4, min(d - 2.4, i * step))
        truss(k.to(0, y, 0), w - 3, high, fall)
    return step, gap


def truss(k, w, high, fall):
    g = k.ghost()
    a = w / 2
    top = lambda x: high + 0.2 + (a + 1.5 - abs(x)) * fall
    low = high - 1.6
    for y in (-0.45, 0.45):
        g.box("steel_dark", -a, y - 0.2, low, a, y + 0.2, low + 0.9)
        g.beam("steel_dark", (-a, y, top(a) - 0.3), (0, y, top(0) - 0.3), 0.4, 0.9)
        g.beam("steel_dark", (0, y, top(0) - 0.3), (a, y, top(a) - 0.3), 0.4, 0.9)
    n = 10
    for i in range(n):
        x0, x1 = -a + w * i / n, -a + w * (i + 1) / n
        up = i % 2 == 0
        p, q = ((x0, 0, low + 0.5), (x1, 0, top(x1) - 0.4)) if up else ((x0, 0, top(x0) - 0.4), (x1, 0, low + 0.5))
        g.beam("steel_dark", p, q, 0.55, 0.4)
        if i:
            g.beam("steel_dark", (x0, 0, low + 0.4), (x0, 0, top(x0) - 0.4), 0.4, 0.4)


def crane(k, w, y0, y1, high, at):
    """A bridge crane between two rails, with its hook."""
    g = k.ghost()
    a = w / 2
    z = high - 5.4
    for x in (-a, a):
        g.steel("steel_grey", (x, y0, z), (x, y1, z), 1.2, 1.8)
        g.box("steel_dark", x - 0.4, y0 - 0.4, high - 2.0, x + 0.4, y1 + 0.4, high - 1.55)
        n = max(2, round((y1 - y0) / 24))
        for i in range(n + 1):
            y = y0 + (y1 - y0) * i / n
            g.beam("steel_dark", (x, y, z + 0.8), (x, y, high - 1.4), 0.5)
    for y in (at - 1.6, at + 1.6):
        g.steel("steel_yellow", (-a - 0.4, y, z + 2), (a + 0.4, y, z + 2), 1.0, 2.0)
    for x in (-a, a):
        g.box("steel_dark", x - 0.8, at - 2.8, z + 0.9, x + 0.8, at + 2.8, z + 2.2)
    g.box("steel_yellow", -3.6, at - 2.4, z + 3, 0.4, at + 2.4, z + 4.2, 0.2)
    k.put("CraneHook", -1.6, at, z + 3, 0)


def floor_marks(k, w, d, gap):
    g = k.ghost()
    for x in (-gap * 0.42, gap * 0.42):
        g.box("wall", x - 2.3, 4, 0.03, x + 2.3, d - 6, 0.07)
        n = int((d - 14) / 13)
        for i in range(n):
            y = 7 + i * 13
            g.box("grate_dark", x - 1.3, y, 0.06, x + 1.3, y + 11, 0.1)
            g.box("steel", x - 1.45, y - 0.15, 0.05, x + 1.45, y, 0.12)
            g.box("steel", x - 1.45, y + 11, 0.05, x + 1.45, y + 11.15, 0.12)
        parts.line(k, "paint_yellow", (x - 3.4 * math.copysign(1, x), 4), (x - 3.4 * math.copysign(1, x), d - 6), 0.7, 0.045)
    parts.line(k, "paint_white", (0, 2), (0, d - 10), 0.5, 0.045)
    for x in (-1, 1):
        parts.hatch(k, "paint_yellow", min(x * gap * 0.1, x * gap * 0.3), 8, max(x * gap * 0.1, x * gap * 0.3), 15, 0.045, 3.6, 1.0, 0.5)
    parts.hatch(k, "paint_yellow", -gap / 2, -7, gap / 2, -1.5, 0.05, 6, 2, 0.7)


def inside(k, w, d, step, bays, high, lamps=True):
    """Columns, lamps, fire extinguishers and electric boxes."""
    a = w / 2
    for i in range(1, bays):
        for s in (-1, 1):
            k.put(column(k.store, high), s * (a - 6), i * step, 0, i * 40)
    if lamps:
        for x in (-w * 0.3, 0, w * 0.3):  # What they hang from, over the trusses.
            for q in (-3.4, 3.4):
                k.ghost().box("steel_dark", x + q - 0.2, 1, high - 0.75, x + q + 0.2, bays * step - 1, high - 0.45)
        for i in range(bays):
            for x in (-w * 0.3, 0, w * 0.3):
                k.put("TubeLamp", x, (i + 0.5) * step, high - 7.6, 0)
    for s in (-1, 1):
        for y, n, z0, z1 in ((step * 0.5 + 4, 1.1, 1.8, 6.2), (step * 1.5, 1.7, 1.6, 9.9)):  # On a plate over the braces.
            k.ghost().box("steel_dark", min(s * (a - 1.5), s * (a - 2.2)), y - n, z0, max(s * (a - 1.5), s * (a - 2.2)), y + n, z1)
        k.put("Extinguisher", s * (a - 2.2), step * 0.5 + 4, 2.4, -90 * s)
        k.put("Conduit", s * (a - 2.2), step * 1.5, 2, -90 * s)


def back_row(k, w, d, seed=0):
    """What stands against the back wall."""
    y = d - 1.5
    lib.load(k.store, "WeaponCabinet", "ToolCart", "Locker", "MilitaryCrate", "WoodenCrate", "AmmoBox", "JetEngine_0", "WeaponCart_0")
    a = w / 2 - 6
    row = ["Workbench", "PartsRack", "WeaponCabinet", "WeaponCabinet", "Workbench", "PartsRack", "PartsRack"]
    row = row[seed % 3 :] + row[: seed % 3]
    size = {"Workbench": (10, 1.8), "PartsRack": (10.6, 1.7), "WeaponCabinet": (5.5, 1.5)}
    x = -a
    for name in row:
        s, deep = size[name]
        if x + s > a:
            break
        k.put(name, x + s / 2, y - deep - 1.4, 0, 0, tag="loot" if name == "WeaponCabinet" else None)
        if name == "WeaponCabinet":
            k.mark("Container", x + s / 2, y - deep - 1.4, 0, 0, prop="WeaponCabinet")
        x += s + 2.2


def loot(k, name, x, y, z=0, yaw=0):
    """An interactive prop of the game, and its mark."""
    lib.load(k.store, name)
    k.put(name, x, y, z, yaw, tag="loot")
    k.mark("Container", x, y, z, yaw, prop=name)


def aircraft(k, title, jets, seed):
    w, d, high = 120, 100, 34
    step, gap = shell(k, w, d, title, high, 47, 4)
    floor_marks(k, w, d, gap)
    inside(k, w, d, step, 4, high)
    crane(k, 62, 12, d - 8, high, 58 + seed * 9)
    back_row(k, w, d, seed)
    lib.load(k.store, *[j[0] for j in jets], "JetEngine_0", "WeaponCart_0", "Tug_0")
    for name, x, y, yaw in jets:
        k.put(name, x, y, 0.04, yaw)
    s = 1 if seed % 2 else -1
    k.put("JetEngine_0", s * 45, 76, 0, 0)
    k.put("WeaponCart_0", -s * 46, 62, 0, 90)
    k.put("WheelStairs", -s * 44, 40, 0, 0)
    k.put("HangarConsole", s * 47, 30, 0, -90 * s)
    loot(k, "ToolCart", s * 35, 72, 0, 20)
    loot(k, "MilitaryCrate", -s * 49, 80, 0, 90)
    loot(k, "WoodenCrate", s * 49.6, 62.4, 0, 80)
    loot(k, "WoodenCrate", s * 49.8, 57.6, 0, 95)
    for i in range(3):
        k.put("Barrel", -s * (50 - i * 2.8), 22 + (i % 2) * 1.6, 0)
    for x, y in ((-20, 6), (20, 6), (-8, 6), (8, 6)):
        k.put("Cone", x, y, 0.04)
    k.put("Tug_0", -s * 36.5, 24, 0, 180)


def helicopters(k, title, ship, seed):
    w, d, high = 90, 100, 34
    step, gap = shell(k, w, d, title, high, 45, 4)
    floor_marks(k, w, d, gap)
    inside(k, w, d, step, 4, high)
    crane(k, 46, 12, d - 8, high, 83)  # The hook waits behind the helicopter.
    back_row(k, w, d, seed)
    lib.load(k.store, ship)
    k.put(ship, 0, 44, 0.04, 0)
    s = 1 if seed % 2 else -1
    k.put("HangarConsole", s * 33, 26, 0, -90 * s)
    k.put("PartsRack", -s * 40, 62, 0, 90 * s)
    k.put("PartsRack", -s * 40, 37, 0, 90 * s)
    loot(k, "ToolCart", s * 24, 74, 0, -30)
    loot(k, "MilitaryCrate", s * 35, 62, 0, 90)
    loot(k, "AmmoBox", s * 35, 66, 0, 90)
    k.put("WheelStairs", s * 26, 48, 0, 0)
    for i in range(4):
        k.put("Barrel", s * (36 - (i % 2) * 2.8), 82.4 - (i // 2) * 2.8, 0)
    k.put("Tyres", -s * 30, 84, 0)


def tanks(k, title, units, seed):
    w, d, high = 120, 95, 30
    step, gap = shell(k, w, d, title, high, 41, 4, 0.76)
    floor_marks(k, w, d, gap)
    inside(k, w, d, step, 4, high)
    crane(k, 62, 12, d - 8, high, 78.4)
    back_row(k, w, d, seed)
    lib.load(k.store, *[u[0] for u in units])
    for name, x, y, yaw in units:
        k.put(name, x, y, 0.04, yaw)
    s = 1 if seed % 2 else -1
    k.put("HangarConsole", s * 47, 26, 0, -90 * s)
    k.put("PartsRack", -s * 55, 60, 0, 90 * s)
    k.put("PartsRack", -s * 55, 35.6, 0, 90 * s)
    for i in range(3):
        k.put("Tyres", s * 52, 53 + i * 5.4, 0, i * 25)
    loot(k, "ToolCart", s * 14, 76, 0, 15)
    loot(k, "MilitaryCrate", -s * 48, 78, 0, 0)
    loot(k, "MilitaryCrate", -s * 42, 78, 0, 0)
    loot(k, "AmmoBox", -s * 45, 74, 0, 10)
    for i in range(4):
        k.put("Jerrycan", s * 53.6, 37 + i * 1.6, 0, 90)
    # The pit to work under a tank, covered with a grate.
    k.ghost().box("grate_dark", -5.5, 58, 0.05, 5.5, 84, 0.12)


def build(k):
    if "PaddedColumn" not in k.store.props:
        props(k.store)
    north = k.of("Hangares de aviones")
    aircraft(north.to(-480, 130, 0, 180), "HANGAR 1", [("Jet_0", -20, 34, 0), ("Jet_2", 20, 66, 0)], 0)
    aircraft(north.to(-340, 130, 0, 180), "HANGAR 2", [("Jet_2", 20, 34, 0), ("Jet_0", -20, 66, 0)], 1)
    air = k.of("Hangares de helicópteros")
    helicopters(air.to(325, 130, 0, 180), "HELI 1", "Helicopter_0", 0)
    helicopters(air.to(435, 130, 0, 180), "HELI 2", "Helicopter_1", 1)
    t = k.of("Hangares de tanques")
    tanks(t.to(225, -110, 0, 0), "TANKS 1", [("Tank_0", -22, 30, 0), ("Tank_0", 22, 30, 0), ("Tank_0", 0, 66, 0)], 0)
    tanks(t.to(365, -110, 0, 0), "TANKS 2", [("Tank_0", -22, 30, 0), ("Carrier_0", 22, 30, 0), ("ArmoredCar_0", 0, 64, 0)], 1)


def one(k):
    props(k.store)
    aircraft(k.to(0, 0, 0, 0), "HANGAR 1", [("Jet_0", -14, 36, 0), ("Jet_2", 22, 62, 0)], 0)
    tanks(k.to(150, 0, 0, 0), "TANKS 1", [("Tank_0", -22, 30, 0), ("Tank_0", 22, 30, 0), ("Tank_0", 0, 66, 0)], 0)
