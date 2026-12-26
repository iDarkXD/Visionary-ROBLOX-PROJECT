"""Furniture of the main building. What goes on a wall has its back at y = 0 and looks to -y; the rest is centred."""

import math

import numpy as np

import kit


def rifle(g, x, y, z, long=5.2, kind=0, mat="steel_dark", grip="plastic_dark"):
    """A rifle on its side against y, that points to +x."""
    a = x - long / 2
    g.box(mat, a + 1.5, y - 0.14, z, a + 3.2, y, z + 0.42)
    g.box(grip, a, y - 0.12, z - 0.12, a + 1.1, y - 0.02, z + 0.36)
    g.box(mat, a + 1.0, y - 0.1, z + 0.12, a + 1.6, y - 0.04, z + 0.3)
    g.box(grip, a + 3.2, y - 0.16, z + 0.02, a + 4.3, y, z + 0.36)
    g.rod(mat, (a + 4.3, y - 0.08, z + 0.2), (a + long, y - 0.08, z + 0.2), 0.05, sides=6)
    g.hexa(grip, [(a + 1.62, y - 0.12, z - 0.55), (a + 1.9, y - 0.12, z - 0.55), (a + 1.9, y - 0.03, z - 0.55), (a + 1.62, y - 0.03, z - 0.55)], [(a + 1.75, y - 0.12, z), (a + 2.08, y - 0.12, z), (a + 2.08, y - 0.03, z), (a + 1.75, y - 0.03, z)])
    g.hexa(mat, [(a + 2.55, y - 0.12, z - 0.75), (a + 2.95, y - 0.12, z - 0.7), (a + 2.95, y - 0.03, z - 0.7), (a + 2.55, y - 0.03, z - 0.75)], [(a + 2.4, y - 0.12, z), (a + 2.85, y - 0.12, z), (a + 2.85, y - 0.03, z), (a + 2.4, y - 0.03, z)])
    if kind % 2:
        g.rod(mat, (a + 1.9, y - 0.08, z + 0.62), (a + 3.1, y - 0.08, z + 0.62), 0.13, sides=8)
        g.box(mat, a + 2.4, y - 0.12, z + 0.4, a + 2.6, y - 0.04, z + 0.56)
    else:
        g.box(mat, a + 1.7, y - 0.1, z + 0.42, a + 2.9, y - 0.05, z + 0.58)


def pistol(g, x, y, z, mat="steel_dark"):
    g.box(mat, x - 0.5, y - 0.12, z + 0.3, x + 0.5, y, z + 0.56)
    g.box("plastic_dark", x - 0.45, y - 0.1, z - 0.2, x - 0.12, y - 0.02, z + 0.3)
    g.box(mat, x - 0.1, y - 0.08, z + 0.1, x + 0.12, y - 0.04, z + 0.3)


def screen(g, picture, w, h, x=0, y=0, z=0, yaw=0, pitch=0, frame="steel_dark", deep=0.3):
    """A screen with its case. Its middle is at x, y, z and it looks to -y."""
    k = g.to(x, y, z, yaw)
    if pitch:
        c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        m = np.eye(4)
        m[1:3, 1:3] = [[c, -s], [s, c]]
        k = k.tilt(m)
    k.box(frame, -w / 2 - 0.14, 0, -h / 2 - 0.14, w / 2 + 0.14, deep, h / 2 + 0.14)
    k.mesh("pic_" + picture, [(-w / 2, -0.03, -h / 2), (w / 2, -0.03, -h / 2), (w / 2, -0.03, h / 2), (-w / 2, -0.03, h / 2)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]])


# The consoles of the walls, under a big screen: what each post has. (picture, lever, label)
CONSOLES = {
    "FireControlHailguard": (("screen_hailguard", True, None), ("screen_radar", False, None), ("screen_hailguard", True, None)),
    "FireControlSkyward": (("screen_skyward", True, None), ("screen_radar", False, None), ("screen_skyward", True, None)),
    "FireControlIrongate": (("screen_irongate", True, None), ("screen_radar", False, None), ("screen_irongate", True, None)),
    "HatchControl": (("screen_status", False, None), (None, True, "BUNKER HATCH"), ("screen_gates", False, None)),
    "GateControl": tuple((None, True, name) for name in ("VEHICLE GATE", "AIRCRAFT GATE", "BUNKER HATCH", "HANGAR DOORS", "LOCKDOWN")),
}


def console(p, g, posts):
    """A console with its back on a wall, in the style of the desks of the operators. A post every 5, from -x to +x."""
    w = len(posts) * 2.5 + 0.5
    g.prism("steel", [(-2.3, 0), (-2.3, 0.4), (-2.0, 2.3), (-3.0, 2.5), (-3.0, 2.8), (-1.3, 3.2), (-0.7, 4.3), (0, 4.3), (0, 0)], "x", 0.2 - w, w - 0.2)
    for x in (-w, w - 0.2):
        g.prism("steel_dark", [(-2.4, 0), (-2.4, 0.4), (-2.1, 2.2), (-3.1, 2.4), (-3.1, 2.9), (-1.35, 3.32), (-0.75, 4.42), (0, 4.42), (0, 0)], "x", x, x + 0.2)

    def top(y):
        return 2.8 + (y + 3.0) * 0.4 / 1.7

    def plate(mat, x0, y0, x1, y1, low, high):
        g.hexa(mat, [(x, y, top(y) + low) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(x, y, top(y) + high) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])

    tilt = math.atan2(0.6, 1.1)
    lean = np.eye(4)
    lean[1:3, 1:3] = [[math.cos(tilt), math.sin(tilt)], [-math.sin(tilt), math.cos(tilt)]]
    for i, (picture, lever, label) in enumerate(posts):
        m = (i - (len(posts) - 1) / 2) * 5
        plate("control", m - 2.35, -2.8, m + 2.35, -1.5, -0.02, 0.07)
        if picture:
            screen(g, picture, 2.0, 1.0, m, -1.06, 3.76, 0, -math.degrees(tilt), "steel_dark", 0.08)
        if label:
            k = g.to(m, -1.06, 3.76).tilt(lean)
            k.box("steel_dark", -2.1, 0, -0.4, 2.1, 0.08, 0.4)
            k.box("plastic_red" if label == "LOCKDOWN" else "plastic_dark", -2.0, -0.04, -0.32, 2.0, 0, 0.32)
            k.text("glow_cold", label, 0, -0.05, -0.18, 0.5)
        if not lever:
            continue
        for j in range(5):
            x = m - 2.1 + j * 0.4
            g.box(("glow_green", "glow_amber", "steel_light", "glow_green", "glow_red")[j], x, -1.95, top(-1.95) + 0.04, x + 0.22, -1.73, top(-1.73) + 0.12)
        plate("plastic_dark", m - 2.1, -2.7, m - 0.1, -2.15, 0.05, 0.1)
        x = m + 1.3  # The lever, in its slot.
        plate("steel_dark", x - 0.42, -2.7, x + 0.42, -1.6, 0.02, 0.12)
        g.beam("steel_light", (x, -2.05, top(-2.05)), (x, -2.35, top(-2.05) + 0.85), 0.13)
        g.ball("plastic_red", x, -2.38, top(-2.05) + 0.95, 0.2, 8, 6)
        g.box("vent", m - 1.8, -2.34, 0.7, m + 1.8, -2.05, 1.9)
    g.box("glow_blue", 0.4 - w, -2.92, 2.4, w - 0.4, -2.8, 2.5)
    p.light(0, -2.6, 5, (0.6, 0.9, 1), 0.25, 10)
    p.collide(-w, -2.9, 0, w, 0, 4.2)


def shelf(g, w, deep, h, levels, post="steel_grey", deck="steel_light", back=False):
    """An open shelf with its back at y = 0. Returns the height of each level."""
    for x in (-w / 2, w / 2):
        for y in (-deep, 0):
            s = 1 if y else -1
            g.box(post, x - 0.12 * (1 if x < 0 else 1), y, 0, x + 0.12, y + 0.2 * (1 if y else -1), h)
    out = []
    for i in range(levels):
        z = 0.5 + (h - 0.7) * i / (levels - 1)
        g.box(deck, -w / 2, -deep, z, w / 2, 0, z + 0.14)
        out.append(z + 0.14)
    if back:
        g.box(post, -w / 2, -0.08, 0.5, w / 2, 0, h)
    return out


