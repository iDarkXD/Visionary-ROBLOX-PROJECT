"""Writes the base for Roblox and for Blender: export.py -- folder

    Base_Militar.blend      all of it, with its textures inside.
    mallas/<name>.fbx       each mesh once, at the origin and with one material: Import 3D, in Studio.
    AirBase.rbxmx           the AirBase module with its data: where each mesh goes, collisions, lights, doors and places.
"""

import hashlib
import json
import math
import os
import re
import shutil
import sys
from collections import defaultdict
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np

import build
import emit
import hq
import kit
import mats
import parts

OUT = sys.argv[sys.argv.index("--") + 1]
MESHES = os.path.join(OUT, "mallas")
CHUNK = 90000
R = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])
BASES = (  # Part of the name of a texture: the material of Roblox it stands on.
    ("Concreto", "Concrete"), ("Pavimento", "Asphalt"), ("Grava", "Pebble"), ("Tierra", "Ground"), ("NV_Nature", "Ground"), ("NV_Timber", "Wood"), ("Pasto", "Grass"), ("Hojarasca", "Grass"),
    ("ChapaCorrugada", "CorrodedMetal"), ("AceroCorten", "CorrodedMetal"), ("MetalOxidado", "CorrodedMetal"), ("PlanchaDiamantada", "DiamondPlate"), ("Rejilla", "DiamondPlate"),
    ("Madera", "Wood"), ("Alfombra", "Fabric"), ("Tejido", "Fabric"), ("Lona", "Fabric"), ("RedCam", "Fabric"), ("Sacos", "Fabric"), ("Cuero", "Fabric"), ("ParedAcolchada", "Fabric"),
    ("Azulejo", "CeramicTiles"), ("Ceramica", "CeramicTiles"), ("Terrazo", "Marble"), ("Vidrio", "Glass"), ("Yeso", "Plaster"), ("Plastico", "SmoothPlastic"), ("Goma", "Rubber"), ("Espuma", "Rubber"),
    ("BunkerConcreto", "Concrete"), ("MuroAnti", "Concrete"), ("PisoEpoxico", "SmoothPlastic"), ("ParedDosTonos", "Plaster"), ("TechoPaneles", "Plaster"), ("Carton", "Cardboard"), ("Ceniza", "Ground"),
)
GROUPS = {"Contenedores": lambda ob: "interactive" in ob or ob["prop"] == "BunkChest", "Vehículos y defensas": lambda ob: ob["prop"].rsplit("_", 1)[-1].isdigit() or ob["prop"] == "Irongate35"}
_mean = {}


def rounded(values, n=3):
    return [round(float(v), n) + 0.0 for v in values]


def frame(turn, at):
    """x, y, z and the rotation by rows, as CFrame.new takes them."""
    return rounded(R @ at, 3) + rounded((R @ turn @ R.T).ravel(), 5)


def colour_of(material):
    trees, images = [material.node_tree], []
    while trees:
        for node in trees.pop().nodes:
            if node.type == "GROUP":
                trees.append(node.node_tree)
            elif node.type == "TEX_IMAGE" and node.image:
                images.append(node.image)
    return min(images, key=lambda i: any(word in i.name for word in ("_Normal", "_Rough", "_Metal")))


def look(material):
    """How it looks in Studio, and how when the texture packs are not there."""
    get = material.get
    data = {"m": get("roblox_material") or "", "v": get("roblox_variant") or "", "k": get("roblox_color") or "FFFFFF", "t": round(float(get("roblox_transparency") or 0), 2)}
    if get("roblox_picture"):
        data["p"] = get("roblox_picture")
    if data["v"]:
        name = data["v"]
        data["m"] = next((m for part, m in BASES if part in name), "Metal")
        if name not in _mean:
            path = mats._find(name + "_Color")
            # Those that came with the furniture and the vehicles bring their own inside.
            image = bpy.data.images.load(path, check_existing=True) if path else colour_of(material)
            small = image.copy()
            small.scale(8, 8)
            _mean[name] = np.array(small.pixels[:]).reshape(-1, 4)[:, :3].mean(0)
            bpy.data.images.remove(small)
        dye = [int(data["k"][i : i + 2], 16) / 255 for i in (0, 2, 4)]
        data["a"] = "".join(f"{round(255 * min(1, float(q))):02X}" for q in _mean[name] * dye)
    return data


def digs():
    """Where the ground has to be taken away: x, y, x, y of the map and how deep. The basement, its other stairs and the way down of the trucks."""
    out = [(-hq.A - 5, -hq.B - 5, hq.A + 5, hq.B + 5, hq.LOW - 5), (*hq.ESCAPE, hq.LOW - 5), (*hq.RAMP, -hq.DOCK - 3)]
    return [(x0 - 2, y0 - 92, x1 + 2, y1 - 88, z) for x0, y0, x1, y1, z in out]


