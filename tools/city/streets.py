"""The ground of the city: roads, pavements and what is on them. The cars that were left there always leave a way of 16 studs for those who come driving."""

import math

import numpy as np

import base  # noqa: F401
import kit
import parts
import plan as P
import rooms
import shapes

STEP = 1.2  # Thickness of the pavements under the ground.
HOLES = []  # Where the ground is open: stairs of the metro, cellars. x0, y0, x1, y1. Filled by the others before build().
CLEAR = []  # Places where no car or lamp is put by itself.


def cell(x, y):
    """The name of the part of the city where a point is, for its things to be loaded with it."""
    if abs(x) <= P.X and abs(y) <= P.Y:
        return f"{int((x + P.X) // 330) + 1}{'ABCD'[min(3, int((y + P.Y) // 260))]}"
    return f"{'S' if y < -P.Y else 'N' if y > P.Y else 'E'}{int((x + 660) // 260) + 1}{'ABCDE'[int(abs(y) // 260)]}"


def slabs():
    """The blocks with their pavements: name, x0, y0, x1, y1 up to the kerb."""
    for name, (x0, y0, x1, y1) in P.BLOCKS.items():
        yield name, x0 - 10, y0 - (12 if y0 == 40 else 10), x1 + 10, y1 + (12 if y1 == -40 else 10)


def tiles(lo, hi, size=120):
    n = max(1, round((hi - lo) / size))
    return [(lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n) for i in range(n)]


def cut(a):
    return [h for h in HOLES if h[0] < a[2] and h[2] > a[0] and h[1] < a[3] and h[3] > a[1]]


def roads(k):
    blocks = [b[1:] for b in slabs()]
    for x0, x1 in tiles(-P.X, P.X):
        for y0, y1 in tiles(-P.Y, P.Y):
            q = k.of(f"Calle {int((x0 + P.X) // 330) + 1}{'ABCD'[min(3, int((y0 + P.Y) // 260))]}")
            holes = [(max(x0, a), max(y0, b), min(x1, c), min(y1, d)) for a, b, c, d in blocks if a < x1 and c > x0 and b < y1 and d > y0]
            parts.plate(q, "road", x0, y0, x1, y1, -2, 0, holes + cut((x0, y0, x1, y1)))


def pavements(k):
    for name, x0, y0, x1, y1 in slabs():
        q = k.of(f"Manzana {name}")
        for a, c in tiles(x0, x1, 130):
            for b, d in tiles(y0, y1, 130):
                box = (a, b, c, d)
                ring = (x0 + 22, y0 + 22, x1 - 22, y1 - 22)
                holes = cut(box)
                inner = (max(a, ring[0]), max(b, ring[1]), min(c, ring[2]), min(d, ring[3]))
                if inner[0] < inner[2] and inner[1] < inner[3]:
                    parts.plate(q, "lot", *inner, -2, P.KERB, holes)
                    holes = [*holes, inner]
                parts.plate(q, "pavement", a, b, c, d, -2, P.KERB, holes)
        g = q.ghost()
        for a, b, c, d in ((x0 - 0.7, y0 - 0.7, x1 + 0.7, y0), (x0 - 0.7, y1, x1 + 0.7, y1 + 0.7), (x0 - 0.7, y0, x0, y1), (x1, y0, x1 + 0.7, y1)):
            if abs((a + c) / 2) < P.X - 1 or c - a > 2:
                g.box("kerb", max(a, -P.X), max(b, -P.Y), -0.5, min(c, P.X), min(d, P.Y), P.KERB + 0.04)
        rng = np.random.default_rng(len(name) * 7 + int(abs(x0 + y0)))
        for _ in range(int((x1 - x0) * (y1 - y0) / 6500)):  # Weeds between the slabs
            x, y = rng.uniform(x0 + 1, x1 - 1), rng.uniform(y0 + 1, y1 - 1)
            weed(q.to(0, 0, P.KERB), rng, x, y)


def weed(k, rng, x, y, n=6):
    g = k.ghost()
    for _ in range(n):
        a, b = x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8)
        g.rod("weed", (a, b, 0), (a + rng.uniform(-0.5, 0.5), b + rng.uniform(-0.5, 0.5), rng.uniform(0.7, 2.0)), 0.13, 0.01, 3, caps=False)


def crossings(streets=None):
    """Where the streets cross: x, y, half in x, half in y."""
    out = []
    streets = streets or P.STREETS
    for n1, (a1, at1, f1, t1, m1) in streets.items():
        for n2, (a2, at2, f2, t2, m2) in streets.items():
            if a1 == "x" and a2 == "y" and f1 <= at2 <= t1 and f2 - 1 <= at1 <= t2 + 1:
                out.append((at2, at1, m2[0], m1[0], n2, n1, f2, t2))
    return out


