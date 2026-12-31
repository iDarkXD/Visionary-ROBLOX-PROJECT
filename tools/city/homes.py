"""Second batch: the blocks of flats, the offices, the shops of the corners and the houses of the suburbs."""

import generic as G

# name: kind, side of its front, x0, y0 of its place, w, d, floors, skin, style, seed, more
B, S, D, O = "brick", "stucco", "deco", "office"
FLATS = (
    ("Palmera", "S", -408, 42, 88, 64, 5, "stucco_rose", S, 4, dict(homes=2, shops=("store", "cafe"), words="PALMVIEW APARTMENTS", ruin=(("hole", "S", 22, 3, 8),))),
    ("Unión", "E", -98, 134, 80, 64, 7, "brick_red", B, 5, dict(homes=2, shops=("shop",), ruin=(("corner", "SW", 5, 18), ("fire", "S", 3, 22)))),
    ("Meridiano", "S", 322, 42, 90, 64, 11, "stucco_teal", D, 6, dict(homes=2, shops=("store", "shop"), words="THE MERIDIAN", ruin=(("corner", "SW", 8, 24, 0),))),
    ("Torre Oeste", "W", 322, 124, 76, 62, 6, "brick_brown", B, 7, dict(homes=2, shops=("cafe",), ruin=(("fire", "S", 4, 60),))),
    ("Eastgate", "E", 464, 134, 82, 64, 5, "stucco_yellow", S, 8, dict(homes=2, shops=("shop", "store"), ruin=(("hole", "E", 14, 3, 9),))),
    ("Olivo 1", "N", -408, -106, 82, 64, 6, "brick_tan", B, 9, dict(homes=2, shops=("store", "shop"), ruin=())),
    ("Olivo 2", "E", -316, -124, 82, 64, 4, "brick_red", B, 11, dict(homes=2, shops=("cafe", "shop"), ruin=(("corner", "SW", 2, 18, 0),))),
    ("Olivo 3", "W", -408, -218, 90, 64, 5, "stucco_cream", S, 10, dict(homes=2, shops=(), ruin=(("fire", "S", 2, 20),))),
    ("Olivo 4", "E", -316, -218, 90, 64, 6, "brick_brown", B, 13, dict(homes=2, shops=("shop", "store"), ruin=(("hole", "N", 60, 4, 9),))),
    ("Olivo 5", "S", -408, -318, 84, 64, 5, "stucco_teal", S, 12, dict(homes=2, shops=("store",), ruin=(("corner", "SE", 3, 18, 0),))),
    ("Olivo 6", "E", -316, -318, 82, 64, 7, "brick_red", B, 15, dict(homes=2, shops=("cafe", "shop"), ruin=())),
    ("Harbor", "S", 40, -318, 92, 64, 6, "brick_tan", B, 17, dict(homes=2, shops=("shop", "store"), ruin=(("corner", "SW", 4, 20, 0), ("fire", "S", 3, 60)))),
    ("Torre Sur 1", "N", 322, -106, 88, 64, 6, "stucco_sand", S, 14, dict(homes=2, shops=("store", "cafe"), ruin=())),
    ("Torre Sur 2", "W", 322, -214, 90, 64, 5, "brick_red", B, 19, dict(homes=2, shops=("shop",), ruin=(("corner", "SE", 3, 20, 0),))),
    ("Torre Sur 3", "W", 322, -318, 82, 62, 4, "brick_brown", B, 21, dict(homes=2, shops=("shop", "store"), ruin=())),
    ("Este 1", "W", 592, 50, 96, 56, 4, "stucco_cream", S, 16, dict(homes=2, shops=("cafe",), ruin=())),
    ("Este 2", "W", 592, 196, 96, 56, 5, "brick_tan", B, 23, dict(homes=2, shops=("store",), ruin=(("corner", "SW", 3, 20, 0),))),
    ("Este 3", "W", 592, -144, 96, 56, 5, "stucco_rose", S, 18, dict(homes=2, shops=("shop",), ruin=(("hole", "S", 70, 3, 9),))),
    ("Oeste 1", "S", -560, 42, 86, 64, 5, "stucco_yellow", S, 20, dict(homes=2, shops=("store", "shop"), ruin=())),
)
OFFICES = (
    ("Halcyon", "S", -304, 42, 72, 62, 5, "brick_paint", "stone", 25, dict(words="HALCYON", window=("sash", 6, 7.4, 2.8), ruin=(("fire", "S", 2, 30),))),
    ("Norte Este", "S", 426, 42, 102, 76, 7, "office_wall", O, 26, dict(words="PACIFIC INSURANCE", ruin=(("corner", "SE", 5, 26, 0),))),
    ("Sunset", "E", 450, 232, 86, 76, 5, "stone", "stone", 27, dict(words="SUNSET BUILDING", window=("tall", 5.4, 8, 2.6), ruin=())),
    ("Harbor", "S", 150, -318, 108, 80, 8, "office_grey", O, 28, dict(words="HARBOR CENTER", ruin=(("corner", "SW", 6, 28, 0), ("hole", "E", 40, 3, 10)))),
    ("Sur", "N", 424, -122, 104, 78, 5, "travertine", O, 29, dict(words="COMMERCE PLAZA", ruin=(("hole", "S", 70, 2, 10),))),
)
SKINS = ("stucco_yellow", "stucco_teal", "stucco_rose", "stucco_cream", "stucco_sand")


