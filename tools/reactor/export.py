"""Writes the plant for Roblox: export.py -- folder [before]

    mallas/<zone>.fbx       each mesh once, at the origin and with one material: Import 3D, in Studio.
    mallas/imagenes         the pictures of its screens and maps.
    NuclearPlant.rbxmx      the module with its data: where each mesh goes, collisions, lights, doors, zones and places.
    numeros.json            what there is of each thing, by zones: for the README and for test_module.py.

before: the folder of an earlier export whose files are already in Roblox. They are copied as they are, and what is not in
them goes in one file more, mallas/Arreglos_<n>.fbx: only that one has to go up.

As export.py of tools/airbase, with the names of its meshes and of its module apart from those of the base.
"""

import hashlib
import json
import math
import os
import re
import shutil
import sys
from collections import defaultdict
from xml.sax.saxutils import escape, unescape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np

import base
import basin
import build
import canal
import emit
import kit
import land
import mats
import plan
import spawns

OUT, *BEFORE = sys.argv[sys.argv.index("--") + 1 :]
MESHES = os.path.join(OUT, "mallas")
CHUNK = 90000
R = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])
BASES = (  # Part of the name of a texture: the material of Roblox it stands on. The same of the base.
    ("Concreto", "Concrete"), ("Pavimento", "Asphalt"), ("Grava", "Pebble"), ("Tierra", "Ground"), ("NV_Nature", "Ground"), ("NV_Timber", "Wood"), ("Pasto", "Grass"), ("Hojarasca", "Grass"),
    ("ChapaCorrugada", "CorrodedMetal"), ("AceroCorten", "CorrodedMetal"), ("MetalOxidado", "CorrodedMetal"), ("PlanchaDiamantada", "DiamondPlate"), ("Rejilla", "DiamondPlate"),
    ("Madera", "Wood"), ("Alfombra", "Fabric"), ("Tejido", "Fabric"), ("Lona", "Fabric"), ("RedCam", "Fabric"), ("Sacos", "Fabric"), ("Cuero", "Fabric"), ("ParedAcolchada", "Fabric"),
    ("Azulejo", "CeramicTiles"), ("Ceramica", "CeramicTiles"), ("Terrazo", "Marble"), ("Vidrio", "Glass"), ("Yeso", "Plaster"), ("Plastico", "SmoothPlastic"), ("Goma", "Rubber"), ("Espuma", "Rubber"),
    ("BunkerConcreto", "Concrete"), ("MuroAnti", "Concrete"), ("PisoEpoxico", "SmoothPlastic"), ("ParedDosTonos", "Plaster"), ("TechoPaneles", "Plaster"), ("Carton", "Cardboard"), ("Ceniza", "Ground"),
)
VEHICLES = re.compile(r"^(Car|Bus|Wagon|Pickup|Truck|Escort|Carrier|ArmoredCar|Tank|Heli|FireEngine|Ambulance|Forklift|GunNest)")
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+-"
FAR = 90  # Studs around the ground of the plant where it meets that of the map.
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
            image = bpy.data.images.load(path, check_existing=True) if path else colour_of(material)
            small = image.copy()
            small.scale(8, 8)
            _mean[name] = np.array(small.pixels[:]).reshape(-1, 4)[:, :3].mean(0)
            bpy.data.images.remove(small)
        dye = [int(data["k"][i : i + 2], 16) / 255 for i in (0, 2, 4)]
        data["a"] = "".join(f"{round(255 * min(1, float(q))):02X}" for q in _mean[name] * dye)
    return data


