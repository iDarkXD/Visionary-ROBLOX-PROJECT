"""Where everything is in the camp. In studs from the middle of the place: x to the east, y to the north.

The place is `Camp` of tools/map/MapPlan.lua, 340 x 320 of flat ground: there Z goes to the south, so z = -y. Its two ways in
are where the map leads: at the west, from the forest, and at the south.
"""

import math

import numpy as np

FLAT = (170, 160)  # Half of the flat ground.
WEST = (-158.0, -10.0, 26.0)  # Middle of the west gate, and how wide it is.
SOUTH = (-40.0, -149.0, 22.0)

# The wall, counterclockwise from the south post of the west gate to its north one. It opens at the two gates.
WALL = [
    [(-158, -23), (-160, -92), (-128, -142), (-51, -149)],
    [(-29, -149), (60, -151), (134, -132), (158, -80), (163, 30), (150, 104), (108, 142), (10, 151), (-92, 146), (-140, 126), (-159, 92), (-158, 3)],
]


def outline():
    return [p for run in WALL for p in run]


def inside(x, y, margin=0.0):
    pts = outline()
    hit = False
    near = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            hit = not hit
        d = np.array((bx - ax, by - ay), float)
        t = max(0, min(1, ((x - ax) * d[0] + (y - ay) * d[1]) / (d @ d)))
        near = min(near, math.hypot(x - ax - d[0] * t, y - ay - d[1] * t))
    return hit and near >= margin, near if hit else -near


# Where feet and wheels go: points, and half their width.
PATHS = [
    ([(-420, -40), (-300, -30), (-215, -14), (-158, -10), (-70, -8), (-14, -8)], 11),
    ([(-30, -380), (-52, -270), (-44, -190), (-40, -149), (-38, -84), (-32, -44), (-14, -14)], 9),
    ([(-14, -8), (18, -4), (18, 20)], 9),
    ([(26, -6), (60, -12), (80, -14)], 7),
    ([(8, -44), (30, -60), (56, -86), (100, -90)], 7),
    ([(56, -14), (74, -44), (124, -44)], 6),
    ([(-14, -4), (-34, 22), (-36, 46), (-70, 52), (-100, 34)], 6),
    ([(-70, 52), (-72, 84), (-40, 92)], 5),
    ([(-38, -42), (-54, -40)], 7),
    ([(44, 8), (68, 12), (110, 24), (112, 40)], 5),
]
YARDS = [(12, -26, 34), (18, 4, 22), (-24, -90, 26), (66, -72, 24), (104, -44, 18), (-140, -10, 22), (-106, -100, 14)]


def _near(x, y, line):
    best = 1e9
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - dx * t, y - ay - dy * t))
    return best


def _soft(d, half, edge):
    t = max(0, min(1, (half + edge - d) / (2 * edge)))
    return t * t * (3 - 2 * t)


def earth(x, y):
    """How much there is of trodden earth, mud and snow in a point, 0 to 1. The game paints its terrain with it."""
    ok, near = inside(x, y)
    soil = 0.62 * _soft(-near, 4, 10)
    for line, half in PATHS:
        soil = max(soil, _soft(_near(x, y, line), half, 5))
    mud = 0
    for a, b, r in YARDS:
        d = math.hypot(x - a, y - b)
        soil = max(soil, _soft(d, r, 7))
        mud = max(mud, 0.5 * _soft(d, r * 0.55, 8))
    for a, b, *_ in ALARMS:
        soil = max(soil, _soft(math.hypot(x - a, y - b), 11, 6))
    for line, half in PATHS[:2]:
        mud = max(mud, 0.62 * _soft(_near(x, y, line), half * 0.4, 4))
    cold = (x - 175) / 150 + max(0, y - 90) / 300  # The snow starts at the east and at the north, beyond the wall.
    snow = max(0, min(1, 0.5 + cold))
    if ok:
        snow = 0.52 * max(0, min(1, (x + y * 0.7 - 150) / 90)) * (1 - soil * 0.6)
    return soil, mud, snow


def wild(x, y):
    """Whether a tree of the forest can be there."""
    if inside(x, y)[0] or inside(x, y)[1] > -26:
        return False
    if any(math.hypot(x - a, y - b) < 24 for a, b, *_ in ALARMS):
        return False
    return all(_near(x, y, line) > half + 9 for line, half in PATHS)

# The towers of the corners: where, and to where they look (0: south), and the chest that they have.
TOWERS = [(-128, -106, -56, "Plank"), (130, -100, 60, "Scrap"), (124, 106, 142, "Plank"), (-112, 112, -146, "Scrap")]

