"""Can something as wide as a truck go over the bridge? `sh run.sh _drive.py [width]`: how far it gets, in studs, from the city."""
import importlib, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import base, build, kit
import plan as P
wide = float(sys.argv[-1]) if sys.argv[-1].replace(".", "").isdigit() else 9
long = P.BRIDGE[3]
P.BRIDGE = (0, 0, 90, long)
st = kit.Store(); base.library(st); k = kit.Kit(st, "x"); importlib.import_module("bridge").build(k)
every = [(np.asarray(c), np.asarray(r), np.asarray(s)) for _, c, r, s in st.colliders]
for _, prop, m, _ in [*st.instances, *st.joined]:
    q = np.linalg.norm(m[:3, 0])
    every += [(m[:3, :3] @ c + m[:3, 3], (m[:3, :3] / q) @ t, np.asarray(z) * q) for c, t, z in st.props[prop]["colliders"]]
C = 0.5
X, Y = np.meshgrid(np.arange(-14, 14, C), np.arange(0, long, C), indexing="ij")
shut, floor = np.zeros(X.shape, bool), np.zeros(X.shape, bool)
for c, r, s in every:
    for z in (0.3 - 0.5, *np.arange(1.5, 9, 0.5)):  # What is under 1.2 (kerbs, rubble) a wheel goes over
        p = (np.stack([X, Y, np.full(X.shape, z)], -1) - c) @ r
        hit = (np.abs(p) <= s / 2 + 0.01).all(-1)
        if z < 0: floor |= hit
        else: shut |= hit
bad = shut | ~floor
n = int(wide / 2 / C)
free = ~bad
i, j = np.nonzero(bad)
for a, b in zip(i, j):
    for d in range(-n, n + 1):
        w = int((n * n - d * d) ** 0.5)
        if 0 <= a + d < X.shape[0]: free[a + d, max(b - w, 0):b + w + 1] = False
free[:n] = False; free[-n:] = False
seen = np.zeros(X.shape, bool); todo = [(a, 0) for a in np.nonzero(free[:, 0])[0]]
for t in todo: seen[t] = True
while todo:
    a, b = todo.pop()
    for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
        if 0 <= q[0] < X.shape[0] and 0 <= q[1] < X.shape[1] and free[q] and not seen[q]: seen[q] = True; todo.append(q)
print("WIDE", wide, "gets to", float(Y[seen].max()) if seen.any() else None, "of", long)
