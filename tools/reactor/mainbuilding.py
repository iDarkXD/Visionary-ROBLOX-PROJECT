"""The main building: five floors, its roof, and the bridge and the pipes that join it to reactor 1.

Its middle is the origin and its front looks to -y, to the road of the entrance. Here are its shell, its slabs, the
walls of the corridors and the stairs; what is inside of each room is in other modules.
"""

import math

import numpy as np

import base  # noqa: F401
import kit
import lib
import lifts
import parts
import plan
import reactors
import shapes

A, B = 120, 75  # Half of its size.
FLOOR, FLOORS = plan.FLOOR, plan.FLOORS
CLEAR = 15.2
T = 2.0  # Thickness of its outer wall.
BAY = 15
Y0, Y1 = 2, 18  # The corridor: its middle is that of the bridge.
EAST = 94  # The stairs of the east are from here to the end of the corridor,
WEST = (-104, 18, -88, 44)  # and those of the west open to the corridor from the north.
WIN = (10.6, 7.8, 4.0)  # Width, height and sill of a window.
VIEW = (-B + 6, B - 6, 3.0, 13.4)  # The great window of the command: from y to y, and its heights over the floor.
CAB = 16  # How high the second floor of the lookout is over the command.
LOOKOUT = -B - 44  # It goes on past the corner, up to here: from there, and from its second floor, reactor 1 does not hide the core of reactor 2.


def level(n):
    return 1 + FLOOR * (n - 1)


# (level, name, x0, y0, x1, y1, windows). What each room will have is in the plan of the user, in the README.
ROOMS = [
    (1, "Lobby", -30, -75, 45, 2, True),
    (1, "Locker rooms", -120, -75, -30, 2, True),
    (1, "Security control", 45, -75, 120, 2, True),
    (1, "Decontamination", -120, 18, 0, 75, True),
    (1, "Dosimetry", 0, 18, 60, 75, True),
    (1, "Loading bay", 60, 18, 120, 75, False),
    (2, "Camera room", -120, -75, -45, 2, True),
    (2, "Guards", -45, -75, 45, 2, True),
    (2, "Radiation infirmary", 45, -75, 120, 2, True),
    (2, "Guard armory", -120, 18, 0, 75, False),
    (2, "Cells", 0, 18, 75, 75, False),
    (2, "Archive", 75, 18, 120, 75, True),
    (3, "Turbine hall", -120, -75, 120, 2, None),
    (3, "Pumps", -120, 18, 15, 75, None),
    (3, "Generators", 15, 18, 120, 75, None),
    (4, "Laboratory", -45, -75, 120, 2, True),
    (4, "Uranium fuel", -120, -75, -45, 2, False),
    (4, "Radioactive waste", -120, 18, 15, 75, False),
    (4, "Hot cells", 15, 18, 120, 75, False),
    (5, "Command of reactor 1", -120, -75, -10, 2, True),
    (5, "Command of reactor 2", -88, 18, -10, 75, True),
    (5, "Crisis room", -10, -75, 60, 2, True),
    (5, "Direction", 60, -75, 120, 2, True),
    (5, "Servers", -10, 18, 120, 75, True),
]
SIDES = {"s": ((-A, -B), (A, -B)), "e": ((A, -B), (A, B)), "n": ((A, B), (-A, B)), "w": ((-A, B), (-A, -B))}
YAW = {"s": 0, "e": 90, "n": 180, "w": -90}
ENTRY = (0, 24, 13)  # Middle, width and height of the hole of the front.
DOORS = {("n", 1): [(90, 26, 14)], ("e", 1): [(10, 5.6, 9)], ("w", 4): [(10, 14, 12.6)], ("e", 3): [plan.HATCH]}  # On each side, at its x or y.


def along(key, x, y):
    """How far a point of a side is from where that side begins."""
    (ax, ay), (bx, by) = SIDES[key]
    return abs(x - ax) + abs(y - ay)


def bays(key, n):
    """What each bay of a side has: (middle along it, kind). window, louver, or blind."""
    out = []
    (ax, ay), (bx, by) = SIDES[key]
    long = 2 * (A if key in "sn" else B)
    for i in range(round(long / BAY)):
        c = (i + 0.5) * BAY
        x, y = ax + (bx - ax) * c / long, ay + (by - ay) * c / long
        if key == "w" and n == 5 or key == "s" and n == 1 and abs(x) < 20:
            continue
        if any(abs((d[0] - (x if key in "sn" else y))) < d[1] / 2 + 6 for d in DOORS.get((key, n), ())):
            continue
        if key == "s" and n == 2 and abs(x) < 9:  # The sign of radiation goes there.
            continue
        if key == "w" and n in (3, 4) and -12 < y < 32:  # Where the pipes and the bridge arrive.
            continue
        kind = "blind"
        for r in ROOMS:
            if r[0] == n and r[2] - 1 < x < r[4] + 1 and r[3] - 1 < y < r[5] + 1:
                kind = {True: "window", False: "blind", None: "louver"}[r[6]]
        if key == "e" and Y0 - 2 < y < Y1 + 2:
            kind = "stair"
        if key == "w" and n == 3 and y > 45:  # The water of the condensers goes through here.
            kind = "blind"
        if key == "e" and n == 3 and 16 < y < 30:  # The wall between the corridor and the generators arrives here.
            kind = "blind"
        if n == 5 and key in "sn" and abs(x + 7.5) < 1:  # The wall of the command arrives here.
            kind = "blind"
        if key == "w" and n == 1 and -10 < y < -5:  # The wall behind the toilets of the lockers arrives here.
            kind = "blind"
        if key in "n" and WEST[0] - 2 < x < WEST[2] + 2:
            kind = "blind"
        out.append((c, kind))
    return out


