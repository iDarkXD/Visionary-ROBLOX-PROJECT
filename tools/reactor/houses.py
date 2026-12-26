"""The other buildings of the plant: control of radiation, medical, firemen, spent fuel and workshops. Each one with its
rooms. The frame of each is its middle, with the floor at z = 0; x to the east and y to the north.
"""

import math

import numpy as np

import base
import clutter
import floors
import kit
import lib
import lifts
import mainbuilding
import neglect
import parts
import plan
import response
import shapes
import toilets
import vehicles
from land import SLAB

UP = floors.UP
ROOMS = []  # Every floor that was laid: its frame, its box, the height of its ceiling, and whether that hangs. For age().
OLD = {"Control radiactivo": 1, "Combustible gastado": 1, "Talleres": 0, "Bomberos": 0, "Zona médica": 0, "Subestación": 0, "Residuos": 1, "Casa de bombas 1": 0}


# ------------------------------------------------------------------------------- Tools


def house(k, cx, cy, w, d, h, sides, lining="two_tone", band="clad", words=None, vents=((0.3, 0.3),), inner=None, hole=None):
    """Walls, roof and what is in their holes. sides: "s", "e", "n", "w": (middle, width, bottom, height, kind) with the
    middle in x or in y of the building. kind: win, door, glass, up (a shutter, up) or half (a shutter, half up)."""
    hw, hd = w / 2, d / 2
    k = k.to(cx, cy, 0)
    k.box("coping", -hw - 1.6, -hd - 1.6, -2, hw + 1.6, hd + 1.6, 0.3)
    f = k.to(0, 0, 0.3)
    rng = np.random.default_rng(int(abs(cx) + abs(cy)))
    for key, a, b, s in (("s", (-hw, -hd), (hw, -hd), 1), ("e", (hw, -hd), (hw, hd), 1), ("n", (hw, hd), (-hw, hd), -1), ("w", (-hw, hd), (-hw, -hd), -1)):
        long = math.dist(a, b)
        some = [(long / 2 + s * u, wide, z, high, kind) for u, wide, z, high, kind in sides.get(key, ())]
        holes = [(u - wide / 2, u + wide / 2, z, z + high) for u, wide, z, high, _ in some]
        low = [q for q in holes if q[2] < 3]
        u = f.wall("wall", a, b, 0, h, 1.4, holes)
        g = u.ghost()
        g.wall(lining, (0.7, 0.76), (long - 0.7, 0.76), 0, inner or h, 0.12, [(p - 0.7, q - 0.7, y, z) for p, q, y, z in holes], solid=False)
        g.wall("stained_dark", (0, -0.85), (long, -0.85), -0.3, 3.0, 0.3, low, solid=False)
        g.box(band, -0.5, -1.05, h - 4.4, long + 0.5, -0.7, h)
        n = max(1, round(long / 16))
        for i in range(n + 1):
            x = long * i / n
            if not any(p - 1.2 < x < q + 1.2 for p, q, *_ in holes):
                g.box("coping", x - 0.9, -1.7, -0.3, x + 0.9, -0.7, h)
        for i in range(int(long / 6)):
            x, z = rng.uniform(2, long - 2), rng.uniform(1, h - 6)
            if not any(p - 3 < x < q + 3 and y - 3 < z < t + 3 for p, q, y, t in holes):
                shapes.stain(g, ("bank_damp", "stained_dark", "rust_run")[i % 3], x, z, rng.uniform(1, 4.5), rng.uniform(1, 4), 7000 + i + int(long) * 3, -0.74)
        for x, wide, z, high, kind in some:
            e = u.to(x, 0, z)
            if kind == "win":
                parts.window(e, wide, high, max(2, round(wide / 3)), max(1, round(high / 3.4)))
                g.box("coping", x - wide / 2 - 0.4, -1.1, z - 0.4, x + wide / 2 + 0.4, 0.2, z)
            elif kind in ("door", "glass", "exit"):
                parts.doorway(e, wide, high, 1.6, "DoorWhite" if kind == "glass" else "DoorGrey", -84 if kind == "exit" else 84, "steel_yellow" if kind == "door" else "steel", both=wide > 7)
                q = e.ghost()
                q.box("coping", -wide / 2 - 1, -3.6, high + 0.6, wide / 2 + 1, -0.7, high + 1.0)
            else:
                shutter(e, wide, high, 0.86 if kind == "up" else 0.5)
    g = f.ghost()
    parts.plate(f, "coping", -hw - 1.4, -hd - 1.4, hw + 1.4, hd + 1.4, h, h + 1, [hole] if hole else ())
    parts.plate(g, "ceiling_dark", -hw + 0.7, -hd + 0.7, hw - 0.7, hd - 0.7, h - 0.1, h, [hole] if hole else ())
    for a, b in (((-hw, -hd), (hw, -hd)), ((hw, -hd), (hw, hd)), ((hw, hd), (-hw, hd)), ((-hw, hd), (-hw, -hd))):
        f.wall("wall", a, b, h + 1, h + 3, 1.2)
    for i, (u, v) in enumerate(vents):
        x, y = -hw + w * u, -hd + d * v
        f.box("vent", x - 5, y - 3.4, h + 1, x + 5, y + 3.4, h + 5, 0.2)
        g.lathe("steel_dark", x, y, [(0, h + 5), (2.8, h + 5), (2.8, h + 5.7), (0, h + 5.7)], 20)
        if i == 0:
            g.pipe("duct", [(x + 5, y, h + 3), (x + 12, y, h + 3), (x + 12, y, h)], 1.3, 12)
    if words:
        for key, at, yaw, out in (("s", 0, 0, hd), ("n", 0, 180, hd), ("e", 0, 90, hw), ("w", 0, -90, hw)):
            if key in words:
                wide = min(6 + len(words[key]) * 1.6, 2 * (hw if key in "sn" else hd) - 6)
                q = f.to(0, 0, 0, yaw)  # Before the pillars of the wall, on a box that comes out as much as them.
                q.ghost().box("steel_dark", -wide / 2 + 0.2, -out - 1.74, h - 3.6, wide / 2 - 0.2, -out - 1.0, h - 0.8)
                parts.sign(q, words[key], 0, -out - 1.74, h - 2.2, wide, 3, 0, "steel_navy")
    return f


def shutter(e, w, h, up):
    """A roller door in a hole of w x h whose sill is the origin. up: how much of it is open."""
    parts.frame(e, w, h, 1.8, "steel_yellow", 0.6, 0.3)
    z = h * up
    e.box("steel_slate", -w / 2, -0.3, z, w / 2, 0.3, h)
    for q in np.arange(z + 0.2, h, 0.9):
        e.ghost().box("steel_dark", -w / 2, -0.42, q, w / 2, -0.3, q + 0.12)
    e.box("steel_dark", -w / 2 + 0.6, -0.4, z - 0.3, w / 2 - 0.6, 0.4, z)
    e.mark("Shutter", 0, 0, 0, 0, width=w, height=h, open=up)


def floor(f, mat, x0, y0, x1, y1, ceiling=None, z=14.4, lamps=(2, 2), dead=0.35, seed=1, kind="PanelLamp", hole=None):
    """The floor of a room, its hanging ceiling and its lamps, some of them out."""
    g = f.ghost()
    ROOMS.append((f, x0, y0, x1, y1, z, bool(ceiling)))
    g.box(mat, x0, y0, 0, x1, y1, UP)
    if ceiling:
        parts.plate(f, ceiling, x0, y0, x1, y1, z, z + 0.4, [hole] if hole else ())
    rng = np.random.default_rng(seed)
    out = base.breakage.Damage(f, 5).dead(kind)
    for i in range(lamps[0]):
        for j in range(lamps[1]):
            x, y = x0 + (x1 - x0) * (i + 0.5) / lamps[0], y0 + (y1 - y0) * (j + 0.5) / lamps[1]
            which = out if rng.random() < dead else kind
            if hole and hole[0] - 3.5 < x < hole[2] + 3.5 and hole[1] - 2 < y < hole[3] + 2:
                continue
            f.put(which, x, y, z)


