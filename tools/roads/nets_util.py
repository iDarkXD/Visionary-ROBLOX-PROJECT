"""Things on uneven ground."""

import math

import numpy as np

import net as nets


def heights(x, y):
    return nets.graded(np.asarray(x, float), np.asarray(y, float))


def wet(x, y):
    h, w = heights([x], [y])
    return bool(not np.isnan(w[0]) and h[0] < w[0] + 0.5)


def uneven(x, y, r):
    a = np.linspace(0, 2 * math.pi, 8, endpoint=False)
    return float(np.ptp(heights(x + np.cos(a) * r, y + np.sin(a) * r)[0]))


def on_ground(k, name, x, y, yaw, a, b, sink=0.15):
    """Puts a prop leaning as the ground does under it. a, b: half its length (y) and its width (x)."""
    t = math.radians(yaw)
    fx, fy = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
    p = [np.array([x, y]) + fx * i * b * 0.8 + fy * j * a * 0.8 for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1))]
    h = heights([q[0] for q in p], [q[1] for q in p])[0]
    u = np.array([*(fx * 1.6 * b), h[1] - h[0]])
    v = np.array([*(fy * 1.6 * a), h[3] - h[2]])
    u, v = u / np.linalg.norm(u), v / np.linalg.norm(v)
    w = np.cross(u, v)
    w /= np.linalg.norm(w)
    v = np.cross(w, u)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = u, v, w, (x, y, h.mean() - sink)
    k.tilt(m).put(name, 0, 0, 0)
