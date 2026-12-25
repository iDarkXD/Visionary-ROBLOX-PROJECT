"""The main building: four floors, a basement behind an armored hatch, and the roof with its defenses.

Its middle is the origin and its front looks to -y. Levels: 0 is the basement, 1 to 4 the floors and 5 the roof.
"""

import math

import numpy as np

import furniture
import grounds
import kit
import lib
import parts
from hangars import loot

A, B = 110, 65  # Half of its size.
FLOOR = 17
CLEAR = 15.2  # From a floor to its ceiling.
LOW = -21
WELL = 97  # Middle of the stairs of the basement: under a closed room at the east end, far from the lobby.
HATCH = (WELL - 8, 14, WELL + 8, 36)  # The hole in the floor of that room.
CORE = 86  # The stairs are from here to the end, as wide as the corridor.
LIFT = (69, -23, 83, -8)  # The shaft of the freight lift, that stands against the corridor,
LIFT_X, LIFT_W, LIFT_H = 76, 8, 10  # and the middle and size of its doors.
GATE_X, GATE_W, GATE_H = 95.3, 16, 11.5  # The roller shutter of the loading bay,
STAFF_X = 81.6  # and the door at its side.
DOCK = 4.3  # From the ground where a truck stops to the floor of the bay, as high as its bed.
RAMP = (84.4, -119, 106.2, -66.5)  # The way down to it, from the road.
ESCAPE = (-120.4, -41.9, -111.5, 0.5)  # The stairs of the other end of the basement, outside of the building.


def level(n):
    return LOW if n == 0 else 1 + FLOOR * (n - 1)


# (level, name, x0, y0, x1, y1, walls, floor, ceiling, lamps along x and y, windows)
ROOMS = [
    (1, "Lobby", -40, -65, 40, -8, "plaster_cream", "terrazzo", "ceiling", (4, 3), True),
    (1, "Shooting range", -110, 8, 14, 65, "bunker", "smooth", "ceiling_dark", (0, 0), False),
    (1, "Locker room", 14, 8, 70, 65, "tile", "epoxy", "ceiling", (3, 3), False),
    (1, "Security checkpoint", 70, 8, 84, 65, "two_tone", "epoxy_dark", "ceiling_dark", (1, 4), False),
    (1, "Hatch chamber", 84, 8, 110, 65, "blast", "smooth", "bunker_dark", (2, 3), False),
    (1, "Vestibule west", -110, -65, -40, -8, "two_tone", "epoxy", "ceiling", (4, 3), True),
    (1, "Vestibule east", 40, -65, 70, -8, "two_tone", "epoxy", "ceiling", (2, 3), True),
    (1, "Loading bay", 70, -65, 110, -8, "bunker", "smooth", "ceiling_dark", (3, 3), False),
    (1, "Corridor 1", -86, -8, 86, 8, "two_tone", "epoxy_dark", "ceiling", (9, 1), False),
    (2, "Main armory", -110, 8, 0, 65, "blast", "tech_floor", "ceiling_dark", (6, 3), False),
    (2, "Main infirmary", 0, 8, 110, 65, "tile_mint", "epoxy_white", "ceiling", (6, 3), True),
    (2, "Weapons workshop", -110, -65, 0, -8, "bunker", "floor_dark", "ceiling_dark", (6, 3), True),
    (2, "Supply warehouse", 0, -65, 110, -8, "bunker", "smooth", "ceiling_dark", (6, 3), True),
    (2, "Corridor 2", -86, -8, 86, 8, "two_tone", "epoxy", "ceiling", (9, 1), False),
    (3, "Command room", -110, 8, 14, 65, "panel_dark", "carpet_grey", "ceiling_dark", (7, 3), False),
    (3, "Strategic map", 14, 8, 110, 65, "plaster_blue", "carpet", "ceiling", (5, 3), True),
    (3, "General", -110, -65, -58, -8, "plaster_cream", "carpet_red", "ceiling", (3, 3), True),
    (3, "Colonel", -58, -65, -14, -8, "plaster_cream", "carpet_red", "ceiling", (2, 3), True),
    (3, "Commanders", -14, -65, 46, -8, "plaster_blue", "carpet", "ceiling", (3, 3), True),
    (3, "Sergeants", 46, -65, 110, -8, "two_tone", "carpet_grey", "ceiling", (4, 3), True),
    (3, "Corridor 3", -86, -8, 86, 8, "plaster_cream", "terrazzo_dark", "ceiling", (9, 1), False),
    (4, "Phalanx control", -110, 8, -36, 65, "panel", "tech_floor", "ceiling_dark", (4, 3), False),
    (4, "Patriot control", -36, 8, 36, 65, "panel", "tech_floor", "ceiling_dark", (4, 3), False),
    (4, "Rheinmetall control", 36, 8, 110, 65, "panel", "tech_floor", "ceiling_dark", (4, 3), False),
    (4, "Gate control", -110, -65, 0, -8, "panel", "tech_floor", "ceiling_dark", (6, 3), True),
    (4, "Radar and servers", 0, -65, 110, -8, "panel_dark", "tech_floor", "ceiling_dark", (6, 3), False),
    (4, "Corridor 4", -86, -8, 86, 8, "panel", "epoxy_dark", "ceiling_dark", (9, 1), False),
    (0, "Corridor B1", -110, -8, 110, 8, "blast", "epoxy_dark", "bunker_dark", (11, 1), False),
    (0, "Vehicle parts", -110, 8, -50, 65, "bunker", "smooth", "bunker_dark", (3, 3), False),
    (0, "Weapon parts", -50, 8, 0, 65, "bunker", "tech_floor", "bunker_dark", (3, 3), False),
    (0, "Ammunition", 0, 8, 50, 65, "blast", "smooth", "bunker_dark", (3, 3), False),
    (0, "Military gear", 50, 8, 89, 65, "bunker", "epoxy", "bunker_dark", (2, 3), False),
    (0, "Medicines", -110, -65, -60, -8, "tile", "epoxy_white", "ceiling", (3, 3), False),
    (0, "Operating room 1", -60, -65, -34, -8, "tile_mint", "epoxy_white", "ceiling", (1, 3), False),
    (0, "Operating room 2", -34, -65, -8, -8, "tile_mint", "epoxy_white", "ceiling", (1, 3), False),
    (0, "Body armor", -8, -65, 8, -8, "bunker", "epoxy", "bunker_dark", (1, 3), False),
    (0, "Weapon accessories", 8, -65, 60, -8, "panel", "tech_floor", "bunker_dark", (3, 3), False),
    (0, "Main storage", 60, -65, 110, -8, "bunker", "smooth", "bunker_dark", (3, 3), False),
]

