"""What crowns the building: the masts with the awning, the floodlights, and the boards of the score."""

import math

import numpy as np

import kit
import plan as P
import ring

R = P.OUT
Z = 3 * P.STOREY  # The foot of the attic.
TOP = Z + P.ATTIC + 0.5
LAMPS = (5, 13, 47, 53, 67, 75, 37)  # Bays with floodlights: there is no awning before them.
BOARDS = (0, 40)
REACH, MAST = 44, Z + 58
SNAPPED = (4, 12, 16, 36, 38, 41, 48, 55, 61, 69, 77)  # Masts without their upper half.
TORN = {b: (0.35, 0.6, 1, 0.5, 0.28, 0.75)[b % 6] for b in range(80)}  # How much is left of these cloths.


def free(b):
    """Whether a boom goes over the seats from that mast."""
    b %= P.BAYS
    return P.left(b) == 4 and not any(abs((b - q + 40) % 80 - 40) <= (2 if q in BOARDS else 0) for q in LAMPS + BOARDS)


def sail(q, b, mat, part, rng):
    """The cloth between two booms: it hangs a little, and its edge is scalloped."""
    n, m = 8, 6
    a = math.radians(P.STEP)
    for up in (1, -1):
        pts = []
        for j in range(m + 1):
            for i in range(n + 1):
                u, v = i / n, j / m
                r = R - 5 - (REACH - 8) * u * (part if part < 1 and (j % 2 or 0 < j < m) else 1 if part == 1 else max(part, 0.15 + 0.85 * part))
                y = (v - 0.5) * a * 0.997
                sag = 1.5 * math.sin(math.pi * v) * (0.6 + 0.4 * math.sin(math.pi * u)) + (0.7 * abs(math.sin(math.pi * v * 3)) if i == n else 0)
                z = TOP + 0.75 - 3.4 * (R - 5 - r) / REACH - sag + up * 0.02
                pts.append((r * math.cos(y), r * math.sin(y), z))
        w = n + 1
        faces = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(m) for i in range(n)]
        uv = [[(R - pts[v][0] + 0.0, pts[v][1]) for v in f] for f in faces]
        q.mesh(mat, pts, [f[::-1] for f in faces] if up > 0 else faces, [u[::-1] for u in uv] if up > 0 else uv)


def props(store):
    p = kit.prop(store, "Mástil").ghost()  # At the front of the attic: it goes through the cornice.
    p.rod("wood_mast", (1.55, 0, Z + 16.4), (1.55, 0, MAST), 0.62, 0.36, 9)
    for z in (Z + 16.5, Z + 24, Z + 34, MAST - 1.2):
        p.rod("iron_plain", (1.55, 0, z), (1.55, 0, z + 0.7), 0.72 if z < Z + 30 else 0.56, sides=9)
    p.ball("bronze", 1.55, 0, MAST + 0.3, 0.55, 8, 6)
    p = kit.prop(store, "Mástil roto").ghost()
    p.rod("wood_mast", (1.55, 0, Z + 16.4), (1.75, 0.15, Z + 33), 0.62, 0.5, 9)
    p.rod("wood_mast", (1.75, 0.15, Z + 33), (2.1, 0.3, Z + 36), 0.4, 0.05, 6)
    for z in (Z + 16.5, Z + 24):
        p.rod("iron_plain", (1.55, 0, z), (1.55, 0, z + 0.7), 0.72, sides=9)
    p = kit.prop(store, "Verga").ghost()  # The boom, from the top of the wall towards the field, held by two cables of the mast.
    end = lambda t: (-3 - (REACH - 6) * t, 0, TOP + 0.5 - 3.4 * (2 + (REACH - 6) * t) / REACH)
    p.rod("wood_mast", (0.9, 0, TOP + 0.55), end(1), 0.42, 0.26, 8)
    p.box("wood_beam", -3.4, -0.7, TOP - 0.25, -0.2, 0.7, TOP + 0.3, solid=False)
    p.box("iron_plain", 0.6, -0.55, TOP + 0.1, 1.6, 0.55, TOP + 0.95, solid=False)
    for t, h in ((0.52, MAST - 9), (0.97, MAST - 1)):
        p.rod("iron_plain", (1.55, 0, h), end(t), 0.09, sides=5)
    p = kit.prop(store, "Reflectores").ghost()  # On the wall: they look down to the field, that is at -x.
    for y in (-4.5, 4.5):
        p.beam("steel_frame", (-1.2, y, TOP), (-1.2, y, TOP + 15), 0.5)
        p.beam("steel_frame", (-3.2, y, TOP), (-1.2, y, TOP + 8), 0.35)
        p.box("steel_frame", -3.5, y - 0.7, TOP - 0.1, -0.6, y + 0.7, TOP + 0.3, solid=False)
    for z in (6, 10.5, 15):
        p.beam("steel_frame", (-1.2, -6.2, TOP + z), (-1.2, 6.2, TOP + z), 0.5)
    p.beam("steel_frame", (-1.2, -4.5, TOP + 0.4), (-1.2, 4.5, TOP + 6), 0.25)
    p.beam("steel_frame", (-1.2, 4.5, TOP + 0.4), (-1.2, -4.5, TOP + 6), 0.25)
    t = math.radians(38)
    m = np.eye(4)
    m[:3, 0], m[:3, 2] = (math.cos(t), 0, -math.sin(t)), (math.sin(t), 0, math.cos(t))
    for z in (6, 10.5, 15):
        for y in (-4.6, -1.55, 1.55, 4.6):
            at = np.eye(4)
            at[:3, 3] = (-2.3, y, TOP + z)
            m[:3, 0], m[:3, 2] = (math.cos(t), 0, math.sin(t)), (-math.sin(t), 0, math.cos(t))
            c = p.tilt(at @ m)
            c.box("steel_dark", -0.5, -1.25, -1.15, 0.9, 1.25, 1.15, 0.15, solid=False)
            c.box("glow_flood", -0.56, -1.05, -0.95, -0.49, 1.05, 0.95, solid=False)
            c.rod("steel_frame", (0.9, 0, 0), (1.5, 0, 0.1), 0.18, sides=6)


