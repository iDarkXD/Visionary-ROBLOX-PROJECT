"""Who was on the roads that day: those who left the city, the convoys of the militia towards the plant, and who never arrived.

There is always a way through for a big vehicle: check.py measures it.
"""

import math
import os

import numpy as np

import nets_util as util
import shapes
import vehicles2 as cars
from net import net
from spans import floor, frame, tilt
from ways import CRATERS, crack, decal, jersey, ragged, seed, zone

TAKEN = {}  # road: [(s, lat, half its length, half its width)]
SIZE = {"Bus": (21, 6), "Truck": (13, 5.2), "Mrap": (12.5, 5.6), "Carrier": (13, 5.4), "Armored": (10, 5.2), "Van": (12, 6), "Tank": (17, 7.5), "Tractor": (11, 5), "Caravan": (12, 5), "Ambulance": (11, 5), "FireEngine": (16, 5.5)}


def size(name):
    return next((v for k, v in SIZE.items() if name.startswith(k)), (9, 4.2))


def room(r, s, lat, a, b, gap=2.0):
    if not (r.start + a + 4 < s < r.end - a - 4):
        return False
    if any(abs(s - c) < q * 1.2 + a and abs(lat - l) < q * 1.1 + b for c, l, q in CRATERS.get(r.key, ())):
        return False
    return all(abs(s - p) > a + c + gap or abs(lat - q) > b + d + gap for p, q, c, d in TAKEN.get(r.key, ()))


def place(k, name, r, s, lat, turn=0.0, force=False, off=False):
    """On the road: its front looks along it, and turn degrees from there. off: on the ground beside it."""
    a, b = size(name)
    t = abs(math.sin(math.radians(turn)))
    a, b = a * (1 - t) + b * t, b * (1 - t) + a * t
    if not force and not room(r, s, lat, a, b):
        return False
    TAKEN.setdefault(r.key, []).append((s, lat, a, b))
    x, y, z = r.at(s, lat)
    f = k.of(zone(r, s))
    if off or abs(lat) > r.half + 1:
        util.on_ground(f, name, x, y, r.yaw(s) + 180 + turn, a, b)
        return True
    g = f.to(x, y, z, r.yaw(s) - 180)
    g = tilt(g, r.slope(s))
    g = g.to(0, 0, 0, turn + 180)  # Its front, that is at -y, looks ahead.
    g.put(name, 0, 0, 0)
    return True


def litter(k, r, s, lat, rng, n=6):
    """What people dropped: suitcases, bags, a wheel."""
    for _ in range(n):
        q, l = s + rng.normal(0, 9), lat + rng.normal(0, 5)
        if abs(l) > r.half - 1 or not room(r, q, l, 1.2, 1.2, 0.3):
            continue
        x, y, z = r.at(q, l)
        name = rng.choice(["Suitcase0", "Suitcase1", "Suitcase2", "SuitcaseOpen", "Backpack0", "Backpack1", "Duffel", "Jerrycan"])
        k.of(zone(r, q)).put(name, x, y, z, rng.uniform(0, 360))


def glass(k, r, s, lat, rng):
    decal(k.of(zone(r, s)), "glass_crumbs", r, s, lat, ragged(rng, 1.7, 1.1, 9, 0.45), 0.06)


def civil(rng, burnt=0.18, rusty=0.3):
    n = rng.choice(cars.CIVIL)
    d = rng.random()
    return n + ("Burnt" if d < burnt else "Rusty" if d < burnt + rusty else "")


def jam(k, key, a, b, lanes, way, rng, dense=0.8, burnt=0.12, special=()):
    """Queues in some lanes, one behind the other. way: 1 those who go with s."""
    r = net().roads[key]
    special = list(special)
    for lat in lanes:
        s = a + rng.uniform(0, 12)
        while s < b:
            if special and rng.random() < 0.12:
                name = special.pop()
            else:
                name = civil(rng, burnt)
            half = size(name)[0]
            if rng.random() < dense:
                turn = rng.normal(0, 4) if rng.random() < 0.8 else rng.uniform(-28, 28)
                if place(k, name, r, s + half, lat + rng.normal(0, 0.6), turn + (0 if way > 0 else 180)):
                    if rng.random() < 0.25:
                        litter(k, r, s + half, lat + 5, rng, 4)
                    if rng.random() < 0.2:
                        glass(k, r, s, lat, rng)
                    if "Burnt" in name:
                        soot(k, r, s + half, lat, rng)
            s += half * 2 + rng.uniform(3, 9)


def soot(k, r, s, lat, rng):
    decal(k.of(zone(r, s)), "soot", r, s, lat, ragged(rng, 12, min(6.5, max(2, r.half - abs(lat) - 0.6)), 14, 0.25), 0.055)


