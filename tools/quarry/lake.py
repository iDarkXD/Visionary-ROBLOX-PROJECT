"""The lake of the deep level, that has a cave only for itself, the tunnel under its water and the hidden cave where it ends."""

import math

import numpy as np

import inside
import kit
import mine
import plan

UP = (0, 0, 1)
L3 = plan.L3


def props(store):
    """Worms that shine on the roof of wet caves, and the chest of whoever hid it."""
    for i in range(3):
        rng = np.random.default_rng(400 + i)
        g = kit.prop(store, f"GlowWorms{i}").ghost()
        for j in range((26, 18, 36)[i]):
            a, d = rng.uniform(0, 6.28), (3.2, 2.2, 4.0)[i] * math.sqrt(rng.random())
            x, y, z, r = math.cos(a) * d, math.sin(a) * d, -rng.uniform(0.0, 1.0) ** 2 * 1.5, rng.uniform(0.04, 0.085)
            g.lathe("glow_worm", x, y, [(0.0, z - r * 1.3), (r, z), (0.0, z + r * 1.3)], 5)
            g.rod("salt", (x, y, z), (x, y, 2.6), 0.01, sides=3)  # The thread that it hangs from, up into the stone.
    p = kit.prop(store, "MinerChest")  # 3.8 x 2.3, its lock looks to -y.
    g = p.ghost()
    g.box("timber_dark", -1.8, -1.05, 0.12, 1.8, 1.05, 1.5, 0.04)
    lid = [(math.cos(a) * 1.05, 1.5 + math.sin(a) * 0.72) for a in np.linspace(0, math.pi, 9)]
    g.prism("timber", lid, "x", -1.8, 1.8)
    band = [(math.cos(a) * 1.12, 1.5 + math.sin(a) * 0.79) for a in np.linspace(0, math.pi, 9)]
    for x in (-1.72, -0.62, 0.62, 1.72):
        g.prism("rust_dark", band, "x", x - 0.13, x + 0.13)
        g.box("rust_dark", x - 0.13, -1.12, 0, x + 0.13, 1.12, 1.52)
    g.box("rust_dark", -1.86, -1.1, 1.38, 1.86, 1.1, 1.52, 0.02)
    g.box("gold", -0.28, -1.24, 1.12, 0.28, -1.0, 1.72, 0.04)
    p.collide(-1.9, -1.15, 0, 1.9, 1.15, 2.25)


EDGE = {}  # The outline of the water of each cave.


def edge(rock, name, middle, radii, level):
    """Up to where there is air at the height of the water, and a bit into the rock, for the stone to draw the shore."""
    out = []
    for a in np.linspace(0, 2 * math.pi, 90, endpoint=False):
        d = np.array((math.cos(a), math.sin(a)))
        far = 1.45 / math.hypot(d[0] / radii[0], d[1] / radii[1])
        while far > 3 and rock.value((middle[0] + d[0] * far, middle[1] + d[1] * far, level - 0.3)) > 0:
            far -= 0.5
        out.append(far + 1.6)
    out = [max(out[i - 1], out[i], out[(i + 1) % 90]) for i in range(90)]
    EDGE[name] = [(middle[0] + math.cos(i * math.pi / 45) * f, middle[1] + math.sin(i * math.pi / 45) * f) for i, f in enumerate(out)]
    return EDGE[name]


def water(k, rock, name):
    m, r, _ = plan.ROOMS[name]
    k.ghost().prism("water_lake", edge(rock, name, m, r, plan.WATER), "z", plan.WATER - 0.3, plan.WATER)
    k.mark("Water", m[0], m[1], plan.WATER, 0, radius_x=r[0], radius_y=r[1], depth=plan.SHORES[name][2] + 1)


def worms(k, rock, rng, where, reach, many, high):
    """In groups, over a place."""
    for i in range(many):
        a, d = rng.uniform(0, 6.28), math.sqrt(rng.random())
        x, y = where[0] + math.cos(a) * d * reach[0], where[1] + math.sin(a) * d * reach[1]
        if rock.value((x, y, L3 + high)) > -2:
            continue
        up = rock.far((x, y, L3 + high), UP, 50)
        if up < 48:
            k.put(f"GlowWorms{int(rng.integers(3))}", x, y, L3 + high + up - 0.35, rng.uniform(0, 360))


def drips(k, rock, rng, name, many, seed):
    """From the roof, where the water comes through: together in some places, and none in others."""
    m, r, h = plan.ROOMS[name]
    done = 0
    for i in range(900):
        a, d = rng.uniform(0, 6.28), math.sqrt(rng.uniform(0.0, 0.92))
        x, y = m[0] + math.cos(a) * d * r[0], m[1] + math.sin(a) * d * r[1]
        wet = float(mine.noise(seed, 17, np.array([x]), np.array([y]))[0])
        if done >= many or wet < 0.12:
            continue
        up = rock.far((x, y, L3 + 6), UP, 50)
        if 6 < up < 46:
            k.put(f"DripDown{int(rng.integers(4))}", x, y, L3 + 6 + up + 0.25, rng.uniform(0, 360), min(1.5, up / 16, 0.35 + wet * rng.uniform(0.6, 2.2)))
            done += 1


