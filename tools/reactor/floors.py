"""What each room of the main building has, floor by floor. mainbuilding.py makes the shell; command.py, the two controls.

Each function works with the frame of its floor: the middle of the building is the origin and the floor is z = 0. The
corridor goes from y = 2 to y = 18. What is on a wall has its back on it.
"""

import math

import numpy as np

import base  # noqa: F401
import command
import controls
import furniture
import kit
import lib
import parts
import plan
import shapes
import toilets

A, B, CLEAR, Y0, Y1, FLOOR = 120, 75, 15.2, 2, 18, 17
S, N = Y0 - 0.5, Y1 + 0.5  # The faces of the corridor walls, from the rooms.
WEST = (-104.25, 18, -87.75, 44.25)  # The house of the stairs.
UP = 0.06


# ------------------------------------------------------------------------------- Tools


def room(f, mat, x0, y0, x1, y1, ceiling="ceiling", lamps=(3, 2), hole=False, base_band=None):
    """Floor, ceiling and lamps of a room."""
    g = f.ghost()
    holes = [WEST] if hole else []
    u0, v0, u1, v1 = plan.LIFT
    if x0 < u0 and x1 > u0 and y0 > 0:
        holes.append((u0 + 0.5, v0 - 0.2, min(u1 - 0.5, x1), v1 - 0.5))
    parts.plate(g, mat, x0, y0, x1, y1, 0, UP, holes)
    parts.plate(g, ceiling, x0, y0, x1, y1, CLEAR, CLEAR + 0.2, holes)
    for i in range(lamps[0]):
        for j in range(lamps[1]):
            x, y = x0 + (x1 - x0) * (i + 0.5) / lamps[0], y0 + (y1 - y0) * (j + 0.5) / lamps[1]
            if u0 - 3 < x < u1 + 3 and v0 < y < v1 + 2:
                continue
            if hole and WEST[0] - 3 < x < WEST[2] + 3 and y < WEST[3] + 2:
                continue
            f.put("PanelLamp", x, y, CLEAR)


def split(f, mat, a, b, holes=(), thick=0.8, high=CLEAR + 0.2):
    f.wall(mat, a, b, 0, high, thick, holes)


def entry(f, x, side, words, kind="DoorGrey", restricted=False, w=10, h=9.6):
    """The door of a room to the corridor. side: 1 if the room is at the north, -1 at the south."""
    y = Y1 if side > 0 else Y0
    d = f.to(x, y, 0, 0 if side > 0 else 180)  # Its -y looks to the corridor.
    parts.sign(d, words, 0, -0.5, h + 1.15, min(15, 3 + len(words) * 0.62), 1.25, 0, "steel_red" if restricted else "steel_navy")
    if restricted:
        parts.frame(d, w, h, 1.0, "steel_yellow", 0.35, 0.3)
        g = d.ghost()
        g.box("steel_dark", -5.2, 0.55, 11.05, 12.4, 1.75, 11.6)
        d.put("ArmorLeaf", 7.4, 1.2, 0.02, 0, tag="door")
        d.mark("ArmoredDoor", 0, 1.2, 0, 0, width=9, height=10.6, slides=9)
        d.put("KeypadWall", -6.7, -0.9, 3.2, 0)
        d.mark("Keypad", -6.7, -0.9, 3.2, 0, opens="ArmoredDoor")
        d.put("RedLamp", 7.4, -0.5, 10.6)
    else:
        parts.doorway(d, w, h, 1.0, kind, 82, both=True)


def inner(f, x, y, yaw, words=None, kind="DoorGrey", w=6, h=9.4, thick=0.8, swing=82):
    """A door in a wall inside a room. The hole has to be there: 6 x 9.4."""
    d = f.to(x, y, 0, yaw)
    parts.doorway(d, w, h, thick, kind, swing)
    if words:
        parts.sign(d, words, 0, -thick / 2, h + 1.0, max(5, len(words) * 0.62 + 1.4), 1.1, 0, "steel_navy")


def loot(f, name, x, y, yaw=0, z=UP):
    f.put(name, x, y, z, yaw)
    f.mark("Container", x, y, z, yaw, prop=name)


def screen(f, picture, x, y, z, w, h, yaw=0):
    furniture.screen(f.ghost(), "screen_plant_" + picture, w, h, x, y, z, yaw, 0, "steel_dark", 0.4)


def bars(f, a, b, low=UP, high=CLEAR, every=1.3):
    """Bars on y = 0, along x, as those of the armory of the air base."""
    g = f.ghost()
    n = max(1, round((b - a) / every))
    for i in range(n + 1):
        g.rod("steel_dark", (a + (b - a) * i / n, 0, low), (a + (b - a) * i / n, 0, high), 0.09, sides=5, caps=False)
    m = max(1, round((high - low) / 5))
    for i in range(m + 1):
        z = low + (high - low - 0.3) * i / m
        g.box("steel_dark", a, -0.2, z, b, 0.2, z + 0.3)
    f.collide(a, -0.15, low, b, 0.15, high)


def gate(f, w=5, swing=80, locked=False):
    """A gate of bars whose hinge is the origin, in a hole w wide along x and 9.4 high."""
    name = f"BarGate{w * 10:.0f}"
    if name not in f.store.props:  # A piece of its own, so that it can move.
        leaf = kit.prop(f.store, name)
        bars(leaf, 0, w - 0.3, 0.2, 9.2, 0.8)
        for x in (0.12, w - 0.42):
            leaf.box("steel_dark", x - 0.12, -0.12, 0.2, x + 0.12, 0.12, 9.2)
        leaf.ghost().box("steel_light", w - 1.1, -0.24, 4.2, w - 0.4, 0.24, 5.2)
    f.put(name, 0, 0, 0, 0 if locked else swing, tag="door")
    f.mark("Door", 0, 0, 0, 0, width=w, height=9.4, kind="bars", locked=locked)


def fence(f, long, gates=(), w=5):
    """Bars from wall to wall along x from the origin, with gates: (where, locked)."""
    at = 0
    for x, locked in gates:
        bars(f, at, x)
        bars(f, x, x + w, 9.4)
        for q in (x, x + w):
            f.box("steel_dark", q - 0.25, -0.25, UP, q + 0.25, 0.25, CLEAR)
        gate(f.to(x + 0.15, 0, 0), w, 82, locked)
        at = x + w
    bars(f, at, long)


def papers(f, rng, x0, y0, x1, y1, n):
    """Those that ran left papers behind."""
    g = f.ghost()
    for _ in range(n):
        g.to(rng.uniform(min(x0, x1), max(x0, x1)), rng.uniform(y0, y1), UP + 0.01, rng.uniform(0, 360)).box("plastic_white", -0.4, -0.55, 0, 0.4, 0.55, 0.012)


def seats(f, spots, name="Armchair"):
    for x, y, yaw in spots:
        f.put(name, x, y, UP, yaw)


def lane(f, x0, y0, x1, y1):
    parts.line(f, "paint_yellow", (x0, y0), (x1, y1), 0.35, UP + 0.02)


# ------------------------------------------------------------------------------- Furniture of its own


