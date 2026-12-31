"""Things of one part of the city that are inside of another part: `sh run.sh whole.py`."""

import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np  # noqa: E402

import base  # noqa: E402
import build  # noqa: E402
import kit  # noqa: E402


def over(a, b):
    """How deep two boxes are in each other, by their axes."""
    d = b[0] - a[0]
    best = 1e9
    for r in (a[1], b[1]):
        for i in range(3):
            n = r[:, i]
            gap = (np.abs(n @ a[1]) @ a[2] + np.abs(n @ b[1]) @ b[2]) / 2 - abs(n @ d)
            if gap <= 0:
                return 0
            best = min(best, gap)
    return best


store = kit.Store()
base.library(store)
k = kit.Kit(store, "Lost Vegas")
every = []
for name in build.MODULES:
    n0, n1, n2 = len(store.instances), len(store.colliders), len(store.joined)
    importlib.import_module(name).build(k)
    for zone, prop, m, _ in [*store.instances[n0:], *store.joined[n2:]]:
        s = np.linalg.norm(m[:3, 0])
        for c, t, z in store.props[prop]["colliders"]:
            every.append((m[:3, :3] @ c + m[:3, 3], (m[:3, :3] / s) @ t, np.asarray(z) * s, prop, name))
    for zone, c, r, s in store.colliders[n1:]:
        every.append((np.asarray(c), np.asarray(r), np.asarray(s), zone, name))
mid = np.array([e[0] for e in every])
size = np.array([np.linalg.norm(e[2]) / 2 for e in every])
who = np.array([build.MODULES.index(e[4]) for e in every])
found = {}
for i, a in enumerate(every):
    near = np.nonzero((np.linalg.norm(mid - mid[i], axis=1) < size + size[i]) & (who > who[i]))[0]
    for j in near:
        b = every[j]
        top = min(a[0][2] + (np.abs(a[1]) @ a[2])[2] / 2, b[0][2] + (np.abs(b[1]) @ b[2])[2] / 2)
        d = over(a, b)
        if d > 0.3 and top > 1.2:  # Pavements and grounds do go under others
            key = (a[3], a[4], b[3], b[4])
            if d > found.get(key, (0,))[0]:
                found[key] = d, np.round(a[0], 1).tolist(), np.round(b[0], 1).tolist(), np.round(b[2], 1).tolist()
print("BETWEEN PARTS", len(found), "of", len(every))
for q, (d, p, r, z) in sorted(found.items(), key=lambda e: -e[1][0]):
    print("   ", *q, round(float(d), 2), p, r, z)
