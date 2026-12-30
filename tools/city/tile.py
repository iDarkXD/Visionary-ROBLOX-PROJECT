"""Several pictures in one, to look at them: tile.py -- out columns width name name ..."""
import os, sys
import bpy, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
out, cols, wide = a[0], int(a[1]), int(a[2])
ims = []
for n in a[3:]:
    im = bpy.data.images.load(os.path.join(os.environ["OUT"], n + ".jpg"))
    w, h = im.size
    im.scale(wide, round(h * wide / w))
    p = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(p)
    ims.append(p.reshape(im.size[1], im.size[0], 4))
H = max(i.shape[0] for i in ims); rows = (len(ims) + cols - 1) // cols
s = np.ones((rows * H, cols * wide, 4), np.float32)
for i, p in enumerate(ims):
    r, c = rows - 1 - i // cols, i % cols
    s[r * H:r * H + p.shape[0], c * wide:c * wide + wide] = p
im = bpy.data.images.new("t", s.shape[1], s.shape[0]); im.pixels.foreach_set(s.ravel())
im.filepath_raw = os.path.join(os.environ["OUT"], out + ".jpg"); im.file_format = "JPEG"; im.save()
