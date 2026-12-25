"""The two reactors, that were built alike: number 1 still runs, and of number 2 there is what the accident left.

In both, the middle of the building is the origin. Heights: the ground is 0, the hall of the reactor is at HALL, the
gallery around it at DECK (where the bridge of the main building arrives) and the dome begins at DRUM.
"""

import math

import numpy as np

import base  # noqa: F401
import kit
import lib
import parts
import plan
import shapes

H = 85  # Half of the building.
HALL, DECK, DRUM = 18, 52, 70
R = 56  # Of the drum and the dome.
RISE = 38
WELL = 27  # Radius of the shaft of the core.
BAY = 2 * H / 8
T = 3.0
SIDES = {"s": ((-H, -H), (H, -H)), "e": ((H, -H), (H, H)), "n": ((H, H), (-H, H)), "w": ((-H, H), (-H, -H))}
SLIT = (9.0, 6.0)  # Its windows.


def dome_at(a, t, side, thick=1.6):
    """t: degrees from the foot of the dome to its top."""
    c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
    r, z = (R - side * thick) * c, DRUM + (RISE - side * thick) * s
    return math.cos(a) * r, math.sin(a) * r, z


def slits(key):
    """The windows of each side, as holes of its wall: two rows, but where there are doors or pipes."""
    out = []
    for i in range(8):
        c = (i + 0.5) * BAY
        for z in (8.5, 24.0):
            if key == "s" and (i in (4, 5, 6) or i == 1 and z < 20):
                continue
            if key == "e" and (i in (3, 4) and z > 20 or i == 6 and z < 20):  # The bridge, and the door of the pumps.
                continue
            out.append((c - SLIT[0] / 2, c + SLIT[0] / 2, z, z + SLIT[1]))
    return out


DOOR = (1.5 * BAY - 6, 1.5 * BAY + 6, 0, 11)  # Along the south side.
GATE = (5.5 * BAY - 17, 5.5 * BAY + 17, 0, 27)
SERVICE = (6.5 * BAY - 3, 6.5 * BAY + 3, 0, 9.5)  # Along the east side.


def holes(key):
    return slits(key) + ([DOOR, GATE] if key == "s" else [SERVICE] if key == "e" else [])


def props(store):
    if "SlitWindow" in store.props:
        return
    w, h = SLIT
    p = kit.prop(store, "SlitWindow")  # In a hole: outside is -y, and y = 0 is the outer face.
    parts.window(p.to(0, 1.2, 0), w, h, 3, 1, "steel_dark", "glass_dark", 0.35, 0.5, 0.24)
    g = p.ghost()
    g.box("coping", -w / 2 - 0.6, -0.7, -0.7, w / 2 + 0.6, 0.4, 0)
    g.prism("coping", [(-0.7, h), (0.2, h), (0.2, h + 0.9), (-0.7, h + 0.5)], "x", -w / 2 - 0.6, w / 2 + 0.6)
    p = kit.prop(store, "Louver").ghost()  # 9 x 7 of steel slats over a wall that is at y = 0.
    p.box("steel_dark", -4.7, -0.5, -0.2, 4.7, 0, 7.2)
    for i in range(9):
        z = 0.15 + i * 0.77
        p.hexa("steel_grey", [(-4.4, -0.95, z), (4.4, -0.95, z), (4.4, -0.5, z + 0.4), (-4.4, -0.5, z + 0.4)], [(-4.4, -0.95, z + 0.12), (4.4, -0.95, z + 0.12), (4.4, -0.5, z + 0.55), (-4.4, -0.5, z + 0.55)])
    p = kit.prop(store, "LouverIn").ghost()  # The same one seen from inside.
    for a, b in ((-4.6, -4.2), (4.2, 4.6), (-0.12, 0.12)):
        p.box("steel_grey", a, -0.4, -0.1, b, 0, 7.1)
    for z in (-0.1, 6.7):
        p.box("steel_grey", -4.6, -0.4, z, 4.6, 0, z + 0.4)
    p.box("steel_dark", -4.4, -0.08, 0, 4.4, 0, 7)
    for i in range(8):
        z = 0.4 + i * 0.77
        p.hexa("steel_slate", [(-4.3, -0.1, z), (4.3, -0.1, z), (4.3, -0.08, z + 0.4), (-4.3, -0.08, z + 0.4)], [(-4.3, -0.34, z + 0.38), (4.3, -0.34, z + 0.38), (4.3, -0.08, z + 0.52), (-4.3, -0.08, z + 0.52)])
    p = kit.prop(store, "Chiller")  # A cooler for roofs: 16 x 9 x 7.
    p.box("steel_grey", -8, -4.5, 0.8, 8, 4.5, 7, 0.15)
    g = p.ghost()
    g.box("steel_dark", -8.2, -4.7, 0, 8.2, 4.7, 0.8)
    for s in (-1, 1):
        g.box("vent", -7.4, s * 4.5, 1.6, 7.4, s * 4.56, 6.2)
        g.rod("steel_dark", (s * 4, 0, 7), (s * 4, 0, 7.9), 3.1, sides=20)
        for q in range(4):
            a = q * math.pi / 4
            g.beam("steel_light", (s * 4 - math.cos(a) * 2.9, -math.sin(a) * 2.9, 7.95), (s * 4 + math.cos(a) * 2.9, math.sin(a) * 2.9, 7.95), 0.12)


def one(k, inside=True):
    _, _, x, y, *_ = plan.BUILDINGS["reactor1"]
    k = k.of("Reactor 1").to(x, y)
    g = k.ghost()
    props(k.store)
    parts.plate(k, "smooth", -H, -H, H, H, -1, 0.5)
    for key, (a, b) in SIDES.items():
        f = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        face(f, key)
    # The roof of the block, its edge and the drum.
    top = DECK + 0.5
    n = 64
    aa = np.linspace(0, 2 * math.pi, n + 1)
    shapes.around_hole(g, "gravel", "bunker_dark", "smooth", lambda a: R - 2, lambda a: shapes.square(H, a), DECK - 2, top, aa)
    for u0, v0, u1, v1 in ((-H, -H, H, -R), (-H, R, H, H), (-H, -R, -R, R), (R, -R, H, R)):
        k.collide(u0, v0, DECK - 2, u1, v1, top)
    for i in range(n):  # The rest of the roof, that is not in those four.
        a = 360 * (i + 0.5) / n
        q = k.to(0, 0, 0, a)
        w = R * math.pi / n + 0.1
        far = R / max(abs(math.cos(math.radians(a))), abs(math.sin(math.radians(a))))
        if far > R + 1:
            q.collide(R - 1.8, -w * far / R, DECK - 2, far, w * far / R, top)
        if not (75 <= a <= 105):
            q.collide(R - 1.6, -w, DECK, R, w, DRUM)
    door = [i for i in range(n) if abs((360 * (i + 0.5) / n + 180) % 360 - 180) < 8.5]  # At the east: the bridge.
    drum(k, n, door)
    dome(k)
    roof(k)
    duct(k)
    if inside:
        import hall

        hall.build(k)