def convoy(k, key, a, b, lat, way, names, rng, gap=14):
    """Military, in a row."""
    r = net().roads[key]
    s = a
    for name in names:
        half = size(name)[0]
        s += half
        if s + half > b:
            break
        if place(k, name, r, s, lat + rng.normal(0, 0.5), (0 if way > 0 else 180) + rng.normal(0, 2.5)) and "Burnt" in name:
            soot(k, r, s, lat, rng)
        s += half + gap * rng.uniform(0.6, 1.5)


def lorry(k, r, s, lat, way, tractor, trailer, bend=0.0, turn=0.0):
    """The tractor at s and its trailer behind."""
    x, y, z = r.at(s, lat)
    g = tilt(k.of(zone(r, s)).to(x, y, z, r.yaw(s) - 180), r.slope(s)).to(0, 0, 0, (180 if way > 0 else 0) + turn)
    cars.truck(g, tractor, trailer, 0, 0, 0, 0, bend)
    TAKEN.setdefault(r.key, []).append((s - way * 16, lat, 34, 6 + abs(math.sin(math.radians(bend + turn))) * 22))


def checkpoint(k, key, s, way, rng, side=1):
    """Barriers of concrete that make one slow down, sandbags and a tower of light."""
    r = net().roads[key]
    f = lambda q, l, t=0: k.of(zone(r, s)).to(*r.at(s + q, l), r.yaw(s + q) - 180 + t)
    w = r.half
    for q, l in ((-46, -w * 0.45), (0, w * 0.45), (46, -w * 0.45)):
        jersey(f(q, l, 90), w * 0.8, "jersey_old")
        TAKEN.setdefault(key, []).append((s + q, l, 2, w * 0.4))
        f(q, l + (w * 0.4 + 2) * (1 if l < 0 else -1)).put("Cone", 0, 0, 0)
    for l in (-w + 3, w - 3):
        f(22, l).put("Sandbags", 0, 0, 0, 90)
        f(12, l).put("Sandbags", 0, 0, 0, 90)
        TAKEN.setdefault(key, []).append((s + 17, l, 11, 2))
    x, y, _ = r.at(s + 6, side * (w + 14))
    k.of(zone(r, s)).put("Floodlight", x, y, floor(x, y), r.yaw(s) + side * 90)
    x, y, _ = r.at(s - 14, side * (w + 16))
    util.on_ground(k.of(zone(r, s)), "GunNest_0", x, y, r.yaw(s) + (90 if side > 0 else -90), 4, 6)
    x, y, _ = r.at(s + 26, side * (w + 17))
    util.on_ground(k.of(zone(r, s)), "CratePile", x, y, rng.uniform(0, 360), 2, 2)
    f(-60, side * (w - 5), 180 if way > 0 else 0).put("RoadBlock", 0, 0, 0)
    f(60, -side * (w - 5), 180 if way > 0 else 0).put("RoadBlock", 0, 0, 0)


def loose(k):
    """Alone, along every road: where each one stopped."""
    for r in net().roads.values():
        rng = np.random.default_rng(seed(r.key, 61))
        every = {"highway": 210, "road": 260, "track": 520, "ramp": 1e9}[r.cls]
        s = r.start + rng.uniform(60, every)
        while s < r.end - 40:
            inside = any(a - 6 < s < b + 6 for _, a, b in r.structures)
            side = rng.choice([-1, 1])
            if r.cls == "track":
                lat = side * rng.uniform(13, 18)
            elif r.cls == "highway":
                lat = side * rng.choice([12, 26, 35])
            else:
                lat = side * (rng.uniform(9.5, 11) if rng.random() < 0.6 or inside else rng.uniform(23, 30))
            name = civil(rng, 0.2, 0.45)
            if rng.random() < 0.09 and r.cls != "track":
                name = rng.choice(["Van_1Burnt", "AmbulanceRusty", "Bus0Rusty", "Caravan"])
            if name.startswith("Bus") and abs(lat) < r.half:
                lat = side * (r.half - 6.5)
            away = abs(lat) > r.half
            if away and (inside or not r.open(s, side, 12)):
                s += 40
                continue
            if r.cls == "road" and not away and any(p * lat < -1 and abs(s - q) < c + 24 for q, p, c, _ in TAKEN.get(r.key, ())):
                s += 40  # There is one at the other side: nobody could go between both.
                continue
            x, y, _ = r.at(s, lat)
            import sides

            if away and (not sides.free(x, y, 8) or not sides.far_from_roads(x, y, r, 6) or util.wet(x, y) or util.uneven(x, y, 9) > 4.5):
                s += 30
                continue
            if place(k, name, r, s, lat, (0 if side > 0 else 180) + (rng.uniform(-14, 14) if not away else rng.uniform(-60, 60))):
                if "Burnt" in name and not away:
                    soot(k, r, s, lat, rng)
                if rng.random() < 0.3 and not away:
                    litter(k, r, s + 12, lat * 0.9, rng, 3)
            s += rng.uniform(0.5, 1.5) * every


