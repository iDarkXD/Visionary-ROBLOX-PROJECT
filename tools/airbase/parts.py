"""What is used all over the base: rails, ladders, stairs, windows, doors, lamps, signs and marks on the floor."""

import math

import numpy as np

import kit


def rail(k, path, z=0, high=3.6, mat="steel", bars=3, every=6, r=0.12, solid=True, posts=True):
    """A railing along a path of (x, y) or (x, y, z)."""
    path = [np.array(p if len(p) == 3 else (*p, z), float) for p in path]
    for a, b in zip(path, path[1:]):
        length = np.linalg.norm(b - a)
        if length < 0.05:
            continue
        for i in range(bars):
            h = high * (i + 1) / bars
            k.rod(mat, a + (0, 0, h), b + (0, 0, h), r * (1.25 if i == bars - 1 else 0.8), sides=6, caps=False)
        if posts:
            count = max(1, round(length / every))
            for i in range(count + 1):
                p = a + (b - a) * i / count
                k.rod(mat, p, p + (0, 0, high), r * 1.3, sides=6)
        if solid:
            yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            flat = math.hypot(b[0] - a[0], b[1] - a[1])
            low, top = min(a[2], b[2]), max(a[2], b[2])
            if top - low < 0.1:
                k.to(a[0], a[1], low, yaw).collide(0, -0.15, 0, flat, 0.15, high)


def ladder(k, x, y, z0, z1, yaw=0, cage=False, mat="steel", w=2.2):
    """A ladder against a wall that is at +y. Climbed from -y."""
    l = k.to(x, y, 0, yaw).ghost()
    for s in (-1, 1):
        l.box(mat, s * w / 2 - 0.12, -0.2, z0, s * w / 2 + 0.12, 0.2, z1 + 3)
    n = int((z1 - z0) / 1.3)
    for i in range(n + 1):
        h = z0 + 0.7 + i * 1.3
        if h < z1 + 2.6:
            l.rod(mat, (-w / 2, 0, h), (w / 2, 0, h), 0.1, sides=6, caps=False)
    for h in np.arange(z0 + 2, z1, 8):
        for s in (-1, 1):
            l.box(mat, s * w / 2 - 0.1, 0, h, s * w / 2 + 0.1, 0.8, h + 0.25)
    if cage:
        ring = [(w / 2, 0), *[(math.cos(a) * w * 0.75, -0.2 - math.sin(a) * w * 1.15) for a in np.linspace(0, math.pi, 9)], (-w / 2, 0)]
        for h in np.arange(z0 + 8, z1 + 3, 4):
            for a, b in zip(ring, ring[1:]):
                l.beam(mat, (*a, h), (*b, h), 0.1, 0.35)
        for p in ring[2:-2:2]:
            l.beam(mat, (*p, z0 + 8), (*p, z1 + 2.8), 0.1, 0.25, up=(1, 0, 0))
    k.mark("Ladder", x, y, z0, yaw, height=float(z1 - z0), width=w)


def stairs(k, w, rise, run, mat="smooth", side="steel", kind="solid", rails=(True, True), step=1.15, rail_mat="steel"):
    """A flight that goes up to +y from the origin, w wide, centred in x. `kind`: solid (concrete) or open (metal)."""
    n = max(2, round(rise / step))
    h, d = rise / n, run / n
    g = k.ghost()
    for i in range(n):
        if kind == "solid":
            g.box(mat, -w / 2, i * d, max(0, i * h - 1.6), w / 2, (i + 1) * d, (i + 1) * h)
            g.box("steel_dark", -w / 2, i * d - 0.06, (i + 1) * h - 0.16, w / 2, i * d + 0.25, (i + 1) * h + 0.03)
        else:
            g.box(mat, -w / 2, i * d - 0.15, (i + 1) * h - 0.22, w / 2, (i + 1) * d, (i + 1) * h)
    angle = math.atan2(rise, run)
    if kind != "solid":
        for s in (-1, 1):
            g.beam(side, (s * (w / 2 + 0.15), -0.2, h * 0.3), (s * (w / 2 + 0.15), run, rise - h * 0.4), 0.3, 1.3)
    for s, on in zip((-1, 1), rails):
        if on:
            x = s * (w / 2 - 0.25 if kind == "solid" else w / 2 + 0.15)
            rail(g, [(x, d / 2, h), (x, run, rise)], high=3.4, bars=2, mat=rail_mat, solid=False)
    m = np.eye(4)
    c, s = math.cos(angle), math.sin(angle)
    m[1:3, 1:3] = [[c, -s], [s, c]]
    k.collide(-w / 2, 0, -1, w / 2, math.hypot(rise, run), 0, m)