def face(f, key):
    """A side of reactor 1: x along it, outside is -y."""
    g = f.ghost()
    long = 2 * H
    hh = holes(key)
    f.wall("wall", (0, T / 2), (long, T / 2), 0, DECK, T, hh)
    g.wall("stained_dark", (-0.4, -0.3), (long + 0.4, -0.3), 0, 5, 0.6, [q for q in hh if q[2] < 5], solid=False)
    g.wall("coping", (-0.6, -0.4), (long + 0.6, -0.4), 5, 5.6, 0.8, [q for q in hh if q[2] < 5], solid=False)
    # Sheets of the upper half, in panels with their joints open.
    for i in range(8):
        a, b = i * BAY + 1.9, (i + 1) * BAY - 1.9
        if key == "e" and i in (3, 4):
            continue
        for q in range(2):
            u, v = a + (b - a) * q / 2 + 0.1, a + (b - a) * (q + 1) / 2 - 0.1
            lost = {"w": (3, 4, 8, 9, 10, 13), "s": (0, 3)}.get(key, ())  # Those that the blast of reactor 2 took.
            if 2 * i + q not in lost:
                g.box("clad", u, -0.55, 34, v, 0, 41.8)
            if 2 * i + q + 1 not in lost:
                g.box("clad" if (i + q) % 5 else "clad_light", u, -0.55, 42.0, v, 0, 49.8)
    g.box("steel", 0, -0.9, 33.2, long, 0, 33.8)
    g.box("steel", 0, -0.9, 50, long, 0, 50.6)
    for i in range(9):  # Pillars
        if key == "s" and i in (5, 6):  # The gate is there.
            continue
        c = min(max(i * BAY, 1.8), long - 1.8)
        f.box("smooth", c - 1.8, -2.2, 0, c + 1.8, 0.2, DECK + 2, 0.25, solid=False)
        f.collide(c - 1.8, -2.2, 0, c + 1.8, 0, 24)
        g.box("coping", c - 2.2, -2.6, DECK + 2, c + 2.2, 0.6, DECK + 3)
    f.box("wall", 0, 0, DECK, long, 1.4, DECK + 4)
    g.box("coping", -0.3, -0.4, DECK + 4, long + 0.3, 1.8, DECK + 4.7)
    for a, b, z, _ in slits(key):
        f.put("SlitWindow", (a + b) / 2, 0, z)
    if key != "s":
        for i in (1, 6) if key != "e" else (1,):
            f.put("Louver", (i + 0.5) * BAY, -0.55, 36.5)
            f.put("LouverIn", (i + 0.5) * BAY, T, 36.5, 180)
    if key == "s":
        front(f)
    if key == "n":
        c = 2 * BAY + 6
        parts.ladder(f, c, -1.4, 0.4, DECK + 4.7, 0, cage=True)
        for i, x in enumerate((7 * BAY - 5, 7 * BAY - 9, 7 * BAY - 12)):
            r = (1.3, 0.9, 0.6)[i]
            g.pipe(("steel_yellow", "pipe_white", "rust")[i], [(x, -4, -0.2), (x, -4, 30 + i * 3), (x, 1, 30 + i * 3)], r, 12)
            for z in (8, 18, 27):
                g.box("steel_dark", x - r - 0.3, -4.6, z, x + r + 0.3, 0, z + 0.5)
    if key == "e":
        parts.doorway(f.to((SERVICE[0] + SERVICE[1]) / 2, T / 2, 0.5), 6, 9, T, "DoorGrey", 0)
        f.put("BunkerLamp", (SERVICE[0] + SERVICE[1]) / 2, 0, 11)
        parts.sign(f, "PUMP ROOM", (SERVICE[0] + SERVICE[1]) / 2, 0, 13.6, 8, 1.6, 0, "steel_navy")
        for s in (-1, 1):  # Where the steam goes out.
            for r, m, z in ((4.2, "steel_dark", 0), (3.7, "steel_light", 0.5)):
                g.rod(m, (long / 2 + s * 14, 0.5, 40), (long / 2 + s * 14, -1.2 - z, 40), r, sides=24)


def front(f):
    """The doors of the south side: that of the people, and the gate for the big pieces."""
    g = f.ghost()
    c = (DOOR[0] + DOOR[1]) / 2
    d = f.to(c, 0)
    parts.doorway(d.to(0, T / 2, 0.5), 12, 10.5, T, "DoorGrey", 78, both=True)
    f.box("walk", c - 12, -14, 0, c + 12, 0, 0.5)
    for s in (-1, 1):
        d.box("smooth", s * 10 - 0.9, -12.4, 0.5, s * 10 + 0.9, -10.6, 13, 0.15)
        d.put("BunkerLamp", s * 8, -0.1, 10.5)
    d.box("wall", -12, -13.4, 13, 12, 0, 15)
    g.box("clad", c - 12.2, -13.6, 13.2, c + 12.2, 0, 14.8)
    g.box("coping", c - 12.5, -13.9, 15, c + 12.5, 0, 15.6)
    g.text("paint_white", "REACTOR 1", c, -13.6, 13.4, 1.25)
    for x in (-6, 6):
        d.put("PanelLamp", x, -7, 13)
    shapes.plaque(f, c + BAY, 0, 19.4, 0, 2.8)  # Both over the windows at the sides of the door.
    parts.sign(f, "CONTROLLED AREA\nDOSIMETER REQUIRED", c - BAY, 0, 19.4, 10, 3, 0, "steel_yellow", "paint_black")
    # The gate: two leaves of armor, shut, with the sign over both.
    a, b, _, h = GATE
    m = (a + b) / 2
    parts.frame(f.to(m, T / 2, 0.5), 34, h - 0.5, T, "steel", 1.2, 0.5)
    for s in (-1, 1):
        q = f.to(m + s * 8, 1.4, 0.6)
        q.box("armor", -7.9, -0.5, 0, 7.9, 0.5, h - 2.4, 0.12)
        for z in (0.4, 6.4, 12.4, 18.4, h - 3.4):
            q.ghost().box("steel", -7.7, -0.95, z, 7.7, -0.5, z + 0.8)
        for x in (-7.3, 0, 7.3):
            q.ghost().box("steel", x - 0.4, -0.9, 0.2, x + 0.4, -0.5, h - 2.6)
        parts.hatch(q.tilt(np.array([[1, 0, 0, 0], [0, 0, 1, -0.53], [0, 1, 0, 0], [0, 0, 0, 1.0]]) @ np.diag([1, 1, -1, 1])), "paint_yellow", -7.6, 1.3, 7.6, 5.6, 0, 3.2, 1.0, 0.25)
    shapes.plaque(f, m, 0.45, 15.5, 0, 5.2)
    f.box("coping", a - 3, -2.4, h + 0.6, b + 3, 0, h + 2.4, 0.2, solid=False)
    parts.sign(f, "HEAVY EQUIPMENT GATE", m, 0, h + 4.6, 24, 2.6, 0, "steel_yellow", "paint_black")
    parts.hatch(f, "paint_yellow", a, -13, b, -1, 0.08, 5, 1.7)
    for s in (-1, 1):
        f.drum("steel_yellow", m + s * 19.6, -4, 0, 0.7, 4.4, 12)
        f.put("RedLamp", m + s * 19.4, -0.1, 20)
    # Its number, as big as it can be read from the road.
    g.text("paint_white", "1", 7.5 * BAY, -0.55, 35.6, 17, font="STENCIL")