def holes(key, n):
    out = [(c - WIN[0] / 2, c + WIN[0] / 2, WIN[2], WIN[2] + WIN[1]) for c, kind in bays(key, n) if kind == "window"]
    out += [(c - 1.8, c + 1.8, 9.5, 14.5) for c, kind in bays(key, n) if kind == "stair"]
    for at, w, h in DOORS.get((key, n), ()):
        c = along(key, *((at, B if key == "n" else -B) if key in "sn" else (A if key == "e" else -A, at)))
        out.append((c - w / 2, c + w / 2, 0, h))
    if key == "s" and n == 1:
        c = along("s", ENTRY[0], -B)
        out.append((c - ENTRY[1] / 2, c + ENTRY[1] / 2, 0, ENTRY[2]))
    if key == "w" and n == 5:
        out.append((along("w", -A, VIEW[1]), along("w", -A, VIEW[0]), 0, VIEW[3]))
    return out


def props(store):
    if "PlantWindow" in store.props:
        return
    w, h, _ = WIN
    p = kit.prop(store, "PlantWindow")  # In a hole: outside is -y, and y = 0 is the outer face.
    parts.window(p.to(0, 0.9, 0), w, h, 3, 2, "steel_dark", "glass", 0.32, 0.5, 0.2)
    g = p.ghost()
    g.box("alloy", -w / 2 - 0.4, -0.7, -0.5, w / 2 + 0.4, 0.9, 0)
    g.box("alloy", -w / 2 - 0.4, -0.35, h, w / 2 + 0.4, 0.4, h + 0.4)
    for s in (-1, 1):
        g.box("alloy", s * w / 2, -0.35, 0, s * (w / 2 + 0.4), 0.4, h)
    g.box("alloy", -w / 2 + 0.2, 1.0, h - 0.3, w / 2 - 0.2, 1.66, h - 0.02)  # The box of its blind, on the frame, and the tapes that hold the slats.
    for s in (-1, 1):
        g.box("alloy", s * w * 0.3 - 0.05, 1.42, h - 3.2, s * w * 0.3 + 0.05, 1.48, h - 0.3)
    for i in range(7):  # Its blind, that somebody left half way.
        z = h - 0.5 - i * 0.45
        g.hexa("shell", [(-w / 2 + 0.3, 1.3, z), (w / 2 - 0.3, 1.3, z), (w / 2 - 0.3, 1.6, z + 0.2), (-w / 2 + 0.3, 1.6, z + 0.2)], [(-w / 2 + 0.3, 1.3, z + 0.05), (w / 2 - 0.3, 1.3, z + 0.05), (w / 2 - 0.3, 1.6, z + 0.25), (-w / 2 + 0.3, 1.6, z + 0.25)])
    p = kit.prop(store, "TurbineLouver").ghost()  # 12 x 11, for the machines of the third floor.
    p.box("steel_dark", -6.1, -0.4, 0, 6.1, 0, 11)
    for i in range(13):
        z = 0.3 + i * 0.81
        p.hexa("steel_slate", [(-5.8, -1.0, z), (5.8, -1.0, z), (5.8, -0.4, z + 0.45), (-5.8, -0.4, z + 0.45)], [(-5.8, -1.0, z + 0.12), (5.8, -1.0, z + 0.12), (5.8, -0.4, z + 0.6), (-5.8, -0.4, z + 0.6)])
    for x in (-6.1, 0, 5.8):
        p.box("steel_dark", x, -1.1, 0, x + 0.3, -0.3, 11)


    p = kit.prop(store, "LouverInside").ghost()  # The same one seen from the room: its frame and slats on the inner face, that is y = 0 and looks to -y.
    p.box("steel_dark", -5.7, -0.1, 0.4, 5.7, 0, 10.6)
    for i in range(12):
        z = 0.7 + i * 0.81
        p.hexa("steel_slate", [(-5.6, -0.12, z), (5.6, -0.12, z), (5.6, -0.1, z + 0.45), (-5.6, -0.1, z + 0.45)], [(-5.6, -0.42, z + 0.42), (5.6, -0.42, z + 0.42), (5.6, -0.1, z + 0.57), (-5.6, -0.1, z + 0.57)])
    for a, b in ((-6, -5.6), (5.6, 6), (-0.15, 0.15)):
        p.box("steel_grey", a, -0.5, 0.2, b, 0, 10.8)
    for z in (0.2, 10.4):
        p.box("steel_grey", -6, -0.5, z, 6, 0, z + 0.4)


def build(k):
    x, y = plan.BUILDINGS["main"][2:4]
    b = k.of("Edificio principal").to(x, y)
    props(b.store)
    reactors.props(b.store)
    structure(b)
    facade(b.of("Edificio principal fachada"))
    entrance(b.of("Edificio principal entrada"))
    view(b.of("Edificio principal ventanal"))
    bridge(b.of("Puente"))
    import services

    services.build(b)
    import command

    command.build(b)
    import floors

    lifts.main(b)
    floors.build(b)
    roof(b.of("Edificio principal azotea"))  # Last, as it uses machines of the floors.