def window(k, w, h, cols, rows, frame="steel_dark", glass="glass", t=0.35, deep=0.5, bar=0.22, solid=True):
    """A window with bars, centred in x, standing on z = 0 and flat on y = 0."""
    g = k.ghost()
    for s in (-1, 1):
        g.box(frame, s * w / 2, -deep / 2, 0, s * (w / 2 - t), deep / 2, h)
    g.box(frame, -w / 2, -deep / 2, 0, w / 2, deep / 2, t)
    g.box(frame, -w / 2, -deep / 2, h - t, w / 2, deep / 2, h)
    for i in range(1, cols):
        x = -w / 2 + w * i / cols
        g.box(frame, x - bar / 2, -deep / 3, t, x + bar / 2, deep / 3, h - t)
    for i in range(1, rows):
        z = h * i / rows
        g.box(frame, -w / 2 + t, -deep / 3, z - bar / 2, w / 2 - t, deep / 3, z + bar / 2)
    g.box(glass, -w / 2 + t * 0.5, -0.06, t * 0.5, w / 2 - t * 0.5, 0.06, h - t * 0.5)
    k.store.panes[id((g.prop["solids"] if g.prop is not None else k.store.solids[k.zone])[glass][-1][0])] = (cols, rows)
    if solid:
        k.collide(-w / 2, -0.2, 0, w / 2, 0.2, h)


def frame(k, w, h, thick, mat="steel", t=0.6, out=0.25):
    """The lining of a door hole, centred in x, through a wall whose middle is y = 0."""
    g, d = k.ghost(), thick / 2 + out
    for s in (-1, 1):
        g.box(mat, s * w / 2, -d, 0, s * (w / 2 - t), d, h)
    g.box(mat, -w / 2, -d, h - t, w / 2, d, h)


def door_props(store):
    """Doors that turn on their hinge, at the origin: the leaf goes to +x."""
    p = kit.prop(store, "GlassDoorSlim")  # Of the partitions of glass.
    for a, b, c, d in ((0, 0, 0.3, 8.8), (5.0, 0, 5.3, 8.8), (0.3, 0, 5.0, 0.7), (0.3, 8.5, 5.0, 8.8)):
        p.box("steel_dark", a, -0.1, b, c, 0.1, d)
    p.box("glass_armor", 0.3, -0.05, 0.7, 5.0, 0.05, 8.5)
    for s in (-1, 1):
        p.ghost().rod("alloy", (4.8, s * 0.3, 3.2), (4.8, s * 0.3, 5.4), 0.08, sides=8)
        for z in (3.4, 5.2):
            p.ghost().rod("alloy", (4.8, 0, z), (4.8, s * 0.3, z), 0.06, sides=6)
    for name, w, h, mat, glass in (("Door", 5.0, 8.6, "steel_green", True), ("DoorGrey", 5.0, 8.6, "steel_grey", False), ("DoorWood", 5.0, 8.6, "wood", False), ("DoorWhite", 5.0, 8.6, "steel_white", True)):
        p = kit.prop(store, name).ghost()
        if glass:
            p.wall(mat, (0.06, 0), (w - 0.06, 0), 0.08, h - 0.05, 0.36, [(1.5, 3.5, 5.2, 7.4)])
            p.box("glass_armor", 1.5, -0.05, 5.2, 3.5, 0.05, 7.4)
            for s in (-1, 1):
                for a, b, c, d in ((1.35, 5.05, 3.65, 5.25), (1.35, 7.35, 3.65, 7.55), (1.35, 5.05, 1.55, 7.55), (3.45, 5.05, 3.65, 7.55)):
                    p.box("steel_dark", a, 0.17 * s, b, c, 0.24 * s, d)
        else:
            p.box(mat, 0.06, -0.18, 0.08, w - 0.06, 0.18, h - 0.05)
        for s in (-1, 1):
            p.box("alloy", 0.4, 0.18 * s, 0.3, w - 0.4, 0.23 * s, 1.5)
            p.box("alloy", w - 0.95, 0.18 * s, 3.3, w - 0.45, 0.26 * s, 4.7)
            p.box("alloy", w - 1.7, 0.42 * s, 3.95, w - 0.6, 0.56 * s, 4.12)
            p.box("alloy", w - 0.8, 0.2 * s, 3.95, w - 0.62, 0.56 * s, 4.12)
        for z in (1.2, 4.2, 7.2):
            p.rod("steel_dark", (0.05, 0.2, z), (0.05, 0.2, z + 0.7), 0.12, sides=6)
        p.solid = True
        p.collide(0.06, -0.18, 0.08, w - 0.06, 0.18, h - 0.05)


