"""What is between the buildings: the ground, the vehicles that nobody came back for, the generator, the field of dishes and the lamps."""

import math

import numpy as np

import antenna
import base
import grounds
import kit
import parts
import plan as P
import rooms
import shapes
import shell


def paving(k):
    """Asphalt from the gate to the main building, and concrete before the barracks and the garages."""
    g = k.of("Suelo del patio")
    flat = lambda mat, x0, y0, x1, y1, z=0.1: g.box(mat, x0, y0, -0.9, x1, y1, z)
    flat("asphalt", -16, -P.Y + 1, 16, -46)
    flat("asphalt", -60, -46, 66, 22)
    flat("asphalt", -176, -46, -60, -24)
    flat("asphalt", 66, -46, 176, -22)
    flat("asphalt", 94, -22, 110, 35)
    flat("asphalt", -152, -24, -60, 8, 0.1)
    flat("slab", -172, -61, -41, -46, 0.14)
    flat("slab", 32, -63, 172, -46, 0.14)
    flat("slab", -96, 22, -72, 25.6, 0.14)
    flat("asphalt", -12, 22, 66, 134, 0.1)
    q = g.ghost()
    for x in range(8):  # Places to park before the main building
        a = -150 + x * 11.4
        parts.line(q, "paint_white", (a, -10), (a, 8), 0.4, 0.11)
    parts.dashed(q, "paint_yellow", (0, -P.Y + 6), (0, -48), 0.5, 6, 6, 0.11)
    shell.blanket(g.to(0, 0, 0.1), (-60, -46, 66, 22), 81, 0.75, 0.42, ((-60, -46, -52, 22), (56, -46, 66, 22)), 5)
    shell.blanket(g.to(0, 0, 0.1), (-176, -46, -61, 8), 83, 0.7, 0.42, ((-176, -46, -170, 8), (-176, -24, -150, 8)), 5)
    shell.blanket(g.to(0, 0, 0.1), (68, -46, 176, -22), 85, 0.8, 0.4, (), 5)
    shell.blanket(g.to(0, 0, 0.1), (-12, 24, 66, 134), 87, 1.0, 0.25, ((-12, 24, 6, 134),), 5)
    shell.blanket(g.to(0, 0, 0.1), (-15, -P.Y + 3, 15, -48), 89, 0.6, 0.42, (), 4)


def capped(k, name, x, y, yaw, top, size, z=0.1):
    """A car that has been there all the winter: with snow on its roof and its bonnet."""
    c = k.to(x, y, z, yaw)
    c.put(name, 0, 0, 0, 0)
    w, y0, y1 = size
    n = 8
    rng = np.random.default_rng(int(abs(x) * 3))
    for (a, b, h, m) in ((y0, y1, top, w), ):
        rings = []
        for f, u in ((1, 0), (0.93, 0.35), (0.7, 0.6)):
            rings.append([(math.copysign(m * f, math.cos(t)) * min(1, abs(math.cos(t)) * 1.35), (a + b) / 2 + (b - a) / 2 * f * max(-1, min(1, math.sin(t) * 1.35)), h + u * rng.uniform(0.9, 1.1)) for t in np.arange(4 * n) * math.pi / 2 / n])
        c.ghost().loft("snow", rings)


def vehicles(k):
    v = k.of("Vehículos")
    store = k.store
    base.lib.load(store, "Van_0", "Van_1", "Truck_2", "Truck_4", "Truck_0", "Escort_1")
    # The truck that tore the gate and stopped against the island
    v.put("Truck_4", 7.4, -92, 0.1, 170)
    v.put("Van_0", 34, 6, 0.1, 64)
    v.put("Truck_0", -34, -30, 0.1, 96)
    for name, i, t in (("Car0", 0, 4), ("Wagon0", 1, -3), ("Car4", 3, 176), ("Car1", 5, 2), ("Pickup0", 6, 178)):
        capped(v, name, -150 + (i + 0.5) * 11.4, -0.6, t, 5.55 if name != "Pickup0" else 5.6, (2.7, -2.4, 4.2) if t < 90 else (2.7, -2.4, 4.2))
    burnt = base.vehicles.charred(store, "Car2")
    v.put(burnt, 122, -34, 0.1, 74)
    shapes.soot(v, 122, -34, 11, 0.13, seed=2)
    v.put("Truck_2", 24, 116, 0.1, 6)


