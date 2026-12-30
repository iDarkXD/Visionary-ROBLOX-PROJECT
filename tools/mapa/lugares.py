"""Writes one of the places of the map for the uploader: lugares.py -- camp|quarry|coliseum|radio folder

    mallas/<Name>_<n>.fbx   each mesh once, at the origin and with one material.
    mallas/imagenes         the pictures of its screens and posters, with the name of the place before theirs.
    <lot>.json              where each mesh goes, what stops one, lights, leaves with their states, marks, and the water.

As export.py of tools/airbase and of tools/reactor, for the places whose generator only made the .blend. The water of the lakes is not
exported as a mesh: it is water of the terrain, to swim in it.
"""

import hashlib
import json
import math
import os
import re
import shutil
import sys
from collections import defaultdict

PLACE, OUT, *SHEETS = sys.argv[sys.argv.index("--") + 1 :]  # With a third word, only sheets of its pieces: what the moderation will look at.
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
TITLES = {"camp": ("campamento", "Campamento"), "quarry": ("cantera", "Cantera"), "coliseum": ("coliseo", "Coliseo"), "radio": ("radio", "Torre de radio")}
LOT, TITLE = TITLES[PLACE]
os.environ["SAVE"] = "1"  # The three states of what is mined in the quarry.
sys.path.insert(0, os.path.join(TOOLS, PLACE))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np

if PLACE == "camp":
    import common as base
    import make as build
else:
    import base
    import build
import emit
import kit
import mats

R = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])
MESHES = os.path.join(OUT, "mallas")
MOST = 260  # Meshes of a file.
HEAVY = 260000  # And its triangles. The rock is all of corners that nothing shares, and weighs more: see main().
WATER = {"water_lake"}
BASES = (  # Part of the name of a texture: the material of Roblox it stands on. Those of the base, and what these places add.
    ("Concreto", "Concrete"), ("Pavimento", "Asphalt"), ("Grava", "Pebble"), ("TejaBarro", "ClayRoofTiles"), ("Tierra", "Ground"), ("Barro", "Mud"), ("NV_Nature", "Ground"), ("NV_Timber", "Wood"), ("Pasto", "Grass"), ("Hojarasca", "Grass"), ("Musgo", "Grass"),
    ("ChapaCorrugada", "CorrodedMetal"), ("AceroCorten", "CorrodedMetal"), ("MetalOxidado", "CorrodedMetal"), ("PlanchaDiamantada", "DiamondPlate"), ("Rejilla", "DiamondPlate"),
    ("Madera", "Wood"), ("ParedTroncos", "Wood"), ("Contrachapado", "Wood"), ("TableroOSB", "Wood"), ("ParqueEspiga", "WoodPlanks"), ("Alfombra", "Fabric"), ("Tejido", "Fabric"), ("Lona", "Fabric"), ("RedCam", "Fabric"), ("Sacos", "Fabric"), ("Cuero", "Fabric"), ("ParedAcolchada", "Fabric"), ("EspumaAcustica", "Fabric"),
    ("Azulejo", "CeramicTiles"), ("Baldosa", "CeramicTiles"), ("Ceramica", "CeramicTiles"), ("Terrazo", "Marble"), ("Marmol", "Marble"), ("Vidrio", "Glass"), ("Hielo", "Ice"), ("Nieve", "Snow"), ("Yeso", "Plaster"), ("Plastico", "SmoothPlastic"), ("Goma", "Rubber"), ("Espuma", "Rubber"),
    ("MuroAnti", "Concrete"), ("PisoEpoxico", "SmoothPlastic"), ("ParedDosTonos", "Plaster"), ("TechoPaneles", "Plaster"), ("Carton", "Cardboard"), ("Ceniza", "Ground"), ("Travertino", "Limestone"), ("Caliza", "Limestone"), ("Arenisca", "Sandstone"), ("Arena", "Sand"), ("Ladrillo", "Brick"), ("MuroPiedra", "Rock"), ("Adoquin", "Cobblestone"), ("Pizarra", "Slate"), ("Piedra", "Slate"), ("Obsidiana", "Basalt"), ("Lava", "Basalt"), ("Cuarzo", "Marble"),
)
_mean = {}


def rounded(values, n=3):
    return [round(float(v), n) + 0.0 for v in values]


def frame(turn, at):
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


