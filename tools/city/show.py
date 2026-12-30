"""A sheet of props, side by side: show.py -- file columns name,name... ; without names, those of things.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import base, emit, house, kit, things

args = sys.argv[sys.argv.index("--") + 1:]
store = kit.Store()
base.library(store)
before = set(store.props)
base.dark_lamps(store)
things.props(store)
names = args[2].split(",") if len(args) > 2 else [n for n in store.props if n not in before]
k = kit.Kit(store, "Hoja")
cols, x, y, deep = int(args[1]), 0, 0, 0
wide = 0
for i, n in enumerate(names):
    a = house.bounds(store, n)
    if i and i % cols == 0:
        x, y, deep = 0, y - deep - 5, 0
    k.put(n, x - a[0], y - a[4], -min(0, a[2]))
    k.text("paint_black", n, x + (a[3] - a[0]) / 2, y - (a[4] - a[1]) - 2.2, 0.1, 1.1, flat=True)
    x += max(a[3] - a[0], 6) + 3
    deep = max(deep, a[4] - a[1] + 2)
    wide = max(wide, x)
    tris = sum(kit.count(s[2]) for g in store.props[n]["solids"].values() for s in g)
    print(n, tris, [round(float(v), 1) for v in a])
k.box("slab", -10, y - deep - 10, -1, wide + 5, 25, 0)
emit.emit(store, "Hoja")
for m in bpy.data.materials:
    m.use_backface_culling = True
emit.sky(0.7, 3.0, (42, 0, -25))
emit.setup(1900, 1200, 12)
high = -y + deep + 20
emit.shoot(os.path.join(os.environ["OUT"], args[0] + ".jpg"), (wide / 2, y - deep - max(wide, high) * 0.75, max(wide, high) * 0.8), (wide / 2, (y - deep) / 2, 0), 34)