def worn(f, seed, x0, y0, x1, y1, stains=6, things=6, names=("BoxOpen", "HardHat0", "GasMask", "Backpack1", "Cans")):
    """What years did to it, and what those that ran dropped."""
    rng = np.random.default_rng(seed)
    g = f.ghost()
    for i in range(stains):
        r = rng.uniform(1.6, min(7, (x1 - x0) / 3.2, (y1 - y0) / 3.2))
        shapes.soot(g, rng.uniform(x0 + r * 1.4, x1 - r * 1.4), rng.uniform(y0 + r * 1.4, y1 - r * 1.4), r, UP + 0.02 + 0.001 * i, "grime", seed * 10 + i)
    floors.papers(f, rng, x0 + 1, y0 + 1, x1 - 1, y1 - 1, things)
    response.dropped(f, rng, names, x0 + 2, y0 + 2, x1 - 2, y1 - 2, things, UP)


def row(f, name, spots, yaw, keep=()):
    """The same thing many times: (x, y). Those of keep can be looted."""
    for i, (x, y) in enumerate(spots):
        (floors.loot if i in keep else lambda q, *a: q.put(a[0], a[1], a[2], UP, a[3]))(f, name, x, y, yaw)


def split(f, mat, a, b, doors=(), high=14.6):
    """A wall inside, with doors of 6 x 9.4 at those distances from a."""
    f.wall(mat, a, b, 0, high, 0.8, [(x - 3, x + 3, 0, 9.4) for x in doors])


def restricted(f, x, y, yaw):
    """The armoured door of what matters, with its keypad. The hole is of 10 x 9.6, and -y is outside."""
    d = f.to(x, y, 0, yaw)
    parts.frame(d, 10, 9.6, 1.0, "steel_yellow", 0.35, 0.3)
    d.ghost().box("steel_dark", -5.2, 0.38, 11.05, 12.4, 1.75, 11.6)
    d.put("ArmorLeaf", 7.4, 1.2, 0.02, 0, tag="door")
    d.mark("ArmoredDoor", 0, 1.2, 0, 0, width=9, height=10.6, slides=9)
    d.put("KeypadWall", -6.7, -0.9, 3.2, 0)
    d.mark("Keypad", -6.7, -0.9, 3.2, 0, opens="ArmoredDoor")
    d.put("RedLamp", 7.4, -0.5, 10.6)


def windows(n, long, z, w, h, skip=()):
    return [(long * ((i + 0.5) / n - 0.5), w, z, h, "win") for i in range(n) if i not in skip]


# ------------------------------------------------------------------------------- 9. Control of radiation


def control(k):
    """From the dirty side, at the west, to the clean one: people by the south half, vehicles by the wash of the north one."""
    k = k.of("Control radiactivo")
    _, _, cx, cy, w, d, _, _ = plan.BUILDINGS["control"]
    f = house(k, cx, cy, w, d, 24, {
        "w": [(-20, 10, 0, 9.6, "door"), (20, 18, 0, 17, "up")], "e": [(-20, 10, 0, 9.6, "door"), (20, 18, 0, 17, "half")],
        "s": windows(6, w, 7, 9, 5), "n": windows(6, w, 13, 9, 6)}, words={"s": "RADIATION CONTROL", "e": "RADIATION CONTROL", "w": "CONTAMINATED SIDE"}, vents=((0.2, 0.25), (0.75, 0.25)))
    g = f.ghost()
    f.wall("tile", (-49.3, 0), (49.3, 0), 0, 24, 0.8, [(76, 96, 4, 11)])
    parts.window(f.to(36.7, 0, 4), 20, 7, 5, 1)
    for x, door in ((-22, 20), (4, 20), (24, 20)):
        split(f, "tile", (x, -39.3), (x, -0.4), (door - 0.7,))
        floors.inner(f, x, -20, 90, None, "DoorWhite")
    for i, (x0, x1, mat) in enumerate(((-49.3, -22.4, "epoxy_dark"), (-21.6, 3.6, "tile"), (4.4, 23.6, "tile_mint"), (24.4, 49.3, "epoxy_white"))):
        floor(f, mat, x0, -39.3, x1, -0.4, "ceiling", 14.4, (2, 2), 0.45, 30 + i)
    # They leave their clothes,
    row(f, "ClothesRail", ((-44, -36.6), (-34.6, -36.6)), 0, (0,))
    row(f, "WasteDrum", ((-25, -37), (-28, -37), (-25, -34)), 0)
    row(f, "WasteDrum", ((-46, -2.6), (-43, -2.6), (-40, -2.6)), 0)
    f.put("Bench", -31, -2.2, UP, 0)
    parts.sign(f, "LEAVE ALL CLOTHES HERE", -35, -0.4, 11, 17, 1.8, 0, "steel_red")
    parts.line(f, "paint_yellow", (-26, -39), (-26, -0.6), 0.5, UP + 0.02)
    # wash,
    row(f, "Shower", [(x, -0.5) for x in (-18, -12.6, -7.2, -1.8)], 0)
    row(f, "Shower", [(x, -39.1) for x in (-16.4, -11, -5.6, -0.2)], 180)
    for y in (-31, -9):
        g.box("grate_dark", -20, y - 0.6, UP, 2, y + 0.6, UP + 0.05)
    # dress again,
    row(f, "LockerBank", ((14, -0.5),), 0, (0,))
    row(f, "LockerBankOpen1", ((14, -39.1),), 180, (0,))
    row(f, "ChangingBench", ((14, -32), (14, -9.5)), 0)
    # and somebody measures them before they go out.
    parts.glazed(f.to(0, 0, UP), (33, -39.2), (33, -24))
    parts.glazed(f.to(0, 0, UP), (33, -16), (33, -0.5))
    for y in (-22, -18):
        f.put("Portal", 33, y, UP, 90, 0.56)
    f.put("Scanner", 42, -35, UP, 0)
    f.put("StationGates", 40, -4.6, UP, 0)
    f.put("Chair", 40, -8.4, UP, 200)
    floors.screen(f, "radiation", 36.7, -0.6, 12.7, 4.8, 2.7)  # Over the window.
    worn(f, 91, -48, -38, -23, -2, 6, 6, ("GasMask", "Backpack1", "HardHat0", "BoxOpen"))
    worn(f, 92, 34, -30, 48, -8, 3, 3)
    # The wash of vehicles: arches of water, drains and what they mixed with it.
    floor(f, "smooth", -49.3, 0.4, 49.3, 39.3, None, 23.8, (4, 2), 0.4, 38)
    for x in (-28, 0, 28):
        g.box("grate_dark", x - 1, 8, UP, x + 1, 32, UP + 0.05)
        for y in (9.6, 30.4):
            f.box("steel_yellow", x - 0.6, y - 0.6, 0, x + 0.6, y + 0.6, 17.5)
            for z in np.arange(3, 16, 2.6):
                g.rod("brass", (x, y, z), (x, y + (1.2 if y < 20 else -1.2), z - 0.2), 0.14, 0.24, 8)
        g.box("steel_yellow", x - 0.5, 9, 16.6, x + 0.5, 31, 17.5)
        for y in np.arange(12, 30, 3.2):
            g.rod("brass", (x, y, 16.6), (x, y, 15.6), 0.14, 0.24, 8)
        g.pipe("pipe_white", [(x, 30.4, 14), (x, 36, 14), (x, 36, 6)], 0.4, 10)
    for x in (-28, 0, 28):
        g.lathe("plastic_blue", x, 36, [(0, 0), (2.6, 0), (2.6, 7.4), (2.2, 8.2), (0, 8.4)], 20)
        f.collide(x - 2.4, 33.6, 0, x + 2.4, 38.4, 8.2)
    for y in (13.6, 26.4):
        parts.line(f, "paint_yellow", (-49, y), (49, y), 0.6, UP + 0.02)
    lib.load(k.store, "Escort_1")
    f.put("Escort_1", 6, 20, UP, -84)
    f.mark("Vehicle", 6, 20, UP, -84, model="Escort_1", state="ok", convoy="wash")
    for i, (x, y, r) in enumerate(((-6, 16, 7), (12, 26, 6), (22, 14, 5), (-26, 24, 6))):
        shapes.disc(g, "foam_old", x, y, r, UP + 0.04 + 0.002 * i, 60 + i, 0.5, 26)
    f.put("SupplyRack", -14, 38.9, UP, 0)
    f.put("SupplyRack", 14, 38.9, UP, 0)
    f.put("Extinguisher", -40, 0.4, 3.4, 180)
    f.put("Extinguisher", 48, -0.4, 3.4, 0)
    f.put("Lever", 27, 1.4, UP, 180)
    f.mark("Lever", 27, 1.4, UP, 180, does="vehicle wash")
    parts.sign(f.to(0, 0.45, 0, 180), "STOP ENGINE  -  WINDOWS CLOSED", 20, 0, 12, 24, 2, 0, "steel_red")
    k.put("BoardRadiation", cx - 58, cy - 34, SLAB, -90)
    k.mark("RadiationControl", cx, cy, 0, 0)


