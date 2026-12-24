"""Turns what the kit has gathered into Blender objects, and takes pictures of it."""

import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import kit
import mats


def collection(name, parent=None):
    found = bpy.data.collections.get(name)
    if not found:
        found = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(found)
    return found


def matrix(m):
    return Matrix([list(row) for row in m])


# These stay as objects of their own: they move, are opened or hold loot.
APART = ("Door", "GlassDoor", "HatchLeaf", "VaultLeaf", "GateLeaf", "AirLeaf", "GateConsole", "BunkChest", "Rheinmetall35", "Target")
SMALL = 1000  # Triangles of a prop that is worth joining to the blocks of its zone.


def join_small(store):
    """Puts the small props that nobody touches inside the blocks of their zone: far less parts in Roblox."""
    size, rest = {}, []
    for zone, name, m, tag in store.instances:
        p = store.props[name]
        if name not in size:
            size[name] = sum(kit.count(s[2]) for group in p["solids"].values() for s in group)
        if tag or "meshes" in p or "interactive" in p or name.startswith(APART) or size[name] > SMALL:
            rest.append((zone, name, m, tag))
            continue
        for mat, group in p["solids"].items():
            for local, world, faces, uv in group:
                store.solids[zone][mat].append((local, world @ m[:3, :3].T + m[:3, 3], faces, uv))
        store.joined.append((zone, name, m, tag))
    store.instances = rest


def emit(store, root="Base militar"):
    join_small(store)
    top = collection(root)
    report = {"objects": 0, "meshes": 0, "triangles": 0, "drawn": 0}
    for zone in sorted(store.solids):
        where = collection(zone, top)
        for mat in sorted(store.solids[zone]):
            for i, group in enumerate(kit.split(store.solids[zone][mat])):
                name = f"{zone} {mat}" + (f" {i + 1}" if i else "")
                mesh = kit.make_mesh(name, group, mat)
                tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
                centre = np.vstack([g[1] for g in group])
                middle = Vector(((centre.min(0) + centre.max(0)) / 2).tolist())
                mesh.transform(Matrix.Translation(-middle))
                ob = bpy.data.objects.new(name, mesh)
                ob.location = middle
                ob["zone"], ob["alias"] = zone, mat
                where.objects.link(ob)
                report["objects"] += 1
                report["meshes"] += 1
                report["triangles"] += tris
                report["drawn"] += tris
    shapes = {}
    used = {name for _, name, _, _ in store.instances}
    for name in sorted(used):
        shapes[name] = []
        for mat, mesh in store.props[name].get("meshes", ()):
            shapes[name].append((mat, mesh))
            report["meshes"] += 1
            report["triangles"] += sum(len(p.vertices) - 2 for p in mesh.polygons)
        for mat in sorted(store.props[name]["solids"]):
            for i, group in enumerate(kit.split(store.props[name]["solids"][mat])):
                mesh = kit.make_mesh(f"{name} {mat}" + (f" {i + 1}" if i else ""), group, mat, world=True)
                shapes[name].append((mat, mesh))
                report["meshes"] += 1
                report["triangles"] += sum(len(p.vertices) - 2 for p in mesh.polygons)
    counter = {}
    for zone, name, m, tag in store.instances:
        where = collection(zone, top)
        n = counter[name] = counter.get(name, 0) + 1
        for mat, mesh in shapes[name]:
            ob = bpy.data.objects.new(f"{mesh.name} ~{n}", mesh)
            ob.matrix_world = matrix(m)
            ob["zone"], ob["alias"], ob["prop"], ob["copy"] = zone, mat, name, n
            if "interactive" in store.props[name]:
                ob["interactive"] = name
            if tag:
                ob["tag"] = tag
            where.objects.link(ob)
            report["objects"] += 1
            report["drawn"] += sum(len(p.vertices) - 2 for p in mesh.polygons)
    return report


def every_light(store):
    for light in store.lights:
        yield light
    for zone, name, m, _ in [*store.instances, *store.joined]:
        for p, color, power, reach, kind in store.props[name]["lights"]:
            yield zone, m[:3, :3] @ p + m[:3, 3], color, power, reach, kind


def every_collider(store):
    yield from store.colliders
    for zone, name, m, _ in [*store.instances, *store.joined]:
        scale = np.linalg.norm(m[:3, 0])
        for centre, turn, size in store.props[name]["colliders"]:
            yield zone, m[:3, :3] @ centre + m[:3, 3], (m[:3, :3] / scale) @ turn, size * scale


def add_lights(store, energy=1.0):
    where = collection("Luces")
    shared = {}
    for zone, p, color, power, reach, kind in every_light(store):
        key = (tuple(color), power, reach)
        if key not in shared:
            data = bpy.data.lights.new("Luz", "POINT")
            data.color, data.energy = color, energy * power * reach * reach * 2.6
            data.shadow_soft_size = 0.8
            data.shadow_maximum_resolution = 0.12
            data.use_custom_distance = True
            data.cutoff_distance = reach * 2.2
            shared[key] = data
        ob = bpy.data.objects.new("Luz", shared[key])
        ob.location = Vector(p.tolist())
        ob["zone"] = zone
        where.objects.link(ob)


def sky(strength=0.55, sun=3.2, angle=(48, 0, -38), color=(0.62, 0.74, 0.9), warm=(1, 0.93, 0.82)):
    scene = bpy.context.scene
    world = bpy.data.worlds.get("Cielo") or bpy.data.worlds.new("Cielo")
    scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    nodes.clear()
    out, back = nodes.new("ShaderNodeOutputWorld"), nodes.new("ShaderNodeBackground")
    ramp, split, where = nodes.new("ShaderNodeValToRGB"), nodes.new("ShaderNodeSeparateXYZ"), nodes.new("ShaderNodeTexCoord")
    links.new(where.outputs["Generated"], split.inputs[0])
    links.new(split.outputs["Z"], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.72, 0.74, 0.74, 1)
    e[1].position, e[1].color = 0.45, (*[c * 0.62 for c in color], 1)
    links.new(ramp.outputs[0], back.inputs[0])
    links.new(back.outputs[0], out.inputs[0])
    back.inputs[1].default_value = strength
    data = bpy.data.lights.new("Sol", "SUN")
    data.energy, data.angle, data.color = sun, math.radians(1.2), warm
    ob = bpy.data.objects.new("Sol", data)
    ob.rotation_euler = [math.radians(a) for a in angle]
    scene.collection.objects.link(ob)
    return ob


def setup(width=1600, height=900, samples=24):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_raytracing = True
    scene.eevee.use_shadows = True
    scene.eevee.shadow_pool_size = "1024"
    scene.eevee.shadow_resolution_scale = 0.35
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90


def shoot(path, eye, target, lens=28, ortho=None, exposure=0):
    scene = bpy.context.scene
    camera = scene.camera
    if not camera:
        camera = bpy.data.objects.new("Cámara", bpy.data.cameras.new("Cámara"))
        scene.collection.objects.link(camera)
        scene.camera = camera
    camera.data.clip_start, camera.data.clip_end = 0.3, 6000
    camera.data.lens = lens
    camera.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        camera.data.ortho_scale = ortho
    camera.location = eye
    camera.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    scene.view_settings.exposure = exposure
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
