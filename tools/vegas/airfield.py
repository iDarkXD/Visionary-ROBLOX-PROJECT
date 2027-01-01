"""Mesa Field: a small airfield on the other plateau, at the end of the bridge. Its frame is turned as the plateau: x runs along the runway, to the
bridge; the hangars and the tower are in the north side."""

import math

import numpy as np

import fit
import kit
import neon as N
import parts
import plan as P
import shapes
import shell

RUNWAY = (-300, -26, 256, 6)
TAXI = (12, 32)  # The road along it, in y
YARD, PADS = P.FIELD_GROUND[1], P.FIELD_GROUND[2]
FLAT = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)  # What is drawn on a wall, drawn on the floor


def skin(k, mat, rings, skip=()):
    """A closed skin along rings of points with the same number of them."""
    n = len(rings[0])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        faces = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n) if (i, j) not in skip]
        shell.both(k, mat, [tuple(p) for p in (*a, *b)], faces)


def oval(x, z, a, b, n=12):
    """A ring around the axis x."""
    return [(x, a * math.cos(t), z + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False) + math.pi / n]


def wing(g, mat, x, y0, y1, c0, c1, z0, z1, t=0.7):
    """Half a wing, from its root at y0 to its tip at y1; c: how long it is at each end."""
    low, high = (y0, y1) if y0 < y1 else (y1, y0)
    (a, za), (b, zb) = ((c0, z0), (c1, z1)) if y0 < y1 else ((c1, z1), (c0, z0))
    g.hexa(mat, [(x - a / 2, low, za), (x + a / 2, low, za), (x + b / 2, high, zb), (x - b / 2, high, zb)], [(x - a / 2 + 0.3, low, za + t * 0.5), (x + a * 0.2, low, za + t), (x + b * 0.2, high, zb + t * 0.8), (x - b / 2 + 0.3, high, zb + t * 0.4)])


def library(store):
    if "Plane0" in store.props:
        return
    for i, (body, line) in enumerate((("enamel_cream", "enamel_red"), ("enamel_yellow", "enamel_blue"), ("tower_white", "enamel_teal"))):
        p = kit.prop(store, f"Plane{i}")  # Its nose looks to +x
        g = p.ghost()
        skin(g, body, [oval(-15, 6.2, 0.35, 0.5), oval(-6, 5.6, 1.3, 1.5), oval(-1, 5.4, 2.1, 2.3), oval(5, 5.2, 2.1, 2.1), oval(9.6, 5.0, 1.6, 1.5), oval(11, 5.0, 1.0, 1.0)])
        g.rod(line, (11, 0, 5), (12.6, 0, 5), 0.8, 0.2, 10)
        for a in (25, 205):
            t = math.radians(a + i * 40)
            g.beam("enamel_dark", (11.6, 0, 5), (11.6, 4.0 * math.cos(t), 5 + 4.0 * math.sin(t)), 0.5, 0.16)
        skin(g, "glass", [oval(-2.4, 6.9, 1.5, 0.9, 8), oval(0, 7.4, 1.75, 1.35, 8), oval(3.4, 7.3, 1.75, 1.2, 8), oval(5.8, 6.4, 1.5, 0.5, 8)])
        for e in (-1, 1):
            wing(g, body, 1.6, e * 1.2, e * 19, 6.4, 4.4, 8.5, 9.2)
            g.hexa(line, [(0.2, min(e * 17, e * 19.2), 8.95), (3.4, min(e * 17, e * 19.2), 8.95), (3.4, max(e * 17, e * 19.2), 8.95), (0.2, max(e * 17, e * 19.2), 8.95)], [(0.2, min(e * 17, e * 19.2), 9.95), (3.0, min(e * 17, e * 19.2), 9.95), (3.0, max(e * 17, e * 19.2), 9.95), (0.2, max(e * 17, e * 19.2), 9.95)])
            g.beam("steel_grey", (1.8, e * 1.9, 4.2), (1.8, e * 9, 8.9), 0.28, 0.5)
            wing(g, body, -13.4, e * 0.2, e * 6.4, 4, 2.8, 6.2, 6.4, 0.4)
            g.beam("steel_grey", (0, e * 1.2, 3.8), (0, e * 3.6, 1.2), 0.3)
            g.rod("tyre", (0, e * 3.3, 1.2), (0, e * 4.0, 1.2), 1.2, 1.2, 14)
        g.prism(line, [(-15.6, 6.4), (-11.4, 6.6), (-14.4, 11.6), (-16.4, 11.6)], "y", -0.2, 0.2)
        g.beam("steel_grey", (8.4, 0, 3.8), (8.8, 0, 1), 0.3)
        g.rod("tyre", (8.8, -0.3, 1), (8.8, 0.3, 1), 1, 1, 14)
        p.collide(-6, -1.7, 3.2, 11, 1.7, 7.6)
        p.collide(-15.6, -0.5, 5, -6, 0.5, 8)
        p.collide(-1.4, -19, 8.3, 4.6, 19, 9.2)
        p.collide(-15, -6, 6, -11.6, 6, 6.8)


