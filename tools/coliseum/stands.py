"""What is around the field: the wall of the sand, the two stands with their stairs, the walk between them, and the colonnade over all."""

import math

import numpy as np

import arena
import kit
import plan as P
import ring
import rocks

GATES = {79, 0, 1, 39, 40, 41}  # Bays where the gates of the fighters take the place of the first rows,
BOXES = {19, 20, 21, 59, 60, 61}  # and where the boxes do.
SEATS = ("seat", "seat", "seat_old", "seat_old", "seat_pale", "seat_worn")


def width(r):
    return r * math.radians(P.STEP)


def props(store):
    R, w = P.FIELD, width(P.FIELD) / 2
    for i, panel in enumerate(("panel_red", "marble_dark")):
        p = ring.prop(store, f"Muro de la arena {i + 1}", R)
        p.box("ashlar_old", R, -w, -4, P.PODIUM, w, P.TERRACE)
        p.sweep("trav_old", [(R - 0.55, -2), (R + 0.2, -2), (R + 0.2, 2.2), (R - 0.15, 2.2), (R - 0.55, 1.6)], -w, w)
        p.sweep("trav_old", [(R - 0.2, 10.4), (R + 0.2, 10.4), (R + 0.2, 12), (R - 0.9, 12), (R - 0.9, 11.4), (R - 0.45, 11.0)], -w, w)
        p.box("trav", R - 0.5, -w - 0.7, 1.6, R + 0.2, -w + 0.7, 11.2, 0.1, solid=False)
        p.box(panel, R - 0.12, -w + 1.5, 3.2, R + 0.2, w - 1.5, 9.4, solid=False)
        for a, b, c, d in ((-w + 1.1, w - 1.1, 2.8, 3.2), (-w + 1.1, w - 1.1, 9.4, 9.8), (-w + 1.1, -w + 1.5, 3.2, 9.4), (w - 1.5, w - 1.1, 3.2, 9.4)):
            p.box("trav", R - 0.28, a, c, R + 0.2, b, d, solid=False)
        p.box("paving", P.PODIUM - 0.5, -w, P.TERRACE - 1, P.LOWER + 0.2, w, P.TERRACE)
    p = ring.prop(store, "Pretil de la arena", R)
    p.box("trav_old", R + 0.1, -w, P.TERRACE, R + 1.4, w, P.TERRACE + 2.3)
    p.box("trav", R - 0.15, -w, P.TERRACE + 2.3, R + 1.65, w, P.TERRACE + 2.7, 0.12)
    p = ring.prop(store, "Vidrio de la arena", R)  # For nobody to jump, or shoot, from the seats to the sand.
    z0, z1 = P.TERRACE + 2.7, P.TERRACE + 9.5
    p.box("steel_frame", R + 0.45, -w - 0.22, z0, R + 1.05, -w + 0.22, z1 + 0.2, solid=False)
    p.box("steel_frame", R + 0.5, -w, z1 - 0.15, R + 1.0, w, z1 + 0.15, solid=False)
    p.box("steel_frame", R + 0.5, -w, z0, R + 1.0, w, z0 + 0.3, solid=False)
    p.box("glass_clear", R + 0.68, -w + 0.2, z0 + 0.3, R + 0.82, w - 0.2, z1 - 0.15, solid=False)
    p.collide(R + 0.5, -w, z0, R + 1.0, w, P.SHIELD)  # What is over the glass is not seen: nobody jumps over it.

    rng = np.random.default_rng(13)
    for name in ("Vidrio roto 1", "Vidrio roto 2", "Vidrio barrotes", "Vidrio chapas"):  # What broke, and how they closed it again.
        p = ring.prop(store, name, R)
        p.box("rusty", R + 0.45, -w - 0.22, z0, R + 1.05, -w + 0.22, z1 + 0.2, solid=False)
        p.box("rusty", R + 0.5, -w, z0, R + 1.0, w, z0 + 0.3, solid=False)
        p.collide(R + 0.5, -w, z0, R + 1.0, w, P.SHIELD)
        if "roto" in name:  # A pane with its upper edge in teeth
            n = 9
            line = [(-w + 0.2 + (2 * w - 0.4) * i / n, z0 + (3.9 + rng.uniform(-1.6, 2.4) if 0 < i < n else 5.6)) for i in range(n + 1)]
            p.prism("glass_clear", [(-w + 0.2, z0 + 0.3), (w - 0.2, z0 + 0.3), *line[::-1]], "x", R + 0.68, R + 0.82)
        else:
            p.box("rusty", R + 0.5, -w, z1 - 0.15, R + 1.0, w, z1 + 0.15, solid=False)
            for i in range(1, 9):
                y = -w + 2 * w * i / 9
                p.rod("rusty", (R + 0.75, y, z0), (R + 0.75, y, z1), 0.09, sides=5)
            for h in (2.2, 4.6):
                p.rod("rusty", (R + 0.86, -w, z0 + h), (R + 0.86, w, z0 + h), 0.09, sides=5)
        if "chapas" in name:
            p.box("sheet_rust", R + 0.92, -w + 0.4, z0 + 0.2, R + 1.02, -0.6, z0 + 3.0, solid=False)
            p.box("sheet_zinc", R + 0.94, -1.0, z0 + 0.1, R + 1.04, 2.6, z0 + 2.3, solid=False)

    R, w = P.UPPER, width(P.UPPER) / 2
    for name, door in (("Muro de las gradas", False), ("Muro de las gradas puerta", True)):
        p = ring.prop(store, name, R)
        h0, h1 = P.WALK_Z, P.BALTEUS
        if door:
            p.arch("ashlar_old", R, R + 2.5, -w, w, h0, h1, 0, 3.0, h0 + 4.6, 8, "trav_old")
            p.archivolt("trav", R, -1, 0, 3.0, h0 + 4.6, 0.8, 0.28)
            for e in (-1, 1):
                a, b = sorted((e * 2.95, e * 4.1))
                p.box("trav", R - 0.3, a, h0, R + 0.2, b, h0 + 4.6, 0.08, solid=False)
        else:
            p.box("ashlar_old", R, -w, h0, R + 2.5, w, h1)
            p.box("marble", R - 0.1, -w + 1.6, h0 + 2.2, R + 0.2, w - 1.6, h0 + 7.6, solid=False)
            for a, b, c, d in ((-w + 1.2, w - 1.2, 1.8, 2.2), (-w + 1.2, w - 1.2, 7.6, 8.0), (-w + 1.2, -w + 1.6, 2.2, 7.6), (w - 1.6, w - 1.2, 2.2, 7.6)):
                p.box("trav", R - 0.26, a, h0 + c, R + 0.2, b, h0 + d, solid=False)
        p.box("trav", R - 0.45, -w - 0.65, h0, R + 0.2, -w + 0.65, h1 - 0.9, 0.1, solid=False)
        p.sweep("trav_old", [(R - 0.5, h1 - 0.9), (R + 0.3, h1 - 0.9), (R + 0.3, h1), (R - 0.85, h1), (R - 0.85, h1 - 0.45)], -w, w)
    p = ring.prop(store, "Pretil de las gradas", R)
    p.box("trav_old", R - 0.3, -w, P.BALTEUS, R + 0.7, w, P.BALTEUS + 2.4)
    p.box("trav", R - 0.5, -w, P.BALTEUS + 2.4, R + 0.9, w, P.BALTEUS + 2.8, 0.1)

    R = 197
    p = ring.prop(store, "Columna alta", R)
    z0, z1 = P.TOP_Z, P.TOP_Z + 20
    p.box("trav_old", R - 1.35, -1.35, z0, R + 1.35, 1.35, z0 + 0.7, 0.08, solid=False)
    p.lathe("trav_old", R, 0, [(1.3, z0 + 0.7), (1.35, z0 + 1.0), (1.05, z0 + 1.3), (1.0, z0 + 1.6), (0.98, z0 + 8), (0.84, z1 - 2)], 11)
    p.lathe("trav", R, 0, [(0.84, z1 - 2), (0.98, z1 - 1.85), (0.88, z1 - 1.6), (1.0, z1 - 0.9), (1.35, z1 - 0.5)], 11)
    p.box("trav", R - 1.4, -1.4, z1 - 0.5, R + 1.4, 1.4, z1, 0.08, solid=False)
    p.collide(R - 0.95, -0.95, z0, R + 0.95, 0.95, z1)
    for i, high in enumerate((9.5, 5.2)):
        p = ring.prop(store, f"Columna alta rota {i + 1}", R)
        p.box("trav_worn", R - 1.35, -1.35, z0, R + 1.35, 1.35, z0 + 0.7, 0.08, solid=False)
        p.lathe("trav_worn", R, 0, [(1.3, z0 + 0.7), (1.35, z0 + 1.0), (1.05, z0 + 1.3), (1.0, z0 + 1.6), (0.99, z0 + 1.7)], 11)
        arena.stub(p, rng, R, 0, 0.99, 0.94, z0 + 1.7, z0 + high, 11)
        p.collide(R - 0.95, -0.95, z0, R + 0.95, 0.95, z0 + high)
    p = ring.prop(store, "Techo roto", R)  # Its tiles fell, and some of its beams.
    w = width(R) / 2
    p.sweep("trav_worn", [(R - 1.15, z1), (R + 1.15, z1), (R + 1.15, z1 + 3), (R - 1.8, z1 + 3), (R - 1.8, z1 + 2.3), (R - 1.3, z1 + 1.9), (R - 1.3, z1 + 1.1), (R - 1.15, z1 + 1.1)], -w, w)
    p.collide(R - 1.2, -w, z1, R + 1.2, w, z1 + 3)
    for y in (-w * 0.75, w * 0.25, w * 0.75):
        p.beam("soot_solid", (R - 3.6, y, z1 + 2.7), (P.OUT - 3.4, y, z1 + 10.4), 0.55, 0.9)
    p.beam("wood_beam", (P.OUT - 5.2, -w, z1 + 8.6), (P.OUT - 5.2, w, z1 + 8.6), 0.8, 1.1)
    p.beam("wood_plank", (R + 2.0, -w * 0.9, z1 + 6.0), (R + 3.4, w * 0.9, z1 + 6.9), 1.2, 0.2)
    p = ring.prop(store, "Techo alto", R)
    w = width(R) / 2
    z = z1
    p.sweep("trav_old", [(R - 1.15, z), (R + 1.15, z), (R + 1.15, z + 3), (R - 1.8, z + 3), (R - 1.8, z + 2.3), (R - 1.3, z + 1.9), (R - 1.3, z + 1.1), (R - 1.15, z + 1.1)], -w, w)
    p.collide(R - 1.2, -w, z, R + 1.2, w, z + 3)
    a, b = (R - 3.6, z + 2.7), (P.OUT - 3.7, z + 10.2)  # The slope of the roof, up to the attic.
    d = np.array(b) - a
    n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    for y in (-w * 0.75, -w * 0.25, w * 0.25, w * 0.75):
        p.beam("wood_beam", (a[0], y, a[1]), (b[0], y, b[1]), 0.55, 0.9)
    up = lambda q, h: (q[0] + n[0] * h, q[1] + n[1] * h)
    p.sweep("wood_plank", [up(a, 0.45), up(b, 0.45), up(b, 0.65), up(a, 0.65)], -w, w)
    c = (a[0] - 0.5, a[1] - 0.25)
    p.sweep("tile_roof", [up(c, 0.65), up(b, 0.65), up(b, 1.1), up(c, 1.1)], -w, w)
    count = 8
    for i in range(count):  # The round tiles over the joints.
        y = -w + (i + 0.5) * 2 * w / count
        s, e = up(c, 1.05), up(b, 1.05)
        p.rod("tile_roof", (s[0], y, s[1]), (e[0], y, e[1]), 0.34, sides=6)
    p.beam("wood_beam", (P.OUT - 5.2, -w, z + 8.6), (P.OUT - 5.2, w, z + 8.6), 0.8, 1.1)
    p.collide(R - 1.8, -w, z + 3, P.OUT - 3.6, w, z + 11)


