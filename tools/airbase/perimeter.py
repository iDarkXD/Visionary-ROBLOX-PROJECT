"""The wall with its walkway, the towers, the gate of the vehicles and that of the aircraft."""

import math

import kit
import parts
from plan import AIR_GATE, GATE, ROAD, TOWER, WALL, X, Y

R = ROAD / 2


def bay(store, length):
    """A stretch of wall with its pillar in the middle. Outside is -y."""
    name = f"WallBay {length:.2f}"
    if name in store.props:
        return name
    p = kit.prop(store, name)
    a = length / 2
    g = p.ghost()
    g.box("wall_dark", -a, -3.5, 0, a, 3.5, 10)
    g.box("wall", -a, -3, 10, a, 3, 26)
    for s in (-1, 1):
        g.box("band", -a, s * 3, 14.5, a, s * 3.12, 19.5)
        for z in (22.6, 24.3):
            g.box("steel", -a, s * 3, z, a, s * 3.55, z + 0.7)
    # The cornice opens to hold the walkway.
    curve = [(3, 26), (3.7, 27), (5.2, 28.6), (6.6, 30.4), (7.4, 31.6), (7.6, 32.2), (7.6, WALL)]
    g.prism("wall", [(-y, z) for y, z in curve] + [(y, z) for y, z in reversed(curve)], "x", -a, a)
    p.collide(-a, -3.5, 0, a, 3.5, 26)
    p.collide(-a, -7.6, 29, a, 7.6, WALL)
    for s in (-1, 1):
        g.box("coping", -a, s * 6.7, WALL, a, s * 7.7, WALL + 0.7)
    # Outside, a parapet of mesh with wires; inside, a railing.
    g.box("mesh", -a, -7.35, WALL + 0.7, a, -7.25, WALL + 4)
    g.box("steel", -a, -7.5, WALL + 4, a, -7.1, WALL + 4.35)
    p.collide(-a, -7.6, WALL, a, -7, WALL + 4.4)
    for i, z in enumerate((5.1, 5.9, 6.7)):
        g.rod("steel_light", (-a, -7.5 - i * 0.35, WALL + z), (a, -7.5 - i * 0.35, WALL + z), 0.07, sides=5, caps=False)
    n = max(1, round(length / 10))
    for i in range(n):
        x = -a + (i + 0.5) * length / n
        g.box("steel", x - 0.15, -7.5, WALL + 0.5, x + 0.15, -7.2, WALL + 4.2)
        g.beam("steel", (x, -7.35, WALL + 4.2), (x, -8.3, WALL + 7), 0.2)
    if length < 20:
        return name
    # The pillar, with a steel channel on its outer side, up to the parapet.
    for s in (-1, 1):
        g.prism("smooth", [(s * 3, 0), (s * 6.6, 0), (s * 6.6, 12), (s * 7.9, 29), (s * 7.9, WALL + 0.7), (s * 3, WALL + 0.7)], "x", -2.7, 2.7)
        p.collide(-2.7, min(0, s * 6.8), 0, 2.7, max(0, s * 6.8), 29)
    for x in (-2, 2):
        g.beam("steel", (x, -6.75, 0.2), (x, -6.75, 12), 1.0, 0.35, up=(0, 1, 0))
        g.beam("steel", (x, -6.75, 12), (x, -8.1, WALL - 1), 1.0, 0.35, up=(0, 1, 0))
        g.box("steel", x - 0.5, -8.4, WALL - 1.6, x + 0.5, -7.2, WALL + 3)
    g.beam("rust", (0, -6.6, 0.2), (0, -6.6, 12), 3.0, 0.15, up=(0, 1, 0))
    g.beam("rust", (0, -6.6, 12), (0, -7.92, WALL - 1), 3.0, 0.15, up=(0, 1, 0))
    for z in (3, 10):
        for x in (-2, 2):
            g.rod("steel_light", (x, -6.9, z), (x, -7.15, z), 0.3, sides=6)
    return name


def octagon(r, z, cut=0.62):
    c = r * cut
    return [(r, -c, z), (r, c, z), (c, r, z), (-c, r, z), (-r, c, z), (-r, -c, z), (-c, -r, z), (c, -r, z)]


