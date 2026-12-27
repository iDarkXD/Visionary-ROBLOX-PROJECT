"""What was found when walking the plant in the game, put right over what is already built and broken.

It is the last step, with dice of its own, so that nothing else changes: only what it touches has to go up to Roblox again.

- The roof of reactor 1, its edge and one of its pillars crossed the bridge, and an invisible wall closed its end.
- The lookout led nowhere: from its second floor one goes out to a terrace over the great window, and from there to the roof.
- The great window looks at reactor 2, but it was nearly whole.
"""

import math

import numpy as np

import base  # noqa: F401
import kit
import mainbuilding as main
import parts
import plan
import reactors

breakage = base.breakage
WINDOW = "Edificio principal ventanal"
FRONT = "Edificio principal fachada"


def like(one, world):
    """Other points of the same solid: what they are in the frame in which it was drawn, for its texture."""
    local, old, _, _ = one
    m = np.linalg.lstsq(np.c_[old, np.ones(len(old))], local, rcond=None)[0]
    return np.c_[world, np.ones(len(world))] @ m


def cut(s, zone, mats, low, high, floor=None):
    """Takes the box low..high out of the solids of a zone. floor: what is under it stays, up to there."""
    low, high = np.array(low, float), np.array(high, float)
    count = 0
    for mat in mats:
        out = []
        for one in s.solids[zone][mat]:
            w = one[1]
            a, b = w.min(0), w.max(0)
            if (a >= high - 1e-3).any() or (b <= low + 1e-3).any():
                out.append(one)
                continue
            count += 1
            k = int(np.argmax(np.where(a < low - 1e-3, low - a, 0) + np.where(b > high + 1e-3, b - high, 0) - np.array([0, 0, 1e6])))
            if a[k] < low[k] - 1e-3 or b[k] > high[k] + 1e-3:
                assert len(w) == 8, (zone, mat, a, b)
                for u, v in ((a[k], low[k]), (high[k], b[k])):
                    if v - u > 1e-3:
                        q = w.copy()
                        q[:, k] = np.where(np.abs(w[:, k] - a[k]) < 1e-3, u, v)
                        out.append((like(one, q), q, one[2], one[3]))
            if floor is not None and a[2] < floor - 1e-3:
                q = w.copy()
                q[:, k] = np.clip(q[:, k], low[k], high[k])
                q[:, 2] = np.minimum(q[:, 2], floor)
                out.append((like(one, q), q, one[2], one[3]))
        s.solids[zone][mat] = out
    return count


def cut_colliders(s, zone, low, high, floor=None):
    """The same with the invisible blocks, those that are straight."""
    low, high = np.array(low, float), np.array(high, float)
    out, count = [], 0
    for one in s.colliders:
        z, c, t, size = one
        t = np.array(t)
        e = np.abs(t) @ size / 2
        a, b = c - e, c + e
        if z != zone or (a >= high - 1e-3).any() or (b <= low + 1e-3).any() or not np.allclose(np.abs(t).max(0), 1, atol=1e-3):
            out.append(one)
            continue
        count += 1
        put = lambda a, b: out.append((zone, (a + b) / 2, np.eye(3), b - a)) if (b - a).min() > 0.02 else None
        for k in (0, 1):  # What is at each side, and then what is left of the middle.
            if a[k] < low[k]:
                q = b.copy()
                q[k] = low[k]
                put(a.copy(), q)
                a[k] = low[k]
            if b[k] > high[k]:
                q = a.copy()
                q[k] = high[k]
                put(q, b.copy())
                b[k] = high[k]
        if floor is not None and a[2] < floor:
            put(a, np.array([b[0], b[1], min(b[2], floor)]))
    s.colliders[:] = out
    return count


