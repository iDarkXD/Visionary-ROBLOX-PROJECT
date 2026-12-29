"""The sky, the haze and the far land of the pictures. None of it goes to the game."""

import math

import bpy
import numpy as np

import base  # noqa: F401
import emit
import mats
import plan
from field import noise, smooth


def sky():
    return emit.sky(1.0, 6.0, (50, 0, 32), (0.55, 0.68, 0.84), (1, 0.88, 0.72))


def tune():
    scene = bpy.context.scene
    scene.eevee.shadow_resolution_scale = 0.6
    scene.eevee.fast_gi_distance = 60
    scene.view_settings.look = "AgX - Medium High Contrast"


def inside(dark, sun):
    """Under the ground there is no sky."""
    sun.hide_render = dark
    back = bpy.context.scene.world.node_tree.nodes["Background"]
    back.inputs[1].default_value = 0.14 if dark else 1.0


def section(path, eye, wide, deep, exposure=0):
    """A drawing from above of what is under eye, down to that depth: the plan of a level of the mine."""
    camera = bpy.context.scene.camera or bpy.data.objects.new("Cámara", bpy.data.cameras.new("Cámara"))
    if not bpy.context.scene.camera:
        bpy.context.scene.collection.objects.link(camera)
        bpy.context.scene.camera = camera
    camera.data.type, camera.data.ortho_scale = "ORTHO", wide
    camera.data.clip_start, camera.data.clip_end = 0.05, deep
    camera.location, camera.rotation_euler = eye, (0, 0, 0)
    bpy.context.scene.view_settings.exposure = exposure
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


NAMES = {"Distribuidor": "DISTRIBUIDOR", "Carbon": "CARBÓN", "Hierro": "HIERRO", "Cobre": "COBRE", "Azufre": "AZUFRE", "Pozo": "POZO", "PozoFondo": "POZO", "Plomo": "PLOMO", "Cuarzo": "CUARZO", "Catedral": "CUEVA DEL LAGO", "Oro": "ORO", "Uranio": "URANIO"}


def label(level, eye):
    """The names of the rooms of a level, for its plan."""
    for ob in [o for o in bpy.data.objects if o.name.startswith("Rotulo")]:
        bpy.data.objects.remove(ob)
    mat = bpy.data.materials.new("Rotulo")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    glow, out = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
    glow.inputs[0].default_value = (0, 0, 0, 1)
    mat.node_tree.links.new(glow.outputs[0], out.inputs[0])
    places = [(NAMES[n], m[0], m[1] + r[1] + 9 if n in ("Cuarzo", "Catedral") else m[1] - r[1] - 13) if n != "Distribuidor" else (NAMES[n], -258, 48) for n, (m, r, _) in plan.ROOMS.items() if m[2] == level]
    if level == plan.L1:
        places += [("ENTRADA", -100, 32), ("RAMPA AL NIVEL 2", -330, -152)]
    else:
        places += [("RAMPA AL NIVEL 1", -388, 38), ("DERRUMBE", -200, -90)]
    for words, x, y in places:
        curve = bpy.data.curves.new("Rotulo", "FONT")
        curve.body, curve.size, curve.align_x = words, 10, "CENTER"
        curve.font = bpy.data.fonts.load("C:/Windows/Fonts/bahnschrift.ttf", check_existing=True)
        curve.materials.append(mat)
        ob = bpy.data.objects.new("Rotulo", curve)
        ob.location = (x, y, eye - 0.5)
        bpy.context.scene.collection.objects.link(ob)


def around():
    """The red land beyond the quarry, up to its cliffs."""
    rings = np.concatenate([np.linspace(plan.EDGE - 2, 420, 14), np.geomspace(440, 3600, 46)])
    turns = 200
    a = np.linspace(0, 2 * math.pi, turns, endpoint=False)
    r, a = np.meshgrid(rings, a, indexing="ij")
    x, y = np.cos(a) * r, np.sin(a) * r
    far = smooth(330, 900, r)
    mesa = smooth(0.12, 0.3, noise(71, 420, x, y) + noise(72, 130, x, y) * 0.25) * (70 + 50 * noise(73, 600, x, y)) * smooth(620, 900, r)
    z = noise(70, 180, x, y) * 14 * far + noise(74, 45, x, y) * 2.4 * far + mesa - 0.15
    points = np.stack([x, y, z], 2).reshape(-1, 3)
    n = len(rings)
    faces = [(i * turns + j, (i + 1) * turns + j, (i + 1) * turns + (j + 1) % turns, i * turns + (j + 1) % turns) for i in range(n - 1) for j in range(turns)]
    mesh = bpy.data.meshes.new("Alrededores")
    mesh.from_pydata(points.tolist(), [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    index = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", index)
    layer.data.foreach_set("uv", (points[index][:, :2] / 60).astype(np.float32).ravel())
    mesh.materials.append(mats.get("desert"))
    mesh.shade_smooth()
    emit.collection("Alrededores (solo imagen)").objects.link(bpy.data.objects.new("Alrededores", mesh))


def save(path):
    for ob in [o for o in bpy.data.objects if o.name.startswith("LIB_")]:  # What the library was made from: it is in no scene.
        mesh = ob.data
        bpy.data.objects.remove(ob)
        if not mesh.users:
            bpy.data.meshes.remove(mesh)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
