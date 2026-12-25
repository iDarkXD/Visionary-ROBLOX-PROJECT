"""What the accident did to what still stands. It runs last, over what is already built, and always in the same way.

The wave went out of reactor 2 (plan.BLAST) and got weaker with the distance: see plan.DAMAGE.
"""

import math
import os

import numpy as np

import base
import kit
import mainbuilding
import plan
import reactors
import shapes
from land import TOP

ON = os.environ.get("REACTOR_DAMAGE", "1") == "1"
B = np.array(plan.BLAST, float)
GLASS = ("glass", "glass_armor", "glass_dark", "glass_clear")
breakage = base.breakage


def far(x, y):
    return float(np.hypot(x - B[0], y - B[1]))


def force(p, normal=None):
    """From 0 to 1: how hard it was hit, by how far it is and whether it looks to the reactor."""
    d = np.array(p[:2], float) - B
    l = np.hypot(*d)
    near = float(np.interp(l, (plan.DAMAGE[0], plan.DAMAGE[1], plan.DAMAGE[2], plan.DAMAGE[2] + 260), (1, 0.8, 0.42, 0.12)))
    if normal is None:
        return near
    return near * (0.22 + 0.78 * max(0.0, -float(np.dot(np.array(normal[:2], float), d / max(l, 1)))))


def glazing(d):
    """Every window. Those of the props have a few broken versions, and each copy takes one."""
    s, rng = d.store, d.rng

    def flat(one):
        local, world, faces, uv = one
        if len(world) != 8 or uv is not None:
            return False
        w, h, t = (np.linalg.norm(world[i] - world[0]) for i in (1, 4, 3))
        return t < 0.4 and w > 1.4 and h > 1.4

    for zone in list(s.solids):
        for mat in GLASS:
            new = []
            for one in s.solids[zone].get(mat, ()):
                w = one[1]
                n = np.cross(w[1] - w[0], w[4] - w[0]) if len(w) == 8 else None
                if not flat(one) or np.linalg.norm(n) < 1e-6:
                    new.append(one)
                    continue
                n = n / np.linalg.norm(n)
                bad = max(force(w.mean(0), n), force(w.mean(0), -n) * 0.4)
                if mat in ("glass_armor", "glass_clear"):
                    bad *= 0.55
                if zone.startswith("Interior piso") and zone[-1] in "1234":  # Who came later broke some too.
                    bad = float(np.interp(w[:, 0].mean(), (350, 590), (0.4, 0.16)))
                if rng.random() > bad * 1.5:
                    new.append(one)
                    continue
                glass, lines, (cols, rows, _, _) = d.shatter(one, min(0.9, bad))
                new += glass
                if lines:
                    s.solids[zone]["frost"] += lines
                d.open_window(zone, w, cols, rows)
            if new:
                s.solids[zone][mat] = new
    for name in ("PlantWindow", "SlitWindow"):
        for v, bad in enumerate((0.3, 0.6, 0.95)):
            p = s.props[name]
            q = {**p, "solids": {m: list(g) for m, g in p["solids"].items()}, "colliders": list(p["colliders"])}
            q["solids"].setdefault("frost", [])
            for mat in GLASS:
                new = []
                for one in q["solids"].get(mat, ()):
                    glass, lines, (cols, rows, _, _) = d.shatter(one, bad)
                    new += glass
                    q["solids"]["frost"] += lines
                    d.open_window(None, one[1], cols, rows, q["colliders"])
                q["solids"][mat] = new
            if name == "PlantWindow" and v:  # The blind fell from one end.
                keep = []
                turn, pin = breakage.rotation((0, 1, 0), (0, 8, -13)[v]), np.array([(0, -4, 4)[v], 1.45, 7.2])
                for one in q["solids"]["shell"]:
                    if rng.random() < 0.3 * v:
                        continue
                    keep.append(((one[0] - pin) * (0.93, 1, 1) @ turn.T + pin, (one[1] - pin) * (0.93, 1, 1) @ turn.T + pin, *one[2:]))
                q["solids"]["shell"] = keep
            s.props[f"{name} roto {v + 1}"] = {**q, "solids": {m: g for m, g in q["solids"].items() if g}}
    for i, (zone, name, m, tag) in enumerate(s.instances):
        if name not in ("PlantWindow", "SlitWindow"):
            continue
        f = force(m[:3, 3], -m[:3, 1])
        if zone == "Reactor 2":
            s.instances[i] = (zone, f"{name} roto 3", m, tag)
        elif rng.random() < 0.12 + f * 1.35:
            v = 1 + int(np.clip(rng.normal(f * 3.4 - 0.4, 0.6), 0, 2))
            s.instances[i] = (zone, f"{name} roto {v}", m, tag)


