"""Meridian Chemical: the columns and their furnace, the hall of the reactors, the laboratory with its control room and the park of tanks, where something blew up.
Its plot is 216 by 166; Foundry Road is at its north."""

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


def props(store):
    if "Vat" in store.props:
        return
    p = kit.prop(store, "Vat")  # A reactor of steel on its legs, with its motor: 9 across, 17 high
    g = p.ghost()
    g.lathe("stainless_old", 0, 0, [(0, 3.4), (2.2, 3.9), (4, 5.2), (4.3, 6), (4.3, 12.4), (4.55, 12.4), (4.55, 13), (4.3, 13), (3.6, 14), (1.6, 14.8), (0, 15)], 24)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        g.box("machine_grey", math.cos(a) * 3.7 - 0.3, math.sin(a) * 3.7 - 0.3, 0, math.cos(a) * 3.7 + 0.3, math.sin(a) * 3.7 + 0.3, 6)
    g.rod("pipe_grey", (0, 0, 1.2), (0, 0, 3.5), 0.5, sides=10)
    g.rod("bed_steel", (0.3, 0, 2.2), (0.95, 0, 2.2), 0.15, sides=6)
    machines.wheel(g, "pipe_red", 0.9, 0, 2.2, 0.6, "x")
    g.rod("machine_blue", (0, 0, 14.8), (0, 0, 16.8), 0.9, sides=12)
    g.rod("pipe_grey", (2.6, 0, 14), (2.6, 0, 17), 0.4, sides=10)
    g.rod("pipe_grey", (-1.8, 1.8, 14), (-1.8, 1.8, 17), 0.3, sides=8)
    g.rod("bed_steel", (0, -2.8, 13.6), (0, -3.4, 14.8), 0.8, sides=12)
    p.collide(-3.8, -3.8, 0, 3.8, 3.8, 15)
    p = kit.prop(store, "Tote")  # A cube of plastic in its cage, on a pallet: 5 x 5
    g = p.ghost()
    g.box("wood_old", -2.4, -2.4, 0, 2.4, 2.4, 0.6)
    g.box("beige", -2.2, -2.2, 0.6, 2.2, 2.2, 4.8, 0.2)
    g.rod("machine_red", (0, 0, 4.8), (0, 0, 5.1), 0.7, sides=12)
    for z in (0.8, 2.1, 3.4, 4.7):
        for s in (-1, 1):
            g.box("bed_steel", -2.35, s * 2.3 - 0.06, z, 2.35, s * 2.3 + 0.06, z + 0.14)
            g.box("bed_steel", s * 2.3 - 0.06, -2.35, z, s * 2.3 + 0.06, 2.35, z + 0.14)
    for i in range(5):
        for s in (-1, 1):
            q = -2.3 + i * 1.15
            g.box("bed_steel", q - 0.06, s * 2.3 - 0.06, 0.6, q + 0.06, s * 2.3 + 0.06, 4.8)
            g.box("bed_steel", s * 2.3 - 0.06, q - 0.06, 0.6, s * 2.3 + 0.06, q + 0.06, 4.8)
    p.collide(-2.4, -2.4, 0, 2.4, 2.4, 4.9)
    p = kit.prop(store, "LabBench")  # 9 x 3, its back at y = 0; who works is at -y
    g = p.ghost()
    g.box("beige", -4.5, -2.8, 0.4, 4.5, 0, 3.0)
    g.box("machine_grey", -4.6, -3, 3.0, 4.6, 0, 3.2)
    for i in range(6):
        g.box("beige", -4.4 + i * 1.5, -2.88, 0.6, -3.0 + i * 1.5, -2.8, 2.9)
        g.box("bed_steel", -3.9 + i * 1.5, -2.96, 2.4, -3.5 + i * 1.5, -2.88, 2.5)
    for z in (5.4, 7.2):
        g.box("beige", -4.4, -1.1, z, 4.4, -0.1, z + 0.12)
    for x in (-4.3, 4.3):
        g.box("machine_grey", x - 0.1, -1.1, 3.2, x + 0.1, -0.05, 7.6)
    rng = np.random.default_rng(5)
    for i, z in [(j, 5.52) for j in range(9)] + [(j, 7.32) for j in range(7)]:
        g.rod(("glass_dirty", "machine_red", "beige", "machine_blue")[i % 4], (-3.9 + i * 0.95, -0.6, z), (-3.9 + i * 0.95, -0.6, z + rng.uniform(0.5, 1.1)), rng.uniform(0.16, 0.32), sides=8)
    g.lathe("glass_dirty", -2.4, -1.8, [(0, 3.2), (0.6, 3.2), (0.18, 4.1), (0.18, 4.5), (0, 4.5)], 10)  # Flasks
    g.lathe("acid", -1.2, -2.1, [(0, 3.2), (0.5, 3.2), (0.15, 3.9), (0.15, 4.2), (0, 4.2)], 10)
    g.box("machine_grey", 1.2, -2.2, 3.2, 2.6, -0.9, 4.0)  # A microscope and a scale
    g.rod("steel_dark", (3.5, -1.4, 3.2), (3.5, -1.4, 4.8), 0.14, sides=8)
    g.rod("machine_grey", (3.5, -1.8, 4.0), (3.5, -1.5, 5.2), 0.2, sides=8)
    g.box("steel_dark", 3.1, -2.1, 3.2, 3.9, -1.1, 3.35)
    p.collide(-4.6, -3, 0, 4.6, 0, 3.2)
    p.collide(-4.4, -1.1, 3.2, 4.4, 0, 7.6)
    p = kit.prop(store, "FumeHood")  # 6 x 3.4
    g = p.ghost()
    g.box("machine_grey", -3, -3.2, 0, 3, 0, 3.2)
    for x in (-3, 2.7):
        g.box("beige", x, -3.2, 3.2, x + 0.3, 0, 8.6)
    g.box("beige", -3, -0.3, 3.2, 3, 0, 8.6)
    g.box("beige", -3, -3.2, 8.2, 3, 0, 9.4)
    g.box("glass_dirty", -2.7, -3.15, 5.6, 2.7, -3.05, 8.2)
    g.rod("lagging", (0, -1.6, 9.4), (0, -1.6, 11.3), 0.7, sides=12)
    g.rod("glass_dirty", (-1, -1.6, 3.2), (-1, -1.6, 4.6), 0.35, sides=10)
    g.rod("acid", (0.6, -1.4, 3.2), (0.6, -1.4, 4.0), 0.45, sides=10)
    p.collide(-3, -3.2, 0, 3, 0, 9.4)
    p = kit.prop(store, "Eyewash")  # The shower for emergencies
    g = p.ghost()
    g.rod("pipe_yellow", (0, 0, 0), (0, 0, 8.6), 0.18, sides=8)
    g.rod("pipe_yellow", (0, 0, 8.6), (0, -1.8, 8.6), 0.18, sides=8)
    g.lathe("pipe_yellow", 0, -1.8, [(0, 8.1), (0.8, 8.1), (0.2, 8.6), (0, 8.6)], 12)
    g.lathe("pipe_green", 0, -0.9, [(0, 3.4), (0.7, 3.8), (0.6, 3.9), (0, 3.6)], 12)
    g.rod("pipe_yellow", (0, 0, 3.5), (0, -0.9, 3.5), 0.12, sides=6)
    g.rod("steel_dark", (0, 0, 0), (0, 0, 0.2), 0.9, sides=12)
    p.collide(-0.4, -0.6, 0, 0.4, 0.3, 8.6)


