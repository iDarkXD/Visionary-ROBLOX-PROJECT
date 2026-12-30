"""The front: three floors of arches between half columns, each with its order, and the attic with the masts of the awning."""

import math

import numpy as np

import plan as P
import ring
import rocks

R = P.OUT
W = R * math.radians(P.STEP)  # Of a bay, at the front.
HALF = 5.0
SPRING = (11.6, 13.2, 13.2)
WEAR = ("", "_old", "_worn", "_burnt")
WALLS, TRIMS = ("ashlar", "ashlar_old", "ashlar_worn", "ashlar_burnt"), ("trav", "trav_old", "trav_worn", "trav_burnt")


def half_lathe(p, mat, x, y, profile, sides=9, wide=100):
    """A turned piece of which only the outer half is seen."""
    p.lathe(mat, x, y, profile, sides, -wide, 2 * wide)


def column(p, mat, y, foot, top, order, r=1.5):
    """A half column on the front, from its foot to its capital."""
    x = R + 0.05
    p.box(mat, R - 0.4, y - r - 0.55, foot, R + r + 0.55, y + r + 0.55, foot + 0.8, solid=False)
    half_lathe(p, mat, x, y, [(r + 0.45, foot + 0.8), (r + 0.55, foot + 1.05), (r + 0.45, foot + 1.35), (r + 0.12, foot + 1.5), (r + 0.3, foot + 1.75), (r, foot + 2.0)])
    high = {0: 1.5, 1: 1.7, 2: 2.9}[order]
    neck = top - high
    half_lathe(p, mat, x, y, [(r, foot + 2.0), (r * 0.985, (foot + neck) / 2), (r * 0.86, neck)], 10)
    s = r * 0.86
    if order == 0:
        half_lathe(p, mat, x, y, [(s, neck), (s + 0.16, neck + 0.12), (s, neck + 0.3), (s, neck + 0.6), (s + 0.55, neck + 1.0)])
    elif order == 1:
        half_lathe(p, mat, x, y, [(s, neck), (s + 0.14, neck + 0.15), (s + 0.05, neck + 0.5), (s + 0.4, neck + 1.0)])
        for e in (-1, 1):  # The two scrolls.
            p.rod(mat, (R + 0.2, y + e * (s + 0.35), neck + 0.62), (R + s + 0.55, y + e * (s + 0.35), neck + 0.62), 0.55, sides=9)
    else:
        half_lathe(p, mat, x, y, [(s, neck), (s + 0.14, neck + 0.12), (s + 0.05, neck + 0.3), (s + 0.15, neck + 1.6), (s + 0.75, neck + 2.3)])
        for row, (z, out, h) in enumerate(((0.25, 0.34, 1.1), (1.05, 0.5, 1.2))):
            for i in range(5 + row):  # Two crowns of leaves.
                a = math.radians(-80 + 160 * (i + (0.5 if row else 0.5)) / (5 + row))
                c = np.array([math.cos(a), math.sin(a)])
                t = np.array([-c[1], c[0]])
                foot_ = np.array([x, y]) + c * (s + 0.05)
                tip = np.array([x, y]) + c * (s + out + 0.35)
                b = neck + z
                pts = [(*(foot_ - t * 0.42), b), (*(foot_ + t * 0.42), b), (*(foot_ + c * 0.22 + t * 0.36), b + h * 0.75), (*(foot_ + c * 0.22 - t * 0.36), b + h * 0.75), (*tip, b + h * 0.8)]
                p.mesh(mat, pts, [(0, 1, 2, 3), (3, 2, 4), (4, 2, 3)])
    p.box(mat, R - 0.4, y - r - 0.6, top - 0.5, R + r + 0.6, y + r + 0.6, top, solid=False)
    p.collide(R - 0.2, y - r, foot, R + r, y + r, top)


