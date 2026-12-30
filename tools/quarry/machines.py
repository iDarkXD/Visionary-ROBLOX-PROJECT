"""The machines of the pit: truck, excavator, drill, crusher with its belts, and the crane of the rim. All of them have been there for years."""

import math

import numpy as np

import gear
import kit
import parts
import stone


def wheel(g, x, y, r, w, e, rim="mustard_old"):
    """A big tyre, with its rim at the side that looks out (e)."""
    y0, y1 = y - w / 2, y + w / 2
    profile = [(r * 0.62, y0), (r * 0.94, y0), (r, y0 + w * 0.14), (r, y1 - w * 0.14), (r * 0.94, y1), (r * 0.62, y1)]
    sides = 26
    points, faces = [], []
    for i in range(sides):
        a = 2 * math.pi * i / sides
        points += [(x + math.cos(a) * q, h, r + math.sin(a) * q) for q, h in profile]
    n = len(profile)
    for i in range(sides):
        j = (i + 1) % sides
        faces += [(i * n + q, i * n + q + 1, j * n + q + 1, j * n + q) for q in range(n - 1)]
    g.mesh("tyre", points, faces)
    for i in range(sides):  # Lugs
        a = 2 * math.pi * i / sides
        q = g.tilt(_spin(x, r, a))
        q.box("tyre", -r * 0.055, y0 + w * 0.05, r * 0.97, r * 0.055, y0 + w * 0.46, r * 1.045)
        q = g.tilt(_spin(x, r, a + math.pi / sides))
        q.box("tyre", -r * 0.055, y1 - w * 0.46, r * 0.97, r * 0.055, y1 - w * 0.05, r * 1.045)
    s = y1 if e > 0 else y0
    g.rod(rim, (x, s - e * w * 0.35, r), (x, s - e * w * 0.12, r), r * 0.64, sides=20)
    g.rod("cart_dark", (x, s - e * w * 0.14, r), (x, s + e * 0.05, r), r * 0.26, r * 0.2, 12)
    for i in range(8):
        a = i * math.pi / 4
        c = (x + math.cos(a) * r * 0.46, 0, r + math.sin(a) * r * 0.46)
        g.rod("steel_dark", (c[0], s - e * w * 0.13, c[2]), (c[0], s - e * w * 0.08, c[2]), r * 0.05, sides=6)


def _spin(x, z, a):
    m = np.eye(4)
    c, s = math.cos(a), math.sin(a)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c
    m[:3, 3] = (x, 0, z)
    return m


def cab(g, x0, x1, y0, y1, z0, z1, mat="mustard_old", post=0.28):
    """A cabin with windows at its four sides."""
    g.box(mat, x0, y0, z0, x1, y1, z0 + (z1 - z0) * 0.42, 0.08)
    g.box(mat, x0 - 0.2, y0 - 0.2, z1 - 0.35, x1 + 0.3, y1 + 0.2, z1, 0.08)
    for x in (x0, x1 - post):
        for y in (y0, y1 - post):
            g.box(mat, x, y, z0, x + post, y + post, z1)
    h = z0 + (z1 - z0) * 0.42
    for a in ((x0 + 0.1, y0 + 0.12, x1 - 0.1, y0 + 0.16), (x0 + 0.1, y1 - 0.16, x1 - 0.1, y1 - 0.12), (x1 - 0.16, y0 + 0.1, x1 - 0.12, y1 - 0.1), (x0 + 0.12, y0 + 0.1, x0 + 0.16, y1 - 0.1)):
        g.box("glass_dark", a[0], a[1], h, a[2], a[3], z1 - 0.3)