def build(k):
    machines.props(k.store)
    props(k.store)
    r = k.of("Química").to(46, -192)
    columns(r.of("Química columnas"))
    reactors(r.of("Química reactores"))
    lab(r.of("Química laboratorio"))
    tanks(r.of("Química tanques"))
    yard(r.of("Química patio"))


def column(r, x, y, rad, h, mat="stainless_old", floors=(20, 38, 56), lean=0):
    c = r.to(x, y)
    if lean:
        t = np.eye(4)
        a = math.radians(lean)
        t[0, 0], t[0, 2], t[2, 0], t[2, 2] = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        r.box("concrete_old", x - rad - 2, y - rad - 2, -0.5, x + rad + 2, y + rad + 2, 1.4)
        c = c.tilt(t)
    else:
        c.box("concrete_old", -rad - 2, -rad - 2, -0.5, rad + 2, rad + 2, 1.4)
    g = c.ghost()
    line = [(rad + 0.8, 1), (rad, 8)]
    for z in range(16, int(h) - 4, 10):
        line += [(rad, z), (rad + 0.35, z), (rad + 0.35, z + 0.7), (rad, z + 0.7)]
    line += [(rad, h), (rad * 0.8, h + rad * 0.45), (rad * 0.35, h + rad * 0.62), (0, h + rad * 0.65)]
    g.lathe(mat, 0, 0, line, 22)
    g.rod("pipe_grey", (0, 0, h + rad * 0.5), (0, 0, h + 3.4), 0.7, sides=10)
    g.pipe("lagging", [(0, 0, h + 3.4), (rad + 1.6, 0, h + 3.4), (rad + 1.6, 0, 5), (rad - 0.4, 0, 5)], 0.65, 9)
    s = rad * 0.74
    c.collide(-s, -s, 1, s, s, h)
    c.collide(-rad, -rad * 0.4, 1, rad, rad * 0.4, h)
    c.collide(-rad * 0.4, -rad, 1, rad * 0.4, rad, h)
    low = 1.4
    for i, z in enumerate(floors):
        shapes.ring(c, "deck", 0, 0, rad + 0.1, rad + 3.8, z - 0.3, z, 20, 25, 310, solid=True)
        shapes.round_rail(c, 0, 0, rad + 3.7, z, start=25, sweep=310, every=6, mat="machine_yellow")
        for a in range(40, 331, 58):
            t = math.radians(a)
            g.beam("machine_yellow", (math.cos(t) * rad, math.sin(t) * rad, z - 3), (math.cos(t) * (rad + 3.4), math.sin(t) * (rad + 3.4), z - 0.4), 0.3)
        a = 335 if i % 2 else 385  # The ladders pass by the gap that each platform leaves towards +x
        t = math.radians(18 if i % 2 else -18)
        parts.ladder(c.to(math.cos(t) * (rad + 2.2), math.sin(t) * (rad + 2.2), 0, 90 + math.degrees(t)), 0, 0, low, z, cage=z - low > 12, mat="machine_yellow")
        low = z
    return c


