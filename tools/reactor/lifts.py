"""The two lifts, both out of order: that of cargo, from the dock to every floor of the main building, and that of stretchers in
the medical one. A shaft is a box against the wall of a corridor (its south side). Its doors open to the corridor, or to the
north where it is said; nothing leads from one floor to another inside of it, so that no armored door can be skipped."""

import numpy as np

import base  # noqa: F401
import controls
import kit
import lib
import parts
import plan
import shapes

UP = 0.06
DOOR, HIGH = 7.4, 10.0  # Of the freight lift,
SMALL, LOW = 5.0, 9.0  # and of that of stretchers.


def middle(shaft):
    """The x of its doors: at one side, as the counterweight goes by the other."""
    x0, _, x1, _ = shaft
    return (x0 + 1 + 1.9 + x1 - 1 - 0.6) / 2


def landing(k, w, h, number, stopped, opened=0.0, words="FREIGHT LIFT", broken=False, t=1.0):
    """Its doors in one floor: the origin is the middle of the hole, on the face of the wall towards the shaft, that is at +y. t: how thick that wall is."""
    g = k.ghost()
    parts.frame(k.to(0, -t / 2), w, h, t, "steel_yellow", 0.35, 0.18)
    q = w / 4
    for s in (-1, 1):
        for i, y in ((0, 0.14), (1, 0.42)):  # Two leaves at each side: they hide one behind the other.
            a = q * i + opened * w / 2 * (1 - i / 2)
            lo, hi = sorted((s * a, s * (a + q)))
            k.box("steel_grey", lo, y, 0.08, hi, y + 0.18, h)
            g.box("steel_dark", lo + 0.2, y - 0.03, 3.0, hi - 0.2, y, 3.3)
    g.box("steel_dark", -w / 2 - 2, 0.05, h, w / 2 + 1.8, 0.75, h + 0.7)  # The track they hang from.
    k.box("plate", -w / 2, -t, -0.1, w / 2, 0.72, UP + 0.02)
    parts.hatch(g, "paint_yellow", -w / 2, -3.6, w / 2, -1.2, UP + 0.02, 2.0, 0.7)
    parts.sign(k, words, 0, -t, h + 1.3, w + 2.6, 1.3, 0, "steel_navy")
    x = w / 2 + 1.3  # The button, and in what floor it stopped.
    g.box("alloy", x - 0.45, -t - 0.12, 3.4, x + 0.45, -t, 5.6)
    g.rod("glow_red" if stopped else "steel_dark", (x, -t - 0.2, 4.1), (x, -t - 0.1, 4.1), 0.2, sides=10)
    g.box("steel_dark", x - 0.36, -t - 0.15, 4.6, x + 0.36, -t - 0.1, 5.4)
    g.text("glow_red", str(stopped), x, -t - 0.17, 4.75, 0.6)
    if broken:
        parts.sign(k, "OUT OF ORDER", 0, 0.12, 5.6, min(w - 0.6, 5), 1.2, 0, "steel_yellow", "paint_black")
    k.mark("LiftDoor", 0, 0, 0, 0, width=w, height=h, open=opened, floor=number, works=False)


