"""The second part of the mine: what there is to the west and in the deep level, apart from what every gallery has (see inside.py)."""

import math

import numpy as np

import inside
import mine
import parts
import plan
import stone

UP = (0, 0, 1)
L1, L2, L3 = plan.L1, plan.L2, plan.L3


def west(k, rock, taken, rng):
    """Where the galleries of the west meet, with what the last shift left."""
    k = k.of("Estacion oeste")
    m = plan.ROOMS["Cruce"][0]
    for a, name, kind, gap, r in ((62, "Locker", "Locker", 1.6, 1.5), (69, "Locker", "Locker", 1.6, 1.5), (306, "Generator", None, 6.0, 11), (32, "TimberPile", None, 4.2, 6), (238, "ToolCart", "ToolCart", 1.9, 2.4), (100, "WoodenCrate", "WoodenCrate", 2.2, 2.4), (50, "Bench", None, 1.8, 2)):
        inside.by_wall(k, rock, taken, name, m, a, kind, gap, r)
    for x, y, yaw, words, arrow in ((m[0] + 15, m[1] - 5, 90, "TIN - BAUXITE", -1), (m[0] + 15, m[1] + 5.5, 90, "SALT", 1), (m[0] - 19, m[1] + 1, 90, "WORKSHOP", 0)):
        roof = 7 + rock.far((x, y, L1 + 7), UP, 30)
        z = min(9.6, roof - 4)
        inside.board(k, x, y, L1 + z, yaw, words, arrow, roof - z + 1.2)
    # The magazine
    m = plan.ROOMS["Polvorin"][0]
    for a, name in ((190, "PowderBox"), (208, "PowderOpen"), (226, "PowderBox"), (250, "PowderBox"), (278, "PowderOpen"), (160, "MilitaryCrate"), (320, "AmmoBox")):
        inside.by_wall(k, rock, taken, name, m, a, name, 1.9, 2.3)
    m = plan.ROOMS["Vieja"][0]
    for a, name, kind in ((60, "WoodenCrate", 1), (120, "ToolRack", None), (300, "Barrel", None), (308, "Barrel", None), (200, "ToolCart", 1)):
        inside.by_wall(k, rock, taken, name, m, a, name if kind else None, 1.5 if name == "ToolRack" else 1.9, 2.2)
    for name, spots in (("Sal", ((30, "WoodenCrate"), (200, "WoodenCrate"))), ("Estano", ((200, "WoodenCrate"),)), ("Bauxita", ((250, "ToolCart"),)), ("Zinc", ((60, "WoodenCrate"),)), ("Salitre", ((80, "WoodenCrate"),)),
        ("Plata", ((100, "MilitaryCrate"),)), ("Amatista", ((60, "MilitaryCrate"),)), ("Litio", ((180, "WoodenCrate"),)), ("Cobalto", ((220, "ToolCart"),)), ("Obsidiana", ((300, "MilitaryCrate"),)),
        ("Titanio", ((270, "MilitaryCrate"),)), ("Esmeralda", ((20, "WoodenCrate"),)), ("Rubi", ((150, "MilitaryCrate"),)), ("Diamante", ((270, "MilitaryCrate"), (235, "AmmoBox")))):
        for a, what in spots:
            inside.by_wall(k.of("Objetos de la mina"), rock, taken, what, plan.ROOMS[name][0], a, what, 2.2, 2.4)


def shelter(k, rock, taken, rng):
    """Those who were below when the roof came down lived here for some time."""
    k = k.of("Refugio")
    m = plan.ROOMS["Refugio"][0]
    for a, name, kind, gap, r in ((20, "MilitaryBed", None, 4.2, 4), (60, "MilitaryBed", None, 4.2, 4), (100, "Locker", "Locker", 1.6, 1.6), (108, "Locker", "Locker", 1.6, 1.6), (150, "MilitaryCrate", "MilitaryCrate", 2.3, 2.6), (330, "WoodenCrate", "WoodenCrate", 2.2, 2.4), (345, "Barrel", None, 1.6, 1.5), (185, "Bench", None, 1.8, 2)):
        if name in k.store.props:
            inside.by_wall(k, rock, taken, name, m, a, kind, gap, r)
    x, y = m[0] + 1, m[1] + 1
    low = rock.floor(x, y, L3 + 4)
    k.box("timber_old", x - 2.6, y - 1.4, low + 2.5, x + 2.6, y + 1.4, low + 2.75, 0.03)
    for e in (-1, 1):
        for f in (-1, 1):
            k.ghost().box("timber_dark", x + e * 2.3 - 0.18, y + f * 1.1 - 0.18, low - 0.4, x + e * 2.3 + 0.18, y + f * 1.1 + 0.18, low + 2.5)
        k.put("Chair", x + e * 0.4, y + e * 2.6, low, 0 if e > 0 else 180)
    k.put("Lantern", x + 1.4, y + 0.3, low + 2.75)
    taken.add(x, y, L3, 5)


