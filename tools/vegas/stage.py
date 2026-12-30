"""The place for the pictures: sky, the plateau of the desert and what is under it. None of it goes to the game, that has its own land."""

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
        return emit.sky(0.06, 0.12, (52, 0, 40), (0.22, 0.24, 0.5), (0.6, 0.7, 1))
    return emit.sky(0.95, 4.0, (56, 0, 30), (0.70, 0.70, 0.66), (1, 0.86, 0.68))


def tune():
    bpy.context.scene.eevee.shadow_resolution_scale = 0.6


def earth():
    material = bpy.data.materials.new("Suelo (solo imagen)")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.95
    where = nodes.new("ShaderNodeTexCoord").outputs["Object"]

    def tile(stem, scale, tint):
        node = nodes.new("ShaderNodeTexImage")
        node.image = mats._image(mats._find(stem + "_0_Color"), True)
        size = nodes.new("ShaderNodeMapping")
        size.inputs["Scale"].default_value = (1 / scale,) * 3
        links.new(where, size.inputs[0])
        links.new(size.outputs[0], node.inputs[0])
        mix = nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1
        mix.inputs[7].default_value = (*mats.linear(tint), 1)
        links.new(node.outputs[0], mix.inputs[6])
        return mix.outputs[2]

    big = nodes.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value, big.inputs["Detail"].default_value = 0.02, 8
    links.new(where, big.inputs[0])
    ramp = nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.42, 0.6
    links.new(big.outputs[0], ramp.inputs[0])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    links.new(ramp.outputs[0], mix.inputs["Factor"])
    links.new(tile("Arena_Dorada", 30, "E8DCCB"), mix.inputs[6])
    links.new(tile("Tierra_Arcillosa", 40, "D8CFC6"), mix.inputs[7])
    links.new(mix.outputs[2], shader.inputs["Base Color"])
    return material


def height(x, y):
    d = max(abs(x) - P.X, abs(y) - P.Y)
    if d <= 0:
        return -0.5
    t = min(1, d / 420)
    n = noise.noise((x / 260, y / 260, 2.3)) * 34 + noise.noise((x / 70, y / 70, 5.1)) * 7
    return -0.3 - 146 * t * t * (3 - 2 * t) + n * min(1, d / 200)


def ground(names=()):
    """The land. names: the modules that are there; without the others, their holes are closed."""
    pits = [q for i, q in enumerate(P.PITS) if "build" in names or ("motel" if i == 0 else "reef" if i < len(P.POOLS) else "metro") in names]
    hole = lambda x, y: any(a < x < c and b < y < d for a, b, c, d in pits)  # Where there is no ground, for what goes under it.
    xs = np.unique(np.concatenate([np.linspace(-P.X, P.X, 105), P.X + np.linspace(0, 1, 40) ** 1.7 * 2600, -P.X - np.linspace(0, 1, 40) ** 1.7 * 2600, [v for q in pits for v in (q[0], q[2])]]))
    ys = np.unique(np.concatenate([np.linspace(-P.Y, P.Y, 61), P.Y + np.linspace(0, 1, 40) ** 1.7 * 2600, -P.Y - np.linspace(0, 1, 40) ** 1.7 * 2600, [v for q in pits for v in (q[1], q[3])]]))
    pts = [(x, y, height(x, y)) for y in ys for x in xs]
    m = len(xs)
    faces = []
    for j in range(len(ys) - 1):
        for i in range(m - 1):
            if not hole((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2):
                faces.append((j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i))
    mesh = bpy.data.meshes.new("Suelo")
    mesh.from_pydata(pts, [], faces)
    mesh.materials.append(earth())
    mesh.shade_smooth()
    emit.collection("Solo imagen").objects.link(bpy.data.objects.new("Suelo (solo imagen)", mesh))
    # The first stretch of the tunnel of the metro, that is of tools/roads: dark walls, so that no light comes in by the station.
    x0, x1, h = P.STATION[0] - 1.5, P.STATION[0] - 220, P.TUNNEL[0]
    low, high = P.RAIL - 0.62, P.RAIL + P.TUNNEL[1]
    tube = bpy.data.meshes.new("Túnel")
    tube.from_pydata([(x, y, z) for x in (x0, x1) for y, z in ((-h, low), (h, low), (h, high), (-h, high))], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    dark = bpy.data.materials.new("Túnel")
    dark.use_nodes = True
    dark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1)
    dark.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    tube.materials.append(dark)
    emit.collection("Solo imagen").objects.link(bpy.data.objects.new("Túnel (solo imagen)", tube))


def trees():
    pass
