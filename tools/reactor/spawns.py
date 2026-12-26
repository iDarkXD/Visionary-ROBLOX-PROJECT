"""Where the enemies can appear: places that walk.py reaches from outside, moved to where a body fits.

kind says who is thematic there: "Visionary" (the looters, in their camp and where they search), "Mutant" (what reactor 2 and the water left) and
"Worker" (those who stayed inside). group is the building or the yard, for the game to fill them one at a time.
"""

import math

import numpy as np

import basin
import canal
import emit
import kit
import lake
import plan
import walk

WHO = {
    "camp": "Visionary", "command": "Visionary", "evacuation": "Visionary", "triage": "Mutant", "control": "Mutant", "medical": "Mutant", "fire": "Visionary", "fuel": "Worker", "workshop": "Visionary", "substation": "Worker",
    "tanks": "Worker", "pump house 1": "Worker", "checkpoint": "Visionary", "service gate": "Visionary", "waste": "Mutant", "turbine hall 2": "Mutant", "graveyard": "Mutant", "parking": "Visionary",
}
FLOORS = {1: "Worker", 2: "Visionary", 3: "Worker", 4: "Worker", 5: "Visionary"}
SKIP = ("top of the first", "fire", "seat of the chief", "on the base of TG-4", "on the base of TG-3", "helipad", "transformers", "machines of the roof")  # Not to stand alone there.
BODY = (3.0, 3.0, 6.0)


class Room:
    """What is solid near a place."""

    def __init__(self, store):
        some = list(emit.every_collider(store))
        self.c = np.array([s[1] for s in some])
        self.r = np.array([s[2] for s in some])
        self.h = np.array([s[3] for s in some]) / 2
        self.reach = np.linalg.norm(self.h, axis=1)

    def near(self, x, y, z):
        far = np.linalg.norm(self.c - (x, y, z + 3), axis=1)
        some = far < self.reach + 5
        return self.c[some], self.r[some], self.h[some]

    def free(self, x, y, z):
        c, r, h = self.near(x, y, z)
        w, d, t = BODY
        p = np.array([(x + a * w / 2, y + b * d / 2, z + 0.7 + e * (t - 0.7)) for a in (-1, 0, 1) for b in (-1, 0, 1) for e in (0, 0.25, 0.5, 0.75, 1)])
        q = np.einsum("nij,pni->pnj", r, p[:, None] - c[None])
        return not (np.abs(q) < h[None]).all(2).any()

    def floor(self, x, y, z):
        """The height of what one stands on, from a stud and a half over z to two under it. The ground is at 0."""
        c, r, h = self.near(x, y, z)
        for top in np.arange(z + 1.5, z - 2.05, -0.1):
            if top <= 0.05 and z < 2:
                return 0.0
            q = np.einsum("nij,ni->nj", r, np.array((x, y, top)) - c)
            if (np.abs(q) < h).all(1).any():
                return float(top)
        return None


def places(store):
    room, out = Room(store), []

    def add(zone, x, y, z, kind, group):
        for i in range(60):  # In a spiral, until it fits.
            a, d = i * 2.4, 0.9 * math.sqrt(i)
            u, v = x + math.cos(a) * d, y + math.sin(a) * d
            f = room.floor(u, v, z)
            if f is not None and room.free(u, v, f):
                m = kit.turn((i * 137) % 360, (u, v, f + 0.05))
                out.append((zone, "EnemySpawn", m, {"kind": kind, "group": group}))
                return True
        print("    no room for", group, x, y, z)
        return False

    for title, (_, _, some) in {**walk.YARDS, **walk.ZONES}.items():
        for name, (x, y, *up) in some.items():
            if name not in SKIP:
                add("Enemigos", x, y, up[0] if up else 0.0, WHO[title], title)
    mx, my = plan.BUILDINGS["main"][2:4]
    for n, name, x, y in walk.ROOMS:
        add("Enemigos", mx + x, my + y, 1 + 17 * (n - 1), FLOORS[n], f"main floor {n}")
    B = basin.get()
    line = [p for p in B.line(22.0, 1.0) if B._at(B.canal, *p) < 0.02]
    for p in line[:: max(1, len(line) // 9)]:  # Around the lake.
        room_ = room.floor(*p, B.ground(*p) + 0.5)
        if room_ is not None and room.free(*p, room_ + 0.4):
            out.append(("Enemigos", "EnemySpawn", kit.turn(0, (*p, room_ + 0.1)), {"kind": "Mutant", "group": "lake"}))
    x, y, z = next(q[1] for q in lake.PLACES if q[0] == "the station, inside")
    add("Enemigos", x, y, z, "Visionary", "lake station")
    return out