def stones(k, rock, taken, rng, name, many, low, high):
    """Big stones that fell in the water by the shore, and come out of it."""
    m, r, _ = plan.ROOMS[name]
    done = 0
    for i in range(1500):
        a, d = rng.uniform(0, 6.28), math.sqrt(rng.uniform(0.0, 0.8))
        x, y = m[0] + math.cos(a) * d * r[0], m[1] + math.sin(a) * d * r[1]
        if done >= many or rock.value((x, y, L3 + 4)) > -2.5:
            continue
        deep = plan.WATER - rock.floor(x, y, L3 + 4)
        if low < deep < high and taken.free(x, y, L3, 2.5):
            size = rng.uniform(1.0, 1.5) + max(deep, 0) * 0.16
            inside.lie(k, rock, f"BoulderGrey{int(rng.integers(6))}", x, y, L3, rng.uniform(0, 360), size, sink=0.5)
            taken.add(x, y, L3, 3.2)
            done += 1
    return done


def lagoon(k, rock, taken, rng):
    """Only the lake: a beach of gravel to come to it, and water up to the walls."""
    k = k.of("Laguna")
    m, r, h = plan.ROOMS["Laguna"]
    water(k, rock, "Laguna")
    path = mine.WAYS["Orilla"].p[-1]
    taken.add(path[0], path[1], L3, 5)
    taken.add(path[0] + 2, path[1] - 14, L3, 5)
    drips(k, rock, rng, "Laguna", 85, 411)
    print("stones of the lake", stones(k, rock, taken, rng, "Laguna", 9, 1.0, 5.5), stones(k, rock, taken, rng, "Laguna", 4, -2.6, 0.6))
    many = 0
    for i in range(900):  # What the drops make under them, by the shore.
        a, d = rng.uniform(0, 6.28), rng.uniform(0.3, 0.97)
        x, y = m[0] + math.cos(a) * d * r[0], m[1] + math.sin(a) * d * r[1]
        if many >= 12 or rock.value((x, y, L3 + 5)) > -1.5:
            continue
        deep = plan.WATER - rock.floor(x, y, L3 + 4)
        if -2.8 < deep < 4 and taken.free(x, y, L3, 2.2) and math.hypot(x - path[0], y - path[1]) > 12:
            inside.lie(k, rock, f"DripUp{int(rng.integers(4))}", x, y, L3, rng.uniform(0, 360), rng.uniform(0.7, 1.1) + max(deep, 0) * 0.12, sink=0.4)
            taken.add(x, y, L3, 2.0)
            many += 1
    mouth = plan.WAYS["Sifon"][0][0]
    worms(k, rock, rng, (mouth[0], mouth[1] + 3), (15, 10), 26, 8)  # The most of them over where the tunnel starts: who looks up finds it.
    worms(k, rock, rng, m, (r[0] * 0.8, r[1] * 0.8), 16, 8)
    x, y = path[0] - 7, path[1] - 3
    k.put("Lantern", x, y, rock.floor(x, y, L3 + 4) - 0.05)
    k.light(x, y, L3 + 3, (1, 0.74, 0.44), 1.5, 40)
    for x, y, z, color, power, far in ((m[0] + 6, m[1] + 24, 15, (1, 0.86, 0.66), 1.6, 58), (m[0] - 34, m[1] - 2, 17, (0.5, 0.78, 0.95), 1.7, 60), (m[0] + 38, m[1] - 8, 16, (0.5, 0.78, 0.95), 1.6, 58), (mouth[0], mouth[1] + 4, 13, (0.25, 0.85, 0.95), 2.2, 50), (mouth[0], mouth[1], -11, (0.2, 0.8, 0.9), 1.6, 30)):
        k.light(x, y, L3 + z, color, power, far)


def siphon(k, rock):
    """All of it is under the water."""
    k = k.of("Tunel de agua")
    w = mine.WAYS["Sifon"]
    half, high = plan.WAYS["Sifon"][1:]
    for s in np.arange(4, w.long, 8):
        p, t = w.at(s)
        k.mark("Water", p[0], p[1], p[2] + high / 2, math.degrees(math.atan2(t[1], t[0])), kind="Tunnel", long=8, half=half + 2, high=high + 4)
    for s, power in ((14, 0.8), (34, 0.9), (54, 1.2)):
        p, _ = w.at(s)
        k.light(p[0], p[1], p[2] + 5, (0.2, 0.75, 0.85), power, 26)


def grotto(k, rock, taken, rng):
    """Nobody comes here but under the water."""
    k = k.of("Gruta secreta")
    m, r, h = plan.ROOMS["Gruta"]
    water(k, rock, "Gruta")
    for a, name in ((262, "MinerChest"), (222, "MilitaryCrate"), (305, "WoodenCrate")):
        inside.by_wall(k, rock, taken, name, m, a, name, 2.4, 2.6)
    for x, y, name, yaw in ((m[0] + 5, m[1] - 12, "Lantern", 0), (m[0] + 7.5, m[1] - 14, "PickLying", 40), (m[0] - 6, m[1] - 11, "Helmet", 200)):
        if taken.free(x, y, L3, 1):
            inside.lie(k, rock, name, x, y, L3, yaw)
            taken.add(x, y, L3, 1.2)
    k.light(m[0] + 5, m[1] - 12, L3 + 3, (1, 0.74, 0.44), 1.5, 36)
    drips(k, rock, rng, "Gruta", 26, 415)
    stones(k, rock, taken, rng, "Gruta", 4, 0.5, 4.5)
    worms(k, rock, rng, m, (r[0] * 0.8, r[1] * 0.8), 46, 8)
    for dx, dy, z, power in ((0, 8, 12, 2.4), (-14, -8, 11, 1.5), (14, -8, 11, 1.5)):
        k.light(m[0] + dx, m[1] + dy, L3 + z, (0.3, 0.85, 0.98), power, 46)


def build(k, rock, taken, rng):
    props(k.store)
    lagoon(k, rock, taken, rng)
    siphon(k, rock)
    grotto(k, rock, taken, rng)