def movers(store):
    """The leaves that move: the instance, its group and where it goes."""
    out = {}
    marks = [(m, d) for _, name, m, d in store.marks if name == "SlidingGate"]
    for i, (zone, name, m, tag) in enumerate(store.instances):
        if tag == "hatch":
            a = math.radians(-105)
            turn = np.eye(4)
            turn[:3, :3] = [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]
            out[i] = ("Hatch", m @ turn, "closed")
        elif tag == "vault door":  # Opens with the hatch, to its side.
            to = m.copy()
            to[:3, 3] += m[:3, 0] * 10.9
            out[i] = ("Hatch", to, "closed")
        elif tag in ("vehicle gate", "aircraft gate", "hangar door"):
            near = min(marks, key=lambda q: np.linalg.norm(q[0][:3, 3] - m[:3, 3]))
            assert np.linalg.norm(near[0][:3, 3] - m[:3, 3]) < 0.1, (tag, name)
            shut = near[0].copy()
            slide = near[1]["closed"]
            shut[:3, 3] = shut[:3, 3] + shut[:3, 0] * slide
            to = m.copy()
            to[:3, 3] += shut[:3, 3] - near[0][:3, 3]
            out[i] = ("Vehicles" if tag[0] == "v" else "Aircraft" if tag[0] == "a" else "Hangars", to, "open")
    return out


def fbx(path, some):
    stage = bpy.data.scenes.new("Exportar")
    new = []
    for name, mesh in some:
        ob = bpy.data.objects.new(name, mesh)
        stage.collection.objects.link(ob)
        new.append(ob)
    with bpy.context.temp_override(scene=stage, view_layer=stage.view_layers[0]):
        bpy.ops.export_scene.fbx(filepath=path, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False)
    for ob in new:
        bpy.data.objects.remove(ob)
    bpy.data.scenes.remove(stage)