def escape(k, rock, taken):
    """A ladder from the emeralds to the room of the quartz, for whoever opens the way to it."""
    k = k.of("Pozo de escape")
    x, y, half = plan.ESCAPE
    parts.ladder(k, x + 2.5, y, L3, L2 + 0.4, -90, False, "rust")
    low = rock.floor(x - 7, y, L2 + 4)
    for e in (-1, 1):
        parts.rail(k, [(x - 3.4, y + e * 3.9), (x + 3.9, y + e * 3.9)], low, 3.6, "mustard_old", 3, 4, 0.13)
    parts.rail(k, [(x + 3.9, y - 3.9), (x + 3.9, y + 3.9)], low, 3.6, "mustard_old", 3, 4, 0.13)
    taken.add(x, y, L2, 7)
    taken.add(x - 4, y, L3, 6)


def crystals(k, rock, taken, rng):
    """The cave of the giant crystals: beams of clear stone, longer than a truck, from wall to wall."""
    k = k.of("Cueva de cristales")
    m, r, h = plan.ROOMS["Cristales"]
    c = np.array(m[:2], float)
    # Where one walks: from every mouth to the middle.
    mouths = [mine.WAYS["Honda"].p[-1][:2], mine.WAYS["Levante"].p[0][:2], mine.WAYS["RubiW"].p[0][:2], mine.WAYS["DiamanteW"].p[0][:2]]
    reach = [c + (q - c) * 1.45 for q in mouths]

    def apart(q):
        out = 1e9
        for e in reach:
            u = np.clip((q - c) @ (e - c) / ((e - c) @ (e - c)), 0, 1)
            out = min(out, np.linalg.norm(q - c - (e - c) * u))
        return out

    many, feet = 0, []
    for i in range(900):
        if many >= 30:
            break
        a, d = rng.uniform(0, 6.283), rng.uniform(0.5, 0.95)
        x, y = m[0] + math.cos(a) * d * r[0], m[1] + math.sin(a) * d * r[1]
        if rock.value((x, y, L3 + 5)) > -1 or any(math.hypot(x - u, y - v) < 7 for u, v in feet):
            continue
        low = rock.floor(x, y, L3 + 5)
        lift = rng.uniform(0.35, 1.25)
        turn = a + math.pi + rng.uniform(-1.0, 1.0)
        axis = np.array((math.cos(turn) * math.cos(lift), math.sin(turn) * math.cos(lift), math.sin(lift)))
        foot = np.array((x, y, low - 0.5))
        far = rock.far(foot + axis * 5, axis, 80) + 5
        long = far + 4 if far < 52 and rng.random() < 0.6 else min(far - 3, rng.uniform(16, 40))
        wide = float(np.clip(long * rng.uniform(0.04, 0.062), 0.9, 2.6))
        if long < 11 or any(apart((foot + axis * s)[:2]) < 5.5 + wide for s in np.arange(0, long, 2) if foot[2] + axis[2] * s - wide < L3 + 10):
            continue
        g = k.ghost()
        stone.crystal(g, "selenite", foot - axis * 2.5, axis, long + 2.5, wide, rng, 6, min(0.2, 5 / long), 0.92, 0.8)
        f = stone.frame(axis)
        k.store.colliders.append((k.zone, foot + axis * long * 0.46, f, np.array((wide * 1.6, wide * 1.6, long * 0.92))))
        for j in range(7):  # Small ones, at its foot.
            b = j * 0.9 + rng.uniform(-0.3, 0.3)
            q = np.array((x + math.cos(b) * wide * 1.7, y + math.sin(b) * wide * 1.7, low - 0.4))
            v = np.array((math.cos(b) * 0.7, math.sin(b) * 0.7, rng.uniform(0.5, 1.3)))
            stone.crystal(g, "selenite" if j % 3 else "quartz", q, v / np.linalg.norm(v), rng.uniform(2, 5.5), rng.uniform(0.35, 0.7), rng)
        feet.append((x, y))
        taken.add(x, y, L3, wide + 3.5)
        many += 1
    for i in range(34):  # And others that hang from the roof.
        a, d = rng.uniform(0, 6.283), math.sqrt(rng.uniform(0.02, 0.85))
        p = np.array((m[0] + math.cos(a) * d * r[0], m[1] + math.sin(a) * d * r[1], L3 + 9))
        up = rock.far(p, UP, 60)
        if not 12 < up < 55:
            continue
        axis = np.array((rng.normal() * 0.35, rng.normal() * 0.35, -1.0))
        long = rng.uniform(5, min(16, up - 4))
        axis, root, wide = axis / np.linalg.norm(axis), p + (0, 0, up + 1.0), long * 0.07 + 0.2
        g = k.ghost()
        stone.crystal(g, "selenite", root, axis, long, wide, rng, 6, 0.3, 1.0)
        stone.put(g, "mine_abyss", stone.lump(rng, (wide * 7, wide * 6, wide * 4), 2, 0.4, 6), root + (0, 0, 0.2))
        for j in range(8):  # They grow in bunches.
            b = j * 0.785 + rng.uniform(-0.3, 0.3)
            v = np.array((math.cos(b) * 0.75, math.sin(b) * 0.75, -rng.uniform(0.5, 1.2)))
            stone.crystal(g, "selenite" if j % 3 else "quartz", root + np.array((math.cos(b), math.sin(b), 0)) * wide * 1.5, v / np.linalg.norm(v), long * rng.uniform(0.25, 0.5), wide * 0.5, rng)
    for q in reach:
        d = (q - c) / np.linalg.norm(q - c)
        for s in (12, 30):
            taken.add(c[0] + d[0] * s, c[1] + d[1] * s, L3, 4)
    for dx, dy, z, color, power, far in ((0, 0, 24, (0.92, 0.95, 1.0), 3.0, 80), (-36, -14, 14, (1, 0.86, 0.62), 2.2, 60), (34, 16, 16, (0.75, 0.88, 1), 2.2, 60), (-26, 24, 12, (0.8, 0.9, 1), 1.8, 50), (28, -20, 12, (1, 0.86, 0.62), 1.8, 50)):
        k.light(m[0] + dx, m[1] + dy, L3 + z, color, power, far)
    for dx, dy in ((-14, -6), (16, 8), (-30, 6), (6, -14)):
        x, y = m[0] + dx, m[1] + dy
        if taken.free(x, y, L3, 1):
            k.put("Lantern", x, y, rock.floor(x, y, L3 + 4) - 0.05)