# ------------------------------------------------------------------------------- 10. Medical


def medical(k):
    """Two floors along a corridor from the door of the ambulances to the stairs."""
    k = k.of("Zona médica")
    _, _, cx, cy, w, d, _, _ = plan.BUILDINGS["medical"]
    rows = lambda n, skip=(): windows(n, w, 5, 8, 6, skip) + windows(n, w, 22, 8, 6)
    f = house(k, cx, cy, w, d, 34, {"s": rows(8), "n": rows(8), "w": [(0, 12, 0, 10, "glass"), *[(y, 8, z, 6, "win") for y in (-30, 30) for z in (5, 22)], (0, 10, 22, 6, "win")], "e": [(0, 5.6, 0, 9, "exit"), *[(y, 8, z, 6, "win") for y in (-26, 26) for z in (5, 22)]]},
        "tile", "steel_white", {"w": "EMERGENCY", "n": "MEDICAL BUILDING", "s": "MEDICAL BUILDING"}, ((0.2, 0.7), (0.6, 0.3), (0.8, 0.7)))
    c = k.to(cx - w / 2 - 1, cy)  # Where ambulances stop.
    c.box("steel_white", -15, -13, 12.6, 0.4, 13, 13.8)
    for y in (-11.6, 11.6):
        c.box("smooth", -14, y - 0.7, 0, -12.6, y + 0.7, 12.6)
    parts.sign(c.to(-15.05, 0, 0, -90), "AMBULANCES", 0, 0, 13.2, 14, 1.1, 0, "steel_red")
    E, W, S, N = 64.2, -64.2, -44.2, 44.2
    x0, y0, x1, y1 = plan.MED_LIFT
    hole = (x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5)
    parts.plate(f, "smooth", W, S, E, N, 16, 17, [(44.2, -7.5, 64, 7.5), hole])
    for n in (0, 1):
        z = f.to(0, 0, 17 * n)
        mainbuilding.stairs(z.to(E, 0, 0, 180), n + 1, n == 0, n == 0)
        floor(z, "terrazzo", W, -7.6, 38, 7.6, "ceiling", 14.4, (6, 1), 0.4, 50 + n)
        south = (-30, 20) if n == 0 else (0, 22, 43)
        north = (-35, -5, 20) if n == 0 else (-15, 20)
        doors = {(0, -1): (40, 95), (0, 1): (20, 50, 72, 99.2), (1, -1): (32, 75, 97), (1, 1): (25, 67, 99.2)}
        for s, cuts in ((-1, south), (1, north)):
            y, ends = s * 8, [W, *cuts, E]
            holes = [(x - 3, x + 3, 0, 9.4) for x in doors[n, s]]
            if (n, s) == (0, -1):
                holes = [(0, 33.6, 0, 11), (57, 63, 0, 9.4), (93, 103, 0, 9.6)]
            if s > 0:
                c = lifts.middle(plan.MED_LIFT) - W
                holes = sorted([*holes, (c - lifts.SMALL / 2, c + lifts.SMALL / 2, 0, lifts.LOW)])
            z.wall("two_tone", (W, y), (E, y), 0, 14.6, 0.8, holes)
            for x in cuts:  # Who directs has a room behind that of who writes for them.
                inside = (n, s, x) == (1, -1, 43)
                z.wall("two_tone", (x, y + s * 0.4), (x, S if s < 0 else N), 0, 14.6, 0.8, [(9, 15, 0, 9.4)] if inside else ())
                if inside:
                    floors.inner(z, x, y - 12.4, 90, None, "DoorWhite")
            for i, (a, b) in enumerate(zip(ends, ends[1:])):
                q = sorted((y + s * 0.4, S if s < 0 else N))
                floor(z, ("epoxy_white", "tile", "tile_mint", "epoxy")[(i + n) % 4], a + 0.4, q[0], b - 0.4, q[1], "ceiling", 14.4, (max(1, round((b - a) / 18)), 2), 0.4, 60 + 10 * n + i + 4 * s, hole=hole if s > 0 and a < x1 < b else None)
            for i, x in enumerate(doors[n, s]):
                if (n, s) == (0, -1):
                    continue
                words = {(0, 1): ("SURGERY 1", "SURGERY 2", "WASH  /  TOILETS", "X-RAY"), (1, -1): ("ISOLATION", "DOCTORS", "DIRECTOR"), (1, 1): ("TEST LABORATORY", "STAFF", "ON CALL")}[n, s][i]
                floors.inner(z, W + x, y, 0 if s > 0 else 180, words, "DoorWhite")
    # First floor. The wait, open to the corridor,
    f.put("Reception", -48, -33, UP, 180)
    f.put("Chair", -48, -38, UP, 170)
    row(f, "FilingCabinet", ((-55, -42.6), (-52.4, -42.6)), 180)
    row(f, "Bench", ((-58, -10), (-49, -10)), 0)
    row(f, "Bench", ((-62.6, -20), ), 90)
    f.put("VendingMachine", -33, -38, UP, -90)
    f.put("Plant", -62, -42, UP)
    # the urgent ones, with curtains between them,
    floors.inner(f, W + 60, -8, 180, "WARD", "DoorWhite")
    for i in range(6):
        x = -25 + i * 8
        f.put("HospitalBed", x, -43.6, UP, 180)
        f.put("Monitor", x + 2.9, -42.4, UP, 180)
        if i:
            f.put("Curtain", x - 4, -34.6, UP, 0)
        if i % 2:
            f.put("DripStand", x - 2.6, -37, UP, 30 * i)
    row(f, "InstrumentCart", ((-6, -28), (12, -30)), 30)
    row(f, "MedShelf", ((-20, -9), (10, -9)), 0, (0, 1))
    f.put("OxygenTanks", 17, -9, UP, 0)
    # and the medicines, under key.
    restricted(f, W + 98, -8, 180)
    parts.sign(f.to(W + 98, -7.55, 0, 180), "PHARMACY  -  STAFF ONLY", 0, 0, 12.7, 15, 1.3, 0, "steel_red")
    row(f, "MedkitShelf", ((27, -43.6), (38, -43.6), (49, -43.6)), 180, (0, 1, 2))
    row(f, "MedShelf", ((63.4, -36), (63.4, -17)), -90, (0, 1))
    row(f, "MedShelf", ((44, -26), (54, -26)), 0)
    f.put("OfficeDesk", 26, -26, UP, 90)
    for x, a in ((-49.6, 8), (-20, -6)):
        f.put("OperatingTable", x, 26, UP, a)
        f.put("SurgeryLamp", x, 26, 14.4, a)
        f.put("InstrumentCart", x + 6, 22, UP, 70)
        f.put("Monitor", x - 5.4, 27, UP, 40)
        f.put("OxygenTanks", x + 6, 43.7, UP, 0)
        f.put("SinksWindow", x - 6, 44.18, UP, 0)
    row(f, "MedShelf", ((-63.4, 18), (-34, 34)), 90, (0,))
    row(f, "Shower", ((-1, 43.6), (5, 43.6), (11, 43.6)), 0)
    toilets.cabins(f, -4.6, 20, 90, 3, (80, 0, 20))
    for y in (22, 26):
        f.put("Basin", 19.6, y, UP, -90)
    row(f, "Bench", ((13, 9.8),), 180)
    f.put("Scanner", 48, 28, UP, 90)  # The rays, and who looks at them behind a glass.
    parts.glazed(f.to(0, 0, UP), (38, 20), (38, 44))
    f.put("Workstation", 28, 41, UP, 0)
    f.put("Chair", 28, 37, UP, 200)
    f.put("HospitalBed", 60.4, 43.6, UP, 0)
    # Second floor. Those that could not be with the rest, each behind a glass,
    z = f.to(0, 0, 17)
    for i in range(4):
        x = -56 + i * 16
        parts.glazed(z.to(0, 0, UP), (x - 8, -26), (x - 2.8, -26))
        parts.glazed(z.to(0, 0, UP), (x + 2.8, -26), (x + 8, -26))
        if i:
            parts.glazed(z.to(0, 0, UP), (x - 8, -44), (x - 8, -26.2))
        z.put("HospitalBed", x, -43.6, UP, 180)
        z.put("DripStand", x - 3, -38, UP, 20)
        z.put("Monitor", x + 3.4, -42, UP, 180)
    row(z, "InstrumentCart", ((-60, -22), (-20, -22)), 0)
    row(z, "MedShelf", ((-50, -9), (-18, -9)), 0, (1,))
    z.put("OxygenTanks", -40, -9, UP, 0)
    # doctors,
    for x in (11, 32.6):
        z.put("OfficeDesk", x, -34, UP, 0)
        z.put("Armchair", x, -38, UP, 180)
        z.put("Bookcase", x - 5, -43.6, UP, 180)
        z.put("Sofa", 24.6, -20, UP, 90) if x > 20 else z.put("FilingCabinet", x + 8, -10, UP, 0)
    z.put("ChiefDesk", 54, -32, UP, 0)
    z.put("Armchair", 54, -36.4, UP, 180)
    row(z, "Bookcase", ((48, -43.6), (60, -43.6)), 180, (0,))
    z.put("Plant", 61, -11, UP)
    # the laboratory of tests,
    row(z, "LabBench", ((-52, 26), (-30, 26)), 0)
    row(z, "SinksWindow", ((-58, 44.18), (-47, 44.18)), 0)
    row(z, "Centrifuge", ((-36, 41.6), (-30, 41.6)), 0)
    z.put("Autoclave", -20, 41.6, UP, 0)
    row(z, "MedShelf", ((-63.4, 16),), 90, (0,))
    # and those who slept here between one night and the next.
    z.put("Kitchen", -2, 43.6, UP, 0)
    z.put("DiningTable", 0, 26, UP, 0)
    row(z, "Chair", ((-2, 22), (2, 22)), 0)
    row(z, "Chair", ((-2, 30), (2, 30)), 180)
    z.put("Sofa", 17.4, 18, UP, -90)
    row(z, "Bunk", [(26 + i * 7, 43.6) for i in range(5)], 0)
    row(z, "Locker", [(41 + i * 2.6, 9.6) for i in range(8)], 180, (0, 3, 6))
    for n, some in ((0, ((-62, -28, -32, -12), (-28, -32, 18, -12), (24, -38, 60, -12), (-62, 10, -37, 40), (-33, 10, -7, 40), (34, 10, 60, 40), (-60, -7, 34, 7))), (1, ((-62, -24, -2, -10), (2, -40, 20, -12), (-60, 10, -17, 40), (-12, 10, 18, 40), (34, 12, 60, 34), (-60, -7, 34, 7)))):
        for i, q in enumerate(some):
            worn(f.to(0, 0, 17 * n), 120 + n * 20 + i, *q, 5, 5, ("Pills", "BoxOpen", "GasMask", "Backpack0", "Pills"))
    lifts.medical(k, f)
    parts.ladder(f, 48.75, 47.35, 0, 37, 180, w=1.7)  # To the roof, where the motor of the lift is. It goes up by a pillar.
    f.mark("Ladder", 48.75, 47.35, 0, 180, height=37, width=1.7)
    f.put("Stretcher", -22, 3.6, UP, 84)
    f.put("Wheelchair", 6, -4.4, UP, 60)
    z.put("Wheelchair", -36, 4.6, UP, 200)
    f.put("Extinguisher", -4, 7.6, 3.4, 0)
    z.put("Extinguisher", -14, 7.6, 3.4, 0)
    k.mark("Medical", cx, cy, 0, 0)


