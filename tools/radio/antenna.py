"""The antenna: a pole of 214 studs with its hand ladder in three stretches, two floors to rest, the platform and, in its south west corner, the computer that
asks for the airdrops. And its yard, with the hut of the equipment. The origin is the middle of the pole."""

import math

import numpy as np

import base  # noqa: F401
import kit
import parts
import plan as P

R0, R1, R2 = 5.2, 3.8, 2.1  # Of the pole: on the ground, at the platform and at its end.
LADDER = 8.2  # From the axis to a ladder: one steps off it forwards, onto the floor that goes around the pole.
IN = 7.5  # Half of that floor.
WING = 13  # How far the floor goes where the next ladder begins.


def radius(z):
    return R0 + (R1 - R0) * z / P.DECK if z < P.DECK else R1 + (R2 - R1) * (z - P.DECK) / (P.TOP - P.DECK)


def pole(k):
    g = k.ghost()
    g.prism("wall_old", [(math.cos(math.radians(a)) * 9, math.sin(math.radians(a)) * 9) for a in np.arange(22.5, 382, 45)], "z", 0, 1.6)
    k.collide(-7, -7, 0, 7, 7, 1.6)
    g.rod("mast_old", (0, 0, 1.6), (0, 0, 2.3), 6.2, sides=24)
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        g.rod("steel_dark", (math.cos(a) * 5.5, math.sin(a) * 5.5, 2.3), (math.cos(a) * 5.5, math.sin(a) * 5.5, 3.1), 0.24, sides=6)
    cuts = [2.3, 27, 52, 77, 102, 127, P.DECK, 167.5, 183, 198.5, P.TOP]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        mat = ("red_band", "white_band")[i % 2] if a >= P.DECK - 1 else ("mast", "mast_old")[i % 3 == 1]
        g.rod(mat, (0, 0, a), (0, 0, b), radius(a), radius(b), 20, caps=False)
        s = radius((a + b) / 2) * 0.85
        k.collide(-s, -s, a, s, s, b)
        if i:
            r = radius(a)
            for z in (a - 0.45, a + 0.05):
                g.rod("mast_old", (0, 0, z), (0, 0, z + 0.4), r + 0.75, sides=20)
            for j in range(12):
                t = 2 * math.pi * j / 12
                g.rod("steel_dark", (math.cos(t) * (r + 0.42), math.sin(t) * (r + 0.42), a - 0.65), (math.cos(t) * (r + 0.42), math.sin(t) * (r + 0.42), a + 0.65), 0.13, sides=6)
    g.rod("mast_old", (0, 0, P.TOP), (0, 0, P.TOP + 0.5), R2 + 0.6, sides=20)
    # A hatch at its foot, where the cables go in
    g.box("mast_old", -1.5, -R0 - 0.35, 5.6, 1.5, -R0 + 0.6, 10.2, 0.1)
    for z in (6.4, 9.4):
        g.rod("steel_dark", (1.6, -R0 - 0.3, z), (1.6, -R0 - 0.3, z + 0.5), 0.15, sides=6)
    # Lightning rod, with the red light of the end
    g.rod("steel_light", (0, 0, P.TOP + 0.5), (0, 0, P.TOP + 10), 0.42, 0.3, 10)
    g.rod("copper", (0, 0, P.TOP + 10), (0, 0, P.TOP + 19), 0.2, 0.05, 8)
    beacon(k, 1.6, 0, P.TOP + 0.5)
    beacon(k, -1.6, 0, P.TOP + 0.5)
    # Snow that stays on what is flat
    for z in (P.TOP + 0.5,):
        g.rod("snow", (0, 0, z), (0, 0, z + 0.25), R2 + 0.3, R2 - 0.2, 14)


def beacon(k, x, y, z, on=True):
    g = k.ghost()
    g.rod("steel_dark", (x, y, z), (x, y, z + 0.5), 0.5, sides=10)
    g.rod("glow_beacon" if on else "enamel_off", (x, y, z + 0.5), (x, y, z + 1.5), 0.42, 0.34, 10)
    g.rod("steel_dark", (x, y, z + 1.5), (x, y, z + 1.65), 0.44, sides=10)
    if on:
        k.light(x, y, z + 1.2, (1, 0.2, 0.12), 0.9, 30)


def ladder(k, z0, z1, yaw, cage=True):
    """A stretch: its frame has the pole at +y, and one climbs looking to it."""
    l = k.to(0, 0, 0, yaw).ghost()
    y, w = -LADDER, 1.3
    for s in (-1, 1):
        l.box("angle", s * w - 0.14, y - 0.25, z0, s * w + 0.14, y + 0.25, z1 + 4.2)
        # Handles at the top: they turn to the floor.
        l.box("angle", s * w - 0.14, y - 0.25, z1 + 4, s * w + 0.14, y + 1.7, z1 + 4.3)
        l.box("angle", s * w - 0.14, y + 1.4, z1, s * w + 0.14, y + 1.7, z1 + 4.1)
    n = int((z1 - z0 - 0.4) / 1.25)
    for i in range(n + 1):
        z = z0 + 0.9 + i * 1.25
        if z < z1 + 0.1:
            l.rod("angle", (-w, y, z), (w, y, z), 0.13, sides=6, caps=False)
    for z in np.arange(z0 + 5, z1 - 1, 9.6):
        r = radius(z)
        for s in (-1, 1):
            l.beam("angle", (s * w, y, z), (s * 1.6, -math.sqrt(max(0.5, r * r - 2.56)) + 0.3, z), 0.3, 0.45)
        l.box("angle_rust", -w, y + 0.2, z - 0.2, w, y + 0.45, z + 0.25)
    if cage:
        ring = [(w, 0.0), *[(math.cos(a) * 2.0, -0.6 - math.sin(a) * 2.9) for a in np.linspace(0.12, math.pi - 0.12, 8)], (-w, 0.0)]
        for z in np.arange(z0 + 9, z1 + 4.4, 4.6):
            for a, b in zip(ring, ring[1:]):
                l.beam("angle", (a[0], a[1] + y, z), (b[0], b[1] + y, z), 0.1, 0.4)
        for p in ring[2:-2]:
            l.beam("angle", (p[0], p[1] + y, z0 + 9), (p[0], p[1] + y, z1 + 4), 0.1, 0.26, up=(1, 0, 0))
    k.to(0, 0, 0, yaw).mark("Ladder", 0, y, z0, 0, height=float(z1 - z0), width=2.6)


