"""What reactor 1 has inside. Its origin is that of reactors.one.

On the ground: the way in with its dosimetry, the bay where the big pieces come in, and the pumps around the shaft.
Over them, at HALL, the hall with the heads of the core, the pool of the spent fuel and the machine that loads it; and
at DECK a gallery all around, by which one arrives from the bridge of the main building.
"""

import math

import numpy as np

import base  # noqa: F401
import controls
import kit
import lib
import parts
import shapes
from reactors import BAY, DECK, DOOR, DRUM, GATE, H, HALL, R, SERVICE, T

IN = H - T  # The inner face of its walls.
CAP = 24.6
HATCH = (14, -80, 50, -44)  # Holes of the floor of the hall: that of the big pieces,
WAY = (-80.7, -22, -73.3, -4)  # that of the stairs,
POOL = (-68, 24, -40, 68)  # and the pool.
RAIL = 73  # Where the crane runs, at both sides.
UP = (66.0, 93.5)  # The angles between which the gallery is open, for its stairs.


def build(k):
    controls.props(k.store)
    lib.load(k.store, "KeypadWall", "WallMedkit", "Locker", "Console", "Lever", "ToolCart", "MilitaryCrate", "WoodenCrate", "Tug_0", "Bench")
    low(k.of("Reactor 1 planta baja"))
    floor(k.of("Reactor 1 sala"))
    cap(k.of("Reactor 1 tapa"))
    pool(k.of("Reactor 1 piscina"))
    crane(k.of("Reactor 1 grúa"))
    gallery(k.of("Reactor 1 galería"))
    booth(k.of("Reactor 1 cabina"))
    around(k.of("Reactor 1 sala"))


# ------------------------------------------------------------------------------- The hall


def floor(k):
    g = k.ghost()
    core = (-29, -29, 29, 29)
    parts.plate(k, "smooth", -IN, -IN, IN, IN, HALL - 2, HALL, [core, HATCH, WAY, POOL])
    parts.plate(g, "epoxy", -IN, -IN, IN, IN, HALL, HALL + 0.05, [core, HATCH, WAY, POOL])
    aa = np.linspace(0, 2 * math.pi, 65)
    shapes.around_hole(g, "epoxy", "smooth", "smooth", lambda a: CAP + 1.9, lambda a: shapes.square(29, a), HALL - 2, HALL + 0.05, aa)
    for x0, y0, x1, y1 in ((-29, -29, 29, -22), (-29, 22, 29, 29), (-29, -22, -22, 22), (22, -22, 29, 22)):
        k.collide(x0, y0, HALL - 2, x1, y1, HALL)
    shapes.ring(g, "paint_yellow", 0, 0, CAP + 6.4, CAP + 7.2, HALL + 0.05, HALL + 0.09, 64)
    # The hole of the big pieces, with its railing and its frame.
    x0, y0, x1, y1 = HATCH
    parts.rail(k, [(x0 - 0.6, y0), (x0 - 0.6, y1 + 0.6), (x1 + 0.6, y1 + 0.6), (x1 + 0.6, y0)], HALL, 3.8)
    for a, b, c, d in ((x0 - 2.4, y0 - 0.4, x0 - 0.9, y1 + 2.4), (x1 + 0.9, y0 - 0.4, x1 + 2.4, y1 + 2.4), (x0 - 0.9, y1 + 0.9, x1 + 0.9, y1 + 2.4)):
        parts.hatch(g, "paint_yellow", a, b, c, d, HALL + 0.07, 2.4, 0.9)
    parts.sign(g.to((x0 + x1) / 2, y1 + 0.75, HALL + 2.1, 180), "OPEN SHAFT", 0, 0, 0, 7, 1.3, 0, "steel_yellow", "paint_black")
    # That of the stairs
    x0, y0, x1, y1 = WAY
    parts.rail(k, [(x1 + 0.3, y1), (x1 + 0.3, y0 - 0.3), (x0, y0 - 0.3)], HALL, 3.8)
    k.mark("Reactor1Hall", 0, -40, HALL, 0)


