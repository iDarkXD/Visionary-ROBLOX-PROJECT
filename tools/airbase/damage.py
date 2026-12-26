"""What the war left on the base. It runs over what is already built, always in the same way (its dice are fixed).

The explosion was that of the power plant, right to the east, behind the mountains: what got here broke glass, tore
sheets and bent poles, more on the sides that look there. The rest is from the Juggernaut, that lives in the yard of the middle: broken
walls, sunk ground, crushed barricades and burnt vehicles. AIRBASE_DAMAGE=0 builds the base as new.

Cracks, soot, rubble and dust are in zones of their own ("Daños ..."), that can be hidden in Studio.
"""

import math
import os

import bmesh
import bpy
import numpy as np

import emit
import grounds
import held
import hq
import kit
import mats

ON = os.environ.get("AIRBASE_DAMAGE", "1") == "1"
WAVE = np.array([-1.0, 0.0])  # Where the blast went to, seen from above: from the power plant, to the west.
GLASS = ("glass", "glass_armor", "glass_dark")
METAL = ("steel", "corrugated", "armor", "rust", "alloy", "vent", "plate", "mesh", "grate", "duct")
HY = -90  # The middle of the main building.


def rotation(axis, degrees):
    a = np.array(axis, float) / np.linalg.norm(axis)
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    x = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) * c + s * x + (1 - c) * np.outer(a, a)


