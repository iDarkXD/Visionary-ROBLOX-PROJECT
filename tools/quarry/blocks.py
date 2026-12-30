"""What closes some galleries until it is mined. Each one is made for its place, in three states: whole, half mined, with a hole that
one can look through but not cross, and open.

BLOCKS=1, 2 or 3 says which one is seen. With SAVE all the three are in the model, in collections of their own.
"""

import math
import os

import numpy as np

import kit
import mine
import ores
import plan
import stone

STAGE = int(os.environ.get("BLOCKS", "1"))
ZONES = {1: "Bloqueos enteros", 2: "Bloqueos a medio picar", 3: "Bloqueos abiertos"}
STONES = {"Fall": ("mine_dark", "ore_host", "mine_rock"), "Boards": ("mine_dark", "ore_host", "mine_rock"), "Wall": ("mine_rock", "mine_rock", "ore_host_warm")}


def where(name):
    """Its middle, the direction of the gallery there, and half of the width of that gallery."""
    way, s, _, _, side = plan.BLOCKS[name]
    p, t = mine.WAYS[way].at(s)
    return p, t * side, plan.WAYS[way][1]


def near(p, r=9.0):
    return any(abs(q[2] - p[2]) < 14 and math.hypot(q[0] - p[0], q[1] - p[1]) < r for q in (where(n)[0] for n in plan.BLOCKS))


def goes(stage, y, z, slack):
    """Whether what is at that place, across the gallery, is gone already."""
    if stage == 1:
        return False
    if stage == 2:
        return (y / 3.1) ** 2 + ((z - 7.2) / 3.0) ** 2 < 1
    return abs(y) < 5.1 + slack and z < 10.2 + slack


def pieces(rock, name):
    """The stones that fill the gallery from wall to wall: (place, shape, turn, material)."""
    kind = plan.BLOCKS[name][2]
    p, t, half = where(name)
    left = np.array((-t[1], t[0], 0))
    ahead = np.array((t[0], t[1], 0))
    rng = np.random.default_rng(700 + list(plan.BLOCKS).index(name))
    ore = kind in ores.HOST
    mats = (ores.HOST[kind],) * 3 if ore else STONES[kind]
    out = []
    layers = [(-1.5, 99), (1.5, 99)]
    if kind == "Fall":  # What rolled from it, at both sides.
        layers += [(-3.6, 6.5), (3.6, 6.5), (-5.6, 3.0), (5.6, 3.0), (-7.4, 1.2), (7.4, 1.2)]
    for x, top in layers:
        for i, z in enumerate(np.arange(0.4, 17.5, 1.75)):
            if z > top + rng.uniform(-1.2, 1.2):
                break
            for y in np.arange(-half - 6, half + 6.1, 2.05) + (i % 2) * 1.0:
                q = p + left * y + ahead * x + (0, 0, z)
                if rock.value(q) > 0.9:
                    continue
                far = abs(x) > 2
                if far and rng.random() < 0.3:
                    continue
                middle = abs(y) < 3.4 and z < 8.5
                if kind == "Wall" or ore:
                    size = np.array((3.1, 3.2, 2.7)) * rng.uniform(0.92, 1.2, 3)
                    turn = stone.frame((rng.normal() * 0.1, rng.normal() * 0.1, 1), rng.uniform(-0.18, 0.18))
                    shape = stone.chip(rng, size, 18, 0.86)
                    mat = "fresh_stone" if kind == "Wall" and middle and not far else mats[int(rng.integers(3))]
                else:
                    size = rng.uniform((2.5, 2.3, 2.0), (4.2, 3.8, 3.2)) * (0.8 if far else 1.0)
                    turn = stone.turned(rng)
                    shape = stone.chip(rng, size, 13, 0.5)
                    mat = mats[int(rng.integers(3))] if not (middle and rng.random() < 0.35) else "fresh_stone"
                at = np.array((x + rng.uniform(-0.45, 0.45), y + rng.uniform(-0.35, 0.35), z + rng.uniform(-0.3, 0.3)))
                out.append((at, shape, turn, mat, rng.uniform(-0.4, 0.4)))
    return out