def cap(k):
    """The heads of the channels, that one can walk over, with the light of the core between them."""
    g = k.ghost()
    z = HALL
    g.rod("steel_dark", (0, 0, z - 2), (0, 0, z - 0.32), CAP + 1.9, sides=64)
    g.rod("glow_pool", (0, 0, z - 0.32), (0, 0, z - 0.3), CAP - 3.4, sides=64)
    shapes.ring(g, "steel", 0, 0, CAP - 0.2, CAP + 1.0, z - 0.32, z + 0.42, 64)
    shapes.ring(g, "brass", 0, 0, CAP + 1.0, CAP + 1.95, z - 0.32, z + 0.2, 64)
    step = 2.4
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, y = i * step, j * step
            if math.hypot(x, y) > CAP - 1.7:
                continue
            c = controls.color(i, j)
            if (i, j) == (-4, 2):  # The one that the machine is changing.
                g.rod("steel_dark", (x, y, z - 0.3), (x, y, z + 0.5), 1.0, sides=12)
                g.rod("glow_cold", (x, y, z + 0.5), (x, y, z + 0.52), 0.75, sides=12)
                continue
            up = {"paint_red": 0.62, "key_green": 0.62, "paint_yellow": 0.5, "plastic_blue": 0.5}.get(c, 0.36)
            g.box(c, x - 1.08, y - 1.08, z - 0.3, x + 1.08, y + 1.08, z + up)
            if up > 0.4:
                g.box("steel_dark", x - 0.42, y - 0.12, z + up, x + 0.42, y + 0.12, z + up + 0.2)
    for a, b in ((0.96, 0.4), (0.72, 0.72), (0.4, 0.96)):
        k.collide(-CAP * a, -CAP * b, z - 2, CAP * a, CAP * b, z + 0.36)
    for q in range(8):
        a = q * math.pi / 4 + 0.39
        k.light(math.cos(a) * 15, math.sin(a) * 15, z + 1.6, (0.45, 0.72, 1), 0.5, 26)
    shapes.round_rail(k, 0, 0, CAP + 4.6, z, 3.8, 5, gaps=((262, 278), (352, 368), (82, 98), (172, 188)))
    for q in range(4):
        f = k.to(0, 0, 0, q * 90 + 45)
        parts.sign(f.to(0, -CAP - 4.75, z + 2), "NO STANDING ON THE CORE", 0, 0, 0, 7.4, 1.2, 0, "steel_yellow", "paint_black")
    k.mark("ReactorCore", 0, 0, z, 0, radius=CAP, state="running")


def pool(k):
    """Where the spent fuel cools down: a tank that hangs under the floor, with the blue light that it gives."""
    x0, y0, x1, y1 = POOL
    g = k.ghost()
    bottom = 3.0
    for a, b, c, d in ((x0 - 1.4, y0 - 1.4, x1 + 1.4, y0), (x0 - 1.4, y1, x1 + 1.4, y1 + 1.4), (x0 - 1.4, y0, x0, y1), (x1, y0, x1 + 1.4, y1)):
        k.box("tile", a, b, 0.5, c, d, HALL + 0.8)
    k.box("tile", x0, y0, 0.5, x1, y1, bottom)
    g.box("glow_pool", x0, y0, bottom, x1, y1, bottom + 0.04)
    for i in range(6):
        for j in range(9):
            x, y = x0 + 3 + i * 4.4, y0 + 4 + j * 4.5
            if (i * 3 + j) % 7 == 0:
                continue
            g.box("steel_light", x - 1.3, y - 1.3, bottom, x + 1.3, y + 1.3, bottom + 7.5)
            g.box("glow_blue" if (i + j) % 3 == 0 else "glow_pool", x - 0.9, y - 0.9, bottom + 7.5, x + 0.9, y + 0.9, bottom + 7.55)
    g.box("pool_water", x0, y0, HALL - 1.0, x1, y1, HALL - 0.95)
    for y in (33, 46, 59):
        k.light((x0 + x1) / 2, y, HALL - 3, (0.3, 0.62, 1), 1.5, 34)
    parts.rail(k, [(x0 - 0.7, y0 - 0.7), (x1 + 0.7, y0 - 0.7), (x1 + 0.7, y1 + 0.7), (x0 - 0.7, y1 + 0.7), (x0 - 0.7, y0 - 0.7)], HALL + 0.8, 3.4, bars=2)
    # The small bridge over it, with its hoist.
    b = k.to(0, 53, HALL + 4.4)
    b.box("steel_yellow", x0 - 2.6, -2.2, 0, x1 + 2.6, 2.2, 0.8)
    for x in (x0 - 2.2, x1 + 2.2):
        for y in (-1.9, 1.9):
            b.ghost().beam("steel_yellow", (x, y, -4.4), (x, y, 0), 0.5)
    b.ghost().box("steel_grey", -58, -1.6, 0.8, -53, 1.6, 4.2, 0.15)
    b.ghost().rod("steel_dark", (-55.5, 2.6, 1.6), (-55.5, 2.6, -8), 0.12, sides=6)
    b.ghost().beam("steel_dark", (-55.5, 1.6, 2.4), (-55.5, 2.8, 1.6), 0.4)
    parts.sign(g.to(0, y0 - 1.4, 0), "SPENT FUEL  -  DEEP WATER", (x0 + x1) / 2, 0, HALL + 0.42, 14, 0.7, 0, "steel_navy")