# Doors: level, axis of the wall, its line, middle, width, height, leaf (None: just a hole), two leaves, how open, sign
DOORS = [
    (1, "x", -65, 0, 16, 11, None, False, 0, None),
    (1, "x", -8, 0, 44, 12.5, None, False, 0, None),
    (1, "x", -8, -75, 10, 9, "Door", True, 80, "VESTIBULE A"),
    (1, "x", -8, 55, 10, 9, "Door", True, 80, "VESTIBULE B"),
    (1, "y", 70, -42, 10, 9.6, "DoorGrey", True, 80, "LOADING BAY"),
    (1, "x", -65, GATE_X, GATE_W, GATE_H, None, False, 0, None),
    (1, "x", -65, STAFF_X, 5.6, 8.6, None, False, 0, None),
    (1, "y", 14, 41.4, 5.6, 9, "DoorGrey", False, 78, "LOCKER ROOM"),
    (1, "y", -40, -50, 10, 9, None, False, 0, None),
    (1, "y", 40, -50, 10, 9, None, False, 0, None),
    (1, "x", 8, -4, 10, 9, "DoorGrey", True, 80, "SHOOTING RANGE"),
    (1, "x", 8, 40, 10, 9, "Door", True, 80, "LOCKER ROOM"),
    (1, "x", 8, 77, 10, 9, "DoorGrey", True, 80, "RESTRICTED AREA"),
    (1, "y", 84, 48, 10, 9.6, None, False, 0, "BUNKER ACCESS"),
    (2, "x", 8, -55, 10, 9.6, "DoorGrey", True, 75, "MAIN ARMORY"),
    (2, "x", 8, -76, 5.6, 9, "DoorGrey", False, 75, "MAIN ARMORY"),
    (2, "x", 8, 55, 10, 9.6, "DoorWhite", True, 75, "INFIRMARY"),
    (2, "x", 8, 10, 10, 9.6, "DoorWhite", True, 75, "INFIRMARY"),
    (2, "x", -8, -55, 10, 9.6, "Door", True, 75, "WEAPONS WORKSHOP"),
    (2, "x", -8, -12, 5.6, 9, "Door", False, 75, "WEAPONS WORKSHOP"),
    (2, "x", -8, 55, 10, 9.6, "Door", True, 75, "SUPPLIES"),
    (2, "x", -8, 18, 10, 9.6, "Door", True, 75, "SUPPLIES"),
    (3, "x", 8, -48, 10, 9.6, "DoorGrey", True, 75, "COMMAND ROOM"),
    (3, "x", 8, -9, 10, 9.6, "DoorGrey", True, 75, "COMMAND ROOM"),
    (3, "x", 8, 62, 10, 9.6, "DoorWood", True, 75, "STRATEGIC MAP"),
    (3, "x", 8, 19.4, 5.6, 9, "DoorWood", False, 75, "STRATEGIC MAP"),
    (3, "x", -8, -72, 5.6, 9, "DoorWood", False, 75, "GENERAL"),
    (3, "x", -8, -36, 5.6, 9, "DoorWood", False, 75, "COLONEL"),
    (3, "x", -8, 16, 5.6, 9, "DoorWood", False, 75, "COMMANDERS"),
    (3, "x", -8, 33, 5.6, 9, "DoorWood", False, 75, "BRIEFING ROOM"),
    (3, "x", -8, 51.5, 5.6, 9, "DoorWood", False, 75, "SERGEANTS"),
    (3, "x", -8, 64.6, 5.6, 9, "DoorWood", False, 75, "SERGEANTS"),
    (4, "x", 8, -61, 10, 9.6, "DoorGrey", True, 75, "PHALANX CIWS"),
    (4, "x", 8, -42, 5.6, 9, "DoorGrey", False, 75, "PHALANX CIWS"),
    (4, "x", 8, 0, 10, 9.6, "DoorGrey", True, 75, "PATRIOT"),
    (4, "x", 8, 22.5, 5.6, 9, "DoorGrey", False, 75, "PATRIOT"),
    (4, "x", 8, 61, 10, 9.6, "DoorGrey", True, 75, "RHEINMETALL"),
    (4, "x", 8, 42, 5.6, 9, "DoorGrey", False, 75, "RHEINMETALL"),
    (4, "x", -8, -55, 10, 9.6, "DoorGrey", True, 75, "GATE CONTROL"),
    (4, "x", -8, -10, 5.6, 9, "DoorGrey", False, 75, "GATE CONTROL"),
    (4, "x", -8, 55, 10, 9.6, "DoorGrey", True, 75, "RADAR AND SERVERS"),
    (4, "x", -8, 14, 5.6, 9, "DoorGrey", False, 75, "RADAR"),
    (0, "y", -A, -4, 5.6, 8.4, None, False, 0, None),
    (0, "x", 8, WELL, 14, 13, None, False, 0, None),
    (0, "x", -8, 0, 10, 9.6, "DoorGrey", True, 80, "BODY ARMOR"),
    (0, "x", 8, -80, 12, 11, "DoorGrey", True, 80, "VEHICLE PARTS"),
    (0, "x", 8, -25, 10, 9.6, "DoorGrey", True, 80, "WEAPON PARTS"),
    (0, "x", 8, 25, 10, 9.6, "DoorGrey", True, 80, "AMMUNITION"),
    (0, "x", 8, 72, 10, 9.6, "DoorGrey", True, 80, "MILITARY GEAR"),
    (0, "x", -8, -85, 10, 9.6, "DoorWhite", True, 80, "MEDICINES"),
    (0, "x", -8, -47, 10, 9.6, "DoorWhite", True, 80, "SURGERY 1"),
    (0, "x", -8, -21, 10, 9.6, "DoorWhite", True, 80, "SURGERY 2"),
    (0, "x", -8, 34, 10, 9.6, "DoorGrey", True, 80, "ACCESSORIES"),
    (0, "x", -8, 85, 10, 9.6, "DoorGrey", True, 80, "MAIN STORAGE"),
]
DOORS += [(_n, "x", -8, LIFT_X, LIFT_W, LIFT_H, None, False, 0, "FREIGHT LIFT") for _n in (1, 2, 3, 4)]
for _n in (1, 2, 3, 4):  # From the corridors to the stairs, and the way out under them.
    DOORS += [(_n, "y", -CORE, 0, 14.6, 12, None, False, 0, None), (_n, "y", CORE, 0, 14.6, 12, None, False, 0, None)]
DOORS += [(1, "y", -A, 4, 5.6, 7.4, "DoorGrey", False, 0, None), (1, "y", A, -4, 5.6, 7.4, "DoorGrey", False, 0, None)]

BAYS_X, BAYS_Y = 15, 9
PANE = (8.4, 7.6, 4.2)  # Width, height and sill of a window.


def windows():
    """The bays of each side at each floor: level, axis, line, middle, whether it is glass."""
    out = []
    for n in (1, 2, 3, 4):
        for sgn in (-1, 1):
            for i in range(BAYS_X):
                x = -A + (i + 0.5) * 2 * A / BAYS_X
                if sgn < 0 and (n == 1 and (abs(x) < 16 or x > STAFF_X) or n == 2 and abs(x) < 3):
                    continue
                for r in ROOMS:
                    if r[0] == n and r[2] + 5 < x < r[4] - 5 and (r[3] == -B if sgn < 0 else r[5] == B):
                        out.append((n, "x", sgn * B, x, r[10]))
                        break
                else:
                    out.append((n, "x", sgn * B, x, False))
            for i in range(BAYS_Y):
                y = -B + (i + 0.5) * 2 * B / BAYS_Y
                if abs(y) < 13 or (n == 1 and sgn < 0 and ESCAPE[1] - 4 < y < -20):  # Nor behind the hood of the emergency stairs.
                    continue
                for r in ROOMS:
                    if r[0] == n and r[3] < y < r[5] and (r[2] == -A if sgn < 0 else r[4] == A):
                        out.append((n, "y", sgn * A, y, r[10]))
                        break
    return out


# Bays closed with steel, for the rooms whose lockers or racks stand against that wall: level, line, from y to y.
CLOSED = [(4, -A, -50, -22), (3, A, 26, 46), (1, -A, -B, 0), (1, A, -B, 0), (2, -A, -B, 0), (2, A, -B, 0)]
WINDOWS = [(n, axis, line, c, glass and not (axis == "y" and any(n == q[0] and line == q[1] and q[2] < c < q[3] for q in CLOSED))) for n, axis, line, c, glass in windows()]


def holes(n, axis, line, start, turned):
    """What is open in a wall, as `wall` wants it. start: where it begins; turned: it runs backwards."""
    out = []
    for d in DOORS:
        if d[0] == n and d[1] == axis and abs(d[2] - line) < 0.1:
            c = (start - d[3]) if turned else (d[3] - start)
            out.append((c - d[4] / 2, c + d[4] / 2, 0, d[5]))
    for w in WINDOWS:
        if w[0] == n and w[1] == axis and abs(w[2] - line) < 0.1 and w[4]:
            c = (start - w[3]) if turned else (w[3] - start)
            out.append((c - PANE[0] / 2, c + PANE[0] / 2, PANE[2], PANE[2] + PANE[1]))
    if axis == "y" and abs(abs(line) - A) < 0.1 and n:  # A narrow one for the stairs.
        c = start if turned else -start
        out.append((c - 1.6, c + 1.6, 10, 14.4))
    return out


def room(k, n, x0, y0, x1, y1, wall, floor, ceiling, lamps, floor_holes=(), ceiling_holes=(), clear=CLEAR, base="steel_dark"):
    r = k.to(0, 0, level(n))
    g = r.ghost()
    parts.plate(g, floor, x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5, 0, 0.06, floor_holes)
    parts.plate(g, ceiling, x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5, clear, clear + 0.2, ceiling_holes)
    for axis, line, a, b in (("x", y0, (x0, y0), (x1, y0)), ("y", x1, (x1, y0), (x1, y1)), ("x", y1, (x1, y1), (x0, y1)), ("y", x0, (x0, y1), (x0, y0))):
        turned = a[0] > b[0] or a[1] > b[1]
        start = a[0] if axis == "x" else a[1]
        length = abs(b[0] - a[0]) + abs(b[1] - a[1])
        h = holes(n, axis, line, start, turned)
        h = [q for q in h if q[1] > 0 and q[0] < length]
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        f = r.to(a[0], a[1], 0, yaw)
        f.wall(wall, (0, 0.25), (length, 0.25), 0, clear + 0.2, 0.5, h)
        f.wall(base, (0.5, 0.55), (length - 0.5, 0.55), 0, 0.7, 0.14, [(s - 0.5, e - 0.5, z, t) for s, e, z, t in h if z == 0], solid=False)
    nx, ny = lamps
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny
            if n and LIFT[0] - 3.2 < x < LIFT[2] + 3.2 and LIFT[1] - 1.7 < y < LIFT[3]:  # Beside the shaft, not in it.
                x = LIFT[0] - 3.6 if x < LIFT_X else LIFT[2] + 3.6
                if not x0 + 3 < x < x1 - 3:
                    continue
            r.put("PanelLamp", x, y, clear)