def tower(store, name, openings, door=True, low=False):
    """A watchtower over the wall. Its walls are open at the walkway to the sides in `openings` (px, nx, py). Inside: a ladder.

    low: it ends at the walkway, for where there is no room for another cabin.
    """
    p = kit.prop(store, name)
    g = p.ghost()
    r, t = TOWER / 2, 1.5
    sides = {"ny": ((-r, -r), (r, -r)), "px": ((r, -r), (r, r)), "py": ((r, r), (-r, r)), "nx": ((-r, r), (-r, -r))}
    normal = {"ny": (0, 1), "px": (-1, 0), "py": (0, -1), "nx": (1, 0)}
    deck, cabin = 56, 57
    for side, (a, b) in sides.items():
        n = normal[side]
        a = (a[0] + n[0] * t / 2, a[1] + n[1] * t / 2)
        b = (b[0] + n[0] * t / 2, b[1] + n[1] * t / 2)
        holes = []
        top = 46 if not low else WALL if side in openings else WALL + 4
        if side == "py" and door:
            holes.append((5.25, 10.75, 0, 9))
        if low:
            pass
        elif side in openings:
            holes.append((4.5, 11.5, WALL, WALL + 10))
        else:
            holes.append((6.5, 9.5, WALL + 3, WALL + 9))
        p.wall("wall_dark", a, b, 0, 10, t, holes)
        p.wall("wall", a, b, 10, top, t, holes)
        k = p.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))).ghost()
        k.box("band", 0, -t / 2 - 0.1, 14.5, TOWER, -t / 2, 19.5)
        if top == WALL + 4:
            k.box("coping", -0.3, -t / 2 - 0.3, top, TOWER + 0.3, t / 2 + 0.3, top + 0.6)
        for h in holes:
            if not h[2]:
                continue
            if h[2] == WALL + 3:
                k.to(8, 0, h[2]).box("glass_armor", -1.5, -0.1, 0, 1.5, 0.1, 6)
            else:
                f = k.to((h[0] + h[1]) / 2, 0, h[2])
                parts.frame(f, h[1] - h[0], h[3] - h[2], t, "steel", 0.4, 0.2)
        for z in (22.6, 24.3):
            if side not in openings:
                k.box("steel", 0, -t / 2 - 0.5, z, TOWER, -t / 2, z + 0.7)
    for x in (-1, 1):
        for y in (-1, 1):
            g.box("coping", x * (r + 0.35), y * (r + 0.35), 0, x * (r - 1.4), y * (r - 1.4), 8, 0.2)
    # Floors with a hole for the ladder, that is at the -y side.
    inner = r - t
    for z, mat in ((WALL, "smooth"),):
        p.box(mat, -inner, -inner + 5, z - 0.8, inner, inner, z)
        for s in (-1, 1):
            p.box(mat, s * 2.3, -inner, z - 0.8, s * inner, -inner + 5, z)
    p.box("smooth", -inner, -inner, 0, inner, inner, 0.25)
    if low:
        p.light(0, 2, 9, power=0.7, reach=18)
        return name
    # The flare and the gallery.
    rings = [[(x, y, 46) for x, y in [(r, -r + 0.01), (r, r - 0.01), (r - 0.01, r), (-r + 0.01, r), (-r, r - 0.01), (-r, -r + 0.01), (-r + 0.01, -r), (r - 0.01, -r)]], octagon(9.4, 48.2, 0.75), octagon(12.6, 51.6, 0.66), octagon(15, 54.2), octagon(15.6, 55), octagon(15.6, deck)]
    for a, b in zip(rings, rings[1:]):
        g.loft("wall", [a, b], caps=False)
    hole = 2.3
    inside = [(-inner, -inner), (inner, -inner), (inner, inner), (-inner, inner)]
    # Under side of the deck inside of the shaft, and the deck itself, both with the hole of the ladder.
    top = octagon(15.6, deck)
    outline = [(q[0], q[1]) for q in top]
    left = parts.clip(outline, 0, -hole, -1)
    right = parts.clip(outline, 0, hole, 1)
    middle = parts.clip(parts.clip(outline, 0, -hole, 1), 0, hole, -1)
    for piece in (left, right, parts.clip(middle, 1, -inner, -1), parts.clip(middle, 1, -inner + 5, 1)):
        g.prism("smooth", piece, "z", deck - 0.8, deck + 0.02)
    p.collide(-15.5, -15.5 + 4, deck - 1, -hole, 15.5 - 4, deck)
    p.collide(hole, -15.5 + 4, deck - 1, 15.5, 15.5 - 4, deck)
    p.collide(-hole, -inner + 5, deck - 1, hole, 15.5, deck)
    p.collide(-11, -15.5, deck - 1, 11, -inner, deck)
    p.collide(-11, 11.5, deck - 1, 11, 15.5, deck)
    g.loft("steel", [octagon(15.68, deck - 0.5), octagon(15.68, deck)], caps=False)
    ring = [(q[0] * 0.985, q[1] * 0.985) for q in octagon(15.6, 0)]
    parts.rail(p, ring + ring[:1], deck, 3.6, bars=3, every=7)
    # The cabin: a low wall, slanted glass, and the roof.
    low, high = octagon(10.4, deck), octagon(10.4, deck + 3)
    wide = octagon(12, deck + 11)
    for i in range(8):
        j = (i + 1) % 8
        a, b = low[i], low[j]
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        entrance = i == 1 + 0  # The +x +y side.
        k = p.to(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        if entrance:
            continue
        k.box("wall", 0, 0, deck, length, 0.8, deck + 3)
        k.ghost().box("steel", 0, -0.2, deck + 3, length, 1, deck + 3.4)
        q = [high[i], high[j], wide[j], wide[i]]
        g.mesh("glass_armor", q, [(0, 1, 2, 3), (3, 2, 1, 0)])
        g.beam("steel_dark", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, deck + 3), ((wide[i][0] + wide[j][0]) / 2, (wide[i][1] + wide[j][1]) / 2, deck + 11), 0.3)
        k.collide(0, -0.6, deck + 3, length, 0, deck + 11)
    for i in range(8):
        g.beam("wall", low[i], wide[i], 1.0, 1.0)
    g.loft("wall", [octagon(12.2, deck + 11), octagon(12.6, deck + 12.4)])
    p.collide(-11, -11, deck + 11, 11, 11, deck + 12.4)
    eave, peak = octagon(16.4, deck + 12.2), octagon(5, deck + 16.4)
    g.loft("corrugated", [octagon(16.4, deck + 11.9), eave, peak, octagon(4.6, deck + 16.8)])
    for i in range(8):  # The seams of the sheets.
        a, b, c, d = eave[i], eave[(i + 1) % 8], peak[(i + 1) % 8], peak[i]
        n = 7
        for m in range(n + 1):
            f = m / n
            s = [a[q] + (b[q] - a[q]) * f for q in range(3)]
            e = [d[q] + (c[q] - d[q]) * f for q in range(3)]
            g.beam("corrugated", (s[0], s[1], s[2] + 0.12), (e[0], e[1], e[2] + 0.12), 0.45, 0.35)
    # Inside: a desk, a stool and a lamp. On the roof: a searchlight and an antenna.
    p.box("steel_green", -7.5, -8.6, deck, 7.5, -6.6, deck + 0.3, solid=False)
    g.box("wood_dark", -5, 5.8, deck + 3, 5, 8, deck + 3.3)
    p.collide(-5, 5.8, deck, 5, 8, deck + 3.3)
    for x in (-4.6, 4.6):
        g.box("steel_dark", x - 0.2, 6, deck, x + 0.2, 7.8, deck + 3)
    g.box("steel_dark", -1.4, 6.6, deck + 3.3, 1.4, 7.6, deck + 4.6)
    g.box("glow_green", -1.1, 6.55, deck + 3.5, 1.1, 6.6, deck + 4.4)
    g.drum("leather", 0, 3.6, deck + 2, 0.9, 0.35, 12)
    g.rod("steel_dark", (0, 3.6, deck), (0, 3.6, deck + 2), 0.2)
    g.drum("steel_dark", 0, 3.6, deck, 0.9, 0.15, 12)
    g.box("steel_white", -2.4, -0.6, deck + 10.6, 2.4, 0.6, deck + 11)
    g.box("glow", -2.2, -0.4, deck + 10.5, 2.2, 0.4, deck + 10.62)
    p.light(0, 0, deck + 9, power=0.9, reach=26)
    g.rod("steel_light", (0, 0, deck + 16.6), (0, 0, deck + 27), 0.18, 0.08, 6)
    g.box("steel_dark", -0.5, -0.5, deck + 16.6, 0.5, 0.5, deck + 17.6)
    g.ball("glow_red", 0, 0, deck + 27.2, 0.35, 8, 5)
    # The searchlight, on the gallery over the outer side.
    s = g.to(0, -14, deck)
    s.drum("steel_dark", 0, 0, 0, 0.8, 3.6, 10)
    s.box("steel_dark", -1.7, -0.3, 3.4, 1.7, 0.3, 3.8)
    for x in (-1.7, 1.7):
        s.box("steel_dark", x - 0.12, -0.4, 3.6, x + 0.12, 0.4, 5.6)
    s.rod("steel_green", (0, 1.1, 5.6), (0, -0.9, 5.2), 1.0, 1.5, 16)
    s.rod("glow", (0, -0.9, 5.2), (0, -0.98, 5.18), 1.35, sides=16)
    p.light(0, 5, 4, power=0.7, reach=18)
    p.light(0, 2, WALL + 9, power=0.7, reach=18)
    return name


