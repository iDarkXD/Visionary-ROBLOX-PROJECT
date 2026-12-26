"""Measures the weapon models for src/client/Handling: where each magazine is grabbed and which way it
comes out, where the bolt, the charging handle, the pump or the slide is pulled from and how far it
goes, where the stock ends, and how near to the sights and how high over them the eye has to be.

    python tools/animations/measure_weapons.py <folder of the weapon models>

The folder has, for each weapon, <Name>.npz (<Part>/v, its vertices in studs of the model: +X to the
muzzle, +Y up, +Z to the right; and <Part>/t, its triangles) and <Name>_Data.lua (its pieces, as
WeaponSetup takes them). It writes src/client/Handling/WeaponShapes.lua.
"""
import os
import re
import sys

import numpy as np

STUDS_PER_MM = 0.0065
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "src/client/Handling/WeaponShapes.lua")
WEAPON_SCALE = 0.62  # As in HeldItem.
STOCKS = ("Stock", "CheekRest", "CheekPiece", "ButtP")
CHEEK = 0.05  # Studs from the eye down to the stock, at least.
EYE_ROOM, FARTHEST = 0.16, 1.9  # As in WeaponHandling.
# Where it has to be clear, in degrees from the middle of the view: the upper half of a small circle.
# Something as thin as the post of a front sight may be in it.
CLEAR = [(x, y) for y in (0.08, 0.2, 0.32, 0.44) for x in (-0.44, -0.3, -0.15, 0, 0.15, 0.3, 0.44) if x * x + y * y < 0.27]
COVERED, HIGHEST, STEP = 0.25, 0.2, 0.004
# What is pulled, pushed or opened, and where it is grabbed (see handle).
MOVING = {
    "ChargingHandle": "side", "SideCharger": "side", "BoltCarrier": "side", "OpRod": "side", "Bolt": "knob",
    "BoltCatch": "side", "CockingLever": "side", "SlideStop": "side", "Slide": "slide", "Pump": "below", "Forend": "below",
    "FeedCover": "cover", "Belt": "middle", "Shell": "middle", "Round": "middle", "Rounds": "middle", "Cylinder": "middle",
    "EjectorRod": "middle", "Crane": "middle", "Barrel": "middle",
}
HEADER = """--[[
	WeaponShapes (ModuleScript, client only)

	Made by tools/animations/measure_weapons.py from the models of the weapons: do not edit. Places
	are in studs of the model (+X to the muzzle, +Y up, +Z to the right). For each weapon:
		butt    the middle of its rear end
		eye     how far from the sight the eye has to be at least, in studs of the hands, for the rear
		        of the weapon not to cover the view
		stock   how far from the sight its stock begins, if it is so high that the eye would be inside
		over    how much higher than the sight the eye goes, in the same studs, for the weapon not to cover
		        what it aims at
		mag     its magazine: the way it comes out, where it is grabbed, its top, the upper corner of its
		        front, and its size
		parts   what moves: where it is grabbed, how far it slides back, and what it turns around
]]

local v = Vector3.new

return {
"""


def numbers(text):
    return [float(v) for v in re.findall(r"-?[\d.]+(?:e-?\d+)?", text)]


def read_data(path):
    text = open(path, encoding="utf-8").read()
    points = {k.lower(): numbers(v) for k, v in re.findall(r"^\t\t(\w+) = Vector3\.new\(([^)]*)\),", text, re.M)}
    moves, pivots = {}, {}
    for m in re.finditer(r"^\t\t(\w+) = \{ Center = .*?Pivot = Vector3\.new\(([^)]*)\)(.*)\},", text, re.M):
        pivots[m[1]] = numbers(m[2])
        move = re.search(r'Moves = "([^"]*)"', m[3])
        moves[m[1]] = move[1] if move else ""
    return points, moves, pivots


def read_scales():
    text = open(os.path.join(ROOT, "src/shared/WeaponCatalog.lua"), encoding="utf-8").read()
    scales = {}
    for m in re.finditer(r'^\t(\w+) = \{ "[^"]*", "\w+", "\w+", \d+, [^\n]*', text, re.M):
        scale = re.search(r"\bscale = ([\d.]+)", m[0])
        scales[m[1]] = WEAPON_SCALE * (float(scale[1]) if scale else 1)
    return scales


