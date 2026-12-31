"""The place for the pictures: a hazy yellow sky, as that of Los Angeles after the fires, and the dry land around. None of it goes to the game."""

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
        return emit.sky(0.06, 0.16, (40, 0, 60), (0.25, 0.35, 0.6), (0.6, 0.75, 1))
    return emit.sky(0.75, 4.6, (52, 0, 32), (0.7, 0.69, 0.64), (1, 0.87, 0.7))


def tune():
    bpy.context.scene.eevee.volumetric_end = 4000


def haze(density=0.00042, color=(0.62, 0.57, 0.47)):
    """Far things get paler: it gives the size of the towers. It is done in the materials, as a volume in the world would shut out the sun."""
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        nodes, links = m.node_tree.nodes, m.node_tree.links
        out = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None)
        if not out or not out.inputs["Surface"].links:
            continue
        old = out.inputs["Surface"].links[0].from_socket
        far, mul, power, less = nodes.new("ShaderNodeCameraData"), nodes.new("ShaderNodeMath"), nodes.new("ShaderNodeMath"), nodes.new("ShaderNodeMath")
        mul.operation, power.operation, less.operation = "MULTIPLY", "EXPONENT", "SUBTRACT"
        mul.inputs[1].default_value, less.inputs[0].default_value = -density, 1
        links.new(far.outputs["View Distance"], mul.inputs[0])
        links.new(mul.outputs[0], power.inputs[0])
        links.new(power.outputs[0], less.inputs[1])
        glow, mix = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeMixShader")
        glow.inputs[0].default_value = (*color, 1)
        links.new(less.outputs[0], mix.inputs[0])
        links.new(old, mix.inputs[1])
        links.new(glow.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], out.inputs["Surface"])


AROUND = (-P.X, min(g[1] for g in P.GROUNDS.values()), max(g[2] for g in P.GROUNDS.values()), max(g[3] for g in P.GROUNDS.values()))


def city(x, y):
    """Whether a point is on ground that the city makes."""
    return abs(x) < P.X and abs(y) < P.Y or any(a < x < c and b < y < d for a, b, c, d in P.GROUNDS.values())


def height(x, y):
    a, b, c, d = AROUND
    out = math.hypot(max(0, a - 60 - x, x - c - 60), max(0, b - 60 - y, y - d - 60))
    t = min(1, out / 900)
    return t * t * (90 + 160 * noise.noise((x / 420, y / 420, 3.3)) + 50 * noise.noise((x / 130, y / 130, 8.1))) - 0.35


def ground(hole=True):
    """Dry land around. Under the city there is none, for its cellars and its metro to be seen."""
    size, n = 4200, 130
    line = np.linspace(-1, 1, n + 1)
    line = np.sign(line) * (0.35 * np.abs(line) + 0.65 * np.abs(line) ** 2.4) * size
    xs = np.unique(np.concatenate([line, [-P.X, P.X], *[(g[0], g[2]) for g in P.GROUNDS.values()]]))
    ys = np.unique(np.concatenate([line, [-P.Y, P.Y], *[(g[1], g[3]) for g in P.GROUNDS.values()]]))
    pts = [(x, y, height(x, y)) for y in ys for x in xs]
    m = len(xs)
    faces = []
    for j in range(len(ys) - 1):
        for i in range(m - 1):
            if hole and city((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2):
                continue
            faces.append((j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i))
    mesh = bpy.data.meshes.new("Suelo")
    mesh.from_pydata(pts, [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for l in mesh.loops:
        v = mesh.vertices[l.vertex_index].co
        layer.data[l.index].uv = (v.x / 60, v.y / 60)
    mesh.materials.append(mats.get("soil"))
    mesh.shade_smooth()
    ob = bpy.data.objects.new("Suelo (solo imagen)", mesh)
    emit.collection("Solo imagen").objects.link(ob)
