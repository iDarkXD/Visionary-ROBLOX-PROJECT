"""What people carry, drop and paint: bags, stretchers, what the looters left behind, and the props of rooms whose
shelves were emptied. Each is a prop of the kit, in studs."""

import math

import numpy as np

import kit
import shapes

BAGS = ("Suitcase0", "Suitcase1", "Suitcase2", "Backpack0", "Backpack1", "Duffel")


def props(store):
    if "Suitcase0" in store.props:
        return

    def new(name):
        p = kit.prop(store, name)
        return p, p.ghost()

    for i, m in enumerate(("leather_brown", "plastic_blue", "case")):  # Lying: 3 x 2, its handle to -y.
        p, g = new(f"Suitcase{i}")
        g.box(m, -1.5, -1, 0, 1.5, 1, 0.85, 0.12)
        g.box("steel_dark", -1.52, -1.02, 0.4, 1.52, 1.02, 0.46)
        for x in (-0.9, 0.9):
            g.box("brass" if not i else "steel_light", x - 0.12, -1.06, 0.3, x + 0.12, -1, 0.58)
        g.pipe("steel_dark", [(-0.4, -1, 0.43), (-0.4, -1.25, 0.43), (0.4, -1.25, 0.43), (0.4, -1, 0.43)], 0.06, 6)
    p, g = new("SuitcaseOpen")  # Its clothes were thrown out.
    g.box("leather_brown", -1.5, -1, 0, 1.5, 1, 0.42, 0.08)
    g.box("linen", -1.35, -0.85, 0.42, 1.35, 0.85, 0.44)
    g.hexa("leather_brown", [(-1.5, 1.0, 0.1), (1.5, 1.0, 0.1), (1.5, 1.2, 0.1), (-1.5, 1.2, 0.1)], [(-1.5, 1.5, 1.9), (1.5, 1.5, 1.9), (1.5, 1.75, 1.85), (-1.5, 1.75, 1.85)])
    for i, (x, y, a, m) in enumerate(((-0.6, 0.2, 10, "blue_cloth"), (0.7, -0.2, -20, "flag_red"), (0.1, 0.4, 40, "towel"), (-1.9, -1.8, 25, "ballistic_grey"), (1.3, -2.1, 70, "linen"))):
        g.to(x, y, 0.4 if i < 3 else 0.0, a).box(m, -0.6, -0.4, 0, 0.6, 0.4, 0.28 if i < 3 else 0.1, 0.1)
    for i, m in enumerate(("ballistic_black", "blue_cloth")):
        p, g = new(f"Backpack{i}")
        g.box(m, -0.75, -0.45, 0, 0.75, 0.45, 1.9, 0.25)
        g.box(m, -0.55, -0.8, 0.15, 0.55, -0.4, 1.0, 0.15)
        for x in (-0.4, 0.4):
            g.pipe("ballistic_grey", [(x, 0.42, 1.7), (x, 0.75, 1.2), (x, 0.42, 0.4)], 0.07, 5)
    p, g = new("Duffel")
    g.rod("ballistic", (-1.6, 0, 0.62), (1.6, 0, 0.62), 0.65, sides=12)
    for x in (-0.7, 0.7):
        g.rod("ballistic_black", (x - 0.07, 0, 0.62), (x + 0.07, 0, 0.62), 0.68, sides=12)
    g.pipe("ballistic_black", [(-0.7, 0, 1.28), (-0.3, 0.1, 1.6), (0.3, 0.1, 1.6), (0.7, 0, 1.28)], 0.06, 5)
    for i, m in enumerate(("paint_white", "steel_yellow")):
        p, g = new(f"HardHat{i}")
        g.ball(m, 0, 0, 0, 0.6, 14, 5, low=0, squash=0.9)
        g.lathe(m, 0, 0, [(0.58, 0), (0.78, 0.0), (0.6, 0.1)], 14)
        g.box(m, -0.08, -0.62, 0.1, 0.08, 0.62, 0.58)
    p, g = new("Stretcher")  # Of canvas, on four feet: 2.6 x 8.
    for x in (-1.2, 1.2):
        g.rod("wood_light", (x, -4.4, 0.75), (x, 4.4, 0.75), 0.12, sides=8)
        for y in (-2.6, 2.6):
            g.box("steel_dark", x - 0.12, y - 0.12, 0, x + 0.12, y + 0.12, 0.7)
    g.box("canvas", -1.2, -3.6, 0.7, 1.2, 3.6, 0.82)
    g.box("canvas_grey", -1.1, -3.4, 0.82, 1.1, 0.8, 1.05, 0.1)
    p, g = new("CotField")  # A camp bed: 3 x 7.6, high enough to look after somebody.
    for x in (-1.4, 1.4):
        g.rod("steel_light", (x, -3.8, 1.7), (x, 3.8, 1.7), 0.11, sides=8)
    for y in (-3, 0, 3):
        for s in (-1, 1):
            g.beam("steel_light", (s * 1.4, y, 0), (-s * 1.4, y, 1.65), 0.14)
    g.box("canvas", -1.4, -3.7, 1.62, 1.4, 3.7, 1.76)
    g.box("sheet", -1.25, -3.4, 1.76, 1.25, 1.6, 1.95, 0.08)
    g.box("linen", -0.9, 2.2, 1.76, 0.9, 3.4, 2.15, 0.12)
    p.collide(-1.5, -3.8, 0, 1.5, 3.8, 1.9)
    p, g = new("DripStand")
    for a in range(0, 360, 72):
        g.beam("steel_light", (0, 0, 0.3), (math.cos(math.radians(a)) * 0.8, math.sin(math.radians(a)) * 0.8, 0.06), 0.09)
    g.rod("steel_light", (0, 0, 0.3), (0, 0, 6.2), 0.07, sides=8)
    g.beam("steel_light", (-0.5, 0, 6.2), (0.5, 0, 6.2), 0.08)
    g.box("glass", 0.3, -0.1, 5.1, 0.7, 0.1, 6.15, 0.05)
    g.pipe("plastic_white", [(0.5, 0, 5.1), (0.4, 0.1, 3.6), (0.1, 0, 3.2)], 0.03, 5)
    p, g = new("Wheelchair")  # It looks to -y.
    for s in (-1, 1):
        for i in range(16):
            a, b = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
            g.beam("rubber", (s * 1.25, 0.4 + math.cos(a) * 1.15, 1.2 + math.sin(a) * 1.15), (s * 1.25, 0.4 + math.cos(b) * 1.15, 1.2 + math.sin(b) * 1.15), 0.12)
        for i in range(4):
            a = math.pi * i / 4
            g.beam("steel_light", (s * 1.25, 0.4 - math.cos(a) * 1.1, 1.2 - math.sin(a) * 1.1), (s * 1.25, 0.4 + math.cos(a) * 1.1, 1.2 + math.sin(a) * 1.1), 0.05)
        g.rod("rubber", (s * 1.0 - 0.08, -1.5, 0.35), (s * 1.0 + 0.08, -1.5, 0.35), 0.35, sides=10)
        g.pipe("steel_light", [(s * 1.05, -1.5, 0.5), (s * 1.05, -1.2, 1.9), (s * 1.05, 1.0, 1.9), (s * 1.05, 1.2, 4.0), (s * 1.05, 1.7, 4.0)], 0.08, 6)
        g.box("plastic_dark", s * 1.05 - 0.15, -1.0, 2.75, s * 1.05 + 0.15, 0.9, 2.9)
        g.rod("steel_light", (s * 1.05, -0.8, 1.9), (s * 1.05, -0.8, 2.8), 0.06, sides=6)
        g.box("steel_dark", s * 0.55 - 0.4, -2.2, 0.35, s * 0.55 + 0.4, -1.5, 0.45)
    g.rod("steel_light", (-1.25, 0.4, 1.2), (1.25, 0.4, 1.2), 0.08, sides=8)
    g.box("ballistic_black", -1.0, -1.1, 1.85, 1.0, 1.0, 2.0)
    g.box("ballistic_black", -1.0, 0.95, 2.0, 1.0, 1.15, 3.9)
    p, g = new("BoxOpen")  # Of card, already looked into.
    for a, b, c, d in ((-1, -0.8, 1, -0.74), (-1, 0.74, 1, 0.8), (-1, -0.8, -0.94, 0.8), (0.94, -0.8, 1, 0.8)):
        g.box("card", a, b, 0, c, d, 1.1)
    g.box("card", -1, -0.8, 0, 1, 0.8, 0.06)
    for s in (-1, 1):
        g.hexa("card", [(-0.95, s * 0.78 - 0.03, 1.08), (0.95, s * 0.78 - 0.03, 1.08), (0.95, s * 0.78 + 0.03, 1.08), (-0.95, s * 0.78 + 0.03, 1.08)], [(-0.95, s * 1.3 - 0.03, 0.72), (0.95, s * 1.3 - 0.03, 0.72), (0.95, s * 1.3 + 0.03, 0.75), (-0.95, s * 1.3 + 0.03, 0.75)])
    p, g = new("Cans")  # Food, eaten here.
    for i, (x, y, r) in enumerate(((0, 0, 0), (0.7, 0.2, 1), (-0.5, 0.6, 0), (0.3, -0.7, 1), (-0.8, -0.4, 0))):
        if r:
            g.rod("steel_light", (x, y, 0.24), (x + 0.5, y + 0.3, 0.24), 0.24, sides=10)
        else:
            g.rod(("steel_red", "steel_light")[i % 2], (x, y, 0), (x, y, 0.62), 0.24, sides=10)
    p, g = new("Pills")  # What fell from a cabinet of medicines.
    rng = np.random.default_rng(8)
    for i in range(11):
        x, y, a = rng.uniform(-1.8, 1.8), rng.uniform(-1.2, 1.2), rng.uniform(0, 360)
        q = g.to(x, y, 0, a)
        if i % 3:
            q.box(("plastic_white", "plastic_blue", "plastic_orange", "card")[i % 4], -0.35, -0.22, 0, 0.35, 0.22, 0.25)
        else:
            q.rod("plastic_orange", (-0.3, 0, 0.17), (0.3, 0, 0.17), 0.17, sides=8)
    for v, m in enumerate(("shell", "ceiling_dark")):  # Pieces of a plate of the ceiling.
        p, g = new(f"Plate{v}")
        for x, y, a, w, d, h in ((0, 0, 8, 1.7, 1.5, 0.12), (1.9, 1.1, 50, 1.0, 0.8, 0.12), (-1.6, 1.5, 100, 0.7, 0.9, 0.12), (1.2, -1.8, 20, 0.6, 0.5, 0.12)):
            q = g.to(x, y, 0, a)
            q.mesh("ceiling" if not v else m, [(-w, -d, 0), (w * 0.8, -d, 0), (w, d * 0.6, 0), (-w * 0.6, d, 0), (-w, -d, h), (w * 0.8, -d, h), (w, d * 0.6, h * 2.5), (-w * 0.6, d, h)], kit.BOX)
    lockers(store)