def island(k):
    """In the middle of the yard: a low wall with a pole, and a cloth without emblem that the wind tore."""
    c = k.of("Patio").to(0, -16)
    g = c.ghost()
    c.lathe("wall_old", 0, 0, [(9, 0), (9, 2.2), (8, 2.2), (8, 1.4), (0, 1.4)], 24)
    c.collide(-8, -8, 0, 8, 8, 1.6)
    for a in range(0, 180, 45):
        c.to(0, 0, 0, a).collide(-9, -3.6, 0, 9, 3.6, 2.2)
    g.rod("snow", (0, 0, 1.4), (0, 0, 2.0), 7.9, 7.0, 20)
    g.rod("wall_old", (0, 0, 1.4), (0, 0, 3.2), 1.6, sides=8)
    g.rod("steel_light", (0, 0, 3.2), (0, 0, 40), 0.36, 0.2, 10)
    g.ball("brass", 0, 0, 40.2, 0.45, 10, 6)
    c.collide(-1, -1, 1.4, 1, 1, 40)
    pts, n = [], 9
    for i in range(n + 1):
        x = 0.3 + i * 1.3
        for z in (38.6, 34.8 + (i % 2) * 0.7, 31.4 + (i % 3) * 0.9 + (2.2 if i > 6 else 0)):
            pts.append((x, math.sin(i * 0.9) * 0.6, z - i * 0.22))
    faces = [(3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3, 3 * i + j) for i in range(n) for j in range(2) if (i, j) != (7, 1)]
    g.mesh("cladding", pts, faces + [f[::-1] for f in faces])
    for x, y, t in ((-6, 2, 0), (3, 6, 60), (5, -4, 20)):
        c.put("Shrub", x, y, 1.6, t)


def lamps(k):
    s = k.of("Luces del patio")
    for x, y, t in ((-22, -52, 180), (24, -52, 180), (-60, 14, 0), (62, 14, 0), (-120, -48, 180), (118, -20, 0)):
        s.put("StreetLamp", x, y, 0, t)
    s.put("FloodMast", 70, 24, 0, 0)
    s.put("FloodMast", -166, 16, 0, 0)


def generator(k):
    """The generator of the station: the game asks for it before it lets a drop be called."""
    c = k.of("Generador").to(153, -8)
    g = c.ghost()
    c.box("slab", -18, -11, -1, 18, 12, 0.5)
    c.put("Generator", -2, 1, 0.5, 0)
    c.mark("Generator", -2, -5.4, 0.5, 0, needs="Radio")
    for x, some in ((-16.5, (-9.6, 10.6)), (0, (10.6,)), (16.5, (-9.6, 10.6))):
        for y in some:
            c.box("steel_yellow", x - 0.4, y - 0.4, 0.5, x + 0.4, y + 0.4, 17 if y > 0 else 18.6)
    for x in (-16.5, 0, 16.5):
        g.beam("steel_grey", (x, -11.4, 18.9), (x, 12.2, 16.95), 0.5, 0.8)
    g.wavy("roof_sheet", -18.4, 18.4, -11.8, 12.6, lambda x: 19.3, 1.8, 0.3, 0.14, rise=-2.0)
    c.collide(-18, -11.6, 17, 18, 12.4, 18.6)
    g.mesh("snow", [(-18, -11.4, 19.55), (18, -11.4, 19.55), (18, 12.2, 17.65), (-18, 12.2, 17.65), (-17.4, -10.8, 20.4), (17.4, -10.8, 20.4), (17.4, 11.6, 18.5), (-17.4, 11.6, 18.5)], kit.BOX)
    antenna.icicles(g, 91, (-18, 12.6), (18, 12.6), 17.3, 18, (0.5, 2.0))
    parts.sign(c, "STATION GENERATOR", 0, -11.45, 17.4, 16, 1.9, 0, "steel_yellow", "paint_black")
    parts.sign(c, "BRING FUEL\nTO START IT", -16.4, -10.02, 7.4, 5.4, 2.4, 0, "steel_yellow", "paint_black")
    c.put("FuelPump", 15.4, -6.4, 0.5, 0)
    for x, y, t in ((-15, -6.8, 0), (-15, -4.4, 40)):
        c.put("Barrel", x, y, 0.5, t)
    c.put("Jerrycan", -12.4, -7.4, 0.5, 30)
    c.put("Jerrycan", -11, -7.8, 0.5, 100)
    c.put("Conduit", 13.6, 11.2, 0.6, 180)
    c.box("wall_old", 11.8, 10.2, 0.5, 15.4, 11.2, 9)
    # A lying tank, on two feet, behind it
    t = c.to(0, 21)
    for x in (-7, 7):
        t.box("wall_old", x - 1, -3.6, -0.5, x + 1, 3.6, 3.4)
    q = t.ghost()
    q.rod("tank_plate", (-11, 0, 6.4), (11, 0, 6.4), 4.2, sides=24)
    for x in (-11, -5, 5, 11):
        q.rod("steel_light", (x - 0.2, 0, 6.4), (x + 0.2, 0, 6.4), 4.35, sides=24)
    q.box("snow", -10.4, -1.8, 10.3, 10.4, 1.8, 11, 0.3)
    t.collide(-11, -3.4, 2.4, 11, 3.4, 10.4)
    parts.sign(t, "DIESEL", 0, -4.2, 6.4, 8, 2.4, 0, "steel_red", "paint_white")
    q.pipe("steel_red", [(-9, 0, 2.3), (-9, 0, 1.2), (-9, -8.2, 1.2), (-9, -8.2, 0.9)], 0.3, 8)
    q.pipe("steel_red", [(-9, -8.2, 1.0), (-9, -14.4, 1.0)], 0.3, 8)
    # Along the wall the cables go to the main net
    grounds.fence(k.of("Generador"), [(134, 24), (134, 4)], None)