def lower(s, zone, mat, low, high, floor):
    """The faces of a mesh inside the rectangle low..high go down to the floor."""
    out = []
    for one in s.solids[zone][mat]:
        w = one[1]
        if (w.min(0)[:2] > high[:2]).any() or (w.max(0)[:2] < low[:2]).any():
            out.append(one)
            continue
        points, faces = [], []

        def add(poly, down):
            if len(poly) < 3:
                return
            q = np.array(poly)
            if down:
                q[:, 2] = np.minimum(q[:, 2], floor)
            faces.append(tuple(range(len(points), len(points) + len(q))))
            points.extend(q)

        def split(poly, k, at):
            """Those of less than at, and those of more."""
            parts_ = [], []
            for p, q in zip(poly, poly[1:] + poly[:1]):
                for side, sign in ((0, 1), (1, -1)):
                    if sign * (p[k] - at) <= 0:
                        parts_[side].append(p)
                if (p[k] - at) * (q[k] - at) < 0:
                    x = p + (q - p) * (at - p[k]) / (q[k] - p[k])
                    parts_[0].append(x)
                    parts_[1].append(x)
            flat = lambda poly: len(poly) > 2 and np.ptp(np.array(poly)[:, k]) > 1e-6
            return [poly if flat(poly) else [] for poly in parts_]

        for f in one[2]:
            poly = [w[i] for i in f]
            q = np.array(poly)
            if (q.max(0)[:2] <= low[:2]).any() or (q.min(0)[:2] >= high[:2]).any():
                add(poly, False)
                continue
            for k in (0, 1):
                for at, keep in ((low[k], 1), (high[k], 0)):
                    if poly and np.ptp(np.array(poly)[:, k]) > 1e-6:
                        two = split(poly, k, at)
                        add(two[1 - keep], False)
                        poly = two[keep]
            if poly:
                add(poly, True)
        points = np.array(points)
        out.append((like(one, points), points, faces, None))
    s.solids[zone][mat] = out


def bridge(k):
    s = k.store
    x, y = plan.BUILDINGS["reactor1"][2:4]
    floor, wide, H, R = reactors.DECK, 7.55, reactors.H, reactors.R
    low, high = np.array([x + R - 2.2, y - wide, floor - 0.1]), np.array([x + H + 3, y + wide, floor + 12])
    zone = "Reactor 1"
    n = cut(s, zone, ("wall", "coping", "smooth"), (x + H - 3, y - wide, floor + 0.01), high, floor - 1.7)
    for mat in ("gravel",):
        lower(s, zone, mat, low, high, floor + 0.02)
    m = cut_colliders(s, zone, (x + R - 2.2, y - wide, floor + 0.01), high, floor)
    # The end of the bridge was shut by blocks that are not seen, and the wall of the north had none.
    a = lambda q: math.degrees(math.atan2(q[1][1] - y, q[1][0] - x))
    r = lambda q: math.hypot(q[1][0] - x, q[1][1] - y)
    ring = [q for q in s.colliders if q[0] == zone and abs(r(q) - (R - 0.8)) < 0.1 and abs(q[1][2] - (floor + reactors.DRUM) / 2) < 0.1]
    door = [q for q in ring if abs(a(q)) < 8.5]
    s.colliders[:] = [q for q in s.colliders if not any(q is p for p in door)]
    q = k.of(zone).to(x, y)
    w = R * math.pi / 64 + 0.1
    for i in range(64):
        at = 360 * (i + 0.5) / 64
        if 75 <= at <= 105:
            q.to(0, 0, 0, at).collide(R - 1.6, -w, floor, R, w, reactors.DRUM)
        if abs((at + 180) % 360 - 180) < 8.5:  # Over the door.
            q.to(0, 0, 0, at).collide(R - 1.6, -w, floor + 13, R, w, reactors.DRUM)
    print("remedy: bridge", n, m, len(door))


