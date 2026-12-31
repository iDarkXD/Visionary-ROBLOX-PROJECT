"""Round towers of twelve sides that one can climb inside, from floor to floor by a ladder. Of the castle and of the fair."""

import math

import neon as N
import parts
import shapes

SIDES = 12
STEP = 360 / SIDES


def half(r):
    return r * math.tan(math.pi / SIDES)


def turret(k, r, floors, high, skin="limestone", inner="limestone_old", doors=(), windows=(), hatch=8, floor="floor_wood", trim=None, thick=1.0, ladder=True):
    """k: the frame of its middle, on the ground. floors: heights of the floors over the ground one. high: of the wall.
    doors, windows: (side, floor height, width, height[, sill])."""
    h = half(r)
    for i in range(SIDES):
        c = k.to(0, 0, 0, i * STEP)
        holes = []
        for q in (*doors, *windows):
            if q[0] % SIDES == i:
                z = q[1] + (q[4] if len(q) > 4 else 0)
                holes.append((h - q[2] / 2, h + q[2] / 2, z, z + q[3]))
        c.wall(skin, (r, -h), (r, h), -0.6, high, thick, holes)
        g = c.ghost()
        for a, b, z0, z1 in holes:
            for y in (a - h, b - h):
                g.box(trim or inner, r - 0.75, y - 0.35, z0, r + 0.8, y + 0.35, z1 + 0.35)
            g.box(trim or inner, r - 0.75, a - h - 0.35, z1, r + 0.8, b - h + 0.35, z1 + 0.5)
        for z in [0, *floors]:
            deck(c, r - thick / 2, z, floor if z else "limestone_dark", z > 0 and (i - hatch + 1) % SIDES <= 2 if r < 7 else z > 0 and i == hatch)
    if ladder and floors:
        c = k.to(0, 0, 0, hatch * STEP)
        parts.ladder(c, r - 1.6, 0, 0, floors[-1], -90)


def deck(c, r, z, mat, hole):
    """A slice of a floor."""
    if hole:
        return
    h = half(r)
    c.ghost().prism(mat, [(0, 0), (r, -h), (r, h)], "z", z - 0.8, z)
    c.collide(0, -h * 0.5, z - 0.8, r * 0.5, h * 0.5, z)
    c.collide(r * 0.5, -h * 0.98, z - 0.8, r, h * 0.98, z)


def crown(k, r, z, mat="limestone", out=1.6, wall=3.4, solid=True):
    """Battlements on a round wall."""
    for i in range(SIDES):
        c = (k if solid else k.ghost()).to(0, 0, z, i * STEP)
        h = half(r + out)
        g = c.ghost()
        g.hexa(mat, [(r, -half(r), -2.4), (r + 0.6, -half(r + 0.6), -2.4), (r + 0.6, half(r + 0.6), -2.4), (r, half(r), -2.4)], [(r - 0.4, -half(r), 0), (r + out, -h, 0), (r + out, h, 0), (r - 0.4, half(r), 0)])
        c.box(mat, r + out - 1.1, -h, 0, r + out, h, wall * 0.45)
        g.box(mat, r + out - 1.1, -h * 0.5, wall * 0.45, r + out, h * 0.5, wall)


def cone(k, r, z, high, mat, sweep=360, start=0, ball=True, ribs="rusty"):
    g = k.ghost()
    g.lathe(mat, 0, 0, [(r, z), (r * 0.52, z + high * 0.42), (0.25, z + high)], SIDES, start, sweep)
    g.lathe("wood_dark", 0, 0, [(0.2, z + high - 0.6), (r * 0.52 - 0.3, z + high * 0.42 - 0.2), (r - 0.4, z)], SIDES, start, sweep)
    g.lathe(mat, 0, 0, [(r - 0.6, z - 0.9), (r + 0.1, z - 0.9), (r + 0.1, z)], SIDES)
    if sweep < 360:
        for i in range(0, SIDES):
            a = math.radians(start + 15 + i * STEP)
            c, s = math.cos(a), math.sin(a)
            g.beam(ribs, (r * c * 0.97, r * s * 0.97, z), (r * 0.51 * c, r * 0.51 * s, z + high * 0.42), 0.35, 0.5)
            g.beam(ribs, (r * 0.51 * c, r * 0.51 * s, z + high * 0.42), (0, 0, z + high), 0.3, 0.4)
    k.collide(-r * 0.6, -r * 0.6, z + 0.5, r * 0.6, r * 0.6, z + high * 0.3)
    if ball:
        g.rod("gold_old", (0, 0, z + high - 0.6), (0, 0, z + high + 5), 0.22, sides=6)
        g.ball("gold", 0, 0, z + high + 1, 0.9, 8, 6)
        g.prism("cloth_pink" if ball is True else ball, [(0.2, z + high + 4.8), (5, z + high + 3.8), (0.2, z + high + 2.8)], "y", -0.05, 0.05)
        g.prism("cloth_pink" if ball is True else ball, [(0.2, z + high + 2.8), (5, z + high + 3.8), (0.2, z + high + 4.8)], "y", 0.05, 0.06)