def dishes(k):
    """The field of the dishes, in the north east; one of them fell."""
    f = k.of("Campo de antenas")
    base.lib.load(k.store, "Dish_0", "Dish_1", "Dish_3")
    for name, x, y, t, r in (("Dish_3", 154, 118, 196, 11), ("Dish_0", 154, 82, 170, 9)):
        f.box("wall_old", x - r, y - r, -1, x + r, y + r, 0.8)
        f.put(name, x, y, 0.8, t)
        for s in (-1, 1):
            f.ghost().rod("steel_yellow", (x + s * (r - 1), y - r + 1, 0.8), (x + s * (r - 1), y - r + 1, 4), 0.3, sides=8)
    f.box("wall_old", 146, 40, -1, 162, 56, 0.8)
    rooms.tip(f, "Dish_1", 154, 47, 4.2, 100, "x", 63)
    f.box("angle_rust", 151, 45, 0.8, 157, 51, 2.2)
    # Its cables, in a channel with its covers, to the hut
    q = f.ghost()
    q.box("steel_dark", 141, 44, -0.2, 143, 122, 0.18)
    for i in range(26):
        if i in (7, 8, 15):
            continue
        q.box("coping", 140.8, 44.2 + i * 3, 0.16, 143.2, 47 + i * 3, 0.42)
    for y in (118, 82, 48):
        q.box("steel_dark", 143, y - 0.6, 0, 147, y + 0.6, 0.3)
    antenna.snow(f, 92, [(150, 100, 9, 5, 0), (166, 64, 7, 8, 0), (146, 62, 6, 4, 0), (166, 100, 6, 7, 0)])


def back(k):
    """North of the yard, behind: containers, a tank of water and what was thrown away."""
    b = k.of("Patio trasero")
    b.put("Container0", 52, 122, 0.1, 0)
    b.put("Container1", 52, 111.6, 0.1, 2)
    b.put("Container2", 51, 121.6, 9, -3)
    grounds.tank(b, 40, 88, 9, 17)
    b.put("CratePile", 2, 126, 0.1, 10)
    b.put("CratePile", -3.6, 126.4, 0.1, 80)
    rooms.put(b, ("WoodenCrate", 6.6, 128, 0.1, 4), ("MilitaryCrate", 38, 121, 0.1, 90))
    b.put("Tyres", -6, 118, 0.1, 0)
    b.put("Tyres", -5.6, 113.4, 0.1, 50)
    b.put("Pallet", 60, 98, 0.1, 15)
    b.put("Pallet", 60.2, 98.2, 0.7, 40)
    antenna.snow(b, 93, [(-40, 124, 14, 7, 0), (-90, 126, 18, 6, 0), (-140, 122, 12, 8, 0), (20, 98, 6, 8, 0.1)])
    # A pine that fell over the wall of the north
    g = b.ghost()
    g.rod("bark", (-52, 152, 27), (-46, 112, 0.6), 1.5, 0.7, 10)
    rng = np.random.default_rng(5)
    p, q = np.array([-52, 152, 27.0]), np.array([-46, 112, 0.6])
    for i in range(34):
        t = rng.uniform(0.25, 0.97)
        at = p + (q - p) * t
        a = rng.uniform(0, 2 * math.pi)
        l = 2.4 + 4.6 * (1 - t) * rng.uniform(0.7, 1.2)
        end = at + np.array([math.cos(a) * l, -2.2, math.sin(a) * l * 0.9 - 0.6])
        if end[2] < 0.1:
            end[2] = 0.1
        g.rod("bark", at, end, 0.2, 0.05, 5)


