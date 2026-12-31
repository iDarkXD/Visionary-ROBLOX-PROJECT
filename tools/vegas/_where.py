import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, base, kit, shell, importlib
s = kit.Store(); base.library(s)
for n in sys.argv[sys.argv.index("--")+1:]:
    shell.ALL.clear(); importlib.import_module(n).build(kit.Kit(s, "x"))
    for zone, label, m, z, (a, b, c, d) in shell.ALL:
        p, q = m @ np.array([a, b, z, 1]), m @ np.array([c, d, z, 1])
        if z < 20: print(zone[:22], "|", label, np.round(np.minimum(p, q)[:3]).astype(int).tolist(), np.round(np.maximum(p, q)[:2]).astype(int).tolist())