def wounds(d):
    """Bites in reactor 1, in the main building and in the mouth of the stack, and the cracks around them."""
    rx, ry = plan.BUILDINGS["reactor1"][2:4]
    H = reactors.H
    west = lambda y, z: breakage.on_wall(rx - H, ry + y, z, -90)
    south = lambda x, z: breakage.on_wall(rx + x, ry - H, z, 0)
    one = ["Reactor 1"]
    d.bite(west(-60, 57), 13, 9, 5, one, sides="b")
    d.bite(west(34, 57), 8, 6, 5, one, sides="b")
    d.bite(west(-11, 32), 6.5, 5.5, 5, one, opening=False)
    d.bite(south(-82, 40), 5, 8, 4, one, sides="r")
    mx, my = plan.BUILDINGS["main"][2:4]
    A, T = mainbuilding.A, mainbuilding.T
    main = ["Edificio principal fachada"]
    d.bite(breakage.on_wall(mx - A - T, my + 70, 88, -90), 6, 5, 4, main, sides="b")
    d.bite(breakage.on_wall(mx - A + 27.5, my - mainbuilding.B - T, 89, 0), 7, 4, 4, main, sides="b")
    limit = lambda x, y: 6 < y < 50 and abs(x) < H - 2
    for frame, n in ((breakage.on_wall(rx - H - 0.02, ry, 0, -90), 26), (breakage.on_wall(rx, ry - H - 0.02, 0, 0), 10)):
        for _ in range(n):
            d.crack("Reactor 1", frame, d.rng.uniform(-H + 6, H - 6), d.rng.uniform(8, 48), d.rng.uniform(0, 360), d.rng.uniform(6, 20), 0.28, limits=limit)
    for x in (-60, -34, 8, 40):
        d.soot("Reactor 1", breakage.on_wall(rx - H - 0.6, ry + x, 0, -90), 0, 20 + d.rng.uniform(-6, 10), d.rng.uniform(9, 17), 1.5, "grime")


def torched(d):
    """The vehicles of the convoys, as the plan says that they ended."""
    s, rng = d.store, d.rng
    x, y = plan.BUILDINGS["arena"][2:4]
    last = ("Truck_1", x + 44, y - 20, 58, "burnt")  # One that got as far as the reactor. Today one hides behind it.
    d.k.of("Zona del jefe").put(*last[:3], TOP, last[3])
    d.k.of("Zona del jefe").mark("Cover", *last[1:3], TOP, last[3], width=25)
    for name, x, y, yaw, state in [*plan.CONVOY_FIRST, *plan.CONVOY_GATE, last]:
        if state in ("ok", "left"):
            continue
        i = d.find(name, x, y, 3)
        roll = 0 if state == "burnt" else state
        d.lay(i, (0, 1, 0), roll, 0, floor=TOP, name=d.burnt(name), sink=0.3 if roll else 0.7)
        k = d.k.of("Daños convoy")
        shapes.soot(k, x, y, rng.uniform(15, 20), 0.34, "soot", int(abs(x)))
        for _ in range(14):
            a, r = rng.uniform(0, 6.28), rng.uniform(7, 15)
            u, v = x + math.cos(a) * r, y + math.sin(a) * r
            q = k.to(u, v, TOP + 0.04, rng.uniform(0, 360)).ghost()
            w, l = rng.uniform(0.4, 1.8), rng.uniform(0.5, 2.6)
            b = rng.uniform(0.1, 0.8)
            q.mesh("burnt", [(-w, -l, 0), (w, -l * 0.7, 0), (w * 0.8, l, b), (-w * 0.7, l * 0.8, b * 0.3)], [(0, 1, 2, 3), (3, 2, 1, 0)])


