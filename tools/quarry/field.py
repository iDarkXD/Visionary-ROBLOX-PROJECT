"""Rock as a field: a number at each point of a grid, more than zero inside the stone. Its skin is what one sees.

With it caves have no seams, and faces, ledges and rubble come out of the same rules. Distances are in studs.
"""

import math

import bpy
import numpy as np

import emit
import mats

MOST = 14000  # Triangles of a block. Roblox takes up to 20,000.


# ------------------------------------------------------------------------------- Chance


def table(seed, n=64, dims=3):
    return np.random.default_rng(seed).uniform(-1, 1, (n,) * dims).astype(np.float32)


_tables = {}


def _table(seed, dims):
    if (seed, dims) not in _tables:
        _tables[seed, dims] = table(seed, 64 if dims == 3 else 256, dims)
    return _tables[seed, dims]


def noise(seed, step, *p):
    """Smooth hills between -1 and 1, one every `step` studs; step may be one number or one for each axis."""
    t = _table(seed, len(p))
    n = t.shape[0]
    steps = step if isinstance(step, (tuple, list)) else (step,) * len(p)
    index, part = [], []
    for v, s in zip(p, steps):
        v = np.asarray(v, np.float32) / s
        i = np.floor(v)
        f = v - i
        part.append(f * f * (3 - 2 * f))
        index.append(i.astype(np.int32) % n)
    out = 0
    for corner in range(2 ** len(p)):
        weight, where = 1, []
        for a in range(len(p)):
            up = corner >> a & 1
            weight = weight * (part[a] if up else 1 - part[a])
            where.append((index[a] + up) % n)
        out = out + weight * t[tuple(where)]
    return out


