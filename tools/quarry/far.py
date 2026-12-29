"""The third part of the mine: the seams of coal and of iron that run along the walls, and what there is in the rooms that go with them."""

import math

import numpy as np

import inside
import mine
import plan

UP = (0, 0, 1)
L1, L2, L3 = plan.L1, plan.L2, plan.L3

# Seams: gallery, mineral, from, to, and at which side (1: left).
ALONG = (
    ("Norte", "Coal", 44, 78, 1), ("Norte", "Coal", 96, 134, -1), ("Hierro", "Iron", 14, 48, 1), ("Hierro", "Iron", 58, 98, -1), ("Ronda", "Iron", 34, 60, 1), ("Ronda", "Coal", 72, 104, -1),
    ("Sur", "Coal", 26, 48, -1), ("Azufre", "Iron", 12, 44, 1), ("Rampa", "Coal", 60, 92, 1), ("Rampa", "Iron", 128, 164, -1), ("Cuarzo", "Iron", 18, 46, 1), ("Derrumbe", "Coal", 26, 58, 1), ("Plomo", "Coal", 14, 40, 1),
    ("MantoW", "Coal", 8, 20, 1), ("MantoW", "Coal", 8, 20, -1), ("TajoW", "Iron", 10, 26, 1), ("TajoW", "Iron", 12, 26, -1), ("TajoS", "Iron", 12, 26, 1), ("TallerW", "Coal", 18, 48, 1), ("TallerW", "Iron", 24, 50, -1), ("TallerW", "Iron", 76, 100, 1), ("TallerW", "Coal", 74, 98, -1),
    ("FrenteN", "Coal", 48, 62, 1), ("ZincW", "Iron", 46, 62, 1), ("ViejaN", "Coal", 14, 28, 1), ("Alta", "Coal", 30, 58, -1), ("BauxitaW", "Iron", 18, 50, 1),
    ("BombasW", "Coal", 18, 42, 1), ("BombasW", "Iron", 68, 92, -1), ("HierroH", "Iron", 12, 26, 1), ("HierroH", "Iron", 50, 62, -1), ("CarbonH", "Coal", 14, 46, 1), ("CarbonH", "Coal", 14, 46, -1), ("Vuelta", "Iron", 16, 42, 1), ("Vuelta", "Coal", 68, 94, -1),
    ("LagunaW", "Iron", 16, 38, 1), ("Honda", "Coal", 70, 102, 1), ("Honda", "Iron", 170, 206, -1),
)
# And around rooms: room, mineral, from, to (degrees from the east).
AROUND = (
    ("Carbon", "Coal", 20, 120), ("Hierro", "Iron", 95, 165), ("Manto", "Coal", 330, 430), ("Manto", "Coal", 100, 190), ("Tajo", "Iron", 20, 130), ("Tajo", "Iron", 160, 240), ("Frente", "Coal", 150, 250), ("Frente", "Coal", 285, 370),
    ("HierroHondo", "Iron", 330, 440), ("HierroHondo", "Iron", 95, 160), ("CarbonHondo", "Coal", 190, 300), ("CarbonHondo", "Coal", 320, 390), ("Madre", "Gold", 20, 80), ("Madre", "Gold", 100, 150), ("Madre", "Gold", 275, 340), ("Pozo", "Iron", 262, 300), ("PozoFondo", "Coal", 62, 88),
)
PITCH = 6.3


def run(k, rock, taken, name, spots, rng, big=1.1):
    """One piece after the other: each one can be mined alone. Gives how many."""
    ready, phase = [], rng.uniform(0, 6)
    for i, (p, a, most) in enumerate(spots):
        hit = rock.wall(p + (0, 0, 2.7 * big + 2.0 + math.sin(i * 0.8 + phase) * 0.5), a, most)
        if not hit:
            continue
        q, yaw, _, n = hit
        if abs(n[2]) > 0.55 or not taken.free(q[0], q[1], q[2], 2.8 * big) or any(np.linalg.norm(q - o) < PITCH * big * 0.72 for o, _ in ready):
            continue
        ready.append((q - n * 0.3, yaw))
    for i, (q, yaw) in enumerate(ready):
        spent = rng.random() < 0.08
        k.put(f"Ore{name}Seam{'Spent' if spent else int(rng.integers(3))}", *q, yaw, big * rng.uniform(0.94, 1.08))
        k.mark("Ore", *q, yaw, mineral=name, kind="Seam", spent=spent)
    for q, _ in ready:
        taken.add(q[0], q[1], q[2], 3.0 * big)
        taken.ores.append((q, 3.9 * big))
    return len(ready)