def crane(k):
    """The machine that changes the fuel with the reactor running: a bridge over all the hall and a column that hangs from it."""
    g = k.ghost()
    z = 43.6
    for s in (-1, 1):
        x = s * RAIL
        g.steel("steel_yellow", (x, -IN, z + 0.8), (x, IN, z + 0.8), 1.6, 1.6, 0.4)
        g.box("steel_light", x - 0.3, -IN, z + 1.6, x + 0.3, IN, z + 1.9)
        for y in (-78, -42, 4, 42, 78):
            k.box("steel_grey", x - 0.9, y - 0.9, HALL, x + 0.9, y + 0.9, z)
            g.box("plate_yellow", x - 1.0, y - 1.0, HALL, x + 1.0, y + 1.0, HALL + 4)
            g.box("steel_dark", x - 1.6, y - 1.6, HALL, x + 1.6, y + 1.6, HALL + 0.5)
            g.box("steel_dark", min(x, s * IN), y - 0.4, z - 1.2, max(x, s * IN), y + 0.4, z - 0.2)
    cx, cy = -4 * 2.4, 2 * 2.4
    b = k.to(0, cy, z + 1.9)
    for y in (-3.6, 3.6):
        b.ghost().box("steel_yellow", -RAIL - 0.4, y - 0.8, 0.5, RAIL + 0.4, y + 0.8, 4.0)
        for x in np.arange(-66, 67, 12):
            b.ghost().box("steel_dark", x - 0.15, y - 0.95, 0.5, x + 0.15, y + 0.95, 4.0)
    for s in (-1, 1):
        b.ghost().box("steel_dark", s * RAIL - 1.4, -5.6, 0, s * RAIL + 1.4, 5.6, 3.4)
    b.text("paint_black", "FUELLING MACHINE 1", 40, -4.42, 1.4, 1.5)
    t = b.to(cx, 0, 0)
    t.ghost().box("steel_grey", -6, -5, 4.0, 6, 5, 5.0)
    q = t.ghost()
    q.rod("pipe_white", (0, 0, -20.4), (0, 0, 17), 2.7, sides=28)
    for h in (-18, -9, 0, 8, 15):
        q.rod("steel_dark", (0, 0, h), (0, 0, h + 0.8), 3.1, sides=28)
    q.rod("steel_yellow", (0, 0, -23.2), (0, 0, -20.4), 1.5, 2.9, 24)
    q.rod("steel_dark", (0, 0, z + 1.9 - z - 1.9 - 27.0), (0, 0, -23.2), 0.8, sides=12)
    q.rod("clad", (0, 0, 17), (0, 0, 19), 2.7, 1.2, 28)
    for a in (0.8, 2.4, 3.9, 5.5):
        q.beam("steel_yellow", (math.cos(a) * 5.4, math.sin(a) * 4.6, 5), (math.cos(a) * 2.4, math.sin(a) * 2.4, 14), 0.5)
    t.collide(-2.7, -2.7, -20.4, 2.7, 2.7, 17)
    # The cabin of who drives it.
    c = t.to(10.4, -6.8, -4.2)
    c.ghost().box("clad", -3, -2.4, 0, 3, 2.4, 2.2)
    c.ghost().box("clad", -3, -2.4, 6.4, 3, 2.4, 7.0)
    for x, y, w, yaw in ((0, -2.3, 6, 0), (0, 2.3, 6, 180), (-2.9, 0, 4.6, -90), (2.9, 0, 4.6, 90)):
        parts.window(c.to(x, y, 2.2, yaw), w, 4.2, 2, 1, "steel_dark", "glass_clear", 0.2, 0.2, 0.15, solid=False)
    for x in (-2, 2):
        c.ghost().beam("steel_yellow", (x, 2, 7.0), (x, 3.2, 8.6), 0.5)
    for x in (-60, -32, 24, 52):
        for y in (-3.6, 3.6):
            b.ghost().box("glow", x - 3, y - 0.4, 0.42, x + 3, y + 0.4, 0.5)
    k.mark("FuelMachine", cx, cy, HALL, 0)