def land(k):
    """The ground: the runway, its road, the yards and the square at the end of the bridge."""
    for i, (a, b) in enumerate(((-312, -172), (-172, -32), (-32, 108), (108, 262), (262, 392))):
        zone = k.of(f"Mesa Field pista {i + 1}")
        x0, x1 = a, b
        if a < 262:
            r0, r1 = max(a, RUNWAY[0]), min(b, RUNWAY[2])
            parts.plate(zone, "road", r0, RUNWAY[1], r1, RUNWAY[3], -0.6, 0.0)
            parts.plate(zone, "sand", a, -28, b, RUNWAY[1], -0.6, -0.06)
            parts.plate(zone, "sand", a, RUNWAY[3], b, TAXI[0], -0.6, -0.06)
            if r1 < b:
                parts.plate(zone, "sand", r1, RUNWAY[1], b, RUNWAY[3], -0.6, -0.06)
            if r0 > a:
                parts.plate(zone, "sand", a, RUNWAY[1], r0, RUNWAY[3], -0.6, -0.06)
            parts.plate(zone, "road_new", a, TAXI[0], b, TAXI[1], -0.6, 0.0)
            parts.plate(zone, "sand", a, TAXI[1], b, 34, -0.6, -0.06)
        else:
            parts.plate(zone, "asphalt", a, -28, b, 34, -0.6, 0.0)
    parts.plate(k.of("Mesa Field patio"), "slab", YARD[0], 34, YARD[2], YARD[3], -0.6, 0.0)
    parts.plate(k.of("Mesa Field helipuertos"), "slab", PADS[0], 34, PADS[2], PADS[3], -0.6, 0.0)
    g = k.of("Mesa Field pista 1").ghost()
    parts.dashed(g, "paint_white", (-240, -10), (200, -10), 0.9, 12, 12, 0.03)
    for y in (-24.6, 4.6):
        for a, b in ((-296, -160), (-150, -40), (-26, 90), (104, 250)):
            parts.line(g, "paint_white", (a, y), (b, y), 0.5, 0.03)
    for x, e, n in ((-296, 1, "12"), (252, -1, "30")):
        for i in range(6):
            y = -22.6 + i * 4.6
            g.box("paint_amber", min(x, x + e * 17), y, 0, max(x, x + e * 17), y + 2.2, 0.03)
        g.to(x + e * 30, -10, 0.03, -90 * e).tilt(FLAT).text("paint_white", n, 0, 0, -6, 12, font="ROCK")
    parts.dashed(g, "paint_amber", (-300, 22), (330, 22), 0.5, 9, 13, 0.03)
    for (a, b), (c, d) in zip(((330, 22), (345, 15), (358, 5), (370, -4)), ((345, 15), (358, 5), (370, -4), (384, -13))):  # To the bridge
        parts.dashed(g, "paint_amber", (a, b), (c, d), 0.5, 6, 4, 0.03)
    rng = np.random.default_rng(3)
    for i in range(24):  # Lamps of the runway
        x = -290 + i * 23.4
        for y in (-27, 7.2):
            if rng.random() < 0.8:
                k.of("Mesa Field pista 1").ghost().lathe("glow_lamp" if rng.random() < 0.15 else "bulb_off", x, y, [(0.5, -0.1), (0.5, 0.5), (0.3, 0.9), (0, 1.0)], 8)
    for x in (-250, -100, 30, 140):  # Ways between the runway and the road
        parts.plate(k.of("Mesa Field patio"), "road", x - 11, RUNWAY[3], x + 11, TAXI[0], -0.5, 0.0)
    for x, y, r in ((-120, -14, 5), (20, -4, 4), (80, -18, 3.4)):
        shapes.soot(k, x, y, r, 0.04, seed=int(r * 10))
    for a, b, c, d, h, lean in ((-312, -28, -270, -14, 2.4, (0, -1)), (-60, -28, -20, -18, 2.0, (0, -1)), (150, 8, 190, 14, 1.4, (0, 1)), (196, 26, 240, 34, 2.4, (0, 1)), (330, -28, 376, -20, 2, (0, -1))):
        shell.dune(k, a, b, c, d, h, lean, int(a) + 400)