def seams(k, rock, taken, rng):
    k = k.of("Minerales")
    count = {"Coal": 0, "Iron": 0, "Gold": 0}
    for way, name, s0, s1, side in ALONG:
        w, spots = mine.WAYS[way], []
        for s in np.arange(s0, min(s1, w.long - 6) + 0.1, PITCH):
            p, t = w.at(s)
            spots.append((p, math.atan2(t[1], t[0]) + math.pi / 2 * side, plan.WAYS[way][1] + 4.5))
        count[name] += run(k, rock, taken, name, spots, rng)
    for room, name, a0, a1 in AROUND:
        m, r, _ = plan.ROOMS[room]
        spots, a = [], a0
        while a < a1:
            u = math.radians(a)
            far = 1 / math.hypot(math.cos(u) / r[0], math.sin(u) / r[1])
            spots.append((np.array(m, float), u, far * 1.15 + 1))
            a += math.degrees(PITCH * 1.5 / far)
        count[name] += run(k, rock, taken, name, spots, rng, 1.6)
    print("seams", count)


def workshop(k, rock, taken, rng):
    """Where they mended the engines and the carts, on rails of its own."""
    k = k.of("Taller")
    m = plan.ROOMS["Taller"][0]
    k.put("MineLoco", m[0] - 4, m[1], L1, 180, tag="train")
    taken.add(m[0] - 4, m[1], L1, 7)
    k.put("OreCartGrey", m[0] + 10, m[1], L1, 180, tag="cart")
    taken.add(m[0] + 10, m[1], L1, 4)
    for a, name, kind, gap, r in ((62, "ToolRack", None, 1.4, 3.4), (84, "Bench", None, 1.8, 2), (100, "ToolCart", 1, 1.9, 2.2), (118, "Locker", 1, 1.6, 1.5), (125, "Locker", 1, 1.6, 1.5), (40, "Compressor", None, 4.0, 5), (300, "Barrel", None, 1.6, 1.4), (308, "Barrel", None, 1.6, 1.4), (235, "WoodenCrate", 1, 2.2, 2.4), (215, "ToolCart", 1, 1.9, 2.2)):
        inside.by_wall(k, rock, taken, name, m, a, name if kind else None, gap, r, 90 if name == "Compressor" else 0)


def front(k, rock, taken, rng):
    """The last places where they dug: the drills are still against the stone."""
    k = k.of("Frentes")
    for room, spots in (("Frente", ((268, "RockDrill"), (262, "RockDrill"), (30, "Compressor"), (130, "WoodenCrate"), (60, "ToolCart"))), ("Manto", ((250, "RockDrill"), (300, "WoodenCrate"), (75, "ToolCart"))), ("Tajo", ((145, "RockDrill"), (330, "WoodenCrate"), (262, "Barrel"), (5, "ToolCart"))),
        ("HierroHondo", ((300, "MilitaryCrate"), (180, "Barrel"))), ("CarbonHondo", ((305, "RockDrill"), (170, "WoodenCrate"))), ("Madre", ((60, "MilitaryCrate"), (300, "MilitaryCrate"), (90, "AmmoBox"), (270, "WoodenCrate")))):
        for a, name in spots:
            loot = name in ("WoodenCrate", "ToolCart", "MilitaryCrate", "AmmoBox")
            inside.by_wall(k, rock, taken, name, plan.ROOMS[room][0], a, name if loot else None, {"Compressor": 4.0, "RockDrill": 7.6}.get(name, 2.2), 4 if name in ("Compressor", "RockDrill") else 2.2, 90 if name == "Compressor" else 0)


