"""The command centre, at the fifth floor: one room for each reactor, joined by the great window.

One goes in by an armored door at the end of the corridor. To the south is that of reactor 1, green and running (fourth
reference); to the north that of reactor 2, as the accident left it (fifth reference). The middle of the building is the origin.
"""

import math

import numpy as np

import base  # noqa: F401
import controls
import kit
import lib
import parts
import shapes

A, B, CLEAR, Y0, Y1, Z = 120, 75, 15.2, 2, 18, 1 + 17 * 4
DOOR_X = -106  # The end of the corridor, with the armored door.
EAST = -10  # Where both rooms end.
ESCAPE = -20  # The emergency exit of the control, behind the great panel: from there to the corridor, and never the other way.
OUT = A
SEEN = ((-78, 14), (-58, 14), (-32, 14))  # Panes of the corridor, to see both rooms: (middle, width).


def glazed(f, own):
    """The windows of the corridor to the rooms, and their holes for its wall (from -A)."""
    out = []
    for c, w in SEEN[:2] if own == "s" else SEEN[1:]:
        y = Y0 if own == "s" else Y1
        out.append((c - w / 2 + A, c + w / 2 + A, 3.4, 10.4))
        parts.window(f.to(c, y, 3.4, 0 if own == "n" else 180), w, 7, 3, 1, "steel_dark", "glass_armor", 0.4, 1.2, 0.3)
    return out