def gallery(k):
    g = k.ghost()
    r0, r1 = 44, 54.2
    start, sweep = UP[1], 360 - (UP[1] - UP[0])
    shapes.ring(k, "steel_slate", 0, 0, r0, r1, DECK - 1, DECK - 0.06, 72, start, sweep, solid=True)
    shapes.ring(g, "grate", 0, 0, r0 + 0.3, r1, DECK - 0.06, DECK, 72, start, sweep)
    shapes.ring(g, "steel_yellow", 0, 0, r0 - 0.3, r0 + 0.3, DECK - 1.6, DECK + 0.3, 72, start, sweep)
    shapes.round_rail(k, 0, 0, r0 + 0.5, DECK, 3.8, 6, start, sweep, gaps=[(330.5, 338)])
    hoist(k.to(0, 0, 0, -26))
    for i in range(24):
        a = 360 * i / 24
        if UP[0] - 3 < a < UP[1] + 3:
            continue
        g.to(0, 0, 0, a).prism("steel_slate", [(r0, DECK - 1), (r1 + 1, DECK - 1), (r1 + 1, DECK - 2.6), (r0, DECK - 1.6)][::-1], "y", -0.35, 0.35)
    a = math.radians(UP[0])
    parts.rail(k, [(math.cos(a) * r0, math.sin(a) * r0), (math.cos(a) * r1, math.sin(a) * r1)], DECK, 3.8)
    # From the hall: two flights along the north, and the landing between them on its four legs.
    rise = (DECK - HALL) / 2
    s1, s2 = 59, 49.6
    parts.stairs(k.to(-2, s1, HALL, -90), 6, rise, 22, "plate", "steel_yellow", "open")
    parts.stairs(k.to(20, s2, HALL + rise, 90), 6, rise, 22, "plate", "steel_yellow", "open")
    m = HALL + rise
    k.box("steel_slate", 20, s2 - 3.3, m - 0.8, 28, s1 + 3.3, m)
    for x in (20.6, 27.4):
        for y in (s2 - 2.6, s1 + 2.6):
            k.box("steel_grey", x - 0.5, y - 0.5, HALL, x + 0.5, y + 0.5, m - 0.8)
    for y in (s2 - 2.6, s1 + 2.6):
        g.beam("steel_grey", (20.6, y, HALL + 1), (27.4, y, m - 1), 0.4)
    parts.rail(k, [(20, s1 + 3.2), (27.9, s1 + 3.2), (27.9, s2 - 3.2), (20, s2 - 3.2)], m, 3.8)
    parts.rail(k, [(20.1, s2 + 3.4), (20.1, s1 - 3.4)], m, 3.8)
    k.box("steel_slate", -4.6, s2 - 3.2, DECK - 1, -1.8, s2 + 3.2, DECK)
    # Panels that look to the core, on the drum, and its lights.
    for deg in (150, 162, 198, 210, 330, 318):
        q = k.to(math.cos(math.radians(deg)) * 53.0, math.sin(math.radians(deg)) * 53.0, DECK, deg - 90)
        q.put("Conduit", 0, 0, 0)
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        f = k.to(math.cos(a) * 54.07, math.sin(a) * 54.07, 67.6, math.degrees(a) - 90)
        f.ghost().box("steel_dark", -2.6, -1.3, 0, 2.6, 0, 0.9)
        f.ghost().box("glow", -2.4, -1.32, 0.12, 2.4, -1.3, 0.78)
        if i % 2:
            k.light(math.cos(a) * 46, math.sin(a) * 46, 66, (1, 0.95, 0.86), 1.4, 60)
    k.mark("Overlook", 48, 0, DECK, 90, sees="core")


