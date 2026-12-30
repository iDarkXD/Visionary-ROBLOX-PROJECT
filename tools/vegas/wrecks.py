"""What burnt and rusted where it stopped: a car, and a bus that one can go through."""

import math

import numpy as np

import kit



def rim(p, x, y, z, r=0.85, wide=0.35, tyre=False):
    """A wheel, without its tyre in most cases."""
    e = 1 if y > 0 else -1
    p.rod("car_burnt", (x, y - e * wide, z), (x, y + e * wide, z), r, sides=12)
    p.rod("rusty", (x, y + e * wide, z), (x, y + e * (wide + 0.06), z), r * 0.6, sides=8)
    if tyre:
        n, a, b = 14, r * 0.9, r * 1.4
        pts = [(x + q * math.cos(2 * math.pi * i / n), y + s * wide * 1.2, z + q * math.sin(2 * math.pi * i / n)) for i in range(n) for q, s in ((a, -1), (b, -1), (b, 1), (a, 1))]
        p.mesh("tyre", pts, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * ((i + 1) % n) + (j + 1) % 4, 4 * ((i + 1) % n) + j) for i in range(n) for j in range(4)])


def car(p, body, rng, tyres=(False, False, True, False)):
    """A car along x, that looks to +x: 14.4 long, 6 wide, 4.7 high. It shoots over its bonnet; its cabin has no glass."""
    trim, w = "car_burnt", 3.0
    arch = lambda c, r: [(c - r * math.cos(math.pi * i / 6), 0.75 + r * math.sin(math.pi * i / 6)) for i in range(7)]
    side = [(-7.1, 0.75), *arch(-4.5, 1.25), *arch(4.5, 1.25), (7.1, 0.75), (7.25, 1.7), (7.0, 2.35), (2.4, 2.85), (-4.8, 2.95), (-7.1, 2.7)]
    for e in (-1, 1):
        a, b = sorted((e * w, e * (w - 0.28)))
        p.prism(body, side, "y", a, b)
        for x, t in ((-4.5, 0), (4.5, 1)):
            rim(p, x, e * (w - 0.45), 0.8, tyre=tyres[t * 2 + (e > 0)])
        p.box(trim, -4.0, e * w - 0.05, 2.1, -3.4, e * w + 0.05, 2.25, solid=False)
        p.box(trim, -0.6, e * w - 0.05, 2.1, 0.0, e * w + 0.05, 2.25, solid=False)
        # The posts of the cabin
        for x0, x1 in ((2.3, 0.9), (-1.0, -1.0), (-4.7, -3.6)):
            p.beam(body, (x0, e * (w - 0.2), 2.8), (x1, e * (w - 0.55), 4.5), 0.24)
    p.box(trim, -6.9, -w + 0.2, 0.7, 6.9, w - 0.2, 1.0, solid=False)
    p.box(body, 6.85, -w + 0.1, 0.8, 7.2, w - 0.1, 2.3, 0.08, solid=False)
    p.box(body, -7.1, -w + 0.1, 0.8, -6.8, w - 0.1, 2.65, 0.08, solid=False)
    p.box(trim, 7.15, -w - 0.05, 0.85, 7.5, w + 0.05, 1.35, 0.08, solid=False)
    p.box(trim, -7.45, -w - 0.05, 0.85, -7.05, w + 0.05, 1.35, 0.08, solid=False)
    for y in (-2.2, 2.2):
        p.rod(trim, (7.15, y, 1.85), (7.3, y, 1.85), 0.34, sides=8)
    p.box(trim, 2.2, -w + 0.2, 0.9, 2.45, w - 0.2, 2.85, solid=False)
    p.box(trim, -4.9, -w + 0.2, 0.9, -4.65, w - 0.2, 2.9, solid=False)
    d = rng.uniform(0.25, 0.7)  # The bonnet did not shut again.
    p.hexa(body, [(2.45, -w + 0.2, 2.7), (6.9, -w + 0.2, 2.25), (6.9, w - 0.2, 2.25), (2.45, w - 0.2, 2.7)], [(2.45, -w + 0.2, 2.86), (6.9, -w + 0.2, 2.4 + d), (6.9, w - 0.2, 2.4 + d * 0.4), (2.45, w - 0.2, 2.86)], solid=False)
    p.hexa(body, [(-7.0, -w + 0.2, 2.6), (-4.7, -w + 0.2, 2.8), (-4.7, w - 0.2, 2.8), (-7.0, w - 0.2, 2.6)], [(-7.0, -w + 0.2, 2.76), (-4.7, -w + 0.2, 2.96), (-4.7, w - 0.2, 2.96), (-7.0, w - 0.2, 2.76)], solid=False)
    s = rng.uniform(0.15, 0.35)  # The roof, sunk to one side.
    p.hexa(body, [(-3.8, -w + 0.4, 4.4), (1.1, -w + 0.4, 4.4), (1.1, w - 0.4, 4.4 - s), (-3.8, w - 0.4, 4.4)], [(-3.8, -w + 0.4, 4.65), (1.1, -w + 0.4, 4.62), (1.1, w - 0.4, 4.62 - s), (-3.8, w - 0.4, 4.65)], solid=False)
    for x in (-3.0, 0.3):
        for y in (-1.35, 1.35):  # The springs of the seats
            p.box(trim, x - 0.7, y - 0.9, 0.95, x + 0.7, y + 0.9, 1.7, 0.1, solid=False)
            p.beam(trim, (x - 0.6, y, 1.5), (x - 1.0, y, 3.4), 1.5, 0.25)
    p.rod(trim, (2.3, 1.35, 2.5), (1.5, 1.35, 2.75), 0.1, sides=5)
    p.rod(trim, (1.5, 1.35, 2.72), (1.42, 1.35, 2.78), 0.6, sides=10)
    p.collide(-7.2, -w, -0.5, 7.2, w, 2.75)
    p.collide(-4.0, -w + 0.3, 4.3, 1.4, w - 0.3, 4.65)
    for x0, x1 in ((0.9, 2.3), (-4.6, -3.6)):
        p.collide(x0, -w + 0.2, 2.75, x1, w - 0.2, 4.3) if x0 < 0 else None
    p.collide(-1.2, -w + 0.2, 2.75, -0.8, w - 0.2, 4.3)