def props(store):
    if "Scanner" in store.props:
        return

    def new(name):
        p = kit.prop(store, name)
        return p, p.ghost()

    p, g = new("Scanner")  # Of bags: 13 x 4, they go along x and who looks at it is at -y.
    g.box("steel_dark", -6.5, -1.3, 1.9, 6.5, 1.3, 2.3)
    for x in np.arange(-6.2, 6.3, 0.62):
        g.rod("steel_light", (x, -1.2, 2.36), (x, 1.2, 2.36), 0.2, sides=8)
    for x in (-6, 6):
        g.box("steel_grey", x - 0.2, -1.2, 0, x + 0.2, 1.2, 1.9)
    g.box("clad_light", -3, -2, 0, 3, 2, 5.6, 0.15)
    g.box("steel_dark", -3.05, -1.2, 2.3, 3.05, 1.2, 4.6)
    furniture.screen(g, "screen_plant_gates", 2.2, 1.4, 0, -1.4, 6.6, 0, 0)
    g.box("steel_dark", -0.2, -1.3, 5.6, 0.2, -0.9, 6.2)
    g.box("card", -5.6, -0.8, 2.56, -4.0, 0.7, 3.6)
    p.collide(-6.5, -2, 0, 6.5, 2, 5.6)

    p, g = new("Cot")  # Of a cell: 3.4 x 7.6 with its head at y = 0.
    g.box("steel_grey", -1.7, -7.6, 1.3, 1.7, 0, 1.6)
    for x in (-1.5, 1.5):
        for y in (-7.3, -0.3):
            g.box("steel_grey", x - 0.14, y - 0.14, 0, x + 0.14, y + 0.14, 1.3)
    g.box("canvas_grey", -1.6, -7.5, 1.6, 1.6, -0.1, 2.05, 0.15)
    g.box("linen", -1.1, -1.7, 2.05, 1.1, -0.4, 2.4, 0.15)
    p.collide(-1.7, -7.6, 0, 1.7, 0, 2.05)

    p, g = new("CellToilet")  # Of steel, with its sink; its back at y = 0.
    g.box("steel_light", -1.1, -1.1, 0, 1.1, 0, 4.0, 0.08)
    g.rod("steel_light", (0, -1.7, 0), (0, -1.7, 1.6), 0.75, 0.95, 14)
    g.rod("steel_dark", (0, -1.7, 1.6), (0, -1.7, 1.63), 0.7, sides=14)
    g.rod("steel_dark", (0, -0.6, 4.0), (0, -0.6, 4.02), 0.42, sides=12)
    p.collide(-1.1, -2.5, 0, 1.1, 0, 4)

    p, g = new("Turbine")  # 84 long, along x, with its generator at +x: 13 wide and 13 high.
    g.box("coping", -42, -7, 0, 42, 7, 2.2, 0.2)
    p.collide(-42, -7, 0, 42, 7, 2.2)
    for x in np.arange(-40, 41, 8):
        g.box("steel_yellow", x - 0.3, -7.05, 1.7, x + 3, -6.95, 2.1)
        g.box("steel_yellow", x - 0.3, 6.95, 1.7, x + 3, 7.05, 2.1)
    g.rod("steel_light", (-40, 0, 6.8), (40, 0, 6.8), 0.7, sides=14)
    for a, b, r0, r1, m in ((-38, -28, 2.6, 4.0, "clad"), (-25, -10, 4.4, 5.9, "clad"), (-10, 5, 5.9, 4.4, "clad"), (8, 12, 2.4, 2.4, "steel_grey")):
        g.rod(m, (a, 0, 6.8), (b, 0, 6.8), r0, r1, 28)
        for x in (a, b - 0.5):
            r = r0 if x == a else r1
            g.rod("steel_dark", (x, 0, 6.8), (x + 0.5, 0, 6.8), r + 0.35, sides=28)
        g.box("steel_dark", a + 0.4, -r0 * 0.72, 2.2, b - 0.4, r0 * 0.72, 5)
        p.collide(a, -max(r0, r1), 2.2, b, max(r0, r1), 6.8 + max(r0, r1))
    for x in (-26.5, 6.5, 13.5):  # Bearings
        g.box("steel_yellow", x - 1.1, -2, 2.2, x + 1.1, 2, 8.6, 0.2)
    g.rod("steel_slate", (15, 0, 6.8), (36, 0, 6.8), 4.7, sides=28)
    for x in np.arange(16.5, 35.5, 1.5):
        g.rod("steel_dark", (x, 0, 6.8), (x + 0.35, 0, 6.8), 4.95, sides=28)
    g.box("steel_dark", 15.5, -3.6, 2.2, 35.5, 3.6, 4.4)
    g.rod("steel_yellow", (36, 0, 6.8), (40, 0, 6.8), 2.6, sides=20)
    g.box("steel_grey", 22, -2, 11, 30, 2, 12.6, 0.15)
    p.collide(15, -4.8, 2.2, 40, 4.8, 12)
    for x in (-33, -14, -6):  # Bolts of the casings, and the pipes that join them.
        for s in (-1, 1):
            g.rod("pipe_white", (x, s * 5.4, 2.2), (x, s * 5.4, 9.4), 0.7, sides=12)
            g.rod("pipe_white", (x, s * 5.4, 9.4), (x, 0, 11.2), 0.7, sides=12)
    g.text("paint_white", "TG-1", 25, -4.95, 6.2, 2.2, font="STENCIL")

    p, g = new("Diesel")  # A generator with its engine: 24 x 7 along x, 10.5 high; it is used from -y.
    g.box("steel_dark", -12, -3, 0, 12, 3, 0.9)
    g.box("steel_yellow", -11, -2.2, 0.9, 2, 2.2, 5.0, 0.2)
    g.box("steel_yellow", -10.4, -1.4, 5.0, 1.4, 1.4, 6.8, 0.2)
    for i in range(6):
        x = -9.6 + i * 1.9
        g.box("steel_dark", x, -1.9, 5.0, x + 1.3, 1.9, 6.1, 0.1)
        g.rod("steel_light", (x + 0.65, -2.25, 3.4), (x + 0.65, -2.45, 3.4), 0.55, sides=12)
    g.rod("rust", (-10, 0.9, 7.2), (1, 0.9, 7.2), 0.55, sides=12)
    g.rod("rust", (1, 0.9, 7.2), (1, 0.9, 11.3), 0.55, sides=12)
    g.box("vent", -12, -2.6, 0.9, -11, 2.6, 6.6)
    g.rod("steel_slate", (2.4, 0, 3.6), (9.6, 0, 3.6), 2.6, sides=22)
    for x in (3, 5, 7, 9):
        g.rod("steel_dark", (x, 0, 3.6), (x + 0.3, 0, 3.6), 2.75, sides=22)
    g.box("clad_light", 9.8, -2.2, 0.9, 11.8, 2.2, 7.4, 0.1)
    furniture.screen(g, "screen_plant_status", 1.5, 1.0, 10.8, -2.28, 6.2)
    for i in range(3):
        g.box(("glow_green", "glow_amber", "glow_red")[i], 10.2 + i * 0.5, -2.28, 4.8, 10.5 + i * 0.5, -2.2, 5.1)
    p.collide(-12, -3, 0, 12, 3, 7)

    p, g = new("FeedPump")  # Lying, 13 x 5 along x: the motor at -x.
    g.box("coping", -6.5, -2.5, 0, 6.5, 2.5, 0.9)
    g.rod("plastic_blue", (-6, 0, 3.1), (-0.6, 0, 3.1), 1.8, sides=20)
    for x in np.arange(-5.6, -1, 0.7):
        g.rod("steel_navy", (x, 0, 3.1), (x + 0.25, 0, 3.1), 1.95, sides=20)
    g.box("steel_dark", -5.4, -1.4, 0.9, -1.2, 1.4, 1.8)
    g.rod("steel_yellow", (-0.6, 0, 3.1), (1.6, 0, 3.1), 0.9, sides=14)
    g.rod("steel_grey", (1.6, 0, 3.1), (4.6, 0, 3.1), 2.1, sides=22)
    g.box("steel_dark", 1.8, -1.4, 0.9, 4.4, 1.4, 1.8)
    g.rod("steel_grey", (3.1, 0, 5), (3.1, 0, 7.4), 0.9, sides=14)
    g.rod("steel_dark", (3.1, 0, 7.0), (3.1, 0, 7.4), 1.3, sides=14)
    g.rod("steel_grey", (4.6, 0, 3.1), (6.3, 0, 3.1), 0.9, sides=14)
    p.collide(-6.5, -2.5, 0, 6.5, 2.5, 5.2)

    p, g = new("Switchgear")  # Electric cabinets on a wall: 12 x 3 x 11.
    for i in range(4):
        x = -6 + i * 3
        g.box("steel_grey", x + 0.04, -3, 0.3, x + 2.96, 0, 11, 0.05)
        g.box("steel_dark", x + 0.5, -3.06, 7.6, x + 2.5, -3, 10)
        for j in range(2):
            g.rod("plastic_white", (x + 1 + j, -3.06, 9.2), (x + 1 + j, -3.12, 9.2), 0.38, sides=12)
            g.box(("glow_green", "glow_red")[(i + j) % 2], x + 0.8 + j, -3.12, 8.0, x + 1.15 + j, -3.05, 8.3)
        g.box("steel_yellow", x + 0.9, -3.05, 5.4, x + 2.1, -3, 6.6)
        g.box("alloy", x + 2.4, -3.2, 4.2, x + 2.6, -3, 5.2)
        g.box("vent", x + 0.5, -3.05, 0.8, x + 2.5, -3, 2.6)
    g.box("steel_dark", -6, -2.8, 0, 6, 0, 0.3)
    p.collide(-6, -3, 0, 6, 0, 11)

    p, g = new("LabBench")  # An island 14 x 5 with sinks, bottles, scales and a microscope on each side.
    g.box("shell", -6.8, -2.2, 0.3, 6.8, 2.2, 3.1)
    g.box("steel_dark", -6.6, -2.0, 0, 6.6, 2.0, 0.3)
    g.box("epoxy_dark", -7, -2.5, 3.1, 7, 2.5, 3.35, 0.05)
    g.box("steel_light", -6.6, -0.35, 5.2, 6.6, 0.35, 5.35)
    for x in (-6.5, 0, 6.5):
        g.box("steel_light", x - 0.1, -0.1, 3.35, x + 0.1, 0.1, 6)
    for i in range(7):
        for s in (-1, 1):
            g.box("alloy", -6.4 + i * 1.95, s * 2.2, 2.5, -5.2 + i * 1.95, s * 2.28, 2.65)
    rng = np.random.default_rng(12)
    for i in range(22):
        x, m = -6.2 + i * 0.57, ("glass", "plastic_orange", "tile_mint", "glass_dark", "plastic_white", "plastic_blue")[rng.integers(6)]
        g.rod(m, (x, 0, 5.35), (x, 0, 5.35 + rng.uniform(0.4, 0.9)), 0.17, sides=8)
        if i % 3 == 0:
            g.rod(m, (x, (-1) ** i * 1.1, 3.35), (x, (-1) ** i * 1.1, 4.1), 0.3, 0.12, 10)
    for x, s in ((-4.6, -1), (3.4, 1)):  # Microscopes
        y = s * 1.5
        g.box("steel_dark", x - 0.4, y - 0.5, 3.35, x + 0.4, y + 0.5, 3.5)
        g.beam("steel_white", (x, y - s * 0.35, 3.5), (x, y - s * 0.3, 4.6), 0.25)
        g.beam("steel_dark", (x, y - s * 0.4, 4.6), (x, y + s * 0.35, 4.9), 0.2)
        g.rod("steel_light", (x, y + s * 0.1, 3.9), (x, y + s * 0.1, 4.7), 0.12, sides=8)
    for x, s in ((4.6, -1), (-3.2, 1)):  # Sinks
        g.rod("steel_dark", (x, s * 1.5, 3.36), (x, s * 1.5, 3.38), 0.6, sides=14)
        g.pipe("alloy", [(x, s * 0.7, 3.35), (x, s * 0.7, 4.5), (x, s * 1.3, 4.4)], 0.08, 6)
    furniture.screen(g, "screen_plant_radiation", 1.8, 1.1, 0.8, -1.2, 4.2, 0, 0)
    g.box("steel_dark", 0.5, -1.15, 3.33, 1.1, -0.95, 3.7)
    p.collide(-7, -2.5, 0, 7, 2.5, 3.35)

    p, g = new("FumeHood")  # 7 x 3.4 x 11 on a wall: what gives off gas is handled behind its glass.
    g.box("shell", -3.5, -3.4, 0, 3.5, 0, 3.2)
    g.box("epoxy_dark", -3.5, -3.5, 3.2, 3.5, 0, 3.4)
    for x in (-3.5, 3.1):
        g.box("shell", x, -3.4, 3.4, x + 0.4, 0, 9.5)
    g.box("shell", -3.5, -0.3, 3.4, 3.5, 0, 9.5)
    g.box("shell", -3.5, -3.4, 8.6, 3.5, 0, 11)
    g.box("glass", -3.1, -3.3, 5.4, 3.1, -3.2, 8.6)
    g.box("alloy", -3.1, -3.4, 5.2, 3.1, -3.1, 5.45)
    g.box("glow_cold", -2.5, -2.4, 8.52, 2.5, -1.4, 8.6)
    for i, m in enumerate(("glass", "glow_toxic", "plastic_orange", "glass")):
        g.rod(m, (-2.1 + i * 1.35, -1.7, 3.4), (-2.1 + i * 1.35, -1.7, 4.5), 0.42, 0.18, 12)
    g.rod("duct", (0, -1.6, 11), (0, -1.6, 15.2), 0.9, sides=14)
    p.light(0, -2, 7.5, (0.9, 0.97, 1), 0.3, 10)
    p.collide(-3.5, -3.5, 0, 3.5, 0, 11)

    p, g = new("Glovebox")  # A sealed box with its gloves: 9 x 3.6, used from -y.
    for x in (-4, 4):
        for y in (-1.4, 1.4):
            g.box("steel_dark", x - 0.15, y - 0.15, 0, x + 0.15, y + 0.15, 3)
    g.box("steel_light", -4.4, -1.8, 3, 4.4, 1.8, 3.4)
    g.hexa("steel_light", [(-4.4, 0.6, 3.4), (4.4, 0.6, 3.4), (4.4, 1.8, 3.4), (-4.4, 1.8, 3.4)], [(-4.4, 0.6, 6.4), (4.4, 0.6, 6.4), (4.4, 1.8, 6.4), (-4.4, 1.8, 6.4)])
    for x in (-4.4, 4.2):
        g.prism("steel_light", [(-1.8, 3.4), (0.6, 3.4), (0.6, 6.4), (-0.6, 6.4)], "x", x, x + 0.2)
    g.mesh("glass", [(-4.2, -1.75, 3.4), (4.2, -1.75, 3.4), (4.2, -0.55, 6.4), (-4.2, -0.55, 6.4)], [(0, 1, 2, 3), (3, 2, 1, 0)])
    g.box("steel_light", -4.4, -0.6, 6.4, 4.4, 1.8, 6.7)
    for x in (-3, -1.6, 1.6, 3):
        g.rod("steel_dark", (x, -1.72, 4.2), (x, -1.45, 4.3), 0.5, sides=14)
        g.rod("rubber", (x, -1.5, 4.2), (x * 0.9, 0.0, 3.8), 0.36, 0.22, 10)
    for x in (-0.6, 0.6):
        g.rod("steel_yellow", (x, 0.2, 3.4), (x, 0.2, 4.2), 0.3, sides=10)
    g.box("steel_light", 4.4, -0.6, 3.6, 6, 1.0, 5.2, 0.1)
    p.collide(-4.4, -1.8, 0, 6, 1.8, 6.7)

    p, g = new("WasteDrum")  # Yellow, with the trefoil.
    p.lathe("steel_yellow", 0, 0, [(0, 0), (1.15, 0), (1.2, 0.1), (1.12, 0.15), (1.12, 1.15), (1.2, 1.22), (1.12, 1.29), (1.12, 2.35), (1.2, 2.42), (1.12, 2.49), (1.12, 3.5), (1.2, 3.55), (1.15, 3.62), (0, 3.58)], 18)
    shapes.plaque(g, 0, -1.13, 1.82, 0, 0.42, "paint_white")
    p.collide(-1.1, -1.1, 0, 1.1, 1.1, 3.6)

    p, g = new("DrumRack")  # Two rows of them lying on a wall: 12 x 4 x 9.
    for x in (-6, -2, 2, 6):
        for y in (-3.8, -0.2):
            g.box("steel_slate", x - 0.15, y - 0.15, 0, x + 0.15, y + 0.15, 9)
    for z in (0.5, 4.8):
        for y in (-3.4, -0.6):
            g.box("steel_slate", -6, y - 0.15, z - 0.3, 6, y + 0.15, z)
        for i in range(4):
            x = -4.5 + i * 3
            if (i, z) == (2, 4.8):
                continue
            g.rod("steel_yellow", (x, -3.8, z + 1.2), (x, -0.2, z + 1.2), 1.15, sides=18)
            for y in (-3.8, -2.6, -1.4, -0.35):
                g.rod("steel_dark", (x, y, z + 1.2), (x, y + 0.14, z + 1.2), 1.22, sides=18)
            shapes.plaque(g, x, -3.82, z + 1.2, 0, 0.6, "paint_white")
    p.collide(-6, -4, 0, 6, 0, 9)

    p, g = new("WasteCube")  # 5.6 of concrete with its lid and its lugs.
    g.box("smooth", -2.8, -2.8, 0.5, 2.8, 2.8, 5.0, 0.2)
    g.box("coping", -2.9, -2.9, 5.0, 2.9, 2.9, 5.6, 0.15)
    for x in (-1.8, 1.8):
        g.box("steel_dark", x - 0.5, -2.8, 0, x + 0.5, 2.8, 0.5)
        for y in (-2, 2):
            g.pipe("steel_yellow", [(x - 0.3, y, 5.6), (x - 0.3, y, 6.1), (x + 0.3, y, 6.1), (x + 0.3, y, 5.6)], 0.09, 6)
    for a in (0, 180):
        shapes.plaque(g.to(0, 0, 0, a), 0, -2.8, 2.8, 0, 1.0)
    p.collide(-2.8, -2.8, 0, 2.8, 2.8, 5.6)

    p, g = new("Centrifuge")  # On the floor: 4 x 4.
    g.box("shell", -2, -2, 0.2, 2, 2, 3.6, 0.2)
    g.box("steel_dark", -1.8, -1.8, 0, 1.8, 1.8, 0.2)
    g.rod("steel_light", (0, 0.2, 3.6), (0, 0.2, 4.0), 1.6, sides=20)
    g.rod("steel_dark", (0, 0.2, 4.0), (0, 0.2, 4.03), 1.2, sides=20)
    g.box("steel_dark", -1.4, -2.05, 2.4, 1.4, -1.98, 3.3)
    g.box("glow_green", -1.1, -2.1, 2.75, -0.2, -2.04, 3.05)
    g.rod("steel_red", (0.8, -2.05, 2.9), (0.8, -2.2, 2.9), 0.2, sides=10)
    p.collide(-2, -2, 0, 2, 2, 4)

    p, g = new("Autoclave")  # A round door in a cabinet of steel: 5 x 4 x 8, its back at y = 1.6.
    g.box("steel_light", -2.5, -2.4, 0, 2.5, 1.6, 8, 0.1)
    g.rod("steel_dark", (0, -2.4, 4.2), (0, -2.55, 4.2), 1.75, sides=24)
    g.rod("alloy", (0, -2.55, 4.2), (0, -2.85, 4.2), 1.55, sides=24)
    for i in range(3):
        a = math.pi * i / 3
        g.beam("steel_dark", (-math.cos(a) * 0.9, -2.95, 4.2 - math.sin(a) * 0.9), (math.cos(a) * 0.9, -2.95, 4.2 + math.sin(a) * 0.9), 0.14)
    for x in (-1.4, 0, 1.4):
        g.rod("plastic_white", (x, -2.4, 7.0), (x, -2.5, 7.0), 0.42, sides=12)
    p.collide(-2.5, -2.4, 0, 2.5, 1.6, 8)

    p, g = new("ArchiveRack")  # Shelves of files: 12 x 2.6 x 10, open to both sides.
    rng = np.random.default_rng(31)
    for x in (-6, -2, 2, 6):
        for y in (-1.2, 1.2):
            g.box("steel_slate", x - 0.12, y - 0.1, 0, x + 0.12, y + 0.1, 10)
    for i in range(5):
        z = 0.4 + i * 2.05
        g.box("steel_light", -6, -1.3, z, 6, 1.3, z + 0.12)
        x = -5.8
        while x < 4.6 and i < 5:
            w = rng.uniform(0.7, 1.5)
            if rng.random() < 0.85:
                g.box(("card", "card", "cream", "steel_green")[rng.integers(4)], x, -1.1, z + 0.12, x + w - 0.08, 1.1, z + rng.uniform(1.0, 1.7) if i < 4 else z + 1.0)
            x += w
    p.collide(-6, -1.3, 0, 6, 1.3, 10)

    p, g = new("Bunk")  # Two beds: 4 x 8, its head at y = 0.
    for x in (-1.9, 1.9):
        for y in (-7.8, -0.2):
            g.box("steel_green", x - 0.13, y - 0.13, 0, x + 0.13, y + 0.13, 7.4)
    for z in (1.5, 5.2):
        g.box("steel_green", -1.9, -7.8, z, 1.9, -0.2, z + 0.25)
        g.box("linen", -1.75, -7.7, z + 0.25, 1.75, -0.3, z + 0.75, 0.15)
        g.box("blue_cloth", -1.8, -7.75, z + 0.4, 1.8, -2.4, z + 0.82, 0.12)
        g.box("linen", -1.1, -1.8, z + 0.75, 1.1, -0.5, z + 1.1, 0.14)
    p.collide(-2, -7.9, 0, 2, 0, 6)

    p, g = new("Manipulator")  # Over the window of a hot cell: the two arms that repeat what the hands do. Back at y = 0.
    for x in (-1.7, 1.7):
        g.rod("steel_light", (x, 1.4, 8.6), (x, -1.6, 8.6), 0.32, sides=12)
        g.rod("steel_dark", (x, -1.6, 8.6), (x, -1.6, 8.2), 0.42, sides=12)
        g.rod("steel_light", (x, -1.6, 8.4), (x * 0.9, -2.2, 4.6), 0.2, sides=10)
        g.box("plastic_dark", x * 0.9 - 0.2, -2.6, 4.1, x * 0.9 + 0.2, -2.0, 4.7, 0.05)
        g.rod("steel_red", (x * 0.9, -2.3, 4.7), (x * 0.9, -2.3, 5.1), 0.12, sides=8)

    p, g = new("DiningTable")  # 9 x 4
    g.box("steel_white", -4.5, -2, 2.7, 4.5, 2, 2.95, 0.05)
    for x in (-3.6, 3.6):
        g.box("steel_dark", x - 0.15, -1.5, 0, x + 0.15, 1.5, 0.2)
        g.box("steel_dark", x - 0.15, -0.2, 0.2, x + 0.15, 0.2, 2.7)
    for x, y in ((-3, 0.9), (-0.4, -1), (2.6, 0.8)):
        g.rod("steel_light", (x, y, 2.95), (x, y, 3.02), 0.6, sides=14)
        g.rod("ceramic", (x + 0.95, y, 2.95), (x + 0.95, y, 3.35), 0.18, sides=10)
    p.collide(-4.5, -2, 0, 4.5, 2, 2.95)

    p, g = new("Kitchen")  # 14 x 2.6 on a wall, with a refrigerator at its right.
    g.box("steel_dark", -6.9, -2.1, 0, 3.9, 0, 0.3)  # Its plinth.
    g.box("clad_light", -7, -2.4, 0.3, 4, 0, 3.0)
    g.box("steel_light", -7, -2.5, 3.0, 4, 0, 3.2)
    g.box("clad_light", -7, -1.5, 6.4, 4, 0, 9.4)
    for i in range(5):
        x = -7 + i * 2.2
        g.box("steel_dark", x, -2.44, 0.3, x + 0.05, -2.4, 3)
        g.box("steel_dark", x, -1.54, 6.4, x + 0.05, -1.5, 9.4)
        g.box("alloy", x + 1.6, -2.5, 2.3, x + 1.75, -2.4, 2.8)
    g.rod("steel_dark", (-4.6, -1.2, 3.2), (-4.6, -1.2, 3.22), 0.7, sides=14)
    g.pipe("alloy", [(-4.6, -0.3, 3.2), (-4.6, -0.3, 4.4), (-4.6, -1, 4.3)], 0.08, 6)
    g.box("steel_dark", -1, -1.9, 3.2, 1.2, -0.4, 4.6, 0.08)
    g.box("glass_dark", -0.85, -1.95, 3.4, 0.6, -1.9, 4.4)
    g.box("steel_white", 4.2, -2.8, 0, 7, 0, 8.4, 0.12)
    g.box("clad_light", 3.9, -1.4, 6.5, 4.3, 0, 8.3)  # Between the cupboards and the refrigerator.
    g.box("steel_dark", 4.2, -2.84, 5.2, 7, -2.8, 5.28)
    for z in (3.4, 5.8):
        g.box("alloy", 4.5, -3.0, z, 4.65, -2.8, z + 1.4)
    p.collide(-7, -2.5, 0, 4, 0, 3.2)
    p.collide(-7, -1.5, 6.4, 4, 0, 9.4)
    p.collide(4.2, -2.8, 0, 7, 0, 8.4)