def drum(k, n, door):
    g = k.ghost()
    point = lambda a, z, side: (math.cos(a) * (R - side * 1.8), math.sin(a) * (R - side * 1.8), z)
    aa = np.linspace(0, 2 * math.pi, n + 1) + 0
    for i in range(n):
        a, b = aa[i], aa[i + 1]
        glass = i % 4 in (1, 2)
        spans = [(DECK + 13, DRUM)] if i in door else [(DECK, 58), (65, DRUM)] if glass else [(DECK, DRUM)]
        for z0, z1 in spans:
            shapes.sheet(g, "wall", "smooth", "smooth", point, [a, b], [z0] * 2, [z1] * 2, 1, R, (glass or i in door,) * 2)
        if glass and i not in door:
            m = (a + b) / 2
            w = 2 * R * math.tan(math.pi / n)
            parts.window(k.to(math.cos(m) * (R - 0.9), math.sin(m) * (R - 0.9), 58, math.degrees(m) + 90), w, 7, 1, 1, "steel_dark", "glass_dark", 0.3, 0.6, solid=False)
    for r, z0, z1, m in ((R + 1.0, DECK + 0.4, DECK + 2.4, "stained_dark"), (R + 0.6, 56, 57, "coping"), (R + 0.6, 66, 67, "coping"), (R + 1.8, DRUM - 1.4, DRUM + 0.8, "clad")):
        gap = z0 < DECK + 14
        shapes.ring(g, m, 0, 0, R - 0.4, r, z0, z1, n, 8.5 if gap else 0, 343 if gap else 360)


def ribs(g, mat, angles, limit=lambda a: 90, w=0.9, out=0.5, bend=None):
    """The meridians of the dome."""
    for a in angles:
        stop = limit(a)
        ts = np.linspace(0, stop, max(2, int(stop / 9) + 1))
        for t0, t1 in zip(ts, ts[1:]):
            p, q = (np.array(dome_at(a, t, 0)) for t in (t0, t1))
            u = np.array([math.cos(a), math.sin(a), 0])
            g.beam(mat, p + u * out * 0.4, q + u * out * 0.4, w, out * 2, up=u)


def dome(k):
    g = k.ghost()
    cap = 80
    for i in range(6):
        aa = np.linspace(2 * math.pi * i / 6, 2 * math.pi * (i + 1) / 6, 17)
        for t0, t1 in ((0, 30), (30, 60), (60, cap)):
            shapes.sheet(g, "dome", "smooth", "smooth", dome_at, aa, np.full(17, t0), np.full(17, t1), 4, 46, (False, False), up=0.86)
    ribs(g, "steel_white", [2 * math.pi * i / 24 for i in range(24)], lambda a: cap)
    for t in (15, 30, 45, 60):
        r, z = R * math.cos(math.radians(t)), DRUM + RISE * math.sin(math.radians(t))
        shapes.ring(g, "steel_white", 0, 0, r - 0.6, r + 0.5, z - 0.4, z + 0.5, 72)
    # The cap, with the vents and its railing.
    r, z = R * math.cos(math.radians(cap)), DRUM + RISE * math.sin(math.radians(cap))
    k.rod("steel_grey", (0, 0, z - 1), (0, 0, z + 1), r + 1, sides=32)
    shapes.round_rail(k, 0, 0, r + 0.6, z + 1, 3.4, 5)
    k.rod("clad", (0, 0, z + 1), (0, 0, z + 6), 5.5, 5, 24)
    g.rod("steel", (0, 0, z + 6), (0, 0, z + 6.6), 6, sides=24)
    for i in range(3):
        a = i * 2.1
        g.pipe("steel_light", [(math.cos(a) * 7.8, math.sin(a) * 7.8, z), (math.cos(a) * 7.8, math.sin(a) * 7.8, z + 3 + i)], 0.7, 10)
    g.rod("steel_light", (0, 0, z + 6), (0, 0, z + 22), 0.25, 0.08, 6)
    g.ball("glow_red", 0, 0, z + 22.4, 0.7, 8, 5)
    k.light(0, 0, z + 24, (1, 0.2, 0.12), 1.6, 40)
    # Steps over the dome, from the roof to the cap.
    a = math.radians(-115)
    u, v = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
    for i in range(46):
        t = 3 + (cap - 4) * i / 46
        p = np.array(dome_at(a, t, 0)) + u * 0.5
        g.beam("grate", p - v * 1.6, p + v * 1.6, 1.0, 0.3)
    for s in (-1.7, 1.7):
        line = [np.array(dome_at(a, t, 0)) + u * 1.2 + v * s for t in np.linspace(2, cap - 1, 14)]
        for p, q in zip(line, line[1:]):
            g.rod("steel", p + (0, 0, 2.8), q + (0, 0, 2.8), 0.14, sides=6, caps=False)
            g.rod("steel", p - u * 0.8, p + (0, 0, 2.8), 0.12, sides=6)
    for i in range(24):  # The dome stops shots.
        q = k.to(0, 0, 0, 360 * (i + 0.5) / 24)
        for t0, t1 in ((0, 28), (28, 56), (56, 88)):
            p0, p1 = (np.array([R * math.cos(math.radians(t)), DRUM + RISE * math.sin(math.radians(t))]) for t in (t0, t1))
            d = p1 - p0
            l = np.hypot(*d)
            m = np.eye(4)
            m[:3, 0], m[:3, 2], m[:3, 3] = (d[1] / l, 0, -d[0] / l), (d[0] / l, 0, d[1] / l), (p0[0], 0, p0[1])
            w = p0[0] * math.pi / 24 + 0.2
            q.collide(-1.6, -w, 0, 0, w, l, m)


