"""What holds the pieces of props that were in the air: those of the air base are mended here, because its generator is not touched from
the plant, and those that come cut out of the library get a bracket from the loose piece to the nearest place of the rest."""

from collections import Counter, defaultdict

import numpy as np
from mathutils import Vector

import kit
import loose

TIED = {  # name: (material of the bracket, its radius)
    "HeliBody": ("burnt_dark", 0.05), "HeliTail": ("burnt_dark", 0.12), "Helicopter_0": ("steel_dark", 0.12),
    "ArmoredCar_0 abierto": ("steel_dark", 0.12), "ArmoredCar_1 quemado": ("burnt_dark", 0.12), "ArmoredCar_0": ("steel_dark", 0.12),
}


GONE = (  # Irons, cracks and dirt that chance left over a hole or outside of what they were on: (zone, material, low, high).
    ("Reactor 1", "rebar", (65, 118, 24), (67, 121.2, 28.2)),
    ("Reactor 2", "rebar", (-373.4, 215.6, 25), (-372.3, 216.6, 28.6)),
    ("Reactor 2", "rebar", (-415.8, 211.9, 36.6), (-414.8, 213.3, 40.8)),
    ("Nave de turbinas 2 columnas", "rebar", (-519.6, -7.2, 37), (-518.6, -6.1, 41)),
    ("Nave de turbinas 2 columnas", "rebar", (-602.1, 20.7, 51), (-601.1, 22.1, 54.9)),
    ("Daños Reactor 1", "crack", (172, 44.7, 6), (179.3, 45.1, 12.3)),
    ("Abandono piso 1", "grime", (440.2, 180.3, 3.9), (440.6, 182.3, 6.5)),
)


def more(store, name):
    """A kit that adds to a prop that exists. Its lists are its own from now on: some are shared with the one it was made from."""
    p = store.props[name]
    p["solids"] = defaultdict(list, {m: list(g) for m, g in p["solids"].items()})
    return kit.Kit(store, None, None, p).ghost()


def base(store):
    """Before anything is made from them."""
    g = more(store, "Shower")  # Its pipe hung from nothing where the wall is not just behind.
    g.box("tile", -2.4, -0.12, 0, 2.4, 0, 7.6)
    g = more(store, "OperatingTable")  # The rests for the arms
    for s in (-1, 1):
        g.box("alloy", min(s * 1.2, s * 1.9), 0.95, 2.86, max(s * 1.2, s * 1.9), 1.15, 3.04)
    g = more(store, "VestStand")  # The pole reaches the helmet.
    g.rod("steel_dark", (0, 0, 5.2), (0, 0, 6.12), 0.1, sides=8)
    g.box("steel_olive", -0.3, -0.62, 5.25, 0.3, -0.5, 5.4)
    g = more(store, "PartsWall")  # The board stands on the bench.
    for x in (-4.8, 4.8):
        g.box("steel_dark", x - 0.15, -0.2, 3.25, x + 0.15, 0, 3.7)
    p = kit.prop(store, "SinksWindow")  # The ones under a window: a mirror would hang in the air before the glass.
    sinks = store.props["Sinks"]
    for mat, some in sinks["solids"].items():
        p.prop["solids"][mat].extend(s for s in some if s[1][:, 2].max() < 4.05)
    p.prop["colliders"].extend(sinks["colliders"])


def tie(store):
    """Brackets, once every prop is made, and out with what nothing can hold."""
    for zone, mat, low, high in GONE:
        q = store.solids[zone]
        q[mat] = [s for s in q[mat] if not ((s[1] >= low).all() and (s[1] <= high).all())]
    for name, (mat, r) in TIED.items():
        if name not in store.props:
            continue
        some = loose.parts(store.props[name])
        who = loose.join(some)
        main = Counter(who).most_common(1)[0][0] if name.startswith("Heli") else max(set(who), key=lambda w: sum(np.prod(p.high - p.low) for p, q in zip(some, who) if q == w))
        body = [p for p, w in zip(some, who) if w == main]
        g = None
        for w in sorted(set(who) - {main}):
            best = (99.0, None, None)
            for p in (p for p, q in zip(some, who) if q == w):
                for v in p.skin[:: max(1, len(p.skin) // 300)]:
                    for b in body:
                        at, _, _, d = b.tree.find_nearest(Vector(v), best[0])
                        if at is not None and d < best[0]:
                            best = (d, np.array(v), np.array(at))
            d, a, b = best
            if a is None or d > 1.2:
                continue
            g = g or more(store, name)
            e = (b - a) / max(d, 1e-6) * 0.12
            g.rod(mat, tuple(a - e), tuple(b + e), r, sides=6)