def hangar(k, name, words, color, seed, gone=()):
    """Round roof of sheet over ribs; its gate looks to the runway. 56 by 50."""
    w, d, eave, rise, n, rows = 56, 50, 15, 12, 14, 5
    k = k.of(name)
    shell.ALL.append((k.zone, name, k.m, 0, (0, 0, w, d)))
    parts.plate(k, "epoxy_dark", 0, 0, w, d, -0.6, 0.06)
    at = lambda i: (w / 2 - w / 2 * math.cos(math.pi * i / n), eave + rise * math.sin(math.pi * i / n))
    k.wall("cladding", (0, d), (0, 0), 0, eave, 0.6, [(d - 42, d - 36.4, 0, 9)])
    k.wall("cladding", (w, 0), (w, d), 0, eave, 0.6)
    k.wall("cladding", (w, d), (0, d), 0, eave, 0.6, [(10, 15.6, 0, 9), *[(a, a + 8, 7, 11) for a in (20, 32, 44)]])
    k.put("DoorGrey", w - 10.2, d, 0, -110, tag="door")
    for a, b in ((0, 5), (w - 5, w)):
        k.wall("cladding", (a, 0), (b, 0), 0, eave, 0.6)
    for y, e in ((0, -1), (d, 1)):  # Its gables
        pts = [at(i) for i in range(n + 1)]
        k.ghost().prism("cladding_old", pts, "y", y - 0.3, y + 0.3)
        k.collide(6, y - 0.3, eave, w - 6, y + 0.3, eave + rise * 0.6)
    for i in range(n):
        (xa, za), (xb, zb) = at(i), at(i + 1)
        for j in range(rows):
            if (i, j) in gone:
                continue
            y0, y1 = j * d / rows - (0.8 if j == 0 else 0), (j + 1) * d / rows + (0.8 if j == rows - 1 else 0)
            shell.both(k, "roof_sheet" if (i * 3 + j * 5 + seed) % 7 else "rusty", [(xa, y0, za + 0.2), (xb, y0, zb + 0.2), (xb, y1, zb + 0.2), (xa, y1, za + 0.2)], [(0, 1, 2, 3)])
        long, a = math.hypot(xb - xa, zb - za), math.atan2(zb - za, xb - xa)
        m = np.eye(4)
        m[0, 0], m[0, 2], m[2, 0], m[2, 2], m[0, 3], m[2, 3] = math.cos(a), -math.sin(a), math.sin(a), math.cos(a), xa, za
        lost = sorted(j for q, j in gone if q == i)
        y0 = 0
        for j in [*lost, rows]:
            if j * d / rows > y0:
                k.collide(0, y0, -0.1, long, j * d / rows, 0.3, m)
            y0 = (j + 1) * d / rows
    g = k.ghost()
    for j in range(rows + 1):
        y = min(max(j * d / rows, 0.5), d - 0.5)
        for i in range(n):
            (xa, za), (xb, zb) = at(i), at(i + 1)
            g.beam("steel_dark", (xa, y, za), (xb, y, zb), 0.4, 0.7)
        for x in (0.7, w - 0.7):
            g.box("steel_dark", x - 0.35, y - 0.35, 0, x + 0.35, y + 0.35, eave + 0.4)
        if 0 < j < rows:
            g.beam("steel_dark", (0.7, y, eave), (w - 0.7, y, eave), 0.35)
            g.beam("steel_dark", (w / 2, y, eave), (w / 2, y, eave + rise), 0.25)
            k.put("Downlight", w / 2 - 12 + (j % 2) * 24, y, eave - 0.2)
    # Its gate: leaves of sheet on a rail, some of them open
    g.box("steel_dark", -3, -1.9, eave, w + 3, -0.3, eave + 0.8)
    rng = np.random.default_rng(seed)
    for i, x in enumerate((-2.6, 5.2, w - 15.2, w - 7.4)):
        k.box("roof_sheet" if i % 2 else "clad_light", x, -1.5 + (i % 2) * 0.5, 0.2, x + 10.4, -1.2 + (i % 2) * 0.5, eave)
    f = k.to(w / 2, -0.4)
    f.ghost().box("enamel_dark", -17, -0.3, eave + 2.2, 17, 0, eave + 7.6)
    N.letters(f, words, 0, eave + 3.4, 3.2, color, "ROCK", 0.7, seed, y=-0.4)
    return rng