def build(k):
    cars.props(k.store)
    R = net().roads
    g = np.random.default_rng(int(os.environ.get("CARS", 2026)))
    # The evacuation: they left the city by the highway, until it did not move any more.
    jam(k, "A1b", 60, 420, (26.5, 12.5), 1, np.random.default_rng(5), 0.85, 0.12, ["Bus1", "Bus0"])
    jam(k, "A1", 90, 1000, (26.5, 12.5), 1, g, 0.72, 0.14, ["Bus0", "Ambulance", "Caravan", "Bus1Rusty" if "Bus1Rusty" in k.store.props else "Bus0Rusty"])
    jam(k, "A1", 1000, 1600, (26.5,), 1, g, 0.5, 0.2)
    jam(k, "A1a", 330, 560, (26.5,), 1, g, 0.6)
    jam(k, "R4", 90, 420, (10.6,), 1, g, 0.5)
    # A lorry across the highway before the river, and those who crashed behind it.
    r = R["A1"]
    lorry(k, r, 3165, 18, 1, "Tractor1", "TrailerBox0", 24, -22)
    jam(k, "A1", 2960, 3110, (26.5, 12.5), 1, g, 0.85, 0.35, ["Ambulance"])
    lorry(k, r, 4200, -31, -1, "Tractor0", "TrailerTank", 0)
    lorry(k, r, 6300, 32, 1, "Tractor2", "TrailerBox1", 0, 3)
    # The tunnel: who was inside stayed there.
    jam(k, "A1", 5250, 5640, (12.5,), 1, g, 0.8, 0.3, ["Bus0Burnt"])
    jam(k, "A1", 5390, 5640, (-33,), -1, g, 0.5, 0.4)
    # The militia: from its base to the plant, by both sides of the round square.
    col = ["Mrap_0", "Truck_2", "Truck_0", "Truck_3", "Carrier_0", "Truck_2", "Truck_0", "Mrap_1", "Truck_3", "Truck_2Burnt", "ArmoredCar_0", "Truck_0", "Truck_2", "Carrier_0Burnt", "Truck_3", "Mrap_1"]
    convoy(k, "A2", 180, 900, -13, -1, col, g)
    convoy(k, "A2", 980, 1600, -13, -1, col[4:14], g, 34)
    convoy(k, "A2a", 1450, 2300, 13, 1, col[2:] + col[:5], g, 24)
    convoy(k, "A2a", 1180, 1330, 13, 1, ["Tank_0", "Mrap_1Burnt", "Truck_2Burnt"], g, 8)
    convoy(k, "R1", 245, 890, 9.6, 1, ["Truck_0", "Truck_2", "Mrap_0", "Truck_3", "Truck_2", "Carrier_0", "Truck_0", "Truck_2Burnt", "Mrap_1Burnt", "Truck_3", "Truck_0", "ArmoredCar_0", "Truck_2", "Truck_0"], g, 11)
    convoy(k, "R2", 180, 800, 9.6, 1, ["Mrap_1", "Truck_2", "Truck_0", "Carrier_0", "Truck_3"], g, 40)
    convoy(k, "R3", 500, 900, 9.6, 1, ["Truck_2", "Truck_2Burnt", "Mrap_0"], g, 34)
    # In the forest, an ambush: they never got there.
    convoy(k, "R16", 2210, 2420, -9, 1, ["Mrap_1Burnt", "Truck_2Burnt", "Truck_2Burnt", "Carrier_0Burnt"], g, 9)
    convoy(k, "R22", 2280, 2440, 9.6, 1, ["Truck_3", "Truck_2Burnt"], g, 30)
    for key, s, way, side in (("R1", 150, 1, 1), ("A2a", 2160, 1, -1), ("R3", 1010, 1, 1), ("R16", 2470, 1, -1), ("R12", 3560, 1, 1), ("R4", 960, 1, -1), ("R22", 2580, 1, 1)):
        q = R[key]
        checkpoint(k, key, min(s, q.end - 70), way, g, side)
    # Lorries of the quarry and of the factories.
    lorry(k, R["R23"], 1900, 9.6, 1, "Tractor2", "TrailerTip", 0)
    lorry(k, R["R23"], 1000, -9.6, -1, "Tractor0", "TrailerTip", 0)
    lorry(k, R["R20"], 420, 9.6, 1, "Tractor1", "TrailerFlat", 0)
    lorry(k, R["R12"], 2300, -9.6, -1, "Tractor2", "TrailerBox1", 0)
    loose(k)