def cables(k):
    """The cables that go up by the west side of the pole, on their tray."""
    g = k.ghost()
    for z0, z1 in ((1.6, P.RESTS[0]), (P.RESTS[0], P.RESTS[1]), (P.RESTS[1], P.DECK), (P.DECK, 200)):
        x0, x1 = -radius(z0) - 0.55, -radius(z1) - 0.55
        n = 9 if z1 <= P.DECK else 5
        for i in range(n):
            y = (i - (n - 1) / 2) * 0.42
            g.beam("cable" if i % 4 else "steel_dark", (x0 - 0.12 * (i % 2), y, z0), (x1 - 0.12 * (i % 2), y, z1), 0.3, 0.3)
        for y in (-n * 0.21 - 0.25, n * 0.21 + 0.25):
            g.beam("angle", (x0 + 0.1, y, z0), (x1 + 0.1, y, z1), 0.16, 0.5)
        for z in np.arange(z0 + 3, z1 - 1, 6):
            x = x0 + (x1 - x0) * (z - z0) / (z1 - z0)
            g.box("angle", x - 0.42, -n * 0.21 - 0.3, z, x + 0.5, n * 0.21 + 0.3, z + 0.3)


def floor(k, z, wing, hole=5.8):
    """A floor to rest: a square around the pole and, at one side, where the next ladder begins. wing: its yaw, as that of the ladder."""
    parts.plate(k, "deck", -IN, -IN, IN, IN, z - 0.4, z, [(-hole, -hole, hole, hole)])
    g = k.ghost()
    r = radius(z)
    parts.plate(g, "deck", -hole, -hole, hole, hole, z - 0.35, z - 0.05, [(-r - 1.3, -r * 0.9, r * 0.92, r * 0.9)])
    k.collide(-hole, -hole, z - 0.4, hole, hole, z)
    w = k.to(0, 0, 0, wing)
    w.box("deck", -IN, -WING, z - 0.4, IN, -IN, z)
    q = w.ghost()
    for x in (-IN, -2.4, 2.4, IN):
        x = min(max(x, -IN + 0.2), IN - 0.2)
        q.box("angle", x - 0.18, -WING, z - 1.3, x + 0.18, IN, z - 0.4) if abs(x) > 3 else q.box("angle", x - 0.18, -WING, z - 1.3, x + 0.18, -r * 0.6, z - 0.4)
    for y in (-WING, -IN, IN):
        q.box("angle", -IN, y - 0.18 if y < IN else y - 0.36, z - 1.3, IN, y + 0.18 if y < IN else y, z - 0.4)
    for x in (-IN + 0.2, IN - 0.2):  # Struts to the pole
        for y in (-WING + 0.4, IN - 0.3):
            q.beam("angle", (x, y, z - 1.2), (x * 0.36, y * 0.2 - (0.6 if y < 0 else -0.6), z - 9.5), 0.4)
    return w


def rails(k, z, path, high=3.8, kick=True):
    parts.rail(k, path, z, high, "steel_yellow", 3, 5, 0.13)
    if kick:
        g = k.ghost()
        for a, b in zip(path, path[1:]):
            m, l = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), math.dist(a, b)
            g.to(a[0], a[1], z, m).box("deck_edge", 0, -0.08, 0, l, 0.08, 0.6)


def rests(k):
    i, w, g = IN - 0.15, WING - 0.15, 2.5
    # First: one arrives by the south; the next ladder is at the east.
    z = P.RESTS[0]
    floor(k, z, 90)
    rails(k, z, [(g, -i), (w, -i), (w, i), (-i, i), (-i, -i), (-g, -i)])
    # Second: one arrives by the east; the next ladder is at the north.
    z = P.RESTS[1]
    floor(k, z, 180)
    rails(k, z, [(i, g), (i, w), (-i, w), (-i, -i), (i, -i), (i, -g)])
    k.mark("Rest", 0, -IN + 1.5, P.RESTS[0])
    for z, x, y in ((P.RESTS[0], -4.6, 5.6), (P.RESTS[1], -5.6, -4.4)):  # What a technician left there.
        k.put("AmmoBox", x, y, z, 20)
    snow(k, 3, [(-6.4, 4.6, 5, 2, P.RESTS[0]), (10, 4.6, 2.4, 2, P.RESTS[0]), (3, 10.6, 3, 1.5, P.RESTS[1]), (-4.5, -5.8, 2.2, 1, P.RESTS[1])])


def snow(k, seed, spots):
    """Low mounds: (x, y, half its width, half its depth, z)."""
    rng = np.random.default_rng(seed)
    for x, y, w, d, z in spots:
        n = 16
        t = np.arange(n) * 2 * math.pi / n
        e = 1 + np.cos(t * 3 + x) * 0.1 + np.cos(t * 5 + y) * 0.07
        high = 0.3 * min(2.4, w / 3)
        pts, faces = [], []
        for f, h in ((1, 0.0), (0.86, 0.45), (0.6, 0.8), (0.3, 0.97)):
            pts += [(x + math.cos(a) * w * f * q, y + math.sin(a) * d * f * q, z + 0.01 + h * high * rng.uniform(0.9, 1.08)) for a, q in zip(t, e)]
        pts.append((x, y, z + high))
        for r in range(3):
            faces += [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for i in range(n)]
        faces += [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)]
        k.ghost().mesh("snow", pts, faces)