def picture_name(name):
    """Those of the base and of the plant keep their name, and are already in Roblox."""
    own = os.path.exists(os.path.join(TOOLS, PLACE, "pictures", name + ".png"))
    theirs = any(os.path.exists(os.path.join(TOOLS, *other, name + ".png")) for other in (("airbase", "pictures"), ("reactor", "pictures", "screens")))
    return LOT + "_" + name if own or not theirs else name


def look(material):
    get = material.get
    data = {"m": get("roblox_material") or "", "v": get("roblox_variant") or "", "k": get("roblox_color") or "FFFFFF", "t": round(float(get("roblox_transparency") or 0), 2)}
    if get("roblox_picture"):
        data["p"] = picture_name(get("roblox_picture"))
        pictures[data["p"]] = colour_of(material).filepath
    if data["v"]:
        name = data["v"]
        data["m"] = next((m for part, m in BASES if part in name), "Metal")
        if name not in _mean:
            path = mats._find(name + "_Color")
            image = bpy.data.images.load(path, check_existing=True) if path else colour_of(material)
            small = image.copy()
            small.scale(8, 8)
            _mean[name] = np.array(small.pixels[:]).reshape(-1, 4)[:, :3].mean(0)
            bpy.data.images.remove(small)
        dye = [int(data["k"][i : i + 2], 16) / 255 for i in (0, 2, 4)]
        data["a"] = "".join(f"{round(255 * min(1, float(q))):02X}" for q in _mean[name] * dye)
    return data


pictures = {}


def fbx(path, some):
    stage = bpy.data.scenes.new("Exportar")
    new, real = [], []
    plain = bpy.data.materials.get("Liso") or bpy.data.materials.new("Liso")
    for name, mesh in some:
        real.append(mesh.materials[0])
        mesh.materials[0] = plain
        ob = bpy.data.objects.new(name, mesh)
        stage.collection.objects.link(ob)
        new.append(ob)
    with bpy.context.temp_override(scene=stage, view_layer=stage.view_layers[0]):
        bpy.ops.export_scene.fbx(filepath=path, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False)
    for ob, was in zip(new, real):
        ob.data.materials[0] = was
        bpy.data.objects.remove(ob)
    bpy.data.scenes.remove(stage)


def shape_of(mesh):
    v = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", v)
    loops = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", loops)
    starts = np.empty(len(mesh.polygons), np.int32)
    mesh.polygons.foreach_get("loop_start", starts)
    uv = b""
    if mesh.uv_layers:
        uv = np.empty(len(mesh.loops) * 2, np.float32)
        mesh.uv_layers[0].data.foreach_get("uv", uv)
        uv = uv.round(3).tobytes()
    return v.reshape(-1, 3), hashlib.md5(v.round(4).tobytes() + loops.tobytes() + starts.tobytes() + uv + mesh.materials[0].name.encode()).hexdigest()[:10]


def leaf_of(name, tag):
    """What the game moves or changes: (group, state), or nothing. The rest stays as it was built."""
    if PLACE == "quarry" and re.fullmatch(r"block[123]", tag or ""):
        return "Block " + name[5:-1], int(tag[-1])
    if PLACE == "quarry" and name == "LeadDoor":
        return "LeadDoor", 1
    if tag and re.fullmatch(r"Duel(Gate|Door)\d", tag):
        return tag, 1
    return None


