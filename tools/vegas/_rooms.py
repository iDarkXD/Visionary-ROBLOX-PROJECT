"""_rooms.py module ...: every room, where it is in the world and its doors to its middle, for the cameras."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import base, kit, shell, importlib, numpy as np
import neon as N
s = kit.Store(); base.library(s)
for m in sys.argv[sys.argv.index("--") + 1 :]:
    importlib.import_module(m).build(kit.Kit(s, "V"))
for z, n, m, h, (a, b, c, d) in shell.ALL:
    p, q = (m @ np.array([a, b, h, 1]))[:3], (m @ np.array([c, d, h, 1]))[:3]
    print(z, n, np.round(np.minimum(p, q), 1).tolist(), np.round(np.maximum(p, q), 1).tolist()[:2])
print("RATTLER", sum(N.advance(c, "MAGNETO") for c in "RATTLER") * 2.1)