def bridge(k):
    """The cables of the main building go to the hut, and from there to the pole."""
    b = k.of("Puente de cables")
    x, y = P.MAIN[0] + 131, P.MAIN[1] + 30
    antenna.tray(b, [(x - 0.4, y, P.ROOF + 5.2), (P.MAIN[0] + P.W + 3, y, P.ROOF + 5.2)], 2.6, 7, 0)
    antenna.tray(b, [(P.MAIN[0] + P.W + 12, y, P.ROOF + 5.2), (68, y, 14), (P.ANTENNA[0] - 6.6, y, 14)], 2.6, 7, 24)
    antenna.tray(b, [(P.MAIN[0] + P.W + 3, y, P.ROOF + 5.2), (P.MAIN[0] + P.W + 12, y, P.ROOF + 5.2)], 2.6, 7, 0)


def camp(k):
    """Where some held out: sandbags and barriers across the way of the main door."""
    c = k.of("Barricada")
    for x, y, t in ((-98, 14, 8), (-72, 14.6, -6)):
        c.put("Sandbags", x, y, 0.1, t)
        c.put("Sandbags", x + (3 if x < -80 else -3), y - 2.4, 0.1, t + 4)
    for x, y, t in ((-108, 12, 30), (-62, 12, -28)):
        c.put("Barrier", x, y, 0.1, t)
    c.put("RoadBlock", -85, 9, 0.1, 6)
    c.put("Barrel", -66.4, 17.2, 0.1, 0)
    c.put("CratePile", -103.4, 18.4, 0.1, 12)
    # A lamp of gas on the crates would be too much: only what they burnt to keep warm
    g = c.ghost()
    c.put("Barrel", -93, 19, 0.1, 0)
    g.rod("glow_fire", (-93, 19, 3.62), (-93, 19, 3.7), 0.9, sides=12)
    for i in range(5):
        a = i * 1.3
        g.beam("burnt_dark", (-93 + math.cos(a) * 0.7, 19 + math.sin(a) * 0.7, 3.3), (-93 - math.cos(a) * 0.2, 19 - math.sin(a) * 0.2, 4.7), 0.2)
    c.light(-93, 19, 5.4, (1, 0.5, 0.2), 1.0, 26)


def card(k):
    """In the lobby: the machine that gives the pass for the computer of the tower."""
    r = k.of("Central Tarjetas").to(*P.MAIN).to(0, 0, P.level(1) + 0.06)
    c = r.to(80.4, 28.4, 0, 0)
    c.box("rack_blue", -1.3, -1.0, 0, 1.3, 1.0, 5.6, 0.08)
    g = c.ghost()
    g.box("steel_dark", -1.0, -1.06, 3.5, 1.0, -1.0, 5.1)
    g.box("glow_amber", -0.8, -1.1, 4.4, 0.8, -1.05, 4.9)
    g.box("steel_yellow", -0.7, -1.16, 3.1, 0.7, -1.0, 3.35)
    g.box("steel_dark", -0.5, -1.2, 3.18, 0.5, -1.14, 3.26)
    for i in range(6):
        g.box("beige", -0.7 + i % 3 * 0.5, -1.12, 3.62 + i // 3 * 0.34, -0.34 + i % 3 * 0.5, -1.05, 3.86 + i // 3 * 0.34)
    g.text("paint_white", "TOWER PASS", 0, -1.02, 2.4, 0.36)
    c.mark("CardIssuer", 0, -1.2, 0, 0, level="L1")
    c.light(0, -2.4, 4.6, (1, 0.75, 0.35), 0.3, 9)


def build(k):
    shell.props(k.store)
    for f in (paving, vehicles, island, lamps, generator, dishes, back, bridge, camp, card):
        f(k)