def main():
    os.makedirs(MESHES, exist_ok=True)
    for old in os.listdir(MESHES):
        if old.endswith(".fbx"):
            os.remove(os.path.join(MESHES, old))
    store = kit.Store()
    parts.library(store)
    build.build(kit.Kit(store, "Base"))
    report = emit.emit(store)
    print(report)
    moving = movers(store)
    print("movers", {g: sum(1 for v in moving.values() if v[0] == g) for g in {v[0] for v in moving.values()}})
    # emit() numbers the copies of each prop in the order of the instances.
    order, seen = {}, defaultdict(int)
    for i, (_, name, _, _) in enumerate(store.instances):
        seen[name] += 1
        order[name, seen[name]] = i

    meshes, names, files, zones = {}, {}, defaultdict(list), defaultdict(lambda: {"items": [], "solid": [], "lights": []})
    leaves = {i: {"g": g, "from": frame(store.instances[i][2][:3, :3], store.instances[i][2][:3, 3]), "to": frame(to[:3, :3], to[:3, 3]), "is": state, "items": [], "solid": []} for i, (g, to, state) in moving.items()}
    where = defaultdict(set)
    for ob in list(bpy.data.objects):  # Those of the library, that are not in the scene.
        if "zone" not in ob:
            bpy.data.objects.remove(ob)
    bpy.context.view_layer.update()  # Without it matrix_world does not know yet where emit() put the joined meshes, and all go to the origin.
    objects = [ob for ob in bpy.data.objects if ob.type == "MESH"]
    for ob in objects:
        where[ob.data.name].add("Mobiliario" if ob.get("prop") else ob["zone"])
        for title, test in GROUPS.items():
            if ob.get("prop") and test(ob):
                where[ob.data.name] = {title}
    most = 0
    for ob in objects:
        mesh = ob.data
        if mesh.name not in names:
            mesh.calc_loop_triangles()
            n = len(mesh.loop_triangles)
            most = max(most, n)
            assert 0 < n < 20000, (mesh.name, n)
            v = np.empty(len(mesh.vertices) * 3)
            mesh.vertices.foreach_get("co", v)
            here = v.reshape(-1, 3) @ R.T
            low, high = here.min(0), here.max(0)
            name = "AB_" + hashlib.md5(mesh.name.encode() + v.tobytes()).hexdigest()[:10]
            names[mesh.name] = name
            meshes[name] = {"c": rounded((low + high) / 2, 4), "s": rounded(np.maximum(high - low, 0.02), 4), **look(mesh.materials[0])}
            files[sorted(where[mesh.name])[0]].append((name, mesh))
        m = np.array(ob.matrix_world)
        scale = np.linalg.norm(m[:3, 0])
        item = {"n": names[mesh.name], "f": frame(m[:3, :3] / scale, m[:3, 3])}
        if abs(scale - 1) > 1e-4:
            item["x"] = round(float(scale), 4)
        if ob.get("interactive"):
            item["i"] = 1
        i = order.get((ob.get("prop"), ob.get("copy")))
        if i in leaves:
            leaves[i]["items"].append(item)
        else:
            zones[ob["zone"]]["items"].append(item)

    # Collisions
    count = 0
    def solid(c, t, s):
        return frame(t, c) + rounded(abs(R @ s), 3)

    for zone, c, t, s in store.colliders:
        zones[zone]["solid"].append(solid(c, t, s))
    for i, (zone, name, m, _) in enumerate([*store.instances, *store.joined]):
        scale = np.linalg.norm(m[:3, 0])
        group = [solid(m[:3, :3] @ c + m[:3, 3], (m[:3, :3] / scale) @ t, s * scale) for c, t, s in store.props[name]["colliders"]]
        (leaves[i]["solid"] if i < len(store.instances) and i in leaves else zones[zone]["solid"]).extend(group)
        count += len(group)
    for zone, p, color, power, reach, _ in emit.every_light(store):
        zones[zone]["lights"].append(rounded(R @ p, 2) + [round(float(q), 2) for q in color] + [round(power, 2), reach])

    marks = []
    for zone, name, m, data in store.marks:
        if name in ("SlidingGate", "Hatch"):
            continue
        extra = {k: (v.item() if hasattr(v, "item") else v) for k, v in data.items()}
        marks.append({"n": name, "z": zone, "f": frame(m[:3, :3], m[:3, 3]), **extra})
    data = {"version": 1, "meshes": meshes, "zones": zones, "leaves": list(leaves.values()), "marks": marks, "digs": [rounded(q) for q in digs()]}

    pack = 0
    for title, some in sorted(files.items()):
        file = re.sub(r"[^\w-]+", "_", title.translate(str.maketrans("áéíóúñ", "aeioun")))
        fbx(os.path.join(MESHES, file + ".fbx"), some)
        pack += len(some)
        print(f"  {file}: {len(some)} meshes, {sum(len(q.loop_triangles) for _, q in some)} triangles")

    pictures = os.path.join(MESHES, "imagenes")
    os.makedirs(pictures, exist_ok=True)
    for one in sorted({m["p"] for m in meshes.values() if "p" in m}):
        shutil.copy(os.path.join(HERE, "pictures", one + ".png"), pictures)

    text = json.dumps(data, separators=(",", ":"))
    with open(os.path.join(HERE, "AirBase.lua"), encoding="utf-8") as f:
        code = f.read()
    with open(os.path.join(HERE, "AirBaseDoors.lua"), encoding="utf-8") as f:
        doors = f.read()
    out = ['<roblox version="4"><Item class="ModuleScript" referent="M"><Properties><string name="Name">AirBase</string>', f'<ProtectedString name="Source">{escape(code)}</ProtectedString></Properties>']
    out.append(f'<Item class="Script" referent="D"><Properties><string name="Name">AirBaseDoors</string><bool name="Disabled">true</bool><ProtectedString name="Source">{escape(doors)}</ProtectedString></Properties></Item>')
    out.append('<Item class="Folder" referent="F"><Properties><string name="Name">Data</string></Properties>')
    for i in range(0, len(text), CHUNK):
        n = i // CHUNK + 1
        out.append(f'<Item class="StringValue" referent="S{n}"><Properties><string name="Name">{n:03d}</string><string name="Value">{escape(text[i : i + CHUNK])}</string></Properties></Item>')
    out.append("</Item></Item></roblox>")
    with open(os.path.join(OUT, "AirBase.rbxmx"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))
    with open(os.path.join(OUT, "Base_Militar_texturas.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sorted({m["v"] for m in meshes.values() if m["v"]})) + "\n")
    print({"files": len(files), "meshes": pack, "largest": most, "json": len(text), "solids": sum(len(z["solid"]) for z in zones.values()), "marks": len(marks), "items": sum(len(z["items"]) for z in zones.values())})

    bpy.data.orphans_purge(do_recursive=True)
    # The .blend: textures no bigger than 1024, packed.
    for image in list(bpy.data.images):
        if image.users == 0:
            bpy.data.images.remove(image)
            continue
        if max(image.size) > 1024:
            image.scale(1024, 1024)
        image.file_format = "JPEG" if "_Color" in image.filepath or "_Rough" in image.filepath or "_Metal" in image.filepath or "_Normal" in image.filepath else "PNG"
        image.pack()
        image.filepath = "//" + os.path.basename(image.filepath)
    emit.add_lights(store)
    emit.sky()
    emit.setup(1920, 1080, 32)
    camera = bpy.data.objects.new("Cámara", bpy.data.cameras.new("Cámara"))
    bpy.context.scene.collection.objects.link(camera)
    camera.data.clip_end, camera.data.lens = 5000, 27
    from mathutils import Vector

    camera.location = (-520, -820, 430)
    camera.rotation_euler = (Vector((20, -40, 0)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = camera
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Base_Militar.blend"), compress=True)


main()
