"""Boulevard station: the end of the red line, that comes from the main city. Two entrances at each side of the avenue go down to a hall, and from there four
stairs go to the platforms. A train that never went back is at the north one."""

import math

import numpy as np

import neon as N
import parts
import plan as P
import shapes
import shell

RAIL = P.RAIL
DECK = RAIL + 4  # Of the platforms and of the floor of the trains.
X0, X1 = P.STATION
EDGE, WALL = 12.5, 40  # y of the edge of the platforms, and of the walls.
TOP = RAIL + P.TUNNEL[1]  # Ceiling over the tracks
HALL, HIGH = -19, -5  # Floor and ceiling of the hall
HX0, HX1, HY = -392, -198, 47
TRACK = 7.6  # y of the middle of each track
WELLS = [(-341, -1), (-249, 1)]  # Where the stairs to the platforms begin, and to where they go down
WY, RUN = (26, 36), 31


def shaft(k, x, e, d):
    """An entrance from the pavement: its stairs, its walls, its rail and its sign."""
    y0, y1 = P.STAIR_Y
    y = e * (y0 + y1) / 2
    rise = P.KERB - HALL
    f = k.to(x + d * P.STAIR_RUN, y, HALL, -90 if d < 0 else 90)  # Its +y goes up to the street.
    parts.stairs(f, 9, rise, P.STAIR_RUN, "sidewalk", rails=(True, True), rail_mat="chrome_old")
    a, b = sorted((x, x + d * P.STAIR_RUN))
    c0, c1 = sorted((x, x + d * P.STAIR_OPEN))
    for q in (y0 - 0.5, y1 + 0.5):
        k.wall("metro_tile", (a, e * q), (b, e * q), HALL, HIGH, 1.0)
        k.wall("metro_tile", (c0, e * q), (c1, e * q), HIGH, P.KERB - 0.6, 1.0)
    end = x + d * (P.STAIR_OPEN + 0.5)
    k.box("metro_tile", min(end, end + d), min(e * y0, e * y1), HIGH, max(end, end + d), max(e * y0, e * y1), P.KERB - 0.6)
    k.box("metro_tile", min(x, x - d), min(e * y0, e * y1) - 1, HALL, max(x, x - d), max(e * y0, e * y1) + 1, P.KERB - 0.62)
    # Over the ground: a low wall with a rail, and an arch of tubes.
    u = k.to(0, 0, P.KERB)
    for q in (y0 - 0.45, y1 + 0.45):
        u.box("limestone", c0, e * q - 0.4, 0, c1, e * q + 0.4, 1.6)
        parts.rail(u, [(c0, e * q), (c1, e * q)], 1.6, 2.4, "enamel_teal", 2, 6, 0.12)
    far = x + d * (P.STAIR_OPEN + 0.4)
    u.box("limestone", far - 0.4, min(e * y0, e * y1) - 0.8, 0, far + 0.4, max(e * y0, e * y1) + 0.8, 1.6)
    parts.rail(u, [(far, e * y0), (far, e * y1)], 1.6, 2.4, "enamel_teal", 2, 5, 0.12)
    s = u.to(x, y, 0, 90 if d < 0 else -90)  # Looks to who comes in.
    for q in (-5.4, 5.4):
        s.box("enamel_teal", q - 0.35, -0.35, 0, q + 0.35, 0.35, 11)
    s.box("enamel_red", -6.2, -0.5, 10, 6.2, 0.5, 13)
    for yaw in (0, 180):
        t = s.to(0, 0, 0, yaw).to(0, -0.5)
        N.letters(t, "METRO", 0, 10.5, 2.1, "white", "BAUHAUS", 0.8, int(abs(x)) + yaw, y=-0.05)
        N.tube(t.to(0, -0.05), "pink", N.arc(0, 13, 6, 0, 180, 14, 0.5), 0.18, yaw == 0)
    k.mark("Door", x, y, P.KERB)