def ladders_of(k, at, yaw, ground=True):
    """The ladders inside a tower, from the ground to the walkway and from it to the cabin."""
    t = k.to(*at, 0, yaw)
    parts.ladder(t, 0, -5.6, WALL, 56, 180)
    if not ground:  # Those of the gates: the open leaves cover where a door would be.
        return
    parts.ladder(t, 0, -5.6, 0.25, WALL, 180)
    f = t.to(0, TOWER / 2 - 0.75, 0)
    parts.doorway(f, 5.5, 9, 1.5, "DoorGrey", 80, both=False)


def run(k, x0, y0, x1, y1, count):
    """Bays from a point to another. Outside is at the right of the way."""
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    name = bay(k.store, round(length / count, 2))
    yaw = math.degrees(math.atan2(dy, dx))
    for i in range(count):
        f = (i + 0.5) / count
        k.put(name, x0 + dx * f, y0 + dy * f, 0, yaw)
    return yaw


def leaf(store, name, w, h, posts, heavy=False):
    """A leaf of a sliding gate, from x = 0 to w: slats between posts, on wheels, as in the first reference."""
    p = kit.prop(store, name)
    g = p.ghost()
    t = 0.7 if heavy else 0.4
    low, z = 1.3, 2.3
    g.box("steel_light", 0, -t, z, w, t, z + 1.5)
    g.box("steel_light", 0, -t, h - 1.5, w, t, h)
    for i in range(posts + 1):
        x = 0.6 + (w - 1.2) * i / posts
        g.box("steel_light", x - 0.6, -t - 0.1, z, x + 0.6, t + 0.1, h)
        for q in (z + 0.8, h * 0.35, h * 0.65, h - 0.8):
            for s in (-1, 1):
                g.rod("steel_dark", (x, s * (t + 0.05), q), (x, s * (t + 0.25), q), 0.18, sides=6)
    n = int((h - z - 3.4) / 1.45)
    for i in range(n):
        s = z + 2.2 + i * (h - z - 4.2) / n
        g.hexa("steel_light", [(0.6, -0.32, s), (w - 0.6, -0.32, s), (w - 0.6, -0.2, s), (0.6, -0.2, s)], [(0.6, 0.1, s + 0.95), (w - 0.6, 0.1, s + 0.95), (w - 0.6, 0.24, s + 0.95), (0.6, 0.24, s + 0.95)])
    g.box("steel_dark", 0, -t * 0.6, low, w, t * 0.6, z)
    for x in (2.2, 4.6, w - 4.6, w - 2.2):
        for s in (-1, 1):
            g.box("steel", x - 0.6, s * t * 0.7, 0.5, x + 0.6, s * (t * 0.7 + 0.15), 2.2)
        g.rod("steel_dark", (x, -t * 0.6, 0.75), (x, t * 0.6, 0.75), 0.72, sides=14)
    if heavy:
        for i in range(posts):
            a = 0.6 + (w - 1.2) * i / posts
            b = 0.6 + (w - 1.2) * (i + 1) / posts
            g.beam("steel", (a, t + 0.3, z + 1), (b, t + 0.3, h - 1), 0.5)
            g.beam("steel", (b, t + 0.3, z + 1), (a, t + 0.3, h - 1), 0.5)
    p.collide(0, -t, 0.3, w, t, h)
    return name