def tower(k):
    """Of control: four floors of stairs and the cabin of glass."""
    w, d = 32, 36
    z = (0, 14, 28, 42, 56, 69)
    k = k.of("Mesa Field torre de control")
    s = shell.Shell(k, w, d, z, lambda n, side: "tower_white" if n < 5 else "enamel_teal", 1.0, 810)
    s.stairwell(w - 12, d - 23, 1, 4, "paper_white", "Escalera", True, closed=True)
    names = ("Vestíbulo de la torre", "Meteorología", "Radio", "Dormitorio de guardia")
    rooms = []
    for n, (name, wall, floor) in enumerate(zip(names, ("paper_teal", "paper_cream", "metro_wall", "paper_cream"), ("terrazzo_green", "lino", "epoxy_dark", "floor_wood")), 1):
        rooms.append(s.room(n, name, 0, 0, w - 12, d, wall, floor, "ceil", (2, 2), "Downlight"))
        s.room(n, f"Rellano {n}", w - 12, 0, w, d - 23, "paper_white", "lino", "ceil", (1, 1), "Downlight")
        s.door(n, "y", w - 12, 7, 6, 9.2, "DoorWhite" if n > 1 else None, 75)
        s.door(n, "x", d - 23, w - 6, 5.6, 9.2, None)
        s.window(n, "x", 0, 10, 10, 6, 3.6, (1, 0, 2, 1)[n - 1], 3, 1) if n > 1 else s.door(1, "x", 0, 10, 8, 10, "GlassDoorSlim", 70, True, trim="chrome_old")
        s.window(n, "y", 0, 18, 10, 6, 3.6, (0, 1, 1, 2)[n - 1], 3, 1)
    cab = s.room(5, "Cabina de control", 0, 0, w, d, "paper_teal", "carpet_blue", "ceil_dark", (2, 1), "Downlight")
    for c in (5.6, 16, 26.4):
        s.window(5, "x", 0, c, 9.4, 7, 3, 1 if c != 16 else 2, 2, 1, "steel_dark")
        s.window(5, "x", d, c, 9.4, 7, 3, 1, 2, 1, "steel_dark")
    for c in (6.4, 18, 29.6):
        if c < 20:  # The ladder goes up by the other
            s.window(5, "y", 0, c, 10, 7, 3, 2 if c == 18 else 1, 2, 1, "steel_dark")
        s.window(5, "y", w, c, 10, 7, 3, 1, 2, 1, "steel_dark")
    s.build("roof_tar", 2.4)
    f = k.to(0, 0, z[4])
    parts.rail(f, [(w - 7.0, d - 17.2), (w - 11.8, d - 17.2), (w - 11.8, d - 1.6)], 0, 3.5, "steel_dark", 3, 5)
    c = s.inside(cab)
    for x in (5.4, 14, 22.6):
        c.put("Workstation", x, 3.4, 0, 180)
        c.put("Chair", x + 0.5, 7.6, 0, x * 8)
    c.to(2.6, 18, 0, 90).put("Workstation", 0, 0)
    c.put("FieldTable", 10, 24)
    fit.loot(s, cab, "N", 8, "WeaponCabinet")
    fit.loot(s, cab, "N", 14, "Locker")
    a, b, r, e = rooms
    s.inside(a).put("LobbySofa", 9, 25)
    fit.loot(s, a, "E", 22, "VendingMachine")
    fit.put(s, a, "N", 5, "PotPalm", off=2.6)
    fit.office(s, b, "N", 3)
    fit.put(s, b, "W", 28, "Whiteboard")
    fit.loot(s, b, "E", 24, "FilingCabinet")
    for x in (5, 14):
        fit.put(s, r, "N", x, "ServerRack") if x < 10 else s.inside(r).put("Workstation", x, 26)
    s.inside(r).put("FieldRadio", 6, 16)
    fit.loot(s, r, "E", 16, "ToolCart")
    for y in (20, 28):
        s.inside(e).put("CotField", 4.4, y, 0, 90)
    fit.loot(s, e, "N", 13, "BunkChest")
    fit.put(s, e, "E", 18, "Bookcase")
    top = k.to(0, 0, z[5])
    shell.loot(top, "MilitaryCrate", 8, 10, 0, 20)
    top.put("AirUnit", 24, 28)
    for x, h in ((6, 16), (26, 22)):
        top.ghost().rod("steel_red", (x, 30 if x < 10 else 6, 0), (x, 30 if x < 10 else 6, h), 0.22, 0.1, 6)
    b = top.to(16, 18)  # The beacon, that turned
    b.ghost().lathe("steel_grey", 0, 0, [(2, 0), (1.4, 2), (1.4, 3), (0, 3)], 12)
    b.ghost().lathe("neon_lime", 0, 0, [(1.1, 3), (1.3, 4.4), (0, 5.2)], 12)
    b.collide(-1.4, -1.4, 0, 1.4, 1.4, 5)
    parts.ladder(k, -1.1, 30, 0, z[5], -90, True, "steel_dark")
    N.letters(k.to(0, -1.0), "MESA FIELD", w / 2, 51.6, 3.0, "cyan", "ROCK", 0.8, 4, y=0)