def icicles(k, seed, a, b, z, n, long=(0.6, 2.4)):
    """They hang from an edge, from a to b."""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        t, l = rng.random(), rng.uniform(*long) * rng.uniform(0.5, 1)
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        k.ghost().rod("ice", (x, y, z + 0.05), (x, y, z - l), 0.09 + l * 0.05, 0.015, 5, caps=False)


def deck(k):
    """The platform: 42 by 42, that hangs from the pole by beams and struts."""
    h, z, g = P.HALF, P.DECK, k.ghost()
    ladder_hole = (-2.6, IN + 0.5, 2.6, IN + 5.2)
    parts.plate(k, "deck", -h, -h, h, h, z - 0.45, z, [(-5, -5, 5, 5), ladder_hole])
    parts.plate(g, "grate_dark", -5, -5, 5, 5, z - 0.4, z - 0.06, [(-4.9, -2.9, 3.5, 2.9)])
    k.collide(-5, -5, z - 0.45, 5, 5, z)
    for s in (-1, 1):  # Main beams, at both sides of the pole, and joists between them.
        g.steel("mast_old", (s * 5.4, -h, z - 1.55), (s * 5.4, h, z - 1.55), 1.2, 2.2)
        g.steel("mast_old", (-h, s * 13, z - 1.4), (h, s * 13, z - 1.4), 1.0, 1.8)
        g.steel("mast_old", (s * 13, -h, z - 1.4), (s * 13, h, z - 1.4), 1.0, 1.8)
        g.box("deck_edge", s * h - 0.35, -h, z - 1.5, s * h + 0.05, h, z + 0.02)
        g.box("deck_edge", -h, s * h - 0.35, z - 1.5, h, s * h + 0.05, z + 0.02)
    for s in (-1, 1):
        g.steel("mast_old", (-5.4, s * 5.1, z - 1.55), (5.4, s * 5.1, z - 1.55), 1.0, 2.0)
    low = z - 19
    r = radius(low)
    g.rod("mast_old", (0, 0, low - 1.6), (0, 0, low + 1.6), r + 0.35, sides=20)
    for x in (-1, 1):
        for y in (-1, 1):
            g.beam("mast", (x * r * 0.72, y * r * 0.72, low), (x * 13, y * 13, z - 2.2), 0.9)
            g.beam("mast", (x * r * 0.72, y * r * 0.72, low - 0.6), (x * 4.6, y * 19.5, z - 2.4), 0.7)
        g.beam("mast", (x * r, 0, low), (x * 19.8, 0, z - 1.6), 0.8)
        g.box("mast_old", x * 19.3, -0.6, z - 2.2, x * 20.6, 0.6, z - 0.4)
    e = h - 0.35
    # The west rail has a stretch that the wind tore: a chain closes it.
    rails(k, z, [(-e, 4), (-e, e), (e, e), (e, -e), (-e, -e), (-e, -3)], 4.2)
    for q in (1.5, 2.9):
        for i in range(10):
            t0, t1 = i / 10, (i + 1) / 10
            sag = lambda t: -1.3 * 4 * t * (1 - t) * 0.5
            g.rod("steel_light", (-e, -3 + 7 * t0, z + 1.1 + q + sag(t0)), (-e, -3 + 7 * t1, z + 1.1 + q + sag(t1)), 0.09, sides=5, caps=False)
    k.collide(-e - 0.15, -3, z, -e + 0.15, 4, z + 4)
    g.beam("steel_yellow", (-e, 3.6, z + 4.1), (-e - 2.6, 1.4, z + 1.6), 0.26)
    g.beam("steel_yellow", (-e, 3.6, z + 2.6), (-e - 1.9, 2.0, z + 0.9), 0.2)
    # Around the hole of the ladder: open to the pole.
    x0, y0, x1, y1 = ladder_hole
    rails(k, z, [(x0 - 0.2, y0 + 0.4), (x0 - 0.2, y1 + 0.2), (x1 + 0.2, y1 + 0.2), (x1 + 0.2, y0 + 0.4)], 3.8)
    k.mark("Platform", 0, -8, z)


def screen(g, picture, w, h, deep=1.6, body="beige", slope=0):
    """An old monitor, on z = 0, that looks to -y: a case that gets narrower behind."""
    b = 0.32
    g.box(body, -w / 2 - b, -0.12, 0, w / 2 + b, 0.5, b)
    g.box(body, -w / 2 - b, -0.12, h + b, w / 2 + b, 0.5, h + 2 * b)
    for s in (-1, 1):
        g.box(body, s * w / 2, -0.12, b, s * (w / 2 + b), 0.5, h + b)
    c = 0.7
    lo = [(-w / 2 - b, 0.5, 0), (w / 2 + b, 0.5, 0), (w / 2 * c, deep, 0.25), (-w / 2 * c, deep, 0.25)]
    hi = [(-w / 2 - b, 0.5, h + 2 * b), (w / 2 + b, 0.5, h + 2 * b), (w / 2 * c, deep, h * 0.85), (-w / 2 * c, deep, h * 0.85)]
    g.mesh(body, lo + hi, kit.BOX)
    g.box("crt", -w / 2, 0.08, b, w / 2, 0.3, h + b)
    if picture:
        g.picture(picture, w - 0.1, h - 0.08, (0, 0.15, b + 0.04))