def make(k, rock, name):
    kind = plan.BLOCKS[name][2]
    p, t, half = where(name)
    left = np.array((-t[1], t[0], 0))
    ahead = np.array((t[0], t[1], 0))
    stones = pieces(rock, name)
    a, b = (min(rock.far(p + (0, 0, h), left * e, half + 5) for h in (2, 5)) for e in (1, -1))
    for stage in (1, 2, 3):
        prop = kit.prop(k.store, f"Block{name}{stage}")
        g = prop.ghost()
        for at, shape, turn, mat, slack in stones:
            if not goes(stage, at[1], at[2], slack):
                stone.put(g, mat, shape, at, turn)
        rng = np.random.default_rng(40 + stage + 10 * list(plan.BLOCKS).index(name))
        if kind in ores.HOST:
            # The mineral comes out of the middle of both faces.
            for e in (-1, 1):
                for y, z in ((-2.6, 3.0), (2.0, 5.2), (half * 0.95, 2.4)):
                    if goes(stage, y, z, 0):
                        continue
                    body = stone.lump(rng, (2.0, 4.6, 4.2), 2, 0.25, 6)
                    body = body[0] + (e * 2.3, y, z), body[1]
                    stone.put(g, ores.HOST[kind], body)
                    ores.GROW[kind](g, rng, body, 0.72, (e, 0, 0.1))
        if kind == "Boards":
            for e in (-1, 1):
                x = e * 3.9
                for y in (-b + 1.3, a - 1.3):
                    g.box("timber_dark", x - 0.45, y - 0.45, -0.6, x + 0.45, y + 0.45, 9.8)
                for i, z in enumerate(np.arange(0.9, 9.4, 1.42)):
                    tilt = rng.uniform(-0.35, 0.35)
                    y0, y1 = -b + 0.5, a - 0.5
                    mat = ("timber_old", "timber", "timber_old", "timber_dark")[int(rng.integers(4))]
                    x1 = x + e * 0.55
                    line = [(y0, y1)]
                    if stage == 2 and i in (3, 4):
                        line = [(y0, y0 + (y1 - y0) * 0.26), (y1 - (y1 - y0) * 0.22, y1)]
                    if stage == 3:
                        line = [(y0, max(y0 + 1.6, -4.6 + rng.uniform(-0.6, 0.3))), (min(y1 - 1.6, 4.6 + rng.uniform(-0.3, 0.6)), y1)]
                    for u, v in line:
                        f = lambda y: (x1, y, z + tilt * (y - y0) / (y1 - y0))
                        g.beam(mat, f(u), f(v), 0.22, 1.2)
            if stage < 3:
                s = g.to(-4.5, 0, 6.0 if stage == 1 else 3.1, -90)
                s.box("timber_dark", -3.1, -0.16, -0.9, 3.1, 0.0, 0.9, 0.05)
                s.text("paint_white", "CLOSED", 0, -0.16, -0.5, 1.25, font="STENCIL")
        if stage > 1:  # What fell from it, at the sides.
            for i in range(10 if stage == 2 else 26):
                e = rng.choice((-1, 1))
                u, v = rng.uniform(-6.5, 6.5), e * rng.uniform(3.6, half + 0.4)
                q = p + left * v + np.array((t[0], t[1], 0)) * u + (0, 0, 2)
                if rock.value(q) > 0:
                    continue
                low = rock.floor(*q) - p[2]
                size = rng.uniform(0.6, 1.5)
                stone.put(g, "fresh_stone" if i % 3 else "ore_host", stone.chip(rng, (size, size * 0.85, size * 0.7), 10), (u, v, low + size * 0.2), stone.turned(rng))
        # A stone that lost what was under it goes against the next one, and nothing hangs in the air.
        stone.gather(k.store.props[f"Block{name}{stage}"], lambda q: any(rock.value(p + ahead * x + left * y + (0, 0, z)) > 0.1 for x, y, z in q), 0.3)
        wide = half + 5
        if stage < 3:
            prop.collide(-2.6, -wide, -3, 2.6, wide, 17)
        else:
            prop.collide(-2.6, -wide, -3, 2.6, -4.9, 17)
            prop.collide(-2.6, 4.9, -3, 2.6, wide, 17)
            prop.collide(-2.6, -4.9, 10, 2.6, 4.9, 17)


def build(k, rock, taken):
    for name, (way, s, kind, hits, _) in plan.BLOCKS.items():
        make(k, rock, name)
        p, t, half = where(name)
        yaw = math.degrees(math.atan2(t[1], t[0]))
        for stage in (1, 2, 3) if os.environ.get("SAVE") else (STAGE,):
            k.of(ZONES[stage]).put(f"Block{name}{stage}", *p, yaw, tag=f"block{stage}")
        k.of(ZONES[1]).mark("Block", *p, yaw, block=name, kind="Ore" if kind in ores.HOST else kind, mineral=kind if kind in ores.HOST else "Stone", hits=hits, tool="Pickaxe", width=half * 2)
        for u in (-6, 0, 6):
            taken.add(p[0] + t[0] * u, p[1] + t[1] * u, p[2], 7)
        # A light and a pick say that here one can dig.
        g = k.of("Objetos de la mina")
        left = np.array((-t[1], t[0], 0))
        for u, over in ((-11.0, 1.6), (11.0, -1.6)):
            q = p + np.array((t[0], t[1], 0)) * u + left * over
            q[2] = mine.WAYS[way].at(s + u * plan.BLOCKS[name][4])[0][2]
            roof = min(6 + rock.far(q + (0, 0, 6), (0, 0, 1), 40), 14)
            k.of("Luces de la mina").ghost().rod("steel_dark", q + (0, 0, roof - 0.9), q + (0, 0, roof + 0.7), 0.05, sides=4)
            k.of("Luces de la mina").put("CageLamp", q[0], q[1], q[2] + roof - 0.9, yaw)
        for u, name_, turn in ((-10.0, "Lantern", 0), (-8.2, "PickLying", 35)):
            q = p + np.array((t[0], t[1], 0)) * u
            d = rock.far(q + (0, 0, 1.4), left, 14)
            if d < half + 4:
                q = q + left * (d - 1.8)
                g.put(name_, q[0], q[1], rock.floor(q[0], q[1], q[2] + 3) - 0.05, yaw + turn)