def terminal(k):
    w, d = 34, 42
    k = k.of("Mesa Field terminal")
    s = shell.Shell(k, w, d, (0, 15), "stucco_yellow", 1.0, 820)
    hall = s.room(1, "Sala de espera", 0, 0, w, 26, "paper_teal", "terrazzo_pink", "ceil", (2, 1), "Globe", dado="panel_wood")
    off = s.room(1, "Equipajes", 0, 26, 20, d, "paper_cream", "lino", "ceil", (1, 1), "Downlight")
    wc = s.room(1, "Baños de la terminal", 20, 26, w, d, "tile_white", "tile_teal", "ceil", (1, 1), "Downlight", skirt=None)
    s.door(1, "x", 0, 17, 9, 10, "GlassDoorSlim", 75, True, trim="chrome_old")
    s.door(1, "x", 26, 6, 6, 9.2, "DoorWhite", 70)
    s.door(1, "x", 26, 29, 5.4, 9.2, "DoorWhite", 70)
    s.door(1, "x", d, 10, 5.6, 9.2, "DoorGrey", 70)
    for c in (6, 28):
        s.window(1, "x", 0, c, 9, 7, 3, 1 + c % 3, 3, 1, "chrome_old")
    s.window(1, "y", 0, 13, 12, 7, 3, 2, 3, 1, "chrome_old")
    s.window(1, "y", w, 13, 12, 7, 3, 1, 3, 1, "chrome_old")
    s.build("roof_tar", 2.6)
    c = s.inside(hall)
    for i in range(2):
        c.put("Desk", 14 + i * 5, 20)
        c.put("TillDesk", 14 + i * 5, 18.6, 4.0)
    c.to(7, 12, 0, 90).put("PlasticSeats", 0, 0)
    c.to(26, 12, 0, -90).put("PlasticSeats", 0, 0)
    fit.loot(s, hall, "N", 23, "VendingMachine")
    c.put("LuggageCart", 24, 5, 0, 30)
    for x, y, n in ((12, 8, "Suitcase0"), (20, 9, "SuitcaseOpen"), (17, 12, "Suitcase1")):
        c.put(n, x, y, 0, x * 14)
    N.letters(s.side(hall, "N", 14), "DEPARTURES", 0, 11, 1.5, "amber", "ROCK", 0.6, 3, y=-0.3)
    fit.put(s, off, "W", 8, "GearShelf")
    fit.loot(s, off, "E", 9, "Locker")
    fit.loot(s, off, "N", 4, "BunkChest")
    fit.put(s, wc, "N", 3, "ToiletStall")
    fit.put(s, wc, "N", 7.3, "ToiletStallOpen")
    fit.put(s, wc, "E", 5, "Washstand")
    k.ghost().box("roof_sheet", -1, -8, 10.8, w + 1, -0.6, 11.3)
    k.collide(-1, -8, 10.8, w + 1, -0.6, 11.3)
    for x in (0.5, 11, 23, w - 0.5):
        k.box("steel_dark", x - 0.3, -7.6, 0, x + 0.3, -7, 10.8)
    N.letters(k.to(0, -8.1), "WELCOME TO LOST VEGAS", w / 2, 11.5, 1.9, "pink", "BRUSH", 0.7, 6, y=0)
    parts.ladder(k, w + 1.1, 36, 0, 15, 90, False, "steel_dark")
    shell.loot(k.to(0, 0, 15), "AmmoBox", 12, 12, 0, 30)