def truck(store):
    """A dump truck of quarry, 31 long. It looks to +x."""
    p = kit.prop(store, "HaulTruck")
    g = p.ghost()
    R = 3.3
    for e in (-1, 1):
        wheel(g, 9.0, e * 5.2, R, 2.7, e)
        wheel(g, -6.4, e * 5.5, R, 2.6, e)
        wheel(g, -6.4, e * 2.8, R, 2.4, e)
        g.box("cart_dark", -12, e * 1.4 - 0.45, 3.2, 13.4, e * 1.4 + 0.45, 4.8, 0.08)
    g.rod("cart_dark", (9, -4.5, R), (9, 4.5, R), 0.7, sides=10)
    g.rod("cart_dark", (-6.4, -4.5, R), (-6.4, 4.5, R), 1.2, sides=12)
    # Nose
    g.box("mustard_old", 8.4, -2.9, 4.4, 15.0, 2.9, 8.8, 0.25)
    g.box("steel_dark", 15.0, -2.4, 4.9, 15.25, 2.4, 8.3, 0.04)
    for i in range(9):
        g.box("rail", 15.22, -2.3, 5.05 + i * 0.36, 15.4, 2.3, 5.2 + i * 0.36)
    g.box("mustard_old", 13.6, -6.3, 2.6, 15.9, 6.3, 4.3, 0.15)
    for e in (-1, 1):
        for y in (5.3, 4.1):
            g.rod("glass_dark", (15.9, e * y, 3.5), (16.0, e * y, 3.5), 0.42, sides=12)
        g.box("mustard_old", 5.6, e * 2.9, 6.9, 14.6, e * 6.6, 7.4, 0.08)  # Fenders and walk
        for x in (6, 10, 14.3):
            g.rod("steel_dark", (x, e * 6.4, 7.4), (x, e * 6.4, 10.2), 0.09, sides=5)
        g.rod("steel_dark", (6, e * 6.4, 10.2), (14.3, e * 6.4, 10.2), 0.09, sides=5)
        g.rod("steel_dark", (6, e * 6.4, 8.8), (14.3, e * 6.4, 8.8), 0.07, sides=5)
    g.rod("steel_dark", (14.3, -6.4, 10.2), (14.3, 6.4, 10.2), 0.09, sides=5)
    for i in range(6):  # Steps
        g.box("plate", 15.4, 1.0, 1.5 + i * 1.0, 16.2, 3.0, 1.62 + i * 1.0)
    g.rod("steel_dark", (15.9, 0.9, 1.4), (15.0, 0.9, 7.6), 0.09, sides=5)
    g.rod("steel_dark", (15.9, 3.1, 1.4), (15.0, 3.1, 7.6), 0.09, sides=5)
    cab(g, 6.4, 11.6, 1.4, 6.2, 7.4, 13.0)
    g.box("steel_grey", 6.8, -5.8, 7.4, 11.0, -1.4, 10.6, 0.15)
    g.rod("steel_dark", (7.4, -1.0, 8.8), (7.4, -1.0, 13.2), 0.32, sides=10)
    # Body: a tray with ribs, and a roof over the cabin.
    y = 6.3
    side = [(-13.2, 9.6), (-12.0, 6.0), (4.2, 7.0), (5.4, 13.6), (-13.4, 14.4)]
    for e in (-1, 1):
        g.prism("mustard_old", side, "y", e * y - 0.2, e * y + 0.2)
        for x, z0 in ((-10.4, 6.2), (-7, 6.4), (-3.6, 6.6), (-0.2, 6.8), (2.8, 7.0)):
            g.box("cart_dark", x - 0.3, e * y + 0.16 * e, z0, x + 0.3, e * y + 0.62 * e, 13.8, 0.05)
        g.box("cart_dark", -13.4, e * y - 0.4, 13.7, 5.6, e * y + 0.55, 14.4, 0.08)
    g.mesh("cart", [(-13.2, -y, 9.6), (-12, -y, 6.2), (4.2, -y, 7.2), (5.4, -y, 13.6), (-13.2, y, 9.6), (-12, y, 6.2), (4.2, y, 7.2), (5.4, y, 13.6)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2)])
    g.box("mustard_old", -12, -y, 5.7, 4.2, y, 6.1, 0.05)
    g.hexa("mustard_old", [(5.0, -y, 13.5), (12.8, -y + 0.6, 14.6), (12.8, y - 0.6, 14.6), (5.0, y, 13.5)], [(5.0, -y, 14.2), (12.8, -y + 0.6, 15.1), (12.8, y - 0.6, 15.1), (5.0, y, 14.2)])
    p.collide(-13.2, -6.8, 5.6, 5.4, 6.8, 14.2)
    p.collide(5.4, -6.4, 2.4, 15.9, 6.4, 12.8)
    p.collide(-9.7, -6.8, 0, -3.1, 6.8, 5.6)
    p = kit.prop(store, "HaulLoad").ghost()
    rng = np.random.default_rng(3)
    # It lies on the floor of the tray, against its sides and its front, and goes down towards the open back.
    front = lambda z: 4.2 + (z - 7.2) * 0.1875
    floor = lambda x: 6.2 + max(0, -12 - x) * 2.83 + max(0, x + 12) * 0.0617 + 0.03

    def top(u, v):
        back = 8.95 + 13 * u
        crown = 12.5 + 3.4 * math.sin(math.pi * min(1, 0.12 + u * 0.9)) * (1 - (2 * v - 1) ** 2)
        return -math.log(math.exp(-back) + math.exp(-crown))  # The lower of both, without an edge.

    body, _ = stone.fill(rng, lambda z: (-12.92, front(z) - 0.04), lambda z: 6.08, floor, top, 26, 18, 0.2)
    p.mesh("scree", *body)
    for i in range(46):
        u, v = rng.uniform(0.04, 0.95), rng.uniform(0.12, 0.88)
        s = rng.uniform(1.0, 2.6)
        z = top(u, v)
        stone.put(p, "rock_red" if i % 3 else "wall_pale", stone.chip(rng, (s, s * 0.9, s * 0.7), 12), (-12.92 + (front(z) + 12.92) * u, 6.08 * (2 * v - 1), z), stone.turned(rng))
    stone.gather(store.props["HaulLoad"])


