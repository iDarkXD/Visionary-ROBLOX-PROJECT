"""What an eye sees and a box does not: signs, screens and symbols that go over a window, a door or the edge of their wall, and loose
things that stand on an edge or a corner, or above the floor. audit.py uses it. watch() goes before building."""

import functools
from collections import defaultdict

import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import furniture
import kit
import neglect
import parts
import shapes

SKINS = ("grime", "soot", "ash", "crack", "scum", "murk", "bank_damp", "stained_dark", "rust_run")  # Painted over something: they hold nothing.
CLEAR = ("glass", "pic_glass")  # The start of the names of what one sees through.
FIXED = ("Fence", "Sign", "StreetLamp", "Flood", "Tape", "Pylon", "PostInsulator", "Conduit", "Louver", "Sinks", "Keypad", "BunkerLamp", "PanelLamp", "SlitWindow", "PlantWindow", "TurbineLouver", "Gantry", "RedLamp", "WireCoil", "Curtain", "Shrub", "Manipulator", "WallMedkit", "Board", "TarpSign")  # The start of the names of what is bolted, buried, hung or planted.
SOFT = ("Backpack", "Duffel", "Suitcase")  # Bags: nobody finds them standing.
FLAT = 0.05  # Studs. What is nearer than this to the floor touches it.

HUNG = {  # What has no wall behind on purpose: looked at one by one. Words of the sign ("" is a symbol), or the zone of the symbol.
    "VISIONARY  NUCLEAR  POWER  PLANT": "on its own frame, over the roof of the door", "ASSEMBLY POINT": "between two posts", "STAFF CAR PARK": "between two posts",
    "ALL PASSES MUST BE SHOWN": "hangs from the ceiling with two rods", "AUTHORISED PERSONNEL ONLY": "on the bars of the armory", "OPEN SHAFT": "on a railing", "NO STANDING ON THE CORE": "on a railing",
    "1": "on the bars of a cell", "2": "on the bars of a cell", "3": "on the bars of a cell", "4": "on the bars of a cell", "5": "on the bars of a cell",
    "Puente del canal": "on a post", "Interior piso 4": "over the door of the uranium, on its transom", "Reactor 1": "on the armored gate, that is shut",
}
RESTS = {
    ("Truck_1 quemado", "Zona del jefe"): "on its rims, sunk in the ground",  # What rests in another way than on a flat face, looked at one by one.
    ("GasMask", "Campamento muro"): "hangs from a rope", ("Helmet", "Campamento muro"): "hangs from a rope", ("GasMask", "Campamento centro"): "hangs from a rope",
    "Helicopter_0": "on its wheels", "Escort_0 quemado": "overturned, sunk in the ground", "HeliBody": "fell, sunk in its mound", "HeliTail": "fell, sunk in the ground", "PanelRecordersDead2": "leans on the desks",
}
LOOSE = ("MapSheet", "Cans", "Helmet", "GasMask", "MilitaryCrate", "Barrier", "HardHat", "BoxOpen", "Backpack", "Duffel", "Pills")  # A wall beside them does not hold them.
MUDDY = ("sludge", "glow", "land", "mud", "scum")  # Things sink a bit there.
WHEELS = ("Car", "Wagon", "Pickup", "Bus", "Ambulance", "FireEngine", "ArmoredCar", "Truck", "Escort", "Forklift")  # The arch of their wheels is a whole ring: its lowest part stays under the floor.
WATER = ("Canal agua", "Desembocadura", "Lago vegetación", "Boyas del lago", "Muelle del lago", "Camión del lago", "Cerca del lago")  # Zones where barrels float.

panels, holes = [], []  # (kind, words, zone, matrix, x0, z0, x1, z1, own solids), (matrix, x0, z0, x1, z1) with the wall on the plane y = 0.
_deep = [0]


