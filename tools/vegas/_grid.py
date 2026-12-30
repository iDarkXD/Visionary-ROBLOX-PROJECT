"""_grid.py out.jpg columns a.jpg b.jpg ...: pictures together, to look at them at once."""
import sys

import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1 :]
tiles = []
for p in a[2:]:
    i = bpy.data.images.load(p)
    i.colorspace_settings.name = "Non-Color"
    w, h = i.size
    x = np.empty(w * h * 4, np.float32)
    i.pixels.foreach_get(x)
    tiles.append(x.reshape(h, w, 4))
n = int(a[1])
while len(tiles) % n:
    tiles.append(np.ones_like(tiles[0]))
rows = [np.concatenate(tiles[i : i + n], 1) for i in range(0, len(tiles), n)]
x = np.concatenate(rows[::-1], 0)
o = bpy.data.images.new("o", x.shape[1], x.shape[0])
o.colorspace_settings.name = "Non-Color"
o.pixels.foreach_set(x.ravel())
o.filepath_raw, o.file_format = a[0], "JPEG"
o.save()
