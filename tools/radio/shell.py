"""The main building: two floors of 136 by 70 with a flat roof. Its origin is its south west corner; the front looks to the south. DOORS and WINDOWS say what is open
in each line of wall, and every room makes its own side of them."""

import math

import numpy as np

import antenna
import base  # noqa: F401
import kit
import parts
import plan as P
import shapes

_window = parts.window  # barracks.barrack() is made to use glazing() instead, see quarters.py.
W, D, CLEAR, F = P.W, P.D, P.CLEAR, P.FLOOR
SILL, PANE = 4, (8, 6)
FRONT = (8, 20, 32, 44, 92, 104, 116, 128)

# floor, line of the wall ("x": it runs along x, at that y), where, its middle, width, height, leaf, how far it is open, two leaves
DOORS = [
    (1, "x", 0, 68, 10, 10, "Door", 84, True), (1, "x", 30, 68, 10, 10.5, None, 0, False), (1, "y", 52, 12, 8, 9.6, "DoorWhite", 96, True), (1, "y", 52, 35, 5.6, 9.2, "DoorWhite", 100, False),
    (1, "x", 42, 8, 5.6, 9.2, "DoorWhite", 80, False), (1, "y", 34, 50, 5.6, 9.2, "DoorGrey", 94, False), (1, "y", 0, 63, 5.6, 9.2, "DoorGrey", 70, False), (1, "x", 40, 60, 8, 9.6, "DoorGrey", 92, True),
    (1, "x", 40, 74, 5.6, 9.2, "DoorWhite", 75, False), (1, "x", 40, 86, 5.6, 9.2, "DoorWhite", 88, False), (1, "x", 40, 102, 5.6, 9.2, "DoorGrey", 96, False), (1, "x", 40, 124, 5.6, 9.2, "DoorGrey", 82, False),
    (1, "x", 30, 90, 5.6, 9.2, "DoorWood", 92, False), (1, "y", 136, 35, 5.6, 9.2, "DoorGrey", 78, False), (1, "x", 70, 124, 10, 10, "DoorGrey", 100, True),
    (2, "y", 56, 35, 8, 9.6, "DoorWhite", 94, True), (2, "x", 40, 26, 5.6, 9.2, "DoorGrey", 90, False), (2, "x", 40, 43, 5.6, 9.2, "DoorWood", 84, False), (2, "x", 40, 60, 8, 9.6, "DoorGrey", 90, True),
    (2, "x", 30, 74, 5.6, 9.2, "DoorWood", 86, False), (2, "x", 13, 60.5, 5.2, 9.2, "DoorWood", 78, False), (2, "x", 30, 86, 5.6, 9.2, "DoorWood", 93, False), (2, "x", 30, 122, 5.6, 9.2, "DoorWood", 80, False),
    (2, "x", 40, 84, 5.6, 9.2, "DoorWhite", 95, False), (2, "x", 40, 118, 5.6, 9.2, "DoorWood", 85, False), (2, "y", 136, 35, 5.6, 9.2, "DoorGrey", 84, False),
    (3, "x", 40, 60, 5.6, 9.0, "DoorGrey", 102, False),
]
# floor, line, where, middle, width, height, sill, what happened to it: 0 whole, 1 cracked and with holes, 2 empty, 3 boarded up
WINDOWS = [
    *[(1, "x", 0, x, *PANE, SILL, s) for x, s in zip(FRONT, (2, 1, 3, 1, 0, 1, 0, 1))], *[(2, "x", 0, x, *PANE, SILL, s) for x, s in zip(FRONT, (2, 2, 1, 1, 1, 0, 1, 0))],
    *[(1, "y", 0, y, *PANE, SILL, s) for y, s in ((9, 3), (21, 2), (33, 3), (51, 1))],
    (1, "x", 70, 8, *PANE, SILL, 2), (1, "x", 70, 20, *PANE, SILL, 1), (1, "x", 70, 74, 6, 2.6, 7.6, 1), (1, "x", 70, 86, 6, 2.6, 7.6, 0), (1, "x", 70, 102, 6, 2.6, 7.6, 1),
    (2, "x", 70, 76, *PANE, SILL, 1), (2, "x", 70, 92, *PANE, SILL, 0), (2, "x", 70, 108, *PANE, SILL, 2), (2, "x", 70, 126, *PANE, SILL, 1), (2, "x", 70, 28, *PANE, SILL, 2),
    (1, "y", 136, 9, *PANE, SILL, 0), (1, "y", 136, 21, *PANE, SILL, 1), (1, "y", 136, 55, *PANE, SILL, 1), (2, "y", 136, 9, *PANE, SILL, 1), (2, "y", 136, 19, *PANE, SILL, 0), (2, "y", 136, 52, *PANE, SILL, 0),
    (1, "x", 42, 23, 16, 4.2, 3.4, 4),  # Where the food is handed over,
    (2, "x", 13, 71, 13, 5.4, 3.3, 5),  # and the glass between the two rooms of the studio.
]
# floor, name, x0, y0, x1, y1, walls, floor, ceiling, lamps in x and y
ROOMS = [
    (1, "Vestíbulo", 52, 0, 84, 30, "plaster_old", "lino", "ceiling_tile", (2, 2)), (1, "Comedor", 0, 0, 52, 42, "plaster_green", "tile_floor", "ceiling_tile", (3, 3)), (1, "Cocina", 0, 42, 34, 70, "tile_old", "tile_floor", "ceiling_old", (2, 2)),
    (1, "Despensa", 34, 42, 52, 70, "plaster_worn", "slab", "ceiling_old", (1, 2)), (1, "Pasillo 1", 52, 30, 136, 40, "plaster_old", "lino", "ceiling_tile", (5, 1)), (1, "Oficinas", 84, 0, 136, 30, "plaster_worn", "carpet_old", "ceiling_tile", (4, 2)),
    (1, "Baños", 68, 40, 80, 70, "tile_old", "tile_floor", "ceiling_old", (1, 2)), (1, "Baños 2", 80, 40, 92, 70, "tile_old", "tile_floor", "ceiling_old", (1, 2)), (1, "Baterías", 92, 40, 112, 70, "plaster_worn", "epoxy_dark", "ceiling_old", (1, 2)),
    (1, "Almacén", 112, 40, 136, 70, "plaster_worn", "slab", "ceiling_old", (2, 2)),
    (2, "Sala de comunicaciones", 0, 0, 56, 40, "plaster_worn", "carpet_blue", "ceiling_dark", (4, 3)), (2, "Sala de equipos", 0, 40, 34, 70, "plaster_worn", "tech_floor", "ceiling_old", (2, 2)), (2, "Archivo", 34, 40, 52, 70, "plaster_old", "lino_dark", "ceiling_tile", (1, 2)),
    (2, "Pasillo 2", 56, 30, 136, 40, "plaster_old", "lino", "ceiling_tile", (5, 1)), (2, "Estudio", 56, 0, 80, 13, "foam_red", "carpet_old", "ceiling_dark", (1, 1)), (2, "Cabina", 56, 13, 80, 30, "foam_wall", "carpet_old", "ceiling_dark", (1, 1)),
    (2, "Sala de reuniones", 80, 0, 108, 30, "plaster_old", "parquet", "ceiling_tile", (2, 2)), (2, "Dirección", 108, 0, 136, 30, "plaster_green", "parquet", "ceiling_tile", (2, 2)),
    (2, "Radio", 68, 40, 100, 70, "plaster_worn", "lino", "ceiling_tile", (3, 2)), (2, "Oficinas 2", 100, 40, 136, 70, "plaster_worn", "carpet_old", "ceiling_tile", (3, 2)),
]
HOLE = (24, 44)  # What fell of the roof: from the north west corner to here.
DARK_ROOMS = {"Archivo": 1, "Despensa": 1, "Baños": 0.5, "Sala de equipos": 1, "Cocina": 0.5, "Oficinas": 0.4, "Comedor": 0.45, "Sala de comunicaciones": 0.55, "Pasillo 1": 0.3, "Pasillo 2": 0.4, "Oficinas 2": 0.5, "Almacén": 0.5, "Radio": 0.4, "Dirección": 0.5, "Sala de reuniones": 0.5}