def hoist(k):
    """New fuel comes over the bridge to the gallery, and from there it goes down to the hall: a jib, a gate in the railing and its basket.
    x goes away from the core, through the gate."""
    g = k.ghost()
    r = 44.5
    low, high = -3.6, 3.6
    for y in (low, high):
        k.box("steel_yellow", r - 0.25, y - 0.25, DECK, r + 0.25, y + 0.25, DECK + 5)
    for z in (1.2, 2.6, 4.0):  # The gate, shut: a rail that slides.
        g.box("steel_yellow", r - 0.12, low, DECK + z, r + 0.12, high, DECK + z + 0.3)
    for y in np.arange(low + 0.9, high, 0.9):
        g.box("steel_yellow", r - 0.06, y - 0.05, DECK + 0.3, r + 0.06, y + 0.05, DECK + 4.2)
    k.collide(r - 0.2, low, DECK, r + 0.2, high, DECK + 4.4)
    k.mark("Gate", r, 0, DECK, 90, width=high - low, height=4.3)
    g.box("steel_dark", r - 0.1, -2.8, DECK + 2.6, r + 0.14, 2.8, DECK + 3.8)
    parts.sign(k.to(r + 0.14, 0, 0, 90), "FUEL HOIST", 0, 0, DECK + 3.2, 5.4, 1.1, 0, "steel_yellow", "paint_black")
    c, v = 52.6, 5.2  # The post, at one side of the way of who walks.
    k.rod("steel_yellow", (c, v, DECK), (c, v, DECK + 13), 0.6, sides=14)
    g.rod("steel_dark", (c, v, DECK), (c, v, DECK + 0.4), 1.2, sides=16)
    hook = np.array([40.4, 0.0])
    d = hook - (c, v)
    end = np.array([c, v]) + d * 1.06
    g.beam("steel_yellow", (c, v, DECK + 12.4), (*end, DECK + 12.4), 0.7, 1.1)
    g.beam("steel_yellow", (c, v, DECK + 8), (*(np.array([c, v]) + d * 0.45), DECK + 12), 0.45)
    g.box("steel_red", hook[0] - 1, hook[1] - 1, DECK + 10.4, hook[0] + 1, hook[1] + 1, DECK + 11.9, 0.1)
    z = 27.0  # Where it stopped, half way.
    g.rod("steel_dark", (*hook, z + 16.4), (*hook, DECK + 10.4), 0.09, sides=5)
    b = k.to(*hook, z)
    q = b.ghost()
    for x in (-1.1, 1.1):
        for y in (-1.1, 1.1):
            q.beam("steel_yellow", (x, y, 0), (x, y, 14.8), 0.22)
            q.rod("steel_dark", (x, y, 14.8), (0, 0, 16.4), 0.06, sides=5)
    for h in (0, 5, 10, 14.8):
        for a, e in (((-1.1, -1.1), (1.1, -1.1)), ((1.1, -1.1), (1.1, 1.1)), ((1.1, 1.1), (-1.1, 1.1)), ((-1.1, 1.1), (-1.1, -1.1))):
            q.beam("steel_yellow", (*a, h), (*e, h), 0.22)
    q.box("steel_dark", -1.1, -1.1, -0.1, 1.1, 1.1, 0.1)
    for x, y in ((-0.45, -0.45), (0.45, 0.45)):
        q.rod("steel_light", (x, y, 0.1), (x, y, 12.6), 0.36, sides=8)
        for h in (2, 5, 8, 11):
            q.rod("brass", (x, y, h), (x, y, h + 0.3), 0.43, sides=8)
    b.collide(-1.2, -1.2, 0, 1.2, 1.2, 15)
    parts.hatch(g, "paint_yellow", hook[0] - 3.4, -3.4, hook[0] + 3.2, 3.4, HALL + 0.07, 2.4, 0.8)
    g.box("steel_dark", c - 2.4, v - 0.62, DECK + 5.5, c + 2.4, v - 0.4, DECK + 6.5)
    parts.sign(k.to(c, v - 0.62, 0, 0), "NEW FUEL TO HALL", 0, 0, DECK + 6, 4.6, 0.9, 0, "steel_navy")
    k.mark("Crane", *hook, z, 0, moves="z", load="fuel")


