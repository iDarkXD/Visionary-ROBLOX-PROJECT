"""The equipment of a radio station that was left in a hurry: desks of the operators, mixing desk, racks, tape machines, old computers, telephones and papers.
Everything is a prop with its origin on what holds it. What is on a wall has it at +y."""

import math

import numpy as np

import antenna
import base  # noqa: F401
import kit

DARK = ("steel_dark", "faceplate_dark", "rack_blue", "faceplate")


def knobs(g, x0, x1, y, z, n, r=0.09, mat="steel_dark"):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        g.rod(mat, (x, y, z), (x, y - 0.12, z), r, r * 0.8, 8)


def face(g, rng, x0, x1, z, h, y, kind):
    """The front of a set in a rack, at y, that looks to -y."""
    m = DARK[rng.integers(4)]
    g.box(m, x0, y - 0.08, z + 0.03, x1, y + 0.1, z + h - 0.03)
    ink = "steel_dark" if m == "faceplate" else "steel_light"
    w = x1 - x0
    if kind == 0:  # Radio: a dial with its big knob
        g.box("crt", x0 + w * 0.08, y - 0.11, z + h * 0.45, x0 + w * 0.5, y - 0.07, z + h * 0.82)
        g.box("glow_meter" if rng.random() < 0.2 else "beige", x0 + w * 0.1, y - 0.12, z + h * 0.56, x0 + w * 0.48, y - 0.1, z + h * 0.66)
        g.rod(ink, (x0 + w * 0.68, y - 0.08, z + h * 0.5), (x0 + w * 0.68, y - 0.26, z + h * 0.5), min(0.3, h * 0.28), sides=14)
        knobs(g, x0 + w * 0.08, x0 + w * 0.5, y - 0.08, z + h * 0.22, 4, 0.07, ink)
    elif kind == 1:  # Switches in a row
        for i in range(8):
            x = x0 + w * (0.1 + 0.1 * i)
            g.box(ink, x, y - 0.16, z + h * 0.4, x + 0.07, y - 0.08, z + h * 0.65)
            g.box(("glow_red", "glow_green", "enamel_off", "enamel_off", "enamel_off")[rng.integers(5)], x, y - 0.1, z + h * 0.74, x + 0.07, y - 0.07, z + h * 0.8)
    elif kind == 2:  # Needles
        for i in range(3):
            x = x0 + w * (0.1 + 0.29 * i)
            g.box("paper", x, y - 0.11, z + h * 0.3, x + w * 0.22, y - 0.07, z + h * 0.78)
            g.beam("paint_black", (x + w * 0.11, y - 0.12, z + h * 0.34), (x + w * (0.11 + rng.uniform(-0.07, 0.07)), y - 0.12, z + h * 0.7), 0.025)
    elif kind == 3:  # Vents
        g.box("vent", x0 + w * 0.08, y - 0.11, z + h * 0.15, x1 - w * 0.08, y - 0.07, z + h * 0.85)
    else:  # Plugs
        for j in range(2):
            for i in range(12):
                g.rod("brass", (x0 + w * (0.07 + 0.078 * i), y - 0.08, z + h * (0.32 + 0.36 * j)), (x0 + w * (0.07 + 0.078 * i), y - 0.13, z + h * (0.32 + 0.36 * j)), 0.045, sides=6)