# ------------------------------------------------------------------------------- 11. Firemen


SHAFT = (41.8, -27.2, 52.2, -16.8)  # Of the tower of the firemen, from the room of the gear to the top: x0, y0, x1, y1.


def tower(f, t):
    """Where hoses are hung to dry: open from the floor of the gear, with a ladder that goes also to the roof."""
    x0, y0, x1, y1 = SHAFT
    g = f.ghost()
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        f.wall("bunker", np.array(a) - np.sign([b[0] - a[0], b[1] - a[1]]) * 0.6, np.array(b), 14.4, 25, 0.6)
    for a, b, ways in (((-6, -5.6), (6, -5.6), ()), ((5.6, -5.2), (5.6, 5.2), ()), ((6, 5.6), (-6, 5.6), ()), ((-5.6, 5.2), (-5.6, -5.2), ((0.2, 5.8, 0, 9),))):
        t.wall("wall", a, b, 0, 26, 0.8, ways)
    parts.doorway(t.to(-5.6, 2.2, 0, -90), 5.6, 9, 0.8, "DoorGrey", -84, "steel_yellow")
    q = f.to(0, 0, 26)
    q.box("grate", x0, -22, -0.3, 48.4, y1, 0)  # From the ladder to the door.
    q.box("grate", 48.4, y1 - 1.6, -0.3, x1, y1, 0)
    parts.rail(q, [(x0, -22), (48.4, -22), (48.4, y1 - 1.6)], 0, 3.6)
    parts.ladder(f, x1 - 1.0, -20.4, UP, 26, -90, w=2.0)
    g.box("steel_dark", x1 - 0.5, -21.8, 14.4, x1, -19, 14.6)
    for y in (-26, -23.8):
        g.beam("steel_yellow", (x0 - 0.4, y, 46), (x1 + 0.4, y, 46), 0.4)
        for i in range(5):
            if (i, y) in ((3, -26), (1, -23.8)):
                continue
            x = x0 + 1.4 + i * 1.9
            g.rod("steel_dark", (x, y, 45.8), (x, y, 45), 0.1, sides=5)
            m = ("flag_red", "linen")[i % 2]
            low = 17 + (i * 37 % 11)
            for u in (-0.22, 0.22):
                g.box(m, x + u - 0.17, y - 0.12, low, x + u + 0.17, y + 0.12, 45)
    f.light(47, -22, 40, (1, 0.93, 0.8), 0.8, 26)
    f.put("BunkerLamp", 47, y1, 36, 0)


def hose_cabinet(store):
    """Shut and flat, with its back at y = 0: rolled hoses in sight looked like something else to the moderation of Roblox."""
    p = kit.prop(store, "HoseCabinet")  # 3.6 wide and 4.1 high.
    p.box("steel_red", -1.8, -0.62, 0, 1.8, 0, 4.1)
    g = p.ghost()
    for a, b, c, e in ((-1.8, 0, 1.8, 0.2), (-1.8, 3.9, 1.8, 4.1), (-1.8, 0.2, -1.6, 3.9), (1.6, 0.2, 1.8, 3.9)):  # Its frame.
        g.box("steel_light", a, -0.72, b, c, -0.62, e)
    g.box("steel_dark", 1.12, -0.7, 1.55, 1.36, -0.62, 2.35)
    g.box("steel_light", 1.18, -0.82, 1.6, 1.3, -0.7, 2.3)  # The handle
    for z in (0.75, 3.35):  # Hinges
        g.box("steel_dark", -1.58, -0.7, z - 0.18, -1.44, -0.62, z + 0.18)
    p.text("paint_white", "FIRE", 0, -0.62, 2.95, 0.72)
    p.text("paint_white", "HOSE", 0, -0.62, 2.3, 0.72)


