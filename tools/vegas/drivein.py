"""The Skyline Drive-In: the cinema for cars, that was also the parking of the shopping centre. Frame: 356 by 136, north up."""

import numpy as np

import fit
import market
import neon as N
import parts
import plan as P
import shapes
import shell

SCREEN = (16, 68)
ROWS = (78, 112, 146, 180)


def screen(k):
    """It looks to the east. Behind it there is a ladder, and a walkway all along its top."""
    k = k.of("Skyline pantalla").to(*SCREEN, 0, 90)  # x goes to the north, and it looks to -y
    w, low, high = 92, 12, 58
    g = k.ghost()
    for i in range(7):
        x = -45 + i * 15
        k.box("steel_dark", x - 0.7, 0.4, -0.4, x + 0.7, 1.8, high + 2)
        g.beam("steel_dark", (x, 1.6, high - 6), (x, 11, 0), 0.9)
        g.beam("steel_dark", (x, 1.6, high / 2), (x, 5.4, high / 3.4), 0.5)
        g.box("core", x - 1.6, 9.6, -0.3, x + 1.6, 12.4, 1.2)
        k.collide(x - 1.2, 9.4, 0, x + 1.2, 12.4, 6)
    for z in (low, 27, 42, high):
        g.box("steel_dark", -46, 1.0, z - 0.4, 46, 1.8, z + 0.4)
    rng = np.random.default_rng(4)
    a, b = w / 12, (high - low) / 5
    for i in range(12):
        for j in range(5):
            if rng.random() < 0.13 or (i, j) in ((8, 3), (9, 3), (8, 2)):
                continue
            x, z = -w / 2 + i * a, low + j * b
            g.box("tower_white" if rng.random() < 0.8 else "cladding_old", x + 0.06, 0, z + 0.06, x + a - 0.06, 0.45, z + b - 0.06)
    k.collide(-w / 2, 0, low, w / 2, 0.6, high)
    k.box("grate", -47, 1.8, high - 3.6, 47, 6.4, high - 3.2)
    parts.rail(k, [(-46.8, 1.9), (-46.8, 6.2), (-32.2, 6.2)], high - 3.2, 3.5, "steel_dark")
    parts.rail(k, [(-29.6, 6.2), (46.8, 6.2), (46.8, 1.9)], high - 3.2, 3.5, "steel_dark")
    parts.ladder(k.to(-30.9, 6.6, 0), 0, 0, 0, high - 3.2, 180, True, "steel_dark")
    shell.loot(k, "AmmoBox", 30, 4, high - 3.2, 10)
    shell.loot(k, "MilitaryCrate", 39, 4, high - 3.2, 90)
    f = k.to(0, 0, high + 2)
    f.ghost().box("enamel_violet", -34, 0.2, -0.2, 34, 1.6, 10)
    N.letters(f, "SKYLINE DRIVE-IN", 0, 2, 5.8, "pink", "BRUSH", 0.75, 8, y=-0.1)
    N.bulbs(f, N.rect(67, 9.4, 0, 0.2), 2.2, 0.32, 3, 0.45, 0.1)
    for x, s in ((-40, 3.0), (40, 2.4)):
        N.tube(f.to(0, 0.5), "amber", N.star(x, 4, s), 0.2, x < 0, True)
        g.beam("steel_dark", (x, 1, high - 1), (x, 1, high + 5), 0.3)
    k.box("board_wall", -40, -4, 0, 40, -3.4, 5)  # The fence before it
    for i in range(4):
        k.put("Planter", -30 + i * 20, -7)