def booth(k):
    """Of who watches over the hall: behind glass, against the south wall."""
    x0, x1, y0, y1 = -62, -8, -IN, -63
    b = k.to(0, 0, HALL)
    tall = 11.4
    n = 6
    w = (x1 - x0) / n
    b.wall("clad", (x1, y1), (x0, y1), 0, 3, 0.8)
    b.wall("clad", (x1, y1), (x0, y1), tall - 1, tall, 0.8)
    for i in range(n):
        parts.window(b.to(x0 + (i + 0.5) * w, y1, 3, 180), w, tall - 4, 2, 1, "steel_dark", "glass_clear", 0.3, 0.5, 0.2)
    b.wall("clad", (x0, y1), (x0, y0), 0, tall, 0.8)
    b.wall("clad", (x1, y0), (x1, y1), 0, tall, 0.8, [(6.2, 12.2, 0, 9.4)])
    parts.doorway(b.to(x1, y0 + 9.2, 0, 90), 6, 9.4, 0.8, "DoorGrey", 74)
    b.put("KeypadWall", x1 + 0.8, y0 + 14.6, 3.2, 90)
    b.box("steel_slate", x0 - 0.6, y0, tall, x1 + 0.6, y1 + 0.6, tall + 0.7)
    b.ghost().box("ceiling", x0 + 0.4, y0, tall - 0.12, x1 - 0.4, y1 - 0.4, tall)
    b.ghost().box("mint_floor", x0 + 0.4, y0, 0.05, x1 - 0.4, y1 - 0.4, 0.1)
    parts.sign(b.to((x0 + x1) / 2, y1 + 0.4, tall - 0.5, 180), "SHIFT SUPERVISION", 0, 0, 0, 14, 0.95, 0, "steel_navy")
    for i, name in enumerate(("DeskKeys", "DeskRods", "DeskKeys", "DeskScram", "DeskRods", "DeskKeys")):  # They look to the core.
        x = x0 + 5.8 + i * 8.5
        b.put(name, x, y1 - 0.45, 0.1)
        b.put("Armchair", x, y1 - 5.6, 0.1, 180)
        b.mark("Console", x, y1 - 0.45, 0.1, 0, kind=name)
    for i in range(3):
        b.put("ServerRack", x0 + 3 + i * 3.1, y0 + 0.1, 0.1, 180)
    b.put("Bookcase", x0 + 17, y0 + 0.1, 0.1, 180)
    b.put("Whiteboard", x0 + 39.5, y0 + 0.1, 4.0, 180)
    b.put("WallMedkit", x1 - 8.3, y0 + 0.75, 4.4, 180)
    for x in (-50, -35, -20):
        b.put("PanelLamp", x, (y0 + y1) / 2, tall - 0.12)


def around(k):
    """Against the walls of the hall: fuel, casks, panels, the pipes of the steam and the lamps."""
    g = k.ghost()
    for y in (22, 59):
        k.put("FuelRack", IN - 0.1, y, HALL, -90)
    parts.hatch(g, "paint_yellow", 56, -80, 70, -46, HALL + 0.07, 3.2, 0.7)
    for y in (-74, -63, -52):
        k.put("Cask", 63, y, HALL + 0.05, 20)
        k.mark("Container", 63, y, HALL, 0, prop="Cask")
    for i, name in enumerate(("PanelSwitches", "PanelDials", "PanelMimic", "PanelRecorders", "PanelDials")):
        k.put(name, (24.2, 39.6, 45.6, 60.7, 66.7)[i], IN - 0.05, HALL)  # Between the windows.
    k.put("Lever", 72.4 - 38, IN - 0.85, HALL)
    k.mark("Lever", 34.4, IN - 0.85, HALL, 0, does="crane")
    k.put("Extinguisher", -42, IN - 0.05, HALL + 3.4)
    for x in (-30, -18):
        k.put("PartsWall", x, IN - 0.05, HALL)
    k.put("ToolCart", -8, IN - 1.4, HALL, 0)
    k.put("LockerBank", -63.8, IN - 0.05, HALL)
    for s in (-1, 1):  # The steam: it comes up from the drums, and out to the turbines.
        y = s * 14
        g.pipe("pipe_white", [(IN + 0.2, y, 40), (77.6, y, 40), (77.6, y, HALL - 0.1)], 2.5, 18)
        k.collide(75.2, y - 2.4, HALL, 80, y + 2.4, 42)
        for z in (HALL, 27, 35):
            g.rod("steel_dark", (77.6, y, z), (77.6, y, z + 0.8), 3.0, sides=18)
        g.to(75.3, y, 23, 0).rod("steel_red", (0, 0, 0), (-1.1, 0, 0), 1.6, 1.6, 16)
    # The air: a duct along the west wall, to the stack.
    g.rod("duct", (-78.2, -70, 39.5), (-78.2, 70, 39.5), 2.6, sides=18)
    g.rod("duct", (-78.2, 58, 39.5), (-IN - 0.4, 58, 42), 2.6, sides=18)
    for y in range(-66, 70, 12):
        g.rod("steel_light", (-78.2, y, 39.5), (-78.2, y + 0.6, 39.5), 2.8, sides=18)
        g.box("steel_dark", -IN, y - 0.2, 39.2, -78, y + 0.8, 39.8)
        g.box("vent", -75.75, y + 3, 38.4, -75.55, y + 8, 40.6)
    top = DECK - 2
    for x in (-68, -34, 0, 34, 68):
        for y in (-70, 70):
            k.put("PanelLamp", x, y, top)
    for y in (-34, 0, 34):
        for x in (-66, 66):
            k.put("PanelLamp", x, y, top, 90)
    for x, y in ((-60, -62), (60, -62), (60, 62), (-60, 62)):
        k.light(x, y, 44, (1, 0.95, 0.86), 1.1, 56)
    # On the wall, over all: what it is.
    f = k.to(0, IN, 0)
    f.text("paint_white", "REACTOR 1", 8, 0, 38, 5.4, 0, font="STENCIL")
    shapes.plaque(f, -20, 0, 40, 0, 3.6)
    for a, b in (((-IN, -IN), (IN, -IN)), ((IN, -IN), (IN, IN)), ((IN, IN), (-IN, IN)), ((-IN, IN), (-IN, -IN))):
        d = (np.array(b, float) - a) / (2 * IN)
        yaw = math.degrees(math.atan2(d[1], d[0]))
        w = g.to(*a, HALL, yaw)
        w.box("clad", 0, 0, 0.05, 2 * IN, 0.12, 5.4)
        w.box("paint_yellow", 0, 0, 5.4, 2 * IN, 0.14, 5.9)