def row(k, rng, b, r0, z, deep, aisle, zone, wear):
    """A row of seats of a bay, with its top at z."""
    q = ring.ring(k, r0, P.angle(b), zone)
    w = width(r0) / 2
    q.box("tread", r0, -w, z - P.RISE - 0.3, r0 + deep, w, z - 0.1, solid=False)  # Lower than the row before it: no slit between them.
    q.collide(r0, -w, z - P.RISE, r0 + deep, w, z)
    wear, sooty = 0.5 + 0.5 * wear, P.burnt(b)
    pick = lambda: "seat_burnt" if sooty and rng.random() < 0.65 else SEATS[min(len(SEATS) - 1, int(rng.integers(len(SEATS)) + wear * 3))]
    if aisle:
        cuts = [(-w, -2.05), (2.05, w)]
        q.box("trav_worn", r0 - 0.05, -2, z - 0.6, r0 + 2, 2, z, 0.08, solid=False)
        q.box("trav_worn", r0 - 2, -2, z - P.RISE - 0.05, r0 + 0.1, 2, z - P.RISE / 2, 0.08)
    else:
        m = rng.uniform(-0.8, 0.8)
        cuts = [(-w, m), (m, w)]
    for a, c in cuts:
        if wear > 0.45 and rng.random() < 0.3 * wear:  # A block that is gone: the rough bed, or a board in its place.
            if rng.random() < 0.55:
                q.box("core", r0 - 0.02, a, z - 0.7, r0 + 2.05, c, z - 0.35, solid=False)
            else:
                for i in range(3):
                    q.box("wood_grey", r0 - 0.3 + i * 0.78, a + 0.1, z - 0.12, r0 + 0.42 + i * 0.78, c - 0.1, z + 0.06, 0.04, solid=False)
                q.box("core", r0 - 0.02, a, z - 0.7, r0 + 2.05, c, z - 0.12, solid=False)
            continue
        s = rng.uniform(0, 0.05)
        q.box(pick(), r0 - 0.42 + s, a + 0.035, z - 0.62, r0 + 2.1, c - 0.035, z + rng.uniform(-0.02, 0.03), 0.1, solid=False)


