"""What is not held by anything, with the true shape of every piece and not only the box around it. Two pieces hold each other if they
cross or if there are less than NEAR studs between them; what is not joined to the ground that way, floats."""

from collections import Counter, defaultdict

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import kit

NEAR = 0.101
STEP = 0.5  # Between the points of an edge that are looked at.
DEBRIS = ("rebar", "crack", "grime", "soot", "ash", "broken", "broken_dark", "linen", "glass", "shell", "frost")


def fan(faces):
    return [(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)]


class Piece:
    __slots__ = ("points", "faces", "low", "high", "tag", "_tree", "_skin")

    def __init__(self, points, faces, tag):
        self.points, self.faces, self.tag, self._tree, self._skin = points, faces, tag, None, None
        self.low, self.high = points.min(0), points.max(0)

    @property
    def tree(self):
        if self._tree is None:
            self._tree = BVHTree.FromPolygons(self.points.tolist(), fan(self.faces), all_triangles=True)
        return self._tree

    @property
    def skin(self):
        """Its corners and points along its edges, close to one another: a long bar rests on things that are far from its ends."""
        if self._skin is None:
            e = np.array([(f[i - 1], f[i]) for f in self.faces for i in range(len(f)) if f[i - 1] < f[i]] or [(0, 0)])
            a, b = self.points[e[:, 0]], self.points[e[:, 1]]
            n = np.minimum(np.ceil(np.linalg.norm(b - a, axis=1) / STEP).astype(int), 400)
            out = [self.points]
            for m in np.unique(n[n > 1]):
                t = (np.arange(1, m) / m)[:, None, None]
                out.append((a[n == m] + (b - a)[n == m] * t).reshape(-1, 3))
            self._skin = np.vstack(out)
        return self._skin


def within(tree, p):
    """Whether a point is inside of a closed shape: rays to both sides find its skin from behind."""
    for d in ((0.03, 0.05, 1), (0.04, -0.03, -1)):
        hit = tree.ray_cast(Vector(p), Vector(d))
        if hit[0] is None or hit[1].dot(Vector(d)) < 0:
            return False
    return True


def touch(a, b, near=NEAR):
    if a.tree.overlap(b.tree):
        return True
    for p, q in ((a, b), (b, a)):
        some = p.skin[((p.skin > q.low - near) & (p.skin < q.high + near)).all(1)]
        for v in some if len(some) < 3000 else some[:: len(some) // 3000 + 1]:
            if q.tree.find_nearest(Vector(v), near)[0] is not None:
                return True
        if len(some) and within(q.tree, some[0]):
            return True
    return False


def join(pieces, near=NEAR):
    """The number of the group of each piece."""
    low, high = np.array([p.low for p in pieces]) - near, np.array([p.high for p in pieces])
    root = list(range(len(pieces)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    order = np.argsort(low[:, 0])
    active = np.empty(0, int)
    for i in order:
        active = active[high[active, 0] >= low[i, 0]]
        for j in active[((low[active, 1:] <= high[i, 1:]) & (high[active, 1:] >= low[i, 1:])).all(1)]:
            p, q = find(i), find(j)
            if p != q and touch(pieces[i], pieces[j], near):
                root[p] = q
        active = np.append(active, i)
    return np.array([find(i) for i in range(len(pieces))])


def gather(store):
    out = []
    for zone, mats in store.solids.items():
        for mat, group in mats.items():
            out += [Piece(w, f, (zone, mat, "")) for _, w, f, _ in group if len(w) and len(f)]
    shapes = {}
    for zone, name, m, _ in store.instances:
        if name not in shapes:  # In the pieces that would come apart if nothing outside held them.
            some = parts(store.props[name])
            who = join(some) if some else []
            shapes[name] = [[q for q, w in zip(some, who) if w == r] for r in sorted(set(who))]
        for group in shapes[name]:
            points, faces, n = [], [], 0
            for p in group:
                points.append(p.points)
                faces += [tuple(v + n for v in f) for f in p.faces]
                n += len(p.points)
            out.append(Piece(np.vstack(points) @ m[:3, :3].T + m[:3, 3], faces, (zone, group[0].tag, name)))
    return out


def parts(p):
    out = [Piece(w, f, mat) for mat, g in p["solids"].items() for _, w, f, _ in g if len(w) and len(f)]
    for mat, mesh in p.get("meshes", ()):
        v = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", v)
        out.append(Piece(v.reshape(-1, 3), [tuple(q.vertices) for q in mesh.polygons], mat))
    return out


def settle(store):
    """After breaking things: bars, cracks and papers that hold to nothing go away, and what is bigger gets a strut to the nearest
    thing that is held. Gives how many of each."""
    pieces = gather(store)
    who = join(pieces)
    ground = Counter(who[i] for i, p in enumerate(pieces) if p.tag[0] == "Terreno").most_common(1)[0][0]
    out, some = set(), defaultdict(list)
    for i, p in enumerate(pieces):
        if who[i] != ground:
            some[who[i]].append(p)
    tied = 0
    held = [p for i, p in enumerate(pieces) if who[i] == ground]
    for group in some.values():
        if all(p.tag[1] in DEBRIS and not p.tag[2] for p in group):
            out |= {id(p.points) for p in group}
            continue
        best = (2.0, None, None)
        for p in group:
            for q in held:
                if np.maximum(p.low - q.high, q.low - p.high).max() > best[0]:
                    continue
                for v in p.skin[:: max(1, len(p.skin) // 400)]:
                    at, _, _, d = q.tree.find_nearest(Vector(v), best[0])
                    if at is not None and d < best[0]:
                        best = (d, np.array(v), np.array(at), p.tag)
        assert best[1] is not None, (group[0].tag, group[0].low, group[0].high)
        d, a, b, tag = best
        e = (b - a) / max(d, 1e-6) * 0.15
        kit.Kit(store, tag[0]).ghost().rod("steel_dark", a - e, b + e, 0.16, sides=6)
        tied += 1
    for zone in list(store.solids):
        for mat in list(store.solids[zone]):
            store.solids[zone][mat] = [q for q in store.solids[zone][mat] if id(q[1]) not in out]
            if not store.solids[zone][mat]:
                del store.solids[zone][mat]
        if not store.solids[zone]:
            del store.solids[zone]
    return len(out), tied
