"""The ground and the streets of what was added around the city: see OUTER in plan.py. Its houses are in suburbs.py and its shops in strips.py."""

import numpy as np

import base  # noqa: F401
import kit
import parts
import plan as P
import streets

Z = P.KERB


def props(store):
    if "StopSign" in store.props:
        return
    p = kit.prop(store, "StopSign").ghost()  # It looks to -y
    p.rod("steel_grey", (0, 0, 0), (0, 0, 8), 0.14, sides=6)
    out = [(1.3 * np.cos(np.pi / 8 + i * np.pi / 4), 7.4 + 1.3 * np.sin(np.pi / 8 + i * np.pi / 4)) for i in range(8)]
    p.prism("sign_red", out, "y", -0.24, -0.14)
    p.text("paint_white", "STOP", 0, -0.24, 7.05, 0.95)
    p = kit.prop(store, "MailPost")
    p.ghost().box("palm_trunk", -0.2, -0.2, 0, 0.2, 0.2, 3.2)
    p.ghost().box("steel_grey", -0.5, -1.1, 3.2, 0.5, 0.6, 4.2, 0.1)
    p.ghost().box("sign_red", 0.5, -0.2, 3.7, 0.58, 0.1, 4.8)
    p.collide(-0.4, -0.8, 0, 0.4, 0.5, 4.2)


def ground(k):
    blocks = list(P.OUTER_BLOCKS.values())
    for side, (x0, y0, x1, y1) in P.GROUNDS.items():
        for a, c in streets.tiles(x0, x1):
            for b, d in streets.tiles(y0, y1):
                q = k.of(f"Calle {streets.cell((a + c) / 2, (b + d) / 2)}")
                holes = [(max(a, e), max(b, f), min(c, g), min(d, h)) for e, f, g, h in blocks if e < c and g > a and f < d and h > b]
                parts.plate(q, "road", a, b, c, d, -2, 0, holes + streets.cut((a, b, c, d)))
    for name, (x0, y0, x1, y1) in P.OUTER_BLOCKS.items():
        q = k.of(f"Manzana {name}")
        ring = (x0 + 8, y0 + 8, x1 - 8, y1 - 8)
        for a, c in streets.tiles(x0, x1, 150):
            for b, d in streets.tiles(y0, y1, 150):
                holes = streets.cut((a, b, c, d))
                inner = (max(a, ring[0]), max(b, ring[1]), min(c, ring[2]), min(d, ring[3]))
                if inner[0] < inner[2] and inner[1] < inner[3]:
                    parts.plate(q, "lawn" if name in P.GREEN else "lot", *inner, -2, Z, holes)
                    holes = [*holes, inner]
                parts.plate(q, "pavement", a, b, c, d, -2, Z, holes)
        g = q.ghost()
        for a, b, c, d in ((x0 - 0.6, y0 - 0.6, x1 + 0.6, y0), (x0 - 0.6, y1, x1 + 0.6, y1 + 0.6), (x0 - 0.6, y0, x0, y1), (x1, y0, x1 + 0.6, y1)):
            if any(r[0] < (a + c) / 2 < r[2] and r[1] < (b + d) / 2 < r[3] for r in P.GROUNDS.values()):
                g.box("kerb", a, b, -0.5, c, d, Z + 0.04)
        rng = np.random.default_rng(int(abs(x0 * 3 + y0)))
        for _ in range(int((x1 - x0) * (y1 - y0) / 5000)):
            x, y = rng.uniform(x0 + 1, x1 - 1), rng.uniform(y0 + 1, y1 - 1)
            if streets.free(x, y, 2):
                streets.weed(q.to(0, 0, Z), rng, x, y, 8)


def near_ramp(x, y, m=P.RAMP_HALF):
    for (a, b), (c, d) in zip(P.RAMP, P.RAMP[1:]):
        t = min(1, max(0, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)))
        if (x - a - t * (c - a)) ** 2 + (y - b - t * (d - b)) ** 2 < m * m:
            return True
    return False