def board(k, b, number):
    """The score: a steel frame over the colonnade, with one panel for each team and one for the time. It looks to the field."""
    q = k.of(f"Marcador {number}").to(0, 0, 0, P.angle(b))
    x, z0, z1, w = 195.2, P.TOP_Z + 24.5, P.TOP_Z + 43, 21
    for y in (-w, -w / 3, w / 3, w):
        q.beam("steel_frame", (x + 0.6, y, P.TOP_Z + 22.5), (x + 0.6, y, z1 + 0.6), 0.7)
        q.beam("steel_frame", (x + 0.6, y, z1 - 2), (x + 13, y, P.TOP_Z + 31.5), 0.5)
        q.beam("steel_frame", (x + 0.6, y, z0 + 5), (x + 6.5, y, P.TOP_Z + 28.3), 0.4)
    for z in (z0 - 0.4, z1 + 0.4):
        q.beam("steel_frame", (x + 0.6, -w - 0.5, z), (x + 0.6, w + 0.5, z), 0.7)
    q.box("steel_dark", x - 0.2, -w, z0, x + 0.3, w, z1)
    y1, y2 = w / 3, w
    for a, c, mat in ((-y2 + 0.6, -y1 - 0.4, "team_red"), (-y1 + 0.4, y1 - 0.4, "bronze_dark"), (y1 + 0.4, y2 - 0.6, "team_teal")):
        q.box(mat, x - 0.45, a, z0 + 0.6, x, c, z1 - 0.6, 0.12, solid=False)
        q.box("screen_off", x - 0.6, a + 0.7, z0 + 1.6, x - 0.3, c - 0.7, z1 - 4.6 if mat != "bronze_dark" else z1 - 1.6, solid=False)
        if mat != "bronze_dark":
            glow = "glow_red" if mat == "team_red" else "glow_teal"
            for i in range(4):  # A lamp for each fighter who is still up.
                y = a + 2.1 + i * (c - a - 4.2) / 3
                q.ball(glow, x - 0.55, y, z1 - 2.6, 0.55, 10, 6)
            q.mark("ScoreScreen", x - 0.62, (a + c) / 2, z0 + 1.6, 180, team=mat[5:], wide=round(c - a - 1.4, 1), high=round(z1 - z0 - 6.2, 1))
        else:
            q.mark("TimeScreen", x - 0.62, 0, z0 + 1.6, 180, wide=round(c - a - 1.4, 1), high=round(z1 - z0 - 3.2, 1))
    for y in (-14, 0, 14):  # Lamps that light it from above.
        q.beam("steel_frame", (x + 0.4, y, z1 + 0.6), (x - 3.4, y, z1 + 2.2), 0.25)
        q.box("steel_dark", x - 4.1, y - 1.2, z1 + 1.8, x - 3.1, y + 1.2, z1 + 2.6, 0.1, solid=False)
        q.box("glow_flood", x - 4.0, y - 1.05, z1 + 1.72, x - 3.2, y + 1.05, z1 + 1.8, solid=False)


def build(k):
    props(k.store)
    rng = np.random.default_rng(21)
    k = k.to(0, 0, P.FLOOR)
    for b in range(P.BAYS):
        if P.left(b) < 4:
            continue
        q = k.of(f"Toldo {b // 10 + 1:02d}")
        broken = b in SNAPPED
        ring.place(q, "Mástil roto" if broken else "Mástil", R, P.angle(b))
        if free(b) and not broken:
            ring.place(q, "Verga", R, P.angle(b))
            c = (b + 1) % P.BAYS
            if free(c) and c not in SNAPPED and b % 5 != 2:
                sail(q.to(0, 0, 0, P.angle(b + 0.5)), b, ("sail", "sail_red", "sail_old")[(0, 2, 0, 2, 1, 0, 2)[b % 7]], TORN.get(b, 1), rng)
    for b in LAMPS:
        q = k.of("Reflectores")
        ring.place(q, "Reflectores", R, P.angle(b))
        x, y = P.polar(R - 3, P.angle(b))
        q.mark("Floodlight", x, y, TOP + 10, P.angle(b) + 180)
        q.light(x * 0.93, y * 0.93, TOP + 6, (1, 0.93, 0.8), 6, 150)
    for i, b in enumerate(BOARDS):
        board(k, b, i + 1)