def cab(k, w, d, h, back, words):
    """The cabin: its floor is z = 0, its door is at y = 0 (south) and it is d deep. back: whether it has another at the north."""
    g = k.ghost()
    k.box("steel_dark", -w / 2, 0, -0.8, w / 2, d, -0.02)
    g.box("plate", -w / 2 + 0.1, 0.05, -0.02, w / 2 - 0.1, d - 0.05, UP)
    top = h + 0.8
    for s in (-1, 1):
        x = s * (w / 2 - 0.1)
        k.box("steel_light", x - 0.1, 0, 0, x + 0.1, d, top)
        g.box("wood_old", x - 0.1 - 0.1 * (s > 0), 0.1, 0.5, x + 0.1 + 0.1 * (s < 0), d - 0.1, 1.2)  # What trolleys hit.
        g.box("wood_old", x - 0.1 - 0.1 * (s > 0), 0.1, 2.8, x + 0.1 + 0.1 * (s < 0), d - 0.1, 3.4)
        g.beam("steel_yellow", (s * (w / 2 + 0.15), d / 2, -1.0), (s * (w / 2 + 0.15), d / 2, top + 1), 0.3, 0.8, up=(0, 1, 0))
    if back:
        for s in (-1, 1):
            k.box("steel_grey", min(0, s * w / 2), d - 0.3, 0.06, max(0, s * w / 2), d - 0.12, h)
        k.box("steel_light", -w / 2, d - 0.3, h, w / 2, d - 0.12, top)
    else:
        k.box("steel_light", -w / 2, d - 0.2, 0, w / 2, d, top)
    k.box("steel_light", -w / 2, 0, top, w / 2, d, top + 0.3)
    k.box("steel_light", -w / 2, 0.02, h + 0.1, w / 2, 0.2, top)
    g.box("steel_yellow", -w / 2 - 0.3, d / 2 - 0.4, top + 0.3, w / 2 + 0.3, d / 2 + 0.4, top + 1.1)
    g.box("steel_dark", -0.9, d / 2 - 0.5, top + 1.1, 0.9, d / 2 + 0.5, top + 1.7)
    k.put("PanelLamp", 0, d / 2, top)
    q = k.to(w / 2 - 0.2, 2.4, 0, 90 + 180)  # Its buttons, on the east wall.
    q = q.ghost()
    q.box("alloy", -0.7, -0.14, 3.2, 0.7, 0, 6.8)
    for i in range(6):
        q.rod("glow_red" if i == 5 else "steel_dark", (-0.25 + 0.5 * (i % 2), -0.22, 3.8 + 0.6 * (i // 2)), (-0.25 + 0.5 * (i % 2), -0.12, 3.8 + 0.6 * (i // 2)), 0.16, sides=10)
    parts.sign(k.to(0, d - (0.3 if back else 0.2)), words, 0, 0, 7.0, min(w - 1.4, 7), 1.8, 0, "steel_navy")


def shaft(k, box, levels, roof, doors, at, w, h, words, load, fill, t=1.0):
    """levels: the floor of each storey. doors: {storey: (side, how much it is open)}. at: where the cabin stopped. fill: the height
    of the wall of the corridor in each storey; over it there is a gap to close."""
    x0, y0, x1, y1 = box
    g = k.ghost()
    X0, X1, Y1 = x0 + 1, x1 - 1, y1 - 1
    cx, z0 = middle(box), levels[0]
    k.box("bunker", x0, y0, z0, X0, y1, roof)
    k.box("bunker", X1, y0, z0, x1, y1, roof)
    holes = []
    for n, (side, _) in doors.items():
        if side == "n":
            holes.append((x1 - 1 - cx - w / 2, x1 - 1 - cx + w / 2, levels[n - 1], levels[n - 1] + h))
    k.wall("bunker", (X1, y1 - 0.5), (X0, y1 - 0.5), z0, roof, 1.0, holes)
    for z, following in zip(levels, [*levels[1:], roof]):
        if following - z - fill > 0.2:
            k.box("bunker", x0, y0 - 0.6, z + fill, x1, y0 - 0.04, following)
    for n, z in enumerate(levels, 1):
        g.box("bunker_dark", X0, y0, z - 1.4, X1, y0 + 0.02, z - 0.2) if n > 1 else None
        if n in doors:
            side, much = doors[n]
            e = k.to(cx, y0, z) if side == "s" else k.to(cx, Y1, z, 180)
            landing(e, w, h, n, at, much, words, not much, t)
    # Rails, with what holds them, and what is at the bottom.
    ym = (y0 + Y1) / 2
    for x, s in ((X0, 1), (X1, -1)):
        if s > 0:
            x += 1.45
            for z in np.arange(z0 + 4, roof - 2, 8):
                g.box("steel_dark", X0, ym - 0.2, z, x + 0.1, ym + 0.2, z + 0.4)
        g.box("steel_light", min(x, x + s * 0.16), ym - 0.45, z0, max(x, x + s * 0.16), ym + 0.45, roof)
        g.box("alloy", min(x, x + s * 0.4), ym - 0.1, z0, max(x, x + s * 0.4), ym + 0.1, roof)
    for z in np.arange(z0 + 9, roof - 4, 17):
        k.put("BunkerLamp", cx + 1.2, Y1, z)
    for y in (ym - 2, ym + 2) if at > 1 else ():  # Buffers, for the cabin to fall on.
        g.rod("steel_dark", (cx, y, z0), (cx, y, z0 + 0.3), 0.9, sides=16)
        for i in range(6):
            g.rod("steel_yellow", (cx, y, z0 + 0.3 + i * 0.36), (cx, y, z0 + 0.5 + i * 0.36), 0.6, sides=14)
        g.rod("steel_dark", (cx, y, z0 + 0.3), (cx, y, z0 + 2.4), 0.4, sides=12)
        k.collide(cx - 0.6, y - 0.6, z0, cx + 0.6, y + 0.6, z0 + 2.4)
    if not any(s == "n" for s, _ in doors.values()):  # There the wall has a door.
        shapes.stain(k.to(cx, Y1, z0, 0), "bank_damp", 0, 3, 3, 3, 9100, -0.02)
    # The cabin, and its counterweight as low as that is high.
    z = levels[at - 1]
    deep = Y1 - 0.68 - (y0 + 0.75)
    cab(k.to(cx, y0 + 0.75, z), X1 - 0.6 - (X0 + 1.9), deep, h, any(s == "n" for s, _ in doors.values()), load)
    up, mid = z + h + 0.8 + 1.7, y0 + 0.75 + deep / 2
    low = z0 + (levels[-1] - z) + 1.2
    cw = X0 + 0.85
    k.box("steel_dark", cw - 0.45, mid - 3, low, cw + 0.45, mid + 3, low + 7)
    for i in range(6):
        g.box("steel_slate", cw - 0.5, mid - 2.8, low + 0.4 + i * 1.1, cw + 0.5, mid + 2.8, low + 1.3 + i * 1.1)
    for y in (-0.36, -0.12, 0.12, 0.36):
        g.rod("steel_dark", (cx, mid + y, up), (cx, mid + y, roof), 0.06, sides=5)
        g.rod("steel_dark", (cw, mid + y, low + 7), (cw, mid + y, roof), 0.06, sides=5)
    k.mark("Lift", cx, mid, z, 0, floor=at, works=False, load=load.split("\n")[0])
    return cx, cw, mid


def machines(k, box, roof, over, cx, cw, mid, door, words, h=11.0):
    """The room of its motor, on the roof (its slab goes from roof to over): ropes go up by its floor, that is shut."""
    x0, y0, x1, y1 = box[0] - 1, box[1] - 1, box[2] + 1, box[3] + 1
    k = k.to(0, 0, over)
    g = k.ghost()
    k.wall("wall", (x0, y0 + 0.5), (x1, y0 + 0.5), 0, h, 1.0, [(door - x0 - 2.8, door - x0 + 2.8, 0, 9)])
    k.wall("wall", (x1, y1 - 0.5), (x0, y1 - 0.5), 0, h, 1.0)
    k.wall("wall", (x0 + 0.5, y1 - 1), (x0 + 0.5, y0 + 1), 0, h, 1.0)
    k.wall("wall", (x1 - 0.5, y0 + 1), (x1 - 0.5, y1 - 1), 0, h, 1.0)
    k.box("coping", x0 - 0.5, y0 - 0.5, h, x1 + 0.5, y1 + 0.5, h + 1)
    k.box("smooth", x0 + 0.9, y0 + 0.9, 0, x1 - 0.9, y1 - 0.9, 0.3)
    g.box("clad", x0 - 0.2, y0 - 0.2, h - 1.6, x1 + 0.2, y1 + 0.2, h - 0.1)
    parts.doorway(k.to(door, y0 + 0.5), 5.6, 9, 1.0, "DoorGrey", 84)
    parts.sign(k.to(x0, (y0 + y1) / 2, 0, -90), words, 0, 0, 6.4, min(y1 - y0 - 3, 11), 2.4, 0, "steel_navy")
    # The wheel over the ropes of the cabin, a smaller one over those of the counterweight, and the motor at its side.
    z, r = 3.4, 1.5
    a, b = cx - r, cw + 0.7
    for y in (mid - 1.0, mid + 1.0):
        k.box("steel_dark", cw - 0.6, y - 0.25, 0.3, cx + 1.4, y + 0.25, 1.5)
        for x in (a, b):
            g.box("steel_dark", x - 0.35, y - 0.2, 1.5, x + 0.35, y + 0.2, z + 0.4 if x == a else 2.8)
    g.rod("steel_yellow", (a, mid - 0.6, z), (a, mid + 0.6, z), r, sides=28)
    g.rod("steel_dark", (a, mid - 0.7, z), (a, mid + 0.7, z), 0.5, sides=14)
    g.rod("steel_yellow", (b, mid - 0.55, 2.4), (b, mid + 0.55, 2.4), 0.7, sides=20)
    g.rod("steel_dark", (b, mid - 1.1, 2.4), (b, mid + 1.1, 2.4), 0.2, sides=8)
    g.rod("steel_dark", (a, mid - 1.2, z), (a, mid + 1.8, z), 0.35, sides=10)
    for y in (-0.36, -0.12, 0.12, 0.36):
        g.rod("steel_dark", (cx, mid + y, 0.2), (cx, mid + y, z), 0.06, sides=5)
        g.rod("steel_dark", (cw, mid + y, 0.2), (cw, mid + y, 2.4), 0.06, sides=5)
        g.rod("steel_dark", (a - 0.6, mid + y, z + 1.36), (b - 0.3, mid + y, 2.4 + 0.62), 0.06, sides=5)
    k.box("steel_dark", a - 1.7, mid + 1.5, 0.3, a + 1.7, mid + 5.4, 1.6)
    g.rod("steel_green", (a, mid + 1.7, z), (a, mid + 5.2, z), 1.5, sides=20)
    for i in range(6):
        g.rod("steel_dark", (a, mid + 2.2 + i * 0.5, z), (a, mid + 2.35 + i * 0.5, z), 1.62, sides=20)
    k.collide(b - 1, mid - 1.2, 0, a + 1.7, mid + 5.4, z + 1.6)
    k.put("PanelLamp", (x0 + x1) / 2, (y0 + y1) / 2, h)
    k.mark("Machine", a, mid, 0.3, 0, kind="lift")


def cabinet(k, words):
    """What told the motor when to turn, dead."""
    g = k.ghost()
    k.box("steel_grey", -2.6, -1.4, 0.0, 2.6, 0, 7.6, 0.06)
    for s in (-1, 1):
        g.box("steel_dark", s * 1.28 - 1.2, -1.44, 0.4, s * 1.28 + 1.2, -1.4, 7.2)
        g.box("alloy", s * 0.25 - 0.06, -1.52, 3.2, s * 0.25 + 0.06, -1.42, 4.4)
        for i in range(3):
            g.rod("glow_red" if s > 0 and not i else "steel_light", (s * 1.28 + (i - 1) * 0.6, -1.52, 6.4), (s * 1.28 + (i - 1) * 0.6, -1.42, 6.4), 0.16, sides=10)
    parts.sign(k, words, 0, 0, 8.6, 5, 1.1, 0, "steel_navy")


def main(b):
    """Of cargo. It opens to the loading bay at the north, and to the corridor on the other floors; it stopped at the laboratories."""
    from mainbuilding import CLEAR, level

    k = b.of("Ascensor de carga")
    controls.props(k.store)
    lib.load(k.store, "ToolCart", "WoodenCrate")
    levels = [level(n) for n in range(1, 6)]
    roof = level(5) + CLEAR + 0.2
    cx, cw, mid = shaft(k, plan.LIFT, levels, roof, {1: ("n", 0.55), 2: ("s", 0), 3: ("s", 0), 4: ("s", 1.0), 5: ("s", 0)}, 4, DOOR, HIGH, "FREIGHT LIFT", "MAX LOAD 5000 KG\nNO PASSENGERS", CLEAR + 0.2)
    c = k.to(0, 0, levels[3] + UP)
    c.put("WoodenCrate", cx + 2.6, mid + 4.0, 0, 8)
    c.mark("Container", cx + 2.6, mid + 4.0, 0, 8, prop="WoodenCrate")
    c.put("Pallet", cx - 2.0, mid + 3.0, 0, 90)
    machines(k, plan.LIFT, roof, level(6), cx, cw, mid, plan.LIFT[2] - 2.4, "LIFT MACHINE ROOM\nAUTHORISED STAFF", 13.0)
    m = k.to(0, 0, level(6) + 0.3)
    cabinet(m.to(plan.LIFT[0] + 5.6, plan.LIFT[3]), "LIFT CONTROL")
    m.put("ToolCart", plan.LIFT[2] - 1.6, plan.LIFT[3] - 3.0, 0, -90)
    m.mark("Container", plan.LIFT[2] - 1.6, plan.LIFT[3] - 3.0, 0, -90, prop="ToolCart")


def medical(k, f):
    """Of stretchers, two floors. The doors below are open: who was in it left it there."""
    k = f.of("Ascensor de camillas")
    lib.load(k.store, "ToolCart")
    cx, cw, mid = shaft(k, plan.MED_LIFT, [0, 17], 33.9, {1: ("s", 1.0), 2: ("s", 0)}, 1, SMALL, LOW, "STRETCHER LIFT", "BEDS FIRST\nMAX 1600 KG", 14.6, 0.8)
    k.put("Stretcher", cx + 1.0, mid, UP, 4)
    machines(k, plan.MED_LIFT, 33.9, 35, cx, cw, mid, plan.MED_LIFT[2] - 2.0, "LIFT MACHINE ROOM")
