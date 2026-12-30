"""The furniture of the houses and the shops, and where it goes.

A piece has its back at y = 0 and looks to -y. PIECES says how much room it takes; Space finds where it fits, without closing a door or the way through the room.
"""

import math
from collections import deque

import numpy as np

import base
import kit
import parts
import shapes

# name: width, depth, height, whether its origin is in its middle and not at its back
PIECES = {
    "BedDouble": (6.2, 8.4, 5.0, 0), "BedSingle": (4.0, 8.3, 4.4, 0), "BedBare": (4.0, 8.3, 4.4, 0), "MilitaryBed": (4.2, 8.4, 4.6, 0), "Mattress": (3.8, 7.8, 0.9, 1), "CotField": (3.0, 7.8, 2, 1),
    "Wardrobe": (5.0, 2.5, 8.2, 0), "WardrobeOpen": (5.0, 2.5, 8.2, 0), "Dresser": (5.0, 2.0, 3.7, 0), "DresserMirror": (5.0, 2.0, 7.4, 0), "NightTable": (1.8, 1.7, 2.6, 0), "Trunk": (4.0, 2.2, 2.3, 0),
    "SofaOld0": (7.8, 3.4, 3.6, 0), "SofaOld1": (7.8, 3.4, 3.6, 0), "SofaOld2": (7.8, 3.4, 3.6, 0), "ArmchairOld0": (3.8, 3.4, 3.8, 0), "ArmchairOld1": (3.8, 3.4, 3.8, 0), "RockingChair": (2.6, 3.4, 4.6, 1),
    "TvStand": (4.6, 2.0, 5.2, 0), "CoffeeTable": (4.6, 2.4, 1.7, 1), "DiningTable": (7.0, 4.0, 3.2, 1), "RoundTable": (4.4, 4.4, 3.2, 1), "ChairHome": (1.9, 2.0, 4.2, 1), "ChairFallen": (3.2, 2.2, 2, 1),
    "Bookcase": (6.0, 1.7, 9.0, 0), "BookcaseLow": (4.4, 1.5, 4.0, 0), "DeskHome": (5.6, 2.6, 3.2, 0), "Piano": (6.0, 2.8, 4.8, 0), "FloorLamp": (1.6, 1.6, 6.2, 1), "CoatRack": (1.6, 1.6, 6.6, 1), "ClockTall": (2.0, 1.5, 8.0, 0),
    "CabBase": (4.0, 2.6, 3.4, 0), "CabDrawers": (4.0, 2.6, 3.4, 0), "CabSink": (4.0, 2.6, 4.6, 0), "StoveHome": (3.4, 2.7, 4.4, 0), "FridgeHome": (3.4, 3.0, 7.4, 0), "FridgeOpen": (3.4, 5.6, 7.4, 0), "PantryHome": (4.4, 1.8, 8.0, 0),
    "Washer": (2.9, 2.8, 3.6, 0), "WaterHeater": (2.0, 2.0, 6.4, 0), "Bathtub": (7.0, 3.3, 2.4, 0), "ToiletHome": (2.0, 3.0, 3.8, 0), "BasinHome": (2.6, 1.9, 7.0, 0), "TowelShelf": (2.6, 1.2, 6.0, 0),
    "Woodstove": (3.0, 2.8, 4.0, 0), "FirewoodStack": (5.0, 1.8, 2.8, 0), "Boxes0": (3.6, 2.8, 2.6, 1), "Boxes1": (3.0, 2.6, 3.4, 1), "Junk0": (4.0, 3.4, 1.0, 1), "Junk1": (3.4, 3.0, 1.0, 1), "Junk2": (3.8, 3.2, 1.0, 1), "Junk3": (3.8, 3.2, 1.0, 1), "Junk4": (3.8, 3.2, 1.0, 1),
    "ShopShelf0": (8.0, 1.8, 6.4, 0), "ShopShelf1": (8.0, 1.8, 6.4, 0), "Gondola0": (8.0, 3.2, 4.8, 1), "Gondola1": (8.0, 3.2, 4.8, 1), "GondolaFallen": (8.4, 5.4, 3.0, 1), "ShopCounter": (8.0, 2.6, 5.0, 1), "ColdCase": (6.0, 2.9, 7.6, 0),
    "BarCounter": (14.0, 2.6, 3.9, 1), "BackBar": (12.0, 1.8, 8.6, 0), "Stool": (1.5, 1.5, 2.7, 1), "Booth": (6.0, 8.2, 4.4, 0), "PoolTable": (9.4, 5.4, 3.2, 1), "Jukebox": (3.0, 2.0, 5.6, 0), "Barrels": (5.0, 2.6, 3.0, 0),
    "Pew": (11.0, 2.4, 3.8, 1), "PewFallen": (11.0, 6.0, 2.2, 1), "Altar": (7.0, 2.8, 3.6, 1), "Pulpit": (3.2, 3.0, 5.4, 1), "SchoolDesk": (2.6, 3.8, 3.2, 1), "Blackboard": (10.0, 0.6, 8.0, 0), "TeacherDesk": (6.4, 3.0, 3.2, 1),
    "Workbench": (10.1, 3.6, 8.0, 1), "WorkbenchHome": (8.0, 2.8, 7.4, 0), "ToolCart": (4.7, 2.5, 3.6, 1), "PartsRack": (10.1, 3.3, 11.0, 1), "HayBales": (8.8, 5.0, 5.0, 1), "HayBale": (4.6, 2.6, 2.4, 1), "HayRound": (5.4, 5.0, 5.4, 1), "Sacks": (5.0, 3.0, 2.4, 1), "Trough": (7.0, 2.2, 2.2, 1), "MilkCans": (3.4, 2.4, 3.0, 1),
    "Safe": (3.0, 2.8, 4.4, 0), "FilingCabinet": (3.0, 2.8, 6.0, 1), "Locker": (2.4, 2.9, 8.0, 1), "WoodenCrate": (4.5, 3.2, 3.2, 1), "MilitaryCrate": (5.3, 3.5, 3.0, 1), "AmmoBox": (2.2, 1.6, 1.6, 1), "VendingMachine": (4.5, 3.4, 8.4, 1), "WeaponCabinet": (5.3, 2.9, 8.2, 1),
    "PostBoxes": (7.0, 1.4, 7.4, 0), "ExamBed": (3.0, 7.0, 3.4, 0), "MedShelf": (8.0, 1.8, 8.0, 0), "OfficeDesk": (7.0, 3.4, 4.6, 1), "Armchair": (2.8, 2.6, 5.2, 1), "Barrel": (2.6, 2.6, 3.7, 1), "Tyres": (4.2, 4.2, 3.2, 1), "FireBarrel": (3.0, 3.0, 4.0, 1), "Nightstand": (2.1, 1.9, 4, 0),
    "LogTable": (6.0, 3.2, 3.1, 1), "Fireplace": (8.0, 2.4, 11.0, 0), "GunRackHome": (4.4, 0.9, 7.0, 0), "Hammock": (9.0, 3.0, 5.0, 1), "OreBench": (8.0, 3.0, 5.2, 0), "Vat": (3.4, 3.4, 4.0, 1),
}
LOOT = ("Wardrobe", "WardrobeOpen", "Dresser", "DresserMirror", "Trunk", "FridgeHome", "FridgeOpen", "PantryHome", "CabDrawers", "FilingCabinet", "Locker", "WoodenCrate", "MilitaryCrate", "AmmoBox", "VendingMachine", "WeaponCabinet", "Safe", "ToolCart", "NightTable", "DeskHome", "ColdCase", "MedShelf", "PostBoxes")
WALL = {"Picture0": (2.6, 0), "Picture1": (3.2, 0), "Picture2": (2.0, 0), "WallShelf": (4.0, 0), "WallCab": (4.0, 0), "WallClock": (1.4, 0), "WallMedkit": (3.0, 0), "Antlers": (3.0, 0), "Calendar": (1.4, 0)}


def screenless(g, x, y, z, w, h, d):
    """An old television: its glass is broken."""
    g.box("oak_dark", x - w / 2, y - d, z, x + w / 2, y, z + h, 0.08)
    g.box("steel_dark", x - w / 2 + 0.15, y - d - 0.05, z + 0.15, x + w / 2 - 0.75, y - d + 0.02, z + h - 0.15)
    g.box("crt", x - w / 2 + 0.28, y - d - 0.1, z + 0.28, x + w / 2 - 0.88, y - d - 0.03, z + h - 0.28, 0.06)
    for i in range(2):
        g.rod("alloy", (x + w / 2 - 0.38, y - d, z + h - 0.5 - i * 0.55), (x + w / 2 - 0.38, y - d - 0.12, z + h - 0.5 - i * 0.55), 0.16, sides=8)
    g.box("vent", x + w / 2 - 0.62, y - d - 0.03, z + 0.2, x + w / 2 - 0.14, y - d, z + h * 0.45)


def drawers(g, mat, x0, x1, y, z0, z1, n, knob="brass", gone=(), out=()):
    h = (z1 - z0) / n
    for i in range(n):
        a, b = z0 + i * h + 0.05, z0 + (i + 1) * h - 0.05
        if i in gone:
            g.box("pit", x0 + 0.1, y - 0.01, a, x1 - 0.1, y + 0.03, b)
            continue
        d = 0.9 if i in out else 0.08
        g.box(mat, x0 + 0.08, y - d, a, x1 - 0.08, y, b)
        for x in ((x0 * 0.72 + x1 * 0.28, x0 * 0.28 + x1 * 0.72) if x1 - x0 > 2.6 else ((x0 + x1) / 2,)):
            g.ball(knob, x, y - d - 0.08, (a + b) / 2, 0.1, 6, 4)


def goods(g, rng, x0, x1, y0, y1, z, much=0.4, tall=1.0):
    """What is left on a shelf."""
    x = x0 + 0.2
    while x < x1 - 0.4:
        kind = rng.random()
        if rng.random() > much:
            x += rng.uniform(0.5, 1.4)
            continue
        y = (y0 + y1) / 2 + rng.uniform(-0.25, 0.25) * (y1 - y0)
        if kind < 0.45:
            m = ("steel_red", "steel_light", "steel_yellow", "steel_green", "paper_old")[rng.integers(5)]
            g.rod(m, (x + 0.24, y, z), (x + 0.24, y, z + 0.62 * tall), 0.23, sides=8)
            x += 0.55
        elif kind < 0.75:
            m = ("card", "book_a", "book_b", "book_d", "paper")[rng.integers(5)]
            w = rng.uniform(0.5, 0.9)
            g.box(m, x, y - 0.25, z, x + w, y + 0.25, z + rng.uniform(0.6, 1.1) * tall)
            x += w + 0.1
        elif kind < 0.92:
            m = ("bottle_green", "bottle_brown", "plastic_white")[rng.integers(3)]
            g.rod(m, (x + 0.2, y, z), (x + 0.2, y, z + 0.6 * tall), 0.18, sides=8)
            g.rod(m, (x + 0.2, y, z + 0.6 * tall), (x + 0.2, y, z + 0.95 * tall), 0.16, 0.06, 8)
            x += 0.5
        else:
            g.rod("steel_light", (x + 0.1, y - 0.2, z + 0.23), (x + 0.75, y, z + 0.23), 0.23, sides=8)
            x += 0.9