def roof(k):
    top = DECK + 0.5
    r = k.to(0, 0, top)
    g = r.ghost()
    r.put("Chiller", -72.5, 14, 0, 90)
    r.put("Chiller", 72.5, 62, 0, 90)
    r.put("Chiller", 72.5, 42, 0, 90)
    for x, y, a in ((-70, 52, 0), (-70, 64, 0)):
        r.box("clad_light", x - 5, y - 4, 0, x + 5, y + 4, 6, 0.15)
        g.box("vent", x - 4.4, y - 4.06, 1, x + 4.4, y - 4, 5.2)
    # A walkway of plates around the drum, with its railing on the outer side.
    shapes.ring(g, "grate", 0, 0, R + 1.8, R + 7.5, 0.05, 0.35, 64, 10, 340)
    for x, y in ((-80, -80), (80, 80), (-80, 80), (80, -80)):
        g.rod("steel_light", (x, y, 0), (x, y, 16), 0.3, 0.12, 6)
        g.ball("glow_red", x, y, 16.3, 0.55, 8, 5)
    g.pipe("pipe_white", [(56, 72, 1.6), (20, 78, 1.6), (-60, 78, 1.6), (-60, 68, 1.6)], 0.9, 10)
    for x in (30, 0, -30):
        g.box("steel_dark", x - 0.5, 76.6, 0, x + 0.5, 79.4, 0.9)
    r.put("Conduit", 0, 83.4, 0, 0)


def duct(k):
    """The air of the hall goes to the striped stack through a pipe over the yard."""
    sx, sy = (a - b for a, b in zip(plan.BUILDINGS["stack"][2:4], plan.BUILDINGS["reactor1"][2:4]))
    z = 42
    g = k.ghost()
    p, q = np.array([-H + 0.5, 58, z]), np.array([sx + 6, sy - 5, z])
    g.rod("duct", p, q, 4.4, sides=24)
    d = (q - p) / np.linalg.norm(q - p)
    long = np.linalg.norm(q - p)
    for s in np.arange(4, long - 2, 9):
        g.rod("steel_light", p + d * s, p + d * (s + 0.7), 4.8, sides=24)
    g.rod("steel_dark", p - d * 0.2, p + d * 1.2, 5.6, sides=24)
    g.rod("steel_dark", q - d * 1.4, q, 5.4, sides=24)
    g.pipe("pipe_white", [p + (2, 5.6, -3.4), q + (-6, 5.6, -3.4)], 0.6, 8)
    for f in (0.32, 0.72):
        c = p + (q - p) * f
        for s in (-1, 1):
            foot = c + np.array([-d[1], d[0], 0]) * s * 6
            k.block("coping", foot[0], foot[1], 0, 3, 3, 1.4, 0.15)
            g.beam("steel_grey", (foot[0], foot[1], 1.2), c + np.array([-d[1], d[0], 0]) * s * 4 + (0, 0, -4), 1.0)
            k.collide(foot[0] - 0.7, foot[1] - 0.7, 0, foot[0] + 0.7, foot[1] + 0.7, 30)
        a, b = (c + np.array([-d[1], d[0], 0]) * s * 5 + (0, 0, -5) for s in (-1, 1))
        g.beam("steel_grey", a, b, 1.0)
        for h in (10, 24):
            a, b = (c * (1, 1, 0) + np.array([-d[1], d[0], 0]) * s * (6 - 2 * h / 38) + (0, 0, h) for s in (-1, 1))
            g.beam("steel_grey", a, b, 0.6)


# ------------------------------------------------------------------------------- Number 2


def standing(key):
    """The edge of what is left of each side of reactor 2, along it."""
    n = shapes.Noise({"s": 31, "e": 32, "n": 33, "w": 34}[key], (24, 6), (9, 4), (3.4, 2.4), (1.5, 1.0))
    shape = {  # (along, height)
        "s": [(0, 36), (18, 30), (34, 12), (48, 2), (122, 1), (138, 10), (152, 26), (170, 40)],
        "e": [(0, 40), (24, 28), (46, 20), (62, 17), (96, 18), (110, 36), (124, 50), (140, 58), (170, 62)],
        "n": [(0, 62), (30, 60), (62, 50), (92, 30), (118, 24), (146, 38), (170, 44)],
        "w": [(0, 44), (22, 34), (50, 15), (86, 11), (118, 20), (150, 34), (170, 36)],
    }[key]
    xs, zs = zip(*shape)
    return lambda s: float(np.interp(s, xs, zs)) + n(s) * min(1, float(np.interp(s, xs, zs)) / 14)


def two(k):
    _, _, x, y, *_ = plan.BUILDINGS["reactor2"]
    k = k.of("Reactor 2").to(x, y)
    g = k.ghost()
    props(k.store)
    rng = np.random.default_rng(86)
    parts.plate(k, "smooth_burnt", -H, -H, H, H, -1, 0.5)
    for key, (a, b) in SIDES.items():
        f = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        ruin(f, key, rng)
    hall(k, rng)
    crown(k, rng)
    core(k.of("Reactor 2 núcleo"), rng)
    fallen(k.of("Escombros reactor 2"), rng)