def fire(k):
    hose_cabinet(k.store)
    k = k.of("Bomberos")
    _, _, cx, cy, w, d, _, _ = plan.BUILDINGS["fire"]
    y = cy - d / 2 + 31
    f = house(k, cx, y, w, 60, 25, {
        "w": [(v, 15, 0, 16, "up") for v in (-19, 0, 19)], "e": [(0, 6, 0, 9.4, "door"), (-14, 6, 5, 5, "win"), (18, 9, 5, 5, "win")],
        "s": windows(7, w, 9, 9, 6), "n": [(36, 6, 0, 9.4, "door"), *windows(7, w, 13, 9, 5)]}, "bunker", "steel_red", {"w": "FIRE STATION", "s": "FIRE STATION"}, ((0.75, 0.5),), hole=SHAFT)
    g = f.ghost()
    floor(f, "epoxy", -54.2, -29.2, 11.6, 29.2, None, 24.8, (3, 3), 0.3, 71)
    for v in (-9.5, 9.5):
        parts.line(f, "paint_yellow", (-54, v), (-14, v), 0.6, UP + 0.02)
    f.put("FireEngine", -30, -19, UP, -90)  # One did not start. The other two never came back.
    f.mark("Vehicle", -30, -19, UP, -90, model="FireEngine", state="ok")
    for i, v in enumerate((0, 19)):
        shapes.disc(g, "bank_damp", -32, v, 4, UP + 0.03, 80 + i, 0.4, 24)
        parts.hatch(f, "paint_yellow", -52, v - 6.5, -49, v + 6.5, UP + 0.02)
    f.wall("bunker", (12, -29.3), (12, 29.3), 0, 24.9, 0.8, [(7, 13, 0, 9.4), (26.3, 32.3, 0, 9.4), (46, 52, 0, 9.4)])
    for v, words in ((-19.3, "GEAR"), (0, "ALARMS"), (19.7, "CANTEEN")):
        floors.inner(f, 12, v, -90, words)
    row(f, "ClothesRail", ((10.2, -9.6), (10.2, 9.8)), -90, (1,))  # What they put on, ready by the wall.
    row(f, "GearShelf", ((0, 28.9), (-12, 28.9)), 0, (0, 1))
    row(f, "Locker", [(-24 - i * 2.6, 28) for i in range(8)], 0, (1, 5))
    row(f, "SupplyRack", ((0, -28.9), (-12, -28.9)), 180)
    f.put("ToolCart", 9.6, -24, UP, -90)
    for i in range(5):  # The hoses, in their cabinets on the wall, under the windows.
        f.put("HoseCabinet", -44 + i * 5.4, -29.2, 4.3, 180)
    split(f, "two_tone", (12.4, -9.4), (54.2, -9.4), (), 14.6)
    split(f, "two_tone", (12.4, 9.4), (54.2, 9.4), (20,), 14.6)
    floors.inner(f, 32.4, 9.4, 0, None)
    for i, (a, b) in enumerate(((-29.2, -9.8), (-9, 9), (9.8, 29.2))):
        floor(f, ("epoxy_dark", "tech_floor", "terrazzo")[i], 12.4, a, 54.2, b, "ceiling", 14.4, (2, 1), 0.3, 74 + i, hole=None if i else SHAFT)
    row(f, "GearShelf", ((20, -28.9), (32, -28.9), (44, -28.9)), 180, (0, 2))
    row(f, "ClothesRail", ((30, -12), (40, -12)), 180, (0,))
    row(f, "ChangingBench", ((30, -20.5),), 0)
    f.put("StationGates", 48, 6, UP, 0)
    f.put("Chair", 48, 2.4, UP, 190)
    f.put("Workstation", 38, 6, UP, 0)
    f.put("Chair", 38, 2, UP, 170)
    floors.screen(f, "status", 23.2, 8.9, 7, 8, 4.6)
    for x, y, a in ((11.5, -14, -90), (12.5, 3.6, 90)):
        f.put("Extinguisher", x, y, 3.4, a)
    f.put("Lever", 46, -7.8, UP, 180)
    f.mark("Lever", 46, -7.8, UP, 180, does="fire siren")
    f.put("Kitchen", 46.6, 28.6, UP, 0)
    f.put("DiningTable", 24, 21, UP, 0)
    row(f, "Chair", ((22, 17), (26, 17)), 0)
    row(f, "Chair", ((22, 25), (26, 25)), 180)
    f.put("Sofa", 47, 12.2, UP, 180)
    f.put("VendingMachine", 15, 27, UP, 0)
    for a, b, ways in (((19, -9), (19, 1.6), ()), ((19, 1.6), (34, 1.6), ()), ((34, -9), (34, 1.6), (5.6,))):  # Toilets
        split(f, "two_tone", a, b, ways, 14.4)
    floors.inner(f, 34, -3.4, 90, "TOILETS", "DoorWhite", swing=-82)
    g.box("tile", 19.4, -9, UP, 33.6, 1.2, UP + 0.03)
    toilets.cabins(f, 29.5, -9, 180, 2, (72, 0))
    f.put("Basin", 31.8, -9, UP, 180)
    worn(f, 171, -50, -8, 6, 26, 9, 8, ("HardHat1", "GasMask", "HardHat1", "Jerrycan"))
    worn(f, 172, 15, -26, 52, -13, 3, 4, ("HardHat1", "GasMask", "Backpack1"))
    worn(f, 173, 15, 12, 40, 27, 3, 4, ("Cans", "Cans", "BoxOpen"))
    t = f.to(47, -22, 26)  # The tower where hoses are hung to dry.
    tower(f, t)
    for a in range(4):
        q = t.to(0, 0, 0, 90 * a).ghost()
        q.box("vent", -3, -6.15, 17, 3, -6, 23)
        q.box("steel_red", -6.2, -6.3, 24, 6.2, -5.9, 26.6)
    t.ghost().box("coping", -6.6, -6.6, 26, 6.6, 6.6, 27)
    t.ghost().rod("steel_light", (0, 0, 27), (0, 0, 36), 0.15, 0.08, 6)
    t.ghost().ball("glow_red", 0, 0, 36, 0.4, 8, 6)
    # The pad: raised, with its ramp, its lights and one that did not take off.
    p = k.to(cx, cy + 39).of("Helipuerto")
    r = 25
    p.prism("smooth", [(math.cos(math.radians(22.5 + 45 * i)) * r / math.cos(math.radians(22.5)), math.sin(math.radians(22.5 + 45 * i)) * r / math.cos(math.radians(22.5))) for i in range(8)], "z", -1, 2.4)
    p.collide(-r, -r * 0.42, -1, r, r * 0.42, 2.4)
    p.collide(-r * 0.42, -r, -1, r * 0.42, r, 2.4)
    p.collide(-r * 0.71, -r * 0.71, -1, r * 0.71, r * 0.71, 2.4)
    shapes.ring(p.ghost(), "paint_yellow", 0, 0, 19, 20.2, 2.4, 2.44, 48)
    for x in (-5.4, 5.4):
        p.ghost().box("paint_white", x - 1.1, -8, 2.4, x + 1.1, 8, 2.44)
    p.ghost().box("paint_white", -5.4, -1.1, 2.4, 5.4, 1.1, 2.44)
    for i in range(16):
        a = 2 * math.pi * i / 16
        p.ghost().ball("glow_green" if i % 3 else "steel_dark", math.cos(a) * 23.6, math.sin(a) * 23.6, 2.45, 0.3, 8, 4, low=0)
    p.hexa("smooth", [(-r - 14, -7, 0), (-r, -7, 0), (-r, 7, 0), (-r - 14, 7, 0)], [(-r - 14, -7, 0.1), (-r, -7, 2.4), (-r, 7, 2.4), (-r - 14, 7, 0.1)], False)
    m = np.eye(4)
    a = math.atan2(2.3, 14)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(a), -math.sin(a), math.sin(a), math.cos(a)
    m[:3, 3] = (-r - 7, 0, 1.25)
    p.collide(-7.2, -7, -1, 7.2, 7, 0, m)
    lib.load(k.store, "Helicopter_0")
    p.put("Helicopter_0", 0, 0, 2.44, 24)
    p.mark("Vehicle", 0, 0, 2.44, 24, model="Helicopter_0", state="ok")
    for i in range(2):
        p.box("smooth", r + 2 * i, -13, -1, r + 2 + 2 * i, -6, 1.6 - 0.8 * i)
    p.put("FuelPump", 29, 14, SLAB, -90)
    p.mark("Fuel", 29, 14, SLAB, -90)
    row(p, "Barrel", ((29, 7.4), (29, 4.8), (31.6, 6)), 0)
    q = p.to(-30, 20)  # Which way the wind goes.
    q.ghost().rod("steel_light", (0, 0, 0), (0, 0, 17), 0.2, sides=8)
    q.collide(-0.25, -0.25, 0, 0.25, 0.25, 17)
    for i in range(4):
        q.ghost().rod("plastic_orange" if i % 2 == 0 else "plastic_white", (0.3 + i * 1.6, 0, 16.6 - i * 0.35), (0.3 + (i + 1) * 1.6, 0, 16.6 - (i + 1) * 0.35), 0.85 - i * 0.12, 0.85 - (i + 1) * 0.12, 12)