def vehicle_gate(k):
    """At the origin; outside is -y. Half of the hole is GATE / 2."""
    half = GATE / 2
    high = 24
    leaf(k.store, "GateLeaf", half + 0.4, high, 2)
    outer, k = k, k.to(0, 2.6)  # The track goes in front of the towers, not through them.
    g = k.ghost()
    for x in (-half - 8, half + 8):
        g.box("steel", x - 0.6, 5.0, high + 0.7, x + 0.6, 6.4, high + 2)
    # Track on the floor, and beam over it where the rollers hang.
    g.box("steel", -2 * half - 6, 6.2, 0.02, 2 * half + 6, 7.8, 0.14)
    g.box("steel_light", -2 * half - 6, 6.85, 0.1, 2 * half + 6, 7.15, 0.34)
    k.box("steel", -2 * half - 6, 6.3, high + 0.5, 2 * half + 6, 7.7, high + 2.2)
    k.box("steel_light", -2 * half - 6, 5.9, high + 2.2, 2 * half + 6, 8.1, high + 2.7)
    for x in (-2 * half - 5, 2 * half + 5):
        k.block("steel", x, 9.1, 0, 1.6, 1.6, high + 2.2)
        k.box("steel", x - 0.6, 7.7, high + 0.6, x + 0.6, 9.2, high + 2)
    for side in (-1, 1):
        for x in (3, 16):
            g.rod("steel_light", (side * x + side * 18, 6.2, high + 0.9), (side * x + side * 18, 7.8, high + 0.9), 0.5, sides=12)
    slide = 17.0
    k.put("GateLeaf", slide, 7, 0, 0, tag="vehicle gate")
    k.put("GateLeaf", -slide, 7, 0, 180, tag="vehicle gate")
    k.mark("SlidingGate", slide, 7, 0, 0, gate="Vehicles", closed=-slide, leaf="GateLeaf", w=half, h=high)
    k.mark("SlidingGate", -slide, 7, 0, 180, gate="Vehicles", closed=-slide, leaf="GateLeaf", w=half, h=high)
    k = outer
    g = k.ghost()
    # The bridge that joins the walkways over the gate.
    a = half + 0.02
    g.prism("wall", [(-7.6, 28.6), (7.6, 28.6), (7.6, WALL), (-7.6, WALL)], "x", -a, a)
    k.collide(-a, -7.6, 28.6, a, 7.6, WALL)
    g.box("band", -a, -7.75, 29.4, a, -7.6, 32.4)
    g.box("steel_dark", -a, -7.7, 28.2, a, 7.7, 28.6)
    for s in (-1, 1):
        k.box("coping", -a, s * 6.7, WALL, a, s * 7.7, WALL + 0.7, solid=False)
    k.box("steel_green", -20, -8.1, 33.7, 20, -7.4, 39.5)
    g.text("paint_white", "VISIONARY AIR BASE", 0, -8.1, 36.6, 2.7, font="STENCIL")
    g.text("flag_gold", "RESTRICTED AREA  -  AUTHORIZED PERSONNEL ONLY", 0, -8.1, 34.8, 1.25)
    for x in (-19, 0, 19):
        g.beam("steel", (x, -7.3, 34), (x, -4.6, 33), 0.35)
        g.beam("steel", (x, -7.3, 39), (x, -4.2, 33), 0.35)
    parts.rail(k, [(-a, 7.2), (a, 7.2)], WALL, 3.6)
    parts.sign(g, "4.5 m", 0, -7.75, 30.9, 7, 2.4, 0, "steel_yellow", "paint_black")
    for x in (-half - 0.6, half + 0.6):
        g.box("plate_yellow", x - 0.5, -8.6, 0, x + 0.5, -8, 6)
    for x in (-15, -5, 5, 15):
        k.put("PanelLamp", x, 0, 28.2)
    # Checkpoint: the lanes, the booth, the barriers and the concrete blocks that make the cars go slow.
    booth(k.to(0, -34, 0))
    for s in (-1, 1):
        arm = k.to(s * 3.4, -26, 0, 0 if s > 0 else 180)
        arm.block("steel_yellow", 1.2, 0, 0, 1.6, 1.6, 4)
        arm.ghost().beam("paint_white", (1.2, 0, 3.6), (16.5, 0, 11.5), 0.5, 0.7)
        for i in range(4):
            f0, f1 = 0.12 + i * 0.23, 0.22 + i * 0.23
            q = lambda f: (1.2 + 15.3 * f, 0, 3.6 + 7.9 * f)
            arm.ghost().beam("paint_red", q(f0), q(f1), 0.54, 0.74)
        arm.ghost().box("steel_dark", -0.6, -0.5, 3, 0.6, 0.5, 4.4)
        k.put("Barrier", s * 27, -30, 0, 90)
        k.put("Barrier", s * 27, -44, 0, 90)
        k.put("Barrier", s * 7.4, -75 + s * 11, 0, 0)  # One at each side, to drive around.
        k.put("Sandbags", s * 34, -20, 0, 0)
        k.put("Sandbags", s * 40, -15, 0, 90)
        k.put("Floodlight", s * 24, 24, 0, 180)
        k.mark("Guard", s * 24, -20, 0, 0)
    parts.hatch(k, "paint_yellow", -R + 1.4, -22, R - 1.4, -14, pitch=5, w=1.6)
    k.block("steel_light", 0, -42.4, 0.7, 0.35, 0.35, 10.2)  # On the island of the booth, on its own post.
    parts.sign(g, "STOP", 0, -42.6, 9.7, 5, 2.4, 0, "steel_red")


