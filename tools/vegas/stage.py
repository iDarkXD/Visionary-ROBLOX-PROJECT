"""The place for the pictures: sky, the plateau of the desert and what is under it. None of it goes to the game, that has its own land."""

import math
import os

import bpy
import numpy as np

import base  # noqa: F401
import emit
import mats
import plan as P


def sky(night=False):
    if night:
        return emit.sky(0.3, 0.7, (52, 0, 40), (0.2, 0.23, 0.5), (0.6, 0.7, 1))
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


RELIEF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "previews", "Carreteras", "relieve.npz")  # The land of the map, from tools/roads


def relief(x, y):
    """The height of the land of the map over the ground of the city, at arrays of points."""
    d = np.load(RELIEF)
    gx, gz, h = d["x"], d["z"], d["height"]
    i = np.clip((P.AT[0] + x - gx[0]) / (gx[1] - gx[0]), 0, len(gx) - 1.001)
    j = np.clip((P.AT[1] - y - gz[0]) / (gz[1] - gz[0]), 0, len(gz) - 1.001)
    a, b = i.astype(int), j.astype(int)
    u, v = i - a, j - b
    return (h[a, b] * (1 - u) + h[a + 1, b] * u) * (1 - v) + (h[a, b + 1] * (1 - u) + h[a + 1, b + 1] * u) * v - P.HEIGHT


def height(x, y):
    """That land, with what has to be levelled: the city, the west and the field of the other plateau."""
    z = relief(x, y)
    a = math.radians(P.FIELD[2])
    fx, fy = (x - P.FIELD[0]) * math.cos(a) + (y - P.FIELD[1]) * math.sin(a), (y - P.FIELD[1]) * math.cos(a) - (x - P.FIELD[0]) * math.sin(a)
    far = lambda u, v, q: np.maximum.reduce([q[0] - u, u - q[2], q[1] - v, v - q[3]])
    city = np.minimum(far(x, y, P.GROUND), 1e9)
    walled = (y > P.WEST[3]) | (x < P.WEST[0]) & (y > P.WEST_FOOT[-1][0])  # Behind the walls the land is as it was.
    west = np.where(walled, np.maximum(far(x, y, P.WEST), 0) * 40, far(x, y, P.WEST))
    field = np.minimum.reduce([far(fx, fy, q) for q in P.FIELD_GROUND]) - 9
    for d, room in ((field, 34), (city, 110), (west, 70)):
        t = np.clip(d / room, 0, 1)
        t = t * t * (3 - 2 * t)
        z = z * t - 0.5 * (1 - t)
    return z


def ground(names=()):
    """The land. names: the modules that are there; without the others, their holes are closed."""
    pits = [q for i, q in enumerate(P.PITS) if "build" in names or any(q in v and n in names for n, v in P.SUNK.items()) or (i < len(P.PITS) - sum(map(len, P.SUNK.values())) and ("motel" if i == 0 else "reef" if i < len(P.POOLS) else "metro") in names)]
    x0, y0, x1, y1 = min(P.GROUND[0], P.WEST[0]), P.GROUND[1], P.GROUND[2], P.GROUND[3]
    edges = lambda a, b, step: np.linspace(a, b, round((b - a) / step) + 1)
    xs = np.concatenate([edges(-3300, -2280, 20), edges(-2280, x1 + 300, 8), edges(x1 + 300, 2600, 22), [v for q in pits for v in (q[0], q[2])], [P.WEST[0] - 2, P.WEST[0] - 0.5]])
    ys = np.concatenate([edges(-2300, -1000, 24), edges(-1000, 800, 8), edges(800, 2200, 24), [v for q in pits for v in (q[1], q[3])], [P.WEST[3] + 0.5, P.WEST[3] + 2]])
    xs, ys = np.unique(np.round(xs, 3)), np.unique(np.round(ys, 3))
    gx, gy = np.meshgrid(xs, ys)
    gz = height(gx, gy)
    pts = np.stack([gx, gy, gz], -1).reshape(-1, 3)
    m = len(xs)
    cx, cy = np.meshgrid((xs[1:] + xs[:-1]) / 2, (ys[1:] + ys[:-1]) / 2)
    hole = np.zeros(cx.shape, bool)  # Where there is no ground, for what goes under it.
    for a, b, c, d in pits:
        hole |= (cx > a) & (cx < c) & (cy > b) & (cy < d)
    jj, ii = np.nonzero(~hole)
    q = jj * m + ii
    faces = np.stack([q, q + 1, q + m + 1, q + m], -1).tolist()
    pts = pts.tolist()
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