def marks(k, streets=None):
    cross = crossings(streets)
    for name, (axis, at, a, b, (half, _)) in (streets or P.STREETS).items():
        gaps = sorted((x if axis == "x" else y, hx if axis == "x" else hy) for x, y, hx, hy, n2, n1, *_ in cross if name in (n1, n2))
        runs, t = [], a
        for c, h in gaps:
            if c - h - 13 > t:
                runs.append((t, c - h - 13, True))
            t = c + h + 13
        if b > t:
            runs.append((t, b, False))
        for s, e, _ in runs:
            for u, v in tiles(s, e, 200):
                q = k.of("Calle marcas " + name)
                pt = lambda along, off: (along, at + off) if axis == "x" else (at + off, along)
                if half > 20:
                    for off in (-0.7, 0.7):
                        parts.line(q, "line_yellow", pt(u, off), pt(v, off), 0.45, 0.02)
                    for off in (-14, 14):
                        parts.dashed(q, "line_white", pt(u, off), pt(v, off), 0.5, 8, 14, 0.02)
                else:
                    parts.dashed(q, "line_yellow", pt(u, 0), pt(v, 0), 0.5, 8, 12, 0.02)
    for x, y, hx, hy, n2, n1, f2, t2 in cross:  # Zebra crossings at each side that has a street
        q = k.of("Calle marcas " + n1).to(0, 0, 0.02).ghost()
        for s in (-1, 1):
            if abs(x + s * (hx + 8)) < P.X or streets and streets[n1][2] < x + s * (hx + 8) < streets[n1][3]:
                for i in range(int(hy * 2 / 5)):
                    v = y - hy + 2.5 + i * 5
                    q.box("line_white", x + s * (hx + 3), v - 1.2, 0, x + s * (hx + 9), v + 1.2, 0.05)
            if f2 - 1 <= y + s * (hy + 8) <= t2 + 1:
                for i in range(int(hx * 2 / 5)):
                    v = x - hx + 2.5 + i * 5
                    q.box("line_white", v - 1.2, y + s * (hy + 3), 0, v + 1.2, y + s * (hy + 9), 0.05)


def way(name, t, streets=None):
    """The middle of the free way, across the street, at each point of it."""
    axis, at, a, b, (half, _) = (streets or P.STREETS)[name]
    s = sum(map(ord, name))
    return (half - 12) * math.sin(t / 95 + s) * (0.85 if half > 20 else 0.5)


def free(x, y, r=0):
    return not any(a - r < x < c + r and b - r < y < d + r for a, b, c, d in [*CLEAR, *HOLES])


CARS = ("Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0", "Taxi", "Car1", "Wagon0")


def cars(k, streets=None, seed=77, often=0.42):
    """Left where they stopped: at the kerbs in line, and in the lanes crossed."""
    import vehicles
    rng = np.random.default_rng(seed)
    burnt = {}
    for n in ("Car0", "Wagon1", "Pickup0", "Bus1"):
        burnt[n] = vehicles.charred(k.store, n)
    cross = crossings(streets)
    for name, (axis, at, a, b, (half, _)) in (streets or P.STREETS).items():
        t = a + 16
        taken = [(x if axis == "x" else y, (hx if axis == "x" else hy) + 12) for x, y, hx, hy, n2, n1, *_ in cross if name in (n1, n2)]
        while t < b - 16:
            t += rng.uniform(13, 26)
            if any(abs(t - c) < h for c, h in taken):
                continue
            middle = way(name, t, streets)
            for side in (-1, 1):
                off, turn = side * (half - 5.2), rng.normal(0, 3)
                if rng.random() < often and abs(off - middle) > 13.5:
                    car(k, rng, burnt, axis, at, t, off, (0 if side > 0 else 180) + turn)
            for lane in ((-14, 0, 14) if half > 20 else ()):
                off = lane + rng.uniform(-3, 3)
                if rng.random() < 0.3 and abs(off - middle) > 17.5 and abs(off) < half - 14:
                    car(k, rng, burnt, axis, at, t, off, (0 if lane > 0 else 180) + rng.normal(0, 28))


def car(k, rng, burnt, axis, at, t, off, yaw):
    x, y = (t, at + off) if axis == "x" else (at + off, t)
    if not free(x, y, 9):
        return
    if axis == "x":
        yaw += 90
    q = k.of(f"Coches {cell(x, y)}")
    name = CARS[rng.integers(len(CARS))]
    if rng.random() < 0.22:
        name = list(burnt.values())[rng.integers(3)]
        shapes.soot(q, x, y, 9, 0.03, seed=int(abs(x)))
    q.put(name, x, y, 0.02, yaw)