def ruin(f, key, rng):
    """A side of reactor 2: the same wall, up to where it broke."""
    g = f.ghost()
    long = 2 * H
    top = standing(key)
    hh = [q for q in holes(key) if q is not GATE]
    shapes.broken_wall(f, "concrete_burnt" if key in "sw" else "wall", (0, T / 2), (long, T / 2), 0, lambda s: min(DECK + 3, top(s)), T, hh, "concrete_burnt", "rubble", rebar=0.75)
    shapes.broken_wall(g, "stained_dark", (-0.4, -0.3), (long + 0.4, -0.3), 0, lambda s: min(5.2, top(s) - 0.6), 0.6, [q for q in hh if q[2] < 5], edge="rubble_dark", solid=False)
    for i in range(8):
        a, b = i * BAY + 1.9, (i + 1) * BAY - 1.9
        for q in range(2):
            u, v = a + (b - a) * q / 2 + 0.1, a + (b - a) * (q + 1) / 2 - 0.1
            for z0, z1 in ((34, 41.8), (42, 49.8)):
                if min(top(u), top(v), top((u + v) / 2)) > z1 + 0.5 and rng.random() < 0.62:
                    m = "clad_burnt" if rng.random() < 0.5 else "clad"
                    if rng.random() < 0.3:  # Hangs from one corner.
                        w = f.to(u, 0.15, z1)
                        t = np.eye(4)
                        e = math.radians(rng.uniform(-24, -8))
                        t[0, 0], t[0, 2], t[2, 0], t[2, 2] = math.cos(e), -math.sin(e), math.sin(e), math.cos(e)
                        w.tilt(t).ghost().box(m, 0, -0.75, -(z1 - z0), v - u, -0.2, 0)
                    else:
                        g.box(m, u, -0.55, z0, v, 0, z1)
    for i in range(9):  # Pillars: a bit higher than the wall that they held.
        c = min(max(i * BAY, 1.8), long - 1.8)
        h = min(DECK + 2, max(4, top(c) + rng.uniform(1, 9)))
        pillar(f, rng, "smooth_burnt", c, -1.0, 0, h, 3.6, 2.4)
        f.collide(c - 1.8, -2.2, 0, c + 1.8, 0, min(24, h))
    for a, b, z, _ in slits(key):
        if min(top(a), top(b)) > z + SLIT[1] + 1 and rng.random() < 0.55:
            f.put("SlitWindow", (a + b) / 2, 0, z)  # aftermath.py breaks its glass.