def debris(d):
    """Concrete and steel all around reactor 2: bigger and closer together near it. Ways and the zone of the boss stay clear."""
    rng = d.rng
    d.look()
    k = d.k.of("Escombros del reactor")
    ax, ay = plan.BUILDINGS["arena"][2:4]
    done = 0
    for _ in range(1500):
        a, r = rng.uniform(0, 2 * math.pi), 92 + abs(rng.normal(0, 125))
        x, y = B[0] + math.cos(a) * r, B[1] + math.sin(a) * r
        size = float(np.clip(rng.gamma(1.5, 2.2) * (1.5 - r / 420), 0.7, 11))
        if np.hypot(x - ax, y - ay) < 84 or not plan.FENCE[0] + 30 < x < 40 or not plan.FENCE[1] + 40 < y < plan.FENCE[3] - 30:
            continue
        if abs(y + 200) < 14 + size or abs(x + 815) < 15 + size or np.hypot(x + 330, y - 500) < 137 + size:
            continue
        if abs(x - ax) < 16 and y < ay:  # From the road to the zone.
            continue
        if not d.free(x, y, size * 0.7, 0.6, 8):
            continue
        shapes.chunk(k, rng, ("rubble", "rubble_dark", "concrete_burnt")[rng.integers(3)], x, y, 0.05, size, size > 2.4)
        done += 1
        if done > 420:
            break
    for x, y, w, h, t in ((-476, 176, 24, 16, 2.6), (-458, 26, 20, 26, 2.6), (-198, 210, 26, 17, 2.4), (-176, 96, 18, 13, 2.2), (-206, 6, 22, 15, 2.6), (-392, 262, 21, 14, 2.4), (-268, 246, 15, 11, 2), (-150, 10, 13, 10, 2)):
        if d.free(x, y, max(w, h) * 0.45, 0.8, 9):
            shapes.slab_piece(k, rng, "concrete_burnt", x, y, 0, w, h, t)
    for p, q in (((-470, 100, 0.2), (-446, 134, 2.4)), ((-190, 150, 0.2), (-160, 172, 0.2)), ((-236, 262, 0.2), (-206, 288, 2.8))):
        reactors.truss(k, "rust", p, q, 4.4)
        if q[2] > 1:  # The end that is up rests on a block.
            shapes.footing(k, "rubble", q[0] + (p[0] - q[0]) * 0.06, q[1] + (p[1] - q[1]) * 0.06, -0.2, q[2] - 0.3, 3.0, int(abs(q[0])))


def poles(d):
    """Lamps bend away from the reactor, and those of the dead side have no light."""
    s, rng = d.store, d.rng
    for i, (zone, name, m, tag) in enumerate(list(s.instances)):
        if name not in ("StreetLamp", "FloodMast", "Floodlight"):
            continue
        x, y = m[:2, 3]
        f = force((x, y))
        out = np.array([x, y]) - B
        out = out / np.hypot(*out)
        if rng.random() < f * 0.8:
            d.lean(i, 3 + rng.uniform(4, 22) * f, out)
        if rng.random() < f * 0.9 and name != "Floodlight":
            zone, _, n, tag = s.instances[i]
            s.instances[i] = (zone, d.dead(name), n, tag)


def ways(d):
    """Cracks in roads and yards."""
    import land

    paved = lambda x, y: any(a + 1 < x < c - 1 and b + 1 < y < e - 1 for a, b, c, e in land.ROADS + land.YARDS["yard"])
    f = breakage.on_floor(0, 0, TOP + 0.02)
    for _ in range(330):
        a, r = d.rng.uniform(0, 2 * math.pi), abs(d.rng.normal(0, 300)) + 60
        x, y = B[0] + math.cos(a) * r, B[1] + math.sin(a) * r
        if paved(x, y):
            d.crack("Terreno", f, x, y, d.rng.uniform(0, 360), d.rng.uniform(8, 26), d.rng.uniform(0.25, 0.5), limits=paved)


def sweep(d):
    """Bits of the ruins that ended with nothing under them."""
    s = d.store
    low, high, tag = [], [], []
    for zone, mats in s.solids.items():
        for mat, group in mats.items():
            for i, one in enumerate(group):
                low.append(one[1].min(0)), high.append(one[1].max(0)), tag.append((zone, mat, i))
    who = shapes.groups(np.array(low), np.array(high))
    size = np.bincount(who, minlength=len(who))
    lost = {}
    for i, (zone, mat, j) in enumerate(tag):
        if size[who[i]] < 12 and low[i][2] > 0.3 and zone.startswith(("Reactor 2", "Escombros")):
            lost.setdefault((zone, mat), set()).add(j)
    for (zone, mat), some in lost.items():
        s.solids[zone][mat] = [q for j, q in enumerate(s.solids[zone][mat]) if j not in some]


def build(k):
    if not ON:
        return
    import neglect

    neglect.build(k)
    d = breakage.Damage(k, 11)
    wounds(d)
    d.part()
    glazing(d)
    torched(d)
    debris(d)
    poles(d)
    ways(d)
    sweep(d)
