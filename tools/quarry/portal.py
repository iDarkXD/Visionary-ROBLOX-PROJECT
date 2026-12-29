"""The entrance of the mine: a front of concrete in the wall of the pit, with a timber porch, a gate and the first stretch of the gallery."""

import math

import numpy as np

import gear
import parts
import plan
from field import Way

HALF, HIGH = 7.0, 12.6  # Of the hole.


def arch(half, high, n=10, x=0.0):
    """The line of the hole, from its right foot to the left one."""
    spring = high - half * 0.8
    out = [(half, 0.0), (half, spring * 0.5)]
    for i in range(n + 1):
        a = math.pi * i / n
        out.append((math.cos(a) * half, spring + math.sin(a) * half * 0.8))
    return out + [(-half, spring * 0.5), (-half, 0.0)]


def ring(k, mat, x0, x1, half, high, face=None, inside=True):
    """The skin of a vault between two places, seen from inside."""
    line = arch(half, high)
    n = len(line)
    points = [(x, y, z) for x in (x0, x1) for y, z in line]
    faces = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    far = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(line, line[1:])])])
    uv = [[(x0, far[i]), (x0, far[i + 1]), (x1, far[i + 1]), (x1, far[i])] for i in range(n - 1)]
    if not inside:
        faces, uv = [f[::-1] for f in faces], [u[::-1] for u in uv]
    k.mesh(mat, points, faces, uv)


def front(k, mat, x, half, high, wide, top, look=1):
    """A flat wall with the hole in it. look: 1 if it is seen from +x."""
    line = arch(half, high)
    edge = []
    for y, z in line:  # Each point of the hole has one at the outer edge.
        t = math.atan2(z - high * 0.42, y)
        c, s = math.cos(t), math.sin(t)
        r = min(wide / max(abs(c), 1e-6), (top - high * 0.42) / s if s > 1e-6 else 1e9, (high * 0.42) / -s if s < -1e-6 else 1e9)
        edge.append((c * r, high * 0.42 + s * r))
    edge[0], edge[-1] = (wide, 0), (-wide, 0)
    points = [(x, y, z) for y, z in line] + [(x, y, z) for y, z in edge]
    n = len(line)
    faces = [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)]
    for e in (1, -1):  # The two upper corners.
        ids = [i for i in range(n - 1) if (abs(edge[i][0] - e * wide) < 1e-6) != (abs(edge[i + 1][0] - e * wide) < 1e-6)]
        for i in ids:
            points.append((x, e * wide, top))
            faces.append((n + i, len(points) - 1, n + i + 1))
    if look < 0:
        faces = [f[::-1] for f in faces]
    k.mesh(mat, points, faces)