def build(k):
    for name, side, x0, y0, w, d, n, skin, style, seed, more in FLATS:
        G.flats(k, "Pisos " + name, *G.spot(side, x0, y0, w, d), w, d, (14,) + (12,) * (n - 1), skin, style, seed, **more)
    for name, side, x0, y0, w, d, n, skin, style, seed, more in OFFICES:
        G.offices(k, "Oficinas " + name, *G.spot(side, x0, y0, w, d), w, d, (17,) + (13,) * (n - 1), skin, style, seed, **more)
    for i in range(11):  # A row of houses in the south, that look to the street
        x = -404 + i * 76 if i < 5 else 60 + (i - 5) * 76
        if i == 3:
            burnt(k, x + 69, -412)
        else:
            G.bungalow(k, f"Casa {i + 1}", x + 69, -412, 180, SKINS[(i * 2) % 5], i + 1, {1: (40, 34, 12), 9: (6, 2, 11)}.get(i))


def burnt(k, x, y, yaw=180, zone="Casa 4 P1"):
    """The house that burnt down: its chimney, the walls to the waist and the ashes."""
    import numpy as np
    import shapes
    import bite
    q = k.of(zone).to(x, y, 0.62, yaw)
    q.ghost().box("soot_wall", 0, 0, -0.1, 46, 38, 0.1)
    rng = np.random.default_rng(3)
    top = lambda s: 3.4 + 2.6 * np.sin(s * 0.31) + 1.4 * np.sin(s * 0.93 + 1)
    for a, b in (((0, 0), (46, 0)), ((46, 0), (46, 38)), ((46, 38), (0, 38)), ((0, 38), (0, 0))):
        hole = [(17, 23, 0, 12)] if a == (0, 0) else ()
        shapes.broken_wall(q, "stucco_burnt", a, b, 0, lambda s: max(1.2, float(top(s + a[0]))), 1.0, hole)
    shapes.broken_wall(q, "stucco_burnt", (24, 0), (24, 38), 0, lambda s: max(0.8, float(top(s) * 0.7)), 0.8, [(16, 23, 0, 12)])
    q.box("brick_dark", 1, 14, 0, 6, 22, 19, 0.1)
    q.box("brick_dark", 0.6, 13.6, 19, 6.4, 22.4, 20)
    q.ghost().box("void", 5.9, 16, 0.3, 6.05, 20, 4)
    for i in range(26):
        u, v = rng.uniform(3, 43), rng.uniform(3, 35)
        a = rng.uniform(0, 3.14)
        q.ghost().beam("burnt" if "burnt" in base_table() else "soot_wall", (u, v, 0.3), (u + np.cos(a) * 9, v + np.sin(a) * 9, rng.uniform(0.3, 3)), 0.5)
    for i in range(16):
        shapes.chunk(q, rng, ("soot_wall", "tile_roof", "brick_dark")[i % 3], rng.uniform(3, 43), rng.uniform(3, 35), 0, rng.uniform(1, 2.6))
    shapes.soot(q, 23, 16, 34, 0.02, seed=4)
    q.put("HomeFridge", 14, 34, 0.1, 10)
    q.put("Stove", 10, 35, 0.1, 0)
    q.put("Bathtub", 41, 22, 0.1, -90)
    q.mark("Loot", 30, 8, 0.1, 0, kind="home")


def base_table():
    import mats
    return mats.TABLE