def sheets(store):
    """Each piece once, in rows of its size, with its name."""
    shapes = defaultdict(dict)
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.get("prop") and "zone" in ob:
            shapes[ob["prop"]][ob.data.name] = ob.data
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    scene = bpy.context.scene
    camera = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
    camera.data.type, camera.data.ortho_scale, camera.data.clip_end = "ORTHO", 12.0, 4000
    scene.collection.objects.link(camera)
    scene.camera = camera
    from mathutils import Euler, Matrix, Vector

    turn = Euler((math.radians(62), 0, math.radians(28))).to_matrix()
    camera.rotation_euler = turn.to_euler()
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light, scene.display.shading.color_type = "STUDIO", "MATERIAL"
    scene.display.shading.show_cavity = True
    for m in bpy.data.materials:
        c = m.get("roblox_color")
        if c:
            v = m.get("roblox_variant")
            m.diffuse_color = (*[(int(c[i : i + 2], 16) / 255) ** 2.2 * (0.55 if v else 1) for i in (0, 2, 4)], 1)
    scene.render.resolution_x, scene.render.resolution_y = 1900, 1267
    scene.render.image_settings.file_format = "JPEG"
    ink = bpy.data.materials.new("ink")
    ink.diffuse_color = (0, 0, 0, 1)
    titles = sorted(shapes)
    COLS, ROWS = 9, 6
    for page in range(-(-len(titles) // (COLS * ROWS))):
        new = []
        for n, title in enumerate(titles[page * COLS * ROWS : (page + 1) * COLS * ROWS]):
            some = shapes[title].values()
            pts = np.vstack([np.array([v.co for v in m.vertices]) for m in some])
            middle, size = (pts.min(0) + pts.max(0)) / 2, np.linalg.norm(pts.max(0) - pts.min(0))
            at = turn @ Vector(((n % COLS - (COLS - 1) / 2) * 1.32, ((ROWS - 1) / 2 - n // COLS) * 1.32 + 0.06, 0))
            for m in some:
                ob = bpy.data.objects.new("x", m)
                ob.matrix_world = Matrix.Translation(at) @ Matrix.Scale(1.1 / size, 4) @ Matrix.Translation(-Vector(middle.tolist()))
                scene.collection.objects.link(ob)
                new.append(ob)
            curve = bpy.data.curves.new("t", "FONT")
            curve.body, curve.size, curve.align_x = title, 0.1, "CENTER"
            curve.materials.append(ink)
            ob = bpy.data.objects.new("t", curve)
            ob.matrix_world = Matrix.Translation(at + turn @ Vector((0, -0.66, 1))) @ turn.to_4x4()
            scene.collection.objects.link(ob)
            new.append(ob)
        camera.location = turn @ Vector((0, 0, 500))
        scene.render.filepath = os.path.join(OUT, "piezas_%d.jpg" % (page + 1))
        bpy.ops.render.render(write_still=True)
        for ob in new:
            bpy.data.objects.remove(ob)
    print("pieces", len(titles))


def main():
    os.makedirs(MESHES, exist_ok=True)
    for old in os.listdir(MESHES):
        if old.endswith(".fbx"):
            os.remove(os.path.join(MESHES, old))
    store = kit.Store()
    if hasattr(base, "library"):
        base.library(store)
    k = kit.Kit(store, TITLE)
    build.build(k)
    if PLACE == "quarry":  # The water of the lakes, out of the blocks.
        for zone in store.solids.values():
            for mat in WATER & set(zone):
                del zone[mat]
    print("report", emit.emit(store, TITLE), flush=True)
    if PLACE == "quarry":
        import field

        print("rock", sum(r.emit(emit.collection(TITLE)) for r in field.Rock.made), flush=True)
    if SHEETS:
        return sheets(store)
    order, seen = {}, defaultdict(int)  # emit() numbers the copies of each prop in the order of the instances.
    for i, (_, name, _, _) in enumerate(store.instances):
        seen[name] += 1
        order[name, seen[name]] = i
    for ob in list(bpy.data.objects):
        if "zone" not in ob:
            bpy.data.objects.remove(ob)
    bpy.context.view_layer.update()  # Without it matrix_world does not know yet where things are.

    zones = defaultdict(lambda: {"items": [], "solid": [], "lights": []})
    leaves = {}
    for i, (zone, name, m, tag) in enumerate(store.instances):
        what = leaf_of(name, tag)
        if what:
            leaves[i] = {"g": what[0], "s": what[1], "z": zone, "at": frame(m[:3, :3] / np.linalg.norm(m[:3, 0]), m[:3, 3]), "items": [], "solid": []}
    meshes, names, files, triangles, seen_at = {}, {}, defaultdict(list), {}, defaultdict(set)
    objects = [ob for ob in bpy.data.objects if ob.type == "MESH"]
    for ob in objects:
        seen_at[ob.data.name].add("Piezas" if ob.get("prop") else "Terreno" if ob.get("rock") else "Obra")
    drawn = 0
    for ob in objects:
        mesh = ob.data
        if mesh.name not in names:
            v, code = shape_of(mesh)
            name = names[mesh.name] = {"camp": "CA_", "quarry": "QM_", "coliseum": "CO_", "radio": "RT_"}[PLACE] + code
            if name not in meshes:
                assert len(mesh.materials) == 1, mesh.name
                mesh.calc_loop_triangles()
                n = triangles[name] = len(mesh.loop_triangles)
                assert 0 < n < 20000, (mesh.name, n)
                here = v @ R.T
                low, high = here.min(0), here.max(0)
                assert max(high - low) < 2000, mesh.name
                meshes[name] = {"c": rounded((low + high) / 2, 4), "s": rounded(np.maximum(high - low, 0.02), 4), **look(mesh.materials[0])}
                files[sorted(seen_at[mesh.name])[0]].append((ob["zone"] if not ob.get("prop") else ob["prop"], name, mesh))
        name = names[mesh.name]
        m = np.array(ob.matrix_world)
        scale = np.linalg.norm(m[:3, :3], axis=0)
        turn = m[:3, :3] / scale
        assert abs(turn.T @ turn - np.eye(3)).max() < 2e-3 and np.linalg.det(turn) > 0, ("it leans over itself, or is mirrored", ob.name)
        item = {"n": name, "f": frame(turn, m[:3, 3])}
        if abs(scale - 1).max() > 1e-4:
            item["x"] = rounded(abs(R @ scale), 5)
        if ob.get("interactive"):
            item["i"] = 1
        i = order.get((ob.get("prop"), ob.get("copy")))
        (leaves[i] if i in leaves else zones[ob["zone"]])["items"].append(item)
        drawn += triangles[name]

    def solid(c, t, s):
        long = np.linalg.norm(t, axis=0)
        t, s = t / long, s * long
        assert abs(t.T @ t - np.eye(3)).max() < 2e-3, "a block that leans"
        return frame(t, c) + rounded(np.maximum(abs(R @ s), 0.05), 3)

    for zone, c, t, s in store.colliders:
        zones[zone]["solid"].append(solid(c, t, s))
    for i, (zone, name, m, _) in enumerate([*store.instances, *store.joined]):
        group = [solid(m[:3, :3] @ c + m[:3, 3], m[:3, :3] @ t, s) for c, t, s in store.props[name]["colliders"]]
        (leaves[i] if i < len(store.instances) and i in leaves else zones[zone])["solid"].extend(group)
    for zone, p, color, power, reach, _ in emit.every_light(store):
        zones[zone]["lights"].append(rounded(R @ p, 2) + [round(float(q), 2) for q in color] + [round(float(power), 2), round(float(reach), 1)])
    marks = []
    for zone, name, m, data in store.marks:
        extra = {k: (v.item() if hasattr(v, "item") else v) for k, v in data.items()}
        marks.append({"n": name, "z": zone, "f": frame(m[:3, :3] / np.linalg.norm(m[:3, 0]), m[:3, 3]), **extra})
    data = {"version": 1, "place": PLACE, "meshes": meshes, "zones": zones, "leaves": list(leaves.values()), "marks": marks}
    if PLACE == "quarry":
        sys.path.append(HERE)
        import rock_solids

        found, wet = rock_solids.make(store)
        zones["Roca"]["solid"].extend(solid(np.array(c), np.array(t), np.array(s)) for c, t, s in found)
        data["water"] = [rounded(R @ np.array(c), 2) + rounded(abs(R @ np.array(s)), 2) for c, s in wet]

    sizes = {}
    for kind, some in sorted(files.items()):
        some.sort(key=lambda q: (q[0], q[1]))
        packs, load = [[]], 0
        for _, name, mesh in some:
            if packs[-1] and (len(packs[-1]) >= MOST or load + triangles[name] > (HEAVY * 0.7 if kind == "Terreno" else HEAVY)):
                packs.append([])
                load = 0
            packs[-1].append((name, mesh))
            load += triangles[name]
        for n, group in enumerate(packs):
            file = "%s_%s_%02d.fbx" % (TITLE.replace(" ", "_"), kind, n + 1)
            fbx(os.path.join(MESHES, file), group)
            sizes[file] = [len(group), sum(triangles[q] for q, _ in group), os.path.getsize(os.path.join(MESHES, file))]
    folder = os.path.join(MESHES, "imagenes")
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    for name, path in pictures.items():
        if name.startswith(LOT + "_"):
            shutil.copy(bpy.path.abspath(path), os.path.join(folder, name + ".png"))
    text = json.dumps(data, separators=(",", ":"))
    with open(os.path.join(OUT, LOT + ".json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    low, high = (np.array([f(o.matrix_world.translation[i] for o in objects) for i in range(3)]) for f in (min, max))
    print("files", json.dumps(sizes))
    print({"meshes": len(meshes), "largest": max(triangles.values()), "triangles": sum(triangles.values()), "drawn": drawn, "parts": len(objects), "solids": sum(len(z["solid"]) for z in zones.values()) + sum(len(q["solid"]) for q in leaves.values()),
        "lights": sum(len(z["lights"]) for z in zones.values()), "leaves": len(leaves), "marks": len(marks), "textures": len({m["v"] for m in meshes.values() if m["v"]}), "pictures": sorted(pictures), "json": len(text), "low": low.round().tolist(), "high": high.round().tolist()})


main()