def cargo(k):
    """A big one that ran out of runway: one can go inside of it by where it broke. Its nose looks to +x; it lies on its belly."""
    k = k.of("Avión de carga")
    g = k.ghost()
    c, r = 6.0, 6.2
    rows = lambda xs: [oval(x, c + (0 if abs(x) < 30 else (abs(x) - 30) * 0.16 * (1 if x < 0 else -0.12)), q, q, 14) for x, q in xs]
    front = [(-1, r), (8, r), (16, r), (24, r), (29, 5.4), (33, 3.9), (35.4, 1.6), (36, 0.2)]
    back = [(-46, 1.4), (-38, 3.0), (-29, 5.2), (-20, r), (-12, r), (-7, r)]
    holes = {(1, 3), (1, 10)}
    skin(k, "clad_light", rows(front), holes)
    b = k.to(-5, 1.6, 0.0, 9)
    skin(b, "clad_light", rows(back), {(4, 2), (3, 9)})
    rng = np.random.default_rng(6)
    for f, x0, x1, step in ((k, 0, 27, 4.5), (b, -28, -8, 4.5)):  # Ribs, floor and what stops one
        for x in np.arange(x0, x1, step):
            o = oval(x, c, r - 0.35, r - 0.35, 14)
            for p, q in zip(o, o[1:] + o[:1]):
                f.ghost().beam("steel_grey", p, q, 0.3, 0.45)
        f.box("grate", x0, -4.9, 2.2, x1, 4.9, 2.6)
        f.collide(x0, -6.3, 1.5, x1, -4.9, 11)
        f.collide(x0, 4.9, 1.5, x1, 6.3, 11)
        f.collide(x0, -4.6, 11.3, x1, 4.6, 12.3)
    k.wall("steel_grey", (26.8, 5.2), (26.8, -5.2), 1.4, 11.2, 0.3, [(3, 7.4, 2.6, 9.6)])
    k.box("grate", 27, -3.6, 2.2, 31.6, 3.6, 2.6)
    k.collide(31.6, -4, 0.5, 35, 4, 9)
    for e in (-1, 1):
        k.collide(27, min(e * 3.8, e * 5), 1.5, 32, max(e * 3.8, e * 5), 10)
    k.collide(27, -4, 10, 32, 4, 11)
    b.collide(-46, -2, 3, -28, 2, 9)
    for e in (-1, 1):
        k.put("Chair", 29.6, e * 1.8, 2.6, 90)
        for i in range(3):  # Glass of the cockpit
            t = math.radians(38 + i * 26)
            y, z = e * 4.95 * math.cos(t), 5.9 + 4.95 * math.sin(t)
            g.to(30.3, y, z).ghost().ball("window_dark", 0, 0, 0, 1.15, 8, 6)
    for x, y, n, yaw in ((6, 3, "CratePile", 0), (19, -2.6, "Pallet", 10)):
        k.put(n, x, y, 2.6, yaw)
    for f, n, x, y, yaw in ((k, "MilitaryCrate", 22, 2.3, 90), (k, "WoodenCrate", 12, -3, 10), (k, "AmmoBox", 24.6, -3.4, 0), (b, "MilitaryCrate", -23, 1.8, 80), (b, "WeaponCabinet", -16, 3.2, 0)):
        shell.loot(f, n, x, y, 2.6, yaw)
    shell.slope(k.to(-6.6, -1.2, 0, -90), "grate", -2.4, 2.4, 0, 0.1, 7.2, 2.6, 0.3)
    shell.slope(k.to(-4.8, 3.6, 0, 99), "grate", -2.2, 2.2, 0, 0.1, 8, 2.6, 0.3)
    for i in range(16):  # What came out of the break
        shapes.chunk(k, rng, ("clad_light", "steel_grey", "rusty")[i % 3], rng.uniform(-9, 0), rng.uniform(-13, 13), 0, rng.uniform(0.6, 1.8), solid=False)
    # Its wings: one stands, the other fell
    wing(g, "clad_light", 12, 4.6, 46, 13, 6, 11.4, 12.6, 1.5)
    k.collide(6.5, 4.6, 11.4, 17, 28, 12.8)
    k.collide(8, 28, 11.8, 15.6, 46, 13.4)
    f = k.to(14, -26, 0, -14)
    wing(f.ghost(), "clad_light", 0, -22, 18, 6, 13, 0.2, 0.5, 1.4)
    f.collide(-5, -22, 0, 4.4, 18, 1.5)
    for q, y, z, m in ((k, 16, 10.6, 1), (k, 30, 11.0, 1), (f, 4, 1.9, 0), (f, -9, 1.7, 0)):
        x = 15 if m else 3
        q.ghost().rod("enamel_dark" if m else "rusty", (x - 7, y, z), (x + 5, y, z), 1.5, 1.9, 12)
        q.ghost().rod("steel_grey", (x + 5, y, z), (x + 7, y, z), 1.1, 0.2, 10)
        q.collide(x - 7, y - 1.6, z - 1.6, x + 5, y + 1.6, z + 1.6)
        for j in range(3):
            t = math.radians(j * 120 + y * 7)
            tip = (x + 5.6 + (0 if m else 1.2), y + 5 * math.cos(t), z + 5 * math.sin(t))
            if tip[2] > 0.1:
                q.ghost().beam("enamel_dark", (x + 5.6, y, z), tip, 0.8, 0.22)
    # Its tail
    t = b.ghost()
    t.prism("enamel_teal", [(-47, 8), (-34, 10.4), (-43, 27), (-50, 27)], "y", -0.5, 0.5)
    b.collide(-48, -0.6, 8, -38, 0.6, 26)
    for e in (-1, 1):
        wing(t, "clad_light", -43, e * 0.6, e * 17, 8, 5, 8.6, 9.2, 0.8)
    b.collide(-47, -17, 8.4, -39, 17, 9.6)
    for e, yaw in ((-1, 0), (1, 180)):
        q = k.to(12, e * 6.1, 0, yaw)
        q.ghost().text("enamel_teal", "DESERT CARGO", 0, -0.16, 5.4, 2.1, font="ROCK")
    shapes.soot(k, -4, 3, 9, 0.05, seed=12)
    for x in (-62, -84, -108):  # The mark it left
        shapes.soot(k, x, -2 + x * 0.02, 5, 0.04, seed=-x, stretch=2.4)


