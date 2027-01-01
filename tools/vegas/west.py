"""The streets of the west: what was a valley between the city and the mountains, filled and held by a wall. Built by streets.py."""

import math

import numpy as np

import parts
import plan as P
import shapes
import shell
from streets import SR, pave, strips

LANE, S = P.LANE, P.SMALL
X0, Y0, X1, Y1 = P.WEST
ROADS = (P.CREST, -P.RIM_Y, P.SAGE, P.FAR_Y)  # Along x


def ground(k):
    r, s, w = k.of("Calles del oeste"), k.of("Calles del oeste"), k.of("Aceras del oeste")
    for a, b in strips(Y0, Y1, 145):
        pave(r, "road", P.MIRAGE - SR, a, P.MIRAGE + SR, b, -0.6, 0)
        pave(s, "road_new", P.EDGE - LANE, a, P.EDGE + LANE, b, -0.6, 0)
        pave(s, "road", P.CORRAL - LANE, a, P.CORRAL + LANE, b, -0.6, 0)
    cols = ((P.EDGE + LANE, P.MIRAGE - SR), (P.MIRAGE + SR, P.CORRAL - LANE))
    for y in ROADS:
        for x0, x1 in cols:
            for a, b in strips(x0, x1, 125):
                pave(s, "road_new" if y in (P.CREST, P.FAR_Y) else "road", a, y - LANE, b, y + LANE, -0.6, 0)
    edge = P.CORRAL + LANE  # What is between the old city and the new one
    for y0, y1 in ((-262, Y1), (-453, -286), (-644, -477)):
        pave(w, "sidewalk", edge, y0, edge + S, y1, -0.6, P.KERB)
        pave(k.of("Suelo nuevo"), "sand", edge + S, y0, -504, y1, -0.6, -0.05)
    for y in ROADS[1:]:
        pave(s, "road_new", edge, y - LANE, -504, y + LANE, -0.6, 0)
    for (x0, x1) in P.COLUMNS.values():
        for (y0, y1) in P.ROWS.values():
            for a, b in strips(x0 - S, x1 + S, 125):
                pave(w, "sidewalk", a, y1, b, y1 + S, -0.6, P.KERB)
                pave(w, "sidewalk", a, y0 - S, b, y0, -0.6, P.KERB)
            pave(w, "sidewalk", x0 - S, y0, x0, y1, -0.6, P.KERB)
            pave(w, "sidewalk", x1, y0, x1 + S, y1, -0.6, P.KERB)


def foot(table, t):
    return float(np.interp(t, *zip(*sorted(table))))


def walls(k):
    """What holds the ground: concrete by panels, with buttresses, a walkway that runs half way down and what the water left on it."""
    k = k.of("Muro de contención")
    rng = np.random.default_rng(71)
    bx, by, yaw, _ = P.BRIDGE
    for table, run, at in ((P.NORTH_FOOT, (X0, -520), lambda t: k.to(t, Y1, 0, 180)), (P.WEST_FOOT, (-410, Y1), lambda t: k.to(X0, t, 0, -90))):
        north = table is P.NORTH_FOOT
        n = round((run[1] - run[0]) / 20)
        step = (run[1] - run[0]) / n
        for i in range(n):
            a, b = run[0] + i * step, run[0] + (i + 1) * step
            f = at(b).to(0, 0.02 * (i % 2))  # x goes along the wall; its outer side is -y
            deep = -max(4, -min(foot(table, a), foot(table, b)) + 3)
            f.box(("wall_old", "wall", "core")[int(rng.integers(3))], 0, -3, max(deep, -60), step, 0.5, -0.6)
            if deep < -60:
                f.box("core" if i % 3 else "wall_old", 0, -3.6, deep, step, 0.5, -60)
                f.ghost().box("coping", 0, -4.0, -61, step, -3, -60)
            f.ghost().box("steel_dark", step / 2 - 0.12, -3.05, max(deep, -60), step / 2 + 0.12, -2.95, -0.6)
            if i % 2 == 0 and deep < -12:
                top = -5
                f.ghost().prism("wall_dark", [(-3, top), (-3 - (top - deep) * 0.12, deep), (-3, deep)], "x", -1.6, 1.6)
                f.collide(-1.6, -3 - (top - deep) * 0.06, deep, 1.6, -3, top)
            if deep < -14 and i % 3 == 1:  # A drain, and its stain
                f.ghost().rod("steel_dark", (step / 2, -4.2, -9), (step / 2, -2.8, -9), 1.0, sides=10)
                shapes.stain(f.to(0, -3.06), "grime", step / 2, -9 - 9, 2.4, 9, i)
            if (bx - 20 < b and north) or (not north and b > -128):  # The bridge goes out by the corner
                if north and a < -1308 or not north:
                    continue
            f.box("coping", 0, -3, -0.6, step, -1.4, 3.2)
            f.ghost().box("steel_dark", 0, -2.5, 4.2, step, -2.0, 4.5)
            for q in (0.3, step - 0.3):
                f.ghost().box("steel_dark", q - 0.2, -2.4, 3.2, q + 0.2, -2.0, 4.4)