def computer(k):
    """What calls the airdrops: a cabinet for the open air. Who uses it is at -y."""
    g = k.ghost()
    g.box("rack_grey", -3.4, -0.9, 0.35, 3.4, 1.7, 3.05, 0.08)
    g.box("steel_dark", -3.2, -0.7, 0, 3.2, 1.5, 0.35)
    for x in (-2.2, 0, 2.2):  # Its doors
        g.box("rack_blue", x - 1.02, -1.0, 0.55, x + 1.02, -0.9, 2.85)
        g.box("steel_light", x + 0.65, -1.1, 1.5, x + 0.8, -1.0, 2.1)
    g.box("vent", -2.9, -1.05, 0.8, -1.5, -0.99, 1.4)
    # The desk, that slants towards the hands
    g.prism("rack_grey", [(-1.9, 3.0), (1.7, 3.0), (1.7, 3.75), (-0.1, 3.55), (-1.9, 3.15)], "x", -3.5, 3.5)
    m = np.eye(4)
    t = math.atan2(0.4, 1.8)
    m[1:3, 1:3] = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]
    m[:3, 3] = (0, -1.9, 3.15)
    d = g.tilt(m)
    d.box("beige_dark", -2.0, 0.25, 0, 1.0, 1.45, 0.16)
    for row in range(4):
        for i in range(11 if row else 10):
            d.box("beige", -1.88 + i * 0.26 + row * 0.03, 0.34 + row * 0.27, 0.14, -1.66 + i * 0.26 + row * 0.03, 0.56 + row * 0.27, 0.25)
    d.box("beige", -1.2, 0.27, 0.14, 0.3, 0.32, 0.22)
    # The button that calls, under a guard that is up
    d.box("steel_yellow", 1.45, 0.35, 0, 2.95, 1.6, 0.12)
    for i in range(4):
        d.box("paint_black", 1.45 + i * 0.4, 0.35, 0.115, 1.62 + i * 0.4, 0.5, 0.13)
    d.rod("steel_dark", (2.2, 1.05, 0.1), (2.2, 1.05, 0.25), 0.44, sides=16)
    d.rod("glow_red", (2.2, 1.05, 0.25), (2.2, 1.05, 0.5), 0.33, 0.3, 16)
    # Screen, with its hood against the snow
    s = g.to(-0.5, 0.35, 3.72)
    screen(s, "pic_screen_airdrop", 3.7, 2.78, 1.3, "rack_grey")
    s.box("rack_grey", -2.35, -1.1, 3.42, 2.35, 0.6, 3.6)
    for q in (-2.35, 2.17):
        s.prism("rack_grey", [(-1.1, 3.42), (0.5, 3.42), (0.5, 0.4), (-0.12, 0.4)], "x", q, q + 0.18)
    s.box("snow", -2.3, -1.0, 3.6, 2.3, 0.6, 3.78, 0.08)
    # At its right: the two batteries, their lights and the handset
    g.box("rack_grey", 2.0, 0.1, 3.6, 3.45, 1.6, 6.7, 0.06)
    for i in range(2):
        z = 4.0 + i * 0.85
        g.box("steel_dark", 2.15, 0.02, z, 3.3, 0.12, z + 0.68)
        g.box("plastic_dark", 2.22, -0.06, z + 0.07, 2.95, 0.08, z + 0.6)
        g.box("brass", 2.28, -0.1, z + 0.5, 2.42, -0.02, z + 0.62)
        g.box("glow_amber", 3.06, -0.02, z + 0.26, 3.22, 0.06, z + 0.42)
    g.text("paint_white", "BATTERIES", 2.72, 0.04, 5.78, 0.24)
    g.text("paint_white", "2 X 12 V", 2.72, 0.04, 6.12, 0.22)
    g.box("plastic_dark", 3.46, 0.2, 4.2, 3.7, 0.9, 6.1, 0.06)  # The handset hangs from its side, with a straight cable.
    g.box("plastic_dark", 3.6, 0.1, 5.5, 4.0, 1.0, 6.2, 0.1)
    g.box("plastic_dark", 3.6, 0.1, 4.1, 4.0, 1.0, 4.7, 0.1)
    g.rod("cable", (3.8, 0.5, 4.1), (3.55, 0.6, 3.2), 0.06, sides=5)
    # A strip of paper that came out by its left, a mug and a notebook
    g.box("beige_dark", -3.35, -0.2, 3.5, -2.65, 1.3, 4.2, 0.05)
    g.mesh("paper", [(-3.25, -0.2, 3.95), (-2.75, -0.2, 3.95), (-2.75, -0.55, 3.5), (-3.25, -0.55, 3.5), (-3.25, -1.96, 3.2), (-2.75, -1.96, 3.2), (-2.75, -2.05, 2.2), (-3.25, -2.05, 2.2)], [(3, 2, 1, 0), (4, 5, 2, 3), (7, 6, 5, 4)])
    # Its own whip antenna and a cable to the pole
    g.rod("steel_dark", (3.1, 1.2, 6.7), (3.1, 1.2, 7.1), 0.16, sides=8)
    g.rod("steel_light", (3.1, 1.2, 7.1), (3.1, 1.2, 12), 0.05, 0.02, 5)
    k.collide(-3.4, -1.2, 0, 3.6, 1.7, 3.4)
    k.collide(-2.4, 0.2, 3.4, 3.5, 1.7, 7.2)
    k.light(-0.5, -2.4, 5.6, (0.5, 1, 0.68), 0.3, 14)
    k.mark("Console", 0, 0, 0, 0, prompt="Call an airdrop")
    k.mark("Stand", 0, -4.2, 0)


