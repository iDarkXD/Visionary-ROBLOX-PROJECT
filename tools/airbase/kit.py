"""Geometry kit of the military base: solids gathered by zone and material, props that repeat, and what the game needs
of them (collisions, lights, places). One unit is one stud. X is east, Y is north, Z is up.
"""

import math
from collections import defaultdict

import bpy
import numpy as np

import mats

MOST = 15000  # Triangles of a block. Roblox takes up to 20,000.
SPAN = 260  # Studs. A block does not cover more than this, so that far ones can be streamed out.


# ------------------------------------------------------------------------------- Frames


def turn(degrees, at=(0, 0, 0)):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    m = np.eye(4)
    m[:2, :2] = [[c, -s], [s, c]]
    m[:3, 3] = at
    return m


class Store:
    """What has been built: solids[zone][material], instances, colliders, lights and marks."""

    def __init__(self):
        self.solids = defaultdict(lambda: defaultdict(list))
        self.props = {}
        self.instances = []
        self.joined = []  # Instances that emit() puts inside the blocks of their zone.
        self.colliders = []
        self.lights = []
        self.marks = []
        self.panes = {}  # How many panes a window has, by columns and rows: damage.py breaks them one by one.


BOX = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def _chamfered():
    """Faces of a box whose edges are cut: three vertices at each corner, on the faces across x, y and z."""
    corner = {}
    index = 0
    for sz in (0, 1):
        for sy in (0, 1):
            for sx in (0, 1):
                for axis in range(3):
                    corner[(sx, sy, sz, axis)] = index
                    index += 1
    faces = []

    def oriented(ids, outward):
        faces.append((ids, outward))

    for s in (0, 1):
        d = 2 * s - 1
        oriented([corner[(s, a, b, 0)] for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], (d, 0, 0))
        oriented([corner[(a, s, b, 1)] for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], (0, d, 0))
        oriented([corner[(a, b, s, 2)] for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], (0, 0, d))
    for a in (0, 1):
        for b in (0, 1):
            da, db = 2 * a - 1, 2 * b - 1
            oriented([corner[(a, b, 0, 0)], corner[(a, b, 1, 0)], corner[(a, b, 1, 1)], corner[(a, b, 0, 1)]], (da, db, 0))
            oriented([corner[(a, 0, b, 0)], corner[(a, 1, b, 0)], corner[(a, 1, b, 2)], corner[(a, 0, b, 2)]], (da, 0, db))
            oriented([corner[(0, a, b, 1)], corner[(1, a, b, 1)], corner[(1, a, b, 2)], corner[(0, a, b, 2)]], (0, da, db))
    for sx in (0, 1):
        for sy in (0, 1):
            for sz in (0, 1):
                oriented([corner[(sx, sy, sz, k)] for k in range(3)], (2 * sx - 1, 2 * sy - 1, 2 * sz - 1))
    keys = sorted(corner, key=corner.get)
    sample = np.array([[k + (0.2 if not k else -0.2) * (axis != i) for i, k in enumerate((sx, sy, sz))] for sx, sy, sz, axis in keys])
    out = []
    for ids, outward in faces:
        p = sample[ids]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        out.append(tuple(ids if np.dot(n, outward) > 0 else ids[::-1]))
    return keys, out


CHAMFER_KEYS, CHAMFER = _chamfered()


