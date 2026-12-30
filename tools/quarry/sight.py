"""The sky, the haze and the far land of the pictures. None of it goes to the game."""

import math

import bpy
import numpy as np

import base  # noqa: F401
import blocks
import emit
import lake
import mats
import plan
from field import Way, noise, smooth


def sky():
    return emit.sky(1.0, 6.0, (50, 0, 32), (0.55, 0.68, 0.84), (1, 0.88, 0.72))


def tune():
    scene = bpy.context.scene
    scene.eevee.shadow_resolution_scale = 0.6
    scene.eevee.fast_gi_distance = 60
    scene.view_settings.look = "AgX - Medium High Contrast"


def water():
    """How the water of the game looks: what is deep, darker and bluer. In the game its own water does it."""
    glass = mats.get("water_lake")
    nodes, links = glass.node_tree.nodes, glass.node_tree.links
    shader = nodes["Principled BSDF"]
    for name in ("Base Color", "Roughness", "Metallic", "Normal"):
        for link in list(shader.inputs[name].links):
            links.remove(link)
    shader.inputs["Base Color"].default_value = (0.01, 0.07, 0.085, 1)
    shader.inputs["Roughness"].default_value = 0.06
    shader.inputs["Metallic"].default_value = 0
    shader.inputs["Alpha"].default_value = 0.42
    wave, bump, place = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeBump"), nodes.new("ShaderNodeNewGeometry")
    wave.inputs["Scale"].default_value, wave.inputs["Detail"].default_value = 0.22, 2
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.25, 0.5
    links.new(place.outputs["Position"], wave.inputs["Vector"])
    links.new(wave.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    deep = bpy.data.materials.new("Agua honda (solo imagen)")
    deep.use_nodes = True
    s = deep.node_tree.nodes["Principled BSDF"]
    s.inputs["Base Color"].default_value, s.inputs["Roughness"].default_value, s.inputs["Alpha"].default_value = (0.004, 0.05, 0.065, 1), 1, 0.105
    s.inputs["Specular IOR Level"].default_value = 0
    deep.surface_render_method = "BLENDED"
    deep.use_backface_culling = False
    where = emit.collection("Agua (solo imagen)")
    for ob in bpy.data.objects:  # Their light is that of the whole cave: no lamp is seen in the water.
        if ob.type == "LIGHT" and ob.get("zone") in ("Catedral", "Laguna", "Gruta secreta", "Tunel de agua"):
            ob.data.specular_factor = 0

    def sheet(points):
        mesh = bpy.data.meshes.new("Agua")
        mesh.from_pydata([tuple(p) for p in points], [], [tuple(range(len(points)))])
        mesh.materials.append(deep)
        ob = bpy.data.objects.new("Agua", mesh)
        ob.visible_shadow = False
        where.objects.link(ob)

    for name, line in lake.EDGE.items():
        level, most = (plan.WATER, plan.SHORES[name][2]) if name in plan.SHORES else (plan.LAKE[2], 7)
        for d in np.arange(0.8, most, 0.8):
            sheet([(x, y, level - d) for x, y in line])
    way = Way(plan.WAYS["Sifon"][0])
    for s0 in np.arange(8, way.long - 6, 2):
        p, t = way.at(s0)
        sheet([(p[0] - t[1] * u, p[1] + t[0] * u, p[2] + v) for u, v in ((-9, -4), (9, -4), (9, 12), (-9, 12))])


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


NAMES = {"Distribuidor": "DISTRIBUIDOR", "Carbon": "CARBÓN", "Hierro": "HIERRO", "Cobre": "COBRE", "Azufre": "AZUFRE", "Pozo": "POZO", "PozoFondo": "POZO", "Plomo": "PLOMO", "Cuarzo": "CUARZO", "Catedral": "CUEVA DEL LAGO", "Oro": "ORO", "Uranio": "URANIO",
    "Cruce": "ESTACIÓN OESTE", "Salitre": "SALITRE", "Sal": "SAL", "Estano": "ESTAÑO", "Bauxita": "BAUXITA", "Zinc": "ZINC", "Vieja": "LABORES VIEJAS", "Polvorin": "POLVORÍN", "Plata": "PLATA", "Amatista": "AMATISTA", "Litio": "LITIO", "Cobalto": "COBALTO", "Obsidiana": "OBSIDIANA",
    "Cristales": "CUEVA DE CRISTALES", "Titanio": "TITANIO", "Esmeralda": "ESMERALDA", "Refugio": "REFUGIO", "Rubi": "RUBÍ", "Diamante": "DIAMANTE",
    "Manto": "MANTO DE CARBÓN", "Tajo": "TAJO DE HIERRO", "Taller": "TALLER", "Frente": "FRENTE NUEVO", "Bombas": "BOMBAS", "HierroHondo": "HIERRO HONDO", "CarbonHondo": "CARBÓN HONDO", "Laguna": "LAGO", "Gruta": "GRUTA SECRETA", "Madre": "VETA MADRE (ORO)"}
BESIDE = {"Laguna": (-166, -14), "Salitre": (-398, 132), "Distribuidor": (-258, 48), "Cruce": (-416, 48), "Cuarzo": (-284, 112), "Plomo": (-326, -52), "Azufre": (-212, -124), "Cobre": (-92, -156)}
ABOVE = ("Cuarzo", "Catedral", "Cristales", "Salitre", "Sal", "Zinc", "Vieja", "Plata", "Amatista", "Litio", "Esmeralda", "Rubi", "Refugio", "Manto", "Tajo", "Taller", "HierroHondo", "Madre")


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
    places = [(NAMES[n], *(BESIDE.get(n) or (m[0], m[1] + r[1] + 9 if n in ABOVE else m[1] - r[1] - 16))) for n, (m, r, _) in plan.ROOMS.items() if m[2] == level]
    if level == plan.L1:
        places += [("ENTRADA", -100, 32), ("RAMPA AL NIVEL 2", -345, -150)]
    elif level == plan.L2:
        places += [("RAMPA AL NIVEL 1", -400, 38), ("RAMPA AL NIVEL 3", -420, -180)]
    else:
        places += [("TÚNEL BAJO EL AGUA", 14, -82), ("RAMPA AL NIVEL 2", -500, -52), ("ESCALERA", -392, 168)]
    for words, x, y in places:
        curve = bpy.data.curves.new("Rotulo", "FONT")
        curve.body, curve.size, curve.align_x = words, 10, "CENTER"
        curve.font = bpy.data.fonts.load("C:/Windows/Fonts/bahnschrift.ttf", check_existing=True)
        curve.materials.append(mat)
        ob = bpy.data.objects.new("Rotulo", curve)
        ob.location = (x, y, eye - 0.5)
        bpy.context.scene.collection.objects.link(ob)
    red = mat.copy()
    red.node_tree.nodes["Emission"].inputs[0].default_value = (0.9, 0.02, 0.01, 1)
    for name in plan.BLOCKS:  # A red bar where a gallery is closed.
        p, t, half = blocks.where(name)
        if not level - 14 < p[2] < level + 14:
            continue
        a = np.array((-t[1], t[0]))
        b = np.array((t[0], t[1]))
        q = [p[:2] + a * u * (half + 4) + b * v * 2.2 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        mesh = bpy.data.meshes.new("Rotulo")
        mesh.from_pydata([(*c, eye - 0.5) for c in q], [], [(0, 1, 2, 3)])
        mesh.materials.append(red)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("Rotulo", mesh))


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


def hide():
    """Of what is mined, only the state that BLOCKS says."""
    for stage, zone in blocks.ZONES.items():
        for c in bpy.data.collections:
            if c.name.startswith(zone):
                c.hide_render = c.hide_viewport = stage != blocks.STAGE


def save(path):
    for ob in [o for o in bpy.data.objects if o.name.startswith("LIB_")]:  # What the library was made from: it is in no scene.
        mesh = ob.data
        bpy.data.objects.remove(ob)
        if not mesh.users:
            bpy.data.meshes.remove(mesh)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