def props(store):
    if "ArmorLeaf" in store.props:
        return
    p = kit.prop(store, "ArmorLeaf")  # The leaf of the armored door: 9 wide, 10.6 high and 1.2 thick. It slides along x.
    p.box("armor", -4.5, -0.6, 0, 4.5, 0.6, 10.6, 0.12)
    g = p.ghost()
    for s in (-1, 1):
        for z in (1.0, 5.0, 9.0):
            g.box("steel", -4.3, s * 0.6, z, 4.3, s * 0.85, z + 0.8)
        for x in (-3.9, 3.9):
            g.box("steel", x - 0.35, s * 0.6, 0.3, x + 0.35, s * 0.82, 10.3)
        for i in range(8):
            g.rod("steel_light", (-3.9 + 7.8 * (i % 2), s * 0.8, 1.4 + (i // 2) * 2.6), (-3.9 + 7.8 * (i % 2), s * 1.0, 1.4 + (i // 2) * 2.6), 0.22, sides=8)
        shapes.plaque(g.to(0, 0, 0, 0 if s < 0 else 180), 0, -0.6, 7.4, 0, 1.25)
        parts.hatch(g.to(0, 0, 0, 0 if s < 0 else 180).tilt(np.array([[1, 0, 0, 0], [0, 0, -1, -0.66], [0, 1, 0, 0], [0, 0, 0, 1.0]])), "paint_yellow", -3.4, 2.0, 3.4, 4.8, 0, 1.6, 0.7, 0.05)


def build(b):
    controls.props(b.store)
    props(b.store)
    lib.load(b.store, "KeypadWall", "Chair", "FilingCabinet", "WallMedkit", "Locker", "MilitaryCrate")
    entry(b.of("Centro de mando acceso").to(0, 0, Z))
    shell(b)
    alive(b.of("Centro de mando reactor 1").to(0, 0, Z))
    dead(b.of("Centro de mando reactor 2").to(0, 0, Z))


def shell(b):
    k = b.of("Centro de mando acceso").to(0, 0, Z)
    k.wall("panel", (EAST, -B), (EAST, Y0), 0, CLEAR + 0.2, 1.0)
    k.wall("panel", (EAST, Y1), (EAST, B), 0, CLEAR + 0.2, 1.0)


def entry(k):
    """The end of the corridor: the armored door, half open, and the antechamber that looks to both rooms."""
    g = k.ghost()
    x = DOOR_X
    mid = (Y0 + Y1) / 2
    k.wall("blast", (x, Y1 + 0.5), (x, Y0 - 0.5), 0, CLEAR + 0.2, 2.0, [(4.0, 13.0, 0, 10.6)])
    f = k.to(x, mid, 0, 90)
    parts.frame(f, 9.0, 10.6, 2.0, "steel_yellow", 0.35, 0.3)
    k.put("ArmorLeaf", x - 2.3, mid + 5.4, 0.02, 90, tag="door")  # In the antechamber, so that the corridor stays clear.
    g.box("steel_dark", x - 3.0, Y0, 10.72, x - 1.0, Y1, 11.5)
    k.mark("ArmoredDoor", x - 1.75, mid, 0, 90, width=9, height=10.6, slides=9)
    k.put("KeypadWall", x + 1.45, mid - 6.3, 3.2, 90)
    k.mark("Keypad", x + 1.45, mid - 6.3, 3.2, 90, opens="ArmoredDoor")
    parts.sign(k.to(x + 1, mid, 0, 90), "COMMAND CENTRE", 0, 0, 13.4, 12, 1.5, 0, "steel_navy")
    parts.sign(k.to(x + 1, mid, 0, 90), "AUTHORISED PERSONNEL ONLY", 0, 0, 11.9, 12, 0.9, 0, "steel_red")
    k.put("RedLamp", x + 1.05, mid + 6.4, 11.4, 90)
    # The way out if that door does not open. It has a bar at the side of the control and nothing to open it from the corridor.
    d = k.to(ESCAPE, Y0, 0, 180)
    parts.doorway(d, 6, 9.4, 1.0, "DoorGrey", 0, "steel_green")
    k.store.marks[-1][3].update(opens="from the control", emergency=True)
    q = k.to(ESCAPE, Y0, 0, 0).ghost()  # Its -y looks to the control.
    q.box("steel_red", -2.0, -0.62, 3.6, 2.0, -0.42, 3.95)
    for u in (-1.9, 1.6):
        q.box("steel_dark", u, -0.5, 3.5, u + 0.3, -0.1, 4.05)
    parts.sign(k.to(ESCAPE, Y0 - 0.5, 0, 0), "EMERGENCY EXIT", 0, 0, 10.6, 7.4, 1.2, 0, "steel_green")
    k.light(ESCAPE, Y0 - 3, 11, (0.6, 1, 0.7), 0.35, 12)
    parts.sign(d, "EMERGENCY EXIT\nNO ENTRY", 0, -0.5, 11.0, 7.4, 2.0, 0, "steel_red")
    # Floor and ceiling between the rooms.
    parts.plate(g, "mint_floor", -A, Y0, x, Y1, 0.06, 0.1)
    parts.sign(k.to(x - 1, Y0 + 1.6, 0, -90), "REACTOR 1 >", 0, 0, 7.6, 3.0, 0.9, 0, "steel_navy")  # Who looks at it has that room at the right.


def arc(k, cx, cy, r, deg):
    """A frame on an arc: its +y goes out from the centre."""
    a = math.radians(deg)
    return k.to(cx + math.cos(a) * r, cy + math.sin(a) * r, 0, deg - 90)


def alive(k):
    g = k.ghost()
    cx, cy = -80, -36.5
    x0, x1, y0, y1 = -OUT, EAST - 0.5, -B, Y0 - 0.5
    parts.plate(g, "mint_floor", x0, y0, x1, y1, 0, 0.06)
    parts.plate(g, "ceiling", x0, y0, x1, y1, CLEAR, CLEAR + 0.2)
    g.box("mint", x0 + 14, y1 - 0.12, 0, x1, y1, 3.2)
    g.box("mint", x1 - 0.12, y0, 0, x1, y1, CLEAR)
    g.box("mint", x0, y0, 0, x1, y0 + 0.12, 3.2)
    # The great panel, with the map of the core in its middle.
    r = 46
    arc(k, cx, cy, r, 0).put("CoreMap", 0, 0, 0.06)
    k.mark("CoreMap", cx + r, cy, 8, -90, reactor=1)
    kinds = ("PanelMimic", "PanelDials", "PanelSwitches", "PanelRecorders", "PanelDials")
    step = math.degrees(2 * math.atan(3.02 / (r - 1.6)))
    first = math.degrees(math.atan(7 / (r - 1.6))) + step / 2
    for s in (-1, 1):
        for i, name in enumerate(kinds):
            arc(k, cx, cy, r, s * (first + i * step)).put(name, 0, 0, 0.06)
    end = first + 4.5 * step
    parts.sign(k, "EMERGENCY EXIT  >", -44, y1, 11.4, 8.4, 1.3, 0, "steel_green")
    for s in (-1, 1):  # Its ends
        f = arc(k, cx, cy, r, s * (end + 1.0))
        f.ghost().box("mint_dark", -0.3, -1.7, 0, 0.3, 0.1, 15.1)
    # The desks of the shift, in front of it: two groups with a way between them.
    d = 28
    wide = math.degrees(2 * math.atan(3.0 / (d - 3)))
    for s in (-1, 1):
        for i, name in enumerate(("DeskScram" if s < 0 else "DeskRods", "DeskKeys", "DeskRods")):
            a = s * (12.5 + i * wide)
            arc(k, cx, cy, d, a).put(name, 0, 0, 0.06)
            arc(k, cx, cy, d - 5.4, a).put("Armchair", 0, 0, 0.06, 180)
            q = arc(k, cx, cy, d, a)
            q.mark("Console", 0, 0, 0.06, 0, kind=name)
            if name == "DeskScram":
                q.mark("ScramButton", 0, -2, 3.2, 0, reactor=1)
    # Behind them, who is in charge.
    for s in (-1, 1):
        a = s * 24
        arc(k, cx, cy, 13, a).put("OfficeDesk", 0, 0, 0.06, 180)
        arc(k, cx, cy, 9.4, a).put("Armchair", 0, 0, 0.06, 180)
    # Behind the panel: its cables and its cabinets. One goes by either end of it.
    for i in range(16):
        y = -70 + i * 3.4
        if -8 < y:
            continue
        k.put("ServerRack", x1 - 0.2, y, 0.06, -90)
    for a in range(-30, 31, 10):
        p = np.array([cx + math.cos(math.radians(a)) * (r + 0.4), cy + math.sin(math.radians(a)) * (r + 0.4)])
        g.pipe("rubber", [(p[0] - 0.35, p[1], 9), (p[0] + 1.6, p[1], 12.6), (p[0] + 3, p[1], 14)], 0.22, 6)
    g.box("grate_dark", cx + r + 2.6, -66, 13.9, cx + r + 5.6, -6, 14.1)
    for y in range(-64, -5, 12):
        g.rod("steel_light", (cx + r + 4.1, y, 14.1), (cx + r + 4.1, y, CLEAR), 0.08, sides=6)
    # Against the walls
    for i in range(3):
        k.put("FilingCabinet", -36 + i * 2.6, y1 - 1.6, 0.06, 0)
        k.mark("Container", -36 + i * 2.6, y1 - 1.6, 0.06, 0, prop="FilingCabinet")
    k.put("Bookcase", -88, y1 - 0.2, 0.06, 0)
    k.put("Bookcase", -102, y1 - 0.2, 0.06, 0)
    k.put("Plant", -94, y1 - 2, 0.06)
    k.put("WallMedkit", -68.4, y1 - 0.75, 4.4, 0)
    # A glass wall parts the control from the gallery, from where both reactors are watched.
    xg = -97.5
    k.wall("mint", (xg, y0), (xg, y1), 0, 2.6, 0.7, [(32, 44, 0, 2.6)])
    k.wall("mint", (xg, y0), (xg, y1), 11.6, CLEAR, 0.7)
    for a, b in ((y0, y0 + 32), (y0 + 44, y1)):
        parts.window(k.to(xg, (a + b) / 2, 2.6, 90), b - a, 9, 4, 1, "steel_dark", "glass_clear", 0.3, 0.6, 0.2)
    parts.frame(k.to(xg, y0 + 38, 0, 90), 12, 11.6, 0.7, "mint_dark", 0.35)
    for s in (-1, 1):  # Whoever watches the reactors sits before the great window.
        for i, name in enumerate(("DeskRods", "DeskKeys", "DeskKeys")):
            y = cy + s * (9 + i * 6.05)
            k.put(name, -114.6, y, 0.06, 90)
            k.mark("Console", -114.6, y, 0.06, 90, kind=name)
            k.put("Armchair", -109.2, y, 0.06, 90 + 180)
    for y in (-60.5, -12.5):
        k.put("Bench", xg - 1.8, y, 0.06, 90)
    # The table where the shift is handed over.
    k.put("MeetingTable", -86, -62, 0.06, 0)
    for i in range(3):
        for s in (-1, 1):
            k.put("Armchair", -92 + i * 6, -62 + s * 5.4, 0.06, 0 if s > 0 else 180)
    # Light: a soft ring over the desks, and plates in rows.
    g_ = shapes.ring
    g_(g, "mint_dark", cx, cy, 17, 34, CLEAR - 0.9, CLEAR, 40, -62, 124)
    g_(g, "glow", cx, cy, 19, 20.2, CLEAR - 1.0, CLEAR - 0.9, 40, -60, 120)
    g_(g, "glow", cx, cy, 31, 32.2, CLEAR - 1.0, CLEAR - 0.9, 40, -60, 120)
    for a in (-48, -16, 16, 48):
        q = arc(k, cx, cy, 26, a)
        q.light(0, 0, CLEAR - 2.6, (0.97, 1, 0.9), 0.9, 34)
    for x in (-112, -96, -80):
        for y in (-62, -37, -12):
            k.put("PanelLamp", x, y, CLEAR)
    for y in (-60, -36, -12):
        k.put("PanelLamp", -21, y, CLEAR)


def dead(k):
    rng = np.random.default_rng(77)
    g = k.ghost()
    cx, cy = -66, 47
    x0, x1, y0, y1 = -OUT, EAST - 0.5, Y1 + 0.5, B
    # Floor, but where the houses of the stairs are.
    stairs = (-104.2, 17.9, -87.8, 44.2)
    holes = [(stairs[0], y0, stairs[2], stairs[3])]
    parts.plate(g, "mint_floor_dead", x0, y0, x1, y1, 0, 0.06, holes)
    gone = [(-60, 40, -46, 54), (-32, 56, -18, 70), (-84, 60, -76, 72), (-114, 50, -107, 64)]  # Plates of the ceiling that fell.
    parts.plate(g, "ceiling_dead", x0, y0, x1, y1, CLEAR, CLEAR + 0.2, holes + gone)
    g.box("mint_dead", x1 - 0.12, y0, 0, x1, y1, CLEAR)
    g.box("mint_dead", -87.7, y1 - 0.12, 0, x1, y1, 3.2)
    r = 35
    step = math.degrees(2 * math.atan(3.02 / (r - 1.6)))
    first = math.degrees(math.atan(7 / (r - 1.6))) + step / 2
    arc(k, cx, cy, r, 0).put("CoreMapDead", 0, 0, 0.06)
    k.mark("CoreMap", cx + r, cy, 8, -90, reactor=2)
    for s in (-1, 1):
        for i, name in enumerate(("PanelDialsDead", "PanelMimicDead2", "PanelRecordersDead") if s < 0 else ("PanelSwitchesDead", "PanelRecordersDead2", "PanelDialsDead2")):
            f = arc(k, cx, cy, r, s * (first + i * step))
            if s > 0 and i == 1:  # This one came off its wall and leans on the desks.
                t = np.eye(4)
                a = math.radians(9)
                t[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
                f.to(0, -0.9, -0.2).tilt(t).put(name, 0, 0, 0.06)
            else:
                f.put(name, 0, 0, 0.06)
    d = 19.5
    wide = math.degrees(2 * math.atan(3.0 / (d - 3)))
    for s in (-1, 1):
        for i, name in enumerate(("DeskScramDead" if s < 0 else "DeskRodsDead", "DeskKeysDead")):
            arc(k, cx, cy, d, s * (16 + i * wide)).put(name, 0, 0, 0.06)
    for x, y, a, over in ((-54.6, 38.6, 200, False), (-65, 48, 70, True), (-72, 47, 300, True)):  # Chairs, as they were left.
        t = np.eye(4)
        if over:
            t[1:3, 1:3] = [[0, -1], [1, 0]]
        k.to(x, y, 1.24 if over else 0.06, a).tilt(t).put("Chair", 0, 0, 0)
    # What fell: plates of the ceiling, dust, papers, and a part of the slab at the back.
    for a, b, c, e in gone:
        u, v = (a + c) / 2, (b + e) / 2
        shapes.soot(k, u, v, 8, 0.09, "grime", int(abs(u)))
        for _ in range(5):
            p, q = rng.uniform(a - 2, c + 2), rng.uniform(b - 2, e + 2)
            if math.hypot(p - cx, q - cy) > r - 4 and p < -28 or math.hypot(p - cx, q - cy) < 24 and math.hypot(p - cx, q - cy) > 14:
                continue
            s = rng.uniform(1.2, 2.2)
            k.to(p, q, 0.1 + rng.uniform(0, 0.05), rng.uniform(0, 360)).ghost().box("ceiling_dead", -s, -s, 0, s, s * 0.8, 0.16)
        for x in np.arange(a, c + 0.1, (c - a) / 2):  # The frame that held them, and wires that hang.
            g.box("steel_dark", x - 0.08, b, CLEAR + 0.02, x + 0.08, e, CLEAR + 0.18)
        for _ in range(4):
            p, q, l = rng.uniform(a + 1, c - 1), rng.uniform(b + 1, e - 1), rng.uniform(2, 6)
            g.pipe("rubber", [(p, q, CLEAR + 0.2), (p + 0.3, q, CLEAR - l * 0.5), (p + rng.uniform(-0.8, 0.8), q + 0.4, CLEAR - l)], 0.07, 5)
    # Two beams of the roof came down with a part of the slab.
    for p, q in (((-71, 20.5, CLEAR), (-61, 28, 0.6)), ((-107.4, 71, CLEAR), (-98, 58, 0.6))):
        k.beam("concrete_burnt", p, q, 1.5)
        d = np.array(q) - p
        for _ in range(4):
            u = np.array(q) + rng.uniform(-0.6, 0.6, 3)
            g.beam("rebar", tuple(u), tuple(u + d / np.linalg.norm(d) * rng.uniform(0.6, 1.4) + rng.uniform(-0.3, 0.3, 3)), 0.12)
    for u, v, w, t in ((-61, 27, 4.5, 1.6), (-97, 57, 5.5, 2.0), (-58, 62, 3.4, 1.0), (-112, 66, 5, 1.6)):
        shapes.heap(k, "rubble", (u - w, v - w, u + w, v + w), lambda x, y, u=u, v=v, w=w, t=t: max(0, t * (1 - math.hypot(x - u, y - v) / w)), 1.4, int(-u), 0.3)
        for _ in range(9):
            a, e = rng.uniform(0, 6.28), rng.uniform(0.1, 1) * w
            shapes.chunk(k, rng, "rubble" if rng.random() < 0.6 else "rubble_dark", u + math.cos(a) * e, v + math.sin(a) * e, t * (1 - e / w), rng.uniform(0.4, 1.3))
    for i in range(12):  # Cables that hang where the plates are missing, and along the great panel.
        a = math.radians(-34 + i * 6.2)
        p = np.array([cx + math.cos(a) * (r - 2.6), cy + math.sin(a) * (r - 2.6)])
        l = rng.uniform(2, 6.5)
        g.pipe(("rubber", "plastic_red", "rubber")[i % 3], [(*p, CLEAR), (p[0] - 0.3, p[1] + 0.2, CLEAR - l * 0.6), (p[0] - rng.uniform(0, 0.9), p[1] + rng.uniform(-0.6, 0.6), CLEAR - l)], 0.08, 5)
    height = lambda x, y: max(0, 6.2 * (1 - math.hypot((x + 20) / 9, (y - 66) / 9)))
    shapes.heap(k, "rubble", (-29.4, 57, x1, y1), height, 1.6, 9, 0.4)
    k.collide(-24, 62, 0, x1, y1, 3.4)
    for _ in range(26):
        x, y = rng.uniform(-32, -12), rng.uniform(52, 73)
        if math.hypot(x - cx, y - cy) < r + 2:
            continue
        shapes.chunk(k, rng, "rubble" if rng.random() < 0.6 else "rubble_dark", x, y, height(x, y), rng.uniform(0.5, 2.2))
    for _ in range(130):
        x, y = rng.uniform(-118, -34), rng.uniform(20, 73)
        if stairs[0] - 1 < x < stairs[2] + 1 and y < stairs[3] + 1:
            continue
        e = math.hypot(x - cx, y - cy)
        if 13 < e < 21 and x > cx or e > r - 3 and x > cx + 10:
            continue
        q = k.to(x, y, 0.07 + rng.uniform(0, 0.02), rng.uniform(0, 360)).ghost()
        if rng.random() < 0.6:
            q.box("plastic_white", -0.4, -0.55, 0, 0.4, 0.55, 0.012)
        else:
            shapes.chunk(k, rng, "rubble", x, y, 0.06, rng.uniform(0.25, 0.7))
    # The walls: paint that fell in sheets, rust, damp under the ceiling, and warnings by hand.
    panes = {58: [(c + 88 - 6.4, c + 88 + 6.4) for c in np.arange(-82.5, -30, 15)], 78: [(EAST - c - w / 2 - 1, EAST - c + w / 2 + 1) for c, w in SEEN[1:]]}
    for w, long, many in ((k.to(-88, y1 - 0.12), 58, 26), (k.to(x1 - 0.12, y1, 0, -90), 56, 20), (k.to(EAST, y0, 0, 180), 78, 34), (k.to(-88, y0 + 1, 0, 90), 25, 14), (k.to(-104, 44, 0, -90), 25, 12)):
        for i in range(many):
            x, z = rng.uniform(1.5, max(1.6, long - 1.5)), rng.uniform(0.5, 14)
            if 1.5 < z < 14 and any(a - 1.5 < x < b + 1.5 for a, b in panes.get(long, ())):
                continue
            shapes.stain(w, ("stained_dark", "stained_dark", "rust", "grime", "concrete_burnt")[i % 5], x, z, rng.uniform(1.2, 5), rng.uniform(1, 4.2), 400 + i + int(long) * 40, -0.03 - 0.004 * (i % 5))
        for i in range(many // 2):  # Drops that ran down from the ceiling.
            x, l = rng.uniform(1, max(1.1, long - 1)), rng.uniform(2, 7)
            w.ghost().box("grime", x, -0.06, CLEAR - l, x + rng.uniform(0.1, 0.35), -0.03, CLEAR)
    k.to(-88, y0 + 1, 0, 90).text("paint_red", "3 MIN MAX", 12, -0.02, 6.2, 2.0, font="HAND")
    k.to(-104, 44, 0, -90).text("paint_red", "DO NOT STAY", 12.5, -0.02, 6.0, 1.9, font="HAND")
    # The floor: dust, damp, flakes of paint and what the walls dropped at their foot.
    for i in range(46):
        x, y = rng.uniform(-116, -34), rng.uniform(22, 72)
        s = rng.uniform(2.5, 7)
        if stairs[0] - s < x < stairs[2] + s and y < stairs[3] + s or x + s > x1 or not y0 + s < y < y1 - s:
            continue
        shapes.disc(k, ("grime", "grime", "ashes")[i % 3], x, y, s, 0.062 + 0.0012 * i, 900 + i, 0.5, 30)
    for i in range(420):
        side = rng.integers(4)
        e = abs(rng.normal(0, 2.6)) + 0.3
        x, y = ((rng.uniform(-118, -30), y1 - e), (rng.uniform(-86, -30), y0 + e), (-87.4 + e, rng.uniform(20, 43)), (rng.uniform(-110, -34), rng.uniform(22, 72)))[side]
        if stairs[0] - 0.5 < x < stairs[2] and y < stairs[3] + 0.5:
            continue
        s = rng.uniform(0.15, 0.6)
        k.to(x, y, 0.13 + rng.uniform(0, 0.03), rng.uniform(0, 360)).ghost().mesh(("mint_dead", "ceiling_dead", "concrete_burnt")[i % 3], [(-s, -s * 0.6, 0), (s * 0.7, -s, 0.03), (s, s * 0.5, 0), (-s * 0.4, s, 0.05)], [(0, 1, 2, 3)])
    for u, v, w, t in ((-78, 72.5, 5, 1.5), (-68, 72.8, 4, 1.1), (-51, 73, 3.6, 1.2), (-85.5, 38, 3.4, 1.2), (-52, 20.6, 4.2, 1.2), (-30, 20.8, 4.6, 1.7), (-38, 21, 3, 1.0), (-117.4, 42, 2.8, 1.0)):
        shapes.heap(k, "rubble" if t > 1.15 else "rubble_dark", (max(x0, u - w), max(y0, v - w), u + w, min(y1, v + w)), lambda x, y, u=u, v=v, w=w, t=t: max(0, t * (1 - math.hypot(x - u, y - v) / w)), 1.1, int(-u * 3), 0.3)
        for _ in range(10):
            a, e = rng.uniform(0, 6.28), rng.uniform(0.2, 1.15) * w
            x, y = u + math.cos(a) * e, min(y1 - 0.8, max(y0 + 0.8, v + math.sin(a) * e))
            shapes.chunk(k, rng, ("rubble", "rubble_dark", "ceiling_dead")[rng.integers(3)], x, y, max(0.06, t * (1 - e / w)), rng.uniform(0.4, 1.5))
    for x, y, s in ((-70, 30, 7), (-96, 60, 9), (-40, 36, 6), (-112, 36, 8), (-60, 66, 7)):
        shapes.soot(k, x, y, s, 0.07 + s * 0.002, "grime", int(s * 11))
    # Its light: that of the emergency, one lamp that still works, and the red of the alarm.
    for x, y, yaw in ((-87.98, 30, 90), (x1 - 0.12, 30, -90), (-60, y1 - 0.12, 0), (-96, y1, 0)):
        k.put("RedLamp", x, y, 11.2, yaw)
        k.light(x + (3 if yaw == 90 else -3 if yaw == -90 else 0), y - (3 if yaw == 0 else 0), 10, (1, 0.16, 0.08), 0.8, 34)
    k.put("PanelLamp", -78, 34, CLEAR, 0)
    k.put("PanelLamp", -112, 30, CLEAR, 90)
    for x, y in ((-60, 68), (-100, 68), (-114, 40), (-62, 40)):  # The grey light of the day, by the windows and the hole.
        k.light(x, y, 9, (0.72, 0.84, 1), 0.8, 38)
    k.mark("Alarm", cx, cy, 12, 0, reactor=2)
    k.put("FilingCabinet", -78, y0 + 1.6, 0.06, 180)
    k.mark("Container", -78, y0 + 1.6, 0.06, 180, prop="FilingCabinet")
    k.put("Locker", -44, y1 - 1.7, 0.06, 0)
    k.mark("Container", -44, y1 - 1.7, 0.06, 0, prop="Locker")
    # In the antechamber, where the army left what it brought.
    k.put("MilitaryCrate", -108.6, 24.5, 0.06, 90)
    k.mark("Container", -108.6, 24.5, 0.06, 90, prop="MilitaryCrate")