def build(k):
    props(k.store)
    rng = np.random.default_rng(3)
    k = k.to(0, 0, P.FLOOR)
    for b in range(P.BAYS):
        n = b // 10 + 1
        th = P.angle(b)
        wear = P.near_blast(b)
        low, high = f"Gradas bajas {n:02d}", f"Gradas altas {n:02d}"
        gate, box = b in GATES, b in BOXES
        f = k.of(f"Muro de la arena {n:02d}")
        if not gate:
            ring.place(f, f"Muro de la arena {1 + b % 2}", P.FIELD, th)
            if not box:
                ring.place(f, "Pretil de la arena", P.FIELD, th)
                ring.place(f, ("Vidrio de la arena", "Vidrio de la arena", "Vidrio roto 1", "Vidrio roto 2", "Vidrio roto 1", "Vidrio barrotes", "Vidrio barrotes", "Vidrio chapas")[(b * 7 + b // 5) % 8], P.FIELD, th)
        for j in range(P.ROWS_LOW):
            if (gate or box) and j < 3:
                continue
            aisle = b in P.AISLES_LOW or b % 20 == 0 and j > 3
            row(k, rng, b, P.LOWER + j * P.DEEP, P.TERRACE + (j + 1) * P.RISE, P.DEEP, aisle, low, wear * 0.8)
        q = ring.ring(k, 155, th, low)
        w = width(155) / 2
        q.box("paving", P.WALK - 0.1, -w, P.WALK_Z - 1.2, P.UPPER + 0.2, w, P.WALK_Z)
        # The upper stands
        u = k.of(high)
        ring.place(u, "Muro de las gradas" + (" puerta" if b in P.CORRIDORS else ""), P.UPPER, th)
        if b in P.SIDE_STAIRS:
            climb(k, b, high)
        else:
            ring.place(u, "Pretil de las gradas", P.UPPER, th)
        q = ring.ring(k, P.UPPER, th, high)
        w = width(P.UPPER) / 2
        q.box("tread", P.UPPER, -w, P.BALTEUS - 2, P.UPPER + P.DEEP, w, P.BALTEUS)
        for j in range(1, P.ROWS_HIGH + 1):
            last = j == P.ROWS_HIGH
            row(k, rng, b, P.UPPER + j * P.DEEP, P.BALTEUS + j * P.RISE, 3 if last else P.DEEP, b in P.AISLES_HIGH, high, wear)
        # Over them
        if P.left(b) >= 4 and b in (4, 15, 16, 37, 48, 54, 55, 68, 74):
            ring.place(k.of(f"Galería alta {n:02d}"), "Techo roto", 197, th)
        elif P.left(b) >= 4:
            ring.place(k.of(f"Galería alta {n:02d}"), "Techo alto", 197, th)
        if P.left(b) >= 3 or P.left(b - 1) >= 3:
            ring.place(k.of(f"Galería alta {n:02d}"), "Columna alta" if min(P.left(b), P.left(b - 1)) >= 4 or b % 3 == 0 else f"Columna alta rota {1 + b % 2}", 197, th - P.STEP / 2)
    fallen(k, rng)


def climb(k, b, zone):
    """Steps from the walk to the first row of the upper stands, along their wall."""
    R = 158
    q = ring.ring(k, R, P.angle(b), zone)
    y0, z0 = -11.0, P.WALK_Z
    for i in range(10):
        q.box("trav_worn", 156.2, y0 + i * 1.3, z0, P.UPPER, y0 + (i + 1) * 1.3, z0 + i + 1, 0.06 if i else 0)
        q.box("ashlar_old", 155.5, y0 + i * 1.3, z0, 156.2, y0 + (i + 1) * 1.3, z0 + i + 3.2)
    y1 = y0 + 13
    w = R * math.radians(P.STEP) / 2
    q.box("trav_worn", 156.2, y1, z0, P.UPPER, y1 + 3.6, z0 + 10)
    q.box("ashlar_old", 155.5, y1, z0, 156.2, y1 + 4.2, z0 + 12.4)
    q.box("ashlar_old", 156.2, y1 + 3.6, z0, P.UPPER, y1 + 4.2, z0 + 12.4)
    # The parapet, with the gap by which one goes in: it goes a little into the next bay, that has its own.
    q.box("trav_old", P.UPPER - 0.3, -w, P.BALTEUS, P.UPPER + 0.7, y1 - 0.1, P.BALTEUS + 2.4)
    q.box("trav", P.UPPER - 0.5, -w, P.BALTEUS + 2.4, P.UPPER + 0.9, y1 - 0.1, P.BALTEUS + 2.8, 0.1)


def fallen(k, rng):
    """Where the front fell, what is left of the colonnade, and the fence that keeps people from the edge."""
    for b in range(P.BAYS):
        if P.left(b) >= 2:
            continue
        zone = f"Gradas altas {b // 10 + 1:02d}"
        q = ring.ring(k, 194, P.angle(b), zone)
        w = width(194) / 2
        z = P.TOP_Z
        for y in (-w, 0):
            q.rod("rusty", (194.2, y, z), (194.2, y, z + 4.2), 0.16, sides=6)
        for h in (1.6, 2.9, 4.1):
            q.rod("rusty", (194.2, -w, z + h), (194.2, w, z + h), 0.11, sides=5)
        for i in range(3):
            if rng.random() < 0.6:
                y = -w + (i + 0.5) * 2 * w / 3
                q.box("sheet_rust", 194.3, y - 2.2, z + 0.3, 194.45, y + 2.2, z + 3.8, solid=False)
        q.collide(194, -w, z, 194.5, w, z + 6)
        if rng.random() < 0.7:
            rocks.put(q, "ashlar_worn", rocks.chip(rng, (2.6, 3.4, 1.6)), (190.5, rng.uniform(-4, 4), z - 2 + 0.7), rocks.yaw(rng, 0.05), solid=True)