def holes(n, axis, line, start, turned):
    out = []
    for m, a, l, c, w, h, *_ in DOORS:
        if (m, a, l) == (n, axis, line):
            q = start - c if turned else c - start
            out.append((q - w / 2, q + w / 2, 0, h))
    for m, a, l, c, w, h, sill, _ in WINDOWS:
        if (m, a, l) == (n, axis, line):
            q = start - c if turned else c - start
            out.append((q - w / 2, q + w / 2, sill, sill + h))
    return out


def room(k, n, x0, y0, x1, y1, wall, floor, ceiling, lamps, name="", clear=CLEAR, rng=None, floor_holes=(), ceiling_holes=(), gaps=None):
    r = k.to(0, 0, P.level(n))
    g = r.ghost()
    if floor:
        parts.plate(g, floor, x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5, 0, 0.06, floor_holes)
    if ceiling:
        parts.plate(g, ceiling, x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5, clear, clear + 0.2, ceiling_holes)
    for side, (axis, line, a, b) in enumerate((("x", y0, (x0, y0), (x1, y0)), ("y", x1, (x1, y0), (x1, y1)), ("x", y1, (x1, y1), (x0, y1)), ("y", x0, (x0, y1), (x0, y0)))):
        turned = a[0] > b[0] or a[1] > b[1]
        start = a[0] if axis == "x" else a[1]
        length = abs(b[0] - a[0]) + abs(b[1] - a[1])
        h = [q for q in holes(n, axis, line, start, turned) if q[1] > 0 and q[0] < length]
        if gaps and side in gaps:
            h.append((*gaps[side], 0, 99))
        f = r.to(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        f.wall(wall, (0, 0.25), (length, 0.25), 0, clear + 0.2, 0.5, h)
        f.wall("steel_dark", (0.5, 0.55), (length - 0.5, 0.55), 0, 0.7, 0.14, [(s - 0.5, e - 0.5, z, t) for s, e, z, t in h if z == 0], solid=False)
    rng = rng or np.random.default_rng(int(x0 * 7 + y0 * 3 + n))
    for i in range(lamps[0]):
        for j in range(lamps[1]):
            x, y = x0 + (x1 - x0) * (i + 0.5) / lamps[0], y0 + (y1 - y0) * (j + 0.5) / lamps[1]
            if any(a < x < c and b < y < d for a, b, c, d in ceiling_holes):
                continue
            r.put("PanelLampOff" if rng.random() < DARK_ROOMS.get(name, 0) else "PanelLamp", x, y, clear, 0 if x1 - x0 > y1 - y0 else 90)


def props(store):
    """The lamps without light, and the cloth of the ceiling that fell."""
    if "PanelLampOff" in store.props:
        return
    for name in ("PanelLamp", "TubeLamp"):
        old = store.props[name]
        solids = {("radome_old" if m.startswith("glow") else m): g for m, g in old["solids"].items()}
        store.props[name + "Off"] = {**old, "solids": solids, "lights": []}
        old["lights"] = [(p, (1, 0.9, 0.74), power * 0.8, reach, kind) for p, c, power, reach, kind in old["lights"]]


def glazing(k, w, h, state, seed, cols=4, rows=2, boards=True):
    """A window in its hole, standing on z = 0; outside is -y."""
    rng = np.random.default_rng(seed)
    _window(k, w, h, cols, rows, "steel_white" if state < 4 else "steel_dark", solid=state in (0, 3, 5))
    if state == 0:
        return
    if state == 5:
        s = k.store.solids[k.zone]
        s.setdefault("glass_studio", []).append(s["glass"].pop())
        if not s["glass"]:
            del s["glass"]
        return
    k.store.solids[k.zone]["glass"].pop()
    if state == 4:
        return
    g = k.ghost()
    a, b = w / cols, h / rows
    for i in range(cols):
        for j in range(rows):
            x0, z0 = -w / 2 + i * a + 0.12, j * b + 0.12
            x1, z1 = x0 + a - 0.24, z0 + b - 0.24
            dice = rng.random()
            if state == 1 and dice < 0.38:
                g.box("glass", x0, -0.05, z0, x1, 0.05, z1)
                continue
            if dice > 0.88:
                continue
            for cx, cz, sx, sz in ((x0, z0, 1, 1), (x1, z0, -1, 1), (x1, z1, -1, -1), (x0, z1, 1, -1)):  # What is left of the glass, in the corners
                if rng.random() < (0.75 if state == 1 else 0.4):
                    u, v = rng.uniform(0.25, 0.95) * (x1 - x0), rng.uniform(0.2, 0.8) * (z1 - z0)
                    p = [(cx, cz), (cx + sx * u, cz), (cx + sx * u * rng.uniform(0.2, 0.5), cz + sz * v * rng.uniform(0.3, 0.6)), (cx, cz + sz * v)]
                    g.prism("glass", p, "y", -0.05, 0.05)
    if state == 3 and boards:
        n = 5
        for i in range(n):
            z = 0.2 + (h - 1.0) * i / (n - 1)
            t = rng.uniform(-2.5, 2.5)
            m = np.eye(4)
            c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
            m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, -s, s, c
            m[2, 3] = z
            g.tilt(m).box("ply" if i % 2 else "wood_old", -w / 2 - 0.7, -0.75 - 0.06 * (i % 2), 0, w / 2 + 0.6, -0.55 - 0.06 * (i % 2), 0.95)


def rough_top(s, seed=2):
    """How high the walls of the broken corner are, at that distance from it."""
    noise = rough_top.__dict__.setdefault(seed, shapes.Noise(seed, (7, 2.4), (2.6, 1.3)))
    return min(P.ROOF + 3, P.level(2) + 4.5 + s * 0.62 + noise(s) * min(1, s / 5))


def outside(k):
    """The outer skin, one stud beyond the lines of the plan."""
    g = k.ghost()
    top = P.ROOF + 3
    e = 26  # From the broken corner, what broken_wall makes.
    sides = (("x", 0, (-1, 0), (W + 1, 0)), ("y", W, (W, 0), (W, D)), ("x", D, (W + 1, D), (-1, D)), ("y", 0, (0, D), (0, 0)))
    for axis, line, a, b in sides:
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        turned = yaw in (180.0, -90.0)
        start = a[0] if axis == "x" else a[1]
        length = math.dist(a, b)
        f = k.to(a[0], a[1], 0, yaw)
        for n in (1, 2):
            z0, z1 = (0, P.level(2)) if n == 1 else (P.level(2), top)
            h = [(s, t, P.level(n) + q, P.level(n) + u) for s, t, q, u in holes(n, axis, line, start, turned)]
            if n == 2 and axis == "x" and line == D:
                h.append((length - 1 - e, length, 0, 99))
            if n == 2 and axis == "y" and line == 0:
                h.append((0, e, 0, 99))
            if n == 2 and axis == "y" and line == W:  # The way from the metal stairs to the roof
                h.append((64, 69, P.ROOF + 0.9, 99))
            f.wall("facade" if n == 1 else "facade_old", (0, -0.5), (length, -0.5), z0, z1, 1, h)
        q = f.ghost()
        q.wall("wall_dark", (0, -1.05), (length, -1.05), 0, 2.2, 0.16, [(s - 0.3, t + 0.3, 0, 9) for s, t, z, _ in holes(1, axis, line, start, turned) if z == 0], solid=False)
        ends = [(0, length)]
        if axis == "x" and line == D:
            ends = [(0, length - e - 1)]
        if axis == "y" and line == 0:
            ends = [(e, length)]
        for s, t in ends:
            q.wall("wall_old", (s, -0.45), (t, -0.45), top, top + 0.5, 1.7, [(63.5, 69.5, 0, 99)] if axis == "y" and line == W else (), solid=False)
            q.box("snow", s, -1.15, top + 0.5, t if not (axis == "y" and line == W) else 63, 0.25, top + 0.85, 0.12)
            if axis == "x" and line == D:
                q.box("band", s, -1.14, P.ROOF - 0.6, t, -1, P.ROOF + 1.4)
            else:
                q.box("band", s, -1.14, P.ROOF - 0.6, t, -1, P.ROOF + 1.4)
        # Pillars between the windows, and the blue sheets over and under these
        for i in range(int(round(length / 12)) + 1):
            c = min(max(i * 12 + (3 if axis == "x" and line == 0 else 3), 0.8), length - 0.8)
            u = (start - c) if turned else (start + c)
            high = P.ROOF - 0.6
            far = (D - u) if axis == "y" and line == 0 else u if axis == "x" and line == D else 99
            if far < e:
                high = P.level(2) - 0.4
            if any(s - 0.9 < c < t + 0.9 for s, t, *_ in holes(1, axis, line, start, turned) + holes(2, axis, line, start, turned)) or (axis == "x" and line == 0 and 56 < u < 80):
                continue
            q.box("facade", c - 0.7, -1.75, 0, c + 0.7, -1, high, 0.12)
        for n in (1, 2):
            for m, ax, l, c, w, h, sill, state in WINDOWS:
                if (m, ax, l) != (n, axis, line) or l not in (0, W, D) or (ax == "y" and l == D):
                    continue
                x = (start - c) if turned else (c - start)
                z = P.level(n)
                glazing(f.to(x, 0, z + sill), w, h, state, int(c * 3 + n * 50 + l), 4 if w > 7 else 3, 2 if h > 4 else 1)
                q.box("smooth", x - w / 2 - 0.5, -1.5, z + sill - 0.4, x + w / 2 + 0.5, 0, z + sill)
                q.box("snow", x - w / 2 - 0.4, -1.45, z + sill, x + w / 2 + 0.4, -0.35, z + sill + 0.22, 0.1)
                if h > 4:
                    q.box("cladding" if (int(c) // 12 + n) % 4 else "cladding_old", x - w / 2, -1.16, z + sill - 3.6 if n == 2 else 2.2, x + w / 2, -1, z + sill - 0.4)
                    q.box("cladding_old" if (int(c) // 12 + n) % 3 == 0 else "cladding", x - w / 2, -1.16, z + sill + h + 0.3, x + w / 2, -1, z + sill + h + (2.5 if n == 1 else 3.4))
                if state in (1, 2) and h > 4:  # Smoke or water that ran down from it
                    shapes.stain(q, "grime", x, z + sill - 2.4, w * 0.5, 3, int(c) + n, -1.19)
                antenna.icicles(q, int(c) + n, (x - w / 2 - 0.4, -1.4), (x + w / 2 + 0.4, -1.4), z + sill - 0.35, 5, (0.3, 1.1))
        # A line at each floor
        s, t = 0, length
        q.wall("wall_old", (s, -1.1), (t, -1.1), P.level(2) - 0.9, P.level(2) - 0.1, 0.4, (), solid=False)
    # The broken corner: these walls have both sides
    c = D + 0.25
    w = [(s, t, P.level(2) + a, P.level(2) + b) for s, t, a, b in ()]
    shapes.broken_wall(k, "facade_old", (e, c), (-1, c), P.level(2), lambda s: rough_top(e - s), 1.5, w, "plaster_worn", rebar=0.4)
    shapes.broken_wall(k, "facade_old", (-0.25, D + 1), (-0.25, D - e), P.level(2), lambda s: rough_top(s, 4), 1.5, w, "plaster_worn", rebar=0.4)
    del g


def slabs(k):
    """The floors and the roof, with the way of the stairs and the hole of the corner."""
    g = k.ghost()
    k.box("slab", -1, -1, -1.2, W + 1, D + 1, F)
    stairs = (52.5, 50, 67.5, 69.5)
    z = P.level(2)
    parts.plate(k, "wall_old", 0, 0, W, D, z - 1.4, z, [stairs])
    r = P.ROOF
    parts.plate(k, "wall_old", 0, 0, W, D, r - 1.4, r, [stairs, (0, HOLE[1], HOLE[0], D)])
    parts.plate(g, "asphalt", 0, 0, W, D, r, r + 0.1, [(52, 40, 68, D), (0, HOLE[1], HOLE[0], D)])
    edge = [(HOLE[0], HOLE[1], False), (HOLE[0], D, False), (17, D, True), (0, 51, False), (0, HOLE[1], False)]
    rag = shapes.ragged(5, edge, 2.2, 2.2)
    shapes.flat(g, "wall_old", rag, r - 1.4, r + 0.08, under="broken")
    shapes.flat(g, "ceiling_old", [(min(x, HOLE[0]) if x > 1 else x + 0.5, y) for x, y in rag], r - 2.4, r - 2.2)
    for x0, y0, x1, y1 in ((0, 44, 24, 50), (17.5, 50, 24, 70), (8, 50, 17.5, 57)):
        k.collide(x0, y0, r - 1.4, x1, y1, r)
    rng = np.random.default_rng(3)
    n = len(rag)
    for i in range(n):
        (x0, y0), (x1, y1) = rag[i], rag[(i + 1) % n]
        if min(x0, x1) > 0.5 and max(x0, x1) < 17.5:
            u = np.array([y0 - y1, x1 - x0, 0.0])
            u = u / np.linalg.norm(u)
            u = u if u[0] - u[1] < 0 else -u
            for _ in range(2):
                shapes.bar(g, rng, ((x0 + x1) / 2, (y0 + y1) / 2, r - 1.2), ((x0 + x1) / 2, (y0 + y1) / 2, r - 0.1), u, (0.8, 2.8))


def stairwell(k):
    """From the ground to the roof, in two flights for each floor."""
    for n in (1, 2, 3):
        r = k.to(0, 0, P.level(n))
        high = CLEAR if n < 3 else 9.6
        room(k, n, 52, 40, 68, D, "plaster_old", None, None, (0, 0), clear=P.STOREY - 0.2 if n < 3 else high)
        g = r.ghost()
        g.box("lino", 52.5, 40.5, 0, 67.5, 50, 0.06)
        if n == 1:
            g.box("lino", 52.5, 50, 0, 67.5, 69.5, 0.06)
        if n < 3:
            parts.stairs(r.to(56.2, 50, 0.06), 6.8, 8, 12, "smooth", rails=(False, True))
            parts.stairs(r.to(63.8, 62, 8.0, 180), 6.8, 8, 12, "smooth", rails=(False, True))
            r.box("smooth", 52.5, 62, 7.0, 67.5, 69.5, 8.0)
            r.collide(59.7, 50, 0, 60.3, 62, 3)
            parts.sign(r, "FLOOR " + str(n + 1), 60, 69.4, 13, 7, 1.7, 0, "steel_navy")
        r.put("BunkerLamp", 60, 69.45, 11.4 if n < 3 else 6, 0)
    r = k.to(0, 0, P.level(3))
    g = r.ghost()
    parts.rail(r, [(60, 50), (67.4, 50)], 0, 3.6)
    # The house over the roof: its outer side
    for a, b in (((51, 39), (69, 39)), ((69, 39), (69, D + 1)), ((69, D + 1), (51, D + 1)), ((51, D + 1), (51, 39))):
        t = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        h = [(60 - 51 - 2.8, 60 - 51 + 2.8, 0, 9.0)] if a[1] == b[1] == 39 else []
        r.to(*a, 0, t).wall("facade_old", (0, 0.5), (math.dist(a, b), 0.5), -0.2, 9.8, 1, h)
    r.box("wall_old", 50.4, 38.4, 9.8, 69.6, D + 1.6, 10.6)
    g.box("ceiling_old", 52, 40, 9.6, 68, D, 9.8)
    g.box("snow", 50.6, 38.6, 10.6, 69.4, D + 1.4, 11.2, 0.25)
    antenna.icicles(k, 31, (50.6, 38.4), (69.4, 38.4), P.level(3) + 9.9, 12, (0.4, 1.6))


def blanket(k, box, seed, high=1.0, bare=0.0, avoid=(), step=4.0):
    """Snow over a flat place, deeper in some parts and gone from others. avoid: boxes that it does not cover."""
    noise = shapes.Noise(seed, (17, 0.7), (6, 0.4))
    other = shapes.Noise(seed + 1, (21, 0.7), (7, 0.4))

    def height(x, y):
        h = 0.45 + noise(x + 300) * 0.5 + other(y + 300) * 0.5 - bare
        for a, b, c, d in avoid:
            far = max(a - x, x - c, b - y, y - d)
            h = min(h, far * 0.35)
        return max(0.0, h) * high

    shapes.heap(k, "snow", box, height, step, seed, 0.08)


def fire_stairs(k):
    """Of metal, on the east side: to the second floor and to the roof."""
    x, z2, zr = W + 4.4, P.level(2), P.ROOF
    k.box("deck", W + 1, 30, z2 - 0.35, W + 7.4, 40.5, z2)
    k.box("deck", W + 1, 64, zr + 0.45, W + 7.4, 69.6, zr + 0.8)
    parts.stairs(k.to(x, 6, 0), 5.4, z2, 24, "deck", "steel_yellow", "open", rail_mat="steel_yellow")
    parts.stairs(k.to(x, 40.5, z2), 5.4, zr + 0.8 - z2, 23.5, "deck", "steel_yellow", "open", rail_mat="steel_yellow")
    parts.rail(k, [(x + 2.9, 30), (x + 2.9, 40.5)], z2, 3.8, "steel_yellow", 3)
    parts.rail(k, [(x + 2.9, 64), (x + 2.9, 69.4), (W + 1.2, 69.4)], zr + 0.8, 3.8, "steel_yellow", 3)
    parts.rail(k, [(W + 1.4, 30.2), (x - 2.9, 30.2)], z2, 3.8, "steel_yellow", 3)
    for y, z in ((31, z2), (40, z2), (52.5, 24.6), (64.4, zr + 0.45), (69.2, zr + 0.45), (18, 7.6)):
        for q in ((W + 1.6, x + 2.8) if y != 18 else (x - 2.8, x + 2.8)):
            k.box("steel_yellow" if q > W + 3 else "angle", q - 0.25, y - 0.25, 0, q + 0.25, y + 0.25, z - 0.3)
        k.ghost().beam("angle", (W + 1.6 if y != 18 else x - 2.8, y, z - 0.6), (x + 2.8, y, z - 0.6), 0.3, 0.5)
    antenna.snow(k, 4, [(x, 38, 2, 1.6, z2)])


def entrance(k):
    """The canopy, the steps and the name."""
    g = k.ghost()
    k.box("slab", 58, -11, -0.4, 78, -1, F)
    k.box("slab", 57, -12.6, -0.4, 79, -11, F / 2)
    k.box("wall_old", 57, -11.5, 11.6, 79, -1, 12.8)
    g.box("band", 56.9, -11.6, 11.7, 79.1, -11.45, 12.7)
    g.box("snow", 57.2, -11.3, 12.8, 78.8, -1.2, 13.5, 0.3)
    for x in (58.8, 77.2):
        k.box("facade", x - 0.8, -10.8, F, x + 0.8, -9.2, 11.6)
    antenna.icicles(k, 12, (57, -11.5), (79, -11.5), 11.7, 22, (0.5, 2.2))
    z = P.level(2)
    g.box("cladding", 56.4, -1.3, z + 0.4, 79.6, -1, P.ROOF - 1)
    for x in (56.4, 79.6):
        g.box("steel_dark", x - 0.2, -1.45, z + 0.3, x + 0.2, -1, P.ROOF - 0.9)
    k.text("paint_white", "FROST RIDGE", 68, -1.07, z + 9.6, 3.0, deep=0.25)
    k.text("paint_white", "RELAY STATION", 68, -1.07, z + 6.4, 2.3, deep=0.25)
    g.box("steel_red", 58.4, -1.4, z + 5.1, 77.6, -1.28, z + 5.5)
    # Waves of a radio, for those who do not read: three arcs over a mast
    for r in (1.0, 1.8, 2.6):
        for s in (-1, 1):
            for i in range(5):
                a, b = (math.radians(-38 + 76 * (i + q) / 5) for q in (0, 1))
                g.beam("paint_white", (68 + s * math.cos(a) * r, -1.36, z + 2.8 + math.sin(a) * r), (68 + s * math.cos(b) * r, -1.36, z + 2.8 + math.sin(b) * r), 0.24, 0.2, up=(0, 1, 0))
    g.beam("paint_white", (68, -1.36, z + 0.9), (68, -1.36, z + 2.8), 0.34, 0.2, up=(0, 1, 0))
    g.rod("paint_white", (68, -1.3, z + 2.8), (68, -1.46, z + 2.8), 0.42, sides=14)
    # The back door of the kitchen, that of the store and the way out of the east
    k.box("slab", -6, 58.5, -0.4, -1, 67.5, F)
    k.box("slab", 116, D + 1, -0.4, 132, D + 9, F)
    k.box("slab", W + 1, 31, -0.4, W + 7, 39, F)
    k.box("wall_old", 117, D + 1, 11.4, 131, D + 7, 12.2)
    g.box("snow", 117.2, D + 1, 12.2, 130.8, D + 6.8, 12.7, 0.2)


def roof(k):
    r = k.to(0, 0, P.ROOF + 0.1)
    g = r.ghost()
    store = k.store
    base.lib.load(store, "Dish_1", "Dish_2")
    for x, y, yaw in ((92, 50, 0), (110, 50, 0)):  # Machines of the air
        r.box("coping", x - 6, y - 4, 0, x + 6, y + 4, 0.8)
        r.box("shell", x - 5.4, y - 3.4, 0.8, x + 5.4, y + 3.4, 6.2, 0.15)
        for s in (-1, 1):
            g.box("vent", x - 4.6, y + s * 3.4, 1.6, x - 0.4, y + s * 3.5, 5.4)
            g.box("vent", x + 0.4, y + s * 3.4, 1.6, x + 4.6, y + s * 3.5, 5.4)
            g.rod("steel_dark", (x + s * 2.6, y, 6.2), (x + s * 2.6, y, 6.7), 1.9, sides=20)
        g.box("snow", x - 5.2, y - 3.2, 6.2, x + 5.2, y - 0.6, 6.6, 0.15)
        r.box("duct", x - 1.3, y - 10, 1.2, x + 1.3, y - 4, 3.4)
        r.box("duct", x - 1.3, y - 12.4, 0, x + 1.3, y - 10, 3.4)
    r.put("Dish_2", 34, 24, 0.0, 150)
    r.put("Dish_1", 106, 16, 0, 200)
    # A small mast, that broke and lies over the corner that fell
    shapes.lattice(r.to(74, 14, 0), 1.6, 1.1, 0, 26, 6, ("angle", "angle_rust"), 0.34, 0.18)
    r.collide(72.6, 12.6, 0, 75.4, 15.4, 26)
    g.box("angle", 72.9, 12.9, 24.8, 75.1, 15.1, 25.1)
    g.rod("radome", (74, 14, 24.9), (74, 14, 38), 0.16, 0.08, 8)
    for a in (30, 150, 270):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        g.rod("steel_dark", (74 + c * 1.2, 14 + s * 1.2, 22), (74 + c * 11, 14 + s * 11, 0.1), 0.07, sides=5)
        r.box("coping", 74 + c * 11 - 0.7, 14 + s * 11 - 0.7, 0, 74 + c * 11 + 0.7, 14 + s * 11 + 0.7, 0.9)
    # The cabinet where the cables of the antenna come in, over the server room of the radio
    r.box("rack_grey", 126, 27, 0, 131, 33, 5.6, 0.1)
    g.box("vent", 125.9, 28, 1, 126, 32, 4.6)
    g.box("snow", 126, 27, 5.6, 131, 33, 6, 0.15)
    parts.rail(r, [(24.5, 44), (24.5, 69)], 0, 3.6, "steel_yellow", 2, 6)  # It was put after: do not fall by the hole.
    for i in range(4):
        r.put("Cone", 3 + i * 6, 42.2, 0, i * 20)
    blanket(r, (0.5, 0.5, W - 0.5, D - 0.5), 6, 1.1, 0.05, ((50, 38, 70, D), (0, 44, 24.8, D), (84, 34, 118, 56), (124, 25, 133, 35), (44, 37, 51, 51), (26, 0, 51, 6)))
    r.put("CotField", 47.5, 46, 0, 0)  # Somebody watched from here
    r.put("Sandbags", 44, 3, 0, 0)
    r.put("Sandbags", 33, 3, 0, 0)
    r.put("WoodenCrate", 47.5, 38.6, 0, 0, tag="loot")
    r.mark("Container", 47.5, 38.6, 0, 0, prop="WoodenCrate")


def corner(k):
    """What fell in the corner: the roof over the equipment room and what of the wall went down to the ground."""
    rng = np.random.default_rng(12)
    r = k.to(0, 0, P.level(2) + 0.06)
    shapes.heap(r, "rubble", (1, 52, 19, 69), lambda x, y: max(0, 4.6 - 0.40 * math.hypot(x - 5, (y - 65))), 2.2, 4, 0.4)
    r.collide(1, 61, 0, 9, 69, 2.6)
    shapes.slab_piece(r, rng, "wall_old", 9.5, 60, 1.2, 9, 7, 1.2, 24)
    shapes.slab_piece(r, rng, "wall_old", 4.5, 54.5, 0.4, 6, 5, 1.2, 17)
    for _ in range(26):
        a, q = rng.uniform(-1.9, 0.5), rng.uniform(8, 17)
        x, y = 4 + math.cos(a) * q, 66 + math.sin(a) * q
        if 1.5 < x < 32 and 42 < y < 68.5:
            shapes.chunk(r.ghost(), rng, "rubble", x, y, 0, rng.uniform(0.4, 1.7))
    antenna.snow(r, 14, [(13, 66, 5, 3, 0.4), (3.4, 57.5, 2.5, 4, 0.6), (17, 58, 4.5, 4, 0), (8.5, 48, 5, 3, 0)])
    # On the ground, outside
    q = k.to(0, 0, 0)
    shapes.heap(q, "rubble", (-22, 58, 0, 92), lambda x, y: max(0, 6.4 - 0.42 * math.hypot(x + 3, y - 74)) if (x < -1.2 or y > D + 1.2) else 0, 2.6, 8, 0.5)
    shapes.heap(q, "rubble", (0, D + 1, 16, 90), lambda x, y: max(0, 5.4 - 0.42 * math.hypot(x + 3, y - 74)), 2.6, 9, 0.4)
    q.collide(-9, D + 1, 0, 3, D + 8, 3)
    for x, y, w, d in ((-10, 80, 10, 8), (-13, 70, 8, 7), (6, 84, 9, 7)):
        shapes.slab_piece(q, rng, "facade_old", x, y, 0.8, w, d, 1.4, 22)
    for _ in range(40):
        a, u = rng.uniform(math.pi * 0.2, math.pi * 1.1), rng.uniform(12, 26)
        shapes.chunk(q.ghost(), rng, "rubble", -2 + math.cos(a) * u, 74 + math.sin(a) * u, 0, rng.uniform(0.5, 2.2)) if (-2 + math.cos(a) * u < -2 or 74 + math.sin(a) * u > D + 2) else None
    antenna.snow(q, 15, [(-16, 84, 6, 5, 0), (12, 90, 7, 4, 0)])


def doors(k):
    for n, axis, line, c, w, h, leaf, swing, both in DOORS:
        x, y = (c, line) if axis == "x" else (line, c)
        r = k.to(x, y, P.level(n), 0 if axis == "x" else 90)
        out = axis == "x" and line in (0, D) or axis == "y" and line in (0, W)
        thick = 1.5 if out else 1.0
        # The outer skin is 1 beyond the line, the inner one 0.5 within
        d = -0.25 if line == 0 and axis == "x" or line == W and axis == "y" else 0.25 if out else 0
        r = r.to(0, d, 0)
        if leaf:
            parts.doorway(r, w, h, thick, leaf, swing, "steel_grey" if out else "steel_white", both)
        else:
            parts.frame(r, w, h, thick, "steel_white", t=0.4)
    for n, axis, line, c, w, h, sill, state in WINDOWS:
        if state >= 4:
            glazing(k.to(c, line, P.level(n) + sill), w, h, state, 1, 4 if state == 4 else 3, 1)


def walls(k):
    for n, name, x0, y0, x1, y1, wall, floor, ceiling, lamps in ROOMS:
        q = k.of(f"Central {name}")
        extra = {}
        if name == "Sala de equipos":
            extra = dict(ceiling_holes=[(0, HOLE[1], HOLE[0], D)], gaps={2: (34 - 26, 34), 3: (0, 26)})
        room(q, n, x0, y0, x1, y1, wall, floor, ceiling, lamps, name, **extra)


def build(k):
    props(k.store)
    b = k.to(*P.MAIN).of("Central Fachada")
    slabs(b.of("Central Losas"))
    outside(b)
    entrance(b)
    walls(b)
    doors(b.of("Central Puertas"))
    stairwell(b.of("Central Escaleras"))
    fire_stairs(b.of("Central Escalera de incendios"))
    roof(b.of("Central Azotea"))
    corner(b.of("Central Esquina caída"))