def racks(store):
    for v in range(4):
        p = kit.prop(store, f"RadioRack{v}")  # 3 x 2.6 x 8.6, its back at y = 0.
        g = p.ghost()
        rng = np.random.default_rng(20 + v)
        body = ("rack_grey", "rack_blue", "rack_grey", "steel_dark")[v]
        for s in (-1, 1):
            g.box(body, s * 1.5, -2.6, 0, s * 1.36, 0, 8.6)
        g.box(body, -1.5, -2.6, 8.35, 1.5, 0, 8.6)
        g.box(body, -1.5, -2.6, 0, 1.5, 0, 0.4)
        g.box("steel_dark", -1.36, -0.2, 0.4, 1.36, -0.1, 8.35)
        z = 0.5
        while z < 7.7:
            h = (0.62, 0.95, 1.3)[rng.integers(3)]
            h = min(h, 8.3 - z)
            if v == 3 and rng.random() < 0.45:  # This set was taken: cables hang from the back.
                for i in range(3):
                    x = rng.uniform(-1.1, 1.1)
                    g.rod("cable", (x, -0.25, z + h), (x + rng.uniform(-0.3, 0.3), -1.0, z + 0.1), 0.05, sides=5)
            else:
                g.box("steel_dark", -1.3, -2.3, z + 0.05, 1.3, -0.4, z + h - 0.05)
                face(g, rng, -1.34, 1.34, z, h, -2.42, int(rng.integers(5)))
            z += h
        p.collide(-1.5, -2.6, 0, 1.5, 0, 8.6)
    p = kit.prop(store, "TapeRack")  # Two machines of reels, one over the other: 3.4 x 2.6 x 7.6.
    g = p.ghost()
    g.box("rack_grey", -1.7, -2.5, 0, 1.7, 0, 7.6, 0.06)
    for z in (0.7, 4.1):
        g.box("faceplate", -1.55, -2.6, z, 1.55, -2.48, z + 3.2)
        for s in (-1, 1):
            g.rod("steel_dark", (s * 0.76, -2.6, z + 2.1), (s * 0.76, -2.66, z + 2.1), 0.7, sides=20)
            g.rod("steel_light", (s * 0.76, -2.66, z + 2.1), (s * 0.76, -2.7, z + 2.1), 0.68, sides=20)
            g.rod("leather_brown", (s * 0.76, -2.67, z + 2.1), (s * 0.76, -2.72, z + 2.1), 0.5 if s < 0 else 0.34, sides=20)
            g.rod("faceplate", (s * 0.76, -2.7, z + 2.1), (s * 0.76, -2.78, z + 2.1), 0.2, sides=12)
        g.box("faceplate_dark", -0.5, -2.75, z + 0.7, 0.5, -2.6, z + 1.15)
        for i in range(5):
            g.box(("steel_red", "steel_light")[i > 0], -1.3 + i * 0.32, -2.7, z + 0.2, -1.08 + i * 0.32, -2.6, z + 0.42)
        for x in (0.6, 1.1):
            g.box("paper", x - 0.2, -2.63, z + 0.18, x + 0.2, -2.6, z + 0.5)
    p.collide(-1.7, -2.6, 0, 1.7, 0, 7.6)
    p = kit.prop(store, "PatchBay").ghost()  # On a wall: 6 x 4.4, with cords plugged in it.
    p.box("rack_grey", -3, -0.5, 0, 3, 0, 4.4, 0.06)
    p.box("faceplate_dark", -2.8, -0.56, 0.2, 2.8, -0.5, 4.2)
    rng = np.random.default_rng(3)
    for j in range(8):
        for i in range(20):
            x, z = -2.6 + i * 0.273, 0.5 + j * 0.48
            p.rod("brass", (x, -0.56, z), (x, -0.62, z), 0.06, sides=6)
    for i in range(9):
        a, b = rng.integers(0, 20, 2)
        j, q = rng.integers(2, 8), rng.integers(0, 6)
        x0, z0, x1, z1 = -2.6 + a * 0.273, 0.5 + j * 0.48, -2.6 + b * 0.273, 0.5 + q * 0.48
        m = ("plastic_red", "plastic_blue", "steel_yellow", "cable")[i % 4]
        n = (x0 + x1) / 2, min(z0, z1) - 0.35
        p.pipe(m, [(x0, -0.58, z0), (x0, -0.85, z0 - 0.1), (n[0], -0.95, n[1]), (x1, -0.85, z1 - 0.1), (x1, -0.58, z1)], 0.05, 5)