def rough(k, rock, taken, rng):
    """Stones by the walls of the new rooms, and what water makes in those below."""
    k = k.of("Piedra suelta")
    for name in list(plan.ROOMS)[12:]:
        if name in plan.SHORES:
            continue  # See lake.py.
        m, r, h = plan.ROOMS[name]
        for i in range(7):
            what = f"RubbleGrey{int(rng.integers(3))}" if i < 4 else f"BoulderGrey{int(rng.integers(6))}"
            inside.by_wall(k, rock, taken, what, m, rng.uniform(0, 360), None, 1.6, 2.2)
        if m[2] == L1 or name in ("Cristales", "Refugio", "Bombas"):
            continue
        for i in range(12):
            a, d = rng.uniform(0, 6.283), rng.uniform(0.2, 0.86)
            x, y = m[0] + math.cos(a) * d * r[0], m[1] + math.sin(a) * d * r[1]
            up = rock.far((x, y, m[2] + 6), UP, 40)
            if 4 < up < 38 and math.hypot(x - m[0], y - m[1]) > 7:
                k.put(f"DripDown{int(rng.integers(4))}", x, y, m[2] + 6 + up + 0.25, rng.uniform(0, 360), rng.uniform(0.3, 0.55))
        for i in range(5):
            inside.by_wall(k, rock, taken, f"DripUp{int(rng.integers(4))}", m, rng.uniform(0, 360), None, 2.0, 2.2)


def build(k, rock, taken, rng):
    crystals(k, rock, taken, rng)
    escape(k, rock, taken)
    west(k, rock, taken, rng)
    shelter(k, rock, taken, rng)