def structure(k):
    """Slabs, the walls of the corridors, and the stairs."""
    flights = [(EAST + 6, Y0 + 0.5, A - 0.5, Y1 - 0.5), (WEST[0] + 0.5, WEST[1] + 6, WEST[2] - 0.5, WEST[3] - 0.5)]
    parts.plate(k, "smooth", -A - 1, -B - 1, A + 1, B + 1, -1, 1)
    x0, y0, x1, y1 = plan.LIFT
    for n in range(2, FLOORS + 1):
        parts.plate(k, "smooth", -A + 0.1, -B + 0.1, A - 0.1, B - 0.1, level(n) - FLOOR + CLEAR + 0.2, level(n), [*flights, (x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5)])
    parts.plate(k, "smooth", -A + 0.1, -B + 0.1, A - 0.1, B - 0.1, level(FLOORS) + CLEAR + 0.2, level(FLOORS + 1), flights[:1])
    for n in range(1, FLOORS + 1):
        f = k.of(f"Edificio principal piso {n}").to(0, 0, level(n))
        mats = {1: ("two_tone", "terrazzo"), 2: ("two_tone", "epoxy_dark"), 3: ("bunker", "epoxy_dark"), 4: ("tile", "epoxy_white"), 5: ("panel", "terrazzo_dark")}[n]
        parts.plate(f.ghost(), mats[1], -A + 0.5, Y0, EAST + (0 if n == 1 else 6), Y1, 0, 0.06)
        parts.plate(f.ghost(), "ceiling", -A + 0.5, Y0, EAST, Y1, CLEAR, CLEAR + 0.2)
        for y, own in ((Y0, "s"), (Y1, "n")):
            ways = []
            for r in ROOMS:
                if r[0] == n and (r[5] == Y0 if own == "s" else r[3] == Y1):
                    c = min((r[2] + r[4]) / 2, EAST - 9)
                    if own == "n" and r[2] < plan.LIFT[0] < r[4]:  # The lift took the middle of its wall.
                        c = plan.LIFT_ENTRIES.get(n, c)
                    w = 40 if r[1] == "Lobby" else 10
                    ways.append((c - w / 2 + A, c + w / 2 + A, 0, 12.5 if w > 10 else 9.6))
            if own == "n" and n > 1:
                c = lifts.middle(plan.LIFT)
                ways.append((c - lifts.DOOR / 2 + A, c + lifts.DOOR / 2 + A, 0, lifts.HIGH))
            if own == "n":
                ways.append((WEST[0] + 0.7 + A, WEST[2] - 0.7 + A, 0, 12))
            begin = -A
            if n == FLOORS:  # The command is not entered from the corridor, but by its end: see command.py.
                import command

                begin = command.DOOR_X
                ways = [q for q in ways if q[0] - A > -20 or q[3] == 12] + command.glazed(f, own)
                if own == "s":
                    ways.append((command.ESCAPE - 3 + A, command.ESCAPE + 3 + A, 0, 9.4))
                ways = [(a - A - begin, b - A - begin, c, e) for a, b, c, e in ways]
            f.wall(mats[0], (begin, y), (EAST, y), 0, CLEAR + 0.2, 1.0, ways)
        for i in range(7):
            f.put("PanelLamp", -113 if n == FLOORS and not i else -105 + i * 31, (Y0 + Y1) / 2, CLEAR)
        stairs(f.to(A, (Y0 + Y1) / 2, 0, 180), n, n < FLOORS + 1, n == 1)
        if n < FLOORS:
            stairs(f.to((WEST[0] + WEST[2]) / 2, WEST[3], 0, -90), n, True, False)
        else:
            stairs(f.to((WEST[0] + WEST[2]) / 2, WEST[3], 0, -90), n, False, False)


def stairs(c, n, up, way_out):
    """A house of stairs of 26 x 16: its end is the origin and the corridor is at x = 26, in this frame."""
    tall = FLOOR if up else CLEAR
    door = [(8 - 2.8, 8 + 2.8, 0, 9)] if way_out else []
    c.wall("two_tone", (0.25, 8), (0.25, -8), 0, tall, 0.5, door + [(6.2, 9.8, 9.5, 14.5)] if way_out or up else [])
    for y in (-7.75, 7.75):
        c.wall("two_tone", (0, y), (26, y), 0, tall, 0.5)
    c.wall("two_tone", (25.75, -8), (25.75, 8), 0, tall, 0.5, [(0.7, 15.3, 0, 12)])
    g = c.ghost()
    g.box("epoxy_dark", 20 if n > 1 else 0.5, -7.5, 0, 26, 7.5, 0.06)
    c.put("BunkerLamp", 23, 7.5, 9.5, 0)
    if up:
        parts.stairs(c.to(20, -4, 0, 90), 6.8, FLOOR / 2, 12, "smooth", rails=(True, False))
        c.box("smooth", 0.5, -7.5, FLOOR / 2 - 0.9, 8, 7.5, FLOOR / 2)
        parts.stairs(c.to(8, 4, FLOOR / 2, -90), 6.8, FLOOR / 2, 12, "smooth", rails=(True, False))
        c.put("BunkerLamp", 16, 7.5, FLOOR - 1.6, 0)
    else:
        parts.rail(c, [(20, -7.5), (20, 0.3)], 0, 3.6)  # Only over the hole: at the other half the flight arrives.
    c.text("paint_white", str(n), 23, -7.5, 4.5, 4, 180, font="STENCIL")