def movers(store):
    """The doors: the instance, its group, and its two places. Those of a pair have the same group; the armored ones, that of their keypad."""
    marks = [(name, m, d) for _, name, m, d in store.marks if name in ("Door", "ArmoredDoor")]
    pads = [m[:3, 3] for _, name, m, d in store.marks if name == "Keypad" and d.get("opens") == "ArmoredDoor"]
    out, groups = {}, []
    for i, (_, name, m, tag) in enumerate(store.instances):
        if tag != "door":
            continue
        armored = name == "ArmorLeaf"
        kind, at, data = min((q for q in marks if (q[0] == "ArmoredDoor") == armored), key=lambda q: np.linalg.norm(q[1][:3, 3] - m[:3, 3]))
        there = np.linalg.inv(at) @ m
        size = np.linalg.norm(m[:3, :3], axis=0)
        shut, wide = m.copy(), m.copy()
        if armored:
            assert abs(there[1, 3]) < 1 and 5 < there[0, 3] < 8, (name, there)
            shut[:3, 3] -= at[:3, 0] * there[0, 3]
            group = "Armored%d" % (1 + min(range(len(pads)), key=lambda n: np.linalg.norm(pads[n] - at[:3, 3])))
            out[i] = (group, wide, shut, True, False)
            continue
        assert np.linalg.norm(there[:3, 3]) < 0.3, (name, there)
        angle = math.degrees(math.atan2(there[1, 0], there[0, 0]))
        shut[:3, :3] = at[:3, :3] * size
        if abs(angle) < 25:  # It was shut.
            a = math.radians(84)
            wide[:3, :3] = at[:3, :3] @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) * size
        middle = at[:3, 3] + at[:3, 0] * data["width"]  # Where both leaves of a pair meet.
        near = next((n for n, q in enumerate(groups) if np.linalg.norm(q - middle) < 0.9), None)
        if near is None:
            near = len(groups)
            groups.append(middle)
        out[i] = (f"Door{near + 1}", wide, shut, abs(angle) >= 25, bool(data.get("locked")))
    return out


def terrain():
    """What the ground has to be: flat under the plant, and by heights every 4 studs where the canal and the lake are.

    The heights go in three letters each, in hundredths from -32, and how much of the height counts, in one: far from the shore it is that of the map.
    """
    B = basin.get()
    x0, y0, x1, y1 = -292, basin.WINDOW[1], basin.WINDOW[2], -340
    nx, ny = (x1 - x0) // 4 + 1, (y1 - y0) // 4 + 1
    heights, weights = [], []
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + 4 * i, y0 + 4 * j
            s, v = canal.T.where(x, y)
            w = 0.0
            if -8 < s < canal.T.long + 40:
                w = 1 - canal.ease(0, 1, (abs(v) - 44) / 30)
            low = 0.0
            if basin.inside(x, y):
                far = B.far(x, y)
                w = max(w, 1 - canal.ease(0, 1, (far - 54) / 30))
                low = B.under(x, y)
            z = canal.ground(x, y) - low
            hx0, hy0, hx1, hy1 = land.EVERYTHING
            if hx0 < x < hx1 and hy0 < y < hy1:  # Inside the plant only the canal goes down: the rest is under the slabs.
                a, b, c, d = canal.HOLE
                w = 1.0 if a - 6 < x < c + 6 and b - 6 < y < d + 6 else 0.0
                z = min(z, -3.0)
            code = max(0, min(4095, round((z + 32) * 100)))
            heights.append(ALPHABET[code // 64] + ALPHABET[code % 64])
            weights.append(ALPHABET[max(0, min(63, round(w * 63)))])
    return {"area": list(land.EVERYTHING), "far": FAR, "flat": -3, "x0": x0, "y0": y0, "nx": nx, "ny": ny, "step": 4, "heights": "".join(heights), "weights": "".join(weights)}


def volumes():
    """Where the game can hurt: boxes and balls. level: 1 a little, 2 much, 3 deadly in a while."""
    out = []

    def box(kind, level, name, x0, y0, z0, x1, y1, z1, yaw=0.0):
        a = math.radians(yaw)
        turn = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        out.append({"n": name, "kind": kind, "level": level, "f": frame(turn, np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])), "s": rounded(abs(R @ np.array([x1 - x0, y1 - y0, z1 - z0])), 2)})

    def ball(kind, level, name, x, y, z, r):
        out.append({"n": name, "kind": kind, "level": level, "f": frame(np.eye(3), np.array([x, y, z])), "s": [2 * r] * 3, "ball": 1})

    x0, y0, x1, y1 = plan.EXCLUSION
    box("radiation", 1, "Zona de exclusión", x0, y0, -10, x1, y1, 120)
    ball("radiation", 2, "Alrededor del reactor 2", *plan.BLAST, 10, 190)
    ball("radiation", 3, "Núcleo del reactor 2", *plan.BLAST, 15, 75)
    x0, y0, x1, y1 = plan.rect("waste")
    box("radiation", 2, "Residuos", x0, y0, -6, x1, y1, 30)
    a, b, c, d = basin.WATER
    box("radiation", 1, "Orilla del lago", a - 20, b - 20, -12, c + 20, d + 10, 24)
    box("toxic", 2, "Agua del lago", a, b, -30, c, d, canal.LAKE)
    T, n = canal.T, 14  # The water of the canal turns: a box for each stretch.
    for i in range(n):
        s0, s1 = 1 + (T.long - 1) * i / n, 1 + (T.long - 1) * (i + 1) / n
        p, q = T.at(s0)[0], T.at(s1)[0]
        w = T.cut((s0 + s1) / 2)[0] - 1
        mid, long = (p + q) / 2, math.dist(p, q) + 3
        yaw = math.atan2(q[1] - p[1], q[0] - p[0])
        turn = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
        out.append({"n": "Agua del canal", "kind": "toxic", "level": 2, "f": frame(turn, np.array([*mid, canal.LAKE - 4])), "s": rounded([long, 8, 2 * w], 2)})
    return out