def excavator(store):
    """On tracks, its arm to +x. 40 long with its bucket on the ground."""
    p = kit.prop(store, "Excavator")
    g = p.ghost()
    for e in (-1, 1):  # Tracks
        y0, y1 = e * 3.2, e * 5.6
        line = [(-7.4, 1.5), (-6.6, 0.35), (-5.6, 0.05), (5.6, 0.05), (6.6, 0.35), (7.4, 1.5), (6.7, 2.7), (5.6, 3.1), (-5.6, 3.1), (-6.7, 2.7)]
        g.prism("cart_dark", line, "y", y0, y1)
        n = 34
        for i in range(n):
            s = i / n
            far = [0]
            for a, b in zip(line, line[1:] + line[:1]):
                far.append(far[-1] + math.dist(a, b))
            d = s * far[-1]
            j = max(q for q in range(len(line)) if far[q] <= d)
            a, b = line[j], line[(j + 1) % len(line)]
            t = (d - far[j]) / math.dist(a, b)
            m, u = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
            g.beam("rail", (m[0], min(y0, y1) - 0.12, m[1]), (m[0], max(y0, y1) + 0.12, m[1]), 0.26, 0.5, up=(u[0], 0, u[1]))
        g.box("mustard_old", -4.5, e * 2.4, 1.2, 4.5, e * 3.3, 2.7, 0.1)
        p.collide(-7.4, min(y0, y1), 0, 7.4, max(y0, y1), 3.1)
    g.rod("cart_dark", (0, 0, 2.2), (0, 0, 3.7), 2.6, sides=20)
    # House
    h = g.to(0, 0, 0, 0)
    h.box("cart_dark", -8.2, -4.4, 3.6, 5.2, 4.4, 4.4, 0.1)
    h.box("mustard_old", -8.4, -4.4, 4.4, -0.6, 4.4, 8.6, 0.35)
    h.box("steel_dark", -8.55, -3.4, 5.0, -8.35, 3.4, 8.0, 0.04)
    for i in range(8):
        h.box("rail", -8.62, -3.2, 5.2 + i * 0.34, -8.5, 3.2, 5.32 + i * 0.34)
    h.box("mustard_old", -0.6, -4.4, 4.4, 3.6, -1.7, 6.6, 0.15)
    cab(h, -0.4, 5.0, 1.3, 4.4, 4.4, 10.2)
    h.rod("steel_dark", (-4, -2.4, 8.6), (-4, -2.4, 10.4), 0.3, sides=10)
    parts.rail(h, [(-8, -4.1, 8.6), (-1, -4.1, 8.6)], 0, 2.2, "steel_dark", 2, 3.5, 0.08, solid=False)
    p.collide(-8.4, -4.4, 3.5, 5.0, 4.4, 8.6)
    p.collide(-0.4, 1.3, 8.6, 5, 4.4, 10.2)
    # Arm
    a, b, c = np.array((3.4, -0.3, 6.4)), np.array((13.5, -0.3, 17.0)), np.array((20.6, -0.3, 12.6))
    d, f = np.array((26.6, -0.3, 13.2)), np.array((24.6, -0.3, 4.6))
    for m, n, w0 in ((a, b, 2.0), (b, c, 1.9)):
        h.beam("mustard_old", m, n, 1.5, w0, up=(0, 0, 1))
    h.rod("cart_dark", b + (0, -0.95, 0), b + (0, 0.95, 0), 1.1, sides=14)
    h.beam("mustard_old", np.array((18.4, -0.3, 15.6)), f, 1.2, 1.6)
    for m, n in (((4.6, -1.2, 4.2), (11.0, -1.2, 13.6)), ((4.6, 0.6, 4.2), (11.0, 0.6, 13.6)), ((13.6, -0.3, 18.2), (18.4, -0.3, 16.4)), ((19.0, -0.3, 15.9), (25.2, -0.3, 5.0))):
        m, n = np.array(m, float), np.array(n, float)
        h.rod("mustard_old", m, m + (n - m) * 0.6, 0.38, sides=10)
        h.rod("steel_light", m + (n - m) * 0.55, n, 0.2, sides=8)
    # Bucket
    shell = [(24.0, 5.0), (26.8, 5.2), (27.6, 2.6), (26.0, 0.3), (23.4, 0.15), (21.6, 1.3)]
    for y in (-2.6, 2.0):
        h.prism("cart_dark", shell, "y", y - 0.12, y + 0.12)
    for (x0, z0), (x1, z1) in zip(shell, shell[1:]):
        h.mesh("cart_dark", [(x0, -2.6, z0), (x1, -2.6, z1), (x1, 2.0, z1), (x0, 2.0, z0)], [(0, 1, 2, 3), (3, 2, 1, 0)])
    for i in range(5):
        y = -2.4 + i * 1.05
        h.beam("rail_top", (21.8, y, 1.2), (20.6, y, 1.35), 0.4, 0.28)
    p.collide(20.6, -2.6, 0.1, 27.6, 2, 5.2)
    p.collide(18.4, -1, 5, 25.6, 0.5, 9)


