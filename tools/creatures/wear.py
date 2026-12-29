"""The clothes of the game (the suits of iDark, Visionary_Trajes_Blender) laid flat over the blocks of a zombie.

Each pixel of the texture of a body looks for the cloth in front of it, and takes its colour, its relief and its shine.
The folder with the suits is in VISIONARY_SUITS; what is worked out is kept in VISIONARY_CACHE.
"""
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import skins
from kit import F32, V

ROOT = os.environ.get("VISIONARY_SUITS", "")
CACHE = os.environ.get("VISIONARY_CACHE", "")
REACH = 0.34
STEP = int(os.environ.get("VISIONARY_STEP", 1))


def linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4).astype(F32)


def pixels(path, color):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, F32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[..., :3].copy()
    bpy.data.images.remove(im)
    return linear(a) if color else a


def sample(im, uv):
    h, w = im.shape[:2]
    x, y = np.mod(uv[:, 0], 1) * w - 0.5, np.mod(uv[:, 1], 1) * h - 0.5
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    a, b = (x - i)[:, None].astype(F32), (y - j)[:, None].astype(F32)
    i0, i1, j0, j1 = i % w, (i + 1) % w, j % h, (j + 1) % h
    return (im[j0, i0] * (1 - a) + im[j0, i1] * a) * (1 - b) + (im[j1, i0] * (1 - a) + im[j1, i1] * a) * b


def folder(piece):
    for c in os.listdir(os.path.join(ROOT, "2_Piezas")):
        d = os.path.join(ROOT, "2_Piezas", c, piece)
        if os.path.isdir(d):
            return d
    raise SystemExit("There is no piece %s in %s" % (piece, ROOT))


def load(piece):
    """Its meshes, without running anything of the file."""
    with bpy.data.libraries.load(os.path.join(folder(piece), piece + ".blend")) as (a, b):
        b.objects = a.objects
    return [o for o in b.objects if o.type == "MESH"]


def tint_of(name):
    h = name.split(".")[0].rsplit("_", 1)[1]
    return linear(np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], F32))


def triangles(obs):
    """All in the space of the body: corners, normals and texture places of each triangle, and its material."""
    P, N, U, M, names = [], [], [], [], []
    for o in obs:
        me = o.data
        me.calc_loop_triangles()
        n = len(me.loop_triangles)
        lv = np.empty(n * 3, np.int64); me.loop_triangles.foreach_get("loops", lv)
        vi = np.empty(n * 3, np.int64); me.loop_triangles.foreach_get("vertices", vi)
        mi = np.empty(n, np.int64); me.loop_triangles.foreach_get("material_index", mi)
        co = np.empty(len(me.vertices) * 3, F32); me.vertices.foreach_get("co", co)
        nr = np.empty(len(me.loops) * 3, F32); me.corner_normals.foreach_get("vector", nr)
        uv = np.empty(len(me.loops) * 2, F32); me.uv_layers[0].uv.foreach_get("vector", uv)
        W = np.array(o.matrix_basis, F32)
        co = co.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
        nr = nr.reshape(-1, 3) @ W[:3, :3].T
        turn = np.array([-1, -1, 1], F32)
        P.append((co * turn / 100 + np.array([0, 0, 3], F32))[vi].reshape(n, 3, 3))
        N.append((nr * turn / np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9))[lv].reshape(n, 3, 3))
        U.append(uv.reshape(-1, 2)[lv].reshape(n, 3, 2))
        k = []
        for m in me.materials:
            if m.name.split(".")[0] not in names:
                names.append(m.name.split(".")[0])
            k.append(names.index(m.name.split(".")[0]))
        M.append(np.array(k)[mi])
    return [np.concatenate(a) for a in (P, N, U, M)] + [names]


