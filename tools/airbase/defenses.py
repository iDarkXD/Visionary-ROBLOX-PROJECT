"""Hailguard, Skyward and Irongate batteries."""

import math

import kit
import lib
import parts
from hangars import loot


def irongate(s):
    """A 35 mm revolver gun on its flat base, with its tracking radar. It looks to -y. Base 14 x 18."""
    if "Irongate35" in s.props:
        return
    p = kit.prop(s, "Irongate35")
    g = p.ghost()
    # Base: a flat rack with legs that level it.
    g.box("steel_olive", -5, -7, 1.0, 5, 7, 2.4, 0.15)
    for y in (-6.8, 0, 6.8):
        g.box("steel_dark", -5.2, y - 0.35, 0.9, 5.2, y + 0.35, 2.5)
    for x in (-1, 1):
        for y in (-5.8, 5.8):
            g.beam("steel_olive", (x * 4.6, y, 1.8), (x * 7.2, y, 1.8), 1.0)
            g.rod("alloy", (x * 7.2, y, 0.3), (x * 7.2, y, 2.6), 0.36, sides=10)
            g.rod("steel_dark", (x * 7.2, y, 0), (x * 7.2, y, 0.3), 1.1, 0.9, 12)
            g.rod("steel_olive", (x * 7.2, y, 1.2), (x * 7.2, y, 3.0), 0.6, sides=10)
        g.box("steel_dark", x * 5.05 - 0.05, -4.5, 1.2, x * 5.05 + 0.05, 4.5, 2.1)
    p.collide(-5.2, -7.1, 0, 5.2, 7.1, 2.5)
    # Ring and turret, with slanted faces.
    g.lathe("steel_dark", 0, 0, [(0, 2.4), (3.5, 2.4), (3.5, 3.0), (3.1, 3.3), (0, 3.3)], 28)
    low = [(-3.3, -3.6), (3.3, -3.6), (4.2, -1.2), (4.2, 3.4), (3.0, 4.8), (-3.0, 4.8), (-4.2, 3.4), (-4.2, -1.2)]
    ring = lambda f, z, d=0: [(x * f, y * f + d, z) for x, y in low]
    g.loft("steel_olive", [ring(0.92, 3.3), ring(1.0, 4.4), ring(0.97, 6.6), ring(0.72, 8.4, 0.5)])
    p.collide(-4, -3.4, 3.3, 4, 4.6, 8.4)
    for x in (-1, 1):
        g.box("steel_dark", x * 4.12 - 0.1, 0, 4.6, x * 4.12 + 0.1, 2.6, 6.2)
        g.box("vent", x * 4.2 - 0.06, 0.2, 4.8, x * 4.2 + 0.06, 2.4, 6.0)
        for z in (4.7, 6.1):
            g.rod("steel_dark", (x * 4.1, -0.9, z), (x * 4.35, -0.9, z), 0.16, sides=6)
        for i in range(4):  # Smoke launchers.
            g.rod("steel_dark", (x * 2.9, 1.2 + i * 0.0 - i * 0.62, 7.7), (x * 3.7, 1.0 - i * 0.62 - 0.2, 8.6), 0.24, sides=8)
    # The mantle and the gun, raised.
    a = math.radians(28)
    at = lambda d, h=0: (0, -2.6 - d * math.cos(a) - h * math.sin(a), 5.9 + d * math.sin(a) + h * math.cos(a))
    g.beam("steel_dark", at(-0.6), at(2.0), 2.2, 2.0)
    g.beam("steel_olive", at(1.2), at(3.6), 1.5, 1.4)
    g.rod("steel", at(3.4), at(6.2), 0.52, 0.42, 14)
    g.rod("steel", at(6.0), at(14.0), 0.32, 0.27, 14)
    for d in (7.6, 9.6, 11.6):
        g.rod("steel_dark", at(d), at(d + 0.3), 0.4, sides=14)
    g.rod("steel_dark", at(13.6), at(15.4), 0.55, 0.62, 14)
    for d in (14.0, 14.6):
        g.beam("steel", at(d, -0.66), at(d, 0.66), 0.3)
    g.rod("steel_dark", at(4.0, -0.9), at(7.0, -0.7), 0.16, sides=8)
    # Tracking radar and cameras on the roof.
    g.rod("steel_dark", (0, 1.4, 8.3), (0, 1.4, 9.6), 0.9, 0.7, 14)
    g.box("steel_olive", -1.6, 0.4, 9.5, 1.6, 2.4, 11.9, 0.2)
    g.rod("steel_white", (0, 0.4, 10.7), (0, 0.1, 10.7), 1.1, 1.0, 20)
    g.box("steel_dark", 1.9, 0.6, 9.8, 3.1, 2.2, 11.2, 0.12)
    g.rod("glass_dark", (2.5, 0.6, 10.5), (2.5, 0.5, 10.5), 0.42, sides=14)
    g.rod("steel_dark", (1.6, 1.4, 10.4), (1.9, 1.4, 10.4), 0.3, sides=8)
    g.rod("steel_light", (-2.4, 3.6, 8.2), (-2.4, 3.6, 13), 0.08, 0.04, 6)