def small(store):
    """What is on the desks."""
    for name, picture, body in (("Computer0", None, "beige"), ("Computer1", None, "beige_dark"), ("ComputerLog", "pic_screen_log", "beige"), ("ComputerBand", "pic_screen_spectrum", "rack_grey")):
        p = kit.prop(store, name).ghost()  # A monitor over its box, and a keyboard. Who works is at -y.
        p.box(body, -1.25, -0.5, 0, 1.25, 1.35, 0.6, 0.05)
        p.box("steel_dark", 0.2, -0.54, 0.32, 1.05, -0.49, 0.42)
        p.box("steel_dark", 0.2, -0.54, 0.16, 1.05, -0.49, 0.26)
        s = p.to(0, -0.1, 0.62)
        antenna.screen(s, picture, 1.75, 1.32, 1.3, body)
        q = p.to(0, -1.35, 0, 0 if picture else 7)
        q.box(body, -1.1, -0.4, 0, 1.1, 0.35, 0.12)
        for r in range(4):
            q.box("beige", -1.02, -0.33 + r * 0.16, 0.12, 1.02 if r % 2 else 0.98, -0.2 + r * 0.16, 0.18)
        if picture:
            p.light(0, -1.4, 1.5, (0.5, 1, 0.68), 0.28, 9)
    p = kit.prop(store, "Phone").ghost()
    p.box("plastic_dark", -0.4, -0.45, 0, 0.4, 0.4, 0.16)
    p.hexa("plastic_dark", [(-0.4, -0.45, 0.16), (0.4, -0.45, 0.16), (0.4, 0.4, 0.16), (-0.4, 0.4, 0.16)], [(-0.36, -0.42, 0.18), (0.36, -0.42, 0.18), (0.36, 0.3, 0.42), (-0.36, 0.3, 0.42)])
    for i in range(12):
        p.box("beige", -0.04 + i % 3 * 0.12, -0.3 + i // 3 * 0.12, 0.2 + i // 3 * 0.04, 0.05 + i % 3 * 0.12, -0.22 + i // 3 * 0.12, 0.3 + i // 3 * 0.04)
    p.box("plastic_dark", -0.34, -0.5, 0.42, -0.12, 0.42, 0.54, 0.04)
    for y in (-0.42, 0.28):
        p.box("plastic_dark", -0.36, y - 0.08, 0.3, -0.1, y + 0.16, 0.46)
    p = kit.prop(store, "PhoneOff").ghost()  # Its handset lies beside it.
    p.box("plastic_dark", -0.4, -0.45, 0, 0.4, 0.4, 0.3, 0.05)
    for i in range(12):
        p.box("beige", -0.04 + i % 3 * 0.12, -0.3 + i // 3 * 0.12, 0.3, 0.05 + i % 3 * 0.12, -0.22 + i // 3 * 0.12, 0.35)
    h = p.to(-0.95, -0.3, 0, 35)
    h.box("plastic_dark", -0.11, -0.45, 0.06, 0.11, 0.45, 0.18, 0.04)
    for y in (-0.4, 0.4):
        h.box("plastic_dark", -0.13, y - 0.13, 0, 0.13, y + 0.13, 0.2, 0.04)
    p.rod("cable", (-0.7, -0.15, 0.04), (-0.4, 0, 0.1), 0.03, sides=5)
    p = kit.prop(store, "Notebook").ghost()  # Open, with writing on it.
    for s in (-1, 1):
        p.hexa("paper", [(min(0, s * 0.62), -0.45, 0), (max(0, s * 0.62), -0.45, 0), (max(0, s * 0.62), 0.45, 0), (min(0, s * 0.62), 0.45, 0)],
            [(min(0, s * 0.62), -0.45, 0.1 if s > 0 else 0.05), (max(0, s * 0.62), -0.45, 0.05 if s > 0 else 0.1), (max(0, s * 0.62), 0.45, 0.05 if s > 0 else 0.1), (min(0, s * 0.62), 0.45, 0.1 if s > 0 else 0.05)])
        for i in range(6):
            p.box("faceplate_dark", s * 0.31 - 0.24, 0.3 - i * 0.12, 0.09, s * 0.31 + (0.24 if i % 3 else 0.1), 0.315 - i * 0.12, 0.102)
    p.to(0.2, -0.6, 0, 20).rod("steel_yellow", (-0.35, 0, 0.04), (0.35, 0, 0.04), 0.035, sides=6)
    for v in range(2):
        p = kit.prop(store, f"Papers{v}").ghost()
        for i in range(5):
            p.to(0.03 * i * (-1) ** i, 0.02 * i, i * 0.035, (v * 17 + i * (9 if v else 2)) % 40 - 12).box("paper" if i % 2 else "paper_old", -0.33, -0.45, 0, 0.33, 0.45, 0.03)
        for i in range(5):
            p.to(0, 0, 0.176, (v * 17 + 4 * (9 if v else 2)) % 40 - 12).box("faceplate_dark", -0.24, 0.3 - i * 0.13, 0, 0.22 - 0.1 * (i % 3), 0.32 - i * 0.13, 0.004)
        p = kit.prop(store, f"PaperSpill{v}").ghost()  # On the floor
        rng = np.random.default_rng(v + 5)
        for i in range(11):
            x, y = rng.normal(0, 1.3, 2)
            p.to(x, y, 0.012 + i * 0.004, rng.uniform(0, 360)).box("paper" if i % 3 else "paper_old", -0.33, -0.45, 0, 0.33, 0.45, 0.01)
    p = kit.prop(store, "Mug").ghost()
    p.rod("ceramic", (0, 0, 0), (0, 0, 0.4), 0.16, sides=12)
    p.rod("leather_brown", (0, 0, 0.4), (0, 0, 0.402), 0.13, sides=12)
    p.box("ceramic", 0.14, -0.03, 0.08, 0.28, 0.03, 0.32, 0.03)
    p = kit.prop(store, "Headset").ghost()
    for s in (-1, 1):
        p.rod("plastic_dark", (s * 0.34, 0, 0.18), (s * 0.24, 0, 0.18), 0.2, sides=12)
    pts = [(math.cos(a) * 0.36, 0.1 + math.sin(a) * 0.42, 0.2) for a in np.linspace(0, math.pi, 8)]
    p.pipe("steel_dark", pts, 0.04, 5)
    p.rod("steel_dark", (-0.34, -0.05, 0.16), (-0.05, -0.42, 0.08), 0.025, sides=5)
    p = kit.prop(store, "Lamp").ghost()  # Bent over a desk; off.
    p.rod("steel_green", (0, 0, 0), (0, 0, 0.12), 0.4, sides=14)
    p.rod("steel_light", (0, 0, 0.1), (0.25, 0.3, 1.3), 0.05, sides=6)
    p.rod("steel_light", (0.25, 0.3, 1.3), (0, -0.5, 1.9), 0.05, sides=6)
    p.rod("steel_green", (0, -0.45, 2.0), (0, -0.8, 1.6), 0.12, 0.4, 14)
    p = kit.prop(store, "Speaker").ghost()  # Its back at y = 0.
    p.box("wood_studio", -0.75, -1.3, 0, 0.75, 0, 2.2, 0.05)
    p.box("faceplate_dark", -0.65, -1.34, 0.1, 0.65, -1.29, 2.1)
    p.rod("steel_dark", (0, -1.4, 0.75), (0, -1.33, 0.75), 0.5, sides=18)
    p.rod("rack_grey", (0, -1.42, 0.75), (0, -1.36, 0.75), 0.2, 0.34, 14)
    p.rod("steel_dark", (0, -1.4, 1.65), (0, -1.33, 1.65), 0.25, sides=14)
    p = kit.prop(store, "Microphone").ghost()  # On an arm that is held at the edge of a table: it goes to -y... and hangs there.
    p.rod("steel_dark", (0, 0, 0), (0, 0, 0.4), 0.14, sides=8)
    p.rod("steel_light", (0, 0, 0.3), (0.2, 0.3, 2.0), 0.05, sides=6)
    p.rod("steel_light", (0.2, 0.3, 2.0), (0, -1.5, 1.8), 0.05, sides=6)
    p.rod("steel_dark", (0, -1.5, 1.85), (0, -1.5, 1.55), 0.07, sides=8)
    p.rod("faceplate", (0, -1.5, 1.55), (0, -1.5, 0.95), 0.16, sides=12)
    p.ball("mesh", 0, -1.5, 0.92, 0.18, 10, 5)
    p = kit.prop(store, "OnAir").ghost()  # A box of light on a wall: 4 x 1.5, its middle at z = 0.
    p.box("steel_dark", -2.05, -0.7, -0.8, 2.05, 0, 0.8, 0.05)
    p.box("glow_onair", -1.9, -0.74, -0.65, 1.9, -0.68, 0.65)
    p.text("paint_black", "ON AIR", 0, -0.76, -0.34, 0.98)
    p.light(0, -2, 0, (1, 0.25, 0.15), 0.9, 20)
    p = kit.prop(store, "Clock").ghost()  # Stopped when the plant went off: 4:15.
    p.rod("steel_dark", (0, 0, 0), (0, -0.2, 0), 0.95, sides=24)
    p.rod("paper", (0, -0.2, 0), (0, -0.24, 0), 0.85, sides=24)
    for i in range(12):
        a = math.pi * i / 6
        p.beam("paint_black", (math.sin(a) * 0.66, -0.25, math.cos(a) * 0.66), (math.sin(a) * 0.78, -0.25, math.cos(a) * 0.78), 0.05)
    for a, l in ((127.5, 0.42), (90, 0.64)):
        p.beam("paint_black", (0, -0.27, 0), (math.sin(math.radians(a)) * l, -0.27, math.cos(math.radians(a)) * l), 0.06)


def desks(store):
    for v in range(3):  # 7 wide, 3.4 deep, 4.6 high; who works is at -y. For the curved line of the hall.
        p = kit.prop(store, f"CommDesk{v}")
        g = p.ghost()
        rng = np.random.default_rng(40 + v)
        g.box("desk_white", -3.5, -1.8, 2.7, 3.5, 1.6, 2.95, 0.05)
        for x in (-3.4, 3.15):
            g.box("rack_grey", x, -1.6, 0, x + 0.25, 1.55, 2.7)
        g.box("rack_blue", -3.2, 1.2, 0.2, 3.2, 1.35, 2.7)
        # What rises behind the desk: a slanted box with sets
        g.prism("rack_grey", [(0.2, 2.95), (1.6, 2.95), (1.6, 5.0), (0.95, 5.0)], "x", -3.5, 3.5)
        m = np.eye(4)
        t = math.atan2(0.75, 2.05)
        c, s = math.cos(t), math.sin(t)
        m[1:3, 1:3] = [[c, s], [-s, c]]
        m[:3, 3] = (0, 0.2, 2.97)
        f = g.tilt(m)
        for i in range(3):
            x = -3.35 + i * 2.25
            if (i + v) % 3 == 0:
                f.box("crt", x + 0.1, -0.06, 0.25, x + 2.1, 0.05, 1.85)
                f.box("steel_dark", x, -0.09, 0.1, x + 2.2, -0.0, 0.25)
                f.box("steel_dark", x, -0.09, 1.85, x + 2.2, -0.0, 2.0)
                if v == 1:
                    f.picture("pic_screen_spectrum", 1.95, 1.5, (x + 1.1, 0.02, 0.3))
            else:
                for q in range(2):
                    face(f, rng, x, x + 2.2, 0.1 + q * 1.0, 0.98, 0.0, int(rng.integers(5)))
        if v == 1:
            p.light(-1, -1.8, 4.4, (0.5, 1, 0.68), 0.3, 10)
        g.box("faceplate_dark", 0.6, -1.5, 2.95, 3.2, -0.4, 3.02)
        for i in range(18):
            g.box("beige" if i % 5 else "steel_red", 0.75 + i % 6 * 0.4, -1.35 + i // 6 * 0.32, 3.02, 1.0 + i % 6 * 0.4, -1.15 + i // 6 * 0.32, 3.08)
        p.collide(-3.5, -1.8, 0, 3.5, 1.6, 5)
    p = kit.prop(store, "MixDesk")  # 9 x 3.8, on its own legs, with twenty four channels. Who works is at -y.
    g = p.ghost()
    for s in (-1, 1):
        g.prism("wood_studio", [(-1.9, 2.4), (1.9, 2.4), (1.9, 4.2), (1.2, 4.2), (-1.9, 3.1)], "x", s * 4.5, s * 4.2)
        g.box("steel_dark", s * 3.9, -1.2, 0, s * 3.5, 1.2, 2.4)
    g.box("steel_dark", -3.7, -0.2, 0.6, 3.7, 0.2, 1.1)
    g.prism("faceplate_dark", [(-1.85, 2.5), (1.85, 2.5), (1.85, 3.9), (1.1, 3.9), (-1.85, 2.95)], "x", -4.2, 4.2)
    m = np.eye(4)
    t = math.atan2(0.95, 2.95)
    m[1:3, 1:3] = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]
    m[:3, 3] = (0, -1.85, 2.95)
    f = g.tilt(m)
    rng = np.random.default_rng(9)
    for i in range(24):
        x = -4.05 + i * 0.34
        if i % 4 == 0:
            f.box("rack_grey", x - 0.03, 0, 0, x, 3.05, 0.03)
        f.box("steel_dark", x + 0.13, 0.15, 0, x + 0.17, 1.05, 0.02)
        y = rng.uniform(0.2, 0.9)
        f.box(("beige", "steel_red", "beige", "plastic_blue")[i % 4], x + 0.06, y, 0.02, x + 0.24, y + 0.17, 0.14)
        for j in range(4):
            f.rod(("rack_grey", "plastic_blue", "steel_yellow", "rack_grey")[j], (x + 0.15, 1.35 + j * 0.36, 0), (x + 0.15, 1.35 + j * 0.36, 0.13), 0.09, 0.07, 6)
        f.box("enamel_off" if rng.random() < 0.85 else "glow_red", x + 0.08, 2.78, 0, x + 0.22, 2.9, 0.05)
    g.box("steel_dark", -4.2, 1.1, 3.9, 4.2, 1.85, 4.7)
    for i in range(6):
        x = -3.9 + i * 1.32
        g.box("paper", x, 1.05, 4.05, x + 1.1, 1.1, 4.6)
        g.beam("paint_black", (x + 0.55, 1.03, 4.08), (x + 0.2 + 0.12 * (i % 3), 1.03, 4.5), 0.03)
    p.collide(-4.5, -1.9, 0, 4.5, 1.9, 4.2)
    p = kit.prop(store, "Teletype")  # 3.4 x 2.8 x 4.6, with the paper that came out of it.
    g = p.ghost()
    g.box("rack_grey", -1.5, -0.9, 0, 1.5, 1.1, 2.7, 0.05)
    g.hexa("beige", [(-1.7, -1.4, 2.7), (1.7, -1.4, 2.7), (1.7, 1.3, 2.7), (-1.7, 1.3, 2.7)], [(-1.6, -0.5, 4.0), (1.6, -0.5, 4.0), (1.6, 1.2, 4.0), (-1.6, 1.2, 4.0)])
    g.box("beige_dark", -1.4, -1.9, 2.6, 1.4, -1.2, 2.9)
    for r in range(3):
        for i in range(9):
            g.box("faceplate_dark", -1.2 + i * 0.27, -1.82 + r * 0.2, 2.9, -1.02 + i * 0.27, -1.67 + r * 0.2, 2.98)
    g.rod("paper", (-1.1, 0.5, 4.3), (1.1, 0.5, 4.3), 0.4, sides=14)
    g.mesh("paper", [(-1.05, 0.1, 4.35), (1.05, 0.1, 4.35), (1.05, 1.35, 4.7), (-1.05, 1.35, 4.7), (-1.05, 1.6, 0.6), (1.05, 1.6, 0.6), (-1.05, 2.5, 0.03), (1.05, 2.5, 0.03)], [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 7, 6), (3, 2, 1, 0), (4, 5, 2, 3), (6, 7, 5, 4)])
    p.collide(-1.7, -1.6, 0, 1.7, 1.3, 4.2)
    for v in range(2):  # Of steel, with its stools joined to it: 9 x 6.4.
        p = kit.prop(store, f"CanteenTable{v}")
        g = p.ghost()
        g.box("desk_white", -4.5, -1.5, 2.85, 4.5, 1.5, 3.05, 0.04)
        g.box("alloy", -4.55, -1.55, 2.86, 4.55, 1.55, 2.98)
        for x in (-2.8, 2.8):
            g.box("steel_dark", x - 0.2, -0.4, 0, x + 0.2, 0.4, 2.85)
            g.box("steel_dark", x - 0.3, -1.4, 0, x + 0.3, 1.4, 0.2)
        g.box("steel_dark", -2.8, -0.15, 1.1, 2.8, 0.15, 1.4)
        for i in range(4):
            x = -3.4 + i * 2.27
            for s in (-1, 1):
                if v and (i, s) == (2, 1):
                    continue
                g.beam("steel_dark", (x * 0.8, s * 0.1, 1.2), (x, s * 2.6, 1.2), 0.2)
                g.rod("steel_dark", (x, s * 2.6, 1.1), (x, s * 2.6, 1.7), 0.14, sides=8)
                g.rod(("plastic_blue", "plastic_orange")[v], (x, s * 2.6, 1.7), (x, s * 2.6, 1.88), 0.72, sides=14)
        rng = np.random.default_rng(60 + v)
        for i in range(3):
            q = g.to(rng.uniform(-3.6, 3.6), rng.choice((-0.8, 0.8)), 3.05, rng.uniform(-20, 20))
            q.box("plastic_dark", -0.7, -0.5, 0, 0.7, 0.5, 0.07)
            q.rod("ceramic", (-0.15, 0, 0.07), (-0.15, 0, 0.14), 0.3, 0.38, 12)
            q.rod("steel_light", (0.48, 0.2, 0.07), (0.48, 0.2, 0.5), 0.13, sides=10)
        p.collide(-4.5, -1.5, 0, 4.5, 1.5, 3.05)
        for s in (-1, 1):
            p.collide(-4, s * 2.6 - 0.6, 0, 4.1, s * 2.6 + 0.6, 1.88)


def build_props(store):
    if "MixDesk" not in store.props:
        racks(store)
        small(store)
        desks(store)


def build(k):
    """A shelf with all of them, to look at."""
    build_props(k.store)
    names = [n for n in k.store.props if n.startswith(("RadioRack", "TapeRack", "PatchBay", "CommDesk", "MixDesk", "Teletype", "CanteenTable"))]
    x = 0
    for n in names:
        k.put(n, x, 0, 0.0, 0)
        x += 9
    for i, n in enumerate(("Computer0", "Computer1", "ComputerLog", "ComputerBand", "Phone", "PhoneOff", "Notebook", "Papers0", "Papers1", "Mug", "Headset", "Lamp", "Speaker", "Microphone", "PaperSpill0")):
        k.put(n, i * 3.4, -14, 0, 0)
    k.put("OnAir", 60, -14, 1, 0)
    k.put("Clock", 66, -14, 1.2, 0)
