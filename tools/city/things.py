"""The furniture and the things of the street that the other places did not have. Unless it says otherwise, what goes against a wall has its back at
y = 0 and looks to -y, with its middle at x = 0; the rest has its middle at 0, 0. No ropes, no coils, no real brands, no gambling."""

import math

import numpy as np

import base  # noqa: F401
import kit
import mats

GOODS = ("goods_red", "goods_blue", "goods_green", "goods_yellow", "goods_white", "goods_brown")


def props(store):
    if "Bed2" in store.props:
        return

    def new(name):
        p = kit.prop(store, name)
        return p, p.ghost()

    def boxes(g, mat, *rows):
        for r in rows:
            g.box(mat, *r)

    def stock(g, rng, x0, x1, y0, y1, z, high, full=0.55, w=(0.5, 1.1)):
        """What is left on a shelf."""
        x = x0
        while x < x1 - 0.5:
            s = min(rng.uniform(*w), x1 - x)
            if rng.random() < full:
                h = high * rng.uniform(0.45, 0.9)
                g.box(GOODS[rng.integers(6)], x + 0.03, y0 + rng.uniform(0, 0.3), z, x + s - 0.04, y1 - 0.05, z + h)
            x += s

    rng = np.random.default_rng(4)

    # ---------------------------------------------------------------- Homes
    p, g = new("Bed2")  # A double bed: its head at y = 0, 6 wide.
    g.box("boards_dark", -3.1, -0.35, 0, 3.1, 0, 4.2, 0.08)
    g.box("boards_dark", -3, -7.6, 0.6, 3, -0.3, 1.2)
    boxes(g, "boards_dark", (-2.9, -7.4, 0, -2.5, -7, 0.6), (2.5, -7.4, 0, 2.9, -7, 0.6))
    g.box("linen", -2.9, -7.5, 1.2, 2.9, -0.4, 2.0, 0.18)
    g.box("fabric_teal", -3.05, -7.65, 1.5, 3.05, -3.0, 2.2, 0.15)
    for x in (-1.45, 1.45):
        g.box("fabric_cream", x - 1.15, -2.0, 2.0, x + 1.15, -0.6, 2.55, 0.2)
    p.collide(-3.1, -7.6, 0, 3.1, 0, 2.2)
    p, g = new("Bed1")  # A single one, 3.6 wide.
    g.box("boards", -1.8, -0.3, 0, 1.8, 0, 3.4, 0.08)
    g.box("boards", -1.7, -7.2, 0.6, 1.7, -0.3, 1.1)
    g.box("linen", -1.65, -7.1, 1.1, 1.65, -0.35, 1.9, 0.16)
    g.box("fabric_mustard", -1.8, -7.2, 1.4, 1.8, -3.2, 2.05, 0.14)
    g.box("fabric_cream", -1.1, -1.9, 1.9, 1.1, -0.5, 2.4, 0.2)
    p.collide(-1.8, -7.2, 0, 1.8, 0, 2)
    p, g = new("Wardrobe")
    g.box("boards_dark", -2.6, -2.1, 0, 2.6, 0, 8.2, 0.06)
    for s in (-1, 1):
        g.box("boards", s * 0.08, -2.2, 0.5, s * 2.45, -2.08, 7.8)
        g.box("brass", s * 0.3, -2.32, 3.6, s * 0.4, -2.2, 4.6)
    p.collide(-2.6, -2.1, 0, 2.6, 0, 8.2)
    p, g = new("Dresser")
    g.box("boards", -2.4, -1.7, 0.3, 2.4, 0, 3.4, 0.05)
    for z in (0.6, 1.5, 2.4):
        for s in (-1, 1):
            g.box("boards_dark", s * 0.1, -1.8, z, s * 2.25, -1.68, z + 0.78)
            g.box("brass", s * 1.05, -1.88, z + 0.34, s * 1.3, -1.8, z + 0.46)
    p.collide(-2.4, -1.7, 0, 2.4, 0, 3.4)
    p, g = new("KitchenRun")  # A counter with cupboards over it and a sink: 9 wide.
    g.box("cabinet_white", -4.5, -2.2, 0.35, 4.5, 0, 3.1)
    g.box("steel_dark", -4.5, -2.0, 0, 4.5, 0, 0.35)
    g.box("counter", -4.55, -2.35, 3.1, 4.55, 0, 3.35)
    g.box("steel_light", 0.6, -1.9, 3.36, 3.0, -0.5, 3.4)
    g.box("steel_dark", 0.8, -1.75, 3.38, 2.8, -0.65, 3.42)
    g.pipe("steel_light", [(1.8, -0.4, 3.35), (1.8, -0.4, 4.4), (1.8, -1.1, 4.4), (1.8, -1.1, 4.1)], 0.08, 6)
    for i in range(6):
        x = -4.5 + 1.5 * i
        g.box("cabinet_teal", x + 0.06, -2.28, 0.5, x + 1.44, -2.18, 3.0)
        g.box("steel_light", x + 1.15, -2.36, 2.2, x + 1.25, -2.28, 2.8)
    g.box("cabinet_white", -4.5, -1.3, 5.4, 4.5, 0, 8.0)
    for i in range(6):
        x = -4.5 + 1.5 * i
        if i != 3:  # One door is gone
            g.box("cabinet_teal", x + 0.06, -1.38, 5.5, x + 1.44, -1.28, 7.9)
        else:
            g.box("steel_dark", x + 0.06, -1.32, 5.5, x + 1.44, -1.29, 7.9)
    for x, m in ((-3.8, "goods_red"), (-3.2, "goods_white"), (-2.0, "steel_dark")):
        g.drum(m, x, -0.8, 3.35, 0.3, 0.7, 10)
    p.collide(-4.5, -2.3, 0, 4.5, 0, 3.4)
    p.collide(-4.5, -1.3, 5.4, 4.5, 0, 8)
    p, g = new("Stove")  # 3 wide, with its hood.
    g.box("enamel", -1.5, -2.2, 0, 1.5, 0, 3.2, 0.05)
    g.box("steel_dark", -1.2, -2.26, 0.8, 1.2, -2.18, 2.3)
    g.rod("steel_light", (-1.2, -2.4, 2.5), (1.2, -2.4, 2.5), 0.06, sides=6)
    g.box("steel_dark", -1.4, -2.1, 3.2, 1.4, -0.2, 3.28)
    for x in (-0.7, 0.7):
        for y in (-1.6, -0.7):
            g.drum("iron", x, y, 3.28, 0.42, 0.08, 10)
        g.drum("steel_dark", x, -2.3, 2.7, 0.14, 0.3, 8)
    g.box("enamel", -1.5, -0.2, 3.2, 1.5, 0, 4.0)
    g.hexa("steel_grey", [(-1.5, -2, 6.2), (1.5, -2, 6.2), (1.5, 0, 6.2), (-1.5, 0, 6.2)], [(-0.7, -1, 7.4), (0.7, -1, 7.4), (0.7, 0, 7.4), (-0.7, 0, 7.4)])
    p.collide(-1.5, -2.2, 0, 1.5, 0, 3.3)
    p, g = new("HomeFridge")
    g.box("enamel", -1.6, -2.2, 0.1, 1.6, 0, 6.8, 0.12)
    g.box("steel_dark", -1.6, -2.24, 4.5, 1.6, -2.18, 4.6)
    for a, b in ((2.6, 4.2), (4.9, 6.0)):
        g.box("steel_light", 1.1, -2.42, a, 1.25, -2.3, b)
    g.box("goods_yellow", -0.9, -2.23, 5.2, -0.3, -2.2, 5.9)
    p.collide(-1.6, -2.2, 0, 1.6, 0, 6.8)
    p, g = new("DiningTable")  # With its four chairs, one of them on the floor: 8 x 8.
    g.box("boards", -2.6, -1.7, 2.75, 2.6, 1.7, 3.0, 0.06)
    for x in (-2.3, 2.3):
        for y in (-1.4, 1.4):
            g.box("boards_dark", x - 0.15, y - 0.15, 0, x + 0.15, y + 0.15, 2.75)
    for x, y, a in ((-1.2, -2.6, 180), (1.3, 2.7, 10), (-1.4, 2.6, -8)):
        c = g.to(x, y, 0, a)
        c.box("boards_dark", -0.8, -0.8, 1.6, 0.8, 0.8, 1.8)
        c.box("boards_dark", -0.8, 0.65, 1.8, 0.8, 0.8, 4.2)
        for u in (-0.65, 0.65):
            for v in (-0.65, 0.65):
                c.box("boards_dark", u - 0.1, v - 0.1, 0, u + 0.1, v + 0.1, 1.6)
    g.drum("ceramic", 0.6, 0.3, 3.0, 0.5, 0.06, 12)
    p.collide(-2.6, -1.7, 0, 2.6, 1.7, 3)
    p, g = new("Couch")  # Light, for those that are not of the game: 7.4 wide. Looks to -y.
    g.box("fabric_brown", -3.7, -3, 0.4, 3.7, 0, 1.6, 0.15)
    g.box("fabric_brown", -3.7, -0.9, 1.4, 3.7, 0, 3.8, 0.25)
    for s in (-1, 1):
        g.box("fabric_brown", s * 3.0, -3, 1.2, s * 3.7, -0.3, 2.6, 0.2)
        g.box("fabric_mustard", s * 0.06, -2.9, 1.6, s * 2.95, -0.9, 2.1, 0.18)
    p.collide(-3.7, -3, 0, 3.7, 0, 2.2)
    p.collide(-3.7, -0.9, 0, 3.7, 0, 3.8)
    p, g = new("TvStand")
    g.box("boards_dark", -2.8, -1.6, 0.2, 2.8, 0, 1.9, 0.05)
    g.box("steel_dark", -2.1, -1.0, 2.0, 2.1, -0.75, 4.6, 0.06)
    g.box("crt", -1.95, -1.03, 2.15, 1.95, -0.98, 4.45)
    g.box("steel_dark", -0.8, -1.2, 1.9, 0.8, -0.5, 2.0)
    p.collide(-2.8, -1.6, 0, 2.8, 0, 2)
    p, g = new("CoffeeTable")
    g.box("boards", -2, -1.1, 1.35, 2, 1.1, 1.55, 0.05)
    for x in (-1.7, 1.7):
        g.box("boards_dark", x - 0.12, -0.9, 0, x + 0.12, 0.9, 1.35)
    g.box("goods_white", -1.2, -0.6, 1.55, -0.3, 0.1, 1.62)
    p.collide(-2, -1.1, 0, 2, 1.1, 1.55)
    for i, m in enumerate(("carpet_wine", "carpet_sand", "fabric_teal")):
        p, g = new(f"Rug{i}")
        g.box(m, -4, -2.8, 0, 4, 2.8, 0.05)
        g.box("fabric_cream", -3.7, -2.5, 0.05, 3.7, 2.5, 0.06)
        g.box(m, -3.4, -2.2, 0.06, 3.4, 2.2, 0.07)
    p, g = new("Bathtub")  # Along the wall: 7 wide.
    outer = [(-3.4, -3), (3.4, -3), (3.4, 0), (-3.4, 0)]
    for a, b, c, d in ((-3.4, -3, 3.4, -2.7), (-3.4, -0.3, 3.4, 0), (-3.4, -2.7, -3.0, -0.3), (3.0, -2.7, 3.4, -0.3)):
        g.box("enamel", a, b, 0, c, d, 2.2)
    g.box("enamel", -3.0, -2.7, 0, 3.0, -0.3, 0.6)
    g.pipe("steel_light", [(-3.1, -1.5, 2.2), (-3.1, -1.5, 3.0), (-2.6, -1.5, 3.0)], 0.1, 6)
    p.collide(-3.4, -3, 0, 3.4, 0, 2.2)
    p, g = new("Toilet")
    g.box("ceramic", -0.9, -0.8, 1.6, 0.9, 0, 3.5, 0.12)
    g.drum("ceramic", 0, -1.7, 0, 0.65, 1.3, 12, 0.95)
    g.drum("ceramic", 0, -1.7, 1.3, 1.0, 0.25, 14)
    g.box("ceramic", -0.6, -1.0, 0, 0.6, 0, 1.6)
    p.collide(-0.95, -2.7, 0, 0.95, 0, 1.6)
    p, g = new("BathSink")
    g.box("cabinet_white", -1.5, -1.7, 0, 1.5, 0, 2.7)
    g.box("ceramic", -1.6, -1.85, 2.7, 1.6, 0, 3.0, 0.06)
    g.pipe("steel_light", [(0, -0.3, 3.0), (0, -0.3, 3.7), (0, -0.9, 3.7)], 0.08, 6)
    g.box("steel_light", -1.3, -0.1, 4.2, 1.3, 0, 6.9)
    g.box("glass_blue", -1.2, -0.13, 4.3, 1.2, -0.1, 6.8)
    p.collide(-1.6, -1.85, 0, 1.6, 0, 3)
    for name, top in (("Washer", False), ("WasherStack", True)):  # Of the laundry: 2.8 wide
        p, g = new(name)
        for z in (0, 3.4)[: 2 if top else 1]:
            g.box("enamel", -1.35, -2.4, z + 0.05, 1.35, 0, z + 3.35, 0.08)
            g.rod("steel_light", (0, -2.4, z + 1.6), (0, -2.55, z + 1.6), 0.95, sides=16)
            g.rod("glass_dark" if z else "steel_dark", (0, -2.55, z + 1.6), (0, -2.6, z + 1.6), 0.72, sides=16)
            g.box("steel_dark", -1.2, -2.46, z + 2.8, 1.2, -2.38, z + 3.2)
            g.drum("steel_light", 0.8, -2.5, z + 2.9, 0.12, 0.2, 8)
        p.collide(-1.35, -2.4, 0, 1.35, 0, 6.8 if top else 3.4)
    p, g = new("LaundryTable")
    g.box("counter", -3.5, -1.5, 2.8, 3.5, 1.5, 3.05, 0.05)
    for x in (-3.2, 3.2):
        g.box("steel_light", x - 0.15, -1.2, 0, x + 0.15, 1.2, 2.8)
    for x, m, a in ((-2, "linen", 5), (0.3, "towel", -12), (2, "fabric_mustard", 20)):
        g.to(x, 0, 3.05, a).box(m, -0.7, -0.6, 0, 0.7, 0.6, 0.5, 0.12)
    p.collide(-3.5, -1.5, 0, 3.5, 1.5, 3.05)
    p, g = new("Mailboxes")  # Of the hall of a block: 6 wide.
    g.box("brass", -3, -0.5, 3, 3, 0, 7)
    for i in range(6):
        for j in range(4):
            if (i, j) in ((1, 2), (4, 0)):
                g.box("void", -2.95 + i, -0.53, 3.05 + j, -2.05 + i, -0.48, 3.95 + j)
            else:
                g.box("steel_sand", -2.95 + i, -0.56, 3.05 + j, -2.05 + i, -0.48, 3.95 + j)
    p, g = new("ElevatorDoors")  # Shut: 7 wide, 9.4 high.
    g.box("steel_light", -3.6, -0.35, 0, -3.0, 0, 9.4)
    g.box("steel_light", 3.0, -0.35, 0, 3.6, 0, 9.4)
    g.box("steel_light", -3.6, -0.35, 8.6, 3.6, 0, 9.4)
    g.box("steel_vault", -3.0, -0.2, 0, -0.04, 0, 8.6)
    g.box("steel_vault", 0.04, -0.2, 0, 3.0, 0, 8.6)
    g.box("steel_dark", 3.9, -0.15, 3.6, 4.4, 0, 5)
    g.box("steel_dark", -1, -0.4, 8.75, 1, -0.34, 9.2)
    p, g = new("AcUnit")  # Out of a window, below it: y = 0 is the wall.
    g.box("steel_white", -1.3, -1.6, 0, 1.3, 0, 1.6, 0.06)
    g.box("vent", -1.1, -1.66, 0.2, 1.1, -1.6, 1.4)
    p, g = new("RoofUnit")  # 8 x 6
    g.box("steel_grey", -4, -3, 0.5, 4, 3, 4.4, 0.08)
    for x in (-2, 2):
        g.drum("steel_dark", x, 0, 4.4, 1.5, 0.5, 16)
        g.drum("vent", x, 0, 4.9, 1.3, 0.05, 16)
    g.box("vent", -3.6, -3.06, 1, 3.6, -2.98, 4)
    for x in (-3.5, 3.5):
        g.box("steel_dark", x - 0.3, -2.8, 0, x + 0.3, 2.8, 0.5)
    p.collide(-4, -3, 0, 4, 3, 4.9)
    p, g = new("WaterTank")  # Of wood, on its legs, over a roof.
    for x in (-3, 3):
        for y in (-3, 3):
            g.beam("steel_dark", (x * 1.1, y * 1.1, 0), (x, y, 8), 0.5)
        g.beam("steel_dark", (x * 1.1, -3.3, 0.5), (x, 3, 8), 0.25)
        g.beam("steel_dark", (-3.3, x * 1.1, 0.5), (3, x, 8), 0.25)
    g.box("wood_old", -4.6, -4.6, 8, 4.6, 4.6, 8.6)
    g.drum("wood_grey" if "wood_grey" in base.mats.TABLE else "wood_old", 0, 0, 8.6, 4.4, 9, 20)
    for z in (9.4, 11.6, 13.8, 16):
        g.drum("rust", 0, 0, z, 4.48, 0.25, 20)
    g.lathe("rust", 0, 0, [(5.0, 17.5), (0, 21)], 20)
    p.collide(-4, -4, 0, 4, 4, 18)

    # ---------------------------------------------------------------- Shops
    for i in range(3):  # Shelves of two sides: 12 long, 3.4 deep.
        p, g = new(f"Gondola{i}")
        g.box("steel_white", -6, -0.12, 0, 6, 0.12, 6.2)
        g.box("steel_grey", -6, -1.7, 0, 6, 1.7, 0.5)
        for s in (-1, 1):
            for j, z in enumerate((0.5, 2.2, 3.8, 5.2)):
                e = 1.7 if j == 0 else 1.45
                if j and not (i == 2 and j == 2 and s > 0):
                    g.box("steel_white", -6, s * 0.12, z - 0.12, 6, s * e, z)
                else:
                    if j:  # This one gave way
                        g.hexa("steel_white", [(-6, 0.12, z - 0.12), (6, 0.12, z - 1.5), (6, e, z - 1.6), (-6, e, z - 0.3)], [(-6, 0.12, z), (6, 0.12, z - 1.38), (6, e, z - 1.48), (-6, e, z - 0.18)])
                        continue
                a, b = sorted((s * 0.2, s * e))
                stock(g, rng, -5.9, 5.9, a, b, z, 1.3, (0.42, 0.3, 0.2)[i])
        for x in (-6, 0, 6):
            g.box("steel_grey", x - 0.1, -0.2, 0, x + 0.1, 0.2, 6.3)
        p.collide(-6, -1.6, 0, 6, 1.6, 5.6)
    p, g = new("WallShelf")  # Of a shop, on a wall: 8 wide.
    g.box("steel_white", -4, -0.1, 0, 4, 0, 7.4)
    for z in (0.5, 2.2, 3.9, 5.6):
        g.box("steel_white", -4, -1.6, z - 0.12, 4, -0.1, z)
        stock(g, rng, -3.9, 3.9, -1.5, -0.15, z, 1.35, 0.4)
    p.collide(-4, -1.6, 0, 4, 0, 6.6)
    p, g = new("Cooler")  # With glass doors: 8 wide, 8 high.
    g.box("steel_dark", -4, -2.6, 0, 4, 0, 0.6)
    g.box("steel_white", -4, -0.2, 0.6, 4, 0, 7.4)
    g.box("sign_teal", -4, -2.6, 7.4, 4, 0, 8.4)
    for x in (-4, 4 - 0.2):
        g.box("steel_white", x, -2.6, 0.6, x + 0.2, 0, 7.4)
    for z in (1.6, 3.1, 4.6, 6.1):
        g.box("steel_light", -3.8, -2.2, z - 0.06, 3.8, -0.2, z)
        stock(g, rng, -3.7, 3.7, -2.0, -0.4, z, 1.2, 0.3, (0.4, 0.6))
    for i in range(3):
        x = -4 + 0.2 + i * 2.533
        for a, b, c, d in ((x, 0.6, x + 0.18, 7.4), (x + 2.35, 0.6, x + 2.53, 7.4), (x, 0.6, x + 2.53, 0.8), (x, 7.2, x + 2.53, 7.4)):
            g.box("steel_dark", a, -2.62, b, c, -2.45, d)
        if i != 1:
            g.box("glass", x + 0.18, -2.56, 0.8, x + 2.35, -2.5, 7.2)
    p.collide(-4, -2.6, 0, 4, 0, 8.4)
    p, g = new("ChestFreezer")  # 8 x 3.4, seen from above.
    for a, b, c, d in ((-4, -1.7, 4, -1.4), (-4, 1.4, 4, 1.7), (-4, -1.4, -3.7, 1.4), (3.7, -1.4, 4, 1.4)):
        g.box("enamel", a, b, 0, c, d, 3)
    g.box("steel_light", -3.7, -1.4, 0, 3.7, 1.4, 1.0)
    stock(g, rng, -3.6, 3.6, -1.3, 0, 1.0, 1.0, 0.35)
    stock(g, rng, -3.6, 3.6, 0, 1.3, 1.0, 1.0, 0.3)
    g.box("glass", -3.7, -1.4, 2.9, 0.2, 1.4, 2.96)
    p.collide(-4, -1.7, 0, 4, 1.7, 3)
    p, g = new("Checkout")  # Its belt goes along y; who pays walks at -x: 4 x 9.
    g.box("steel_grey", -1.0, -4.5, 0, 1.0, 4.5, 2.9, 0.06)
    g.box("rubber", -0.85, -4.4, 2.9, 0.85, 1.2, 2.96)
    g.box("steel_light", -0.85, 1.4, 2.9, 0.85, 4.4, 2.95)
    g.box("plastic_dark", 0.2, 0.8, 2.95, 1.6, 2.0, 3.9, 0.08)
    g.box("crt", 0.35, 0.72, 4.0, 1.45, 0.82, 4.8)
    g.box("steel_dark", 0.8, 1.2, 3.9, 1.0, 1.4, 4.4)
    g.rod("steel_light", (-0.8, 4.2, 2.9), (-0.8, 4.2, 9), 0.1, sides=6)
    g.box("sign_red", -1.4, 4.1, 8.0, -0.2, 4.3, 9.4)
    p.collide(-1.0, -4.5, 0, 1.6, 4.5, 3)
    p, g = new("CashCounter")  # Of a small shop: 9 wide, who sells is at +y.
    g.box("boards_dark", -4.5, -1.2, 0, 4.5, 1.2, 3.2)
    g.box("counter", -4.7, -1.4, 3.2, 4.7, 1.4, 3.45)
    g.box("plastic_dark", 1.5, -0.6, 3.45, 3.1, 0.8, 4.4, 0.08)
    g.box("crt", 1.7, -0.68, 4.4, 2.9, -0.58, 5.2)
    g.box("steel_light", 1.4, 0.8, 3.45, 3.2, 1.8, 3.7)  # The drawer, open
    stock(g, rng, -4.3, 0.8, -1.1, -0.2, 3.45, 1.0, 0.5)
    p.collide(-4.7, -1.4, 0, 4.7, 1.4, 3.45)
    p, g = new("Cart")  # Of a supermarket: 2.4 x 4
    for z in (1.6, 3.4):
        for a, b in (((-1.1, -1.8), (1.1, -1.8)), ((1.1, -1.8), (1.2, 1.8)), ((1.2, 1.8), (-1.2, 1.8)), ((-1.2, 1.8), (-1.1, -1.8))):
            g.beam("steel_light", (*a, z), (*b, z), 0.12)
    for i in range(7):
        t = -1.1 + i * 0.366
        g.beam("steel_light", (t, -1.8, 1.6), (t, -1.8, 3.4), 0.05)
        g.beam("steel_light", (t, 1.8, 1.6), (t, 1.8, 3.4), 0.05)
        g.beam("steel_light", (t, -1.8, 1.6), (t, 1.8, 1.6), 0.05)
    for i in range(1, 9):
        for s in (-1, 1):
            g.beam("steel_light", (s * 1.12, -1.8 + i * 0.4, 1.6), (s * 1.12, -1.8 + i * 0.4, 3.4), 0.05)
    for s in (-1, 1):
        g.beam("steel_dark", (s * 1.1, -1.6, 0.4), (s * 1.1, 1.7, 0.4), 0.14)
        g.beam("steel_dark", (s * 1.1, 1.7, 0.4), (s * 1.1, 2.1, 3.9), 0.14)
        for y in (-1.5, 1.5):
            g.rod("rubber", (s * 1.1 - 0.1, y, 0.25), (s * 1.1 + 0.1, y, 0.25), 0.25, sides=8)
    g.rod("goods_red", (-1.15, 2.1, 3.9), (1.15, 2.1, 3.9), 0.12, sides=6)
    p.collide(-1.2, -1.8, 0, 1.2, 1.9, 3.4)
    p, g = new("ProduceStand")  # 8 x 5, with two slopes
    g.box("boards_dark", -4, -2.5, 0, 4, 2.5, 1.8)
    for s in (-1, 1):
        g.hexa("boards", [(-4, s * 0.1, 3.4), (4, s * 0.1, 3.4), (4, s * 2.5, 1.8), (-4, s * 2.5, 1.8)] if s < 0 else [(4, 0.1, 3.4), (-4, 0.1, 3.4), (-4, 2.5, 1.8), (4, 2.5, 1.8)],
               [(-4, s * 0.1, 3.6), (4, s * 0.1, 3.6), (4, s * 2.5, 2.0), (-4, s * 2.5, 2.0)] if s < 0 else [(4, 0.1, 3.6), (-4, 0.1, 3.6), (-4, 2.5, 2.0), (4, 2.5, 2.0)])
        for i in range(4):
            x = -3 + 2 * i
            g.box("wood_old", x - 0.9, s * 0.4, 3.0, x + 0.9, s * 0.5, 3.6)
            for _ in range(3):
                u, v = rng.uniform(-0.7, 0.7), rng.uniform(0.6, 2.2)
                g.ball(("goods_brown", "weed", "goods_red")[rng.integers(3)], x + u, s * v, 3.55 - v * 0.66 + 0.25, 0.3, 6, 4)
    p.collide(-4, -2.5, 0, 4, 2.5, 2.6)

    # ---------------------------------------------------------------- Bank
    p, g = new("TellerDesk")  # 7 wide, with its glass; who works is at +y.
    g.box("marble_green", -3.5, -1.2, 0, 3.5, 1.0, 3.6)
    g.box("marble_black", -3.6, -1.4, 3.6, 3.6, 1.2, 3.9)
    g.box("brass", -3.5, -0.4, 3.9, -3.3, -0.2, 8)
    g.box("brass", 3.3, -0.4, 3.9, 3.5, -0.2, 8)
    g.box("brass", -3.5, -0.4, 7.8, 3.5, -0.2, 8)
    g.box("glass", -3.3, -0.33, 4.6, 3.3, -0.27, 7.8)
    g.box("steel_dark", -2.6, 0.2, 3.9, -1.2, 0.9, 4.2)
    g.box("crt", 0.8, 0.3, 3.9, 2.4, 0.4, 5.3)
    p.collide(-3.6, -1.4, 0, 3.6, 1.2, 8)
    p, g = new("Atm")
    g.box("steel_slate", -1.6, -1.8, 0, 1.6, 0, 7.6, 0.08)
    g.box("sign_blue", -1.6, -1.86, 6.4, 1.6, -1.78, 7.4)
    g.box("crt", -1.0, -1.86, 4.6, 1.0, -1.8, 6.0)
    g.box("steel_light", -1.2, -2.1, 3.6, 1.2, -1.8, 3.9)
    g.box("void", -0.9, -1.85, 2.4, 0.9, -1.79, 2.7)
    p.collide(-1.6, -1.9, 0, 1.6, 0, 7.6)
    p, g = new("Stanchions")  # A row of posts with belts: 9 long.
    for x in (-4.5, -1.5, 1.5, 4.5):
        g.drum("brass", x, 0, 0, 0.6, 0.15, 12)
        g.rod("brass", (x, 0, 0.15), (x, 0, 3.3), 0.13, sides=8)
        g.ball("brass", x, 0, 3.4, 0.22, 8, 5)
    for x in (-4.5, -1.5, 1.5):
        g.box("velvet", x + 0.12, -0.04, 2.75, x + 2.88, 0.04, 3.05)
    p.collide(-4.6, -0.2, 0, 4.6, 0.2, 3)
    p, g = new("DepositBoxes")  # A wall of 10 x 8.8, some of its doors open.
    g.box("steel_vault", -5, -1.4, 0, 5, 0, 8.8)
    for i in range(10):
        for j in range(10):
            x, z = -4.95 + i, 0.3 + j * 0.84
            if rng.random() < 0.14:
                g.box("void", x + 0.06, -1.42, z + 0.05, x + 0.92, -1.38, z + 0.78)
                g.box("steel_light", x + 0.02, -2.2, z + 0.05, x + 0.08, -1.42, z + 0.78)
            else:
                g.box("steel_light", x + 0.05, -1.48, z + 0.04, x + 0.93, -1.4, z + 0.79)
                g.box("brass", x + 0.42, -1.54, z + 0.32, x + 0.56, -1.47, z + 0.5)
    p.collide(-5, -1.4, 0, 5, 0, 8.8)
    p, g = new("CashPallet")
    g.box("steel_light", -1.9, -1.4, 0, 1.9, 1.4, 0.4)
    for z in range(3):
        for x in range(4):
            for y in range(3):
                if rng.random() < 0.92 - z * 0.22:
                    a, b, c = -1.75 + x * 0.88, -1.25 + y * 0.84, 0.4 + z * 0.5
                    g.box("cash", a, b, c, a + 0.82, b + 0.76, c + 0.46)
                    g.box("cash_band", a + 0.3, b - 0.01, c, a + 0.5, b + 0.77, c + 0.47)
    p.collide(-1.9, -1.4, 0, 1.9, 1.4, 1.6)
    p, g = new("GoldTrolley")
    for z in (0.7, 2.6):
        g.box("steel_dark", -1.8, -1, z, 1.8, 1, z + 0.15)
    for x in (-1.7, 1.7):
        for y in (-0.9, 0.9):
            g.box("steel_dark", x - 0.08, y - 0.08, 0.3, x + 0.08, y + 0.08, 3.6)
            g.rod("rubber", (x, y - 0.1, 0.3), (x, y + 0.1, 0.3), 0.3, sides=8)
    for z in (0.85, 2.75):
        for i in range(5):
            for j in range(2):
                if rng.random() < 0.8:
                    a, b = -1.5 + i * 0.6, -0.8 + j * 0.85
                    g.hexa("gold", [(a, b, z), (a + 0.45, b, z), (a + 0.45, b + 0.75, z), (a, b + 0.75, z)], [(a + 0.06, b + 0.06, z + 0.3), (a + 0.39, b + 0.06, z + 0.3), (a + 0.39, b + 0.69, z + 0.3), (a + 0.06, b + 0.69, z + 0.3)])
    p.collide(-1.9, -1, 0, 1.9, 1, 3)
    p, g = new("VaultLeafRound")  # Its hinge is at the origin and it goes to +x: 11 across, 1.8 thick.
    c = (5.8, 0, 5.6)
    g.rod("steel_vault", (c[0], -0.9, c[2]), (c[0], 0.9, c[2]), 5.4, sides=40)
    g.rod("steel_light", (c[0], 0.9, c[2]), (c[0], 1.5, c[2]), 4.7, sides=40)
    g.rod("brass", (c[0], -1.0, c[2]), (c[0], -0.88, c[2]), 4.6, sides=40)
    g.rod("steel_vault", (c[0], -1.05, c[2]), (c[0], -0.95, c[2]), 4.2, sides=40)
    for i in range(12):
        a = 2 * math.pi * i / 12
        u, v = math.cos(a), math.sin(a)
        g.rod("steel_light", (c[0] + u * 4.4, 1.2, c[2] + v * 4.4), (c[0] + u * 5.2, 1.2, c[2] + v * 5.2), 0.32, sides=10)
        g.rod("brass", (c[0] + u * 3.6, -1.15, c[2] + v * 3.6), (c[0] + u * 3.6, -1.0, c[2] + v * 3.6), 0.2, sides=8)
    g.rod("steel_dark", (c[0], -1.9, c[2]), (c[0], -1.0, c[2]), 0.35, sides=12)
    for i in range(5):
        a = 2 * math.pi * i / 5
        g.rod("brass", (c[0], -1.8, c[2]), (c[0] + math.cos(a) * 1.7, -1.8, c[2] + math.sin(a) * 1.7), 0.13, sides=8)
        g.ball("brass", c[0] + math.cos(a) * 1.75, -1.8, c[2] + math.sin(a) * 1.75, 0.24, 8, 5)
    for z in (3, 8.2):
        g.box("steel_dark", -0.4, -0.7, z - 0.7, 1.4, 0.7, z + 0.7, 0.1)
    p.collide(0.4, -0.9, 0.6, 11.2, 1.2, 10.8)

    # ---------------------------------------------------------------- Police
    p, g = new("CellBunk")  # Along a wall: 7.4 wide.
    for z in (1.5, 5.0):
        g.box("steel_grey", -3.7, -2.8, z, 3.7, 0, z + 0.25)
        g.box("fabric_grey", -3.5, -2.7, z + 0.25, 3.5, -0.1, z + 0.75, 0.12)
    for x in (-3.6, 3.6):
        g.box("steel_grey", x - 0.1, -2.8, 0, x + 0.1, -2.6, 6.2)
    p.collide(-3.7, -2.8, 0, 3.7, 0, 2.2)
    p.collide(-3.7, -2.8, 5, 3.7, 0, 5.8)
    p, g = new("CellToilet")
    g.box("steel_light", -0.9, -1.2, 0, 0.9, 0, 3.4, 0.08)
    g.drum("steel_light", 0, -1.6, 0, 0.8, 1.5, 12)
    p.collide(-0.9, -2.3, 0, 0.9, 0, 3.4)
    p, g = new("InterrogationTable")
    g.box("steel_light", -2.6, -1.5, 2.8, 2.6, 1.5, 3.0)
    for x in (-2.3, 2.3):
        g.box("steel_dark", x - 0.15, -1.2, 0, x + 0.15, 1.2, 2.8)
    g.beam("steel_dark", (-0.5, 0, 3.15), (0.5, 0, 3.15), 0.1)
    g.box("beige", 1.2, -0.6, 3.0, 2.2, 0.2, 3.4, 0.05)
    g.box("paper", -1.8, -0.9, 3.0, -0.8, 0.2, 3.06)
    p.collide(-2.6, -1.5, 0, 2.6, 1.5, 3)
    p, g = new("EvidenceShelf")  # 9 wide
    for x in (-4.4, 0, 4.4):
        for y in (-2.2, -0.1):
            g.box("steel_grey", x - 0.1, y - 0.1, 0, x + 0.1, y + 0.1, 8.4)
    for z in (0.3, 2.4, 4.5, 6.6):
        g.box("steel_grey", -4.5, -2.3, z, 4.5, 0, z + 0.12)
        x = -4.3
        while x < 3.0:
            if rng.random() < 0.72:
                h = rng.uniform(0.9, 1.6)
                g.box("card", x, -2.0, z + 0.12, x + 1.3, -0.3, z + 0.12 + h, 0.03)
                g.box("paper", x + 0.3, -2.03, z + 0.4, x + 1.0, -1.99, z + 0.4 + h * 0.35)
            x += 1.5
    p.collide(-4.5, -2.3, 0, 4.5, 0, 8)
    p, g = new("CorkBoard")  # On a wall, its lower side at z = 0: 9 x 5.
    g.box("boards_dark", -4.6, -0.2, 0, 4.6, 0, 5.2)
    g.box("goods_brown", -4.4, -0.24, 0.2, 4.4, -0.18, 5.0)
    spots = [(rng.uniform(-3.8, 3.8), rng.uniform(0.8, 4.4)) for _ in range(11)]
    for i, (x, z) in enumerate(spots):
        w, h = rng.uniform(0.35, 0.6), rng.uniform(0.35, 0.6)
        g.box(("paper", "goods_white", "goods_yellow", "paper_old")[i % 4], x - w, -0.27, z - h, x + w, -0.24, z + h)
    for a, b in ((0, 1), (1, 4), (4, 7), (2, 7)):
        g.beam("goods_red", (spots[a][0], -0.3, spots[a][1]), (spots[b][0], -0.3, spots[b][1]), 0.05)
    # ---------------------------------------------------------------- Firemen
    p, g = new("TurnoutRack")  # Open lockers with coats, helmets and boots: 10 wide.
    g.box("engine_red", -5, -0.12, 0, 5, 0, 8)
    for i in range(6):
        x = -5 + 2 * i
        g.box("engine_red", x - 0.08, -2.2, 0, x + 0.08, 0, 8)
    g.box("engine_red", -5, -2.2, 7.2, 5, 0, 7.35)
    g.box("engine_red", -5, -2.2, 1.2, 5, 0, 1.35)
    for i in range(5):
        x = -4 + 2 * i
        if i != 3:
            g.box("bunker_gear", x - 0.7, -1.4, 3.0, x + 0.7, -0.5, 6.4, 0.2)
            for z in (3.4, 4.6):
                g.box("reflect", x - 0.72, -1.42, z, x + 0.72, -0.48, z + 0.22)
            g.box("bunker_gear", x - 0.6, -1.2, 1.5, x + 0.6, -0.5, 3.0, 0.12)
        for s in (-1, 1):
            g.box("rubber", x + s * 0.4 - 0.25, -1.8, 0, x + s * 0.4 + 0.25, -0.8, 1.0, 0.08)
        if i != 1:
            g.ball(("steel_yellow", "engine_red")[i % 2], x, -1.1, 7.35, 0.6, 12, 4, low=0)
            g.lathe(("steel_yellow", "engine_red")[i % 2], x, -1.1, [(0.58, 7.36), (0.85, 7.4), (0.6, 7.5)], 12)
    p.collide(-5, -2.2, 0, 5, 0, 8)
    p, g = new("HoseShelf")  # Hoses folded flat on racks: 8 wide.
    for x in (-3.9, 0, 3.9):
        g.box("steel_grey", x - 0.1, -2.4, 0, x + 0.1, 0, 7.6)
    for z in (0.5, 2.8, 5.1):
        g.box("steel_grey", -4, -2.4, z, 4, 0, z + 0.12)
        for x in (-3.0, -1.2, 0.9, 2.7):
            m = ("fabric_cream", "goods_yellow", "engine_red")[rng.integers(3)]
            for q in range(rng.integers(3, 7)):
                g.box(m, x - 0.6, -2.1, z + 0.13 + q * 0.24, x + 0.6, -0.3, z + 0.34 + q * 0.24, 0.06)
            g.rod("brass", (x, -2.35, z + 0.4), (x, -2.05, z + 0.4), 0.24, sides=10)
    p.collide(-4, -2.4, 0, 4, 0, 7.6)
    p, g = new("ToolBoard")  # Axes, bars and hooks of the firemen, on a wall: 10 x 6, lower side at z = 2.
    g.box("boards_dark", -5, -0.2, 2, 5, 0, 8)
    for x in (-4, -2.8, -1.6):
        g.rod("wood_light", (x, -0.4, 2.6), (x, -0.4, 6.6), 0.11, sides=6)
        g.prism("engine_red", [(x - 0.15, 6.2), (x + 0.9, 5.9), (x + 0.9, 7.2), (x - 0.15, 6.8)], "y", -0.5, -0.3)
        g.prism("steel_light", [(x + 0.9, 5.9), (x + 1.05, 5.8), (x + 1.05, 7.3), (x + 0.9, 7.2)], "y", -0.46, -0.34)
    for x in (0.4, 1.4):
        g.rod("steel_dark", (x, -0.4, 2.5), (x, -0.4, 7.2), 0.13, sides=8)
        g.beam("steel_dark", (x, -0.4, 7.2), (x + 0.5, -0.4, 7.6), 0.2)
    for x in (2.6, 3.6, 4.4):
        g.rod("steel_yellow", (x, -0.35, 2.3), (x, -0.35, 7.7), 0.09, sides=6)
        g.beam("steel_dark", (x, -0.35, 7.5), (x - 0.4, -0.35, 7.2), 0.12)
    p, g = new("FirePole")  # From the floor below, 28 high, with its ring.
    g.rod("brass", (0, 0, 0), (0, 0, 26), 0.22, sides=12)
    g.drum("rubber", 0, 0, 0, 1.8, 0.25, 20)
    # ---------------------------------------------------------------- Cinema and theatre
    for name, m in (("Seats", "velvet"), ("SeatsOld", "velvet_dark")):  # Six seats: 12.6 wide. They look to -y.
        p, g = new(name)
        for i in range(6):
            x = -5.25 + i * 2.1
            down = rng.random() < 0.3
            if down:
                g.box(m, x - 0.85, -1.9, 1.5, x + 0.85, -0.1, 2.0, 0.1)
            else:
                g.box(m, x - 0.85, -0.6, 1.5, x + 0.85, -0.05, 3.2, 0.1)
            g.box(m, x - 0.9, 0, 1.6, x + 0.9, 0.45, 4.6, 0.12)
        for i in range(7):
            x = -6.3 + i * 2.1
            g.box("steel_dark", x - 0.09, -1.5, 0, x + 0.09, 0.4, 2.6)
            g.box("boards_dark", x - 0.14, -1.6, 2.6, x + 0.14, 0.3, 2.8)
        p.collide(-6.3, -0.7, 0, 6.3, 0.45, 2.7)
    p, g = new("PopcornStand")
    g.box("goods_red", -2, -2, 0, 2, 0, 3.2, 0.08)
    for x in (-1.9, 1.8):
        for y in (-1.9, -0.2):
            g.box("brass", x, y, 3.2, x + 0.1, y + 0.1, 6.4)
    g.box("goods_yellow", -1.7, -1.7, 3.2, 1.7, -0.3, 3.9)
    for a in ((-1.9, -1.88, 3.2, 1.9, -1.84, 6.4), (-1.9, -0.16, 3.2, 1.9, -0.12, 6.4)):
        g.box("glass", *a)
    g.box("goods_red", -2.2, -2.2, 6.4, 2.2, 0.0, 7.0, 0.1)
    g.text("goods_white", "POPCORN", 0, -2.2, 6.5, 0.6)
    p.collide(-2, -2, 0, 2, 0, 7)
    p, g = new("Projector")
    g.box("steel_dark", -1, -1.6, 0, 1, 1.6, 2.6)
    g.box("steel_slate", -1.1, -1.9, 2.8, 1.1, 1.7, 5.0, 0.1)
    g.rod("steel_dark", (0, -1.9, 4.0), (0, -3.0, 4.0), 0.5, 0.65, 14)
    for y in (-0.8, 1.2):
        g.rod("steel_light", (1.15, y, 6.2), (1.4, y, 6.2), 1.4, sides=20)
        g.beam("steel_dark", (1.2, y, 5), (1.2, y, 6.2), 0.2)
    p.collide(-1.4, -2, 0, 1.4, 1.8, 6)
    p, g = new("Piano")  # A grand one: 7 x 9. Who plays is at -y.
    curve = [(-3.2, -3.2), (3.2, -3.2), (3.2, -1), (2.6, 1.2), (1.2, 2.6), (0.2, 4.6), (-1.4, 5.4), (-3.2, 4.8)]
    g.prism("sign_black", curve, "z", 2.3, 3.6)
    g.box("goods_white", -2.9, -4.2, 2.9, 2.9, -3.2, 3.05)
    g.box("sign_black", -3.2, -4.4, 2.3, 3.2, -3.2, 2.9)
    for i in range(16):
        if i % 7 not in (2, 6):
            g.box("sign_black", -2.7 + i * 0.36, -3.75, 3.05, -2.54 + i * 0.36, -3.2, 3.13)
    for x, y in ((-2.8, -3.4), (2.8, -3.4), (-1.6, 4.4)):
        g.box("sign_black", x - 0.25, y - 0.25, 0, x + 0.25, y + 0.25, 2.3)
    g.hexa("sign_black", [(-3.2, -2.6, 3.7), (-3.1, -2.6, 3.7), (-3.1, 4.6, 3.7), (-3.2, 4.6, 3.7)], [(0.9, -2.6, 8.2), (1.1, -2.6, 8.1), (0.4, 4.2, 7.4), (0.2, 4.2, 7.5)])
    g.box("sign_black", -1.8, -6.6, 1.7, 1.8, -5.2, 2.1, 0.08)
    for x in (-1.6, 1.6):
        g.box("sign_black", x - 0.12, -6.4, 0, x + 0.12, -5.4, 1.7)
    p.collide(-3.2, -4.4, 0, 3.2, 4.8, 3.6)
    p, g = new("StageLight")  # Hangs from z = 0
    g.rod("steel_dark", (0, 0, 0), (0, 0, -0.8), 0.08, sides=6)
    g.rod("sign_black", (0, 0.6, -1.2), (0, -1.0, -1.9), 0.55, 0.7, 12)
    # ---------------------------------------------------------------- School and offices
    p, g = new("SchoolDesk")  # With its seat behind: 3 x 5; it looks to -y.
    g.box("boards", -1.4, -1.6, 2.6, 1.4, 0, 2.8, 0.05)
    g.box("steel_grey", -1.2, -1.4, 2.2, 1.2, -0.2, 2.6)
    for x in (-1.2, 1.2):
        g.beam("steel_grey", (x, -1.4, 0), (x, -0.8, 2.3), 0.14)
        g.beam("steel_grey", (x, 1.9, 0), (x, 0.6, 1.5), 0.14)
    g.box("goods_blue", -0.8, 0.5, 1.5, 0.8, 2.0, 1.65, 0.05)
    g.box("goods_blue", -0.8, 1.9, 1.9, 0.8, 2.05, 3.8, 0.05)
    for x in (-0.6, 0.6):
        g.box("steel_grey", x - 0.06, 1.95, 1.55, x + 0.06, 2.1, 2.6)
    p.collide(-1.4, -1.6, 0, 1.4, 2, 2.6)
    p, g = new("Blackboard")  # 16 x 5.6, its lower side at z = 0
    g.box("boards_dark", -8, -0.2, 0, 8, 0, 5.6)
    g.box("sign_green", -7.8, -0.24, 0.2, 7.8, -0.18, 5.4)
    g.box("boards_dark", -8, -0.6, -0.15, 8, 0, 0.05)
    g.text("paint_white", "EVACUATION BUSES LEAVE AT 4 PM", 0, -0.25, 3.6, 0.85)
    g.text("paint_white", "bring water, papers, one bag", 0, -0.25, 2.2, 0.7)
    p, g = new("Cubicle")  # 8 x 7: two panels, desk, screen and chair; open to -y.
    g.box("fabric_grey", -4, 3.3, 0, 4, 3.5, 5.0)
    g.box("fabric_grey", -4, -3.0, 0, -3.8, 3.5, 5.0)
    g.box("steel_light", -4.02, -3.0, 5.0, -3.78, 3.52, 5.1)
    g.box("steel_light", -4, 3.28, 5.0, 4, 3.52, 5.1)
    g.box("desk_white", -3.8, 1.2, 2.7, 4, 3.3, 2.9)
    g.box("desk_white", -3.8, -2.6, 2.7, -1.8, 1.2, 2.9)
    for x, y in ((3.8, 1.4), (-2.0, -2.4), (3.8, 3.1)):
        g.box("steel_dark", x - 0.1, y - 0.1, 0, x + 0.1, y + 0.1, 2.7)
    g.box("steel_dark", -0.6, 2.4, 2.9, 1.4, 2.55, 4.6, 0.04)
    g.box("crt", -0.5, 2.37, 3.05, 1.3, 2.41, 4.5)
    g.box("beige", -0.3, 1.5, 2.9, 1.2, 2.0, 3.0)
    g.box("paper", 2.2, 1.7, 2.9, 3.2, 2.9, 3.1)
    g.to(0.8, -0.6, 0, 25).box("fabric_teal", -0.9, -0.9, 1.7, 0.9, 0.9, 2.0, 0.08)
    g.to(0.8, -0.6, 0, 25).box("fabric_teal", -0.9, -1.0, 2.2, 0.9, -0.8, 4.3, 0.08)
    g.rod("steel_dark", (0.8, -0.6, 0), (0.8, -0.6, 1.7), 0.14, sides=6)
    g.to(0.8, -0.6, 0, 25).box("steel_dark", -0.15, -0.95, 1.8, 0.15, -0.8, 2.6)
    g.drum("steel_dark", 0.8, -0.6, 0, 0.8, 0.2, 10)
    p.collide(-4, 3.3, 0, 4, 3.5, 5)
    p.collide(-4, -3, 0, -3.8, 3.5, 5)
    p.collide(-3.8, 1.2, 0, 4, 3.3, 2.9)
    p.collide(-3.8, -2.6, 0, -1.8, 1.2, 2.9)
    p, g = new("Copier")
    g.box("beige", -1.6, -2, 0, 1.6, 0, 3.6, 0.1)
    g.box("steel_dark", -1.4, -1.8, 3.6, 1.4, -0.2, 3.9, 0.05)
    g.box("steel_light", 1.6, -1.6, 2.4, 2.8, -0.4, 2.5)
    p.collide(-1.6, -2, 0, 1.6, 0, 3.9)
    p, g = new("SwivelChair")  # Its sitter looks to -y.
    for a in range(5):
        g.beam("sign_black", (0, 0, 0.35), (1.1 * math.cos(a * 1.2566), 1.1 * math.sin(a * 1.2566), 0.15), 0.2, 0.2)
    g.rod("steel_grey", (0, 0, 0.3), (0, 0, 1.7), 0.13, sides=6)
    g.box("fabric_seat" if "fabric_seat" in mats.TABLE else "sign_black", -1, -1, 1.7, 1, 1, 2.05, 0.1)
    g.box("fabric_seat" if "fabric_seat" in mats.TABLE else "sign_black", -0.95, 0.85, 2.3, 0.95, 1.1, 4.4, 0.1)
    g.box("steel_grey", -0.15, 0.9, 1.8, 0.15, 1.05, 2.6)
    p.collide(-1, -1, 0, 1, 1.1, 2.1)
    p, g = new("WaterCooler")
    g.box("enamel", -0.7, -1.3, 0, 0.7, 0, 3.4, 0.08)
    g.drum("glass_blue", 0, -0.65, 3.4, 0.55, 1.5, 12)
    p.collide(-0.7, -1.3, 0, 0.7, 0, 4.9)
    p, g = new("LabBench")  # 10 x 3.6 with glass and instruments
    g.box("cabinet_white", -4.8, -1.6, 0, 4.8, 1.6, 2.9)
    g.box("sign_black", -5, -1.8, 2.9, 5, 1.8, 3.1)
    for x, m in ((-4, "glass_blue"), (-3.4, "glass_green"), (-2.7, "glass_bronze"), (2.0, "glass_blue")):
        g.drum(m, x, -0.7, 3.1, 0.22, 0.8, 8, 0.12)
    g.box("steel_light", -1.4, -0.8, 3.1, 0.4, 0.8, 4.2, 0.08)
    g.box("crt", -1.2, -0.84, 3.4, -0.1, -0.79, 4.0)
    g.box("steel_dark", 3.0, -0.6, 3.1, 3.9, 0.6, 3.3)
    g.beam("steel_dark", (3.45, 0.4, 3.3), (3.45, 0.2, 4.6), 0.25)
    g.rod("steel_light", (3.45, 0.1, 4.9), (3.45, -0.3, 3.7), 0.18, sides=8)
    p.collide(-5, -1.8, 0, 5, 1.8, 3.1)
    p, g = new("FumeHood")  # 7 wide
    g.box("cabinet_white", -3.5, -3, 0, 3.5, 0, 3)
    g.box("steel_light", -3.5, -3, 3, 3.5, 0, 3.2)
    for x in (-3.5, 3.2):
        g.box("cabinet_white", x, -3, 3.2, x + 0.3, 0, 9)
    g.box("cabinet_white", -3.5, -3, 7.6, 3.5, 0, 9)
    g.box("steel_grey", -3.2, -0.2, 3.2, 3.2, 0, 7.6)
    g.box("glass", -3.2, -2.9, 5.2, 3.2, -2.84, 7.6)
    p.collide(-3.5, -3, 0, 3.5, 0, 9)

    # ---------------------------------------------------------------- Street
    for i, (lean, dead) in enumerate(((0.6, 0), (2.2, 0), (1.2, 1))):  # Palms: 34 to 46 high.
        p, g = new(f"Palm{i}")
        high = (40, 46, 34)[i]
        pts = [(lean * (t / 6) ** 2 * 1.6, 0, high * t / 6) for t in range(7)]
        for j, (a, b) in enumerate(zip(pts, pts[1:])):
            g.rod("palm_trunk", a, b, 0.95 - j * 0.06, 0.89 - j * 0.06, 8, caps=j == 5)
        top = np.array(pts[-1])
        g.lathe("palm_dead", top[0], top[1], [(0.7, top[2] - 5.5), (1.7, top[2] - 5.2), (1.5, top[2] - 1.5), (0.5, top[2] + 0.3)], 9)  # Its skirt of dry leaves
        n = 18 if not dead else 10
        for j in range(n):
            a = 2 * math.pi * j / n + rng.uniform(-0.15, 0.15)
            u, v = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
            low = dead or j % 3 == 0
            rise = rng.uniform(-0.5, 0) if low else rng.uniform(0.35, 1.0)
            long = rng.uniform(9, 12)
            m = "palm_dead" if low else "palm_leaf"
            at = lambda t: top + u * long * t * (1 - 0.18 * t) + np.array([0, 0, long * (rise * t - (0.6 + max(0, rise) * 0.75) * t * t)])
            q, faces, steps = [], [], 7
            for s in range(steps):  # Leaflets: a saw at each side of the middle, that hangs a little
                t0, t1 = 0.12 + 0.88 * s / steps, 0.12 + 0.88 * (s + 1) / steps
                wide = 2.5 * math.sin(math.pi * min(1, 0.18 + 0.8 * t0)) + 0.4
                c0, c1 = at(t0), at(t1)
                tip = at(min(1, t1 + 0.1))
                for side in (-1, 1):
                    o = len(q)
                    q += [c0, c1, tip + v * side * wide - (0, 0, wide * 0.55)]
                    faces += [(o, o + 1, o + 2), (o + 2, o + 1, o)]
            g.mesh(m, q, faces)
        p.collide(-0.9, -0.9, 0, 0.9, 0.9, high * 0.6)
    p, g = new("StreetTree")  # Dry: 20 high.

    def branch(a, d, long, r, left):
        b = a + d * long
        g.rod("bark", a, b, r, r * 0.6, 6 if left > 1 else 4, caps=False)
        if left:
            for j in range(3):
                e = d + rng.normal(0, 0.55, 3) + (0, 0, 0.12)
                branch(b - d * long * 0.1 * j, e / np.linalg.norm(e), long * rng.uniform(0.6, 0.85), r * 0.55, left - 1)

    branch(np.zeros(3), np.array([0.05, 0.03, 1.0]), 7.0, 0.6, 3)
    p.collide(-0.6, -0.6, 0, 0.6, 0.6, 10)
    p, g = new("Planter")  # 6 x 6 of stone
    for a, b, c, d in ((-3, -3, 3, -2.4), (-3, 2.4, 3, 3), (-3, -2.4, -2.4, 2.4), (2.4, -2.4, 3, 2.4)):
        g.box("stone_base", a, b, 0, c, d, 1.6)
    g.box("soil", -2.4, -2.4, 0, 2.4, 2.4, 1.3)
    for _ in range(9):
        x, y = rng.uniform(-2, 2, 2)
        g.beam("weed", (x, y, 1.2), (x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), rng.uniform(2.2, 3.4)), 0.3, 0.03)
    p.collide(-3, -3, 0, 3, 3, 1.6)
    p, g = new("Hydrant")
    g.drum("engine_red", 0, 0, 0, 0.55, 2.0, 12, 0.5)
    g.ball("engine_red", 0, 0, 2.0, 0.52, 12, 4, low=0)
    for s in (-1, 1):
        g.rod("steel_yellow", (0, 0, 1.4), (s * 0.85, 0, 1.4), 0.22, sides=8)
    p.collide(-0.6, -0.6, 0, 0.6, 0.6, 2.4)
    p, g = new("TrashBin")
    g.drum("steel_green", 0, 0, 0, 0.95, 3.0, 12, 1.05)
    g.drum("steel_dark", 0, 0, 3.0, 1.1, 0.25, 12)
    p.collide(-1, -1, 0, 1, 1, 3.2)
    p, g = new("Dumpster")  # 7 x 4
    g.hexa("sign_green", [(-3.3, -1.6, 0.4), (3.3, -1.6, 0.4), (3.3, 1.8, 0.4), (-3.3, 1.8, 0.4)], [(-3.6, -2.1, 3.8), (3.6, -2.1, 3.8), (3.6, 1.8, 4.6), (-3.6, 1.8, 4.6)])
    g.hexa("plastic_dark", [(-3.6, -2.1, 3.82), (-0.1, -2.1, 3.82), (-0.1, 1.8, 4.62), (-3.6, 1.8, 4.62)], [(-3.6, -2.1, 4.0), (-0.1, -2.1, 4.0), (-0.1, 1.8, 4.8), (-3.6, 1.8, 4.8)])
    for s in (-1, 1):
        g.box("steel_dark", s * 3.5, -1.2, 2.2, s * 3.9, 1.2, 2.6)
    p.collide(-3.6, -2, 0, 3.6, 1.8, 4.4)
    p, g = new("Newsstand")  # Three boxes for papers
    for i, m in enumerate(("sign_blue", "sign_yellow", "sign_red")):
        x = -2.2 + 2.2 * i
        g.box(m, x - 0.95, -0.9, 0.9, x + 0.95, 0.9, 4.0, 0.08)
        g.box("glass_dark", x - 0.7, -0.95, 2.2, x + 0.7, -0.88, 3.6)
        g.box("steel_dark", x - 0.3, -0.3, 0, x + 0.3, 0.3, 0.9)
    p.collide(-3.2, -0.9, 0, 3.2, 0.9, 4)
    p, g = new("BusStop")  # 14 x 5; it looks to -y.
    for x in (-6.8, 6.8):
        g.box("mullion_dark", x - 0.2, 1.8, 0, x + 0.2, 2.2, 9)
        g.box("mullion_dark", x - 0.2, -2, 0, x + 0.2, -1.6, 9)
    g.box("mullion_dark", -7.2, -2.6, 9, 7.2, 2.4, 9.4)
    g.box("glass", -6.6, 1.95, 1.2, -0.2, 2.05, 8.2)
    g.box("mullion_dark", -0.2, 1.8, 0, 0.2, 2.2, 9)
    g.box("boards", -5, 0.2, 1.7, 3, 1.6, 1.95)
    for x in (-4.6, 2.6):
        g.box("steel_dark", x - 0.1, 0.3, 0, x + 0.1, 1.5, 1.7)
    g.box("sign_blue", 4.2, 1.6, 2.4, 6.4, 1.8, 7.0)
    p.collide(-7, 1.7, 0, 7, 2.2, 9)
    p.collide(-7.2, -2.6, 9, 7.2, 2.4, 9.4)
    p.collide(-5, 0.2, 0, 3, 1.6, 1.95)
    p, g = new("TrafficLight")  # Its arm goes to -y, over the road: 20 high, 22 long.
    g.drum("steel_dark", 0, 0, 0, 0.9, 1.0, 10, 0.6)
    g.rod("steel_dark", (0, 0, 1), (0, 0, 20), 0.42, 0.3, 8)
    g.rod("steel_dark", (0, 0, 18.6), (0, -22, 19.6), 0.26, 0.16, 8)
    for y in (-11, -20):
        z = 18.6 + y / -22
        g.box("sign_yellow", -0.55, y - 0.55, z - 3.6, 0.55, y + 0.55, z - 0.2, 0.06)
        for j, m in enumerate(("goods_green", "goods_yellow", "goods_red")):
            for s in (-1, 1):
                g.rod(m if y != -11 or j != 1 else "void", (s * 0.55, y, z - 3.0 + j * 1.05), (s * 0.7, y, z - 3.0 + j * 1.05), 0.38, sides=10)
    p.collide(-0.6, -0.6, 0, 0.6, 0.6, 18)
    p, g = new("LampPost")  # Two arms, for the middle or the edge of an avenue: 26 high. No light: there is no power.
    g.drum("iron", 0, 0, 0, 1.0, 1.4, 10, 0.6)
    g.rod("iron", (0, 0, 1.4), (0, 0, 25), 0.38, 0.24, 8)
    for s in (-1, 1):
        g.pipe("iron", [(0, 0, 24), (0, s * 2.5, 25.6), (0, s * 5.5, 25.8)], 0.16, 6)
        g.box("iron", -0.5, s * 5.2, 25.4, 0.5, s * 7.6, 25.9, 0.08)
        g.box("neon_off", -0.36, s * 5.4, 25.3, 0.36, s * 7.4, 25.42)
    p.collide(-0.6, -0.6, 0, 0.6, 0.6, 24)
    p, g = new("ManholeCover")
    g.drum("iron", 0, 0, 0, 1.7, 0.05, 18)
    p, g = new("FireBarrel")  # That someone lit.
    g.drum("rust", 0, 0, 0, 1.15, 3.6, 12)
    g.drum("glow_fire", 0, 0, 3.4, 0.95, 0.25, 10)
    for j in range(5):
        a = j * 1.26
        g.rod("glow_fire", (math.cos(a) * 0.4, math.sin(a) * 0.4, 3.5), (math.cos(a) * 0.15, math.sin(a) * 0.15, rng.uniform(4.6, 5.8)), 0.32, 0.02, 6)
    p.light(0, 0, 6, (1, 0.5, 0.2), 1.4, 34)
    p.collide(-1.1, -1.1, 0, 1.1, 1.1, 3.6)
    p, g = new("PowerPole")  # 36 high, of wood
    g.rod("palm_trunk", (0, 0, 0), (0, 0, 36), 0.65, 0.45, 8)
    for z in (30, 33.5):
        g.box("palm_trunk", -4.5, -0.25, z, 4.5, 0.25, z + 0.5)
        for x in (-4, -2, 2, 4):
            g.drum("ceramic", x, 0, z + 0.5, 0.2, 0.6, 8)
    g.drum("steel_grey", 0, -1.2, 24, 0.9, 3.2, 12)
    p.collide(-0.6, -0.6, 0, 0.6, 0.6, 30)
    p, g = new("Candle")
    for x, y, h in ((0, 0, 0.8), (0.35, 0.2, 0.5), (-0.25, 0.3, 0.6)):
        g.drum("goods_white", x, y, 0, 0.13, h, 8)
        g.ball("glow_fire", x, y, h + 0.14, 0.09, 6, 4, squash=1.8)
    p.light(0, 0, 1.6, (1, 0.62, 0.3), 0.7, 15)

    # ---------------------------------------------------------------- Cars of the city
    import vehicles

    vehicles.car(store, "PoliceCar", "sign_black", "sedan", 6)
    e = store.props["PoliceCar"]
    p = kit.Kit(store, None, None, e, False)
    for s in (-1, 1):
        p.box("sign_white", s * 3.74, -2.55, 1.05, s * 3.83, 5.15, 3.3)
        p.text("sign_black", "POLICE", s * 3.84, 1.3, 1.9, 1.15, 90 * s)
        p.box(("goods_blue", "goods_red")[s > 0], s * 0.15, 0.6, 5.72, s * 2.6, 1.7, 6.25, 0.1)
    p.box("sign_white", -2.9, -0.9, 5.7, 2.9, 4.2, 5.76)
    p.box("steel_dark", -0.15, 0.6, 5.72, 0.15, 1.7, 6.2)
    vehicles.car(store, "Taxi", "sign_yellow", "sedan", 7)
    p = kit.Kit(store, None, None, store.props["Taxi"], False)
    p.box("sign_white", -1.3, 0.7, 5.72, 1.3, 1.5, 6.5, 0.08)
    p.text("sign_black", "TAXI", 0, 0.7, 5.88, 0.6)
    p.text("sign_black", "TAXI", 0, 1.5, 5.88, 0.6, 180)
    for s in (-1, 1):
        for i in range(10):
            p.box("sign_black", s * 3.76, -2.4 + i * 0.76, 2.2, s * 3.8, -2.02 + i * 0.76, 2.55)