def r(values, digits=3):
    return [round(float(v), digits) for v in values]


def stroke(move, default):
    m = re.search(r"slides -X (\d+)", move)
    return float(m[1]) * STUDS_PER_MM if m else default


# The box around the cut of a mesh at that height: where its edges cross it.
def cut(v, triangles, height):
    points = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = v[triangles[:, i]], v[triangles[:, j]]
        crosses = (a[:, 1] - height) * (b[:, 1] - height) < 0
        a, b = a[crosses], b[crosses]
        points.append(a + (b - a) * ((height - a[:, 1]) / (b[:, 1] - a[:, 1]))[:, None])
    points = np.concatenate(points)
    return (points.min(0), points.max(0)) if len(points) else (v.min(0), v.max(0))


# Which way a magazine comes out: along its upper half.
def magazine(v, triangles, move):
    low, high = v.min(0), v.max(0)
    height = high[1] - low[1]

    def middle(share):
        a, b = cut(v, triangles, high[1] - share * height)
        return (a + b) / 2

    axis = middle(0.55) - middle(0.25)
    axis[2] = 0
    leans = height > 0.45 and move not in ("slides down", "slides +Y")
    axis = axis / np.linalg.norm(axis) if leans else np.array([0, -1.0, 0])
    top = cut(v, triangles, high[1] - 0.2 * height)
    return {"axis": r(axis), "grab": r(middle(0.88)), "size": r(high - low), "top": r(middle(0.15)),
            "front": r([top[1][0], high[1] - 0.2 * height, 0])}


# Where something that is pulled is grabbed: the knob that sticks out, or its rear end.
def handle(v, kind):
    low, high = v.min(0), v.max(0)
    center = (low + high) / 2
    if kind == "rear":
        end = v[v[:, 0] < low[0] + 0.08]
        return r((end.min(0) + end.max(0)) / 2)
    if kind == "knob":  # Of a bolt: what is farthest from its axis.
        away = np.hypot(v[:, 1], v[:, 2])
        knob = v[away > away.max() - 0.12]
        return r((knob.min(0) + knob.max(0)) / 2)
    if high[2] > -low[2] + 0.02:
        tip = v[v[:, 2] > high[2] - 0.05]
        return r((tip.min(0) + tip.max(0)) / 2)
    if -low[2] > high[2] + 0.02:
        tip = v[v[:, 2] < low[2] + 0.05]
        return r((tip.min(0) + tip.max(0)) / 2)
    return r([center[0], high[1], 0])


# How far from the sight the eye has to be, in studs of the game, for the rear of the weapon not to
# cover the view.
def eye_distance(parts, sight, scale):
    best = 0
    for name, v in parts.items():
        if name.startswith(STOCKS):
            continue
        down = (sight[1] - v[:, 1]) * scale
        near = (down < 0.16) & (v[:, 0] < sight[0] + 0.05)
        if near.any():
            behind = (sight[0] - v[near, 0]) * scale
            best = max(best, float((behind + np.abs(v[near, 2]) * scale / 0.16).max()))
    return best


# How far from the sight the stock begins, if the eye would be in it farther than that.
def stock_distance(parts, sight, scale):
    nearest = 9
    for name, v in parts.items():
        high = v[(sight[1] - v[:, 1]) * scale < CHEEK]
        high = high[high[:, 0] < sight[0] - 0.6 / scale]
        if len(high) and name.startswith(STOCKS):
            nearest = min(nearest, (sight[0] - float(high[:, 0].max())) * scale)
    return nearest