def fbx(path, some):
    stage = bpy.data.scenes.new("Exportar")
    new, real = [], {}
    plain = bpy.data.materials.get("NP_plain") or bpy.data.materials.new("NP_plain")
    for name, mesh in some:  # Without its textures: Studio would upload them, and the module takes them from MaterialService.
        real[mesh.name], mesh.materials[0] = mesh.materials[0], plain
        ob = bpy.data.objects.new(name, mesh)
        stage.collection.objects.link(ob)
        new.append(ob)
    with bpy.context.temp_override(scene=stage, view_layer=stage.view_layers[0]):
        bpy.ops.export_scene.fbx(filepath=path, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False)
    for ob in new:
        ob.data.materials[0] = real[ob.data.name]
        bpy.data.objects.remove(ob)
    bpy.data.scenes.remove(stage)
    with open(path, "rb") as f:  # The file says where it was written: not the name of who has the computer.
        text = f.read()
    with open(path, "wb") as f:
        f.write(re.sub(rb"(?<=Users[\\/])[^\\/\x00]+(?=[\\/])", lambda m: b"x" * len(m[0]), text))


def shape_of(mesh):
    """The same for two meshes that are the same, whatever they are called."""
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


def main():
    os.makedirs(MESHES, exist_ok=True)
    for old in os.listdir(MESHES):
        if old.endswith(".fbx"):
            os.remove(os.path.join(MESHES, old))
    store = kit.Store()
    base.library(store)
    build.build(kit.Kit(store, "Planta"))
    report = emit.emit(store, "Central nuclear")
    print(report, flush=True)
    moving = movers(store)
    print("doors", len(moving), "groups", len({v[0] for v in moving.values()}))
    order, seen = {}, defaultdict(int)  # emit() numbers the copies of each prop in the order of the instances.
    for i, (_, name, _, _) in enumerate(store.instances):
        seen[name] += 1
        order[name, seen[name]] = i

    meshes, names, files, zones = {}, {}, defaultdict(list), defaultdict(lambda: {"items": [], "solid": [], "lights": []})
    leaves = {}
    for i, (group, wide, shut, is_open, locked) in moving.items():
        m = store.instances[i][2]
        size = np.linalg.norm(m[:3, :3], axis=0)
        put = lambda q: frame(q[:3, :3] / size, q[:3, 3])
        leaves[i] = {"g": group, "z": store.instances[i][0], "at": put(m), "open": put(wide), "shut": put(shut), "is": is_open, "items": [], "solid": [], **({"lock": 1} if locked else {})}
    where = defaultdict(set)
    for ob in list(bpy.data.objects):  # Those of the library, that are not in the scene.
        if "zone" not in ob:
            bpy.data.objects.remove(ob)
    bpy.context.view_layer.update()  # Without it matrix_world does not know yet where emit() put the joined meshes, and all go to the origin.
    objects = [ob for ob in bpy.data.objects if ob.type == "MESH"]
    for ob in objects:
        prop = ob.get("prop")
        where[ob.data.name].add(ob["zone"] if not prop else "Vehículos" if VEHICLES.match(prop) else "Mobiliario")
    weight = defaultdict(lambda: defaultdict(int))  # What each zone costs.
    most, triangles, unique, titles = 0, {}, {}, set()
    for ob in objects:
        mesh = ob.data
        if mesh.name not in names:
            v, code = shape_of(mesh)
            name = names[mesh.name] = "NP_" + code
            if name not in meshes:
                mesh.calc_loop_triangles()
                n = triangles[name] = len(mesh.loop_triangles)
                most = max(most, n)
                assert 0 < n < 20000, (mesh.name, n)
                here = v @ R.T
                low, high = here.min(0), here.max(0)
                assert max(high - low) < 2048, mesh.name
                meshes[name] = {"c": rounded((low + high) / 2, 4), "s": rounded(np.maximum(high - low, 0.02), 4), **look(mesh.materials[0])}
                files[sorted(where[mesh.name])[0]].append((name, mesh))
                unique[name] = mesh.name
        name = names[mesh.name]
        m = np.array(ob.matrix_world)
        scale = np.linalg.norm(m[:3, :3], axis=0)  # Some are longer than wide: a number for each side.
        turn = m[:3, :3] / scale
        assert abs(turn.T @ turn - np.eye(3)).max() < 1e-3, ("it leans over itself", ob.name)
        item = {"n": name, "f": frame(turn, m[:3, 3])}
        if abs(scale - 1).max() > 1e-4:
            item["x"] = rounded(abs(R @ scale), 5)
        if ob.get("interactive"):
            item["i"] = 1
        i = order.get((ob.get("prop"), ob.get("copy")))
        zone = weight[ob["zone"]]
        zone["parts"] += 1
        zone["triangles"] += triangles[name]
        if i in leaves:
            leaves[i]["items"].append(item)
        else:
            zones[ob["zone"]]["items"].append(item)

    worst = [0]

    def solid(c, t, s):
        long = np.linalg.norm(t, axis=0)  # Those of what is bigger or stretched: their size has it, and not their turn.
        t, s = t / long, s * long
        worst[0] = max(worst[0], abs(t.T @ t - np.eye(3)).max())
        assert worst[0] < 1e-3, worst
        return frame(t, c) + rounded(abs(R @ s), 3)

    for zone, c, t, s in store.colliders:
        zones[zone]["solid"].append(solid(c, t, s))
    for i, (zone, name, m, _) in enumerate([*store.instances, *store.joined]):
        group = [solid(m[:3, :3] @ c + m[:3, 3], m[:3, :3] @ t, s) for c, t, s in store.props[name]["colliders"]]
        (leaves[i]["solid"] if i < len(store.instances) and i in leaves else zones[zone]["solid"]).extend(group)
    for zone, p, color, power, reach, _ in emit.every_light(store):
        zones[zone]["lights"].append(rounded(R @ p, 2) + [round(float(q), 2) for q in color] + [round(power, 2), reach])

    marks = []
    for zone, name, m, data in [*store.marks, *spawns.places(store)]:
        extra = {k: (v.item() if hasattr(v, "item") else v) for k, v in data.items()}
        marks.append({"n": name, "z": zone, "f": frame(m[:3, :3], m[:3, 3]), **extra})
    data = {"version": 1, "meshes": meshes, "zones": zones, "leaves": list(leaves.values()), "marks": marks, "volumes": volumes(), "ground": terrain(), "lake": rounded(R @ np.array([plan.LAKE[0], plan.LAKE[1], canal.LAKE - 0.5]))}

    sizes = {}
    if BEFORE:
        with open(os.path.join(BEFORE[0], "NuclearPlant.rbxmx"), encoding="utf-8") as f:
            had = json.loads(unescape("".join(re.findall(r'<string name="Value">(.*?)</string>', f.read(), re.S))))["meshes"]
        there = [q for q in os.listdir(os.path.join(BEFORE[0], "mallas")) if q.endswith(".fbx")]
        for q in there:
            shutil.copy(os.path.join(BEFORE[0], "mallas", q), MESHES)
        fresh = [one for _, some in sorted(files.items()) for one in some if one[0] not in had]
        print("already there", len(meshes) - len(fresh), "new", len(fresh), "not used now", len(set(had) - set(meshes)))
        files = {"Arreglos %d" % (1 + sum(q.startswith("Arreglos_") for q in there)): fresh}
    for title, some in sorted(files.items()):
        file = re.sub(r"[^\w-]+", "_", title.translate(str.maketrans("áéíóúñÁÉÍÓÚÑ", "aeiounAEIOUN")))
        parts = [[]]  # Studio takes long with a file of many meshes.
        for one in some:
            if len(parts[-1]) >= 400:
                parts.append([])
            parts[-1].append(one)
        for n, group in enumerate(parts):
            path = os.path.join(MESHES, file + (f"_{n + 1}" if len(parts) > 1 else "") + ".fbx")
            assert path not in titles, path
            titles.add(path)
            fbx(path, group)
            sizes[os.path.basename(path)] = [len(group), sum(triangles[q] for q, _ in group), os.path.getsize(path)]

    pictures = os.path.join(MESHES, "imagenes")
    os.makedirs(pictures, exist_ok=True)
    shown = sorted({m["p"] for m in meshes.values() if "p" in m})
    theirs = os.path.join(os.path.dirname(HERE), "airbase", "pictures")
    for one in shown:
        path = os.path.join(mats.PICTURES, one + ".png")
        shutil.copy(path if os.path.exists(path) else os.path.join(theirs, one + ".png"), pictures)

    text = json.dumps(data, separators=(",", ":"))
    read = lambda name: open(os.path.join(HERE, name), encoding="utf-8").read()
    out = ['<roblox version="4"><Item class="ModuleScript" referent="M"><Properties><string name="Name">NuclearPlant</string>', f'<ProtectedString name="Source">{escape(read("NuclearPlant.lua"))}</ProtectedString></Properties>']
    out.append(f'<Item class="Script" referent="D"><Properties><string name="Name">NuclearPlantDoors</string><bool name="Disabled">true</bool><ProtectedString name="Source">{escape(read("NuclearPlantDoors.lua"))}</ProtectedString></Properties></Item>')
    out.append('<Item class="Folder" referent="F"><Properties><string name="Name">Data</string></Properties>')
    for i in range(0, len(text), CHUNK):
        n = i // CHUNK + 1
        out.append(f'<Item class="StringValue" referent="S{n}"><Properties><string name="Name">{n:03d}</string><string name="Value">{escape(text[i : i + CHUNK])}</string></Properties></Item>')
    out.append("</Item></Item></roblox>")
    with open(os.path.join(OUT, "NuclearPlant.rbxmx"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))

    used = sorted({m["v"] for m in meshes.values() if m["v"]})
    listed = os.path.join(HERE, "..", "..", "previews", "Base_Militar", "Base_Militar_texturas.txt")
    shared = set(open(listed, encoding="utf-8").read().split("\n")) if os.path.exists(listed) else set()
    with open(os.path.join(OUT, "Central_Nuclear_texturas.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# Nuevas: la base militar no las usa\n" + "\n".join(q for q in used if q not in shared) + "\n\n# Las mismas de la base militar\n" + "\n".join(q for q in used if q in shared) + "\n")

    for title, zone in zones.items():
        weight[title]["solids"], weight[title]["lights"] = len(zone["solid"]), len(zone["lights"])
    kinds = defaultdict(int)
    for m in marks:
        kinds[m["n"]] += 1
    numbers = {
        "meshes": len(meshes), "largest": most, "triangles": sum(triangles.values()), "drawn": sum(z["triangles"] for z in weight.values()), "parts": sum(z["parts"] for z in weight.values()),
        "solids": sum(len(z["solid"]) for z in zones.values()) + sum(len(q["solid"]) for q in leaves.values()), "lights": sum(len(z["lights"]) for z in zones.values()), "doors": len(leaves), "groups": len({q["g"] for q in leaves.values()}),
        "marks": dict(kinds), "volumes": len(data["volumes"]), "textures": len(used), "textures_new": sum(q not in shared for q in used), "pictures": shown, "json": len(text),
        "zones": {k: dict(v) for k, v in sorted(weight.items(), key=lambda q: -q[1]["triangles"])}, "files": sizes, "names": unique,
    }
    with open(os.path.join(OUT, "numeros.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(numbers, f, ensure_ascii=False, indent=1)
    print({k: v for k, v in numbers.items() if k not in ("zones", "files", "names")})
    print("bytes of the meshes", sum(v[2] for v in sizes.values()), "files", len(sizes), "largest file", max(v[2] for v in sizes.values()))


main()