def cells(seed, *whole):
    """A number between -1 and 1 for each cell, given by whole numbers."""
    t = _table(seed, 3)
    where = [np.asarray(w, np.int32) % 64 for w in whole]
    while len(where) < 3:
        where.append(np.zeros_like(where[0]))
    return t[tuple(np.broadcast_arrays(*where))]


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blend(a, b, k):
    """The least of both, with a round meeting of about k studs."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


# ------------------------------------------------------------------------------- Ways


class Way:
    """A line through points (x, y, z): where each point of the ground is beside it."""

    def __init__(self, points, step=4.0, tight=False):
        p = np.array(points, float)
        if len(p) > 2 and not tight:
            q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
            out = []
            for i in range(1, len(q) - 2):
                n = max(2, int(np.linalg.norm(q[i + 1] - q[i]) / step))
                t = np.linspace(0, 1, n, endpoint=False)[:, None]
                out.append(0.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t**2 + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t**3))
            p = np.vstack(out + [p[-1:]])
        else:
            out = []
            for a, b in zip(p, p[1:]):
                n = max(1, int(np.linalg.norm(b - a) / step))
                out.append(a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None])
            p = np.vstack(out + [p[-1:]])
        self.p = p
        self.s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))])
        self.long = float(self.s[-1])

    def at(self, s):
        """The point, and the direction there (level)."""
        p = np.array([np.interp(s, self.s, self.p[:, i]) for i in range(3)])
        a = [np.interp(s - 1.5, self.s, self.p[:, i]) for i in range(2)]
        b = [np.interp(s + 1.5, self.s, self.p[:, i]) for i in range(2)]
        t = np.array(b) - np.array(a)
        return p, t / max(np.hypot(*t), 1e-6)

    def yaw(self, s):
        t = self.at(s)[1]
        return math.degrees(math.atan2(t[1], t[0]))

    def beside(self, x, y):
        """For a grid of points: how far aside (more than zero at the left), how far along, and the height of the way there."""
        shape = np.broadcast(x, y).shape
        x, y = np.broadcast_arrays(x, y)
        best = np.full(shape, 1e9, np.float32)
        side, along, high = np.zeros(shape, np.float32), np.zeros(shape, np.float32), np.zeros(shape, np.float32)
        for i in range(len(self.p) - 1):
            a, b = self.p[i], self.p[i + 1]
            d = b[:2] - a[:2]
            long = float(np.hypot(*d))
            if long < 1e-6:
                continue
            d = d / long
            u, v = x - a[0], y - a[1]
            t = np.clip(u * d[0] + v * d[1], 0, long)
            q = np.hypot(u - t * d[0], v - t * d[1])
            near = q < best
            best[near] = q[near]
            side[near] = np.sign(d[0] * v - d[1] * u)[near]
            along[near] = (self.s[i] + t)[near]
            high[near] = (a[2] + (b[2] - a[2]) * t / long)[near]
        return best * np.where(side == 0, 1, side), along, high


# ------------------------------------------------------------------------------- Skin


def skin(f, low, step):
    """Quads around the solid part of a grid, that look out of it. low: its first corner."""
    solid = f > 0
    nx, ny, nz = f.shape
    total = np.zeros((nx - 1, ny - 1, nz - 1), np.uint8)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                total += solid[i : nx - 1 + i, j : ny - 1 + j, k : nz - 1 + k]
    mixed = (total > 0) & (total < 8)
    where = np.argwhere(mixed)
    number = np.full(mixed.shape, -1, np.int32)
    number[mixed] = np.arange(len(where))
    corner = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                corner[i, j, k] = f[where[:, 0] + i, where[:, 1] + j, where[:, 2] + k]
    points, many = np.zeros((len(where), 3)), np.zeros(len(where))
    for axis in range(3):
        for u in (0, 1):
            for v in (0, 1):
                a = [u, v]
                a.insert(axis, 0)
                b = [u, v]
                b.insert(axis, 1)
                fa, fb = corner[tuple(a)], corner[tuple(b)]
                cross = (fa > 0) != (fb > 0)
                t = np.where(cross, fa / np.where(cross, fa - fb, 1), 0)
                p = np.tile(np.array(a, float), (len(where), 1))
                p[:, axis] += t
                points += p * cross[:, None]
                many += cross
    points = (points / many[:, None] + where) * step + np.array(low, float)
    quads = []
    for axis in range(3):
        cut = [slice(None)] * 3
        cut[axis] = slice(0, -1)
        nxt = [slice(None)] * 3
        nxt[axis] = slice(1, None)
        a, b = solid[tuple(cut)], solid[tuple(nxt)]
        edge = np.argwhere(a != b)
        o1, o2 = [(1, 2), (2, 0), (0, 1)][axis]
        inside = (edge[:, o1] > 0) & (edge[:, o2] > 0) & (edge[:, o1] < f.shape[o1] - 1) & (edge[:, o2] < f.shape[o2] - 1)
        edge = edge[inside]
        first = solid[tuple(edge.T)]
        ids = []
        for d1, d2 in ((1, 1), (0, 1), (0, 0), (1, 0)):
            c = edge.copy()
            c[:, o1] -= d1
            c[:, o2] -= d2
            ids.append(number[tuple(c.T)])
        q = np.stack(ids, 1)
        q[~first] = q[~first][:, ::-1]
        quads.append(q)
    return points, np.vstack(quads)


def simplify(points, faces, ratio, walls=False, keep=None):
    """Fewer triangles where the skin is flat. walls: takes them before from the floors. keep: points of the floor to be as careful with as with walls. Gives triangles."""
    mesh = bpy.data.meshes.new("skin")
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set("co", points.astype(np.float32).ravel())
    n = faces.shape[1]
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set("loop_start", np.arange(0, faces.size, n, dtype=np.int32))
    mesh.update(calc_edges=True)
    ob = bpy.data.objects.new("skin", mesh)
    bpy.context.scene.collection.objects.link(ob)
    if ratio < 1:
        d = ob.modifiers.new("d", "DECIMATE")
        d.ratio, d.use_collapse_triangulate = ratio, True
        if walls:
            n = np.cross(points[faces[:, 2]] - points[faces[:, 0]], points[faces[:, 3]] - points[faces[:, 1]])
            up = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-9)
            weight = np.zeros(len(points))
            for i in range(4):
                np.maximum.at(weight, faces[:, i], 1 - smooth(0.6, 0.95, up))
            if keep is not None:
                weight[keep] = 1
            group = ob.vertex_groups.new(name="walls")
            for level in range(11):
                ids = np.flatnonzero(np.round(weight * 10) == level)
                if len(ids):
                    group.add(ids.tolist(), level / 10, "REPLACE")
            d.vertex_group, d.invert_vertex_group, d.vertex_group_factor = "walls", True, 6
    t = ob.modifiers.new("t", "TRIANGULATE")
    t.quad_method = "SHORTEST_DIAGONAL"
    done = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    p = np.empty(len(done.vertices) * 3, np.float32)
    done.vertices.foreach_get("co", p)
    f = np.empty(len(done.loops), np.int32)
    done.loops.foreach_get("vertex_index", f)
    p, f = p.reshape(-1, 3).astype(float), f.reshape(-1, 3)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(mesh)
    return p, f


def normals(points, tris):
    """Of the faces (not of length one: as long as the face is big) and of the points."""
    n = np.cross(points[tris[:, 1]] - points[tris[:, 0]], points[tris[:, 2]] - points[tris[:, 0]])
    out = np.zeros_like(points)
    for i in range(3):
        np.add.at(out, tris[:, i], n)
    return n, out / np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]


class Rock:
    """A skin with a material for each triangle, in blocks of less than MOST triangles."""

    made = []

    def __init__(self, zone, points, tris, kinds, names, uv, tile=120, crisp=0.35):
        """kinds: for each triangle, which of names. uv(points of the corners, face normals) -> studs. crisp: 0 round, 1 flat."""
        self.zone, self.points, self.tris, self.kinds, self.names = zone, points, tris, kinds, names
        self.uv, self.tile, self.crisp = uv, tile, crisp
        Rock.made.append(self)

    def pieces(self):
        middle = self.points[self.tris].mean(1)
        square = np.floor(middle[:, :2] / self.tile).astype(int)
        key = self.kinds * 1000003 + (square[:, 0] + 500) * 1009 + square[:, 1] + 500
        for value in np.unique(key):
            ids = np.flatnonzero(key == value)
            yield from self._halves(ids, middle)

    def _halves(self, ids, middle):
        if len(ids) <= MOST:
            yield ids
            return
        m = middle[ids]
        axis = int(np.argmax(np.ptp(m, axis=0)))
        order = ids[np.argsort(m[:, axis], kind="stable")]
        half = len(order) // 2
        yield from self._halves(order[:half], middle)
        yield from self._halves(order[half:], middle)

    def emit(self, top):
        where = emit.collection(self.zone, top)
        face, point = normals(self.points, self.tris)
        flat = face / np.maximum(np.linalg.norm(face, axis=1), 1e-9)[:, None]
        corner = point[self.tris] * (1 - self.crisp) + flat[:, None, :] * self.crisp
        corner /= np.maximum(np.linalg.norm(corner, axis=2), 1e-9)[:, :, None]
        uv = self.uv(self.points[self.tris], flat)
        count = {}
        triangles = 0
        for ids in self.pieces():
            mat = self.names[self.kinds[ids[0]]]
            used, local = np.unique(self.tris[ids], return_inverse=True)
            local = local.reshape(-1, 3)
            p = self.points[used]
            centre = (p.min(0) + p.max(0)) / 2
            count[mat] = count.get(mat, 0) + 1
            mesh = bpy.data.meshes.new(f"{self.zone} {mat} {count[mat]}")
            mesh.vertices.add(len(p))
            mesh.vertices.foreach_set("co", (p - centre).astype(np.float32).ravel())
            mesh.loops.add(local.size)
            mesh.loops.foreach_set("vertex_index", local.ravel().astype(np.int32))
            mesh.polygons.add(len(local))
            mesh.polygons.foreach_set("loop_start", np.arange(0, local.size, 3, dtype=np.int32))
            layer = mesh.uv_layers.new(name="UVMap")
            layer.data.foreach_set("uv", (uv[ids] / mats.scale(mat)).astype(np.float32).ravel())
            mesh.materials.append(mats.get(mat))
            mesh.update(calc_edges=True)
            mesh.shade_smooth()
            mesh.normals_split_custom_set(corner[ids].reshape(-1, 3).tolist())
            ob = bpy.data.objects.new(mesh.name, mesh)
            ob.location = centre
            ob["zone"], ob["alias"], ob["rock"] = self.zone, mat, 1
            where.objects.link(ob)
            triangles += len(ids)
        return triangles


def box_uv(p, n):
    """Seen along the axis that each face looks to."""
    axis = np.argmax(np.abs(n) * (1.0, 1.0, 0.9), axis=1)
    out = np.empty(p.shape[:2] + (2,))
    for a, pair in ((0, (1, 2)), (1, (0, 2)), (2, (0, 1))):
        out[axis == a] = p[axis == a][:, :, pair]
    return out