# How much of what has to be clear is covered by those triangles, seen from the origin: X ahead, Y up.
def covered(triangles):
    ahead = triangles[(triangles[:, :, 0] > 0.05).all(1)]
    seen = np.degrees(np.arctan(ahead[:, :, [2, 1]] / ahead[:, :, :1]))
    seen = seen[(seen.min(1) < 0.6).all(1) & (seen.max(1) > -0.6).all(1)]
    count = 0
    for point in np.array(CLEAR):
        sides = []
        for i in range(3):
            a, b = seen[:, i], seen[:, (i + 1) % 3]
            sides.append((b[:, 0] - a[:, 0]) * (point[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (point[0] - a[:, 0]))
        sides = np.array(sides)
        count += bool(((sides >= 0).all(0) | (sides <= 0).all(0)).any())
    return count / len(CLEAR)


# How much higher than the sight the eye has to be, in studs of the game, to see what it aims at.
def over_sight(file, parts, sight, scale, distances):
    triangles = np.concatenate([v[file[n + "/t"].astype(int)] for n, v in parts.items() if not n.startswith(STOCKS)])
    triangles = (triangles - np.array(sight)) * scale
    over = 0
    while over < HIGHEST and any(covered(triangles + np.array([d, -over, 0])) > COVERED for d in distances):
        over += STEP
    return over


# Where the part is grabbed, how far it slides and what it turns around.
def moving(v, kind, how, pivot):
    low, high = v.min(0), v.max(0)
    middle = (low + high) / 2
    travel = 0.5
    if kind == "side":
        # The handles of the AR kind are pulled from their rear end.
        at = handle(v, "rear" if how == "slides -X 75" and high[0] - low[0] > 0.6 else "side")
    elif kind == "knob":
        at = handle(v, "knob") if "lifts" in how else r(middle)
    elif kind == "slide":
        at = r([low[0] + 0.2 * (high[0] - low[0]), high[1], 0])
    elif kind == "below":
        at = r([middle[0], low[1], 0])
    elif kind == "cover":
        # The end that is far from its hinge.
        end = v[v[:, 0] < low[0] + 0.15] if pivot[0] > middle[0] else v[v[:, 0] > high[0] - 0.15]
        at = r([end[:, 0].mean(), high[1], 0])
    else:
        at = r(middle)
    return {"at": at, "stroke": round(stroke(how, travel), 3), "pivot": r(pivot)}


def lua(value):
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{k} = {lua(x)}" for k, x in value.items()) + " }"
    if isinstance(value, list):
        return "v(" + ", ".join(f"{x:g}" for x in value) + ")"
    return f"{value:g}"


def main(folder):
    lines = []
    for name, scale in sorted(read_scales().items()):
        file = np.load(os.path.join(folder, name + ".npz"))
        parts = {k[:-2]: file[k] for k in file if k.endswith("/v")}
        points, moves, pivots = read_data(os.path.join(folder, name + "_Data.lua"))
        everything = np.concatenate([v for n, v in parts.items() if "Bipod" not in n and "Monopod" not in n])
        rear = everything[everything[:, 0] < everything[:, 0].min() + 0.15]
        eye = eye_distance(parts, points["sight"], scale)
        shape = [f"\t\tbutt = {lua(r((rear.min(0) + rear.max(0)) / 2))}", f"\t\teye = {eye:.2f}"]
        stock = stock_distance(parts, points["sight"], scale)
        if stock < 9:
            shape.append(f"\t\tstock = {stock:.2f}")
        over = over_sight(file, parts, points["sight"], scale, (max(1, eye + EYE_ROOM), FARTHEST))
        if over > 0:
            shape.append(f"\t\tover = {over:.3f}")
        if "Magazine" in parts:
            shape.append("\t\tmag = " + lua(magazine(parts["Magazine"], file["Magazine/t"].astype(int), moves["Magazine"])))
        found = [f"\t\t\t{part} = {lua(moving(parts[part], kind, moves[part], pivots[part]))},\n"
                 for part, kind in MOVING.items() if part in parts and (kind != "middle" or moves[part] or part == "Belt")]
        if found:
            shape.append("\t\tparts = {\n" + "".join(found) + "\t\t}")
        lines.append(f"\t{name} = {{\n" + ",\n".join(shape) + ",\n\t},\n")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as out:
        out.write(HEADER + "".join(lines) + "}\n")
    print(len(lines), "weapons")


if __name__ == "__main__":
    main(sys.argv[1])
