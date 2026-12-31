"""What whoever puts the roads in the game needs to know about the ground: previews/Carreteras/montaje.json and relieve.npz.   run.sh mount.py

Map space: X east, Z south, Y up. In Studio everything goes through TownBuilder.ORIGIN, as the rest of the places."""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np

import net as nets
import base
import kit
import metro

N = nets.net()
spot = lambda p: [round(float(p[0]), 1), round(float(p[2]), 2), round(float(-p[1]), 1)]
line = metro.line()
F = metro.frame(kit.Kit(kit.Store(), "x"), sum(metro.STATION) / 2, 0, 0, True).m
out = {
    "about": __doc__.split("\n")[0],
    "ground": {"file": "relieve.npz", "x": "x[i]", "z": "z[j]", "height": "height[i, j]", "note": "ground with the roads levelled, every 8 studs; the asphalt is 0.55 over it"},
    "openings": [],
    "bridges": [], "tunnels": [],
    "metro": {"half": metro.OUT + 1, "low": -3, "high": 25, "note": "carve from low to high over each point, half to each side", "points": [spot(line.at(s)) for s in np.arange(0, line.long, 24)] + [spot(line.at(line.long))]},
    "station": {"middle": spot(F[:3, 3]), "half": [51, 136], "low": -2, "high": 33, "note": "half: across the line, along the line. Its stairs go out at the right of who travels to Las Vegas, up to 185 studs from the middle, 20 wide (the hall, 70 wide and 52 deep, 23 over the platform)"},
    "exits": [],
    "water": {"from": metro.FLOOD[0], "to": metro.FLOOD[1]},
}
for r in N.roads.values():
    for k, a, b in r.structures:
        ss = np.linspace(a, b, max(2, int((b - a) / 24)))
        out["tunnels" if k == "tunnel" else "bridges"].append({"road": r.key, "half": r.half + 2, **({"low": -1, "high": 30} if k == "tunnel" else {}), "points": [spot(r.at(s)) for s in ss]})
for s, side in metro.doors():
    out["exits"].append({"middle": spot(line.at(s, side * 44)), "half": 13, "corners": [spot(metro.frame(kit.Kit(kit.Store(), "x"), s, 0, 0, True).to(0, 0, 0, 0 if side > 0 else 180).to(x_, y_, 0).m[:3, 3]) for x_, y_ in ((34, -11), (54, -11), (54, 11), (34, 11))], "note": "shaft from the level of the rails to the street; corners: the hole of its stairs"})
with open(os.path.join(os.path.dirname(nets.FILE), "montaje.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
x, y = np.arange(-6000, 6001, 8.0), np.arange(-4500, 4501, 8.0)
h = []
for i in range(0, len(x), 12):
    X, Y = np.meshgrid(x[i : i + 12], y, indexing="ij")
    h.append(nets.graded(X, Y)[0].astype(np.float32))
np.savez_compressed(os.path.join(os.path.dirname(nets.FILE), "relieve.npz"), x=x.astype(np.float32), z=(-y[::-1]).astype(np.float32), height=np.vstack(h)[:, ::-1])
print("bridges", len(out["bridges"]), "tunnels", len(out["tunnels"]), "exits", out["exits"], "ground", np.vstack(h).shape)
