"""The bunker for Roblox with each mesh only once, also when it is turned: blender -b Bunker.blend --python bunker_pack.py -- exporter.py folder [cuts]

exporter.py is the text visionary_bunker.py of the .blend. Writes packs of less than 19 MB, <n>.fbx, and bunker.json: the meshes,
their looks, and for each room its items as in that exporter, but with "n" as pairs: mesh and look. The same shape with
another material, or turned, is the same mesh; when it is turned it goes as one more item, with the frame that puts it there.
cuts: those of each bevel (0, 1, 2 or 4). Without it, as they are in the file. "-" as folder only counts.
"""

import collections
import hashlib
import importlib.util
import json
import os
import sys

import bpy
import numpy as np

ARGS = sys.argv[sys.argv.index("--") + 1 :]
spec = importlib.util.spec_from_file_location("nv", ARGS[0])
nv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nv)
OUT = ARGS[1]
TOP = 30e6  # Of weigh(): the files come out at some 45 % of it, 60 % at most.


def fit(p, q):
    """The turn and the step that take p to q, if they are the same shape with its vertices in the same order."""
    a, b = p.mean(0), q.mean(0)
    u, _, v = np.linalg.svd((p - a).T @ (q - b))
    turn = v.T @ np.diag([1, 1, np.sign(np.linalg.det(v.T @ u.T))]) @ u.T
    step = b - turn @ a
    return (turn, step) if np.abs(p @ turn.T + step - q).max() < 0.012 else None


def main():
    if len(ARGS) > 2:
        cuts = int(ARGS[2])
        for ob in bpy.data.objects:
            bevel = ob.modifiers.get("Bisel")
            if bevel:
                bevel.show_viewport = bevel.show_render = cuts > 0
                bevel.segments = max(cuts, 1)
    graph = bpy.context.evaluated_depsgraph_get()
    kinds, all_meshes, solids, rooms, count = collections.defaultdict(list), {}, {}, {}, collections.Counter()
    looks, worn = [], {}
    turned = {}  # name: (the one it copies, turn, step), with the axes of Roblox.
    for key, room in nv.rooms().items():
        meshes, items, mine, made = nv.collect(room, graph)
        for name, (p, t, n) in made.items():
            count["en salas"] += 1
            if name in all_meshes or name in turned:
                continue
            count["exactas"] += 1
            count["tri exactas"] += len(t)
            look = {k: v for k, v in meshes[name].items() if k in "mvkt"}
            if look not in looks:
                looks.append(look)
            worn[name] = looks.index(look)
            kind = hashlib.md5(t.tobytes()).hexdigest()
            for other in kinds[kind]:
                same = fit(solids[other][0], p) if len(solids[other][0]) == len(p) else None
                if same:
                    R = nv.TO_ROBLOX
                    turned[name] = (other, R @ same[0] @ R.T, R @ same[1])
                    break
            else:
                kinds[kind].append(name)
                all_meshes[name], solids[name] = meshes[name], (p, t, n)
                count["tri unicas"] += len(t)
        out = []
        for item in items:
            stay = []
            for name in item.get("n", ()):
                if name in turned:
                    other, turn, step = turned[name]
                    if np.abs(turn - np.eye(3)).max() < 1e-4 and np.abs(step).max() < 2e-3:
                        stay.append([other, worn[name]])
                        continue
                    if "l" not in item:
                        f = item["f"]
                        base = np.array(f[3:]).reshape(3, 3)
                        out.append({"f": [round(float(q), 5) for q in (*(np.array(f[:3]) + base @ step), *(base @ turn).ravel())], "n": [[other, worn[name]]]})
                        if "r" in item or "b" in item:
                            out[-1]["q"] = 1  # It takes the place of a part that is there: nobody has to touch it.
                        continue
                    if name not in all_meshes:  # A leaf moves whole: its mesh stays with it.
                        all_meshes[name], solids[name] = meshes[name], made[name]
                        count["tri unicas"] += len(made[name][1])
                stay.append([name, worn[name]])
            if "n" in item:
                item["n"] = stay
            if stay or set(item) - {"f", "n"}:
                out.append(item)
        rooms[key] = {"items": out, "mine": nv.spans(mine)}
        for item in out:
            for name in item.get("n", ()):
                count["instancias"] += 1
                count["tri a la vista"] += all_meshes[name[0]]["n"]
    count["unicas"] = len(all_meshes)
    count["mayor"] = max(len(s[1]) for s in solids.values())
    missing = {n[0] for r in rooms.values() for i in r["items"] for n in i.get("n", ())} - set(all_meshes)
    print("CUENTA", dict(count), "sin malla", len(missing), flush=True)
    if OUT == "-":
        return
    os.makedirs(OUT, exist_ok=True)
    was = bpy.context.scene
    json.dump({"version": 2, "set": was.get("nv_set", "Bunker"), "pieces": int(was.get("nv_total", 0)), "all": json.loads(was.get("nv_rooms", "{}")), "meshes": {n: {k: m[k] for k in "csn"} for n, m in all_meshes.items()}, "looks": looks, "rooms": rooms}, open(os.path.join(OUT, "bunker.json"), "w", encoding="utf-8"), separators=(",", ":"))
    weigh = lambda name: 1500 + 62 * len(solids[name][1])
    packs, room = [[]], 0
    for name in solids:
        if room + weigh(name) > TOP:
            packs.append([])
            room = 0
        packs[-1].append(name)
        room += weigh(name)
    for i, names in enumerate(packs):
        stage = bpy.data.scenes.new("Exportar")
        new = []
        for name in names:
            ob = bpy.data.objects.new(name, nv.new_mesh(name, *solids[name]))
            stage.collection.objects.link(ob)
            new.append(ob)
        path = os.path.join(OUT, f"Bunker_{i + 1:02d}.fbx")
        with bpy.context.temp_override(scene=stage, view_layer=stage.view_layers[0]):
            bpy.ops.export_scene.fbx(filepath=path, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False)
        for ob in new:
            mesh = ob.data
            bpy.data.objects.remove(ob)
            bpy.data.meshes.remove(mesh)
        bpy.data.scenes.remove(stage)
        print("PAQUETE", i + 1, len(names), round(os.path.getsize(path) / 1e6, 1), flush=True)


main()
