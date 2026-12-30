"""The trains of the metro: one can go in, through them, and out at the other side."""

import kit

HALF = 31.0  # Half of the length of a car.
WIDE = 5.6
FLOOR = 3.4  # Level with the walkway of the tunnel and the platforms.
DOORS = (-20.0, 0.0, 20.0)


def car(store, name, skin="train_blue", band="train_cream", head=False, open_doors=((1, 0), (0, 1), (1, 1)), dark="steel_dark"):
    """Along y, its front at -y. open_doors: for the door of each place, whether it is open at the left (-x) and at the right."""
    p = kit.prop(store, name)
    g = p.ghost()
    L, W = HALF, WIDE
    p.box(dark, -W + 0.2, -L, 2.5, W - 0.2, L, FLOOR - 0.12)
    g.box("lino_dark", -W + 0.35, -L + 0.3, FLOOR - 0.12, W - 0.35, L - 0.3, FLOOR)
    p.collide(-W, -L, 2.5, W, L, FLOOR)
    # Roof
    g.prism("steel_grey", [(-W, 12.6), (W, 12.6), (W - 0.7, 13.5), (W - 2.4, 14.0), (-W + 2.4, 14.0), (-W + 0.7, 13.5)], "y", -L, L)
    p.collide(-W, -L, 12.6, W, L, 14)
    for y in (-18, 0, 18):
        g.box("steel_dark", -2.2, y - 4, 13.95, 2.2, y + 4, 14.6, 0.2)
    g.box("ceiling_old", -W + 0.4, -L + 0.4, 12.45, W - 0.4, L - 0.4, 12.6)
    for x in (-1.9, 1.9):
        g.box("radome_old", x - 0.35, -L + 3, 12.3, x + 0.35, L - 3, 12.45)
    # Sides
    for s in (-1, 1):
        x0, x1 = sorted((s * W, s * (W - 0.35)))
        edges = [-L] + [e for d in DOORS for e in (d - 2.4, d + 2.4)] + [L]
        for i in range(0, len(edges), 2):
            a, b = edges[i], edges[i + 1]
            g.box(skin, x0, a, 2.3, x1, b, 6.6)
            g.box(band, x0, a, 6.6, x1, b, 7.2)
            g.box(skin, x0, a, 10.8, x1, b, 12.6)
            n = 1 if b - a < 9 else 2
            pillar = 1.0
            wide = (b - a - pillar * (n + 1)) / n
            for j in range(n + 1):
                y = a + j * (wide + pillar)
                g.box(skin, x0, y, 7.2, x1, y + pillar, 10.8)
            for j in range(n):
                y = a + pillar + j * (wide + pillar)
                g.box("glass_dirty" if (i + j + s) % 3 else "glass_dark", x0 + 0.12, y, 7.2, x1 - 0.12, y + wide, 10.8)
            p.collide(x0, a, 2.3, x1, b, 12.6)
            # Seats along it
            if b - a > 9:
                q0, q1 = sorted((s * (W - 0.4), s * (W - 2.3)))
                g.box("goods_blue", q0, a + 1.4, FLOOR + 1.35, q1, b - 1.4, FLOOR + 1.75, 0.1)
                r0, r1 = sorted((s * (W - 0.36), s * (W - 0.75)))
                g.box("goods_blue", r0, a + 1.4, FLOOR + 1.75, r1, b - 1.4, FLOOR + 3.6, 0.1)
                g.box(dark, min(s * (W - 0.5), s * (W - 1.9)), a + 1.8, FLOOR, max(s * (W - 0.5), s * (W - 1.9)), b - 1.8, FLOOR + 1.35)
                p.collide(q0, a + 1.4, FLOOR, q1, b - 1.4, FLOOR + 1.75)
            for y in (a + 1.0, b - 1.0):
                g.rod("alloy", (s * (W - 2.5), y, FLOOR), (s * (W - 2.5), y, 12.45), 0.13, sides=6)
        for d, state in zip(DOORS, open_doors):
            g.box(skin, x0, d - 2.4, 11.6, x1, d + 2.4, 12.6)
            is_open = state[0 if s < 0 else 1]
            for e in (-1, 1):
                m = d + e * (1.2 + (2.1 if is_open else 0))
                q0, q1 = sorted((s * (W - 0.02), s * (W + 0.14))) if is_open else (x0 + 0.08, x1 - 0.08)
                g.box(band, q0, m - 1.2, 2.6, q1, m + 1.2, 7.2)
                g.box("glass_dark", q0 + 0.03, m - 0.85, 7.2, q1 - 0.03, m + 0.85, 10.6)
                for t in (-1.2, 0.85):
                    g.box(band, q0, m + t, 7.2, q1, m + t + 0.35, 10.6)
                g.box(band, q0, m - 1.2, 10.6, q1, m + 1.2, 11.6)
            if not is_open:
                p.collide(x0, d - 2.4, 2.6, x1, d + 2.4, 11.6)
    # Ends, with the way through to the next one
    for e in (-1, 1):
        y0, y1 = sorted((e * L, e * (L - 0.35)))
        for x0, x1 in ((-W + 0.35, -1.7), (1.7, W - 0.35)):
            g.box(skin, x0, y0, 2.3, x1, y1, 7.0)
            g.box("glass_dark", x0 + 0.5, y0 + 0.1, 7.0, x1 - 0.5, y1 - 0.1, 10.8)
            for a, b in ((x0, x0 + 0.5), (x1 - 0.5, x1)):
                g.box(skin, a, y0, 7.0, b, y1, 10.8)
            g.box(skin, x0, y0, 10.8, x1, y1, 12.6)
            p.collide(x0, y0, 2.3, x1, y1, 12.6)
        g.box(skin, -1.7, y0, 10.8, 1.7, y1, 12.6)
        g.box(dark, -1.9, min(e * L, e * (L + 1.5)), FLOOR - 0.4, 1.9, max(e * L, e * (L + 1.5)), FLOOR - 0.05)
        p.collide(-1.9, min(e * L, e * (L + 1.5)), FLOOR - 0.6, 1.9, max(e * L, e * (L + 1.5)), FLOOR - 0.05)
    if head:  # The one that drives: lamps, its number and its cabin.
        for x in (-3.6, 3.6):
            g.box(dark, x - 1.0, -L - 0.2, 4.6, x + 1.0, -L, 5.6, 0.1)
            g.rod("radome_old", (x, -L - 0.3, 5.1), (x, -L - 0.15, 5.1), 0.36, sides=10)
        g.box("sign_black", -1.7, -L - 0.16, 11.0, 1.7, -L, 12.1)
        g.text("sign_orange", "VEGAS", 0, -L - 0.16, 11.3, 0.75)
        g.box(dark, -W + 0.6, -L - 0.9, 2.0, W - 0.6, -L, 3.0, 0.2)
        for x0, x1 in ((-W + 0.4, -1.8), (1.8, W - 0.4)):
            g.box(band, x0, -L + 5, FLOOR, x1, -L + 5.25, 12.4)
            p.collide(x0, -L + 5, FLOOR, x1, -L + 5.25, 12.4)
        g.box("rack_grey", 1.8, -L + 0.5, FLOOR, W - 0.5, -L + 2.3, FLOOR + 3.1, 0.15)
        g.box("faceplate_dark", 2.0, -L + 0.8, FLOOR + 3.1, W - 0.7, -L + 2.2, FLOOR + 3.2)
        g.rod("steel_red", (3.6, -L + 1.6, FLOOR + 3.2), (3.4, -L + 1.9, FLOOR + 4.0), 0.12, sides=6)
    # What carries it
    for y in (-L + 9, L - 9):
        g.box(dark, -3.6, y - 5, 1.1, 3.6, y + 5, 2.5, 0.2)
        for a in (-3.3, 3.3):
            for x in (-2.6, 2.6):
                g.rod("rail_steel", (x - 0.45, y + a, 1.4), (x + 0.45, y + a, 1.4), 1.4, sides=14)
    g.box(dark, -3.4, -8, 0.9, 3.4, 8, 2.5, 0.2)