def corner(k):
    """The south west corner of the platform: a shelter of sheet around the computer, open to the platform."""
    h, z = P.HALF - 0.5, P.DECK
    g = k.ghost()
    q = k.to(-h + 6.6, -h + 6.6, z, 135)
    computer(q.of("Consola de airdrops"))
    a = -h + 13.5
    for x, y in ((-h, a), (a, -h), (-h, -h)):
        g.box("steel_yellow", x - 0.25, y - 0.25, z, x + 0.25, y + 0.25, z + 10.15 + 0.5 * (x + y + 2 * h) / (a + h))
    # Its inner corner hangs from the pole, so that nothing is before the computer
    for q, e in (((a, -h), (-1.2, -0.6)), ((-h, a), (-0.6, -1.2))):
        g.beam("steel_yellow", (q[0], q[1], z + 10.0), (a, a, z + 10.55), 0.4, 0.5)
        g.rod("steel_light", ((q[0] + a) / 2, (q[1] + a) / 2, z + 10.5), (*e, z + 15), 0.12, sides=6)
    g.beam("steel_yellow", (a, a, z + 10.55), (-0.8, -0.8, z + 10.55), 0.45, 0.6)
    g.rod("steel_light", (a, a, z + 10.7), (-0.9, -0.9, z + 15), 0.14, sides=6)
    for s in (0, 1):  # Wind panels over the rail
        f = k.to(-h, a, 0, -90) if s == 0 else k.to(-h, -h, 0, 0)
        l = a + h
        f.box("cladding_old", 0.25, -0.1, z + 0.6, l - 0.25, 0.1, z + 6.4)
        f.ghost().box("steel_dark", 0, -0.16, z + 6.4, l, 0.16, z + 6.7)
        for i in range(1, 4):
            f.ghost().box("steel_dark", l * i / 4 - 0.1, -0.2, z + 0.6, l * i / 4 + 0.1, 0.2, z + 6.4)
    # The roof goes down to the outside
    top = lambda x, y: z + 10.1 + 0.5 * (x + y + 2 * h) / (a + h)
    p = [(x, y) for x, y in ((-h - 0.8, -h - 0.8), (a + 0.8, -h - 0.8), (a + 0.8, a + 0.8), (-h - 0.8, a + 0.8))]
    g.mesh("roof_sheet", [(x, y, top(x, y)) for x, y in p] + [(x, y, top(x, y) + 0.25) for x, y in p], kit.BOX)
    c = (a - h) / 2
    q = [(c + (x - c) * 0.9, c + (y - c) * 0.9) for x, y in p]
    g.mesh("snow", [(x, y, top(x, y) + 0.24) for x, y in p] + [(x, y, top(x, y) + 0.75) for x, y in q], kit.BOX)
    icicles(k, 5, (-h - 0.7, -h - 0.7), (a + 0.6, -h - 0.7), z + 10.5, 9, (0.4, 1.3))
    # A caged lamp under it, over who works
    g.box("steel_dark", -h + 7.2, -h + 7.2, z + 9.9, -h + 8.4, -h + 8.4, z + 10.6)
    g.box("glow_lamp", -h + 7.4, -h + 7.4, z + 9.65, -h + 8.2, -h + 8.2, z + 9.9)
    k.light(-h + 8.6, -h + 8.6, z + 8.8, (1, 0.8, 0.55), 1.1, 24)
    # Its cables, in a channel on the floor to the pole
    m = k.to(-h + 5.5, -h + 5.5, z, 45).ghost()
    m.box("steel_dark", 1, -0.45, 0, 15.5, 0.45, 0.14)
    parts.sign(k, "SUPPLY DROPS", -h + 6.75, -h - 0.12, z + 3.6, 12, 2.6, 0, "steel_red", "paint_white", 1.5)
    parts.sign(k, "SUPPLY DROPS", -h - 0.12, -h + 6.75, z + 3.6, 12, 2.6, -90, "steel_red", "paint_white", 1.5)


def aboard(k):
    """What else is on the platform, against its rails."""
    h, z = P.HALF - 0.5, P.DECK
    # Outdoor cabinets of the radios, on the east side
    for i, y in enumerate((-14, -9.6, -5.2)):
        c = k.to(h - 2.6, y, z, 90)
        c.box("rack_grey", -1.9, -1.4, 0.4, 1.9, 1.4, 7, 0.1)
        g = c.ghost()
        g.box("steel_dark", -1.8, -1.3, 0, 1.8, 1.3, 0.4)
        if i != 1:
            g.box("beige", -1.7, 1.4, 0.7, 1.7, 1.5, 6.7)
            g.box("vent", -1.2, 1.5, 4.6, 1.2, 1.56, 6.2)
            g.box("steel_light", 1.2, 1.5, 3, 1.4, 1.65, 4)
        else:  # Open: somebody looked for spares.
            g.box("crt", -1.7, 1.4, 0.7, 1.7, 1.45, 6.7)
            for j in range(6):
                g.box(("faceplate", "faceplate_dark", "rack_blue")[j % 3], -1.6, 1.42, 0.9 + j * 0.95, 1.6, 1.6, 1.7 + j * 0.95)
                g.box("glow_amber" if j == 2 else "steel_dark", 1.1, 1.58, 1.2 + j * 0.95, 1.3, 1.65, 1.35 + j * 0.95)
            g.to(-1.9, 1.4, 0.7, 105).box("beige", 0, -0.06, 0, 3.4, 0.06, 6)
        g.box("snow", -1.9, -1.4, 7, 1.9, 1.4, 7.35, 0.15)
    # A davit to lift loads from the ground, at the north east
    x, y = h - 2.5, h - 2.5
    k.block("steel_yellow", x, y, z, 1.6, 1.6, 0.4)
    g = k.ghost()
    g.rod("steel_yellow", (x, y, z), (x, y, z + 9), 0.42, sides=10)
    g.beam("steel_yellow", (x, y, z + 8.6), (x + 4.4, y + 4.4, z + 10.6), 0.6, 0.8)
    g.beam("steel_yellow", (x, y, z + 5.6), (x + 2.3, y + 2.3, z + 9.4), 0.4)
    g.rod("steel_dark", (x - 0.9, y, z + 4), (x + 0.9, y, z + 4), 0.6, sides=12)
    g.rod("steel_light", (x + 4.2, y + 4.2, z + 10.4), (x + 4.2, y + 4.2, z - 6), 0.07, sides=5)
    g.box("steel_dark", x + 3.8, y + 4.0, z - 7, x + 4.6, y + 4.4, z - 6)
    k.put("WoodenCrate", 6, h - 3, z, 90, tag="loot")
    k.mark("Container", 6, h - 3, z, 90, prop="WoodenCrate")
    k.put("ToolCart", 11.5, h - 2.6, z, 180, tag="loot")
    k.mark("Container", 11.5, h - 2.6, z, 180, prop="ToolCart")
    # At the north west, who stayed up here: a mat, a tarpaulin against the wind
    k.put("CotField", -h + 2.6, h - 6, z, 0)
    k.put("Backpack0", -h + 5.6, h - 3.2, z, 30)
    k.put("Cans", -h + 6.4, h - 7, z, 10)
    g.mesh("tarp_blue", [(-h, h - 11, z + 4.1), (-h, h, z + 4.1), (-h + 6, h, z + 7), (-h + 6, h - 11, z + 7)], [(0, 1, 2, 3), (3, 2, 1, 0)])
    g.mesh("tarp_blue", [(-h, h, z + 0.6), (-h + 6, h, z + 0.6), (-h + 6, h, z + 7), (-h, h, z + 4.1)], [(0, 1, 2, 3), (3, 2, 1, 0)])
    for y in (h, h - 11):
        g.rod("steel_light", (-h + 6, y, z), (-h + 6, y, z + 7.2), 0.14, sides=6)
    # Whips on the corners, and small lights
    for x, y, l in ((h, -h, 17), (h, h, 13), (-h, h, 15)):
        g.rod("steel_dark", (x, y, z), (x, y, z + 5), 0.28, sides=8)
        g.rod("radome", (x, y, z + 5), (x, y, z + l), 0.17, 0.09, 8)
    for x, y in ((h - 0.2, -h + 3), (-h + 0.2, h - 13)):
        beacon(k, x + math.copysign(0.75, x), y, z + 0.6)
        g.box("steel_dark", min(x, x + math.copysign(1.2, x)), y - 0.3, z + 0.35, max(x, x + math.copysign(1.2, x)), y + 0.3, z + 0.6)
    snow(k, 8, [(13, 13, 5.5, 4, z), (-10, 12, 4.5, 3, z), (12, -13.5, 3.4, 5, z), (-2, -17.5, 4, 2, z), (-17, 5, 2.2, 3, z)])
    for i, (a, b) in enumerate((((-h, -h), (h, -h)), ((h, -h), (h, h)), ((h, h), (-h, h)), ((-h, h), (-h, -h)))):
        icicles(k, 20 + i, [c * 1.02 for c in a], [c * 1.02 for c in b], z - 1.45, 26)


