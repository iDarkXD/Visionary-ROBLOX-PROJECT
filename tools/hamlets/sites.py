"""Writes where each town and lot goes in the map, and what it has: sites.py -- <out.json>.

Map: X to the east, Z to the south, in studs. Model: X to the east, Y to the north, with the street of a town along X and the front of a lot to -Y.
turn: degrees that the model turns seen from above, counterclockwise."""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import base  # First: it finds the kit.
import kit
import loners
import towns

here = os.path.dirname(os.path.abspath(__file__))
roads = json.load(open(os.path.join(here, "../../previews/Carreteras/trazado.json"), encoding="utf8"))
HIGH = {"snow": 33.9, "farm": -0.9, "mine": 3.2}  # Agreed with the roads
CITY = {"Casa 11": -5.15}  # In a garden of the main city: its street is at -5.75 and its ground 0.6 higher (tools/city/plan.py, HOUSE_11)
TURN = {"snow": 0, "farm": 0, "mine": 270}


def build(make):
    store = kit.Store()
    base.library(store)
    return store, make(kit.Kit(store, "Sitio"))


def marks(store, k0=None):
    n = {}
    for _, name, _, _ in store.marks:
        n[name] = n.get(name, 0) + 1
    return n


def turned(at, turn, x, y):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return [round(at[0] + x * c - y * s, 1), round(at[1] - (x * s + y * c), 1)]


out = {"towns": {}, "lots": {}}
for which, name in towns.NAMES.items():
    store, t = build(lambda k: towns.build(k, which))
    at = roads["villages"][which.capitalize()]["at"]
    places = []
    for zone, h, k in t.homes:
        xs, ys = [r["box"][0] for r in h.rooms] + [r["box"][2] for r in h.rooms], [r["box"][1] for r in h.rooms] + [r["box"][3] for r in h.rooms]
        x, y = (float(v) for v in ((k.m[:3, :3] @ [(min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0]) + k.m[:3, 3])[:2]) if xs else (float(k.m[0, 3]) + 24, float(k.m[1, 3]) + 32)
        places.append(dict(name=zone, model=[round(x, 1), round(y, 1)], map=turned(at, TURN[which], x, y), rooms=len(h.rooms) or 1))
    out["towns"][name] = dict(at=[round(v, 1) for v in at], height=HIGH[which], turn=TURN[which], size=[420, 320], marks=marks(store), places=places)
for n in loners.LOTS:
    lot = roads["lots"][f"Casa {n}"]
    store, t = build(lambda k: loners.build(k, n))
    out["lots"][f"Casa {n}"] = dict(at=lot["at"], height=CITY.get(f"Casa {n}", lot["height"]), turn=round((180 - lot["looks"]) % 360, 1), size=[90, 90], rooms=sum(len(h.rooms) for _, h, _ in t[n].homes), marks=marks(store))
json.dump(out, open(sys.argv[-1], "w", encoding="utf8"), ensure_ascii=False, indent=1)
for n, t in {**out["towns"], **out["lots"]}.items():
    print(n, t["at"], t["height"], t["turn"], t.get("rooms", len(t.get("places", []))), t["marks"])