def small_props(store):
    if "HqWindow" in store.props:
        return
    w, h, _ = PANE
    p = kit.prop(store, "HqWindow")  # In a hole; outside is -y and y = 0 is the outer line of the building.
    parts.window(p.to(0, -0.7, 0), w, h, 2, 2, "steel_dark", "glass", 0.3, 0.5, 0.2)
    g = p.ghost()
    g.box("coping", -w / 2 - 0.5, -2.0, -0.6, w / 2 + 0.5, -0.4, 0)
    g.prism("coping", [(-2.1, h), (-0.5, h), (-0.5, h + 0.9), (-2.1, h + 0.5)], "x", -w / 2 - 0.5, w / 2 + 0.5)
    g.box("shell", -w / 2, -1.6, -0.02, w / 2, 0.5, 0.05)
    for s in (-1, 1):  # The sides of the hole.
        g.box("smooth", s * w / 2, -1.5, 0, s * (w / 2 - 0.08), 0.5, h)
    g.box("smooth", -w / 2, -1.5, h - 0.08, w / 2, 0.5, h)
    g.box("shell", -w / 2 + 0.3, -0.2, h - 0.5, w / 2 - 0.3, 0.15, h - 0.1)
    for i in range(9):  # The blind, half way down.
        z = h - 0.8 - i * 0.42
        g.hexa("shell", [(-w / 2 + 0.3, -0.16, z), (w / 2 - 0.3, -0.16, z), (w / 2 - 0.3, 0.12, z + 0.2), (-w / 2 + 0.3, 0.12, z + 0.2)], [(-w / 2 + 0.3, -0.16, z + 0.05), (w / 2 - 0.3, -0.16, z + 0.05), (w / 2 - 0.3, 0.12, z + 0.25), (-w / 2 + 0.3, 0.12, z + 0.25)])
    for x in (-w / 4 - 0.4, w / 4 + 0.4):  # The strings of the blind.
        g.box("shell", x - 0.03, -0.04, h - 0.8 - 8 * 0.42, x + 0.03, 0.02, h - 0.3)
    p = kit.prop(store, "HqShutter").ghost()  # A bay without glass: steel louvers over the wall, that is at y = -1.5.
    p.box("coping", -w / 2 - 0.5, -2.2, -0.6, w / 2 + 0.5, -1.4, 0)
    p.prism("coping", [(-2.3, h), (-1.4, h), (-1.4, h + 0.9), (-2.3, h + 0.5)], "x", -w / 2 - 0.5, w / 2 + 0.5)
    p.box("steel_dark", -w / 2, -1.7, 0, w / 2, -1.45, h)
    for i in range(10):
        z = 0.25 + i * (h - 0.4) / 10
        p.hexa("steel_grey", [(-w / 2 + 0.2, -2.0, z), (w / 2 - 0.2, -2.0, z), (w / 2 - 0.2, -1.7, z + 0.35), (-w / 2 + 0.2, -1.7, z + 0.35)], [(-w / 2 + 0.2, -2.0, z + 0.1), (w / 2 - 0.2, -2.0, z + 0.1), (w / 2 - 0.2, -1.7, z + 0.5), (-w / 2 + 0.2, -1.7, z + 0.5)])

    p = kit.prop(store, "HatchLeaf")  # Half of the hatch, from its hinge at x = 0 to the middle: 8 x 22.
    g = p.ghost()
    x1, y1 = 7.95, 10.9
    g.box("armor", 0.1, -y1, -0.9, x1, y1, 0.0, 0.12)
    for y in (-8, -4, 0, 4, 8):
        g.box("steel", 0.8, y - 0.35, 0, x1 - 1.6, y + 0.35, 0.22)
    parts.hatch(g, "paint_yellow", x1 - 1.5, -y1 + 0.3, x1 - 0.1, y1 - 0.3, 0.0, 1.6, 0.55, 0.12)
    for y in (-9.5, -3, 3, 9.5):
        g.rod("steel_light", (0.05, y - 0.8, -0.2), (0.05, y + 0.8, -0.2), 0.42, sides=10)
    for y in (-6, 6):
        g.rod("steel_dark", (x1 - 2.6, y, 0.02), (x1 - 2.6, y, 0.3), 0.55, sides=12)
    for x in (0.9, x1 - 1.9):
        for i in range(8):
            g.rod("steel_light", (x, -9.8 + i * 2.8, 0), (x, -9.8 + i * 2.8, 0.12), 0.18, sides=6)
    p.collide(0.1, -y1, -0.9, x1, y1, 0.1)

    p = kit.prop(store, "VaultLeaf")  # The sliding door of the room of the hatch: 11 x 10.2, in the middle of its base.
    g = p.ghost()
    g.box("armor", -5.5, -0.35, 0.25, 5.5, 0.35, 10.2, 0.1)
    for x in (-5.1, -1.9, 1.9, 5.1):
        for t in (-1, 1):
            g.box("steel", x - 0.3, t * 0.35, 0.5, x + 0.3, t * 0.5, 10)
    for z in (0.7, 5.1, 9.6):
        for t in (-1, 1):
            g.box("steel_dark", -5.3, t * 0.35, z - 0.25, 5.3, t * 0.46, z + 0.25)
    for t in (-1, 1):
        g.rod("steel_grey", (0, t * 0.35, 5.1), (0, t * 0.7, 5.1), 1.5, sides=20)
        g.rod("steel_yellow", (0, t * 0.7, 5.1), (0, t * 0.76, 5.1), 1.0, sides=20)
        for x in (-3.5, 3.5):
            g.box("steel_yellow", x - 1.1, t * 0.35, 1.3, x + 1.1, t * 0.42, 1.8)
    for x in (-4, 4):
        g.rod("steel_light", (x, -0.2, 0.3), (x, 0.2, 0.3), 0.28, sides=12)
        g.box("steel_dark", x - 0.25, -0.2, 10.2, x + 0.25, 0.2, 10.75)
    p.collide(-5.5, -0.4, 0.05, 5.5, 0.4, 10.2)

    p = kit.prop(store, "CeilingDuct").ghost()  # 20 long, under a ceiling at z = 0.
    p.box("duct", -10, -1.1, -2.4, 10, 1.1, -0.6)
    for x in (-9.9, -3.3, 3.3, 9.9):
        p.box("steel_light", x - 0.1, -1.25, -2.55, x + 0.1, 1.25, -0.45)
        p.rod("steel_dark", (x * 0.8, 0, -0.6), (x * 0.8, 0, 0), 0.08, sides=5)
    for x in (-6.6, 6.6):
        p.box("vent", x - 1, -0.8, -2.46, x + 1, 0.8, -2.38)
    p = kit.prop(store, "CablePipes").ghost()  # 20 long, against a wall at y = 0.
    for i, (m, r) in enumerate((("steel_red", 0.28), ("steel_light", 0.2), ("steel_light", 0.2), ("copper", 0.14))):
        p.rod(m, (-10, -0.5 , -i * 0.75), (10, -0.5, -i * 0.75), r, sides=8, caps=False)
    for x in (-8, 0, 8):
        p.box("steel_dark", x - 0.12, -0.85, -2.6, x + 0.12, 0, 0.4)