def drill(store):
    """The rig that makes the holes for the powder, with its mast up. It looks to +x."""
    p = kit.prop(store, "DrillRig")
    g = p.ghost()
    for e in (-1, 1):
        line = [(-5.0, 1.1), (-4.3, 0.1), (4.3, 0.1), (5.0, 1.1), (4.3, 2.0), (-4.3, 2.0)]
        g.prism("cart_dark", line, "y", e * 2.2, e * 3.7)
        for x in np.linspace(-4.2, 4.2, 15):
            g.box("rail", x - 0.2, min(e * 2.1, e * 3.8), 0, x + 0.2, max(e * 2.1, e * 3.8), 0.16)
        p.collide(-5, min(e * 2.2, e * 3.7), 0, 5, max(e * 2.2, e * 3.7), 2)
    g.box("cart_dark", -4.6, -2.4, 1.6, 4.4, 2.4, 2.6, 0.08)
    g.box("mustard_old", -5.0, -2.6, 2.6, 1.0, 2.6, 6.2, 0.25)
    for i in range(6):
        for e in (-1, 1):
            g.box("steel_dark", -4.4 + i * 0.6, e * 2.62 - 0.04, 3.2, -4.1 + i * 0.6, e * 2.62 + 0.04, 5.6)
    cab(g, 1.2, 4.6, 0.2, 3.0, 2.6, 7.8)
    p.collide(-5, -2.6, 2, 4.6, 3, 7.4)
    x = 6.4
    for a in (-0.8, 0.8):  # Mast
        for b in (-0.7, 0.7):
            g.box("mustard_old", x + a - 0.13, -1.4 + b - 0.13, 0.6, x + a + 0.13, -1.4 + b + 0.13, 27)
    for i in range(12):
        z = 1 + i * 2.15
        for b in (-0.7, 0.7):
            g.beam("mustard_old", (x - 0.8, -1.4 + b, z), (x + 0.8, -1.4 + b, z + 2.15), 0.14)
            g.beam("mustard_old", (x - 0.8, -1.4 + b, z), (x + 0.8, -1.4 + b, z), 0.14)
        g.beam("mustard_old", (x - 0.8, -2.1, z), (x - 0.8, -0.7, z + 2.15), 0.14)
    g.rod("steel_light", (x, -1.4, -0.4), (x, -1.4, 22), 0.22, sides=8)
    g.box("steel_dark", x - 0.6, -2.0, 20.4, x + 0.6, -0.8, 22.8, 0.1)
    g.beam("cart_dark", (3.6, -1.4, 3.0), (x - 0.8, -1.4, 9.0), 0.5)
    g.beam("cart_dark", (3.6, -1.4, 2.2), (x - 0.8, -1.4, 2.4), 0.6)
    p.collide(x - 1, -2.3, 0, x + 1, -0.5, 27)