def columns(r):
    r.box("slab", 8, 6, -0.6, 98, 74, 0.25)
    column(r, 22, 52, 4.4, 92, "stainless_old", (20, 38, 56, 74))
    column(r, 42, 56, 3.4, 70, "tank_old", (20, 38, 56))
    column(r, 60, 54, 5.2, 54, "tank_rust", (20, 38))
    # The furnace: a box of bricks on legs, with its stack
    q = r.to(14, 12, 0.25)
    for x in (1, 11, 21):
        for y in (1, 15):
            q.box("girder_rust", x - 0.7, y - 0.7, 0, x + 0.7, y + 0.7, 7)
    q.box("sheet_zinc_old", 0, 0, 7, 22, 16, 24)
    g = q.ghost()
    for z in (7, 15, 23.4):
        g.box("girder_rust", -0.4, -0.4, z, 22.4, 16.4, z + 0.8)
    for x in (0, 7.2, 14.6, 21.8):
        for y in (-0.3, 16):
            g.box("girder_rust", x, y, 7, x + 0.6, y + 0.3, 24)
    g.hexa("rust_dark", [(0, 0, 24), (22, 0, 24), (22, 16, 24), (0, 16, 24)], [(7, 4, 32), (15, 4, 32), (15, 12, 32), (7, 12, 32)])
    g.rod("tank_rust", (11, 8, 32), (11, 8, 66), 3, 2.6, 18)
    q.collide(8, 5, 24, 14, 11, 60)
    for i in range(4):
        g.rod("machine_grey", (3.4 + i * 5, 8, 4.6), (3.4 + i * 5, 8, 7), 0.8, sides=12)
        g.pipe("pipe_yellow", [(3.4 + i * 5, 8, 5), (3.4 + i * 5, -1.6, 5)], 0.3, 7)
    g.pipe("pipe_yellow", [(-2, -1.6, 5), (24, -1.6, 5), (24, -1.6, 0)], 0.45, 8)
    for x in (4, 18):
        g.rod("pipe_yellow", (x, -1.6, 0), (x, -1.6, 5), 0.2, sides=6)
    # Heat exchangers and pumps by the columns
    for i, y in enumerate((14, 23)):
        W.lying(r, 58, y, 0.25, 2.6, 20, 0, ("lagging", "tank_rust")[i], manhole=False)
        r.ghost().pipe("lagging", [(66, y, 6.5), (66, y, 12), (60, 40, 12), (60, 49.4, 12)], 0.6, 8)
    S.put(r, ("Pump", 34, 40, 0.25, 90), ("Pump", 42, 40, 0.25, 90), ("Pump", 50, 40, 0.25, 90), ("Eyewash", 74, 44, 0.25, 0), ("Extinguisher", 36, 11.7, 3.4, -90))
    r.ghost().pipe("pipe_green", [(34, 41.4, 5.2), (34, 48, 5.2), (26, 48, 5.2)], 0.5, 8)
    r.ghost().pipe("pipe_blue", [(42, 41.4, 5.2), (42, 53, 5.2)], 0.5, 8)
    # A ball of gas on its legs
    c = r.to(84, 26, 0.25)
    c.ghost().ball("tank_white", 0, 0, 16, 11, 26, 13)
    c.ghost().lathe("machine_red", 0, 0, [(11.03, 15.4), (11.1, 15.4), (11.1, 16.6), (11.03, 16.6)], 26)
    for i in range(8):
        a = 2 * math.pi * i / 8
        p, n = (math.cos(a) * 10.6, math.sin(a) * 10.6), (math.cos(a + math.pi / 4) * 10.6, math.sin(a + math.pi / 4) * 10.6)
        c.drum("tank_white", *p, 0, 0.7, 16, 10)
        c.ghost().rod("bed_steel", (*p, 1), (*n, 13), 0.14, sides=6)
        c.ghost().rod("bed_steel", (*n, 1), (*p, 13), 0.14, sides=6)
    c.collide(-8.5, -8.5, 7, 8.5, 8.5, 25)