def facade(k):
    g = k.ghost()
    top = level(FLOORS + 1)
    for key, (a, b) in SIDES.items():
        long = 2 * (A if key in "sn" else B)
        f = k.to(*a, 0, YAW[key])
        q = f.ghost()
        e = T if key in "sn" else 0
        for n in range(1, FLOORS + 1):
            z = level(n)
            hh = [(s, t, z + u, z + v) for s, t, u, v in holes(key, n)]
            f.wall("wall", (-e, -T / 2), (long + e, -T / 2), 0 if n == 1 else z, z + FLOOR if n < FLOORS else top, T, [(s + e, t + e, u, v) for s, t, u, v in hh])
            low = [h for h in hh if h[2] < z + 0.5]
            if n == 1:
                q.wall("stained_dark", (-e, -T - 0.25), (long + e, -T - 0.25), 0, 4.4, 0.5, [(s + e, t + e, u - 1, v) for s, t, u, v in low], solid=False)
            else:  # A band of sheets at each slab.
                over = [h for h in hh if h[2] < z + 1.2]
                q.wall("clad", (-e, -T - 0.2), (long + e, -T - 0.2), z - 2.8, z + 1.6, 0.4, [(s + e, t + e, 0, 200) for s, t, u, v in over], solid=False)
                q.wall("steel", (-e, -T - 0.35), (long + e, -T - 0.35), z + 1.6, z + 2.0, 0.7, [(s + e, t + e, 0, 200) for s, t, u, v in over], solid=False)
            for c, kind in bays(key, n):
                if kind == "window":
                    f.put("PlantWindow", c, -T, z + WIN[2])
                elif kind == "louver":
                    f.put("TurbineLouver", c, -T, z + 2.4)
                    f.put("LouverInside", c, 0, z + 2.4, 180)
                elif kind == "stair":
                    parts.window(f.to(c, -T / 2, z + 9.5), 3.6, 5, 1, 2, "steel_dark", "glass", 0.3, 0.5)
                else:  # Sheets, where there is no window.
                    for u in (-1, 1):
                        q.box("clad" if n % 2 else "clad_light", c + u * 2.8 - 2.6, -T - 0.4, z + 3.2, c + u * 2.8 + 2.6, -T, z + 12.6)
        # Fins, each third bay, and wider at the corners.
        for i in range(round(long / BAY) + 1):
            c = i * BAY
            corner = c in (0, long)
            if key == "w" and c == long or key == "s" and c == 0:  # The lookout goes through that corner.
                zs = [(0, level(5) - 3)]
                w, c = 2.6, min(max(c, 2.6 - e), long + e - 2.6)
                q.box("smooth", c - w, -T - 1.9, 0, c + w, -T, zs[0][1], 0.2)
                f.collide(c - w, -T - 1.9, 0, c + w, -T, 24)
                continue
            if i % 2 and not corner or key == "s" and abs(c - A) < 20:
                continue
            if key == "w" and 45 < c < 90:
                zs = [(0, level(3) - 4)]
            elif key == "w" and not corner:
                zs = [(0, level(5) - 3)]
            elif key == "n" and c == 2 * BAY:  # Over the shutter of the trucks.
                zs = [(27, top + 3)]
            elif key == "e" and c == 2 * BAY:  # Under and over the hatch of the turbines.
                zs = [(0, level(3) - 1.6), (level(4), top + 3)]
            else:
                zs = [(0, top + 3)]
            w = 1.5 if not corner else 2.6
            c = min(max(c, w - e), long + e - w)
            for u, v in zs:
                q.box("smooth", c - w, -T - 1.9, u, c + w, -T, v, 0.2)
                if u < 24:
                    f.collide(c - w, -T - 1.9, u, c + w, -T, min(v, 24))
                q.box("coping", c - w - 0.3, -T - 2.2, v, c + w + 0.3, -T + 0.3, v + 0.9)
        # The edge of the roof
        f.box("wall", -e, -T, top, long + e, -0.4, top + 4)
        q.box("clad", -e, -T - 0.4, top - 2.6, long + e, -T, top + 2.6)
        q.box("coping", -e - 0.3, -T - 0.7, top + 4, long + e + 0.3, 0, top + 4.7)
    for u in (-40, -20, 20, 40):  # What holds the sign of the name.
        g.box("steel", u - 0.4, -B - T - 2.5, level(3) - 1.6, u + 0.4, -B - T, level(3) - 0.8)
    # Its name, over the entrance, and what goes up and down the walls.
    f = k.to(-A, -B)
    parts.sign(f, "VISIONARY  NUCLEAR  POWER  PLANT", A, -T - 2.5, level(3) - 0.6, 92, 5.4, 0, "steel_navy", "paint_white", 5.2)
    for key, c, m, r in (("e", 73.2, "steel_yellow", 0.5), ("e", 74.4, "rust", 0.4), ("n", A - plan.RISERS[0], "pipe_white", 0.6), ("n", A - plan.RISERS[1], "steel_red", 0.35), ("n", 195, "pipe_white", 0.6), ("s", 225, "steel_light", 0.45)):
        f = k.to(*SIDES[key][0], 0, YAW[key]).ghost()
        y = -T - 2.6 - r
        f.pipe(m, [(c, y, 0), (c, y, top + 6), (c, 3, top + 6), (c, 3, top)], r, 10)
        for z in range(6, int(top), 10):
            f.box("steel_dark", c - r - 0.25, y - r - 0.2, z, c + r + 0.25, -T, z + 0.45)
    # Doors that are not of the front.
    f = k.to(A, 10, 1, 90)
    parts.doorway(f.to(0, -T / 2), 5.6, 9, T, "DoorGrey", 0)
    k.to(A, 10, 0, 90).box("walk", -5, -T - 7, 0, 5, -T, 1)
    f.put("BunkerLamp", 0, -T, 10.8)
    dock(k.to(90, B, 0, 180))


def dock(k):
    """The back door of the building, for trucks: a roller shutter that is stuck half way."""
    g = k.ghost()
    d = k.to(0, -T / 2, 1)
    parts.frame(d, 26, 14, T, "steel", 0.8, 0.4)
    for i in range(9):
        z = 5.6 + i * 0.85
        g.box("steel_slate" if i % 2 else "steel_grey", -12.2, -T / 2 - 0.16, 1 + z, 12.2, -T / 2 + 0.16, 1 + z + 0.83)
    k.collide(-12.2, -T, 6.4, 12.2, 0, 14.4)
    k.box("walk", -17, -T - 14, 0, 17, -T, 1.0)
    for s in (-1, 1):
        k.drum("steel_yellow", s * 15.6, -T - 12.6, 1, 0.55, 4, 12)
        k.put("BunkerLamp", s * 14.6, -T, 13)
    k.box("steel_grey", -17, -T - 12, 17.6, 17, -T, 18.4)
    for s in (-1, 1):
        g.beam("steel", (s * 16, -T - 11.5, 18), (s * 16, -T, 24), 0.4)
    parts.hatch(k, "paint_yellow", 4.6, -T - 13, 13, -T - 1, 1.02, 5, 1.6)
    # A truck does not fit across: it backs along the wall, from the east (-x), to an end as high as its bed, with a ramp to the door.
    y0, y1 = -T - 12, -T - 4
    k.box("walk", -17, y0, 1, -9, y1, 4.2)
    k.hexa("walk", [(-9, y0, 1), (4, y0, 1), (4, y1, 1), (-9, y1, 1)], [(-9, y0, 4.2), (4, y0, 1.1), (4, y1, 1.1), (-9, y1, 4.2)])
    g.box("paint_yellow", -17, y0, 4.2, -16.2, y1, 4.24)
    for y in (y0, y1 - 0.5):
        g.box("paint_yellow", -16.2, y, 4.2, -9, y + 0.5, 4.24)
    for y in (y0 + 0.6, y1 - 1.8):
        g.box("rubber", -17.7, y, 1.4, -17, y + 1.2, 4)
    parts.rail(k, [(-16.4, y0 + 0.2), (-9, y0 + 0.2)], 4.2, 3.4, "steel_yellow")
    for y in (-T - 2.7, -T - 13.6):
        parts.line(k.ghost(), "paint_yellow", (-18, y), (-46, y), 0.6, 0.12)
    parts.hatch(g, "paint_yellow", -20.4, -T - 13, -18, -T - 3.3, 0.12, 2.4, 0.9)
    k.box("rubber", -21.4, -T - 12, 0.05, -20.6, -T - 4.4, 0.7)
    g.box("steel_dark", -17.6, -T - 12.1, 16.6, -16.9, -T - 1.9, 19.0)
    parts.sign(k.to(-17.6, -T - 7, 0, -90), "TRUCKS  -  REVERSE", 0, 0, 17.8, 10, 2.2, 0, "steel_yellow", "paint_black")
    g.box("steel_dark", -7.4, -T - 12.5, 16.4, 7.4, -T - 11.6, 19.2)  # At the edge of its roof.
    parts.sign(k, "LOADING BAY", 0, -T - 12.5, 17.8, 14, 2.4, 0, "steel_yellow", "paint_black")