def glazed(k, start, end, doors=(), swing=78, mat="steel_dark", high=11):
    """An office partition of glass between two points. doors: (where along it, words of its sign); they open to the
    left of who goes from start to end, or to the right if swing is negative."""
    d = np.array(end, float) - np.array(start, float)
    long = float(np.hypot(*d))
    f = k.to(start[0], start[1], 0.06, math.degrees(math.atan2(d[1], d[0])))
    w, h = 5.4, 9
    gaps = sorted((c - w / 2, c + w / 2, words) for c, words in doors)
    edges = [0] + [x for a, b, _ in gaps for x in (a, b)] + [long]
    for a, b in zip(edges[::2], edges[1::2]):
        n = max(1, round((b - a) / 6))
        f.box("glass_armor", a, -0.08, 0.4, b, 0.08, high - 0.4)
        f.box(mat, a, -0.16, 0, b, 0.16, 0.4)
        f.ghost().box(mat, a, -0.12, 3.3, b, 0.12, 3.5)
        for i in range(n + 1):
            x = min(max(a + (b - a) * i / n, a + 0.16), b - 0.16)
            f.box(mat, x - 0.16, -0.18, 0, x + 0.16, 0.18, high - 0.4)
    f.box(mat, 0, -0.18, high - 0.4, long, 0.18, high)
    for a, b, words in gaps:
        f.box("glass_armor", a, -0.08, h + 0.3, b, 0.08, high - 0.4)
        f.box(mat, a, -0.18, h, b, 0.18, h + 0.3)
        f.put("GlassDoorSlim", a + 0.05, 0, 0, swing, tag="door")
        f.mark("Door", a + 0.05, 0, 0, 0, width=w - 0.1, height=h)
        s = -1 if swing > 0 else 1  # The sign goes on the side of who arrives.
        sign(f, words, (a + b) / 2, s * 0.2, h + 0.75, 5, 0.9, 0 if s < 0 else 180, "steel_navy", border=False)


def doorway(k, w, h, thick, leaf="DoorGrey", swing=0, trim="steel", both=False):
    """A frame with its leaf, or two. The hole of the wall is w by h, centred in x. swing: how much it is open."""
    frame(k, w, h, thick, trim, t=0.4)
    inner = w - 0.8
    count = 2 if both else 1
    s = inner / count / 5.0
    for i in range(count):
        left = i == 0
        x = -inner / 2 if left else inner / 2
        k.put(leaf, x, 0, 0, swing if left else 180 - swing, 1 if abs(s - 1) < 0.12 else s, tag="door")
        k.mark("Door", x, 0, 0, 0 if left else 180, width=inner / count, height=h - 0.4)


