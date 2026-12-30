"""The houses where people lived: a few plans, each with its look, its luck and its mirror. Their front looks to the south; the origin is their south west corner."""

import house
import rooms
from house import House, chimney, porch, stairs, steps, stovepipe, railing

PAPERS = ("paper_cream", "paper_green", "paper_blue", "paper_rose", "paper_mustard", "paper_white")


def look(name, **more):
    return {**house.LOOKS[name], **more}


def cottage(k, style="white", seed=1, broken=0.35, snow=0, flip=False, hurt=0, tall=10):
    """44 x 32: living room, kitchen, two bedrooms, a bathroom. hurt: 1 a corner, 2 the roof, 3 both."""
    h = House(k, 44, 32, look(style, rise=tall), seed, broken=broken, snow=snow, flip=flip)
    p = [PAPERS[(seed * 5 + i * 3) % 6] for i in range(4)]
    h.curtain, h.shutters = ("curtain_a", "curtain_b", "curtain_c")[seed % 3], (None, "trim_green", "trim_blue", "trim_red")[seed % 4]
    h.room("living", 0, 0, 25.4, 18, p[0]).room("bed", 25.4, 0, 44, 18, p[1]).room("kitchen", 0, 18, 20, 32, "paper_cream", ("floor_checks", "floor_blue", "floor_green")[seed % 3])
    h.room("bath", 20, 18, 30, 32, "tile_wall", "floor_bath").room("bed2", 30, 18, 44, 32, p[2])
    front, back = f"DoorHome{seed % 5}", "DoorHome3"
    h.door("x", 0, 12, front).door("y", 25.4, 9).door("x", 18, 8).door("x", 18, 22.8, w=5).door("x", 18, 36).door("x", 32, 5, back)
    h.window("x", 0, (5, 19, 34)).window("y", 0, 9).window("y", 0, 25, h=4.2, sill=4.4).window("y", 44, (9, 25)).window("x", 32, 14, h=4.2, sill=4.4).window("x", 32, 25, w=3, h=3.2, sill=5.2).window("x", 32, 37)
    if hurt & 1:
        h.tear("y", 44, 21, 32, 0, h.top - 1.5)
    if hurt & 2:
        h.open_sky(29, 6, 41, 17)
    h.build()
    porch(h, 0, 1, 23, gate=12)
    steps(k, h.X(5), 32.9, 180, 6, h.base)
    chimney(k, h.X(-2.4), 16, 3.4, 5, h.top + tall * 0.75, broken=seed % 4 == 1, seed=seed)
    rooms.furnish(h)
    return h


def long_house(k, style="blue", seed=1, broken=0.35, snow=0, flip=False, hurt=0):
    """32 x 46, its gable to the street: narrow lots."""
    h = House(k, 32, 46, look(style, shape="gable-y", rise=11), seed, broken=broken, snow=snow, flip=flip)
    p = [PAPERS[(seed * 7 + i) % 6] for i in range(4)]
    h.curtain = ("curtain_c", "curtain_a", "curtain_b")[seed % 3]
    h.room("living", 0, 0, 32, 17, p[0]).room("kitchen", 0, 17, 16, 33, "paper_white", "floor_green").room("bath", 0, 33, 12, 46, "tile_wall_green", "floor_bath")
    h.room("bed", 16, 17, 32, 33, p[1], "floor_oak").room("bed2", 12, 33, 32, 46, p[2])
    h.door("x", 0, 16, f"DoorHome{seed % 5}").door("x", 17, 8).door("x", 17, 24).door("x", 33, 6, w=5).door("x", 33, 26).door("y", 0, 29, "DoorHome3")
    h.window("x", 0, (6, 26)).window("y", 0, 8).window("y", 0, 22, h=4.2, sill=4.4).window("y", 32, (8, 25, 40)).window("x", 46, 22).window("x", 46, 6, w=3, h=3.2, sill=5.2)
    if hurt & 1:
        h.tear("x", 46, 24, 32, 0, h.top - 1)
    if hurt & 2:
        h.open_sky(17, 18, 29, 29)
    h.build()
    porch(h, 0, 0, 32, gate=16)
    steps(k, h.X(-0.9), 29, -90 if not flip else 90, 6, h.base)
    rooms.furnish(h)
    return h