def build(store):
    if "OfficeDesk" in store.props:
        return
    rng = np.random.default_rng(4)

    def new(name):
        p = kit.prop(store, name)
        return p, p.ghost()

    # ---------------------------------------------------------------- Offices and command
    p, g = new("OfficeDesk")  # 7 x 3.4, who works is at +y.
    g.box("wood", -3.5, -1.7, 2.75, 3.5, 1.7, 3.0, 0.05)
    g.box("steel_dark", -3.3, -1.5, 0.3, 3.3, -1.35, 2.75)
    for x in (-3.3, 1.7):
        g.box("wood_dark", x, -1.4, 0, x + 1.6, 1.5, 2.75)
        for z in (0.35, 1.15, 1.95):
            g.box("wood", x + 0.1, 1.5, z, x + 1.5, 1.58, z + 0.7)
            g.box("alloy", x + 0.55, 1.58, z + 0.3, x + 1.05, 1.68, z + 0.4)
    screen(g, "screen_status", 2.4, 1.5, 0.6, -0.9, 4.55, 180)
    g.box("steel_dark", 0.35, -1.0, 3.0, 0.85, -0.8, 3.8)
    g.box("steel_dark", -0.2, -1.2, 3.0, 1.4, -0.5, 3.06)
    g.box("plastic_dark", -0.4, 0.3, 3.0, 1.6, 0.95, 3.08)
    g.box("linen", -2.9, 0.2, 3.0, -1.6, 1.2, 3.05)
    g.box("card", -3.1, -1.2, 3.0, -1.9, -0.4, 3.35)
    g.drum("ceramic", 2.6, 0.6, 3.0, 0.2, 0.42, 10)
    g.rod("brass", (-0.9, -1.1, 3.0), (-0.9, -1.1, 4.1), 0.06, sides=6)
    g.rod("steel_green", (-1.4, -1.1, 4.15), (-0.4, -1.1, 4.15), 0.25, sides=10)
    p.collide(-3.5, -1.7, 0, 3.5, 1.7, 3)

    p, g = new("ChiefDesk")  # Bigger, for those of high rank.
    g.box("wood_dark", -5, -2.1, 2.8, 5, 2.1, 3.1, 0.08)
    g.box("wood_dark", -4.8, -1.9, 0, 4.8, -1.6, 2.8)
    for i in range(4):
        g.box("wood", -4.5 + i * 2.3, -2.0, 0.4, -2.4 + i * 2.3, -1.88, 2.4, 0.05)
    for x in (-4.8, 2.9):
        g.box("wood_dark", x, -1.7, 0, x + 1.9, 1.9, 2.8)
        for z in (0.3, 1.1, 1.9):
            g.box("wood", x + 0.12, 1.9, z, x + 1.78, 1.98, z + 0.7)
            g.box("brass", x + 0.7, 1.98, z + 0.3, x + 1.2, 2.08, z + 0.4)
    g.box("leather_brown", -1.7, -0.2, 3.1, 1.7, 1.7, 3.14)
    screen(g, "screen_text", 2.4, 1.5, 2.6, -0.4, 4.6, 160)
    g.box("steel_dark", 2.4, -0.5, 3.1, 2.8, -0.2, 3.9)
    g.box("plastic_red", -3.9, -0.4, 3.1, -2.9, 0.5, 3.4, 0.1)
    g.box("plastic_red", -4.05, -0.15, 3.4, -2.75, 0.2, 3.65, 0.1)
    g.box("linen", -0.7, 0.2, 3.14, 0.6, 1.4, 3.18)
    for x, m in ((-1.2, "flag_red"), (-0.7, "flag_green")):
        g.rod("brass", (x, -1.4, 3.1), (x, -1.4, 5.1), 0.04, sides=6)
        g.box(m, x + 0.02, -1.42, 4.3, x + 0.5, -1.38, 5.0)
    p.collide(-5, -2.1, 0, 5, 2.1, 3.1)

    p, g = new("Armchair")  # Looks to -y.
    for i in range(5):
        a = 2 * math.pi * i / 5
        g.beam("steel_dark", (0, 0, 0.35), (math.cos(a) * 1.1, math.sin(a) * 1.1, 0.25), 0.2)
        g.ball("rubber", math.cos(a) * 1.1, math.sin(a) * 1.1, 0.14, 0.14, 6, 4)
    g.rod("steel_dark", (0, 0, 0.3), (0, 0, 1.7), 0.14, sides=8)
    g.box("leather", -1.2, -1.1, 1.7, 1.2, 1.0, 2.2, 0.18)
    g.box("leather", -1.15, 0.7, 2.2, 1.15, 1.2, 5.2, 0.2)
    g.box("leather", -0.8, 0.55, 4.5, 0.8, 0.8, 5.0, 0.1)
    for x in (-1.3, 1.3):
        g.box("leather", x - 0.16, -0.7, 2.9, x + 0.16, 0.8, 3.15, 0.08)
        g.box("steel_dark", x - 0.08, 0.1, 2.0, x + 0.08, 0.4, 2.95)
    p.collide(-1.2, -1.1, 0, 1.2, 1.2, 2.2)

    p, g = new("MeetingTable")  # 20 x 7.
    g.box("wood_dark", -10, -3.5, 2.7, 10, 3.5, 3.05, 0.1)
    g.box("leather_brown", -9, -2.6, 3.05, 9, 2.6, 3.08)
    for x in (-6.5, 6.5):
        g.box("wood_dark", x - 0.9, -1.8, 0, x + 0.9, 1.8, 2.7)
    for i in range(6):
        for s in (-1, 1):
            x = -7.5 + i * 3
            g.box("linen", x - 0.5, s * 2.0 - 0.35, 3.08, x + 0.5, s * 2.0 + 0.35, 3.1)
            if i % 2:
                g.drum("ceramic", x + 0.9, s * 2.1, 3.08, 0.17, 0.35, 8)
    p.collide(-10, -3.5, 0, 10, 3.5, 3.05)

    p, g = new("WarTable")  # The table of the strategic map: 22 x 14.
    g.box("steel_dark", -10, -6, 0, 10, 6, 0.5)
    g.loft("steel", [[(-9.6, -5.6, 0.5), (9.6, -5.6, 0.5), (9.6, 5.6, 0.5), (-9.6, 5.6, 0.5)], [(-9.6, -5.6, 1.6), (9.6, -5.6, 1.6), (9.6, 5.6, 1.6), (-9.6, 5.6, 1.6)], [(-11, -7, 2.9), (11, -7, 2.9), (11, 7, 2.9), (-11, 7, 2.9)], [(-11, -7, 3.2), (11, -7, 3.2), (11, 7, 3.2), (-11, 7, 3.2)]])
    for a, b, c, d in ((-11, -7, 11, -6.3), (-11, 6.3, 11, 7), (-11, -6.3, -10.3, 6.3), (10.3, -6.3, 11, 6.3)):
        g.box("steel_dark", a, b, 3.2, c, d, 3.45)
    g.mesh("pic_map", [(-10.3, -6.3, 3.24), (10.3, -6.3, 3.24), (10.3, 6.3, 3.24), (-10.3, 6.3, 3.24)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]])
    for s in (-1, 1):
        g.box("glow_blue", -9.7, s * 5.72, 0.8, 9.7, s * 5.6, 0.95)
    for i, (x, y, m) in enumerate(((-7.6, 4.2, "steel_navy"), (-7.0, 3.7, "steel_navy"), (-5.1, 0.2, "steel_red"), (-4.4, 0.7, "steel_red"), (-3.6, 4.1, "steel_yellow"), (0.1, -0.2, "steel_navy"), (6, 0.4, "steel_red"), (6.6, -0.3, "steel_red"), (8.3, 4.5, "steel_yellow"), (2, 4.0, "steel_navy"))):
        if i % 3 == 0:
            g.rod(m, (x, y, 3.24), (x, y, 3.9), 0.22, 0.08, 8)
            g.ball(m, x, y, 3.95, 0.16, 8, 5)
        elif i % 3 == 1:
            g.box(m, x - 0.3, y - 0.18, 3.24, x + 0.3, y + 0.18, 3.46)
            g.box(m, x - 0.12, y - 0.12, 3.46, x + 0.14, y + 0.12, 3.6)
            g.rod(m, (x + 0.1, y, 3.53), (x + 0.55, y, 3.55), 0.04, sides=5)
        else:
            g.rod("brass", (x, y, 3.24), (x, y, 4.2), 0.03, sides=5)
            g.box(m, x, y - 0.02, 3.85, x + 0.5, y + 0.02, 4.18)
    p.light(0, 0, 6, (0.7, 0.85, 1), 0.5, 16)
    p.collide(-11, -7, 0, 11, 7, 3.4)

    for name, pics in (("Workstation", ("screen_text", "screen_radar")), ("StationHailguard", ("screen_hailguard", "screen_status")), ("StationSkyward", ("screen_skyward", "screen_radar")), ("StationIrongate", ("screen_irongate", "screen_status")), ("StationGates", ("screen_gates", "screen_status"))):
        p, g = new(name)  # A desk of an operator: 8 wide; who works is at -y and looks to +y.
        g.prism("steel", [(-1.9, 2.7), (1.6, 3.2), (1.6, 0), (1.0, 0), (0.6, 2.4), (-1.9, 2.4)], "x", -4, 4)
        for x in (-4, 3.75):
            g.prism("steel_dark", [(-1.9, 2.8), (1.7, 3.35), (1.7, 0), (-0.4, 0), (-0.9, 2.2), (-1.9, 2.3)], "x", x, x + 0.25)
        g.box("steel_dark", -4, 1.0, 3.1, 4, 1.7, 4.0)
        screen(g, pics[0], 3.4, 2.1, -1.95, 0.95, 5.15, 6, -6)
        screen(g, pics[1], 3.4, 2.1, 1.95, 0.95, 5.15, -6, -6)
        g.hexa("control", [(-3.4, -1.0, 2.86), (3.4, -1.0, 2.86), (3.4, 0.5, 3.07), (-3.4, 0.5, 3.07)], [(-3.4, -1.0, 2.96), (3.4, -1.0, 2.96), (3.4, 0.5, 3.17), (-3.4, 0.5, 3.17)])
        for i in range(12):
            x = -3 + i * 0.5
            g.box(("glow_green", "glow_amber", "steel_light", "glow_red")[(i * 7) % 4], x, 0.05, 3.1, x + 0.22, 0.27, 3.2)
        g.box("plastic_dark", -1.3, -0.85, 2.95, 1.3, -0.2, 3.05)
        g.rod("steel_dark", (2.6, -0.5, 2.95), (2.6, -0.62, 3.6), 0.08, sides=6)
        g.ball("glow_red" if "Station" in name else "rubber", 2.6, -0.64, 3.68, 0.15, 8, 5)
        g.box("vent", -3, 1.6, 0.5, 3, 1.72, 2.2)
        p.light(0, -0.8, 5, (0.6, 0.9, 1), 0.25, 9)
        p.collide(-4, -1.9, 0, 4, 1.7, 4)

    for name, posts in CONSOLES.items():
        console(*new(name), posts)

    p, g = new("ServerRack")  # On a wall: 3 x 3.2 x 9.
    g.box("steel_dark", -1.5, -3.2, 0, 1.5, 0, 9, 0.06)
    g.box("servers", -1.3, -3.26, 0.4, 1.3, -3.18, 8.6)
    for i in range(10):
        z = 0.7 + i * 0.78
        for j in range(3):
            g.box(("glow_green", "glow_blue", "glow_green", "glow_amber")[(i * 3 + j * 5) % 4], 0.5 + j * 0.24, -3.3, z, 0.62 + j * 0.24, -3.24, z + 0.1)
        g.box("steel_light", -1.2, -3.31, z - 0.12, 1.2, -3.24, z - 0.07)
    p.collide(-1.5, -3.2, 0, 1.5, 0, 9)

    p, g = new("FlagStand")
    g.drum("brass", 0, 0, 0, 0.8, 0.2, 14)
    g.rod("wood_dark", (0, 0, 0.2), (0, 0, 9.4), 0.1, sides=8)
    g.ball("brass", 0, 0, 9.6, 0.24, 8, 6)
    fold = [(0.05, 0), (0.5, -0.45), (0.9, 0.1), (1.35, -0.4), (1.7, 0.1), (2.05, -0.15)]
    for i, (a, b) in enumerate(zip(fold, fold[1:])):
        drop = i * 0.55
        q = [(*a, 3.2 + drop), (*b, 3.75 + drop), (*b, 9.0 - drop * 0.25), (*a, 9.1 - drop * 0.25)]
        g.mesh("flag_green" if i % 5 else "flag_gold", q, [(0, 1, 2, 3), (3, 2, 1, 0)])
    p.collide(-0.7, -0.7, 0, 0.7, 0.7, 9)

    p, g = new("Bookcase")  # 6 x 1.6 x 9
    g.box("wood_dark", -3, -0.12, 0, 3, 0, 9)
    for x in (-3, 2.8):
        g.box("wood_dark", x, -1.6, 0, x + 0.2, 0, 9)
    for i in range(6):
        z = 0.2 + i * 1.72
        g.box("wood_dark", -2.8, -1.5, z, 2.8, -0.1, z + 0.15)
        if i < 5:
            x = -2.7
            while x < 2.3:
                w = 0.18 + rng.random() * 0.2
                h = 0.95 + rng.random() * 0.4
                if rng.random() < 0.86:
                    g.box(("leather_brown", "flag_red", "flag_green", "steel_navy", "card", "leather")[rng.integers(6)], x, -1.2, z + 0.15, x + w - 0.02, -0.25, z + 0.15 + h)
                x += w
    p.collide(-3, -1.6, 0, 3, 0, 9)

    p, g = new("Plant")
    g.loft("ceramic", [[(math.cos(i * math.pi / 5) * r, math.sin(i * math.pi / 5) * r, z) for i in range(10)] for r, z in ((0.6, 0), (0.95, 1.6), (0.95, 1.8))])
    for i in range(16):
        a = i * 2.4
        r, h = 0.9 + (i % 4) * 0.28, 2.6 + (i % 5) * 0.65
        c, s = math.cos(a), math.sin(a)
        q = [(0.1 * c, 0.1 * s, 1.7), (r * 0.6 * c - 0.28 * s, r * 0.6 * s + 0.28 * c, h * 0.8 + 0.6), (r * 1.3 * c, r * 1.3 * s, h + 0.4), (r * 0.6 * c + 0.28 * s, r * 0.6 * s - 0.28 * c, h * 0.8 + 0.6)]
        g.mesh("leaves", q, [(0, 1, 2, 3), (3, 2, 1, 0)])
    p.collide(-0.8, -0.8, 0, 0.8, 0.8, 2)

    p, g = new("Reception")  # A counter of 18 x 5, that looks to -y.
    g.box("wood_dark", -9, -2.5, 0, 9, -1.7, 4.0)
    g.box("steel_green", -8.7, -2.62, 0.5, 8.7, -2.5, 3.6)
    g.box("brass", -8.7, -2.68, 3.2, 8.7, -2.6, 3.34)
    g.box("terrazzo_dark", -9.3, -2.9, 4.0, 9.3, -1.3, 4.25, 0.06)
    for s in (-1, 1):
        g.box("wood_dark", s * 9, -2.5, 0, s * 8.2, 2.5, 4.0)
        g.box("terrazzo_dark", s * 9.3, -1.3, 4.0, s * 7.9, 2.7, 4.25, 0.06)
    g.box("wood", -8.2, -1.7, 2.7, 8.2, 0.6, 2.95)
    for x in (-4, 3):
        screen(g, "screen_gates" if x < 0 else "screen_status", 2.6, 1.6, x, -1.0, 4.35, 180)
        g.box("steel_dark", x - 0.25, -1.15, 2.95, x + 0.25, -0.85, 3.6)
        g.box("plastic_dark", x - 1, -0.3, 2.95, x + 1, 0.3, 3.05)
    g.box("linen", -0.7, -0.6, 2.95, 0.5, 0.3, 3.02)
    p.collide(-9.2, -2.8, 0, 9.2, -1.4, 4.2)
    for s in (-1, 1):
        p.collide(min(s * 9.2, s * 7.9), -1.4, 0, max(s * 9.2, s * 7.9), 2.6, 4.2)

    p, g = new("Whiteboard")  # On a wall: 9 x 5.4, its lower side at z = 0.
    g.box("alloy", -4.6, -0.2, -0.1, 4.6, 0, 5.5)
    g.mesh("pic_board", [(-4.4, -0.24, 0.1), (4.4, -0.24, 0.1), (4.4, -0.24, 5.3), (-4.4, -0.24, 5.3)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]])
    g.box("alloy", -2, -0.6, -0.1, 2, -0.2, 0.0)

    # ---------------------------------------------------------------- Weapons
    p, g = new("GunWall")  # 12 wide panel with rifles and pistols.
    g.box("steel_dark", -6, -0.25, 1, 6, 0, 11)
    g.box("steel_grey", -5.8, -0.3, 1.2, 5.8, -0.24, 10.8)
    for i in range(5):
        for j, x in enumerate((-2.95, 2.95)):
            z = 3.9 + i * 1.45
            rifle(g, x, -0.42, z, 5.2, i + j, "steel_dark", ("plastic_dark", "wood", "steel_olive")[(i + j) % 3])
            for q in (x - 1.4, x + 1.3):
                g.box("steel_yellow", q - 0.06, -0.62, z - 0.12, q + 0.06, -0.28, z - 0.02)
    for i in range(7):
        pistol(g, -5 + i * 1.65, -0.3, 2.3)
    g.box("steel_light", -5.8, -0.9, 1.2, 5.8, -0.25, 1.4)
    for x in (-4, 0, 4):
        g.box("glow_cold", x - 1.5, -0.7, 11.05, x + 1.5, -0.4, 11.15)
        g.box("steel_dark", x - 1.7, -0.8, 11.15, x + 1.7, 0, 11.4)
    p.light(0, -2, 9.5, (0.9, 0.96, 1), 0.7, 18)
    p.collide(-6, -0.7, 1, 6, 0, 11)

    p, g = new("GunRack")  # Two sides, 9 wide, with rifles standing.
    g.box("steel_green", -4.5, -1.5, 0, 4.5, 1.5, 0.6)
    g.box("steel_green", -4.5, -0.25, 0.6, 4.5, 0.25, 6.4)
    for s in (-1, 1):
        g.box("steel_green", -4.5, min(0, s * 0.95), 4.3, 4.5, max(0, s * 0.95), 4.5)
        for i in range(8):
            x = -3.95 + i * 1.13
            y = s * 0.75
            g.box("plastic_dark" if i % 3 else "wood", x - 0.1, y - 0.24, 0.6, x + 0.1, y + 0.24, 1.7)
            g.box("steel_dark", x - 0.1, y - 0.2, 1.7, x + 0.1, y + 0.2, 3.3)
            g.box("plastic_dark", x - 0.12, y - 0.16, 3.3, x + 0.12, y + 0.16, 4.4)
            g.rod("steel_dark", (x, y, 4.4), (x, y, 5.7), 0.05, sides=6)
            g.box("steel_dark", x - 0.07, y + s * 0.2, 2.0, x + 0.07, y + s * 0.75, 2.5)
    p.collide(-4.5, -1.5, 0, 4.5, 1.5, 5.8)

    p, g = new("HeavyRack")  # Machine guns and launchers on a stand; 9 wide, on a wall.
    lv = shelf(g, 9, 2.6, 8, 4, "steel_olive", "steel_dark", True)
    for z, n in ((lv[0], 0), (lv[1], 1), (lv[2], 2)):
        if n == 0:
            for i in range(3):
                g.box("ammo", -4.2 + i * 2.9, -2.3, z, -1.8 + i * 2.9, -0.3, z + 1.3, 0.06)
        elif n == 1:
            for x in (-2.2, 2.2):
                g.rod("steel_olive", (x - 1.9, -1.3, z + 0.55), (x + 1.9, -1.3, z + 0.55), 0.36, sides=12)
                g.rod("steel_dark", (x - 2.0, -1.3, z + 0.55), (x - 1.8, -1.3, z + 0.55), 0.46, sides=12)
                g.box("steel_dark", x - 0.4, -1.45, z + 0.05, x - 0.1, -1.15, z + 0.5)
        else:
            for x in (-2.2, 2.2):
                rifle(g, x, -1.2, z + 0.75, 4.2, 1)
                g.box("steel_dark", x + 0.3, -1.6, z, x + 0.5, -0.8, z + 0.8)
    p.collide(-4.5, -2.6, 0, 4.5, 0, 8)

    p, g = new("ArmoryCounter")  # 14 x 3, with weapons on it.
    g.box("steel_dark", -7, -1.5, 0, 7, 1.5, 0.3)
    g.box("steel_green", -6.8, -1.3, 0.3, 6.8, 1.3, 3.4)
    g.box("rubber", -7, -1.5, 3.4, 7, 1.5, 3.6)
    for i in range(6):
        g.box("steel_grey", -6.6 + i * 2.25, -1.38, 0.6, -4.6 + i * 2.25, -1.3, 3.1)
        g.box("alloy", -5.9 + i * 2.25, -1.5, 2.6, -5.3 + i * 2.25, -1.38, 2.75)
    m = np.eye(4)
    m[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
    for x, r in ((-4, 8), (1.6, -6)):
        q = np.eye(4)
        q[2, 3] = 3.62
        rifle(g.to(x, 0, 0, r).tilt(q @ m), 0, 0.14, 0, 5, 1)
    g.box("ammo", 4.2, -0.9, 3.6, 6.2, 0.6, 4.7, 0.05)
    p.collide(-7, -1.5, 0, 7, 1.5, 3.6)

    p, g = new("AmmoShelf")  # 10 wide with ammunition boxes.
    for z in shelf(g, 10, 2.8, 9.6, 4, "steel_olive", "grate")[:-1]:
        x = -4.7
        while x < 3.6:
            w = (1.0, 1.35, 2.1)[rng.integers(3)]
            h = (1.0, 1.4, 1.75)[rng.integers(3)]
            m_ = ("ammo", "ammo", "ammo_sand", "steel_olive")[rng.integers(4)]
            g.box(m_, x, -2.5, z, x + w, -0.5, z + h, 0.05)
            g.box("steel_dark", x + w * 0.3, -1.7, z + h, x + w * 0.7, -1.3, z + h + 0.12)
            g.box("paint_yellow", x + w * 0.25, -2.53, z + h * 0.4, x + w * 0.75, -2.5, z + h * 0.62)
            x += w + 0.14
    p.collide(-5, -2.8, 0, 5, 0, 9.6)

    p, g = new("ShellPallet")  # Shells of a tank standing on a pallet.
    for y in (-1.9, 0, 1.9):
        g.box("wood_old", -2.4, y - 0.18, 0, 2.4, y + 0.18, 0.45)
    g.box("wood_light", -2.4, -2.1, 0.45, 2.4, 2.1, 0.62)
    for i in range(5):
        for j in range(4):
            x, y = -1.8 + i * 0.9, -1.4 + j * 0.93
            g.rod("brass", (x, y, 0.62), (x, y, 2.7), 0.33, sides=10)
            g.rod(("steel_olive", "steel_dark", "steel_yellow")[(i + j) % 3], (x, y, 2.7), (x, y, 4.0), 0.29, 0.05, 10, caps=False)
    for z in (1.4, 2.4):
        for s in (-1, 1):
            g.box("steel_light", -2.25, s * 1.8 - 0.05, z, 2.25, s * 1.8 + 0.05, z + 0.2)
            g.box("steel_light", s * 2.2 - 0.05, -1.8, z, s * 2.2 + 0.05, 1.8, z + 0.2)
    p.collide(-2.4, -2.1, 0, 2.4, 2.1, 3.8)

    p, g = new("MissileCradle")  # Two missiles in their cradle: 12 long.
    for x in (-3.8, 3.8):
        g.box("steel_yellow", x - 0.3, -2, 0, x + 0.3, 2, 0.5)
        for y in (-1, 1):
            g.box("steel_yellow", x - 0.25, y - 0.35, 0.5, x + 0.25, y + 0.35, 1.12)
        for y in (-2, 0, 2):
            g.box("steel_yellow", x - 0.25, y - 0.18, 0.5, x + 0.25, y + 0.18, 1.9)
    for y in (-1, 1):
        g.rod("shell", (-5, y, 1.7), (3.6, y, 1.7), 0.62, sides=14)
        g.rod("shell", (3.6, y, 1.7), (6, y, 1.7), 0.62, 0.05, 14)
        g.rod("steel_red", (2.6, y, 1.7), (2.95, y, 1.7), 0.64, sides=14)
        g.rod("steel_dark", (-5.3, y, 1.7), (-5, y, 1.7), 0.45, sides=12)
        for a in (45, 135, 225, 315):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            for x0 in (-4.8, 0.4):
                g.mesh("steel_grey", [(x0, y + 0.55 * c, 1.7 + 0.55 * s), (x0 + 1.2, y + 0.55 * c, 1.7 + 0.55 * s), (x0 + 0.7, y + 1.05 * c, 1.7 + 1.05 * s), (x0, y + 1.05 * c, 1.7 + 1.05 * s)], [(0, 1, 2, 3), (3, 2, 1, 0)])
    p.collide(-5.3, -1.9, 0, 6, 1.9, 2.5)

    p, g = new("PartsWall")  # Parts of weapons on a perforated board, with bins under them: 10 wide.
    g.box("steel_grey", -5, -0.2, 3.6, 5, 0, 10)
    g.box("steel_dark", -5, -2.6, 3.0, 5, 0, 3.3)
    for x in (-4.8, 4.8):
        g.box("steel_dark", x - 0.15, -2.5, 0, x + 0.15, 0, 3)
        g.box("steel_dark", x - 0.15, -0.2, 3.25, x + 0.15, 0, 3.7)  # The board stands on the bench.
    for i in range(6):
        g.box("plastic_blue" if i % 2 else "plastic_red", -4.8 + i * 1.62, -2.3, 3.3, -3.4 + i * 1.62, -0.6, 4.3)
        g.box("steel_dark", -4.7 + i * 1.62, -2.2, 4.1, -3.5 + i * 1.62, -0.7, 4.32)
    for i in range(6):  # Barrels.
        g.rod("steel_dark", (-4.5 + i * 0.5, -0.4, 5.2), (-4.5 + i * 0.5, -0.4, 8 + (i % 3) * 0.6), 0.09, sides=8)
        g.rod("steel_dark", (-4.5 + i * 0.5, -0.4, 5.2), (-4.5 + i * 0.5, -0.4, 5.7), 0.17, sides=8)
    for i in range(4):  # Receivers, stocks and magazines.
        z = 5.1 + i * 1.1
        g.box("steel_dark", -1.0, -0.4, z, 0.8, -0.2, z + 0.5)
        g.box("steel_dark", -0.5, -0.4, z - 0.25, -0.2, -0.22, z)
        g.box(("wood", "plastic_dark")[i % 2], 1.4, -0.4, z - 0.1, 2.5, -0.2, z + 0.45)
        g.box("steel_dark", 3.2, -0.42, z - 0.1, 3.6, -0.2, z + 0.75)
        g.box("steel_dark", 3.95, -0.42, z - 0.1, 4.35, -0.2, z + 0.75)
    for i in range(3):
        g.box("steel_olive", -4.6 + i * 3.1, -2.2, 0, -2.2 + i * 3.1, -0.4, 1.6, 0.08)
    p.collide(-5, -2.6, 0, 5, 0, 3.4)
    p.collide(-5, -0.4, 3.4, 5, 0, 10)

    p, g = new("AccessoryCase")  # Glass counter with sights, silencers and grips: 9 x 3.
    g.box("steel_dark", -4.5, -1.5, 0, 4.5, 1.5, 2.5)
    g.box("steel_navy", -4.3, -1.58, 0.3, 4.3, -1.5, 2.2)
    g.box("foam", -4.3, -1.3, 2.5, 4.3, 1.3, 2.62)
    for i in range(6):
        x = -3.6 + i * 1.42
        g.rod("steel_dark", (x - 0.45, -0.75, 2.85), (x + 0.45, -0.75, 2.85), 0.17, sides=10)  # Sights
        g.rod("steel_dark", (x - 0.55, -0.75, 2.85), (x - 0.3, -0.75, 2.85), 0.24, 0.2, 10)
        g.box("steel_dark", x - 0.25, -0.85, 2.62, x + 0.25, -0.65, 2.72)
        g.rod("steel" if i % 2 else "steel_dark", (x - 0.5, 0.05, 2.76), (x + 0.5, 0.05, 2.76), 0.14, sides=10)  # Silencers
        g.box("plastic_dark", x - 0.12, 0.6, 2.62, x + 0.14, 1.2, 2.86)  # Grips
        g.box("steel_red" if i % 3 == 0 else "steel_dark", x + 0.35, 0.7, 2.62, x + 0.6, 1.1, 2.84)
    for a, b, c, d in ((-4.5, -1.5, 4.5, -1.4), (-4.5, 1.4, 4.5, 1.5), (-4.5, -1.4, -4.4, 1.4), (4.4, -1.4, 4.5, 1.4)):
        g.box("glass", a, b, 2.5, c, d, 3.9)
    g.box("glass", -4.5, -1.5, 3.9, 4.5, 1.5, 3.98)
    for x in (-4.45, 4.45):
        for y in (-1.45, 1.45):
            g.box("alloy", x - 0.08, y - 0.08, 2.5, x + 0.08, y + 0.08, 4)
    p.collide(-4.5, -1.5, 0, 4.5, 1.5, 3.98)

    # ---------------------------------------------------------------- Gear
    p, g = new("VestStand")  # A vest and a helmet on their stand.
    g.drum("steel_dark", 0, 0, 0, 0.9, 0.15, 12)
    g.rod("steel_dark", (0, 0, 0.1), (0, 0, 5.3), 0.1, sides=8)
    g.loft("ballistic", [[(-0.85, -0.42, 2.6), (0.85, -0.42, 2.6), (0.85, 0.42, 2.6), (-0.85, 0.42, 2.6)], [(-1.05, -0.55, 3.6), (1.05, -0.55, 3.6), (1.05, 0.5, 3.6), (-1.05, 0.5, 3.6)], [(-0.95, -0.5, 4.5), (0.95, -0.5, 4.5), (0.95, 0.45, 4.5), (-0.95, 0.45, 4.5)], [(-0.5, -0.3, 4.9), (0.5, -0.3, 4.9), (0.5, 0.3, 4.9), (-0.5, 0.3, 4.9)]])
    for i in range(3):
        g.box("ballistic_black", -0.75 + i * 0.52, -0.82, 2.75, -0.3 + i * 0.52, -0.5, 3.5, 0.06)
    g.box("ballistic_black", -0.6, -0.68, 3.75, 0.6, -0.5, 4.25, 0.05)
    g.lathe("steel_olive", 0, 0, [(0.62, 5.2), (0.66, 5.35), (0.6, 5.75), (0.36, 6.05), (0, 6.15)], 14)
    g.box("steel_olive", -0.35, -0.72, 5.25, 0.35, -0.5, 5.4)
    g.rod("steel_dark", (0, 0, 5.2), (0, 0, 6.12), 0.1, sides=8)  # What holds the helmet.
    p.collide(-1, -0.7, 0, 1, 0.6, 6.1)

    p, g = new("GearShelf")  # Helmets, boots, folded clothes and packs: 10 wide.
    lv = shelf(g, 10, 2.6, 9.4, 5, "steel_navy", "steel_light")
    for i in range(6):
        x = -4.1 + i * 1.65
        g.lathe(("steel_olive", "armor_sand", "steel_dark")[i % 3], x, -1.3, [(0.62, lv[3]), (0.66, lv[3] + 0.15), (0.6, lv[3] + 0.6), (0.36, lv[3] + 0.9), (0, lv[3] + 1.0)], 12)
        for s in (-0.28, 0.28):  # Boots.
            g.box("leather", x + s - 0.2, -2.1, lv[0], x + s + 0.2, -0.9, lv[0] + 0.45, 0.08)
            g.box("leather", x + s - 0.2, -1.4, lv[0] + 0.3, x + s + 0.2, -0.9, lv[0] + 1.35, 0.08)
        for j in range(3):
            g.box(("ballistic", "ballistic_tan", "ballistic_grey")[(i + j) % 3], x - 0.65, -2.2, lv[1] + j * 0.36, x + 0.65, -0.5, lv[1] + 0.32 + j * 0.36, 0.1)
        if i % 2 == 0:
            g.box(("ballistic", "ballistic_black", "ballistic_tan")[i // 2], x - 0.6, -2.0, lv[2], x + 1.0, -0.5, lv[2] + 1.55, 0.25)
            g.box("ballistic_black", x - 0.3, -2.3, lv[2] + 0.2, x + 0.7, -1.9, lv[2] + 0.9, 0.12)
    p.collide(-5, -2.6, 0, 5, 0, 9.4)

    p, g = new("ClothesRail")  # Uniforms on hangers: 9 wide.
    for x in (-4.4, 4.4):
        g.beam("steel_light", (x, -1.2, 0.1), (x, 1.2, 0.1), 0.18)
        g.rod("steel_light", (x, 0, 0.1), (x, 0, 6.6), 0.1, sides=8)
    g.rod("steel_light", (-4.5, 0, 6.6), (4.5, 0, 6.6), 0.09, sides=8)
    for i in range(12):
        x = -4 + i * 0.72
        m_ = ("ballistic", "ballistic_tan", "ballistic", "ballistic_grey")[i % 4]
        g.rod("steel_dark", (x, 0, 6.1), (x, 0, 6.7), 0.03, sides=5)
        g.loft(m_, [[(x - 0.16, -0.85, 3.0), (x + 0.16, -0.85, 3.0), (x + 0.16, 0.85, 3.0), (x - 0.16, 0.85, 3.0)], [(x - 0.22, -1.0, 5.4), (x + 0.22, -1.0, 5.4), (x + 0.22, 1.0, 5.4), (x - 0.22, 1.0, 5.4)], [(x - 0.1, -0.35, 6.15), (x + 0.1, -0.35, 6.15), (x + 0.1, 0.35, 6.15), (x - 0.1, 0.35, 6.15)]])
    p.collide(-4.5, -1, 0, 4.5, 1, 6.7)

    p, g = new("LockerBank")  # Six lockers together, lighter than those with loot: 12 wide.
    g.box("steel_dark", -6, -1.9, 0, 6, 0, 0.35)
    g.box("locker", -6, -2, 0.35, 6, 0, 8, 0.03)
    for i in range(6):
        x = -6 + i * 2
        g.box("locker", x + 0.07, -2.1, 0.5, x + 1.93, -2.0, 7.85)
        for z in (6.9, 7.15, 7.4, 1.0, 1.25):
            g.box("steel_dark", x + 0.5, -2.13, z, x + 1.5, -2.08, z + 0.1)
        g.box("alloy", x + 1.5, -2.25, 3.9, x + 1.7, -2.1, 4.6)
        g.box("steel_yellow", x + 0.65, -2.13, 6.2, x + 1.35, -2.09, 6.5)
    g.prism("locker", [(-2.05, 8), (0, 8), (0, 8.7)], "x", -6, 6)
    p.collide(-6, -2.1, 0, 6, 0, 8.4)

    p, g = new("ChangingBench")  # 9 long, with hooks over it on both sides.
    for i in range(3):
        g.box("wood_light", -4.5, -1.6 + i * 0.4, 1.75, 4.5, -1.28 + i * 0.4, 1.95)
        g.box("wood_light", -4.5, 0.48 + i * 0.4, 1.75, 4.5, 0.8 + i * 0.4, 1.95)
    for x in (-4, 0, 4):
        g.box("steel_dark", x - 0.12, -1.5, 1.5, x + 0.12, 1.5, 1.75)
        g.box("steel_dark", x - 0.12, -0.12, 0, x + 0.12, 0.12, 7)
        g.box("steel_dark", x - 0.12, -1.3, 0, x + 0.12, -1.1, 1.5)
        g.box("steel_dark", x - 0.12, 1.1, 0, x + 0.12, 1.3, 1.5)
    g.box("wood_light", -4.5, -0.2, 6.2, 4.5, 0.2, 6.9)
    for i in range(7):
        x = -3.9 + i * 1.3
        for s in (-1, 1):
            g.beam("alloy", (x, s * 0.2, 6.4), (x, s * 0.5, 6.6), 0.09)
            if (i * 3 + s) % 4 == 0:
                g.loft("ballistic" if i % 2 else "ballistic_tan", [[(x - 0.5, s * 0.45 - 0.2, 3.4), (x + 0.5, s * 0.45 - 0.2, 3.4), (x + 0.5, s * 0.45 + 0.2, 3.4), (x - 0.5, s * 0.45 + 0.2, 3.4)], [(x - 0.6, s * 0.45 - 0.2, 5.8), (x + 0.6, s * 0.45 - 0.2, 5.8), (x + 0.6, s * 0.45 + 0.2, 5.8), (x - 0.6, s * 0.45 + 0.2, 5.8)], [(x - 0.12, s * 0.4 - 0.08, 6.4), (x + 0.12, s * 0.4 - 0.08, 6.4), (x + 0.12, s * 0.4 + 0.08, 6.4), (x - 0.12, s * 0.4 + 0.08, 6.4)]])
    p.collide(-4.5, -1.6, 0, 4.5, 1.6, 1.95)
    p.collide(-4.5, -0.3, 1.95, 4.5, 0.3, 7)

    p, g = new("Shower")  # A stall of 5 x 5 with its back at y = 0.
    for x in (-2.5, 2.4):
        g.box("tile", x, -5, 0, x + 0.1, 0, 7.6)
        p.collide(x, -5, 0, x + 0.1, 0, 7.6)
    g.box("tile", -2.4, -0.12, 0, 2.4, 0, 7.6)  # Its back, that holds the pipe.
    g.rod("alloy", (0, -0.2, 3), (0, -0.2, 7.6), 0.08, sides=6)
    g.rod("alloy", (0, -0.2, 7.6), (0, -1.4, 7.4), 0.08, sides=6)
    g.rod("alloy", (0, -1.4, 7.42), (0, -1.42, 7.25), 0.4, sides=12)
    g.box("alloy", -0.4, -0.35, 3.6, 0.4, -0.15, 3.9)
    g.box("grate", -0.6, -2.6, 0.02, 0.6, -1.4, 0.06)
    g.rod("alloy", (-2.4, -4.9, 7.2), (2.4, -4.9, 7.2), 0.06, sides=6)
    for i in range(8):
        x = 0.4 + i * 0.27
        g.box("linen", x, -4.9 - 0.1 * (i % 2), 0.8, x + 0.27, -4.8 - 0.1 * (i % 2), 7.2)

    for name, open_ in (("ToiletStall", 0), ("ToiletStallOpen", 72)):  # A cabin of 4.2 x 6.2 with its back at y = 0; its door is at -y.
        p, g = new(name)
        for x in (-2.1, 2.0):
            p.box("plastic_white", x, -6.0, 0.7, x + 0.1, 0, 7.2)
            for y in (-5.8, -0.2):
                g.box("alloy", x - 0.02, y - 0.12, 0, x + 0.12, y + 0.12, 7.3)
        g.box("alloy", -2.1, -6.1, 7.2, 2.1, -5.9, 7.45)
        for a, b in ((-2.1, -1.5), (1.5, 2.1)):
            p.box("plastic_white", a, -6.05, 0.7, b, -5.95, 7.2)
        d = p.to(-1.5, -6.0, 0, open_)
        d.box("locker_grey", 0.03, -0.05, 0.8, 2.96, 0.05, 7.0)
        for z in (1.6, 6.2):
            g.rod("alloy", (-1.5, -6.0, z - 0.2), (-1.5, -6.0, z + 0.2), 0.09, sides=6)
        d.ghost().box("alloy", 2.5, -0.16, 3.6, 2.8, 0.16, 3.9)
        # The toilet, with its tank, and the paper.
        g.box("ceramic", -0.85, -0.8, 1.7, 0.85, 0, 3.5, 0.12)
        g.box("ceramic", -0.95, -0.85, 3.5, 0.95, 0, 3.7, 0.06)
        g.box("alloy", -0.2, -0.45, 3.7, 0.2, -0.2, 3.76)
        oval = lambda w, a, b, z: [(w * math.cos(t), (a + b) / 2 + (b - a) / 2 * math.sin(t), z) for t in (i * math.pi / 8 for i in range(16))]
        g.loft("ceramic", [oval(0.55, -1.9, -0.5, 0), oval(0.5, -1.8, -0.5, 0.7), oval(0.88, -2.6, -0.5, 1.55), oval(0.92, -2.7, -0.5, 1.7)])
        g.loft("plastic_white", [oval(0.94, -2.74, -0.62, 1.7), oval(0.94, -2.74, -0.62, 1.86)])
        g.box("ceramic", -0.5, -0.8, 0.6, 0.5, 0, 1.75)
        g.rod("linen", (2.0, -2.0, 2.6), (1.62, -2.0, 2.6), 0.26, sides=12)
        p.collide(-0.95, -2.7, 0, 0.95, 0, 1.86)
        p.collide(-0.95, -0.85, 1.86, 0.95, 0, 3.7)

    p, g = new("Sinks")  # Three sinks with their mirror: 10 wide.
    g.box("ceramic", -5, -2, 2.6, 5, 0, 3.0, 0.08)
    for x in (-3.3, 0, 3.3):
        g.rod("steel_light", (x, -1.05, 3.02), (x, -1.05, 2.95), 0.62, sides=14)
        g.pipe("alloy", [(x, -0.3, 3.0), (x, -0.3, 3.6), (x, -0.9, 3.55)], 0.07, 6)
        g.rod("alloy", (x, -0.9, 2.6), (x, -0.9, 1.4), 0.1, sides=8)
        g.box("glass_dark", x - 1.3, -0.12, 4.2, x + 1.3, 0, 7.2)
        g.box("alloy", x - 1.4, -0.08, 4.1, x + 1.4, 0, 7.3)
    p.collide(-5, -2, 0, 5, 0, 3)

    # ---------------------------------------------------------------- Shooting range
    p, g = new("RangeBooth")  # A stall 9 wide; one shoots to -y from the other side of its table.
    for x in (-4.5, 4.5):
        g.box("panel_dark", x - 0.2, -1, 0, x + 0.2, 5, 9)
        p.collide(x - 0.2, -1, 0, x + 0.2, 5, 9)
        g.box("foam", x - 0.3, -0.8, 3.5, x + 0.3, 4.8, 8.8)
    g.box("steel_dark", -4.3, -1, 3.2, 4.3, 0.9, 3.5)
    g.box("rubber", -4.1, -0.9, 3.5, 4.1, 0.8, 3.58)
    p.collide(-4.3, -1, 0, 4.3, 0.9, 3.5)
    g.box("steel_green", -4.3, -0.9, 0, 4.3, -0.7, 3.2)
    g.box("steel_dark", -4.5, -1, 8.6, 4.5, 0.4, 9)
    g.box("steel_dark", 2.6, 0.1, 3.58, 3.6, 0.7, 4.4)
    g.box("glow_green", 2.75, 0.68, 3.85, 3.4, 0.74, 4.25)
    g.box("ammo", -3.8, 0, 3.58, -2.6, 0.7, 4.2, 0.04)
    g.rod("steel_red", (-1.9, 0.35, 3.58), (-1.9, 0.35, 3.9), 0.3, sides=10)
    g.box("glow", -2, -0.6, 8.5, 2, -0.2, 8.6)
    p.light(0, 1.2, 8, power=0.45, reach=14)

    p, g = new("Target")  # Hangs from a rail at z = 11, looks to +y.
    g.box("steel_dark", -0.15, -0.15, 8.2, 0.15, 0.15, 11)
    g.box("steel_dark", -1.6, -0.1, 8.0, 1.6, 0.1, 8.25)
    g.box("card", -1.5, -0.06, 3.6, 1.5, 0.0, 8.05)
    g.mesh("pic_target", [(1.45, 0.02, 3.65), (-1.45, 0.02, 3.65), (-1.45, 0.02, 8.0), (1.45, 0.02, 8.0)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]])

    # ---------------------------------------------------------------- Medicine
    p, g = new("HospitalBed")  # Its head is at y = 0 and it goes to -y.
    for x in (-1.5, 1.5):
        for y in (-0.8, -7.2):
            g.rod("steel_dark", (x - 0.1, y, 0.35), (x + 0.1, y, 0.35), 0.33, sides=12)
            g.box("alloy", x - 0.1, y - 0.1, 0.5, x + 0.1, y + 0.1, 1.7)
    g.box("steel_white", -1.8, -7.9, 1.7, 1.8, -0.2, 2.0, 0.05)
    g.box("linen", -1.7, -7.8, 2.0, 1.7, -2.6, 2.6, 0.18)
    g.hexa("linen", [(-1.7, -2.7, 2.05), (1.7, -2.7, 2.05), (1.7, -0.4, 3.1), (-1.7, -0.4, 3.1)], [(-1.7, -2.8, 2.6), (1.7, -2.8, 2.6), (1.7, -0.7, 3.65), (-1.7, -0.7, 3.65)])
    g.box("towel", -1.78, -7.85, 2.3, 1.78, -4, 2.68, 0.1)
    g.hexa("linen", [(-1.1, -1.8, 3.05), (1.1, -1.8, 3.05), (1.1, -0.75, 3.6), (-1.1, -0.75, 3.6)], [(-1.0, -1.85, 3.4), (1.0, -1.85, 3.4), (1.0, -0.8, 3.95), (-1.0, -0.8, 3.95)])
    for y in (-0.15, -8.0):
        g.box("steel_white", -1.8, y - 0.1, 1.7, 1.8, y + 0.1, 4.0 if y > -1 else 3.4, 0.05)
    for x in (-1.85, 1.85):
        for z in (2.9, 3.4):
            g.rod("alloy", (x, -5.8, z), (x, -2.6, z), 0.06, sides=6)
        for y in (-5.8, -4.2, -2.6):
            g.rod("alloy", (x, y, 1.9), (x, y, 3.4), 0.06, sides=6)
    p.collide(-1.9, -8.1, 0, 1.9, 0, 2.7)

    p, g = new("Monitor")  # Vital signs, on wheels, with a drip.
    for a in range(5):
        c, s = math.cos(a * 1.2566), math.sin(a * 1.2566)
        g.beam("alloy", (0, 0, 0.3), (c * 0.8, s * 0.8, 0.2), 0.12)
        g.ball("rubber", c * 0.8, s * 0.8, 0.13, 0.13, 6, 4)
    g.rod("alloy", (0, 0, 0.3), (0, 0, 7.4), 0.07, sides=8)
    screen(g, "screen_medical", 1.7, 1.1, 0, -0.25, 4.6, 0, 0, "plastic_white", 0.5)
    g.beam("alloy", (-0.6, 0, 7.2), (0.6, 0, 7.2), 0.07)
    g.loft("glass", [[(0.4, -0.12, 5.9), (0.8, -0.12, 5.9), (0.8, 0.12, 5.9), (0.4, 0.12, 5.9)], [(0.3, -0.16, 6.9), (0.9, -0.16, 6.9), (0.9, 0.16, 6.9), (0.3, 0.16, 6.9)]])
    g.rod("alloy", (0.6, 0, 6.85), (0.6, 0, 7.2), 0.04, sides=5)
    g.box("plastic_white", -0.6, -0.4, 2.3, 0.6, 0.3, 2.5)
    p.collide(-0.6, -0.5, 0, 0.6, 0.5, 5.4)

    p, g = new("Curtain")  # Between two beds: from y = 0 to -8, hangs from a rail at z = 8.
    g.rod("alloy", (0, 0, 8), (0, -8.6, 8), 0.06, sides=6)
    for y in (0, -8.6):
        g.rod("alloy", (0, y, 0), (0, y, 8), 0.07, sides=6)
    n = 20
    pts = [(0.16 * (1 if i % 2 else -1), -0.3 - 8 * i / n) for i in range(n + 1)]
    g.mesh("towel", [(x, y, 0.9) for x, y in pts] + [(x, y, 7.9) for x, y in pts], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)] + [(n + 1 + i, n + 2 + i, i + 1, i) for i in range(n)])

    p, g = new("MedShelf")  # Medicines: 8 wide, with glass doors.
    g.box("steel_white", -4, -0.1, 0, 4, 0, 9)
    for x in (-4, -0.06, 3.88):
        g.box("steel_white", x, -1.8, 0, x + 0.12, 0, 9)
    g.box("steel_white", -4, -1.8, 0, 4, 0, 0.5)
    g.box("steel_white", -4, -1.8, 8.8, 4, 0, 9)
    for i in range(5):
        z = 0.5 + i * 1.66
        g.box("steel_white", -4, -1.7, z, 4, 0, z + 0.1)
        x = -3.7
        while x < 3.3:
            m_ = ("plastic_white", "plastic_blue", "plastic_orange", "tile_mint", "plastic_red", "card")[rng.integers(6)]
            if rng.random() < 0.5:
                g.rod(m_, (x + 0.2, -0.9, z + 0.1), (x + 0.2, -0.9, z + 0.75), 0.2, sides=8)
                g.rod("plastic_white", (x + 0.2, -0.9, z + 0.75), (x + 0.2, -0.9, z + 0.92), 0.16, sides=8)
                x += 0.52
            else:
                w = 0.5 + rng.random() * 0.5
                g.box(m_, x, -1.3, z + 0.1, x + w, -0.4, z + 0.6 + rng.random() * 0.5)
                x += w + 0.12
    for x in (-3.94, 0.04):
        g.box("glass", x, -1.86, 0.5, x + 3.9, -1.8, 8.8)
        g.box("alloy", x + (3.5 if x < 0 else 0.2), -1.98, 4, x + (3.65 if x < 0 else 0.35), -1.86, 5.2)
    p.collide(-4, -1.9, 0, 4, 0, 9)

    p, g = new("MedkitShelf")  # Medkits: 9 wide.
    lv = shelf(g, 9, 2.4, 8.6, 4, "steel_white", "steel_white")
    for j, z in enumerate(lv[:-1]):
        for i in range(4):
            x = -3.3 + i * 2.2
            m_ = "first_aid" if (i + j) % 3 else "plastic_white"
            g.box(m_, x - 0.95, -2.1, z, x + 0.95, -0.6, z + 1.4, 0.14)
            q = "plastic_white" if m_ == "first_aid" else "first_aid"  # A plain label: the red cross is a protected emblem.
            g.box(q, x - 0.6, -2.15, z + 0.5, x + 0.6, -2.09, z + 0.9)
            g.box("steel_dark", x - 0.3, -1.45, z + 1.4, x + 0.3, -1.25, z + 1.55)
    p.collide(-4.5, -2.4, 0, 4.5, 0, 8.6)

    p, g = new("OperatingTable")
    g.box("steel_white", -1.3, -1.8, 0, 1.3, 1.8, 0.5, 0.1)
    g.rod("alloy", (0, 0, 0.5), (0, 0, 2.7), 0.6, sides=14)
    g.box("steel_light", -1.5, -4.2, 2.7, 1.5, 4.2, 2.95)
    g.box("leather", -1.4, -4.1, 2.95, 1.4, 1.9, 3.35, 0.1)
    g.box("leather", -1.0, 2.1, 2.95, 1.0, 4.0, 3.45, 0.14)
    g.box("towel", -1.55, -3.6, 3.3, 1.55, 0.8, 3.42)
    for s in (-1, 1):
        g.box("leather", s * 1.6, 0.6, 3.0, s * 2.6, 1.5, 3.25, 0.08)
        g.box("alloy", s * 1.2, 0.95, 2.86, s * 1.9, 1.15, 3.04)  # The arm of its rest
    p.collide(-1.5, -4.2, 0, 1.5, 4.2, 3.4)

    p, g = new("SurgeryLamp")  # Hangs from a ceiling that is at z = 0; its head is at -6.6.
    g.drum("steel_white", 0, 0, -0.4, 0.9, 0.4, 14)
    g.rod("steel_white", (0, 0, -3), (0, 0, -0.4), 0.18, sides=10)
    for a, r, z in ((20, 2.6, -6.2), (200, 2.0, -5.4)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        g.pipe("steel_white", [(0, 0, -2.8), (c * r, s * r, -3.2), (c * r, s * r, z + 0.4)], 0.13, 8)
        g.lathe("steel_white", c * r, s * r, [(1.5, z), (1.6, z + 0.15), (1.2, z + 0.5), (0, z + 0.6)], 20)
        g.rod("steel_white", (c * r, s * r, z + 0.02), (c * r, s * r, z), 1.5, sides=20)
        for i in range(6):
            q = i * math.pi / 3
            g.rod("glow_cold", (c * r + math.cos(q) * 0.9, s * r + math.sin(q) * 0.9, z + 0.01), (c * r + math.cos(q) * 0.9, s * r + math.sin(q) * 0.9, z - 0.04), 0.36, sides=10)
        g.rod("glow_cold", (c * r, s * r, z + 0.01), (c * r, s * r, z - 0.04), 0.36, sides=10)
    p.light(0, 0, -6.8, (0.95, 0.98, 1), 1.3, 22)

    p, g = new("InstrumentCart")
    for x in (-1.3, 1.3):
        for y in (-0.8, 0.8):
            g.rod("alloy", (x, y, 0.25), (x, y, 3.2), 0.07, sides=6)
            g.ball("rubber", x, y, 0.16, 0.16, 6, 4)
    for z in (0.9, 3.0):
        g.box("steel_light", -1.4, -0.9, z, 1.4, 0.9, z + 0.1)
    g.box("towel", -1.2, -0.7, 3.1, 1.2, 0.7, 3.13)
    for i in range(7):
        g.box("alloy", -1.0 + i * 0.3, -0.5, 3.13, -0.94 + i * 0.3, 0.3 - (i % 3) * 0.15, 3.18)
    g.drum("steel_light", 0.9, 0.5, 3.12, 0.26, 0.2, 10)
    g.box("plastic_white", -0.9, -0.6, 1.0, 0.3, 0.5, 1.7)
    p.collide(-1.4, -0.9, 0, 1.4, 0.9, 3.1)

    p, g = new("OxygenTanks")
    g.box("steel_dark", -1.6, -1.4, 0, 1.6, 0, 0.2)
    for x, m_ in ((-1, "steel_green"), (0, "steel_white"), (1, "steel_green")):
        g.rod(m_, (x, -0.7, 0.2), (x, -0.7, 4.2), 0.44, sides=14)
        g.ball(m_, x, -0.7, 4.2, 0.44, 14, 4, low=0)
        g.rod("brass", (x, -0.7, 4.6), (x, -0.7, 5.0), 0.1, sides=8)
        g.box("steel_red", x - 0.25, -0.8, 5.0, x + 0.25, -0.6, 5.08)
    g.box("steel_light", -1.6, -1.2, 3.0, 1.6, -1.12, 3.2)
    p.collide(-1.6, -1.4, 0, 1.6, 0, 4.7)

    # ---------------------------------------------------------------- Workshop and warehouse
    p, g = new("DrillPress")
    g.box("iron", -1.1, -1.3, 0, 1.1, 1.1, 0.4)
    g.rod("steel_light", (0, 0.5, 0.4), (0, 0.5, 6.4), 0.28, sides=12)
    g.box("iron", -0.9, -1.1, 2.9, 0.9, 0.4, 3.1)
    g.box("steel_green", -0.7, -1.3, 5.2, 0.7, 1.4, 6.8, 0.2)
    g.rod("steel_light", (0, -0.7, 4.2), (0, -0.7, 5.2), 0.16, sides=10)
    g.rod("steel_dark", (0, -0.7, 3.5), (0, -0.7, 4.2), 0.06, sides=6)
    for a in (0, 120, 240):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        g.rod("steel_light", (0.75, -0.4, 5.7), (0.85, -0.4 + c * 0.9, 5.7 + s * 0.9), 0.05, sides=6)
        g.ball("steel_dark", 0.85, -0.4 + c * 0.9, 5.7 + s * 0.9, 0.12, 6, 4)
    p.collide(-1.1, -1.3, 0, 1.1, 1.3, 6.6)

    p, g = new("Lathe")  # 8 long
    g.box("steel_green", -4, -1.2, 0, -1.6, 1.2, 2.6, 0.1)
    g.box("steel_green", 2, -1.2, 0, 4, 1.2, 2.6, 0.1)
    g.box("iron", -4, -0.9, 2.6, 4, 0.9, 3.0)
    g.box("steel_green", -4, -1.1, 3.0, -1.7, 1.1, 5.0, 0.15)
    g.rod("steel_light", (-1.7, 0, 4.1), (-1.0, 0, 4.1), 0.7, sides=16)
    g.rod("steel_light", (-1.0, 0, 4.1), (2.2, 0, 4.1), 0.2, sides=10)
    g.box("steel_green", 2.4, -0.7, 3.0, 3.8, 0.7, 4.7, 0.1)
    g.rod("steel_light", (2.0, 0, 4.1), (2.4, 0, 4.1), 0.1, 0.25, sides=8)
    g.box("iron", 0.0, -1.1, 3.0, 1.0, 1.0, 3.7)
    g.rod("steel_light", (0.5, -1.4, 3.3), (0.5, -1.1, 3.3), 0.4, sides=12)
    g.box("glow_red", -3.6, -1.15, 4.4, -3.4, -1.1, 4.6)
    g.box("glow_green", -3.2, -1.15, 4.4, -3.0, -1.1, 4.6)
    p.collide(-4, -1.2, 0, 4, 1.2, 4.6)

    p, g = new("SupplyRack")  # Crates, sacks and cans: 10 wide, 3.2 deep.
    for z in shelf(g, 10, 3, 10.4, 4, "steel_navy", "plywood")[:-1]:
        x = -4.7
        while x < 3.2:
            kind = rng.integers(5)
            w = 1.3 + rng.random() * 1.1
            if kind == 0:
                g.box("wood_light", x, -2.6, z, x + w, -0.4, z + 1.6, 0.04)
                for q in (z + 0.1, z + 1.2):
                    g.box("wood_old", x - 0.03, -2.66, q, x + w + 0.03, -2.6, q + 0.25)
            elif kind == 1:
                g.box("card", x, -2.5, z, x + w, -0.4, z + 1.0 + rng.random() * 0.9)
            elif kind == 2:
                for i in range(3):
                    g.rod("steel_light" if i % 2 else "steel_red", (x + 0.35 + i * 0.6, -1.8, z), (x + 0.35 + i * 0.6, -1.8, z + 0.95), 0.28, sides=10)
                w = 1.9
            elif kind == 3:
                g.box("steel_olive", x, -2.3, z, x + w, -0.5, z + 1.45, 0.1)
            else:
                for i in range(2):
                    g.box("sandbag", x, -2.4, z + i * 0.6, x + w + 0.2, -0.5, z + 0.62 + i * 0.6, 0.25)
                w += 0.2
            x += w + 0.2
    p.collide(-5, -3, 0, 5, 0, 10.4)

    p, g = new("CratePile")  # Boxes over a pallet.
    for y in (-1.9, 0, 1.9):
        g.box("wood_old", -2.4, y - 0.18, 0, 2.4, y + 0.18, 0.45)
    g.box("wood_light", -2.4, -2.1, 0.45, 2.4, 2.1, 0.62)
    for i, (x, y, z, w, d, h, m_) in enumerate(((-1.15, -1, 0.62, 2.2, 1.9, 1.7, "card"), (1.15, -1, 0.62, 2.2, 1.9, 1.7, "card"), (-1.15, 1, 0.62, 2.2, 1.9, 1.7, "card"), (1.15, 1, 0.62, 2.2, 1.9, 1.7, "wood_light"), (-1.05, -0.9, 2.32, 2.0, 1.9, 1.5, "wood_light"), (1.1, 0.8, 2.32, 2.0, 2.0, 1.6, "card"), (-1.1, 1.05, 2.32, 1.9, 1.7, 1.2, "steel_olive"))):
        g.box(m_, x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h, 0.04)
        if m_ == "card":
            g.box("ballistic_tan", x - 0.15, y - d / 2 - 0.02, z, x + 0.15, y + d / 2 + 0.02, z + h + 0.02)
    p.collide(-2.4, -2.1, 0, 2.4, 2.1, 3.9)

    p, g = new("EngineStand")  # An engine of a vehicle on its stand.
    for y in (-1.4, 1.4):
        g.beam("steel_red", (-2, y, 0.3), (2, y, 0.3), 0.3)
        for x in (-1.9, 1.9):
            g.ball("rubber", x, y, 0.2, 0.2, 8, 5)
    g.box("steel_red", -2, -1.4, 0.2, -1.7, 1.4, 0.5)
    g.box("steel_red", -2, -0.2, 0.4, -1.7, 0.2, 3.4)
    g.box("steel_grey", -1.5, -1.0, 1.7, 1.7, 1.0, 3.6, 0.15)
    g.box("iron", -1.3, -0.7, 1.1, 1.5, 0.7, 1.7)
    for x in (-1.0, 1.2):
        g.box("steel_red", x - 0.15, -1.4, 0.2, x + 0.15, 1.4, 0.5)
        g.box("steel_red", x - 0.15, -0.3, 0.5, x + 0.15, 0.3, 1.1)
    for s in (-1, 1):
        g.hexa("steel_light", [(-1.4, s * 0.5 - 0.4, 3.6), (1.6, s * 0.5 - 0.4, 3.6), (1.6, s * 0.5 + 0.4, 3.6), (-1.4, s * 0.5 + 0.4, 3.6)], [(-1.4, s * 0.9 - 0.35, 4.3), (1.6, s * 0.9 - 0.35, 4.3), (1.6, s * 0.9 + 0.35, 4.3), (-1.4, s * 0.9 + 0.35, 4.3)])
        for i in range(4):
            g.pipe("copper", [(-1.1 + i * 0.75, s * 1.0, 3.3), (-1.1 + i * 0.75, s * 1.4, 3.0), (-1.1 + i * 0.75, s * 1.4, 2.0)], 0.12, 6)
        g.rod("iron", (-1.3, s * 1.4, 2.0), (1.5, s * 1.4, 2.0), 0.2, sides=8)
    g.rod("steel_dark", (1.7, 0, 2.6), (1.95, 0, 2.6), 0.75, sides=16)
    g.rod("steel_dark", (1.7, 0.6, 3.4), (1.9, 0.6, 3.4), 0.35, sides=12)
    p.collide(-2, -1.5, 0, 2, 1.5, 4.2)

    p, g = new("TrackRoll")  # Links of a track on a pallet.
    for y in (-1.9, 0, 1.9):
        g.box("wood_old", -2.4, y - 0.18, 0, 2.4, y + 0.18, 0.45)
    g.box("wood_light", -2.4, -2.1, 0.45, 2.4, 2.1, 0.62)
    for r, n in ((1.9, 16), (1.25, 10)):
        for i in range(n):
            a = 2 * math.pi * i / n
            k = g.to(math.cos(a) * r, math.sin(a) * r, 0.62, math.degrees(a))
            k.box("iron", -0.14, -0.34, 0, 0.14, 0.34, 2.0)
            k.box("rubber", 0.14, -0.26, 0.25, 0.26, 0.26, 1.75)
    p.collide(-2.1, -2.1, 0, 2.1, 2.1, 2.6)


def show(k):
    """All of it, in rows, to look at it."""
    before = set(k.store.props)
    build(k.store)
    names = [n for n in k.store.props if n not in before]
    x, y = 0, 0
    for name in names:
        p = np.vstack([s[1] for group in k.store.props[name]["solids"].values() for s in group])
        low, high = p.min(0), p.max(0)
        w = high[0] - low[0]
        if x + w > 120:
            x, y = 0, y - 20
        lift = -low[2] if name == "SurgeryLamp" else 0
        k.put(name, x - low[0], y, lift)
        k.text("paint_yellow", name, x + w / 2, y - 10, 0, 1.2, flat=True)
        x += w + 3