def panel(g, w, h, seed, old=False):
    """A sector antenna, on the pipe that is at the origin; it looks to -y. h: its height, from its middle."""
    m = ("radome", "radome_old", "radome_grey")[seed % 3]
    g.box(m, -w / 2, -1.75, -h / 2, w / 2, -1.0, h / 2, 0.16)
    g.box("steel_dark", -w / 2 + 0.1, -1.7, -h / 2 - 0.16, w / 2 - 0.1, -1.1, -h / 2)
    for z in (-h * 0.33, h * 0.33):
        g.box("angle", -0.22, -1.05, z - 0.18, 0.22, 0.2, z + 0.18)
    for x in (-0.3, 0.3):
        g.rod("cable", (x, -1.4, -h / 2 - 0.1), (x * 0.5, -0.3, -h / 2 - 1.4), 0.07, sides=5)
    if not old:
        g.box("radome_grey", -0.55, 0.22, -h * 0.2, 0.55, 0.85, h * 0.16, 0.06)  # Its radio, behind.
        for i in range(4):
            g.box("steel_dark", -0.5 + i * 0.3, 0.85, -h * 0.18, -0.42 + i * 0.3, 0.98, h * 0.14)


def tier(k, z, r, h, lost=(), hanging=(), turn=0):
    """Three sides with four antennas each, around the pole."""
    a = radius(z)
    for side in range(3):
        f = k.to(0, 0, z, turn + side * 120).ghost()  # Its side is at -y.
        half = r * 0.92
        for q in (-1.6, 1.6):
            f.rod("angle", (-half, -r, q), (half, -r, q), 0.2, sides=8)
            for s in (-1, 1):
                f.beam("angle", (s * a * 0.5, -a * 0.8, q), (s * half * 0.55, -r, q), 0.34)
        for s in (-1, 1):
            f.beam("angle", (s * half * 0.55, -r, -1.6), (s * a * 0.5, -a * 0.8, 1.6), 0.24)
        for i in range(4):
            n = side * 4 + i
            x = -half * 0.86 + half * 1.72 * i / 3
            f.rod("angle", (x, -r, -h / 2 - 0.4), (x, -r, h / 2 + 0.4), 0.17, sides=8)
            if n in lost:
                f.rod("cable", (x, -r - 0.2, -h * 0.3), (x + 0.3, -r - 0.35, -h * 0.75), 0.07, sides=5)
                continue
            if n in hanging:  # Its lower bracket broke: it hangs from the upper one.
                m = np.eye(4)
                t = math.radians(hanging[n])
                m[1:3, 1:3] = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]
                p = m.copy()
                p[:3, 3] = np.array([x, -r, h * 0.33]) - m[:3, :3] @ (0, 0, h * 0.33)
                panel(f.tilt(p), 1.7 if n % 2 else 1.4, h, n + int(z), True)
                continue
            panel(f.to(x, -r, 0), 1.7 if n % 2 else 1.4, h - 0.8 * (n % 3 == 1), n + int(z))


def dish(k, z, yaw, r=2.6, kind="drum", mat="dish", far=1.6):
    """A microwave link, on the pole at a height; yaw 0 looks to -y."""
    a = radius(z)
    f = k.to(0, 0, z, yaw).ghost()
    c = -a - far - 0.8
    f.rod("angle", (0, -a - far, -r * 0.8), (0, -a - far, r * 0.8), 0.24, sides=8)
    for q in (-r * 0.55, r * 0.55):
        f.beam("angle", (0, -a * 0.7, q), (0, -a - far, q), 0.4)
    # A drum with its cover, or an open dish
    y = c
    if kind == "drum":
        f.rod(mat, (0, y, 0), (0, y - 1.5, 0), r, sides=24)
        f.rod("radome", (0, y - 1.5, 0), (0, y - 1.75, 0), r * 0.98, r * 0.8, 24)
        f.rod("angle", (0, y + 0.8, 0), (0, y, 0), 0.7, r * 0.7, 12)
    else:
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = (1, 0, 0), (0, 0, 1), (0, -1, 0), (0, y, 0)
        d = f.tilt(m)
        s = [(r * i / 7, 0.34 * r * (i / 7) ** 2) for i in range(8)]
        d.lathe(mat, 0, 0, s[::-1], 24)
        d.lathe(mat, 0, 0, [(x, q - 0.12) for x, q in s], 24)
        for i in range(3):
            t = 2 * math.pi * i / 3
            d.beam("angle", (math.cos(t) * r * 0.9, math.sin(t) * r * 0.9, 0.3 * r), (0, 0, r * 0.95), 0.1)
        d.rod("steel_dark", (0, 0, r * 0.8), (0, 0, r), 0.3, sides=10)
        f.rod("angle", (0, -a - far, 0), (0, y + 0.1, 0), 0.5, sides=10)