def reactors(r):
    """x 10..92, y 98..152, its ridge along x. It is open to the yard at both ends."""
    q = W.across(r, 10, 98, 82, 54)
    b = S.Building(q, 54, 82, 30 - F, 1, seed=12, name="Nave de reactores")
    b.gate("x", 0, 15, 18, 15, 1.0).gate("x", 82, 38, 18, 15, 0.55, 0.8).door(1, "y", 54, 40, swing=80).door(1, "y", 0, 66, swing=70)
    for y in (10, 24, 58, 72):
        b.window(1, "y", 54, y, 9, 7, 5, frame="girder_green")
    for y in (12, 28, 46):
        b.window(1, "y", 0, y, 9, 7, 5, frame="girder_green")
    W.close(b, 9, 6, "block_old", "sheet_blue", 14, "block_old", "floor_green", "sheet_zinc", "sheet_zinc_old", 2, holes=((40, 62, 14),), girder="girder_green", seed=9)
    z = F
    for y in (24, 38, 52, 66):  # Under a platform from which their mouths are seen
        q.put("Vat", 11, y, z, 90)
    p = q.to(0, 0, z)
    for a, c in ((2, 6.0), (16, 20.6)):
        p.box("deck", a, 18, 10.6, c, 72, 10.8)
        for y in np.linspace(18.6, 71.4, 5):
            for x in (a + 0.4, c - 0.4):
                p.box("girder_green", x - 0.3, y - 0.3, 0, x + 0.3, y + 0.3, 10.6)
        p.ghost().box("girder_green", a, 18, 9.9, a + 0.4, 72, 10.6)
        p.ghost().box("girder_green", c - 0.4, 18, 9.9, c, 72, 10.6)
    for y0, y1 in ((18, 19.2), (29, 33), (43, 47), (57, 61), (70.8, 72)):
        p.box("deck", 6, y0, 10.6, 16, y1, 10.8)
    parts.rail(p, [(20.4, 18.2), (20.4, 71.8), (2.2, 71.8)], 10.8, mat="machine_yellow")
    parts.rail(p, [(2.2, 18.2), (16, 18.2)], 10.8, mat="machine_yellow")
    parts.stairs(p.to(18.3, 4), 4, 10.8, 14, "deck", "machine_yellow", "open", rail_mat="machine_yellow")
    g = p.ghost()
    for i, (m, x) in enumerate((("pipe_green", 8.4), ("pipe_yellow", 11), ("lagging", 13.6))):
        g.pipe(m, [(x, 2, 19.5), (x, 74, 19.5), (x, 74, 1)], 0.4, 8)
        for y in (24, 38, 52, 66):
            g.rod(m, (x if i != 1 else 11, y + (2.6 if i == 1 else 0), 17), (x, y + (2.6 if i == 1 else 0), 19.5), 0.28, sides=7)
    for y in (6, 24, 45, 66):
        g.rod("steel_dark", (11, y, 19.6), (11, y, 27.4), 0.08, sides=4)
        g.box("girder_green", 7.6, y - 0.2, 19, 14.4, y + 0.2, 19.2)
    shapes.disc(q.ghost(), "acid", 13, 45, 7, z + 0.04, 3, 0.5)
    S.put(q, *[("DrumPallet", 49.6, 10 + i * 5.4, z, 0) for i in range(4)], ("Tote", 49, 56, z, 3), ("Tote", 49, 61.6, z, -2), ("Tote", 49, 56, z + 4.9, 8), ("Tote", 49, 67.4, z, 0), ("SackPallet", 3.8, 77, z, 90), ("SackPallet", 9.4, 77.6, z, 85),
          ("Cabinets", 53.4, 33.5, z, -90), ("Compressor", 34, 77.4 - 74, z, 0), ("Workbench", 32, 79, z, 0), ("Locker", 40, 2, z, 180), ("Locker", 43, 2, z, 180), ("Eyewash", 26, 80, z, 0), ("Extinguisher", 0.05, 60, z + 3, 90), ("Barrel", 40, 40, z, 0), ("WallMedkit", 0.6, 20, z + 4.4, 90), ("Forklift", 34, 44, z, 150), ("ToolCart", 24, 30, z, 30))
    S.tip(q, "Barrel", 36, 36, z + 1.1, 50, "x", 90)
    W.lamps(q, [(a, c) for c in (14, 41, 68) for a in (27, 40)], 20, 0.4, 5, 90, top=27)
    S.debris(q, 4, (22, 4, 48, 78), n=30, size=(0.3, 1), z=z)