def tube_lamp(store):
    """Hanging fluorescent light, as those of the hangars in the references."""
    p = kit.prop(store, "TubeLamp").ghost()
    p.hexa("steel_light", [(-4.5, -0.75, 0), (4.5, -0.75, 0), (4.5, 0.75, 0), (-4.5, 0.75, 0)], [(-4.4, -0.3, 0.7), (4.4, -0.3, 0.7), (4.4, 0.3, 0.7), (-4.4, 0.3, 0.7)])
    for y in (-0.38, 0.38):
        p.rod("glow", (-4.2, y, -0.12), (4.2, y, -0.12), 0.2, sides=8)
    for x in (-3.4, 3.4):
        p.rod("steel_dark", (x, 0, 0.6), (x, 0, 7), 0.07, sides=5)
    p.light(0, 0, -1.2, power=1.5, reach=46)
    p = kit.prop(store, "PanelLamp").ghost()  # Flush with a ceiling, that is at z = 0.
    p.box("steel_white", -3, -1.5, -0.28, 3, 1.5, 0.02)
    for y in (-0.7, 0.7):
        p.box("glow_cold", -2.7, y - 0.45, -0.34, 2.7, y + 0.45, -0.26)
    p.light(0, 0, -1.4, (1, 0.97, 0.9), power=1.1, reach=30)
    p = kit.prop(store, "BunkerLamp").ghost()  # On a wall that is at +y.
    p.box("steel_dark", -0.9, -0.3, -0.5, 0.9, 0, 0.5)
    p.box("glow", -0.7, -0.75, -0.32, 0.7, -0.3, 0.32)
    for x in (-0.45, 0, 0.45):
        p.box("steel_dark", x - 0.05, -0.85, -0.42, x + 0.05, -0.25, 0.42)
    p.light(0, -1.6, 0, power=0.9, reach=24)
    p = kit.prop(store, "RedLamp").ghost()
    p.box("steel_dark", -0.6, -0.25, -0.6, 0.6, 0, 0.6)
    p.ball("glow_red", 0, -0.35, 0, 0.42, 10, 6)
    p.light(0, -1.4, 0, (1, 0.2, 0.12), power=0.9, reach=20)
    p = kit.prop(store, "Floodlight").ghost()  # A pole with two heads that look to -y.
    p.box("coping", -1.3, -1.3, 0, 1.3, 1.3, 1.6, 0.2)
    p.rod("steel_light", (0, 0, 1.6), (0, 0, 30), 0.55, 0.32, 8)
    p.box("steel", -3.2, -0.25, 29.4, 3.2, 0.25, 30)
    for x in (-2.2, 2.2):
        head = p.to(x, -0.6, 29.2)
        head.hexa("steel_dark", [(-1.3, -1.6, -0.6), (1.3, -1.6, -0.6), (1.3, 0.5, 0.4), (-1.3, 0.5, 0.4)], [(-1.2, -1.3, 0.5), (1.2, -1.3, 0.5), (1.0, 0.7, 1.5), (-1.0, 0.7, 1.5)])
        head.hexa("glow", [(-1.1, -1.55, -0.72), (1.1, -1.55, -0.72), (1.1, 0.35, 0.18), (-1.1, 0.35, 0.18)], [(-1.1, -1.55, -0.56), (1.1, -1.55, -0.56), (1.1, 0.35, 0.36), (-1.1, 0.35, 0.36)])
    p.light(0, -3, 27, (1, 0.95, 0.84), power=2.2, reach=60)
    p.collide(-1.3, -1.3, 0, 1.3, 1.3, 30)


def hatch(k, mat, x0, y0, x1, y1, z=0.03, pitch=4.0, w=1.3, border=0.7, cut=None):
    """A zone with diagonal stripes on the floor, with its border."""
    g = k.ghost()
    t = 0.05
    for a, b, c, d in ((x0, y0, x1, y0 + border), (x0, y1 - border, x1, y1), (x0, y0, x0 + border, y1), (x1 - border, y0, x1, y1)):
        g.box(mat, a, b, z, c, d, z + t)
    X0, X1, Y0, Y1 = x0 + border, x1 - border, y0 + border, y1 - border
    s = X0 - (Y1 - Y0)
    while s < X1:
        corner = [(s, Y0), (s + w * 1.414, Y0), (s + w * 1.414 + (Y1 - Y0), Y1), (s + (Y1 - Y0), Y1)]
        poly = clip(clip(corner, 0, X0, 1), 0, X1, -1)
        if len(poly) > 2:
            g.prism(mat, poly, "z", z, z + t)
        s += pitch


def clip(poly, axis, value, sign):
    """What a polygon has on one side of an upright line."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = (a[axis] - value) * sign, (b[axis] - value) * sign
        if da >= 0:
            out.append(a)
        if da * db < 0:
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    clean = []
    for p in out:
        if not clean or abs(p[0] - clean[-1][0]) + abs(p[1] - clean[-1][1]) > 1e-4:
            clean.append(p)
    if len(clean) > 1 and abs(clean[0][0] - clean[-1][0]) + abs(clean[0][1] - clean[-1][1]) < 1e-4:
        clean.pop()
    return clean


def line(k, mat, a, b, w=0.6, z=0.03):
    """A painted line on the floor."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    yaw = math.degrees(math.atan2(d[1], d[0]))
    k.to(a[0], a[1], z, yaw).ghost().box(mat, 0, -w / 2, 0, float(np.hypot(*d)), w / 2, 0.05)