def heads(k):
    tier(k, 171, 8.6, 8, lost=(6,), turn=20)
    tier(k, 187, 7.8, 9, lost=(1,), hanging={7: 24}, turn=20)
    tier(k, 203, 7.0, 8, lost=(9,), turn=20)
    for z, yaw, r, kind, mat in ((118, 200, 3.2, "drum", "dish"), (122, 20, 2.6, "drum", "dish_old"), (111, 290, 2.2, "drum", "dish"), (138, 95, 2.4, "open", "dish_old"), (71, 250, 3.0, "open", "dish"), (159.5, 60, 1.8, "drum", "dish"), (159.5, 215, 2.0, "drum", "dish_old"),
            (84, 330, 1.7, "drum", "dish")):
        dish(k, z, yaw, r, kind, mat)
    # Dipoles low on the pole, of the old station
    g = k.ghost()
    for z, t in ((90, 250), (95, 250), (63, 200)):
        f = k.to(0, 0, z, t).ghost()
        a = radius(z)
        f.beam("angle", (0, -a * 0.8, 0), (0, -a - 5, 0), 0.26)
        for y in (2.2, 3.6, 5):
            f.rod("angle", (-1.9 + y * 0.12, -a - y, 0), (1.9 - y * 0.12, -a - y, 0), 0.09, sides=6)
    for z in (77, 127):
        for t in (45, 225):
            f = k.to(0, 0, z, t)
            a = radius(z)
            f.ghost().box("steel_dark", -0.4, -a - 1.6, -0.25, 0.4, -a * 0.8, 0)
            beacon(f, 0, -a - 1.2, 0, t == 45)
    del g


def hut(k):
    """The hut of the equipment, 18 by 12, that looks to the south. Its origin is the middle of its floor."""
    w, d, h = 9, 6, 10
    g = k.ghost()
    k.box("slab", -w - 1, -d - 1, 0, w + 1, d + 1, 0.6)
    door, vent = (3.6, 8.8, 0.6, 9.2), (5, 9, 6.4, 9)
    for (a, b), holes in ((((-w, -d), (w, -d)), [(w + 2.2, w + 7.4, 0.6, 9.2)]), (((w, -d), (w, d)), []), (((w, d), (-w, d)), []), (((-w, d), (-w, -d)), [])):
        t = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        l = math.dist(a, b)
        f = k.to(*a, 0, t)
        f.wall("facade_old", (0, 0.35), (l, 0.35), 0.6, h, 0.7, holes)
        f.wall("plaster_worn", (0.7, 0.8), (l - 0.7, 0.8), 0.6, h - 0.3, 0.2, [(p - 0.7, q - 0.7, r, s) for p, q, r, s in holes], solid=False)
        f.ghost().box("band", 0, -0.08, h - 1.6, l, 0, h - 0.2)
    k.box("smooth", -w - 0.8, -d - 0.8, h, w + 0.8, d + 0.8, h + 0.8)
    g.box("snow", -w - 0.6, -d - 0.6, h + 0.8, w + 0.6, d + 0.6, h + 1.35, 0.25)
    g.box("epoxy_dark", -w + 0.7, -d + 0.7, 0.6, w - 0.7, d - 0.7, 0.66)
    g.box("ceiling_old", -w + 0.7, -d + 0.7, h - 0.2, w - 0.7, d - 0.7, h)
    parts.doorway(k.to(4.8, -d + 0.35, 0.6), 5.2, 8.6, 0.9, "DoorGrey", 82)
    parts.sign(k, "TOWER EQUIPMENT", -3, -d - 0.02, 7.4, 8, 1.6, 0, "steel_navy", "paint_white")
    parts.sign(k, "DANGER\nHIGH VOLTAGE", -6.2, -d - 0.02, 4.6, 4, 2.2, 0, "steel_yellow", "paint_black")
    for x in (-7.2, -4.1, -1.0, 2.1):
        k.put("ServerRack", x + 0.4, d - 1.1, 0.66, 0)
    k.put("AirUnit", w + 0.02, 2, 3.4, 90)
    k.put("AirUnit", w + 0.02, -3.4, 3.4, 90)
    k.put("Conduit", -w - 0.02, 1.5, 1.6, -90)
    k.put("TubeLamp", 0, -0.5, h - 1.4, 0)
    k.put("Locker", -w + 2, -d + 2.0, 0.66, 180, tag="loot")
    k.mark("Container", -w + 2, -d + 2.0, 0.66, 180, prop="Locker")
    k.put("ToolCart", 6.6, 1.4, 0.66, 90, tag="loot")
    k.mark("Container", 6.6, 1.4, 0.66, 90, prop="ToolCart")
    icicles(k, 40, (-w - 0.8, -d - 0.8), (w + 0.8, -d - 0.8), h, 20, (0.5, 1.8))