# ------------------------------------------------------------------------------- 12. Spent fuel


def fuel(k):
    """The pool where the rods cool down for years, over the ground, with a way around it; the casks at the west."""
    k = k.of("Combustible gastado")
    _, _, cx, cy, w, d, _, _ = plan.BUILDINGS["fuel"]
    f = house(k, cx, cy, w, d, 32, {
        "w": [(-24, 20, 0, 19, "half")], "e": [(-36, 10, 0, 9.6, "door")], "s": windows(9, w, 15, 9, 5), "n": windows(9, w, 15, 9, 5)},
        "blast", "clad", {"s": "SPENT FUEL STORAGE", "w": "SPENT FUEL", "e": "SPENT FUEL STORAGE"}, ((0.2, 0.7), (0.5, 0.7), (0.8, 0.7)))
    g = f.ghost()
    floor(f, "epoxy", -69.2, -49.2, 69.2, 49.2, None, 31.8, (5, 3), 0.35, 81)
    x0, y0, x1, y1, deck, top = -26, -14, 58, 36, 5, 7.2
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        f.wall("blast", a, b, 0, top, 1.6)
        u = f.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        u.ghost().box("steel_yellow", -0.9, -0.95, top, math.dist(a, b) + 0.9, 0.95, top + 0.2)
    p = f.of("Combustible gastado piscina").ghost()
    p.box("glow_pool", x0 + 0.8, y0 + 0.8, UP, x1 - 0.8, y1 - 0.8, UP + 0.04)
    for i in range(11):
        for j in range(6):
            if (i, j) in ((3, 2), (4, 2), (9, 4)):
                continue
            x, y = x0 + 6 + i * 7.2, y0 + 5 + j * 8
            p.box("steel_slate", x - 2.6, y - 2.9, 0.1, x + 2.6, y + 2.9, 3.4)
            for u in (-1.2, 1.2):
                for v in (-1.4, 1.4):
                    p.box("glow_blue" if (i * 3 + j + u + v) % 3 < 0.7 else "glow_pool", x + u - 0.9, y + v - 1.0, 3.4, x + u + 0.9, y + v + 1.0, 3.5)
    p.box("pool_water", x0 + 0.8, y0 + 0.8, 6.2, x1 - 0.8, y1 - 0.8, 6.25)
    for x in (-10, 16, 42):
        f.light(x, 11, 17, (0.35, 0.65, 1), 1.6, 44)
    f.collide(x0, y0, 0, x1, y1, 5.2)
    f.mark("Pool", (x0 + x1) / 2, (y0 + y1) / 2, 6, 0, radiation="high")
    # The way around: of grate, with its stairs.
    for a, b, c, e in ((x0 - 8, y0 - 8, x1 + 8, y0 - 0.8), (x0 - 8, y1 + 0.8, x1 + 8, y1 + 8), (x0 - 8, y0 - 0.8, x0 - 0.8, y1 + 0.8), (x1 + 0.8, y0 - 0.8, x1 + 8, y1 + 0.8)):
        f.box("grate", a, b, deck - 0.3, c, e, deck)
    parts.rail(f, [(x0 - 8, y0 - 8), (-1, y0 - 8)], deck)
    parts.rail(f, [(7, y0 - 8), (x1 + 8, y0 - 8), (x1 + 8, y1 + 8), (x0 - 8, y1 + 8), (x0 - 8, y1 - 4)], deck)
    parts.rail(f, [(x0 - 8, y1 - 12), (x0 - 8, y0 - 8)], deck)
    parts.stairs(f.to(3, y0 - 8 - 8, 0, 0), 7, deck, 8, "grate_dark", kind="open")
    parts.stairs(f.to(x0 - 16, y1 - 8, 0, -90), 7, deck, 8, "grate_dark", kind="open")
    for x in np.arange(x0 - 7.6, x1 + 8, 11.4):
        for y in (y0 - 7.6, y1 + 7.6):
            f.box("steel", x - 0.25, y - 0.25, 0, x + 0.25, y + 0.25, deck - 0.3)
    # The crane that takes a rod from its rack to a cask, stopped half way.
    for y in (-46, 46):
        g.steel("steel_yellow", (-68, y, 27), (68, y, 27), 1.6, 2.4)
        for x in np.arange(-64, 65, 16):
            g.box("steel_yellow", x - 0.5, math.copysign(45.2, y), 24, x + 0.5, math.copysign(49.4, y), 25.8)
    for x in (18, 24):
        g.steel("steel_yellow", (x, -46, 29.2), (x, 46, 29.2), 1.4, 2.6)
    g.box("steel_red", 17, 2, 28, 25, 10, 31, 0.2)
    for v in (4.6, 7.4):
        g.rod("steel_dark", (21, v, 28), (21, v, 15), 0.1, sides=6)
    g.box("steel_yellow", 19.6, 4, 13.6, 22.4, 8, 15, 0.1)
    g.box("steel_light", 20.2, 5.2, 8.6, 21.8, 6.8, 13.6)
    g.box("glow_blue", 20.35, 5.35, 7.4, 21.65, 6.65, 8.6)
    f.mark("Crane", 21, 6, 15, 0, moves="x,y")
    # Casks, and the truck platform by which they leave.
    for i, (x, y) in enumerate(((-62, 40), (-52, 40), (-62, 28), (-52, 28), (-62, 16))):
        f.put("Cask", x, y, UP, 20 * i)
    parts.hatch(f, "paint_yellow", -68, 10, -46, 46, UP + 0.02)
    f.put("Forklift", -48, -14, UP, 70)
    f.put("WasteCube", -44, -40, UP, 4)
    f.put("WasteCube", -51.4, -41, UP, 0)
    row(f, "WasteDrum", ((-36, -46.6), (-33, -46.6), (-30, -46.6)), 0)
    # Who watches it, behind glass and lead, and what makes the water go round.
    f.wall("blast", (32, -49.3), (32, -26.6), 0, 13, 1, [(5.7, 15.7, 0, 9.6)])
    f.wall("blast", (32, -27), (69.3, -27), 0, 13, 1, [(8, 32, 4, 10)])
    parts.window(f.to(52, -27, 4), 24, 6, 6, 1, "steel_dark", "glass_lead")
    f.box("ceiling", 31.5, -49.3, 13, 69.3, -26.5, 13.6)
    floor(f, "tech_floor", 32.5, -49.2, 69.2, -27.6, None, 13, (2, 1), 0.2, 82)
    restricted(f, 32, -38.6, 90)
    row(f, "DeskKeys", ((46, -28), (54, -28)), 0)
    row(f, "Chair", ((46, -33), (54, -33)), 0)
    row(f, "ServerRack", ((38, -48.6), (42, -48.6), (46, -48.6)), 180)
    floors.screen(f, "core", 56, -48.7, 7, 8, 4.4, 180)
    row(f, "FeedPump", ((-40, -2), (-40, 13)), 90)
    for y in (-2, 13):
        g.pipe("pipe_white", [(-37, y, 3), (-34.6, y, 3), (-34.6, y, 9), (x0 + 3, y, 9), (x0 + 3, y, 5)], 0.7, 12)
    for x, y, z, yaw in ((-69.18, 20, 14, 90), (7.8, 49.18, 10.4, 0)):  # The second, under the windows.
        shapes.plaque(f, x, y, z, yaw, 3.4)
    worn(f, 181, -66, -34, -20, -20, 5, 6, ("HardHat0", "GasMask", "Dosimeter"))
    worn(f, 182, 34, -46, 68, -34, 3, 4, ("GasMask", "Dosimeter", "BoxOpen"))
    for x, y, a in ((-69.2, 4, 90), (30, 49.18, 0), (31.5, -46, -90)):
        f.put("Extinguisher", x, y, 3.4, a)
    k.mark("SpentFuel", cx, cy, 0, 0)


# ------------------------------------------------------------------------------- 13. Workshops