def square(k):
    """Where the bridge ends: the gate, the fuel, the cars."""
    k = k.of("Mesa Field entrada")
    b = k.to(300, 24.6)
    s = shell.Shell(b.of("Mesa Field caseta"), 12, 9, (0, 9.6), "stucco_yellow", 0.6, 830)
    r = s.room(1, "Caseta del aeródromo", 0, 0, 12, 9, "paper_cream", "lino", "ceil", (1, 1), "Downlight")
    s.door(1, "y", 0, 4.5, 4.4, 8, "DoorWhite", 75)
    s.window(1, "x", 0, 6.5, 7, 4, 3.4, 1, 2, 1)
    s.build("roof_sheet", 0)
    fit.loot(s, r, "E", 4, "WeaponCabinet")
    fit.put(s, r, "N", 6, "FilingCabinet")
    for y in (10.4, 34.2):  # A sign over the road
        k.box("steel_dark", 290.4, y - 0.5, 0, 291.4, y + 0.5, 21) if y < 30 else None
    k.box("steel_dark", 290.4, 33.2, 0, 291.4, 34.0, 21)
    k.ghost().box("enamel_blue", 290.2, 9.8, 15.4, 291.6, 34.0, 21)
    for yaw, e in ((90, 1), (-90, -1)):
        N.letters(k.to(290.9 + e * 0.7, 21.9, 0, yaw), "MESA FIELD", 0, 16.8, 2.9, "cyan", "ROCK", 0.8, 5, y=-0.1)
    # Fuel: a tank on its saddles, behind a low wall
    f = k.to(276, -14)
    f.ghost().rod("tower_white", (-11, 0, 6), (11, 0, 6), 4.4, 4.4, 20)
    f.collide(-11, -3.6, 1.6, 11, 3.6, 10.2)
    f.ghost().to(0, -4.5).text("enamel_red", "FUEL", 0, 0, 5, 2.4, font="ROCK")
    for x in (-7, 7):
        f.box("core", x - 1, -3.6, 0, x + 1, 3.6, 3)
    for p, q in (((-15, -7.6), (15, -7.6)), ((15, -7.6), (15, 7)), ((15, 7), (4, 7)), ((-4, 7), (-15, 7)), ((-15, 7), (-15, -7.6))):
        f.wall("wall_old", p, q, 0, 2.4, 0.7)
    for x in (-10, 10):
        k.put("FuelPump", 276 + x, -3.4, 0, 180)
    for x, y, n, yaw in ((316, -18, "Car2", 184), (328, -18, "Pickup0", 176), (352, -18, "Wagon1", 182), (316, 30, "Trashbags", 0), (322, 30.6, "Dumpster", 0), (354, 28.6, "WreckBus", 3), (308, 2, "Barrier", 70), (372, 14, "Barrier", 30), (246, 22, "Wreck3", 14)):
        k.put(n, x, y, 0, yaw)
    for x in (310, 322, 334, 346, 358):
        parts.line(k.ghost(), "paint_white", (x, -27), (x, -9), 0.4, 0.03)
    for x, y, n, a in ((340, -16, "WoodenCrate", 20), (258, -4, "AmmoBox", 60), (380, 28, "MilitaryCrate", 40)):
        shell.loot(k, n, x, y, 0, a)
    for x, y, yaw in ((300, -6, 0), (340, 12, 0), (366, 24, 0)):
        k.put("StreetLamp", x, y, 0, yaw)


def pads(k):
    k = k.of("Mesa Field helipuertos")
    for i, x in enumerate((97, 143)):
        f = k.to(x, 50)
        shapes.ring(f.ghost(), "paint_amber", 0, 0, 13.4, 14.4, 0, 0.04, 40)
        for a, b, c, d in ((-4.4, -5.5, -3, 5.5), (3, -5.5, 4.4, 5.5), (-3, -0.7, 3, 0.7)):
            f.ghost().box("paint_white", a, b, 0, c, d, 0.05)
        for j in range(8):
            t = math.radians(j * 45)
            f.ghost().lathe("bulb_off", 14 * math.cos(t), 14 * math.sin(t), [(0.5, 0), (0.4, 0.6), (0, 0.7)], 8)
    k.to(97, 50, 0.05, 30).put("HeliBody", 0, 0)
    k.put("Jerrycan", 106, 42)
    k.put("EngineStand", 108, 56, 0, 30)
    shell.loot(k, "ToolCart", 88, 62, 0, 100)
    shell.loot(k, "MilitaryCrate", 150, 60, 0, 20)
    k.put("FloodMast", 120, 62.6, 0, 0)
    m = k.to(164, 62)  # The wind sock
    m.rod("steel_white", (0, 0, 0), (0, 0, 20), 0.3, 0.2, 8)
    for i in range(4):
        m.ghost().rod("cloth_pink" if i % 2 else "cloth_white", (-i * 2.2 - 0.4, -i * 0.5, 19 - i * 0.7), (-i * 2.2 - 2.6, -i * 0.5 - 0.5, 18.3 - i * 0.7), 1.3 - i * 0.2, 1.1 - i * 0.2, 10)


