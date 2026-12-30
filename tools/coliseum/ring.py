"""A kit that builds around the field: in its frame x is the distance to the middle, y goes around, measured on a circle of
radius R, and z is up. What is built straight comes out bent."""

import math

import numpy as np

import kit


class Ring(kit.Kit):
    def __init__(self, store, zone, matrix=None, prop=None, solid=True, R=100.0, start=0.0, shift=0.0, outer=None):
        super().__init__(store, zone, matrix, prop, solid)
        self.R, self.start, self.shift = R, start, shift  # start: degrees where y = 0 is. shift: what a prop is moved inwards.
        self.outer = np.eye(4) if outer is None else outer

    def _like(self, zone=None, m=None, solid=None):
        return Ring(self.store, self.zone if zone is None else zone, self.m if m is None else m, self.prop, self.solid if solid is None else solid, self.R, self.start, self.shift, self.outer)

    def to(self, x=0, y=0, z=0, yaw=0):
        return self._like(m=self.m @ kit.turn(yaw, (x, y, z)))

    def tilt(self, matrix):
        return self._like(m=self.m @ matrix)

    def of(self, zone):
        return self._like(zone=zone)

    def ghost(self):
        return self._like(solid=False)

    def _bend(self, p):
        a = p[:, 1] / self.R + math.radians(self.start)
        out = np.stack([p[:, 0] * np.cos(a) - self.shift, p[:, 0] * np.sin(a), p[:, 2]], 1)
        return out @ self.outer[:3, :3].T + self.outer[:3, 3]

    def _place(self, m):
        """The straight frame that is where that of m has its origin."""
        p = m[:3, 3]
        a = math.degrees(p[1] / self.R) + self.start
        out = kit.turn(a) @ np.block([[m[:3, :3], np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]])
        out[:3, 3] = self._bend(p[None])[0]
        out[:3, :3] = self.outer[:3, :3] @ out[:3, :3]
        return out

    def mesh(self, mat, points, faces, uv=None):
        points = np.asarray(points, float)
        flat = points @ self.m[:3, :3].T + self.m[:3, 3]
        target = self.prop["solids"] if self.prop is not None else self.store.solids[self.zone]
        local = flat + (0, math.radians(self.start) * self.R, 0) if self.prop is None else flat  # The texture goes on around.
        target[mat].append((local, self._bend(flat), faces, uv))

    def collide(self, x0, y0, z0, x1, y1, z1, matrix=None):
        size = np.array([x1 - x0, y1 - y0, z1 - z0], float)
        if min(size) <= 0.01:
            return
        m = self.m @ (np.eye(4) if matrix is None else matrix)
        c = np.eye(4)
        c[:3, 3] = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        flat = m @ c
        reach = (flat[0, 3] + size[0] / 2) / self.R if abs(m[0, 0]) > 0.9 else 1  # As wide as its outer side: no gaps between two bays.
        m = self._place(flat)
        size[1] *= reach
        entry = (m[:3, 3].copy(), m[:3, :3].copy(), size)
        if self.prop is not None:
            self.prop["colliders"].append(entry)
        else:
            self.store.colliders.append((self.zone,) + entry)

    def light(self, x, y, z, *args, **more):
        p = self._bend((self.m[:3, :3] @ np.array([x, y, z], float) + self.m[:3, 3])[None])[0]
        k = kit.Kit(self.store, self.zone, None, self.prop)
        k.light(*p, *args, **more)

    def mark(self, name, x, y, z, yaw=0, **data):
        self.store.marks.append((self.zone, name, self._place(self.m @ kit.turn(yaw, (x, y, z))), data))

    def straight(self, x=0, y=0, z=0, yaw=0):
        """A common kit whose frame is there: x outwards, y around."""
        return kit.Kit(self.store, self.zone, self._place(self.m @ kit.turn(yaw, (x, y, z))), self.prop, self.solid)

    def put(self, name, x, y, z=0, yaw=0, scale=1, tag=None):
        self.straight(x, y, z, yaw).put(name, 0, 0, 0, 0, scale, tag)

    # ---------------------------------------------------------------- Shapes

    def sweep(self, mat, outline, y0, y1, n=1, caps=True, closed=True):
        """An outline of (x, z), counterclockwise with x to the right, carried around from y0 to y1. Not closed: only its skin, that looks to the
        right of the way in which its points go."""
        m = len(outline)
        points = [(x, y0 + (y1 - y0) * i / n, z) for i in range(n + 1) for x, z in outline]
        faces = []
        for i in range(n):
            for j in range(m if closed else m - 1):
                q = (j + 1) % m
                faces.append((i * m + j, i * m + q, (i + 1) * m + q, (i + 1) * m + j)[::-1])
        if caps and closed:
            faces += [tuple(range(m)), tuple(range(n * m, n * m + m))[::-1]]
        self.mesh(mat, points, faces)

    def arch(self, mat, x0, x1, y0, y1, z0, z1, middle, half, spring, n=8, inside=None, sides=(True, True), top=True, front=True, back=True, block=True):
        """A wall with an arch. inside: the material of the arch under it."""
        flat = lambda x, pts: [(x, a, b) for a, b in pts]
        arc = [(middle + half * math.cos(math.pi * i / n), spring + half * math.sin(math.pi * i / n)) for i in range(n + 1)]  # From right to left.
        for x, on, way in ((x1, front, 1), (x0, back, -1)):
            if not on:
                continue
            points, faces = [], []

            def quad(*pts):
                s = len(points)
                points.extend(flat(x, pts))
                faces.append(tuple(range(s, s + len(pts)))[::way])

            quad((y0, z0), (middle - half, z0), (middle - half, spring), (y0, spring))
            quad((middle + half, z0), (y1, z0), (y1, spring), (middle + half, spring))
            quad((y0, spring), (middle - half, spring), (middle - half, z1), (y0, z1))
            quad((middle + half, spring), (y1, spring), (y1, z1), (middle + half, z1))
            for (a, b), (c, d) in zip(arc, arc[1:]):
                quad((c, d), (a, b), (a, z1), (c, z1))
            self.mesh(mat, points, faces)
        line = [(middle + half, z0), *arc, (middle - half, z0)]
        points = [(x, a, b) for a, b in line for x in (x0, x1)]
        self.mesh(inside or mat, points, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(line) - 1)])
        for y, on, way in ((y0, sides[0], 1), (y1, sides[1], -1)):
            if on:
                self.mesh(mat, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)[::way]])
        if top:
            self.mesh(mat, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(0, 1, 2, 3)])
        if block and self.solid:
            self.collide(x0, y0, z0, x1, middle - half, z1)
            self.collide(x0, middle + half, z0, x1, y1, z1)
            self.collide(x0, middle - half, spring + half, x1, middle + half, z1)
            c = half * 0.3
            self.collide(x0, middle - half, spring + half * 0.7, x1, middle - half + c, spring + half)
            self.collide(x0, middle + half - c, spring + half * 0.7, x1, middle + half, spring + half)

    def archivolt(self, mat, x, way, middle, half, spring, wide=1.0, thick=0.3, n=8):
        """The moulding around an arch, over the face at x. way: 1 if that face looks outwards."""
        for i in range(n):
            a, b = math.pi * i / n, math.pi * (i + 1) / n
            p = [(middle + r * math.cos(t), spring + r * math.sin(t)) for t in (a, b) for r in (half, half + wide)]  # in, out, in, out
            order = (0, 1, 3, 2)
            q = [p[j] for j in order]
            low, high = [(x, *v) for v in q], [(x + way * thick, *v) for v in q]
            points = low + high
            faces = [(4, 5, 6, 7), (5, 1, 2, 6), (0, 4, 7, 3)]
            self.mesh(mat, points, faces if way > 0 else [f[::-1] for f in faces])


def ring(k, R, start=0.0, zone=None):
    """A ring kit over a common one."""
    return Ring(k.store, zone or k.zone, None, k.prop, k.solid, R, start, 0.0, k.m)


def prop(store, name, R):
    """A new prop that is a piece of the ring: it is put with `place`."""
    p = kit.prop(store, name)
    return Ring(store, None, None, p.prop, True, R, 0.0, R)


def place(k, name, R, degrees, z=0, tag=None):
    a = math.radians(degrees)
    k.put(name, R * math.cos(a), R * math.sin(a), z, degrees, 1, tag)