def entrance(k):
    """Its porch goes out of the building: columns, canopy, glass, and the sign of the plant."""
    y = -B - T
    g = k.ghost()
    k.box("walk", -34, y - 26, 0, 34, y, 0.5)
    k.box("walk", -31, y - 23, 0.5, 31, y, 1.0)
    for x in (-27, -13.5, 13.5, 27):
        k.box("smooth", x - 1.5, y - 20, 1, x + 1.5, y - 17, 15.4, 0.25)
        g.box("stained_dark", x - 1.8, y - 20.3, 1, x + 1.8, y - 16.7, 3.4, 0.2)
    k.box("wall", -31, y - 22, 15.4, 31, y, 19)
    g.box("clad", -31.3, y - 22.3, 16, 31.3, y, 18.4)
    g.box("coping", -31.7, y - 22.7, 19, 31.7, y, 19.8)
    g.box("ceiling", -30, y - 21, 15.3, 30, y, 15.42)
    for x in (-20, 0, 20):
        for d in (6, 15):
            k.put("PanelLamp", x, y - d, 15.3)
    g.text("paint_white", "MAIN ENTRANCE", 0, y - 22.3, 16.3, 1.9, font="STENCIL")
    shapes.plaque(k, 0, y, 26.2, 0, 4.4)
    # The hole is 24 x 13: panes at both sides and over the four leaves.
    d = k.to(0, -B - T / 2, 1)
    parts.frame(d, ENTRY[1], ENTRY[2], T + 0.4, "steel_dark", 0.4)
    for s in (-1, 1):
        parts.window(d.to(s * 8.2, 0, 0), 6.8, 12.6, 2, 3, "steel_dark", "glass_armor", 0.25, 0.4)
    parts.window(d.to(0, 0, 8.8), 9.6, 3.8, 2, 1, "steel_dark", "glass_armor", 0.25, 0.4)
    for s, yaw in ((-1, 98), (1, 82)):
        k.put("GlassDoorSlim", s * 4.8, -B - T / 2, 1, yaw if s < 0 else 180 - 98, tag="door")
        k.mark("Door", s * 4.8, -B - T / 2, 1, 0 if s < 0 else 180, width=4.7, height=8.6)
    for s in (-1, 1):  # Planters, whose plants dried.
        k.box("coping", s * 33, y - 24, 0, s * 39, y - 4, 2.4, 0.2)
        g.box("earth", s * 33.6, y - 23.4, 2.4, s * 38.4, y - 4.6, 2.5)
        for i in range(5):
            k.put("Shrub", s * 36, y - 6.2 - i * 3.9, 2.5, i * 50, 0.42)
        k.put("BunkerLamp", s * 13.6, y, 12)


def panes(k, line, z, low, high, glass="glass_clear"):
    """Glass from corner to corner, between a band of sheets below and another one above. Outside is at the right of the line."""
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        long = math.hypot(bx - ax, by - ay)
        w = k.to(ax, ay, z, math.degrees(math.atan2(by - ay, bx - ax)))
        w.box("clad", 0, -0.3, 0, long, 0.3, low - 0.4)
        w.box("clad", 0, -0.3, high, long, 0.3, high + 1)
        w.ghost().box("steel", -0.2, -0.6, low - 0.4, long + 0.2, 0.5, low)
        n = max(1, round(long / 9.5))
        for i in range(n):
            a, b = long * i / n, long * (i + 1) / n
            parts.window(w.to((a + b) / 2, 0, low), b - a, high - low, 2, 1, "steel_dark", glass, 0.35, 0.5, 0.2)
        w.ghost().box("clad", -0.2, -0.55, -1.9, long + 0.2, 0.2, 0.1)
        w.ghost().box("clad", -0.2, -0.55, high + 0.8, long + 0.2, 0.2, high + 3)