def scope(store):
    """Two big eyes on a post, to look at the reactors from afar: 5 high, and it looks to -y."""
    p = kit.prop(store, "OverlookScope")
    p.rod("steel_dark", (0, 0, 0), (0, 0, 0.3), 1.0, sides=16)
    p.rod("steel_grey", (0, 0, 0.3), (0, 0, 3.7), 0.28, sides=12)
    p.collide(-0.6, -0.6, 0, 0.6, 0.6, 5.2)
    g = p.ghost()
    g.box("steel_dark", -0.95, -0.3, 3.6, 0.95, 0.3, 3.85)
    for s in (-1, 1):
        g.box("steel_dark", s * 0.95 - 0.09, -0.3, 3.6, s * 0.95 + 0.09, 0.3, 4.75)
        g.rod("steel_navy", (s * 0.42, -1.5, 4.66), (s * 0.42, 0.9, 4.5), 0.4, 0.33, 14)
        g.rod("steel_dark", (s * 0.42, -1.75, 4.68), (s * 0.42, -1.45, 4.66), 0.46, sides=14)
        g.rod("glass_dark", (s * 0.42, -1.78, 4.68), (s * 0.42, -1.74, 4.68), 0.38, sides=14)
        g.rod("rubber", (s * 0.42, 0.9, 4.5), (s * 0.42, 1.2, 4.48), 0.24, sides=12)
    g.box("steel_navy", -0.5, -0.9, 4.4, 0.5, 0.5, 4.72)
    g.rod("steel_dark", (-0.95, 0, 4.55), (0.95, 0, 4.55), 0.1, sides=8)


def lookout(k):
    s = k.store
    mx, my = plan.BUILDINGS["main"][2:4]
    b = k.of(WINDOW).to(mx, my)
    up, top = main.level(5) + main.CAB, main.level(main.FLOORS + 1)
    x0, x1 = -main.A - main.T - 12, -main.A - main.T
    south, north, end = main.LOOKOUT, -main.B + 16, main.VIEW[1] - 9
    # The glass that looked to the terrace.
    mine = lambda c, e: mx + x0 - 0.3 < c[0] < mx + x1 + 0.3 and abs(c[1] - my - north) < 0.12 + 0.2 * e and up < c[2] < up + 11.45
    gone = 0
    for mat, some in s.solids[WINDOW].items():
        keep = []
        for one in some:
            w = one[1]
            c = (w.min(0) + w.max(0)) / 2
            if mine(c, np.ptp(w[:, 0]) > 1) and w[:, 2].min() > up - 0.05 and np.ptp(w[:, 1]) < 1.3:
                gone += 1
            else:
                keep.append(one)
        s.solids[WINDOW][mat] = keep
    before = len(s.colliders)
    s.colliders[:] = [q for q in s.colliders if not (q[0] == WINDOW and mine(q[1], True) and q[3][1] < 1)]
    d0, d1, tall = x0 + 1.2, x0 + 6.8, 9.4  # The door, between a bit of wall and a window.
    w = b.to(0, north, up)
    w.box("clad", x0, -0.3, 0.1, d0, 0.3, 11.4)
    w.box("clad", d0, -0.3, tall, x1, 0.3, 11.4)
    w.box("clad", d1, -0.3, 0.1, x1, 0.3, 2.6)
    w.ghost().box("steel", d1, -0.6, 2.6, x1 + 0.2, 0.5, 3)
    parts.window(w.to((d1 + x1) / 2, 0, 3), x1 - d1, tall - 3, 1, 1, "steel_dark", "glass_clear", 0.35, 0.5, 0.2)
    parts.doorway(w.to((d0 + d1) / 2, 0, 0.06, 180), d1 - d0, tall - 0.06, 0.6, "DoorGrey", 82)
    # The terrace: plates over the roof of the great window, and its railing, up to where the wall comes in.
    g = b.ghost()
    g.box("plate", x0 + 0.3, north + 0.3, up, x1 - 0.4, end, up + 0.08)
    parts.rail(b, [(x0 + 0.35, north + 0.4), (x0 + 0.35, end - 0.2), (x1 - 0.5, end - 0.2)], up + 0.08, 3.8)
    # And the way through the edge of the roof, with a step at each side.
    y0, y1 = -46.0, -38.0
    low, high = (mx + x1 - 0.9, my + y0, up + 0.05), (mx - main.A + 0.4, my + y1, top + 5)
    n = cut(s, FRONT, ("wall", "clad", "coping"), low, high, up + 0.02)
    m = cut_colliders(s, FRONT, (low[0], low[1], top + 0.01), high, top)
    b.box("plate", x1 - 2.2, y0, up, x1 - 0.4, y1, up + 0.55)
    b.box("plate", x1 - 0.4, y0, up, -main.A + 0.6, y1, top + 0.1)
    for y in (y0, y1):
        g.box("coping", x1 - 0.7, y - 0.35, up, -main.A + 0.05, y + 0.35, top + 4.9)
    g.box("plate_yellow", x1 - 2.25, y0, up + 0.5, x1 - 1.95, y1, up + 0.58)
    # What one goes there for.
    scope(s)
    for x, y, a in ((x0 + 2.6, south + 13, -72), (x0 + 2.6, -88, -72), (x0 + 2.4, -22, -90), (x0 + 2.4, 24, -96)):
        b.put("OverlookScope", x, y, up + (0.08 if y > north else 0.06), a)
    b.put("FieldTable", x1 - 2.2, south + 14, up + 0.06, 90)
    b.put("FieldRadio", x1 - 2.2, south + 15, up + 3.0, 90)
    b.put("MilitaryCrate", x1 - 2.4, south + 24, up + 0.06, 90)
    b.put("BunkerLamp", (d0 + d1) / 2, north + 0.3, up + 10.2, 180)
    print("remedy: lookout", gone, before - len(s.colliders), n, m)


