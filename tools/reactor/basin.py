"""The shape of the toxic lake: where its shore is, how high its ground is at each place, and how far from the water that place is.

The map digs a bowl there (MapGround.lua), and its survey is in ground.npz. Here that bowl gets a shore of its own: a beach of mud with the
steps that the water left as it went down, that never reaches the edge of ToxicWater, the piece of the map. The canal opens into it, so
canal.py is what this is made from, and canal.ground() asks here for what is inside of WINDOW.
"""

import numpy as np

import canal
import plan

LEVEL = canal.LAKE
WINDOW = (-210, -940, 350, -530)  # x0, y0, x1, y1
CELL = 2.0
WATER = (plan.LAKE[0] - 230, plan.LAKE[1] - 190, plan.LAKE[0] + 230, plan.LAKE[1] + 190)  # ToxicWater: 460 x 380.
OUT = 46.0  # How far from the water the shore goes: there, the ground is that of the map.
IN = 26.0  # And how far under it.


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(seed, x, y, step):
    """Smooth hills between -1 and 1, one every `step` studs. Always the same."""
    grid = np.random.default_rng(seed).uniform(-1, 1, (64, 64))
    u, v = np.asarray(x) / step + 1000.37, np.asarray(y) / step + 1000.71
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    g = lambda p, q: grid[p % 64, q % 64]
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def blur(z, many):
    for _ in range(many):
        p = np.pad(z, 1, mode="edge")
        z = (p[1:-1, 1:-1] * 2 + p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 6
    return z


def lake_of(wet, i, j):
    """Of all that is under the level, what is joined to a place."""
    seen = np.zeros_like(wet)
    todo = [(i, j)]
    seen[i, j] = True
    while todo:
        i, j = todo.pop()
        for u, v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= u < wet.shape[0] and 0 <= v < wet.shape[1] and wet[u, v] and not seen[u, v]:
                seen[u, v] = True
                todo.append((u, v))
    return seen


def far(z, level):
    """How far each node is from the line where z crosses the level: more than 0 over it."""
    some = []
    for axis in (0, 1):
        a, b = (z[:-1], z[1:]) if axis == 0 else (z[:, :-1], z[:, 1:])
        i, j = np.nonzero((a > level) != (b > level))
        t = (level - a[i, j]) / (b[i, j] - a[i, j])
        some.append(np.stack([i + t, j], 1) if axis == 0 else np.stack([i, j + t], 1))
    line = np.vstack(some) * CELL
    nodes = np.stack(np.meshgrid(np.arange(z.shape[0]), np.arange(z.shape[1]), indexing="ij"), 2).reshape(-1, 2) * CELL
    out = np.empty(len(nodes))
    for i in range(0, len(nodes), 4000):
        out[i : i + 4000] = np.sqrt(((nodes[i : i + 4000, None] - line[None]) ** 2).sum(2)).min(1)
    return out.reshape(z.shape) * np.where(z > level, 1, -1)


class Basin:
    def __init__(self):
        x0, y0, x1, y1 = WINDOW
        self.x, self.y = np.arange(x0, x1 + 1, CELL), np.arange(y0, y1 + 1, CELL)
        x, y = np.meshgrid(self.x, self.y, indexing="ij")
        self.gx, self.gy = x, y
        land = np.array([[canal.natural(a, b) for b in self.y] for a in self.x])
        soft = blur(land, 40)  # The survey has a point every 20 studs: its shore was a line of corners.
        soft += noise(501, x, y, 34) * 0.9 + noise(502, x, y, 13) * 0.5 + noise(503, x, y, 6) * 0.2
        # Water never reaches the sides of the piece.
        a, b, c, d = WATER
        side = np.maximum.reduce([a + 34 - x, x - (c - 26), b + 34 - y, y - (d - 26)])
        soft = soft + np.maximum(0, side) * 0.55
        dug = np.array([[canal.cut_land(a, b, soft[i, j]) for j, b in enumerate(self.y)] for i, a in enumerate(self.x)])
        mouth = (x < 30) & (y > -760) & np.array([[canal.T.where(a, b)[0] < canal.T.long + 14 and abs(canal.T.where(a, b)[1]) < 46 for b in self.y] for a in self.x])
        wet = dug < LEVEL
        whole = lake_of(wet, int((plan.LAKE[0] - x0) / CELL), int((plan.LAKE[1] - y0) / CELL))
        dug = np.where(wet & ~whole & ~mouth, LEVEL + 0.8, dug)  # Pools out of the lake are dry.
        d = far(blur(dug, 2), LEVEL)
        # The beach: steps that the water left, each one where it stood for a time; and where it no longer reached, a small bank.
        step = np.zeros_like(d)
        for at, high in ((5.5, 0.22), (10.5, 0.28), (16.5, 0.34), (27.0, 0.75)):
            step += high * smooth(at - 0.9, at + 0.9, d + noise(int(at * 10), x, y, 11) * 1.8)
        beach = LEVEL + 0.036 * np.maximum(d, 0) + step + noise(504, x, y, 5) * 0.07 * smooth(1, 6, d)
        under = LEVEL - np.minimum(5.5, 0.17 * np.maximum(-d, 0)) + noise(505, x, y, 9) * 0.12 * smooth(1, 6, -d)
        plain = np.maximum(blur(land, 6), LEVEL + 0.4)
        self.z = np.where(d > 0, beach + (plain - beach) * smooth(20, OUT - 2, d), under + (np.minimum(dug, under) - under) * smooth(8, 38, -d))
        # By the canal, what canal.py says; and by the plant, that its ground is level.
        s = np.array([[canal.T.where(a, b) for b in self.y] for a in self.x])
        self.canal = smooth(4, -26, s[..., 0] - canal.T.long) * smooth(62, 44, np.abs(s[..., 1])) * (y > -700)
        old = np.array([[canal.dug(a, b) for b in self.y] for a in self.x])
        self.z += (old - self.z) * np.maximum(self.canal, smooth(OUT - 4, OUT + 8, d))
        self.d = d

    def _at(self, grid, x, y):
        u, v = (x - WINDOW[0]) / CELL, (y - WINDOW[1]) / CELL
        i, j = min(max(int(u), 0), grid.shape[0] - 2), min(max(int(v), 0), grid.shape[1] - 2)
        a, b = u - i, v - j
        return float((grid[i, j] * (1 - a) + grid[i + 1, j] * a) * (1 - b) + (grid[i, j + 1] * (1 - a) + grid[i + 1, j + 1] * a) * b)

    def ground(self, x, y):
        return self._at(self.z, x, y)

    def far(self, x, y):
        """Studs to the water: less than 0 inside of it."""
        return self._at(self.d, x, y)

    def under(self, x, y):
        """How much lower than the shore the ground of the map has to be there, not to come out through it."""
        d = self.far(x, y)
        return float(1.5 * smooth(OUT - 1, OUT - 9, d) * smooth(-IN - 1, -IN + 7, d) * (1 - smooth(0.1, 0.6, self._at(self.canal, x, y))))

    def away(self, x, y):
        """The direction, over the ground, that goes away from the water."""
        g = np.array((self.far(x + 2, y) - self.far(x - 2, y), self.far(x, y + 2) - self.far(x, y - 2)))
        return g / max(1e-6, np.hypot(*g))

    def line(self, d, step=1.0):
        """Points of the line that is at a distance d from the water, all around, one every `step` studs."""
        cx, cy = plan.LAKE[0], plan.LAKE[1]
        out = []
        for a in np.linspace(0, 2 * np.pi, 1440, endpoint=False):
            c, s = np.cos(a), np.sin(a)
            r = np.arange(300, 20, -2.0)
            q = [self.far(cx + c * k, cy + s * k) if WINDOW[0] < cx + c * k < WINDOW[2] and WINDOW[1] < cy + s * k < WINDOW[3] else 99 for k in r]
            i = next((i for i, v in enumerate(q) if v < d), None)
            if i:
                t = (q[i - 1] - d) / (q[i - 1] - q[i])
                k = r[i - 1] + (r[i] - r[i - 1]) * t
                p = (cx + c * k, cy + s * k)
                if not out or np.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= step:
                    out.append(p)
        return np.array(out)


_made = []


def get():
    if not _made:
        _made.append(Basin())
    return _made[0]


def inside(x, y):
    return WINDOW[0] < x < WINDOW[2] and WINDOW[1] < y < WINDOW[3]