def ring_of_bags(k, w, d, gap=9):
    """Sandbags around, open at the back (+y)."""
    n = max(1, round(w / 10))
    for i in range(n):
        x = -w / 2 + (i + 0.5) * w / n
        k.put("Sandbags", x, -d / 2, 0, 0)
        if abs(x) > gap / 2 + 4:
            k.put("Sandbags", x, d / 2, 0, 0)
    m = max(1, round(d / 10))
    for i in range(m):
        y = -d / 2 + (i + 0.5) * d / m
        for s in (-1, 1):
            k.put("Sandbags", s * (w / 2 + 0.6), y, 0, 90)


def bastion(k, ship, number):
    """A concrete block with a Hailguard on it."""
    a, h = 10, 13
    g = k.ghost()
    k.box("wall_dark", -a - 0.5, -a - 0.5, -0.12, a + 0.5, a + 0.5, 4)
    k.box("wall", -a, -a, 4, a, a, h)
    for i in range(4):
        f = g.to(0, 0, 0, i * 90)
        f.box("band", -a, -a - 0.12, 6.4, a, -a, 9.6)
        f.box("coping", -a - 0.7, -a - 0.7, h, a + 0.7, -a + 0.4, h + 0.8)
    k.put(ship, 0, 0, h, 0)
    parts.rail(k, [(2.4, a - 0.4), (a - 0.4, a - 0.4), (a - 0.4, -a + 0.4), (-a + 0.4, -a + 0.4), (-a + 0.4, a - 0.4), (-2.4, a - 0.4)], h + 0.8, 3.2, bars=2)
    parts.ladder(k, 0, a + 1.3, 0, h + 1.2, 180)
    for s in (-1, 1):  # At its sides: the front looks to the wall.
        parts.sign(g, f"HAILGUARD {number}", s * (a + 0.12), 0, 10.4, 8, 1.8, 90 * s, "steel_navy")
    k.mark("Defense", 0, 0, h, 0, system="Hailguard")


def build(k):
    s = k.store
    irongate(s)
    lib.load(s, "Skyward_0", "Skyward_1", "Skyward_2", "RadarLorry_0", "Hailguard_0", "Hailguard_1", "Launcher_0", "Truck_1", "Interceptor_1")
    c = k.of("Defensa Hailguard")
    for i, (x, y, yaw) in enumerate(((-300, 414, 180), (300, 414, 180), (-556, -404, 0), (-40, -412, 0))):
        bastion(c.to(x, y, 0, yaw), "Hailguard_0" if i % 2 else "Hailguard_1", i + 1)
    p = k.of("Defensa Skyward")
    for i, (x, name) in enumerate(((-528, "Skyward_0"), (-478, "Skyward_1"), (-428, "Skyward_2"))):
        q = p.to(x, -350)
        ring_of_bags(q, 34, 58, 20)
        q.put(name, 0, 0, 0, 0)
        parts.hatch(q, "paint_yellow", -11, 26, 11, 31, 0.04, 4, 1.2, 0.5)
        q.mark("Defense", 0, 0, 0, 0, system="Skyward")
        q.text("paint_white", str(i + 1), 0, 38, 0.04, 9, 180, flat=True, font="STENCIL")
    q = p.to(-374, -350)
    ring_of_bags(q, 34, 58, 20)
    q.put("RadarLorry_0", 0, 0, 0, 0)
    p.put("Launcher_0", -350, -292, 0, 0)
    p.put("Generator", -390, -292, 0, 0)
    p.put("Truck_1", -520, -290, 0, 90)
    for x in (-560, -548):
        loot(p, "MilitaryCrate", x, -312, 0, 90)
    p.put("MissileCradle", -455, -290, 0, 0)
    p.put("MissileCradle", -455, -282, 0, 0)
    p.put("FloodMast", -334, -420, 0, 135)
    p.put("FloodMast", -334, -275, 0, 45)
    r = k.of("Defensa Irongate")
    for i, (x, y, yaw) in enumerate(((-562, 98, -90), (530, 86, 90), (486, -140, 90), (-208, -300, 180))):
        q = r.to(x, y, 0, yaw)
        q.box("coping", -9, -9, -0.12, 9, 9, 0.8)
        q.put("Irongate35", 0, 0, 0.8, 0)
        if i != 0:
            ring_of_bags(q, 26, 28, 10)
        else:
            q.put("Sandbags", -6, -13, 0, 0)
            q.put("Sandbags", 6, -13, 0, 0)
        q.put("ShellPallet", 7, 11.4, 0, 0)
        q.mark("Defense", 0, 0, 0.8, 0, system="Irongate")


def one(k):
    import furniture
    import grounds

    furniture.build(k.store)
    grounds.small_props(k.store)
    irongate(k.store)
    k.put("Irongate35", 0, 0)
    k.put("Generator", 22, 0, 0, 0)
    k.put("Generator", 48, 0, 0, 180)
    lib.load(k.store, "Hailguard_0")
    bastion(k.to(-28, 0), "Hailguard_0", 1)
    k.put("Container0", 22, 20)
    k.put("FuelPump", 5, 14)
    k.put("Shrub", 12, -8)
