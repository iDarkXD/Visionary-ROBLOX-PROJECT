"""How far the rock is from a point: with it, timber, lamps and veins are put against the real walls."""

import math

import numpy as np


class Probe:
    def __init__(self, f, axes):
        self.f, self.axes = f, axes
        self.low = np.array([a[0] for a in axes], float)
        self.step = float(axes[0][1] - axes[0][0])

    def value(self, p):
        """More than zero inside the rock, between the points of its grid."""
        q = np.clip((np.array(p, float) - self.low) / self.step, 0, np.array(self.f.shape) - 1.001)
        i = q.astype(int)
        t = q - i
        c = self.f[i[0] : i[0] + 2, i[1] : i[1] + 2, i[2] : i[2] + 2]
        c = c[0] * (1 - t[0]) + c[1] * t[0]
        c = c[0] * (1 - t[1]) + c[1] * t[1]
        return float(c[0] * (1 - t[2]) + c[1] * t[2])

    def far(self, p, d, most=60.0, step=0.4):
        """How far one goes from p in the direction d without touching rock."""
        p, d = np.array(p, float), np.array(d, float)
        d /= np.linalg.norm(d)
        s = 0.0
        while s < most:
            if self.value(p + d * s) > 0:
                return s
            s += step
        return most

    def floor(self, x, y, z):
        """The height of the floor under a point."""
        return z - self.far((x, y, z), (0, 0, -1), 40, 0.15)

    def out(self, p):
        """Where the air is, from a wall."""
        g = np.array([self.value(np.array(p) + e) - self.value(np.array(p) - e) for e in np.eye(3) * 2.2])
        return -g / max(np.linalg.norm(g), 1e-9)

    def wall(self, p, angle, most=60.0):
        """The place of a wall seen from p in that direction (radians), and the turn of what hangs on it and looks away from it."""
        d = np.array((math.cos(angle), math.sin(angle), 0))
        s = self.far(p, d, most)
        if s >= most:
            return None
        q = np.array(p, float) + d * s
        n = self.out(q)
        return q, math.degrees(math.atan2(n[1], n[0])) + 90, s, n
