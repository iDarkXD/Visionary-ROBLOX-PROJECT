"""Union Steel: the furnace where ore was melted, the hall of the ladles and the rolling mill, and the offices of its engineers. Its plot is 216 by 166."""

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


def build(k):
    machines.props(k.store)
    r = k.of("Acería").to(46, 26)
    hall(r)
    furnace(r.of("Alto horno"))
    offices(r.of("Acería oficinas"))
    yard(r.of("Acería patio"))


def hall(r):
    """x 8..158, y 12..80; its ridge along x."""
    q = W.across(r, 8, 12, 150, 68)
    b = S.Building(q, 68, 150, 42 - F, 1, seed=3, name="Nave")
    b.gate("y", 68, 24, 20, 18, 1.0).gate("y", 68, 112, 20, 18, 0.35, 1.4)  # South, to the road
    b.gate("x", 0, 34, 22, 20, 0.85)  # West
    b.gate("y", 0, 92, 20, 18, 0.6)  # North, to the ore
    b.gap(1, "x", 150, 20, 14, 12)  # East, where the iron came in
    b.door(1, "y", 68, 48).door(1, "y", 0, 40, swing=70).door(1, "x", 0, 10)
    for y in (10, 60, 76, 92, 136):
        b.window(1, "y", 68, y, 9, 7, 3)
    for y in (8, 24, 60, 74, 118, 136):
        b.window(1, "y", 0, y, 9, 7, 3)
    for y in range(8, 150, 15):
        for s in (0, 68):
            b.window(1, "y", s, y, 10, 6, 30, cols=4, rows=2)
    b.breach(1, "x", 0, 58, 13, 12)
    b.breach_mat = ("brick_bad", "brick_old", "rubble_brick")
    W.close(b, 15, 10, "brick_soot", "sheet_rust", 26, "brick_old", "floor_oil", "sheet_zinc_old", "sheet_rust", 3, holes=((48, 96, 17), (14, 30, 12)), girder="girder_rust", fallen=(6,), deep=4.2, seed=5)
    W.bridge_crane(q, 68, 1, 149, 28, 58, x=26, load=10)
    W.bridge_crane(q, 68, 1, 149, 28, 128, x=40, load=17, rails=False, girder="machine_orange")
    z = F
    # The ladle under its crane, that lost what it had
    ladle(q.to(26, 58, z + 3.9))
    for x in (22.5, 29.5):
        q.box("concrete_dark", x - 1.4, 54, z, x + 1.4, 62, z + 4.6)
    shapes.disc(q.ghost(), "slag", 26, 64, 9, z + 0.05, 4, 0.5)
    S.mound(q, 6, 31, 68, 4.4, 1.6, "slag", z)
    # Converter: a pear that tips, between two towers
    c = q.to(20, 128, z)
    for s in (-1, 1):
        c.box("concrete_dark", s * 10 - 2, -3.5, 0, s * 10 + 2, 3.5, 15)
        c.ghost().rod("iron_old", (s * 7, 0, 13), (s * 12.4, 0, 13), 1.4, sides=14)
        c.ghost().box("machine_grey", s * 10 - 2.4, -2.2, 11.4, s * 10 + 2.4, 2.2, 14.8)
    t = np.eye(4)
    a = math.radians(38)
    t[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    t[2, 3] = 13
    p = c.tilt(t).ghost()
    p.lathe("furnace", 0, 0, [(0, -8), (3.6, -7.6), (6.2, -5), (7, -1), (7, 3), (3.6, 9), (2.6, 9), (5.8, 3), (5.8, -2), (0, -5)], 24)
    p.lathe("iron_old", 0, 0, [(7.05, -1.2), (7.7, -1.2), (7.7, 1.2), (7.05, 1.2)], 24)
    c.collide(-7, -6, 6, 7, 6, 20)
    shapes.disc(c.ghost(), "soot", 0, 6, 12, 0.05, 9, 0.4)
    W.deck(q, 3.6, 108, 12.6, 142, 15.3 + z, rails="ENS", stair=("S", 6.6, 22, 4.4), foot=z, girder="machine_yellow")
    # Rolling mill: stands in line, with their rollers between them
    x = 50
    for i, y in enumerate((44, 66, 88)):
        stand(q.to(x, y, z), i)
    for y in (22, 55, 77, 108, 128):
        if y in (55, 77):
            q.put("Rollers20", x, y, z, 90, 0.55)
        else:
            q.put("Rollers20", x, y, z, 90)
    g = q.ghost()
    g.box("rust", x - 1.3, 14, z + 2.62, x + 1.3, 98, z + 2.95)
    g.beam("rust", (x, 98, z + 2.8), (x - 1.5, 116, z + 2.8), 2.6, 0.33)
    for y in (38, 60, 82):  # Their motors
        q.put("Compressor", 61, y + 6, z, 90)
    # What was made
    S.put(q, *[("Coil", 6 + (i % 2) * 6, 8 + (i // 2) * 5.4, z, 0) for i in range(6)], ("Coil", 9, 10.6, z + 4.6, 0), ("Billets", 44, 7, z, 0))
    S.put(q, ("Cabinets", 67.4, 24.4, z, -90), ("Cabinets", 67.4, 37.4, z, -90), ("CabinetOpen", 67.4, 130, z, -90), ("Workbench", 65.4, 142.4, z, -90), ("Locker", 66.3, 70, z, -90), ("Locker", 66.3, 73, z, -90), ("ToolCart", 60, 134, z, 20), ("Welder", 57, 142, z, 200), ("GasBottles", 64, 13.6, z, 90), ("Extinguisher", 67.4, 44, z + 3, -90), ("WallMedkit", 67.4, 51.6, z + 4.4, -90), ("Skip", 40, 142, z, 6), ("Barrel", 64, 4, z, 0), ("Barrel", 61.4, 4.2, z, 40), ("Barrel", 64.4, 6.7, z, 80), ("HandTruck", 38, 22, z, 70), ("WoodenCrate", 4.4, 104, z, 85), ("WoodenCrate", 4.2, 146, z, 5))
    W.lamps(q, [(a, c) for c in (20, 50, 80, 110, 140) for a in (17, 51)], 24, 0.35, 2, 90, top=38)
    # Control room of the mill, over the floor, in the north east
    W.deck(q, 3, 60, 15, 80, 13 + z, "deck", "E", ("N", 9, 18, 4.4), foot=z, gaps=())
    d = q.to(0, 0, 13 + z)
    for a, c, holes in (((3, 60), (15, 60), [(3, 9, 3, 7)]), ((15, 60), (15, 80), [(2, 18, 3, 7.4)]), ((15, 80), (3, 80), [(3, 8.6, 0, 8.6)]),):
        d.wall("insulated_old", a, c, 0, 10, 0.4, holes)
    d.box("insulated_old", 2.6, 59.6, 10, 15.4, 80.4, 10.4)
    S.glazing(d.to(15, 70, 3, 90), 16, 4.4, 1, 8, 5, 1)
    S.glazing(d.to(9, 60, 3), 6, 4, 2, 4, 2, 1)
    S.put(d, ("Console", 12.6, 70, 0, 90), ("Chair", 8.4, 71, 0, 70), ("Locker", 4.4, 62.4, 0, -90 + 180), ("FilingCabinet", 4.6, 66, 0, 90), ("PanelLamp", 9, 70, 10, 0))
    shapes.soot(q.ghost(), 48, 96, 13, z + 0.03)
    S.debris(q, 3, (4, 4, 64, 146), n=60, size=(0.3, 1.4), z=z, avoid=((38, 14, 58, 130),))


def ladle(c):
    g = c.ghost()
    g.lathe("furnace", 0, 0, [(0, 0), (3.4, 0), (4.2, 8), (4.6, 8), (4.6, 8.6), (3.6, 8.6), (3.0, 1.2), (0, 1.2)], 22)
    for z in (2.4, 5.6):
        g.lathe("iron_old", 0, 0, [(3.4 + z * 0.1, z), (4.0 + z * 0.1, z), (4.0 + z * 0.1, z + 0.6), (3.4 + z * 0.1, z + 0.6)], 22)
    for s in (-1, 1):
        g.rod("iron_old", (s * 3.6, 0, 5.6), (s * 5.6, 0, 5.6), 0.7, sides=12)
        g.box("iron_old", s * 5.2 - 0.25, -0.7, 5, s * 5.2 + 0.25, 0.7, 13.4)
    g.box("iron_old", -5.6, -0.8, 13, 5.6, 0.8, 14.2)
    c.collide(-3.6, -3.6, 0, 3.6, 3.6, 8.6)


def stand(c, i):
    """A frame with its rollers. The steel goes along y through it."""
    g = c.ghost()
    for s in (-1, 1):
        g.box("machine_green", s * 4.4 - 1.1, -3, 0, s * 4.4 + 1.1, -1.4, 15)
        g.box("machine_green", s * 4.4 - 1.1, 1.4, 0, s * 4.4 + 1.1, 3, 15)
        g.box("machine_green", s * 4.4 - 1.1, -3, 13, s * 4.4 + 1.1, 3, 16, 0.2)
        g.box("machine_green", s * 4.4 - 1.1, -3, 0, s * 4.4 + 1.1, 3, 1)
        g.rod("bright", (s * 4.4, 0, 11.4), (s * 4.4, 0, 13), 0.7, sides=12)
        c.collide(s * 4.4 - 1.1, -3, 0, s * 4.4 + 1.1, 3, 16)
    for z, r in ((1.7, 0.9), (3.7, 0.75), (5.9, 1.4), (9.2, 1.7)):
        g.rod("bed_steel", (-4.6, 0, z), (4.6, 0, z), r, sides=18)
    g.rod("machine_grey", (4.6, 0, 1.7), (8.4, 0, 1.7), 0.5, sides=10)
    c.collide(-4, -1.6, 0, 4, 1.6, 11)
    g.box("machine_yellow", -5.5, -3.4, 16, 5.5, 3.4, 16.4)


def furnace(r):
    """The blast furnace at 186, 108; three stoves at its north, the hall where it was tapped at its south and the ramp of its skips from the ore."""
    c = r.to(186, 104)
    g = c.ghost()
    c.box("concrete_dark", -15, -15, -1, 15, 15, 3)
    g.lathe("furnace", 0, 0, [(0, 3), (9.4, 3), (9.4, 14), (11.6, 24), (11.6, 28), (7.4, 60), (7.4, 66), (3.2, 74), (3.2, 80), (0, 80)], 32)
    for z, q in ((8, 9.5), (13, 9.5), (24.4, 11.7), (27.4, 11.7), (36, 10.45), (44, 9.45), (52, 8.45), (60, 7.5), (66, 7.5)):
        g.lathe("iron_old", 0, 0, [(q - 0.1, z), (q + 0.5, z), (q + 0.5, z + 0.8), (q - 0.1, z + 0.8)], 32)
    for a in range(0, 90, 30):
        for w, z0, z1 in ((9.6, 3, 24), (11.4, 24, 32), (9.6, 32, 46), (7.6, 46, 74)):
            s, e = w * math.cos(math.radians(15)), w * math.sin(math.radians(15))
            c.collide(-s, -e, z0, s, e, z1, kit.turn(a, (0, 0, 0)))
            c.collide(-e, -s, z0, e, s, z1, kit.turn(a, (0, 0, 0)))
    # The hot air: a ring with what blows from it
    n = 24
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        g.rod("rust_red", (math.cos(a) * 14, math.sin(a) * 14, 19), (math.cos(b) * 14, math.sin(b) * 14, 19), 1.3, sides=10, caps=False)
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12
        d = np.array([math.cos(a), math.sin(a), 0])
        g.pipe("iron_old", [d * 13.6 + (0, 0, 18), d * 13 + (0, 0, 13.6), d * 9.2 + (0, 0, 12.6)], 0.45, 7)
    # Its tower: four legs and decks
    for z in (32, 46, 62, 78):
        for a, b, p, q in ((-13.5, -13.5, 13.5, -8.6 if z < 60 else -7.8), (-13.5, 8.6 if z < 60 else 7.8, 13.5, 13.5)):
            c.box("deck_rust", a, b, z - 0.3, p, q, z)
        for s in (-1, 1):
            i = 11.7 if z < 40 else 10.4 if z < 50 else 8.6
            c.box("deck_rust", s * i, -8.7, z - 0.3, s * 13.5, 8.7, z)
        for s in (-1, 1):
            g.box("girder_rust", -13.5, s * 13.5 - 0.5, z - 1.8, 13.5, s * 13.5 + 0.5, z - 0.3)
            g.box("girder_rust", s * 13.5 - 0.5, -13.5, z - 1.8, s * 13.5 + 0.5, 13.5, z - 0.3)
        parts.rail(c, [(-13.4, -13.4), (13.4, -13.4), (13.4, 13.4), (4 if z == 78 else -13.4, 13.4)], z, mat="machine_yellow")
        parts.rail(c, [(-13.4, 13.4), (-13.4, -13.4)], z, mat="machine_yellow")
    for a in (-13.5, 13.5):
        for b in (-13.5, 13.5):
            g.steel("girder_rust", (a, b, 3), (a, b, 92), 1.6, 1.6, up=(1, 0, 0))
            c.collide(a - 0.8, b - 0.8, 3, a + 0.8, b + 0.8, 92)
    for i, (z0, z1) in enumerate(((32, 46), (46, 62), (62, 78), (78, 92))):
        for s in (-1, 1):
            p, q = (-13.5, 13.5) if i % 2 else (13.5, -13.5)
            g.beam("girder_rust", (p, s * 13.5, z0), (q, s * 13.5, z1 - 1), 0.6)
            g.beam("girder_rust", (s * 13.5, p, z0), (s * 13.5, q, z1 - 1), 0.6)
    for s in (-1, 1):
        g.box("girder_rust", -14, s * 13.5 - 0.6, 91, 14, s * 13.5 + 0.6, 92.6)
        g.box("girder_rust", s * 13.5 - 0.6, -14, 91, s * 13.5 + 0.6, 14, 92.6)
    # Stairs from deck to deck, on its east side
    z0 = 3
    for i, z in enumerate((17.5, 32, 46, 62, 78)):
        up = i % 2 == 0
        run = 16
        q = c.to(17, -8 if up else 8, z0, 0 if up else 180)
        parts.stairs(q, 4, z - z0, run, "deck", "machine_yellow", "open", rail_mat="machine_yellow")
        y = (8, 13.5) if up else (-13.5, -8)
        c.box("deck", 13.4, y[0], z - 0.3, 19.6, y[1], z)
        parts.rail(c, [(19.5, y[0]), (19.5, y[1])], z, mat="machine_yellow")
        parts.rail(c, [(13.5, y[1] if up else y[0]), (19.5, y[1] if up else y[0])], z, mat="machine_yellow")
        for x in (14, 19.4):
            g.box("machine_yellow", x - 0.3, (y[1] if up else y[0]) - 0.3, 0 if x > 15 else 3, x + 0.3, (y[1] if up else y[0]) + 0.3, z)
        z0 = z
    # Its gases: four pipes that go up, join and fall to the catcher of dust
    for a in (-1, 1):
        for b in (-1, 1):
            g.pipe("tank_rust", [(a * 4.6, b * 4.6, 68), (a * 6.4, b * 6.4, 84), (a * 6.4, b * 6.4, 98), (0, b * 6.4, 104)], 1.5, 12)
    g.pipe("tank_rust", [(0, -6.4, 104), (0, 6.4, 104), (0, 34, 58)], 2.0, 14)
    d = c.to(0, 34)
    d.ghost().lathe("tank_rust", 0, 0, [(0, 16), (1.4, 16), (7, 28), (7, 50), (2.2, 58), (0, 58)], 24)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        d.box("girder_rust", math.cos(a) * 6 - 0.6, math.sin(a) * 6 - 0.6, 0, math.cos(a) * 6 + 0.6, math.sin(a) * 6 + 0.6, 29)
    d.collide(-6, -6, 26, 6, 6, 54)
    # Three stoves in a row at the west, with their domes: they heated the air
    for i in range(3):
        s = r.to(150, 98 + i * 19)
        h = 62
        s.ghost().lathe("tank_rust" if i != 1 else "rust_dark", 0, 0, [(7, 0), (7, h * 0.33), (7.2, h * 0.33), (7.2, h * 0.33 + 0.6), (7, h * 0.33 + 0.6), (7, h * 0.66), (7.2, h * 0.66), (7.2, h * 0.66 + 0.6), (7, h * 0.66 + 0.6), (7, h - 7), (6.2, h - 3.2), (4, h - 0.8), (0, h)], 26)
        s.drum("concrete_dark", 0, 0, -0.5, 8.4, 2, 26, solid=False)
        s.collide(-5.6, -5.6, 0, 5.6, 5.6, h - 3)
        s.ghost().rod("iron_old", (7, 0, 8), (9.4, 0, 8), 1.6, sides=14)
        g2 = r.ghost()
        g2.pipe("rust_red", [(159, 98 + i * 19, 8), (162, 98 + i * 19, 8), (162, 98 + i * 19, 19)], 1.2, 10)
        parts.ladder(s.to(0, -7.8), 0, 0, 0, h - 8, cage=True)
    r.ghost().pipe("rust_red", [(162, 136, 19), (162, 104, 19), (172, 104, 19)], 1.5, 12)
    W.chimney(r, 150, 156, 5, 3.2, 128, "brick_soot", None, broken=16, seed=4)
    skips(r)
    cast(r)


def skips(r):
    """The ramp that took the ore up to the mouth of the furnace, from its pit at the north."""
    p, q = (208, 158, 1), (190, 112, 84)
    f, long = W.aim(r, p, q)
    g = f.ghost()
    for s in (-1, 1):
        g.box("girder_rust", 0, s * 3 - 0.35, -3.4, long, s * 3 + 0.35, -2.8)
        g.box("girder_rust", 0, s * 3 - 0.35, -0.6, long, s * 3 + 0.35, 0)
        g.box("rail_steel", 0, s * 1.7 - 0.15, 0, long, s * 1.7 + 0.15, 0.35)
        n = 14
        for i in range(n):
            a, b = long * i / n, long * (i + 1) / n
            g.beam("girder_rust", (a, s * 3, -3), (b, s * 3, -0.4) if i % 2 else (b, s * 3, -0.4), 0.35)
            g.beam("girder_rust", (b, s * 3, -3), (b, s * 3, -0.4), 0.3)
    for i in range(int(long / 3)):
        g.box("girder_rust", 1 + i * 3, -3, -0.5, 1.5 + i * 3, 3, -0.05)
    f.collide(0, -3.2, -3.4, long, 3.2, 0.2)
    t = f.to(long * 0.42, 0, 0.3)  # A skip that stopped half way
    h = t.ghost()
    h.box("rust", -4, -2, 1.0, 4, 2, 1.4)
    for s in (-1, 1):
        h.box("rust", -4, s * 2 - 0.15, 1, 4, s * 2 + 0.15, 5)
        for x in (-2.6, 2.6):
            h.rod("iron_old", (x, s * 1.5, 0.8), (x, s * 2, 0.8), 0.8, sides=12)
    h.box("rust", -4, -2, 1, -3.7, 2, 5)
    h.box("ore", -3.7, -1.85, 1.4, 3.6, 1.85, 4.2)
    for x, y, z in ((199, 135, 0),):  # What holds it half way
        top = 1 + 83 * (158 - y) / 46 - 4.4
        for s in (-3, 3):
            r.box("girder_rust", x + s - 0.6, y - 0.6, 0, x + s + 0.6, y + 0.6, top)
        for i in range(3):
            a, b = top * i / 3, top * (i + 1) / 3
            r.ghost().beam("girder_rust", (x - 3, y, a), (x + 3, y, b), 0.5)
            r.ghost().beam("girder_rust", (x + 3, y, a), (x - 3, y, b), 0.5)
    r.box("concrete_dark", 203.6, 155, -0.5, 213.6, 164, 2.6)


def cast(r):
    """The hall where the iron ran by its channels to the ladle: open to the hall of the west."""
    x0, y0, x1, y1 = 160, 58, 212, 89
    g = r.ghost()
    r.box("brick_fire", x0, y0, -0.5, x1, y1, 3)
    S.posts(r, [(x0 + 1.5, y0 + 1.5), (x0 + 17, y0 + 1.5), (x1 - 17, y0 + 1.5), (x1 - 1.5, y0 + 1.5), (x0 + 1.5, y1 - 1.5), (x1 - 1.5, y1 - 1.5)], 30, "girder_rust", 3, guard=False)
    q = W.across(r, x0, y0, x1 - x0, y1 - y0)
    S.trusses(q, y1 - y0, x1 - x0, 30, 7, 4, "girder_rust", 2.4, False, 3, purlins=2, panels=3)
    lost, hang = W.wounds(y1 - y0, x1 - x0, 30, 5, 2, ((10, 30, 10),), 3)
    S.gable(q, y1 - y0, x1 - x0, 30, 7, 5, 2, "sheet_rust", "sheet_zinc_old", lost=lost, hanging=hang, seed=8, end="sheet_rust")
    # The channels: from the mouth of the furnace, at the north
    glow = "slag"
    for a, b in (((186, 89), (186, 74)), ((186, 74), (164, 74)), ((186, 80), (202, 70)), ((202, 70), (202, 60))):
        d = math.dist(a, b)
        t = r.to(a[0], a[1], 3, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))).ghost()
        t.box(glow, 0, -0.9, 0, d, 0.9, 0.14)
        for s in (-1, 1):
            t.box("brick_soot", -0.6, s * 1.4 - 0.5, 0, d + 0.6, s * 1.4 + 0.5, 0.75)
    S.mound(r, 12, 207, 63, 4, 2.6, "slag", 3)
    ladle(r.to(166.4, 62.6, 3))
    parts.stairs(r.to(174, 48, 0), 8, 3, 10, "concrete_old", rails=(True, True))
    S.put(r, ("Skip", 206, 82, 3, 90), ("Extinguisher", 161.2, 88, 6, 90))
    c = r.to(193, 86, 3)  # The drill that opened it
    c.box("machine_grey", -1.4, -1.4, 0, 1.4, 1.4, 5)
    c.ghost().beam("machine_yellow", (0, 0, 5.4), (-6, 3.4, 5.4), 1.2, 1.6)
    c.ghost().rod("bed_steel", (-6, 3.4, 5.2), (-7.6, 6.4, 4.2), 0.35, sides=8)


def offices(r):
    """Two floors at 168..212, 10..44."""
    q = r.to(166, 8)
    b = S.Building(q, 44, 34, 14, 2, 11.4, seed=8, name="Oficinas")
    b.door(1, "x", 0, 22, 8, leaf="DoorWood", both=True).door(1, "x", 34, 8, swing=-85)
    for n in (1, 2):
        for x in (7, 14, 30, 37):
            b.window(n, "x", 0, x, 5, 6, 3.4)
        for x in (20, 28, 37):
            b.window(n, "x", 34, x, 5, 6, 3.4)
        for y in (8, 26):
            b.window(n, "y", 44, y, 6, 6, 3.4)
            b.window(n, "y", 0, y, 6, 6, 3.4)
    b.window(2, "x", 0, 22, 6, 6, 3.4)
    # Inside: a corridor along x at 15..21
    for n in (1, 2):
        b.door(n, "x", 14, 9, swing=80).door(n, "x", 14, 34, swing=-70).door(n, "x", 21, 33, swing=60)
    b.gap(1, "x", 21, 8, 13, 10).gap(2, "x", 21, 8, 13, 10)
    b.footing()
    fall = [((26, 21.6, 43.4, 33.4), [(43.4, 21.6, False), (43.4, 26, True), (38, 33.4, False)])]
    b.outside("brick_old", b.top + 2.4, "plaster_old", coping="concrete_old", band="brick_soot")
    hole = (1, 22, 15, 33.4)
    b.slab(2, holes=(hole,))
    b.flat_roof("gravel_dark", broken=fall)
    b.finish()
    for n in (1, 2):
        c = (hole,) if n == 1 else ()
        f = (hole,) if n == 2 else ()
        b.room(n, 0, 0, 18, 14, "plaster_old", "lino", "ceiling_old", (2, 1))
        b.room(n, 18, 0, 44, 14, "plaster_green", "lino", "ceiling_old", (2, 1))
        b.room(n, 0, 14, 44, 21, "plaster_worn", "lino_dark", "ceiling_old", (3, 1))
        b.room(n, 0, 21, 16, 34, "plaster_worn", "lino_dark", None if n == 1 else "ceiling_old", (0, 0), floor_holes=f)
        b.room(n, 16, 21, 44, 34, "plaster_old", "tile_floor" if n == 1 else "carpet_old", "ceiling_old" if n == 1 else None, (2, 1) if n == 1 else (0, 0))
    s = q.to(0, 0, F)
    # The stairs turn back at a landing against the north wall
    parts.stairs(s.to(4.4, 22.4, 0.06), 5.4, 7, 7, "smooth", rails=(False, True))
    s.box("concrete_old", 1, 29.3, 6.2, 15, 33.4, 7.06)
    parts.stairs(s.to(11.6, 29.4, 7, 180), 5.4, 7, 7.4, "smooth", rails=(False, True))
    parts.rail(q.to(0, 0, b.level(2)), [(1, 21.9), (8.6, 21.9)], 0)
    one, two = q.to(0, 0, F + 0.06), q.to(0, 0, b.level(2) + 0.06)
    S.put(one, ("OfficeDesk", 12, 8.8, 0, 90), ("Chair", 15.2, 9, 0, -80), ("Bench", 5.6, 2.8, 0, 180), ("Plant", 2.4, 11.6, 0, 0), ("OfficeDesk", 25, 9, 0, 4), ("Chair", 25.6, 12.5, 0, 20), ("OfficeDesk", 38, 8.6, 0, -3), ("Chair", 38, 12, 0, 190), ("FilingCabinet", 42, 3, 0, -90), ("FilingCabinet", 42, 5.6, 0, -90), ("Whiteboard", 20, 13.2, 0, 0),
          ("Locker", 18, 32, 0, 0), ("Locker", 21, 32, 0, 0), ("Locker", 24, 32, 0, 0), ("Bench", 24, 27, 0, 0), ("Sinks", 38.2, 33.5, 0, 0), ("Locker", 42, 23, 0, -90), ("WallMedkit", 24, 14.6, 4.4, 180))
    two.put("MeetingTable", 31, 6.2, 0, 0, 0.7)
    S.put(two, ("Chair", 40.2, 6.4, 0, 260), ("Chair", 31, 2.4, 0, -10), ("Chair", 21.6, 6, 0, 95), ("ChiefDesk", 9, 6, 0, 0), ("Armchair", 9, 10, 0, 190), ("Bookcase", 2.2, 7, 0, 90), ("OfficeDesk", 23, 27.6, 0, 88), ("Chair", 20, 27, 0, 80), ("Bookcase", 21, 22.4, 0, 180), ("FilingCabinet", 17.8, 32, 0, 0))
    S.debris(two, 5, (28, 22.6, 43, 33), n=26, size=(0.5, 2))
    W.letters(q, "UNION STEEL", 22, -1.1, b.top - 2.4, 3.6, lost=(8,), fallen=(3,))


def yard(r):
    """Ore, coal and limestone at the north west, with walls between them; and what is by the gate."""
    for x, m, h, s in ((26, "ore", 13, 1), (62, "coal", 11, 2), (98, "limestone", 9, 3)):
        for a in (x - 18, x + 18):
            r.box("concrete_bad", a - 0.8, 122, -0.5, a + 0.8, 162 if a < 116 else 146, 9)
        r.box("concrete_bad", x - 18, 160.4, -0.5, x + (18 if x < 98 else 8), 162, 9)
        W.heap(r, m, x, 143, 13, h, s, 1.1)
    machines.truck(r, "Tractor0", "TrailerTip", 122, 104, 0, 96, 6)
    S.put(r, ("Coil", 14, 88, 0, 20), ("Coil", 21, 87, 0, -4), ("Skip", 60, 90, 0, 3), ("Transformer", 172, 152, 0, 90), ("Billets", 30, 92, 0, 2), ("Forklift", 122, 87.4, 0, 90), ("PipeStack", 34, 98.8, 0, 2), ("Barrier", 163.4, 47, 0, 80))
    W.board(r, "UNION STEEL", 82, 5.4, 0, 30, 7, "GATE 1", mat="machine_red")