def hall(k):
    k = k.of("Metro vestíbulo")
    wells = [(min(x, x + d * RUN), min(e * a for a in WY), max(x, x + d * RUN), max(e * a for a in WY)) for x, d in WELLS for e in (1, -1)]
    parts.plate(k, "metro_floor", HX0, -HY, HX1, HY, HALL - 1, HALL, wells)
    parts.plate(k, "core", HX0, -HY, HX1, HY, TOP, HALL - 1, wells)
    open_ = [(q[0], min(q[1], q[3]), q[2], q[3]) for q in P.PITS[len(P.POOLS):]]
    parts.plate(k, "metro_wall", HX0 - 1.5, -HY - 1.5, HX1 + 1.5, HY + 1.5, HIGH, HIGH + 3.6, open_)
    corners = [(HX0, -HY), (HX1, -HY), (HX1, HY), (HX0, HY)]
    for i, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
        q = 0.75
        off = ((0, -q), (q, 0), (0, q), (-q, 0))[i]
        a, b = (a[0] + off[0], a[1] + off[1]), (b[0] + off[0], b[1] + off[1])
        k.wall("metro_tile", a, b, HALL - 3, HIGH, 1.5)
        if i in (1, 3):
            k.ghost().wall("enamel_red", (a[0] - off[0] * 2.15, a[1] - off[1] * 2.15), (b[0] - off[0] * 2.15, b[1] - off[1] * 2.15), HALL + 7.4, HALL + 8.4, 0.16)
    f = k.to(0, 0, HALL)
    high = HIGH - HALL
    for x in range(-376, -200, 32):
        for y in (-18, 18):
            pillar(f, x, y, high)
        for y in (-32, 0, 32):
            on = (x // 8 + y) % 3 == 0
            if not any(a - 4 < x < c + 4 and b - 2 < y < d + 2 for a, b, c, d in open_):
                f.put("PanelLamp", x + 16, y, high)
                if on:
                    f.light(x + 16, y, high - 1, (0.95, 0.95, 0.85), 1.3, 34)
    # Rails around the wells, and the gates at their heads
    for (x, d) in WELLS:
        for e in (1, -1):
            a, b = e * (WY[0] - 0.4), e * (WY[1] + 0.4)
            end = x + d * (RUN + 0.4)
            parts.rail(f, [(x, a), (end, a), (end, b), (x, b)], 0, 3.8, "chrome_old", 3, 6, 0.13)
            for q in (28.2, 32.2):
                f.put("Turnstile", x - d * 5, e * q, 0, 90 if d > 0 else -90)
            t = f.to(x - d * 0.6, e * 31, 0, -90 if d > 0 else 90)
            t.ghost().box("enamel_blue", -5, -0.2, 9.4, 5, 0.2, 11.6)
            t.ghost().text("paint_white", "PLATFORM " + ("1" if e > 0 else "2"), 0, -0.22, 9.9, 1.2)
            t.ghost().to(0, 0, 0, 180).text("paint_white", "PLATFORM " + ("1" if e > 0 else "2"), 0, -0.22, 9.9, 1.2)
            for q in (-4.4, 4.4):
                t.ghost().rod("steel_dark", (q, 0, 11.6), (q, 0, high), 0.07, sides=4)
            g = k.to(x + d * RUN, e * 31, DECK, 90 if d > 0 else -90)
            parts.stairs(g, 9.6, HALL - DECK, RUN, "metro_wall", rails=(True, True), rail_mat="chrome_old")
            c0, c1 = sorted((x, x + d * RUN))
            for q in (WY[0] - 0.01, WY[1] + 0.01):  # Lining of the slab
                k.ghost().wall("metro_wall", (c0, e * q), (c1, e * q), TOP, HALL - 0.02, 0.1)
    # The middle: tickets, a stall, benches and who slept here
    b = f.to(-295, 0)
    b.box("enamel_teal", -9, -5, 0, 9, 5, 3.6)
    b.ghost().box("glass", -8.8, -4.8, 3.6, 8.8, 4.8, 8.4)
    b.box("enamel_teal", -9.4, -5.4, 8.4, 9.4, 5.4, 10)
    b.collide(-9, -5, 3.6, 9, 5, 8.4)
    for yaw in (0, 180):
        N.letters(b.to(0, 0, 0, yaw).to(0, -5.5), "TICKETS", 0, 8.6, 1.3, "amber", "BAUHAUS", 0.8, 4 + yaw)
    for i in range(4):
        f.put("TicketMachine", -304 + i * 6, 46.8, 0)
        f.put("TicketMachine", -304 + i * 6, -46.8, 0, 180)
    f.put("MetroMap", -281, 46.8, 5.4)
    f.put("MetroMap", -281, -46.8, 5.4, 180)
    for x, y, a in ((-318, 6, 90), (-318, -8, 90), (-272, 8, -90), (-272, -6, -90)):
        f.put("MetroBench", x, y, 0, a)
    N.letters(f.to(HX1 - 0.3, 0, 0, -90), "LOST VEGAS", 0, 3.4, 5, "pink", "BROADWAY", 0.7, 9)
    N.letters(f.to(HX0 + 0.3, 0, 0, 90), "BOULEVARD", 0, 3.4, 5, "cyan", "BROADWAY", 0.7, 8)
    news = f.to(-215, 0, 0, -90)
    news.put("Counter", -2.6, 0)
    news.put("Counter", 2.6, 0)
    news.put("DrinkFridge", -8, 13)
    news.put("Gondola", 6, 9)
    for i in range(3):
        f.put("CotField", -384 + i * 6, -4 + i, 0, 10 * i)
    f.put("Sandbags", -371, 6, 0, 90)
    f.put("Barrel", -374, 12)
    f.put("Suitcase1", -380, 6, 0, 20)
    f.put("Backpack0", -386, 5, 0, 80)
    shell.loot(f, "MilitaryCrate", -388, 11, 0, 90)
    shell.loot(f, "WallMedkit", HX0 + 0.8, 20, 4.4, 90)
    shell.loot(f, "VendingMachine", -262, 45.2, 0, 0)
    shell.loot(f, "VendingMachine", -257 - 71, -45.2, 0, 180)
    shell.loot(f, "Locker", -295, 2.4, 0, 0)
    shell.loot(f, "WoodenCrate", -204, 20, 0, 80)
    shell.debris(f, -250, -20, -205, 20, 16, 3, "ceil", (0.4, 1.6))


def pillar(f, x, y, h):
    f.box("metro_tile", x - 1.3, y - 1.3, 0, x + 1.3, y + 1.3, h, 0.25)
    f.ghost().box("enamel_red", x - 1.36, y - 1.36, 7.4, x + 1.36, y + 1.36, 8.4, 0.25)


def tracks(k):
    k = k.of("Metro andenes")
    parts_ = [(X0 + (X1 - X0) * i / 3, X0 + (X1 - X0) * (i + 1) / 3) for i in range(3)]
    for a, b in parts_:
        k.box("track_bed", a, -EDGE, RAIL - 2.4, b, EDGE, RAIL - 0.5)
        for e in (1, -1):
            y0, y1 = sorted((e * EDGE, e * WALL))
            k.box("metro_floor", a, y0, RAIL - 2.4, b, y1, DECK)
            q0, q1 = sorted((e * (EDGE + 0.1), e * (EDGE + 1.5)))
            k.ghost().box("paint_amber", a, q0, DECK, b, q1, DECK + 0.05)
            k.wall("metro_tile", (a, e * (WALL + 0.75)), (b, e * (WALL + 0.75)), RAIL - 2.4, TOP, 1.5)
            k.ghost().wall("enamel_red", (a, e * (WALL - 0.06)), (b, e * (WALL - 0.06)), DECK + 8, DECK + 9, 0.14)
    for a, b in ((X0, HX0), (HX1, X1)):  # The ceiling where there is no hall over it
        k.box("metro_wall", a, -WALL - 1.5, TOP, b, WALL + 1.5, TOP + 3)
    for y in (-TRACK, TRACK):
        for s in (-2.4, 2.4):
            k.ghost().box("rail_steel", X0, y + s - 0.18, RAIL - 0.5, X1 - 14, y + s + 0.18, RAIL)
        for i in range(int((X1 - 14 - X0) / 4)):
            k.ghost().box("beam_wood", X0 + 1 + i * 4, y - 3.8, RAIL - 0.62, X0 + 2.2 + i * 4, y + 3.8, RAIL - 0.34)
        b = k.to(X1 - 14, y, RAIL - 0.5)
        b.box("enamel_red", 0, -3.4, 0, 2.4, 3.4, 4.4)
        b.ghost().box("paint_amber", -0.1, -3.2, 2, 0, 3.2, 3)
        for s in (-2.4, 2.4):
            b.ghost().beam("rusty", (2.4, s, 3.6), (8, s, 0), 0.7)
    # Both ends: the wall with the hole of the tunnel, and that of the end of the line, that came down.
    half, low = P.TUNNEL[0], RAIL - 2.4
    for e in (1, -1):
        y0, y1 = sorted((e * half, e * (WALL + 1.5)))
        k.box("metro_wall", X0 - 1.5, y0, low, X0, y1, TOP + 3)
    k.box("metro_wall", X0 - 1.5, -half, TOP, X0, half, TOP + 3)
    for e in (1, -1):  # The platforms go down to the track, by which one walks to the main city.
        parts.stairs(k.to(X0 + 3, e * (EDGE - 1.7), RAIL - 0.5, -90), 3, 4.5, 8, "metro_wall", rails=(False, False), step=1.0)
        a, b = sorted((e * (EDGE - 3.2), e * EDGE))
        k.box("metro_wall", X0 + 11, a, RAIL - 0.5, X0 + 16, b, DECK)
    k.box("metro_tile", X1, -WALL - 1.5, low, X1 + 1.5, WALL + 1.5, TOP + 3)
    rng = np.random.default_rng(9)
    for i in range(12):
        shapes.slab_piece(k, rng, "core", X1 - rng.uniform(4, 16), rng.uniform(-38, -14), DECK + rng.uniform(0.3, 4), rng.uniform(5, 9), rng.uniform(4, 7), 1.2, solid=i < 6)
    shell.debris(k, X1 - 26, -38, X1 - 2, -10, 40, 5, "core", (0.8, 3.4), DECK)
    f = k.to(0, 0, DECK)
    high = TOP - DECK
    stairs = lambda x: any(min(q, q + d * RUN) - 2 < x < max(q, q + d * RUN) + 2 for q, d in WELLS)
    for i, x in enumerate(range(-390, -175, 24)):
        for e in (1, -1):
            pillar(f, x, e * 21.5, high)
            on = (i * 3 + (e > 0)) % 4 == 0
            f.put("PanelLamp", x + 12, e * 18, high)
            if on:
                f.light(x + 12, e * 18, high - 1, (0.92, 0.95, 0.85), 1.4, 36)
            if i % 2 == 0 and not stairs(x + 8):
                f.put("MetroBench", x + 8, e * (WALL - 0.2), 0, 0 if e > 0 else 180)
            if i in (1, 5, 8):
                s = f.to(x + 13, e * (WALL - 0.1), 0, 0 if e > 0 else 180)
                s.ghost().box("enamel_blue", -7, -0.24, 10.2, 7, 0, 12.8)
                s.ghost().text("paint_white", "BOULEVARD", 0, -0.26, 10.8, 1.5)
            if i in (3, 7):
                f.put("MetroMap", x + 12, e * (WALL - 0.1), 5.4, 0 if e > 0 else 180)
    train(k.to(-352, TRACK, RAIL))
    train(k.to(-287, TRACK, RAIL), True)
    for q in ("Litter", -300, 34), ("Trashbags", -262, 36), ("Litter", -290, -34):
        f.put(q[0], q[1], q[2])
    f.put("Tarp2", -300, -30, 0.02, 4)
    for i in range(2):
        f.put("CotField", -304 + i * 6, -30, 0, 88)
    f.put("Barrel", -288, -26)
    shell.loot(f, "WoodenCrate", -310, -37, 0, 180)
    shell.loot(f, "AmmoBox", -296, -36, 0, 30)
    shell.loot(f, "MilitaryCrate", -184, 32, 0, 80)
    shell.loot(f, "VendingMachine", -300, 38, 0, 0)
    shell.loot(f, "ToolCart", -390, -34, 0, 90)
    shell.loot(f, "WallMedkit", -278, 39.2, 4.4, 0)
    for x in (-384, -330, -240):
        f.put(("Suitcase2", "SuitcaseOpen", "Backpack1")[x % 3], x, 17 if x != -330 else -17, 0, x)


def train(k, end=False):
    """A car of 60 by 9, open by the side of its platform (+y); its middle is the origin and z = 0 the rail."""
    L_, w, f = 30, 4.5, 4.0
    top = 14
    g = k.ghost()
    doors = (-18, 0, 18)
    k.box("steel_dark", -L_, -w, f - 0.7, L_, w, f)
    g.box("lino_dark", -L_ + 0.3, -w + 0.3, f, L_ - 0.3, w - 0.3, f + 0.05)
    for e in (1, -1):
        holes = [(L_ + d - 2.6, L_ + d + 2.6, f, f + 8.4) for d in doors] if e > 0 else []
        holes += [(L_ + c - 4.6, L_ + c + 4.6, f + 3.6, f + 7.6) for c in ((-9, 9) if e > 0 else (-24, -12, 0, 12, 24))]
        k.wall("chrome_old", (-L_, e * (w - 0.15)), (L_, e * (w - 0.15)), f, f + 9.2, 0.3, holes)
        a, b = sorted((e * w, e * (w + 0.06)))
        for x0, x1 in (((-L_, -20.8), (-15.2, -2.8), (2.8, 15.2), (20.8, L_)) if e > 0 else ((-L_, L_),)):
            g.box("enamel_red", x0, a, f + 1.4, x1, b, f + 2.6)
        for c in ((-9, 9) if e > 0 else (-24, -12, 0, 12, 24)):
            if (c + e) % 5 != 1:
                g.box("glass", c - 4.6, min(e * (w - 0.2), e * (w - 0.1)), f + 3.6, c + 4.6, max(e * (w - 0.2), e * (w - 0.1)), f + 7.6)
            k.put("TrainSeat", c, e * (w - 0.35), f, 0 if e > 0 else 180)
    for d in doors:  # The leaves went into the wall, but some.
        if d == 18:
            g.box("chrome_old", d - 2.6, w - 0.5, f, d - 1.0, w - 0.35, f + 8.4)
    g.hexa("chrome_old", [(-L_, -w, f + 9.2), (L_, -w, f + 9.2), (L_, w, f + 9.2), (-L_, w, f + 9.2)], [(-L_, -w + 1.4, f + 10.4), (L_, -w + 1.4, f + 10.4), (L_, w - 1.4, f + 10.4), (-L_, w - 1.4, f + 10.4)])
    k.collide(-L_, -w, f + 9.2, L_, w, f + 10)
    for x, _ in ((-L_, 0), (L_, 1)):
        s = 1 if x > 0 else -1
        q = k.to(x - s * 0.15, 0)
        q.wall("chrome_old", (0, -w), (0, w), f, f + 9.2, 0.3, [(w - 1.8, w + 1.8, f, f + 8.2)] if not (x > 0 and end) else [(1.2, 7.8, f + 3.6, f + 7.6)])
        if x > 0 and end:
            g.box("glass", x - 0.2, -3.3, f + 3.6, x - 0.1, 3.3, f + 7.6)
            for y in (-3, 3):
                g.rod("bulb_off", (x, y, f + 1.6), (x + 0.12, y, f + 1.6), 0.5, sides=10)
    for x in (-20, 20):  # Bogies
        g.box("steel_dark", x - 5, -2.2, 0.8, x + 5, 2.2, 3.2)
        for a in (-3.2, 3.2):
            for y in (-2.4, 2.4):
                g.rod("rusty", (x + a, y - 0.3, 1.4), (x + a, y + 0.3, 1.4), 1.4, sides=14)
    k.collide(-L_, -2.6, 0, L_, 2.6, f - 0.7)
    for y in (-2, 2):
        g.rod("chrome", (-L_ + 1, y, f + 7.8), (L_ - 1, y, f + 7.8), 0.09, sides=5)
    for x in (-13.6, -4.4, 4.4, 13.6):
        g.rod("chrome", (x, 1.4, f), (x, 1.4, f + 9.2), 0.09, sides=5)
    for x in (-20, 0, 20):
        k.put("PanelLamp", x, 0, f + 9.2, 0, 0.8)
    k.light(-10 if end else 10, 0, f + 8, (0.95, 0.95, 0.85), 1, 26)
    shell.loot(k, "AmmoBox" if end else "WoodenCrate", -24, -0.6, f, 70)
    k.put("Suitcase0", 6, -0.8, f, 40)
    k.put("Backpack1", -7, 0.6, f, 140)


def build(k):
    for x, e, d in P.STAIRS:
        shaft(k.of("Metro entradas"), x, e, d)
    hall(k)
    tracks(k)