def structure(k):
    small_props(k.store)
    g = k.ghost()
    top = level(5)
    stairs = [(-A + 0.5, -7.5, -CORE - 6, 7.5), (CORE + 6, -7.5, A - 0.5, 7.5)]
    # Slabs
    parts.plate(k, "bunker_dark", -A - 1.5, -B - 1.5, A + 1.5, B + 1.5, LOW - 1.2, LOW)
    parts.plate(k, "smooth", -A - 1.4, -B - 1.4, A + 1.4, B + 1.4, LOW + CLEAR + 0.2, 1, [HATCH])
    shaft = (LIFT[0] + 1, LIFT[1] + 1, LIFT[2] - 1, LIFT[3])
    for n in (2, 3, 4):
        parts.plate(k, "smooth", -A, -B, A, B, level(n) - FLOOR + CLEAR + 0.2, level(n), stairs + [shaft])
    parts.plate(k, "smooth", -A, -B, A, B, level(4) + CLEAR + 0.2, top, stairs[1:])
    parts.plate(g, "gravel", -A + 0.5, -B + 0.5, A - 0.5, B - 0.5, top, top + 0.1, [(CORE - 1.6, -9.6, A - 0.5, 9.6), (-CORE - 24, -9, -CORE, 9)])
    # Rooms
    for r in ROOMS:
        n, name, x0, y0, x1, y1, wall, floor, ceiling, lamps, _ = r
        q = k.of("HQ " + ("subsuelo" if n == 0 else f"piso {n}"))
        well = [shaft] if n and x0 < LIFT_X < x1 and y1 == -8 else []
        room(q, n, x0, y0, x1, y1, wall, floor, ceiling, lamps, [HATCH] if name == "Hatch chamber" else well if n > 1 else (), well, base="steel_dark" if n in (0, 1, 2) else "wood_dark" if n == 3 else "steel_dark")
    for d in DOORS:
        n, axis, line, c, w, h, leaf, both, swing, title = d
        q = k.of("HQ " + ("subsuelo" if n == 0 else f"piso {n}"))
        outer = abs(line) == (B if axis == "x" else A)
        x, y = (c, line) if axis == "x" else (line, c)
        # The corridor is always on the side that the sign looks to.
        yaw = (0 if line > 0 else 180) if axis == "x" else (90 if line < 0 else -90)
        f = q.to(x, y, level(n), yaw)
        if outer and line != -B:
            f = f.to(0, 0.5, 0, 0)
        thick = 2.0 if outer else 1.0
        if leaf:
            parts.doorway(f.to(0, 0.0 if not outer else -1.0, 0), w, h, thick, leaf, swing, "steel" if n != 3 else "wood_dark", both)
        elif not (outer and line == -B):
            parts.frame(f, w, h, thick, "steel" if n != 3 else "wood_dark", 0.4)
        if title:
            parts.sign(f, title, 0, -0.56, h + 1.3, max(7, len(title) * 0.72), 1.5, 0, "steel_navy" if n != 0 else "steel_yellow", "paint_white" if n != 0 else "paint_black", 0.95)
    cores(k)
    facade(k)
    basement_shell(k)
    hatch(k)
    lift(k)
    dock(k)
    escape(k)


def cores(k):
    """The stairs of both ends."""
    for i in range(2):
        for n in (1, 2, 3, 4):
            q = k.of(f"HQ piso {n}")
            c = q.to(0, 0, level(n), 180 * i)
            last = n == 4 and i == 0
            h = 0 if last else 1
            tall = CLEAR if last else FLOOR
            # Its walls: the three that are not of the corridor.
            a = A - 0.25
            door = [(8 - 4 - 2.8, 8 - 4 + 2.8, 0, 7.4)] if n == 1 else []
            c.wall("two_tone", (-a, 8), (-a, -8), 0, tall, 0.5, door + [(6.4, 9.6, 10, 14.4)])
            for y in (-7.75, 7.75):
                c.wall("two_tone", (-A, y), (-CORE - 0.0, y), 0, tall, 0.5)
            w = c.to(-CORE - 0.25, 0)
            w.wall("two_tone", (0, -8), (0, 8), 0, tall, 0.5, [(0.7, 15.3, 0, 12)])
            g = c.ghost()
            g.box("epoxy_dark", -CORE - 6 if n > 1 else -A + 0.5, -7.5, 0, -CORE, 7.5, 0.06)
            c.put("BunkerLamp", -CORE - 3, 7.5, 9.5, 0)
            parts.window(c.to(-A - 0.6, 0, 10, -90), 3.2, 4.4, 1, 2, "steel_dark", "glass", 0.3, 0.5)
            if h:
                parts.stairs(c.to(-CORE - 6, -4, 0, 90), 6.8, FLOOR / 2, 12, "smooth", rails=(True, False))
                c.box("smooth", -A + 0.5, -7.5, FLOOR / 2 - 0.9, -CORE - 18, 7.5, FLOOR / 2)
                parts.stairs(c.to(-CORE - 18, 4, FLOOR / 2, -90), 6.8, FLOOR / 2, 12, "smooth", rails=(True, False))
                c.put("BunkerLamp", -CORE - 10, 7.5, FLOOR - 1.6, 0)
            else:
                parts.rail(c, [(-CORE - 6, -7.5), (-CORE - 6, 0.6)], 0, 3.6, bars=3)
                parts.plate(g, "ceiling", -A + 0.5, -7.5, -CORE - 0.5, 7.5, CLEAR, CLEAR + 0.2)
            c.text("paint_white", str(n), -CORE - 3, -7.5, 4.5, 4, 180, font="STENCIL")


def facade(k):
    f = k.of("HQ fachada")
    g = f.ghost()
    top = level(5)
    t = 1.5
    sides = {"s": ((-A - t, -B), (A + t, -B), "x", -B, -A - t), "e": ((A, -B), (A, B), "y", A, -B), "n": ((A + t, B), (-A - t, B), "x", B, A + t), "w": ((-A, B), (-A, -B), "y", -A, B)}
    for key, (a, b, axis, line, start) in sides.items():
        turned = key in "nw"
        length = abs(b[0] - a[0]) + abs(b[1] - a[1])
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        w = f.to(a[0], a[1], 0, yaw)
        wg = w.ghost()
        for n in (1, 2, 3, 4):
            z = level(n)
            h = [(s, e, z + p, z + q) for s, e, p, q in holes(n, axis, line, start, turned)]
            if n == 1:
                door = [q for q in h if q[2] < z + 1]
                w.wall("wall_dark", (0, -t / 2), (length, -t / 2), 0, 5, t, door)
                w.wall("wall", (0, -t / 2), (length, -t / 2), 5, z + FLOOR, t, h)
                wg.wall("coping", (0, -t - 0.12), (length, -t - 0.12), 4.6, 5.1, 0.3, door, solid=False)
            else:
                w.wall("wall", (0, -t / 2), (length, -t / 2), z, z + FLOOR, t, h)
            if n > 1:
                wg.box("band", 0, -t - 0.14, z - 2.2, length, -t, z + 1.0)
                wg.box("steel", 0, -t - 0.5, z + 1.5, length, -t, z + 1.9)
        bays = BAYS_X if axis == "x" else BAYS_Y
        inner = 2 * (A if axis == "x" else B)
        off = t if axis == "x" else 0
        for i in range(bays + 1):
            if i % 3 == 0 or i == bays:
                x = off + inner * i / bays
                x = min(max(x, 1.6), length - 1.6)
                if key == "s" and abs(x - length / 2) < 20:
                    continue
                w.box("smooth", x - 1.5, -t - 1.4, 0, x + 1.5, -t, top + 2, solid=False)
                w.collide(x - 1.5, -t - 1.4, 0, x + 1.5, -t, 20)
                wg.box("coping", x - 1.8, -t - 1.7, top + 2, x + 1.8, -t + 0.2, top + 2.8)
        # Parapet
        w.box("wall", 0, -t, top, length, -0.3, top + 4)
        wg.box("coping", 0, -t - 0.4, top + 4, length, 0, top + 4.6)
        wg.box("band", 0, -t - 0.14, top - 2.2, length, -t, top + 1.0)
    for n, axis, line, c, clear in WINDOWS:
        x, y = (c, line) if axis == "x" else (line, c)
        yaw = (0 if line < 0 else 180) if axis == "x" else (90 if line > 0 else -90)
        f.put("HqWindow" if clear else "HqShutter", x, y, level(n) + PANE[2], yaw)
    # Pipes, as the yellow ones of the third reference, and air units.
    for x, y, m in ((-A - t - 0.7, -26, "steel_yellow"), (-A - t - 0.7, -28, "steel_yellow"), (A + t + 0.7, 27, "steel_yellow"), (A + t + 0.7, 29, "rust"), (A + t + 0.7, -30, "rust")):
        g.rod(m, (x, y, 0), (x, y, top + 5.4), 0.42, sides=8)
        s = 1 if x < 0 else -1
        g.pipe(m, [(x, y, top + 5.4), (x + s * 4, y, top + 5.4), (x + s * 4, y, top)], 0.42, 8)
        for z in range(6, int(top), 9):
            g.box("steel_dark", x - 0.6, y - 0.6, z, x + 0.6 + s * 0.4, y + 0.6, z + 0.4)
    entrance(f)
    roof(k.of("HQ azotea"))