def props(store):
    if "BedDouble" in store.props:
        return
    base.mats.TABLE.setdefault("pit", ("ConcretoPulido_Grafito", "16180F", 9))
    rng = np.random.default_rng(77)

    def new(name):
        p = kit.prop(store, name)
        return p, p.ghost()

    # ---------------------------------------------------------------- Bedroom
    for name, w, mat, cloth, head in (("BedDouble", 3.0, "oak_dark", "cloth_blue", 4.8), ("BedSingle", 1.9, "oak", "cloth_red", 4.2), ("BedBare", 1.9, "iron_old", None, 4.2)):
        p, g = new(name)
        L = 8.2
        if cloth:
            g.box(mat, -w, -0.3, 0, w, 0, head, 0.08)
            g.box(mat, -w - 0.08, -0.36, head - 0.05, w + 0.08, 0.04, head + 0.18, 0.05)
            g.box(mat, -w, -L, 0, w, -L + 0.28, 2.9, 0.08)
            for s in (-1, 1):
                g.box(mat, s * w - 0.14 * (s > 0), -L + 0.2, 0.9, s * w + 0.14 * (s < 0), -0.2, 1.7)
        else:
            for y, h in ((-0.12, head), (-L + 0.12, 3.0)):
                for i in range(7):
                    x = -w + 2 * w * i / 6
                    g.rod(mat, (x, y, 0 if i in (0, 6) else 1.3), (x, y, h - (0 if i in (0, 6) else 0.25)), 0.11 if i in (0, 6) else 0.06, sides=6)
                for z in (1.3, h - 0.25):
                    g.rod(mat, (-w, y, z), (w, y, z), 0.09, sides=6)
            for s in (-1, 1):
                g.box(mat, s * w - 0.08, -L + 0.1, 1.2, s * w + 0.08, -0.1, 1.45)
        g.box("stud_old", -w + 0.1, -L + 0.28, 1.15, w - 0.1, -0.3, 1.35)
        g.box("mattress" if cloth else "mattress_bad", -w + 0.1, -L + 0.34, 1.35, w - 0.1, -0.35, 2.25, 0.2)
        if cloth:
            line = [(-w - 0.06, 1.0), (-w - 0.04, 2.1), (-w + 0.2, 2.42), (w - 0.2, 2.42), (w + 0.04, 2.1), (w + 0.06, 1.2), (w - 0.02, 1.2), (w - 0.06, 2.05), (w - 0.25, 2.26), (-w + 0.25, 2.26), (-w + 0.06, 2.05), (-w + 0.02, 1.0)]
            g.prism(cloth, line, "y", -L + 0.5, -3.6)
            g.hexa(cloth, [(-w + 0.3, -3.7, 2.26), (w * 0.4, -3.9, 2.26), (w * 0.5, -2.6, 2.26), (-w + 0.8, -2.8, 2.26)], [(-w + 0.4, -3.6, 2.75), (w * 0.3, -3.7, 2.66), (w * 0.35, -2.9, 2.5), (-w + 1.0, -3.0, 2.6)])
            for x in ((-1.45, 1.45) if w > 2.5 else (0,)):
                g.to(x, -1.25, 2.2, rng.uniform(-14, 14)).box("linen", -1.15, -0.65, 0, 1.15, 0.65, 0.55, 0.22)
        p.collide(-w, -L, 0, w, 0, 2.4)
        p.collide(-w, -0.3, 0, w, 0, head)

    for name, open_ in (("Wardrobe", 0), ("WardrobeOpen", 1)):
        p, g = new(name)
        for x in (-2.5, 2.38):
            g.box("oak_dark", x, -2.3, 0, x + 0.12, 0, 8)
        g.box("oak_dark", -2.5, -0.12, 0, 2.5, 0, 8)
        g.box("oak_dark", -2.38, -2.3, 0.3, 2.38, 0, 0.45)
        g.box("oak_dark", -2.65, -2.45, 7.9, 2.65, 0.0, 8.15, 0.06)
        g.box("oak_dark", -2.38, -2.3, 0, 2.38, -2.2, 0.3)
        if open_:
            g.box("oak_dark", -0.06, -2.2, 0.45, 0.06, -0.1, 7.9)
            for z in (2.4, 4.4, 6.2):
                g.box("oak_dark", 0.06, -2.1, z, 2.38, -0.1, z + 0.1)
            g.rod("brass", (-2.38, -1.2, 7.1), (0, -1.2, 7.1), 0.06, sides=6)
            for i, m in enumerate(("cloth_brown", "cloth_green")):
                x = -1.9 + i * 0.7
                g.hexa(m, [(x - 0.12, -1.9, 3.2), (x + 0.12, -1.9, 3.2), (x + 0.14, -0.5, 3.4), (x - 0.14, -0.5, 3.4)], [(x - 0.06, -1.7, 7.05), (x + 0.06, -1.7, 7.05), (x + 0.06, -0.7, 7.05), (x - 0.06, -0.7, 7.05)])
            g.box("cloth_cream", 0.4, -1.7, 2.5, 1.7, -0.5, 2.8, 0.1)
            q = g.to(-2.5, -2.3, 0, -104)
            q.box("oak_dark", 0, -0.12, 0.4, 2.44, 0, 7.85)
            q.box("oak_dark", 0.35, -0.18, 0.8, 2.1, -0.12, 7.4, 0.05)
            q = g.to(2.5, -2.3, 0, 180 + 62)
            q.box("oak_dark", 0, 0, 0.4, 2.44, 0.12, 7.85)
        else:
            for s in (-1, 1):
                a, b = sorted((s * 0.03, s * 2.45))
                g.box("oak_dark", a, -2.42, 0.4, b, -2.3, 7.85)
                for z0, z1 in ((0.8, 3.4), (3.9, 7.4)):
                    g.box("oak_dark", a + 0.35, -2.5, z0, b - 0.35, -2.42, z1, 0.05)
                g.ball("brass", s * 0.3, -2.52, 4.0, 0.11, 6, 4)
        p.collide(-2.5, -2.4, 0, 2.5, 0, 8)

    for name, mirror in (("Dresser", 0), ("DresserMirror", 1)):
        p, g = new(name)
        g.box("oak", -2.5, -1.85, 0.4, 2.5, 0, 3.4)
        g.box("oak", -2.62, -1.98, 3.4, 2.62, 0, 3.6, 0.05)
        for x in (-2.35, 2.1):
            for y in (-1.8, -0.3):
                g.box("oak", x, y, 0, x + 0.25, y + 0.25, 0.4)
        drawers(g, "oak", -2.45, 0, -1.85, 0.5, 3.35, 3, out=(1,) if mirror else (), gone=() if mirror else (2,))
        drawers(g, "oak", 0, 2.45, -1.85, 0.5, 3.35, 3)
        if mirror:
            for s in (-1, 1):
                g.box("oak", s * 1.9 - 0.12, -0.3, 3.6, s * 1.9 + 0.12, -0.1, 7.0)
            g.box("oak", -1.78, -0.28, 3.9, 1.78, -0.12, 7.2, 0.05)
            g.box("mirror", -1.55, -0.31, 4.1, 1.55, -0.27, 7.0)
            g.rod("bottle_brown", (1.2, -0.9, 3.6), (1.2, -0.9, 4.2), 0.16, sides=8)
            g.box("book_a", -1.5, -1.3, 3.6, -0.7, -0.7, 3.8)
        p.collide(-2.5, -1.9, 0, 2.5, 0, 3.6)
    p, g = new("NightTable")
    g.box("oak", -0.85, -1.55, 0.7, 0.85, 0, 2.3)
    g.box("oak", -0.95, -1.68, 2.3, 0.95, 0.0, 2.45, 0.04)
    for x in (-0.75, 0.6):
        for y in (-1.45, -0.2):
            g.box("oak", x, y, 0, x + 0.15, y + 0.15, 0.7)
    drawers(g, "oak", -0.8, 0.8, -1.55, 0.8, 2.25, 2)
    g.drum("cloth_cream", 0.35, -0.6, 3.3, 0.55, 0.75, 10, 0.35)
    g.rod("brass", (0.35, -0.6, 2.45), (0.35, -0.6, 3.4), 0.07, sides=6)
    g.rod("brass", (0.35, -0.6, 2.45), (0.35, -0.6, 2.55), 0.32, sides=8)
    g.to(-0.4, -1.0, 2.45, 20).box("book_b", -0.35, -0.25, 0, 0.35, 0.25, 0.16)
    p.collide(-0.9, -1.6, 0, 0.9, 0, 2.45)
    p, g = new("Trunk")
    g.box("oak_dark", -2, -2.0, 0.1, 2, -0.1, 1.55, 0.05)
    g.prism("oak_dark", [(-2.05, 1.55), (-0.05, 1.55), (-0.05, 1.8), (-0.45, 2.15), (-1.05, 2.27), (-1.65, 2.15), (-2.05, 1.8)], "x", -2.05, 2.05)
    for x in (-1.5, 0, 1.5):
        g.box("iron_old", x - 0.14, -2.12, 0.1, x + 0.14, -2.0, 1.9)
    g.box("brass", -0.22, -2.17, 1.3, 0.22, -2.08, 1.75)
    p.collide(-2, -2, 0, 2, -0.1, 2.2)

    # ---------------------------------------------------------------- Living room
    for i, m in enumerate(("cloth_green", "cloth_brown", "cloth_mustard")):
        p, g = new(f"SofaOld{i}")
        g.box(m, -3.8, -3.2, 0.5, 3.8, 0, 1.4, 0.12)
        g.box(m, -3.8, -0.95, 1.4, 3.8, 0, 3.6, 0.25)
        for s in (-1, 1):
            a, b = sorted((s * 3.0, s * 3.85))
            g.box(m, a, -3.25, 0.5, b, 0, 2.6, 0.22)
        for j in range(3):
            if (i, j) == (1, 2):  # Its springs are seen.
                for u in range(3):
                    g.rod("iron_old", (1.4 + u * 0.55, -1.8, 1.4), (1.5 + u * 0.55, -1.7, 1.9), 0.1, sides=6)
                continue
            q = g.to(-2 + j * 2, -2.0, 1.4, (0, 0, 7)[(i + j) % 3])
            q.box(m, -0.97, -1.15, 0, 0.97, 1.1, 0.62, 0.18)
        g.to(-2.3, -1.4, 1.95, 25).box("cloth_cream", -0.75, -0.25, 0, 0.75, 0.25, 1.3, 0.2)
        for x in (-3.5, 3.3):
            for y in (-3.0, -0.4):
                g.box("oak_dark", x, y, 0, x + 0.25, y + 0.25, 0.5)
        p.collide(-3.8, -3.2, 0, 3.8, 0, 2.0)
        p.collide(-3.8, -0.95, 0, 3.8, 0, 3.5)
        if i < 2:
            p, g = new(f"ArmchairOld{i}")
            g.box(m, -1.8, -3.2, 0.45, 1.8, 0, 1.35, 0.12)
            g.box(m, -1.8, -0.95, 1.35, 1.8, 0, 3.8, 0.28)
            for s in (-1, 1):
                a, b = sorted((s * 1.05, s * 1.85))
                g.box(m, a, -3.25, 0.45, b, 0, 2.55, 0.22)
            g.box(m, -1.03, -3.1, 1.35, 1.03, -0.9, 1.95, 0.18)
            for x in (-1.6, 1.4):
                for y in (-3.0, -0.4):
                    g.box("oak_dark", x, y, 0, x + 0.22, y + 0.22, 0.45)
            p.collide(-1.8, -3.2, 0, 1.8, 0, 2.2)
            p.collide(-1.8, -0.95, 0, 1.8, 0, 3.7)
    p, g = new("RockingChair")
    for s in (-1, 1):
        pts = [(s * 1.05, 2.0 * math.sin(math.radians(a)), 0.12 + 2.6 * (1 - math.cos(math.radians(a)))) for a in range(-50, 51, 20)]
        for a, b in zip(pts, pts[1:]):
            g.beam("oak_dark", a, b, 0.2, 0.22)
        g.beam("oak_dark", (s * 1.05, -1.0, 0.45), (s * 1.05, -1.0, 2.9), 0.18)
        g.beam("oak_dark", (s * 1.05, 0.8, 0.45), (s * 1.0, 1.5, 4.7), 0.18)
        g.beam("oak_dark", (s * 1.1, -1.2, 2.95), (s * 1.05, 1.1, 2.95), 0.36, 0.14)
    g.box("oak_dark", -1.1, -1.1, 1.7, 1.1, 1.0, 1.85)
    for i in range(5):
        x = -0.7 + i * 0.35
        g.beam("oak_dark", (x, 0.95, 1.8), (x, 1.42, 4.4), 0.12)
    g.beam("oak_dark", (-1.05, 1.45, 4.5), (1.05, 1.45, 4.5), 0.18, 0.6)
    p.collide(-1.1, -1.1, 0, 1.1, 1.2, 1.85)
    p, g = new("TvStand")
    g.box("oak", -2.3, -1.9, 0.3, 2.3, 0, 0.45)
    g.box("oak", -2.3, -1.9, 1.75, 2.3, 0, 1.95)
    for x in (-2.3, 2.15):
        g.box("oak", x, -1.9, 0, x + 0.15, 0, 1.75)
    screenless(g, 0, -0.1, 1.95, 3.6, 2.7, 1.7)
    for s in (-1, 1):
        g.rod("alloy", (0, -0.8, 4.65), (s * 1.0, -0.6, 6.0), 0.03, sides=4)
    g.box("steel_dark", -1.6, -1.6, 0.45, 0.2, -0.3, 0.85)
    p.collide(-2.3, -1.9, 0, 2.3, 0, 4.6)
    p, g = new("CoffeeTable")
    g.box("oak_dark", -2.3, -1.2, 1.35, 2.3, 1.2, 1.55, 0.05)
    g.box("oak_dark", -2.0, -0.95, 0.4, 2.0, 0.95, 0.5)
    for x in (-2.1, 1.88):
        for y in (-1.05, 0.83):
            g.box("oak_dark", x, y, 0, x + 0.22, y + 0.22, 1.35)
    g.to(-0.8, 0.2, 1.55, 14).box("paper", -0.55, -0.4, 0, 0.55, 0.4, 0.06)
    g.to(-0.6, 0.1, 1.61, -20).box("book_d", -0.45, -0.35, 0, 0.45, 0.35, 0.14)
    g.rod("bottle_brown", (1.2, -0.3, 1.55), (1.2, -0.3, 2.15), 0.16, sides=8)
    g.rod("ceramic", (0.5, 0.5, 1.55), (0.5, 0.5, 1.9), 0.17, sides=8)
    p.collide(-2.3, -1.2, 0, 2.3, 1.2, 1.55)
    p, g = new("BookcaseLow")
    for x in (-2.2, 2.08):
        g.box("oak", x, -1.4, 0, x + 0.12, 0, 4)
    g.box("oak", -2.2, -0.1, 0, 2.2, 0, 4)
    for z in (0.2, 1.45, 2.7, 3.9):
        g.box("oak", -2.2, -1.4, z, 2.2, 0, z + 0.12)
    for z in (0.32, 1.57, 2.82):
        x = -2.0
        while x < 1.9:
            if rng.random() < 0.4:
                x += rng.uniform(0.3, 1.2)
                continue
            w = rng.uniform(0.14, 0.32)
            g.box(("book_a", "book_b", "book_c", "book_d")[rng.integers(4)], x, -1.1, z, x + w, -0.15, z + rng.uniform(0.75, 1.0))
            x += w + 0.01
    p.collide(-2.2, -1.4, 0, 2.2, 0, 4)
    p, g = new("Piano")
    g.box("oak_dark", -3, -1.5, 0, 3, 0, 4.8, 0.06)
    g.box("oak_dark", -3, -2.7, 2.3, 3, -1.5, 2.75)
    for x in (-2.95, 2.75):
        g.box("oak_dark", x, -2.65, 0, x + 0.2, -2.35, 2.3)
        g.box("oak_dark", x, -2.7, 2.75, x + 0.2, -1.5, 3.05)
    g.box("paint_white", -2.7, -2.62, 2.75, 2.7, -1.7, 2.83)
    for i in range(30):
        if i % 7 not in (2, 6) and i not in (11, 18):
            x = -2.7 + (i + 1) * 0.18
            g.box("paint_black", x - 0.05, -2.2, 2.83, x + 0.05, -1.7, 2.95)
    g.box("oak_dark", -1.3, -1.62, 3.2, 1.3, -1.5, 4.2)
    p.collide(-3, -2.7, 0, 3, 0, 3)
    p.collide(-3, -1.5, 0, 3, 0, 4.8)
    p, g = new("FloorLamp")
    g.drum("iron_old", 0, 0, 0, 0.75, 0.14, 12)
    g.rod("brass", (0, 0, 0.1), (0, 0, 5.2), 0.07, sides=6)
    g.drum("cloth_cream", 0, 0, 5.0, 0.95, 1.1, 12, 0.6)
    p.collide(-0.4, -0.4, 0, 0.4, 0.4, 6)
    p, g = new("CoatRack")
    g.rod("oak_dark", (0, 0, 0.3), (0, 0, 6.4), 0.12, sides=6)
    for i in range(4):
        a = math.radians(90 * i + 20)
        g.beam("oak_dark", (0, 0, 0.7), (math.cos(a) * 0.8, math.sin(a) * 0.8, 0.06), 0.14)
        g.beam("oak_dark", (0, 0, 5.7), (math.cos(a) * 0.6, math.sin(a) * 0.6, 6.2), 0.09)
    g.hexa("cloth_brown", [(0.25, -0.5, 2.6), (0.95, -0.4, 2.6), (0.95, 0.5, 2.6), (0.25, 0.45, 2.6)], [(0.35, -0.3, 5.9), (0.6, -0.3, 6.0), (0.6, 0.35, 6.0), (0.35, 0.3, 5.9)])
    p.collide(-0.4, -0.4, 0, 0.4, 0.4, 6)
    p, g = new("ClockTall")
    g.box("oak_dark", -0.95, -1.4, 0, 0.95, 0, 1.9, 0.05)
    g.box("oak_dark", -0.7, -1.2, 1.9, 0.7, 0, 5.4)
    g.box("oak_dark", -0.95, -1.4, 5.4, 0.95, 0, 7.6, 0.05)
    g.prism("oak_dark", [(-0.95, 7.6), (0.95, 7.6), (0, 8.1)], "y", -1.4, 0)
    g.rod("paper", (0, -1.4, 6.5), (0, -1.46, 6.5), 0.72, sides=18)
    for a, l in ((35, 0.55), (150, 0.4)):
        g.beam("paint_black", (0, -1.49, 6.5), (math.sin(math.radians(a)) * l, -1.49, 6.5 + math.cos(math.radians(a)) * l), 0.07, 0.03, up=(0, 1, 0))
    g.box("glass_dark", -0.45, -1.24, 2.3, 0.45, -1.2, 5.0)
    p.collide(-0.95, -1.4, 0, 0.95, 0, 7.6)
    p, g = new("Fireplace")  # On a wall, with its chimney breast: it does not burn.
    for s in (-1, 1):
        a, b = sorted((s * 1.9, s * 3.6))
        g.box("brick_old", a, -2.0, 0, b, 0, 4.6)
    g.box("brick_old", -3.6, -2.0, 3.4, 3.6, 0, 4.6)
    g.box("brick_soot", -1.9, -0.3, 0, 1.9, 0, 3.4)
    g.box("oak_dark", -4, -2.4, 4.6, 4, 0, 5.05, 0.06)
    g.box("brick_old", -2.7, -1.6, 5.05, 2.7, 0, 11.4)
    g.box("stone", -3.9, -3.4, 0, 3.9, -2.0, 0.22)
    for x in (-0.8, 0.8):
        g.box("iron_old", x - 0.08, -1.7, 0, x + 0.08, -0.5, 0.45)
    for i, (y, z) in enumerate(((-1.4, 0.62), (-0.85, 0.62), (-1.1, 1.0))):
        g.rod("lap_burnt", (-1.3 + 0.1 * i, y, z), (1.2, y + 0.1, z), 0.24, sides=7)
    for x, m in ((-2.6, "brass"), (2.4, "ceramic")):
        g.drum(m, x, -1.0, 5.05, 0.25, 0.7, 8, 0.16)
    g.box("oak_dark", -1.2, -1.4, 5.9, 1.2, -1.6 - 0.12, 8.0)
    g.box("paper_old", -1.0, -1.76, 6.1, 1.0, -1.7, 7.8)
    p.collide(-3.6, -2.0, 0, -1.9, 0, 4.8)
    p.collide(1.9, -2.0, 0, 3.6, 0, 4.8)
    p.collide(-2.7, -1.6, 0, 2.7, 0, 11.4)

    # ---------------------------------------------------------------- Table and kitchen
    p, g = new("DiningTable")
    g.box("oak", -3.5, -2, 2.85, 3.5, 2, 3.05, 0.05)
    g.box("oak", -3.1, -1.6, 2.4, 3.1, 1.6, 2.85)
    for x in (-3.2, 2.85):
        for y in (-1.7, 1.35):
            g.box("oak", x, y, 0, x + 0.35, y + 0.35, 2.4)
    for x, y in ((-1.8, -1.2), (0.4, 1.1), (1.9, -1.1)):
        g.lathe("ceramic", x, y, [(0.0, 3.06), (0.35, 3.07), (0.55, 3.16), (0.5, 3.18), (0.0, 3.1)], 12)
    g.rod("bottle_green", (0.3, 0, 3.05), (0.3, 0, 3.8), 0.2, sides=8)
    g.rod("bottle_green", (0.3, 0, 3.8), (0.3, 0, 4.2), 0.17, 0.07, 8)
    g.rod("ceramic", (-0.7, 0.4, 3.05), (-0.7, 0.4, 3.4), 0.17, sides=8)
    p.collide(-3.5, -2, 0, 3.5, 2, 3.05)
    p, g = new("RoundTable")
    g.drum("oak_dark", 0, 0, 2.9, 2.2, 0.18, 20)
    g.rod("oak_dark", (0, 0, 0.3), (0, 0, 2.9), 0.28, 0.2, 8)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        g.beam("oak_dark", (0, 0, 0.55), (math.cos(a) * 1.3, math.sin(a) * 1.3, 0.1), 0.24)
    g.rod("bottle_brown", (0.4, 0.3, 3.08), (0.4, 0.3, 3.8), 0.17, sides=8)
    g.rod("ceramic", (-0.6, -0.4, 3.08), (-0.6, -0.4, 3.45), 0.18, sides=8)
    g.to(-0.5, 0.7, 3.08, 30).box("paper_old", -0.3, -0.2, 0, 0.3, 0.2, 0.03)
    p.collide(-1.7, -1.7, 0, 1.7, 1.7, 3.08)
    p, g = new("ChairHome")
    chair = lambda q: ([q.box("oak", x, y, 0, x + 0.17, y + 0.17, h) for x in (-0.85, 0.68) for y, h in ((-0.85, 1.75), (0.68, 4.1))], q.box("oak", -0.92, -0.92, 1.75, 0.92, 0.92, 1.92, 0.04), [q.box("oak", -0.7, 0.72, z, 0.7, 0.82, z + 0.4) for z in (2.5, 3.15, 3.65)])
    chair(g)
    p.collide(-0.85, -0.85, 0, 0.85, 0.85, 1.9)
    p, g = new("ChairFallen")
    m = np.eye(4)
    m[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
    m[2, 3] = 0.92
    chair(g.tilt(m))
    p.collide(-0.85, -1, 0, 0.85, 0.9, 1.2)

    def cabinet(name, mat="cab_white", kind="doors"):
        p, g = new(name)
        g.box(mat, -2, -2.3, 0.35, 2, 0, 3.1)
        g.box("pit", -2, -2.05, 0, 2, 0, 0.35)
        g.box("counter", -2, -2.55, 3.1, 2, 0, 3.3)
        g.box("counter", -2, -0.14, 3.3, 2, 0, 3.75)
        if kind == "drawers":
            drawers(g, mat, -2, 0, -2.3, 0.4, 3.05, 4, "alloy", out=(2,))
            drawers(g, mat, 0, 2, -2.3, 0.4, 3.05, 4, "alloy")
        else:
            for s in (-1, 1):
                a, b = sorted((s * 0.04, s * 1.96))
                if (kind, s) == ("doors", 1):  # One was left open.
                    g.box("pit", a, -2.32, 0.45, b, -2.29, 3.0)
                    q = g.to(1.96, -2.32, 0, 180 + 70)
                    q.box(mat, 0, 0, 0.45, 1.9, 0.12, 3.0)
                    continue
                g.box(mat, a, -2.4, 0.45, b, -2.3, 3.0)
                g.box(mat, a + 0.25, -2.45, 0.7, b - 0.25, -2.4, 2.75)
                g.box("alloy", s * 0.3 - 0.05, -2.52, 2.1, s * 0.3 + 0.05, -2.42, 2.6)
        if kind == "sink":
            g.box("alloy", -1.5, -2.15, 3.28, 1.5, -0.45, 3.36)
            g.box("pit", -1.3, -1.95, 3.34, 1.3, -0.65, 3.38)
            g.pipe("alloy", [(0, -0.4, 3.3), (0, -0.4, 4.4), (0, -1.1, 4.5), (0, -1.15, 4.2)], 0.09, 6)
            for s in (-1, 1):
                g.rod("alloy", (s * 0.6, -0.4, 3.3), (s * 0.6, -0.4, 3.65), 0.12, sides=6)
            for x, y in ((-0.8, -1.2), (0.5, -1.5)):
                g.lathe("ceramic", x, y, [(0.0, 3.38), (0.35, 3.39), (0.55, 3.5), (0.0, 3.42)], 10)
        elif kind == "doors":
            g.rod("steel_red", (-1.2, -1.0, 3.3), (-1.2, -1.0, 4.1), 0.33, sides=10)
            g.to(0.6, -1.3, 3.3, 24).box("wood_light", -0.75, -0.5, 0, 0.75, 0.5, 0.12)
        p.collide(-2, -2.4, 0, 2, 0, 3.3)

    cabinet("CabBase")
    cabinet("CabDrawers", kind="drawers")
    cabinet("CabSink", kind="sink")
    p, g = new("WallCab")  # Its lower side is at z = 0, on a wall at +y.
    g.box("cab_white", -2, -1.3, 0, 2, 0, 0.12)
    g.box("cab_white", -2, -1.3, 2.7, 2, 0, 2.85)
    g.box("cab_white", -2, -0.1, 0, 2, 0, 2.8)
    g.box("cab_white", -2, -1.2, 1.35, 2, 0, 1.45)
    for x in (-2, -0.05, 1.9):
        g.box("cab_white", x, -1.3, 0, x + 0.1, 0, 2.8)
    g.box("cab_white", -1.94, -1.4, 0.05, -0.03, -1.3, 2.8)
    q = g.to(1.97, -1.32, 0, 180 + 82)
    q.box("cab_white", 0, 0, 0.05, 1.92, 0.1, 2.8)
    goods(g, rng, 0.05, 1.8, -1.1, -0.2, 0.12, 0.5)
    goods(g, rng, 0.05, 1.8, -1.1, -0.2, 1.45, 0.4)
    p, g = new("StoveHome")
    g.box("enamel", -1.7, -2.5, 0.25, 1.7, 0, 3.3, 0.06)
    g.box("enamel", -1.7, -0.35, 3.3, 1.7, 0, 4.4, 0.06)
    g.box("iron_old", -1.6, -2.4, 3.3, 1.6, -0.4, 3.36)
    g.box("steel_dark", -1.35, -2.56, 0.9, 1.35, -2.5, 2.4, 0.04)
    g.rod("alloy", (-1.3, -2.7, 2.55), (1.3, -2.7, 2.55), 0.07, sides=6)
    for s in (-1, 1):
        g.rod("alloy", (s * 1.2, -2.7, 2.55), (s * 1.2, -2.5, 2.55), 0.05, sides=5)
        for y in (-1.9, -0.95):
            g.rod("iron_old", (s * 0.8, y, 3.36), (s * 0.8, y, 3.46), 0.5, sides=12)
    for i in range(4):
        g.rod("steel_dark", (-1.2 + i * 0.8, -2.5, 2.95), (-1.2 + i * 0.8, -2.62, 2.95), 0.14, sides=8)
    g.drum("alloy", 0.8, -0.95, 3.46, 0.5, 0.8, 12)
    p.collide(-1.7, -2.5, 0, 1.7, 0, 3.4)
    for name, open_, mat in (("FridgeHome", 0, "enamel"), ("FridgeOpen", 1, "enamel_green")):
        p, g = new(name)
        if open_:
            for a, b, c, d in ((-1.7, 0.2, -1.5, 7.3), (1.5, 0.2, 1.7, 7.3), (-1.7, 7.1, 1.7, 7.3), (-1.7, 0.2, 1.7, 0.7), (-1.7, 5.3, 1.7, 5.5)):
                g.box(mat, a, -2.6, b, c, 0, d)
            g.box("plastic_white", -1.5, -0.25, 0.7, 1.5, 0, 7.1)
            for z in (1.7, 2.9, 4.1):
                g.box("alloy", -1.5, -2.4, z, 1.5, -0.2, z + 0.06)
            goods(g, rng, -1.4, 1.4, -2.0, -0.6, 1.76, 0.35)
            goods(g, rng, -1.4, 1.4, -2.0, -0.6, 0.7, 0.35)
            q = g.to(-1.7, -2.6, 0, -108)
            q.box(mat, 0, -0.3, 0.3, 3.35, 0, 5.3, 0.06)
            q.box("plastic_white", 0.2, 0, 0.5, 3.1, 0.06, 5.1)
            q.box("alloy", 2.9, -0.45, 2.6, 3.05, -0.3, 4.4)
            g.box(mat, -1.68, -2.9, 5.45, 1.68, -2.6, 7.25, 0.06)
        else:
            g.box(mat, -1.7, -2.6, 0.2, 1.7, 0, 7.3, 0.08)
            g.box(mat, -1.68, -2.9, 0.3, 1.68, -2.63, 5.3, 0.06)
            g.box(mat, -1.68, -2.9, 5.42, 1.68, -2.63, 7.25, 0.06)
            for z0, z1 in ((3.0, 4.8), (5.8, 6.8)):
                g.box("alloy", 1.25, -3.05, z0, 1.4, -2.9, z1)
            g.to(-0.5, -2.92, 5.9, 0).box("paper_old", -0.35, 0, 0, 0.35, 0.03, 0.8)
        g.box("steel_dark", -1.5, -2.4, 0, 1.5, -0.1, 0.25)
        p.collide(-1.7, -2.8, 0, 1.7, 0, 7.3)
    p, g = new("PantryHome")
    for x in (-2.2, 2.08):
        g.box("cab_wood", x, -1.7, 0, x + 0.12, 0, 8)
    g.box("cab_wood", -2.2, -0.1, 0, 2.2, 0, 8)
    for z in (0.3, 2.0, 3.6, 5.2, 6.7, 7.9):
        g.box("cab_wood", -2.2, -1.7, z, 2.2, 0, z + 0.12)
        if z < 7:
            goods(g, rng, -2.0, 2.0, -1.3, -0.3, z + 0.12, 0.45, 1.1)
    p.collide(-2.2, -1.7, 0, 2.2, 0, 8)
    p, g = new("Washer")
    g.box("enamel_old", -1.4, -2.6, 0.15, 1.4, 0, 3.3, 0.08)
    g.box("enamel_old", -1.4, -0.4, 3.3, 1.4, 0, 3.75, 0.05)
    g.rod("alloy", (0, -2.6, 1.8), (0, -2.72, 1.8), 0.95, sides=20)
    g.rod("glass_dark", (0, -2.7, 1.8), (0, -2.78, 1.8), 0.7, sides=16)
    for x in (-0.9, 0.8):
        g.rod("steel_dark", (x, -0.4, 3.55), (x, -0.5, 3.55), 0.14, sides=8)
    p.collide(-1.4, -2.6, 0, 1.4, 0, 3.4)
    p, g = new("WaterHeater")
    g.drum("enamel_old", 0, -1, 0.35, 0.95, 5.4, 16)
    for x, y in ((-0.6, -1.5), (0.6, -1.5), (0, -0.4)):
        g.box("iron_old", x - 0.1, y - 0.1, 0, x + 0.1, y + 0.1, 0.4)
    for s in (-1, 1):
        g.pipe("copper", [(s * 0.4, -1, 5.7), (s * 0.4, -1, 6.6), (s * 0.4, -0.05, 6.6)], 0.08, 6)
    g.box("steel_dark", -0.3, -2.0, 0.8, 0.3, -1.85, 1.5)
    p.collide(-0.9, -1.9, 0, 0.9, 0, 5.8)
    p, g = new("Bathtub")
    ring = lambda a, b, z: [(-a + 0.5, -b, z), (a - 0.5, -b, z), (a, -b + 0.5, z), (a, b - 0.5, z), (a - 0.5, b, z), (-a + 0.5, b, z), (-a, b - 0.5, z), (-a, -b + 0.5, z)]
    q = g.to(0, -1.65, 0)
    q.loft("enamel_old", [ring(2.8, 1.1, 0.4), ring(3.3, 1.5, 1.2), ring(3.45, 1.6, 2.2)], caps=False)
    q.loft("enamel_old", [ring(3.25, 1.4, 2.2)[::-1], ring(3.1, 1.25, 1.2)[::-1], ring(2.6, 0.9, 0.6)[::-1]], caps=False)
    q.mesh("rust", ring(2.6, 0.9, 0.61), [tuple(range(8))])
    a, b = ring(3.45, 1.6, 2.2), ring(3.25, 1.4, 2.2)
    q.mesh("enamel_old", a + b, [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)])
    q.mesh("enamel_old", ring(2.8, 1.1, 0.4), [tuple(range(8))[::-1]])
    for x in (-2.3, 2.3):
        for y in (-0.8, 0.8):
            q.box("iron_old", x - 0.18, y - 0.18, 0, x + 0.18, y + 0.18, 0.5)
    g.pipe("alloy", [(2.9, -0.1, 1.2), (2.9, -0.1, 3.2), (2.9, -0.7, 3.2), (2.9, -0.75, 2.9)], 0.09, 6)
    g.pipe("alloy", [(2.9, -0.06, 3.0), (2.9, -0.06, 7.4), (2.9, -1.1, 7.6)], 0.07, 6)
    p.collide(-3.4, -3.2, 0, 3.4, -0.05, 2.2)
    p, g = new("ToiletHome")
    g.box("enamel", -1.0, -0.95, 1.9, 1.0, 0, 3.6, 0.1)
    g.box("enamel", -1.05, -1.0, 3.6, 1.05, 0, 3.78, 0.05)
    g.loft("enamel", [[(-0.45, -2.2, 0), (0.45, -2.2, 0), (0.45, -0.6, 0), (-0.45, -0.6, 0)], [(-0.5, -2.0, 0.8), (0.5, -2.0, 0.8), (0.5, -0.6, 0.8), (-0.5, -0.6, 0.8)], [(-0.85, -2.7, 1.65), (0.85, -2.7, 1.65), (0.85, -0.7, 1.65), (-0.85, -0.7, 1.65)]])
    g.box("plastic_white", -0.9, -2.8, 1.65, 0.9, -0.95, 1.8, 0.05)
    g.box("pit", -0.5, -2.4, 1.8, 0.5, -1.3, 1.81)
    m = np.eye(4)
    c, s = math.cos(math.radians(100)), math.sin(math.radians(100))
    m[1:3, 1:3], m[:3, 3] = [[c, s], [-s, c]], (0, -0.98, 1.82)
    g.box("plastic_white", -0.85, -1.1, 1.85, 0.85, -0.98, 3.55, 0.05)
    p.collide(-0.9, -2.7, 0, 0.9, 0, 1.8)
    p, g = new("BasinHome")
    g.rod("enamel", (0, -0.7, 0), (0, -0.7, 2.6), 0.32, 0.4, 10)
    g.loft("enamel", [[(-0.7, -1.2, 2.4), (0.7, -1.2, 2.4), (0.7, 0, 2.4), (-0.7, 0, 2.4)], [(-1.25, -1.8, 3.1), (1.25, -1.8, 3.1), (1.25, 0, 3.1), (-1.25, 0, 3.1)]])
    g.box("pit", -0.8, -1.5, 3.1, 0.8, -0.5, 3.115)
    g.pipe("alloy", [(0, -0.25, 3.1), (0, -0.25, 3.7), (0, -0.8, 3.7)], 0.07, 6)
    g.box("oak", -1.2, -0.45, 4.6, 1.2, 0, 7.0, 0.05)
    g.box("mirror", -1.0, -0.5, 4.8, 1.0, -0.45, 6.8)
    p.collide(-1.2, -1.8, 0, 1.2, 0, 3.1)
    p, g = new("TowelShelf")
    for x in (-1.2, 1.1):
        for y in (-1.1, -0.1):
            g.box("oak", x, y, 0, x + 0.1, y + 0.1, 5.8)
    for z in (0.6, 2.2, 3.8, 5.4):
        g.box("oak", -1.2, -1.1, z, 1.2, 0, z + 0.1)
    for z, m in ((0.7, "towel"), (2.3, "cloth_cream"), (3.9, "towel")):
        g.box(m, -0.9, -0.95, z, 0.4, -0.1, z + 0.45, 0.1)
    p.collide(-1.2, -1.1, 0, 1.2, 0, 5.8)
    p, g = new("Woodstove")
    g.box("iron_old", -1.4, -2.5, 0.7, 1.4, -0.4, 3.3, 0.12)
    g.box("iron_old", -1.55, -2.65, 3.3, 1.55, -0.3, 3.5, 0.05)
    for x in (-1.2, 1.0):
        for y in (-2.3, -0.8):
            g.box("iron_old", x, y, 0, x + 0.2, y + 0.2, 0.7)
    g.box("steel_dark", -0.8, -2.62, 1.2, 0.8, -2.5, 2.7, 0.05)
    g.box("brass", 0.55, -2.72, 1.85, 0.7, -2.6, 2.2)
    g.rod("iron_old", (0, -1.1, 3.5), (0, -1.1, 11.6), 0.34, sides=10)
    g.drum("alloy", -0.8, -1.7, 3.5, 0.42, 0.6, 10)
    p.collide(-1.4, -2.5, 0, 1.4, -0.4, 3.5)
    p, g = new("FirewoodStack")
    for x in (-2.4, 2.25):
        g.box("stud_old", x, -1.7, 0, x + 0.15, -0.1, 3.0)
    for row in range(5):
        for i in range(8 - row % 2):
            x = -2.0 + i * 0.57 + (0.28 if row % 2 else 0)
            if row == 4 and i % 3 == 1:
                continue
            g.rod("bark_dead", (x, -1.7 + rng.uniform(-0.1, 0.1), 0.28 + row * 0.46), (x, -0.1, 0.28 + row * 0.46), 0.31, sides=6)
    p.collide(-2.4, -1.7, 0, 2.4, 0, 2.6)

    # ---------------------------------------------------------------- What was left
    for i in range(2):
        p, g = new(f"Boxes{i}")
        for x, y, z, w, a in (((-0.8, 0.2, 0, 1.7, 8), (0.95, -0.2, 0, 1.4, -14), (-0.6, 0.2, 1.36, 1.25, 25)), ((0, 0, 0, 1.9, 4), (0.1, 0.1, 1.52, 1.5, -18), (1.3, -0.7, 0, 0.9, 40)))[i]:
            q = g.to(x, y, z, a)
            q.box("card", -w / 2, -w * 0.42, 0, w / 2, w * 0.42, w * 0.8)
            q.box("paper_old", -w / 2 - 0.01, -0.1, w * 0.45, w / 2 + 0.01, 0.1, w * 0.8 + 0.012)
        p.collide(-1.6, -0.9, 0, 1.6, 0.9, 1.5)
    for i in range(5):
        p, g = new(f"Junk{i}")
        for _ in range(9):
            x, y, a = rng.uniform(-1.8, 1.8), rng.uniform(-1.5, 1.5), rng.uniform(0, 360)
            q, u = g.to(x, y, 0.0, a), rng.random()
            if u < 0.35:
                q.box(("paper", "paper_old", "card")[rng.integers(3)], -0.45, -0.32, 0.012, 0.45, 0.32, 0.04)
            elif u < 0.55:
                q.rod(("steel_red", "steel_light")[rng.integers(2)], (-0.3, 0, 0.23), (0.3, 0, 0.23), 0.23, sides=8)
            elif u < 0.7:
                q.box(("book_a", "book_b", "book_c")[rng.integers(3)], -0.4, -0.28, 0.0, 0.4, 0.28, 0.16)
            elif u < 0.85:
                q.box("deck_wood", -1.2, -0.2, 0, 1.2, 0.2, 0.15)
            else:
                q.rod("bottle_brown", (-0.35, 0, 0.17), (0.25, 0, 0.17), 0.17, sides=8)
        shapes.chunk(g, rng, "paper_bad", 0.6, 0.4, 0, 0.8)
        shapes.chunk(g, rng, "paper_bad", -0.9, -0.6, 0, 0.6)
    for i, (w, h, m) in enumerate(((2.4, 1.8, "cloth_green"), (3.0, 2.2, "cloth_brown"), (1.7, 2.2, "cloth_blue"))):
        p, g = new(f"Picture{i}")  # On a wall at +y, its middle at 0; one hangs badly.
        q = g
        if i == 1:
            m4 = np.eye(4)
            c, s = math.cos(math.radians(9)), math.sin(math.radians(9))
            m4[0, 0], m4[0, 2], m4[2, 0], m4[2, 2] = c, -s, s, c
            q = g.tilt(m4)
        q.box("oak_dark", -w / 2, -0.16, -h / 2, w / 2, 0, h / 2, 0.04)
        q.box("paper", -w / 2 + 0.18, -0.19, -h / 2 + 0.18, w / 2 - 0.18, -0.15, h / 2 - 0.18)
        q.box(m, -w / 2 + 0.4, -0.21, -h / 2 + 0.4, w / 2 - 0.4, -0.18, h * 0.02)
        q.box("cloth_grey", -w / 2 + 0.4, -0.21, h * 0.02, w / 2 - 0.4, -0.18, h / 2 - 0.4)
    p, g = new("WallShelf")
    g.box("oak", -2, -1.1, 0, 2, 0, 0.16)
    for x in (-1.6, 1.5):
        g.prism("oak", [(-0.95, 0), (0, 0), (0, -0.9)], "x", x, x + 0.12)
    goods(g, rng, -1.9, 1.9, -0.8, -0.2, 0.16, 0.6)
    p, g = new("WallClock")
    g.rod("oak_dark", (0, 0, 0), (0, -0.16, 0), 0.72, sides=20)
    g.rod("paper", (0, -0.16, 0), (0, -0.19, 0), 0.6, sides=20)
    for a, l in ((-20, 0.45), (95, 0.32)):
        g.beam("paint_black", (0, -0.21, 0), (math.sin(math.radians(a)) * l, -0.21, math.cos(math.radians(a)) * l), 0.06, 0.03, up=(0, 1, 0))
    p, g = new("Calendar")
    g.box("paper", -0.55, -0.05, -0.9, 0.55, 0, 0.9)
    g.box("steel_red", -0.55, -0.07, 0.35, 0.55, -0.03, 0.9)
    for i in range(4):
        g.box("paper_old", -0.45, -0.065, -0.75 + i * 0.26, 0.45, -0.04, -0.6 + i * 0.26)
    p, g = new("Antlers")
    g.box("oak_dark", -0.5, -0.16, -0.7, 0.5, 0, 0.6, 0.06)
    for s in (-1, 1):
        pts = [(s * 0.15, -0.16, 0.2), (s * 0.7, -0.6, 0.7), (s * 1.2, -0.7, 1.4), (s * 1.1, -0.5, 2.1)]
        for a, b in zip(pts, pts[1:]):
            g.rod("linen", a, b, 0.08, 0.06, 5)
        g.rod("linen", pts[1], (s * 0.7, -0.95, 1.4), 0.06, 0.02, 5)
        g.rod("linen", pts[2], (s * 1.6, -0.8, 1.9), 0.06, 0.02, 5)

    # ---------------------------------------------------------------- Shops
    for i in range(2):
        p, g = new(f"ShopShelf{i}")
        for x in (-4, 0, 3.88):
            g.box("cab_wood", x, -1.7, 0, x + 0.12, 0, 6.3)
        g.box("cab_wood", -4, -0.1, 0, 4, 0, 6.3)
        for z in (0.3, 1.7, 3.1, 4.5, 6.1):
            g.box("cab_wood", -4, -1.7, z, 4, 0, z + 0.12)
            if z < 6:
                goods(g, rng, -3.8, -0.1, -1.3, -0.3, z + 0.12, (0.5, 0.25)[i], 1.1)
                goods(g, rng, 0.2, 3.7, -1.3, -0.3, z + 0.12, (0.35, 0.5)[i], 1.1)
        p.collide(-4, -1.7, 0, 4, 0, 6.3)
        p, g = new(f"Gondola{i}")
        g.box("steel_white", -4, -0.08, 0, 4, 0.08, 4.8)
        g.box("steel_grey", -4, -1.5, 0, 4, 1.5, 0.4)
        for x in (-4, 3.85):
            g.box("steel_grey", x, -0.2, 0, x + 0.15, 0.2, 4.8)
        for s in (-1, 1):
            for z, d in ((0.4, 1.5), (1.6, 1.3), (2.8, 1.15), (4.0, 1.0)):
                a, b = sorted((s * 0.08, s * d))
                if z > 1:
                    g.box("steel_white", -3.9, a, z, 3.9, b, z + 0.08)
                goods(g, rng, -3.8, 3.7, a, b, z + (0.08 if z > 1 else 0), (0.32, 0.2)[i])
        p.collide(-4, -1.5, 0, 4, 1.5, 4.8)
    p, g = new("GondolaFallen")  # On its side.
    g.box("steel_white", -4, -2.4, 0.9, 4, 2.4, 1.06)
    for x in (-4, 3.85):
        g.box("steel_grey", x, -2.4, 0.6, x + 0.15, 2.4, 1.3)
    for y, d in ((-2.3, 1.5), (-1.0, 1.3), (0.3, 1.15), (1.6, 1.0)):
        g.box("steel_white", -3.9, y, 0, 3.9, y + 0.1, 0.95)
        g.box("steel_white", -3.9, y, 1.0, 3.9, y + 0.1, 1.0 + d)
    for _ in range(9):
        x, y = rng.uniform(-3.8, 3.8), rng.uniform(2.5, 3.2)
        g.to(x, y, 0, rng.uniform(0, 360)).rod(("steel_red", "steel_light", "steel_yellow")[rng.integers(3)], (-0.3, 0, 0.23), (0.3, 0, 0.23), 0.23, sides=8)
    p.collide(-4, -2.4, 0, 4, 2.4, 2.4)
    p, g = new("ShopCounter")  # Who sells is at +y.
    g.box("cab_wood", -4, -1.2, 0, 4, -1.0, 3.2)
    for x in (-4, 3.8):
        g.box("cab_wood", x, -1.2, 0, x + 0.2, 1.1, 3.2)
    g.box("counter_wood", -4.15, -1.4, 3.2, 4.15, 1.2, 3.45, 0.05)
    g.box("cab_wood", -3.8, -1.0, 1.6, 3.8, 1.0, 1.72)
    for i in range(4):
        g.box("cab_wood", -3.8 + i * 1.95, -1.28, 0.5, -2.05 + i * 1.95, -1.2, 2.8, 0.05)
    q = g.to(2.2, 0.1, 3.45, 180)  # The till, open and empty.
    q.box("steel_dark", -0.9, -0.8, 0, 0.9, 0.7, 0.55, 0.05)
    q.box("steel_grey", -0.8, -1.5, 0.05, 0.8, -0.8, 0.4)
    q.hexa("steel_dark", [(-0.8, -0.6, 0.55), (0.8, -0.6, 0.55), (0.8, 0.6, 0.55), (-0.8, 0.6, 0.55)], [(-0.7, 0.0, 1.4), (0.7, 0.0, 1.4), (0.7, 0.55, 1.4), (-0.7, 0.55, 1.4)])
    g.drum("glass_clear", -2.6, 0, 3.45, 0.42, 1.0, 10)
    p.collide(-4.1, -1.3, 0, 4.1, 1.2, 3.45)
    p, g = new("ColdCase")  # Of drinks; without power.
    g.box("steel_red", -3, -2.7, 0, 3, 0, 0.8)
    g.box("steel_red", -3, -2.7, 6.5, 3, 0, 7.6, 0.06)
    for x in (-3, 2.85):
        g.box("steel_white", x, -2.7, 0.8, x + 0.15, 0, 6.5)
    g.box("steel_white", -3, -0.15, 0.8, 3, 0, 6.5)
    for z in (0.8, 2.2, 3.6, 5.0):
        g.box("alloy", -2.85, -2.3, z, 2.85, -0.15, z + 0.06)
        goods(g, rng, -2.7, 2.6, -1.9, -0.5, z + 0.06, 0.3)
    for x in (-2.9, -0.02):
        for a, b, c, d in ((0, 0.8, 0.14, 6.5), (2.78, 0.8, 2.92, 6.5), (0, 0.8, 2.92, 0.95), (0, 6.35, 2.92, 6.5)):
            g.box("steel_dark", x + a, -2.75, b, x + c, -2.65, d)
    g.box("glass_home", -2.76, -2.72, 0.95, -0.12, -2.68, 6.35)
    g.prism("glass_home", [(0.12, 0.95), (2.0, 0.95), (1.1, 1.7), (0.5, 2.9), (0.12, 3.6)], "y", -2.72, -2.68)
    p.collide(-3, -2.75, 0, 3, 0, 7.6)
    p, g = new("BarCounter")  # Who serves is at +y.
    g.box("oak_dark", -7, -0.9, 0, 7, -0.6, 3.6)
    for x in (-7, 6.7):
        g.box("oak_dark", x, -0.9, 0, x + 0.3, 1.0, 3.6)
    for i in range(7):
        g.box("oak_dark", -6.8 + i * 1.96, -1.0, 0.6, -5.1 + i * 1.96, -0.9, 3.0, 0.05)
    g.box("counter_wood", -7.2, -1.3, 3.6, 7.2, 1.2, 3.9, 0.07)
    g.box("oak_dark", -6.7, -0.6, 1.8, 6.7, 0.9, 1.92)
    g.rod("brass", (-6.9, -1.35, 0.7), (6.9, -1.35, 0.7), 0.1, sides=8)
    for x in (-6, -2, 2, 6):
        g.rod("brass", (x, -1.35, 0.7), (x, -0.9, 0.7), 0.07, sides=6)
    goods(g, rng, -6, 6, -0.6, 0.6, 3.9, 0.12)
    goods(g, rng, -6.5, 6.4, -0.3, 0.7, 1.92, 0.3)
    p.collide(-7.1, -1.2, 0, 7.1, 1.1, 3.9)
    p, g = new("BackBar")
    g.box("oak_dark", -6, -1.7, 0, 6, 0, 3.2)
    for i in range(5):
        g.box("oak_dark", -5.85 + i * 2.36, -1.78, 0.4, -3.65 + i * 2.36, -1.7, 2.9, 0.05)
    g.box("counter_wood", -6.1, -1.8, 3.2, 6.1, 0, 3.4)
    g.box("mirror", -3.0, -0.12, 3.8, 3.0, -0.05, 7.4)
    g.box("oak_dark", -6, -0.08, 3.4, 6, 0, 8.2)
    for x in (-6, -3.2, 2.9, 5.7):
        g.box("oak_dark", x, -0.9, 3.4, x + 0.3, 0, 8.2)
    for z in (4.9, 6.4):
        for a, b in ((-5.7, -3.2), (3.2, 5.7)):
            g.box("oak_dark", a, -0.8, z, b, 0, z + 0.12)
            goods(g, rng, a, b, -0.6, -0.2, z + 0.12, 0.6)
    goods(g, rng, -5.6, 5.5, -1.4, -0.9, 3.4, 0.35)
    g.box("oak_dark", -6.2, -1.1, 8.2, 6.2, 0, 8.6, 0.08)
    p.collide(-6, -1.7, 0, 6, 0, 3.4)
    p.collide(-6, -0.9, 3.4, 6, 0, 8.6)
    p, g = new("Stool")
    g.drum("cloth_red", 0, 0, 2.4, 0.75, 0.3, 14)
    g.rod("alloy", (0, 0, 0), (0, 0, 2.4), 0.13, sides=8)
    g.drum("alloy", 0, 0, 0, 0.65, 0.1, 14)
    g.lathe("alloy", 0, 0, [(0.55, 0.8), (0.62, 0.8), (0.62, 0.88), (0.55, 0.88), (0.55, 0.8)], 12)
    for a in (0, 90):
        g.to(0, 0, 0, a).box("alloy", -0.58, -0.04, 0.81, 0.58, 0.04, 0.87)
    p.collide(-0.5, -0.5, 0, 0.5, 0.5, 2.7)
    p, g = new("Booth")  # Two benches and a table between them; its back is a wall.
    for y, s in ((-1.0, 1), (-7.2, -1)):
        g.box("cab_wood", -3, y - 0.9, 0, 3, y + 0.9, 1.2)
        g.box("cloth_red", -3, y - 0.9, 1.2, 3, y + 0.9, 1.85, 0.12)
        a, b = sorted((y + s * 0.45, y + s * 0.95))
        g.box("cloth_red", -3, a, 1.85, 3, b, 4.3, 0.15)
        p.collide(-3, y - 0.9, 0, 3, y + 0.9, 1.85)
        p.collide(-3, a, 1.85, 3, b, 4.3)
    g.box("counter", -3, -5.3, 2.9, 2.4, -2.9, 3.1, 0.05)
    g.rod("alloy", (-0.4, -4.1, 0), (-0.4, -4.1, 2.9), 0.2, sides=8)
    g.drum("alloy", -0.4, -4.1, 0, 0.8, 0.12, 12)
    g.lathe("ceramic", 0.8, -3.6, [(0.0, 3.11), (0.35, 3.12), (0.55, 3.22), (0.0, 3.14)], 10)
    g.rod("steel_red", (-1.8, -4.4, 3.1), (-1.8, -4.4, 3.8), 0.15, sides=8)
    p.collide(-3, -5.3, 0, 2.4, -2.9, 3.1)
    p, g = new("PoolTable")
    g.box("oak_dark", -4.6, -2.6, 2.0, 4.6, 2.6, 3.0, 0.08)
    g.box("cloth_green", -4.1, -2.1, 3.0, 4.1, 2.1, 3.02)
    for a, b, c, d in ((-4.6, -2.6, 4.6, -2.1), (-4.6, 2.1, 4.6, 2.6), (-4.6, -2.1, -4.1, 2.1), (4.1, -2.1, 4.6, 2.1)):
        g.box("oak_dark", a, b, 3.0, c, d, 3.22)
    for x in (-4.2, 0, 4.2):
        for y in (-2.2, 2.2):
            g.rod("pit", (x, y, 3.2), (x, y, 3.24), 0.24, sides=10)
    for x in (-3.8, 3.8):
        for y in (-1.9, 1.9):
            g.drum("oak_dark", x, y, 0, 0.42, 2.0, 10)
    for i, m in enumerate(("steel_red", "steel_yellow", "paint_white", "steel_navy", "steel_green")):
        g.ball(m, -1.5 + i * 0.9, (-1) ** i * 0.8 + 0.2 * i, 3.14, 0.12, 8, 5)
    g.rod("wood_light", (-2.5, -1.2, 3.1), (1.6, 0.9, 3.3), 0.06, 0.03, 6)
    p.collide(-4.6, -2.6, 0, 4.6, 2.6, 3.2)
    p, g = new("Jukebox")
    g.prism("oak_dark", [(-1.5, 0), (1.5, 0), (1.5, 4), (1.3, 4.8), (0.75, 5.4), (0, 5.6), (-0.75, 5.4), (-1.3, 4.8), (-1.5, 4)], "y", -1.9, 0)
    g.prism("steel_yellow", [(-1.25, 0.3), (1.25, 0.3), (1.25, 3.9), (1.05, 4.6), (0.6, 5.1), (0, 5.3), (-0.6, 5.1), (-1.05, 4.6), (-1.25, 3.9)], "y", -1.98, -1.9)
    g.prism("glass_dark", [(-0.95, 3.0), (0.95, 3.0), (0.95, 3.9), (0.8, 4.4), (0.4, 4.8), (0, 4.95), (-0.4, 4.8), (-0.8, 4.4), (-0.95, 3.9)], "y", -2.03, -1.98)
    g.box("vent", -0.9, -2.03, 0.6, 0.9, -1.98, 2.1)
    g.box("alloy", -0.95, -2.2, 2.4, 0.95, -1.95, 2.8, 0.05)
    p.collide(-1.5, -2, 0, 1.5, 0, 5.5)
    p, g = new("Barrels")
    for x in (-1.25, 1.25):
        g.lathe("oak", x, -1.25, [(0, 0), (0.9, 0), (1.15, 0.8), (1.2, 1.5), (1.15, 2.2), (0.9, 3.0), (0.82, 3.0), (0.82, 2.85), (0, 2.85)], 14)
        for z, r in ((0.35, 1.02), (1.0, 1.19), (2.0, 1.19), (2.65, 1.02)):
            g.rod("iron_old", (x, -1.25, z), (x, -1.25, z + 0.16), r + 0.03, sides=14, caps=False)
    p.collide(-2.4, -2.4, 0, 2.4, -0.1, 3)

    # ---------------------------------------------------------------- Church and school
    for name in ("Pew", "PewFallen"):
        p, g = new(name)
        q = g
        if name == "PewFallen":
            m = np.eye(4)
            m[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
            m[2, 3] = 1.1
            q = g.tilt(m)
        q.box("oak_dark", -5.4, -1.0, 1.65, 5.4, 0.7, 1.85, 0.04)
        q.box("oak_dark", -5.4, 0.7, 1.2, 5.4, 0.9, 3.7)
        q.box("oak_dark", -5.4, 0.6, 3.6, 5.4, 1.05, 3.8, 0.04)
        for x in (-5.5, -0.1, 5.3):
            q.prism("oak_dark", [(-1.1, 0), (1.1, 0), (1.05, 3.7), (0.7, 3.7), (0.55, 2.4), (-1.0, 2.2)], "x", x, x + 0.2)
        if name == "Pew":
            p.collide(-5.5, -1.0, 0, 5.5, 0.9, 1.85)
            p.collide(-5.5, 0.6, 0, 5.5, 1.05, 3.7)
        else:
            p.collide(-5.5, -3.0, 0, 5.5, 0.9, 1.9)
    p, g = new("Altar")
    g.box("oak_dark", -3.5, -1.3, 0, 3.5, 1.3, 3.2)
    g.box("oak_dark", -3.7, -1.5, 3.2, 3.7, 1.5, 3.5, 0.06)
    for i in range(3):
        g.box("oak_dark", -3.2 + i * 2.2, -1.4, 0.6, -1.2 + i * 2.2, -1.3, 2.7, 0.06)
    g.prism("linen", [(-1.52, 3.52), (1.52, 3.52), (1.52, 2.0), (1.56, 2.0), (1.56, 3.56), (-1.56, 3.56), (-1.56, 1.8), (-1.52, 1.8)], "x", -1.4, 1.4)
    for x in (-2.8, 2.8):
        g.rod("brass", (x, 0, 3.5), (x, 0, 4.4), 0.1, sides=6)
        g.drum("brass", x, 0, 3.5, 0.3, 0.1, 10)
        g.rod("paper", (x, 0, 4.4), (x, 0, 4.9), 0.12, sides=6)
    p.collide(-3.6, -1.4, 0, 3.6, 1.4, 3.5)
    p, g = new("Pulpit")
    g.prism("oak_dark", [(-1.5, -1.2), (1.5, -1.2), (1.5, 0.2), (1.2, 0.2), (1.2, -0.9), (-1.2, -0.9), (-1.2, 0.2), (-1.5, 0.2)], "z", 0, 4.6)
    g.hexa("oak_dark", [(-1.6, -1.4, 4.9), (1.6, -1.4, 4.9), (1.6, 0.2, 4.5), (-1.6, 0.2, 4.5)], [(-1.6, -1.4, 5.1), (1.6, -1.4, 5.1), (1.6, 0.2, 4.7), (-1.6, 0.2, 4.7)])
    g.hexa("paper", [(-0.8, -1.2, 5.06), (0.8, -1.2, 5.06), (0.8, -0.2, 4.81), (-0.8, -0.2, 4.81)], [(-0.8, -1.2, 5.18), (0.8, -1.2, 5.18), (0.8, -0.2, 4.93), (-0.8, -0.2, 4.93)])
    p.collide(-1.5, -1.3, 0, 1.5, 0, 4.8)
    p, g = new("SchoolDesk")  # Who sits is at +y, looks to -y.
    g.hexa("oak", [(-1.2, -1.5, 2.6), (1.2, -1.5, 2.6), (1.2, 0, 2.45), (-1.2, 0, 2.45)], [(-1.2, -1.5, 2.8), (1.2, -1.5, 2.8), (1.2, 0, 2.6), (-1.2, 0, 2.6)])
    g.box("steel_green", -1.1, -1.4, 2.0, 1.1, -0.2, 2.45)
    for s in (-1, 1):
        g.beam("iron_old", (s * 1.0, -1.3, 0.05), (s * 1.0, 1.5, 0.05), 0.16, 0.1)
        g.beam("iron_old", (s * 1.0, -0.9, 0.05), (s * 1.0, -0.9, 2.1), 0.14)
        g.beam("iron_old", (s * 1.0, 1.0, 0.05), (s * 1.0, 1.0, 1.5), 0.14)
        g.beam("iron_old", (s * 0.9, 1.6, 1.5), (s * 0.9, 1.9, 3.2), 0.14)
    g.box("oak", -1.0, 0.4, 1.5, 1.0, 1.7, 1.65, 0.04)
    g.hexa("oak", [(-1.0, 1.7, 2.3), (1.0, 1.7, 2.3), (1.0, 1.82, 2.3), (-1.0, 1.82, 2.3)], [(-1.0, 1.85, 3.2), (1.0, 1.85, 3.2), (1.0, 1.97, 3.2), (-1.0, 1.97, 3.2)])
    p.collide(-1.2, -1.5, 0, 1.2, 0, 2.7)
    p.collide(-1.0, 0.4, 0, 1.0, 1.8, 1.65)
    p, g = new("Blackboard")
    g.box("oak", -5, -0.2, 3.0, 5, 0, 7.6, 0.05)
    g.box("steel_slate", -4.8, -0.24, 3.2, 4.8, -0.18, 7.4)
    g.box("oak", -5, -0.55, 2.85, 5, 0, 3.0)
    for w, z, s in (("KEEP THE DOORS SHUT", 6.3, 0.62), ("STAY QUIET AT NIGHT", 5.2, 0.62), ("DAY 41", 4.0, 0.7)):
        g.text("paper", w, 0, -0.2, z, s, font="HAND")
    p, g = new("TeacherDesk")  # Who sits is at +y.
    g.box("oak_dark", -3.2, -1.4, 2.8, 3.2, 1.4, 3.05, 0.05)
    g.box("oak_dark", -3.0, -1.25, 0.4, 3.0, -1.1, 2.8)
    for x in (-3.0, 1.6):
        g.box("oak_dark", x, -1.1, 0.2, x + 1.4, 1.2, 2.8)
        drawers(g.to(0, 0, 0, 180), "oak_dark", -x - 1.35, -x - 0.05, -1.2, 0.3, 2.7, 3)
    g.box("book_a", -2.4, -0.6, 3.05, -1.5, 0.0, 3.25)
    g.box("book_c", -2.3, -0.55, 3.25, -1.5, 0.05, 3.42)
    g.ball("steel_navy", 1.9, -0.2, 3.95, 0.55, 12, 8)
    g.drum("brass", 1.9, -0.2, 3.05, 0.35, 0.12, 10)
    g.rod("brass", (1.9, -0.2, 3.1), (1.9, -0.2, 3.45), 0.06, sides=5)
    p.collide(-3.2, -1.4, 0, 3.2, 1.4, 3.05)

    # ---------------------------------------------------------------- Barn, workshop, mine
    p, g = new("DeskHome")
    g.box("oak", -2.8, -2.5, 2.8, 2.8, 0, 3.0, 0.05)
    g.box("oak", 1.0, -2.3, 0.3, 2.6, -0.1, 2.8)
    drawers(g, "oak", 1.05, 2.55, -2.3, 0.4, 2.75, 3, out=(0,))
    for y in (-2.35, -0.3):
        g.box("oak", -2.65, y, 0, -2.45, y + 0.2, 2.8)
    g.box("oak", -2.6, -0.2, 1.4, 1.0, -0.1, 2.8)
    g.to(-0.8, -1.3, 3.0, 12).box("paper", -0.6, -0.8, 0, 0.6, 0.0, 0.04)
    g.box("beige", -2.3, -1.5, 3.0, -1.4, -0.5, 3.45, 0.1)
    g.rod("bottle_brown", (0.6, -0.6, 3.0), (0.6, -0.6, 3.6), 0.16, sides=8)
    p.collide(-2.8, -2.5, 0, 2.8, 0, 3)
    p, g = new("WorkbenchHome")
    for i in range(4):
        g.box("stud_old", -4, -2.7 + i * 0.68, 2.9, 4, -2.05 + i * 0.68, 3.15)
    for x in (-3.8, 3.5):
        for y in (-2.6, -0.4):
            g.box("stud_old", x, y, 0, x + 0.3, y + 0.3, 2.9)
    g.box("stud_old", -3.9, -2.5, 0.8, 3.9, -0.2, 0.95)
    g.box("ply", -4, -0.12, 3.6, 4, 0, 7.2)
    for x, m, l in ((-3.2, "iron_old", 1.6), (-2.2, "steel_red", 1.2), (-1.3, "iron_old", 1.9), (0.2, "steel_light", 1.4), (1.4, "iron_old", 1.7), (2.6, "steel_yellow", 1.1)):
        g.box("wood_light", x - 0.1, -0.24, 5.0, x + 0.1, -0.12, 5.0 + l * 0.6)
        g.box(m, x - 0.28, -0.26, 5.0 + l * 0.6, x + 0.28, -0.12, 5.0 + l, 0.04)
    g.box("steel_red", -3.4, -1.9, 0.95, -1.6, -0.9, 1.9, 0.06)
    g.box("iron_old", 2.4, -2.9, 3.15, 3.4, -1.6, 3.9, 0.08)
    goods(g, rng, -3.6, 1.8, -1.8, -0.8, 3.15, 0.3)
    p.collide(-4, -2.7, 0, 4, 0, 3.15)

    def bale(q, mat="straw"):
        q.box(mat, -2.2, -1.2, 0, 2.2, 1.2, 2.3, 0.12)
        for x in (-1.1, 1.1):
            for a, b, c, d in ((-1.23, 0, -1.19, 2.3), (1.19, 0, 1.23, 2.3), (-1.2, 2.29, 1.2, 2.33)):
                q.box("wood_light", x - 0.05, a, b, x + 0.05, c, d)
    p, g = new("HayBale")
    bale(g)
    p.collide(-2.2, -1.2, 0, 2.2, 1.2, 2.3)
    p, g = new("HayBales")
    for x, y, z, a in ((-2.0, -1.2, 0, 1), (2.3, -1.25, 0, -2), (-1.9, 1.25, 0, 0), (2.4, 1.2, 0, 3), (-0.4, 0.2, 2.3, 8)):
        bale(g.to(x, y, z, a), "straw" if z == 0 else "straw_old")
    p.collide(-4.2, -2.4, 0, 4.4, 2.4, 2.3)
    p.collide(-2.6, -1.0, 2.3, 1.8, 1.4, 4.6)
    p, g = new("HayRound")
    g.rod("straw_old", (-2.4, 0, 2.6), (2.4, 0, 2.6), 2.65, sides=20)
    for x in (-1.5, 0, 1.5):
        g.rod("wood_light", (x - 0.05, 0, 2.6), (x + 0.05, 0, 2.6), 2.68, sides=20, caps=False)
    p.collide(-2.4, -2.1, 0, 2.4, 2.1, 5.0)
    p, g = new("Sacks")
    for x, y, z, a in ((-1.3, 0, 0, 5), (1.3, 0.1, 0, -8), (0.1, 0, 0.85, 90), (1.6, 0.0, 0.85, 10), (0.4, 0.1, 1.65, -20)):
        g.to(x, y, z, a).box(("sandbag", "cloth_cream")[int(z > 1)], -1.2, -0.75, 0, 1.2, 0.75, 0.88, 0.34)
    p.collide(-2.4, -0.8, 0, 2.6, 0.9, 1.7)
    p, g = new("Trough")
    g.prism("galva_old", [(-1.0, 0.5), (1.0, 0.5), (1.1, 2.0), (0.98, 2.0), (0.88, 0.62), (-0.88, 0.62), (-0.98, 2.0), (-1.1, 2.0)], "x", -3.4, 3.4)
    for s in (-1, 1):
        a, b = sorted((s * 3.4, s * 3.3))
        g.prism("galva_old", [(-1.0, 0.5), (1.0, 0.5), (1.1, 2.0), (-1.1, 2.0)], "x", a, b)
        for y in (-0.8, 0.8):
            g.box("stud_old", s * 2.8 - 0.15, y - 0.15, 0, s * 2.8 + 0.15, y + 0.15, 0.6)
    g.box("straw_old", -3.2, -0.85, 0.7, 3.2, 0.85, 1.25)
    p.collide(-3.4, -1.1, 0, 3.4, 1.1, 2.0)
    p, g = new("MilkCans")
    for x, y in ((-0.9, 0.2), (0.8, -0.2)):
        g.lathe("galva_old", x, y, [(0, 0), (0.75, 0), (0.75, 1.7), (0.45, 2.2), (0.45, 2.6), (0.55, 2.62), (0.55, 2.8), (0, 2.8)], 14)
        for s in (-1, 1):
            g.box("galva_old", x + s * 0.72, y - 0.1, 1.2, x + s * 0.9, y + 0.1, 1.7)
    p.collide(-1.6, -0.9, 0, 1.6, 0.9, 2.7)
    p, g = new("Safe")
    g.box("steel_green", -1.5, -2.6, 0.2, 1.5, 0, 4.3, 0.1)
    g.box("steel_dark", -1.4, -2.5, 0, 1.4, -0.1, 0.2)
    g.box("steel_green", -1.25, -2.8, 0.5, 1.25, -2.6, 4.0, 0.08)
    g.rod("brass", (0.4, -2.8, 2.6), (0.4, -2.95, 2.6), 0.3, sides=14)
    g.box("brass", -0.75, -2.95, 2.1, -0.15, -2.8, 2.25)
    p.collide(-1.5, -2.8, 0, 1.5, 0, 4.3)
    p, g = new("PostBoxes")
    g.box("oak_dark", -3.5, -1.2, 0, 3.5, 0, 2.2)
    g.box("oak_dark", -3.5, -0.3, 2.2, 3.5, 0, 7.4)
    for i in range(9):
        x = -3.5 + i * 0.86
        g.box("oak_dark", x, -1.0, 2.2, x + 0.1, 0, 7.4)
    for j in range(7):
        z = 2.2 + j * 0.85
        g.box("oak_dark", -3.5, -1.0, z, 3.5, 0, z + 0.1)
        for i in range(8):
            if rng.random() < 0.25:
                g.box(("paper", "paper_old")[rng.integers(2)], -3.35 + i * 0.86, -0.85, z + 0.1, -2.8 + i * 0.86, -0.3, z + 0.1 + rng.uniform(0.05, 0.4))
    p.collide(-3.5, -1.2, 0, 3.5, 0, 7.4)
    p, g = new("ExamBed")
    g.box("steel_white", -1.4, -6.8, 0.2, 1.4, -0.2, 2.4)
    g.box("leather_brown", -1.45, -6.9, 2.4, 1.45, -2.0, 2.9, 0.15)
    g.hexa("leather_brown", [(-1.45, -2.0, 2.4), (1.45, -2.0, 2.4), (1.45, -0.1, 3.0), (-1.45, -0.1, 3.0)], [(-1.45, -2.0, 2.9), (1.45, -2.0, 2.9), (1.45, -0.1, 3.5), (-1.45, -0.1, 3.5)])
    g.box("paper", -0.9, -6.92, 2.9, 0.9, -2.0, 2.93)
    p.collide(-1.45, -6.9, 0, 1.45, 0, 3)
    p, g = new("LogTable")
    for i in range(3):
        g.box("log_end", -3, -1.5 + i * 1.02, 2.7, 3, -0.52 + i * 1.02, 3.0, 0.06)
    for x in (-2.2, 2.2):
        g.rod("bark_dead", (x, -1.1, 0), (x, 0.4, 2.7), 0.2, sides=7)
        g.rod("bark_dead", (x, 1.1, 0), (x, -0.4, 2.7), 0.2, sides=7)
    g.drum("steel_olive", 1.0, 0.2, 3.0, 0.24, 0.5, 8)
    g.lathe("ceramic", -1.0, 0.2, [(0.0, 3.01), (0.35, 3.02), (0.55, 3.12), (0.0, 3.04)], 10)
    p.collide(-3, -1.5, 0, 3, 1.5, 3)
    p, g = new("GunRackHome")
    g.box("oak_dark", -2.2, -0.2, 3.4, 2.2, 0, 7.0, 0.05)
    for z in (4.2, 5.4):
        for x in (-1.5, 1.5):
            g.box("oak_dark", x - 0.15, -0.75, z - 0.12, x + 0.15, -0.2, z)
            g.box("oak_dark", x - 0.15, -0.75, z, x + 0.15, -0.62, z + 0.3)
    base.furniture.rifle(g, -2.1, -0.45, 4.2, 4.2, 1, "steel_dark", "wood_dark")
    p, g = new("OreBench")
    g.box("stud_old", -4, -2.8, 2.9, 4, 0, 3.2)
    for x in (-3.8, 3.4):
        for y in (-2.7, -0.5):
            g.box("stud_old", x, y, 0, x + 0.4, y + 0.4, 2.9)
    for i in range(6):
        shapes.chunk(g, rng, ("rubble", "rust", "stone", "copper")[i % 4], -3.2 + i * 0.8, -1.4 + 0.5 * (-1) ** i, 3.2, rng.uniform(0.7, 1.2))
    g.rod("brass", (2.6, -1.2, 3.2), (2.6, -1.2, 5.0), 0.08, sides=6)
    g.beam("brass", (1.6, -1.2, 4.9), (3.6, -1.2, 5.05), 0.1)
    for x, z in ((1.6, 4.0), (3.6, 4.15)):
        g.lathe("brass", x, -1.2, [(0, z), (0.42, z + 0.12), (0.38, z + 0.14), (0, z + 0.04)], 12)
        for s in (-1, 1):
            g.rod("brass", (x + s * 0.38, -1.2, z + 0.12), (x, -1.2, z + 0.92), 0.02, sides=4)
    p.collide(-4, -2.8, 0, 4, 0, 3.3)
    p, g = new("Vat")
    g.lathe("oak", 0, 0, [(0, 0.2), (1.5, 0.2), (1.6, 3.8), (1.45, 3.8), (1.38, 0.5), (0, 0.5)], 18)
    for z, r in ((0.6, 1.53), (2.0, 1.57), (3.3, 1.61)):
        g.rod("iron_old", (0, 0, z), (0, 0, z + 0.2), r, sides=18, caps=False)
    g.lathe("water_pond", 0, 0, [(1.4, 2.4), (0, 2.4)][::-1], 14)
    g.lathe("oak", 0, 0, [(0, 0), (1.3, 0), (1.3, 0.2)], 12)
    p.collide(-1.4, -1.4, 0, 1.4, 1.4, 3.8)
    p, g = new("Lantern")  # The light of those who came through here.
    g.drum("iron_old", 0, 0, 0, 0.32, 0.22, 10)
    g.drum("glow_lamp", 0, 0, 0.3, 0.12, 0.35, 8)
    g.drum("glass_home", 0, 0, 0.22, 0.26, 0.6, 10)
    g.drum("iron_old", 0, 0, 0.82, 0.3, 0.16, 10, 0.12)
    g.pipe("iron_old", [(-0.28, 0, 0.8), (-0.24, 0, 1.3), (0.24, 0, 1.3), (0.28, 0, 0.8)], 0.03, 4)
    p.light(0, 0, 0.9, (1, 0.72, 0.42), power=0.55, reach=20)
    p, g = new("Candles")
    for x, y, h in ((0, 0, 0.7), (0.3, 0.14, 0.45), (-0.2, 0.26, 0.3)):
        g.rod("paper", (x, y, 0), (x, y, h), 0.1, sides=7)
        g.rod("glow_candle", (x, y, h + 0.02), (x, y, h + 0.22), 0.05, 0.01, 5)
    p.light(0, 0, 1.1, (1, 0.66, 0.34), power=0.4, reach=16)
    p, g = new("CeilingLamp")  # Hangs from a ceiling at z = 0; off.
    g.rod("iron_old", (0, 0, 0.02), (0, 0, -1.6), 0.04, sides=5)
    g.drum("brass", 0, 0, -0.1, 0.3, 0.12, 10)
    g.rod("enamel_green", (0, 0, -2.2), (0, 0, -1.6), 0.9, 0.16, 14)
    g.ball("plastic_white", 0, 0, -2.2, 0.22, 8, 5)
    for i, (m, m2) in enumerate((("carpet_old_red", "cloth_mustard"), ("carpet_old_blue", "cloth_cream"), ("carpet_beige", "cloth_brown"))):
        p, g = new(f"Rug{i}")  # 9 x 6
        g.box(m2, -4.5, -3, 0.005, 4.5, 3, 0.05)
        g.box(m, -4.1, -2.6, 0.05, 4.1, 2.6, 0.075)
        for s in (-1, 1):
            for j in range(12):
                g.box("cloth_cream", s * 4.5 - 0.02 if s > 0 else -4.85, -2.85 + j * 0.5, 0.005, s * 4.5 + 0.35 if s > 0 else -4.48, -2.7 + j * 0.5, 0.03)


# ------------------------------------------------------------------------------- Where it goes


class Space:
    """The inside of a room. Its walls are N, E, S, W; what is against N looks to the south."""

    def __init__(self, k, box, z, high, doors=(), windows=(), seed=1, holes=()):
        """doors: (wall, middle, width). windows: (wall, from, to, sill, top). holes: boxes of the floor where nothing stands."""
        self.k, self.z, self.high = k, z, high
        x0, y0, x1, y1 = box
        self.box = (x0 + 0.55, y0 + 0.55, x1 - 0.55, y1 - 0.55)
        self.doors, self.windows = list(doors), list(windows)
        self.rng = np.random.default_rng(seed)
        self.solid, self.free = [tuple(h) for h in holes], []  # What is there, and what has to be kept clear.
        self.hung = []
        self.fronts = []
        x0, y0, x1, y1 = self.box
        for wall, c, w in self.doors:
            r, d = w / 2 + 0.3, 4.4
            b = {"S": (c - r, y0, c + r, y0 + d), "N": (c - r, y1 - d, c + r, y1), "W": (x0, c - r, x0 + d, c + r), "E": (x1 - d, c - r, x1, c + r)}[wall]
            self.free.append(b)
            self.fronts.append({"S": (c, y0 + 1.7), "N": (c, y1 - 1.7), "W": (x0 + 1.7, c), "E": (x1 - 1.7, c)}[wall])

    YAW = {"N": 0, "E": -90, "S": 180, "W": 90}

    def spot(self, wall, s, w, d, gap=0.06):
        """The box of a piece against a wall whose middle is at s along it, and the origin of its back."""
        x0, y0, x1, y1 = self.box
        if wall == "N":
            return (s - w / 2, y1 - gap - d, s + w / 2, y1 - gap), (s, y1 - gap)
        if wall == "S":
            return (s - w / 2, y0 + gap, s + w / 2, y0 + gap + d), (s, y0 + gap)
        if wall == "E":
            return (x1 - gap - d, s - w / 2, x1 - gap, s + w / 2), (x1 - gap, s)
        return (x0 + gap, s - w / 2, x0 + gap + d, s + w / 2), (x0 + gap, s)

    @staticmethod
    def hit(a, b, by=0.0):
        return a[0] < b[2] + by and a[2] > b[0] - by and a[1] < b[3] + by and a[3] > b[1] - by

    def fits(self, b, front=None, by=0.08):
        x0, y0, x1, y1 = self.box
        if b[0] < x0 - 0.01 or b[1] < y0 - 0.01 or b[2] > x1 + 0.01 or b[3] > y1 + 0.01:
            return False
        if any(self.hit(b, q, by) for q in self.solid) or any(self.hit(b, q) for q in self.free):
            return False
        if front and any(self.hit(front, q) for q in self.solid):
            return False
        return self.open_with(b)

    def open_with(self, b, cell=0.7, body=1.15):
        """Whether one still goes from each door to all the others, and most of the floor is reached."""
        x0, y0, x1, y1 = self.box
        nx, ny = max(1, int((x1 - x0) / cell)), max(1, int((y1 - y0) / cell))
        grid = np.zeros((nx, ny), bool)
        X, Y = x0 + (np.arange(nx) + 0.5) * cell, y0 + (np.arange(ny) + 0.5) * cell
        for q in [*self.solid, b]:
            grid |= ((X > q[0] - body) & (X < q[2] + body))[:, None] & ((Y > q[1] - body) & (Y < q[3] + body))[None, :]
        grid |= ((X < x0 + body) | (X > x1 - body))[:, None] | ((Y < y0 + body) | (Y > y1 - body))[None, :]
        if not self.fronts:
            return (~grid).any()
        at = lambda p: (min(nx - 1, max(0, int((p[0] - x0) / cell))), min(ny - 1, max(0, int((p[1] - y0) / cell))))
        start = at(self.fronts[0])
        if grid[start]:
            return False
        seen, todo = {start}, deque([start])
        while todo:
            i, j = todo.popleft()
            for u, v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= u < nx and 0 <= v < ny and not grid[u, v] and (u, v) not in seen:
                    seen.add((u, v))
                    todo.append((u, v))
        return all(at(p) in seen for p in self.fronts) and len(seen) >= 0.8 * (~grid).sum()

    def tall_ok(self, wall, a, b, h):
        return not any(w == wall and a < q and b > p and h > sill + 0.1 for w, p, q, sill, top in self.windows)

    def put(self, name, x, y, yaw, size=None, w=None, d=None):
        self.k.put(name, x, y, self.z, yaw, 1, "loot" if name.startswith(LOOT) else None)
        if name.startswith(LOOT):
            self.k.mark("Container", x, y, self.z, yaw, prop=name)

    def against(self, name, walls="NESW", front=2.4, at=None, near=None, gap=0.06, force=False):
        """Puts a piece with its back to a wall; at: where along it (0 to 1), or else where there is room. Gives its place, or nothing."""
        w, d, h, middle = PIECES[name]
        x0, y0, x1, y1 = self.box
        order = list(walls) if at is not None or force else list(self.rng.permutation(list(walls)))
        for wall in order:
            lo, hi = (x0, x1) if wall in "NS" else (y0, y1)
            if hi - lo < w:
                continue
            spots = np.arange(lo + w / 2 + 0.05, hi - w / 2, 0.45)
            if at is not None:
                spots = sorted(spots, key=lambda s: abs(s - (lo + (hi - lo) * at)))
            elif near is not None:
                spots = sorted(spots, key=lambda s: abs(s - near))
            elif self.rng.random() < 0.7:  # A corner first
                spots = spots if self.rng.random() < 0.5 else spots[::-1]
            else:
                spots = self.rng.permutation(spots)
            for s in spots:
                b, (px, py) = self.spot(wall, s, w, d, gap)
                if not self.tall_ok(wall, s - w / 2, s + w / 2, h):
                    continue
                f = {"N": (b[0] + 0.3, b[1] - front, b[2] - 0.3, b[1]), "S": (b[0] + 0.3, b[3], b[2] - 0.3, b[3] + front), "E": (b[0] - front, b[1] + 0.3, b[0], b[3] - 0.3), "W": (b[2], b[1] + 0.3, b[2] + front, b[3] - 0.3)}[wall] if front else None
                if f and (f[0] < x0 or f[1] < y0 or f[2] > x1 or f[3] > y1):
                    continue
                if self.fits(b, f):
                    yaw = self.YAW[wall]
                    if middle:
                        px, py = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
                    self.put(name, px, py, yaw)
                    self.solid.append(b)
                    return wall, s, b
        return None

    def middle(self, name, x=None, y=None, yaw=0, by=0.6, tries=30, keep=True):
        """Puts a piece away from the walls: at a point, or where there is room."""
        w, d, h, centred = PIECES[name]
        x0, y0, x1, y1 = self.box
        c, s = abs(math.cos(math.radians(yaw))), abs(math.sin(math.radians(yaw)))
        ew, ed = w * c + d * s, w * s + d * c
        for i in range(tries if x is None else 1):
            px, py = (x, y) if x is not None else (self.rng.uniform(x0 + ew / 2, x1 - ew / 2) if x1 - x0 > ew else 0, self.rng.uniform(y0 + ed / 2, y1 - ed / 2) if y1 - y0 > ed else 0)
            b = (px - ew / 2, py - ed / 2, px + ew / 2, py + ed / 2)
            if self.fits(b, None, by if x is None else 0.02):
                q = (px, py)
                if not centred:
                    a = math.radians(yaw)
                    q = (px - math.sin(a) * d / 2, py + math.cos(a) * d / 2)
                self.put(name, *q, yaw)
                if keep:
                    self.solid.append(b)
                return px, py, b
        return None

    def low(self, name, x=None, y=None, yaw=None, tries=20):
        """Something that lies there and does not stop anybody."""
        x0, y0, x1, y1 = self.box
        w, d = PIECES.get(name, (2.4, 2.0, 1, 1))[:2]
        r = math.hypot(w, d) / 2 * 0.8
        for _ in range(tries):
            if x1 - x0 < 2 * r or y1 - y0 < 2 * r:
                return None
            px, py = self.rng.uniform(x0 + r, x1 - r), self.rng.uniform(y0 + r, y1 - r)
            if x is not None:
                px, py = x, y
            if not any(self.hit((px - r, py - r, px + r, py + r), q) for q in self.solid):
                self.k.put(name, px, py, self.z + 0.06, self.rng.uniform(0, 360) if yaw is None else yaw)
                return px, py
        return None

    def rug(self, i=0, x=None, y=None, yaw=None):
        x0, y0, x1, y1 = self.box
        if x1 - x0 < 10 or y1 - y0 < 7.4:
            if y1 - y0 < 10.4 or x1 - x0 < 7.4:
                return
            yaw = 90
        self.k.put(f"Rug{i % 3}", (x0 + x1) / 2 if x is None else x, (y0 + y1) / 2 if y is None else y, self.z + 0.06, self.rng.uniform(-6, 6) if yaw is None else yaw)

    def hang(self, name, z=5.6, walls="NESW", at=None, clear=0.5):
        """Something on a wall, away from doors, windows and what is tall."""
        w = WALL[name][0]
        x0, y0, x1, y1 = self.box
        for wall in self.rng.permutation(list(walls)):
            lo, hi = (x0, x1) if wall in "NS" else (y0, y1)
            spots = list(self.rng.permutation(np.arange(lo + w / 2 + 0.3, hi - w / 2 - 0.3, 0.7))) if at is None else [at]
            for s in spots:
                a, b = s - w / 2 - clear, s + w / 2 + clear
                if any(q == wall and a < c + dw / 2 + 0.6 and b > c - dw / 2 - 0.6 for q, c, dw in self.doors) or any(q == wall and a < v + 1.5 and b > u - 1.5 for q, u, v, *_ in self.windows):
                    continue
                box, (px, py) = self.spot(wall, s, w, 1.6 if name == "WallMedkit" else 0.8, 0)
                if any(self.hit(box, q) for q in self.tall) or name == "WallMedkit" and any(self.hit(box, q) for q in self.free) or any(q == wall and a < v and b > u for q, u, v in self.hung):
                    continue
                if name == "WallMedkit":  # Its origin is in its middle, at its foot.
                    u = {"N": (0, -1), "S": (0, 1), "E": (-1, 0), "W": (1, 0)}[wall]
                    px, py, z = px + u[0] * 0.75, py + u[1] * 0.75, 3.6
                    self.solid.append(box)
                self.k.put(name, px, py, self.z + z, self.YAW[wall], 1, "loot" if name == "WallMedkit" else None)
                if name == "WallMedkit":
                    self.k.mark("Container", px, py, self.z + z, self.YAW[wall], prop=name)
                self.hung.append((wall, a, b))
                return True
        return None

    @property
    def tall(self):
        return self.solid


def space(h, name, seed=None, holes=()):
    """The room of a house, by its name, with its doors and windows."""
    r = next(q for q in h.rooms if q["name"] == name)
    x0, y0, x1, y1 = r["box"]
    n = r["n"]
    doors, windows = [], []
    for wall, axis, line, lo, hi in (("S", "x", y0, x0, x1), ("N", "x", y1, x0, x1), ("W", "y", x0, y0, y1), ("E", "y", x1, y0, y1)):
        for q in h.doors:
            if (q["n"], q["axis"], q["line"]) == (n, axis, line) and lo < q["at"] < hi:
                doors.append((wall, q["at"], q["w"]))
        for q in h.windows:
            if (q["n"], q["axis"], q["line"]) == (n, axis, line) and lo < q["at"] < hi:
                windows.append((wall, q["at"] - q["w"] / 2 - 0.6, q["at"] + q["w"] / 2 + 0.6, q["sill"], q["sill"] + q["h"]))
        for m, ax, l, p, q, s, t in h.gaps:
            if (m, ax, l) == (n, axis, line) and lo < (p + q) / 2 < hi and s < 0.5:
                doors.append((wall, (p + q) / 2, q - p))
    down = [h2 for m, *h2 in h.floor_holes if m in (n, n + 1)]  # The stairs too, on the floor under it
    s = Space(h.k, (x0, y0, x1, y1), h.level(n), h.high, doors, windows, seed or h.seed * 31 + int(x0 * 3 + y0 * 7) + n, [*holes, *down])
    for (axis, line, a, b, z0, z1, low) in h.wounds:  # What the wall left on the floor.
        if z0 < h.level(n) + 6 and z1 > h.level(n):
            wall = {("x", y0): "S", ("x", y1): "N", ("y", x0): "W", ("y", x1): "E"}.get((axis, line))
            if wall:
                s.windows.append((wall, a - 1, b + 1, 0, 99))
    s.wear = h.broken
    s.house = h
    s.name = name
    return s