class Kit:
    """Builds in a frame. `to` gives another kit whose origin is somewhere else in this one."""

    def __init__(self, store, zone, matrix=None, prop=None, solid=True):
        self.store, self.zone, self.prop = store, zone, prop
        self.m = np.eye(4) if matrix is None else matrix
        self.solid = solid

    def to(self, x=0, y=0, z=0, yaw=0):
        return Kit(self.store, self.zone, self.m @ turn(yaw, (x, y, z)), self.prop, self.solid)

    def tilt(self, matrix):
        return Kit(self.store, self.zone, self.m @ matrix, self.prop, self.solid)

    def of(self, zone):
        return Kit(self.store, zone, self.m, self.prop, self.solid)

    def ghost(self):
        """The same, but what it builds can be walked through."""
        return Kit(self.store, self.zone, self.m, self.prop, False)

    # ---------------------------------------------------------------- Raw

    def mesh(self, mat, points, faces, uv=None):
        points = np.asarray(points, float)
        world = points @ self.m[:3, :3].T + self.m[:3, 3]
        target = self.prop["solids"] if self.prop is not None else self.store.solids[self.zone]
        target[mat].append((points, world, faces, uv))

    def collide(self, x0, y0, z0, x1, y1, z1, matrix=None):
        """An invisible block that stops players and bullets."""
        size = np.array([x1 - x0, y1 - y0, z1 - z0], float)
        if min(size) <= 0.01:
            return
        m = self.m @ (np.eye(4) if matrix is None else matrix)
        centre = m[:3, :3] @ np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]) + m[:3, 3]
        entry = (centre, m[:3, :3].copy(), size)
        if self.prop is not None:
            self.prop["colliders"].append(entry)
        else:
            self.store.colliders.append((self.zone,) + entry)

    def light(self, x, y, z, color=(1, 0.95, 0.85), power=1.0, reach=30, kind="Point"):
        p = self.m[:3, :3] @ np.array([x, y, z], float) + self.m[:3, 3]
        if self.prop is not None:
            self.prop["lights"].append((p, color, power, reach, kind))
        else:
            self.store.lights.append((self.zone, p, color, power, reach, kind))

    def mark(self, name, x, y, z, yaw=0, **data):
        """A place of the game: a crate, a locker, a door, where the boss appears."""
        m = self.m @ turn(yaw, (x, y, z))
        self.store.marks.append((self.zone, name, m, data))

    # ---------------------------------------------------------------- Solids

    def box(self, mat, x0, y0, z0, x1, y1, z1, cut=0, solid=None):
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        z0, z1 = min(z0, z1), max(z0, z1)
        if cut:
            low, high = np.array([x0, y0, z0], float), np.array([x1, y1, z1], float)
            c = min(cut, min(high - low) * 0.45)
            points = np.empty((24, 3))
            for i, (sx, sy, sz, axis) in enumerate(CHAMFER_KEYS):
                for k, s in enumerate((sx, sy, sz)):
                    points[i, k] = (high[k] if s else low[k]) + (0 if axis == k else (-c if s else c))
            self.mesh(mat, points, CHAMFER)
        else:
            self.mesh(mat, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], BOX)
        if self.solid if solid is None else solid:
            self.collide(x0, y0, z0, x1, y1, z1)

    def block(self, mat, x, y, z, w, d, h, cut=0, solid=None):
        """A box from the middle of its base."""
        self.box(mat, x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h, cut, solid)

    def hexa(self, mat, low, high, solid=None):
        """Eight corners: four below and four above, counterclockwise seen from above."""
        self.mesh(mat, list(low) + list(high), BOX)
        if self.solid if solid is None else solid:
            p = np.array(list(low) + list(high), float)
            self.collide(*p.min(0), *p.max(0))

    def prism(self, mat, outline, axis, a, b, solid=False):
        """A flat outline pushed from a to b along an axis. x: (y, z), y: (x, z), z: (x, y)."""
        outline = list(outline)
        area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(outline, outline[1:] + outline[:1]))
        if (area > 0) == (axis == "y"):
            outline.reverse()
        put = {"x": lambda p, t: (t, p[0], p[1]), "y": lambda p, t: (p[0], t, p[1]), "z": lambda p, t: (p[0], p[1], t)}[axis]
        a, b = min(a, b), max(a, b)
        n = len(outline)
        points = [put(p, a) for p in outline] + [put(p, b) for p in outline]
        faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self.mesh(mat, points, faces)
        if solid:
            p = np.array(points, float)
            self.collide(*p.min(0), *p.max(0))

    def rod(self, mat, start, end, r0, r1=None, sides=10, caps=True):
        r1 = r0 if r1 is None else r1
        start, end = np.array(start, float), np.array(end, float)
        axis = end - start
        length = np.linalg.norm(axis)
        if length < 1e-6:
            return
        axis /= length
        u = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(axis, u)
        angles = [2 * math.pi * (i + 0.5) / sides for i in range(sides)]
        ring = np.array([math.cos(a) * u + math.sin(a) * v for a in angles])
        points = np.vstack([start + ring * r0, end + ring * r1])
        faces = [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)]
        if caps:
            faces += [tuple(range(sides))[::-1], tuple(range(sides, 2 * sides))]
        around = 2 * math.pi * max(r0, r1)
        uv = []
        for i in range(sides):
            a, b = around * i / sides, around * (i + 1) / sides
            uv.append([(a, 0), (b, 0), (b, length), (a, length)])
        if caps:
            flat = [(math.cos(a) * r0, math.sin(a) * r0) for a in angles]
            uv += [flat[::-1], flat]
        self.mesh(mat, points, faces, uv)

    def drum(self, mat, x, y, z, r, h, sides=16, top=None, solid=None):
        """An upright cylinder."""
        self.rod(mat, (x, y, z), (x, y, z + h), r, r if top is None else top, sides)
        if self.solid if solid is None else solid:
            s = max(r, r if top is None else top) * 0.8
            self.collide(x - s, y - s, z, x + s, y + s, z + h)

    def lathe(self, mat, x, y, profile, sides=24, start=0, sweep=360):
        """A profile of (radius, height) that turns around an upright axis. The surface looks to the left of the profile."""
        whole = sweep >= 360
        count = sides if whole else sides + 1
        points, faces = [], []
        for i in range(count):
            a = math.radians(start + sweep * i / sides)
            points += [(x + math.cos(a) * r, y + math.sin(a) * r, z) for r, z in profile]
        n = len(profile)
        for i in range(sides):
            j = (i + 1) % count
            for k in range(n - 1):
                ring = [i * n + k, j * n + k, j * n + k + 1, i * n + k + 1]
                if profile[k][0] < 1e-6:
                    ring = [ring[0], ring[2], ring[3]]
                elif profile[k + 1][0] < 1e-6:
                    ring = ring[:3]
                faces.append(tuple(ring))
        self.mesh(mat, points, faces)

    def ball(self, mat, x, y, z, r, sides=12, rings=6, low=-90, high=90, squash=1):
        steps = [math.radians(low + (high - low) * i / rings) for i in range(rings + 1)]
        profile = [(max(0.0, math.cos(a) * r) if abs(math.cos(a)) > 1e-6 else 0.0, z + math.sin(a) * r * squash) for a in steps]
        self.lathe(mat, x, y, profile, sides)

    def loft(self, mat, rings, caps=True):
        """A skin over rings of points, from the lowest to the highest one, each counterclockwise seen from above."""
        n = len(rings[0])
        points = [p for ring in rings for p in ring]
        faces = []
        for r in range(len(rings) - 1):
            a, b = r * n, (r + 1) * n
            faces += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
        if caps:
            faces += [tuple(range(n))[::-1], tuple(range(len(points) - n, len(points)))]
        self.mesh(mat, points, faces)

    def beam(self, mat, start, end, w, h=None, solid=False, up=(0, 0, 1)):
        """A bar of w by h between two points."""
        h = w if h is None else h
        start, end = np.array(start, float), np.array(end, float)
        axis = end - start
        length = np.linalg.norm(axis)
        axis = axis / length
        side = np.cross(axis, up)
        if np.linalg.norm(side) < 1e-3:
            side = np.cross(axis, (0, 1, 0))
        side /= np.linalg.norm(side)
        top = np.cross(side, axis)
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = axis, -side, top, start
        self.tilt(m).box(mat, 0, -w / 2, -h / 2, length, w / 2, h / 2, solid=solid)

    def steel(self, mat, start, end, w, h, web=0.3, up=(0, 0, 1)):
        """An I beam."""
        t = h * 0.12
        start, end = np.array(start, float), np.array(end, float)
        axis = (end - start) / np.linalg.norm(end - start)
        side = np.cross(axis, up)
        if np.linalg.norm(side) < 1e-3:
            side = np.cross(axis, (0, 1, 0))
        side /= np.linalg.norm(side)
        top = np.cross(side, axis)
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = axis, -side, top, start
        length = np.linalg.norm(end - start)
        k = self.tilt(m).ghost()
        a, b, c = w / 2, h / 2, web / 2
        outline = [(-a, -b), (a, -b), (a, -b + t), (c, -b + t), (c, b - t), (a, b - t), (a, b), (-a, b), (-a, b - t), (-c, b - t), (-c, -b + t), (-a, -b + t)]
        k.prism(mat, outline, "x", 0, length)

    def pipe(self, mat, path, r, sides=8):
        """A tube along a path, with a joint at each corner."""
        path = [np.array(p, float) for p in path]
        for a, b in zip(path, path[1:]):
            self.rod(mat, a, b, r, sides=sides)
        for p in path[1:-1]:
            self.ball(mat, p[0], p[1], p[2], r * 1.25, sides=8, rings=4)

    def wavy(self, mat, x0, x1, y0, y1, height, pitch=3.0, deep=0.5, thick=0.12, rise=0):
        """A corrugated sheet. The waves run along y, and height(x) says how high it is. It goes up `rise` from y0 to y1."""
        count = max(1, round((x1 - x0) / pitch))
        step = (x1 - x0) / count
        line = []
        for i in range(count):
            x = x0 + i * step
            line += [(x, 0), (x + step * 0.3, 0), (x + step * 0.45, deep), (x + step * 0.85, deep)]
        line.append((x1, 0))
        line = [(x, height(x) + h) for x, h in line]
        n = len(line)
        points = [(x, y0, z) for x, z in line] + [(x, y1, z + rise) for x, z in line] + [(x, y0, z - thick) for x, z in line] + [(x, y1, z + rise - thick) for x, z in line]
        faces = []
        for i in range(n - 1):
            faces += [(i, i + 1, n + i + 1, n + i), (2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1)]
            faces += [(i, 2 * n + i, 2 * n + i + 1, i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
        self.mesh(mat, points, faces)

    def wall(self, mat, start, end, z0, z1, thick, holes=(), solid=True, cut=0):
        """A wall between two points, with holes given as (from, to, bottom, top) along it."""
        start, end = np.array(start, float), np.array(end, float)
        d = end - start
        length = float(np.hypot(*d))
        k = self.to(start[0], start[1], 0, math.degrees(math.atan2(d[1], d[0])))
        t = thick / 2
        cuts = sorted({0.0, length, *[min(length, max(0, h[0])) for h in holes], *[min(length, max(0, h[1])) for h in holes]})
        run = None
        pieces = []
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 1e-4:
                continue
            middle = (a + b) / 2
            spans, low = [], z0
            for h in sorted((h for h in holes if h[0] < middle < h[1]), key=lambda h: h[2]):
                if h[2] > low + 1e-4:
                    spans.append((low, h[2]))
                low = max(low, h[3])
            if low < z1 - 1e-4:
                spans.append((low, z1))
            if run and run[2] == spans:
                run[1] = b
            else:
                run = [a, b, spans]
                pieces.append(run)
        for a, b, spans in pieces:
            for low, high in spans:
                k.box(mat, a, -t, low, b, t, high, cut, solid)
        return k

    def picture(self, mat, w, h, at=(0, 0, 0), yaw=0, pitch=0, thick=0.1):
        """An upright panel that shows an image. It looks to -y before it is turned."""
        k = self.to(*at, yaw)
        if pitch:
            c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
            m = np.eye(4)
            m[1:3, 1:3] = [[c, -s], [s, c]]
            k = k.tilt(m)
        k.mesh(mat, [(-w / 2, -thick, 0), (w / 2, -thick, 0), (w / 2, -thick, h), (-w / 2, -thick, h)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]])

    def text(self, mat, words, x, y, z, size, yaw=0, flat=False, align="CENTER", font="BAHNSCHRIFT", deep=0.06):
        """Letters as geometry. They look to -y, or up if flat."""
        points, faces = letters(words, font, align)
        if not len(points):
            return
        p = np.zeros((len(points), 3))
        if flat:
            p[:, 0], p[:, 1], p[:, 2] = points[:, 0] * size, points[:, 1] * size, 0.02
        else:
            p[:, 0], p[:, 1], p[:, 2] = points[:, 0] * size, -deep, points[:, 1] * size
        # A clean spot of the texture, so that no seam of the panels cuts a letter.
        spot = 3 + points * 0.02
        self.to(x, y, z, yaw).mesh(mat, p, faces, [[tuple(spot[i]) for i in f] for f in faces])

    # ---------------------------------------------------------------- Props

    def put(self, name, x, y, z=0, yaw=0, scale=1, tag=None):
        m = self.m @ turn(yaw, (x, y, z))
        if scale != 1:
            m = m @ np.diag([scale, scale, scale, 1])
        assert name in self.store.props, name
        assert self.prop is None, "a prop cannot hold another"
        self.store.instances.append((self.zone, name, m, tag))


FONTS = {"BAHNSCHRIFT": "C:/Windows/Fonts/bahnschrift.ttf", "STENCIL": "C:/Windows/Fonts/STENCIL.TTF", "IMPACT": "C:/Windows/Fonts/impact.ttf"}
_letters = {}


def letters(words, font, align):
    key = (words, font, align)
    if key not in _letters:
        curve = bpy.data.curves.new("letters", "FONT")
        curve.body = words
        curve.resolution_u = 2
        curve.align_x = align
        curve.font = bpy.data.fonts.load(FONTS[font], check_existing=True)
        o = bpy.data.objects.new("letters", curve)
        bpy.context.scene.collection.objects.link(o)
        mesh = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        points = np.array([v.co[:2] for v in mesh.vertices]).reshape(-1, 2)
        faces = []
        for p in mesh.polygons:
            ids = list(p.vertices)
            faces.append(tuple(ids if p.normal.z > 0 else ids[::-1]))
        _letters[key] = (points, faces)
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(mesh)
        bpy.data.curves.remove(curve)
    return _letters[key]


def prop(store, name):
    """A new prop. What is built with the kit it returns can be put many times and is stored once."""
    assert name not in store.props, name
    entry = {"solids": defaultdict(list), "colliders": [], "lights": []}
    store.props[name] = entry
    return Kit(store, None, None, entry)


# ------------------------------------------------------------------------------- To Blender


def count(faces):
    return sum(len(f) - 2 for f in faces)


def split(solids):
    """Groups of solids that make a block small enough."""
    total = sum(count(s[2]) for s in solids)
    middle = np.array([s[1].mean(0) for s in solids])
    size = middle.max(0) - middle.min(0)
    if (total <= MOST and max(size[:2]) <= SPAN) or len(solids) == 1:
        return [solids]
    axis = int(np.argmax(size)) if max(size) > 1 else 0
    order = np.argsort(middle[:, axis], kind="stable")
    half = len(order) // 2
    return split([solids[i] for i in order[:half]]) + split([solids[i] for i in order[half:]])


def make_mesh(name, solids, mat, world=True):
    points = np.vstack([s[1] if world else s[0] for s in solids])
    loops, starts, uvs, base = [], [], [], 0
    scale = mats.scale(mat)
    for local, _, faces, uv in solids:
        for i, f in enumerate(faces):
            starts.append(len(loops))
            loops.extend(base + v for v in f)
            if uv is None:
                p = local[list(f)]
                q = np.roll(p, -1, 0)
                n = np.abs(np.cross(p, q).sum(0))
                axis = int(np.argmax(n))
                pair = p[:, (1, 2)] if axis == 0 else p[:, (0, 2)] if axis == 1 else p[:, (0, 1)]
                uvs.extend((pair / scale).tolist())
            else:
                k = 1 if mats.whole(mat) else scale
                uvs.extend((u / k, v / k) for u, v in uv[i])
        base += len(local)
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set("co", points.ravel())
    mesh.loops.add(len(loops))
    mesh.loops.foreach_set("vertex_index", loops)
    mesh.polygons.add(len(starts))
    mesh.polygons.foreach_set("loop_start", starts)
    layer = mesh.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", np.array(uvs, np.float32).ravel())
    mesh.materials.append(mats.get(mat))
    mesh.update(calc_edges=True)
    mesh.validate()
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(32))
    return mesh