def lockers(store):
    """Two versions of the lockers of the changing rooms, forced: some doors are open and there is little inside."""
    for v, open_ in enumerate(({0: 78, 2: 60, 3: 120}, {1: 95, 4: 40, 5: 112})):
        p = kit.prop(store, f"LockerBankOpen{v}")
        g = p.ghost()
        g.box("steel_dark", -6, -1.9, 0, 6, 0, 0.35)
        g.box("locker", -6, -0.12, 0.35, 6, 0, 8)
        g.box("locker", -6, -2, 7.9, 6, 0, 8)
        g.box("locker", -6, -2, 0.35, 6, 0, 0.45)
        for i in range(7):
            x = max(-6, min(5.9, -6.05 + i * 2))
            g.box("locker", x, -2, 0.35, x + 0.1, 0, 8)
        for i in range(6):
            x = -6 + i * 2
            q = g.to(x + 0.07, -2.0, 0, -open_.get(i, 0))
            q.box("locker", 0, -0.1, 0.5, 1.86, 0, 7.85)
            for z in (6.9, 7.15, 7.4, 1.0, 1.25):
                q.box("steel_dark", 0.43, -0.13, z, 1.43, -0.08, z + 0.1)
            q.box("alloy", 1.43, -0.25, 3.9, 1.63, -0.1, 4.6)
            if i not in open_:
                q.box("steel_yellow", 0.58, -0.13, 6.2, 1.28, -0.09, 6.5)
                continue
            g.box("steel_dark", x + 0.1, -1.8, 6.4, x + 1.9, 0, 6.5)
            g.rod("steel_light", (x + 0.1, -1, 6.0), (x + 1.9, -1, 6.0), 0.05, sides=6)
            if (i + v) % 2 == 0:  # Something that nobody wanted.
                g.box("ballistic_grey", x + 0.4, -1.6, 3.0, x + 0.8, -0.5, 6.0, 0.1)
                g.box("leather", x + 1.0, -1.6, 0.45, x + 1.4, -0.5, 0.9, 0.08)
        g.prism("locker", [(-2.05, 8), (0, 8), (0, 8.7)], "x", -6, 6)
        p.collide(-6, -2.1, 0, 6, 0, 8.4)


