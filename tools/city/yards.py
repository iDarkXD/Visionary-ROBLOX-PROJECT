"""What there is between the buildings: car parks, courts with their bins, a playground, gardens."""

import numpy as np

import base  # noqa: F401
import parts
import rooms
import shapes

CARS = ("Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0")


def parking(k, name, x0, y0, x1, y1, seed=1, along="y", full=0.45, lamps=True):
    """Places at both sides of a lane that runs along x or y. The lane is left free."""
    q = k.of(name).to(0, 0, 0.6)
    q.box("road", x0, y0, -0.4, x1, y1, 0.04)
    rng = np.random.default_rng(seed)
    long, wide = (y1 - y0, x1 - x0) if along == "y" else (x1 - x0, y1 - y0)
    t = q.to(x0, y0, 0.04) if along == "x" else q.to(x1, y0, 0.04, 90)  # In t the lane goes along x
    n = int(long / 11)
    for side in (0, 1):
        v0, v1 = (0, 20) if side == 0 else (wide - 20, wide)
        if side and wide < 60:
            break
        for i in range(n + 1):
            parts.line(t.ghost(), "paint_white", (i * 11 + 0.5, v0 + 1), (i * 11 + 0.5, v1 - 1), 0.5, 0.03)
        for i in range(n):
            if rng.random() < full:
                t.put(CARS[rng.integers(len(CARS))], i * 11 + 6, (v0 + v1) / 2 + rng.uniform(-0.8, 0.8), 0.02, (0 if side else 180) + rng.uniform(-3, 3) + (180 if rng.random() < 0.3 else 0))
            elif rng.random() < 0.5:
                rooms.litter(t, rng, i * 11 + 1, v0 + 1, i * 11 + 10, v1 - 1, 3, z=0.03)
    if lamps:
        t.put("LampPost", long / 2 + 0.5, 1.5, 0, 180)
    for i in range(3):
        shapes.disc(t.ghost(), "road_bad", rng.uniform(6, long - 6), rng.uniform(6, wide - 6), rng.uniform(3, 6), 0.02, seed + i, 0.4, 16)