def view(k):
    """The great window of the command: a bay of steel and armored glass that goes out over the yard, to both reactors."""
    z = level(5)
    y0, y1, low, high = VIEW
    out = 12
    x0, x1 = -A - T - out, -A - T
    g = k.ghost()
    f = k.to(0, 0, z)
    c, e, south = 9, 5, LOOKOUT
    shape = [(x1 + T, y0), (x1, y0), (x1, south), (x0 + e, south), (x0, south + e), (x0, y1 - c), (x1, y1), (x1 + T, y1)]
    up = z + CAB  # The floor of the cab that is over the lookout, and its stairs: the hole is from h0 to h1.
    h0, h1, north, inner = -B - 1, -B + 12, -B + 16, x1 - 1.2
    shapes.flat(g, "steel_slate", shape, z - 1.8, z, under="steel_dark")
    shapes.flat(g, "tech_floor", shape, z, z + 0.06)
    k.collide(x0, south, z - 1.8, x1, y1 - 3, z)
    for some in ([(x1 + T, h1), (x0, h1), (x0, y1 - c), (x1, y1), (x1 + T, y1)], [(x1, h0), (x1, south), (x0 + e, south), (x0, south + e), (x0, h0)], [(x0, h0), (inner - 5.4, h0), (inner - 5.4, h1), (x0, h1)], [(inner, h0), (x1 + T, h0), (x1 + T, h1), (inner, h1)]):
        shapes.flat(g, "steel_slate", some, up - 1.8, up, under="ceiling_dark")
        if some[0][1] != h1 or some[0][0] == x0:
            shapes.flat(g, "tech_floor", some, up, up + 0.06)
        q = np.array(some)
        k.collide(*q.min(0), up - 1.8, *q.max(0), up)
    g.box("tech_floor", x0, h1, up, x1, north, up + 0.06)
    parts.stairs(k.to(inner - 2.7, -B + 17, z, 180), 4.8, CAB, 18, "plate", "steel_dark", "open")
    parts.rail(k, [(inner - 5.5, h0 + 0.2), (inner - 5.5, h1), (inner - 0.1, h1)], up, 3.6)
    panes(k, [(x1, y1), (x0, y1 - c), (x0, south + e), (x0 + e, south), (x1, south), (x1, -B - T)], z, low, high)
    panes(k, [(x1, north), (x0, north), (x0, south + e), (x0 + e, south), (x1, south), (x1, north)], up, low, 11.4)
    cap = [(x1 + 0.8, north + 0.8), (x1 + 0.8, south - 0.8), (x0 + e, south - 0.8), (x0 - 0.8, south + e), (x0 - 0.8, north + 0.8)]
    shapes.flat(g, "steel_slate", cap, up + 12.2, up + 13.6, under="ceiling_dark")
    k.collide(x0, south, up + 12.2, x1, north, up + 13.6)
    for y in (south + 9, south + 29, north - 8):
        k.put("PanelLamp", x0 + 5, y, up + 12.2, 90)
    for x, y in ((x0 + 1, south + e + 1), (x1 - 0.5, north - 0.5)):
        g.rod("steel_dark", (x, y, up + 13.6), (x, y, up + 21), 0.18, sides=8)
        g.ball("glow_red", x, y, up + 21, 0.45, 10, 6)
    for y in np.arange(y0 + 12, y1 - 6, 19.6):  # What holds it.
        if -10 < y < 30:  # The bridge goes there.
            continue
        g.prism("steel", [(x1 + 0.2, z - 1.8), (x0 + 1.5, z - 1.8), (x0 + 1.5, z - 2.8), (x1 + 0.2, z - 12)][::-1], "y", y - 0.6, y + 0.6)
    # And the lookout, on a tower of its own: four legs with their braces, and a block of concrete under each one.
    legs = [(x, y) for x in (x0 + 1.4, x1 - 1.4) for y in (south + 7, south + 21)]
    for x, y in legs:
        k.block("coping", x, y, 0, 3.4, 3.4, 1.6, 0.2)
        g.box("steel", x - 0.9, y - 0.9, 1.6, x + 0.9, y + 0.9, z - 1.8)
        k.collide(x - 0.9, y - 0.9, 0, x + 0.9, y + 0.9, z - 1.8)
    for i in range(4):
        h0_, h1_ = 1.6 + (z - 3.4) * i / 4, 1.6 + (z - 3.4) * (i + 1) / 4
        for a, b in ((0, 1), (2, 3), (0, 2), (1, 3)):
            p, q = legs[a], legs[b]
            g.beam("steel_slate", (*p, h1_), (*q, h1_), 0.8)
            if i or a != b - 1:  # One goes under it along the building.
                g.beam("steel_slate", (*p, h0_), (*q, h1_), 0.5)
                g.beam("steel_slate", (*q, h0_), (*p, h1_), 0.5)
    g.beam("steel", (x0 + 2, -B - T, z - 2.4), (x0 + 2, south + 4, z - 2.4), 1.1)
    g.beam("steel", (x1 - 0.8, -B - T, z - 2.4), (x1 - 0.8, south + 0.5, z - 2.4), 1.1)
    for y in (south + 11, south + 31, *np.arange(y0 + 16, y1 - 8, 19.5)):
        k.put("PanelLamp", (x0 + x1) / 2, y, z + 14.2, 90)
    k.mark("Overlook", x0 + 4, south + 8, up, -90, sees="reactors")