def cabin(k, style="log", seed=1, broken=0.25, snow=1, flip=False, hurt=0):
    """A log cabin of 34 x 26, with its stove."""
    h = House(k, 34, 26, look(style, rise=10, over=2.6), seed, broken=broken, snow=snow, flip=flip)
    h.curtain = "curtain_b" if seed % 2 else None
    h.casing = "trim_dark"
    h.room("lounge", 0, 0, 21, 26, "plank_wall", "floor_pine", "plank_wall").room("bed", 21, 0, 34, 15, "plank_wall", "floor_pine", "plank_wall").room("bath", 21, 15, 34, 26, "plank_wall", "floor_bath", "plank_wall")
    h.door("x", 0, 10, "DoorRoom2").door("y", 21, 6, "DoorRoom2").door("y", 21, 20, "DoorRoom2")
    h.window("x", 0, (4, 27.5) if seed % 2 else (27.5,)).window("y", 0, 13).window("y", 34, 8).window("y", 34, 21, w=3, h=3.2, sill=5.2).window("x", 26, 15)
    if hurt & 2:
        h.open_sky(22, 3, 32, 13)
    h.build()
    porch(h, 0, 0, 20, gate=10)
    rooms.furnish(h)
    return h


def two_floors(k, style="yellow", seed=1, broken=0.35, snow=0, flip=False, hurt=0):
    """A farmhouse of 40 x 34 with two floors."""
    h = House(k, 40, 34, look(style, rise=10), seed, floors=2, high=11, broken=broken, snow=snow, flip=flip)
    p = [PAPERS[(seed * 5 + i * 2) % 6] for i in range(5)]
    h.curtain, h.shutters = "curtain_a", "trim_green" if seed % 2 else None
    h.room("living", 0, 0, 17, 34 - 14, p[0]).room("hall", 17, 0, 26.5, 34, p[1]).room("study", 26.5, 0, 40, 16, p[2]).room("kitchen", 0, 20, 17, 34, "paper_cream", "floor_checks").room("laundry", 26.5, 16, 40, 34, "paper_white", "floor_old")
    hole = (17.5, 13.6, 22.2, 27.4)
    a, b = h.X(hole[0], hole[2])
    h.floor_holes.append((2, a, hole[1], b, hole[3]))
    h.room("landing", 17, 0, 26.5, 34, p[1], n=2, kind="none").room("bed", 0, 0, 17, 20, p[3], n=2).room("bath", 0, 20, 17, 34, "tile_wall", "floor_bath", n=2).room("bed2", 26.5, 0, 40, 17, p[4], n=2).room("bed3", 26.5, 17, 40, 34, p[0], n=2)
    h.door("x", 0, 21, f"DoorHome{seed % 5}").door("y", 17, 5).door("y", 26.5, 6).door("x", 20, 8).door("y", 26.5, 30.6).door("x", 34, 32, "DoorHome3").door("y", 17, 30.4)
    h.door("y", 17, 8, n=2).door("y", 17, 30.4, n=2).door("y", 26.5, 8, n=2).door("y", 26.5, 30.4, n=2)
    h.window("x", 0, (8, 32)).window("y", 0, (10,)).window("y", 0, 27, h=4.2, sill=4.4).window("y", 40, (8, 25)).window("x", 34, 8, h=4.2, sill=4.4)
    h.window("x", 0, (8, 21, 32), n=2).window("y", 0, 10, n=2).window("y", 0, 27, w=3, h=3.2, sill=5.2, n=2).window("y", 40, (8, 26), n=2).window("x", 34, (21, 32), n=2)
    if hurt & 1:
        h.tear("y", 40, 20, 34, 9, h.top - 0.5, False)
    if hurt & 2:
        h.open_sky(28.5, 19, 38, 31)
    h.build()
    rise = h.storey
    m = (a + b) / 2
    stairs(k.to(m, 27.2, h.base, 180), 4.6, rise, 13.4, side="trim_white", rails=(flip, not flip))
    for p0, p1 in (((a - 0.2 if flip else b + 0.2, 13.4), (a - 0.2 if flip else b + 0.2, 27.6)), ((a, 27.6), (b, 27.6))):
        railing(k, p0, p1, h.level(2), "trim_white")
    porch(h, 0, 0, 40, gate=21)
    steps(k, h.X(32), 34.9, 180, 6, h.base)
    chimney(k, h.X(-2.4), 16, 3.4, 5, h.top + 11, broken=seed % 3 == 1, seed=seed)
    rooms.furnish(h)
    return h