def booth(k):
    k.box("coping", -4.2, -9, 0, 4.2, 9, 0.7, 0.15)
    b = k.to(0, 0, 0.7)
    for a, c, holes in (((-3, -4.5), (3, -4.5), [(0.9, 5.1, 3.4, 8)]), ((3, 4.5), (-3, 4.5), [(0.5, 5.5, 0, 9)]), ((3, -4.5), (3, 4.5), [(0.9, 8.1, 3.4, 8)]), ((-3, 4.5), (-3, -4.5), [(0.9, 8.1, 3.4, 8)])):
        w = b.wall("wall", a, c, 0, 10, 0.6, holes)
        for h in holes:
            if h[2]:
                parts.window(w.to((h[0] + h[1]) / 2, 0, h[2]), h[1] - h[0], h[3] - h[2], 2, 1, glass="glass_armor")
        w.ghost().box("band", 0, -0.38, 1, math.dist(a, c), -0.3, 2.6)
    b.box("corrugated_green", -4.6, -6.2, 10, 4.6, 6.2, 10.7)
    b.ghost().box("steel", -4.8, -6.4, 9.8, 4.8, 6.4, 10.1)
    b.ghost().box("wood_dark", -2.7, -4.2, 3.1, 2.7, -2.4, 3.4)
    b.ghost().box("steel_dark", -1.2, -3.6, 3.4, 0.6, -3.2, 4.7)
    b.put("PanelLamp", 0, 0, 9.8)
    for x in (-3.6, 3.6):
        for y in (-8.2, 8.2):
            k.drum("steel_yellow", x, y, 0.7, 0.4, 3.4, 10)