def roof(k):
    top = level(FLOORS + 1)
    r = k.to(0, 0, top)
    g = r.ghost()
    parts.plate(g, "gravel", -A + 0.4, -B + 0.4, A - 0.4, B - 0.4, 0, 0.1, [(EAST - 0.2, Y0 - 1.6, A, Y1 + 1.6)])
    c = r.to((EAST + A) / 2, (Y0 + Y1) / 2)  # The house of the stairs
    w, d = (A - EAST) / 2, (Y1 - Y0) / 2 + 1.5
    c.wall("wall", (-w, -d + 0.75), (w - 0.5, -d + 0.75), 0, 13, 1.5)
    c.wall("wall", (w - 1.2, -d), (w - 1.2, d), 0, 13, 1.5)
    c.wall("wall", (w - 0.5, d - 0.75), (-w, d - 0.75), 0, 13, 1.5)
    c.wall("wall", (-w + 0.75, d), (-w + 0.75, -d), 0, 13, 1.5, [(d - 2.8, d + 2.8, 0, 9.4)])
    c.box("wall", -w - 0.4, -d - 0.4, 13, w, d + 0.4, 14)
    c.ghost().box("coping", -w - 0.8, -d - 0.8, 14, w + 0.4, d + 0.8, 14.6)
    parts.doorway(c.to(-w + 0.75, 0, 0, -90), 5.6, 9.4, 1.5, "DoorGrey", 80)
    c.put("BunkerLamp", -w, 5, 9.4, -90)
    # The machine house, with the teal sheets of the first reference.
    m = r.to(-10, 12)
    door = -14
    m.wall("wall", (-44, -21.5), (34, -21.5), 0, 19, 1)
    m.wall("wall", (34, 21.5), (-44, 21.5), 0, 19, 1)
    m.wall("wall", (-43.5, 21), (-43.5, -21), 0, 19, 1)
    m.wall("wall", (33.5, -21), (33.5, 21), 0, 19, 1, [(door + 21 - 2.8, door + 21 + 2.8, 0, 9)])
    m.box("wall", -44, -22, 19, 34, 22, 20)
    for x0, y0, x1, y1 in ((-44, -22.4, 34, -22), (-44, 22, 34, 22.4), (-44.4, -22, -44, 22), (34, -22, 34.4, 22)):
        n = max(1, round(max(x1 - x0, y1 - y0) / 7.8))
        for i in range(n):
            if x1 - x0 > 1:
                a, b = x0 + (x1 - x0) * i / n + 0.12, x0 + (x1 - x0) * (i + 1) / n - 0.12
                g_ = (a, y0, b, y1)
            else:
                a, b = y0 + (y1 - y0) * i / n + 0.12, y0 + (y1 - y0) * (i + 1) / n - 0.12
                g_ = (x0, a, x1, b)
            over = x0 == 34 and g_[1] < door + 3.4 and g_[3] > door - 3.4  # The door is there.
            m.ghost().box("clad_light" if i % 4 == 2 else "clad", g_[0], g_[1], 9.8 if over else 2.4, g_[2], g_[3], 19.4)
    m.ghost().box("coping", -45, -23, 20, 35, 23, 20.9)
    for x in (-34, -16, 2, 20):
        m.put("Louver", x, -22.4, 7.5)
        m.put("Louver", x, 22.4, 7.5, 180)
        m.put("LouverIn", x, -21, 7.5, 180)
        m.put("LouverIn", x, 21, 7.5, 0)
    parts.doorway(m.to(33.7, door, 0, 90), 5.6, 9, 1.4, "DoorGrey", -84)
    machines(m.of("Edificio principal máquinas"))
    for i in range(2):
        m.put("Chiller", 16 + i * 0, -9 + i * 18, 20.9, 0)
    for x, y, a in ((-98, -52, 0), (-76, -52, 0), (62, -52, 0), (84, -52, 0), (62, 56, 0), (84, 56, 0)):
        r.put("Chiller", x, y, 0.1, a)
    g.box("duct", -68, -54, 2, 53, -50, 5.4)
    for x in np.arange(-66, 53, 9):
        g.box("steel_light", x - 0.15, -54.3, 1.7, x + 0.15, -49.7, 5.7)
        g.box("steel_dark", x - 0.3, -52.5, 0, x + 0.3, -51.5, 2)
    g.box("duct", -12, -50, 2, -8, -10, 5.4)
    for x in (-104, -92):  # Tanks
        r.drum("pipe_white", x, 54, 2.4, 5, 11, 24)
        g.ball("pipe_white", x, 54, 13.4, 5, 24, 4, low=0, squash=0.4)
        for q in range(4):
            a = q * math.pi / 2 + 0.78
            g.box("steel_dark", x + math.cos(a) * 3.8 - 0.4, 54 + math.sin(a) * 3.8 - 0.4, 0, x + math.cos(a) * 3.8 + 0.4, 54 + math.sin(a) * 3.8 + 0.4, 2.6)
    g.pipe("steel_light", [(-104, 49, 4), (-104, 42, 4), (-60, 42, 4), (-60, 34, 4), (-54.4, 34, 4)], 0.5, 8)
    lib.load(k.store, "Dish_0", "Dish_1")
    r.put("Dish_0", 104, -30, 0.1, 150)
    r.put("Dish_1", 40, 56, 0.1, 20)
    base.hq_mast(r.to(-104, -26), 50)
    for z in (45, 47.4):  # The clamps of its boxes
        r.ghost().box("steel_white", -105.5, -26.25, z, -102.5, -25.75, z + 0.5)
    g.box("grate", -44, -36, 0.12, 90, -31, 0.35)
    g.box("grate", 86, -36, 0.12, 91, 8, 0.35)