def dashed(k, mat, a, b, w=0.7, dash=6, gap=6, z=0.03):
    a, b = np.array(a, float), np.array(b, float)
    length = float(np.hypot(*(b - a)))
    n = max(1, int((length + gap) // (dash + gap)))
    pad = (length - n * dash - (n - 1) * gap) / 2
    u = (b - a) / length
    for i in range(n):
        s = pad + i * (dash + gap)
        line(k, mat, a + u * s, a + u * (s + dash), w, z)


def sign(k, words, x, y, z, w, h, yaw=0, mat="steel_green", ink="paint_white", size=None, border=True, font="BAHNSCHRIFT"):
    """A plate on a wall that is behind it (+y), with letters. z is its middle."""
    s = k.to(x, y, z, yaw).ghost()
    s.box(mat, -w / 2, -0.18, -h / 2, w / 2, 0, h / 2)
    if border:
        for a, b, c, d in ((-w / 2, -h / 2, w / 2, -h / 2 + 0.12), (-w / 2, h / 2 - 0.12, w / 2, h / 2), (-w / 2, -h / 2, -w / 2 + 0.12, h / 2), (w / 2 - 0.12, -h / 2, w / 2, h / 2)):
            s.box(ink, a, -0.22, b, c, -0.17, d)
    lines = words.split("\n")
    size = size or min(h / len(lines) * 0.72, w * 1.5 / max(len(l) for l in lines))
    for i, l in enumerate(lines):
        s.text(ink, l, 0, -0.18, (len(lines) / 2 - i - 1) * size * 1.25 + size * 0.28, size, font=font)


def crate(store):
    """Small things to fill places with: cans, barrels, pallets, cones, barriers, bins, extinguishers."""
    p = kit.prop(store, "Barrel")
    p.lathe("steel_olive", 0, 0, [(0, 0), (1.15, 0), (1.2, 0.1), (1.12, 0.15), (1.12, 1.15), (1.2, 1.22), (1.12, 1.29), (1.12, 2.35), (1.2, 2.42), (1.12, 2.49), (1.12, 3.5), (1.2, 3.55), (1.15, 3.65), (1.05, 3.65), (1.05, 3.55), (0, 3.55)], 14)
    p.rod("steel_dark", (0.6, 0, 3.55), (0.6, 0, 3.7), 0.18, sides=8)
    p.collide(-0.9, -0.9, 0, 0.9, 0.9, 3.65)
    p = kit.prop(store, "Pallet")
    for y in (-1.9, 0, 1.9):
        p.box("wood_old", -2.4, y - 0.18, 0, 2.4, y + 0.18, 0.45, solid=False)
    for i in range(7):
        x = -2.4 + i * 0.72
        p.box("wood_light", x, -2.1, 0.45, x + 0.5, 2.1, 0.6, solid=False)
    p.collide(-2.4, -2.1, 0, 2.4, 2.1, 0.6)
    p = kit.prop(store, "Cone")
    p.box("plastic_orange", -0.8, -0.8, 0, 0.8, 0.8, 0.15, solid=False)
    p.rod("plastic_orange", (0, 0, 0.15), (0, 0, 2.4), 0.55, 0.12, 12)
    p.rod("paint_white", (0, 0, 1.1), (0, 0, 1.6), 0.4, 0.3, 12, caps=False)
    p.collide(-0.4, -0.4, 0, 0.4, 0.4, 2.2)
    p = kit.prop(store, "Barrier")  # Concrete barrier.
    p.prism("coping", [(-1.3, 0), (1.3, 0), (1.3, 0.5), (0.65, 1.6), (0.45, 4.4), (-0.45, 4.4), (-0.65, 1.6), (-1.3, 0.5)], "x", -5, 5)
    for x in (-4.98, 4.98):
        p.ghost().box("steel_dark", x - 0.05, -0.2, 1.2, x + 0.05, 0.2, 3.2)
    for x in (-2.5, 2.5):
        p.ghost().rod("steel", (x, -0.3, 4.38), (x, 0.3, 4.38), 0.12, sides=6)
    p.collide(-5, -1.1, 0, 5, 1.1, 4.4)
    p = kit.prop(store, "Bin")
    p.ghost().loft("plastic_dark", [[(-0.9, -0.9, 0), (0.9, -0.9, 0), (0.9, 0.9, 0), (-0.9, 0.9, 0)], [(-1.15, -1.15, 3.2), (1.15, -1.15, 3.2), (1.15, 1.15, 3.2), (-1.15, 1.15, 3.2)]])
    p.box("plastic_dark", -1.25, -1.25, 3.2, 1.25, 1.25, 3.5, solid=False)
    p.collide(-1, -1, 0, 1, 1, 3.5)
    p = kit.prop(store, "Extinguisher").ghost()  # On a wall at +y.
    p.box("plastic_red", -0.9, -0.12, -0.3, 0.9, 0, 3.4)
    p.rod("steel_red", (0, -0.55, 0.2), (0, -0.55, 2.1), 0.4, 0.4, 12)
    p.ball("steel_red", 0, -0.55, 2.1, 0.4, 12, 3, low=0)
    p.rod("steel_dark", (0, -0.55, 2.4), (0, -0.55, 2.85), 0.12, sides=6)
    p.box("steel_dark", -0.1, -1.05, 2.75, 0.1, -0.45, 2.9)
    p.pipe("rubber", [(0.1, -0.7, 2.6), (0.5, -0.8, 2.2), (0.5, -0.75, 0.9)], 0.08, 6)
    p = kit.prop(store, "Sandbags")  # A row of ten studs, three high.
    for row in range(4):
        for i in range(4):
            x = -5 + i * 2.5 + (1.25 if row % 2 else 0)
            if row % 2 and i == 3:
                continue
            p.box("sandbag", x + 0.03, -0.95 + 0.06 * row, row * 0.95, x + 2.47, 0.95 - 0.06 * row, row * 0.95 + 0.98, 0.36, solid=False)
    p.collide(-5, -0.9, 0, 5, 0.9, 3.8)
    p = kit.prop(store, "Tyres")
    for i, (dx, dy) in enumerate(((0, 0), (0.12, 0.05), (-0.08, 0.1))):
        z = i * 1.05
        p.lathe("tyre", dx, dy, [(0.9, z + 0.2), (1.5, z), (1.95, z + 0.12), (2.05, z + 0.5), (1.95, z + 0.9), (1.5, z + 1.03), (0.9, z + 0.83), (0.9, z + 0.2)], 16)
    p.collide(-1.6, -1.6, 0, 1.6, 1.6, 3.15)
    p = kit.prop(store, "Jerrycan")
    p.box("steel_olive", -0.75, -0.3, 0, 0.75, 0.3, 1.9, 0.12, solid=False)
    p.ghost().box("steel_olive", -0.5, -0.12, 1.9, 0.3, 0.12, 2.15)
    p.ghost().rod("steel_dark", (0.5, 0, 1.8), (0.68, 0, 2.15), 0.17, sides=8)
    p.collide(-0.75, -0.3, 0, 0.75, 0.3, 1.9)
    p = kit.prop(store, "Conduit").ghost()  # Electric box on a wall at +y.
    p.box("steel_grey", -1.4, -0.7, 0, 1.4, 0, 3.6, 0.08)
    p.box("steel_dark", -1.2, -0.76, 0.2, 1.2, -0.7, 3.4)
    p.box("steel_grey", -1.1, -0.82, 0.3, 1.1, -0.76, 3.3)
    p.box("plate_yellow", -0.45, -0.86, 2.1, 0.45, -0.82, 2.9)
    p.rod("steel_light", (-0.7, -0.35, 3.6), (-0.7, -0.35, 7.5), 0.16, sides=6)
    p.rod("steel_light", (0.7, -0.35, 3.6), (0.7, -0.35, 7.5), 0.16, sides=6)


def library(store):
    door_props(store)
    tube_lamp(store)
    crate(store)


def plate(k, mat, x0, y0, x1, y1, z0, z1, holes=(), solid=None):
    """A flat slab with rectangular holes (x0, y0, x1, y1)."""
    ys = sorted({y0, y1, *[min(max(v, y0), y1) for h in holes for v in (h[1], h[3])]})
    rows = []
    for a, b in zip(ys, ys[1:]):
        m = (a + b) / 2
        spans, at = [], x0
        for h in sorted(h for h in holes if h[1] < m < h[3]):
            if h[0] > at + 1e-6:
                spans.append((at, min(h[0], x1)))
            at = max(at, h[2])
        if at < x1 - 1e-6:
            spans.append((at, x1))
        if rows and rows[-1][2] == spans:
            rows[-1][1] = b
        else:
            rows.append([a, b, spans])
    for a, b, spans in rows:
        for s, e in spans:
            k.box(mat, s, a, z0, e, b, z1, solid=solid)