def entablature(p, mat, y0, y1, z0, z1, n=2):
    """From the capitals to the floor above: architrave, frieze and cornice."""
    h = z1 - z0
    a, b, c = z0 + h * 0.32, z0 + h * 0.62, z0 + h * 0.78
    p.sweep(mat, [(R - 0.5, z0), (R + 1.55, z0), (R + 1.55, z0 + h * 0.16), (R + 1.7, z0 + h * 0.16), (R + 1.7, a), (R + 1.45, a), (R + 1.45, b), (R + 1.75, b), (R + 2.0, c), (R + 2.75, c), (R + 2.95, z1 - 0.35), (R + 2.95, z1), (R - 0.5, z1)], y0, y1, n)


def bay(store, floor, wear):
    name = f"Fachada {floor + 1}{WEAR[wear]}"
    p = ring.prop(store, name, R)
    wall, trim = WALLS[wear], TRIMS[wear]
    h, s = P.STOREY, SPRING[floor]
    y0, y1 = -W / 2, W / 2
    p.arch(wall, P.FRONT, R, y0, y1, 0, h, 0, HALF, s, 8, trim)
    p.archivolt(trim, R, 1, 0, HALF, s)
    for e in (-1, 1):  # What the arch rests on.
        a, b = sorted((e * (HALF - 0.12), e * (W / 2 - 1.7)))
        p.box(trim, P.FRONT - 0.15, a, s - 0.9, R + 0.55, b, s, 0.12, solid=False)
    p.mesh(trim, [(R + x, y, z) for x in (0, 0.75) for y, z in ((-0.55, s + HALF - 0.2), (0.55, s + HALF - 0.2), (0.85, s + HALF + 1.75), (-0.85, s + HALF + 1.75))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    top = 21
    if floor == 0:
        column(p, trim, y0, 0, top, 0)
        p.sweep(trim, [(R - 0.3, 0), (R + 0.35, 0), (R + 0.35, 1.6), (R, 1.9), (R - 0.3, 1.9)], y0, -HALF, 1)
        p.sweep(trim, [(R - 0.3, 0), (R + 0.35, 0), (R + 0.35, 1.6), (R, 1.9), (R - 0.3, 1.9)], HALF, y1, 1)
    else:
        p.box(trim, R - 0.5, y0 - 2.35, 0, R + 2.3, y0 + 2.35, 0.7, 0.1, solid=False)  # The pedestal of the column.
        p.box(trim, R - 0.5, y0 - 2.05, 0.7, R + 2.0, y0 + 2.05, 3.9, solid=False)
        p.box(trim, R - 0.5, y0 - 2.35, 3.9, R + 2.3, y0 + 2.35, 4.5, 0.12, solid=False)
        column(p, trim, y0, 4.5, top, floor)
        p.box(wall, R - 2.6, -HALF, 0, R - 1.2, HALF, 3.5)  # The sill of the arch.
        p.box(trim, R - 2.85, -HALF, 3.5, R - 0.95, HALF, 4.0, 0.12)
    entablature(p, trim, y0, y1, top, h)


def attic(store, wear, window):
    p = ring.prop(store, f"Ático{WEAR[wear]}{' ventana' if window else ''}", R)
    wall, trim = WALLS[wear], TRIMS[wear]
    y0, y1, h, x0 = -W / 2, W / 2, P.ATTIC, R - 3.6
    if window:
        a, b, c, d = -2.1, 2.1, 6.2, 10.8
        for m in ((y0, a, 0, h), (b, y1, 0, h), (a, b, 0, c), (a, b, d, h)):
            p.box(wall, x0, m[0], m[2], R, m[1], m[3])
        for m in ((a - 0.7, a, c - 0.7, d + 0.7), (b, b + 0.7, c - 0.7, d + 0.7), (a, b, c - 0.7, c), (a, b, d, d + 0.7)):
            p.box(trim, R - 0.2, m[0], m[2], R + 0.35, m[1], m[3], solid=False)
    else:
        p.box(wall, x0, y0, 0, R, y1, h)
        for q in ((-2.6, 2.6, 5.4, 11.4), (-2.0, 2.0, 6.0, 10.8)):  # A plain panel instead: there were bronze shields.
            p.box(trim, R - 0.2, q[0], q[2], R + (0.3 if q[0] < -2.2 else 0.5), q[1], q[3], solid=False)
    p.box(trim, R - 0.3, y0 - 1.5, 0, R + 0.95, y0 + 1.5, 1.6, solid=False)
    p.box(trim, R - 0.3, y0 - 1.15, 1.6, R + 0.6, y0 + 1.15, 18.2, solid=False)
    p.box(trim, R - 0.3, y0 - 1.5, 18.2, R + 0.95, y0 + 1.5, 19.4, 0.12, solid=False)
    p.sweep(trim, [(R - 0.3, 0), (R + 0.5, 0), (R + 0.5, 0.9), (R, 1.2), (R - 0.3, 1.2)], y0, y1, 2)
    for y in (-W / 4, W / 4, 0):  # What the masts stand on.
        p.prism(trim, [(R - 0.2, 14.8), (R + 1.0, 14.8), (R + 2.2, 15.6), (R + 2.2, 16.4), (R - 0.2, 16.4)], "y", y - 0.75, y + 0.75)
    p.sweep(trim, [(x0 - 0.3, 19.4), (R + 0.8, 19.4), (R + 1.0, 20.1), (R + 2.5, 20.1), (R + 2.75, 21.5), (R + 2.75, h), (x0 - 0.3, h)], y0, y1, 2)
    p.sweep(trim, [(x0 - 0.5, h - 0.01), (R + 0.6, h - 0.01), (R + 0.6, h + 0.5), (x0 - 0.5, h + 0.5)], y0, y1, 2)


def props(store):
    for floor in range(3):
        for wear in range(4):
            bay(store, floor, wear)
    for wear in range(4):
        for window in (False, True):
            attic(store, wear, window)
    for floor in range(3):  # The column that ends a row of bays.
        p = ring.prop(store, f"Columna {floor + 1}", R)
        if floor:
            p.box("trav_old", R - 0.5, -2.35, 0, R + 2.3, 2.35, 0.7, 0.1, solid=False)
            p.box("trav_old", R - 0.5, -2.05, 0.7, R + 2.0, 2.05, 3.9, solid=False)
            p.box("trav_old", R - 0.5, -2.35, 3.9, R + 2.3, 2.35, 4.5, 0.12, solid=False)
        column(p, "trav_old", 0, 4.5 if floor else 0, 21, floor)
        entablature(p, "trav_old", -2.6, 2.6, 21, P.STOREY)
    for floor in range(2):  # Arches that were walled up to hold what is over them.
        p = ring.prop(store, f"Arco tapiado {floor + 1}", R)
        s = SPRING[floor]
        arc = [(HALF * math.cos(math.pi * i / 8), s + HALF * math.sin(math.pi * i / 8)) for i in range(9)]
        z = 0 if floor == 0 else 4
        pts = [(-HALF, z), (HALF, z), *arc]
        p.mesh("brick_old", [(R - 0.9, *q) for q in pts], [tuple(range(len(pts)))])
        p.mesh("brick_old", [(P.FRONT + 0.9, *q) for q in pts], [tuple(range(len(pts)))[::-1]])
        p.collide(P.FRONT + 0.9, -HALF, z, R - 0.9, HALF, s + HALF)


NUMERALS = ((50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))


def roman(n):
    out = ""
    for value, sign in NUMERALS:
        while n >= value:
            out, n = out + sign, n - value
    return out


def wears(bay_, floor, rng):
    n = P.near_blast(bay_)
    if P.burnt(bay_) and rng.random() < 0.72 or n > 0.75 and rng.random() < 0.35:
        return 3
    return int(np.clip(rng.normal(1.0 + 0.9 * n, 0.65), 0, 2) + 0.35)


def ragged(k, rng, bay_, z, sector, y0=-W / 2, y1=W / 2):
    """The courses that are left over a floor that lost what it had on top: more of them beside what still stands."""
    def high(y):  # As far from a side where the next floor stands, as low.
        out = 0
        for e, edge in ((-1, y0), (1, y1)):
            for i in (1, 2):
                if P.left(bay_ + e * i) > P.left(bay_):
                    d = abs(y - edge) + (i - 1) * W
                    out = max(out, 17 - 1.35 * d)
                    break
        return out

    sooty = P.burnt(bay_)
    q = ring.ring(k, R, P.angle(bay_), sector)
    y = y0 + 0.2
    while y < y1 - 0.8:
        w = min(rng.uniform(1.6, 3.4), y1 - y - 0.1)
        rows = max(rng.integers(0, 4) if rng.random() < 0.8 else 0, int(high(y + w / 2) / 1.5 + rng.uniform(-1.5, 1.5)))
        x0, x1 = P.FRONT + rng.uniform(0, 0.8), R - rng.uniform(0, 0.6)
        for i in range(rows):
            d = rng.uniform(0, 0.5, 4)
            q.box(("ashlar_burnt", "trav_burnt", "core")[rng.integers(3)] if sooty else ("ashlar_worn", "trav_worn", "core")[rng.integers(3)], x0 + d[0], y + d[1] * 0.4, z + i * 1.5, x1 - d[2], y + w - d[3] * 0.4, z + (i + 1) * 1.5, 0.22, solid=False)
        q.collide(x0, y, z, x1, y + w, z + rows * 1.5)
        y += w


def build(k):
    props(k.store)
    rng = np.random.default_rng(11)
    number = 0
    for b in range(P.BAYS):
        sector = f"Fachada {b // 10 + 1:02d}"
        q = k.of(sector)
        left = P.left(b)
        for floor in range(min(3, left)):
            ring.place(q, f"Fachada {floor + 1}{WEAR[wears(b, floor, rng)]}", R, P.angle(b), P.FLOOR + floor * P.STOREY)
        if left == 4:
            ring.place(q, f"Ático{WEAR[wears(b, 3, rng)]}{' ventana' if b % 2 else ''}", R, P.angle(b), P.FLOOR + 3 * P.STOREY)
        for floor in range(min(3, left)):
            if P.left(b + 1) <= floor:
                ring.place(q, f"Columna {floor + 1}", R, P.angle(b + 0.5), P.FLOOR + floor * P.STOREY)
        if 0 < left < 4:
            ragged(k, rng, b, P.FLOOR + left * P.STOREY, sector)
        if b in (21, 33):
            for floor in range(min(2, left)):
                ring.place(q, f"Arco tapiado {floor + 1}", R, P.angle(b), P.FLOOR + floor * P.STOREY)
        if b % 20:  # As in Rome, each public arch has its number; the four of the axes have none.
            number += 1
            if left:
                r = ring.ring(k, R, P.angle(b), sector).straight(R + 1.47, 0, P.FLOOR + 22.75, 90)
                r.text("bronze_dark", roman(77 - number), 0, 0, 0, 1.75, font="TIMES", deep=0.05)
    stumps(k, rng)


def stumps(k, rng):
    """What stands of the piers where the front fell."""
    for b in range(P.BAYS):
        if P.left(b):
            continue
        q = ring.ring(k, R, P.angle(b - 0.5), f"Fachada {b // 10 + 1:02d}")
        w = W / 2 - HALF
        high = [2.4, 6.2, 3.2, 9.5, 4.6, 1.8, 7.4, 3.0, 11.2][b % 9]
        z = P.FLOOR
        while z < P.FLOOR + high:
            h = 1.55
            a = rng.uniform(0, 0.35, 4)
            q.box(("ashlar_worn", "ashlar_old", "trav_worn")[rng.integers(3)], P.FRONT + a[0], -w + a[1], z, R - a[2], w - a[3], z + h, 0.15, solid=False)
            z += h
        q.collide(P.FRONT, -w, P.FLOOR, R, w, z)
        q.lathe("trav_worn", R + 0.05, 0, [(1.95, P.FLOOR), (2.05, P.FLOOR + 0.8), (1.6, P.FLOOR + 1.2), (1.5, P.FLOOR + 1.6 + high * 0.35), (0.0, P.FLOOR + 1.9 + high * 0.4)], 9, -100, 200)
        rocks.put(q, "core", rocks.chip(rng, (4.2, 5.2, 2.4)), (211.5, 0, z), rocks.yaw(rng, 0.1))
