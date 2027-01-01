"""_level.py module x y: the floors around a point, a line for each row (y), for looking why the check does not pass."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "check.py"), encoding="utf8").read().rsplit("main()", 1)[0]
exec(compile(src, os.path.join(here, "check.py"), "exec"))
a = sys.argv[sys.argv.index("--") + 1 :]
store = kit.Store(); base.library(store)
importlib.import_module(a[0]).build(kit.Kit(store, "V"))
x, y = float(a[1]), float(a[2])
box = (x - 12, y - 12, x + 12, y + 12)
every = [(np.asarray(c), np.asarray(r), np.asarray(s)) for n, c, r, s in named(store) if not n.startswith("Door")]
level, nx, ny = columns(every, box)
for j in range(ny // 2 + 7, ny // 2 - 8, -1):
    print("L", round(box[1] + (j + .5) * CELL, 1), *["/".join(f"{float(q):.1f}" for q in level[i * ny + j] if q > -20) for i in range(nx // 2 - 4, nx // 2 + 5)])