def tin_house(k, style="stucco_blue", seed=1, broken=0.35, flip=False, hurt=0):
    """A low house of the jungle, 40 x 28, with a gallery in front."""
    h = House(k, 40, 28, look(style, rise=6.5, over=2.4), seed, high=11, base=0.9, broken=broken, flip=flip)
    p = [("paper_white", "paper_mustard", "paper_blue", "paper_green")[(seed + i) % 4] for i in range(3)]
    h.curtain = ("curtain_b", "curtain_c")[seed % 2]
    h.casing = "trim_green" if seed % 2 else "trim_blue"
    tile = ("floor_checks", "floor_green", "floor_blue")[seed % 3]
    h.room("living", 0, 0, 24, 15, p[0], tile).room("kitchen", 0, 15, 15, 28, p[1], tile).room("bath", 15, 15, 24, 28, "tile_wall_green", "floor_bath").room("bed", 24, 0, 40, 15, p[2], tile).room("bed2", 24, 15, 40, 28, p[0], tile)
    leaf = f"DoorHome{(1, 2, 3)[seed % 3]}"
    h.door("x", 0, 11, leaf).door("x", 15, 7).door("x", 15, 19.5, w=5).door("y", 24, 6).door("x", 15, 32).door("y", 0, 24, leaf)
    h.window("x", 0, (4, 19, 32)).window("y", 0, 8).window("x", 28, 8, h=4.2, sill=4.4).window("x", 28, 19.5, w=3, h=3, sill=5.4).window("y", 40, (8, 21)).window("x", 28, 32)
    if hurt & 1:
        h.tear("y", 40, 15, 25, 0, h.top - 1)
    if hurt & 2:
        h.open_sky(26, 16, 38, 26)
    h.build()
    porch(h, 0, 0, 40, gate=11, deep=8, mat="slab_new" if seed % 2 else "deck_wood", kind=("sheet", "tin_rust" if seed % 2 else "tin_old"))
    steps(k, h.X(-0.7), 24, -90 if not flip else 90, 6, h.base, "slab_new")
    rooms.furnish(h)
    return h


def shack(k, style="shed", seed=1, broken=0.5, snow=0, flip=False, kind="cabin", w=24, d=20, base=1.0, wall="plank_wall", floor="floor_old"):
    """One room."""
    h = House(k, w, d, look(style, shape="shed", rise=4.5), seed, high=10, base=base, broken=broken, snow=snow, flip=flip)
    h.casing = "trim_dark"
    h.room(kind, 0, 0, w, d, wall, floor, "plank_wall")
    h.door("x", 0, w * 0.33, "DoorRoom2").window("x", 0, w * 0.74).window("y", w, d / 2).window("y", 0, d / 2)
    h.build()
    steps(k, h.X(w * 0.33), -0.9, 0, 6.4, h.base)
    rooms.furnish(h)
    return h