# ------------------------------------------------------------------------------- The ground floor


def low(k):
    f = k.to(0, 0, 0.5)
    g = f.ghost()
    top = HALL - 2.5
    # The shaft of the core.
    f.drum("stained", 0, 0, 0, 30, top, 56, solid=False)
    for i in range(12):
        f.to(0, 0, 0, i * 30).collide(26, -8.1, 0, 30, 8.1, top)
    for z in (2.4, 8.5):
        g.rod("paint_yellow", (0, 0, z), (0, 0, z + 0.5), 30.08, sides=56)
    for q in range(4):
        shapes.plaque(f.to(0, 0, 0, q * 90 + 45), 0, -29.95, 5.8, 0, 1.8)
    # The rooms: the way in, the bay of the gate, and the pumps behind both.
    wall, y = "two_tone", -38
    f.wall(wall, (-IN, y), (IN, y), 0, top, 1.0, [(1.4, 8.8, 0, 12), (IN - 53, IN - 45, 0, 10), (IN + 56, IN + 68, 0, 12)])
    f.wall(wall, (6, -IN), (6, y), 0, top, 1.0, [(18, 24.4, 0, 9.4)])
    f.wall(wall, (-72.4, y), (-72.4, 0.5), 0, top, 0.8)
    f.wall(wall, (-IN, 0.5), (-72.4, 0.5), 0, top, 0.8)
    parts.frame(f.to(-49, y), 8, 10, 1.0, "steel_yellow", 0.4)
    parts.frame(f.to(62, y), 12, 12, 1.0, "steel_yellow", 0.4)
    parts.doorway(f.to(6, -IN + 21.2, 0, 90), 6.4, 9.4, 1.0, "DoorGrey", 80)
    parts.plate(g, "terrazzo", -IN, -IN, 5.5, y - 0.5, 0, 0.05)
    parts.plate(g, "epoxy_dark", 6.5, -IN, IN, y - 0.5, 0, 0.05)
    parts.plate(g, "epoxy", -IN, y + 0.5, IN, IN, 0, 0.05, [(-29, -29, 29, 29)])
    parts.stairs(f.to(-77, y + 2, 0), 7, HALL - 0.5, 32, "smooth", rails=(True, True))
    parts.sign(f, "REACTOR HALL", -76.9, y - 0.5, 13.4, 8.6, 1.5, 0, "steel_navy")
    parts.sign(f, "PUMP ROOM", -49, y - 0.5, 11.6, 9, 1.5, 0, "steel_navy")
    parts.sign(f.to(5.5, -IN + 21.2, 0, -90), "EQUIPMENT BAY", 0, 0, 10.9, 9, 1.5, 0, "steel_navy")
    # Way in: one measures the dose, changes clothes, and goes up.
    f.put("Portal", -77, y - 5, 0)
    f.put("Portal", -49, y - 5, 0)
    parts.rail(f, [(-73.2, y - 5), (-52.8, y - 5)], 0, 3.8)
    parts.rail(f, [(-45.2, y - 5), (-38, y - 5), (-38, y - 0.6)], 0, 3.8)
    f.put("Reception", -26, y - 5.4, 0, 0)
    f.put("Armchair", -26, y - 2.6, 0, 0)
    for x in (-34, -21.5, -9):
        f.put("LockerBank", x, -IN + 0.1, 0, 180)
    f.put("ChangingBench", -27, -IN + 9, 0)
    f.put("ChangingBench", -14, -IN + 9, 0)
    for i in range(3):
        f.put("Shower", -5.4 + i * 5.1 - 4, y - 0.6, 0)
    f.put("ClothesRail", -75.5, -IN + 1.2, 0, 180)
    f.put("Extinguisher", -40.4, -IN + 0.1, 3.4, 180)
    f.mark("Dosimetry", -77, y - 5, 0, 0)
    f.put("Extinguisher", 14, y + 0.5, 3.4, 180)
    # The bay: the pieces are lifted from here to the hall.
    x0, y0, x1, y1 = HATCH
    parts.hatch(g, "paint_yellow", x0 + 1, y0 + 4, x1 - 1, y1, 0.07, 5, 0.8)
    f.put("Tug_0", 73, -62, 0.05, 180)
    for u, v, a in ((9.2, -44, 90), (9.2, -49.4, 90), (9.4, -46.6, 90)):
        if v != -46.6:
            f.put("MilitaryCrate", u, v, 0.05, a)
            f.mark("Container", u, v, 0.05, a, prop="MilitaryCrate")
    f.put("Cask", 53.4, -41.8 - 0.6, 0.05, 0)
    f.put("SupplyRack", 76, y - 0.6, 0.05)
    # The pumps: six, joined to the shaft by the pipes of the cold water.
    for x, y_ in ((52, 34), (30, 56), (4, 63), (-24, 57), (54, -16), (-54, -6)):
        d = np.array([x, y_], float)
        l = np.hypot(*d)
        d /= l
        f.put("MainPump", x, y_, 0.05, math.degrees(math.atan2(d[1], d[0])))
        p, q = d * (l - 3.6), d * 29.6
        g.rod("plastic_blue", (*p, 3.2), (*q, 3.2), 1.5, sides=16)
        for t in (0.25, 0.75):
            m = p + (q - p) * t
            e = (q - p) / np.hypot(*(q - p)) * 0.4
            g.rod("steel_dark", (*(m - e), 3.2), (*(m + e), 3.2), 1.85, sides=16)
        f.to(0, 0, 0, math.degrees(math.atan2(d[1], d[0]))).collide(29, -1.5, 0, l - 3, 1.5, 4.7)
        g.rod("steel_red", (*(p + (q - p) * 0.5), 4.6), (*(p + (q - p) * 0.5), 6.4), 0.2, sides=8)
        g.rod("steel_red", (*(p + (q - p) * 0.5), 6.4), (*(p + (q - p) * 0.5), 6.6), 1.0, sides=14)
    for s in (-1, 1):  # The steam goes up, over the heads.
        g.pipe("pipe_white", [(math.sqrt(900 - 196) - 0.3, s * 14, 12.4), (77.6, s * 14, 12.4), (77.6, s * 14, top)], 1.9, 16)
        for x in (42, 60):
            g.box("steel_dark", x - 0.3, s * 14 - 0.3, 14.2, x + 0.3, s * 14 + 0.3, top)
    for i, name in enumerate(("PanelDials", "PanelMimic", "PanelSwitches", "PanelRecorders")):
        f.put(name, 23.6 + 6.02 * i, y + 0.55, 0.05, 180)  # Against the wall of the bay, that has no windows.
    f.put("Lever", IN - 0.85, 44, 0.05, -90)
    f.mark("Lever", IN - 0.85, 44, 0.05, -90, does="pumps")
    for x, y_ in ((-60, -60), (-36, -60), (-12, -60), (-76, -50), (24, -46.5 + 4), (70, -52), (62, -76), (44, 8), (66, 20), (66, 62), (40, 74), (14, 76), (-14, 74), (-36, 30), (-36, -20), (36, -28), (-34, 74), (-76, 40)):
        f.put("PanelLamp", x, y_, top)
    for x in (-60, 20):
        f.put("RedLamp", x, IN - 0.1, 10)
