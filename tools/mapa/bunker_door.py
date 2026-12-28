"""The stairs from the control of the reactor to its pool: blender -b Bunker.blend --python bunker_door.py -- exporter.py bunker.json new.blend folder

- A corner of the wall of the well came out in the passage and hid half of it: now it ends where the passage does.
- Nothing closed the way up: it has a door as that of the freight lift, which is of the same width.

The packs that are already in Roblox stay as they are: what is new goes in a pack of its own, folder/Bunker_22.fbx, and
folder/bunker.json is the one given with the changes. "copies" says to the plugin which door of the game to copy, and where.
"""

import importlib.util
import json
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

exporter, was, blend, folder = sys.argv[sys.argv.index("--") + 1 :]
spec = importlib.util.spec_from_file_location("nv", exporter)
nv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nv)
R = nv.TO_ROBLOX
WEST = 71.9  # Just behind the side of the passage, that is at 72; and the height of its ceiling.
TOP = -74.1
ALONG = np.array([1, 0, -1]) / np.sqrt(2)
MORE = 100000  # What is added to the number of a piece for that of its copy.
OLD, NEW = np.array([116.0, -88.0, -462.0]), np.array([78.0, -88.0, -363.85])
TURN = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)  # From a door that looks to the east to one that looks to the south.
ROOM, STAIRS, FREIGHT = "04 Reactor/Sala del reactor", "04 Reactor/Escalera del puente", "04 Reactor/Paso de carga (reactor)"
WALL = "WellWall B11"
data = json.load(open(was, encoding="utf-8"))


def there(f):
    """A frame of the old door, in the new one."""
    p, m = np.array(f[:3]), np.array(f[3:]).reshape(3, 3)
    return [round(float(q), 5) + 0.0 for q in (*(NEW + TURN @ (p - OLD)), *(TURN @ m).ravel())]


def corner(ob):
    """Ends the wall at WEST, up to the ceiling."""
    b = bmesh.new()
    b.from_mesh(ob.data)
    place, back = ob.matrix_world, ob.matrix_world.inverted()
    game = lambda v: R @ np.array(place @ v.co)
    left, changed = set(b.verts), 0

    def put(v, p):
        v.co = back @ Vector(R.T @ p)

    def end(verts):
        for v in verts:
            p = game(v)
            if p[0] > WEST:
                put(v, p - ALONG * (p[0] - WEST) * np.sqrt(2))

    while left:
        some, new = [], [left.pop()]
        while new:
            v = new.pop()
            some.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in left:
                    left.discard(w)
                    new.append(w)
        q = np.array([game(v) for v in some])
        low, high = q.min(0), q.max(0)
        if high[0] <= WEST or low[1] < -89.96 or low[1] > TOP - 1 or low[2] < -379:
            continue
        changed += 1
        if high[1] > TOP + 1:  # The wall itself, that goes on over the ceiling.
            faces = list({f for v in some for f in v.link_faces})
            geom = bmesh.ops.duplicate(b, geom=some + list({e for f in faces for e in f.edges}) + faces)["geom"]
            upper = [v for v in geom if isinstance(v, bmesh.types.BMVert)]
            for v in upper:
                p = game(v)
                if p[1] < TOP:
                    put(v, np.array([p[0], TOP, p[2]]))
            for v in some:
                p = game(v)
                if p[1] > TOP:
                    put(v, np.array([p[0], TOP, p[2]]))
            end(some)
        elif high[0] - low[0] > 1:
            end(some)
        else:  # A bolt.
            for v in some:
                put(v, game(v) - ALONG * 2.3 * np.sqrt(2))
    print("CORNER", changed, "custom", ob.data.has_custom_normals)
    b.to_mesh(ob.data)
    b.free()
    ob.data.update()


def shallow(ob):
    """The frame of the door, on the two faces of a wall of 3 instead of one of 8."""
    new = ob.copy()
    new.data = ob.data.copy()
    new.name = new.data.name = "PoolStairDoor"
    for key in ("nv_pieces", "nv_home", "nv_leaf"):
        if key in new:
            del new[key]
    for v in new.data.vertices:
        p = R @ np.array(ob.matrix_world @ v.co)
        out = p[0] - OLD[0]
        out += -4.05 + 1.85 if out > 0 else 4.05 - 1.15
        p[0] = OLD[0] + out
        v.co = ob.matrix_world.inverted() @ Vector(R.T @ p)
    return new


def move(ob):
    m = Matrix.Identity(4)
    t, o, n = R.T @ TURN @ R, R.T @ OLD, R.T @ NEW
    for i in range(3):
        for j in range(3):
            m[i][j] = t[i, j]
        m[i][3] = (n - t @ o)[i]
    ob.matrix_world = m @ ob.matrix_world


rooms = nv.rooms()
wall = bpy.data.objects[WALL]
corner(wall)
stairs = rooms[STAIRS]
frame = shallow(bpy.data.objects["PoolFreightDoor"])
stairs.objects.link(frame)
bpy.context.view_layer.update()
move(frame)
others = []
for ob in rooms[FREIGHT].all_objects:
    if ob.get("nv_pieces") in ("35299-35313", "35314-35328", "35293,35295", "35294", "35296,35298", "35297"):
        others.append(ob)
switches = {"35296,35298": 1, "35297": 1, "35293,35295": -1, "35294": -1}  # That of outside, to the stairs.