def on_wall(x, y, z, yaw):
    """A frame on a wall: x along it, y up and z out of it. Yaw as that of the props: 0 looks to -y."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = (c, s, 0), (0, 0, 1), (s, -c, 0), (x, y, z)
    return m


def on_floor(x, y, z=0.0, yaw=0):
    return kit.turn(yaw, (x, y, z))


def paved(x, y):
    return any(a < x < c and b < y < d for m in ("runway", "asphalt", "asphalt_old", "slab") for a, b, c, d in grounds.YARDS[m])


def clear_of(yaw, low=0.2, high=68.8):
    """For the cracks of a side of the main building: where there is wall, and no window. In the frame of that side,
    with x from its middle."""
    axis, line = {0: ("x", -hq.B), 90: ("y", hq.A), 180: ("x", hq.B), -90: ("y", -hq.A)}[yaw]
    wide = (hq.A if axis == "x" else hq.B) + 1.2
    turned = yaw in (180, -90)
    open_ = [(a, b, hq.level(n) + p, hq.level(n) + q) for n in (1, 2, 3, 4) for a, b, p, q in hq.holes(n, axis, line, 0, turned)]
    return lambda x, y: abs(x) < wide and low < y < high and not any(a - 0.5 < x < b + 0.5 and p - 0.6 < y < q + 0.6 for a, b, p, q in open_)


def exposure(normal):
    """From 0 to 1: how much a wall looks to where the blast came from."""
    return max(0.0, -float(np.dot(np.array(normal[:2], float), WAVE)))


def force(x):
    """How hard the blast was, from the outer wall of the east (1), that is what is nearest to the power plant, to that of the west."""
    return float(np.clip(0.5 + 0.5 * (x + 590) / 1180, 0.5, 1))


# ------------------------------------------------------------------------------- Roofs


def sheets(r, mat, x0, x1, y0, y1, z0, pitch, deep, thick, rise, seed, rate=0.09):
    """A roof of corrugated sheets, each one apart: some are gone and others are lifted at the eaves. x runs along the
    roof and y goes up to the ridge. Returns the edges of the strips, those of the rows, and which cells are missing."""
    rng = np.random.default_rng(seed)
    rate *= force(r.m[0, 3]) * (1.1 + 2.5 * (exposure(-r.m[:3, 1]) > 0.5))  # More on the slope that goes down to the blast.
    count = max(1, round((x1 - x0) / pitch))
    step = (x1 - x0) / count
    wide = 4
    rows = [y0 + (y1 - y0) * f for f in (0, 0.36, 0.7, 1.0)]
    gone = set()
    edges = list(range(0, count, wide)) + [count]
    if len(edges) > 2 and edges[-1] - edges[-2] < 2:
        edges.pop(-2)
    for c, (i0, i1) in enumerate(zip(edges, edges[1:])):
        for j, (a, b) in enumerate(zip(rows, rows[1:])):
            dice = rng.random() if ON else 1
            if dice < rate * (1.25 if j == 0 else 0.8):
                gone.add((c, j))
                continue
            lift = rng.uniform(1.2, 3.0) if ON and dice > 1 - rate * 1.4 and j == 0 else 0
            ys = np.linspace(a, b, 6 if lift else 2)
            line = []
            for i in range(i0, i1):
                x = x0 + i * step
                line += [(x, 0), (x + step * 0.3, 0), (x + step * 0.45, deep), (x + step * 0.85, deep)]
            line.append((x0 + i1 * step, 0))
            n, m = len(line), len(ys)
            up = lambda y: rise * (y - y0) / (y1 - y0) + lift * max(0, 1 - (y - a) / (b - a) * 1.25) ** 2
            points = [(x, y + (0.25 * lift if y == a else 0), z0 + h + up(y) - t) for t in (0, thick) for y in ys for x, h in line]
            faces = []
            for q in range(m - 1):
                for i in range(n - 1):
                    u, v = q * n + i, n * m + q * n + i
                    faces += [(u, u + 1, u + n + 1, u + n), (v, v + n, v + n + 1, v + 1)]
            for i in range(n - 1):
                u, v = i, n * m + i
                faces.append((u, v, v + 1, u + 1))
                u, v = n * (m - 1) + i, n * m + n * (m - 1) + i
                faces.append((u, u + 1, v + 1, v))
            r.mesh(mat, points, faces)
    return [x0 + i * step for i in edges], [0, 0.36, 0.7, 1.0], gone


def roof_solid(r, m, y0, y1, low, high, cells):
    """The collisions of that roof: the frame m has y along the slope, from y0 to y1."""
    xs, fs, gone = cells
    start = None
    for c in range(len(xs) - 1):
        bad = [j for j in range(3) if (c, j) in gone]
        if not bad:
            start = c if start is None else start
            continue
        if start is not None:
            r.collide(xs[start], y0, low, xs[c], y1, high, m)
            start = None
        run = [j for j in range(3) if j not in bad]
        for j in run:
            r.collide(xs[c], y0 + (y1 - y0) * fs[j], low, xs[c + 1], y0 + (y1 - y0) * fs[j + 1], high, m)
    if start is not None:
        r.collide(xs[start], y0, low, xs[-1], y1, high, m)


# ------------------------------------------------------------------------------- Tools


class Damage:
    def __init__(self, k, seed=7):
        self.k, self.store = k, k.store
        self.rng = np.random.default_rng(seed)
        self.low = self.high = None
        self.fresh = {}  # Of what has been cut: which of its faces are new. It stays in one piece until all is cut.

    # ---------------------------------------------------------------- Where there is room

    def look(self):
        """Takes note of where the solids are."""
        some = [(c, np.abs(t) @ (s / 2)) for _, c, t, s in emit.every_collider(self.store)]
        c, h = np.array([s[0] for s in some]), np.array([s[1] for s in some])
        self.low, self.high = c - h, c + h

    def free(self, x, y, r, z0, z1):
        return not ((self.low < (x + r, y + r, z1)) & (self.high > (x - r, y - r, z0))).all(1).any()

    # ---------------------------------------------------------------- On surfaces

    def at(self, zone, frame):
        return self.k.of("Daños " + zone).tilt(frame).ghost()

    def crack(self, zone, frame, x, y, angle, length, w=0.16, mat="crack", limits=None, forks=2):
        """A broken line that gets thinner. limits: (x0, y0, x1, y1), where it cannot leave, or what says if a point is good."""
        rng = self.rng
        n = max(4, int(length / 0.9))
        a = math.radians(angle)
        p, line = np.array([x, y], float), []
        for i in range(n + 1):
            if callable(limits):
                if not limits(*p):
                    break
            elif limits and not (limits[0] < p[0] < limits[2] and limits[1] < p[1] < limits[3]):
                break
            line.append((p.copy(), a))
            a += rng.normal(0, 0.42)
            a += (math.radians(angle) - a) * 0.35
            p = p + np.array([math.cos(a), math.sin(a)]) * length / n * rng.uniform(0.7, 1.3)
        if len(line) < 3:
            return
        points, m = [], len(line)
        for i, (q, b) in enumerate(line):
            half = w * 0.4 * (1 - i / (m - 1)) * rng.uniform(0.55, 1.2) + 0.008
            side = np.array([-math.sin(b), math.cos(b)]) * half
            points += [(*(q - side), 0.03), (*(q + side), 0.03)]
        self.at(zone, frame).mesh(mat, points, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m - 1)])
        for _ in range(forks):
            i = int(rng.integers(1, m - 1))
            q, b = line[i]
            self.crack(zone, frame, *q, math.degrees(b) + rng.choice((-1, 1)) * rng.uniform(28, 62), length * (1 - i / m) * 0.6, w * 0.6, mat, limits, forks - 1)

    def blob(self, zone, frame, x, y, r, mat, z=0.02, tall=1.0, n=18, rough=0.22):
        rng = self.rng
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        q = r * (1 + rng.uniform(-rough, rough, n))
        points = [(x, y, z)] + [(x + math.cos(t) * s, y + math.sin(t) * s * tall, z) for t, s in zip(a, q)]
        self.at(zone, frame).mesh(mat, points, [(0, i + 1, (i + 1) % n + 1) for i in range(n)])

    def soot(self, zone, frame, x, y, r, tall=1.0, mat="soot", z=0.06):
        for i, f in enumerate((1, 0.82, 0.62, 0.42)):
            self.blob(zone, frame, x, y, r * f, mat, z + 0.013 * i, tall, 20)

    def streaks(self, zone, frame, x0, x1, top, n, long=(3, 9), w=(0.3, 1.1)):
        """What the rain has brought down a wall."""
        rng = self.rng
        g = self.at(zone, frame)
        for _ in range(n):
            x, l, h = rng.uniform(x0, x1), rng.uniform(*long), rng.uniform(*w) / 2
            for f in (1, 0.6):
                g.mesh("grime", [(x - h * f, top, 0.025 + 0.01 * f), (x - h * f * 0.35, top - l * f, 0.025 + 0.01 * f), (x + h * f * 0.3, top - l * f, 0.025 + 0.01 * f), (x + h * f, top, 0.025 + 0.01 * f)], [(0, 1, 2, 3)])

    def bullets(self, zone, frame, x, y, n, dx, dy=0.0, spread=0.45):
        """A burst, from a point and with a step."""
        rng = self.rng
        g = self.at(zone, frame)
        for i in range(n):
            u, v = x + dx * i + rng.normal(0, spread), y + dy * i + rng.normal(0, spread)
            for r, mat, z in ((rng.uniform(0.2, 0.34), "broken", 0.02), (0.1, "crack", 0.035)):
                a = rng.uniform(0, 6) + np.arange(6) * math.pi / 3
                q = r * rng.uniform(0.75, 1.25, 6)
                g.mesh(mat, [(u + math.cos(t) * s, v + math.sin(t) * s, z) for t, s in zip(a, q)], [tuple(range(6))])

    # ---------------------------------------------------------------- Loose things

    def chunk(self, k, mat, x, y, z, size, solid=False):
        """A piece of concrete on a floor at z."""
        rng = self.rng
        s = size * rng.uniform(0.55, 1.0, 3) * (1, 1, 0.7)
        p = np.array([[a, b, c] for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float) * s / 2
        p *= rng.uniform(0.62, 1.12, p.shape)
        p = p @ rotation(rng.normal(size=3), rng.uniform(5, 28)).T @ rotation((0, 0, 1), rng.uniform(0, 360)).T
        p += (x, y, z - p[:, 2].min() - 0.05 - 0.08 * size)
        k.mesh(mat, p, kit.BOX)
        if solid:
            k.collide(*p.min(0) * 0.9 + p.mean(0) * 0.1, *p.max(0) * 0.9 + p.mean(0) * 0.1)

    def rubble(self, zone, x, y, z, r, n, biggest=1.8, mat="broken", solid=False):
        """More and bigger pieces near the middle."""
        rng = self.rng
        k = self.k.of("Daños " + zone)
        for i in range(n):
            d, a = r * rng.random() ** 0.8, rng.uniform(0, 2 * math.pi)
            size = max(0.22, biggest * (1 - d / r * 0.7) * rng.random() ** 1.6)
            self.chunk(k, mat if rng.random() < 0.8 else "broken_dark", x + math.cos(a) * d, y + math.sin(a) * d, z, size, solid and size > 1.5)

    def drift(self, zone, p, q, z=0.0, wide=3.0, mat="ash"):
        """Dust against the foot of a wall that goes from p to q: it lies at the right of the way."""
        rng = self.rng
        p, q = np.array(p, float), np.array(q, float)
        d = q - p
        length = float(np.hypot(*d))
        k = self.k.of("Daños " + zone).to(*p, z, math.degrees(math.atan2(d[1], d[0]))).ghost()
        n = max(4, int(length / 2.6))
        bump = np.convolve(rng.random(n + 5), np.ones(3) / 3, "same")[2 : n + 3]
        w = np.maximum(0, (bump - 0.3) * 2.1) * wide
        w[0] = w[-1] = 0
        points = []
        for i in range(n + 1):
            x = length * i / n
            points += [(x, 0, 0.02 + w[i] * 0.3), (x + rng.normal(0, 0.3), -w[i] * 0.45, 0.02 + w[i] * 0.17), (x, -w[i] - 0.03, 0.02)]
        faces = []
        for i in range(n):
            if w[i] + w[i + 1] < 0.05:
                continue
            a, b = 3 * i, 3 * i + 3
            faces += [(a + 1, b + 1, b, a), (a + 2, b + 2, b + 1, a + 1)]
        if faces:
            k.mesh(mat, points, faces)

    def crater(self, zone, x, y, z, r):
        """Where its fists fell: sunk in the middle, with the slab lifted around."""
        rng = self.rng
        f = on_floor(x, y, z)
        self.blob(zone, f, 0, 0, r * 1.7, "grime", 0.055)
        self.blob(zone, f, 0, 0, r * 0.95, "broken_dark", 0.075, n=14)
        k = self.k.of("Daños " + zone).to(x, y, z)
        n = int(7 + r)
        for i in range(n):
            a = (i + rng.uniform(-0.2, 0.2)) * 360 / n
            q = k.to(0, 0, 0, a).ghost()
            r0, r1, w = r * rng.uniform(0.55, 0.7), r * rng.uniform(1.0, 1.3), r * math.pi / n * 0.92
            lift = rng.uniform(0.35, 0.9) * r / 5
            low = [(r0, -w * 0.62, -0.1), (r1, -w * rng.uniform(0.8, 1.1), -0.1), (r1, w * rng.uniform(0.8, 1.1), -0.1), (r0, w * 0.62, -0.1)]
            q.mesh("broken", low + [(r0, -w * 0.62, 0.1), (r1 * 0.97, low[1][1], lift), (r1 * 0.97, low[2][1], lift * rng.uniform(0.7, 1)), (r0, w * 0.62, 0.1)], kit.BOX)
            if i % 2:
                self.crack(zone, f, math.cos(math.radians(a)) * r * 1.15, math.sin(math.radians(a)) * r * 1.15, a, r * rng.uniform(1.0, 2.2), 0.3, forks=1)
        self.rubble(zone, x, y, z, r * 1.5, int(6 + r * 2), 0.32 * r)

    # ---------------------------------------------------------------- Breaking what is built

    def bake(self, name, x, y, reach=3):
        """The nearest copy of a prop stops being a copy, so that it can be broken."""
        best = min((i for i, q in enumerate(self.store.instances) if q[1].startswith(name)), key=lambda i: np.hypot(*(self.store.instances[i][2][:2, 3] - (x, y))))
        zone, name, m, tag = self.store.instances.pop(best)
        assert np.hypot(*(m[:2, 3] - (x, y))) < reach, (name, m[:3, 3])
        p = self.store.props[name]
        for mat, group in p["solids"].items():
            for local, world, faces, uv in group:
                self.store.solids[zone][mat].append((local, world @ m[:3, :3].T + m[:3, 3], faces, uv))
        for c, t, s in p["colliders"]:
            self.store.colliders.append((zone, m[:3, :3] @ c + m[:3, 3], m[:3, :3] @ t, s))
        return m

    def cutter(self, frame, rx, ry, rz, low=None, rough=0.8):
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=2, radius=1)
        p = np.array([v.co[:] for v in b.verts])
        faces = [tuple(v.index for v in f.verts) for f in b.faces]
        b.free()
        p *= self.rng.uniform(rough, 1.13, (len(p), 1))
        # Squarer than a ball, for the edge not to be a circle.
        p = np.sign(p) * np.abs(p) ** 0.85 * (rx, ry, rz)
        if low is not None:
            p[:, 1] = np.maximum(p[:, 1], low)
        return p @ frame[:3, :3].T + frame[:3, 3], faces

    def carve(self, solid, tool):
        """A solid without what is inside the tool, or nothing if it cannot be cut."""
        local, world, faces, _ = solid
        before = self.fresh.get(id(local), (None, ()))[1]
        ones = np.hstack([local, np.ones((len(local), 1))])
        if np.linalg.matrix_rank(ones, 1e-4) < 4:
            return None
        back, *_ = np.linalg.lstsq(np.hstack([world, np.ones((len(world), 1))]), local, rcond=None)
        edges = {}
        for f in faces:
            for a, b in zip(f, f[1:] + f[:1]):
                edges[min(a, b), max(a, b)] = edges.get((min(a, b), max(a, b)), 0) + 1
        if any(c != 2 for c in edges.values()):
            return None
        made = []
        for points, some in ((world, faces), tool):
            mesh = bpy.data.meshes.new("cut")
            mesh.from_pydata(points.tolist(), [], [tuple(int(i) for i in f) for f in some])
            ob = bpy.data.objects.new("cut", mesh)
            bpy.context.scene.collection.objects.link(ob)
            made.append(ob)
        for ob in made:  # Both with their faces to the outside.
            b = bmesh.new()
            b.from_mesh(ob.data)
            bmesh.ops.recalc_face_normals(b, faces=b.faces)
            b.to_mesh(ob.data)
            b.free()
        cut = made[0].modifiers.new("cut", "BOOLEAN")
        cut.operation, cut.object, cut.solver = "DIFFERENCE", made[1], "EXACT"
        out = bpy.data.meshes.new_from_object(made[0].evaluated_get(bpy.context.evaluated_depsgraph_get()))
        p = np.array([v.co[:] for v in out.vertices]).reshape(-1, 3)
        flats = []
        for i, f in enumerate(faces):
            if i in before:
                continue
            q = world[list(f)]
            n = np.cross(q[1] - q[0], q[2] - q[0])
            size = np.linalg.norm(n)
            if size > 1e-9:
                flats.append((n / size, float(q[0] @ n / size)))
        some, new = [], set()
        for f in out.polygons:
            ids = tuple(f.vertices)
            q = p[list(ids)]
            same = any(np.abs(q @ n - d).max() < 0.004 for n, d in flats)
            if not same:
                new.add(len(some))
            some.append(ids)
        for ob in made:
            mesh = ob.data
            bpy.data.objects.remove(ob)
            bpy.data.meshes.remove(mesh)
        bpy.data.meshes.remove(out)
        if not len(p):
            return []
        q = np.hstack([p, np.ones((len(p), 1))]) @ back
        self.fresh[id(q)] = (q, new)
        return [(q, p, some, None)]

    def part(self):
        """The new faces go to their own material."""
        for groups in self.store.solids.values():
            for mat in list(groups):
                if mat.startswith(METAL):
                    continue
                for i, (q, p, faces, uv) in enumerate(groups[mat]):
                    new = self.fresh.get(id(q), (None, ()))[1]
                    if new:
                        groups[mat][i] = (q, p, [f for j, f in enumerate(faces) if j not in new], uv)
                        groups["broken"].append((q, p, [faces[j] for j in sorted(new)], uv))
                groups[mat] = [q for q in groups[mat] if q[2]]

    def bite(self, frame, rx, ry, deep, zones, low=None, opening=False, bars=True, back=0.0, sides="tblr", high=99, rough=0.8):
        """Takes a piece out of what is there. deep: how much it goes into the wall from its face; opening: the way
        through is free. low: height, in the frame, under which nothing is cut."""
        f = frame.copy()
        f[:3, 3] -= frame[:3, 2] * back
        tool = self.cutter(f, rx, ry, deep, low, rough)
        a, b = tool[0].min(0), tool[0].max(0)
        turn = f[:3, :3] / (rx, ry, deep)
        inside = lambda w: (((w - f[:3, 3]) @ turn) ** 2).sum(1) < 0.85
        hit = 0
        for zone in zones:
            assert zone in self.store.solids, zone
            for mat in list(self.store.solids[zone]):
                keep = []
                for solid in self.store.solids[zone][mat]:
                    w = solid[1]
                    if (w.max(0) < a).any() or (w.min(0) > b).any():
                        keep.append(solid)
                        continue
                    if mat.startswith(("glow", "pic_", "paint")) or mat in GLASS or solid[3] is not None:
                        if inside(w).mean() < 0.4:
                            keep.append(solid)
                        continue
                    parts = self.carve(solid, tool)
                    if parts is None:
                        if inside(w).mean() < 0.4:
                            keep.append(solid)
                        continue
                    hit += 1
                    keep += parts
                self.store.solids[zone][mat] = keep
        if opening:
            self.unblock(frame, (-rx * 0.86, low if low is not None else -ry * 0.86, -deep - back - 1), (rx * 0.86, ry * 0.86, deep + 1), zones)
        if bars:
            self.rebar(frame, rx, ry, min(deep, 1.5) * 0.5 if not opening else 0.9, zones[0], low, sides, high)
        return hit

    def clear(self, frame, rx, ry, deep, zones):
        """Without the props that were where something is going to be broken."""
        turn, out = frame[:3, :3] / (rx, ry, deep), []
        for one in self.store.instances:
            if one[0] in zones:
                w = self.points(one[1]) @ one[2][:3, :3].T + one[2][:3, 3]
                if ((((w.min(0) + w.max(0)) / 2 - frame[:3, 3]) @ turn) ** 2).sum() < 1.25:
                    assert not one[3], one[:2]
                    continue
            out.append(one)
        self.store.instances[:] = out

    def rebar(self, frame, rx, ry, inside, zone, low, sides, high=99):
        """Bars that come out of the edges, bent."""
        rng = self.rng
        g = self.k.of(zone).tilt(frame).ghost()

        def bar(x, y, dx, dy, long):
            a = np.array([x - dx * 1.7, y - dy * 1.7, -inside])
            b = np.array([x + dx * long * 0.45, y + dy * long * 0.45, -inside + rng.normal(0, 0.12)])
            c = b + (dx * long * 0.5 + rng.normal(0, 0.25), dy * long * 0.5 + rng.normal(0, 0.25), rng.normal(0.25, 0.4))
            g.rod("rebar", a, b, 0.075, sides=5)
            g.rod("rebar", b, c, 0.075, sides=5)

        n = max(2, int(rx * 2 / 1.25))
        for i in range(n):
            x = -rx + (i + 0.5) * 2 * rx / n
            edge = ry * math.sqrt(max(0, 1 - (x / rx) ** 2))
            for name, s in (("t", 1), ("b", -1)):
                if name in sides and (s > 0 or low is None or -edge > low) and rng.random() < 0.8 and edge > 0.8:
                    bar(x, s * edge, 0, -s, rng.uniform(0.6, 1.9))
        n = max(2, int(ry * 2 / 1.4))
        for i in range(n):
            y = -ry + (i + 0.5) * 2 * ry / n
            edge = rx * math.sqrt(max(0, 1 - (y / ry) ** 2))
            for name, s in (("r", 1), ("l", -1)):
                if name in sides and (low is None or y > low + 0.6) and y < high and rng.random() < 0.7 and edge > 0.8:
                    bar(s * edge, y, -s, 0, rng.uniform(0.6, 1.7))

    def unblock(self, frame, low, high, zones):
        """Opens a way through the collisions."""
        corners = np.array([[x, y, z] for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]) @ frame[:3, :3].T + frame[:3, 3]
        out = []
        for one in self.store.colliders:
            zone, c, t, s = one
            q = (corners - c) @ t
            a, b = np.maximum(q.min(0), -s / 2), np.minimum(q.max(0), s / 2)
            if zone not in zones or (b - a < 0.02).any():
                out.append(one)
                continue
            x, y = -s / 2, s / 2
            for axis in range(3):
                for u, v in ((x[axis], a[axis]), (b[axis], y[axis])):
                    if v - u > 0.05:
                        l, h = x.copy(), y.copy()
                        l[axis], h[axis] = u, v
                        out.append((zone, c + t @ ((l + h) / 2), t, h - l))
                x[axis], y[axis] = a[axis], b[axis]
        self.store.colliders[:] = out

    def fold(self, zone, low, high, hinge, axis, degrees):
        """What is inside a box and over the hinge turns around it, as a mast that has given way."""
        r, h = rotation(axis, degrees), np.array(hinge, float)
        for mat, group in self.store.solids[zone].items():
            for one in [q for q in group if len(q[1]) > 11 and (q[1][:, :2].min(0) > low[:2]).all() and (q[1][:, :2].max(0) < high[:2]).all() and q[1][:, 2].min() < h[2] - 5 and q[1][:, 2].max() > h[2] + 5]:
                n = len(one[1]) // 2  # A pole of one piece: in two.
                rings = one[1][:n], one[1][n:]
                c0, c1 = rings[0].mean(0), rings[1].mean(0)
                t = (h[2] - c0[2]) / (c1[2] - c0[2])
                middle = rings[0] + (rings[1] - rings[0]) * t
                group[[q is one for q in group].index(True)] = (np.vstack([rings[0], middle]),) * 2 + (one[2], one[3])
                group.append((np.vstack([middle, rings[1]]),) * 2 + (one[2], one[3]))
            for i, (local, world, faces, uv) in enumerate(group):
                if (world.min(0) > low).all() and (world.max(0) < high).all() and world[:, 2].mean() > h[2]:
                    group[i] = (local, (world - h) @ r.T + h, faces, uv)
        for i, (z, c, t, s) in enumerate(self.store.colliders):
            if z == zone and (c > low).all() and (c < high).all() and c[2] + s[2] / 2 > h[2] + 1 and s[2] > 20:
                bottom, top = c[2] - s[2] / 2, c[2] + s[2] / 2
                self.store.colliders[i] = (z, np.array([c[0], c[1], (bottom + h[2]) / 2]), t, np.array([s[0], s[1], h[2] - bottom]))
                self.store.colliders.append((z, h + r @ np.array([0, 0, (top - h[2]) / 2]), r @ t, np.array([s[0], s[1], top - h[2]])))
                break

    def tidy(self):
        """Without what was left in the air, nor empty lists."""
        s = self.store
        # Bars, and bits of wire, whose wall is gone: those that hold to nothing, nor to another that does.
        for zone in [z for z in s.solids if not z.startswith("Daños")]:
            loose = [(mat, q) for mat in ("rebar", "steel", "steel_light", "steel_dark") for q in s.solids[zone].get(mat, ()) if mat == "rebar" or np.ptp(q[1], 0).max() < 1.5]
            if not loose or not s.solids[zone].get("rebar"):
                continue
            box = lambda some: (np.array([q[1].min(0) for q in some]) - 0.03, np.array([q[1].max(0) for q in some]) + 0.03)
            own = {id(q[1]) for _, q in loose}
            low, high = box([q for group in s.solids[zone].values() for q in group if id(q[1]) not in own])
            a, b = box([q for _, q in loose])
            held = np.array([((low < b[i]) & (high > a[i])).all(1).any() for i in range(len(a))])
            while True:
                more = np.array([held[i] or (held & ((a < b[i]) & (b > a[i])).all(1)).any() for i in range(len(a))])
                if (more == held).all():
                    break
                held = more
            bad = {id(q[1]) for (_, q), h in zip(loose, held) if not h}
            for mat in ("rebar", "steel", "steel_light", "steel_dark"):
                if mat in s.solids[zone]:
                    s.solids[zone][mat] = [q for q in s.solids[zone][mat] if id(q[1]) not in bad]
        low, high = [], []
        for zone, mats_ in s.solids.items():
            if not zone.startswith("Daños"):
                for group in mats_.values():
                    for q in group:
                        low.append(q[1].min(0)), high.append(q[1].max(0))
        for zone, name, m, _ in s.instances:
            for group in s.props[name]["solids"].values():
                for q in group:
                    w = q[1] @ m[:3, :3].T + m[:3, 3]
                    low.append(w.min(0)), high.append(w.max(0))
        low, high = np.array(low) - 0.065, np.array(high) + 0.065
        for zone in list(s.solids):
            for mat in list(s.solids[zone]):
                if zone.startswith("Daños") and mat not in ("shell", "rubber", "brass"):
                    s.solids[zone][mat] = [q for q in s.solids[zone][mat] if ((low < q[1].max(0)) & (high > q[1].min(0))).all(1).any()]
                if not s.solids[zone][mat]:
                    del s.solids[zone][mat]
            if not s.solids[zone]:
                del s.solids[zone]
        for p in s.props.values():
            p["solids"] = {m: g for m, g in p["solids"].items() if g}

    # ---------------------------------------------------------------- Props

    def points(self, name):
        p = self.store.props[name]
        some = [w for group in p["solids"].values() for _, w, _, _ in group]
        for _, mesh in p.get("meshes", ()):
            v = np.empty(len(mesh.vertices) * 3)
            mesh.vertices.foreach_get("co", v)
            some.append(v.reshape(-1, 3))
        return np.vstack(some)

    def find(self, name, x, y, reach=6, z=None):
        near = [i for i, q in enumerate(self.store.instances) if (q[1] == name or q[1].startswith(name + " ")) and np.hypot(*(q[2][:2, 3] - (x, y))) < reach and (z is None or abs(q[2][2, 3] - z) < 4)]
        assert near, (name, x, y)
        return min(near, key=lambda i: np.hypot(*(self.store.instances[i][2][:2, 3] - (x, y))))

    def remove(self, name, x, y, reach=6, z=None):
        return self.store.instances.pop(self.find(name, x, y, reach, z))

    def lay(self, i, axis, degrees, yaw=0, to=None, floor=None, name=None, sink=0.04):
        """Turns a copy around an axis of its own, and lets it fall on the floor."""
        zone, old, m, tag = self.store.instances[i]
        name = name or old
        n = m.copy()
        n[:3, :3] = rotation((0, 0, 1), yaw) @ m[:3, :3] @ rotation(axis, degrees)
        if to is not None:
            n[:2, 3] = to
        z = m[2, 3] if floor is None else floor
        w = self.points(name) @ n[:3, :3].T
        n[2, 3] = z - w[:, 2].min() - sink
        if to is None:  # Its middle stays where it was.
            q = self.points(old) @ m[:3, :3].T
            n[:2, 3] += (q.min(0) + q.max(0))[:2] / 2 - (w.min(0) + w.max(0))[:2] / 2
        self.store.instances[i] = (zone, name, n, tag)

    def topple(self, i, degrees):
        """Something of a room falls to where it does not go into a wall; if there is no such place, it stays."""
        old = self.store.instances[i]
        x, y, z = old[2][:3, 3] - (0, HY, 0)
        n = next(n for n in (4, 3, 2, 1) if z > hq.level(n) - 1)
        inside = [r for r in hq.ROOMS if r[0] == n and r[2] < x < r[4] and r[3] < y < r[5]]
        w = self.points(old[1]) @ old[2][:3, :3].T + old[2][:3, 3]
        own = ((self.low > w.min(0) - 0.3) & (self.high < w.max(0) + 0.3)).all(1)
        low, high = self.low[~own], self.high[~own]
        for _ in range(16 if inside else 0):
            self.lay(i, (1, 0, 0), degrees, self.rng.uniform(0, 360))
            _, name, m, _ = self.store.instances[i]
            w = self.points(name) @ m[:3, :3].T + m[:3, 3] - (0, HY, 0)
            a, b, r = w.min(0), w.max(0), inside[0]
            others = ((low < b + (0.1, HY + 0.1, 0)) & (high > a + (-0.1, HY - 0.1, 0.4))).all(1).any()
            if a[0] > r[2] + 0.7 and b[0] < r[4] - 0.7 and a[1] > r[3] + 0.7 and b[1] < r[5] - 0.7 and not others:
                self.low, self.high = np.vstack([low, a + (0, HY, 0)]), np.vstack([high, b + (0, HY, 0)])
                return
            self.store.instances[i] = old

    def lean(self, i, degrees, toward=None):
        """A pole that is no longer upright."""
        zone, name, m, tag = self.store.instances[i]
        d = WAVE if toward is None else np.array(toward, float)
        n = m.copy()
        n[:3, :3] = rotation((-d[1], d[0], 0), degrees) @ m[:3, :3]
        n[2, 3] -= 0.12
        self.store.instances[i] = (zone, name, n, tag)

    def dead(self, name):
        """The same lamp or the same screens, without light."""
        new = name + " apagada"
        if new not in self.store.props:
            p = self.store.props[name]
            q = {**p, "solids": {}, "lights": []}
            for mat, group in p["solids"].items():
                to = "plastic_white" if mat.startswith("glow") else "case" if mat.startswith("pic_screen") else mat
                q["solids"].setdefault(to, []).extend(group)
            self.store.props[new] = q
        return new

    def burnt(self, name):
        new = name + " quemado"
        if new not in self.store.props:
            p = self.store.props[name]
            some = []
            for mat, mesh in p["meshes"]:
                old = mesh.materials[0]
                if (old.get("roblox_transparency") or 0) > 0.2 or "idrio" in old.name:
                    continue  # The glass is gone.
                soft = any(w in old.name for w in ("Goma", "Neum", "Caucho", "Tejido", "Lona", "Cuero", "Plastico"))
                to = "burnt_dark" if soft else "burnt"
                one = mesh.copy()
                one.name = mesh.name + " quemado"
                one.materials.clear()
                one.materials.append(mats.get(to))
                some.append((to, one))
            self.store.props[new] = {**p, "meshes": some, "lights": []}
        return new

    # ---------------------------------------------------------------- Glass

    def shatter(self, solid, bad):
        """The panes of a window after the blast. Gives the solids of the glass, those of its cracks, and the bars."""
        rng = self.rng
        local, world, faces, uv = solid
        cols, rows = self.store.panes.get(id(local), (1, 1))
        glass, lines = [], []

        def spot(u, v, t):
            """From the corners: u along, v up, t through."""
            a = (1 - u) * ((1 - t) * E[0] + t * E[3]) + u * ((1 - t) * E[1] + t * E[2])
            b = (1 - u) * ((1 - t) * E[4] + t * E[7]) + u * ((1 - t) * E[5] + t * E[6])
            return (1 - v) * a + v * b

        def piece(flat, out, t0=0.0, t1=1.0):
            nonlocal E
            both = []
            for source in (local, world):
                E = source
                both.append(np.array([spot(u, v, t) for t in (t0, t1) for u, v in flat]))
            n = len(flat)
            f = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
            out.append((both[0], both[1], f, None))

        E = world
        wide, high = np.linalg.norm(world[1] - world[0]), np.linalg.norm(world[4] - world[0])
        for i in range(cols):
            for j in range(rows):
                u0, v0, du, dv = i / cols, j / rows, 1 / cols, 1 / rows
                dice = rng.random()
                put = lambda q: [(u0 + du * a, v0 + dv * b) for a, b in q]
                if dice > bad:
                    piece(put([(0, 0), (1, 0), (1, 1), (0, 1)]), glass)
                    if dice < bad + 0.14:  # Cracked, but in its place.
                        c = rng.uniform(0.25, 0.75, 2)
                        for q in range(7):
                            a = q * 0.9 + rng.uniform(0, 0.5)
                            l = rng.uniform(0.25, 0.5)
                            e = np.clip(c + np.array([math.cos(a), math.sin(a)]) * l, 0.03, 0.97)
                            s = np.array([-math.sin(a), math.cos(a)]) * 0.012
                            piece(put([tuple(c - s), tuple(e), tuple(c + s)]), lines, -0.15, 1.15)
                    continue
                # Teeth that stay in the frame.
                for side in range(4):
                    x = 0.0
                    while x < 1:
                        w = rng.uniform(0.16, 0.42)
                        if rng.random() < 0.62:
                            e = min(1, x + w)
                            h = rng.uniform(0.08, 0.34)
                            tip = min(0.95, max(0.05, (x + e) / 2 + rng.normal(0, 0.1)))
                            q = [(x, 0), (e, 0), (tip, h)]
                            q = [[(a, b) for a, b in q], [(1 - b, a) for a, b in q], [(1 - a, 1 - b) for a, b in q], [(b, 1 - a) for a, b in q]][side]
                            piece(put(q), glass)
                        x += w
        return glass, lines, (cols, rows, wide, high)

    def glazing(self):
        """Every window of the base."""
        rng, store = self.rng, self.store

        def flat(solid):
            local, world, faces, uv = solid
            if len(world) != 8 or uv is not None:
                return False
            w, h, t = (np.linalg.norm(world[i] - world[0]) for i in (1, 4, 3))
            return t < 0.4 and w > 1.4 and h > 1.4

        def rate(world, inner=False):
            n = np.cross(world[1] - world[0], world[4] - world[0])
            n = n / np.linalg.norm(n)
            tall = min(1, 0.45 + world[:, 2].mean() / 70)
            return min(0.97, force(world[:, 0].mean()) * (0.5 + 0.95 * exposure(n) * tall))

        broken = []
        # Those that are not in props.
        for zone in list(store.solids):
            if zone in ("HQ piso 3", "HQ subsuelo"):  # The partitions of the offices, and what is under the ground.
                continue
            for mat in GLASS:
                group = store.solids[zone].get(mat)
                if not group:
                    continue
                new = []
                for solid in group:
                    if not flat(solid):
                        new.append(solid)
                        continue
                    bad = rate(solid[1])
                    if rng.random() > 0.35 + bad:
                        new.append(solid)
                        continue
                    glass, lines, (cols, rows, w, h) = self.shatter(solid, bad)
                    new += glass
                    store.solids[zone]["frost"] += lines
                    broken.append((solid[1].mean(0), solid[1]))
                    self.open_window(zone, solid[1], cols, rows)
                store.solids[zone][mat] = new
        # And those that are: a few versions of each, and each copy takes one.
        for name in [n for n in store.props if n == "HqWindow" or n.startswith(("Tower", "Barrack"))]:
            for v, bad in enumerate((0.35, 0.6, 0.85) if name == "HqWindow" else (0.6,)):
                p = store.props[name]
                q = {**p, "solids": {m: list(g) for m, g in p["solids"].items()}, "colliders": list(p["colliders"])}
                q["solids"].setdefault("frost", [])
                for mat in GLASS:
                    new = []
                    for solid in q["solids"].get(mat, ()):
                        if not flat(solid):
                            new.append(solid)
                            continue
                        if name.startswith("Barrack"):  # They all look to the same side.
                            bad = rate(solid[1])
                        glass, lines, (cols, rows, w, h) = self.shatter(solid, bad)
                        new += glass
                        q["solids"]["frost"] += lines
                        self.open_window(None, solid[1], cols, rows, q["colliders"])
                    if new:
                        q["solids"][mat] = new
                if name == "HqWindow":  # Its blind hangs from a corner, with slats that are gone.
                    w, h, _ = hq.PANE
                    keep = []
                    turn, pin = rotation((0, 1, 0), (-7, 9, 14)[v]), np.array([(-1, 1, -1)[v] * w * 0.4, 0, h - 0.6])
                    for solid in q["solids"]["shell"]:
                        a, b = solid[1].min(0), solid[1].max(0)
                        slat = b[2] - a[2] < 0.4 and b[2] < h - 0.55 and a[2] > 1 and b[1] - a[1] < 0.4
                        cord = b[0] - a[0] < 0.1
                        if slat and rng.random() < 0.25 + 0.15 * v:
                            continue
                        if slat or cord:
                            solid = ((solid[0] - pin) * (0.94, 1, 1) @ turn.T + pin, (solid[1] - pin) * (0.94, 1, 1) @ turn.T + pin, *solid[2:])
                        keep.append(solid)
                    q["solids"]["shell"] = keep
                if name.startswith("Barrack"):
                    store.props[name] = q
                else:
                    store.props[f"{name} roto {v + 1}"] = q
        for i, (zone, name, m, tag) in enumerate(store.instances):
            if name == "HqWindow":
                e = exposure(-m[:3, 1])
                bad = (0.4 + 0.62 * e) * (0.85 + 0.07 * (m[2, 3] // hq.FLOOR))
                if rng.random() < bad:
                    v = 1 + int(rng.choice(3, p=(0.08, 0.32, 0.6) if e > 0.6 else (0.45, 0.38, 0.17)))
                    store.instances[i] = (zone, f"{name} roto {v}", m, tag)
                    w, h, _ = hq.PANE
                    broken.append((m[:3, 3] + (0, 0, h / 2), np.array([m[:3, :3] @ q + m[:3, 3] for q in ((-w / 2, 0, 0), (w / 2, 0, 0))])))
            elif name.startswith("Tower") and rng.random() < 0.3 + 0.7 * force(m[0, 3]) and f"{name} roto 1" in store.props:
                store.instances[i] = (zone, f"{name} roto 1", m, tag)
        return broken

    def open_window(self, zone, world, cols, rows, own=None):
        """Without glass, only its bars stop anything."""
        c = world.mean(0)
        some = own if own is not None else self.store.colliders
        k = 0 if own is not None else 1
        near = [i for i, q in enumerate(some) if (own is not None or q[0] == zone) and np.abs(q[k] - c).max() < 0.4 and q[k + 2].min() < 1.3]
        if not near:
            return
        one = some.pop(near[0])
        head = () if own is not None else (zone,)
        x, z = world[1] - world[0], world[4] - world[0]
        w, h = np.linalg.norm(x), np.linalg.norm(z)
        x, z = x / w, z / h
        t = np.stack([x, np.cross(z, x), z], 1)
        for i in range(1, cols):
            some.append((*head, c + x * (i / cols - 0.5) * w, t, np.array([0.22, 0.3, h])))
        for i in range(1, rows):
            some.append((*head, c + z * (i / rows - 0.5) * h, t, np.array([w, 0.3, 0.22])))


# ------------------------------------------------------------------------------- What happened


def build(k):
    if not ON:
        return
    d = Damage(k)
    walls(d)
    d.part()
    broken = d.glazing()
    yard(d)
    around(d)
    rooms(d, broken)
    lamps(d)
    d.tidy()
    print("in the air: taken away, tied:", held.settle(k.store))


def walls(d):
    """What is broken in the buildings."""
    face = HY + hq.B + 1.5
    # The Juggernaut went into the main building through the back of the locker room.
    d.remove("HqShutter", 44, HY + hq.B, 3, 5)
    d.remove("LockerBank", 47.9, HY + 64.5, 2, 1)
    d.remove("ChangingBench", 44, HY + 54, 2, 1)
    f = on_wall(46, face, 4.2, 180)
    d.bite(f, 6.0, 8.8, 3.2, ["HQ fachada", "HQ piso 1"], low=-3.17, opening=True, sides="tlr")
    d.k.of("HQ fachada").put("HqShutter", 58, -16, 0, 0)
    d.lay(d.find("HqShutter", 58, -16, 1), (1, 0, 0), -90, 14, floor=0)
    d.k.of("HQ piso 1").put("LockerBank", 48, HY + 55.6, 1.06, 0)
    d.lay(d.find("LockerBank", 48, HY + 55.6, 1, 1), (1, 0, 0), -90, 14)
    d.rubble("HQ piso 1", 46, HY + 60, 1.06, 6.5, 46, 2.3)
    d.rubble("HQ fachada", 46, face + 3.4, 0, 6.5, 60, 3.0)
    for a in (35, 100, 150, 190, 250, 330):
        d.crack("HQ fachada", f, 6.2 * math.cos(math.radians(a)), max(-3.5, 8.9 * math.sin(math.radians(a))), a, 8, 0.3, limits=(-12, -4.1, 9, 11))
    # And tried at other places of that wall.
    for x, z, r in ((14.7, 7.4, 3.2), (-37, 6.2, 3.8), (-81, 8.0, 3.0)):
        f = on_wall(x, face, z, 180)
        d.bite(f, r, r * 0.9, 1.05, ["HQ fachada"])
        for a in range(0, 360, 60):
            a += d.rng.uniform(-20, 20)
            d.crack("HQ fachada", f, r * math.cos(math.radians(a)), r * 0.9 * math.sin(math.radians(a)), a, r * 1.7, 0.2, limits=(-9, -z + 0.2, 9, 12), forks=1)
        d.rubble("HQ fachada", x, face + 1.6, 0, r * 1.3, 16, 1.1)
    for x, z, n, s in ((30, 8, 11, 1.0), (62, 7, 9, -0.9), (-20, 6, 13, 0.9), (-60, 9, 10, -1.1), (3, 9, 8, 0.8)):
        d.bullets("HQ fachada", on_wall(x, face, 0, 180), 0, z, n, s, d.rng.normal(0, 0.12))
    # The parapets and corners that look to the blast.
    south, top = HY - hq.B - 1.5, hq.level(5)
    for x, y, yaw, r in ((111.5, HY - 46, 90, 6.6), (111.5, HY - 18, 90, 4.4), (59, south, 0, 4.6), (22, south, 0, 3.2)):
        f = on_wall(x, y, top + 5, yaw)
        d.bite(f, r, r * 0.75, 2.6, ["HQ fachada"], opening=True, sides="lrb", high=-1.4)
        out = f[:3, 2] * 4
        d.rubble("HQ fachada", x + out[0], y + out[1], 0, 5, 22, 1.7)
        for a in (200, 250, 290, 340):
            d.crack("HQ fachada", f, r * math.cos(math.radians(a)), r * 0.75 * math.sin(math.radians(a)), a, 8, 0.24, limits=(-14, -7.6, 14, -0.2))
    f = on_wall(25.5, south - 19, 16.6, 0)  # A corner of the canopy.
    d.bite(f, 3.6, 3.0, 3.6, ["HQ fachada"], sides="l", high=0.8)
    d.rubble("HQ fachada", 25, south - 21, 0, 4.4, 22, 1.5)
    for x, y, yaw, z, r in ((-21, south - 17, 0, 4.6, 1.3), (11, south - 17, 0, 9.5, 1.1), (110, south - 1.4, 0, 14, 1.9), (111.5 + 1.4, HY + 21.7, 90, 31, 2.0), (111.5 + 1.4, HY - 21.7, 90, 45, 1.8), (111.5 + 1.4, HY - 63, 90, 22, 2.0)):
        d.bite(on_wall(x, y, z, yaw), r, r * 1.5, 0.75, ["HQ fachada"])
    for yaw, x, y, wide in ((0, 0, south, 100), (90, 111.5, HY, 58), (180, 0, face, 100), (-90, -111.5, HY, 58)):
        f = on_wall(x, y, 0, yaw)
        e = exposure(f[:3, 2])
        for n in (2, 3, 4, 5):
            d.streaks("HQ fachada", f, -wide, wide, hq.level(n) - 2.3, 9, (2.5, 7))
        for _ in range(int(9 + 26 * e)):
            d.crack("HQ fachada", f, d.rng.uniform(-wide, wide), d.rng.choice((18, 35, 52)) - 2.4, d.rng.uniform(235, 305), d.rng.uniform(5, 11), 0.2, limits=clear_of(yaw))
        d.crack("HQ fachada", f, wide * 0.6, 0.4, 80, 12, 0.24, limits=clear_of(yaw))
    blast(d)
    # The masts of the roof have given way.
    m = (-92, HY + 40, top)
    d.fold("HQ azotea", (m[0] - 9, m[1] - 9, top), (m[0] + 9, m[1] + 9, 200), (m[0], m[1], top + 34), (WAVE[1], -WAVE[0], 0), -128)
    d.fold("HQ azotea", (51, HY + 37, top), (69, HY + 55, 200), (60, HY + 46, top + 26), (WAVE[1], -WAVE[0], 0), -104)
    # Hangars: blows from outside, on the sides that look to the yard.
    for x, y, yaw, z, r, zone in ((165, -62.5, -90, 7, 3.4, "Hangares de tanques"), (280, 92.5, -90, 8, 3.6, "Hangares de helicópteros"), (-280, 67.5, 90, 7.5, 3.8, "Hangares de aviones"), (-200, 78, 90, 5.5, 2.6, "Torre de control")):
        f = on_wall(x, y, z, yaw)
        d.bite(f, r, r, 1.1, [zone])
        for a in range(0, 360, 72):
            a += d.rng.uniform(-20, 20)
            d.crack(zone, f, r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), a, r * 1.4, 0.2, limits=(-8, -z + 0.3, 8, 8), forks=1)
        d.rubble(zone, x + f[0, 2] * 2, y + f[1, 2] * 2, 0, r * 1.3, 18, 1.2)
    # The cornice of the outer wall: only its edge, one still walks over it.
    for x, y, yaw, r, side in ((590, -235, 90, 6.4, 1), (590, 120, 90, 6.4, 1), (590, -60, 90, 5.6, 1), (590, 300, 90, 5.8, 1), (590, -335, 90, 5.2, 1), (590, -145, 90, 6.0, 1), (590, 205, 90, 5.0, 1), (590, 380, 90, 6.2, 1), (330, -440, 0, 3.8, 1), (-590, -190, -90, 4.4, -1)):
        m = d.bake("WallBay", x, y, 30)
        f = on_wall(m[0, 3], m[1, 3], 33.6, yaw if side > 0 else yaw + 180)
        f[:3, 3] += f[:3, 2] * 8.2 + f[:3, 0] * 5.5
        d.bite(f, r, r * 0.95, 3.2, ["Muralla"], sides="lrb", high=-1.6, rough=0.55)
        q = f[:3, 3] + f[:3, 2] * 2.5
        d.rubble("Muralla", q[0], q[1], 0, 6, 26, 2.0, solid=True)
        if x > 500:  # Its outer side, that looks to the power plant.
            for u, v in ((-6.5, 24), (7.5, 16), (-1, 9 + d.rng.uniform(-3, 3))):
                h = d.rng.uniform(2.4, 4.2)
                w = on_wall(593.05, m[1, 3] + u, v + d.rng.uniform(-1.5, 1.5), 90)
                d.bite(w, h, h * d.rng.uniform(0.75, 1.2), 1.7, ["Muralla"], rough=0.6)
                for a in range(0, 360, 72):
                    a += d.rng.uniform(-20, 20)
                    d.crack("Muralla", w, h * math.cos(math.radians(a)), h * math.sin(math.radians(a)), a, h * 2.2, 0.34, limits=(-9, 0.4 - v, 9, 25.6 - v))
                d.rubble("Muralla", 597.5, m[1, 3] + u, 0, h * 1.5, 18, 1.6)
        for a in (215, 250, 300, 330):
            d.crack("Muralla", on_wall(*(f[:3, 3] - f[:3, 2] * 5.2)[:2], 0, yaw if side > 0 else yaw + 180), d.rng.uniform(-6, 6), 25.6, a, 9, 0.25, limits=(-20, 10.3, 20, 25.9))
    for x0, y0, x1, y1, n in ((-300, -443.05, 300, -443.05, 16), (593.05, -400, 593.05, 400, 40), (-540, 436.95, 540, 436.95, 12), (586.95, 400, 586.95, -400, 12), (540, -436.95, -540, -436.95, 14)):
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        long = math.hypot(x1 - x0, y1 - y0)
        f = on_wall(x0, y0, 0, yaw)
        for _ in range(n):
            x = d.rng.uniform(0, long)
            d.streaks("Muralla", f, x - 9, x + 9, 25.8, 4, (4, 10), (0.5, 1.5))
            if d.rng.random() < 0.6:
                d.crack("Muralla", f, x, 25.8, d.rng.uniform(245, 295), d.rng.uniform(6, 13), 0.24, limits=(x - 9, 10.3, x + 9, 25.9))


def blast(d):
    """The biggest things that the wave did: on the east side, that looks to the power plant."""
    s, rng, top = d.store, d.rng, hq.level(5)
    inside = ["HQ fachada", "HQ azotea", "HQ piso 4", d.k.zone]  # The last one: the slabs of the floors and of the roof.
    # The corner of the last floor and of the roof is gone, and two walls lower down.
    for y, z, rx, ry, deep, low, n in ((63, top - 2, 27, 16, 25, 52.35 - top + 2, 4), (-36, 43, 9.4, 7.4, 3.6, -7.6, 3), (50, 24.6, 6.4, 6.6, 3.4, -6.2, 2)):
        f = on_wall(111.5, HY + y, z, 90)
        d.clear(f, rx, ry, deep, ("HQ fachada", "HQ azotea", f"HQ piso {n}"))
        d.bite(f, rx, ry, deep, inside if n == 4 else ["HQ fachada", f"HQ piso {n}"], low=low, opening=True, sides="lrb" if n == 4 else "tlr", high=ry * 0.5 if n == 4 else 99, rough=0.72)
        for a in range(0, 360, 30):
            a += rng.uniform(-12, 12)
            c = clear_of(90)
            d.crack("HQ fachada", f, rx * math.cos(math.radians(a)), ry * math.sin(math.radians(a)), a, rng.uniform(8, 16), 0.32, limits=lambda u, v, y=y, z=z: c(u + y, v + z))
        d.rubble(f"HQ piso {n}", 103 if n == 4 else 105, HY + (53 if n == 4 else y), hq.level(n) + 0.06, 9 if n == 4 else 6, 70 if n == 4 else 36, 3.4 if n == 4 else 1.7)
        if n == 4:  # A piece of the roof, on that floor.
            d.rubble("HQ piso 4", 99, HY + 47, 52.06, 7, 14, 5.5)
    # Its edge is not round.
    for x, y, z, yaw, r in ((111.5, 36, 67, 90, 5.5), (111.5, 42, 58, 90, 4.8), (111.5, 29, 72, 90, 3.6), (111.5, 52, 51.5, 90, 3.8), (111.5, 61, 47, 90, 3.4), (87, 66.5, 66, 180, 5.5), (92, 66.5, 57, 180, 4.6), (81, 66.5, 72, 180, 3.8), (103, 66.5, 50.5, 180, 3.6)):
        f = on_wall(x, HY + y, z, yaw)
        d.clear(f, r, r, 3, ("HQ fachada",))
        d.bite(f, r, r * rng.uniform(0.8, 1.2), 2.6 if z > 52.5 + r else 1.1, inside[:3], sides="lrb", rough=0.6)
    d.rubble("HQ fachada", 117, HY + 57, 0, 9, 110, 4.2)
    d.rubble("HQ fachada", 116.5, HY - 34, 0, 6, 40, 2.4)
    d.rubble("HQ fachada", 100, HY + 72, 0, 7, 50, 3.0)
    d.rubble("HQ fachada", 116.5, HY - 40, 0, 8, 46, 2.2)
    # Pieces out of the rest of that side.
    good = clear_of(90)
    for _ in range(60):
        u, v, r = rng.uniform(-60, 40), rng.uniform(6, 66), rng.uniform(1.2, 2.6)
        if all(good(u + a * r * 1.2, v + b * r * 1.2) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) and rng.random() < 0.8:
            d.bite(on_wall(111.5, HY + u, v, 90), r, r * rng.uniform(0.8, 1.4), 0.75, ["HQ fachada"])
    # Its shutters: on the ground, or hanging from a corner.
    for i, (zone, name, m, tag) in enumerate(list(s.instances)):
        if name != "HqShutter" or exposure(-m[:3, 1]) < 0.6:
            continue
        dice, y = rng.random(), m[1, 3]
        if dice < 0.22:
            d.lay(i, (1, 0, 0), -90, rng.uniform(-25, 25), (117.5, y), 0)
        elif dice < 0.62:
            turn = rotation((0, 1, 0), rng.choice((-1, 1)) * rng.uniform(4, 11))
            pin = np.array([0, 0, hq.PANE[1]])
            n = m.copy()
            n[:3, :3] = m[:3, :3] @ turn
            n[:3, 3] = m[:3, 3] + m[:3, :3] @ (pin - turn @ pin)
            s.instances[i] = (zone, name, n, tag)
    # What burnt behind some windows.
    for x, y, n, yaw in ((111.5, 14.4, 3, 90), (111.5, -14, 3, 90), (111.5, 58, 2, 90), (111.5, 29, 2, 90)):
        f = on_wall(x, HY + y, hq.level(n) + hq.PANE[2] + hq.PANE[1] + 1.5, yaw)
        d.soot("HQ fachada", f, 0, 0, 3.0, 0.8)
    # Hangars: the last ones took it on their side.
    for x, y, zone in ((480, 43, "Hangares de helicópteros"), (425, -26, "Hangares de tanques")):
        f = on_wall(x, y, 5, 90)
        d.bite(f, 8.6, 10.2, 3.6, [zone], low=-4.9, opening=True, sides="tlr")
        d.rubble(zone, x + 5, y, 0, 6.5, 46, 2.4)
        d.rubble(zone, x - 5, y, 0.05, 5.5, 34, 1.7)
        for a in (20, 60, 95, 130, 165):
            d.crack(zone, f, 8.7 * math.cos(math.radians(a)), 10.3 * math.sin(math.radians(a)), a, 7, 0.26, limits=(-10.4, -0.8, 10.4, 10.4))
    # Roofs of sheets of the motor pool, and that of the pumps.
    for x, y, r in ((106, -404, 10), (176, -396, 9), (246, -411, 11)):
        d.bite(on_floor(x, y, 20.6), r, r * 0.8, 3.4, ["Parque de vehículos"], bars=False, rough=0.4)
    d.bite(on_floor(469, -273, 19.2), 11, 10, 5, ["Depósito de combustible"], opening=True, bars=False)
    d.rubble("Combustible", 466, -277, 0.03, 6, 40, 2.4)
    # The tank of the east burnt: black, its side dented and its roof sunk.
    z, c = s.solids["Depósito de combustible"], np.array([502, -368])
    for mat in ("tank_plate", "band_red", "steel_light", "steel_yellow", "steel_dark", "steel"):
        keep = []
        for local, world, faces, uv in z.get(mat, ()):
            q = world[:, :2] - c
            far = np.hypot(*q.T)
            if far.max() > 27.6:
                keep.append((local, world, faces, uv))
                continue
            w = world.copy()
            w[:, 0] -= 5.5 * np.exp(-((q[:, 1] / 10) ** 2) - ((world[:, 2] - 18) / 9) ** 2) * np.clip(q[:, 0] / 25, 0, 1)
            w[:, 2] -= np.clip(world[:, 2] - 26, 0, 1) * 10 * np.clip(1 - far / 25, 0, 1) ** 0.6
            z["burnt" if mat in ("tank_plate", "band_red") else "burnt_dark"].append((local, w, faces, uv))
        z[mat] = keep
    d.soot("Combustible", on_floor(502, -368), 0, 0, 33, 0.95)
    # The water tower leans: its legs have bent.
    lean = 0.14
    for group in s.solids["Patio de tanques"].values():
        for i, (local, world, faces, uv) in enumerate(group):
            if world[:, 0].min() > 488 and world[:, 1].min() > -74:
                w = world.copy()
                w[:, 0] -= lean * np.maximum(0, world[:, 2] - 1)
                group[i] = (local, w, faces, uv)
    for i, (zone, c, t, size) in enumerate(s.colliders):
        if zone == "Patio de tanques" and c[0] > 488 and c[1] > -74 and c[2] > 1.2:
            s.colliders[i] = (zone, c - (lean * (c[2] - 1), 0, 0), rotation((0, -1, 0), math.degrees(math.atan(lean))) @ t, size)


def yard(d):
    """Where the Juggernaut lives."""
    zone, s = "Arena", d.store
    for x, y, r in ((9, 92, 7.5), (-25, 66, 5.5), (27, 58, 5), (-6, 48, 4.5), (36, 24, 4.6), (43, -8, 4.4), (-60, 104, 5), (44, 100, 4.8)):
        d.crater(zone, x, y, 0.02, r)
    for i in [i for i, q in enumerate(s.instances) if q[0] == "Arena del Juggernaut" and q[1] == "Barrier"]:
        dice = d.rng.random()
        x, y = s.instances[i][2][:2, 3]
        out = np.array([x, y - 76]) / max(1, np.hypot(x, y - 76))
        if dice < 0.35:
            d.lay(i, (1, 0, 0), 90, d.rng.uniform(-50, 50), (x, y) + out * d.rng.uniform(3, 9))
        elif dice < 0.65:
            d.lay(i, (0, 0, 1), d.rng.uniform(-35, 35), 0, (x, y) + out * d.rng.uniform(1, 5), sink=0)
    # The vehicles of those that tried to stop it.
    i = d.find("Escort_0", -96, 82, 3)
    d.lay(i, (0, 1, 0), 90, 35, name=d.burnt("Escort_0"), sink=0.3)
    d.soot(zone, on_floor(-96, 82, 0.0), 0, 0, 15, 1)
    k = d.k.of("Arena del Juggernaut")
    for name, x, y, yaw, roll in (("Truck_2", 98, 65, 112, 0), ("Van_1", -68, 63, 60, 180)):
        k.put(name, x, y, 0, 0)
        i = d.find(name, x, y, 1)
        d.lay(i, (0, 1, 0), roll, yaw, name=d.burnt(name), sink=0.35 if roll else 0.6)
        d.soot(zone, on_floor(x, y), 0, 0, 14)
    i = d.find("Container0", 84, 104, 3, 8.9)  # The one on top is on the ground, on its side.
    d.lay(i, (1, 0, 0), 90, 38, (103, 88), 0, sink=0.25)
    i = d.find("Container1", -98, 42, 3)
    d.lay(i, (0, 0, 1), 17, 0, sink=0)
    for x, y in ((-62, 82), (24, 98)):
        d.lay(d.find("Sandbags", x, y, 3), (1, 0, 0), 24, 30, sink=0.4)
    for q in [i for i, q in enumerate(s.instances) if q[0] == "Arena del Juggernaut" and q[1] == "Barrel"][::2]:
        x, y = s.instances[q][2][:2, 3]
        for _ in range(40):
            to = (x, y) + d.rng.uniform(-9, 9, 2)
            if all(np.hypot(*(o[2][:2, 3] - to)) > (4.4 if o[1] == "Barrel" else 6.5) for o in s.instances if o[0] == "Arena del Juggernaut" and o is not s.instances[q]):
                d.lay(q, (1, 0, 0), 90, d.rng.uniform(0, 360), to)
                break
    d.lean(d.find("FloodMast", 104, 28, 4), 11, (0.8, -0.6))
    g = d.k.of("Daños " + zone).ghost()
    for x, y in ((-40, 112), (40, 112), (-62, 80), (60, 70)):  # What was shot at it.
        for _ in range(26):
            u, v, a = x + d.rng.normal(0, 3), y - 5 + d.rng.normal(0, 2.4), d.rng.uniform(0, 6.3)
            g.rod("brass", (u, v, 0.06), (u + math.cos(a) * 0.42, v + math.sin(a) * 0.42, 0.06), 0.075, sides=5)
    for _ in range(34):
        a, r = d.rng.uniform(0, 360), d.rng.uniform(16, 80)
        d.crack(zone, on_floor(0, 76, 0.02), math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r * 0.7, d.rng.uniform(0, 360), d.rng.uniform(7, 16), 0.24)


def around(d):
    """Poles, vehicles, sheets, dust and the roads."""
    s, rng = d.store, d.rng
    for i, (zone, name, m, tag) in enumerate(list(s.instances)):
        if name == "StreetLamp":
            dice = rng.random()
            if m[0, 3] > 100 and dice < 0.24:
                d.lean(i, 87)  # On the ground.
            elif dice < 0.7 * force(m[0, 3]):
                d.lean(i, rng.uniform(6, 24) * force(m[0, 3]))
        elif name in ("FloodMast", "Floodlight") and rng.random() < 0.5 * force(m[0, 3]):
            d.lean(i, rng.uniform(4, 13))
        elif name == "Cone" and zone == "Plataforma":
            d.lay(i, (1, 0, 0), 90, rng.uniform(0, 360))
        elif name == "Shrub" and rng.random() < 0.55:
            m[:3, :3] = m[:3, :3] * 0.72
    x, y = 0, -222  # The pole of the flag.
    d.fold("Plaza", (x - 24, y - 24, 3), (x + 24, y + 24, 80), (x, y, 27), (-WAVE[1], WAVE[0], 0), 24)
    # On the apron: a helicopter that burnt, a jet that has lost a leg and another that burnt.
    d.lay(d.find("Helicopter_0", 225, 176, 4), (0, 1, 0), 8, 20, floor=0, name=d.burnt("Helicopter_0"), sink=0.6)
    d.soot("Plataforma", on_floor(225, 176), 0, 0, 20)
    d.lay(d.find("Jet_1", -190, 178, 4), (0, 1, 0), 9, 6, floor=0, sink=0.1)
    d.lay(d.find("Jet_3", -250, 178, 4), (0, 0, 1), -8, 0, floor=0, name=d.burnt("Jet_3"), sink=0.5)
    d.soot("Plataforma", on_floor(-250, 178), 0, 0, 24)
    d.lay(d.find("FuelPump", 442, -296, 2), (0, 1, 0), 78, 15, (444, -298), 0.04)
    d.soot("Combustible", on_floor(446, -299, 0.04), 0, 0, 7, mat="grime")
    d.lay(d.find("Van_1", 81.5 + 4 * 23, -316, 3), (0, 1, 0), 90, 12, sink=0.3)
    d.lay(d.find("Truck_2", 219.5, -316, 3), (0, 1, 0), -90, 9, name=d.burnt("Truck_2"), sink=0.35)
    d.soot("Combustible", on_floor(219.5, -316), 0, 0, 13)
    d.lay(d.find("Truck_0", 242.5, -316, 3), (0, 0, 1), 13, 0, (240, -315), sink=0)
    d.lay(d.find("Escort_1", 81.5, -316, 3), (0, 0, 1), -11, 0, sink=0)
    d.lay(d.find("Dish_1", 62, HY - 46, 3), (1, 0, 0), 62, 20, floor=hq.level(5), sink=0.3)
    d.lay(d.find("Container1", 238, 110, 3, 8.9), (0, 1, 0), 90, 22, (212, 92), 0, sink=0.25)
    for j, i in enumerate([i for i, q in enumerate(s.instances) if q[1] == "Barrel" and q[0] == "Depósito de combustible"][::3]):
        d.lay(i, (1, 0, 0), 90, rng.uniform(0, 360), (541 - 5 * (j % 2), -302 + 5.5 * j))
    d.look()
    # Sheets of the roofs, on the ground.
    for j, (x, y, a) in enumerate(((-268, 118, 20), (-412, 142, 70), (-548, 60, 95), (273, 60, 12), (382, 146, 48), (292, -118, 25), (438, -92, 80), (-470, -142, 30), (-346, -22, 65), (-254, -146, 110), (-540, -22, 15), (60, 132, 40), (262, 40, 35), (300, 142, 80), (404, 150, 15), (350, -122, 60), (420, -96, 5), (180, -128, 100), (452, 146, 130), (-300, 140, 50), (-450, 150, 10), (160, 90, 65), (330, -262, 20), (150, -290, 75), (120, -258, 30))):
        for _ in range(12):
            if d.free(x, y, 4, 0.7, 4):
                break
            x, y = x + rng.uniform(-6, 6), y + rng.uniform(-6, 6)
        else:
            continue
        g = d.k.of("Daños chapas").to(x, y, 0, a).ghost()
        line, ys = [], np.linspace(0, 9, 6)
        for i in range(4):
            line += [(i * 2.4 + q * 2.4, h) for q, h in ((0, 0), (0.3, 0), (0.45, 0.4), (0.85, 0.4))]
        n, bend = len(line), rng.uniform(0.02, 0.05)
        points = [(u - 4.8, v - 4.5, 0.08 + h + bend * v * v * (0.4 + 0.12 * u) - t) for t in (0, 0.1) for v in ys for u, h in line]
        faces = []
        for q in range(5):
            for i in range(n - 1):
                u, v = q * n + i, n * 6 + q * n + i
                faces += [(u, u + 1, u + n + 1, u + n), (v, v + n, v + n + 1, v + 1)]
        g.mesh("corrugated_green" if -520 < x < -190 and y < 0 else "corrugated", points, faces)
    # Roads, runway and slabs.
    for x0, y0, x1, y1, n in ((-680, 292, 560, 388, 60), (-560, 132, 566, 258, 60), (-13, -550, 13, -262, 14), (-556, -235, 556, -209, 34), (-556, -8, 556, 18, 34), (-148, -200, -122, 125, 12), (122, -200, 148, 125, 12), (56, -424, 290, -272, 16), (170, -205, 428, -114, 14)):
        for _ in range(n):
            d.crack("Calles y pista", on_floor(0, 0, 0.028), rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0, 360), rng.uniform(8, 24), rng.uniform(0.2, 0.42), limits=paved)
    for x, y, r in ((-120, 341, 9), (210, 322, 7), (-430, 366, 6), (330, -222, 5), (-300, 6, 5), (3, -320, 5), (-60, 238, 7), (420, 240, 6)):  # Where the asphalt has come off.
        d.blob("Calles y pista", on_floor(x, y), 0, 0, r, "broken_dark", 0.085, 0.7)
        d.rubble("Calles y pista", x, y, 0.05, r, 14, 0.8)
    for x, y, r in ((-505, 330, 26), (120, 352, 30), (400, 345, 22), (-80, -222, 20), (260, 6, 18), (-420, 5, 20), (180, 176, 24), (-330, 190, 26)):
        d.soot("Calles y pista", on_floor(x, y), 0, 0, r, 0.6, "grime")
    # Dust at the foot of the walls.
    a, b0, b1 = 111.6, HY - 66.6, HY + 66.6
    for p, q in (((a, b0 + 4), (a, b1 - 4)), ((-32, b0), (-108, b0)), ((108, b0), (32, b0)), ((-a, b1 - 4), (-a, b0 + 4)), ((-108, b1), (30, b1)), ((60, b1), (108, b1))):
        d.drift("HQ fachada", q, p, 0, 3.2)
    y = 440 - 3.6
    for x in range(-540, 540, 90):
        d.drift("Muralla", (x + 70, y), (x, y), 0, 4)
        if abs(x + 35) > 90:
            d.drift("Muralla", (x, -y), (x + 70, -y), 0, 4)
            d.drift("Muralla", (x + 70, -y - 7.2), (x, -y - 7.2), 0, 4.5)
    for y0 in (-400, -300, -200, 60, 180, 300):
        d.drift("Muralla", (586.4, y0), (586.4, y0 + 74), 0, 4)
        d.drift("Muralla", (593.6, y0 + 74), (593.6, y0), 0, 4.5)
    for i in range(6):
        x = -502 + i * 62
        for q in (-1, 1):
            d.drift("Barracks", *(((x + 19.6, -36), (x + 19.6, -124)) if q > 0 else ((x - 19.6, -124), (x - 19.6, -36)))[::-1], 0, 1.8)
    for x0, x1, y0, y1 in ((-541, -419, 30, 130), (-401, -279, 30, 130), (279, 371, 30, 130), (389, 481, 30, 130), (164, 286, -110, -14), (304, 426, -110, -14)):
        d.drift("Hangares", (x1 + 0.6, y0 + 8), (x1 + 0.6, y1 - 6), 0, 2.6)
        d.drift("Hangares", (x0 - 0.6, y1 - 6), (x0 - 0.6, y0 + 8), 0, 2.6)


def rooms(d, broken):
    """Inside the main building: more where there are windows, almost nothing under the ground."""
    s, rng = d.store, d.rng
    d.look()
    for zone, name, m, tag in s.instances:
        assert name in s.props, name
    # Chairs, plants and flags on the floor.
    for i, (zone, name, m, tag) in enumerate(list(s.instances)):
        if not zone.startswith("HQ piso") or tag:
            continue
        near = np.clip((m[0, 3] + 110) / 220, 0, 1) * (zone[-1] != "1")  # The blast came in by the windows of the east.
        if name == "Armchair" and rng.random() < 0.3 + 0.4 * near:
            d.topple(i, rng.choice((-90, 90)))
        elif name in ("FilingCabinet", "Curtain", "Monitor", "ServerRack") and rng.random() < 0.4 * near:
            d.topple(i, rng.choice((-90, 90)))
        elif name == "Plant" and rng.random() < 0.4 + 0.5 * near:
            d.topple(i, 88)
        elif name == "FlagStand" and rng.random() < 0.2:
            d.topple(i, -90)
        elif name in ("Workstation",) and rng.random() < 0.28:
            s.instances[i] = (zone, d.dead(name), m, tag)
    # Glass under the windows.
    g = {}
    for c, w in broken:
        x, y, z = c
        n = next((n for n in (4, 3, 2, 1) if z > hq.level(n)), None)
        if n is None or not (abs(x) < 113 and abs(y - HY) < 68):
            continue
        k = g.setdefault(n, d.k.of(f"Daños HQ piso {n}").ghost())
        along = w[1] - w[0]
        along = along / np.linalg.norm(along)
        inward = -np.array([x if abs(abs(x) - 110) < 3 else 0, (y - HY) if abs(abs(y - HY) - 65) < 3 else 0, 0])
        if not inward.any():
            continue
        inward = inward / np.linalg.norm(inward)
        for _ in range(9):
            p = np.array([x, y, 0]) + along * rng.uniform(-4, 4) + inward * (1.6 + abs(rng.normal(0, 2)))
            a, r = rng.uniform(0, 6.3), rng.uniform(0.15, 0.55)
            k.mesh("glass", [(p[0] + math.cos(a + t) * r * q, p[1] + math.sin(a + t) * r * q, hq.level(n) + 0.07) for t, q in ((0, 1), (2, 0.7), (4, 0.9))], [(0, 1, 2)])
    for n, title, x0, y0, x1, y1, wall, floor, ceiling, lamp, glass in hq.ROOMS:
        if n == 0 or title == "Hatch chamber":
            continue
        zone, z = f"HQ piso {n}", hq.level(n)
        area = (x1 - x0) * (y1 - y0)
        near = 1 + (1.5 if n > 1 else 0.4) * float(np.clip(((x0 + x1) / 2 + 110) / 220, 0, 1))
        soft = glass or title.startswith("Corridor") or title == "Locker room"
        # Cracks and fallen plaster on the walls.
        sides = (("x", y0, x0, x1, 180, y0 + 0.5), ("x", y1, x0, x1, 0, y1 - 0.5), ("y", x0, y0, y1, 90, x0 + 0.5), ("y", x1, y0, y1, -90, x1 - 0.5))
        for axis, line, a, b, yaw, face in sides:
            taken = [(h[0] - 0.6, h[1] + 0.6) for h in hq.holes(n, axis, line, 0, False)]
            for _ in range(int(rng.integers(1, 4 if soft else 3)) + int((b - a) / 45 * near)):
                c = rng.uniform(a + 3, b - 3)
                if any(h0 - 3 < c < h1 + 3 for h0, h1 in taken):
                    continue
                f = on_wall(c, face + HY, z, yaw) if axis == "x" else on_wall(face, c + HY, z, yaw)
                d.crack(zone, f, 0, hq.CLEAR - 0.1, rng.uniform(250, 290), rng.uniform(4, 8.5), 0.13, limits=(-2.8, 0.8, 2.8, hq.CLEAR))
                if soft and rng.random() < 0.45:
                    q = rng.uniform(0.8, 1.7)
                    d.blob(zone, f, rng.uniform(-1, 1), rng.uniform(8, 13), q, "broken", 0.02, 1.2, 13, 0.35)
                    p = f[:3, 3] + f[:3, 2] * 1.1
                    d.rubble(zone, p[0], p[1], z + 0.06, 1.6, 9, 0.5)
        # Panels that have come off the ceiling.
        for _ in range(int((rng.integers(1, 4) + area / (900 if soft else 2200)) * near)):
            x, y = rng.uniform(x0 + 5, x1 - 5), rng.uniform(y0 + 4, y1 - 4) + HY
            if any(q[1].startswith("PanelLamp") and abs(q[2][2, 3] - z - hq.CLEAR) < 1 and np.abs(q[2][:2, 3] - (x, y)).max() < 5 for q in s.instances):
                continue
            c = d.k.of("Daños " + zone).to(x, y, z).ghost()
            top = hq.CLEAR
            c.box("plastic_dark", -1.5, -1.5, top - 0.03, 1.5, 1.5, top + 0.02)
            for u0, v0, u1, v1 in ((-1.6, -1.6, 1.6, -1.5), (-1.6, 1.5, 1.6, 1.6), (-1.6, -1.5, -1.5, 1.5), (1.5, -1.5, 1.6, 1.5)):
                c.box("alloy", u0, v0, top - 0.08, u1, v1, top + 0.02)
            for _ in range(2):  # Wires
                u, v, l = rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(1, 2.6)
                c.rod("rubber", (u, v, top - 0.02), (u + 0.15, v, top - l * 0.6), 0.05, sides=5)
                c.rod("rubber", (u + 0.15, v, top - l * 0.6), (u - 0.2, v + 0.2, top - l), 0.05, sides=5)
            if d.free(x, y, 1.9, z + 0.4, z + 4):
                c.to(0.4, 0.2, 0.05, rng.uniform(0, 90)).mesh("shell", np.array([(-1.4, -1.4, 0), (1.4, -1.4, 0), (1.4, 0.6, 0), (-0.2, 1.4, 0), (-1.4, 1.0, 0)] + [(-1.4, -1.4, 0.12), (1.4, -1.4, 0.12), (1.4, 0.6, 0.12), (-0.2, 1.4, 0.12), (-1.4, 1.0, 0.12)]), [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)])
                d.rubble(zone, x, y, z + 0.06, 2.2, 8, 0.4, "shell")
        # Papers, where there were desks.
        if title in ("Lobby", "General", "Colonel", "Commanders", "Sergeants", "Strategic map", "Command room", "Gate control", "Radar and servers", "Corridor 3"):
            c = d.k.of("Daños " + zone).ghost()
            for _ in range(int(area / 90 * near)):
                x, y = rng.uniform(x0 + 2, x1 - 2), rng.uniform(y0 + 2, y1 - 2) + HY
                if d.free(x, y, 0.5, z + 0.3, z + 3):
                    c.to(x, y, z + 0.09, rng.uniform(0, 360)).mesh("linen", [(-0.36, -0.5, 0), (0.36, -0.5, 0), (0.36, 0.5, 0.0), (-0.36, 0.5, 0.03)], [(0, 1, 2, 3)])
    # The lobby was the last thing that they held.
    f = on_wall(-39.5, HY - 40, 1, 90)
    d.bullets("HQ piso 1", f, 0, 6, 14, 0.9, 0.05)
    d.bullets("HQ piso 1", on_wall(39.5, HY - 22, 1, -90), 0, 5, 12, -0.9, 0.1)
    d.bullets("HQ piso 1", on_wall(-37, HY - 8.5, 1, 0), 0, 7, 11, 0.8, -0.1)
    d.bullets("HQ piso 1", on_wall(66, HY + 64.5, 1, 0), -10, 7, 8, 0.8)


def lamps(d):
    """Some do not work any more, and a few hang."""
    rate = {"PanelLamp": 0.32, "TubeLamp": 0.4, "BunkerLamp": 0.2, "StreetLamp": 0.65, "FloodMast": 0.45, "Floodlight": 0.45}
    for i, (zone, name, m, tag) in enumerate(d.store.instances):
        if name not in rate:
            continue
        below = zone in ("HQ subsuelo", "HQ compuerta")
        dice = d.rng.random() * (3 if below else 1)
        if dice > rate[name]:
            continue
        if name == "PanelLamp" and dice < 0.05:  # From one of its ends.
            m = m.copy()
            m[:3, 3] += m[:3, 0] * 3 * (1 - math.cos(math.radians(24))) + (0, 0, -3 * math.sin(math.radians(24)) - 0.02)
            m[:3, :3] = m[:3, :3] @ rotation((0, 1, 0), -24)
        d.store.instances[i] = (zone, d.dead(name), m, tag)