def aircraft_gate(k, width):
    """At the middle of the hole of the west wall; outside is -y."""
    half = width / 2
    high = 26
    leaf(k.store, "AirLeaf", half, high, 5, True)
    g = k.ghost()
    # At the north there is no room for a leaf, so both go to the south, one in front of the other.
    slide = half - 1
    for y, closed in ((9.8, -slide), (12.4, -slide - half)):
        g.box("steel", -half - 1, y - 1.1, 0.01, 2 * half + 4, y + 1.1, 0.08)
        for q in (-0.8, 0.8):
            g.box("steel_light", -half - 1, y + q - 0.15, 0.02, 2 * half + 4, y + q + 0.15, 0.2)
        k.put("AirLeaf", slide, y, 0, 0, tag="aircraft gate")
        k.mark("SlidingGate", slide, y, 0, 0, gate="Aircraft", closed=closed, leaf="AirLeaf", w=half, h=high)
    for i in range(4):  # Posts that keep the leaves upright.
        x = half + 6 + i * (half - 10) / 3
        k.block("steel", x, 14.9, 0, 1.2, 1.2, high + 1.6)
        g.box("steel", x - 0.6, 7.7, high + 0.4, x + 0.6, 15.4, high + 1.6)
        g.beam("steel", (x, 15.2, high * 0.75), (x, 21, 0.3), 0.8)
        k.block("coping", x, 21, 0, 2.4, 2.4, 0.8)
        for y in (9.8, 12.4):
            g.rod("steel_light", (x, y - 0.8, high + 0.2), (x, y + 0.8, high + 0.2), 0.35, sides=10)
    # The leaves run in front of the towers: at the north, where the last one ends, a block closes what is left between both.
    k.box("smooth", -half - 3.4, 8, 0, -half - 0.25, 14.6, high + 1.6, 0.15)
    g.box("plate_yellow", -half - 3.5, 14.55, 0.2, -half - 0.15, 14.7, 6)
    for s in (-1, 1):
        tail = g.to(s * (half + 1.2), -9, 0)
        tail.box("plate_yellow", -0.7, 0, 0, 0.7, 0.8, 14)
        k.put("RedLamp", s * (half + 5), -8, 26)
    parts.sign(g, "AIRCRAFT GATE", half + 8, -8.05, 29.8, 13, 3, 0, "steel_green")