# ------------------------------------------------------------------------------- First floor


def one(f):
    g = f.ghost()
    rng = np.random.default_rng(1)
    wall = "two_tone"
    # ---- Lobby: x -30..45. From the front door one goes through the gates and past the counter.
    room(f, "terrazzo", -29.6, -B, 44.6, S, lamps=(3, 3))
    split(f, wall, (-30, -B), (-30, S), ())
    split(f, wall, (45, -B), (45, S), [(33, 39, 0, 9.4)])
    inner(f, 45, -39, 90, "SECURITY", thick=0.8)
    shapes.disc(g, "clad", 0, -57, 8.5, UP + 0.01, sides=48)
    shapes.disc(g, "paint_yellow", 0, -57, 7.7, UP + 0.02, sides=48)
    shapes.trefoil(g, "paint_black", 0, -57, 6.6, z=UP + 0.03)
    # The barrier, from wall to wall: glass, and two portals with their scanner.
    y = -33
    parts.glazed(f, (-29.6, y), (-6.6, y))
    parts.glazed(f, (27.8, y), (44.6, y))
    for x in (-3, 4.2):
        f.put("Portal", x, y, UP)
    f.box("steel_dark", -0.3, y - 0.3, 0, 1.5, y + 0.3, 4)
    f.box("steel_dark", 7.6, y - 0.3, 0, 8.2, y + 0.3, 4)
    f.put("Scanner", 18, y - 0.0, UP)
    parts.rail(f, [(8.2, y), (11.4, y)], 0, 3.8)
    parts.rail(f, [(24.6, y), (27.8, y)], 0, 3.8)
    f.put("Reception", -17.5, -40, UP)
    seats(f, [(-21.5, -37.4, 0), (-14.5, -37.4, 0)])
    parts.sign(g, "ALL PASSES MUST BE SHOWN", -18, y - 0.25, 12.6, 16, 1.4, 0, "steel_navy")  # It hangs over the glass.
    for x in (-24.6, -11.4):
        g.rod("steel_dark", (x, y - 0.15, 12.6), (x, y - 0.15, CLEAR), 0.09, sides=6)
    f.mark("Checkpoint", 0.6, y, 0, 0)
    for yy in (-68, -59):
        f.put("Bench", -27.9, yy, UP, 90)
    f.put("Plant", -27.6, -52, UP)
    for yy in (-68, -59):
        f.put("Bench", 42.9, yy, UP, -90)
    f.put("Plant", 42.6, -52, UP)
    f.put("Plant", -27.4, -28, UP)
    loot(f, "VendingMachine", -27.4, -20, 90)
    loot(f, "VendingMachine", -27.4, -14, 90)
    f.put("Sofa", 42.6, -14, UP, -90)
    f.put("Sofa", 42.6, -25, UP, -90)
    f.put("Extinguisher", -26.2, S, 3.4, 0)
    screen(f, "radiation", 36, S - 0.45, 8, 8, 5)
    screen(f, "gates", -20.5, S - 0.45, 8, 8, 5)
    for x in (-12.5, 27.5):
        f.box("clad", x - 0.7, Y0 - 0.7, 0, x + 0.7, Y0 + 0.7, 12.5)
    papers(f, rng, -24, -50, 38, -6, 26)
    # ---- Locker rooms: two, that open to a hall with the clean clothes.
    room(f, "tile", -A, -B, -75.4, -10.4, lamps=(2, 3))
    room(f, "tile", -74.6, -B, -30.4, -10.4, lamps=(2, 3))
    room(f, "terrazzo", -A, -9.6, -30.4, S, lamps=(4, 1))
    split(f, "tile", (-A, -10), (-30, -10), [(22, 28, 0, 9.4), (62, 68, 0, 9.4)])
    split(f, "tile", (-75, -B), (-75, -10))
    entry(f, -75, -1, "LOCKER ROOMS", "DoorWhite")
    inner(f, -95, -10, 0, "LOCKERS A", "DoorWhite")
    inner(f, -55, -10, 0, "LOCKERS B", "DoorWhite")
    for x in (-107, -44):
        f.put("SupplyRack", x, S, UP, 0)
    f.put("ClothesRail", -92, S - 1.2, UP, 0)
    f.put("ClothesRail", -58, S - 1.2, UP, 0)
    f.put("SupplyRack", -A, -4, UP, 90)
    f.put("Bench", -75, -9.6 + 1.6, UP, 180)
    f.put("Bin", -32, -8, UP)
    for s, words in ((-1, "A"), (1, "B")):  # Rows of lockers that come out of the wall between both, with a bench in each lane.
        wall_x = -75 + s * 0.4
        for i in range(3):
            y = -27 - i * 15.4
            for j in range(2):
                x = wall_x + s * (6 + j * 12)
                f.put("LockerBank", x, y, UP, 0)
                f.put("LockerBank", x, y + 0.02, UP, 180)
            f.put("ChangingBench", wall_x + s * 11, y - 7.2, UP)
        out = -A if s < 0 else -30.4  # The showers, at the other side.
        for i in range(5):
            f.put("Shower", out, -66 + i * 5.05, UP, 90 if s < 0 else -90)
        f.put("Sinks", wall_x, -17.4, UP, 90 * s)
        x = plan.WC["lockers A" if s < 0 else "lockers B"][0]
        toilets.cabins(f, x, -10.4, 0, 3, (0, 78, 24) if s < 0 else (60, 0, 100))
        toilets.sign(f, x + 7.5, -10.4, 9.8, 0)
        f.put("Bin", out - s * 2, -36, UP)
        loot(f, "Locker", out - s * 1.6, -31, 90 if s < 0 else -90)
        loot(f, "Locker", out - s * 1.6, -28.4, 90 if s < 0 else -90)
        papers(f, rng, wall_x + s * 26, -60, wall_x + s * 36, -14, 5)
    # ---- Security control: badges and dosimeters; the room of the guards is behind glass.
    room(f, "epoxy_dark", 45.4, -B, A, S, lamps=(3, 3))
    entry(f, 82.5, -1, "SECURITY CONTROL")
    parts.glazed(f, (45.4, -26), (84, -26), [(30, "GUARDS")])
    parts.glazed(f, (84, -26), (84, -B), [(26, "INTERVIEW")])
    f.put("Reception", 60, -16, UP, 180)
    seats(f, [(56, -18.6, 180), (64, -18.6, 180)])
    for yy in (-52, -61.5):
        f.put("Workstation", 47.6, yy, UP, 90)
        f.put("Armchair", 51.4, yy, UP, 90)
    screen(f, "cameras", 45.85, -57, 10.7, 13, 7.6, 90)
    f.put("MeetingTable", 67, -61, UP, 90)
    seats(f, [(62, -66, 90), (62, -58, 90), (72, -66, -90), (72, -58, -90)])
    loot(f, "WeaponCabinet", 47.4, -44, 90)
    loot(f, "FilingCabinet", 47.2, -31, 90)
    loot(f, "FilingCabinet", 47.2, -33.6, 90)
    f.put("OfficeDesk", 102, -50, UP, 0)
    seats(f, [(102, -46.6, 0), (99.4, -54.4, 180), (104.6, -54.4, 180)])
    for i in range(3):
        f.put("ServerRack", 104 + i * 3.1, S, UP, 0)
    loot(f, "WallMedkit", 70, S - 0.75, 0, 4.4)
    f.put("Whiteboard", 55, S, 4, 0)
    f.put("Extinguisher", 91, S, 3.4, 0)
    for y in (-14, -23, -32):
        f.put("Bench", 118.3, y, UP, -90)
    papers(f, rng, 50, -70, 115, -6, 22)
    # ---- Decontamination: undress, wash, dress. One cannot go through but by the showers.
    room(f, "tile", -A, N, -0.4, B, lamps=(5, 2), hole=True)
    split(f, "tile", (0, N), (0, B), [(34, 40, 0, 9.4)])
    inner(f, 0, 55.5, 90, None, "DoorWhite")
    entry(f, -60, 1, "DECONTAMINATION", "DoorWhite")
    for x in (-50.5, -22.5):  # Two walls with a hole each: between them, the showers.
        split(f, "tile_mint", (x, N), (x, B), [(24, 31, 0, 9.4)])
        parts.frame(f.to(x, N + 27.5, 0, 90), 7, 9.4, 0.8, "steel_yellow", 0.3)
    parts.sign(f.to(-50.9, N + 27.5, 0, -90), "LEAVE ALL CLOTHES HERE", 0, 0, 11, 15, 1.3, 0, "steel_red")
    for i in range(5):
        f.put("Shower", -47.4 + i * 5.2, B, UP, 0)
        f.put("Shower", -47.4 + i * 5.2, N, UP, 180)
    f.box("grate", -49, 42, 0, -24, 50, 0.1)
    for yy in (32.5, 60):  # Two more rows, on walls that stand in the middle.
        f.box("tile_mint", -45.2, yy - 0.3, 0, -29.6, yy + 0.3, 8.6)
        g.box("alloy", -45.3, yy - 0.4, 8.6, -29.5, yy + 0.4, 8.8)
        for i in range(3):
            f.put("Shower", -42.6 + i * 5.2, yy - 0.3, UP, 0)
            f.put("Shower", -42.6 + i * 5.2, yy + 0.3, UP, 180)
    for yy in (43.5, 48.5):
        g.rod("alloy", (-50.2, yy, 11), (-22.8, yy, 11), 0.16, sides=8)
        for i in range(6):
            x = -47 + i * 4.4
            g.rod("alloy", (x, yy, 11), (x, yy, 10.5), 0.32, 0.5, 10)
    lane(f, -87, 46, -50.9, 46)
    parts.glazed(f, (-88, WEST[3]), (-88, B), [(14, "DIRTY CLOTHES")])
    for y in (54, 66):
        f.put("SupplyRack", -A, y, UP, 90)
    for i in range(3):
        f.put("WasteDrum", -91 - i * 2.7, WEST[3] + 1.6, UP)
    for i in range(4):
        f.put("WasteDrum", -84 + i * 2.7, B - 1.5, UP)
    f.put("ChangingBench", -70, 58, UP)
    f.put("ChangingBench", -70, 66, UP)
    f.put("ClothesRail", -57, 66, UP, 90)
    f.put("Sinks", -78, N, UP, 180)
    f.put("LockerBank", -A, 34, UP, 90)
    f.put("ChangingBench", -111, 34, UP, 90)
    f.put("ClothesRail", -6, 70, UP, 0)
    f.put("LockerBank", -11, N, UP, 180)
    f.put("ChangingBench", -11, 28.5, UP)
    f.put("Bin", -20.4, 72.6, UP)
    # ---- Dosimetry: x 0..60.
    room(f, "epoxy_white", 0.4, N, 59.6, B, lamps=(2, 2))
    split(f, wall, (60, N), (60, B))
    entry(f, 30, 1, "DOSIMETRY", "DoorWhite")
    parts.glazed(f, (0.4, 45), (59.6, 45), [(14, "COUNTING ROOM")])
    for x in (44, 51.2):
        f.put("Portal", x, 31, UP)
    parts.rail(f, [(39.6, 31), (40.4, 31)], 0, 3.8)
    parts.rail(f, [(54.8, 31), (59.6, 31)], 0, 3.8)
    for i in range(3):
        f.put("Workstation", 28 + i * 10, B - 2.2, UP, 0)
        f.put("Armchair", 28 + i * 10, B - 6.4, UP, 180)
    c = f.to(55.4, 58, 0, 0)  # The counter of the whole body, by the wall.
    c.put("OperatingTable", 0, 0, UP, 90)
    c.ghost().box("steel_white", -2, -2.4, 6.2, 2.4, 2.4, 7.6, 0.2)
    c.box("steel_white", 2.2, -0.8, 0.06, 4.1, 0.8, 7.6, 0.1)
    f.put("MedShelf", 0.4, 60, UP, 90)
    f.put("MedShelf", 0.4, 68.4, UP, 90)
    f.put("SupplyRack", 0.4, 27, UP, 90)
    f.put("SupplyRack", 0.4, 38, UP, 90)
    f.put("Bench", 14, N + 1.6, UP, 180)
    screen(f, "radiation", 47, N + 0.45, 8, 9, 5.6, 180)
    # ---- Loading bay: x 60..120, with the gate of the trucks at x = 90.
    room(f, "epoxy", 60.4, N, A, B, "ceiling_dark", lamps=(2, 2))
    entry(f, 85, 1, "LOADING BAY")
    parts.hatch(g, "paint_yellow", 76, 56, 104, B - 0.5, UP + 0.02, 5, 1.4)
    f.put("Tug_0", 90, 45, UP, 0)
    for i in range(2):
        f.put("SupplyRack", 60.4, 42.4 + i * 10.6, UP, 90)
    f.put("SupplyRack", 100, N, UP, 180)
    for i in range(4):
        loot(f, ("MilitaryCrate", "WoodenCrate")[i % 2], 116.6, 24 + i * 6, -90)
    for i in range(4):
        f.put("CratePile", 116, 50 + i * 5.2, UP, 90)
    for i in range(3):
        f.put("Pallet", 64, 62 + i * 0.0, UP + i * 0.62, 0)
    for i in range(4):
        f.put("Barrel", 63 + (i % 2) * 2.7, 68.6 + (i // 2) * 2.7, UP)
    f.put("Lever", 74.6, B - 0.9, UP, 0)
    f.mark("Lever", 74.6, B - 0.9, UP, 0, does="loading bay")


# ------------------------------------------------------------------------------- Second floor


def two(f):
    g = f.ghost()
    rng = np.random.default_rng(2)
    wall = "two_tone"
    for x in (-45, 45):
        split(f, wall, (x, -B), (x, S))
    # ---- Cameras: the wall of screens is that without windows, at the east.
    room(f, "tech_floor", -A, -B, -45.4, S, "ceiling_dark", lamps=(3, 2))
    entry(f, -82.5, -1, "CAMERA ROOM", restricted=True)
    f.box("panel_dark", -46.2, -68, 0, -45.4, -8, CLEAR)
    for i in range(5):
        for j in range(2):
            screen(f, ("cameras", "gates", "cameras", "radiation", "cameras", "cameras", "status", "cameras", "cameras", "text")[i * 2 + j], -46.6, -60 + i * 11, 5.6 + j * 6.2, 9.4, 5.6, -90)
    for row, x in enumerate((-61, -76)):
        for i in range(4):
            y = -54.5 + i * 11
            f.put("Workstation", x, y, UP, -90)
            f.put("Armchair", x - 4, y, UP, 90)
    f.put("ChiefDesk", -95, -38, UP, 90)
    f.put("Armchair", -98.8, -38, UP, 90)
    for i in range(6):
        f.put("ServerRack", -118 + i * 3.1, S, UP, 0)
    parts.glazed(f, (-98.6, S), (-98.6, -13), [])
    parts.glazed(f, (-98.6, -13), (-A, -13), [(6, "SERVERS")])
    f.put("Conduit", -64, S, 4)
    loot(f, "FilingCabinet", -118.4, -30, 90)
    loot(f, "FilingCabinet", -118.4, -45, 90)
    f.put("Sofa", -117.4, -60, UP, 90)
    papers(f, rng, -110, -70, -55, -20, 18)
    # ---- Guards: where they rest, and where they are told what to do.
    room(f, "epoxy", -44.6, -B, 44.6, S, lamps=(4, 3))
    entry(f, 0, -1, "GUARD ROOM")
    parts.glazed(f, (12, -B), (12, -13), [(52, "BRIEFING")])
    parts.glazed(f, (12, -13), (44.6, -13), [])
    parts.glazed(f, (-14, -B), (-14, -33), [(33, "BUNKS")])
    parts.glazed(f, (-14, -33), (-44.6, -33), [])
    for i in range(3):
        f.put("Bunk", -40 + i * 9.4, -33.4, UP, 0)
    for i in range(3):
        f.put("Bunk", -44.5, -49 - i * 9.4, UP, 90) if i < 2 else None
    for i in range(3):
        loot(f, "Locker", -40 + i * 2.4, -73.4, 180)
    f.put("Kitchen", -28, S, UP, 0)
    for x, y in ((-34, -14), (-34, -24), (-18, -18)):
        f.put("DiningTable", x, y, UP, 0)
        for s in (-1, 1):
            for q in (-2.2, 2.2):
                f.put("Chair", x + q, y + s * 3.4, UP, 0 if s > 0 else 180)
    f.put("Sofa", -2, -72.6, UP, 180)
    loot(f, "VendingMachine", -42.4, -10, 90)
    f.put("Whiteboard", 44.6, -44, 4, -90)
    screen(f, "gates", 44.15, -57, 7.4, 8, 5, -90)
    for i in range(3):
        for j in range(4):
            f.put("Chair", 22 + i * 5.6, -56 + j * 5, UP, -90 + 180)
    f.put("GearShelf", 28, S, UP, 0)
    f.put("GearShelf", 38.8, S, UP, 0)
    for i in range(4):
        f.put("VestStand", 15.5 + i * 2.6, -71.8, UP, 180)
    loot(f, "WallMedkit", 12.5, S - 0.75, 0, 4.4)
    # ---- Infirmary: beds under the windows, and the isolation behind glass.
    room(f, "tile", 45.4, -B, A, S, lamps=(3, 3))
    entry(f, 82.5, -1, "RADIATION INFIRMARY", "DoorWhite")
    for i in range(5):
        x = 52.5 + i * 15
        if x > 92:
            continue
        f.put("HospitalBed", x, -B + 0.1, UP, 180)
        f.put("Monitor", x + 4.4, -B + 2, UP, 180)
        f.put("Curtain", x + 7.5, -B + 0.1, UP, 180)
    parts.glazed(f, (94, -B), (94, -30), [(38, "ISOLATION")])
    parts.glazed(f, (94, -30), (A, -30), [])
    for y in (-66, -54):
        f.put("HospitalBed", A - 0.1, y, UP, -90)
        f.put("Monitor", A - 2, y - 4.6, UP, -90)
    f.put("Shower", 99, -30.4, UP, 0)
    f.put("Shower", 104.2, -30.4, UP, 0)
    f.box("tile_mint", 50, -45.3, 0, 84, -44.7, 5.6)  # A second ward, head to head on a low wall that has its oxygen.
    g.box("alloy", 49.9, -45.4, 5.6, 84.1, -44.6, 5.8)
    for i in range(3):
        x = 55 + i * 11
        for s in (-1, 1):
            f.put("HospitalBed", x, -45 + s * 0.35, UP, 0 if s < 0 else 180)
            f.put("Monitor", x + s * 4.0, -45 + s * 2, UP, 0 if s < 0 else 180)
            f.put("Curtain", x + 5.9, -45 + s * 0.35, UP, 0 if s < 0 else 180)
            g.box("steel_light", x - 0.6, -45 + s * 0.3, 4.4, x + 0.6, -45 + s * 0.42, 4.9)
    f.put("Reception", 62, -24, UP, 180)
    seats(f, [(58, -26.6, 180), (66, -26.6, 180)])
    for i in range(3):
        f.put("MedShelf", 50 + i * 8.3, S, UP, 0)
    f.put("MedkitShelf", 98, S, UP, 0)
    f.put("Sinks", 109, S + 0.48, UP, 0)
    f.put("OperatingTable", 107, -17, UP, 90)
    f.put("SurgeryLamp", 107, -17, CLEAR)
    f.put("InstrumentCart", 113.6, -13, UP, 15)
    f.put("OxygenTanks", A - 0.1, -25, UP, -90)
    f.put("OxygenTanks", 45.4, -36, UP, 90)
    for y in (-44, -47):
        loot(f, "WallMedkit", 46.2, y, 90, 4.6)
    # ---- Armory: bars from wall to wall, and a single gate in them, in front of the door.
    split(f, wall, (0, N), (0, B))
    room(f, "epoxy_dark", -A, N, -0.4, B, "ceiling_dark", lamps=(5, 2), hole=True)
    entry(f, -60, 1, "GUARD ARMORY", restricted=True)
    fence(f.to(WEST[2], 38), 87.35, [(25, False)])
    parts.sign(g, "AUTHORISED PERSONNEL ONLY", -60, 37.75, 10.6, 12, 1.2, 0, "steel_red")
    f.put("Bench", -76, N + 1.6, UP, 180)
    f.put("GearShelf", -14, N, UP, 180)
    f.put("GearShelf", -25, N, UP, 180)
    f.put("LockerBank", -40, N, UP, 180)
    for i in range(7):
        f.put("GunWall", -79.6 + i * 12.1, B, UP, 0)
    for x in (-90.5, -103):
        f.put("GunWall", x, B, UP, 0)
    for i in range(3):
        f.put("GunRack", -70 + i * 13, 54, UP, 0) if i != 1 else f.put("AccessoryCase", -57, 54, UP, 0)
    f.put("ArmoryCounter", -24, 54, UP, 0)
    for y in (47, 58):
        f.put("HeavyRack", -0.4, y, UP, -90)
    for i in range(3):
        f.put("AmmoShelf", -A, 30 + i * 11.5, UP, 90)
    for i in range(3):
        loot(f, "WeaponCabinet", -106, 24 + i * 5.4, -90)
    for i in range(3):
        loot(f, "AmmoBox", -114 + i * 2.6, N + 1.4, 180)
    # ---- Cells: five, with their bars, and who watches them in front.
    split(f, wall, (75, N), (75, B))
    room(f, "smooth", 0.4, N, 74.6, B, "bunker_dark", lamps=(3, 1))
    entry(f, 37.5, 1, "CELLS")
    for i in range(6):
        if i:
            split(f, "bunker", (0.4 + i * 14.84, 53) if i < 5 else (74.6, 53), (0.4 + i * 14.84, B) if i < 5 else (74.6, B), thick=0.6) if i < 5 else None
    for i in range(5):
        x0 = 0.4 + i * 14.84 + (0.3 if i else 0)
        x1 = 0.4 + (i + 1) * 14.84 - (0.3 if i < 4 else 0)
        fence(f.to(x0, 53), x1 - x0, [(1.6, i in (1, 3))])
        f.put("Cot", x1 - 2.1, B, UP, 0)
        f.put("CellToilet", x0 + 2, B, UP, 0)
        parts.sign(g, f"{i + 1}", (x0 + x1) / 2 + 2, 52.84, 11.6, 2.2, 1.8, 0, "steel_yellow", "paint_black")
        f.light((x0 + x1) / 2, 64, 13.4, (1, 0.93, 0.8), 0.5, 18)
        g.box("glow", (x0 + x1) / 2 - 1.4, 63.6, CLEAR - 0.14, (x0 + x1) / 2 + 1.4, 64.4, CLEAR)
    f.put("OfficeDesk", 12, 33, UP, 90)
    f.put("Armchair", 8.6, 33, UP, 90)
    loot(f, "WeaponCabinet", 2.2, 24, 90)
    loot(f, "FilingCabinet", 1.8, 44, 90)
    f.put("Bench", 51, N + 1.6, UP, 180)
    f.put("SupplyRack", plan.LIFT[0], 28, UP, -90)
    f.put("Lever", 14, N + 0.9, UP, 180)
    f.mark("Lever", 14, N + 0.9, UP, 180, does="cells")
    k = f.to(16.3, 74.95)
    k.text("paint_black", "3 DAYS", 8.4, 0.04, 6.4, 1.3, font="HAND")
    for i in range(11):
        g.box("paint_black", 34 + i * 0.4, 74.94, 5.6, 34.08 + i * 0.4, 74.99, 6.8)
    # ---- Archive
    room(f, "carpet_grey", 75.4, N, A, B, lamps=(2, 2))
    entry(f, 85, 1, "ARCHIVE", "DoorWood")
    for i in range(4):
        f.put("ArchiveRack", 84.4 + 0.0, 44 + i * 8.4, UP, 0)
        f.put("ArchiveRack", 102.4, 44 + i * 8.4, UP, 0)
    f.put("OfficeDesk", 107, 29, UP, 0)
    f.put("Armchair", 107, 32.4, UP, 0)
    for i in range(3):
        loot(f, "FilingCabinet", 118.4, 23 + i * 2.5, -90)
    papers(f, rng, 80, 22, 114, 72, 34)


# ------------------------------------------------------------------------------- Third floor


def three(f):
    g = f.ghost()
    rng = np.random.default_rng(3)
    room(f, "epoxy", -A, -B, A, S, "ceiling_dark", lamps=(6, 3))
    entry(f, 0, -1, "TURBINE HALL")
    # ---- The two turbines, one after the other, and the steam that comes from reactor 1.
    y = -46
    for x in (-60, 52):
        f.put("Turbine", x, y, UP)
        f.mark("Turbine", x, y, 0, 0)
        for s in (-1, 1):
            parts.line(f, "paint_yellow", (x - 45, y + s * 10.5), (x + 45, y + s * 10.5), 0.5, UP + 0.02)
        for e in (-1, 1):
            parts.line(f, "paint_yellow", (x + e * 45, y - 10.5), (x + e * 45, y + 10.5), 0.5, UP + 0.02)
    g.pipe("pipe_white", [(-A - 1, -4, 5), (-114, -4, 5), (-114, -4, 12.6), (-114, -30, 12.6), (-109, y, 12.6), (-96, y, 12.6), (-96, y, 9)], 1.5, 16)
    f.collide(-A, -6, 3.4, -112.4, -2.4, 14)
    g.pipe("pipe_white", [(-114, -20, 12.6), (-60, -20, 12.6), (6, -20, 12.6), (16, y, 12.6), (18, y, 9)], 1.2, 14)
    for x in (-90, -60, -30, 0):
        g.box("steel_dark", x - 0.2, -20.2, 13.7, x + 0.2, -19.8, CLEAR)
    for x in (-114,):
        g.rod("steel_red", (x + 1.4, -4, 8), (x + 2.4, -4, 8), 1.3, sides=14)
    # ---- Its control, behind glass.
    parts.glazed(f, (-52, S), (-52, -13), [])
    parts.glazed(f, (-52, -13), (-14, -13), [(31, "TURBINE CONTROL")])
    parts.glazed(f, (-14, -13), (-14, S), [])
    for i, name in enumerate(("PanelMimic", "PanelDials", "PanelSwitches", "PanelRecorders", "PanelDials")):
        f.put(name, -45.6 + i * 6.02, S, UP)
    f.mark("Console", -33, S, UP, 0, kind="turbines")
    for x in (18, 28.6, 39.2):
        f.put("PartsWall", x, S, UP, 0)
    for x in (52, 64.4, 76.8):
        f.put("Switchgear", x, S, UP, 0)
    f.put("Lever", 86, S - 0.9, UP, 0)
    f.mark("Lever", 86, S - 0.9, UP, 0, does="turbines")
    f.put("Extinguisher", 10, S, 3.4)
    for x in (94, 104.6, 115):
        f.put("SupplyRack", x - 0.2, S, UP, 0) if x < 115 else None
    loot(f, "ToolCart", 113, -4, 0)
    loot(f, "ToolCart", -64, -0.2, 0)
    for x in (-108, -80, -71, 14, 23):
        f.put("SupplyRack", x, S, UP, 0) if x in (-80, -69) else None
    for i in range(3):
        f.put("Barrel", -100 + i * 2.7, S - 1.6, UP)
    for i in range(4):
        loot(f, "WoodenCrate", 60 + i * 6.4, -72.4, 180) if i % 2 else f.put("CratePile", 60 + i * 6.4, -72, UP, 180)
    for i in range(3):
        f.put("Barrel", -20 + i * 2.7, -72.6, UP)
    # ---- Pumps
    split(f, "bunker", (15, N), (15, B), [(36, 42, 0, 9.4)])
    inner(f, 15, 57.5, 90, "GENERATORS")
    room(f, "epoxy", -A, N, 14.6, B, "ceiling_dark", lamps=(5, 2), hole=True)
    entry(f, -52.5, 1, "PUMPS")
    g.pipe("plastic_blue", [(-A - 1, 24, 5), (-114, 24, 5), (-114, 24, 12.4), (-114, 70, 12.4), (10, 70, 12.4)], 1.4, 16)
    f.collide(-A, 22.4, 3.4, -112.4, 25.6, 14)
    for i in range(6):
        x = -74 + i * 15
        f.put("FeedPump", x, 62, UP, 90)  # Its outlet, at +y.
        g.pipe("plastic_blue", [(x, 65.1, 7.4), (x, 65.1, 12.4), (x, 70, 12.4)], 0.8, 12)
        g.rod("steel_red", (x - 0.7, 65.1, 9.6), (x - 1.8, 65.1, 9.6), 1.0, sides=14)
        g.rod("plastic_blue", (x, 68.2, 3.1), (x, B, 3.1), 0.85, sides=12)
    for x in range(-100, 10, 22):
        g.box("steel_dark", x - 0.2, 69.8, 13.8, x + 0.2, 70.2, CLEAR)
    for i in range(2):
        f.put("MainPump", -108 + i * 0.0, 38 + i * 14, UP, 0) if i else None
    hot = plan.COOLING["hot"]  # What comes back from the condensers, to the tower.
    g.pipe("plastic_blue", [(-A - 1, hot, 5), (-114, hot, 5), (-114, hot, 12.4)], 1.4, 16)
    cold = plan.COOLING["cold"]
    g.pipe("plastic_blue", [(-A - 1, cold, 5), (-110, cold, 5)], 1.4, 16)
    f.collide(-A, cold - 1.5, 3.4, -112, cold + 1.5, 6.6)
    g.rod("plastic_red", (-118.4, hot, 5), (-117, hot, 5), 1.55, sides=16)
    f.collide(-A, hot - 1.5, 3.4, -112.4, hot + 1.5, 14)
    parts.rail(f, [(-81, 52.4), (-62, 52.4)], 0, 3.6)
    parts.rail(f, [(-52, 52.4), (6, 52.4)], 0, 3.6)
    for i, name in enumerate(("PanelDials", "PanelMimic", "PanelSwitches")):
        f.put(name, -27 + i * 6.02, N, UP, 180)
    f.put("Lever", -34, N + 0.9, UP, 180)
    f.mark("Lever", -34, N + 0.9, UP, 180, does="pumps")
    f.put("PartsWall", -76, N, UP, 180)
    f.put("SupplyRack", 14.6, 28, UP, -90)
    f.put("SupplyRack", 14.6, 39, UP, -90)
    loot(f, "ToolCart", 0, N + 1.4, 180)
    # ---- Generators
    room(f, "epoxy_dark", 15.4, N, A, B, "ceiling_dark", lamps=(4, 2))
    entry(f, plan.LIFT_ENTRIES[3], 1, "GENERATORS")
    for i in range(3):
        f.put("Diesel", 38 + i * 30, 62, UP, 0)
        f.mark("Generator", 38 + i * 30, 62, UP, 0)
        parts.hatch(g, "paint_yellow", 25 + i * 30, 53, 51 + i * 30, 57.6, UP + 0.02, 4, 1.0, 0.5)
    for i in range(3):
        f.put("Switchgear", 24 + i * 12.4, N, UP, 180)
    f.put("Switchgear", plan.LIFT[0], 28, UP, -90)
    f.put("Lever", 93, N + 0.9, UP, 180)
    f.mark("Lever", 93, N + 0.9, UP, 180, does="generators")
    for i in range(3):
        f.put("ServerRack", 99 + i * 3.1, N, UP, 180)
    for i in range(5):
        f.put("Barrel", A - 1.6, 24 + i * 2.7, UP)
    for i in range(3):
        f.put("Jerrycan", A - 1.6, 40 + i * 1.8, UP, 90)
    loot(f, "ToolCart", 18, 46, 90)


# ------------------------------------------------------------------------------- Fourth floor


def four(f):
    g = f.ghost()
    rng = np.random.default_rng(4)
    split(f, "blast", (-45, -B), (-45, S), thick=1.6)
    # ---- Laboratory
    room(f, "epoxy_white", -44.2, -B, A, S, lamps=(5, 3))
    entry(f, 37.5, -1, "LABORATORY", "DoorWhite")
    parts.glazed(f, (62, -B), (62, S), [(39, "CLEAN ROOM")])
    parts.glazed(f, (62, -30), (A, -30), [(42, "SAMPLES")])
    for i in range(4):
        for j in range(3):
            if (i, j) == (3, 1):  # The way to the clean room.
                continue
            f.put("LabBench", -28 + i * 26, -58 + j * 20, UP)
            f.put("Chair", -28 + i * 26 + 4, -58 + j * 20 - 4.2, UP, 180)
            f.put("Chair", -28 + i * 26 - 3, -58 + j * 20 + 4.2, UP, 0)
    for i in range(6):
        f.put("FumeHood", -38 + i * 7.4, S, UP, 0)
    for x, y in ((41, -36), (47, -36)):
        f.put("Centrifuge", x, y, UP, 0)
    f.put("Autoclave", 60.2, -52, UP, -90)
    f.put("Autoclave", 60.2, -62, UP, -90)
    f.put("Sinks", 18, S, UP, 0)
    f.put("MedShelf", 52, S, UP, 0)
    f.put("Whiteboard", -44.2, -36, 4, 90)
    f.put("Bookcase", -44.2, -50, UP, 90)
    f.put("Bookcase", -44.2, -57, UP, 90)
    loot(f, "FilingCabinet", -42.8, -24, 90)
    for i in range(3):
        f.put("Glovebox", 72 + i * 16, -0.4, UP, 0)
        f.put("Chair", 72 + i * 16, -4.4, UP, 180)
    f.put("ServerRack", 117.8, S, UP, 0)
    for i in range(3):
        f.put("DrumRack", A - 0.1, -44 - i * 0.0, UP, -90) if i == 0 else None
    f.put("Shower", 119.9, -20, UP, -90)
    f.put("LabBench", 84, -52, UP, 0)
    f.put("Chair", 80, -56.2, UP, 180)
    f.put("MedShelf", 66.6, -30.4, UP, 0)
    f.put("MedShelf", 75, -30.4, UP, 0)
    f.put("MedShelf", 83.4, -30.4, UP, 0)
    f.put("OfficeDesk", 106, -66, UP, 0)
    f.put("Armchair", 106, -62.6, UP, 0)
    papers(f, rng, -36, -70, 56, -12, 30)
    # ---- Uranium: the door, a room of control with glass, and the store.
    room(f, "epoxy", -A, -B, -45.8, S, "ceiling_dark", lamps=(3, 3))
    entry(f, -82.5, -1, "URANIUM FUEL", restricted=True)
    parts.glazed(f, (-A, -18), (-45.8, -18), [(38, "FUEL STORE")])
    f.put("Workstation", -104, -13.4, UP, 180)
    f.put("Armchair", -104, -9, UP, 0)
    f.put("Workstation", -58, -13.4, UP, 180)
    f.put("Armchair", -58, -9, UP, 0)
    f.put("LockerBank", -106, S, UP, 0)
    f.put("ClothesRail", -60, -1.0, UP, 0)
    for i in range(3):
        f.put("FuelRack", -106 + i * 13.5, -B, UP, 180)
    f.put("FuelRack", -65.5, -B, UP, 180)
    for i in range(3):
        f.put("FuelRack", -A, -28 - i * 13, UP, 90)
    for i in range(4):
        f.put("Cask", -50, -26 - i * 8, UP, 90)
        f.mark("Container", -50, -26 - i * 8, 0, 90, prop="Cask")
    # Where the assemblies are put together: a long bench, with its hoist over it.
    f.box("steel_grey", -100, -48, 0.06, -66, -43, 2.8, 0.1)
    g.box("steel_light", -100.4, -48.4, 2.8, -65.6, -42.6, 3.1)
    for i, yy in enumerate((-47, -45.5, -44)):
        g.rod("steel_light", (-98, yy, 3.5), (-70 + i, yy, 3.5), 0.36, sides=8)
        for x in range(-95, -70, 5):
            g.rod("brass", (x, yy, 3.5), (x + 0.4, yy, 3.5), 0.43, sides=8)
    g.steel("steel_yellow", (-117, -45.5, 13.6), (-47, -45.5, 13.6), 1.2, 1.6, 0.3)
    for x in (-116, -82, -48):
        g.box("steel_dark", x - 0.3, -45.8, 14.4, x + 0.3, -45.2, CLEAR)
    g.box("steel_dark", -86, -46.6, 11.6, -82, -44.4, 12.8, 0.1)
    g.rod("steel_dark", (-84, -45.5, 6), (-84, -45.5, 11.6), 0.1, sides=6)
    g.box("steel_yellow", -84.5, -45.8, 5.2, -83.5, -45.2, 6.2)
    parts.hatch(g, "paint_yellow", -103, -52, -63, -39, UP + 0.02, 6, 1.0, 0.6)
    shapes.plaque(f, -82.5, -18.1, 12.9, 0, 1.4)
    for x in (-83.4, -81.6):  # It hangs from the ceiling.
        g.rod("steel_dark", (x, -18.05, 12.9), (x, -18.05, CLEAR), 0.09, sides=6)
    # ---- Waste: drums, casks, and one that leaks.
    split(f, "blast", (15, N), (15, B), thick=1.6)
    room(f, "smooth", -A, N, 14.2, B, "ceiling_dark", lamps=(5, 2), hole=True)
    entry(f, -52.5, 1, "RADIOACTIVE WASTE", restricted=True)
    parts.glazed(f, (WEST[2], 34), (14.2, 34), [(35, "DANGER: WASTE")])
    for i in range(7):
        f.put("DrumRack", -78 + i * 12.4, B, UP, 0)
    f.put("DrumRack", -A, 58, UP, 90)
    f.put("DrumRack", -A, 34, UP, 90)
    for i in range(3):
        for j in range(2):
            f.put("WasteDrum", -36 + i * 2.6, 50 + j * 2.6, UP, 0)
            f.put("WasteDrum", -16 + i * 2.6, 50 + j * 2.6, UP, 0)
    for x in (-33.4, -13.4):
        parts.hatch(g, "paint_yellow", x - 5.4, 46.6, x + 5.4, 56, UP + 0.02, 4, 0.9, 0.5)
    for y in (42, 50, 58):
        f.put("Cask", 10, y, UP, -90)
    for i in range(3):  # Blocks of concrete with what cannot go in a drum, and what moves them.
        for j in range(2):
            f.put("WasteCube", -99 + i * 7.4, 53 + j * 7.4, UP, 0)
    parts.hatch(g, "paint_yellow", -104, 48.6, -79.6, 64.8, UP + 0.02, 5, 0.9, 0.5)
    f.put("Forklift", -51, 47, UP, 60)
    f.mark("Vehicle", -51, 47, UP, 60, model="Forklift", state="left")
    # A drum fell and what it had is still on the floor.
    q = np.eye(4)
    q[1:3, 1:3] = [[0, -1], [1, 0]]
    f.to(-66, 60, 1.2, 35).tilt(q).put("WasteDrum", 0, 0, 0)
    shapes.disc(g, "glow_toxic", -62.4, 56.4, 3.2, UP + 0.03, 6, 0.6, 30)
    f.light(-62.4, 56.4, 2.4, (0.65, 1, 0.25), 0.9, 18)
    f.mark("Hazard", -62.4, 56.4, 0, 0, kind="radiation", radius=6)
    f.put("ClothesRail", -10, N + 1.2, UP, 180)
    f.put("LockerBank", -26, N, UP, 180)
    f.put("Sinks", -72, N, UP, 180)
    loot(f, "WallMedkit", 4, N + 0.75, 180, 4.4)
    # ---- Hot cells: three behind a meter of concrete and glass of lead; one works from this side with the arms.
    room(f, "epoxy_white", 15.8, N, A, B, lamps=(6, 2))
    entry(f, plan.LIFT_ENTRIES[4], 1, "HOT CELLS", "DoorWhite")
    y = 52
    holes = [(12 + i * 34 + 4, 12 + i * 34 + 14, 4, 9) for i in range(3)] + [(1.6, 7.6, 0, 9.4)]
    split(f, "blast", (15.8, y), (A, y), sorted(holes), 3.0)
    d = f.to(15.8 + 4.6, y, 0)
    parts.doorway(d, 6, 9.4, 3.0, "DoorGrey", 80)
    parts.sign(d, "NO ENTRY  -  HOT SIDE", 0, -1.5, 10.6, 9, 1.2, 0, "steel_red")
    for i in range(3):
        x = 15.8 + 12 + i * 34 + 9
        parts.window(f.to(x, y, 4), 10, 5, 1, 1, "steel_yellow", "glass_lead", 0.5, 3.4)
        f.put("Manipulator", x, y - 1.5, 1.0)
        parts.sign(g, f"CELL {i + 1}", x, y - 1.5, 12.4, 5, 1.2, 0, "steel_yellow", "paint_black")
        f.put("Chair", x, y - 7.4, UP, 180)
        # Inside: a table of steel with what is handled, and its yellow light.
        f.box("steel_light", x - 6, y + 4, 0.06, x + 6, y + 9, 3.4)
        for q_, m in enumerate(("steel_yellow", "glow_toxic", "steel_light", "glow_blue")):
            g.rod(m, (x - 3.6 + q_ * 2.4, y + 6, 3.4), (x - 3.6 + q_ * 2.4, y + 6, 4.6), 0.45, sides=12)
        f.light(x, y + 8, 11, (1, 0.86, 0.45), 0.9, 24)
        if i:
            split(f, "blast", (x - 17, y + 1.5), (x - 17, B), [(3.4, 9.4, 0, 9.4)], 1.6)
            parts.frame(f.to(x - 17, y + 7.9, 0, 90), 6, 9.4, 1.6, "steel_yellow", 0.35)
    for i in range(3):
        f.put(("PanelSwitches", "PanelDials", "PanelRecorders")[i], 30 + i * 6.02, N, UP, 180)
    f.put("MedShelf", 53, N, UP, 180)
    f.put("ServerRack", 95, N, UP, 180)
    f.put("ServerRack", 98.1, N, UP, 180)
    f.put("OfficeDesk", 114, 34, UP, -90)
    f.put("Armchair", 110.6, 34, UP, -90)
    loot(f, "FilingCabinet", 118.4, 24, -90)


# ------------------------------------------------------------------------------- Fifth floor, but the command


def five(f):
    g = f.ghost()
    rng = np.random.default_rng(5)
    split(f, "panel", (60, -B), (60, S), [(37, 43, 0, 9.4)])
    inner(f, 60, -35, 90, "DIRECTION", "DoorWood")
    # ---- Crisis room: the one where they decided to wait.
    room(f, "carpet", -9.5, -B, 59.6, S, lamps=(3, 3))
    entry(f, 25, -1, "CRISIS ROOM", "DoorWood")
    f.put("WarTable", 25, -44, UP, 0)
    for s in (-1, 1):
        for i in range(5):
            f.put("Armchair", 25 - 8.8 + i * 4.4, -44 + s * 9.6, UP, 0 if s > 0 else 180)
    for s in (-1, 1):
        f.put("Armchair", 25 + s * 13.6, -44, UP, 90 if s < 0 else -90)
    for i, p in enumerate(("radiation", "core", "cameras")):
        screen(f, p, -9.2, -60 + i * 16, 10.4, 13.4, 8.2, 90)
    for i in range(3):
        f.put("Workstation", -6.9, -60 + i * 16, UP, 90)
        f.put("Armchair", -2.8, -60 + i * 16, UP, 90 - 180 + 180)
    f.put("FlagStand", 57.4, -50, UP, 180)
    f.put("Whiteboard", 59.6, -58, 4, -90)
    f.put("Bookcase", 59.6, -20, UP, -90)
    f.put("Bookcase", 59.6, -13.5, UP, -90)
    f.put("Sofa", 5, S - 1.8, UP, 0)
    f.put("Plant", -4, S - 2, UP)
    loot(f, "VendingMachine", 44, S - 1.8, 0)
    loot(f, "FilingCabinet", 50, S - 1.6, 0)
    papers(f, rng, 4, -68, 54, -8, 60)
    # ---- Direction: the secretary, and the office of the director behind glass.
    room(f, "carpet_red", 60.4, -B, A, S, lamps=(2, 2))
    entry(f, 85, -1, "DIRECTION", "DoorWood")
    parts.glazed(f, (60.4, -26), (A, -26), [(24, "DIRECTOR")])
    f.put("OfficeDesk", 106, -20, UP, -90)
    f.put("Armchair", 102.6, -20, UP, 90)
    f.put("Sofa", 64, -10, UP, 90)
    f.put("Plant", 63, -21, UP)
    loot(f, "FilingCabinet", 94, S - 1.6, 0)
    loot(f, "FilingCabinet", 96.6, S - 1.6, 0)
    x0, y0, _, _ = plan.WC["direction"]
    split(f, "panel", (x0, y0), (x0, S))
    split(f, "panel", (x0, y0), (A, y0), [(9, 15, 0, 9.4)])
    inner(f, x0 + 12, y0, 0, "TOILETS", "DoorWood")
    g.box("tile_mint", x0 + 0.4, y0 + 0.4, UP, A, S, UP + 0.03)
    toilets.cabins(f, x0 + 0.4, -8.9, 90, 2, (0, 84))  # Away from the window, that is at the east.
    for x in (116.0, 118.5):
        f.put("Basin", x, 1.98, UP)
    f.put("PanelLamp", 113.4, -6, CLEAR)
    f.put("ChiefDesk", 100, -58, UP, 90)
    f.put("Armchair", 104.6, -58, UP, -90)
    seats(f, [(94, -61, 90), (94, -55, 90)])
    for i in range(3):
        f.put("Bookcase", 60.4, -44 - i * 6.6, UP, 90)
    f.put("FlagStand", 117, -72, UP, 180)
    f.put("Plant", 117.4, -29, UP)
    loot(f, "WeaponCabinet", 62, -33, 90)
    f.put("MeetingTable", 80, -66, UP, 0)
    seats(f, [(75, -61, 0), (81, -61, 0), (87, -61, 0), (75, -71, 180), (81, -71, 180), (87, -71, 180)])
    f.put("Sofa", 117.6, -40, UP, -90)
    f.put("Sofa", 117.6, -53, UP, -90)
    papers(f, rng, 66, -70, 114, -30, 24)
    # ---- Servers: the memory of the plant, in rows behind glass.
    room(f, "tech_floor", -9.5, N, A, B, "ceiling_dark", lamps=(5, 2))
    entry(f, plan.LIFT_ENTRIES[5], 1, "SERVERS", restricted=True)
    parts.glazed(f, (-9.5, 37), (A, 37), [(64, "SERVERS")])
    for j, y in enumerate((52, 68)):
        for i in range(24):
            x = -2 + i * 3.05 + (10 if i > 11 else 0) + 14
            f.put("ServerRack", x, y, UP, 0)
    for x in (20, 30, 86):
        f.put("Workstation", x, 33, UP, 0)
        f.put("Armchair", x, 28.8, UP, 180)
    for i in range(2):
        f.put("Switchgear", 100 + i * 12.4, N, UP, 180)
    f.put("SupplyRack", -9.5, 28, UP, 90)
    f.put("Conduit", 8, N, 4, 180)
    screen(f, "text", 30, N + 0.45, 8, 8, 5, 180)
    for y in (45, 61):
        for x in (6, 60, 112):
            g.box("glow_blue", x - 4, y - 0.15, CLEAR - 0.12, x + 4, y + 0.15, CLEAR)


def undress(f):
    """Floor 4, where the bridge arrives: who comes from the reactor leaves there what may be dirty, and goes by the portals."""
    x = -109.4
    for y in (6.7, 13.5):
        f.put("Portal", x, y, UP, 90)
    for a, b in ((Y0 + 0.5, 3.2), (16.9, Y1 - 0.5)):
        parts.rail(f, [(x, a), (x, b)], 0, 3.8)
    f.put("Bench", -114.6, 3.8, UP, 180)
    for u, v in ((-118.2, 16.0), (-115.4, 16.0)):
        f.put("WasteDrum", u, v, UP, 0)
    f.put("Bin", -112.6, 16.2, UP, 0)
    parts.sign(f.to(-114.6, Y0 + 0.5, 0, 180), "GLOVES AND SHOE COVERS\nIN THE DRUMS", 0, 0, 8.2, 8.4, 2.4, 0, "steel_yellow", "paint_black")
    parts.sign(f.to(-115.6, Y1 - 0.5, 0, 0), "DOSIMETRY CONTROL\nONE AT A TIME", 0, 0, 8.2, 7.4, 2.4, 0, "steel_navy")
    parts.hatch(f.ghost(), "paint_yellow", x - 2.6, Y0 + 0.6, x - 1.6, Y1 - 0.6, UP + 0.02, 1.6, 0.5)
    f.mark("Dosimetry", x, (Y0 + Y1) / 2, UP, 90)


EXTINGUISHERS = {1: (-40, 44), 2: (-76, 14), 3: (-30, 22), 4: (-72, 14), 5: (-45, 10)}  # x in the corridor, on its north wall.


def build(b):
    import vehicles

    controls.props(b.store)
    command.props(b.store)
    vehicles.props(b.store)
    props(b.store)
    lib.load(b.store, "KeypadWall", "WallMedkit", "Locker", "WeaponCabinet", "VendingMachine", "FilingCabinet", "ToolCart", "MilitaryCrate", "WoodenCrate", "AmmoBox", "Chair", "Bench", "Sofa", "Lever", "Tug_0")
    for n, make in enumerate((one, two, three, four, five), 1):
        f = b.of(f"Interior piso {n}").to(0, 0, 1 + FLOOR * (n - 1))
        make(f)
        for x in EXTINGUISHERS[n]:
            f.put("Extinguisher", x, Y1 - 0.5, 3.4, 0)
        if n == 4:
            undress(f)