def belt(k, a, b, w=3.0, legs=True, feet=None):
    """A conveyor from a to b (x, y, z), with its rollers, its sides and its legs. feet: height of the ground."""
    a, b = np.array(a, float), np.array(b, float)
    flat = math.hypot(b[0] - a[0], b[1] - a[1])
    yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    g = k.to(a[0], a[1], 0, yaw).ghost()
    z = lambda x: a[2] + (b[2] - a[2]) * x / flat
    for e in (-1, 1):
        g.beam("mustard_old", (0, e * w / 2, z(0) - 0.5), (flat, e * w / 2, z(flat) - 0.5), 0.25, 0.9)
        g.beam("mustard_old", (0, e * w / 2, z(0) - 2.6), (flat, e * w / 2, z(flat) - 2.6), 0.2, 0.3)
        n = max(2, round(flat / 3.4))
        for i in range(n):
            x0, x1 = flat * i / n, flat * (i + 1) / n
            p, q = ((x0, -2.6), (x1, -0.7)) if i % 2 else ((x0, -0.7), (x1, -2.6))
            g.beam("mustard_old", (p[0], e * w / 2, z(p[0]) + p[1]), (q[0], e * w / 2, z(q[0]) + q[1]), 0.16)
    m = w / 2 - 0.3
    for lift, up in ((0.35, True), (-0.75, False)):
        points = [(0, -m, z(0) + lift + 0.35), (0, 0, z(0) + lift), (0, m, z(0) + lift + 0.35), (flat, -m, z(flat) + lift + 0.35), (flat, 0, z(flat) + lift), (flat, m, z(flat) + lift + 0.35)]
        g.mesh("belt", points, [(0, 3, 4, 1), (1, 4, 5, 2), (1, 4, 3, 0), (2, 5, 4, 1)])
    for x in np.arange(1.2, flat, 3.4):
        g.rod("rail", (x, -w / 2, z(x) + 0.0), (x, w / 2, z(x) + 0.0), 0.22, sides=8)
    for x in (0.2, flat - 0.2):
        g.rod("steel_dark", (x, -w / 2 - 0.2, z(x) - 0.2), (x, w / 2 + 0.2, z(x) - 0.2), 0.62, sides=14)
    if legs:
        ground = a[2] - 4 if feet is None else feet
        for t in (0.35, 0.66, 0.92):
            x = flat * t
            if z(x) - ground < 5:
                continue
            for e in (-1, 1):
                g.beam("rust_dark", (x, e * w / 2, z(x) - 0.8), (x + 0.6, e * (w / 2 + 1.0), ground - 0.6), 0.4)
            g.beam("rust_dark", (x, -w / 2 - 0.5, (z(x) + ground) / 2), (x, w / 2 + 0.5, (z(x) + ground) / 2), 0.3)
            k.to(a[0], a[1], 0, yaw).collide(x - 0.3, -w / 2 - 1, ground, x + 0.9, w / 2 + 1, z(x))


