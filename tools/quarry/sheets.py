"""Puts several pictures in one sheet: sheets.py -- out.jpg columns width picture[=caption] ... Without captions nothing is written."""

import math
import os
import sys

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
out, columns, width, *files = sys.argv[sys.argv.index("--") + 1 :]
columns, width = int(columns), int(width)
scene = bpy.context.scene
cell = 1.0
images = []
for f in files:
    path, _, words = f.partition("=")
    images.append((bpy.data.images.load(os.path.abspath(path)), words))
ratio = images[0][0].size[1] / images[0][0].size[0]
band = 0.055 if any(w for _, w in images) else 0
high = ratio + band
rows = math.ceil(len(images) / columns)


def flat(color=None, image=None):
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, e = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission")
    l.new(e.outputs[0], o.inputs[0])
    if image:
        t = n.new("ShaderNodeTexImage")
        t.image = image
        l.new(t.outputs[0], e.inputs[0])
    else:
        e.inputs[0].default_value = (*color, 1)
    return m


ink = flat((0.9, 0.88, 0.82))
for i, (image, words) in enumerate(images):
    x, y = i % columns, -(i // columns) * high
    gap = 0.006
    mesh = bpy.data.meshes.new("p")
    mesh.from_pydata([(x + gap, y - ratio, 0), (x + 1 - gap, y - ratio, 0), (x + 1 - gap, y - gap, 0), (x + gap, y - gap, 0)], [], [(0, 1, 2, 3)])
    uv = mesh.uv_layers.new()
    for loop, v in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = v
    mesh.materials.append(flat(image=image))
    scene.collection.objects.link(bpy.data.objects.new("p", mesh))
    if words:
        c = bpy.data.curves.new("t", "FONT")
        c.body, c.size = words, 0.036
        c.font = bpy.data.fonts.load("C:/Windows/Fonts/bahnschrift.ttf", check_existing=True)
        c.materials.append(ink)
        o = bpy.data.objects.new("t", c)
        o.location = (x + 0.012, y - ratio - 0.036, 0)
        scene.collection.objects.link(o)
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.013, 0.015, 1)
scene.world = world
camera = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.type = "ORTHO"
wide, tall = columns, rows * high
camera.data.ortho_scale = max(wide, tall)
camera.location = (wide / 2, -tall / 2, 5)
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 8
scene.render.resolution_x, scene.render.resolution_y = width, round(width * tall / wide)
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 90
scene.render.filepath = os.path.abspath(out)
bpy.ops.render.render(write_still=True)