def stair_tower(k):
    """A metal stair from the ground to the walkway, against the inner side of a bay. The wall is at -y."""
    s = k.to(0, 0, 0)
    half = WALL / 2
    # Two flights and a landing.
    parts.stairs(s.to(8, 3.2, 0, 90), 5, half, 16, "grate", "steel", "open")
    s.box("grate", -14, 0.4, half - 0.4, -8, 12.2, half)
    parts.rail(s, [(-8, 12), (-13.8, 12), (-13.8, 0.6)], half, 3.4, bars=2)
    parts.stairs(s.to(-8, 9.2, half, -90), 5, half, 16, "grate", "steel", "open")
    s.box("grate", 8, -1.2, WALL - 0.4, 14, 12.2, WALL)
    parts.rail(s, [(8, 12), (13.8, 12), (13.8, 0.2)], WALL, 3.4, bars=2)
    parts.rail(s, [(8, 6.3), (8, 0.2)], WALL, 3.4, bars=2)
    for x in (-13.6, -8.4):
        for y in (0.8, 11.8):
            s.block("steel", x, y, 0, 0.7, 0.7, half - 0.4)
    for x in (8.4, 13.6):
        for y in (6.6, 11.8):
            s.block("steel", x, y, 0, 0.7, 0.7, WALL - 0.4)
    g = s.ghost()
    for z in (4, half + 4):
        g.beam("steel", (8.4, 11.8, z), (13.6, 11.8, z + 10), 0.35)
        g.beam("steel", (13.6, 11.8, z), (8.4, 11.8, z + 10), 0.35)