def kitchen(k):
    """The snacks below and the projector above."""
    w, d = 44, 34
    s = shell.Shell(k, w, d, (0, 14, 27), lambda n, side: "stucco_teal" if n == 1 else "tower_white", 1.0, 91)
    bar = s.room(1, "Comidas del autocine", 0, 0, 30, 20, "tile_white", "tile_teal", "ceil", (2, 1), "Downlight", skirt=None)
    cook = s.room(1, "Cocina del autocine", 0, 20, 30, d, "tile_white", "tile_floor", "ceil", (2, 1), "Downlight", skirt=None)
    wc = s.room(1, "Baños", 30, 0, w, 11, "tile_white", "tile_pool", "ceil", (1, 1), "Downlight", skirt=None)
    s.stairwell(w - 12, d - 23, 1, 2, "paper_white", "Escalera", True, skin="tower_white")
    shot = s.room(2, "Cabina de proyección", 0, 0, 32, d, "foam_wall", "carpet_old", "ceil_dark", (2, 2), "Downlight")
    s.room(2, "Rellano", 32, 0, w, 11, "paper_white", "lino", "ceil", (1, 1), "Downlight")
    s.door(1, "x", 0, 10, 9, 10, "GlassDoorSlim", 75, True, trim="chrome_old")
    s.door(1, "x", 20, 25, 5, 9, "DoorWhite", 70)
    s.door(1, "y", 30, 5.5, 5, 9, "DoorWhite", 70)
    s.door(1, "x", 11, 38, 6, 9.4, None)
    s.door(2, "x", 11, 38, 6, 9.4, None)
    s.door(2, "y", 32, 5.5, 5.4, 9, "DoorGrey", 75)
    s.door(1, "x", d, 8, 5.4, 9, "DoorGrey", 60)
    for c in (7, 16, 25):  # By which the film went out, to the west
        s.window(2, "y", 0, c, 5, 3, 5, 2, 1, 1, "chrome_old")
    s.window(1, "y", 0, 10, 12, 6, 3.6, 1, 3, 1, "chrome_old")
    s.window(1, "x", 0, 22, 9, 6, 3.6, 2, 2, 1, "chrome_old")
    s.window(2, "x", 0, 14, 12, 6, 3.6, 1, 3, 1, "chrome_old")
    s.build("roof_tar", 2.6)
    c = s.inside(bar)
    for i in range(2):
        c.put("SnackCounter", 9 + i * 10.4, 15)
    c.put("PopcornCart", 4, 7, 0, 50)
    fit.put(s, bar, "E", 15, "DrinkFridge")
    fit.put(s, bar, "S", 22, "Pinball")
    fit.loot(s, bar, "S", 17, "VendingMachine")
    for a, n in ((15, "Range"), (23.6, "KitchenSink")):
        fit.put(s, cook, "N", a, n)
    fit.put(s, cook, "W", 5, "Fridge")
    fit.loot(s, cook, "S", 13, "WoodenCrate")
    for a in (4, 9):
        fit.put(s, wc, "S", a + 1, "ToiletStall")
    c = s.inside(shot)
    for y in (9, 18):
        c.put("FilmProjector", 5, y, 0, -90)
    fit.put(s, shot, "N", 8, "ReelShelf")
    fit.put(s, shot, "N", 15, "ReelShelf")
    fit.put(s, shot, "S", 24, "Couch")
    fit.loot(s, shot, "N", 24, "WeaponCabinet")
    fit.loot(s, shot, "E", 20, "Locker")
    c.put("CotField", 22, 20, 0, 80)
    k.ghost().box("enamel_red", 2, -1.8, 10.8, 42, -1, 14.6)
    N.letters(k, "GALAXY SNACKS", 22, 11.4, 2.5, "amber", "COOPER", 0.8, 6, y=-2)
    shell.loot(k.to(0, 0, 27), "MilitaryCrate", 10, 14, 0, 20)
    k.to(0, 0, 27).put("Sandbags", 4, 20, 0, 90)
    k.box("slab", 0, -8, -0.8, w, -1, 0)
    for i in range(3):
        k.put(f"Parasol{i}", 8 + i * 15, -14, -P.KERB)
        k.put("PicnicTable", 8 + i * 15, -14, -P.KERB, i * 20)


def build(k):
    market.library(k.store)
    x, y, w, d = P.LOTS["drivein"]
    k = k.of("Skyline Drive-In").to(x, y)
    parts.plate(k, "asphalt", 0, 0, w, d, -0.6, 0.0)
    g = k.ghost()
    rng = np.random.default_rng(15)
    for i, a in enumerate(ROWS):  # Each row of cars is on a low ramp, that lifts their front
        k.box("slab", a - 13, 8, -0.2, a - 9, 128, 0.5, 0.3, solid=False)
        k.collide(a - 13, 8, 0, a - 9, 128, 0.5)
        for j in range(9):
            b = 14 + j * 13.5
            parts.line(g, "paint_white", (a - 10, b - 6.7), (a + 11, b - 6.7), 0.4, 0.03)
            k.rod("steel_dark", (a - 8, b - 6.7, 0), (a - 8, b - 6.7, 4.4), 0.14, sides=5)  # Where the sound came from
            g.box("steel_grey", a - 8.3, b - 7.4, 3.6, a - 7.7, b - 6.0, 4.6)
            if rng.random() < 0.42 and not (i == 3 and 50 < b < 90):
                n = ("Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0")[int(rng.integers(8))]
                k.put(n, a + 2, b, 0, -90 + rng.uniform(-4, 4))
    k.put("Wreck2", 96, 42, 0, 50)
    screen(k)
    kitchen(k.of("Skyline comidas").to(204, 50, P.KERB))
    # The parking of the shops, in the east
    for i in range(10):
        y0 = 8 + i * 12
        for a, b in ((270, 290), (296, 316)):
            parts.line(g, "paint_white", (a, y0), (b, y0), 0.4, 0.03)
    for a, b, n, yaw in ((280, 26, "Car2", 90), (280, 62, "Wagon1", 272), (280, 98, "Car0", 88), (306, 14, "Pickup0", 270), (306, 50, "Car4", 91), (306, 86, "Car3", 270), (306, 110, "Wagon0", 89)):
        k.put(n, a, b, 0, yaw)
    k.put("WreckBus", 336, 66, 0, 84)
    for a, b, yaw in ((293, 32, 90), (293, 80, 90), (293, 116, 90), (62, 130, 0), (128, 4, 180), (196, 130, 0)):
        k.put("StreetLamp", a, b, 0, yaw)
    for a, b in ((262, 30), (284, 108), (322, 20), (330, 104)):
        k.put("Trolley", a, b, 0, rng.uniform(0, 360))
    for a, b, n, yaw in ((160, 66, "WoodenCrate", 20), (128, 118, "AmmoBox", 70), (326, 120, "MilitaryCrate", 10), (264, 120, "WoodenCrate", 40)):
        shell.loot(k, n, a, b, 0, yaw)
    for a, b, n, yaw in ((256, 12, "Barrier", 0), (256, 124, "Barrier", 10), (62, 8, "Trashbags", 0), (170, 108, "SuitcaseOpen", 30), (108, 72, "BoxOpen", 0), (220, 20, "Bin", 0), (346, 10, "Planter", 0), (346, 126, "Planter", 0)):
        k.put(n, a, b, 0, yaw)
    for b in (4, 132):
        for a in (30, 260, 350):
            k.put(f"PalmTree{(a + b) % 4}", a, b, 0, a)
    shell.dune(k, 20, 8, 46, 36, 3, (-1, 0), 31)
    shapes.soot(k, 104, 48, 8, 0.04, seed=3)