def windows(k):
    """The blast of reactor 2 came in through here: there is hardly a pane left, and the teeth of the rest."""
    s = k.store
    d = breakage.Damage(k, 29)
    blast = np.array(plan.BLAST, float)
    count = whole = 0
    new = []
    for one in s.solids[WINDOW].get("glass_clear", ()):
        w = one[1]
        if len(w) != 8 or np.linalg.norm(w[1] - w[0]) < 1.4 or np.linalg.norm(w[4] - w[0]) < 1.4 or np.linalg.norm(w[3] - w[0]) > 0.4:
            new.append(one)
            continue
        n = np.cross(w[1] - w[0], w[4] - w[0])
        n = n / np.linalg.norm(n)
        to = blast - w.mean(0)[:2]
        facing = abs(float(np.dot(n[:2], to / np.linalg.norm(to))))
        bad = float(np.clip(0.42 + 0.5 * facing + d.rng.normal(0, 0.1), 0.35, 0.97))
        cols, rows = s.panes.get(id(one[0]), (1, 1))
        if (cols, rows) == (1, 1) and np.linalg.norm(w[1] - w[0]) > 6:
            cols = 2
            s.panes[id(one[0])] = (2, 1)
        glass, lines, (cols, rows, _, _) = d.shatter(one, bad)
        new += glass
        s.solids[WINDOW]["frost"] += lines
        d.open_window(WINDOW, w, cols, rows)
        count += 1
    s.solids[WINDOW]["glass_clear"] = new
    for i, (zone, name, m, tag) in enumerate(s.instances):  # And those of the same wall that were still whole.
        if zone == FRONT and name == "PlantWindow" and abs(m[0, 3] - (plan.BUILDINGS["main"][2] - main.A - main.T)) < 1:
            if d.rng.random() < 0.85:
                s.instances[i] = (zone, f"{name} roto {1 + d.rng.integers(1, 3)}", m, tag)
                whole += 1
    print("remedy: windows", count, whole)


def build(k):
    bridge(k)
    lookout(k)
    windows(k)