def heap(k, mat, x, y, z, r, h, seed, stones="rock_red"):
    """A pile of what comes out of a belt."""
    rng = np.random.default_rng(seed)
    n, rings = 30, 7
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    points = [(x, y, z + h * 0.98)]
    wave = 1 + 0.07 * np.sin(a * 3 + seed) + 0.05 * np.sin(a * 7 + seed * 2)
    for i in range(1, rings + 1):
        t = i / rings
        q = r * t * wave
        zz = z + h * (1 - t) ** 1.12 - (1.0 if i == rings else 0) + rng.uniform(-0.12, 0.12, n)
        points += list(zip(x + np.cos(a) * q, y + np.sin(a) * q, zz))
    faces = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
    for i in range(rings - 1):
        faces += [(1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + (j + 1) % n, 1 + i * n + (j + 1) % n) for j in range(n)]
    k.ghost().mesh(mat, points, faces)
    for t in (0.75, 0.5, 0.27):
        k.collide(x - r * t, y - r * t * 0.7, z - 1, x + r * t, y + r * t * 0.7, z + h * (1 - t) * 0.85)
    for i in range(22):
        b, q, s = rng.uniform(0, 6.28), rng.uniform(0.55, 1.15) * r, rng.uniform(0.4, 1.0)
        edge = r * (1 + 0.07 * math.sin(b * 3 + seed) + 0.05 * math.sin(b * 7 + seed * 2))
        stone.put(k.ghost(), stones, stone.chip(rng, (s, s, s * 0.7), 10), (x + math.cos(b) * q, y + math.sin(b) * q, z + h * max(0, 1 - q / edge) ** 1.12 - 0.1 - s * 0.12), stone.turned(rng))