def lab(r):
    """x 128..204, y 116..150: laboratories below; the control room and the offices above."""
    q = r.to(128, 116)
    w, d = 76, 34
    b = S.Building(q, w, d, 14, 2, 11.4, seed=21, name="Laboratorio")
    b.door(1, "x", d, 38, 8, leaf="DoorWood", both=True).door(1, "y", 0, 17, swing=80).door(1, "x", 0, 60)
    for n in (1, 2):
        for x in (8, 20, 56, 68):
            b.window(n, "x", d, x, 9, 6, 3.6)
        b.window(n, "x", 0, 8, 9, 6, 3.6).window(n, "x", 0, 22, 9, 6, 3.6)
        b.window(n, "x", 0, 70, 6, 6, 3.6)
        b.window(n, "y", w, 26, 8, 6, 3.6)
    b.window(2, "x", d, 38, 10, 6, 3.6)
    # A corridor at y 14..20 from side to side; stairs at x 34..46 south; the hall at the north
    b.door(1, "x", 20, 14, swing=80).door(1, "x", 20, 62, swing=-75).door(1, "x", 14, 14, swing=70).door(1, "x", 14, 66, swing=80).gap(1, "x", 20, 38, 10, 9.6).gap(1, "x", 14, 40, 10, 9.6)
    b.door(2, "x", 20, 24, 8, leaf="DoorWhite", both=True).door(2, "x", 20, 62, swing=60).door(2, "x", 14, 14, swing=70).door(2, "x", 14, 66, swing=-80).gap(2, "x", 14, 40, 10, 9.6)
    b.breach(1, "y", w, 9, 9, 9)
    b.breach_mat = ("concrete_bad", "tile_old", "rubble")
    b.footing()
    hole = (33.6, 1, 48.4, 13.4)
    fall = [((56, 0.6, 75.4, 13.4), [(75.4, 0.6, False), (75.4, 13.4, True), (68, 13.4, True), (56, 4, False)])]
    b.outside("render_white", b.top + 2.2, "plaster_worn", plinth=("tile_floor", 3), coping="concrete_old", band="machine_blue")
    b.slab(2, holes=(hole,))
    b.flat_roof("gravel_dark", broken=fall)
    b.finish()
    for n in (1, 2):
        up = n == 2
        b.room(n, 0, 14, w, 20, "plaster_worn", "lino_dark", "ceiling_old", (5, 1))
        b.room(n, 0, 0, 33, 14, "tile_old" if not up else "plaster_green", "tile_floor" if not up else "carpet_old", "ceiling_old", (2, 1))
        b.room(n, 33, 0, 49, 14, "plaster_worn", "lino_dark", None if not up else "ceiling_old", (0, 0), floor_holes=(hole,) if up else ())
        b.room(n, 49, 0, w, 14, "tile_old" if not up else "plaster_green", "tile_floor" if not up else "carpet_old", "ceiling_old" if not up else None, (2, 1) if not up else (0, 0))
    b.room(1, 0, 20, 30, d, "tile_old", "tile_floor", "ceiling_old", (2, 1), dark=0.2)
    b.room(1, 30, 20, 46, d, "plaster_green", "lino", "ceiling_old", (1, 1), dark=0)
    b.room(1, 46, 20, w, d, "tile_old", "tile_floor", "ceiling_old", (2, 1))
    b.room(2, 0, 20, 48, d, "plaster_worn", "lino", "ceiling_old", (3, 1), dark=0.3)
    b.room(2, 48, 20, w, d, "plaster_green", "carpet_old", "ceiling_old", (2, 1))
    s = q.to(0, 0, F)
    parts.stairs(s.to(44.6, 12.6, 0.06, 180), 5.4, 7, 7.4, "smooth", rails=(True, False))
    s.box("concrete_old", 34, 1, 6.2, 48, 5.2, 7.06)
    parts.stairs(s.to(37.4, 5.2, 7, 0), 5.4, 7, 7.4, "smooth", rails=(True, False))
    parts.rail(q.to(0, 0, b.level(2)), [(41, 13.2), (48.2, 13.2)], 0)
    one, two = q.to(0, 0, F + 0.06), q.to(0, 0, b.level(2) + 0.06)
    # Two laboratories to the north, the store of samples and the showers to the south
    S.put(one, ("LabBench", 7, 33.4, 0, 0), ("LabBench", 23, 33.4, 0, 0), ("LabBench", 0.6, 26, 0, 90), ("FumeHood", 29.4, 27.1, 0, -90), ("Chair", 9, 28.6, 0, 30), ("Fridge", 26.6, 20.8, 0, 180), ("MedShelf", 7.7, 20.7, 0, 180), ("Chair", 20, 28, 0, -70),
          ("LabBench", 52, 33.4, 0, 0), ("LabBench", 69, 33.4, 0, 0), ("FumeHood", 46.7, 27, 0, 90), ("FumeHood", 75.4, 26.6, 0, -90), ("LabBench", 53, 20.6, 0, 180), ("Chair", 57, 28, 0, 100), ("InstrumentCart", 64, 27, 0, 30), ("MedShelf", 71, 20.7, 0, 180), ("Extinguisher", 58.6, 20.7, 3, 180),
          ("Bench", 32, 26.6, 0, 90), ("Plant", 44.4, 32.2, 0, 0), ("Sofa", 44.2, 26.2, 0, -90), ("Bin", 31.6, 32.4, 0, 0),
          ("GearShelf", 7, 0.7, 0, 180), ("MedShelf", 17, 0.7, 0, 180), ("GearShelf", 27, 0.7, 0, 180), ("Rack", 31, 8, 0, 90), ("DrumPallet", 4, 10.4, 0, 3), ("Tote", 26, 10.6, 0, 10),
          ("LockerBank", 56, 13.4, 0, 0), ("Shower", 52.2, 0.6, 0, 180), ("Shower", 57.6, 0.6, 0, 180), ("Shower", 63, 0.6, 0, 180), ("Locker", 72, 12, 0, 0), ("Eyewash", 24, 19.2, 0, 0), ("WallMedkit", 50, 14.6, 4.4, 180), ("Extinguisher", 6, 14.6, 3, 180))
    S.debris(one, 7, (64, 2, 75, 13), n=22, size=(0.4, 1.8))
    # The control room: consoles in a row before the diagram of the plant
    S.put(two, ("BigConsole", 8.6, 27, 0, 0), ("BigConsole", 22.6, 27, 0, 0), ("BigConsole", 40.2, 27, 0, 0), ("Armchair", 10.4, 23.4, 0, 170), ("Armchair", 24, 23.6, 0, 200), ("Chair", 41, 23.2, 0, 160), ("ServerRack", 2.6, 21 + 12.4, 0, 0), ("ServerRack", 5.8, 33.4, 0, 0), ("Extinguisher", 32, 20.48, 3, 180), ("Bookcase", 4.6, 21, 0, 180),
          ("ChiefDesk", 62, 28, 0, 0), ("Armchair", 62, 32, 0, 185), ("Bookcase", 52, 33.2, 0, 0), ("FilingCabinet", 74, 32.2, 0, -90), ("Sofa", 73.6, 26.2, 0, -90), ("Plant", 50, 22.4, 0, 0),
          ("OfficeDesk", 8, 7, 0, 90), ("Chair", 4.8, 7, 0, 100), ("OfficeDesk", 18, 7, 0, 88), ("Chair", 14.8, 6, 0, 60), ("OfficeDesk", 28, 6, 0, 93), ("FilingCabinet", 31, 12, 0, -90), ("FilingCabinet", 2.2, 2.4, 0, 90), ("Whiteboard", 22, 1.2, 0, 180),
          ("BarrackTable", 58, 8, 0, 0), ("VendingMachine", 51.6, 2.4, 0, 180), ("Fridge", 74.6, 4, 0, -90))
    S.debris(two, 9, (56, 1.5, 74, 12.6), n=24, size=(0.4, 1.8))
    m = two.to(20, 33.2, 2.8).ghost()  # The diagram
    m.box("machine_grey", -11, 0, 0, 11, 0.3, 7.4)
    for i, (a, c, d_, e) in enumerate(((-9, 1, -6, 6), (-4, 1, -2.6, 6.4), (0, 1, 2, 4), (4, 1, 8, 2.6))):
        m.box(("pipe_green", "pipe_red", "pipe_blue", "pipe_yellow")[i], a, -0.1, c, d_, 0, e)
    for i in range(3):
        m.box("paint_white", -9, -0.08, 1.8 + i * 1.7, 8, 0, 1.95 + i * 1.7)
    for i in range(10):
        m.rod("beige" if i % 3 else "enamel_off", (-8.6 + i * 1.9, -0.2, 6.8), (-8.6 + i * 1.9, 0, 6.8), 0.2, sides=8)
    W.letters(q, "MERIDIAN CHEMICAL", 38, d + 1.1, b.top - 2.3, 3.4, 180, "machine_blue", lost=(5,), fallen=(12,))