def paint(k):
    h = k.of("Calles del oeste").ghost()
    for x, w in ((P.EDGE, 0.5), (P.CORRAL, 0.5), (P.MIRAGE, 0.6)):
        for y0, y1 in ((-640, -482), (-449, -290), (-258, -120)):
            parts.dashed(h, "paint_amber", (x, y0), (x, y1), w, 9, 13 if x != P.MIRAGE else 9, 0.03)
    for y in ROADS:
        for x0, x1 in ((-1310, -952), (-908, -552)):
            for a, b in strips(x0, x1, 180):
                parts.dashed(h, "paint_amber", (a, y), (b, y), 0.5, 9, 13, 0.03)
    rng = np.random.default_rng(19)
    for y, e in ((-286, -1), (-262, 1), (-477, -1), (-453, 1)):  # Crossings of Mirage Street
        for i in range(6):
            if rng.random() < 0.85:
                x = P.MIRAGE - 13.5 + i * 5
                h.box("paint_amber", x, y + e * 1 - 2, 0, x + 1.8, y + e * 1 + 2, 0.03)


def furniture(k):
    k = k.of("Aceras del oeste")
    n = 0
    lamp = lambda x, y, yaw: k.put("LamppostOn" if n % 4 == 0 else "Lamppost", x, y, P.KERB, yaw)
    for (y0, y1) in P.ROWS.values():
        for t in (0.12, 0.5, 0.88):
            y = y0 + (y1 - y0) * t
            for x in (P.MIRAGE - SR - 1.8, P.MIRAGE + SR + 1.8):
                lamp(x, y + (6 if x < P.MIRAGE else 0), 0)
                n += 1
            lamp(P.EDGE + LANE + 1.8, y, 0)
            lamp(P.CORRAL - LANE - 1.8, y + 9, 0)
            n += 1
    for (x0, x1) in P.COLUMNS.values():
        for i in range(6):
            x = x0 + (x1 - x0) * (i + 0.5) / 6
            for y in (P.CREST - LANE - 1.8, -P.RIM_Y + LANE + 1.8, P.SAGE + LANE + 1.8, P.FAR_Y + LANE + 1.8):
                lamp(x + (14 if y > -200 else 0), y, 90)
                n += 1
    for x, y, yaw, name in ((-948.6, -190, 90, "PlazaBench"), (-948.4, -378, 90, "NewsBoxes"), (-911.6, -340, -90, "PlazaBench"), (-911.5, -350, -90, "PhoneBox"), (-912, -560, -90, "PlazaBench"), (-948.6, -590, 90, "NewsBoxes"),
                            (-700, -288.6, 0, "Hydrant"), (-1100, -479.4, 0, "Hydrant"), (-760, -451, 180, "PlazaBench"), (-620, -479.6, 0, "NewsBoxes")):
        k.put(name, x, y, P.KERB, yaw)
    for x, y, a, b in ((-948.4, -259.6, "MIRAGE ST", "COMET LANE"), (-948.4, -450.6, "MIRAGE ST", "SAGE LANE"), (-911.6, -641.6, "MIRAGE ST", "RIM LANE"), (-550.6, -450.6, "CORRAL ST", "SAGE LANE"), (-1313.6, -118.6, "CREST LANE", "MESA FIELD")):
        s = k.to(x, y, P.KERB)
        s.rod("steel_dark", (0, 0, 0), (0, 0, 11), 0.18, sides=6)
        for yaw, z, words in ((90, 10, a), (0, 8.4, b)):
            f = s.to(0, 0, z, yaw).ghost()
            f.box("enamel_teal", -3.6, -0.1, 0, 3.6, 0.1, 1.4)
            f.text("paint_white", words, 0, -0.11, 0.35, 0.95)
            f.to(0, 0, 0, 180).text("paint_white", words, 0, -0.11, 0.35, 0.95)
    for x, y, yaw in ((P.MIRAGE - SR - 1.8, -450.4, 90), (P.MIRAGE + SR + 1.8, -288.6, -90), (P.MIRAGE + SR + 1.8, -479.6, 180), (P.MIRAGE - SR - 1.8, -259.4, 90)):
        k.put("TrafficLight", x, y, P.KERB, yaw)
    for x, y in ((-930, -200), (-920, -560), (-700, -274), (-1100, -465), (-1328, -400), (-620, -656)):
        k.put("Manhole", x, y, 0)