def big_props(store):
    if "StoreRack" in store.props:
        return
    p = kit.prop(store, "StoreRack")  # Of pallets: 20 x 5, four levels.
    g = p.ghost()
    rng = np.random.default_rng(5)
    for x in (-10, 0, 10):
        for y in (-2.3, 2.3):
            g.box("steel_navy", x - 0.2, y - 0.2, 0, x + 0.2, y + 0.2, 21)
        for z in np.arange(1, 20, 4):
            g.beam("steel_navy", (x, -2.3, z), (x, 2.3, z + 3), 0.12)
    for i, z in enumerate((0.3, 6.3, 12.3, 18.3)):
        for y in (-2.3, 2.3):
            g.box("steel_yellow", -10, y - 0.15, z - 0.3, 10, y + 0.15, z + 0.3)
        g.box("wood_old", -9.8, -2.2, z + 0.3, 9.8, 2.2, z + 0.5)
        x = -9
        while x < 6.6 and i < 3:
            u, h = rng.uniform(2.6, 4), rng.uniform(1.8, 4.4)
            if rng.random() < 0.78:
                m = ("wood_light", "card", "steel_olive", "plastic_blue", "case")[rng.integers(5)]
                g.box(m, x, -1.9, z + 0.5, x + u, 1.9, z + 0.5 + h, 0.08)
                g.box("steel_dark", x + u / 2 - 0.12, -1.93, z + 0.5, x + u / 2 + 0.12, 1.93, z + 0.53 + h)
            x += u + 0.5
    p.collide(-10.2, -2.5, 0, 10.2, 2.5, 20)
    p = kit.prop(store, "CableDrum")  # Lying on its rim: 3 wide, 6 high.
    g = p.ghost()
    for x in (-1.5, 1.2):
        g.rod("wood_light", (x, 0, 3), (x + 0.3, 0, 3), 3, sides=20)
    g.rod("rubber", (-1.2, 0, 3), (1.2, 0, 3), 2.3, sides=18)
    p.collide(-1.5, -2.6, 0, 1.5, 2.6, 6)
    p = kit.prop(store, "Rotor")  # Of a turbine, over two stands: 26 long.
    g = p.ghost()
    for x in (-10, 10):
        g.hexa("steel_yellow", [(x - 1.4, -3, 0), (x + 1.4, -3, 0), (x + 1.4, 3, 0), (x - 1.4, 3, 0)], [(x - 0.8, -1.2, 4.4), (x + 0.8, -1.2, 4.4), (x + 0.8, 1.2, 4.4), (x - 0.8, 1.2, 4.4)])
    g.rod("steel_light", (-13, 0, 5.2), (13, 0, 5.2), 0.9, sides=16)
    for i in range(9):
        x, r = -7 + i * 1.7, 2.2 + 0.28 * i
        g.rod("alloy", (x, 0, 5.2), (x + 0.3, 0, 5.2), r, sides=28)
        g.rod("steel_dark", (x + 0.3, 0, 5.2), (x + 0.9, 0, 5.2), r - 0.7, sides=20)
    p.collide(-11.4, -3, 0, 11.4, 3, 9)


def workshop(k):
    k = k.of("Talleres")
    big_props(k.store)
    _, _, cx, cy, w, d, _, _ = plan.BUILDINGS["workshop"]
    f = house(k, cx, cy, w, d, 36, {
        "s": [(-70, 20, 0, 19, "up"), (62, 20, 0, 19, "half"), (-20, 8, 0, 9.6, "door"), *windows(14, w, 23, 11, 6)],
        "n": [(62, 20, 0, 19, "half"), *windows(14, w, 23, 11, 6)], "w": [(-10, 8, 0, 9.6, "door"), *windows(6, d, 23, 11, 6)], "e": [(0, 8, 0, 9.6, "door"), *windows(6, d, 23, 11, 6)]},
        "bunker", "clad", {"s": "WORKSHOPS AND STORES", "w": "WORKSHOPS"}, ((0.15, 0.3), (0.35, 0.7), (0.6, 0.3), (0.85, 0.7)))
    g = f.ghost()
    floor(f, "epoxy", -119.2, -54.2, 9.6, 54.2, None, 35.8, (6, 3), 0.35, 91)
    floor(f, "smooth", 10.4, -54.2, 119.2, 54.2, None, 35.8, (5, 3), 0.45, 92)
    f.wall("bunker", (10, -54.3), (10, 54.3), 0, 35.9, 0.8, [(42, 66, 0, 18)])
    parts.frame(f.to(10, -0.3, 0, 90), 24, 18, 0.9, "steel_yellow", 0.6, 0.3)
    for x in (-88, -54, -20, 44, 78):
        for y in (-20, 20) if x < 0 else ():
            f.box("steel", x - 0.7, y - 0.7, 0, x + 0.7, y + 0.7, 29.6)
        g.steel("steel", (x, -54.3, 33.6), (x, 54.3, 33.6), 1.2, 2.2)  # From wall to wall.
    # The hall of machines. A crane, and under it the rotor that was being mended.
    for y in (-20, 20):
        g.steel("steel_yellow", (-119, y, 30.6), (9, y, 30.6), 1.4, 2.0)
    for x in (-47, -42):
        g.steel("steel_yellow", (x, -20, 32.2), (x, 20, 32.2), 1.0, 1.8)
    g.box("steel_red", -47.6, -3, 30.6, -41.4, 3, 33, 0.2)
    g.rod("steel_dark", (-44.5, 0, 30.6), (-44.5, 0, 14), 0.12, sides=6)
    g.box("steel_yellow", -45.4, -0.6, 12.4, -43.6, 0.6, 14, 0.15)
    for x in (-54, -35):
        g.rod("steel_dark", (-44.5, 0, 12.6), (x, 0, 7.4), 0.08, sides=5)
    f.mark("Crane", -44.5, 0, 14, 0, moves="x,y")
    for x, y, w_, d_ in ((-71, 0, 22, 26), (-71, -34, 22, 16), (-37, -34, 22, 14), (-71, 33, 22, 14), (-37, 33, 22, 14)):  # The bays, marked on the floor between the columns.
        for a, b, c, e in ((-w_ / 2, -d_ / 2, w_ / 2, -d_ / 2), (-w_ / 2, d_ / 2, w_ / 2, d_ / 2), (-w_ / 2, -d_ / 2, -w_ / 2, d_ / 2), (w_ / 2, -d_ / 2, w_ / 2, d_ / 2)):
            parts.line(f, "paint_yellow", (x + a, y + b), (x + c, y + e), 0.4, UP + 0.02)
    for x, y, what in ((-71, -34, "EngineStand"), (-65, -34, "EngineStand"), (-37, -34, "FeedPump"), (-71, 33, "FeedPump"), (-37, 33, "Autoclave")):  # What was waiting for its turn.
        f.put(what, x, y, UP, 0)
    row(f, "Pallet", ((-79, -34), (-30, 33), (-72, 6)), 0)
    f.put("CratePile", -72, -4, UP, 10)
    f.put("WireCoil", -48.5, 33, UP, 0)
    f.put("ToolCart", -44, -30, UP, 60)
    f.put("Rotor", -44, 0, UP, 0)
    row(f, "ToolCart", ((-30, 8), (-60, -8)), 30, (0,))
    row(f, "Lathe", [(-106 + i * 13, -50.8) for i in range(2)] + [(-46 + i * 11, -50.8) for i in range(2)], 180)
    row(f, "Lathe", [(-80 + i * 12, 50.8) for i in range(4)], 0)
    row(f, "DrillPress", [(-34 + i * 6, 51) for i in range(4)], 0)
    row(f, "PartsWall", ((-8, 53.6),), 0, (0,))
    row(f, "HeavyRack", ((9, 38), (9, 26)), -90, (1,))
    row(f, "EngineStand", ((-6, -46), (0, -46)), 0)
    f.put("SupplyRack", 9, -34, UP, -90)
    f.put("Pickup0", -92, -20 + 14, UP, 8)  # Over jacks, without a wheel.
    f.mark("Vehicle", -92, -6, UP, 8, model="Pickup0", state="broken")
    f.put("Tyres", -84, -12, UP)
    f.put("ToolCart", -84, 0, UP, -80)
    # Who gives the work, behind glass.
    parts.glazed(f.to(0, 0, UP), (-119, 28), (-98, 28))
    parts.glazed(f.to(0, 0, UP), (-92, 28), (-90, 28))
    parts.glazed(f.to(0, 0, UP), (-90, 28.2), (-90, 54))
    row(f, "OfficeDesk", ((-110, 38), (-99, 38)), 0)
    row(f, "Chair", ((-110, 42), (-99, 42)), 180)
    row(f, "FilingCabinet", ((-117.6, 52.6), (-115, 52.6), (-112.4, 52.6)), 0, (1,))
    f.put("Whiteboard", -101, 54.18, 4, 0)
    # The stores: racks to the ceiling, and a cage for what is worth more.
    for i, x in enumerate((25, 46)):
        for y in (-40, -28, 28, 40) if i else (-40, -28, 40):
            f.put("StoreRack", x, y, UP, 0)
            f.mark("Container", x, y, UP, 0, prop="StoreRack")
    for y in (-42, -29, 29, 42):
        f.put("StoreRack", 86 + 4, y, UP, 0)
        f.mark("Container", 90, y, UP, 0, prop="StoreRack")
    f.put("Forklift", 74, -6, UP, 40)
    row(f, "CableDrum", ((116, 14), (116, 21), (116, -14), (116, -21)), 0)
    row(f, "CratePile", ((106, 6), (106, -8), (56, 5)), 10)
    row(f, "Pallet", ((60, -10), (36, 5)), 20)
    c = f.to(12, 14, 0.0)  # The cage.
    floors.fence(c, 24, ((15, True),))
    floors.bars(c.to(24, 0, 0, 90), 0, 17)
    floors.bars(c.to(0, 17, 0, 0), -1.6, 24)
    c.put("KeypadWall", 14, -0.5, 3.4, 0)
    c.mark("Keypad", 14, -0.5, 3.4, 0, opens="Door")
    c.put("WeaponCabinet", 8, 15.4, UP, 0) if "WeaponCabinet" in k.store.props else None
    floors.loot(c, "SupplyRack", 17, 16.4, 0)
    floors.loot(c, "ToolCart", 2.6, 8, 90)
    worn(f, 191, -114, -46, 4, 24, 14, 12, ("HardHat0", "HardHat1", "Cans", "BoxOpen", "Jerrycan"))
    worn(f, 192, 14, -20, 112, 12, 9, 8, ("HardHat0", "HardHat1"))
    for x, y, z, a in ((60, -10, 0.6, 24), (36, 5, 0.6, 14), (117.8, 27, 0, 88), (117.9, 30.2, 0, 94), (14.4, -13.4, 0, 90), (14.4, -16.8, 0, 86)):  # Boxes: over the pallets, and against the walls.
        f.put("BoxOpen", x, y, UP + z, a)
    for x, y, a in ((-84, -54.18, 180), (-28, 54.18, 0), (100, -54.18, 180), (14, 54.18, 0)):
        f.put("Extinguisher", x, y, 3.4, a)
    k.mark("Workshop", cx, cy, 0, 0)


