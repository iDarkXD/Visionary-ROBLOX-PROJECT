"""The furniture of Lost Vegas: machines of the arcades, hotels, theatre, bowling, diner, shops, streets and metro.

What goes against a wall has its back at y = 0 and looks to -y. Names that end in On have light. No machine is of bets nor gives money: they are
games of skill. The names and drawings of the games are invented.
"""

import math

import numpy as np

import base  # noqa: F401
import kit
import neon as N
from shell import both

GAMES = (  # Name, colour of the box, of its lights, drawing.
    ("STAR HAULER", "p_blue", "cyan", "rocket"), ("REEF RUN", "p_teal", "lime", "fish"), ("PINE PATROL", "p_green", "amber", "tree"),
    ("SUN CHASER", "p_yellow", "red", "sun"), ("TURBO DUNE", "p_red", "amber", "car"), ("CACTUS KID", "p_violet", "pink", "cactus"),
)


def new(store, name):
    return kit.prop(store, name).ghost()


def solid(p, x0, y0, z0, x1, y1, z1):
    p.collide(x0, y0, z0, x1, y1, z1)


# ------------------------------------------------------------------------------- Lamps


def lamps(store):
    for off in ("", "Off"):
        lit = not off
        p = new(store, "Downlight" + off)
        p.rod("chrome_old", (0, 0, -0.16), (0, 0, 0), 0.75, 0.8, 12)
        p.rod("bulb" if lit else "bulb_off", (0, 0, -0.2), (0, 0, -0.14), 0.52, sides=12)
        if lit:
            p.light(0, 0, -0.8, (1, 0.82, 0.58), 0.9, 26)
        p = new(store, "WallLamp" + off)
        p.box("steel_dark", -0.7, -0.35, -0.25, 0.7, 0, 0.25)
        p.box("bulb" if lit else "bulb_off", -0.6, -0.55, -0.18, 0.6, -0.35, 0.18)
        if lit:
            p.light(0, -1.2, 0, (1, 0.85, 0.62), 0.9, 24)
        p = new(store, "Sconce" + off)  # Of the corridors of the hotels.
        p.box("gold_old", -0.25, -0.25, -0.5, 0.25, 0, 0.5)
        p.lathe("bulb" if lit else "cloth_sand", 0, -0.62, [(0.32, 0.9), (0.5, -0.2), (0.45, -0.2), (0.28, 0.9)], 10)
        p.rod("gold_old", (0, -0.2, -0.3), (0, -0.62, -0.25), 0.07, sides=5)
        if lit:
            p.light(0, -1, 0.6, (1, 0.76, 0.5), 0.6, 18)
        p = new(store, "Globe" + off)  # Hangs from the ceiling.
        p.rod("steel_dark", (0, 0, -3), (0, 0, 0), 0.06, sides=5)
        p.ball("bulb" if lit else "bulb_off", 0, 0, -3.8, 0.9, 12, 6)
        p.rod("gold_old", (0, 0, -3.1), (0, 0, -2.8), 0.5, 0.2, 10)
        if lit:
            p.light(0, 0, -4.9, (1, 0.82, 0.6), 1.0, 28)
        p = new(store, "Chandelier" + off)
        p.rod("gold", (0, 0, -7), (0, 0, 0), 0.12, sides=6)
        for r, z, n in ((5, -7, 14), (3.4, -5.6, 10), (1.8, -4.4, 6)):
            p.lathe("gold", 0, 0, [(r - 0.18, z - 0.2), (r + 0.18, z - 0.2), (r + 0.18, z + 0.2), (r - 0.18, z + 0.2), (r - 0.18, z - 0.2)], 24)
            for i in range(n):
                a = 2 * math.pi * i / n
                x, y = r * math.cos(a), r * math.sin(a)
                p.rod("bulb" if lit and i % 3 else "bulb_off", (x, y, z + 0.2), (x, y, z + 1.1), 0.16, 0.06, 5)
                p.rod("glass", (x, y, z - 1.1), (x, y, z - 0.2), 0.02, 0.2, 5)
            for i in range(4):
                a = math.pi / 2 * i
                p.rod("gold", (0, 0, z + 1.6), (r * math.cos(a), r * math.sin(a), z), 0.07, sides=5)
        if lit:
            p.light(0, 0, -8.5, (1, 0.8, 0.55), 2.2, 52)
        p = new(store, "TableLamp" + off)
        p.lathe("tile_teal", 0, 0, [(0, 0), (0.42, 0), (0.5, 0.5), (0.2, 1.1), (0, 1.1)], 10)
        p.rod("gold_old", (0, 0, 1.0), (0, 0, 2.05), 0.06, sides=5)
        p.rod("gold_old", (0, 0, 2.03), (0, 0, 2.08), 0.47, sides=8)
        p.lathe("bulb" if lit else "cloth_sand", 0, 0, [(0.85, 1.05), (0.5, 2.1), (0.45, 2.1), (0.8, 1.05)], 12)
        if lit:
            p.light(0, 0, 2.6, (1, 0.76, 0.5), 0.6, 16)
        p = new(store, "FloorLamp" + off)
        p.rod("steel_dark", (0, 0, 0), (0, 0, 0.2), 0.9, sides=12)
        p.rod("gold_old", (0, 0, 0.2), (0, 0, 5.4), 0.09, sides=6)
        p.rod("gold_old", (0, 0, 5.3), (0, 0, 6.35), 0.09, sides=6)
        p.rod("gold_old", (0, 0, 6.3), (0, 0, 6.36), 0.67, sides=8)
        p.lathe("bulb" if lit else "cloth_sand", 0, 0, [(1.1, 5), (0.7, 6.4), (0.64, 6.4), (1.04, 5)], 12)
        solid(p, -0.4, -0.4, 0, 0.4, 0.4, 6)
        if lit:
            p.light(0, 0, 6.8, (1, 0.76, 0.5), 0.8, 22)
    for c in ("pink", "cyan", "amber", "violet"):  # Long tubes for the ceilings and the walls of the arcades.
        p = new(store, "Tube" + c.title())
        p.box("p_black", -4, -0.3, -0.15, 4, 0, 0.15)
        p.rod(N.NEON[c], (-3.8, -0.42, 0), (3.8, -0.42, 0), 0.14, sides=6)
        rgb = {"pink": (1, 0.3, 0.6), "cyan": (0.3, 0.9, 1), "amber": (1, 0.65, 0.2), "violet": (0.65, 0.4, 1)}[c]
        p.light(0, -1.5, 0, rgb, 0.9, 26)
    p = new(store, "TubeDead")
    p.box("p_black", -4, -0.3, -0.15, 4, 0, 0.15)
    p.rod("tube_off", (-3.8, -0.42, 0), (3.8, -0.42, 0), 0.14, sides=6)


# ------------------------------------------------------------------------------- Arcade


