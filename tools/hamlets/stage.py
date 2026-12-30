"""The place for the pictures: sky, ground and trees of each of the three zones. None of it goes to the game, that has its own terrain and trees."""

import os

import bpy
import numpy as np
from mathutils import noise

import base  # noqa: F401
import emit
import mats

SKY = {
    "snow": (0.95, 3.6, (57, 0, 34), (0.58, 0.66, 0.78), (1, 0.9, 0.78)),
    "farm": (1.0, 4.6, (52, 0, 40), (0.55, 0.68, 0.86), (1, 0.86, 0.66)),
    "jungle": (0.95, 4.0, (46, 0, 52), (0.56, 0.7, 0.8), (1, 0.93, 0.8)),
    "none": (1.0, 4.2, (52, 0, 40), (0.6, 0.68, 0.8), (1, 0.9, 0.78)),
}
GROUND = {  # Its texture, scale and colour; the second one goes in patches.
    "snow": (("Nieve_Blanca", 34, "E4EAF0"), ("Nieve_Sucia", 26, "CFCFCC")),
    "farm": (("Pasto_Seco", 20, "A89E84"), ("TierraSeca_Ocre", 26, "B49E7E")),
    "jungle": (("Pasto_Verde", 18, "7E9460"), ("Tierra_Marron", 22, "8E7A62")),
    "none": (("Pasto_Seco", 20, "9A9480"), ("Tierra_Marron", 24, "9C8A72")),
}


def sky(where):
    return emit.sky(*SKY[where])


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
    links.new(node.outputs[0], mix.inputs[6])
    return mix.outputs[2]


def earth(where):
    material = bpy.data.materials.new("Suelo (solo imagen)")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.9
    at = nodes.new("ShaderNodeTexCoord").outputs["Object"]
    spot = nodes.new("ShaderNodeTexNoise")
    spot.inputs["Scale"].default_value, spot.inputs["Detail"].default_value = 0.02, 8
    links.new(at, spot.inputs[0])
    ramp = nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.5, 0.62
    links.new(spot.outputs[0], ramp.inputs[0])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    links.new(ramp.outputs[0], mix.inputs["Factor"])
    for i, (stem, scale, tint) in enumerate(GROUND[where]):
        links.new(tile(nodes, links, stem, scale, at, tint), mix.inputs[6 + i])
    links.new(mix.outputs[2], shader.inputs["Base Color"])
    return material


def land(where, store, flat=None):
    """Flat where the town is; further out there are low hills."""
    flat = flat or tuple(float(v) for v in os.environ.get("FLAT", "212,162").split(","))
    n, size = 160, 1400
    line = np.linspace(-1, 1, n + 1)
    line = np.sign(line) * (0.35 * np.abs(line) + 0.65 * np.abs(line) ** 3) * size
    points = []
    for y in line:
        for x in line:
            out = np.hypot(max(0, abs(x) - flat[0]), max(0, abs(y) - flat[1]))
            t = min(1, out / 260)
            z = t * t * (3 - 2 * t) * (noise.noise((x / 210, y / 210, 3.3)) * 46 + 14 + noise.noise((x / 60, y / 60, 8.1)) * 9) + max(0, out - 500) * 0.12
            points.append((x, y, z - 0.04))
    m = n + 1
    faces = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(n) for i in range(n)]
    mesh = bpy.data.meshes.new("Suelo")
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(earth(where))
    mesh.shade_smooth()
    emit.collection("Solo imagen").objects.link(bpy.data.objects.new("Suelo (solo imagen)", mesh))
