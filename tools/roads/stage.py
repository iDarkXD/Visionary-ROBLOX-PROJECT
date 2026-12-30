"""The ground around, to look at the roads, and the pictures."""

import math
import os

import bpy
import numpy as np

import emit
import land
import net
import base  # noqa: F401
import mats
from mathutils import Vector

SKIN = {"Desert": ("Arena_Dorada", "E2CDA2", 30), "Forest": ("Pasto_Oscuro", "8F8A6C", 30), "Jungle": ("Pasto_Verde", "77805E", 30), "Snow": ("Nieve_Blanca", "EEF2F6", 34), "Plains": ("Pasto_Seco", "C4BC9C", 30),
        "Toxic": ("Pasto_Seco", "A8A868", 30), "Canyon": ("TierraSeca_Rojiza", "968F8A", 40), "Savanna": ("Pasto_Seco", "D6C599", 30), "Meadow": ("Pasto_Verde", "8F8D68", 30), "Burnt": ("Ceniza_Oscura", "7E746A", 30), "Swamp": ("Barro_Marron", "8C8263", 30)}


def skin(name):
    title = "Suelo " + name
    m = bpy.data.materials.get(title)
    if m:
        return m
    stem, dye, _ = SKIN[name]
    m = bpy.data.materials.new(title)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    shader = n["Principled BSDF"]
    tex, mix = n.new("ShaderNodeTexImage"), n.new("ShaderNodeMix")
    tex.image = bpy.data.images.load(mats._find(stem + "_0_Color"), check_existing=True)
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1
    mix.inputs[7].default_value = (*mats.linear(dye), 1)
    l.new(tex.outputs["Color"], mix.inputs[6])
    l.new(mix.outputs[2], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.95
    return m


def ground(cx, cy, size=900, step=8.0, far=2600, name="Terreno", grid=None):
    """Fine near the point and coarse far away."""
    where = emit.collection("Terreno de muestra")
    for ob in list(where.objects):
        bpy.data.objects.remove(ob)
    span = np.unique(np.concatenate([np.arange(-size / 2, size / 2 + 1, step), np.arange(size / 2, far + 1, 40), -np.arange(size / 2, far + 1, 40)]))
    xs, ys = grid if grid else (cx + span, cy + span)
    x, y = np.meshgrid(xs, ys, indexing="ij")
    if grid:  # By strips: all at once does not fit in the memory.
        parts = [net.graded(x[i : i + 24], y[i : i + 24]) for i in range(0, len(xs), 24)]
        h, water = np.vstack([p[0] for p in parts]), np.vstack([p[1] for p in parts])
    else:
        h, water = net.graded(x, y)
    n, m = x.shape
    lands = land.sample(x, -y, fine=False)[1]
    pts = np.column_stack([x.ravel(), y.ravel(), h.ravel()])
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = (i * m + j).ravel()
    faces = np.column_stack([a, a + m, a + m + 1, a + 1])
    keep = np.ones(len(faces), bool)
    for r, s0, s1 in net._tunnels():  # A hole in it where it would close the mouths.
        mid = pts[faces].mean(1)
        some = np.where(np.hypot(mid[:, 0] - r.at((s0 + s1) / 2)[0], mid[:, 1] - r.at((s0 + s1) / 2)[1]) < (s1 - s0))[0]
        for f in some:
            s, lat = r.near(mid[f, 0], mid[f, 1])
            z = r.at(s)[2]
            q = pts[faces[f], 2]
            edge = min(abs(s - s0), abs(s - s1)) < 14
            if edge and abs(lat) < r.half + 22 and q.max() - q.min() > 14:
                keep[f] = False
            if s0 - 12 < s < s1 + 12 and abs(lat) < r.half + 5 and pts[faces[f], 2].min() < z + 30 and pts[faces[f], 2].max() > z + 1:
                keep[f] = False
    faces = faces[keep]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pts.tolist(), [], faces.tolist())
    names = list(land.PLAN["LANDS"])
    for q in names:
        mesh.materials.append(skin(q))
    kind = lands[:-1, :-1].ravel()[keep]
    mesh.polygons.foreach_set("material_index", kind.astype(np.int32))
    uv = mesh.uv_layers.new(name="UVMap")
    loops = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", loops)
    scale = np.array([SKIN[q][2] for q in names])[np.repeat(kind, 4)]
    uv.data.foreach_set("uv", (pts[loops][:, :2] / scale[:, None]).astype(np.float32).ravel())
    mesh.shade_smooth()
    ob = bpy.data.objects.new(name, mesh)
    where.objects.link(ob)
    if (~np.isnan(water)).any():
        w = bpy.data.meshes.new("Agua")
        wet = ~np.isnan(water)
        q = np.column_stack([x.ravel(), y.ravel(), np.nan_to_num(water.ravel(), nan=0)])
        ok = (wet[:-1, :-1] & wet[1:, :-1] & wet[1:, 1:] & wet[:-1, 1:]).ravel()[keep]
        w.from_pydata(q.tolist(), [], faces[ok].tolist())
        mat = bpy.data.materials.get("Agua de muestra") or bpy.data.materials.new("Agua de muestra")
        mat.use_nodes = True
        s = mat.node_tree.nodes["Principled BSDF"]
        s.inputs["Base Color"].default_value = (0.03, 0.07, 0.07, 1)
        s.inputs["Roughness"].default_value = 0.08
        w.materials.append(mat)
        where.objects.link(bpy.data.objects.new("Agua", w))
    return ob


def whole(step=16.0):
    """The ground of all the map, for the file that is saved."""
    return ground(0, 0, grid=(np.arange(-6000, 6001, step), np.arange(-4500, 4501, step)))


def height(x, y):
    return float(net.graded(np.array([x]), np.array([y]))[0][0])


def look(path, r, s, back=70, side=0.0, up=22, ahead=60, aim=0.0, lens=26, down=0.0, exposure=0.0, free=False):
    """From behind a point of a road, looking along it."""
    q = net.net().roads[r] if isinstance(r, str) else r
    eye = q.at(max(0, s - back), 0) if abs(side) < q.half + 8 else q.at(s - back, side)
    eye = q.at(np.clip(s - back, 0, q.long), side)
    z = q.at(np.clip(s - back, 0, q.long))[2]
    floor = height(eye[0], eye[1]) if abs(side) > q.half + 6 else z
    t = q.at(np.clip(s + ahead, 0, q.long), aim)
    emit.shoot(path, (eye[0], eye[1], (floor if not free else z) + up), (t[0], t[1], t[2] + 4 - down), lens, exposure=exposure)


def day(dim=1.0):
    emit.sky(1.0 * dim, 5.2 * dim, (52, 0, -50), (0.60, 0.68, 0.78), (1, 0.92, 0.8))
    haze()


def haze(density=0.00022, color=(0.72, 0.74, 0.74)):
    pass