def cabinet(p, body, color, game, title, lit):
    side = [(0, 0), (-2.6, 0), (-2.6, 2.5), (-3.2, 3.1), (-3.1, 3.7), (-1.9, 4.2), (-1.35, 6.0), (-2.3, 6.4), (-2.1, 7.5), (0, 7.5)]
    for s in (-1, 1):
        p.prism(body, side, "x", s * 1.42, s * 1.56)
        p.prism(N.NEON[color] if lit else "p_white", [(-2.55, 0.5), (-2.42, 0.5), (-2.42, 2.5), (-2.55, 2.4)], "x", s * 1.56, s * 1.6)
    p.box(body, -1.42, -0.2, 0, 1.42, 0, 7.4)
    p.box("p_black", -1.42, -2.45, 0.35, 1.42, -2.3, 2.6)
    p.box("steel_dark", -0.9, -2.5, 0.7, 0.9, -2.44, 2.1)
    for x in (-0.4, 0.4):
        p.box("chrome", x - 0.18, -2.54, 1.5, x + 0.18, -2.5, 1.85)
    p.hexa("p_black", [(-1.42, -3.1, 2.95), (1.42, -3.1, 2.95), (1.42, -1.9, 3.3), (-1.42, -1.9, 3.3)], [(-1.42, -3.1, 3.55), (1.42, -3.1, 3.55), (1.42, -1.9, 4.05), (-1.42, -1.9, 4.05)])
    p.rod("chrome", (-0.75, -2.65, 3.7), (-0.75, -2.72, 4.25), 0.06, sides=5)
    p.ball("p_red", -0.75, -2.74, 4.35, 0.16, 8, 4)
    for i, c in enumerate(("p_yellow", "p_red", "p_blue", "p_white")):
        x, y = 0.15 + 0.32 * (i % 3) + 0.15 * (i // 3), -2.75 + 0.32 * (i // 3)
        p.rod(c, (x, y, 3.65), (x, y, 3.88 + 0.1 * (i // 3)), 0.12, sides=8)
    # The screen leans back.
    a = math.atan2(0.55, 1.8)
    m = np.eye(4)
    m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    m[2, 1], m[1, 2] = -math.sin(a), math.sin(a)
    m[1:3, 3] = (-1.8, 4.2)
    s = p.tilt(m)
    s.box("p_black", -1.42, 0, 0, 1.42, 0.12, 1.9)
    s.box("crt", -1.1, -0.04, 0.12, 1.1, 0, 1.78)
    if lit:
        N.sprite(s, game, 0, 0.32, 1.25, -0.07)
    p.box("p_black", -1.42, -2.2, 6.25, 1.42, 0, 7.4)
    p.box(N.NEON[color] if lit else "enamel_cream", -1.36, -2.3, 6.45, 1.36, -2.2, 7.3)
    p.text("p_black" if lit else body, title, 0, -2.3, 6.72, 0.5, font="IMPACT")
    solid(p, -1.56, -2.9, 0, 1.56, 0, 7.5)
    if lit:
        p.light(0, -3, 5, {"cyan": (0.4, 0.9, 1), "lime": (0.6, 1, 0.4), "amber": (1, 0.7, 0.3), "red": (1, 0.35, 0.25), "pink": (1, 0.4, 0.65)}[color], 0.5, 14)


def arcade(store):
    for i, (title, body, color, game) in enumerate(GAMES):
        cabinet(new(store, f"Arcade{i}"), body, color, game, title, False)
        cabinet(new(store, f"Arcade{i}On"), body, color, game, title, True)
    for on in ("", "On"):
        p = new(store, "Racer" + on)  # Of driving, with its seat: 8 deep.
        p.prism("p_red", [(0, 0), (-2.8, 0), (-3.1, 2.7), (-2.0, 3.4), (-1.6, 7), (0, 7)], "x", -1.9, 1.9)
        p.box("crt", -1.6, -1.95, 3.9, 1.6, -1.6, 6.3)
        p.box(N.NEON["amber"] if on else "enamel_cream", -1.9, -2.6, 7, 1.9, 0, 8.1)
        p.text("p_black", "TURBO DUNE", 0, -2.62, 7.35, 0.6, font="IMPACT")
        if on:
            N.sprite(p, "car", 0, 4.1, 2, -1.99)
            p.light(0, -4, 5.5, (1, 0.7, 0.3), 0.6, 16)
        wheel = [(math.cos(t) * 0.7, -3.35 + math.sin(t) * 0.25, 3.6 + math.sin(t) * 0.65) for t in np.linspace(0, 2 * math.pi, 11)]
        for a, b in zip(wheel, wheel[1:]):
            p.rod("p_black", a, b, 0.1, sides=5)
        p.rod("steel_dark", (0, -2.7, 3.3), (0, -3.35, 3.6), 0.14, sides=6)
        p.box("p_black", -0.7, -3.41, 3.52, 0.7, -3.29, 3.68)
        p.box("p_black", -1.7, -8, 0, 1.7, -2.8, 0.5)
        p.box("p_red", -1.4, -7.2, 0.5, 1.4, -4.7, 1.9, 0.2)
        p.hexa("p_red", [(-1.4, -7.6, 1.6), (1.4, -7.6, 1.6), (1.4, -6.7, 1.6), (-1.4, -6.7, 1.6)], [(-1.2, -8.1, 5.2), (1.2, -8.1, 5.2), (1.2, -7.5, 5.2), (-1.2, -7.5, 5.2)])
        solid(p, -1.9, -3, 0, 1.9, 0, 8)
        solid(p, -1.4, -8, 0, 1.4, -4.7, 1.9)
        p = new(store, "Pinball" + on)
        p.hexa("p_violet", [(-1.35, -5.4, 2.2), (1.35, -5.4, 2.2), (1.35, 0, 2.7), (-1.35, 0, 2.7)], [(-1.35, -5.4, 3.2), (1.35, -5.4, 3.2), (1.35, 0, 4.1), (-1.35, 0, 4.1)])
        p.hexa("chrome", [(-1.42, -5.46, 3.2), (1.42, -5.46, 3.2), (1.42, -5.0, 3.28), (-1.42, -5.0, 3.28)], [(-1.42, -5.46, 3.35), (1.42, -5.46, 3.35), (1.42, -5.0, 3.42), (-1.42, -5.0, 3.42)])
        p.mesh("p_teal", [(-1.2, -5, 3.29), (1.2, -5, 3.29), (1.2, -0.7, 4.0), (-1.2, -0.7, 4.0)], [(0, 1, 2, 3)])
        for x, y, c in ((-0.5, -2, "red"), (0.5, -1.7, "amber"), (0, -2.8, "cyan"), (-0.7, -3.4, "amber"), (0.7, -3.4, "pink")):
            z = 3.29 + (y + 5) * 0.165
            p.rod(N.NEON[c] if on else "p_white", (x, y, z), (x, y, z + 0.2), 0.24, sides=8)
        for x in (-1.2, 1.2):
            for y in (-5.1, -0.4):
                p.rod("chrome", (x, y, 0), (x, y, 2.6), 0.12, sides=6)
        p.box("p_violet", -1.6, -0.9, 4.1, 1.6, 0, 7.1)
        p.box(N.NEON["violet"] if on else "enamel_cream", -1.4, -0.98, 4.6, 1.4, -0.9, 6.9)
        p.text("p_black", "METEOR\nBELT".split("\n")[0], 0, -1.0, 5.9, 0.6, font="IMPACT")
        p.text("p_black", "BELT", 0, -1.0, 5.1, 0.6, font="IMPACT")
        if on:
            p.light(0, -2.5, 5.5, (0.65, 0.4, 1), 0.5, 13)
        solid(p, -1.4, -5.4, 0, 1.4, 0, 4)
        solid(p, -1.6, -0.9, 4, 1.6, 0, 7.1)
        p = new(store, "RollBall" + on)  # A lane where a ball is rolled up to the rings.
        p.prism("p_blue", [(0, 0), (-12, 0), (-12, 1.9), (-5.2, 2.4), (-4.4, 3.2), (-0.6, 5.2), (0, 5.2)], "x", -1.7, 1.7)
        p.mesh("floor_lane", [(-1.3, -11.9, 1.93), (1.3, -11.9, 1.93), (1.3, -5.25, 2.42), (-1.3, -5.25, 2.42)], [(0, 1, 2, 3)])
        for r, u in ((1.25, 1.7), (0.7, 2.2), (0.36, 2.9)):
            c = np.array([0, -4.4 + u, 3.24 + u * 0.526])
            ring = [c + (math.cos(t) * r, math.sin(t) * r * 0.885, math.sin(t) * r * 0.466) for t in np.linspace(0, 2 * math.pi, 13)]
            for a, b in zip(ring, ring[1:]):
                p.beam("p_white", a, b, 0.1, 0.35)
        for s in (-1, 1):
            p.prism("p_yellow", [(-12, 1.6), (-4.4, 2.8), (0, 5), (0, 8.6), (-1.4, 8.6), (-4.6, 3.8), (-12, 2.5)], "x", s * 1.5, s * 1.7)
        p.box(N.NEON["cyan"] if on else "enamel_cream", -1.7, -1.4, 7.4, 1.7, -0.2, 8.6)
        p.text("p_black", "ROLL-A-MOON", 0, -1.42, 7.75, 0.52, font="IMPACT")
        if on:
            p.light(0, -3, 6.8, (0.4, 0.9, 1), 0.6, 16)
        solid(p, -1.7, -12, 0, 1.7, 0, 3)
        solid(p, -1.7, -1.4, 3, 1.7, 0, 8.6)
        p = new(store, "Dance" + on)  # Two pads with arrows and a big screen.
        p.box("p_black", -3.4, -6.4, 0, 3.4, -2, 0.5)
        for cx in (-1.7, 1.7):
            for dx, dy, c, t in ((0, 1.1, "cyan", 0), (0, -1.1, "amber", 180), (1.1, 0, "pink", -90), (-1.1, 0, "lime", 90)):
                q = p.to(cx + dx, -4.2 + dy, 0.5, t)
                q.box("p_violet", -0.5, -0.5, 0, 0.5, 0.5, 0.06)
                q.prism(N.NEON[c] if on else "p_teal", [(-0.35, -0.1), (0.35, -0.1), (0, 0.4)], "z", 0.06, 0.1)
        for s in (-1, 1):
            p.box("p_pink", s * 3.4, -2, 0, s * 2.6, 0, 8.4)
            for z in (1.8, 4.6):
                p.rod("p_black", (s * 3.0, -2.06, z), (s * 3.0, -1.9, z), 0.36, sides=10)
        p.box("p_black", -2.6, -1.8, 0, 2.6, 0, 8.4)
        p.box("crt", -2.3, -1.88, 3.6, 2.3, -1.8, 7)
        p.box(N.NEON["pink"] if on else "enamel_cream", -2.5, -1.9, 7.2, 2.5, -1.8, 8.3)
        p.text("p_black", "NIGHT STEP", 0, -1.92, 7.5, 0.75, font="IMPACT")
        if on:
            N.sprite(p, "star", 0, 4, 2.6, -1.93)
            p.light(0, -4, 6, (1, 0.4, 0.7), 0.8, 20)
        solid(p, -3.4, -2, 0, 3.4, 0, 8.4)
        solid(p, -3.4, -6.4, 0, 3.4, -2, 0.5)
        p = new(store, "Hoops" + on)  # Of throwing balls to a hoop.
        for s in (-1, 1):
            p.box("p_yellow", s * 2, -8, 0, s * 1.8, 0, 3)
            p.rod("steel_dark", (s * 1.9, -8, 3), (s * 1.9, -1, 9), 0.1, sides=5)
            p.rod("steel_dark", (s * 1.9, -8, 3), (s * 1.9, -8, 0), 0.12, sides=5)
        p.hexa("p_blue", [(-1.8, -7.9, 0), (1.8, -7.9, 0), (1.8, 0, 0), (-1.8, 0, 0)], [(-1.8, -7.9, 2), (1.8, -7.9, 2), (1.8, 0, 3.4), (-1.8, 0, 3.4)])
        p.box("p_white", -1.7, -0.5, 6, 1.7, -0.3, 8.8)
        p.box("p_blue", -2, -0.3, 0, 2, 0, 10.4)
        p.lathe("p_red", 0, -1.4, [(0.8, 6.6), (0.92, 6.6), (0.92, 6.72), (0.8, 6.72), (0.8, 6.6)], 14)
        for x, y in ((-0.8, -6.9), (0.5, -7), (0.1, -5.8)):
            p.ball("p_red", x, y, 2.75 + (y + 7.9) * 0.17, 0.5, 9, 6)
        p.box(N.NEON["amber"] if on else "enamel_cream", -1.9, -0.6, 9.2, 1.9, -0.3, 10.3)
        p.text("p_black", "SKY SHOT", 0, -0.62, 9.5, 0.75, font="IMPACT")
        if on:
            p.light(0, -3, 8.5, (1, 0.7, 0.3), 0.6, 16)
        solid(p, -2, -8, 0, 2, 0, 3)
        solid(p, -2, -0.6, 3, 2, 0, 10)
    p = new(store, "AirHockey")  # In the middle of a room.
    p.box("p_teal", -4.6, -2.4, 1.6, 4.6, 2.4, 3.2, 0.25)
    p.box("p_white", -4.2, -2.0, 3.2, 4.2, 2.0, 3.24)
    for x in (-0.06, -3.0, 2.9):
        p.box("p_red", x, -2.0, 3.24, x + 0.12, 2.0, 3.26)
    for s in (-1, 1):
        p.box("p_black", -4.6, s * 2.4, 3.2, 4.6, s * 2.0, 3.6)
        p.box("p_black", s * 4.6, -2.4, 3.2, s * 4.2, 2.4, 3.6)
        for y in (-1.6, 1.6):
            p.box("p_black", s * 3.8 - 0.4, y - 0.4, 0, s * 3.8 + 0.4, y + 0.4, 1.6)
    p.rod("p_red", (-1.9, 0.6, 3.24), (-1.9, 0.6, 3.5), 0.45, sides=12)
    p.rod("p_blue", (2.3, -0.7, 3.24), (2.3, -0.7, 3.5), 0.45, sides=12)
    solid(p, -4.6, -2.4, 0, 4.6, 2.4, 3.6)
    p = new(store, "PhotoBooth")
    p.box("p_teal", -3.2, -3, 0, -0.4, 0, 8)
    p.box("p_teal", 3.0, -3, 0, 3.2, 0, 8)
    p.box("p_teal", -0.4, -0.2, 0, 3.0, 0, 8)
    p.box("enamel_cream", -3.2, -3.1, 7, 3.2, 0, 8.4)
    p.text("p_black", "PHOTO CAPSULE", 0, -3.12, 7.4, 0.62, font="COOPER")
    for i in range(7):
        x = 1.0 + i * 0.29
        p.box("velvet", x, -2.9 - 0.12 * (i % 2), 2.4, x + 0.28, -2.7 - 0.12 * (i % 2), 7)
    p.rod("steel_dark", (1.4, -1.4, 0), (1.4, -1.4, 1.8), 0.14, sides=6)
    p.rod("p_red", (1.4, -1.4, 1.8), (1.4, -1.4, 2.2), 0.7, sides=12)
    for i in range(4):
        p.box("paper", -2.7 + i * 0.5, -3.05, 4.2, -2.3 + i * 0.5, -3.0, 6)
    solid(p, -3.2, -3, 0, -0.4, 0, 8.4)
    solid(p, 3, -3, 0, 3.2, 0, 8)
    solid(p, -0.4, -0.2, 0, 3, 0, 8)
    p = new(store, "RocketRide")  # For small children.
    p.box("p_yellow", -1.6, -3.4, 0, 1.6, 0, 1.1, 0.2)
    p.rod("steel_dark", (0, -1.7, 1.1), (0, -1.7, 2.2), 0.4, sides=8)
    q = p.tilt(np.array([[1, 0, 0, 0], [0, 0, -1, 0.7], [0, 1, 0, 3.1], [0, 0, 0, 1]], float))
    q.lathe("p_red", 0, 0, [(0, 0), (0.7, 0), (1.0, 1.2), (0.9, 3), (0.4, 4.4), (0, 4.9)], 12)
    for a in range(3):
        t = math.radians(90 + a * 120)
        p.beam("p_blue", (math.cos(t) * 0.7, 0.4, 3.1 + math.sin(t) * 0.7), (math.cos(t) * 1.7, 0.6, 3.1 + math.sin(t) * 1.7), 1.2, 0.15)
    p.box("p_black", -0.55, -2.4, 3.5, 0.55, -1, 4.05)
    solid(p, -1.6, -3.4, 0, 1.6, 0, 4)
    p = new(store, "TokenDesk")  # Where the tokens to play were given: it is only a counter with a glass.
    p.box("p_violet", -5, -2.6, 0, 5, -0.4, 3.5)
    p.box("glass", -4.8, -2.5, 3.5, 4.8, -2.4, 6.4)
    p.box("p_yellow", -5.1, -2.7, 3.4, 5.1, -0.3, 3.7)
    for x in (-5, -1.7, 1.7, 5):
        p.box("chrome_old", x - 0.1, -2.55, 3.7, x + 0.1, -2.35, 6.5)
    solid(p, -5, -2.7, 0, 5, -0.3, 6.4)
    plush(store)


def plush(store):
    p = new(store, "PlushShelf")  # A shelf of toys: bears without any known shape, fish, stars and rockets.
    p.box("p_violet", -5, -0.2, 0, 5, 0, 9)
    for z in (0.4, 2.6, 4.8, 7.0):
        p.box("p_white", -5, -1.9, z - 0.2, 5, -0.2, z)
    for s in (-1, 1):
        p.box("p_violet", s * 5, -1.9, 0, s * 4.8, 0, 9)
    rng = np.random.default_rng(4)
    for z in (0.4, 2.6, 4.8, 7.0):
        x = -4.3
        while x < 4.3:
            kind, c = rng.integers(5), ("cloth_pink", "cloth_blue", "cloth_yellow", "cloth_green", "cloth_sand")[rng.integers(5)]
            if kind == 0:
                p.ball(c, x, -1.05, z + 0.5, 0.5, 8, 5)
                p.ball(c, x, -1.1, z + 1.2, 0.36, 8, 5)
                for s in (-1, 1):
                    p.ball(c, x + s * 0.28, -1.1, z + 1.52, 0.14, 6, 4)
            elif kind == 1:
                p.lathe(c, x, -1.05, [(0, z), (0.45, z + 0.1), (0.5, z + 0.8), (0, z + 1.6)], 8)
            elif kind == 2:
                p.box(c, x - 0.45, -1.4, z, x + 0.45, -0.6, z + 0.9, 0.15)
            elif kind == 3:
                p.ball(c, x, -1.05, z + 0.45, 0.45, 8, 5)
            x += rng.uniform(1.0, 1.5)
    solid(p, -5, -1.9, 0, 5, 0, 9)


# ------------------------------------------------------------------------------- Seats, tables, counters


def seats(store):
    p = new(store, "TheatreSeats")  # Four seats that look to -y, 9.2 wide.
    for i in range(4):
        x = -3.45 + i * 2.3
        if i == 2:
            p.box("velvet", x - 0.9, 0.55, 1.4, x + 0.9, 0.85, 3.0, 0.1)
        else:
            p.box("velvet", x - 0.9, -0.95, 1.35, x + 0.9, 0.75, 1.8, 0.12)
        p.hexa("velvet", [(x - 0.95, 0.8, 1.2), (x + 0.95, 0.8, 1.2), (x + 0.95, 1.15, 1.2), (x - 0.95, 1.15, 1.2)], [(x - 0.9, 1.25, 4.2), (x + 0.9, 1.25, 4.2), (x + 0.9, 1.55, 4.2), (x - 0.9, 1.55, 4.2)])
    for i in range(5):
        x = -4.6 + i * 2.3
        p.box("steel_dark", x - 0.13, -0.6, 0, x + 0.13, 1.1, 2.4)
        p.box("wood_dark", x - 0.18, -0.8, 2.4, x + 0.18, 1.1, 2.58)
    solid(p, -4.7, -0.7, 0, 4.7, 1.4, 2.2)
    solid(p, -4.7, 1.0, 2.2, 4.7, 1.5, 4.1)
    p = new(store, "LobbySofa")  # Round, with a plant in its middle.
    p.lathe("vinyl_teal", 0, 0, [(2.1, 0.5), (4.4, 0.5), (4.5, 1.4), (4.2, 1.7), (2.4, 1.7), (2.2, 3.6), (1.6, 3.8)], 20)
    p.lathe("wood_dark", 0, 0, [(3.9, 0), (3.9, 0.5), (0, 0.5)], 20)
    p.lathe("gold_old", 0, 0, [(1.7, 3.7), (1.75, 4.1), (1.4, 4.1), (0, 3.9)], 16)
    leaves(p, 0, 0, 3.9, 12, 2.6, 3.0, 5, "palm_green")
    solid(p, -3.2, -3.2, 0, 3.2, 3.2, 1.7)
    solid(p, -1.6, -1.6, 1.7, 1.6, 1.6, 4)
    p = new(store, "Couch")
    p.box("vinyl_red", -3.6, -2.8, 0.6, 3.6, -0.2, 1.7, 0.2)
    p.box("vinyl_red", -3.6, -0.8, 1.2, 3.6, 0, 3.7, 0.25)
    for s in (-1, 1):
        p.box("vinyl_red", s * 3.6, -2.8, 0.6, s * 4.2, 0, 2.6, 0.2)
        for y in (-2.5, -0.3):
            p.rod("gold_old", (s * 3.7, y, 0), (s * 3.7, y, 0.7), 0.12, sides=6)
    solid(p, -4.2, -2.8, 0, 4.2, 0, 1.7)
    solid(p, -4.2, -0.8, 1.7, 4.2, 0, 3.6)
    p = new(store, "ArmSeat")
    p.box("vinyl_teal", -1.3, -2.6, 0.7, 1.3, -0.4, 1.7, 0.2)
    p.box("vinyl_teal", -1.6, -0.8, 0.7, 1.6, 0, 3.9, 0.25)
    for s in (-1, 1):
        p.box("vinyl_teal", s * 1.3, -2.6, 0.7, s * 1.75, -0.1, 2.5, 0.15)
        for y in (-2.3, -0.4):
            p.rod("wood_dark", (s * 1.4, y, 0), (s * 1.4, y, 0.8), 0.1, sides=6)
    solid(p, -1.7, -2.6, 0, 1.7, 0, 2.4)
    p = new(store, "DinerChair")
    p.box("vinyl_red", -0.95, -0.95, 1.75, 0.95, 0.9, 2.1, 0.1)
    p.box("vinyl_red", -0.95, 0.75, 2.6, 0.95, 1.0, 4.1, 0.1)
    for s in (-1, 1):
        p.pipe("chrome", [(s * 0.85, -0.85, 0), (s * 0.85, -0.85, 1.8)], 0.07, 5)
        p.pipe("chrome", [(s * 0.85, 0.9, 0), (s * 0.85, 0.9, 4.0)], 0.07, 5)
    solid(p, -0.95, -0.95, 0, 0.95, 1, 2.1)
    p = new(store, "BanquetChair")
    p.box("velvet", -0.9, -0.9, 1.7, 0.9, 0.9, 2.1, 0.1)
    p.box("velvet", -0.85, 0.75, 2.3, 0.85, 0.98, 4.6, 0.08)
    for x in (-0.8, 0.8):
        p.rod("gold", (x, -0.8, 0), (x, -0.8, 1.8), 0.08, sides=5)
        p.rod("gold", (x, 0.9, 0), (x, 0.9, 4.7), 0.08, sides=5)
    solid(p, -0.9, -0.9, 0, 0.9, 0.95, 2.1)
    p = new(store, "BarStool")
    p.rod("chrome", (0, 0, 0), (0, 0, 0.15), 0.75, sides=12)
    p.rod("chrome", (0, 0, 0.1), (0, 0, 2.6), 0.13, sides=8)
    p.rod("vinyl_red", (0, 0, 2.6), (0, 0, 3.0), 0.85, sides=14)
    p.rod("chrome", (0, 0, 2.55), (0, 0, 2.7), 0.9, sides=14)
    solid(p, -0.6, -0.6, 0, 0.6, 0.6, 3)
    p = new(store, "Booth")  # Two seats and their table, 9.6 along y from its back, 5.4 wide: against a wall by its back (+y).
    for y, s in ((-8.6, 1), (-1.0, -1)):
        p.box("vinyl_red", -2.6, y - 1.0, 0.4, 2.6, y + 1.0, 1.75, 0.15)
        y0 = y - s * 1.0
        p.box("vinyl_red", -2.6, min(y0, y0 + s * 0.55), 1.5, 2.6, max(y0, y0 + s * 0.55), 4.4, 0.15)
        p.box("steel_dark", -2.5, y - 0.8, 0, 2.5, y + 0.8, 0.4)
        solid(p, -2.6, y - 1, 0, 2.6, y + 1, 1.75)
        solid(p, -2.6, min(y0, y0 + s * 0.55), 1.7, 2.6, max(y0, y0 + s * 0.55), 4.4)
    p.box("p_white", -2.4, -6.4, 2.75, 2.4, -3.2, 2.95)
    p.box("chrome", -2.45, -6.45, 2.72, 2.45, -3.15, 2.9)
    p.rod("chrome", (0, -4.8, 0), (0, -4.8, 2.75), 0.18, sides=8)
    p.rod("chrome", (0, -4.8, 0), (0, -4.8, 0.15), 1.1, sides=12)
    p.box("p_red", 1.6, -5.0, 2.95, 1.95, -4.6, 3.6)
    p.rod("p_yellow", (1.3, -4.6, 2.95), (1.3, -4.6, 3.6), 0.14, sides=6)
    solid(p, -2.4, -6.4, 0, 2.4, -3.2, 2.95)
    p = new(store, "RoundTable")
    p.rod("p_white", (0, 0, 2.75), (0, 0, 2.95), 1.9, sides=18)
    p.rod("chrome", (0, 0, 0), (0, 0, 2.75), 0.17, sides=8)
    p.rod("chrome", (0, 0, 0), (0, 0, 0.15), 1.1, sides=12)
    solid(p, -1.4, -1.4, 0, 1.4, 1.4, 2.95)
    p = new(store, "BanquetTable")
    p.lathe("cloth_white", 0, 0, [(3.5, 0.3), (3.15, 2.8), (3.1, 2.95), (0, 2.95)], 20)
    p.lathe("gold_old", 0, 0, [(0, 2.95), (0.5, 2.95), (0.2, 3.4), (0.45, 4.3), (0, 4.3)], 10)
    for i in range(6):
        a = i * math.pi / 3
        p.rod("p_white", (2.3 * math.cos(a), 2.3 * math.sin(a), 2.95), (2.3 * math.cos(a), 2.3 * math.sin(a), 3.02), 0.5, sides=10)
    solid(p, -2.5, -2.5, 0, 2.5, 2.5, 2.95)
    p = new(store, "CoffeeTable")
    p.box("wood_dark", -2.2, -1.1, 1.3, 2.2, 1.1, 1.55)
    for x in (-1.9, 1.9):
        for y in (-0.8, 0.8):
            p.rod("gold_old", (x, y, 0), (x * 0.95, y * 0.95, 1.3), 0.09, sides=5)
    p.box("paper_old", -1.2, -0.5, 1.55, -0.1, 0.4, 1.65)
    solid(p, -2.2, -1.1, 0, 2.2, 1.1, 1.55)
    p = new(store, "PicnicTable")
    p.box("board_red", -3.2, -1.3, 2.6, 3.2, 1.3, 2.85)
    for s in (-1, 1):
        p.box("board_red", -3.2, s * 2.2 - 0.5, 1.5, 3.2, s * 2.2 + 0.5, 1.7)
        p.beam("steel_dark", (s * 2.2, -2.4, 0), (s * 2.2, 0.8, 2.6), 0.2)
        p.beam("steel_dark", (s * 2.2, 2.4, 0), (s * 2.2, -0.8, 2.6), 0.2)
        p.beam("steel_dark", (s * 2.2, -2.5, 1.4), (s * 2.2, 2.5, 1.4), 0.2)
    solid(p, -3.2, -1.3, 0, 3.2, 1.3, 2.85)
    p = new(store, "Counter")  # A stretch of 5 studs of a counter, in the way of the fifties: its front looks to -y.
    p.box("p_red", -2.5, -2.4, 0.5, 2.5, -0.3, 3.5)
    p.box("steel_dark", -2.5, -2.1, 0, 2.5, -0.3, 0.5)
    for z in (1.2, 1.9, 2.6):
        p.box("chrome", -2.5, -2.46, z, 2.5, -2.4, z + 0.22)
    p.box("p_white", -2.5, -2.9, 3.5, 2.5, 0, 3.75)
    p.box("chrome", -2.5, -2.96, 3.48, 2.5, -2.9, 3.77)
    solid(p, -2.5, -2.9, 0, 2.5, 0, 3.75)
    p = new(store, "Desk")  # Of a reception, 5 wide.
    p.box("panel_wood", -2.5, -2.4, 0, 2.5, -0.2, 4.0)
    p.box("gold_old", -2.5, -2.46, 0.4, 2.5, -2.4, 0.6)
    p.box("gold_old", -2.5, -2.46, 3.4, 2.5, -2.4, 3.6)
    p.box("marble_green", -2.5, -2.7, 4.0, 2.5, 0, 4.25)
    solid(p, -2.5, -2.7, 0, 2.5, 0, 4.25)


def kitchen(store):
    p = new(store, "SodaFountain")  # On a counter.
    p.box("chrome", -1.6, -1.2, 0, 1.6, 0, 0.3)
    p.box("p_red", -1.6, -0.8, 0.3, 1.6, 0, 3.0, 0.15)
    p.box("p_white", -1.5, -1.1, 2.0, 1.5, -0.8, 2.9)
    for i, c in enumerate(("p_red", "p_yellow", "p_green", "p_violet")):
        x = -1.05 + i * 0.7
        p.box(c, x - 0.22, -1.16, 2.2, x + 0.22, -1.1, 2.75)
        p.rod("p_black", (x, -0.95, 1.6), (x, -0.95, 2.0), 0.09, sides=6)
    solid(p, -1.6, -1.2, 0, 1.6, 0, 3)
    p = new(store, "Shaker")  # A blender of milkshakes and its glasses.
    p.rod("p_teal", (0, 0, 0), (0, 0, 0.8), 0.45, 0.35, 10)
    p.rod("glass", (0, 0, 0.8), (0, 0, 1.9), 0.3, 0.42, 10)
    for x in (0.9, 1.35):
        p.rod("glass", (x, 0.1, 0), (x, 0.1, 0.8), 0.14, 0.2, 8)
    p = new(store, "CakeStand")
    p.rod("chrome", (0, 0, 0), (0, 0, 0.6), 0.4, 0.12, 10)
    p.rod("chrome", (0, 0, 0.6), (0, 0, 0.7), 0.95, sides=14)
    p.rod("cloth_pink", (0, 0, 0.7), (0, 0, 1.1), 0.7, sides=12)
    p.lathe("glass", 0, 0, [(0.9, 0.7), (0.9, 1.4), (0.5, 1.9), (0, 2.0)], 12)
    p = new(store, "TillDesk")  # Cash register of the shops.
    p.box("beige", -0.8, -0.9, 0, 0.8, 0.5, 0.6)
    p.hexa("beige", [(-0.8, -0.7, 0.6), (0.8, -0.7, 0.6), (0.8, 0.5, 0.6), (-0.8, 0.5, 0.6)], [(-0.8, 0.0, 1.3), (0.8, 0.0, 1.3), (0.8, 0.5, 1.3), (-0.8, 0.5, 1.3)])
    p.box("crt", -0.6, 0.0, 1.3, 0.6, 0.4, 1.8)
    p = new(store, "Jukebox")
    arch = [(-1.9, 0), (1.9, 0), (1.9, 5.2), *[(1.9 * math.cos(t), 5.2 + 1.9 * math.sin(t)) for t in np.linspace(0.3, math.pi - 0.3, 7)], (-1.9, 5.2)]
    p.prism("panel_wood", arch, "y", -1.9, 0)
    for r, c in ((1.72, "amber"), (1.45, "pink")):
        path = [(-r, 0.4), (-r, 5.2), *[(-r * math.cos(t), 5.2 + r * math.sin(t)) for t in np.linspace(0.3, math.pi - 0.3, 7)], (r, 5.2), (r, 0.4)]
        N.tube(p.to(0, -1.95), c, path, 0.1)
    p.box("chrome", -1.1, -2.05, 0.6, 1.1, -1.9, 2.8)
    p.box("bulb", -1.1, -1.96, 3.9, 1.1, -1.9, 5.4)
    p.box("p_white", -1.2, -2.3, 3.1, 1.2, -1.9, 3.7)
    p.light(0, -3, 4.5, (1, 0.6, 0.4), 0.8, 18)
    solid(p, -1.9, -2.1, 0, 1.9, 0, 7)
    p = new(store, "WallShelf")  # Bottles of soda, glasses and cans on three shelves, 8 wide, from z = 0.
    rng = np.random.default_rng(8)
    p.box("mirror", -4, -0.12, 0, 4, 0, 5.4)
    for z in (0.3, 2.0, 3.7):
        p.box("wood_dark", -4, -1.1, z - 0.18, 4, 0, z)
        x = -3.6
        while x < 3.7:
            c = ("p_red", "p_green", "p_yellow", "glass", "p_teal", "p_white", "p_violet")[rng.integers(7)]
            h = rng.uniform(0.7, 1.2)
            if rng.random() < 0.8:
                p.rod(c, (x, -0.6, z), (x, -0.6, z + h), 0.17, sides=6)
                p.rod(c, (x, -0.6, z + h), (x, -0.6, z + h + 0.3), 0.08, sides=5)
            x += rng.uniform(0.42, 0.7)
    p = new(store, "MenuBoard")
    p.box("p_black", -3, -0.2, 0, 3, 0, 3.4)
    for i, w in enumerate(("PIE  2.50", "BURGER  4.75", "SHAKE  3.00", "EGGS  2.95")):
        p.text("paint_white", w, -2.6, -0.2, 2.55 - i * 0.75, 0.6, align="LEFT")
    p = new(store, "Oven")  # With pans over it.
    p.box("steel_light", -2.6, -2.8, 0, 2.6, 0, 3.4)
    p.box("steel_dark", -2.2, -2.88, 0.7, 2.2, -2.8, 2.6)
    p.rod("chrome", (-2, -3.05, 2.8), (2, -3.05, 2.8), 0.08, sides=6)
    for x in (-1.3, 1.3):
        for y in (-2, -0.8):
            p.rod("steel_dark", (x, y, 3.4), (x, y, 3.5), 0.5, sides=10)
    p.rod("steel_light", (1.3, -0.8, 3.5), (1.3, -0.8, 4.5), 0.6, sides=12)
    p.box("steel_light", -2.7, -2.6, 6.8, 2.7, 0, 7.6)
    p.hexa("steel_light", [(-2.7, -2.6, 7.6), (2.7, -2.6, 7.6), (2.7, 0, 7.6), (-2.7, 0, 7.6)], [(-0.8, -1.2, 9.4), (0.8, -1.2, 9.4), (0.8, 0, 9.4), (-0.8, 0, 9.4)])
    solid(p, -2.6, -2.8, 0, 2.6, 0, 3.5)


def leaves(p, x, y, z, n, long, high, seed=0, mat="palm_leaf", droop=1.0, wide=0.35):
    """A tuft of long leaves, seen from both sides."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / n
        l, up = long * rng.uniform(0.75, 1.15), high * rng.uniform(0.5, 1.1)
        c, s = math.cos(a), math.sin(a)
        path = [(x + c * l * t, y + s * l * t, z + up * math.sin(t * math.pi * 0.75) - droop * l * 0.45 * t**2.5) for t in (0, 0.35, 0.7, 1)]
        pts = []
        for (px, py, pz), w in zip(path, (0.12, 0.5, 0.4, 0.0)):
            w *= wide * long * 0.35
            pts += [(px - s * w, py + c * w, pz - w * 0.35), (px, py, pz), (px + s * w, py - c * w, pz - w * 0.35)]
        faces = []
        for j in range(3):
            for q in (0, 1):
                f = (j * 3 + q, j * 3 + q + 1, j * 3 + q + 4, j * 3 + q + 3)
                faces.append(f)
        both(p, mat, pts, faces)


# ------------------------------------------------------------------------------- Hotel


def hotel(store):
    for v, cover in enumerate(("cloth_pink", "cloth_blue", "cloth_yellow")):
        p = new(store, f"HotelBed{v}")  # Its head at y = 0: 6.4 by 8.
        p.box("wood_dark", -3.4, -0.35, 0, 3.4, 0, 4.6, 0.1)
        p.box("wood_dark", -3.1, -7.8, 0.3, 3.1, -0.3, 1.1)
        p.box("cloth_white", -3.0, -7.7, 1.1, 3.0, -0.35, 2.2, 0.2)
        if v == 1:  # Undone.
            p.hexa(cover, [(-3.1, -7.8, 1.0), (2.2, -7.85, 1.0), (1.0, -3.6, 1.2), (-3.2, -4.4, 1.2)], [(-3.1, -7.8, 2.3), (2.2, -7.85, 2.3), (0.8, -3.7, 2.6), (-3.2, -4.5, 2.5)])
        else:
            p.box(cover, -3.12, -7.82, 0.9, 3.12, -2.6, 2.32, 0.15)
        for x, t in ((-1.5, 0), (1.5, 6 if v else 0)):
            p.to(x, -1.4, 2.15, t).box("cloth_white", -1.2, -0.75, 0, 1.2, 0.75, 0.55, 0.22)
        solid(p, -3.4, -7.8, 0, 3.4, 0, 2.3)
        solid(p, -3.4, -0.35, 2.3, 3.4, 0, 4.6)
    p = new(store, "BedsideTable")
    p.box("wood_dark", -1.0, -1.6, 0.4, 1.0, 0, 2.2)
    p.box("gold_old", -0.25, -1.66, 1.5, 0.25, -1.6, 1.6)
    solid(p, -1, -1.6, 0, 1, 0, 2.2)
    p = new(store, "Television")  # An old one on a piece of furniture.
    p.box("wood_dark", -2.8, -1.9, 0.3, 2.8, 0, 2.3)
    for x in (-1.4, 1.4):
        p.box("wood", x - 1.25, -1.95, 0.5, x + 1.25, -1.9, 2.1)
    p.box("p_black", -1.6, -1.6, 2.4, 1.6, -0.2, 4.7, 0.15)
    p.box("crt", -1.35, -1.66, 2.65, 1.35, -1.6, 4.45)
    solid(p, -2.8, -1.9, 0, 2.8, 0, 2.3)
    solid(p, -1.6, -1.6, 2.3, 1.6, -0.2, 4.7)
    p = new(store, "WallScreen")
    p.box("p_black", -2.8, -0.35, 0, 2.8, 0, 3.2)
    p.box("crt", -2.65, -0.4, 0.15, 2.65, -0.35, 3.05)
    p = new(store, "Wardrobe")
    p.box("wood_dark", -2.4, -2.0, 0, 2.4, 0, 7.6)
    p.box("wood", -2.3, -2.08, 0.4, -0.05, -2.0, 7.4)
    p.to(2.35, -2.0, 0, -118).box("wood", -2.25, -0.1, 0.4, 0, 0.05, 7.4)
    p.box("p_black", 0.05, -2.02, 0.5, 2.2, -1.98, 7.3)
    solid(p, -2.4, -2.0, 0, 2.4, 0, 7.6)
    p = new(store, "Bathtub")
    p.box("p_white", -3.2, -3, 0, 3.2, 0, 1.9, 0.2)
    p.box("tile_pool", -2.8, -2.6, 1.9, 2.8, -0.4, 1.94)
    p.pipe("chrome", [(-2.9, -1.5, 1.9), (-2.9, -1.5, 6.6), (-2.2, -1.5, 6.8)], 0.08, 6)
    p.rod("chrome", (-2.2, -1.5, 6.5), (-2.2, -1.5, 6.8), 0.4, 0.15, 10)
    p.rod("chrome", (-3.1, -2.9, 7.2), (3.1, -2.9, 7.2), 0.07, sides=6)
    for i in range(6):
        p.box("cloth_white", 1.2 + i * 0.32, -2.95 - 0.1 * (i % 2), 1.4, 1.5 + i * 0.32, -2.8 - 0.1 * (i % 2), 7.2)
    solid(p, -3.2, -3, 0, 3.2, 0, 1.9)
    p = new(store, "Washstand")  # Basin with its mirror.
    p.box("wood_dark", -2.2, -1.9, 0, 2.2, 0, 2.9)
    p.box("marble_white", -2.3, -2.0, 2.9, 2.3, 0, 3.15)
    p.lathe("p_white", 0, -1.0, [(0.85, 3.12), (0.9, 3.3), (0.75, 3.3), (0.3, 3.16), (0, 3.16)], 14)
    p.pipe("chrome", [(0, -0.25, 3.1), (0, -0.25, 3.9), (0, -0.8, 3.8)], 0.07, 6)
    p.box("mirror", -1.8, -0.12, 4.2, 1.8, 0, 7.6)
    p.box("gold_old", -1.95, -0.09, 4.05, 1.95, 0, 7.75)
    solid(p, -2.3, -2, 0, 2.3, 0, 3.2)
    p = new(store, "Lavatory")
    p.box("p_white", -0.85, -0.8, 1.5, 0.85, 0, 3.7, 0.1)
    p.lathe("p_white", 0, -1.7, [(0, 0), (0.55, 0), (0.5, 0.7), (0.95, 1.6), (0.95, 1.75), (0.55, 1.75), (0.4, 1.3), (0, 1.2)], 14)
    p.box("p_white", -0.85, -0.95, 1.75, 0.85, -0.75, 3.4, 0.06)
    solid(p, -0.9, -2.6, 0, 0.9, 0, 1.8)
    solid(p, -0.85, -0.9, 1.8, 0.85, 0, 3.7)
    p = new(store, "LuggageCart")
    p.box("velvet", -1.6, -2.6, 0.5, 1.6, 2.6, 0.7)
    for s in (-1, 1):
        for y in (-2.4, 2.4):
            p.rod("p_black", (s * 1.3, y - 0.12, 0.25), (s * 1.3, y + 0.12, 0.25), 0.26, sides=8)
        p.pipe("gold", [(s * 1.45, -2.45, 0.6), (s * 1.45, -2.45, 5.6), (0, -1.6, 6.5)], 0.1, 6)
        p.pipe("gold", [(s * 1.45, 2.45, 0.6), (s * 1.45, 2.45, 5.6), (0, 1.6, 6.5)], 0.1, 6)
    p.rod("gold", (0, -1.6, 6.5), (0, 1.6, 6.5), 0.1, sides=6)
    p.box("vinyl_red", -1.1, -1.9, 0.7, 0.9, 0.2, 2.3, 0.12)
    p.box("cloth_blue", -1.0, 0.5, 0.7, 1.0, 2.2, 1.9, 0.12)
    solid(p, -1.6, -2.6, 0, 1.6, 2.6, 2.4)
    for open_ in (0, 1):
        p = new(store, "LiftDoor" + ("Open" if open_ else ""))  # On a wall at +y; the hole is 6 by 9.
        for a, b, c, d in ((-3.8, 0, -3, 9.8), (3, 0, 3.8, 9.8), (-3, 9, 3, 9.8)):
            p.box("gold_old", a, -0.5, b, c, 0, d)
        slide = 1.1 if open_ else 0
        p.box("chrome_old", -3 - 0, -0.2, 0, -0.05 - slide, 0, 9)
        p.box("chrome_old", 0.05 + slide, -0.2, 0, 3, 0, 9)
        if open_:
            p.box("window_dark", -1.2, -0.1, 0, 1.2, 0, 9)
        p.box("p_black", -1, -0.6, 10, 1, -0.3, 10.8)
        p.box("gold_old", 4.3, -0.15, 4, 4.8, 0, 5.2)
        solid(p, -3.8, -0.5, 0, 3.8, 0, 9.8)
    for i, (c, d) in enumerate((("paper_teal", "gold"), ("paper_violet", "gold_old"), ("stucco_red", "wood_dark"))):
        p = new(store, f"Painting{i}")  # Landscapes of the desert, without anybody.
        p.box(d, -2.2, -0.2, -1.5, 2.2, 0, 1.5)
        p.box(c, -1.95, -0.24, -1.25, 1.95, -0.2, 1.25)
        p.mesh("stucco_yellow", [(-1.95, -0.26, -1.25), (1.95, -0.26, -1.25), (1.95, -0.26, -0.5), (0.7, -0.26, 0.1), (-0.4, -0.26, -0.6), (-1.2, -0.26, 0.4 - i * 0.3), (-1.95, -0.26, -0.3)], [(0, 1, 2, 3, 4), (0, 4, 5, 6)])
        s = [(1.0 + 0.4 * math.cos(t), -0.26, 0.65 + 0.4 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
        p.mesh("p_yellow", s, [tuple(range(8))])
    p = new(store, "Drapes")  # At both sides of a window of 8: from z = 0 to 9.
    p.rod("gold_old", (-6, -0.5, 9), (6, -0.5, 9), 0.12, sides=6)
    for s in (-1, 1):
        for i in range(5):
            x = s * (4.1 + i * 0.38)
            p.box("velvet", x - 0.2, -0.65 + 0.18 * (i % 2), 0.2 + 0.2 * (i % 3), x + 0.2, -0.3 + 0.18 * (i % 2), 9)
    p = new(store, "PotPalm")
    p.lathe("gold_old", 0, 0, [(0, 0), (1.0, 0), (1.35, 1.8), (1.15, 1.8), (1.1, 1.6), (0, 1.6)], 12)
    p.rod("palm_bark", (0, 0, 1.5), (0.15, 0.1, 5), 0.22, 0.14, 6)
    leaves(p, 0.15, 0.1, 4.9, 9, 3.4, 2.0, 3, "palm_leaf")
    solid(p, -1, -1, 0, 1, 1, 4)
    p = new(store, "Column")  # 14 high and 3 across: scale it with the kit if needed.
    p.box("marble_white", -1.7, -1.7, 0, 1.7, 1.7, 0.8)
    p.lathe("marble_green", 0, 0, [(1.5, 0.8), (1.5, 1.1), (1.25, 1.3), (1.15, 11.9), (1.5, 12.4)], 14)
    p.box("gold_old", -1.6, -1.6, 12.4, 1.6, 1.6, 13)
    solid(p, -1.3, -1.3, 0, 1.3, 1.3, 13)
    p = new(store, "IceBox")
    p.box("p_white", -1.8, -2.4, 0, 1.8, 0, 6.8, 0.1)
    p.box("p_black", -1.3, -2.46, 3.4, 1.3, -2.4, 5)
    p.box("enamel_blue", -1.7, -2.46, 5.5, 1.7, -2.4, 6.6)
    p.text("paint_white", "ICE", 0, -2.48, 5.75, 0.8, font="IMPACT")
    solid(p, -1.8, -2.4, 0, 1.8, 0, 6.8)
    p = new(store, "Chest")  # A big trunk with drawers of a room.
    p.box("wood", -2.4, -1.8, 0.4, 2.4, 0, 3.2)
    for z in (0.7, 1.55, 2.4):
        for x in (-1.2, 1.2):
            p.box("wood_dark", x - 1.1, -1.86, z, x + 1.1, -1.8, z + 0.7)
    solid(p, -2.4, -1.8, 0, 2.4, 0, 3.2)


# ------------------------------------------------------------------------------- Theatre and bowling


def stage_props(store):
    p = new(store, "GrandPiano")
    top = [(-2.6, 0), (2.6, 0), (2.6, 2.4), (1.8, 4.2), (0.4, 5.0), (-0.4, 6.8), (-1.6, 7.2), (-2.6, 6.4)]
    p.prism("p_black", top, "z", 2.3, 3.5)
    p.box("p_black", -2.6, -1.2, 2.3, 2.6, 0, 2.7)
    p.box("p_white", -2.3, -1.1, 2.7, 2.3, -0.2, 2.8)
    for i in range(16):
        if i % 7 not in (2, 6):
            p.box("p_black", -2.15 + i * 0.28, -0.75, 2.8, -2.02 + i * 0.28, -0.2, 2.88)
    for x, y in ((-2.2, 0.3), (2.2, 0.3), (-1.2, 6)):
        p.rod("p_black", (x, y, 0), (x, y, 2.3), 0.2, 0.28, 8)
    a = math.radians(38)
    lid = p.tilt(np.array([[math.cos(a), 0, -math.sin(a), -2.6], [0, 1, 0, 0], [math.sin(a), 0, math.cos(a), 3.5], [0, 0, 0, 1]]))
    lid.prism("p_black", [(x + 2.6, y) for x, y in top], "z", 0, 0.12)
    solid(p, -2.6, -1.2, 0, 2.6, 6, 3.5)
    p = new(store, "PianoBench")
    p.box("velvet", -1.4, -0.7, 1.6, 1.4, 0.7, 1.95, 0.1)
    for x in (-1.2, 1.2):
        for y in (-0.5, 0.5):
            p.rod("p_black", (x, y, 0), (x, y, 1.6), 0.09, sides=5)
    solid(p, -1.4, -0.7, 0, 1.4, 0.7, 1.95)
    p = new(store, "DrumSet")
    p.rod("p_red", (0, -0.9, 1.25), (0, 0.7, 1.25), 1.25, sides=16)
    p.rod("p_white", (0, -0.93, 1.25), (0, -0.9, 1.25), 1.15, sides=16)
    for x, y, z, r, h in ((-0.7, 0, 2.7, 0.55, 0.7), (0.7, 0, 2.7, 0.6, 0.7), (1.9, 0.9, 0.8, 0.8, 1.5), (-1.7, 0.9, 1.7, 0.7, 0.5)):
        p.rod("p_red", (x, y, z), (x, y, z + h), r, sides=12)
        p.rod("p_white", (x, y, z + h), (x, y, z + h + 0.04), r * 0.95, sides=12)
    for x, y, z in ((-1.7, -0.5, 4.2), (1.7, -0.5, 4.5), (-2.4, 0.6, 3.1)):
        p.rod("chrome", (x, y, 0), (x, y, z), 0.06, sides=5)
        p.rod("gold", (x, y, z), (x, y, z + 0.08), 0.9, 0.2, 12)
    solid(p, -2, -0.9, 0, 2.4, 1.5, 2.6)
    p = new(store, "MicStand")
    p.rod("p_black", (0, 0, 0), (0, 0, 0.12), 0.7, sides=10)
    p.rod("chrome", (0, 0, 0.1), (0, 0, 4.4), 0.06, sides=5)
    p.rod("p_black", (0, 0, 4.3), (0, -0.4, 4.8), 0.08, 0.15, 6)
    p = new(store, "SpeakerStack")
    for i in range(3):
        z = i * 3.2
        p.box("p_black", -1.8, -2.4, z, 1.8, 0, z + 3.1, 0.12)
        p.rod("steel_dark", (0, -2.5, z + 1.3), (0, -2.4, z + 1.3), 1.05, sides=14)
        p.rod("rubber", (0, -2.55, z + 1.3), (0, -2.5, z + 1.3), 0.6, sides=12)
        p.box("steel_dark", -1.2, -2.46, z + 2.5, 1.2, -2.4, z + 2.9)
    solid(p, -1.8, -2.5, 0, 1.8, 0, 9.5)
    for on in ("", "On"):
        p = new(store, "Spot" + on)  # Hangs from a bar, points down and to -y.
        p.beam("steel_dark", (0, 0, 0), (0, 0, -0.9), 0.15)
        p.rod("p_black", (0, 0.5, -0.7), (0, -0.9, -1.7), 0.45, 0.6, 10)
        p.rod("neon_white" if on else "glass", (0, -0.9, -1.7), (0, -0.95, -1.74), 0.5, sides=10)
        if on:
            p.light(0, -1.4, -2.2, (1, 0.9, 0.75), 1.6, 46, "Spot")
    p = new(store, "MakeupTable")
    p.box("p_white", -2.4, -2, 2.4, 2.4, 0, 2.7)
    for s in (-1, 1):
        p.box("p_white", s * 2.4, -1.9, 0, s * 1.4, 0, 2.4)
    p.box("mirror", -1.7, -0.15, 3, 1.7, 0, 6.4)
    p.box("wood_dark", -2.1, -0.1, 2.7, 2.1, 0, 6.8)
    for i in range(5):
        for s in (-1, 1):
            p.ball("bulb" if (i + s) % 3 else "bulb_off", s * 1.9, -0.25, 3.2 + i * 0.75, 0.16, 6, 4)
    for x, c in ((-1.5, "p_pink"), (-1.1, "p_red"), (0.8, "gold"), (1.3, "p_violet")):
        p.rod(c, (x, -1.0, 2.7), (x, -1.0, 3.1), 0.14, sides=6)
    p.light(0, -1.2, 5, (1, 0.8, 0.55), 0.7, 15)
    solid(p, -2.4, -2, 0, 2.4, 0, 2.7)
    p = new(store, "CostumeRail")  # Clothes with sequins on hangers.
    for s in (-1, 1):
        p.rod("chrome", (s * 3, 0, 0), (s * 3, 0, 5.6), 0.1, sides=6)
        p.beam("chrome", (s * 3, -1.1, 0.15), (s * 3, 1.1, 0.15), 0.2)
    p.rod("chrome", (-3, 0, 5.6), (3, 0, 5.6), 0.1, sides=6)
    rng = np.random.default_rng(3)
    x = -2.6
    while x < 2.7:
        c = ("velvet", "velvet_violet", "velvet_teal", "gold", "cloth_pink", "cloth_white")[rng.integers(6)]
        l, w = rng.uniform(1.8, 3.6), rng.uniform(0.7, 1.0)
        p.hexa(c, [(x - 0.14, -w * 1.2, 5.2 - l), (x + 0.14, -w * 1.2, 5.2 - l), (x + 0.14, w * 1.2, 5.2 - l), (x - 0.14, w * 1.2, 5.2 - l)], [(x - 0.08, -w * 0.7, 5.3), (x + 0.08, -w * 0.7, 5.3), (x + 0.08, w * 0.7, 5.3), (x - 0.08, w * 0.7, 5.3)])
        x += rng.uniform(0.36, 0.75)
    solid(p, -3, -0.9, 0, 3, 0.9, 5.6)
    p = new(store, "FlightCase")
    p.box("p_black", -2, -1.3, 0.35, 2, 1.3, 3, 0.05)
    for x in (-2, 2):
        for y in (-1.3, 1.3):
            p.box("chrome_old", x - 0.12, y - 0.12, 0.3, x + 0.12, y + 0.12, 3.05)
    p.box("chrome_old", -2.04, -1.34, 1.95, 2.04, 1.34, 2.1)
    solid(p, -2, -1.3, 0, 2, 1.3, 3)
    p = new(store, "FilmProjector")
    p.box("steel_dark", -0.9, -1.4, 0, 0.9, 1.2, 2.6)
    p.box("steel_grey", -0.6, -1.6, 2.6, 0.6, 1.2, 4.4, 0.1)
    p.rod("steel_dark", (0, -1.6, 3.6), (0, -2.4, 3.6), 0.35, 0.28, 10)
    for y, z in ((0.3, 5.6), (0.9, 2.2)):
        p.rod("chrome_old", (0.6, y, z), (0.85, y, z), 1.2, sides=14)
    solid(p, -0.9, -1.6, 0, 0.9, 1.2, 4.4)
    p = new(store, "ReelShelf")
    p.box("rack_grey", -3, -1.6, 0, -2.85, 0, 7.4)
    p.box("rack_grey", 2.85, -1.6, 0, 3, 0, 7.4)
    for z in (0.4, 2.7, 5.0, 7.2):
        p.box("rack_grey", -3, -1.6, z, 3, 0, z + 0.15)
    for z in (0.55, 2.85, 5.15):
        for i in range(8):
            if (i * 5 + int(z)) % 7:
                x = -2.5 + i * 0.68
                p.rod("chrome_old" if i % 2 else "p_blue", (x, -0.85, z + 0.95), (x + 0.22, -0.85, z + 0.95), 0.9, sides=10)
    solid(p, -3, -1.6, 0, 3, 0, 7.4)
    p = new(store, "TicketBooth")  # Round, looks to -y.
    p.lathe("enamel_red", 0, 0, [(3.2, 0), (3.2, 3.2), (3.5, 3.3), (3.5, 3.6), (3.1, 3.6)], 12)
    p.lathe("glass", 0, 0, [(3.0, 3.6), (3.0, 7.6)], 12)
    p.lathe("gold_old", 0, 0, [(3.1, 7.6), (3.8, 7.8), (3.9, 8.6), (2.4, 9.6), (0, 10.2)], 12)
    for i in range(12):
        a = 2 * math.pi * i / 12
        p.rod("gold_old", (3.02 * math.cos(a), 3.02 * math.sin(a), 3.6), (3.02 * math.cos(a), 3.02 * math.sin(a), 7.7), 0.09, sides=5)
        p.ball("bulb" if i % 3 else "bulb_off", 3.95 * math.cos(a), 3.95 * math.sin(a), 8.2, 0.2, 6, 4)
    p.text("paint_white", "TICKETS", 0, -3.5, 2, 0.9, font="BROADWAY")
    p.light(0, 0, 7, (1, 0.8, 0.55), 0.9, 22)
    solid(p, -2.7, -2.7, 0, 2.7, 2.7, 9)
    p = new(store, "PopcornCart")
    p.box("p_red", -1.7, -1.3, 1.1, 1.7, 1.3, 3.4)
    p.box("glass", -1.6, -1.2, 3.4, 1.6, 1.2, 6)
    p.box("p_red", -1.8, -1.4, 6, 1.8, 1.4, 6.7)
    p.hexa("cloth_yellow", [(-1.4, -1, 3.4), (1.4, -1, 3.4), (1.4, 1, 3.4), (-1.4, 1, 3.4)], [(-0.9, -0.7, 4.3), (0.7, -0.6, 4.1), (0.9, 0.8, 4.4), (-0.8, 0.7, 4.0)])
    p.text("p_yellow", "POPCORN", 0, -1.42, 6.15, 0.55, font="COOPER")
    for y in (-1.45, 1.45):
        p.rod("steel_dark", (-0.7, y - 0.08, 1.1), (-0.7, y + 0.08, 1.1), 1.1, sides=14)
    p.rod("steel_dark", (1.5, 0, 0), (1.5, 0, 1.2), 0.1, sides=6)
    solid(p, -1.8, -1.4, 0, 1.8, 1.4, 6.7)
    p = new(store, "SnackCounter")
    p.box("p_red", -5, -2.6, 0, 5, -0.4, 1.4)
    p.box("glass", -4.9, -2.5, 1.4, 4.9, -0.6, 3.4)
    p.box("chrome", -5.1, -2.7, 3.4, 5.1, -0.3, 3.65)
    rng = np.random.default_rng(12)
    for z in (1.4, 2.4):
        for i in range(11):
            if rng.random() < 0.7:
                x = -4.5 + i * 0.88
                p.box(("p_yellow", "p_blue", "p_green", "p_pink", "p_violet")[rng.integers(5)], x - 0.3, -1.9, z, x + 0.3, -1.1, z + 0.55)
    solid(p, -5, -2.7, 0, 5, -0.3, 3.65)
    # Bowling
    p = new(store, "BallReturn")
    p.box("p_teal", -1.3, -5, 0, 1.3, 0, 2.0, 0.3)
    p.box("p_black", -1.0, -4.6, 2.0, 1.0, -0.4, 2.15)
    for i, (x, y, c) in enumerate(((-0.45, -4.1, "p_red"), (0.45, -3.9, "p_blue"), (-0.4, -3.0, "p_black"), (0.5, -2.8, "p_violet"), (0, -1.6, "p_green"))):
        p.ball(c, x, y, 2.6, 0.48, 10, 7)
    solid(p, -1.3, -5, 0, 1.3, 0, 2.9)
    p = new(store, "Pins")  # Ten, standing or not.
    rng = np.random.default_rng(2)
    for r in range(4):
        for i in range(r + 1):
            x, y = (i - r / 2) * 1.05, r * 0.92
            if rng.random() < 0.3:
                a = rng.uniform(0, 6.28)
                p.rod("p_white", (x, y, 0.22), (x + math.cos(a) * 1.3, y + math.sin(a) * 1.3, 0.18), 0.2, 0.1, 8)
                continue
            p.lathe("p_white", x, y, [(0, 0), (0.15, 0), (0.25, 0.45), (0.1, 1.0), (0.15, 1.25), (0, 1.42)], 8)
            p.rod("p_red", (x, y, 0.95), (x, y, 1.04), 0.13, sides=8)
    p = new(store, "ScoreDesk")
    p.box("p_teal", -1.6, -0.8, 0, 1.6, 0.8, 2.8, 0.1)
    p.hexa("beige", [(-1.2, -0.6, 2.8), (1.2, -0.6, 2.8), (1.2, 0.6, 2.8), (-1.2, 0.6, 2.8)], [(-1.2, 0.0, 4.2), (1.2, 0.0, 4.2), (1.2, 0.6, 4.2), (-1.2, 0.6, 4.2)])
    solid(p, -1.6, -0.8, 0, 1.6, 0.8, 4.2)
    p = new(store, "PlasticSeats")  # Four together, look to -y.
    for i, c in enumerate(("p_yellow", "p_teal", "p_yellow", "p_teal")):
        x = -3.3 + i * 2.2
        p.box(c, x - 0.95, -1.8, 1.55, x + 0.95, -0.2, 1.8, 0.1)
        p.box(c, x - 0.95, -0.35, 1.7, x + 0.95, -0.1, 3.9, 0.1)
    p.beam("steel_dark", (-4, -1, 1.4), (4, -1, 1.4), 0.25)
    for x in (-3.3, 3.3):
        p.beam("steel_dark", (x, -1, 0), (x, -1, 1.4), 0.25)
        p.beam("steel_dark", (x, -1.9, 0.1), (x, -0.1, 0.1), 0.25)
    solid(p, -4.3, -1.8, 0, 4.3, -0.1, 1.9)
    p = new(store, "ShoeRack")
    p.box("wood_dark", -4, -1.8, 0, 4, 0, 7)
    rng = np.random.default_rng(6)
    for j in range(5):
        for i in range(8):
            x, z = -3.55 + i * 1.0, 0.4 + j * 1.3
            p.box("p_black", x - 0.44, -1.84, z, x + 0.44, -1.8, z + 1.05)
            if rng.random() < 0.6:
                for s in (-0.2, 0.2):
                    p.box(("p_red", "p_blue", "p_white")[rng.integers(3)], x + s - 0.15, -1.95, z, x + s + 0.15, -1.8, z + 0.35)
    solid(p, -4, -1.9, 0, 4, 0, 7)


# ------------------------------------------------------------------------------- Shops


def shop(store):
    rng = np.random.default_rng(21)
    colors = ("p_red", "p_blue", "p_yellow", "p_teal", "p_pink", "p_violet", "p_green", "p_white")
    for v in range(3):
        p = new(store, f"ShopShelf{v}")  # 8 wide, against a wall, with boxes, cups and balls of snow.
        p.box("board_white", -4, -0.15, 0, 4, 0, 7.6)
        for s in (-1, 1):
            p.box("board_white", s * 4, -1.8, 0, s * 3.8, 0, 7.6)
        for z in (0.5, 2.3, 4.1, 5.9):
            p.box("board_white", -3.8, -1.8, z - 0.16, 3.8, -0.15, z)
            x = -3.4
            while x < 3.4:
                if rng.random() < 0.72 - 0.1 * v:
                    c = colors[rng.integers(8)]
                    kind = rng.integers(3)
                    if kind == 0:
                        p.box(c, x - 0.35, -1.5, z, x + 0.35, -0.8, z + rng.uniform(0.5, 1.2))
                    elif kind == 1:
                        p.rod(c, (x, -1.1, z), (x, -1.1, z + 0.6), 0.25, sides=8)
                    else:
                        p.rod(c, (x, -1.1, z), (x, -1.1, z + 0.25), 0.36, 0.3, 8)
                        p.ball("glass", x, -1.1, z + 0.55, 0.36, 8, 5)
                x += rng.uniform(0.75, 1.1)
        solid(p, -4, -1.8, 0, 4, 0, 7.6)
    p = new(store, "Gondola")  # A shelf of two faces, 8 by 3, 5 high.
    p.box("rack_grey", -4, -0.1, 0, 4, 0.1, 5)
    p.box("rack_grey", -4, -1.5, 0, 4, 1.5, 0.5)
    for z in (0.5, 2.0, 3.5):
        for s in (-1, 1):
            if z > 0.5:
                p.box("rack_grey", -4, s * 1.4, z - 0.12, 4, 0, z)
            x = -3.6
            while x < 3.7:
                if rng.random() < 0.6:
                    p.box(colors[rng.integers(8)], x - 0.32, s * 0.4, z, x + 0.32, s * 1.2, z + rng.uniform(0.5, 1.15))
                x += rng.uniform(0.7, 1.2)
    solid(p, -4, -1.5, 0, 4, 1.5, 5)
    p = new(store, "PostcardRack")
    p.rod("steel_dark", (0, 0, 0), (0, 0, 0.2), 0.9, sides=10)
    p.rod("steel_dark", (0, 0, 0), (0, 0, 6.4), 0.09, sides=6)
    for i in range(4):
        q = p.to(0, 0, 0, 90 * i + 20)
        for z in (1.4, 2.6, 3.8, 5.0):
            q.box("steel_dark", -0.7, -0.88, z + 0.4, 0.7, -0.83, z + 0.48)
            q.box("steel_dark", -0.03, -0.86, z + 0.4, 0.03, 0, z + 0.48)
            for x in (-0.42, 0.42):
                q.box(("paper", "p_teal", "p_yellow", "p_pink")[int(z * 3 + x + i) % 4], x - 0.36, -0.95, z, x + 0.36, -0.88, z + 1.0)
    solid(p, -0.8, -0.8, 0, 0.8, 0.8, 6.2)
    p = new(store, "TeeTable")  # Folded shirts and caps.
    p.box("wood_light", -3, -1.8, 2.5, 3, 1.8, 2.75)
    for x in (-2.7, 2.7):
        for y in (-1.5, 1.5):
            p.box("wood_light", x - 0.2, y - 0.2, 0, x + 0.2, y + 0.2, 2.5)
    for i in range(4):
        for j in range(2):
            p.box(("cloth_pink", "cloth_blue", "cloth_yellow", "cloth_green", "cloth_white")[(i * 2 + j) % 5], -2.7 + i * 1.4, -1.5 + j * 1.6, 2.75, -1.6 + i * 1.4, -0.2 + j * 1.6, 2.95 + ((i * 3 + j) % 4) * 0.22, 0.05)
    solid(p, -3, -1.8, 0, 3, 1.8, 3)
    p = new(store, "HatStand")
    p.rod("wood_dark", (0, 0, 0), (0, 0, 6), 0.13, sides=6)
    for i in range(3):
        p.beam("wood_dark", (0, 0, 0.5), (0.9 * math.cos(i * 2.09), 0.9 * math.sin(i * 2.09), 0), 0.16)
    for i, (z, a) in enumerate(((5.8, 0), (4.6, 100), (4.6, 280), (3.3, 10), (3.3, 190))):
        x, y = (0.9 * math.cos(math.radians(a)), 0.9 * math.sin(math.radians(a))) if i else (0, 0)
        c = ("cloth_sand", "velvet", "p_black", "cloth_white", "wood_dark")[i]
        p.lathe(c, x, y, [(0.9, z + 0.05), (0.95, z + 0.12), (0.45, z + 0.12), (0.4, z + 0.7), (0, z + 0.75)], 12)
        p.lathe(c, x, y, [(0, z), (0.9, z + 0.05)][::-1], 12)
    solid(p, -0.5, -0.5, 0, 0.5, 0.5, 6)
    p = new(store, "DrinkFridge")
    p.box("p_white", -2.2, -2.3, 0, 2.2, 0, 7.8, 0.08)
    p.box("window_dark", -1.95, -2.36, 0.8, 1.95, -2.3, 6.5)
    for z in (1.2, 2.6, 4.0, 5.3):
        for i in range(7):
            if (i * 3 + int(z * 2)) % 5:
                p.rod(colors[(i + int(z)) % 8], (-1.6 + i * 0.53, -2.5, z), (-1.6 + i * 0.53, -2.5, z + 0.75), 0.17, sides=6)
        p.box("chrome_old", -1.95, -2.75, z - 0.08, 1.95, -2.3, z)
    p.box("enamel_red", -2.1, -2.42, 6.7, 2.1, -2.3, 7.6)
    p.text("paint_white", "FIZZLE COLA", 0, -2.43, 6.92, 0.58, font="COOPER")
    solid(p, -2.2, -2.7, 0, 2.2, 0, 7.8)
    p = new(store, "TankColumn")  # A round fish tank, 12 high; the fish are long gone.
    p.lathe("p_black", 0, 0, [(2.6, 0), (2.6, 2.2), (2.3, 2.3)], 18)
    p.lathe("tank_glass", 0, 0, [(2.3, 2.3), (2.3, 10.6)], 18)
    p.lathe("p_black", 0, 0, [(2.3, 10.6), (2.6, 10.7), (2.6, 12), (0, 12)], 18)
    p.lathe("sand", 0, 0, [(2.2, 2.3), (2.2, 2.8), (1, 3.3), (0, 3.4)], 14)
    for x, y, h in ((0.6, 0.3, 3), (-0.7, -0.4, 2.2), (0, 0.9, 1.6)):
        p.rod("coral", (x, y, 3), (x * 1.3, y * 1.3, 3 + h), 0.35, 0.1, 6)
        p.rod("coral", (x, y, 3 + h * 0.4), (x * 1.9, y - 0.5, 3 + h * 0.9), 0.2, 0.06, 5)
    solid(p, -2.2, -2.2, 0, 2.2, 2.2, 12)


# ------------------------------------------------------------------------------- Street


def street(store):
    for v, (h, lean, n) in enumerate(((27, 1.5, 15), (22, -2.2, 13), (31, 2.6, 12), (15, 1.0, 0))):
        p = new(store, f"PalmTree{v}")
        pts = [(lean * (t**2), 0.4 * math.sin(t * 2), h * t) for t in np.linspace(0, 1, 7)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            p.rod("palm_bark", a, b, 0.95 - i * 0.07, 0.8 - i * 0.07, 9, caps=i == 5)
        x, y, z = pts[-1]
        if n:
            leaves(p, x, y, z - 0.2, n, 9, 3.2, v, "palm_leaf" if v else "palm_green", 1.1, 0.42)
            leaves(p, x, y, z - 0.8, 9, 5.5, 0.2, v + 9, "palm_leaf", 2.0, 0.4)
        solid(p, -0.9, -0.9, 0, 0.9, 0.9, h * 0.6)
    p = new(store, "PalmFallen")
    p.rod("palm_bark", (-12, 0, 0.7), (11, 1.5, 0.8), 0.85, 0.5, 9)
    leaves(p, 11, 1.5, 1.2, 10, 7, 2.0, 5, "palm_leaf", 0.4, 0.42)
    solid(p, -12, -0.6, 0, 11, 1.4, 1.5)
    p = new(store, "Cactus")
    p.lathe("cactus", 0, 0, [(0.75, -0.3), (0.95, 3), (0.9, 7.5), (0.4, 8.6), (0, 8.8)], 9)
    for s, z, h in ((1, 3, 3.2), (-1, 4.2, 2.6)):
        p.rod("cactus", (0, 0, z), (s * 2.1, 0, z + 0.4), 0.5, 0.5, 8)
        p.rod("cactus", (s * 2.1, 0, z), (s * 2.1, 0, z + h), 0.5, 0.4, 8)
        p.ball("cactus", s * 2.1, 0, z + h, 0.4, 8, 4)
    solid(p, -0.8, -0.8, 0, 0.8, 0.8, 8.5)
    p = new(store, "Agave")
    leaves(p, 0, 0, 0, 14, 2.6, 2.6, 7, "palm_green", 0.2, 0.6)
    p = new(store, "DryBush")
    leaves(p, 0, 0, 0, 12, 1.9, 2.4, 8, "palm_leaf", 0.6, 0.3)
    for on in ("", "On"):
        p = new(store, "Lamppost" + on)  # Of the boulevard: a pole with a star over it and two arms.
        p.rod("enamel_teal", (0, 0, 0), (0, 0, 1.6), 0.9, 0.55, 10)
        p.rod("enamel_teal", (0, 0, 1.6), (0, 0, 21), 0.38, 0.26, 8)
        for s in (-1, 1):
            p.pipe("enamel_teal", [(0, 0, 18), (s * 2.6, 0, 20), (s * 4.6, 0, 19.6)], 0.16, 6)
            p.lathe("bulb" if on else "bulb_off", s * 4.6, 0, [(0, 17.4), (0.7, 17.8), (0.8, 18.6), (0.4, 19.4), (0, 19.5)], 10)
        for a in range(6):
            t = math.radians(a * 60 + 30)
            p.rod(N.NEON["amber"] if on else "tube_off", (0, 0, 22.4), (1.7 * math.cos(t), 0, 22.4 + 1.7 * math.sin(t)), 0.16, 0.05, 5)
        p.ball("gold_old", 0, 0, 22.4, 0.5, 8, 6)
        if on:
            p.light(0, 0, 17, (1, 0.8, 0.52), 2.2, 58)
        solid(p, -0.6, -0.6, 0, 0.6, 0.6, 20)
    p = new(store, "TrafficLight")  # Pole at the origin, arm to -y.
    p.rod("steel_dark", (0, 0, 0), (0, 0, 17), 0.42, 0.3, 8)
    p.rod("steel_dark", (0, 0, 16), (0, -17, 17), 0.24, 0.16, 6)
    for y in (-9, -16.4):
        p.rod("steel_dark", (0, y, 16.2), (0, y, 16.75), 0.14, sides=6)
        p.box("p_yellow", -0.7, y - 0.65, 12.6, 0.6, y + 0.65, 16.3)
        for i, c in enumerate(("p_red", "p_yellow", "p_green")):
            p.rod(c, (-0.85, y, 15.6 - i * 1.15), (-0.7, y, 15.6 - i * 1.15), 0.42, sides=10)
    solid(p, -0.4, -0.4, 0, 0.4, 0.4, 17)
    p = new(store, "Hydrant")
    p.lathe("p_red", 0, 0, [(0.65, 0), (0.65, 0.25), (0.42, 0.3), (0.42, 1.9), (0.55, 1.95), (0.5, 2.3), (0, 2.7)], 10)
    p.rod("p_red", (-0.75, 0, 1.4), (0.75, 0, 1.4), 0.22, sides=8)
    solid(p, -0.5, -0.5, 0, 0.5, 0.5, 2.6)
    p = new(store, "NewsBoxes")
    for x, c in ((-1.8, "p_blue"), (0, "p_yellow"), (1.8, "p_red")):
        p.box(c, x - 0.8, -1.4, 0.7, x + 0.8, 0, 3.8, 0.1)
        p.box("window_dark", x - 0.6, -1.46, 2.2, x + 0.6, -1.4, 3.5)
        p.box("steel_dark", x - 0.3, -1.0, 0, x + 0.3, -0.4, 0.7)
    solid(p, -2.6, -1.4, 0, 2.6, 0, 3.8)
    p = new(store, "PlazaBench")
    for s in (-1, 1):
        p.box("sidewalk", s * 3.3 - 0.4, -1.7, 0, s * 3.3 + 0.4, 0, 1.6)
    for i in range(4):
        p.box("board_red", -4, -1.75 + i * 0.44, 1.6, 4, -1.4 + i * 0.44, 1.8)
    for i in range(3):
        p.box("board_red", -4, -0.1, 2.3 + i * 0.6, 4, 0.05, 2.75 + i * 0.6)
    for s in (-1, 1):
        p.beam("steel_dark", (s * 3.3, 0.1, 1.5), (s * 3.3, 0.15, 4.1), 0.2)
    solid(p, -4, -1.75, 0, 4, 0.1, 1.8)
    p = new(store, "Litter")  # A bin of the street.
    p.lathe("enamel_teal", 0, 0, [(1.0, 0), (1.1, 3.2), (0.7, 4.2), (0, 4.3)], 10)
    p.box("p_black", -0.55, -1.12, 2.6, 0.55, -0.9, 3.2)
    solid(p, -0.9, -0.9, 0, 0.9, 0.9, 4.2)
    p = new(store, "PoolChair")
    p.box("p_white", -1.2, -6.4, 1.0, 1.2, -2.2, 1.2)
    p.hexa("p_white", [(-1.2, -2.2, 1.0), (1.2, -2.2, 1.0), (1.2, 0, 2.8), (-1.2, 0, 2.8)], [(-1.2, -2.3, 1.2), (1.2, -2.3, 1.2), (1.2, -0.15, 3.0), (-1.2, -0.15, 3.0)])
    p.box("cloth_yellow", -1.0, -6.2, 1.2, 1.0, -2.4, 1.32)
    for x in (-1.1, 1.1):
        for y in (-6, -2.4):
            p.rod("p_white", (x, y, 0), (x, y, 1), 0.09, sides=5)
    solid(p, -1.2, -6.4, 0, 1.2, -2.2, 1.3)
    for c, name in (("cloth_pink", "Parasol0"), ("cloth_blue", "Parasol1"), ("cloth_yellow", "Parasol2")):
        p = new(store, name)
        p.rod("p_white", (0, 0, 0), (0, 0, 8.4), 0.1, sides=6)
        p.rod("sidewalk", (0, 0, 0), (0, 0, 0.4), 0.9, sides=10)
        for i in range(8):  # Panels of two colours; one is torn.
            if i == 5:
                continue
            a, b = math.radians(i * 45), math.radians(i * 45 + 45)
            q = [(0, 0, 8.6), (4 * math.cos(a), 4 * math.sin(a), 7.1), (4 * math.cos(b), 4 * math.sin(b), 7.1)]
            both(p, c if i % 2 else "cloth_white", q, [(0, 1, 2)])
        solid(p, -0.2, -0.2, 0, 0.2, 0.2, 7)
    p = new(store, "PhoneBox")
    for x in (-1.6, 1.6):
        for y in (-1.6, 1.6):
            p.box("enamel_red", x - 0.15, y - 0.15, 0, x + 0.15, y + 0.15, 8)
    p.box("enamel_red", -1.8, -1.8, 8, 1.8, 1.8, 9)
    for x, y, a, b in ((-1.6, -1.5, -1.55, 1.5), (1.55, -1.5, 1.6, 1.5), (-1.5, 1.55, 1.5, 1.6)):
        p.box("glass", x, y, 0.8, a, b, 7.8)
        p.box("enamel_red", x - 0.03, y - 0.03, 0, a + 0.03, b + 0.03, 0.8)
    p.box("p_black", -0.7, 0.9, 3.4, 0.7, 1.5, 5.8)
    p.rod("p_black", (-0.45, 0.8, 4.2), (-0.45, 0.8, 5.4), 0.14, sides=6)
    p.text("paint_white", "PHONE", 0, -1.82, 8.2, 0.8, font="IMPACT")
    for a, b, c, d in ((-1.75, -1.75, -1.45, 1.75), (1.45, -1.75, 1.75, 1.75), (-1.75, 1.45, 1.75, 1.75)):
        solid(p, a, b, 0, c, d, 8)
    p = new(store, "Planter")  # A box of flowers, 8 by 3.
    p.box("tile_teal", -4, -1.5, 0, 4, 1.5, 2.0)
    p.box("sidewalk", -4.2, -1.7, 2.0, 4.2, 1.7, 2.3)
    p.box("sand", -3.8, -1.3, 2.3, 3.8, 1.3, 2.36)
    for i, x in enumerate((-2.6, 0.2, 2.7)):
        leaves(p, x, 0, 2.3, 9, 1.7, 1.9, i, "palm_leaf" if i % 2 else "palm_green", 0.6, 0.4)
    solid(p, -4.2, -1.7, 0, 4.2, 1.7, 2.3)
    p = new(store, "Manhole")
    p.rod("steel_dark", (0, 0, 0), (0, 0, 0.06), 1.7, sides=18)
    p.rod("steel", (0, 0, 0.05), (0, 0, 0.09), 1.3, sides=18)
    p = new(store, "Trashbags")
    for x, y, r in ((0, 0, 1.2), (1.7, 0.4, 1.0), (0.8, 1.2, 1.1)):
        p.ball("p_black", x, y, r * 0.65, r, 9, 6, squash=0.75)
    p = new(store, "Dumpster")
    for x in (-2.8, 2.8):
        for y in (-3, -0.4):
            p.rod("p_black", (x - 0.15, y, 0.25), (x + 0.15, y, 0.25), 0.25, sides=8)
    p.hexa("enamel_teal", [(-3.4, -3.4, 0.4), (3.4, -3.4, 0.4), (3.4, 0, 0.4), (-3.4, 0, 0.4)], [(-3.8, -4, 4.4), (3.8, -4, 4.4), (3.8, 0, 5), (-3.8, 0, 5)])
    p.hexa("p_black", [(-3.8, -4, 4.4), (0, -4, 4.4), (0, 0, 5), (-3.8, 0, 5)], [(-3.8, -4, 4.6), (0, -4, 4.6), (0, 0, 5.2), (-3.8, 0, 5.2)])
    for z in (1.6, 3.0):
        p.box("enamel_teal", -3.9, -4.0, z, 3.9, -3.4, z + 0.3)
    solid(p, -3.8, -4, 0, 3.8, 0, 4.9)


# ------------------------------------------------------------------------------- Metro


def metro(store):
    p = new(store, "Turnstile")
    p.box("chrome_old", -0.55, -2.4, 0, 0.55, 2.4, 3.6, 0.12)
    for i in range(3):
        a = math.radians(90 + i * 120)
        p.rod("chrome", (0.55, 0, 3.0), (0.75 + 1.7 * (1 if i == 0 else 0.6), 1.3 * math.cos(a), 3.0 + 1.3 * math.sin(a) * (0 if i == 0 else 1)), 0.1, sides=6)
    p.box("neon_red", -0.2, -2.46, 2.8, 0.2, -2.4, 3.1)
    solid(p, -0.55, -2.4, 0, 0.55, 2.4, 3.6)
    p = new(store, "TicketMachine")
    p.box("enamel_teal", -1.8, -1.6, 0, 1.8, 0, 7.4, 0.08)
    p.box("crt", -1.2, -1.66, 4.2, 1.2, -1.6, 6.0)
    p.box("p_yellow", -1.7, -1.66, 6.4, 1.7, -1.6, 7.2)
    p.text("p_black", "TICKETS", 0, -1.68, 6.6, 0.6)
    p.box("p_black", -1.0, -1.7, 1.6, 1.0, -1.6, 2.4)
    solid(p, -1.8, -1.6, 0, 1.8, 0, 7.4)
    p = new(store, "MetroMap")
    p.box("steel_dark", -4, -0.3, -2.4, 4, 0, 2.4)
    p.box("paper", -3.8, -0.34, -2.2, 3.8, -0.3, 2.2)
    p.beam("p_red", (-3.2, -0.38, -0.4), (0, -0.38, -0.4), 0.05, 0.22)
    p.beam("p_red", (0, -0.38, -0.4), (1.4, -0.38, 1.0), 0.05, 0.22)
    p.beam("p_red", (1.4, -0.38, 1.0), (3.2, -0.38, 1.0), 0.05, 0.22)
    for x, z in ((-3.2, -0.4), (-2.2, -0.4), (-1.1, -0.4), (0, -0.4), (1.4, 1.0), (3.2, 1.0)):
        p.rod("p_white", (x, -0.42, z), (x, -0.38, z), 0.2, sides=8)
    p.text("p_black", "RED LINE", -2.6, -0.36, 1.2, 0.6)
    p = new(store, "MetroBench")
    p.box("p_teal", -4, -1.6, 1.4, 4, -0.1, 1.7, 0.08)
    for x in (-3, 0, 3):
        p.beam("chrome_old", (x, -0.8, 0), (x, -0.8, 1.4), 0.4)
    solid(p, -4, -1.6, 0, 4, -0.1, 1.7)
    p = new(store, "TrainSeat")  # Two rows of a car, back to back is not used: against the side wall.
    p.box("p_blue", -4, -1.7, 1.2, 4, 0, 1.6, 0.1)
    p.box("p_blue", -4, -0.35, 1.6, 4, 0, 3.8, 0.1)
    p.box("steel_dark", -4, -1.4, 0, 4, -0.2, 1.2)
    solid(p, -4, -1.7, 0, 4, 0, 1.6)


def library(store):
    lamps(store)
    arcade(store)
    seats(store)
    kitchen(store)
    hotel(store)
    stage_props(store)
    shop(store)
    street(store)
    metro(store)


def build(k):
    """All of them in rows, for a picture."""
    names = [n for n in k.store.props if n not in k.store.already]
    x = y = 0
    deep = 0
    for n in names:
        s = k.store.props[n]["solids"]
        pts = np.vstack([g[1] for l in s.values() for g in l])
        a, b = pts.min(0), pts.max(0)
        if x + b[0] - a[0] > 190:
            x, y, deep = 0, y - deep - 5, 0
        k.put(n, x - a[0], y - b[1], -a[2] if a[2] < -0.5 else 0)
        k.ghost().text("p_black", n, x + (b[0] - a[0]) / 2, y - (b[1] - a[1]) - 1.4, 0, 0.9, flat=True)
        x += b[0] - a[0] + 2.5
        deep = max(deep, b[1] - a[1])
    k.ghost().box("sidewalk", -10, y - 40, -1, 200, 10, 0)
