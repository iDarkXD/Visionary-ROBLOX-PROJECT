"""The copy of the creatures that is to be uploaded: only the version without gore, with the corrected pictures, no black and white maps
(one flat roughness each) and no dressed ones, whose clothes are already in Roblox.

    blender -b Visionary_Mutaciones.blend --python creatures_upload.py -- pictures.json pictures_folder out.blend

pictures.json says for each picture of the .blend the new one, a flat value, or null when it is left out."""

import collections
import json
import os
import sys

import bpy

plan, folder, out = sys.argv[sys.argv.index("--") + 1 :][:3]
plan = json.load(open(plan, encoding="utf-8"))
bpy.data.node_groups["Gore"].nodes["1 = con gore, 0 = sin gore"].outputs[0].default_value = 0
for c in [c for c in bpy.data.collections if c.name.endswith("vestido")]:
    for o in list(c.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(c)
bpy.ops.outliner.orphans_purge(do_recursive=True)
count = collections.Counter()
for m in bpy.data.materials:
    t = m.node_tree
    b = next((n for n in t.nodes if n.type == "BSDF_PRINCIPLED"), None) if t else None
    if not b:
        continue

    def clean(name):
        """The picture that this input shows without gore."""
        links = b.inputs[name].links
        n = links[0].from_node if links else None
        while n and n.type != "TEX_IMAGE":
            if n.type == "MIX":
                n = n.inputs[6].links[0].from_node
            else:
                n = next((i.links[0].from_node for i in n.inputs if i.links), None)
        return n

    for name in ("Base Color", "Normal", "Roughness", "Metallic", "Emission Strength"):
        n = clean(name)
        if not n:
            continue
        new = plan[n.image.name]
        for l in list(b.inputs[name].links):
            t.links.remove(l)
        if name == "Roughness":
            b.inputs[name].default_value = new
        elif name in ("Metallic", "Emission Strength"):
            b.inputs[name].default_value = 0
        elif new:
            im = bpy.data.images.load(os.path.join(folder, new + ".png"), check_existing=True)
            im.colorspace_settings.name = "sRGB" if name == "Base Color" else "Non-Color"
            im.name = new
            x = t.nodes.new("ShaderNodeTexImage")
            x.image = im
            if name == "Normal":
                y = t.nodes.new("ShaderNodeNormalMap")
                y.uv_map = "UVMap"
                t.links.new(x.outputs[0], y.inputs["Color"])
                t.links.new(y.outputs[0], b.inputs["Normal"])
            else:
                t.links.new(x.outputs[0], b.inputs["Base Color"])
                if b.inputs["Emission Color"].links:
                    t.links.remove(b.inputs["Emission Color"].links[0])
    used = {b, next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")}
    todo = list(used)
    while todo:
        for i in todo.pop().inputs:
            for l in i.links:
                if l.from_node not in used:
                    used.add(l.from_node)
                    todo.append(l.from_node)
    for n in [n for n in t.nodes if n not in used]:
        t.nodes.remove(n)
for x in (*bpy.data.objects, *bpy.data.meshes, *bpy.data.materials):
    if "Funda" in x.name:  # Sheath: another word, that says what it is.
        x.name = x.name.replace("Funda", "Vaina")
g = bpy.data.node_groups.get("Gore")
if g:
    bpy.data.node_groups.remove(g)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
meshes = {o.data for o in bpy.data.objects if o.type == "MESH"}
shapes = collections.Counter()
for me in meshes:
    me.calc_loop_triangles()
    p = [0.0] * len(me.vertices) * 3
    me.vertices.foreach_get("co", p)
    uv = [0.0] * len(me.loops) * 2
    me.uv_layers[0].data.foreach_get("uv", uv)
    shapes[hash((tuple(round(q, 3) for q in p), tuple(round(q, 3) for q in uv)))] += 1
    count["tri"] += len(me.loop_triangles)
    count["mayor"] = max(count["mayor"], len(me.loop_triangles))
print("CRIATURAS", len(meshes), "mallas,", len(shapes), "distintas", dict(count), "imagenes", len([i for i in bpy.data.images if i.size[0]]))
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)