def entrance(k):
    """Steps, columns, canopy, glass doors and the name of the building."""
    g = k.ghost()
    y = -B - 1.5
    k.box("walk", -28, y - 24, 0, 28, y, 0.5)
    k.box("walk", -26, y - 22, 0.5, 26, y, 1.0)
    for x in (-21, -11, 11, 21):
        k.box("smooth", x - 1.4, y - 17, 1, x + 1.4, y - 14.2, 14, 0.2)
        g.box("wall_dark", x - 1.7, y - 17.3, 1, x + 1.7, y - 13.9, 3.6, 0.2)
        g.box("coping", x - 1.8, y - 17.4, 13.4, x + 1.8, y - 13.8, 14.4)
    k.box("wall", -25, y - 19, 14.4, 25, y, 17.6)
    g.box("band", -25.15, y - 19.15, 15, 25.15, y, 17)
    g.box("coping", -25.5, y - 19.5, 17.6, 25.5, y, 18.3)
    g.box("ceiling", -24, y - 18, 14.3, 24, y, 14.42)
    for x in (-16, 0, 16):
        for d in (5, 13):
            k.put("PanelLamp", x, y - d, 14.3)
    g.text("paint_white", "HEADQUARTERS", 0, y - 19.15, 15.3, 2.1, font="STENCIL")
    # Emblem over the canopy.
    g.rod("steel_dark", (0, y - 0.6, 27.5), (0, y, 27.5), 6.6, sides=28)
    g.mesh("pic_emblem", [(6.2 * math.cos(a), y - 0.65, 27.5 + 6.2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], [tuple(range(28))], [[(0.5 + 0.48 * math.cos(a), 0.5 + 0.48 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]])
    # The hole of the doors is 16 x 11: two fixed panes and two leaves.
    d = k.to(0, -B - 0.7, 1)
    parts.frame(d, 16, 11, 2.2, "steel_dark", 0.4)
    for s in (-1, 1):
        parts.window(d.to(s * 6.3, 0, 0), 3.0, 10.6, 1, 3, "steel_dark", "glass_armor", 0.25, 0.4)
        parts.window(d.to(s * 2.4, 0, 8.7), 4.8, 1.9, 1, 1, "steel_dark", "glass_armor", 0.25, 0.4)
    for s, yaw in ((-1, 100), (1, 80)):
        k.put("GlassDoor", s * 4.7, -B - 0.7, 1, yaw, tag="door")
        k.mark("Door", s * 4.7, -B - 0.7, 1, 0 if s < 0 else 180, width=4.6, height=8.6)
    for s in (-1, 1):
        k.put("Sandbags", s * 38.4, y - 20, 0, 0)
        k.put("Sandbags", s * 44, y - 15, 0, 90)
        k.put("BunkerLamp", s * 10, y, 10, 0)
        k.box("coping", s * 26, y - 23, 0, s * 32, y - 4, 2.2, 0.2)  # Planters
        g.box("earth", s * 26.6, y - 22.4, 2.2, s * 31.4, y - 4.6, 2.3)
        for i in range(5):
            k.put("Shrub", s * 29, y - 6.6 - i * 3.5, 2.3, i * 50, 0.5)


def basement_shell(k):
    q = k.of("HQ subsuelo")
    g = q.ghost()
    # What holds the ground, seen by nobody but closing it all.
    for a, b, h in (((-A - 0.75, -B), (-A - 0.75, B), [(B - 6.8, B - 1.2, LOW, LOW + 8.4)]), ((A + 0.75, -B), (A + 0.75, B), ()), ((-A - 1.5, -B - 0.75), (A + 1.5, -B - 0.75), ()), ((-A - 1.5, B + 0.75), (A + 1.5, B + 0.75), ())):
        q.wall("bunker_dark", a, b, LOW, LOW + CLEAR + 0.4, 1.5, h)
    # The well of the stairs, from the room of the hatch. Seen from it: the hatch is at -y and the corridor at y = -8.
    q = q.to(WELL, 0, 0, 180)
    g = q.ghost()
    x0, y0, x1, y1 = -8, -36, 8, -14
    for s in (-1, 1):
        q.wall("blast", (s * 7.75, y0), (s * 7.75, -8), LOW, LOW + CLEAR + 0.2, 0.5)
        q.box("blast", s * 7.5, y0, LOW + CLEAR + 0.2, s * 8, y1, 0.2, solid=False)
    q.box("blast", -8, y0 - 0.5, LOW, 8, y0, 0.2)
    g.box("blast", -8, y1, LOW + CLEAR + 0.2, 8, y1 + 0.5, 0.2)
    g.box("bunker_dark", -7.5, y1, LOW + CLEAR, 7.5, -8, LOW + CLEAR + 0.2)
    g.box("epoxy_dark", -7.5, y0, LOW, 7.5, -8, LOW + 0.06)
    # Down to the north: seen from below, it goes up to the south.
    parts.stairs(q.to(0, -8, LOW, 180), 14.6, 22, 28, "smooth", rails=(False, False))
    for s in (-1, 1):  # Handrails on the walls, that end under the hatch.
        g.rod("steel", (s * 7.1, -8.5, LOW + 3.2), (s * 7.1, -8 - 28 * 0.72, LOW + 22 * 0.72 + 3), 0.16, sides=8)
        for t in (0.05, 0.38, 0.7):
            g.rod("steel", (s * 7.5, -8 - 28 * t, LOW + 22 * t + 3.0), (s * 7.1, -8 - 28 * t, LOW + 22 * t + 3.0), 0.1, sides=6)
    for s in (-1, 1):
        for y, z in ((-31, -4.6), (-22, -9), (-12, -9.5)):
            q.put("RedLamp" if y == -31 else "BunkerLamp", s * 7.5, y, z, -90 * s)
    for s in (-1, 1):
        g.box("steel_yellow", s * 7.45, -8.9, LOW, s * 6.9, -8.3, LOW + 13)


def hatch(k):
    """The armored hatch, on the floor of its own room, that is opened from the command room together with the door of that room."""
    q = k.of("HQ compuerta").to(WELL, 0, 0, 180)
    g = q.ghost()
    z = level(1)
    x0, y0, x1, y1 = -8, -36, 8, -14
    f = 0.9
    for a, b, c, d in ((x0 - f, y0 - f, x1 + f, y0), (x0 - f, y1, x1 + f, y1 + f), (x0 - f, y0, x0, y1), (x1, y0, x1 + f, y1)):
        g.box("steel_yellow", a, b, z, c, d, z + 0.14)
        g.box("steel", a, b, z - 1.0, c, d, z)
    parts.hatch(q, "paint_yellow", x0 - 3.2, y0 - 3.2, x1 + 3.2, y0 - 1.1, z + 0.05, 2.6, 0.9, 0.3)
    parts.hatch(q, "paint_yellow", x0 - 3.2, y1 + 1.1, x1 + 3.2, y1 + 3.2, z + 0.05, 2.6, 0.9, 0.3)
    m = (y0 + y1) / 2
    q.put("HatchLeaf", x0, m, z + 0.05, 0, tag="hatch")
    q.put("HatchLeaf", x1, m, z + 0.05, 180, tag="hatch")
    q.mark("Hatch", x0, m, z + 0.05, 0, leaf="HatchLeaf", side=-1, w=8, d=22)
    q.mark("Hatch", x1, m, z + 0.05, 180, leaf="HatchLeaf", side=1, w=8, d=22)
    for x in (x0 - 2.2, x1 + 2.2):
        for y in (y0 - 0.2, y1 + 0.2):
            q.drum("steel_yellow", x, y, z, 0.35, 3.4, 10)
            g.rod("steel_dark", (x, y, z + 3.4), (x, y, z + 3.6), 0.45, sides=10)
            g.ball("glow_red", x, y, z + 3.6, 0.36, 10, 4, low=0)
        g.rod("steel_yellow", (x, y0 - 0.2, z + 3.0), (x, y1 + 0.2, z + 3.0), 0.12, sides=8)
        g.rod("steel_yellow", (x, y0 - 0.2, z + 1.7), (x, y1 + 0.2, z + 1.7), 0.09, sides=8)
        q.collide(x - 0.2, y0, z, x + 0.2, y1, z + 3.1)
    q.light(0, m, z + 4.5, (1, 0.25, 0.15), 0.5, 18)
    g.text("paint_red", "B1  -  AUTHORIZED PERSONNEL ONLY", 0, y0 - 5.4, z + 0.05, 0.95, flat=True)
    # The door of the room slides to the north behind its wall, along a track.
    d = k.of("HQ compuerta").to(85.35, 48, z, 90)
    d.put("VaultLeaf", 0, 0, 0.06, 0, tag="vault door")
    d.mark("SlidingGate", 0, 0, 0.06, 0, gate="Hatch", closed=0, leaf="VaultLeaf", w=11, h=10.2)
    g = d.ghost()
    g.box("steel_light", -5.6, -0.12, 0.06, 16.4, 0.12, 0.14)
    d.box("steel", -5.8, -0.45, 10.75, 16.4, 0.45, 11.4)
    for x in (-5, 5.6, 16):
        g.box("steel", x - 0.3, 0.3, 10.9, x + 0.3, 1.0, 11.3)


def lift(k):
    """The freight lift, out of order: the blast left its cabin on the ground floor, with both doors open to the loading bay.
    Upstairs its doors are shut. It does not go down to the basement, that has only the hatch."""
    q = k.of("HQ montacargas")
    g = q.ghost()
    x0, y0, x1, y1 = LIFT
    top, c, h = level(5), LIFT_X, LIFT_H
    a, b = x0 + 1, x1 - 1
    for x in (x0, b):
        q.box("bunker", x, y0, level(1), x + 1, y1 - 0.5, top)
    south = [(c - a - LIFT_W / 2, c - a + LIFT_W / 2, level(n), level(n) + h) for n in (1, 2)]
    q.wall("bunker", (a, y0 + 0.5), (b, y0 + 0.5), level(1), top, 1.0, south)
    for n in (1, 2, 3, 4):
        for yaw, y, t in ((180, -8.5, 0), (0, y0 + 1, 1.0)):  # From inside of the shaft: +y is into it.
            if yaw == 0 and n > 2:
                continue
            f = q.to(c, y, level(n), yaw)
            fg = f.ghost()
            for s in (-1, 1):
                for i in (0, 1):  # Two leaves at each side: open, one hides behind the other.
                    u = LIFT_W / 4 * i + (LIFT_W / 2 * (1 - i / 2) if n == 1 else 0)
                    u = min(u, b - c - LIFT_W / 4 - 0.05)
                    lo, hi = sorted((s * u, s * (u + LIFT_W / 4 + 0.06)))
                    f.box("steel_grey", lo, 0.1 + i * 0.22, 0.08, hi, 0.26 + i * 0.22, h)
                    fg.box("steel_dark", lo + 0.2, 0.06 + i * 0.22, 3.2, hi - 0.2, 0.1 + i * 0.22, 3.5)
            fg.box("steel_dark", -5.9, 0.0, h, 5.9, 0.6, h + 0.7)  # What they hang from
            fg.box("plate", -LIFT_W / 2, -1.0 if t else -0.5, 0.0, LIFT_W / 2, 0.5, 0.08)
            # Outside: its button, the floor where it stopped and what everybody asks.
            w = f.to(0, -t if t else -1.0)
            if t:
                parts.frame(f.to(0, -0.5), LIFT_W, h, 1.0, "steel", 0.4)
                parts.sign(w, "FREIGHT LIFT", 0, -0.06, h + 1.3, 9, 1.5, 0, "steel_navy")
            wg = w.ghost()
            wg.box("alloy", 5.0, -0.12, 3.4, 5.9, 0, 5.6)
            wg.rod("steel_dark", (5.45, -0.2, 4.0), (5.45, -0.1, 4.0), 0.2, sides=10)
            wg.box("steel_dark", 5.1, -0.15, 4.5, 5.8, -0.1, 5.4)
            wg.text("glow_red", "1", 5.45, -0.17, 4.65, 0.6)
            parts.hatch(w, "paint_yellow", -LIFT_W / 2, -2.6, LIFT_W / 2, -0.7, 0.07, 2.0, 0.7)
            if n > 1:
                parts.sign(f, "OUT OF ORDER", 0, 0.06, 5.6, 5, 1.3, 0, "steel_yellow", "paint_black")
            q.mark("LiftDoor", c, y, level(n), yaw, width=LIFT_W, height=h, open=n == 1, floor=n, works=False)
    # The cabin, from door to door.
    z, s0, s1 = level(1) + 0.06, y0 + 1.75, -9.25
    q.box("plate", a + 0.4, s0, z - 0.06, b - 0.4, s1, z + 0.04)
    for x, s in ((a + 0.4, 1), (b - 0.4, -1)):
        q.box("alloy", x, s0, z, x + s * 0.2, s1, z + 11)
        for u, v in ((0.6, 1.3), (3.0, 3.7)):  # What trolleys hit
            g.box("wood_old", x + s * 0.2, s0 + 0.1, z + u, x + s * 0.32, s1 - 0.1, z + v)
    q.box("alloy", a + 0.4, s0, z + 11, b - 0.4, s1, z + 11.3)
    for y in (s0, s1 - 0.2):
        g.box("alloy", a + 0.6, y, z + h + 0.1, b - 0.6, y + 0.2, z + 11)
    q.put("PanelLamp", c, (s0 + s1) / 2, z + 11, 90)
    parts.sign(q.to(a + 0.6, (s0 + s1) / 2, z, 90), "MAX LOAD 5000 KG", 0, 0, 7.4, 7, 1.3, 0, "steel_navy")
    g.box("steel_yellow", a + 0.2, (s0 + s1) / 2 - 0.5, z + 11.3, b - 0.2, (s0 + s1) / 2 + 0.5, z + 12.2)
    for x in (a, b):  # Its rails, and the ropes up to the machine.
        s = 1 if x == a else -1
        g.box("steel_light", x, (s0 + s1) / 2 - 0.4, level(1), x + s * 0.3, (s0 + s1) / 2 + 0.4, top)
    for x in (-0.4, 0, 0.4):
        g.rod("steel_dark", (c + x, (s0 + s1) / 2, z + 12), (c + x, (s0 + s1) / 2, top + 1.2), 0.07, sides=5)
    q.mark("Lift", c, (s0 + s1) / 2, z, 0, floor=1, works=False)
    # The house of its machine, on the roof.
    r = k.of("HQ azotea").to(0, 0, top)
    r.box("wall", x0 - 0.5, y0 - 0.5, 0, x1 + 0.4, y1 - 0.6, 8)
    rg = r.ghost()
    rg.box("coping", x0 - 0.9, y0 - 0.9, 8, x1 + 0.8, y1 - 0.2, 8.6)
    rg.box("band", x0 - 0.62, y0 - 0.62, 5.6, x1 + 0.52, y1 - 0.48, 7)
    w = r.to(x0 - 0.5, (y0 + y1) / 2, 0, -90)
    w.ghost().box("vent", -5.6, -0.12, 1.6, -1.2, 0, 4.8)
    parts.frame(w.to(3, 0.2), 5.6, 7.4, 0.4, "steel", 0.4)
    w.put("DoorGrey", 0.6, -0.1, 0, 0, 0.86)
    parts.sign(w, "LIFT MACHINE", 3, -0.13, 6.3, 6, 1.1, 0, "steel_navy")


def dock(k):
    """The loading bay: its shutter, stuck half way, the door of the staff and, outside, the way down for the trucks."""
    q = k.of("HQ muelle")
    g = q.ghost()
    z, face = level(1), -B - 1.5
    d = q.to(GATE_X, face, z)
    dg = d.ghost()
    w, h = GATE_W, GATE_H
    low = 7.4
    # The curtain, its rails and the drum, that is inside, over the hole. One end came down more than the other.
    slats = 6
    for i in range(slats):
        u, v = low + (h + 0.4 - low) * i / slats, low + (h + 0.4 - low) * (i + 1) / slats
        t = 0.5 * (1 - i / slats)
        dg.hexa("steel_grey", [(-w / 2 + 0.2, 1.5, u + t), (w / 2 - 0.2, 1.5, u - t), (w / 2 - 0.2, 1.75, u - t), (-w / 2 + 0.2, 1.75, u + t)], [(-w / 2 + 0.2, 1.5, v + t * 0.8 - 0.05), (w / 2 - 0.2, 1.5, v - t * 0.8 - 0.05), (w / 2 - 0.2, 1.75, v - t * 0.8 - 0.05), (-w / 2 + 0.2, 1.75, v + t * 0.8 - 0.05)])
    d.collide(-w / 2, 1.4, low - 0.3, w / 2, 1.85, h)
    dg.hexa("steel_yellow", [(-w / 2 + 0.2, 1.4, low + 0.1), (w / 2 - 0.2, 1.4, low - 0.9), (w / 2 - 0.2, 1.85, low - 0.9), (-w / 2 + 0.2, 1.85, low + 0.1)], [(-w / 2 + 0.2, 1.4, low + 0.6), (w / 2 - 0.2, 1.4, low - 0.4), (w / 2 - 0.2, 1.85, low - 0.4), (-w / 2 + 0.2, 1.85, low + 0.6)])
    for s in (-1, 1):
        dg.box("steel_dark", s * w / 2, 1.2, 0, s * (w / 2 - 0.3), 2.3, h + 1.4)
        dg.box("smooth", s * w / 2, -0.3, -DOCK, s * (w / 2 + 1.2), 0, h + 1.2)
        d.box("rubber", s * (w / 2 - 0.4), -0.9, -2.0, s * (w / 2 - 1.8), 0, -0.3, 0.08)  # What trucks hit
        dg.box("glow_red" if s > 0 else "steel_dark", s * (w / 2 + 2.0), -0.35, 5.2, s * (w / 2 + 2.7), 0, 5.9)
        dg.box("steel_dark", s * (w / 2 + 1.8), -0.2, 4.0, s * (w / 2 + 2.9), 0, 6.1)
    dg.box("smooth", -w / 2 - 1.2, -0.3, h, w / 2 + 1.2, 0, h + 1.2)
    d.box("steel_dark", -w / 2 - 0.4, 2.0, h, w / 2 + 0.4, 3.5, h + 1.5, 0.15)
    dg.box("plate_yellow", -5, -0.5, -0.06, 5, 4, 0.1)  # The plate that joins the floor with the bed of a truck.
    dg.box("steel_dark", -w / 2, -0.12, -0.35, w / 2, 1.5, 0.02)
    dg.wavy("corrugated", -w / 2 - 2, w / 2 + 2, -6, 0, lambda x: h + 2.2, 1.6, 0.3, 0.12, rise=0.9)
    for x in (-w / 2 - 1.6, 0, w / 2 + 1.6):
        dg.beam("steel_dark", (x, 0, h + 0.8), (x, -5.6, h + 2.1), 0.3)
        dg.beam("steel_dark", (x, 0, h + 2.9), (x, -5.8, h + 2.05), 0.3)
    parts.sign(q, "LOADING BAY", GATE_X, face, z + h + 4.3, 14, 2.2, 0, "steel_navy")
    q.mark("SlidingGate", GATE_X, face, z, 0, gate="Loading bay", closed=0.4, works=False)
    # The door of the staff, with its steps.
    e = q.to(STAFF_X, -B - 0.5, z)
    parts.doorway(e, 5.6, 8.6, 2.0, "DoorGrey", 70)
    for i in (0, 1):
        q.box("slab", STAFF_X - 3.4, face - 5 - i * 1.2, 0, RAMP[0] + 0.6, face, 1 - i * 0.5)
    parts.sign(q, "STAFF", STAFF_X, face, z + 9.6, 4.6, 1.1, 0, "steel_navy")
    q.put("BunkerLamp", STAFF_X - 3.9, face, z + 8.4)
    # The way down: from the road to a flat place as long as a truck, between two walls.
    x0, y0, x1, y1 = RAMP
    p = q.to(0, 0, 0)
    pg = p.ghost()
    deep, flat = 1 - DOCK, y1 - 28
    p.box("slab", x0 + 0.9, flat, deep - 1.2, x1 - 0.9, y1, deep)
    run = flat - y0
    pg.hexa("slab", [(x0 + 0.9, y0, -1.2), (x1 - 0.9, y0, -1.2), (x1 - 0.9, flat, deep - 1.2), (x0 + 0.9, flat, deep - 1.2)], [(x0 + 0.9, y0, 0), (x1 - 0.9, y0, 0), (x1 - 0.9, flat, deep), (x0 + 0.9, flat, deep)])
    c, s = run / math.hypot(run, deep), deep / math.hypot(run, deep)
    m = np.eye(4)
    m[1:3, 1:3] = [[c, -s], [s, c]]
    m[1, 3] = y0
    p.collide(x0 + 0.9, 0, -1.2, x1 - 0.9, math.hypot(run, deep), 0, m)
    for x, s in ((x0, 1), (x1, -1)):
        a, b = sorted((x, x + s * 0.9))
        p.box("wall", a, y0 + 5.5, deep - 1.2, b, y1, 0.9)
        pg.box("coping", a - 0.12, y0 + 5.4, 0.9, b + 0.12, y1, 1.2)

        parts.rail(p, [(x + s * 0.45, y0 + 6), (x + s * 0.45, y1 - (7.4 if s > 0 else 0.4))], 1.2, 3.0, bars=2, mat="steel_yellow")
        parts.line(pg, "paint_yellow", (GATE_X + (-6.4 if s > 0 else 6.4), flat + 1), (GATE_X + (-6.4 if s > 0 else 6.4), y1 - 1), 0.4, deep + 0.03)
    pg.box("grate_dark", x0 + 1.4, flat + 0.4, deep, x1 - 1.4, flat + 1.6, deep + 0.05)  # Where the rain goes
    lib.load(k.store, "Truck_1")
    q.put("Truck_1", GATE_X, y1 - 13.4, deep, 0)


def escape(k):
    """The other way out of the basement: stairs outside of its west end, under a hood of concrete. Its door only opens from inside."""
    q = k.of("HQ salida de emergencia")
    g = q.ghost()
    x0, y0, x1, y1 = ESCAPE
    a, b, t = x0 + 0.8, x1 - 2.4, 0.5  # Inside: from a to b.
    top = t
    foot, head, rise = -8.4, -36.4, top - LOW - 0.06
    slope = rise / (foot - head)
    over = lambda y: min(10.6, max(top, LOW + (foot - y) * slope + 10.2))  # Under what is over the stairs.
    first = foot - (top - LOW - 10.2) / slope  # Where the hood comes out of the ground.
    flat = foot - (10.6 - LOW - 10.2) / slope
    # Walls, as tall as the hood.
    q.box("bunker_dark", x0, y0, LOW - 1, a, y1, 0)
    for s, e in ((x0, a), (b, b + 0.8)):
        g.prism("wall", [(first, 0), (first, over(first)), (flat, 10.6), (y0, 10.6), (y0, 0)], "x", s, e)
        q.collide(s, flat, 0, e, first - 3, 4)
        q.collide(s, y0, 0, e, flat, 10.6)
        q.collide(s, flat, 4, e, (first + flat) / 2, 7)
    q.box("bunker_dark", a, y1 - 0.8, LOW - 1, b, y1, 0)

    q.box("bunker_dark", a, foot - 1, LOW - 1.2, b, y1 - 0.8, LOW)
    g.box("epoxy_dark", a, foot - 0.2, LOW, b + 2.5, y1 - 0.8, LOW + 0.06)
    # What closes the hole between it and the wall of the basement, around the way through.
    for y in (-7.6, -1.2):
        q.box("bunker_dark", b, y, LOW - 1, x1, y + 0.8, LOW + 9.2)
    q.box("bunker_dark", b, -6.8, LOW + 8.4, x1, -1.2, LOW + 9.2)
    f = q.to(b + 0.4, y0, 0, 90)
    f.wall("bunker_dark", (0, 0), (y1 - y0, 0), LOW - 1, 0, 0.8, [(-6.8 - y0, -1.2 - y0, LOW, LOW + 8.4)])
    parts.stairs(q.to((a + b) / 2, foot, LOW + 0.06, 180), b - a, rise, foot - head, "smooth", rails=(True, True))
    # Over the lower part, the ground: a slab that one walks on.
    q.box("walk", x0, first, -1.0, x1 - 0.0, y1, top)
    q.box("walk", x0, y0, -1.0, x1, head, top)
    q.box("walk", b + 0.8, head, -1.0, x1, first, top)
    # The hood
    n = math.hypot(first - flat, 10.6 - over(first))
    g.hexa("smooth", [(x0 - 0.4, flat, 10.6), (b + 1.2, flat, 10.6), (b + 1.2, first + 0.6, over(first) - 0.5), (x0 - 0.4, first + 0.6, over(first) - 0.5)][::1], [(x0 - 0.4, flat, 11.5), (b + 1.2, flat, 11.5), (b + 1.2, first + 0.6, over(first) + 0.5), (x0 - 0.4, first + 0.6, over(first) + 0.5)])
    c, s = (first - flat) / n, (over(first) - 10.6) / n
    m = np.eye(4)
    m[1:3, 1:3] = [[c, -s], [s, c]]
    m[1, 3], m[2, 3] = flat, 10.6
    q.collide(x0 - 0.4, 0, 0, b + 1.2, n, 0.8, m)
    q.box("smooth", x0 - 0.4, y0 - 1.6, 10.6, b + 1.2, flat, 11.5)
    g.box("band", x0 - 0.12, y0 - 0.12, 8.6, b + 0.92, flat, 10.2)
    # Its door, to the south.
    e = q.to((a + b) / 2, y0 + 0.4, top)
    e.wall("wall", (-(b - a) / 2, 0), ((b - a) / 2, 0), 0, 10.1, 0.8, [((b - a) / 2 - 2.6, (b - a) / 2 + 2.6, 0, 8.6)])
    parts.frame(e, 5.2, 8.6, 0.8, "steel", 0.4)
    e.put("DoorGrey", -2.2, 0, 0, 0, 0.9, tag="door")
    e.mark("Door", -2.2, 0, 0, 0, width=4.4, height=8.2, exit_only=True)
    eg = e.ghost()
    eg.box("steel_red", -1.8, 0.2, 3.5, 1.8, 0.62, 3.9)  # The bar that one pushes.
    parts.sign(e, "EMERGENCY EXIT  -  NO ENTRY", 0, -0.4, 9.4, 6.6, 1.0, 0, "steel_red")
    parts.sign(e.to(0, 0.4, 0, 180), "EXIT", 0, 0, 9.3, 3, 1.0, 0, "steel_green")

    for y, z in ((-4, LOW + 12), (-17, LOW + 15.5), (-29, 0.5)):
        q.put("BunkerLamp" if y != -17 else "RedLamp", a, y, z, 90)
    i = q.to(-A + 0.5, -4, LOW, 90)
    parts.sign(i, "EMERGENCY EXIT", 0, 0, 9.6, 8.4, 1.3, 0, "steel_green")


def roof(k):
    top = level(5)
    r = k.to(0, 0, top)
    g = r.ghost()
    # The house of the stairs
    c = r.to(98, 0)
    c.wall("wall", (-12.75, -8.75), (12.75, -8.75), 0, 13, 1.5)
    c.wall("wall", (12.75, -9.5), (12.75, 9.5), 0, 13, 1.5)
    c.wall("wall", (12.75, 8.75), (-12.75, 8.75), 0, 13, 1.5)
    c.wall("wall", (-12.75, 9.5), (-12.75, -9.5), 0, 13, 1.5, [(6.7, 12.3, 0, 9.4)])
    c.box("wall", -14, -10, 13, 14, 10, 14)
    c.ghost().box("coping", -14.3, -10.3, 14, 14.3, 10.3, 14.5)
    c.ghost().box("band", -13.65, -9.65, 10.2, 13.65, 9.65, 12.2)
    parts.doorway(c.to(-12.75, 0, 0, -90), 5.6, 9.4, 1.5, "DoorGrey", 80)
    c.put("BunkerLamp", -13.5, 5.4, 8.6, -90)
    c.put("BunkerLamp", 4, 8.0, 8.6, 0)
    parts.rail(c, [(-6, 0.3), (-6, 7.6)], 0, 3.6)  # Over the first flight: the second one arrives at the other half.
    c.box("smooth", -12, -8, -0.05, -6, 8, 0.06, solid=False)
    # Machines, ducts, tanks, masts and the radars.
    lib.load(k.store, "Dish_0", "Dish_1", "Ciws_0")
    for i, x in enumerate((-60, -44)):
        r.box("steel_grey", x - 6, 30, 1.2, x + 6, 44, 8.5, 0.2)
        r.box("steel_dark", x - 6.3, 29.7, 0.1, x + 6.3, 44.3, 1.2, solid=False)
        g.box("vent", x - 5, 29.8, 2.2, x + 5, 30, 7.4)
        for y in (33.6, 40.4):
            g.rod("steel_dark", (x, y, 8.5), (x, y, 9.4), 2.7, sides=20)
            for q in range(4):
                a = q * math.pi / 4
                g.beam("steel_light", (x - math.cos(a) * 2.5, y - math.sin(a) * 2.5, 9.45), (x + math.cos(a) * 2.5, y + math.sin(a) * 2.5, 9.45), 0.12)
    g.box("duct", -38, 34, 2, -16, 38, 5.4)
    g.box("duct", -20, 34, -0.1, -16, 38, 5.4)
    for x in (-36, -30, -24, -18):
        g.box("steel_light", x - 0.15, 33.7, 1.7, x + 0.15, 38.3, 5.7)
        g.box("steel_dark", x - 0.3, 35.5, 0, x + 0.3, 36.5, 2)
    for x in (-3, 9):
        r.drum("steel_green", x, 40, 2.4, 4.6, 9.5, 20)
        g.ball("steel_green", x, 40, 11.9, 4.6, 20, 4, low=0, squash=0.4)
        for q in range(4):
            a = q * math.pi / 2 + 0.78
            g.box("steel_dark", x + math.cos(a) * 3.6 - 0.35, 40 + math.sin(a) * 3.6 - 0.35, 0, x + math.cos(a) * 3.6 + 0.35, 40 + math.sin(a) * 3.6 + 0.35, 2.4)
    g.pipe("steel_light", [(-3, 35.4, 4), (-3, 32, 4), (9, 32, 4), (9, 35.4, 4)], 0.3)
    mast(r.to(-92, 40), 58)
    mast(r.to(60, 46), 44)
    r.put("Dish_0", 36, 36, 0.1, 30)
    r.put("Dish_1", 62, -46, 0.1, -40)
    for x in (-84, 84):
        r.box("coping", x - 8, -52, 0, x + 8, -36, 2, 0.2)
        r.put("Ciws_0", x, -44, 2, 0)
        k.mark("Defense", x, -44, top + 2, 0, system="Phalanx")
        parts.hatch(r, "paint_yellow", x - 11, -55, x + 11, -52.4, 0.12, 3, 1, 0.4)
    # Skylight-like vents over the south rooms, and walkways of plate.
    for x in (-48, -24, 24, 48):
        r.box("steel_white", x - 3, -40, 0, x + 3, -32, 2.6, 0.1)
        g.box("vent_white", x - 2.6, -40.06, 0.6, x + 2.6, -40, 2.2)
    g.box("grate", -84, -3, 0.12, 84, 3, 0.3)
    g.box("grate", -3, -44, 0.12, 3, -3, 0.3)
    r.put("Conduit", 84.5, 6.6, 0, -90)
    f = k.of("HQ fachada").to(-A - 1.5, 36, 0, -90)  # Where the smoke of the shooting range comes out.
    fg = f.ghost()
    fg.box("vent", -5, -0.25, 13.95, 5, 0, 15.6)
    for x in (-5.2, 5.0):
        fg.box("steel_dark", x, -0.4, 13.8, x + 0.2, 0, 15.7)
    fg.prism("steel_dark", [(0, 15.75), (-1.6, 15.2), (-1.6, 15.05), (0, 15.6)], "x", -5.3, 5.3)
    for x in (-3, 3):  # Black of powder, under it.
        fg.box("grime", x - 1.2, -0.02, 12.9, x + 1.2, 0, 13.8)


def mast(k, h):
    """A lattice mast with antennas and a red light."""
    g = k.ghost()
    a0, a1 = 2.6, 0.7
    k.box("coping", -3.4, -3.4, 0, 3.4, 3.4, 1, 0.15)
    n = max(4, int(h / 7))
    at = lambda i: (a0 + (a1 - a0) * i / n, 1 + (h - 1) * i / n)
    for i in range(n):
        (r, z), (s, w) = at(i), at(i + 1)
        p = [(r, r, z), (-r, r, z), (-r, -r, z), (r, -r, z)]
        q = [(s, s, w), (-s, s, w), (-s, -s, w), (s, -s, w)]
        for j in range(4):
            m = "steel_red" if i % 2 == 0 else "steel_white"
            g.beam(m, p[j], q[j], 0.35)
            g.beam(m, p[j], q[(j + 1) % 4], 0.18)
            g.beam(m, q[j], q[(j + 1) % 4], 0.2)
    g.box("steel_dark", -0.95, -0.95, h - 0.15, 0.95, 0.95, h + 0.15)
    g.rod("steel_light", (0, 0, h), (0, 0, h + 9), 0.14, 0.06, 6)
    g.ball("glow_red", 0, 0, h + 9.2, 0.4, 8, 5)
    for z, yaw in ((0.55, 30), (0.72, 150), (0.86, 270)):
        d = g.to(0, 0, at(round(n * z))[1], yaw)  # Where there are bars around, that hold them.
        d.beam("steel_dark", (0, 0, 0), (0, -2.6, 0), 0.25)
        d.rod("steel_white", (0, -2.6, 0), (0, -3.3, 0), 1.4, 1.6, 16)
    for s in (-1, 1):
        for i in range(3):
            g.box("steel_white", s * 1.4 - 0.25, -0.5, h - 6 + i * 0.1, s * 1.4 + 0.25, 0.5, h - 0.05)
            g.box("steel_dark", s * 0.9, -0.15, h - 0.1, s * 1.6, 0.15, h + 0.1)
            break


def glass_door(store):
    if "GlassDoor" in store.props:
        return
    p = kit.prop(store, "GlassDoor")
    parts.window(p.to(2.32, 0, 0.05), 4.5, 8.5, 1, 1, "steel_dark", "glass_armor", 0.35, 0.3, solid=False)
    g = p.ghost()
    g.box("steel_dark", 0.2, -0.12, 3.6, 4.4, 0.12, 3.9)
    for s in (-1, 1):
        g.rod("alloy", (4.0, s * 0.4, 2.8), (4.0, s * 0.4, 5.6), 0.1, sides=8)
        for z in (2.9, 5.5):
            g.rod("alloy", (4.0, 0, z), (4.0, s * 0.4, z), 0.07, sides=6)
    p.collide(0.05, -0.15, 0, 4.6, 0.15, 8.6)


def build(k):
    glass_door(k.store)
    furniture.build(k.store)
    grounds.small_props(k.store)
    b = k.to(0, -90)
    structure(b)
    import interiors

    interiors.build(b)


def one(k):
    glass_door(k.store)
    furniture.build(k.store)
    structure(k)
    try:
        import interiors
    except ImportError:
        return
    interiors.build(k)