def tanks(r):
    """x 108..208, y 8..76. Four tanks in their basin; the one of the south east blew up."""
    x0, y0, x1, y1 = 108, 8, 208, 74
    r.box("slab", x0 - 1, y0 - 1, -0.6, x1 + 1, y1 + 1, 0.2)
    for a, c, holes in (((x0, y0), (x1, y0), [(62, 80, 0, 9)]), ((x1, y0), (x1, y1), [(10, 27, 0, 9)]), ((x1, y1), (x0, y1), ()), ((x0, y1), (x0, y0), ())):
        r.wall("concrete_old", a, c, 0.2, 5, 1.2, holes)
    for x in (150,):  # Steps over the wall
        parts.stairs(r.to(x, y1 + 7.6, 0, 180), 4, 5, 6.4, "deck", "machine_yellow", "open", rail_mat="machine_yellow")
        r.box("deck", x - 2, y1 - 1.4, 4.7, x + 2, y1 + 1.4, 5)
        parts.stairs(r.to(x, y1 - 7.6, 0.2), 4, 4.8, 6.4, "deck", "machine_yellow", "open", rail_mat="machine_yellow")
    W.tank(r, 127, 55, 14, 34, "tank_old", 0.2, words="MERIDIAN", yaw=140, band="machine_blue", ink="machine_blue")
    W.tank(r, 127, 24, 12.5, 28, "tank_grey", 0.2, words="C-2", yaw=200)
    W.tank(r, 163, 53, 12, 40, "tank_white", 0.2, words="C-3", yaw=90, top="dome")
    W.tank(r, 184, 26, 13, 24, z=0.2, burst=True, rail=False, ladder=False)
    W.tank(r, 191, 56, 8, 30, "tank_rust", 0.2, words="ACID", yaw=60)
    g = r.ghost()
    shapes.soot(g, 184, 26, 23, 0.24, seed=3)
    shapes.soot(g, 214, 22, 10, 0.05, seed=5)
    rng = np.random.default_rng(6)
    for i in range(11):  # Plates of its skin
        a, q = rng.uniform(0, 6.28), rng.uniform(15.4, 21)
        x, y = 184 + math.cos(a) * q, 26 + math.sin(a) * q
        if x0 + 2 < x < x1 + 6 and y0 + 2 < y < 42:
            shapes.slab_piece(g, rng, "rust_dark", x, y, 0.2, rng.uniform(3, 6), rng.uniform(2, 4), 0.2, None, False, 0)
    S.debris(r, 8, (166, 4, 212, 42), n=40, size=(0.3, 1.5), z=0.2, avoid=((171, 13, 197, 39),))
    g.pipe("lagging", [(141, 55, 2.4), (151.6, 55, 2.4)], 0.8, 10)
    g.pipe("pipe_green", [(139.8, 24, 2.4), (146, 24, 2.4), (146, 78, 2.4), (146, 84, 2.4), (146, 84, 15)], 0.7, 10)
    g.pipe("pipe_yellow", [(163, 65.4, 2.8), (163, 78, 2.8), (163, 84, 2.8), (163, 84, 15)], 0.6, 10)
    for x, m in ((146, "pipe_green"), (163, "pipe_yellow")):
        g.rod("concrete_old", (x, 78, 0), (x, 78, 2.1), 0.5, sides=8)