def machines(m):
    """Inside of the house of the roof: the air of the building, its fans, and the water that cools it."""
    g = m.ghost()
    g.box("epoxy_dark", -43, -21, 0.1, 33, 21, 0.16)
    g.box("ceiling_dark", -43, -21, 18.9, 33, 21, 19)
    for x in (-31, -3):  # Two machines of air, each with its fan and its duct to the floors below.
        m.box("steel_grey", x - 9, 4, 0.16, x + 9, 13, 9.4, 0.15)
        g.box("steel_dark", x - 9.2, 3.8, 0.16, x + 9.2, 13.2, 0.9)
        for u in (-4.5, 4.5):
            g.box("steel_light", x + u - 3.6, 3.9, 1.6, x + u + 3.6, 4, 8.6)
            g.box("steel_dark", x + u + 2.6, 3.78, 4.4, x + u + 3, 3.9, 5.6)
        g.rod("duct", (x + 9, 8.5, 5), (x + 12, 8.5, 5), 2.6, sides=20)
        g.pipe("duct", [(x + 11.6, 8.5, 5), (x + 14, 8.5, 5), (x + 14, 8.5, 0.1)], 2.0, 16)
        g.box("duct", x - 3, 13, 5, x + 3, 21, 9)
        m.collide(x + 9, 6, 0, x + 16, 11, 7.4)
        g.box("duct", x - 5, -20.8, 14, x + 5, 10, 18)
        g.box("duct", x - 3, 6, 9.4, x + 3, 10, 14)
        for y in (-16, -6, 3):
            g.box("steel_dark", x - 5.2, y - 0.2, 13.8, x + 5.2, y + 0.2, 18.9)
        m.mark("Machine", x, 4, 0.16, 0, kind="air")
    for x in (-38, -28):
        m.put("FeedPump", x, -14, 0.16, 90)
        g.pipe("plastic_blue", [(x, -10.9, 7.4), (x, -10.9, 11.4), (-43, -10.9, 11.4)], 0.6, 10)
    m.drum("pipe_white", -14, -15.4, 0.16, 4, 10.6, 24)
    g.rod("steel_dark", (-14, -15.4, 3), (-14, -15.4, 3.4), 4.1, sides=24)
    g.pipe("plastic_blue", [(-18, -15.4, 2.6), (-22, -15.4, 2.6), (-22, -14, 2.6)], 0.5, 10)
    for i, name in enumerate(("PanelDials", "PanelSwitches")):
        m.put(name, 11 + i * 17.8, 20.98, 0.16)
    m.put("SupplyRack", -42.9, -1.5, 0.16, 90)
    m.mark("Container", -42.9, -1.5, 0.16, 90, prop="SupplyRack")
    m.put("ToolCart", 14, -12, 0.16, 70)
    m.mark("Container", 14, -12, 0.16, 70, prop="ToolCart")
    m.put("Extinguisher", 33.0, -6, 3.4, 90 - 180)
    parts.sign(m.to(34.4, -14, 0, 90), "AIR AND WATER\nAUTHORISED STAFF", 0, 0, 11.6, 7.4, 2, 0, "steel_navy")
    for x in (-24, 6, 24):
        for y in (-8,):
            m.put("PanelLamp", x if x != 6 else 7, y, 18.9)


def bridge(k):
    """From the gallery of reactor 1 to the fourth floor, over the road; under it go the pipes of the steam."""
    rx, ry = plan.BUILDINGS["reactor1"][2:4]
    mx, my = plan.BUILDINGS["main"][2:4]
    r = k.to(rx - mx, ry - my)  # In the axes of the reactor.
    z = level(4)
    x0, x1 = reactors.R - 0.6, mx - A - T - rx
    w, h = 7, 12.6
    g = r.ghost()
    r.box("steel_slate", x0, -w - 0.6, z - 1.6, x1, w + 0.6, z)
    g.box("tech_floor", x0, -w, z, x1, w, z + 0.06)
    r.box("steel_slate", x1, -w, z - 1.6, x1 + T + 0.3, w, z)  # Under the door, through the wall.
    r.box("steel_slate", x0, -w - 0.8, z + h, x1, w + 0.8, z + h + 1)
    g.box("ceiling_dark", x0, -w, z + h - 0.15, x1, w, z + h)
    g.box("clad", x0, -w - 1.0, z + h - 0.6, x1, -w - 0.8, z + h + 1.3)
    g.box("clad", x0, w + 0.8, z + h - 0.6, x1, w + 1.0, z + h + 1.3)
    n = 14
    s = (x1 - x0) / n
    for y, out in ((-w, -1), (w, 1)):
        r.box("clad", x0, min(y, y + out * 0.5), z, x1, max(y, y + out * 0.5), z + 3)
        for i in range(n):
            a, b = x0 + i * s, x0 + (i + 1) * s
            parts.window(r.to((a + b) / 2, y + out * 0.25, z + 3), s, h - 3.6, 2, 1, "steel_dark", "glass", 0.3, 0.45, 0.2)
            g.beam("steel_grey", (a, y + out * 0.75, z + (0 if i % 2 else h)), (b, y + out * 0.75, z + (h if i % 2 else 0)), 0.45, 0.6, up=(0, 1, 0))
        for i in range(n + 1):
            g.box("steel_grey", x0 + i * s - 0.35, min(y + out * 0.4, y + out), z - 1.6, x0 + i * s + 0.35, max(y + out * 0.4, y + out), z + h + 0.6)
    for i in range(4):
        r.put("PanelLamp", x0 + (x1 - x0) * (i + 0.5) / 4, 0, z + h - 0.15, 90)
    # Its feet, at both sides of the road.
    for x in (262 - rx, 322 - rx):
        for y in (-13, 13):
            r.box("smooth", x - 2, y - 2, 0, x + 2, y + 2, z - 5, 0.3)
            g.box("stained_dark", x - 2.5, y - 2.5, 0, x + 2.5, y + 2.5, 5, 0.3)
            for q in (-1, 1):
                g.box("plate_yellow", x + q * 2.0, y - 2.02, 5, x + q * 2.06, y + 2.02, 8)
        r.box("smooth", x - 2.4, -16, z - 5, x + 2.4, 16, z - 1.6, 0.3)
        r.box("steel", x - 1.2, -19, 34, x + 1.2, 19, 35.4)
    # The steam
    for s in (-1, 1):
        y = s * 14 if s < 0 else 14
        a, b = reactors.H + 1.4, x1 + 1
        r.ghost().rod("pipe_white", (a, y, 40), (b, y, 40), 2.7, sides=20)
        for x in np.arange(a + 5, b - 2, 11):
            g.rod("steel_light", (x, y, 40), (x + 0.6, y, 40), 2.95, sides=20)
        g.rod("steel_dark", (b - 1.6, y, 40), (b - 0.6, y, 40), 4, sides=20)
        r.collide(a, y - 2.3, 37.7, b, y + 2.3, 42.3)
        g.rod("steel_red", (a + 14, y, 40), (a + 14, y, 45.6), 0.4, sides=8)
        shapes.spokes(g, "steel_red", a + 14, y, 45.5, 1.4, w=0.2)
        g.lathe("steel_red", a + 14, y, [(1.4, 45.4), (1.7, 45.6), (1.4, 45.9), (1.1, 45.6), (1.4, 45.4)], 16)
    for y in (-18, 18):
        g.rod("rust" if y < 0 else "steel_yellow", (reactors.H, y, 36.3), (x1 + 1, y, 36.3), 0.7, sides=10)