def build(k):
    vehicles.props(k.store)
    clutter.props(k.store)
    response.props(k.store)
    control(k)
    medical(k)
    fire(k)
    fuel(k)
    workshop(k)


# ------------------------------------------------------------------------------- What years did to them


def age(k):
    """The same as neglect.py did to the main building: colours that went, damp in the walls, dust at their foot, and holes in the ceilings."""
    s = k.store
    for zone, one in OLD.items():
        for name in neglect.WORN:
            if name in s.solids[zone]:
                s.solids[zone][f"{name}_worn{one}"] += s.solids[zone].pop(name)
    rng = np.random.default_rng(515)
    fill, last = None, None
    for r, (f, x0, y0, x1, y1, top, hangs) in enumerate(ROOMS):
        o = f.m[:3, 3]
        if fill is None or np.abs(last - o)[:2].max() > 1:
            fill, last = neglect.Space(s, (o - (130, 70, 3), o + (130, 70, 42))), o.copy()
        bad = 1.3 if OLD[f.zone] else 0.9
        part = fill.part(o[2] + 0.1, o[2] + top)
        g = f.ghost()
        for i in range(int((x1 - x0) * (y1 - y0) / 520 * bad) + 1):  # On the floor.
            q = rng.uniform(1.4, max(1.5, min(9, (x1 - x0) / 3.2, (y1 - y0) / 3.2)))
            shapes.soot(g, rng.uniform(x0 + q * 1.35, x1 - q * 1.35), rng.uniform(y0 + q * 1.35, y1 - q * 1.35), q, UP + 0.028 + 0.0006 * i, "grime", 9000 + r * 60 + i)
        for n, (ax, ay, bx, by) in enumerate(((x1, y0, x0, y0), (x1, y1, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1))):
            long, yaw = math.hypot(bx - ax, by - ay), math.degrees(math.atan2(by - ay, bx - ax))
            w = f.to(ax, ay, 0, yaw)  # The wall is at +y.
            m = max(3, round(long / 3.5))
            edge = [rng.uniform(1.0, 3.2) for _ in range(m + 1)]
            pts = [(long * i / m, -0.02, UP + 0.021) for i in range(m + 1)] + [(long * i / m, -edge[i], UP + 0.021) for i in range(m + 1)]
            w.ghost().mesh("grime", pts, [(m + 1 + i, m + 2 + i, i + 1, i) for i in range(m)])
            for i in range(int(long / 5 * bad) + 1):
                u = rng.uniform(2, long - 2)
                run = rng.random() < 0.45
                a, b = (rng.uniform(0.2, 0.8), rng.uniform(2, 8)) if run else (rng.uniform(0.7, 3.4), rng.uniform(0.7, 3))
                z1 = top - 0.05 if run else rng.uniform(b * 2, top - 0.6)
                z0 = z1 - b if run else max(0.1, z1 - 2 * b)
                at = lambda e, v, z: (w.m @ np.array([u + e, v, z, 1]))[:3]
                face = next((v for v in np.arange(-0.3, 1.0, 0.02) if part.solid(at(0, v, (z0 + z1) / 2))), None)
                if face is None or not all(part.solid(at(e, face + 0.06, z)) and not part.solid(at(e, face - 0.06, z)) for e in (-a * 1.3, 0, a * 1.3) for z in (z0 + 0.05, z1 - 0.05)):
                    continue
                p, q = at(-a * 1.3, face - 0.5, z0 + 0.15), at(a * 1.3, face - 0.05, z1 - 0.15)
                if not part.free(np.minimum(p, q), np.maximum(p, q)):
                    continue
                e = w.to(u, face, 0)
                if run:
                    e.ghost().mesh("grime", [(-a, -0.03, z1), (-a * 0.3, -0.03, z0), (a * 0.35, -0.03, z0 + 0.4), (a, -0.03, z1)], [(0, 1, 2, 3)])
                else:
                    shapes.stain(e, ("grime", "rust_run", "grime")[i % 3], 0, (z0 + z1) / 2, a * 1.6, (z1 - z0) * 0.8, 40000 + r * 90 + n * 20 + i, -0.028 - 0.0002 * i)
        if not hangs:
            continue
        for i in range(int((x1 - x0) * (y1 - y0) / 420 * bad) + 1):  # Plates that fell.
            v = rng.choice((1.5, 3.0))
            x, y = rng.uniform(x0 + v + 0.6, x1 - v - 0.6), rng.uniform(y0 + v + 0.6, y1 - v - 0.6)
            a, b = (f.m @ (x - v, y - v, top - 0.6, 1))[:3], (f.m @ (x + v, y + v, top - 0.02, 1))[:3]
            if not part.free(np.minimum(a, b) - (0.3, 0.3, 0), np.maximum(a, b) + (0.3, 0.3, 0)):
                continue
            g.box("pit_dark", x - v, y - v, top - 0.03, x + v, y + v, top + 0.01)
            for t in np.arange(-v, v + 0.1, 1.5):
                g.box("steel_dark", x + t - 0.06, y - v, top - 0.09, x + t + 0.06, y + v, top - 0.02)
            for t in (-v, v):
                g.box("steel_dark", x - v, y + t - 0.06, top - 0.09, x + v, y + t + 0.06, top - 0.02)
            c, h = f.to(x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), UP, rng.uniform(0, 360)), 2.8
            p, q = c.m[:3, 3] - (h, h, 0), c.m[:3, 3] + (h, h, 1)
            if part.free(p + (0, 0, 0.12), q):
                k.store.instances.append((f.zone, "Plate0", c.m.copy(), None))
                part.add(p, q)