def flatcar(store):
    """Of those who repaired the line: with a lamp, reels and tools."""
    p = kit.prop(store, "MetroFlat")
    g = p.ghost()
    p.box("steel_yellow", -5, -17, 2.4, 5, 17, 3.2, 0.1)
    g.box("plank", -4.8, -16.8, 3.2, 4.8, 16.8, 3.3)
    for y in (-11, 11):
        for a in (-2.6, 2.6):
            for x in (-2.6, 2.6):
                g.rod("rail_steel", (x - 0.4, y + a, 1.2), (x + 0.4, y + a, 1.2), 1.2, sides=12)
        g.box("steel_dark", -3.2, y - 4, 1.0, 3.2, y + 4, 2.4)
    p.box("steel_yellow", -4.6, 9, 3.3, 4.6, 16, 6.4, 0.3)  # Its cabin
    g.box("glass_dark", -4.4, 9.1, 6.4, 4.4, 15.8, 10.2)
    for x in (-4.6, 4.2):
        for y in (9, 15.6):
            g.box("steel_yellow", x, y, 6.4, x + 0.4, y + 0.4, 10.2)
    p.box("steel_yellow", -4.8, 8.8, 10.2, 4.8, 16.2, 10.6, 0.1)
    p.collide(-4.6, 9, 6.4, 4.6, 16, 10.2)
    for y in (-13, -7.5):
        g.rod("plank", (-2.6, y, 5.7), (-2.3, y, 5.7), 2.4, sides=14)
        g.rod("plank", (2.3, y, 5.7), (2.6, y, 5.7), 2.4, sides=14)
        g.rod("cable", (-2.3, y, 5.7), (2.3, y, 5.7), 1.7, sides=14)
        p.collide(-2.6, y - 2.2, 3.3, 2.6, y + 2.2, 8)
    p.box("steel_yellow", -2.4, -1, 3.3, 2.4, 6, 6.2, 0.2)
    g.box("steel_dark", -2.5, 0.4, 4.0, 2.5, 4.6, 5.6)


def props(store):
    if "MetroCar0" in store.props:
        return
    car(store, "MetroCar0", open_doors=((1, 0), (0, 1), (0, 0)))
    car(store, "MetroCar1", open_doors=((0, 1), (1, 1), (1, 0)))
    car(store, "MetroHead", head=True, open_doors=((0, 1), (1, 0), (0, 0)))
    car(store, "MetroRust", "train_rust", "train_rust", open_doors=((1, 1), (0, 0), (1, 1)))
    car(store, "MetroBurnt", "car_burnt", "burnt_dark", open_doors=((1, 1), (1, 1), (1, 1)))
    flatcar(store)