def yard(r):
    W.pipes(r, (12, 85), (206, 85), 21, gone=(6,), seed=5)
    g = r.ghost()
    for x, z, y in ((22, 14, 74), (42, 14, 74), (60, 16, 74)):  # From the rack to the columns and to the hall
        g.pipe("lagging", [(x, 85, 22.4), (x, y - 8, 22.4), (x, 61, 22.4)], 0.6, 8)
    for x, m in ((30, "pipe_green"), (52, "pipe_yellow"), (74, "lagging")):
        g.pipe(m, [(x, 85, 17.4), (x, 97.2, 17.4)], 0.55, 8)
    # Cooling: three cells with their fans
    for i in range(3):
        c = r.to(158 + i * 15, 97)
        c.box("concrete_old", 0, 0, -0.5, 14.6, 13, 2.6)
        for a in (0, 13.8):
            for d in (0, 12.2):
                c.box("girder_rust", a, d, 2.6, a + 0.8, d + 0.8, 8)
        c.box("sheet_zinc_old", 0, 0, 8, 14.6, 13, 17)
        h = c.ghost()
        for z in np.arange(8.6, 16.6, 1.2):
            h.box("steel_dark", 0.4, -0.15, z, 14.2, 0, z + 0.5)
            h.box("steel_dark", 0.4, 13, z, 14.2, 13.15, z + 0.5)
        h.lathe("tank_grey", 7.3, 6.5, [(5, 17), (5.6, 17), (5.2, 20), (5.0, 20), (5.0, 17)], 22)
        h.rod("steel_dark", (7.3, 6.5, 17), (7.3, 6.5, 18.9), 0.6, sides=10)
        for j in range(5):
            t = 2 * math.pi * j / 5 + i
            if (i, j) != (1, 2):
                h.beam("bed_steel", (7.3, 6.5, 18.6), (7.3 + math.cos(t) * 4.7, 6.5 + math.sin(t) * 4.7, 18.8), 1.1, 0.12)
        h.box("puddle", 0.6, 0.6, 2.6, 14, 12.4, 2.66)
    W.gate(r, 108, 163.6, 26, 180, back=0.6)
    W.board(r, "MERIDIAN CHEMICAL", 66, 160, 180, 34, 7, "DANGER   CORROSIVE", mat="machine_blue")
    machines.truck(r, "Tractor2", "TrailerTank", 104, 121, 0, 176, 5)
    S.put(r, ("DrumPallet", 14, 93.8, 0, 0), ("DrumPallet", 20, 92.4, 0, 8), ("Tote", 26, 92.2, 0, 0), ("Transformer", 210, 98, 0, 90), ("GasBottles", 211, 118, 0, 90), ("Skip", 100, 60, 0, 90), ("HardHat0", 96, 96, 0, 20), ("Car2", 118, 128, 0, 0), ("Wagon1", 118, 148, 0, 4))
    shapes.disc(g, "acid", 101, 80, 8, 0.05, 8, 0.6)