def watch():
    """From now on, remembers every sign, screen, symbol and hole that is built."""

    def note(where, name, kind, box, words=lambda a: ""):
        old = getattr(where, name)

        @functools.wraps(old)
        def new(k, *a, **b):
            group = k.store.solids[k.zone] if k.prop is None else None
            if group is None or _deep[0]:
                return old(k, *a, **b)
            before = {m: len(q) for m, q in group.items()}
            _deep[0] += 1
            try:
                out = old(k, *a, **b)
            finally:
                _deep[0] -= 1
            own = [s for m, q in group.items() for s in q[before.get(m, 0) :]]
            m, flat = box(k, *a, **b)
            if m is not None and own:
                p = np.vstack([s[1] for s in own])
                q = (p - m[:3, 3]) @ m[:3, :3]
                panels.append((kind, words(a), k.zone, m, *q.min(0)[[0, 2]], *q.max(0)[[0, 2]], own))
            return out

        setattr(where, name, new)

    at = lambda k, x, y, z, yaw=0: k.m @ kit.turn(yaw, (x, y, z))
    note(parts, "sign", "sign", lambda k, words, x, y, z, w, h, yaw=0, *a, **b: (at(k, x, y, z, yaw), 0), lambda a: a[0])
    note(shapes, "plaque", "symbol", lambda k, x, y, z, yaw, r, *a, **b: (at(k, x, y, z, yaw), 0))
    note(furniture, "screen", "screen", lambda g, picture, w, h, x=0, y=0, z=0, yaw=0, pitch=0, frame="", deep=0.3: (at(g, x, y + 0, z, yaw) @ kit.turn(0, (0, deep, 0)), 0) if not pitch else (None, 0), lambda a: a[0])
    note(kit.Kit, "picture", "picture", lambda k, mat, w, h, where=(0, 0, 0), yaw=0, pitch=0, *a, **b: (at(k, *(b.get("at") or where), yaw), 0) if not pitch else (None, 0), lambda a: a[0])
    note(kit.Kit, "text", "text", lambda k, mat, words, x, y, z, size, yaw=0, flat=False, *a, **b: (at(k, x, y, z, yaw), 0) if not flat else (None, 0), lambda a: a[1])
    wall = kit.Kit.wall

    @functools.wraps(wall)
    def new(k, mat, start, end, z0, z1, thick, some=(), *a, **b):
        some = b.pop("holes", some)
        f = wall(k, mat, start, end, z0, z1, thick, some, *a, **b)
        if k.prop is None:
            long = float(np.hypot(end[0] - start[0], end[1] - start[1]))
            for h in some:
                x0, x1, low, high = max(0, h[0]), min(long, h[1]), max(h[2], z0), min(h[3], z1)
                if x1 - x0 > 0.3 and high - low > 0.3:
                    holes.append((f.m, x0, low, x1, high))
        return f

    kit.Kit.wall = new


def fan(faces):
    return [(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)]


class World:
    """All that was built, to throw rays at it: the solids in one tree, and each prop in one of its own."""

    def __init__(self, store):
        self.store = store
        points, faces, self.of, n = [], [], [], 0
        self.name = []
        signs = {id(s[1]) for q in panels for s in q[-1]}  # They do not hold each other.
        for zone, mats in store.solids.items():
            for mat, group in mats.items():
                if mat.startswith(SKINS):
                    continue
                for _, w, f, _ in group:
                    if id(w) in signs:
                        continue
                    t = fan(f)
                    points.append(w)
                    faces += [(a + n, b + n, c + n) for a, b, c in t]
                    self.of += [len(self.name)] * len(t)
                    self.name.append((zone, mat, id(w)))
                    n += len(w)
        self.tree = BVHTree.FromPolygons(np.vstack(points).tolist(), faces, all_triangles=True)
        self.props, lo, hi = {}, [], []
        for zone, name, m, tag in store.instances:
            if name not in self.props:
                self.props[name] = self.prop(store.props[name])
            v = self.props[name][0]
            if not len(v):
                v = np.zeros((1, 3)) - 1e4
            w = v[self.props[name][3]] @ m[:3, :3].T + m[:3, 3] if len(v) > 8 else v @ m[:3, :3].T + m[:3, 3]
            lo.append(w.min(0)), hi.append(w.max(0))
        self.low, self.high = np.array(lo), np.array(hi)
        self.weight = {}
        self.back = [np.linalg.inv(m) for _, _, m, _ in store.instances]

    def prop(self, p):
        points, faces, mats, n = [], [], [], 0
        some = [(mat, w, fan(f)) for mat, g in p["solids"].items() for _, w, f, _ in g]
        for mat, mesh in p.get("meshes", ()):
            v = np.empty(len(mesh.vertices) * 3)
            mesh.vertices.foreach_get("co", v)
            some.append((mat, v.reshape(-1, 3), fan([tuple(q.vertices) for q in mesh.polygons])))
        for mat, w, t in some:
            points.append(w)
            faces += [(a + n, b + n, c + n) for a, b, c in t]
            mats += [mat] * len(t)
            n += len(w)
        v = np.vstack(points) if points else np.zeros((0, 3))
        d = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float)
        ends = np.unique((v @ d.T).argmax(0)) if len(v) else np.zeros(0, int)
        ends = np.arange(len(v)) if len(v) < 3000 else ends
        return v, BVHTree.FromPolygons(v.tolist(), faces, all_triangles=True) if faces else None, mats, ends

    def middle(self, name):
        """Its middle, by how much surface there is at each side."""
        if name not in self.weight:
            v, tree, _, _ = self.props[name]
            p = self.store.props[name]
            t = [(w[a], w[b], w[c]) for g in p["solids"].values() for _, w, f, _ in g for a, b, c in fan(f)]
            for _, mesh in p.get("meshes", ()):
                t += [tuple(np.array(mesh.vertices[i].co) for i in q) for q in fan([tuple(q.vertices) for q in mesh.polygons])]
            t = np.array(t, float)
            area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
            self.weight[name] = (t.mean(1) * area[:, None]).sum(0) / area.sum()
        return self.weight[name]

    def ray(self, p, d, far, but=-1):
        """What is first on the way: (how far, material, prop or "", tag)."""
        p, d = np.asarray(p, float), np.asarray(d, float)
        best, hit = None, self.tree.ray_cast(Vector(p), Vector(d), far)
        if hit[0] is not None:
            best = (hit[3], self.name[self.of[hit[2]]][1], "", None)
        q = p + d * far
        a, b = np.minimum(p, q), np.maximum(p, q)
        for i in np.nonzero(((self.low <= b) & (self.high >= a)).all(1))[0]:
            if i == but:
                continue
            _, name, m, tag = self.store.instances[i]
            v, tree, mats, _ = self.props[name]
            if tree is None:
                continue
            n = self.back[i]
            e = n[:3, :3] @ d
            s = np.linalg.norm(e)
            hit = tree.ray_cast(Vector(n[:3, :3] @ p + n[:3, 3]), Vector(e / s), far * s)
            if hit[0] is not None and (best is None or hit[3] / s < best[0]):
                best = (hit[3] / s, mats[hit[2]], name, tag)
        return best