def project(K, piece, variant=None, skip=()):
    """What a skin sees of a piece: dict(hit, mat, names, base, rough, metal, normal, out), one row for each pixel."""
    file = os.path.join(CACHE, "%s_%s_%d_%08x.npz" % (piece, (variant or "") + "".join(skip), K.size, len(K.x))) if CACHE else ""
    if file and os.path.exists(file):
        d = np.load(file, allow_pickle=False)
        return {k: d[k] for k in d.files}
    obs = [o for o in load(piece) if not any(k in o.data.materials[0].name for k in skip)]
    T = {}
    for l in range(6):
        g = [o for o in obs if skins.limb(o.name.split("_")[0]) == l]
        if g:
            T[l] = triangles(g)
    names = sorted({n for t in T.values() for n in t[4]})
    n = len(K.x)
    tri, limb = np.full(n, -1), K.limb
    for l, (P, _, _, _, _) in T.items():
        tree = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(len(P) * 3).reshape(-1, 3).tolist())
        for (part, face), (a, b, w, h) in K.where.items():
            if skins.limb(part) != l:
                continue
            i = np.arange(a, b).reshape(h, w)       # One ray for each pixel, or for 2 x 2 in drafts.
            c = i[::STEP, ::STEP]
            o, d = K.P[c.ravel()] + K.N[c.ravel()] * F32(REACH), -K.N[c.ravel()]
            r = np.array([-1 if q is None else q for q in (tree.ray_cast(Vector(p), Vector(v), REACH + 0.05)[2] for p, v in zip(o.tolist(), d.tolist()))]).reshape(c.shape)
            tri[i] = np.repeat(np.repeat(r, STEP, 0), STEP, 1)[:h, :w]
    out = dict(hit=np.zeros(n, bool), mat=np.zeros(n, np.uint8), names=np.array(names), base=np.zeros((n, 3), np.float16), rough=np.full(n, 0.8, np.float16), metal=np.zeros(n, np.float16),
               normal=np.zeros((n, 3), np.float16), out=np.zeros(n, np.float16))
    out["normal"][:, 2] = 1
    d = os.path.join(folder(piece), piece)
    maps = {k: pixels("%s_%s.jpg" % (d, k if k != "Color" or not variant else "Color_" + variant), k == "Color") for k in ("Color", "Normal", "Roughness", "Metalness") if os.path.exists("%s_%s.jpg" % (d, k))}
    for l, (P, N, U, M, own) in T.items():
        at = np.flatnonzero((limb == l) & (tri >= 0))
        if not len(at):
            continue
        t = tri[at]
        p, q = P[t], K.P[at] + K.N[at] * F32(REACH)
        e1, e2, dr = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], -K.N[at]
        h = np.cross(dr, e2)
        det = (e1 * h).sum(1)
        det = np.where(np.abs(det) < 1e-9, 1e-9, det)
        s = q - p[:, 0]
        u = (s * h).sum(1) / det
        c = np.cross(s, e1)
        v = (dr * c).sum(1) / det
        w = np.clip(np.stack([1 - u - v, u, v], 1), 0, 1)
        w /= w.sum(1, keepdims=True)
        far = ((p * w[:, :, None]).sum(1) - K.P[at])
        uv = (U[t] * w[:, :, None]).sum(1)
        nn = (N[t] * w[:, :, None]).sum(1)
        nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        d1, d2 = U[t][:, 1] - U[t][:, 0], U[t][:, 2] - U[t][:, 0]
        r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
        r = np.where(np.abs(r) < 1e-12, 1e-12, r)
        tu = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r[:, None]
        tv = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / r[:, None]
        for a in (tu, tv):
            a -= nn * (a * nn).sum(1, keepdims=True)
            a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
        if "Normal" in maps:
            m = sample(maps["Normal"], uv) * 2 - 1
            nn = tu * m[:, :1] + tv * m[:, 1:2] + nn * np.maximum(m[:, 2:3], 0.2)
            nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        out["hit"][at] = True
        out["mat"][at] = np.array([names.index(k) for k in own])[M[t]]
        out["base"][at] = sample(maps["Color"], uv)
        if "Roughness" in maps:
            out["rough"][at] = sample(maps["Roughness"], uv)[:, 0]
        if "Metalness" in maps:
            out["metal"][at] = sample(maps["Metalness"], uv)[:, 0]
        B = np.cross(K.N[at], K.T[at])
        z = np.maximum((nn * K.N[at]).sum(1), 0.12)
        k = np.stack([(nn * K.T[at]).sum(1), (nn * B).sum(1), z], 1)
        out["normal"][at] = k / np.linalg.norm(k, axis=1, keepdims=True)
        out["out"][at] = (far * K.N[at]).sum(1)
    for o in obs:
        bpy.data.objects.remove(o)
    if file:
        mine = "%s.%d.npz" % (file[:-4], os.getpid())     # Whole or not at all: other builds may be reading.
        np.savez(mine, **out)
        os.replace(mine, file)
    return out