def build(k):
    k = k.of("Muralla")
    s = k.store
    half = TOWER / 2
    tower(s, "TowerLine", ("px", "nx"))
    tower(s, "TowerCorner", ("px", "py"))
    tower(s, "TowerGate", ("px", "nx"), door=False)
    tower(s, "TowerLow", ("px", "py"), low=True)
    end = GATE / 2 + TOWER / 2
    # name of the tower, place and yaw. Its outside is -y before it turns.
    for x, y, yaw in ((-310, -Y, 0), (310, -Y, 0), (-end, -Y, 0), (end, -Y, 0), (X, 0, 90), (-310, Y, 180), (0, Y, 180), (310, Y, 180), (-X, -86, -90), (-X, AIR_GATE[0] - half, -90), (-X, AIR_GATE[1] + half, -90)):
        gate = (x, y) in ((-end, -Y), (end, -Y), (-X, AIR_GATE[0] - half), (-X, AIR_GATE[1] + half))
        k.put("TowerGate" if gate else "TowerLine", x, y, 0, yaw)
        ladders_of(k, (x, y), yaw, not gate)
    for x, y, yaw in ((-X, -Y, 0), (X, -Y, 90), (X, Y, 180), (-X, Y, -90)):
        low = (x, y) == (-X, Y)  # Next to the tower of the aircraft gate.
        k.put("TowerLow" if low else "TowerCorner", x, y, 0, yaw)
        t = k.to(x, y, 0, yaw)
        parts.ladder(t, 0, -5.6, 0.25, WALL, 180)
        if not low:
            parts.ladder(t, 0, -5.6, WALL, 56, 180)
        # No door below: that side gives onto the wall. The hole stays as a niche, and one goes in by the walkway.
    far = X - half
    stops = [(end + half, 310 - half, 6), (310 + half, far, 6)]
    spans = []
    for a, b, n in stops:
        spans += [(a, -Y, b, -Y, n), (-b, -Y, -a, -Y, n)]
    spans += [(far, Y, 310 + half, Y, 6), (310 - half, Y, half, Y, 7), (-half, Y, -310 + half, Y, 7), (-310 - half, Y, -far, Y, 6)]
    top = Y - half
    spans += [(X, -top, X, -half, 10), (X, half, X, top, 10)]
    gap = AIR_GATE
    spans += [(-X, top, -X, gap[1] + TOWER, 1), (-X, gap[0] - TOWER, -X, -86 + half, 8), (-X, -86 - half, -X, -top, 8)]
    stairs = {(end + half, -Y): (4,), (-310 + half, -Y): (0,), (X, half): (4,), (-X, gap[0] - TOWER): (4,), (310 - half, Y): (3,)}
    for x0, y0, x1, y1, n in spans:
        yaw = run(k, x0, y0, x1, y1, n)
        length = math.hypot(x1 - x0, y1 - y0)
        w = k.to(x0, y0, 0, yaw)
        step = length / n
        gaps = []
        for i in stairs.get((x0, y0), ()):
            middle = (i + 1) * step - 11  # Between two pillars.
            stair_tower(w.to(middle, 7.7, 0))
            gaps.append((middle + 8, middle + 14))
        at = 0
        for a, b in gaps:
            parts.rail(w, [(at, 7.2), (a, 7.2)], WALL, 3.6, every=8)
            at = b
        parts.rail(w, [(at, 7.2), (length, 7.2)], WALL, 3.6, every=8)
        for i in range(n):
            if i % 2 == 0 and n > 1:
                lamp = w.to((i + 0.5) * step, 8.3, 27)
                lamp.ghost().beam("steel", (0, -0.5, 0), (0, 3, 1.6), 0.35)
                lamp.ghost().hexa("steel_dark", [(-1.3, 2.4, 1.1), (1.3, 2.4, 1.1), (1.3, 5.2, 1.5), (-1.3, 5.2, 1.5)], [(-1.1, 2.4, 1.8), (1.1, 2.4, 1.8), (1.1, 5, 2.1), (-1.1, 5, 2.1)])
                lamp.ghost().box("glow", -1, 2.7, 1.0, 1, 4.9, 1.2)
                lamp.light(0, 4, -1, (1, 0.93, 0.8), power=1.4, reach=44)
    vehicle_gate(k.to(0, -Y))
    aircraft_gate(k.to(-X, sum(gap) / 2, 0, -90), gap[1] - gap[0])
