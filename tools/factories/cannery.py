"""Riverside Packing: fish, fruit and vegetables went in cans in its hall, and what had to be cold waited in the store beside it until a lorry came for it.
Its plot is 216 by 160; Cannery Street is at its north."""

import math

import numpy as np

import base  # noqa: F401
import kit
import machines
import parts
import shapes
import shells as S
import works as W

F = S.F
LABELS = ("machine_red", "machine_green", "machine_blue", "machine_yellow")


def can(g, x, y, z, m="machine_red", r=0.32, h=0.8):
    g.rod("bright", (x, y, z), (x, y, z + h), r, sides=9)
    g.rod(m, (x, y, z + h * 0.12), (x, y, z + h * 0.88), r + 0.015, sides=9, caps=False)


def props(store):
    if "CanStack" in store.props:
        return
    p = kit.prop(store, "CanStack")  # Cans on a pallet, by layers: 5 x 4.4
    g = p.ghost()
    for y in (-1.9, 0, 1.9):
        g.box("wood_old", -2.4, y - 0.18, 0, 2.4, y + 0.18, 0.45)
    g.box("wood_light", -2.4, -2.1, 0.45, 2.4, 2.1, 0.6)
    for j in range(5):
        z = 0.62 + j * 0.86
        if j < 4:
            g.box("card", -2.25, -1.95, z + 0.8, 2.25, 1.95, z + 0.85)
        for a in range(6):
            for b in range(5):
                if 0 < a < 5 and 0 < b < 4 and j < 4 or j == 4 and (a * 3 + b) % 4 == 0:
                    continue
                can(g, -1.85 + a * 0.74, -1.5 + b * 0.75, z, LABELS[(j // 5 + b) % 1])
    p.collide(-2.4, -2.1, 0, 2.4, 2.1, 5)
    p = kit.prop(store, "CanTable")  # 10 x 4, of steel, with trays
    g = p.ghost()
    g.box("stainless", -5, -2, 2.9, 5, 2, 3.1)
    g.box("stainless_old", -4.8, -1.8, 0.9, 4.8, 1.8, 1.05)
    for x in (-4.7, 4.7):
        for y in (-1.7, 1.7):
            g.rod("stainless", (x, y, 0), (x, y, 2.9), 0.15, sides=8)
    for i in range(4):
        x = -3.7 + i * 2.4
        g.box("beige" if i % 2 else "machine_blue", x - 0.9, -1.1, 3.1, x + 0.9, 0.9, 3.5)
    for i in range(7):
        can(g, -4.3 + i * 0.75, 1.5, 3.1, LABELS[i % 4])
    g.box("beige_dark", -3, -1.4, 1.05, -0.6, 1.2, 2.3)
    p.collide(-5, -2, 0, 5, 2, 3.4)
    p = kit.prop(store, "Retort")  # The cooker of cans: a tube that lies, with its door open, 14 long
    g = p.ghost()
    for x in (-4.6, 4.6):
        g.box("machine_grey", x - 0.5, -2.2, 0, x + 0.5, 2.2, 2.4)
    g.rod("stainless_old", (-6, 0, 4.4), (6.4, 0, 4.4), 2.7, sides=22, caps=False)
    g.rod("rust_dark", (6.4, 0, 4.4), (-6, 0, 4.4), 2.55, sides=22, caps=False)
    g.rod("stainless_old", (6.4, 0, 4.4), (7.2, 0, 4.4), 2.7, 1.6, 22)
    for x in (-5.8, -2, 2, 5.8):
        g.rod("bed_steel", (x - 0.2, 0, 4.4), (x + 0.2, 0, 4.4), 2.85, sides=22, caps=False)
    d = g.to(-6.2, -2.8, 0, 110)
    d.rod("stainless_old", (2.8, -0.35, 4.4), (2.8, 0.1, 4.4), 2.75, sides=22)
    d.rod("bed_steel", (2.8, 0.1, 4.4), (2.8, 0.3, 4.4), 1.0, sides=12)
    g.rod("pipe_grey", (0, 0, 7), (0, 0, 9), 0.4, sides=8)
    g.rod("bright", (-3, -1.2, 6.8), (-3, -1.7, 7.4), 0.5, sides=12)
    for j in range(2):
        for i in range(6):
            can(g, -5 + i * 1.1, -0.9 + j * 1.6, 2.7, LABELS[0])
    p.collide(-6.2, -2.7, 0, 7.2, 2.7, 7.1)
    p = kit.prop(store, "Seamer")  # What filled the cans and closed them: 8 x 6
    g = p.ghost()
    g.box("stainless", -4, -2.6, 0, 4, 2.6, 3.2, 0.15)
    g.rod("bed_steel", (-1.6, 0, 3.2), (-1.6, 0, 3.6), 2.1, sides=22)
    for i in range(12):
        t = 2 * math.pi * i / 12
        can(g, -1.6 + math.cos(t) * 1.7, math.sin(t) * 1.7, 3.6, LABELS[0])
        g.rod("bright", (-1.6 + math.cos(t) * 1.7, math.sin(t) * 1.7, 4.8), (-1.6 + math.cos(t) * 1.7, math.sin(t) * 1.7, 6), 0.12, sides=6)
    g.lathe("stainless", -1.6, 0, [(0, 6), (2.1, 6), (2.1, 8), (0.8, 9.4), (0, 9.4)], 22)
    g.rod("stainless", (-1.6, 0, 3.6), (-1.6, 0, 6), 0.5, sides=12)
    g.box("machine_grey", 1.4, -1.4, 3.2, 3.6, 1.4, 7.6, 0.1)
    machines.console(g, 3.4, -3.2, 0, "machine_grey", 0)
    for y in (-2.4, 2.4):
        g.box("glass_dirty", -4, y - 0.05, 3.2, 1.2, y + 0.05, 6)
    p.collide(-4, -2.7, 0, 4, 2.7, 8)
    p = kit.prop(store, "WashTrough")  # 18 x 5, with its water gone
    g = p.ghost()
    for s in (-1, 1):
        g.hexa("stainless_old", [(-9, s * 1.4 - 0.1, 2), (9, s * 1.4 - 0.1, 2), (9, s * 1.4 + 0.1, 2), (-9, s * 1.4 + 0.1, 2)], [(-9, s * 2.4 - 0.1, 4), (9, s * 2.4 - 0.1, 4), (9, s * 2.4 + 0.1, 4), (-9, s * 2.4 + 0.1, 4)])
        for x in (-8, -3, 3, 8):
            g.rod("machine_grey", (x, s * 1.6, 0), (x, s * 1.6, 2.6), 0.16, sides=8)
        g.hexa("stainless_old", [(s * 9 - 0.1, -1.4, 2), (s * 9 + 0.1, -1.4, 2), (s * 9 + 0.1, 1.4, 2), (s * 9 - 0.1, 1.4, 2)], [(s * 9 - 0.1, -2.4, 4), (s * 9 + 0.1, -2.4, 4), (s * 9 + 0.1, 2.4, 4), (s * 9 - 0.1, 2.4, 4)])
    g.box("stainless_old", -9, -1.4, 1.9, 9, 1.4, 2.05)
    g.box("puddle", -8.9, -1.6, 2.4, 8.9, 1.6, 2.45)
    g.rod("pipe_blue", (-9, 0, 6.4), (9, 0, 6.4), 0.2, sides=8)
    for x in (-8.6, 8.6):
        g.rod("machine_grey", (x, 0, 2), (x, 0, 6.4), 0.15, sides=8)
    for i in range(8):
        g.rod("pipe_blue", (-7.7 + i * 2.2, 0, 5.8), (-7.7 + i * 2.2, 0, 6.4), 0.12, 0.08, 6)
    p.collide(-9, -2.4, 0, 9, 2.4, 4)
    p = kit.prop(store, "ColdRack")  # Shelves with boxes: 10 x 4, 12 high, its back at y = 0
    g = p.ghost()
    for x in (-5, 5):
        for y in (-3.8, -0.2):
            g.box("machine_blue", x - 0.18, y - 0.18, 0, x + 0.18, y + 0.18, 12.4)
        g.beam("machine_blue", (x, -3.8, 1), (x, -0.2, 6), 0.15)
    rng = np.random.default_rng(12)
    for z in (0.4, 4.4, 8.4):
        for y in (-3.8, -0.2):
            g.box("machine_orange", -5, y - 0.15, z - 0.4, 5, y + 0.15, z)
        g.box("wood_old", -4.9, -3.7, z, 4.9, -0.3, z + 0.14)
        x = -4.6
        while x < 3.4:
            w, h = rng.uniform(1.4, 2.4), rng.uniform(1.4, 2.9)
            if rng.random() < 0.68:
                g.box("card" if rng.random() < 0.6 else "paper_old", x, -3.3, z + 0.14, x + w, -0.7, z + 0.14 + h, 0.05)
            x += w + 0.25
    p.collide(-5.2, -4, 0, 5.2, 0, 12.4)
    p = kit.prop(store, "Evaporator")  # The fans of a cold room; it hangs: its top at z = 0
    g = p.ghost()
    g.box("insulated", -4, -3, -3.4, 4, 0, -0.6, 0.1)
    for x in (-2, 2):
        g.rod("steel_dark", (x, -3.0, -2), (x, -3.12, -2), 1.2, sides=18)
        for i in range(3):
            t = 2 * math.pi * i / 3 + x
            g.beam("bed_steel", (x, -3.16, -2), (x + math.cos(t) * 1.1, -3.16, -2 + math.sin(t) * 1.1), 0.5, 0.06, up=(0, 1, 0))
        g.rod("machine_grey", (x, -0.4, -0.6), (x, -0.4, 0), 0.1, sides=6)
        g.rod("machine_grey", (x, -2.6, -0.6), (x, -2.6, 0), 0.1, sides=6)
    p = kit.prop(store, "HookRail")  # 20 long, hanging: hooks, and some bags of cloth on them
    g = p.ghost()
    g.steel("machine_grey", (-10, 0, -1), (10, 0, -1), 0.5, 0.8)
    for x in (-9, 0, 9):
        g.rod("machine_grey", (x, 0, -0.7), (x, 0, 0), 0.12, sides=6)
    for i in range(12):
        x = -9.2 + i * 1.65
        g.pipe("bright", [(x, 0, -1.4), (x, 0, -2.6), (x + 0.3, 0, -2.9), (x + 0.35, 0, -2.5)], 0.06, 5)
        if i in (1, 2, 5, 9):
            g.lathe("cloth_raw", x + 0.2, 0, [(0, -7.6), (0.7, -7.2), (0.95, -5.4), (0.6, -3.6), (0.15, -2.8), (0, -2.8)], 10)


def build(k):
    machines.props(k.store)
    props(k.store)
    r = k.of("Conservera").to(46, -392)
    hall(r)
    cold(r.of("Conservera frigorífico"))
    engine(r.of("Conservera compresores"))
    canteen(r.of("Conservera comedor"))
    yard(r.of("Conservera patio"))


def hall(r):
    """x 10..122, y 56..124: from the troughs in the west to the pallets in the east."""
    q = W.across(r, 10, 56, 112, 68)
    w, d, z = 68, 112, F
    b = S.Building(q, w, d, 24 - F, 1, seed=81, name="Envasado")
    b.gate("x", 0, 20, 16, 13, 1.0).gate("y", 0, 92, 16, 13, 0.8).gate("y", w, 60, 16, 13, 0.25, 1.2).door(1, "y", 0, 44, both=True, w=7).door(1, "y", w, 20, swing=80).gate("x", d, 48, 14, 12, 1.0)
    for y in (10, 24, 58, 72):
        b.window(1, "y", 0, y, 9, 5, 6, cols=4)
    for y in (8, 34, 76, 90, 104):
        b.window(1, "y", w, y, 9, 5, 6, cols=4)
    b.breach(1, "x", 0, 54, 13, 11)
    b.breach_mat = ("block_old", "tile_old", "rubble")
    W.close(b, 8, 8, "block_old", "sheet_cream", 12, "tile_old", "tile_floor", "sheet_zinc", "sheet_zinc_old", 3, holes=((18, 70, 13), (52, 14, 11)), girder="girder", seed=16)
    for x, y in ((14, 16), (14, 38)):
        q.put("WashTrough", x, y, z, 90)
    q.put("WashTrough", 26, 27, z, 90)
    for i, (x, y) in enumerate(((38, 14), (38, 26), (50, 14), (50, 26))):
        q.put("CanTable", x, y, z, 90 + (i % 3) * 2)
    q.put("Seamer", 40, 46, z, 90)
    q.put("Seamer", 52, 46, z, 90)
    for x in (36, 48):  # Their belts take the cans to the cookers
        q.put("Belt20", x + 4.6, 62, z, 90)
        g = q.ghost()
        for i in range(17):
            if i % 5 != 3:
                can(g, x + 4.6 + (0.5 if i % 2 else -0.5), 53.4 + i * 1.05, z + 3.2, LABELS[0])
    for i, y in enumerate((60, 69, 78)):
        q.put("Retort", 14, y, z, 0)
    q.ghost().pipe("pipe_grey", [(14, 56, 13.6), (14, 82, 13.6)], 0.5, 8)
    for y in (60, 69, 78):
        q.ghost().rod("pipe_grey", (14, y, 9), (14, y, 13.6), 0.35, sides=8)
    for y in (57, 81):
        q.ghost().rod("steel_dark", (14, y, 14), (14, y, 22), 0.07, sides=4)
    for i in range(9):
        q.put("CanStack", 42 + (i % 3) * 6, 80 + (i // 3) * 5.4, z, 90 + i % 4)
    S.put(q, ("CanStack", 42, 80, z + 4.78, 88), ("CanStack", 48, 85.4, z + 4.78, 93), ("BoxPallet", 5, 103, z, 0), ("BoxPallet", 11, 104, z, 4), ("BoxPallet", 5, 108.4, z, 0), ("Forklift", 30, 92, z, 160), ("Cabinets", 67.4, 47.8, z, -90), ("Locker", 66.2, 101, z, -90), ("SteelCounter", 60, 1.0, z, 180), ("Sinks", 67.95, 35, z, -90), ("HandTruck", 28, 48, z, 40), ("Extinguisher", 0.05, 50.2, z + 3, 90), ("WallMedkit", 0.75, 34, z + 4.4, 90), ("Barrel", 64, 106, z, 0), ("Barrel", 64, 109, z, 0))
    g, rng = q.ghost(), np.random.default_rng(6)
    for _ in range(46):  # Cans on the floor
        x, y, t = rng.uniform(30, 62), rng.uniform(50, 100), rng.uniform(0, 6.3)
        g.rod("machine_red" if _ % 3 else "bright", (x, y, z + 0.33), (x + math.cos(t) * 0.8, y + math.sin(t) * 0.8, z + 0.33), 0.32, sides=9)
    shapes.disc(g, "puddle", 20, 30, 9, z + 0.03, 6, 0.5)
    W.lamps(q, [(x, y) for x in (20, 46) for y in (12, 40, 68, 96)], 18.5, 0.45, 9, 90, top=21)
    S.debris(q, 4, (4, 60, 30, 90), n=30, size=(0.3, 1.2), z=z)


def cold(r):
    """x 134..206, y 38..104; its floor is as high as that of a lorry. The dock is at its north."""
    up = 4.4
    q = r.to(134, 38)
    w, d, h = 72, 66, 17
    b = S.Building(q, w, d, h, 1, 15, seed=82, base_z=up, name="Frigorífico")
    for i, x in enumerate((10, 27, 45, 62)):
        b.gate("x", d, x, 10, 10.4, (1.0, 0.5, 0.0, 0.9)[i], 1.0 if i == 2 else 0)
    b.door(1, "y", 0, 56, swing=80).door(1, "y", w, 48, swing=70)
    # A corridor at y 44..66; three rooms to the south
    for i, x in enumerate((12, 36, 60)):
        b.gap(1, "x", 42, x, 9, 10.4)
    b.gap(1, "y", 24, 8, 7, 9)
    b.breach(1, "x", 0, 56, 14, 11)
    b.breach_mat = ("insulated_old", "insulated", "rubble")
    q.box("concrete_old", -1, -1, -1, w + 1, d + 1, up)
    b.outside("insulated_old", b.top + 1.5, plinth=None, coping="alloy")
    parts.plate(q, "concrete_old", 0, 0, w, d, b.top - 1.2, b.top, [(52, 4, 66, 18)])
    parts.plate(q.ghost(), "gravel_grey", 0, 0, w, d, b.top, b.top + 0.12, [(52, 4, 66, 18)])
    b.finish()
    one = b.room(1, 0, 42, w, d, "insulated", "tile_floor", "ceiling_old", (4, 1), dark=0.4)
    b.room(1, 0, 0, 24, 42, "insulated", "tile_floor", "ceiling_old", (1, 2))
    b.room(1, 24, 0, 48, 42, "insulated", "tile_floor", "ceiling_old", (1, 2), dark=0.5)
    b.room(1, 48, 0, w, 42, "insulated_old", "tile_floor", None, (0, 0))
    for x, s in ((12, 1), (36, -1), (60, 1)):  # Doors of the cold rooms, that slide
        g = one.to(x + s * 7.4, 42.75)
        g.box("insulated", -5, 0, 0.2, 5, 0.7, 10.8, 0.1)
        g.ghost().box("bed_steel", -4.6, 0.7, 4.4, -4.2, 1.1, 6.4)
        one.ghost().box("machine_grey", x - 12 if s < 0 else x - 5, 42.6, 11.2, x + 5 if s < 0 else x + 12, 43.2, 11.7)
    S.put(one, *[("ColdRack", 1.0, 7 + i * 10.6, 0, 90) for i in range(3)], ("ColdRack", 23.0, 21, 0, -90), ("ColdRack", 23.0, 31.6, 0, -90), ("BoxPallet", 12, 5, 0, 0), ("Evaporator", 12, 41.2, 15, 0), ("Evaporator", 36, 0.8, 15, 180), ("Evaporator", 64, 41.5, 15, 0))
    for x in (30, 36, 42):
        one.put("HookRail", x, 24, 15, 90)
    S.put(one, ("ColdRack", 71, 8, 0, -90), ("ColdRack", 71, 28, 0, -90), ("BoxPallet", 52.6, 37, 0, 90))
    S.tip(one, "ColdRack", 50, 18, 2.2, 90, "x", 68)
    S.debris(one, 5, (50, 3, 69, 24), n=30, size=(0.4, 1.8))
    rng = np.random.default_rng(5)
    for _ in range(14):
        x, y = rng.uniform(54, 66), rng.uniform(10, 34)
        s = rng.uniform(0.6, 1.2)
        one.to(x, y, 0, rng.uniform(0, 90)).box("card", -s, -s * 0.8, 0, s, s * 0.8, s * 1.2, 0.05)
    S.put(one, ("BoxPallet", 18, 47, 0, 0), ("CanStack", 24, 47, 0, 0), ("CanStack", 48, 46.6, 0, 90), ("Pallet", 53, 46.4, 0, 0), ("Pallet", 53, 46.4, 0.7, 4), ("Pallet", 53, 46.4, 1.4, -3), ("HandTruck", 32, 55, 0, 10), ("Extinguisher", 36, 65.45, 3, 0), ("Cabinets", 70.9, 58, 0, -90), ("Locker", 2, 46.6, 0, 90))
    # The dock: a platform, its bumpers and a roof; steps at both ends
    q.box("concrete_old", -1, d + 1, -1, w + 1, d + 9, up)
    g = q.ghost()
    for x in (10, 27, 45, 62):
        for s in (-1, 1):
            g.box("rubber", x + s * 4.4 - 0.6, d + 9, 1.6, x + s * 4.4 + 0.6, d + 9.6, up)
        g.box("machine_yellow", x - 5, d + 8.4, up + 0.02, x + 5, d + 9, up + 0.06)
    for i in range(7):  # The roof lost some sheets
        if i in (2, 3):
            continue
        S.panel(q.to(0, 0, 0, 90), "sheet_zinc_old", d + 1, 19, d + 12, 17, -((i + 1) * 74 / 7) + 1, -(i * 74 / 7) + 1)
    for i in range(5):
        x = 0.4 + i * 17.8
        g.beam("girder_rust", (x, d + 1, 18.6), (x, d + 11.6, 16.7), 0.4, 0.7)
        g.beam("girder_rust", (x, d + 1, 13), (x, d + 9, 17.0), 0.35)
    parts.stairs(q.to(-1 - 6.4, d + 5, 0, -90), 5, up, 6.4, "concrete_old", rails=(True, True))
    parts.stairs(q.to(w + 1 + 6.4, d + 5, 0, 90), 5, up, 6.4, "concrete_old", rails=(True, True))
    parts.stairs(q.to(-1 - 6.4, 56, 0, -90), 5, up, 6.4, "concrete_old", rails=(True, True))
    q.box("concrete_old", -1.05, 53, -0.5, -1, 59, up)
    parts.stairs(q.to(w + 1 + 6.4, 48, 0, 90), 5, up, 6.4, "concrete_old", rails=(True, True))
    S.put(q, ("BoxPallet", 18.6, d + 4, up, 0), ("Forklift", 36, d + 4.6, up, 90))
    r.put("TrailerBox0", 134 + 10, 38 + d + 9.8 + 44, 0, 180)
    r.put("Tractor0", 180, 142, 0, 60)
    g2 = r.to(134 + 62, 38 + d + 9.8 + 44, 0, 180)
    g2.put("TrailerBox1", 0, 0, 0, 0)
    W.letters(q, "RIVERSIDE", 36, d + 1.1, up + 12.2, 3.2, 180, "machine_blue", lost=(6,))
    for i in range(3):  # Condensers on the roof
        c = q.to(9 + i * 13, 14, b.top + 0.1)
        c.box("machine_grey", -5, -4, 0.8, 5, 4, 5.4, 0.1)
        for x in (-4.6, 4.6):
            c.box("steel_dark", x - 0.3, -4, 0, x + 0.3, 4, 0.8)
        for x in (-2.4, 2.4):
            c.ghost().rod("steel_dark", (x, 0, 5.4), (x, 0, 5.7), 1.9, sides=18)
        c.ghost().pipe("pipe_blue", [(5, 0, 3), (6.6, 0, 3), (6.6, 0, 0.4)], 0.3, 7)


def engine(r):
    """x 10..56, y 12..44: the compressors that made the cold."""
    q = r.to(10, 12)
    w, d = 46, 32
    b = S.Building(q, w, d, 18 - F, 1, seed=83, name="Compresores")
    b.gate("y", w, 16, 14, 12, 1.0).door(1, "x", d, 10, swing=75)
    for x in (10, 23, 36):
        b.window(1, "x", 0, x, 8, 7, 5, cols=4, rows=3)
    b.window(1, "x", d, 24, 8, 7, 5, cols=4, rows=3).window(1, "x", d, 36, 8, 7, 5, cols=4, rows=3).window(1, "y", 0, 16, 8, 7, 5, cols=4, rows=3)
    b.footing(floor="floor_green")
    b.outside("brick_tan", b.top + 1.8, "brick_white", coping="concrete_old", band="machine_blue")
    b.flat_roof("gravel_dark", broken=[((24, 1, 38, 14), [(24, 1, False), (38, 1, False), (38, 14, True), (30, 8, True)])])
    b.finish()
    z = F
    for x in (11, 24):
        q.put("Compressor", x, 8, z, 0)
        q.put("Compressor", x, 24, z, 180)
    W.lying(q, 38.6, 24, z, 2.2, 9, 90, "tank_white", manhole=False)
    q.ghost().pipe("pipe_yellow", [(7.4, 10, z + 8), (7.4, 10, 14.4), (38.6, 10, 14.4), (38.6, 24, 14.4), (38.6, 24, 6)], 0.4, 8)
    q.ghost().pipe("pipe_blue", [(20.4, 10, z + 8), (20.4, 10, 15.4), (20.4, 31, 15.4)], 0.4, 8)
    S.put(q, ("Cabinets", 6, 0.9, z, 180), ("Workbench", 2.4, 26, z, 90), ("ToolCart", 18, 16, z, 30), ("Extinguisher", 0.05, 8, z + 3, 90), ("Locker", 17, 30.4, z, 0), ("PanelLamp", 12, 16, 16.6, 0), ("PanelLampOff", 34, 16, 16.6, 0))
    S.debris(q, 6, (25, 2, 38, 14), n=20, size=(0.4, 1.6), z=z)


def canteen(r):
    """x 146..206, y 2..32: where they ate, and their lockers."""
    q = r.to(146, 2)
    w, d = 60, 30
    b = S.Building(q, w, d, 13, 1, 10.6, seed=84, name="Comedor")
    b.door(1, "x", d, 14, 7, both=True).door(1, "x", d, 50, swing=80).door(1, "y", 38, 22, swing=70).door(1, "x", 12, 32, swing=70).door(1, "y", w, 8, swing=-70)
    for x in (5, 24, 33):
        b.window(1, "x", d, x, 7, 5, 4)
    for x in (8, 20, 46):
        b.window(1, "x", 0, x, 7, 5, 4)
    b.window(1, "y", 0, 20, 8, 5, 4).window(1, "y", w, 22, 7, 5, 4)
    b.footing()
    b.outside("block_old", b.top + 1.8, "plaster_green", coping="concrete_old", band="machine_blue")
    b.flat_roof("gravel_dark", broken=[((1, 1, 15, 14), [(1, 14, False), (1, 1, False), (6, 1, True), (4, 14, False)])])
    b.finish()
    one = b.room(1, 0, 12, 38, d, "plaster_green", "lino", "ceiling_old", (3, 1))
    b.room(1, 0, 0, 38, 12, "tile_old", "tile_floor", "ceiling_old", (2, 1), ceiling_holes=((1, 0.6, 14, 11.4),))
    b.room(1, 38, 0, w, d, "tile_old", "tile_floor", "ceiling_old", (1, 2))
    q.wall("tile_old", (0.5, 12), (38, 12), F, F + 0.1, 0.4, solid=False)
    S.put(one, ("BarrackTable", 9, 20, 0, 0), ("BarrackTable", 25, 19, 0, 4), ("VendingMachine", 2.2, 26.6, 0, 90), ("VendingMachine", 2.2, 14.8, 0, 90), ("Bin", 36.4, 14, 0, 0), ("Plant", 36, 28, 0, 0), ("Bench", 30, 28.4, 0, 0),
          ("Range", 6, 0.8, 0, 180), ("SteelCounter", 14.6, 0.8, 0, 180), ("KitchenSink", 24, 0.8, 0, 180), ("Fridge", 36.6, 4, 0, -90), ("PantryShelf", 24, 11.2, 0, 0), ("SteelCounter", 8, 11.2, 0, 0),
          ("LockerBank", 45, 0.8, 0, 180), ("ChangingBench", 49, 8, 0, 0), ("LockerBank", 39.0, 9, 0, 90), ("Shower", 41.4, 29.2, 0, 0), ("Shower", 59.2, 17, 0, -90), ("Extinguisher", 38.9, 28.2, 3, 90))
    S.debris(one, 3, (2, 2, 13, 10), n=14, size=(0.4, 1.4))


def yard(r):
    W.tank(r, 82, 28, 9, 26, "tank_white", 0, words="WATER", yaw=80, band="machine_blue")
    W.silo(r, 106, 30, 7, 40, 12, "stainless_old", legs=6, words="SALT", yaw=90)
    W.gate(r, 40, 157, 26, 180)
    W.board(r, "RIVERSIDE PACKING", 82, 155, 180, 32, 7, "ALWAYS FRESH", mat="machine_blue")
    S.put(r, ("Truck_4", 74, 138, 0, 80), ("Van_1", 27, 132.4, 0, 86), ("BoxPallet", 128, 60, 0, 90), ("BoxPallet", 128, 66, 0, 92), ("CanStack", 128, 72, 0, 90), ("Skip", 128, 84, 0, 90), ("Transformer", 64, 30, 0, 90), ("Car0", 120, 14, 0, 0), ("Car3", 130, 14.6, 0, 3), ("Bin", 57, 48, 0, 0), ("Skip", 66, 48, 0, 0))