def crusher(k, z):
    """Where the stone is broken: hopper, jaws, sieve and two belts to their piles. Its hopper looks to -x."""
    g, q = k.to(0, 0, z), k.to(0, 0, z).ghost()
    for x in (-4.5, 4.5):  # The frame
        for y in (-4, 4):
            g.box("concrete_old", x - 1, y - 1, -1, x + 1, y + 1, 1.0, 0.1)
            g.box("rust_dark", x - 0.4, y - 0.4, 1.0, x + 0.4, y + 0.4, 10)
    for zz in (5.4, 10):
        for y in (-4, 4):
            q.steel("rust_dark", (-5.4, y, zz), (5.4, y, zz), 0.8, 0.9)
        for x in (-4.5, 0, 4.5):
            q.steel("rust_dark", (x, -4.6, zz), (x, 4.6, zz), 0.8, 0.9)
    for y in (-4, 4):
        q.beam("rust_dark", (-4.5, y, 1.2), (4.5, y, 5.2), 0.35)
        q.beam("rust_dark", (-4.5, y, 5.4), (4.5, y, 9.8), 0.35)
    g.box("plate", -5.4, 4.2, 10.4, 5.4, 7.4, 10.6)
    parts.rail(g, [(-5.4, 7.3), (5.4, 7.3), (5.4, 4.3)], 10.6, 3.4, "mustard_old", 2, 4, 0.1)
    # Jaws
    q.box("steel_green", -3.0, -2.6, 5.9, 3.4, 2.6, 12.0, 0.3)
    q.rod("cart_dark", (2.0, -3.6, 9.6), (2.0, 3.6, 9.6), 0.5, sides=10)
    for e in (-1, 1):
        q.rod("cart_dark", (2.0, e * 3.0, 9.6), (2.0, e * 3.7, 9.6), 2.4, sides=24)
        q.rod("steel_green", (2.0, e * 3.7, 9.6), (2.0, e * 3.76, 9.6), 0.8, sides=14)
    g.collide(-5.4, -4.4, 0, 5.4, 4.4, 12)
    # Hopper
    low = [(-2.6, -2.2, 12), (2.6, -2.2, 12), (2.6, 2.2, 12), (-2.6, 2.2, 12)]
    high = [(-6.4, -5.2, 17.4), (5.2, -5.2, 17.4), (5.2, 5.2, 17.4), (-6.4, 5.2, 17.4)]
    q.mesh("cart", low + high, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    q.mesh("cart_dark", [np.array(p) * (0.97, 0.97, 1) + (0, 0, 0.1) for p in low + high], [(4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3), (0, 3, 2, 1)[::-1]])
    for e in (-1, 1):
        for x in (-4, 3.4):
            q.beam("rust_dark", (x * 0.9, e * 4.0, 10.2), (x * 1.2, e * 4.9, 16.6), 0.4)
    q.hexa("scree", [(-2.5, -2.1, 12.1), (2.5, -2.1, 12.1), (2.5, 2.1, 12.1), (-2.5, 2.1, 12.1)], [(-4.2, -3.5, 14.5), (3.7, -3.5, 14.5), (3.7, 3.5, 14.5), (-4.2, 3.5, 14.5)])
    rng = np.random.default_rng(8)
    for i in range(14):
        s = rng.uniform(1, 2.2)
        stone.put(q, "rock_red", stone.chip(rng, (s, s, s * 0.8), 12), (rng.uniform(-3, 2.4), rng.uniform(-2.6, 2.6), 14.6 + rng.uniform(-0.6, 0.5)), stone.turned(rng))
    parts.ladder(g, 5.6, 5.8, 0, 10.6, -90, False, "rust")
    parts.sign(q, "KEEP CLEAR", -0.2, -4.5, 7.2, 5.4, 1.5, 0, "red_paint", "paint_white", 0.8)


def crane(store):
    """The tower crane of the rim: 72 high, its arm 107 long to -x, as that of the map."""
    p = kit.prop(store, "QuarryCrane")
    g = p.ghost()
    mat = "mustard_old"
    p.box("concrete_old", -8, -8, -2, 8, 8, 2.2, 0.3)
    w = 2.8
    for x in (-w, w):
        for y in (-w, w):
            g.box(mat, x - 0.4, y - 0.4, 2, x + 0.4, y + 0.4, 70)
            g.box("rust_dark", x - 0.9, y - 0.9, 2.2, x + 0.9, y + 0.9, 3.4, 0.1)
    p.collide(-3.2, -3.2, 2, 3.2, 3.2, 70)
    n = 12
    for i in range(n):
        z0, z1 = 2.6 + i * 5.6, 2.6 + (i + 1) * 5.6
        for a, b in (((-w, -w), (w, -w)), ((w, -w), (w, w)), ((w, w), (-w, w)), ((-w, w), (-w, -w))):
            u, v = (a, b) if i % 2 else (b, a)
            g.beam(mat, (*u, z0), (*v, z1), 0.32)
            g.beam(mat, (*a, z1), (*b, z1), 0.36)
    parts.ladder(p, 1.0, w - 0.6, 2.6, 66, 0, False, "rust")
    g.box("rust_dark", -4, -4, 70, 4, 4, 71.6, 0.1)
    g.rod("rust_dark", (0, 0, 71.6), (0, 0, 73.4), 3.0, sides=20)
    g.box("rust_dark", -2.8, -2.4, 73.2, 2.8, 2.4, 74.8, 0.1)
    cab(g, -5.6, -1.2, -6.4, -3.0, 69.5, 75.5)
    top = 74.6

    def jib(x0, x1, high, wide):
        """Three rails with their bars."""
        long = abs(x1 - x0)
        m = round(long / 5.4)
        for y in (-wide, wide):
            g.beam(mat, (x0, y, top), (x1, y, top), 0.42)
        g.beam(mat, (x0, 0, top + high), (x1, 0, top + high), 0.46)
        for i in range(m):
            u0, u1 = x0 + (x1 - x0) * i / m, x0 + (x1 - x0) * (i + 1) / m
            c = (u0 + u1) / 2
            for y in (-wide, wide):
                g.beam(mat, (u0, y, top), (c, 0, top + high), 0.24)
                g.beam(mat, (c, 0, top + high), (u1, y, top), 0.24)
            g.beam(mat, (u0, -wide, top), (u0, wide, top), 0.24)
            g.beam(mat, (u0, -wide, top), (u1, wide, top), 0.2)

    jib(-3, -104, 4.4, 2.0)
    jib(3, 27, 3.0, 2.0)
    for x, y in ((-2.0, -2.0), (2.0, -2.0), (-2.0, 2.0), (2.0, 2.0)):
        g.beam(mat, (x, y, top), (x * 0.2, y * 0.2, 92), 0.5)
    for i in range(3):
        z = 78 + i * 4.4
        s = 2.0 * (1 - (z - top) / 19)
        for a, b in (((-s, -s), (s, -s)), ((s, -s), (s, s)), ((s, s), (-s, s)), ((-s, s), (-s, -s))):
            g.beam(mat, (*a, z), (*b, z), 0.26)
    for x, z in ((-46, top + 4.4), (-86, top + 4.4), (25, top + 3)):
        g.rod("rope_steel", (0, 0, 91.6), (x, 0, z), 0.16, sides=6)
    for i in range(4):
        g.box("concrete_old", 17 + i * 2.5, -2.4, 67, 19.3 + i * 2.5, 2.4, 74.4, 0.12)
    g.box("steel_green", 8, -1.7, top + 0.2, 13, 1.7, top + 2.8, 0.2)
    # The carriage, its cables, the hook and a cut stone that was left hanging.
    x = -88
    g.box("rust_dark", x - 2, -2.4, top - 0.9, x + 2, 2.4, top - 0.1, 0.06)
    for a in (-0.7, 0.7):
        for b in (-0.5, 0.5):
            g.rod("rope_steel", (x + a, b, top - 0.8), (x + a * 0.8, b, 30.4), 0.09, sides=5)
    g.box(mat, x - 1.1, -0.8, 27.8, x + 1.1, 0.8, 30.6, 0.2)
    g.rod("steel_dark", (x, 0, 27.8), (x, 0, 26.4), 0.35, sides=8)
    g.box("steel_dark", x - 0.7, -0.45, 25.4, x + 0.7, 0.45, 26.5, 0.12)
    for a in (-1, 1):
        for b in (-1, 1):
            g.rod("rope_steel", (x + a * 0.4, b * 0.2, 25.7), (x + a * 4.2, b * 2.6, 20.1), 0.1, sides=5)
            g.box("steel_dark", x + a * 4.2 - 0.35, b * 2.6 - 0.35, 19.7, x + a * 4.2 + 0.35, b * 2.6 + 0.35, 20.3, 0.05)
    g.box("cut_stone", x - 5, -3.2, 13.8, x + 5, 3.2, 19.8, 0.25)
    p.collide(x - 5, -3.2, 13.8, x + 5, 3.2, 19.8)


def light_tower(store):
    """Lamps on a mast with wheels. It looks to -y."""
    p = kit.prop(store, "LightTower")
    g = p.ghost()
    g.box("mustard_old", -2.4, -1.5, 1.2, 2.4, 1.5, 4.2, 0.2)
    for e in (-1, 1):
        g.rod("tyre", (0, e * 1.6, 0.9), (0, e * 2.1, 0.9), 0.9, sides=16)
        g.beam("steel_dark", (e * 2.2, 0, 1.4), (e * 4.4, 0, 0.1), 0.25)
        g.box("steel_dark", e * 4.4 - 0.5, -0.5, 0, e * 4.4 + 0.5, 0.5, 0.15)
    g.rod("steel_light", (0, 0, 4.2), (0, 0, 13), 0.3, sides=8)
    g.rod("steel_light", (0, 0, 13), (0, 0, 21), 0.2, sides=8)
    g.box("steel_dark", -2.4, -0.15, 20.8, 2.4, 0.15, 21.1)
    for x in (-1.8, -0.6, 0.6, 1.8):
        g.hexa("steel_dark", [(x - 0.5, -0.9, 20.2), (x + 0.5, -0.9, 20.2), (x + 0.5, -0.1, 20.4), (x - 0.5, -0.1, 20.4)], [(x - 0.5, -0.6, 21.3), (x + 0.5, -0.6, 21.3), (x + 0.5, 0, 21.5), (x - 0.5, 0, 21.5)])
        g.hexa("bulb_glass", [(x - 0.42, -0.95, 20.3), (x + 0.42, -0.95, 20.3), (x + 0.42, -0.8, 20.3), (x - 0.42, -0.8, 20.3)], [(x - 0.42, -0.68, 21.2), (x + 0.42, -0.68, 21.2), (x + 0.42, -0.5, 21.2), (x - 0.42, -0.5, 21.2)])
    p.collide(-2.4, -2, 0, 2.4, 2, 4.2)


def library(store):
    if "HaulTruck" in store.props:
        return
    gear.library(store)
    truck(store)
    excavator(store)
    drill(store)
    crane(store)
    light_tower(store)


def show(k):
    library(k.store)
    k.box("dirt", -90, -60, -1, 140, 60, 0)
    k.put("HaulTruck", -30, 0, 0, -20)
    k.put("HaulLoad", -30, 0, 0, -20)
    k.put("Excavator", 0, 0, 0, -30)
    k.put("DrillRig", 38, 0, 0, -60)
    crusher(k.to(66, 6), 0)
    belt(k, (62, 0, 4), (48, -30, 15), 3, feet=0)
    heap(k, "stock_red", 46, -34, 0, 11, 9, 3)
    k.put("LightTower", 22, -6, 0, 30)
    k.put("QuarryCrane", 110, 30, 0, 0)