def switch_frame(f, side):
    """The switches go on what there is there: that of outside on the wall of the stairs, that of inside on the side of the passage."""
    p, m = np.array(f[:3]), np.array(f[3:]).reshape(3, 3)
    if side > 0:
        q = there(f)
        q[2] = round(-362.0 + (p[0] - 120.0), 5)
        q[0] = 87.0 + (q[0] - (NEW[0] + 9))
        return q
    turn = np.diag([-1.0, 1, -1])
    base = np.array([111.95, -83.4, -453.0])
    return [round(float(q), 5) + 0.0 for q in (*(np.array([72.0, -83.4, -368.6]) + turn @ (p - base)), *(turn @ m).ravel())]


print("OTHERS", [(ob.name, ob.get("nv_pieces")) for ob in others])
for ob in others:
    new = ob.copy()  # The same mesh.
    for key in ("nv_pieces", "nv_home", "nv_leaf"):
        if key in new:
            del new[key]
    stairs.objects.link(new)
    spans = ob["nv_pieces"]
    f, _ = nv.frame_of(ob.matrix_world)
    g = switch_frame(f, switches[spans]) if spans in switches else there(f)
    m = Matrix.Identity(4)
    t = R.T @ np.array(g[3:]).reshape(3, 3) @ R
    p = R.T @ np.array(g[:3])
    for i in range(3):
        for j in range(3):
            m[i][j] = t[i, j]
        m[i][3] = p[i]
    new.matrix_world = m
for ob in bpy.data.objects:  # The cuts of the packs that are up.
    bevel = ob.modifiers.get("Bisel")
    if bevel:
        ob["cuts"] = bevel.segments
        bevel.segments = 1
bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()
made, meshes = {}, {}
looks = data["looks"]


def pairs(ob):
    _, scale = nv.frame_of(ob.matrix_world)
    out = []
    for name in nv.pieces_of(ob, scale, graph, made, meshes):
        look = {k: v for k, v in meshes[name].items() if k in "mvkt"}
        if look not in looks:
            looks.append(look)
        out.append([name, looks.index(look)])
    return out


items = data["rooms"][ROOM]["items"]
old = next(i for i in items if i.get("r") == "14242-14245,14366,14370")
fresh = {look: name for name, look in pairs(wall)}
print("WALL", old["n"], fresh)
for pair in old["n"]:  # What did not change is the same mesh, or a turned one that has its own item.
    if data["meshes"][pair[0]]["s"][1] == 31.9:
        pair[0] = fresh[pair[1]]
for name in [n for n in meshes if n not in {p[0] for p in old["n"]}]:
    del meshes[name]
here = data["rooms"][STAIRS]["items"]
copies = lambda spans: ",".join("-".join(str(int(q) + MORE) for q in s.split("-")) for s in spans.split(","))
here.append({"f": nv.frame_of(frame.matrix_world)[0], "n": pairs(frame), "r": copies("27502-27509")})
for i in data["rooms"][FREIGHT]["items"]:
    spans = i.get("r")
    if spans in switches:
        here.append({**i, "f": switch_frame(i["f"], switches[spans]), "r": copies(spans)})
    elif spans in ("35299-35313", "35314-35328"):
        here.append({**i, "f": there(i["f"]), "r": copies(spans), "l": i["l"] + MORE})


def step_of(place):
    """The frame that takes to the new place, from where a frame with no turn ends."""
    p = np.array([113.0, -84.0, -460.0])
    f = place([*p, 1, 0, 0, 0, 1, 0, 0, 0, 1])
    m = np.array(f[3:]).reshape(3, 3)
    return [round(float(q), 5) + 0.0 for q in (*(np.array(f[:3]) - m @ p), *m.ravel())]


data["copies"] = [
    {
        "name": "PoolStairDoor",
        "of": 35313,
        "more": MORE,
        "object": "Reactor pool",
        "f": step_of(there),
        "inside": step_of(lambda f: switch_frame(f, -1)),
        "outside": step_of(lambda f: switch_frame(f, 1)),
    }
]
data["shorter"] = [{"r": "14366,14370", "at": [74.0, -84.0, -373.5], "to": [68.4, -84.0, -370.7]}]
news = [n for n in meshes if n not in data["meshes"]]
for n in news:
    data["meshes"][n] = {k: meshes[n][k] for k in "csn"}
used = {n[0] for r in data["rooms"].values() for i in r["items"] for n in i.get("n", ())}
gone = [n for n in data["meshes"] if n not in used]
for n in gone:
    del data["meshes"][n]
print("NEW", news, [meshes[n] for n in news], "GONE", gone, flush=True)
os.makedirs(folder, exist_ok=True)
json.dump(data, open(os.path.join(folder, "bunker.json"), "w", encoding="utf-8"), separators=(",", ":"))
for ob in bpy.data.objects:
    if "cuts" in ob:
        ob.modifiers["Bisel"].segments = ob["cuts"]
        del ob["cuts"]
bpy.ops.wm.save_as_mainfile(filepath=blend, copy=True, compress=True)
stage = bpy.data.scenes.new("Exportar")
for n in news:
    stage.collection.objects.link(bpy.data.objects.new(n, nv.new_mesh(n, *made[n])))
with bpy.context.temp_override(scene=stage, view_layer=stage.view_layers[0]):
    bpy.ops.export_scene.fbx(filepath=os.path.join(folder, "Bunker_22.fbx"), object_types={"MESH"}, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False)
print("DONE")