# The tent of the chief: its middle and its turn. Its door looks to the south, to the fire. And how big it is.
LEADER = (18, 80, 0)
LEADER_SIZE = (78.0, 114.0)
# The two that are of their own size.
FEAST = dict(what="feast", w=42, long=76, wall=8.6, ridge=21.5, door=11.0, mat="tent_ochre", floor="boards", up=((1, 2), (1, 3), (1, 4), (-1, 3)), posts=True)
PRISON = dict(what="prison", w=26, long=48, wall=7.8, ridge=16.4, mat="tent_brown", floor="boards")
# The long ones: x, y, yaw (0: its door to the south), and what tents.tent() takes.
TENTS = [
    (-118, 62, 8, dict(what="sleep", kind="ridge", mat="tent_olive", floor="boards")),
    (-86, 80, -6, dict(what="care", kind="ridge", mat="tent_sand", floor="boards", up=((1, 1),))),
    (-58, 115, 82, dict(what="sleep", kind="hoop", mat="tent_brown", floor="boards")),
    (86, 88, 4, dict(what="store", kind="hoop", mat="tent_sand", floor="boards")),
    (126, 62, -10, dict(what="ground", kind="ridge", mat="tent_grey", floor="rugs")),
    (112, -14, -90, FEAST),
    (-60, 22, 90, dict(what="sleep", kind="hoop", mat="tent_olive", floor="boards")),
    (80, -116, -80, dict(what="craft", kind="ridge", mat="tent_brown", both=True)),
    (28, -120, -80, dict(what="armory", kind="hoop", mat="tent_grey", floor="boards")),
    (-84, -115, 96, dict(what="ground", kind="ridge", mat="tent_sand", floor="rugs")),
    (-120, -66, 5, dict(what="store", kind="hoop", mat="tent_olive")),
    (-76, -40, 90, PRISON),
]
# The cages of the captured zombies, outside. Each notices a player at ALARM studs, and they are where nobody gets to the wall without passing by one:
# if one moves, run unseen() again.
ALARM = 60


def _outward(x, y):
    """The turn of a cage that looks away from the wall (0: to the south)."""
    pts = np.array(outline(), float)
    d = np.roll(pts, -1, 0) - pts
    t = np.clip((((x, y) - pts) * d).sum(1) / (d * d).sum(1), 0, 1)
    away = (x, y) - pts - d * t[:, None]
    away = away[np.hypot(*away.T).argmin()]
    return round(math.degrees(math.atan2(away[0], -away[1])))


ALARMS = [(x, y, _outward(x, y), kind) for x, y, kind in (
    (-216, 20, "chillador"), (-196, -92, "comun"), (-20, -199, "chillador"), (-132, -186, "corredor"), (-190, 128, "comun"), (-96, 191, "semi"),
    (120, 179, "corredor"), (192, 91, "chillador"), (180, -124, "escupidor"), (88, -190, "semi"), (214, -17, "corredor"), (13, 205, "escupidor"),
)]


def unseen(reach=ALARM, step=4):
    """How many of the points along the wall can be reached from the forest without any cage noticing."""
    n = 720 // step
    line = -360 + step * (np.arange(n) + 0.5)
    x, y = np.meshgrid(line, line, indexing="ij")
    pts = np.array(outline(), float)
    stop, wall = np.zeros((n, n), bool), np.zeros((n, n), bool)
    for a, b in zip(pts, np.roll(pts, -1, 0)):
        with np.errstate(all="ignore"):
            stop ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0])
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1)
        wall |= np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t) < 8
    wall &= ~stop
    for u, v, *_ in ALARMS:
        stop |= np.hypot(x - u, y - v) < reach
    free = np.zeros((n, n), bool)
    free[0] = free[-1] = free[:, 0] = free[:, -1] = True
    count = 0
    while free.sum() != count:
        count = free.sum()
        more = free.copy()
        more[1:] |= free[:-1]
        more[:-1] |= free[1:]
        more[:, 1:] |= free[:, :-1]
        more[:, :-1] |= free[:, 1:]
        free = more & ~stop
    return int((free & wall).sum()), int(wall.sum())


FIRE = (12, -26)
KITCHEN = (102, -56, 180)
WORKSHOP = (66, -76, 0)


def footprints():
    """(name, x, y, yaw, half width, half length) of everything big, for plan()."""
    out = [("leader", LEADER[0], LEADER[1] - 7, LEADER[2], LEADER_SIZE[0] / 2 + 3, LEADER_SIZE[1] / 2 + 8)]
    out += [(f"tent {i} {t['what']}", x, y, yaw, t.get("w", 19) / 2 + 1, t.get("long", 44) / 2 + 1) for i, (x, y, yaw, t) in enumerate(TENTS)]
    out += [(f"tower {i}", x, y, yaw, 11, 11) for i, (x, y, yaw, _) in enumerate(TOWERS)]
    out += [("gate tower", -143.5, 15.6, 0, 11, 11), ("gate tower s", -143.5, -35.6, 0, 11, 11), ("south tower", -15.8, -134.5, 0, 11, 11), ("kitchen", *KITCHEN, 15, 11), ("workshop", *WORKSHOP, 17, 12), ("fire", *FIRE, 0, 15, 15)]
    return out


def corners(f):
    _, x, y, yaw, a, b = f
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return np.array([(x + c * u - s * v, y + s * u + c * v) for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))])


def plan():
    """What is over what, or too near to the wall."""
    some, bad = footprints(), []
    for i, f in enumerate(some):
        p = corners(f)
        bad += [(f[0], "wall", round(inside(*q)[1], 1)) for q in p if not inside(*q)[0] or inside(*q)[1] < 3]
        for g in some[i + 1 :]:
            q = corners(g)
            axes = [(q_[(j + 1) % 4] - q_[j]) for q_ in (p, q) for j in (0, 1)]
            if all((p @ n).min() < (q @ n).max() and (q @ n).min() < (p @ n).max() for n in axes):
                bad.append((f[0], g[0]))
    return bad


if __name__ == "__main__":
    print(plan() or "nothing collides")
    print("points of the wall that no cage watches, of all:", unseen(), "with 5 studs less:", unseen(ALARM - 5))
