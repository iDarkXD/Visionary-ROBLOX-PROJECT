"""The pieces of the town, the four tables and the creatures, in .fbx packs for Open Cloud and the data to put them together:

    blender -b Pueblo.blend --python pack.py -- pueblo folder
    blender -b Mesas.blend --python pack.py -- mesas folder
    blender -b Zombis.blend --python pack.py -- criaturas folder Zombis

Each mesh goes once, at the origin, with one material and no pictures: those are uploaded apart. The .json has, for each
mesh, its middle (c) and its size (s) with the axes of Roblox, and where it goes. Of the rest of the town only the look
changes, and its materials are made in Studio from the pictures."""

import collections
import hashlib
import json
import os
import sys

import bpy
import numpy as np

KIND, OUT, *REST = sys.argv[sys.argv.index("--") + 1 :]
R = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])
TOP = 14e6  # Bytes that a pack may weigh, more or less.
FLATS = {0: "TonoLiso_00", 0.25: "TonoLiso_25", 0.55: "TonoLiso_55", 0.75: "TonoLiso_75", 0.92: "TonoLiso_92"}
meshes = {}


def rounded(values, n=4):
    return [round(float(v), n) + 0.0 for v in values]


def placed(ob):
    """Where it is. That of Blender is not worked out in what is not shown."""
    here = ob.matrix_parent_inverse @ ob.matrix_basis
    return placed(ob.parent) @ here if ob.parent else here


def points(mesh):
    v = np.empty(len(mesh.vertices) * 3, "f")
    mesh.vertices.foreach_get("co", v)
    return v.reshape(-1, 3).astype(float)


def triangles(mesh):
    mesh.calc_loop_triangles()
    return len(mesh.loop_triangles)


def box(mesh, name):
    here = points(mesh) @ R.T
    low, high = here.min(0), here.max(0)
    n = triangles(mesh)
    assert 0 < n < 20000 and (high - low).max() < 2048, (name, n, high - low)
    meshes[name] = {"c": rounded((low + high) / 2), "s": rounded(np.maximum(high - low, 0.001)), "n": n}


def write(title, some):
    """some: (name, mesh). In as many files as it takes."""
    packs, room = [[]], 0
    for name, mesh in some:
        weight = 1500 + 40 * triangles(mesh)
        if room + weight > TOP:
            packs.append([])
            room = 0
        packs[-1].append((name, mesh))
        room += weight
    for i, pack in enumerate(packs, 1):
        stage, new = bpy.data.scenes.new("Exportar"), []
        for name, mesh in pack:
            mesh.materials.clear()
            ob = bpy.data.objects.new(name, mesh)
            stage.collection.objects.link(ob)
            new.append(ob)
        path = os.path.join(OUT, f"{title}_{i:02d}.fbx")
        with bpy.context.temp_override(scene=stage, view_layer=stage.view_layers[0]):
            bpy.ops.export_scene.fbx(filepath=path, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, colors_type="SRGB")
        for ob in new:
            bpy.data.objects.remove(ob)
        bpy.data.scenes.remove(stage)
        print("PAQUETE", os.path.basename(path), len(pack), round(os.path.getsize(path) / 1e6, 2), flush=True)


def principled(material):
    return next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def picture(shader, socket):
    """The name of the image that an input takes."""
    todo = [l.from_node for l in shader.inputs[socket].links]
    while todo:
        n = todo.pop()
        if n.type == "TEX_IMAGE":
            return n.image.name.split(".")[0]
        for i in n.inputs:
            todo += [l.from_node for l in i.links]
    return None


def look(material):
    b, out = principled(material), {}
    for socket, name in (("Base Color", "ColorMap"), ("Normal", "NormalMap"), ("Roughness", "RoughnessMap"), ("Metallic", "MetalnessMap")):
        one = picture(b, socket)
        if one:
            out[name] = one
        elif socket == "Roughness":
            value = b.inputs[socket].default_value
            out[name] = FLATS[min(FLATS, key=lambda f: abs(f - value))]
    return out


def town():
    some, looks = [], {}
    for ob in sorted(bpy.data.scenes["Piezas"].objects, key=lambda o: o.name):
        if ob.type != "MESH":
            continue
        words = ob.name.split("__")
        material = ob.data.materials[0]
        if words[0] == "Muestra":
            looks["T" + words[1]] = look(material)
            continue
        if words[1] in ("O", "X", "Z"):
            continue
        assert np.allclose(np.array(placed(ob))[:3, :3], np.eye(3)), ob.name
        looks[words[2]] = look(material)
        box(ob.data, ob.name)
        some.append((ob.name, ob.data))
    write("Pueblo_Piezas", some)
    return {"looks": looks}


def tables():
    some, pictures = [], set()
    for ob in sorted(bpy.data.collections["Bloques para Roblox"].objects, key=lambda o: o.name):
        if ob.type != "MESH":
            continue
        box(ob.data, ob.name)
        turn = np.array(placed(ob))[:3, :3]
        assert np.allclose(turn @ turn.T, np.eye(3), atol=1e-4), ob.name
        meshes[ob.name]["r"] = rounded((R @ turn @ R.T).ravel(), 5)
        pictures.add(ob.data.materials[0].name if ob.name.split("__")[2] == "print" else None)
        some.append((ob.name, ob.data))
    print("impresos", pictures)
    write("Mesas_del_pueblo", some)
    return {}


def creatures():
    around = np.diag([-1.0, -1, 1])  # In Roblox they look to -Z.
    some, known, out = [], {}, {}
    for rig in sorted((o for o in bpy.data.objects if o.type == "ARMATURE"), key=lambda o: o.name):
        name = rig.name.replace("Simple_", "").removesuffix("_Rig")
        joints = {b.name: [b.parent.name if b.parent else None, *rounded(R @ around @ np.array(b.head_local))] for b in rig.data.bones}
        looks, parts = {}, []
        for ob in sorted(rig.children, key=lambda o: o.name):
            mesh, material = ob.data, ob.data.materials[0]
            uv = np.empty(len(mesh.loops) * 2, "f")
            mesh.uv_layers["UVMap"].data.foreach_get("uv", uv)
            p = points(mesh)
            key = "VC_" + hashlib.md5(np.round(p, 4).tobytes() + np.round(uv, 4).tobytes()).hexdigest()[:10]
            tag = material.name
            if tag not in looks:
                looks[tag] = look(material)
                if "ColorMap" not in looks[tag]:
                    looks[tag]["Color"] = rounded(principled(material).inputs["Base Color"].default_value[:3])
            parts.append([key, ob["Parte"], ob.name.split("_")[-1], tag])
            if key not in known:
                copy = mesh.copy()
                copy.transform(__import__("mathutils").Matrix(np.pad(around, (0, 1)).tolist()[:3] + [[0, 0, 0, 1]]))
                known[key] = copy
                box(copy, key)
                some.append((key, copy))
        assert {p[1] for p in parts} == set(joints), name
        out[name] = {"joints": joints, "looks": looks, "parts": parts}
    write(REST[0], some)
    return {"creatures": out}


os.makedirs(OUT, exist_ok=True)
data = {"pueblo": town, "mesas": tables, "criaturas": creatures}[KIND]()
data["meshes"] = meshes
name = (REST[0].lower() if REST else KIND) + ".json"
with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
    json.dump(data, f, separators=(",", ":"))
print("DATOS", name, len(meshes), "mallas", sum(m["n"] for m in meshes.values()), "tri, mayor", max(m["n"] for m in meshes.values()), collections.Counter())