def bus(p, rng):
    """A bus along x: 27 long, 8 wide, 9.6 high. One gets in by a door of each side, and shoots through its windows, that have no glass."""
    body, trim, half, w = "car_rust", "car_burnt", 13.5, 4.0
    floor, sill, head, top = 2.0, 4.6, 7.7, 9.0
    doors = {1: (8.6, 11.8), -1: (-11.8, -8.6)}  # That of +y is ahead, that of -y behind: turned half a turn, the same.
    for e in (-1, 1):
        a, b = sorted((e * w, e * (w - 0.3)))
        d0, d1 = doors[e]
        for x0, x1 in ((-half, d0), (d1, half)):
            cuts = [c for c in (-7.6, 7.6) if x0 < c - 1.7 and c + 1.7 < x1]  # Where the wheels are.
            x = x0
            for c in cuts:
                p.box(body, x, a, 0.9, c - 1.7, b, sill, solid=False)
                p.box(body, c - 1.7, a, 3.2, c + 1.7, b, sill, solid=False)
                x = c + 1.7
            p.box(body, x, a, 0.9, x1, b, sill, solid=False)
            p.collide(x0, a, -0.5, x1, b, sill)
            p.box(body, x0, a, head, x1, b, top, solid=False)
            p.collide(x0, a, head, x1, b, top)
            n = max(1, round((x1 - x0) / 3.4))
            for i in range(n + 1):  # The posts between the windows
                x = x0 + 0.2 + (x1 - x0 - 0.4) * i / n
                p.box(trim, x - 0.2, a + 0.02, sill, x + 0.2, b - 0.02, head)
        p.box(body, d0, a, head + 0.4, d1, b, top, solid=False)
        p.box(trim, d0 + 0.1, min(e * w, e * (w - 1.2)), 0, d1 - 0.1, max(e * w, e * (w - 1.2)), 1.1, 0.06)  # The step
        p.beam(trim, (d1 + 0.05, e * w, 1.4), (d1 + 1.9, e * (w + 1.9), 1.4), 0.1, 0.1)
        for c in (-7.6, 7.6):
            rim(p, c, e * (w - 0.5), 1.15, 1.15, 0.4, tyre=(c > 0) == (e > 0))
        p.box(trim, -half + 0.2, e * w - 0.06, 3.3, half - 0.2 if e < 0 else d0 - 0.1, e * w + 0.06, 3.5, solid=False) if e > 0 else p.box(trim, d1 + 0.1, e * w - 0.06, 3.3, half - 0.2, e * w + 0.06, 3.5, solid=False)
    # Floor: a bit less wide at each door, for its step
    p.box(trim, -half, -w + 1.2, 1.7, half, w - 1.2, floor)
    for e in (-1, 1):
        a, b = sorted((e * (w - 0.3), e * (w - 1.2)))
        d0, d1 = doors[e]
        p.box(trim, -half, a, 1.7, d0, b, floor)
        p.box(trim, d1, a, 1.7, half, b, floor)
    p.box(trim, -half + 0.5, -1.6, 0.3, half - 0.5, 1.6, 1.75, solid=False)
    p.collide(-half, -w + 1.2, -0.5, half, w - 1.2, 1.7)
    for x, e in ((half, 1), (-half, -1)):
        a, b = sorted((x, x - e * 0.3))
        p.box(body, a, -w + 0.3, 0.9, b, w - 0.3, sill, solid=False)
        p.collide(a, -w, -0.5, b, w, sill)
        p.box(body, a, -w + 0.3, head + 0.2, b, w - 0.3, top)
        for y in (-1.2, 1.2):
            p.box(trim, a + 0.02, y - 0.18, sill, b - 0.02, y + 0.18, head + 0.2)
        a, b = sorted((x, x + e * 0.4))
        p.box(trim, a, -w - 0.05, 0.9, b, w + 0.05, 1.7, 0.08, solid=False)
        for y in (-3, 3):
            p.rod(trim, (x, y, 2.6), (x + e * 0.12, y, 2.6), 0.42, sides=8)
    # The roof, that the fire bent
    n = 9
    pts = []
    for i in range(n + 1):
        x = -half + 2 * half * i / n
        sag = 0.0 if i in (0, n) else rng.uniform(0, 0.4)
        for y, z in ((-w, top), (-w + 0.8, top + 0.55 - sag), (0, top + 0.7 - sag * 1.3), (w - 0.8, top + 0.55 - sag), (w, top)):
            pts.append((x, y, z))
    faces = [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(n) for j in range(4)]
    p.mesh(body, pts, faces + [tuple(range(5))[::-1], tuple(range(n * 5, n * 5 + 5))] )
    p.mesh(trim, [(x, y, z - 0.06) for x, y, z in pts], [f[::-1] for f in faces])
    p.collide(-half, -w, top, half, w, top + 0.5)
    for x in (-6.2, -3.0, 0.2, 3.4, 6.4):  # What is left of the seats, at the other side of the doors.
        e = -1 if x > -1 else 1
        for y in (e * 2.9,):
            p.box(trim, x - 0.8, y - 0.75, floor, x + 0.8, y + 0.75, floor + 1.4, 0.1)
            p.beam(trim, (x - 0.7, y, floor + 1.2), (x - 1.0, y, floor + 3.6), 1.4, 0.25)
    p.rod("rusty", (half - 3.0, -2.2, floor), (half - 2.4, -2.2, floor + 2.0), 0.12, sides=5)
    p.rod("rusty", (half - 2.45, -2.2, floor + 1.95), (half - 2.35, -2.2, floor + 2.05), 0.85, sides=12)


def props(store):
    rng = np.random.default_rng(41)
    for i, (body, tyres) in enumerate((("car_rust", (False, False, True, False)), ("car_burnt", (False,) * 4), ("car_blue", (True, False, False, False)), ("car_white", (False, True, False, False)))):
        car(kit.prop(store, f"Wreck{i}"), body, rng, tyres)
    bus(kit.prop(store, "WreckBus"), rng)