def walls(store, world, say=print):
    """Signs, screens and symbols with something behind them that is not a wall, or with something that comes out through them."""
    alive = {id(s[1]) for mats in store.solids.values() for g in mats.values() for s in g}
    ways = np.array([[*h[0][:3, 1], h[0][:3, 1] @ h[0][:3, 3]] for h in holes])
    found = []
    for kind, words, zone, m, x0, z0, x1, z1, own in panels:
        ids = {id(s[1]) for s in own}
        if not ids & alive:
            continue
        why = {}
        y = m[:3, 1]  # Into the wall.
        front = min(((s[1] - m[:3, 3]) @ y).min() for s in own)
        for q in panels:  # Two signs, one over the other.
            if q[3] is not m and q[2] == zone and np.linalg.norm(q[3][:3, 3] - m[:3, 3]) < 40 and q[3][:3, 1] @ y > 0.99 and abs((q[3][:3, 3] - m[:3, 3]) @ y) < 1:
                o = (q[3][:3, 3] - m[:3, 3]) @ m[:3, :3]
                if min(x1, q[6] + o[0]) - max(x0, q[4] + o[0]) > 0.05 and min(z1, q[7] + o[2]) - max(z0, q[5] + o[2]) > 0.05:
                    why["over another sign"] = q[1]
        near = np.nonzero((np.abs(ways[:, :3] @ y) > 0.99) & (np.abs(ways[:, :3] @ m[:3, 3] - ways[:, 3]) < 1.9))[0]
        for i in near:  # The holes of that wall, in the frame of the sign.
            n, a, c, b, e = holes[i]
            w = np.array([(a, 0, c, 1), (b, 0, e, 1)]) @ n.T
            q = (w[:, :3] - m[:3, 3]) @ m[:3, :3]
            u, v = min(q[1:, 0].max(), q[:, 0].max(), x1) - max(q[:, 0].min(), x0), min(q[:, 2].max(), z1) - max(q[:, 2].min(), z0)
            if u > 0.05 and v > 0.05 and not any(q in str(words) for q in ("HATCH", "OUT OF ORDER")):  # Those are on doors that are shut.
                why["over a hole"] = max(why.get("over a hole", 0), round(float(min(u, v)), 2))
        nx = max(5, min(15, int((x1 - x0) / 0.6)))
        nz = max(4, min(9, int((z1 - z0) / 0.5)))
        seen = defaultdict(int)
        for i in range(nx):
            for j in range(nz):
                u, v = x0 + 0.04 + (x1 - x0 - 0.08) * i / (nx - 1), z0 + 0.04 + (z1 - z0 - 0.08) * j / (nz - 1)
                if kind == "symbol" and np.hypot(u - (x0 + x1) / 2, v - (z0 + z1) / 2) > (x1 - x0) / 2:
                    continue
                p = m[:3, :3] @ (u, -0.02, v) + m[:3, 3]
                hit = world.ray(p, y, 1.6)
                seen["all"] += 1
                seen["nothing behind" if hit is None else "over glass" if hit[1].startswith(CLEAR) else "over a door" if hit[3] == "door" else "wall"] += 1
                hit = world.ray(m[:3, :3] @ (u, front - 0.5, v) + m[:3, 3], y, 0.48)
                if hit is not None:
                    seen["covered by " + (hit[2] or hit[1])] += 1
        for key, c in seen.items():
            if key not in ("all", "wall") and c / seen["all"] > 0.04:
                why[key] = round(c / seen["all"], 2)
        if why.get("over glass") == 1.0 and kind == "sign" and z1 - z0 < 1:  # The name of a room, on the transom of its glass.
            del why["over glass"]
        if (words if kind == "sign" else zone) in HUNG:
            why = {key: q for key, q in why.items() if key.startswith(("covered", "over another", "over glass"))}
        if why:
            found.append((zone, kind, words, np.round(m[:3, 3], 1).tolist(), [round(float(x1 - x0), 1), round(float(z1 - z0), 1)], why))
    say("SIGNS, SCREENS AND SYMBOLS", sum(1 for q in panels if {id(s[1]) for s in q[-1]} & alive), "WRONG", len(found))
    for q in sorted(found, key=str):
        say("  ", *q)
    return found


