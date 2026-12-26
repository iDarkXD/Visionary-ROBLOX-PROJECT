"""Natural eyes for the creatures that are to be uploaded: a white one with a black pupil, instead of a black one with a pale point
(iDark, 2026-12-26). The initial one has them already, and those of the screamer are closed.

    blender -b Zombis.blend --python ojos.py -- pictures_folder out.blend

It paints over the pictures of the bodies in the .blend, and writes in the folder those that change."""

import os
import re
import sys

import bpy
import numpy as np

folder, out = sys.argv[sys.argv.index("--") + 1 :][:2]
WHITE, DARK, BLACK = (np.array(c) / 255 for c in ((232, 226, 212), (38, 26, 24), (22, 19, 24)))
BIG = {"Nocturno_Avanzado": 1.175, "Nocturno_Mutante": 1.35}  # As in characters.py: to see at night.


def flat(me):
    """The front of the head: for each texel, its place (h to the side, z up), and which texels are of it."""
    me.calc_loop_triangles()
    uv = me.uv_layers[0].data
    h, z, inside = np.zeros((S, S)), np.zeros((S, S)), np.zeros((S, S), bool)
    for t in me.loop_triangles:
        if t.normal.y > -0.5:
            continue
        a = np.array([(*uv[l].uv, 1) for l in t.loops]).T
        p = np.array([me.vertices[me.loops[l].vertex_index].co for l in t.loops])
        if abs(np.linalg.det(a)) < 1e-12:
            continue
        low, high = np.floor(a[:2].min(1) * S).astype(int) - 1, np.ceil(a[:2].max(1) * S).astype(int) + 1
        low, high = np.clip(low, 0, S), np.clip(high, 0, S)
        x, y = np.meshgrid(np.arange(low[0], high[0]), np.arange(low[1], high[1]))
        b = np.einsum("ij,jkl->ikl", np.linalg.inv(a), np.array([(x + 0.5) / S, (y + 0.5) / S, np.ones(x.shape)]))
        m = (b > -0.02).all(0)
        h[y[m], x[m]], z[y[m], x[m]] = p[:, 0] @ b[:, m], p[:, 2] @ b[:, m]
        inside[y[m], x[m]] = True
    return h, z, inside


def coat(m, color):
    global a
    m = np.clip(m, 0, 1)[..., None]
    a = a * (1 - m) + color * m


def edge(d):
    """1 inside, 0 outside, with a soft border of one texel. d: how far in, in studs."""
    return np.clip(d / texel + 0.5, 0, 1) * inside


def eye(x, w, t):
    """The shape of the one that was there: a lid that is flat above and round below."""
    u, v = h - x, z - 4.62
    d = np.sqrt((u / w) ** 2 + ((v + t * 0.35) / (t * 1.25)) ** 2)
    coat(np.minimum(edge((1.32 - d) * t), edge(t * 0.80 - v)), DARK)
    white = np.minimum(edge((1.10 - d) * t), edge(t * 0.52 - v))
    coat(white, WHITE)
    coat(white * np.clip((v - t * 0.05) / (t * 0.5), 0, 1) * 0.35, DARK)  # The shadow of the lid.
    r = np.sqrt(u**2 + (v + t * 0.28) ** 2)
    coat(np.minimum(white, edge(t * 0.72 - r)), BLACK)
    coat(edge(t * 0.17 - np.sqrt((u - t * 0.24) ** 2 + (v + t * 0.02) ** 2)), WHITE)


for o in [o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_Head")]:
    who = o.name[:-5]
    if who in ("Inicial", "Simple_Chillador"):
        continue
    im = next(n.image for n in o.material_slots[0].material.node_tree.nodes if n.type == "TEX_IMAGE" and "Color" in n.image.name)
    S = im.size[0]
    a = np.empty(S * S * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(S, S, 4)
    whole, a = a, a[..., :3].astype(float)
    h, z, inside = flat(o.data)
    texel = 1 / np.sqrt(inside.sum() / (np.ptp(h[inside]) * np.ptp(z[inside])))
    before = a.copy()
    big = BIG.get(who, 1.0)
    if who == "Simple_Semi":  # Its human eye was a black oval: skin from the cheek, and one like the other.
        m = np.sqrt(((h + 0.20) / 0.078) ** 2 + ((z - 4.61) / 0.125) ** 2)
        m = np.clip((1.12 - m) / 0.14, 0, 1) * inside
        yy, xx = np.nonzero(m)
        near = np.argwhere(inside)
        spots = np.stack([h[inside], z[inside]], 1)
        skin = np.empty((len(yy), 3))
        for i, (p, q) in enumerate(zip(h[yy, xx], z[yy, xx])):
            skin[i] = before[tuple(near[((spots - (p, q - 0.24)) ** 2).sum(1).argmin()])]
        a[yy, xx] += (skin - a[yy, xx]) * m[yy, xx][:, None]
        eye(-0.205, 0.076, 0.046)
        eye(0.215, 0.082, 0.050)
    elif who == "Progresion":  # Only the left one has begun to change: it has no iris.
        eye(0.205, 0.074, 0.046)
    else:
        for s in (-1, 1):
            eye(0.215 * s, 0.082 * big, 0.050 * big)
    whole = whole.copy()
    whole[..., :3] = a
    im.pixels.foreach_set(whole.astype(np.float32).ravel())
    im.update()
    name = re.sub(r"\.\d+$", "", im.name)
    im.file_format = "PNG"
    im.save(filepath=os.path.join(folder, name + ".png"), save_copy=True)
    im.pack()
    print("OJOS", name, S, "texels cambiados", int((np.abs(a - before).max(2) > 0.004).sum()))
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)