def tray(k, path, wide=2.4, n=6, posts=20, foot=0):
    """A bridge of cables between points (x, y, z), on posts."""
    g = k.ghost()
    for a, b in zip(path, path[1:]):
        a, b = np.array(a, float), np.array(b, float)
        l = np.linalg.norm(b - a)
        u = (b - a) / l
        side = np.array([-u[1], u[0], 0]) if abs(u[2]) < 0.9 else np.array([0, 1, 0])
        for s in (-1, 1):
            g.beam("angle", a + side * s * wide / 2, b + side * s * wide / 2, 0.22, 0.7)
        for i in range(n):
            o = side * (i - (n - 1) / 2) * (wide - 0.6) / n + np.array([0, 0, 0.12])
            g.beam("cable", a + o, b + o, 0.3 if i % 3 else 0.42)
        for i in range(max(2, round(l / 3)) + 1):
            p = a + u * l * i / max(2, round(l / 3))
            g.beam("angle", p - side * wide / 2, p + side * wide / 2, 0.16, 0.2)
        if posts and abs(u[2]) < 0.5:
            m = max(1, round(l / posts))
            for i in range(m + 1):
                p = a + u * (1.2 + (l - 2.4) * i / m)
                for s in (-1, 1):
                    q = p + side * s * wide / 2
                    k.box("angle", q[0] - 0.25, q[1] - 0.25, foot, q[0] + 0.25, q[1] + 0.25, q[2] - 0.3)
                g.beam("angle", p - side * wide / 2 + (0, 0, -1 - 3), p + side * wide / 2 - (0, 0, 1), 0.2)
                g.box("wall_old", p[0] - 1.8, p[1] - 1.8, foot, p[0] + 1.8, p[1] + 1.8, foot + 0.5)
        if abs(u[2]) < 0.5:
            g.beam("snow", a + (0, 0, 0.42), b + (0, 0, 0.42), wide * 0.7, 0.3)


def yard(k):
    """The ground around the pole, its fence and the hut. The gate, at the south, is open."""
    h = P.PAD
    k.of("Patio de la antena").box("wall_old", -h - 0.6, -h - 0.6, -0.8, h + 0.6, h + 0.6, 0.12)
    y = k.of("Patio de la antena")
    y.ghost().box("gravel", -h + 0.8, -h + 0.8, 0.1, h - 0.8, h - 0.8, 0.2)
    base.grounds.fence(y, [(-6, -h), (-h, -h), (-h, h), (h, h), (h, -h), (6, -h)])
    for s in (-1, 1):
        y.block("steel_light", s * 6, -h, 0, 0.6, 0.6, 10.6)
        g = y.to(s * 5.6, -h, 0.35, (-104 if s < 0 else 180 + 24)).ghost()  # The leaves
        for a, b, c, d in ((0, 0, 5.4, 0.2), (0, 8.6, 5.4, 8.8), (0, 4.4, 5.4, 4.6), (0, 0, 0.2, 8.8), (5.2, 0, 5.4, 8.8)):
            g.box("steel_light", a, -0.1, b, c, 0.1, d)
        g.box("mesh", 0.2, -0.03, 0.2, 5.2, 0.03, 8.6)
        g.solid = True
        g.collide(0, -0.15, 0, 5.4, 0.15, 8.8)
    parts.sign(y, "ANTENNA\nAUTHORIZED STAFF ONLY", -13, -h - 0.2, 5.8, 11, 3, 0, "steel_yellow", "paint_black", 0.85)
    parts.sign(y, "HOLD THE LADDER\nWITH BOTH HANDS", 13, -h - 0.2, 5.8, 10, 2.8, 0, "paint_white", "paint_black", 0.8)
    hut(y.to(17, 20, 0.12))
    tray(y, [(17, 13.6, 10.6), (17, 4, 10.6), (17, 0, 10.6), (-R0 - 0.4 + 9, 0, 10.6)], 2.2, 6, 14)
    y.put("Pallet", -24, 24, 0.2, 12)
    y.put("Barrel", -25, 25, 0.8)
    y.put("Barrel", -22.8, 23.2, 0.8)
    y.put("CratePile", -24, 14, 0.2, 90)
    # A drum of cable and spare antennas along the fence, with their straps
    g = y.ghost()
    for x in (-27.4, -23.4):
        g.rod("wood_old", (x, -20, 3.4), (x + 0.5, -20, 3.4), 3.2, sides=20)
    g.rod("cable", (-26.9, -20, 3.4), (-23.4, -20, 3.4), 2.4, sides=20)
    y.collide(-27.5, -22.6, 0, -22.8, -17.4, 6.4)
    for x in (-27.4, -23.4):
        for s in (-1, 1):
            g.hexa("wood_old", [(x, -20 + s * 2.2 - 0.6, 0.2), (x + 0.5, -20 + s * 2.2 - 0.6, 0.2), (x + 0.5, -20 + s * 2.2 + 0.6, 0.2), (x, -20 + s * 2.2 + 0.6, 0.2)], [(x, -20 + s * 2.2 - 0.05, 1.7), (x + 0.5, -20 + s * 2.2 - 0.05, 1.7), (x + 0.5, -20 + s * 2.2 + 0.05, 1.7), (x, -20 + s * 2.2 + 0.05, 1.7)])
    for i in range(3):
        g.box(("radome", "radome_old", "radome")[i], 14, -24.5 + i * 2, 0.75, 22, -23 + i * 2, 1.5, 0.15)
    for x in (15.5, 20.5):
        g.box("wood_old", x - 0.3, -25, 0.15, x + 0.3, -18.6, 0.75)
    y.collide(14, -24.6, 0.2, 22, -19, 1.5)
    snow(y, 9, [(-20, 4, 7, 5, 0.18), (22, -6, 6, 9, 0.18), (-8, 24, 9, 4, 0.18), (-12, -24, 5, 3.5, 0.18), (3, 12, 4, 3, 0.18)])


def build(k):
    a = k.to(*P.ANTENNA)
    m = a.of("Antena")
    pole(m)
    cables(m)
    ladder(m, 0.2, P.RESTS[0], 0)
    ladder(m, P.RESTS[0], P.RESTS[1], 90)
    ladder(m, P.RESTS[1], P.DECK, 180)
    rests(m)
    heads(m)
    d = a.of("Plataforma")
    deck(d)
    corner(d)
    aboard(d)
    yard(a)