def cars(k):
    k = k.of("Coches del oeste")
    rng = np.random.default_rng(57)
    names = ("Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0", "Wreck0", "Wreck1", "Wreck2", "Wreck3")
    for x, y, yaw in ((-937, -150, 92), (-922, -230, 268), (-938, -330, 86), (-922, -410, 274), (-937, -520, 97), (-921, -600, 262), (-1322, -180, 90), (-1333, -360, 272), (-1323, -520, 84), (-531, -200, 90), (-541, -380, 276), (-530, -560, 88),
                      (-1240, -109, 2), (-1080, -99, 181), (-840, -109, -4), (-640, -98, 178), (-1200, -279, 3), (-1010, -269, 184), (-820, -279, -5), (-660, -268, 176), (-1180, -470, 1), (-1000, -460, 187), (-850, -470, 5), (-640, -459, 182),
                      (-1260, -661, -3), (-1120, -650, 179), (-860, -661, 4), (-700, -650, 186), (-590, -661, 0)):
        n = names[rng.integers(len(names))]
        k.put(n, x, y, 0, yaw if n.startswith("Wreck") else yaw - 90)
    k.put("WreckBus", -770, -651, 0, 172)
    k.put("Bus0", -1150, -271, 0, 92)
    for x, y in ((-925, -180), (-1100, -463), (-660, -272), (-935, -585), (-1325, -300)):
        for _ in range(3):
            k.put(("Suitcase0", "Suitcase2", "Backpack0", "BoxOpen", "SuitcaseOpen")[rng.integers(5)], x + rng.uniform(-5, 5), y + rng.uniform(-4, 4), 0, rng.uniform(0, 360))
        shapes.soot(k, x + 9, y + 2, 5, 0.03, seed=int(x + 1900))
    for x, y, n, a in ((-917, -290, "WoodenCrate", 20), (-943, -610, "MilitaryCrate", 80), (-1318.4, -240, "AmmoBox", 90), (-760, -106, "WoodenCrate", 10), (-580, -284, "AmmoBox", 4), (-1060, -646, "WoodenCrate", 40), (-545, -500, "MilitaryCrate", 90)):
        shell.loot(k, n, x, y, 0, a)
    for x, y, a in ((-1312, -99, 90), (-1312, -109, 84)):  # The control before the bridge
        k.put("Barrier", x, y, 0, a)
    k.put("Sandbags", -1306, -113.4, 0, 0)


def sand(k):
    k = k.of("Arena del oeste")
    for i, (x0, y0, x1, y1, h, lean) in enumerate(((-1340, -668, -1290, -646, 5, (0, -1)), (-1200, -668, -1100, -656, 3, (0, -1)), (-900, -668, -800, -655, 2.8, (0, -1)), (-1340, -560, -1328, -490, 3, (-1, 0)), (-946, -440, -936, -390, 2.2, (-1, 0)),
                                                     (-760, -286, -690, -277, 2, (0, -1)), (-1000, -116, -940, -106, 2, (0, -1)), (-560, -103, -524, -92, 2.4, (0, 1)))):
        shell.dune(k, x0, y0, x1, y1, h, lean, i + 120)


def border(k):
    """The rail of the two sides that have no wall: that of the south and half of that of the west."""
    k = k.of("Borde")
    rng = np.random.default_rng(12)
    for a, b in (((X0 - 1.6, -412), (X0 - 1.6, Y0 - 1.6)), ((X0 - 1.6, Y0 - 1.6), (-508, Y0 - 1.6))):
        n = round(math.dist(a, b) / 14)
        for i in range(n):
            if rng.random() < 0.12:
                continue
            p, q = [tuple(a[j] + (b[j] - a[j]) * t / n for j in (0, 1)) for t in (i, i + 1)]
            k.beam("mast_old", (*p, 2.1), (*q, 2.1 if rng.random() < 0.85 else 0.9), 0.25, 1.1)
            k.beam("angle_rust", (*p, -0.6), (*p, 2.7), 0.5)
            k.to(*p, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))).collide(0, -0.2, 0, math.dist(p, q), 0.2, 2.8)


def build(k):
    ground(k)
    walls(k)
    paint(k)
    furniture(k)
    cars(k)
    sand(k)
    border(k)