def pumps(k, rock, taken, rng):
    """What took the water out of the pit, and the pipes that brought it."""
    k = k.of("Bombas")
    m = plan.ROOMS["Bombas"][0]
    for a, name, kind, gap, r in ((62, "Pump", None, 3.2, 3), (84, "Pump", None, 3.2, 3), (106, "Pump", None, 3.2, 3), (140, "Locker", 1, 1.6, 1.5), (322, "MilitaryCrate", 1, 2.3, 2.4), (215, "Barrel", None, 1.6, 1.4), (222, "Barrel", None, 1.6, 1.4), (345, "ToolCart", 1, 1.9, 2.2)):
        spot = inside.by_wall(k, rock, taken, name, m, a, name if kind else None, gap, r)
        if name == "Pump" and spot:  # Its pipe goes up to the roof.
            q = spot[0]
            back = np.array((q[0] - m[0], q[1] - m[1], 0))
            q = np.array((q[0], q[1], rock.floor(q[0], q[1], L2 + 4) + 1.6)) + back / np.linalg.norm(back) * 1.7
            up = rock.far(q + (0, 0, 1), UP, 30)
            if 3 < up < 29:
                k.ghost().rod("rust", q, q + (0, 0, up + 1.8), 0.34, sides=10)
                k.ghost().rod("steel_dark", q + (0, 0, up * 0.55), q + (0, 0, up * 0.55 + 0.4), 0.55, sides=10)


def lagoon(k, rock, taken, rng):
    """Water that no lamp had ever reached, and columns of stone that go from the floor to the roof."""
    k = k.of("Laguna")
    m, r, h = plan.ROOMS["Laguna"]
    (lx, ly), radii, level = plan.POOL
    line = [(lx + math.cos(a) * radii[0] * 1.32, ly + math.sin(a) * radii[1] * 1.32) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    k.ghost().prism("water_mine", line, "z", level - 0.3, level)
    k.mark("Water", lx, ly, level, 0, radius_x=radii[0], radius_y=radii[1])
    taken.add(lx, ly, L3, 20)
    for a, name in ((60, "MilitaryCrate"), (118, "WoodenCrate"), (300, "MilitaryCrate")):
        inside.by_wall(k, rock, taken, name, m, a, name, 2.3, 2.4)
    many = 0
    for i in range(260):
        a, d = rng.uniform(0, 6.28), math.sqrt(rng.uniform(0.02, 0.88))
        x, y = m[0] + math.cos(a) * d * r[0], m[1] + math.sin(a) * d * r[1]
        up = rock.far((x, y, L3 + 8), UP, 50)
        if many < 40 and 9 < up < 45:
            k.put(f"DripDown{int(rng.integers(4))}", x, y, L3 + 8 + up + 0.2, rng.uniform(0, 360), rng.uniform(0.6, min(1.2, up / 15)))
            many += 1
    many = 0
    mouths = [mine.WAYS["LagunaW"].p[-1], mine.WAYS["MadreW"].p[0]]
    for i in range(300):
        a, d = rng.uniform(0, 6.28), rng.uniform(0.7, 0.96)
        x, y = m[0] + math.cos(a) * d * r[0], m[1] + math.sin(a) * d * r[1]
        if many < 16 and min(math.hypot(x - q[0], y - q[1]) for q in mouths) > 15 and taken.free(x, y, L3, 2.6) and rock.value((x, y, L3 + 5)) < -1.5:
            inside.lie(k, rock, f"DripUp{int(rng.integers(4))}", x, y, L3, rng.uniform(0, 360), rng.uniform(0.6, 1.2), sink=0.4)
            taken.add(x, y, L3, 2.2)
            many += 1
    for dx, dy, z, color, power, far in ((-2, -12, 9, (0.35, 0.8, 0.95), 2.8, 64), (-34, 12, 15, (1, 0.8, 0.52), 2.4, 60), (34, 6, 15, (1, 0.8, 0.52), 2.2, 60), (0, 26, 20, (0.6, 0.82, 1), 2.4, 66)):
        k.light(m[0] + dx, m[1] + dy, L3 + z, color, power, far)
    for dx, dy in ((-40, 16), (-14, 24), (12, 20), (38, 8)):
        x, y = m[0] + dx, m[1] + dy
        if taken.free(x, y, L3, 1) and rock.value((x, y, L3 + 3)) < -1.5:
            k.put("Lantern", x, y, rock.floor(x, y, L3 + 4) - 0.05)


def build(k, rock, taken, rng):
    workshop(k, rock, taken, rng)
    front(k, rock, taken, rng)
    pumps(k, rock, taken, rng)
    lagoon(k, rock, taken, rng)