def build(k):
    library(k.store)
    x, y, yaw = P.FIELD
    k = k.of("Mesa Field").to(x, y, 0, yaw)
    land(k)
    a = k.to(-290, 62)
    hangar(a, "Mesa Field hangar 1", "REPAIRS", "amber", 3, {(4, 2), (5, 2), (5, 3)})
    c = a.of("Mesa Field hangar 1")
    c.put("Plane1", 26, 26, 0.06, -80)
    for x_, y_, n, q in ((8, 12, "Workbench", 90), (48, 14, "EngineStand", 0), (44, 42, "PartsRack", 0), (22, 47, "PartsWall", 0), (50, 30, "Barrel", 0), (50, 33, "Barrel", 0), (8, 24, "Tyres", 90), (9, 34, "WireCoil", 20)):
        c.put(n, x_, y_, 0.06, q)
    for x_, y_, n, q in ((6, 44, "WeaponCabinet", 0), (50, 22, "ToolCart", 90), (34, 46, "WoodenCrate", 0)):
        shell.loot(c, n, x_, y_, 0.06, q)
    b = k.to(-230, 62)
    hangar(b, "Mesa Field hangar 2", "SKY TOURS", "cyan", 5, {(8, 0), (9, 0), (9, 1), (10, 1)})
    c = b.of("Mesa Field hangar 2")
    c.put("Plane0", 27, 30, 0.06, -96)
    shapes.slab_piece(c, np.random.default_rng(2), "roof_sheet", 42, 8, 0, 8, 6, 0.3, solid=False, bars=0)
    for x_, y_, n, q in ((6, 10, "Couch", 90), (6, 20, "Television", 90), (48, 40, "CratePile", 0), (50, 20, "FlightCase", 20), (49, 24, "FlightCase", 90), (34, 47, "Whiteboard", 0)):
        c.put(n, x_, y_, 0.06, q)
    for x_, y_, n, q in ((48, 32, "MilitaryCrate", 90), (4, 34, "Locker", 90), (20, 47, "WoodenCrate", 10)):
        shell.loot(c, n, x_, y_, 0.06, q)
    terminal(k.to(-170, 68, P.KERB))
    tower(k.to(-131, 74, P.KERB))
    cargo(k.to(214, -11, 0, -11))
    square(k)
    pads(k)
    y = k.of("Mesa Field patio")
    y.put("Plane2", -196, 46, 0, 24)
    y.put("FireEngine", -118, 50, 0, 80)
    y.put("Forklift", -244, 50, 0, 60)
    for x_, y_, n, q in ((-160, 46, "LuggageCart", 20), (-150, 50, "LuggageCart", 70), (-172, 58, "Bin", 0), (-104, 64, "Sandbags", 0), (-288, 40, "Container0", 90), (-278, 52, "Barrel", 0), (-275, 54, "Barrel", 0), (-106, 42, "Dumpster", 0)):
        y.put(n, x_, y_, 0, q)
    for x_, y_, n, q in ((-262, 46, "WoodenCrate", 15), (-130, 62, "MilitaryCrate", 60), (-212, 36, "AmmoBox", 0)):
        shell.loot(y, n, x_, y_, 0, q)
    for x_ in (-262, -232, -152):
        y.put("StreetLamp", x_, 57, 0, 0)
    # The fence of wire behind, that fell in some places
    f = k.of("Mesa Field cerca")
    for p, q in (((-292, 36), (-292, 115)), ((-292, 115), (-96, 115)), ((-96, 115), (-96, 70))):
        n = round(math.dist(p, q) / 11)
        for i in range(n):
            u, v = [tuple(p[j] + (q[j] - p[j]) * t / n for j in (0, 1)) for t in (i, i + 1)]
            f.rod("steel_grey", (*u, 0), (*u, 9), 0.18, sides=6)
            if (i * 7 + int(p[0])) % 9 != 3:
                f.wall("wire_mesh", u, v, 0.2, 8.6, 0.08)
                f.ghost().rod("steel_grey", (*u, 8.8), (*v, 8.8), 0.1, sides=5)