def build(k):
    k = k.of("Bocamina")
    gear.library(k.store)
    px, py = plan.PORTAL
    g = k.to(0, py, plan.L1)
    x0, x1 = px + 6, px - 18  # Its face, and where the lining ends inside.
    wide, top = 17.0, 21.0
    # The front, thick enough to go into the rock.
    front(g, "concrete_old", x0, HALF, HIGH, wide, top)
    q = g.ghost()
    back = px - 5
    q.mesh("concrete_old", [(x0, -wide, 0), (back, -wide, 0), (back, -wide, top), (x0, -wide, top)], [(3, 2, 1, 0)])
    q.mesh("concrete_old", [(x0, wide, 0), (back, wide, 0), (back, wide, top), (x0, wide, top)], [(0, 1, 2, 3)])
    q.mesh("concrete_old", [(x0, -wide, top), (back, -wide, top), (back, wide, top), (x0, wide, top)], [(0, 3, 2, 1)])
    q.box("coping", back, -wide - 0.5, top, x0 + 0.6, wide + 0.5, top + 0.9, 0.12)
    ring(g, "concrete_old", x0, x1, HALF, HIGH)
    front(g, "concrete_old", x1, HALF, HIGH, 13, 18, -1)
    for e in (-1, 1):
        g.collide(back, e * HALF, 0, x0, e * wide, top)
        g.collide(x1, e * HALF, 0, back, e * (HALF + 3), HIGH)
    g.collide(back, -HALF, HIGH - 1.4, x0, HALF, top)
    g.collide(x1, -HALF, HIGH - 1.0, back, HALF, HIGH + 2)
    # Pillars, wings and the band over the hole.
    for e in (-1, 1):
        g.box("concrete_old", x0 - 0.2, e * 10.2 - 1.3, 0, x0 + 1.3, e * 10.2 + 1.3, top - 2, 0.15)
        q.box("coping", x0 - 0.2, e * 10.2 - 1.6, top - 2, x0 + 1.6, e * 10.2 + 1.6, top - 1.2, 0.1)
        for i in range(4):  # The wing goes down with the slope of the ground.
            a = i / 4
            g.box("concrete_old", x0 - 3 + i * 3.0, e * (wide - 0.2 + i * 1.0), 0, x0 + i * 3.0, e * (wide + 1.6 + i * 1.0), 15 - i * 3.4, 0.12)
    line = arch(HALF + 1.3, HIGH + 1.2)
    inner = arch(HALF, HIGH)
    n = len(line)
    points = [(x0 + 0.5, *p) for p in inner] + [(x0 + 0.5, *p) for p in line] + [(x0, *p) for p in line] + [(x0, *p) for p in inner]
    faces = []
    for i in range(n - 1):
        faces += [(i, n + i, n + i + 1, i + 1), (n + i, 2 * n + i, 2 * n + i + 1, n + i + 1), (3 * n + i, i, i + 1, 3 * n + i + 1)]
    q.mesh("coping", points, faces)
    # Its name.
    s = q.to(x0 + 22.9, 0, -0.4, 90)  # On the front of the porch, for it to be seen from the whole pit.
    s.box("timber_dark", -8.6, -0.5, 15.0, 8.6, 0.1, 18.8, 0.08)
    for x in (-7.8, 7.8):
        for z in (15.5, 18.3):
            s.rod("rail", (x, -0.62, z), (x, -0.45, z), 0.22, sides=8)
    s.text("paint_white", "RED HOLLOW MINE", 0, -0.52, 16.85, 1.35, font="STENCIL")
    s.text("mustard_old", "LEVEL 1", 0, -0.52, 15.4, 0.95, font="STENCIL")
    # A porch of timber over the rails.
    for i, x in enumerate((x0 + 6, x0 + 14, x0 + 22)):
        for e in (-1, 1):
            gear.log(q, "timber_dark", (x, e * 8.2, -1), (x, e * 8.2, 13.2), 0.62)
            g.collide(x - 0.5, e * 8.2 - 0.5, 0, x + 0.5, e * 8.2 + 0.5, 13)
            q.beam("timber", (x, e * 8.0, 10.2), (x, e * 4.8, 13.2), 0.55)
            if i:
                q.beam("timber", (x - 8, e * 8.2, 10.4), (x - 5, e * 8.2, 13.2), 0.5)
        gear.log(q, "timber", (x, -9.6, 13.7), (x, 9.6, 13.7), 0.62)
        q.beam("timber_dark", (x, 0, 14.2), (x, 0, 18.0), 0.6)
        for e in (-1, 1):
            q.beam("timber_dark", (x, e * 9.8, 14.3), (x, 0, 18.2), 0.55, 0.7)
    for e in (-1, 1):
        for t in (0.12, 0.5, 0.88):
            y, z = e * 10.4 * (1 - t), 14.5 + 4.1 * t
            q.beam("timber", (x0 + 1.4, y, z + 0.3), (x0 + 24.5, y, z + 0.3), 0.4)
        sheet = q.tilt(_roof(e, x0 + 1.2))
        for i in range(5):  # One sheet is missing.
            if (e, i) == (1, 3):
                continue
            sheet.wavy("shed_sheet" if i % 2 else "shed_pale", 0.0, 11.4, i * 4.7, i * 4.7 + 4.9, lambda u: 0.0 + 0.03 * (i % 2), pitch=1.0, deep=0.16, thick=0.06)
    g.collide(x0 + 1, -10.5, 14.8, x0 + 24.5, 10.5, 15.2)
    # Gates of bars, open against the wall.
    for e in (-1, 1):
        leaf = g.to(x0 + 1.6, e * 7.6, 0, 62 * e).ghost()
        for u in (0.0, 6.4):
            leaf.box("rust_dark", u - 0.16, -0.16, 0.4, u + 0.16, 0.16, 10.4)
        for z in (0.5, 5.2, 10.1):
            leaf.box("rust_dark", 0, -0.13, z, 6.4, 0.13, z + 0.32)
        for u in np.arange(0.8, 6.2, 0.8):
            leaf.rod("rust_dark", (u, 0, 0.5), (u, 0, 10.2), 0.1, sides=6)
        for z in (2.0, 8.4):  # Its hinges
            q.box("rust_dark", x0 - 0.1, e * 7.6 - 0.16, z, x0 + 1.7, e * 7.6 + 0.16, z + 0.4)
        leaf.beam("rust_dark", (0.1, 0.05, 0.7), (6.3, 0.05, 10), 0.2, 0.12, up=(0, 1, 0))
        g.to(x0 + 1.6, e * 7.6, 0, 62 * e).collide(0, -0.2, 0, 6.5, 0.2, 10.4)
    parts.sign(q, "DANGER\nAUTHORIZED MINERS ONLY", x0 + 1.29, 10.2, 7.0, 2.4 * 1.9, 3.0, 90, "red_paint", "paint_white", 0.42)
    parts.sign(q, "HELMETS\nREQUIRED", x0 + 1.29, -10.2, 7.0, 4.4, 2.6, 90, "mustard", "paint_black", 0.72)
    # Lamps, and the red light over the hole.
    for x in (x0 + 6, x0 + 14):
        q.put("CageLamp", x, 0, 13.15)
    for y in (-8.6, 8.6):
        g.put("BunkerLamp", x0 + 0.05, y * 1.55, 12.4, 90)
    for x in (px - 4, px - 13):
        g.put("CageLamp", x, 3.4, HIGH - 0.9)
    g.put("RedLamp", x0 + 0.55, 0, 14.1, 90)
    # What waits by the entrance.
    g.put("ToolRack", x0 + 2.2, -14.4, 0, 90)
    g.put("TimberPile", x0 + 17, -17.5, -0.25, 6)
    g.put("Compressor", x0 + 15, 17.5, 0, 172)
    q.pipe("rust", [(x0 + 11.4, 17.0, 1.6), (x0 + 7, 15.6, 0.5), (x0 + 3, 9.3, 0.5), (x0 - 2, 6.0, 0.6), (x1 - 2, 6.0, 0.6)], 0.24)
    g.put("Barrel", x0 + 9.4, 12.0, 0, 20)
    g.put("Barrel", x0 + 12.0, 12.4, 0, 70)
    k.mark("MineEntrance", x0 + 3, py, plan.L1, 90)
    # Air for the galleries: the fan at one side of the hole.
    g.put("MineFan", x0 + 5.0, 4.4, 10.0)
    duct = Way([(x0 + 2.7, 4.4, 10.0), (x0 - 3, 4.2, 9.6), (x1 - 3, 4.2, 9.6)], tight=True)
    gear.sweep(q, "duct_yellow", duct, 0, duct.long, gear.round_(0, 0, 1.35, 12), 3, closed=True, wave=lambda i, n: (0, -0.12 * (i % 2)))


def _roof(e, x):
    """The slope of the porch: u goes down from its ridge, v along the rails."""
    down = np.array((0, e * 10.6, -4.3))
    down /= np.linalg.norm(down)
    m = np.eye(4)
    along = np.array((1.0, 0, 0))
    up = np.cross(down, along)
    if up[2] < 0:
        up = -up
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = down, along, up, (x, 0, 19.1)
    if np.linalg.det(m[:3, :3]) < 0:  # A mirror would turn its faces inside out.
        m[:3, 1] = -along
        m[:3, 3] = (x + 23.6, 0, 19.1)
    return m