def hull(p):
    """The outline of some points of a plane, counterclockwise."""
    p = sorted(set(map(tuple, np.round(p, 4))))
    if len(p) < 3:
        return p
    out = []
    for some in (p, p[::-1]):
        line = []
        for q in some:
            while len(line) > 1 and (line[-1][0] - line[-2][0]) * (q[1] - line[-2][1]) - (line[-1][1] - line[-2][1]) * (q[0] - line[-2][0]) <= 1e-9:
                line.pop()
            line.append(q)
        out += line[:-1]
    return out


def thin(p):
    """How wide an outline is where it is narrowest."""
    if len(p) < 3:
        return 0.0
    q = np.array(p)
    e = np.roll(q, -1, 0) - q
    n = np.stack([-e[:, 1], e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None]
    return float(((q[None] - q[:, None]) * n[:, None]).sum(2).max(1).min())


def within(p, at):
    """How far inside an outline a point is; negative if it is out."""
    q = np.array(p)
    e = np.roll(q, -1, 0) - q
    n = np.stack([-e[:, 1], e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None]
    return float(((at - q) * n).sum(1).min())


def touch(world, i):
    """How the prop i rests: (gap to what is under it, how wide the patch that touches is, how far inside of it its middle is, its size)."""
    _, name, m, _ = world.store.instances[i]
    v, tree, _, _ = world.props[name]
    w = v @ m[:3, :3].T + m[:3, 3]
    low = w[:, 2].min()
    outline = np.array(hull(w[w[:, 2] < low + FLAT][:, :2]))
    middle = outline.mean(0)
    spots = [middle]
    for p, q in zip(outline, np.roll(outline, -1, 0)):
        n = max(1, min(12, int(np.linalg.norm(q - p) / 0.8)))
        spots += [p + (q - p) * j / n for j in range(n)]
        spots += [middle + (p + (q - p) * 0.5 - middle) * e for e in (0.35, 0.7, 0.97)]
    if len(spots) > 120:
        spots = [spots[int(j)] for j in np.linspace(0, len(spots) - 1, 120)]
    n, s = world.back[i], np.linalg.norm(m[:3, 0])
    up = n[:3, :3] @ (0, 0, 1)
    up /= np.linalg.norm(up)
    good, gaps, into = [], [], []
    for x, y in spots:
        x, y = np.array((x, y)) * 0.998 + middle * 0.002  # Not on the very edge.
        own = tree.ray_cast(Vector(n[:3, :3] @ (x, y, low - 0.2) + n[:3, 3]), Vector(up), (0.2 + FLAT + 0.01) / s)
        if own[0] is None:
            continue
        hit = world.ray((x, y, low + 0.45), (0, 0, -1), 12, but=i)
        gaps.append(99 if hit is None else hit[0] - 0.45)
        into.append(hit[1] if hit else "")
        if gaps[-1] < FLAT + 0.01:
            good.append((x, y))
    q = np.argsort(gaps)[len(gaps) // 3] if gaps else 0  # A third of it is at least as deep as this.
    world.deep = (gaps[q], into[q]) if gaps else (0, "")
    heavy = m[:3, :3] @ world.middle(name) + m[:3, 3]
    patch = hull(good) if good else []
    return min(gaps, default=0.0), thin(patch), within(patch, heavy[:2]) if len(patch) > 2 else -1.0, w.max(0) - w.min(0)


def faces(world, name):
    """The faces on which a thing can lie without falling: (direction out of it, corners), in its own frame."""
    if not hasattr(world, "lie"):
        world.lie = {}
    if name not in world.lie:
        v = world.props[name][0]
        b = bmesh.new()
        for p in np.unique(np.round(v, 3), axis=0):
            b.verts.new(p)
        bmesh.ops.convex_hull(b, input=b.verts)
        b.normal_update()
        planes = []
        for f in b.faces:
            n = np.array(f.normal)
            if np.linalg.norm(n) > 0.5:
                planes.append((round(f.calc_area(), 4), n, max(np.array(q.co) @ n for q in f.verts)))
        b.free()
        out = []
        for _, n, _ in sorted(planes, key=lambda q: -q[0]):
            if any(n @ q[0] > 0.9995 for q in out):
                continue
            h = (v @ n).max()
            p = v[v @ n > h - FLAT * 0.8]
            a = np.cross(n, (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0))
            a /= np.linalg.norm(a)
            e = np.cross(n, a)
            flat = hull(np.stack([p @ a, p @ e], 1))
            if len(flat) < 3 or thin(flat) < 0.25:
                continue
            c = world.middle(name)
            if within(flat, np.array((c @ a, c @ e))) > 0.04:
                out.append((n, p))
        world.lie[name] = out
    return world.lie[name]


FELL = ("Chair", "Armchair", "Bin", "Plant", "VestStand", "Monitor", "Locker", "FilingCabinet", "InstrumentCart", "Bench", "OfficeDesk", "Helmet", "WasteDrum")


def settle(store):
    """What fell lies on one of its faces, and not on the edge on which it was when it was turned."""
    some = [i for i, (_, name, m, tag) in enumerate(store.instances) if name.startswith(FELL) and name.split(" ")[0] not in ("LockerBank", "LockerBankOpen0", "LockerBankOpen1") and tag != "door" and m[2, 2] < 0.999 * np.linalg.norm(m[:3, 2])]
    world, count = World(store), 0
    for i in some * 3:  # Again, because one that moves can leave room for another.
        gap, wide, out, size = touch(world, i)
        if gap <= FLAT and wide >= 0.12 and out >= 0:
            continue
        zone, name, m, tag = store.instances[i]
        s = np.linalg.norm(m[:3, 0])
        r = m[:3, :3] / s
        lie = faces(world, name)
        if not lie:
            continue
        n, p = max(lie, key=lambda q: -(r @ q[0])[2])
        d = r @ n  # From there to straight down.
        axis, c = np.cross(d, (0, 0, -1)), -d[2]
        sin = np.linalg.norm(axis)
        q = np.eye(3)
        if sin > 1e-6:
            x, y, z = axis / sin
            t = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
            q = np.eye(3) + sin * t + (1 - c) * t @ t
        v = world.props[name][0]
        w = v @ m[:3, :3].T + m[:3, 3]
        centre = (w.min(0) + w.max(0)) / 2
        new = m.copy()
        new[:3, :3] = q @ m[:3, :3]
        u = v @ new[:3, :3].T
        new[:3, 3] = (*(centre - (u.min(0) + u.max(0)) / 2)[:2], w[:, 2].min() - u[:, 2].min())
        store.instances[i] = (zone, name, new, tag)
        world.back[i] = np.linalg.inv(new)
        u = u + new[:3, 3]
        world.low[i], world.high[i] = u.min(0), u.max(0)
        fall = min(max(touch(world, i)[0], -0.4), 0.6)
        new[2, 3] -= fall
        world.back[i] = np.linalg.inv(new)
        world.low[i, 2] -= fall
        world.high[i, 2] -= fall
        count += 1
        gap, wide, out, _ = touch(world, i)
        if gap <= FLAT and wide >= 0.12 and out >= 0:
            continue
        # On something small, as the foot of a table: a bit to one side, on the floor.
        at = new[:3, 3].copy()
        u = v @ new[:3, :3].T
        space = neglect.Space(store, (at - 14, at + 14))
        for far in (0.8, 1.6, 2.4, 3.2, 4.5, 6, 7.5, 9, 10.5):
            for turn in range(16):
                new[:3, 3] = at + (far * np.cos(turn * np.pi / 8), far * np.sin(turn * np.pi / 8), 0.3)
                a, b = space.boxes(name, new)
                hit = world.ray((*((a.min(0) + b.max(0)) / 2)[:2], b[:, 2].max() + 0.3), (0, 0, -1), 14, but=i)
                if hit is None:
                    continue
                floor = b[:, 2].max() + 0.3 - hit[0]
                new[2, 3] += floor - (u + new[:3, 3])[:, 2].min()
                a, b = space.boxes(name, new)
                a[:, 2] = np.maximum(a[:, 2], floor + 0.12)
                if not space.free(a, b, i):
                    continue
                world.back[i] = np.linalg.inv(new)
                world.low[i], world.high[i] = (u + new[:3, 3]).min(0), (u + new[:3, 3]).max(0)
                gap, wide, out, _ = touch(world, i)
                if abs(gap) <= FLAT and wide >= 0.12 and out >= 0:
                    break
            else:
                continue
            break
        else:
            new[:3, 3] = at
            world.back[i] = np.linalg.inv(new)
    return count


def resting(store, world, say=print):
    """Each prop, on what it rests: how far its lowest point is from what is under it, and whether what touches is a face."""
    found, held, count = defaultdict(list), defaultdict(int), 0
    for i, (zone, name, m, tag) in enumerate(store.instances):
        v = world.props[name][0]
        if not len(v) or tag == "door" or name.startswith(FIXED) or name in RESTS or (name, zone) in RESTS and (m[2, 3] > 13 or "quemado" in name) or zone in WATER and name.startswith(("Barrel", "Lake", "Truck_1")):
            continue
        count += 1
        w = v @ m[:3, :3].T + m[:3, 3]
        middle, at = (w.min(0) + w.max(0)) / 2, np.round(m[:3, 3], 1).tolist()
        gap, wide, out, size = touch(world, i)
        if world.deep[0] < -0.12 and not world.deep[1].startswith(MUDDY) and not name.startswith(WHEELS):
            found["SUNK"].append((name, zone, at, round(float(world.deep[0]), 2), world.deep[1]))
        elif gap > FLAT + 0.01 or wide < min(0.12, 0.25 * min(size[:2])) or out < 0:
            # Held by a wall or by a ceiling? Then it is not loose.
            a, b = w.min(0), w.max(0)
            grip = None
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)):
                d = np.array(d, float)
                reach = np.abs(d) @ (b - a) / 2
                for t in (0, 0.45, -0.45):
                    p = middle + np.array((0, 0, t * (b[2] - a[2]))) * (d[2] == 0)
                    hit = world.ray(p, d, reach + 0.35, but=i)
                    if hit:
                        grip = hit
                        break
                if grip:
                    break
            if grip and not name.startswith(LOOSE) and np.abs(m[2, 2]) > 0.999 * np.linalg.norm(m[:3, 2]):
                held[name] += 1
            elif gap > FLAT + 0.01:
                found["ABOVE THE FLOOR"].append((name, zone, at, round(float(gap), 2)))
            elif out < 0 and wide >= 0.12:
                found["ITS MIDDLE IS OUT OF ITS FEET"].append((name, zone, at, round(out, 2)))
            else:
                found["ON AN EDGE OR A CORNER"].append((name, zone, at, round(wide, 2)))
        elif name.startswith(SOFT) and size[2] > 0.8 * max(size[:2]):
            found["BAG THAT STANDS"].append((name, zone, at, round(float(size[2]), 2)))
    say("THINGS", count, "HELD BY WALLS OR CEILINGS", sum(held.values()))
    say("   ", dict(sorted(held.items(), key=lambda q: -q[1])))
    for title, some in found.items():
        say(title, len(some))
        by = defaultdict(list)
        for q in some:
            by[q[0]].append(q[1:])
        for name, q in sorted(by.items(), key=lambda q: -len(q[1])):
            say("  ", len(q), name, q[:4])
    return found
