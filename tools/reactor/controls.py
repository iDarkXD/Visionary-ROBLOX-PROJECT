"""The instruments of the plant: panels, desks and the map of the core. Each one exists alive and dead.

In all of them the back is at y = 0, whoever uses it is at -y, and x is centred.
"""

import math

import numpy as np

import kit
import parts
import shapes

W = 6.0  # Of a panel and of a desk.


def color(i, j):
    """Of a head of the core, by its place in the grid: the pattern repeats, as that of the third reference."""
    if i % 2 == 0 and j % 2 == 0:
        return ("paint_red", "key_green", "paint_yellow", "plastic_blue")[(i // 2 + 2 * (j // 2)) % 4] if (i + j) % 4 == 0 else "paint_red" if (i // 2 + j // 2) % 3 == 0 else "steel_light"
    if (i % 6, j % 6) in ((1, 3), (5, 1)):
        return "paint_yellow"
    return ("steel_light", "alloy", "steel_grey")[(i * 5 + j * 3) % 3]


def wires(g, rng, x, y, z, n=3):
    for _ in range(n):
        u = x + rng.uniform(-0.4, 0.4)
        l = rng.uniform(0.6, 2.2)
        g.pipe(("rubber", "plastic_red", "steel_dark")[rng.integers(3)], [(u, y, z), (u + rng.uniform(-0.3, 0.3), y - rng.uniform(0.3, 0.7), z - l * 0.4), (u + rng.uniform(-0.5, 0.5), y - rng.uniform(0.2, 0.6), z - l)], 0.05, 4)


def panel(store, name, kind, dead, seed):
    """6 x 10.4 and 1.6 deep, up to a fascia that reaches the ceiling at 15."""
    rng = np.random.default_rng(seed)
    p = kit.prop(store, name)
    g = p.ghost()
    skin, edge = ("mint_dead", "rust") if dead else ("mint", "mint_dark")
    h = W / 2
    g.box(edge, -h, -1.6, 0, h, 0, 0.5)
    g.box(skin, -h + 0.03, -1.5, 0.5, h - 0.03, 0, 10.4)
    g.box("panel_dark", -h + 0.03, -1.1, 10.4, h - 0.03, -0.6, 15.1)
    for x in (-h + 0.03, h - 0.15):  # The strips between panels.
        g.box(edge, x, -1.6, 0.5, x + 0.12, -1.5, 10.4)
    g.box(edge, -h, -1.75, 10.2, h, 0, 10.5)
    p.collide(-h, -1.6, 0, h, 0, 14)
    face = -1.5

    def lost(chance=0.45):
        return dead and rng.random() < chance

    def hole(x, z, w, t):
        g.box("burnt_dark", x - w, face - 0.02, z - t, x + w, face + 0.02, z + t)
        if rng.random() < 0.6:
            wires(g, rng, x, face - 0.02, z, 2)

    def dial(x, z, r):
        if lost():
            return hole(x, z, r * 0.8, r * 0.8)
        g.rod("steel_dark", (x, face, z), (x, face - 0.16, z), r, sides=14)
        g.rod("grime" if dead else "plastic_white", (x, face - 0.16, z), (x, face - 0.18, z), r * 0.86, sides=14)
        a = rng.uniform(0.5, 2.6)
        g.beam("paint_red" if not dead else "steel_dark", (x, face - 0.2, z - r * 0.3), (x + math.cos(a) * r * 0.7, face - 0.2, z - r * 0.3 + math.sin(a) * r * 0.85), 0.05)

    def lights(x0, x1, z, n, glow=("glow_green", "glow_green", "glow_amber", "glow_red", "glow_cold")):
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            w = (x1 - x0) / n * 0.38
            on = not dead and rng.random() < 0.55
            if lost(0.3):
                continue
            g.box(glow[rng.integers(len(glow))] if on else "plastic_white" if not dead else "plastic_dark", x - w, face - 0.07, z - 0.16, x + w, face, z + 0.16)

    # Above all, the windows of the alarms.
    g.box("steel_dark", -2.7, face - 0.08, 8.5, 2.7, face, 9.9)
    for j in range(2):
        for i in range(6):
            on = not dead and rng.random() < 0.3
            if lost(0.35):
                continue
            x, z = -2.62 + i * 0.88, 8.6 + j * 0.64
            g.box(("glow_amber", "glow_green", "glow_red")[rng.integers(3)] if on else "cream" if not dead else "grime", x, face - 0.14, z, x + 0.8, face - 0.08, z + 0.56)
    if kind == "dials":
        for j in range(3):
            for i in range(4):
                dial(-2.1 + i * 1.4, 7.4 - j * 1.45, 0.56)
        lights(-2.6, 2.6, 3.3, 14)
        lights(-2.6, 2.6, 2.7, 14)
    elif kind == "mimic":  # The circuit of the water and the steam, in lines.
        g.box("cream" if not dead else "mint_dead", -2.7, face - 0.05, 3.9, 2.7, face, 8.0)
        for m, line in (("paint_red", [(-2.3, 7.5), (0.4, 7.5), (0.4, 6.3), (2.3, 6.3)]), ("plastic_blue", [(-2.3, 4.4), (1.4, 4.4), (1.4, 5.5), (2.3, 5.5)]), ("key_green", [(-1.7, 5.9), (-1.7, 5.0), (0.1, 5.0), (0.1, 4.4)]), ("paint_yellow", [(-1.0, 7.5), (-1.0, 6.4), (-0.4, 6.4)])):
            for a, b in zip(line, line[1:]):
                if not lost(0.2):
                    g.beam(m, (a[0], face - 0.09, a[1]), (b[0], face - 0.09, b[1]), 0.13)
        for x, z in ((-1.7, 6.3), (2.2, 5.9), (0.4, 7.0), (-1.7, 4.4)):
            if lost():
                hole(x, z, 0.35, 0.35)
                continue
            g.rod("steel_grey", (x, face, z), (x, face - 0.16, z), 0.42, sides=12)
            g.rod("glow_green" if not dead else "plastic_dark", (x, face - 0.16, z), (x, face - 0.19, z), 0.24, sides=10)
        lights(-2.6, 2.6, 3.3, 12)
    elif kind == "recorders":
        for j in range(2):
            for i in range(3):
                x, z = -1.8 + i * 1.8, 6.9 - j * 1.9
                if lost():
                    hole(x, z, 0.7, 0.7)
                    continue
                g.box("steel_dark", x - 0.78, face - 0.22, z - 0.8, x + 0.78, face, z + 0.8)
                g.box("plastic_white" if not dead else "ash", x - 0.62, face - 0.25, z - 0.45, x + 0.62, face - 0.22, z + 0.65)
                q = [(x - 0.55 + 0.22 * t, z + 0.05 + rng.uniform(-0.3, 0.4)) for t in range(6)]
                for a, b in zip(q, q[1:]):
                    g.beam("plastic_red" if i % 2 else "plastic_blue", (a[0], face - 0.265, a[1]), (b[0], face - 0.265, b[1]), 0.045)
        lights(-2.6, 2.6, 3.4, 10)
    else:  # Switches with their lamp.
        for j in range(5):
            for i in range(7):
                x, z = -2.35 + i * 0.78, 7.5 - j * 0.98
                if lost(0.4):
                    if i % 2:
                        hole(x, z, 0.16, 0.22)
                    continue
                g.box("steel_dark", x - 0.26, face - 0.05, z - 0.36, x + 0.26, face, z + 0.3)
                g.rod("key_grey" if (i + j) % 4 else "plastic_red", (x, face - 0.05, z - 0.14), (x, face - 0.24, z - 0.14), 0.13, sides=8)
                on = not dead and rng.random() < 0.7
                g.box(("glow_green", "glow_amber", "glow_cold")[(i * j) % 3] if on else "plastic_dark", x - 0.12, face - 0.1, z + 0.08, x + 0.12, face - 0.05, z + 0.24)
    if dead:  # Rust that runs, paint that fell, and what somebody read here with a meter.
        for i in range(7):
            x, z = rng.uniform(-2.6, 2.6), rng.uniform(0.9, 9.8)
            shapes.stain(g, ("rust", "burnt", "burnt_dark")[i % 3], x, z, rng.uniform(0.5, 1.7), rng.uniform(0.5, 1.6), seed * 10 + i, face - 0.035)
            if i % 2:
                g.box("rust", x - 0.07, face - 0.03, max(0.5, z - rng.uniform(1, 3)), x + 0.07, face, z)
        x, z = rng.uniform(-1.4, 1.4), rng.uniform(4.6, 6.6)  # A hole through the sheet, with its cables out.
        g.box("burnt_dark", x - 0.9, face - 0.26, z - 0.8, x + 0.9, face - 0.24, z + 0.8)
        for a, b, c, d in ((-1.0, -0.9, -0.9, 0.9), (0.9, -0.9, 1.0, 0.9), (-1.0, 0.8, 1.0, 0.9), (-1.0, -0.9, 1.0, -0.8)):
            g.box("rust", x + a, face - 0.3, z + b, x + c, face, z + d)
        wires(g, rng, x, face - 0.26, z + 0.3, 6)
        g.text("paint_red" if seed % 2 else "paint_white", ("9.1 R", "OVER", "!! 40", "120 R/h", "STOP", "8 min")[seed % 6], 0, face + 0.11, 1.4 if seed % 3 else 2.5, 1.15, font="HAND", deep=0.2)
    if dead and rng.random() < 0.7:  # A sheet that somebody pulled out.
        t = np.eye(4)
        a = math.radians(24)
        t[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
        g.to(-0.8, -1.55, 0.5).tilt(t).box("mint_dead", -1.6, -0.06, 0, 1.6, 0, 2.2)
        g.box("burnt_dark", -2.4, face - 0.02, 0.7, 0.8, face + 0.02, 2.4)
    else:
        for i in range(5):
            g.box("vent" if not dead else "burnt_dark", -2.2, face - 0.03, 0.9 + i * 0.3, 2.2, face, 1.05 + i * 0.3)


def desk(store, name, kind, dead, seed):
    """A console 6 wide: whoever works is at -y."""
    rng = np.random.default_rng(seed)
    p = kit.prop(store, name)
    g = p.ghost()
    skin, edge = ("mint_dead", "rust") if dead else ("mint", "mint_dark")
    h = W / 2
    g.prism(skin, [(-3.0, 2.5), (-3.0, 2.8), (-0.9, 3.5), (-0.9, 4.9), (0, 4.9), (0, 0), (-1.9, 0), (-1.9, 2.4)], "x", -h, h)
    for x in (-h, h - 0.12):
        g.prism(edge, [(-3.08, 2.44), (-3.08, 2.88), (-0.98, 3.58), (-0.98, 5.0), (0.03, 5.0), (0.03, 0), (-1.98, 0), (-1.98, 2.36)], "x", x, x + 0.12)
    p.collide(-h, -3, 0, h, 0, 4.8)
    top = lambda y: 2.8 + (y + 3.0) / 3

    def key(mat, x, y, w, d, up=0.09):
        g.hexa(mat, [(x + s * w, y + t * d, top(y + t * d) - 0.01) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(x + s * w, y + t * d, top(y + t * d) + up) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])

    if not dead or kind != "scram":
        for i in range(12):
            for j in range(5):
                x, y = -2.55 + i * 0.4, -2.75 + j * 0.36
                if kind == "scram" and abs(x) < 0.95 or kind == "rods" and x > 0.5:
                    continue
                if dead and rng.random() < 0.5:
                    if rng.random() < 0.4:
                        key("burnt_dark", x, y, 0.15, 0.13, 0.012)
                    continue
                dice = rng.random()
                mat = "key_grey" if dice < 0.5 else "key_green" if dice < 0.66 else "key_yellow" if dice < 0.78 else "plastic_red" if dice < 0.88 else "plastic_white" if dead else ("glow_green", "glow_amber")[j % 2]
                key(mat, x, y, 0.15, 0.13)
    if kind == "rods":  # The switches of the control rods.
        for i in range(4):
            for j in range(3):
                x, y = 0.85 + i * 0.55, -2.65 + j * 0.62
                if dead and rng.random() < 0.4:
                    continue
                key("steel_dark", x, y, 0.2, 0.2, 0.05)
                g.beam("steel_light", (x, y, top(y)), (x + rng.uniform(-0.1, 0.1), y - 0.08, top(y) + 0.42), 0.09)
    if kind == "scram":
        key("steel_yellow" if not dead else "rust", 0, -2.0, 0.85, 0.8, 0.07)
        if not dead:
            g.rod("steel_dark", (0, -2.0, top(-2.0)), (0, -2.0, top(-2.0) + 0.2), 0.5, sides=16)
            g.rod("glow_red", (0, -2.0, top(-2.0) + 0.2), (0, -2.0, top(-2.0) + 0.42), 0.4, 0.34, 16)
        g.text("paint_black", "STOP", 0, -0.92, 4.3, 0.42)
        g.box("steel_yellow" if not dead else "rust", -0.8, -0.95, 4.15, 0.8, -0.9, 4.75)
    for x in (-1.9, 1.9) if kind == "scram" else (-1.8, 0, 1.8):  # What it measures, on its small wall.
        if dead and rng.random() < 0.5:
            g.box("burnt_dark", x - 0.6, -0.93, 3.75, x + 0.6, -0.88, 4.65)
            wires(g, rng, x, -0.93, 4.1, 2)
            continue
        g.box("steel_dark", x - 0.7, -0.98, 3.68, x + 0.7, -0.9, 4.72)
        g.box("glass_dark" if dead else ("glow_green", "glow_cold", "glow_amber")[seed % 3] if x == 0 else "plastic_white", x - 0.58, -1.0, 3.8, x + 0.58, -0.98, 4.6)
        if x and not dead:
            g.beam("paint_red", (x, -1.02, 3.85), (x + rng.uniform(-0.4, 0.4), -1.02, 4.5), 0.05)
    if kind == "rods" and not dead:  # A telephone
        g.box("plastic_red", -2.5, -0.75, 4.9, -1.5, -0.2, 5.15)
        g.beam("plastic_dark", (-2.55, -0.45, 5.25), (-1.45, -0.45, 5.25), 0.2)


def core_map(store, name, dead, seed):
    """The map of the core: 14 x 14.8, on a panel of its own. A lamp for each channel."""
    rng = np.random.default_rng(seed)
    p = kit.prop(store, name)
    g = p.ghost()
    skin, edge = ("mint_dead", "rust") if dead else ("mint", "mint_dark")
    g.box(edge, -7, -1.6, 0, 7, 0, 0.5)
    g.box(skin, -7, -1.5, 0.5, 7, 0, 15.1)
    p.collide(-7, -1.6, 0, 7, 0, 14.4)
    g.rod("steel_dark", (0, -1.5, 8.2), (0, -1.62, 8.2), 6.2, sides=40)
    g.rod("burnt_dark", (0, -1.62, 8.2), (0, -1.64, 8.2), 5.9, sides=40)
    for i in range(-11, 12):
        for j in range(-11, 12):
            if math.hypot(i, j) > 11.2:
                continue
            c = color(i, j)
            x, z = i * 0.51, 8.2 + j * 0.51
            if dead:
                if rng.random() < 0.45:
                    continue
                m = "glow_red" if rng.random() < 0.035 else "steel_dark" if c in ("steel_light", "alloy", "steel_grey") else c
            else:
                m = {"paint_red": "glow_red", "key_green": "glow_green", "paint_yellow": "glow_amber", "plastic_blue": "glow_blue"}.get(c, "cream")
            g.box(m, x - 0.21, -1.74, z - 0.21, x + 0.21, -1.64, z + 0.21)
    if not dead:
        p.light(0, -4, 8, (0.8, 1, 0.8), 0.4, 18)
    g.text("paint_black" if dead else "glow_green", "REACTOR 2" if dead else "REACTOR 1", 0, -1.5, 14.25, 0.75)


def props(store):
    if "PanelDials" in store.props:
        return
    for n, kind in enumerate(("dials", "mimic", "recorders", "switches")):
        title = "Panel" + kind.capitalize()
        panel(store, title, kind, False, 40 + n)
        panel(store, title + "Dead", kind, True, 60 + n)
        panel(store, title + "Dead2", kind, True, 80 + n)
    for n, kind in enumerate(("keys", "rods", "scram")):
        title = "Desk" + kind.capitalize()
        desk(store, title, kind, False, 100 + n)
        desk(store, title + "Dead", kind, True, 120 + n)
    core_map(store, "CoreMap", False, 1)
    core_map(store, "CoreMapDead", True, 2)
    p = kit.prop(store, "Cask")  # Of lead, for what is hot: 5 wide and 7 high.
    p.lathe("pipe_white", 0, 0, [(0, 0), (2.3, 0), (2.5, 0.3), (2.5, 6.0), (2.2, 6.5), (1.2, 6.7), (0, 6.7)], 24)
    g = p.ghost()
    for z in (1.2, 2.6, 4.0, 5.4):
        g.rod("steel_grey", (0, 0, z), (0, 0, z + 0.35), 2.75, sides=24)
    g.box("paint_yellow", -1.0, -2.62, 2.96, 1.0, -2.45, 3.98)
    shapes.plaque(g, 0, -2.6, 3.47, 0, 0.44)
    for s in (-1, 1):
        g.rod("steel_dark", (s * 2.4, 0, 5), (s * 3.2, 0, 5), 0.35, sides=10)
    p.collide(-2.4, -2.4, 0, 2.4, 2.4, 6.7)
    p = kit.prop(store, "FuelRack")  # New assemblies, hung in a frame: 12 x 3 x 15, on a wall.
    g = p.ghost()
    for x in (-6, 6):
        for y in (-2.8, -0.2):
            g.beam("steel_yellow", (x, y, 0), (x, y, 14.6), 0.4)
        for z in (0.4, 7.4, 14.4):
            g.beam("steel_yellow", (x, -2.8, z), (x, -0.2, z), 0.35)
    for z in (0.4, 7.4, 14.4):
        for y in (-2.8, -0.2):
            g.beam("steel_yellow", (-6, y, z), (6, y, z), 0.35)
    g.beam("steel_yellow", (-6, -1.5, 14.4), (6, -1.5, 14.4), 0.35)  # What they hang from.
    for i in range(9):
        x = -4.9 + i * 1.22
        if i == 6:
            continue
        g.rod("steel_dark", (x, -1.5, 13.3), (x, -1.5, 14.3), 0.1, sides=6)
        g.rod("steel_light", (x, -1.5, 1), (x, -1.5, 13.4), 0.36, sides=8)
        for z in (2.6, 5.2, 7.8, 10.4):
            g.rod("brass", (x, -1.5, z), (x, -1.5, z + 0.3), 0.43, sides=8)
        g.rod("steel_dark", (x, -1.5, 13.4), (x, -1.5, 14.4), 0.14, sides=6)
    p.collide(-6.2, -3, 0, 6.2, 0, 14.6)
    p = kit.prop(store, "MainPump")  # One of those that push the water through the core: 9 wide and 14.6 high.
    p.lathe("pipe_white", 0, 0, [(0, 0.8), (3.4, 0.8), (4.0, 1.6), (4.0, 4.6), (3.0, 5.6), (1.8, 5.9), (1.8, 6.6), (0, 6.6)], 24)
    g = p.ghost()
    g.box("coping", -4.4, -4.4, 0, 4.4, 4.4, 0.8)
    for i in range(10):
        a = i * math.pi / 5
        g.beam("steel_dark", (math.cos(a) * 2.4, math.sin(a) * 2.4, 5.5), (math.cos(a) * 2.4, math.sin(a) * 2.4, 8), 0.3)
    g.rod("steel_dark", (0, 0, 7.6), (0, 0, 8.2), 3.1, sides=24)
    g.rod("clad", (0, 0, 8.2), (0, 0, 13.2), 2.7, sides=24)
    for i in range(16):
        a = i * math.pi / 8
        g.box("clad", *(np.array([math.cos(a), math.sin(a)]) * 2.85 - 0.12), 8.6, *(np.array([math.cos(a), math.sin(a)]) * 2.85 + 0.12), 12.8)
    g.rod("steel_dark", (0, 0, 13.2), (0, 0, 14.2), 2.9, 2.1, 24)
    g.box("steel_yellow", -1, -3.5, 9.6, 1, -2.6, 11.4)
    p.collide(-4, -4, 0, 4, 4, 14)
    p = kit.prop(store, "Portal")  # A frame that measures who goes through: 6 wide, along x.
    for s in (-1, 1):
        p.box("steel_yellow", s * 2.4, -1.3, 0, s * 3.4, 1.3, 8.6, 0.1)
        p.ghost().box("steel_dark", s * 2.34, -1.0, 0.8, s * 2.4, 1.0, 7.8)
        p.ghost().box("glow_green", s * 2.8 - 0.15, -1.36, 7.2, s * 2.8 + 0.15, -1.3, 7.8)
    p.box("steel_yellow", -3.4, -1.3, 8.6, 3.4, 1.3, 9.7, 0.1)
    p.ghost().text("paint_black", "DOSIMETRY", 0, -1.3, 8.9, 0.75)