def fence(k, a, b, high=8, gap=None, seed=1):
    """A chain fence: posts and two rails, with its mesh as thin wires. gap: part of its length that is open."""
    import math

    length = math.dist(a, b)
    t = k.to(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    n = max(1, round(length / 10))
    p = length / n
    for i in range(n + 1):
        t.ghost().rod("steel_grey", (i * p, 0, 0), (i * p, 0, high), 0.16, sides=6)
    for i in range(n):
        if gap and gap[0] < (i + 0.5) / n < gap[1]:
            continue
        g = t.ghost()
        for z in (0.4, high - 0.1):
            g.rod("steel_grey", (i * p, 0, z), ((i + 1) * p, 0, z), 0.09, sides=5, caps=False)
        for j in range(5):
            x = i * p + p * j / 5
            g.beam("steel_grey", (x, 0, 0.4), (x + p / 5, 0, high - 0.1), 0.05)
            g.beam("steel_grey", (x + p / 5, 0, 0.4), (x, 0, high - 0.1), 0.05)
        t.collide(i * p, -0.15, 0, (i + 1) * p, 0.15, high)


def court(k, name, x0, y0, x1, y1, seed, things, n=6, mat="road", loot="supplies"):
    """The back of some buildings: bins, crates, what people threw."""
    q = k.of(name).to(0, 0, 0.62)
    rng = np.random.default_rng(seed)
    if mat:
        q.ghost().box(mat, x0, y0, -0.05, x1, y1, 0.02)
    taken = []
    for i in range(n):
        for _ in range(20):
            x, y = rng.uniform(min(x0 + 7, (x0 + x1) / 2), max(x1 - 7, (x0 + x1) / 2)), rng.uniform(min(y0 + 7, (y0 + y1) / 2), max(y1 - 7, (y0 + y1) / 2))
            if all(abs(x - a) + abs(y - b) > 17 for a, b in taken):
                taken.append((x, y))
                q.put(things[i % len(things)], x, y, 0.02, float(rng.choice([0, 90, 180, 270])) + rng.uniform(-12, 12))
                break
    rooms.litter(q, rng, x0 + 1, y0 + 1, x1 - 1, y1 - 1, int((x1 - x0) * (y1 - y0) / 260) + 3, z=0.04)
    q.mark("Loot", (x0 + x1) / 2, (y0 + y1) / 2, 0.02, 0, kind=loot)


def camp(k, name, x0, y0, x1, y1, seed, n=7):
    """Tents, fires and carts under the motorway."""
    court(k, name, x0, y0, x1, y1, seed, ("TentSmall", "FireBarrel", "CratePile", "TentSmall", "Cart", "CotField", "WoodenPile" if False else "Pallet", "TentSmall", "Tarp0", "Backpack0"), n, None, "survivor")


def park(k, name, x0, y0, x1, y1, seed):
    q = k.of(name).to(0, 0, 0.62)
    rng = np.random.default_rng(seed)
    q.ghost().box("lawn", x0, y0, -0.05, x1, y1, 0.02)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    q.ghost().box("pavement", x0, cy - 4, 0.02, x1, cy + 4, 0.05)
    q.ghost().box("pavement", cx - 4, y0, 0.021, cx + 4, y1, 0.052)
    shapes.disc(q.ghost(), "pavement", cx, cy, 16, 0.06, 0, 0, 28)
    taken = [(cx, cy)]
    for i in range(int((x1 - x0) * (y1 - y0) / 900)):
        x, y = rng.uniform(x0 + 6, x1 - 6), rng.uniform(y0 + 6, y1 - 6)
        if abs(x - cx) < 8 or abs(y - cy) < 8 or any((x - a) ** 2 + (y - b) ** 2 < 260 for a, b in taken):
            continue
        taken.append((x, y))
        q.put(("StreetTree", "Palm1", "Shrub", "StreetTree", "Palm0", "Shrub")[i % 6], x, y, 0, rng.uniform(0, 360))
    for s in (-1, 1):
        rooms.hangars.loot(q, "Bench", cx + s * 11, cy + 9, 0.06, -45 * s)
        q.put("TrashBin", cx + s * 12, cy - 9, 0.06, 0)
        q.put("LampPost", cx + s * 24, cy + 6, 0, 90)
    q.put("Planter", cx, cy, 0.06, 0)
    q.mark("Loot", cx + 10, cy - 6, 0.06, 0, kind="supplies")
    q.mark("Zombies", cx, cy + 14, 0, 0, count=5)


BACK = ("Dumpster", "CratePile", "Barrel", "Dumpster", "Cart", "Pallet", "TrashBin", "BoxOpen")


def build(k):
    # Between the buildings of each block
    parking(k, "Patio Torres", 150, -236, 256, -142, 81, "x", 0.5)
    parking(k, "Patio Norte Este", 390, 126, 456, 204, 82, "y", 0.4)
    court(k, "Callejón Hospital", -300, 112, -222, 208, 83, BACK, 8)
    court(k, "Callejón Palmera", -406, 112, -304, 168, 84, BACK, 6)
    court(k, "Callejón Bomberos", -206, 204, -104, 222, 85, BACK, 4)
    court(k, "Callejón Unión", -98, 126, -36, 133, 86, ("TrashBin",), 1)
    court(k, "Callejón Rascacielos", 152, 160, 252, 222, 87, ("Barrier", "CratePile", "Container1", "Pallet", "Container0", "Dumpster"), 6)
    court(k, "Callejón Olivo", -340, -240, -254, -222, 88, BACK, 3)
    court(k, "Callejón Olivo norte", -404, -124, -330, -110, 89, ("Dumpster", "CratePile"), 2)
    parking(k, "Patio Sur", 392, -190, 524, -130, 90, "x", 0.45)
    court(k, "Callejón Cine", 136, -300, 148, -256, 91, ("TrashBin",), 1)
    parking(k, "Patio Oeste", -556, 114, -478, 184, 92, "y", 0.4)
    court(k, "Callejón Este", 594, 150, 648, 192, 93, BACK, 4)
    park(k, "Parque Este", 592, -318, 648, -256, 94)
    court(k, "Patio Clínica", 594, -166, 648, -148, 95, BACK, 2)
    # The strip of the north, under the motorway
    for i, (a, b) in enumerate(((-640, -470), (-300, -180), (380, 520))):
        parking(k, f"Bajo la autopista {i + 1}", a, 414, b, 476, 96 + i, "x", 0.35, lamps=False)
    camp(k, "Campamento autopista 1", -460, 410, -310, 480, 101, 11)
    camp(k, "Campamento autopista 2", 90, 410, 220, 480, 102, 10)
    court(k, "Depósito autopista", 550, 414, 646, 478, 103, ("Container0", "Container1", "Container2", "Barrier", "Pallet", "CratePile", "Tyres"), 8, None)
    court(k, "Obras autopista", 230, 414, 290, 478, 104, ("Barrier", "Cone", "Pallet", "CratePile"), 5, None)
    # And of the south
    park(k, "Parque de las Palmas", -642, -504, -416, -388, 105)
    park(k, "Parque Sur", 524, -504, 642, -388, 106)