def furniture(k):
    """Lamps, palms, trees, hydrants, bins, boxes of newspapers, stops of the bus and traffic lights."""
    rng = np.random.default_rng(5)
    cross = crossings()
    z = P.KERB
    for name, (axis, at, a, b, (half, line)) in P.STREETS.items():
        big = half > 20
        for side in (-1, 1):
            off = half + 3.2
            i, t = 0, a + 14
            while t < b - 8:
                x, y = (t, at + side * off) if axis == "x" else (at + side * off, t)
                hit = any(abs(x - cx) < hx + 13 and abs(y - cy) < hy + 13 for cx, cy, hx, hy, *_ in cross)
                if not hit and abs(x) < P.X - 4 and abs(y) < P.Y - 4 and free(x, y, 3):
                    q = k.of(f"Acera {cell(x, y)}").to(0, 0, z)
                    yaw = (0 if side < 0 else 180) if axis == "x" else (-90 if side < 0 else 90)
                    kind = i % (6 if big else 5)
                    if kind == 0:
                        q.put("LampPost", x, y, 0, yaw)
                    elif kind in (1, 3, 5) and big or kind == 2 and name in ("Palm Drive", "Sunset Row"):
                        q.put(f"Palm{rng.choice([0, 0, 1, 1, 2])}", x, y, 0, rng.uniform(0, 360))
                        q.ghost().box("soil", x - 1.9, y - 1.9, 0, x + 1.9, y + 1.9, 0.05)
                    elif kind in (2, 3):
                        q.put("StreetTree", x, y, 0, rng.uniform(0, 360))
                        q.ghost().box("soil", x - 1.9, y - 1.9, 0, x + 1.9, y + 1.9, 0.05)
                    elif rng.random() < 0.75:
                        q.put(("Hydrant", "TrashBin", "Newsstand", "TrashBin")[rng.integers(4)], x, y, 0, yaw)
                i += 1
                t += 17
    for x, y, hx, hy, n2, n1, f2, t2 in cross:  # Traffic lights and the names of the streets
        for i, (sx, sy) in enumerate(((1, 1), (-1, -1), (1, -1), (-1, 1))):
            px, py = x + sx * (hx + 2.6), y + sy * (hy + 2.6)
            if abs(px) > P.X or abs(py) > P.Y or not free(px, py, 2) or (abs(y) == 350 and not f2 - 1 <= y + sy * (hy + 8) <= t2 + 1 and abs(y + sy * 60) < 340):
                continue
            q = k.of("Semáforos").to(px, py, z)
            if i < 2:
                yaw = {(1, 1): 0, (-1, -1): 180}[(sx, sy)]
                q.put("TrafficLight", 0, 0, 0, yaw + (rng.normal(0, 4)))
            else:
                q.ghost().rod("steel_grey", (0, 0, 0), (0, 0, 11), 0.2, sides=6)
            for words, turn, up in ((n1, 0, 10.4), (n2, 90, 9.2)):
                s = q.to(0, 0, up, turn).ghost()
                w = len(words) * 0.62 + 1
                s.box("sign_green", -w / 2, -0.08, -0.55, w / 2, 0.08, 0.55)
                s.text("paint_white", words, 0, -0.08, -0.32, 0.85, deep=0.03)
                s.text("paint_white", words, 0, 0.08, -0.32, 0.85, 180, deep=0.03)
    for x, y, a in ((-150, 34, 180), (150, -34, 0), (-24, 180, 90), (24, -190, -90), (-300, 355 + 19, 0) if False else (420, 34, 180)):
        if free(x, y, 6):
            k.of("Acera paradas").put("BusStop", x, y, z, a)


def damage(k, streets=None, seed=8):
    """Holes, patches, cracks and what fell in the roads."""
    rng = np.random.default_rng(seed)
    for name, (axis, at, a, b, (half, _)) in (streets or P.STREETS).items():
        for i in range(int((b - a) / 42)):
            t, off = rng.uniform(a + 8, b - 8), rng.uniform(-half + 6, half - 6)
            x, y = (t, at + off) if axis == "x" else (at + off, t)
            if not free(x, y, 6):
                continue
            q = k.of(f"Calle {cell(x, y)}").ghost()
            shapes.disc(q, ("road_bad", "road_new", "road_bad", "soil")[i % 4], x, y, rng.uniform(3, 9), 0.015 + 0.002 * (i % 4), i, 0.5, 22, rng.uniform(0.5, 1.6))
            if i % 5 == 0:
                for _ in range(6):
                    shapes.chunk(q, rng, ("rubble", "core")[i % 2], x + rng.uniform(-5, 5), y + rng.uniform(-5, 5), 0, rng.uniform(0.5, 1.8))
        rooms.litter(k.of("Calle marcas " + name), rng, *((a, at - half, b, at + half) if axis == "x" else (at - half, a, at + half, b)), int((b - a) / 9), z=0.03)
    if streets:
        return
    for i in range(60):
        x, y = rng.uniform(-P.X + 9, P.X - 9), rng.choice([-14, 14, 340, -340]) + rng.uniform(-3, 3)
        if i % 3 == 0 and free(x, y, 3):
            k.of("Calle marcas Meridian Avenue").put("ManholeCover", x, y, 0.01)


def build(k):
    roads(k)
    pavements(k)
    marks(k)
    furniture(k)
    cars(k)
    damage(k)
