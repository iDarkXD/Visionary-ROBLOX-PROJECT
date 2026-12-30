"""The place for the pictures: the bank of the river, the water, the slopes of the mountains and a dull sky. None of it goes to the game, that has its own terrain."""

import math

import bpy
import numpy as np
from mathutils import noise

import base  # noqa: F401
import emit
import mats
import plan as P


def sky(night=False):
    if night:
        return emit.sky(0.05, 0.16, (40, 0, 60), (0.25, 0.35, 0.6), (0.6, 0.75, 1))
    return emit.sky(0.62, 3.6, (54, 0, 32), (0.66, 0.7, 0.74), (1, 0.88, 0.72))


def tune():
    bpy.context.scene.eevee.volumetric_end = 4000


def tile(nodes, links, stem, scale, at, tint):
    node = nodes.new("ShaderNodeTexImage")
    node.image = mats._image(mats._find(stem + "_0_Color"), True)
    size = nodes.new("ShaderNodeMapping")
    size.inputs["Scale"].default_value = (1 / scale,) * 3
    links.new(at, size.inputs[0])
    links.new(size.outputs[0], node.inputs[0])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1
    mix.inputs[7].default_value = (*mats.linear(tint), 1)
    dull = nodes.new("ShaderNodeHueSaturation")
    dull.inputs["Saturation"].default_value = 0.22 if stem == "Pasto_Seco" else 0.8
    links.new(node.outputs[0], dull.inputs["Color"])
    links.new(dull.outputs[0], mix.inputs[6])
    return mix.outputs[2]


def earth():
    """Dry grass, earth and rock, by the colours of the vertices: r earth, g rock, b mud."""
    material = bpy.data.materials.new("Suelo (solo imagen)")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.95
    where = nodes.new("ShaderNodeTexCoord").outputs["Object"]
    vertex = nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = "suelo"
    split = nodes.new("ShaderNodeSeparateColor")
    links.new(vertex.outputs[0], split.inputs[0])
    spot = nodes.new("ShaderNodeTexNoise")
    spot.inputs["Scale"].default_value, spot.inputs["Detail"].default_value = 0.05, 8
    links.new(where, spot.inputs[0])
    seen = tile(nodes, links, "Pasto_Seco", 30, where, "9A9686")
    for out, stem, scale, tint in ((0, "Tierra_Marron", 34, "AC9C86"), (2, "Barro_Marron", 22, "8A7E70"), (1, "Piedra_Gris", 60, "A0968A")):
        add = nodes.new("ShaderNodeMath")
        links.new(split.outputs[out], add.inputs[0])
        links.new(spot.outputs[0], add.inputs[1])
        ramp = nodes.new("ShaderNodeMapRange")
        ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.86, 1.1
        links.new(add.outputs[0], ramp.inputs[0])
        node = nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        links.new(ramp.outputs[0], node.inputs["Factor"])
        links.new(seen, node.inputs[6])
        links.new(tile(nodes, links, stem, scale, where, tint), node.inputs[7])
        seen = node.outputs[2]
    links.new(seen, shader.inputs["Base Color"])
    return material


def height(x, y):
    """Flat where the zone is; the river at the east, and the mountains at the west, the north and the south west."""
    t = min(1, max(0, max(abs(x) - P.X - 6, abs(y) - P.Y - 6)) / 130)
    t = t * t * (3 - 2 * t)
    rough = noise.noise((x / 170, y / 170, 3.3)) * 14 + noise.noise((x / 50, y / 50, 8.1)) * 4
    way = math.exp(-(((y - 14 * math.sin(x / 160)) / 60) ** 2)) if x < 0 else 0
    rock = 0.55 + 0.6 * noise.noise((x / 230, y / 230, 1.7)) + 0.28 * noise.noise((x / 80, y / 80, 5.7)) + 0.1 * noise.noise((x / 26, y / 26, 9.1))
    west = min(1, max(0.0, -x - 350) / 330) ** 1.2 * 330 * rock * (1 - way)
    north = min(1, max(0.0, y - 470 - max(0, x) * 0.5) / 330) ** 1.2 * 280 * rock
    h = t * (rough - 6 + 6 * way * 0) + west + north
    d = x - 331 - 12 * noise.noise((y / 120, 2.2, 0.5)) * min(1, max(0, abs(y - 140) - 100) / 80)  # The river, 68 wide
    bank = max(0.0, min(1, (52 - abs(d)) / 26))
    if 40 < y < 240 and x > 268:  # Dug up to the wharf
        bank = max(bank, min(1, (x - 268) / 3) if x < 331 else bank)
    bank = bank * bank * (3 - 2 * bank)
    return h * (1 - bank) + bank * (P.WATER - 12)


def ground():
    xs = np.unique(np.concatenate([np.linspace(-1500, -290, 90), np.linspace(-290, 270, 70), np.linspace(270, 420, 60), np.linspace(420, 1500, 60)]))
    ys = np.unique(np.concatenate([np.linspace(-1500, -420, 70), np.linspace(-420, 420, 170), np.linspace(420, 1500, 80)]))
    points, colors = [], []
    for y in ys:
        for x in xs:
            z = height(x, y)
            points.append((x, y, z - 0.75))
            inside = abs(x) < P.X + 10 and abs(y) < P.Y + 10
            steep = min(1, max(0, (math.hypot(height(x + 5, y) - z, height(x, y + 5) - z) / 5 - 0.5) * 1.8))
            colors.append((0.62 if inside else 0.38, steep if z > 0 else 0, 0.75 if z < -1.5 and 270 < x < 420 else 0.1, 1))
    m = len(xs)
    faces = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(len(ys) - 1) for i in range(m - 1)]
    mesh = bpy.data.meshes.new("Suelo")
    mesh.from_pydata(points, [], faces)
    layer = mesh.color_attributes.new("suelo", "FLOAT_COLOR", "POINT")
    layer.data.foreach_set("color", np.array(colors, np.float32).ravel())
    mesh.materials.append(earth())
    mesh.shade_smooth()
    where = emit.collection("Solo imagen")
    where.objects.link(bpy.data.objects.new("Suelo (solo imagen)", mesh))
    water = bpy.data.meshes.new("Río")
    water.from_pydata([(262, -1500, P.WATER), (400, -1500, P.WATER), (400, 1500, P.WATER), (262, 1500, P.WATER)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("Río (solo imagen)")
    m.use_nodes = True
    s = m.node_tree.nodes["Principled BSDF"]
    s.inputs["Base Color"].default_value, s.inputs["Roughness"].default_value = (0.035, 0.05, 0.042, 1), 0.12
    wave = m.node_tree.nodes.new("ShaderNodeTexNoise")
    wave.inputs["Scale"].default_value = 0.6
    co = m.node_tree.nodes.new("ShaderNodeTexCoord")
    bump = m.node_tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    m.node_tree.links.new(co.outputs["Object"], wave.inputs[0])
    m.node_tree.links.new(wave.outputs[0], bump.inputs["Height"])
    m.node_tree.links.new(bump.outputs[0], s.inputs["Normal"])
    water.materials.append(m)
    where.objects.link(bpy.data.objects.new("Río (solo imagen)", water))


def trees():
    """Dead trunks on the slopes."""