def furniture(k, gates):
    """Trees, lamps, poles with their wires, bins, stops. gates: ways of the garages and of the car parks, that are left free: x, y, radius."""
    rng = np.random.default_rng(15)
    cross = streets.crossings(P.OUTER)
    blocks = P.OUTER_BLOCKS.values()
    paved = lambda x, y: any(a < x < c and b < y < d for a, b, c, d in blocks)
    for name, (axis, at, a, b, (half, line)) in P.OUTER.items():
        quiet = half < 20
        for side in (-1, 1):
            off, i, t = half + 3, 0, a + 14
            while t < b - 8:
                x, y = (t, at + side * off) if axis == "x" else (at + side * off, t)
                hit = any(abs(x - cx) < hx + 12 and abs(y - cy) < hy + 12 for cx, cy, hx, hy, *_ in cross) or any(abs(x - u) < r and abs(y - v) < r for u, v, r in gates)
                if not hit and paved(x, y) and streets.free(x, y, 3) and not near_ramp(x, y):
                    q = k.of(f"Acera {streets.cell(x, y)}").to(0, 0, Z)
                    yaw = (0 if side < 0 else 180) if axis == "x" else (-90 if side < 0 else 90)
                    kind = i % 6
                    if kind == 0 and (side < 0 or not quiet):
                        q.put("LampPost", x, y, 0, yaw)
                    elif kind in (1, 3, 5) and not quiet or kind == 3 and name in ("Willow Street", "Hillcrest Road"):
                        q.put(f"Palm{rng.choice([0, 0, 1, 1, 2])}", x, y, 0, rng.uniform(0, 360))
                    elif kind in (2, 5):
                        q.put("StreetTree", x, y, 0, rng.uniform(0, 360))
                    elif rng.random() < 0.6:
                        q.put(("Hydrant", "TrashBin", "Newsstand" if not quiet else "TrashBin", "TrashBin")[rng.integers(4)], x, y, 0, yaw)
                i += 1
                t += 19
    lights = {("Southline Boulevard", "Union Street"), ("Southline Boulevard", "Eastline Avenue"), ("Meridian Avenue", "Eastline Avenue"), ("Northline Boulevard", "Union Street North"), ("Northline Boulevard", "Eastline Avenue")}
    for x, y, hx, hy, n2, n1, f2, t2 in cross:
        for i, (sx, sy) in enumerate(((1, 1), (-1, -1), (1, -1), (-1, 1))):
            px, py = x + sx * (hx + 2.4), y + sy * (hy + 2.4)
            if not paved(px, py) or not streets.free(px, py, 2):
                continue
            q = k.of(f"Acera {streets.cell(px, py)}").to(px, py, Z)
            if (n1, n2) in lights and i < 2:
                q.put("TrafficLight", 0, 0, 0, 0 if i == 0 else 180)
            elif i in (0, 1):
                q.put("StopSign", 0, 0, 0, (180 if sy > 0 else 0) + rng.normal(0, 6))
            elif i == 2:
                q.ghost().rod("steel_grey", (0, 0, 0), (0, 0, 11), 0.2, sides=6)
            else:
                continue
            if i in (0, 2) and i != 1:
                for words, turn, up in ((n1, 0, 10.4), (n2.replace(" North", ""), 90, 9.2)):
                    if i == 0 and (n1, n2) not in lights:
                        continue
                    s = q.to(0, 0, up, turn).ghost()
                    w = len(words) * 0.62 + 1
                    s.box("sign_green", -w / 2, -0.08, -0.55, w / 2, 0.08, 0.55)
                    s.text("paint_white", words, 0, -0.08, -0.32, 0.85, deep=0.03)
                    s.text("paint_white", words, 0, 0.08, -0.32, 0.85, 180, deep=0.03)


def poles(k, name, axis, at, a, b, gone=()):
    """Poles of wood along a street, with three wires that hang from one to the next. gone: numbers of the spans whose wires fell."""
    n = max(1, round((b - a) / 74))
    place = lambda i: (a + (b - a) * i / n, at) if axis == "x" else (at, a + (b - a) * i / n)
    for i in range(n + 1):
        x, y = place(i)
        q = k.of(f"Postes {streets.cell(x, y)}").to(x, y, Z, 90 if axis == "x" else 0)
        q.put("PowerPole", 0, 0)
        if i == n or i in gone:
            continue
        u, v = place(i + 1)
        g = k.of(f"Postes {streets.cell(x, y)}").to(0, 0, Z).ghost()
        for off in (-4, 2, 4):
            p, r = ((x, y + off), (u, v + off)) if axis == "x" else ((x + off, y), (u + off, v))
            last = None
            for j in range(7):
                t = j / 6
                q3 = (p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t, 34.4 - 3.4 * 4 * t * (1 - t))
                if last:
                    g.rod("rubber", last, q3, 0.07, sides=4, caps=False)
                last = q3


def build(k, gates=()):
    props(k.store)
    ground(k)
    streets.marks(k, P.OUTER)
    furniture(k, gates)
    streets.cars(k, P.OUTER, 78, 0.22)
    streets.damage(k, P.OUTER, 9)
    for name, axis, at, a, b, gone in (("Willow", "x", -757, -640, -330, (2,)), ("Laurel", "x", -905, -600, -40, (4,)), ("Canyon", "x", -1163, -640, 100, (3, 6)), ("Hillside", "y", 1023, -1120, -580, (3,)), ("Hillcrest", "x", 765, -300, -30, ())):
        poles(k, name, axis, at, a, b, gone)