def emptied(store, name, big, keep=0.25, seed=1, drop=(), stay=lambda lo, hi, mat: False):
    """The same shelf after the looters: its things are the solids no longer than big; those that touch each other go together."""
    new = f"{name} saqueado {seed}"
    if new in store.props:
        return new
    old = store.props[name]
    flat = [(m, i, w.min(0), w.max(0)) for m, g in old["solids"].items() for i, (_, w, _, _) in enumerate(g)]
    things = [t for t in flat if (t[3] - t[2]).max() <= big and not stay(t[2], t[3], t[0])]
    who = shapes.groups(np.array([t[2] for t in things]), np.array([t[3] for t in things]), 0.015)
    rng = np.random.default_rng(seed + 50)
    gone = {w for w in dict.fromkeys(who.tolist()) if rng.random() > keep}
    out = {(t[0], t[1]) for t, w in zip(things, who) if w in gone}
    solids = {m: [q for i, q in enumerate(g) if (m, i) not in out] for m, g in old["solids"].items() if m not in drop}
    store.props[new] = {**old, "solids": {m: g for m, g in solids.items() if g}}
    return new


def eye(k, x, z, r, mat="paint_red", y=-0.05):
    """The sign of the Visionaries, painted by hand on a wall that is at +y: an eye with rays."""
    g = k.ghost()
    n = 18

    def stroke(pts, w):
        a = np.array(pts, float)
        t = np.gradient(a, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        side = np.c_[-t[:, 1], t[:, 0]] * (w * (0.7 + 0.3 * np.sin(np.arange(len(a)) * 1.7)))[:, None]
        q = np.vstack([a - side, a + side])
        m = len(a)
        g.mesh(mat, [(x + u, y, z + v) for u, v in q], [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)])

    for s in (-1, 1):
        stroke([(-r + 2 * r * i / n, s * r * 0.62 * math.sin(math.pi * i / n)) for i in range(n + 1)], r * 0.05)
    stroke([(math.cos(a) * r * 0.36, math.sin(a) * r * 0.36) for a in np.linspace(0, 2 * math.pi, 20)], r * 0.05)
    pts = [(math.cos(a) * r * 0.17, math.sin(a) * r * 0.17) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    g.mesh(mat, [(x + u, y, z + v) for u, v in pts], [tuple(range(12))])
    for i in range(7):
        a = math.radians(30 + i * 20)
        stroke([(math.cos(a) * r * q, math.sin(a) * r * q) for q in (0.86, 1.0, 1.2)], r * 0.04)
    for i, u in enumerate((-0.45, -0.1, 0.38)):  # The paint ran down.
        g.mesh(mat, [(x + (u - 0.025) * r, y, z - r * 0.5), (x + u * r, y, z - r * (0.95 + 0.2 * i)), (x + (u + 0.025) * r, y, z - r * 0.5)], [(0, 1, 2)])
