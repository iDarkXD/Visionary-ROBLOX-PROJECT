"""_near.py module x y z r: what is solid around a point."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "check.py"), encoding="utf8").read().rsplit("main()", 1)[0]
exec(compile(src, os.path.join(here, "check.py"), "exec"))
a = sys.argv[sys.argv.index("--") + 1 :]
store = kit.Store(); base.library(store)
importlib.import_module(a[0]).build(kit.Kit(store, "V"))
p = np.array([float(v) for v in a[1:4]]); r = float(a[4])
for n, c, R, s in named(store):
    c, R, s = np.asarray(c), np.asarray(R), np.asarray(s)
    e = np.abs(R) @ (s / 2)
    if (np.abs(c - p) < e + r).all():
        print(n, np.round(c - e, 1).tolist(), np.round(c + e, 1).tolist())