def pillar(k, rng, mat, x, y, z0, z1, w, d, bars=5):
    """A concrete column that ends in a break, if it is not whole."""
    a, b = w / 2, d / 2
    low = [(x - a, y - b, z0), (x + a, y - b, z0), (x + a, y + b, z0), (x - a, y + b, z0)]
    cut = [z1 - rng.uniform(0, 0.8 * w) for _ in range(4)]
    k.ghost().mesh(mat, low + [(p[0], p[1], h) for p, h in zip(low, cut)], [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    k.ghost().mesh("rubble", [(p[0], p[1], h) for p, h in zip(low, cut)] + [(x, y, max(cut) + 0.3)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    for i in range(bars):
        p = np.array([x + rng.uniform(-a, a) * 0.8, y + rng.uniform(-b, b) * 0.8, min(cut) + 0.5])
        shapes.bar(k.ghost(), rng, p, p + 0.05, long=(1.2, 4.5), r=0.12)


def edge_of_hall(a):
    """How far the floor of the hall of reactor 2 goes: at the south it fell with the wall."""
    full = shapes.square(H - T, a)
    d = abs((math.degrees(a) + 90 + 180) % 360 - 180)  # From the south.
    if d > 62:
        return full
    n = _hall(a * 45)
    return min(full, WELL + 9 + (full - WELL - 9) * max(0, (d - 26) / 36) ** 1.5 + n)


_hall = shapes.Noise(44, (17, 4), (6, 2.6), (2.5, 1.2), around=2 * math.pi * 45)


def hall(k, rng):
    """The floor of the hall over its columns, that can be seen from the south, and what is left of the ceiling."""
    g = k.ghost()
    n = 160
    aa = np.linspace(0, 2 * math.pi, n + 1)
    lip = shapes.Noise(45, (11, 1.4), (4, 1.2), around=2 * math.pi * WELL)
    inner = lambda a: WELL + 1.2 + max(-0.8, lip(a * WELL))
    shapes.around_hole(g, "smooth_burnt", "concrete_burnt", "rubble", inner, edge_of_hall, HALL - 2.4, HALL, aa)
    for i in range(48):  # Its collision.
        a = 2 * math.pi * (i + 0.5) / 48
        q = k.to(0, 0, 0, math.degrees(a))
        r0, r1 = inner(a) + 0.5, edge_of_hall(a) - 0.5
        for u, v in ((r0, (r0 + r1) / 2), ((r0 + r1) / 2, r1)):
            if v - u > 1:
                q.collide(u, -v * math.pi / 48, HALL - 2.4, v, v * math.pi / 48, HALL)
    for i in range(n):
        a = (aa[i] + aa[i + 1]) / 2
        if edge_of_hall(a) < shapes.square(H - T, a) - 2 and rng.random() < 0.8:
            r = edge_of_hall(a)
            c, s = math.cos(a), math.sin(a)
            shapes.bar(g, rng, (c * r, s * r, HALL - 2), (c * r, s * r, HALL - 0.4), (c, s, 0), (1, 5), 0.13)
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, y = i * 24, j * 24
            r = math.hypot(x, y)
            if r < WELL + 4:
                continue
            a = math.atan2(y, x)
            if r < edge_of_hall(a) - 2:
                k.block("stained_dark", x, y, 0.5, 3, 3, HALL - 2.9)
                g.block("stained_dark", x, y, HALL - 4.4, 5, 5, 2)
            elif not (abs(x) < 27 and y < 0):  # The way up is there.
                pillar(k, rng, "stained_dark", x, y, 0.5, rng.uniform(5, 15), 3, 3)
                k.collide(x - 1.4, y - 1.4, 0, x + 1.4, y + 1.4, 9)
    # Of the ceiling at the height of the gallery, only the corner of the north-east.
    e = shapes.Noise(46, (15, 5), (6, 3), (2.4, 1.2))
    outer = lambda a: shapes.square(H - 0.5, a)
    lim = lambda a: R - 2 if math.radians(16) < a < math.radians(88) else R - 2 + 26
    some = np.linspace(math.radians(4), math.radians(103), 56)
    fade = lambda a: min(1, min(a - some[0], some[-1] - a) / 0.3)
    shapes.around_hole(g, "gravel", "bunker_dark", "rubble", lambda a: min(outer(a) - 2, R - 2 + (1 - fade(a)) * (outer(a) - R) + max(0, e(a * 70)) * (1.4 - fade(a))), outer, DECK - 2, DECK + 0.5, some)
    for i in range(8):
        a = math.radians(18 + i * 9.4)
        q = k.to(0, 0, 0, math.degrees(a))
        q.collide(R + 2, -6, DECK - 2, outer(a) - 2, 6, DECK + 0.5)
    for i in range(1, len(some) - 1, 1):
        a = some[i]
        if fade(a) < 1 and rng.random() < 0.8:
            r = R + (1 - fade(a)) * (outer(a) - R)
            c, s = math.cos(a), math.sin(a)
            shapes.bar(g, rng, (c * r, s * r, DECK - 1.6), (c * r, s * r, DECK), (-c, -s, 0), (2, 7), 0.15)


def drum_left(a):
    """The height up to which the drum of reactor 2 stands, in degrees around it."""
    d = math.degrees(a)
    return float(np.interp(d, (8, 20, 34, 88, 100, 110), (DECK, 58, 71, 71, 60, DECK)))


def dome_left(a):
    """And its dome, in degrees of its own height."""
    d = math.degrees(a)
    return float(np.interp(d, (30, 40, 52, 66, 78, 88), (0, 20, 36, 44, 24, 0)))


def crown(k, rng):
    """What is left of the drum and of the dome, over the north-east corner, and the ribs that lost their concrete."""
    g = k.ghost()
    point = lambda a, z, side: (math.cos(a) * (R - side * 1.8), math.sin(a) * (R - side * 1.8), z)
    noise = shapes.Noise(47, (9, 2.4), (3.4, 1.6), (1.4, 0.8))
    aa = np.radians(np.linspace(9, 109, 101))
    high = np.array([max(DECK, min(DRUM, drum_left(a) + (noise(a * R) if drum_left(a) < DRUM else 0))) for a in aa])
    shapes.sheet(g, "wall", "concrete_burnt", "rubble", point, aa, np.full(len(aa), DECK), high, 3, R)
    for i in range(0, 100, 7):
        m = float(aa[i : i + 8].mean())
        h = float(high[i : i + 8].mean())
        if h > DECK + 2:
            k.to(0, 0, 0, math.degrees(m)).collide(R - 1.8, -3.6, DECK, R, 3.6, h)
    wave = shapes.Noise(48, (8, 5), (3, 3), (1.3, 1.4))
    aa = np.radians(np.linspace(31, 87, 85))
    high = np.array([max(1.0, dome_left(a) + wave(a * R) * min(1, dome_left(a) / 12)) for a in aa])
    shapes.sheet(g, "dome_burnt", "concrete_burnt", "rubble", dome_at, aa, np.zeros(len(aa)), high, 7, 46, up=0.86)
    for i in range(0, len(aa) - 1):
        if rng.random() < 0.7:
            p, q = (np.array(dome_at(aa[i], high[i], s)) for s in (0, 1))
            t = np.array(dome_at(aa[i], high[i] + 4, 0)) - np.array(dome_at(aa[i], high[i], 0))
            shapes.bar(g, rng, p, q, t / np.linalg.norm(t), (1.5, 6), 0.14)
    # Bare ribs: some go on over the hole, as a cage, and the rest are bent out.
    for i in range(24):
        a = 2 * math.pi * i / 24
        d = math.degrees(a)
        if 5 < d < 112:
            stop = rng.uniform(48, 82) if 28 < d < 95 else rng.uniform(16, 40)
            if drum_left(a) < DRUM - 2:
                g.beam("rust", (math.cos(a) * R, math.sin(a) * R, drum_left(a) - 1), dome_at(a, 0, 0), 0.9)
            u = np.array([math.cos(a), math.sin(a), 0])
            ts = np.linspace(0, stop, max(3, int(stop / 7)))
            p = np.array(dome_at(a, 0, 0))
            for j, t in enumerate(ts[1:], 1):
                drop = max(0, j / len(ts) - 0.55) ** 2 * 26
                q = np.array(dome_at(a, t, 0)) + u * drop * 0.6 - (0, 0, drop)
                g.beam("rust", p, q, 0.9, 1.0, up=u)
                p = q
    for t, d0, d1 in ((15, 14, 104), (30, 24, 98), (45, 34, 90)):
        r, z = R * math.cos(math.radians(t)), DRUM + RISE * math.sin(math.radians(t))
        shapes.ring(g, "rust", 0, 0, r - 0.5, r + 0.45, z - 0.35, z + 0.45, 72, d0, d1 - d0)


def core(k, rng):
    """The open shaft: what melted at its bottom, the lid that fell back on edge, and the tubes torn with it."""
    g = k.ghost()
    n = 72
    # Its wall goes from the ground to the hall, open where the melt came out.
    point = lambda a, z, side: (math.cos(a) * (WELL + 2 - side * 2), math.sin(a) * (WELL + 2 - side * 2), z)
    jag = shapes.Noise(51, (9, 3), (3, 1.8), (1.4, 0.8), around=2 * math.pi * WELL)
    aa = np.radians(np.linspace(-68, 248, n + 1))
    rim = np.array([HALL + 0.6 + jag(a * WELL) * 0.8 - 7 * max(0, 1 - min(a - aa[0], aa[-1] - a) / 0.5) for a in aa])
    shapes.sheet(g, "burnt", "burnt_dark", "burnt_dark", point, aa, np.full(n + 1, 0.4), rim, 3, WELL)
    for i in range(0, n, 3):
        m = float((aa[i] + aa[i + 3]) / 2)
        w = WELL * 1.12 * math.radians(316) / n * 1.5 + 0.2
        k.to(0, 0, 0, math.degrees(m)).collide(WELL, -w, 0, WELL + 2, w, float(rim[i : i + 4].mean()))
    # The melt: a skin of slag with fire in its cracks, higher in the middle, and its tongue towards the south.
    def height(x, y):
        r = math.hypot(x, y)
        pool = 5.6 - 1.6 * (r / WELL) ** 2 if r < WELL + 0.5 else 0
        w = 11 + 7 * min(1, max(0, (-y - WELL) / 40))
        way = 4.2 * (1 - max(0, (-y - WELL) / 47)) ** 0.7 * (1 - min(1, abs(x + 32 * math.sin(max(0, -y - WELL) / 30) * 1.0) / w) ** 3) if -WELL - 47 < y < -WELL + 6 and abs(x + 32 * math.sin(max(0, -y - WELL) / 30)) < w else 0
        return max(pool, way)

    shapes.heap(k, "corium", (-52, -76, 32, 28), height, 2.4, 7, 0.5, 0.45)
    crust = shapes.over(k.store, k.zone, ("corium",))
    at = k.m[:3, 3]

    def lay(pts, up):  # On the skin as it is, with its bumps.
        out = []
        for q in pts:
            z = crust(at[0] + q[0], at[1] + q[1])
            out.append((q[0], q[1], up + (z - at[2] if z is not None else height(q[0], q[1]))))
        return out

    for i in range(120):  # Where it still burns.
        a, r = rng.uniform(0, 2 * math.pi), WELL * 0.86 * math.sqrt(rng.random())
        x, y = math.cos(a) * r, math.sin(a) * r
        s = rng.uniform(0.9, 3.4)
        pts = [(x + math.cos(t) * s * rng.uniform(0.4, 1.1), y + math.sin(t) * s * rng.uniform(0.4, 1.1)) for t in np.linspace(0, 2 * math.pi, 7, endpoint=False)]
        z = height(x, y) + 0.9
        g.mesh("glow_core", lay(pts, 0.07) + [(x, y, max(lay([(x, y)], 0.1)[0][2], min(z, float(np.mean([q[2] for q in lay(pts, 0.2)])))))], [(j, (j + 1) % 7, 7) for j in range(7)])
    for y in (-34, -42, -50, -58, -65):
        x = -32 * math.sin((-y - WELL) / 30)
        for _ in range(4):
            u, v, s = x + rng.uniform(-6, 6), y + rng.uniform(-4, 4), rng.uniform(0.5, 1.5)
            z = height(u, v) + 0.75
            pts = [(u + math.cos(t) * s * rng.uniform(0.4, 1.1), v + math.sin(t) * s * rng.uniform(0.4, 1.1), z) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
            g.mesh("glow_core", lay(pts, 0.07) + lay([(u, v)], 0.14), [(j, (j + 1) % 6, 6) for j in range(6)])
    k.collide(-WELL * 0.7, -WELL * 0.7, 0, WELL * 0.7, WELL * 0.7, 4.6)
    k.light(0, -10, 12, (1, 0.34, 0.03), 1.6, 80)
    k.light(4, -24, 30, (1, 0.34, 0.03), 0.7, 100)
    k.light(-40, 0, 28, (1, 0.32, 0.07), 5, 70)  # What it paints on the walls around.
    k.light(44, 6, 28, (1, 0.32, 0.07), 5, 70)
    k.mark("CoreGlow", 0, 0, HALL, 0, radius=WELL, color="FF7A26")  # In the game: a column of light and sparks.
    for i in range(26):  # Fire in the wall of the shaft and in the edge of the hall.
        a = math.radians(rng.uniform(-60, 240))
        r0, r1 = WELL + 2.05, WELL + rng.uniform(4, 11)
        d = np.array([math.cos(a), math.sin(a)])
        e = np.array([-d[1], d[0]])
        w = rng.uniform(0.25, 0.7)
        m = d * (r0 + r1) / 2 + e * rng.uniform(-1.4, 1.4)
        if r1 < edge_of_hall(a if a < math.pi else a - 2 * math.pi) - 3:
            g.mesh("glow_core", [(*(d * r0 - e * w), HALL + 0.04), (*(m - e * w), HALL + 0.04), (*(d * r1), HALL + 0.04), (*(m + e * w * 0.6), HALL + 0.04), (*(d * r0 + e * w), HALL + 0.04)], [(0, 1, 2, 3, 4)])
    k.light(-18, -50, 8, (1, 0.45, 0.14), 2.4, 40)
    for _ in range(90):  # Graphite of the core
        a, r = rng.uniform(0, 2 * math.pi), abs(rng.normal(0, 26)) + 5
        x, y = math.cos(a) * r, math.sin(a) * r
        if WELL - 2 < r < WELL + 4:
            continue
        z = height(x, y) + 0.4 if r < WELL else HALL if r < edge_of_hall(a if a < math.pi else a - 2 * math.pi) - 2 else 0.5
        s = rng.uniform(0.9, 1.6)
        q = k.to(x, y, z - 0.1, rng.uniform(0, 360))
        q.ghost().box("graphite", -s, -s * 0.5, 0, s, s * 0.5, s, 0.08)
    lid(k, rng)


def lid(k, rng):
    """The upper shield, of two thousand tons in the real one: it flew and came back to rest on its edge. It leans on the
    back of the shaft, for the fire to be in front of it and to light its face, as seen from the slope and from the arena."""
    r, t = 24.5, 5.0
    m = np.eye(4)
    e = math.radians(66)
    c, s = math.cos(e), math.sin(e)
    m[:3, 1], m[:3, 2] = (0, c, s), (0, -s, c)
    m = kit.turn(-14, (4.0, 21.0, 27.5)) @ m
    f = k.tilt(m)
    g = f.ghost()
    g.rod("burnt", (0, 0, -t / 2), (0, 0, t / 2), r, sides=56)
    for z in (-t / 2 + 0.2, t / 2 - 0.9):
        g.rod("burnt_dark", (0, 0, z), (0, 0, z + 0.7), r + 0.5, sides=56)
    g.rod("burnt_dark", (0, 0, t / 2), (0, 0, t / 2 + 0.04), 23.4, sides=48)
    low = [(math.cos(a) * 23, math.sin(a) * 23, t / 2 + 0.06) for a in np.radians(np.linspace(166, 374, 33))]
    g.mesh("glow_ember", low, [tuple(range(33))])  # Its lower part is still hot: one sees it between the heads.
    i = 0
    for x in np.arange(-22, 22.1, 2.5):  # The heads of its channels, in the colours of the third reference.
        for y in np.arange(-22, 22.1, 2.5):
            if math.hypot(x, y) > 22.4:
                continue
            i += 1
            dice = rng.random()
            if dice < 0.2:
                if y > 5:  # The upper ones are cold, and the lower ones are holes with fire.
                    g.box("burnt_dark", x - 1.25, y - 1.25, t / 2, x + 1.25, y + 1.25, t / 2 + 0.12)
                continue
            mat = ("burnt_dark", "steel_dark", "burnt", "steel_slate")[i % 4] if dice < 0.74 else "paint_red" if dice < 0.82 else "paint_yellow" if dice < 0.9 else "plastic_blue" if dice < 0.94 else "steel_dark"
            h = 0.35 if dice < 0.94 else 0.9
            g.box(mat, x - 1.12, y - 1.12, t / 2, x + 1.12, y + 1.12, t / 2 + h)
    for _ in range(120):  # Torn tubes, that hang from its lower side and some from the upper one.
        a, d = rng.uniform(0, 2 * math.pi), (r - 1.5) * math.sqrt(rng.random())
        x, y = math.cos(a) * d, math.sin(a) * d
        s = -1 if rng.random() < 0.72 else 1
        p = np.array([x, y, s * t / 2])
        l = rng.uniform(2, 11) * (1 if s < 0 else 0.6)
        q = p + (rng.normal(0, 0.12 * l), rng.normal(0, 0.12 * l), s * l * 0.55)
        w = q + (rng.normal(0, 0.3 * l), rng.normal(0, 0.3 * l), s * l * 0.4)
        mat = ("rust", "burnt", "steel_light")[rng.integers(3)]
        g.rod(mat, p, q, 0.24, sides=6, caps=False)
        g.rod(mat, q, w, 0.24, sides=6)
    f.collide(-r * 0.86, -r * 0.72, -t / 2, r * 0.86, r * 0.72, t / 2)
    f.collide(-r * 0.5, -r * 0.95, -t / 2, r * 0.5, r * 0.95, t / 2)


def truss(k, mat, p, q, high=5.0, w=0.7):
    """A beam of the roof made of bars."""
    p, q = np.array(p, float), np.array(q, float)
    d = q - p
    long = np.linalg.norm(d)
    d /= long
    side = np.cross(d, (0, 0, 1))
    side /= np.linalg.norm(side)
    up = np.cross(side, d)
    n = max(3, round(long / 6))
    g = k.ghost()
    g.beam(mat, p, q, w)
    g.beam(mat, p + up * high, q + up * high, w)
    for i in range(n + 1):
        a = p + d * long * i / n
        g.beam(mat, a, a + up * high, w * 0.6, up=d)
        if i < n:
            b = p + d * long * (i + 1) / n
            g.beam(mat, *((a, b + up * high) if i % 2 else (a + up * high, b)), w * 0.6, up=side)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = d, -side, up, p
    k.collide(0, -0.5, 0, long, 0.5, high, m)


def fallen(k, rng):
    """What came down: beams of the roof, the crane of the fuel, slabs, and the slope of rubble that goes up to the hall."""
    g = k.ghost()
    for p, q in (((-70, 30, HALL), (-30, 74, 41)), ((-76, -20, HALL), (-46, 44, HALL + 1)), ((38, 66, HALL + 0.4), (72, 2, 36)), ((44, -30, HALL), (76, -60, 25)), ((-62, -58, 0.5), (-40, -10, 21))):
        truss(k, "rust", p, q)
    # The crane that loads the fuel: its bridge has a leg on the floor and the other end on the wall.
    c = k.to(-2, 48, HALL, 6)
    for x in (-34, 34):
        for y in (-5, 5):
            if x < 0:
                g_ = c.ghost()
                g_.beam("steel_yellow", (x, y, 0), (x + 2, y * 0.6, 22), 1.6)
        c.collide(-35, -6, 0, -32, 6, 20)
    a, b = np.array([-36, 0, 22.0]), np.array([40, 6, 3.0])
    for s in (-3.4, 3.4):
        c.ghost().beam("steel_yellow", a + (0, s, 0), b + (0, s, 0), 1.6, 3.4)
    for i in range(8):
        p = a + (b - a) * (i + 0.5) / 8
        c.ghost().beam("steel_yellow", p - (0, 3.4, 0), p + (0, 3.4, 0), 0.8, 1.6)
    t = c.to(6, 2, 11.4, 0)
    t.box("steel_grey", -5, -4.4, 0, 5, 4.4, 5.5, 0.2)
    t.ghost().rod("steel_light", (0, 0, 0), (1.5, -0.5, -9), 1.5, 1.2, 14)
    t.ghost().box("steel_yellow", -5.2, -4.6, 1.8, 5.2, 4.6, 3)
    # The way up. The floor of the arena is at -y.
    y0, y1 = -H - 44, -WELL - 12
    slope = lambda y: (HALL + 0.6) * min(1, max(0, (y - y0) / (y1 - y0)))
    noise = shapes.Noise(61, (14, 2.4), (6, 1.4))
    way = lambda x, y: max(0, slope(y) * min(1, max(0, (34 + noise(y) * 2 - abs(x - 14)) / 13)) + 0.5 * noise(x * 1.7 + y))
    shapes.heap(k, "rubble", (-24, y0, 54, y1 + 3), way, 3.4, 5, 0.55)
    skin, o = shapes.over(k.store, k.zone, ("rubble",)), k.m[:3, 3]
    l = math.hypot(HALL + 0.4, y1 - y0)
    e = math.atan2(HALL + 0.4, y1 - y0)
    m = np.eye(4)
    m[1:3, 1:3] = [[math.cos(e), -math.sin(e)], [math.sin(e), math.cos(e)]]
    m[:3, 3] = (14, y0, 0)
    k.collide(-23, 0, -3, 23, l, 0, m)
    for _ in range(150):  # Over it, small ones where people walk and bigger ones at its sides.
        x, y = rng.uniform(-24, 52), rng.uniform(y0 - 4, y1)
        side = abs(x - 14) > 20
        shapes.chunk(k, rng, ("rubble", "rubble_dark", "stained_dark")[rng.integers(3)], x, y, max(0.0, (skin(o[0] + x, o[1] + y) or o[2]) - o[2]) - 0.2, rng.uniform(2, 7) if side else rng.uniform(0.5, 1.7), side, deep=0.35 if side else 0.9)
    for x, y, w, d, t in ((-20, -98, 19, 13, 2.4), (48, -104, 22, 14, 2.4), (-34, -76, 16, 12, 2.4), (58, -80, 15, 17, 2), (-62, -100, 20, 15, 2.2), (-6, -122, 13, 9, 1.8)):
        shapes.slab_piece(k, rng, "smooth_burnt", x, y, 0, w, d, t)
    for _ in range(70):  # In the hall
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(WELL + 6, H - 8)
        x, y = math.cos(a) * r, math.sin(a) * r
        if r > edge_of_hall(a if a < math.pi else a - 2 * math.pi) - 4 or max(abs(x), abs(y)) > H - 7:
            continue
        s = 0.7 + 5.5 * rng.random() ** 3
        shapes.chunk(k, rng, "rubble" if rng.random() < 0.7 else "rubble_dark", x, y, HALL, s, s > 2.4)


def build(k):
    one(k)
    two(k)
