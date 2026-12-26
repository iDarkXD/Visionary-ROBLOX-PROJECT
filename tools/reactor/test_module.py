"""Runs NuclearPlant.rbxmx away from Studio: test_module.py -- folder [n]

It makes a small map with the ground of the survey, the sketch of the plant, the lake and some trees, turned as the real one; puts there
the meshes that the module asks for, as Import 3D leaves them; and runs check(), build(), the doors, containers() and restore() with luau.py and engine.py.
Then it compares each part with the model of Blender, the ground with that of canal.py, and the map with how it was.
"""

import collections
import json
import math
import os
import sys
import time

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
import engine
import kit
import land
import plan
from engine import CFrame, Instance, Vector3

OUT = sys.argv[sys.argv.index("--") + 1]
bad = []


def check(ok, what):
    print(("ok   " if ok else "BAD  ") + what, flush=True)
    if not ok:
        bad.append(what)


def survey(x, y):
    """The ground of the map as MapGround leaves it, before the plant."""
    j, i = min(199.99, max(0, (x + 2000) / 20)), min(149.99, max(0, (1500 - y) / 20))
    a, b = int(j), int(i)
    u, v, h = j - a, i - b, canal._ground
    return float((h[b, a] * (1 - u) + h[b, a + 1] * u) * (1 - v) + (h[b + 1, a] * (1 - u) + h[b + 1, a + 1] * u) * v)


def scene(inclusive):
    # Where the map is: ORIGIN of TownBuilder and the place of the plant in it.
    at = CFrame(0, 24, 2500) * CFrame.Angles(0, math.pi / 2, 0) * CFrame(300, 0, -900)
    x0, y0, x1, y1 = land.EVERYTHING
    corners = np.array([(at * Vector3(x, 0, -y)).v for x in (x0 - 240, x1 + 240) for y in (y0 - 540, y1 + 240)])
    low, high = np.floor(corners.min(0) / 4).astype(int), np.ceil(corners.max(0) / 4).astype(int)
    low[1], high[1] = -20, 50
    terrain = engine.Terrain(low, tuple(high - low), inclusive)
    cx, cz = np.meshgrid(np.arange(low[0], high[0]) * 4 + 2.0, np.arange(low[2], high[2]) * 4 + 2.0, indexing="ij")
    local = np.einsum("ij,abi->abj", at.r, np.stack([cx - at.p[0], cx * 0, cz - at.p[2]], -1))
    top = np.array([[survey(p[0], -p[2]) for p in row] for row in local])
    middle = (np.arange(low[1], high[1]) + 0.5) * 4 - at.p[1]
    terrain.solid[:] = np.clip((top[:, None, :] - 2 - middle[None, :, None]) / 4 + 0.5, 0, 1)
    terrain.slot[:] = np.where(terrain.solid > 0, 1 + (cx.astype(int) // 64 % 5)[:, None, :], 0)
    w = engine.world(terrain)
    space, storage = w["workspace"], w["game"].FindFirstChild("ServerStorage")
    folder = lambda name, up: Instance("Folder", name, up)
    part = lambda name, up, cf, size: Instance("Part", name, up, CFrame=cf, Size=Vector3(*size))
    map_ = folder("Map", space)
    places = folder("Places", map_)
    sketch, lake = Instance("Model", "PowerPlant", places), Instance("Model", "ToxicLake", places)
    for i in range(6):
        part(f"Sketch{i}", sketch, at * CFrame(i * 20, 5, 0), (10, 10, 10))
    part("ToxicWater", lake, at * CFrame(70, -4.6, 720), (460, 1, 380))
    for i in range(10):
        part("Barrel", lake, at * CFrame(40 + i * 9, -5.4, 700), (2, 3, 2))
    wilds = folder("Wilds", map_)
    rng = np.random.default_rng(4)
    for i in range(1500):
        x, y = rng.uniform(x0 - 230, x1 + 230), rng.uniform(y0 - 500, y1 + 230)
        tile = wilds.FindFirstChild(f"Wilds {int(x // 400)},{int(y // 400)}") or Instance("Model", f"Wilds {int(x // 400)},{int(y // 400)}", wilds)
        part("Tree", tile, at * CFrame(x, survey(x, y), -y), (2, 20, 2))
    return w, at, space, storage, terrain, top, local


def surface(terrain, at):
    n = terrain.solid.shape[1]
    k = n - 1 - (terrain.solid > 0)[:, ::-1].argmax(1)
    value = np.take_along_axis(terrain.solid, k[:, None], 1)[:, 0]
    return (terrain.low[1] + k + 0.5) * 4 + (value - 0.5) * 4 + 2 - at.p[1]


def picture(space, terrain):
    """All that the map has, to compare it later."""
    things = collections.Counter()
    for q in space.below():
        if "CFrame" in q.props:
            things[q.up.name, q.name, tuple(q.props["CFrame"].p.round(3)), q.props.get("Size", Vector3()).v] += 1
        else:
            things[q.up.name if q.up else "", q.name, q.kind] += 1
    return things, terrain.slot.copy(), terrain.solid.copy(), terrain.wet.copy()


def meshes_in(storage, data):
    imported = Instance("Model", "mallas", storage)
    for name, look in data["meshes"].items():
        Instance("MeshPart", name, imported, Size=Vector3(*look["s"]), CFrame=CFrame())
    return imported


def model(store):
    """The box of each piece of the model of Blender: its middle, its turn and its size, as Roblox has them."""
    R = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])
    emit.emit(store, "Central nuclear")
    out = []
    for ob in list(bpy.data.objects):
        if "zone" in ob and ob.type == "MESH":
            v = np.empty(len(ob.data.vertices) * 3)
            ob.data.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            m = np.array(ob.matrix_world)
            scale = np.linalg.norm(m[:3, :3], axis=0)
            low, high = v.min(0), v.max(0)
            middle = m[:3, :3] @ ((low + high) / 2) + m[:3, 3]
            out.append((R @ middle, R @ (m[:3, :3] / scale) @ R.T, abs(R @ ((high - low) * scale))))
    return out


def run(inclusive, reference):
    print("\n--- the last cell of CopyRegion", "counts" if inclusive else "does not count")
    w, at, space, storage, terrain, top, local = scene(inclusive)
    module = engine.read(os.path.join(OUT, "NuclearPlant.rbxmx"), storage)
    text = "".join(q.props["Value"] for q in sorted(module.FindFirstChild("Data").kids.values(), key=lambda q: q.name))
    data = json.loads(text)
    before, top = picture(space, terrain), surface(terrain, at)
    plant = w["require"](module)
    call = lambda name, *a: plant.get(name)(*a)

    check(call("check") is False, "check() says that the meshes are missing")
    try:
        call("build")
        check(False, "build() stops without the meshes")
    except luau_error as e:
        check("meshes are not in the place" in str(e), f"build() stops without the meshes: {e}")
    check(picture(space, terrain)[0] == before[0] and not terrain.written and not storage.FindFirstChild("NuclearPlantOriginal"), "and the map is not touched")
    imported = meshes_in(storage, data)
    check(call("check") is True, "check() with the meshes")
    t = time.time()
    built = call("build")
    print(f"     build() in {time.time() - t:.0f} s of simulation, {terrain.written} tiles of ground")
    here = built.attributes["Origin"]
    check(np.abs(here.p - at.p).max() < 0.01 and np.abs(here.r - at.r).max() < 1e-6, "the plant is where the map has it, turned as the map")

    parts = [q for q in built.below() if q.kind == "MeshPart"]
    check(len(parts) == len(reference), f"{len(parts)} drawn parts, and {len(reference)} in the model")
    grid = collections.defaultdict(list)
    for q in parts:
        cf = at.ToObjectSpace(q.props["CFrame"])
        grid[tuple(np.floor(cf.p).astype(int))].append((cf.p, cf.r, np.array(q.props["Size"].v)))
    far = lost = 0
    for c, r, s in reference:
        cell = np.floor(c).astype(int)
        some = [q for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) for q in grid.get((cell[0] + a, cell[1] + b, cell[2] + d), ())]
        best = min((max(np.abs(q[0] - c).max(), np.abs(q[2] - np.maximum(s, 0.02)).max(), np.abs(q[1] - r).max() * max(s) / 2) for q in some), default=9.0)
        far = max(far, best if best < 0.05 else 0)
        lost += best >= 0.05
    check(not lost, f"each part is in its place, with its turn and its size: {lost} are not, and the worst of the rest is {far:.4f} studs away")

    solids = [q for q in built.below() if q.name == "Solid"]
    lights = [q for q in built.below() if q.kind == "PointLight"]
    prompts = [q for q in built.below() if q.kind == "ProximityPrompt"]
    clouds = [q for q in built.below() if q.kind == "ParticleEmitter"]
    print("    ", len(solids), "collisions", len(lights), "lights", len(prompts), "prompts", len(clouds), "emitters", sum(1 for _ in built.below()), "instances,", sum(q.props.get("CastShadow", False) for q in parts), "parts with shadow")
    check(all(q.props["Anchored"] for q in built.below() if "Anchored" in q.props), "all is anchored")
    check(all(q.props.get("Material") for q in parts), "all have a material")

    # The ground, with the surface read as Roblox draws it.
    now = surface(terrain, at)
    x0, y0, x1, y1 = land.EVERYTHING
    X, Y = local[..., 0], -local[..., 2]
    inside = (X > x0 + 8) & (X < x1 - 8) & (Y > y0 + 8) & (Y < y1 - 8)
    print(f"     under the plant the ground goes from {now[inside].min():.1f} to {now[inside].max():.1f}")
    check(now[inside].max() < -0.2, "no ground comes out inside the plant")
    out = (X < x0 - 110) | (X > x1 + 110) | (Y > y1 + 110) | (Y < y0 - 420)
    off = out & (np.abs(now - top) >= 0.01)
    if off.any():
        print("     it changed in", off.sum(), "places, by", np.abs(now - top)[off].max(), "X", X[off].min(), X[off].max(), "Y", Y[off].min(), Y[off].max())
    check(not off.any(), "far from the plant the ground is the same")
    B = basin.get()
    apart, over, n = [], 0, 0
    for a, b in np.argwhere(~inside & (X > x0 - 85) & (X < x1 + 85) & (Y > y0 - 380) & (Y < y1 + 85))[::7]:
        x, y = float(X[a, b]), float(Y[a, b])
        if x0 - 8 < x < x1 + 8 and y0 - 8 < y < y1 + 8:
            continue
        want = canal.ground(x, y)
        n += 1
        low = B.under(x, y) if basin.inside(x, y) else 0
        apart.append(now[a, b] - (want - low))
        if low and now[a, b] > want + 0.05:
            over += 1
    apart = np.abs(apart)
    print(f"     around it, {n} places against canal.ground(): half within {np.median(apart):.2f}, 95 of 100 within {np.percentile(apart, 95):.2f}, worst {apart.max():.2f}")
    check(np.percentile(apart, 95) < 1.0, "the ground around it is that of the model")
    check(over < 0.01 * n, f"the ground comes out of the shore of the lake in {over} places")

    keep = storage.FindFirstChild("NuclearPlantOriginal")
    places = space.FindFirstChild("Map").FindFirstChild("Places")
    left = [q for q in space.FindFirstChild("Map").FindFirstChild("Wilds").below() if q.name == "Tree"]
    q = [at.ToObjectSpace(t.props["CFrame"]).p for t in left]
    check(not any(x0 < p[0] < x1 and y0 < -p[2] < y1 for p in q), f"no tree of the map is left inside: {1500 - len(left)} kept, {len(left)} stay")
    check(not places.FindFirstChild("PowerPlant").kids and [k.name for k in places.FindFirstChild("ToxicLake").kids.values()] == ["ToxicWater"], "the sketch is kept, and ToxicWater stays")

    # The doors: the script runs, and each group closes and opens.
    script = built.FindFirstChild("NuclearPlantDoors")
    check(script.props["Disabled"] is False, "the script of the doors is on")
    luau.load(script.props["Source"], "NuclearPlantDoors", {**w, "script": script})
    leaves = [q for q in built.FindFirstChild("Doors").kids.values() if q.kind == "Model"]
    spot = lambda leaf: leaf.GetPivot()
    start = [spot(q) for q in leaves]
    were = [q.attributes["IsOpen"] for q in leaves]
    move = built.FindFirstChild("Doors").FindFirstChild("Move")
    for group in sorted({q.attributes["Group"] for q in leaves}):
        move.Fire(group, False)
    check(all(np.abs(spot(q).p - q.attributes["Closed"].p).max() < 1e-6 and np.abs(spot(q).r - q.attributes["Closed"].r).max() < 1e-6 for q in leaves), f"the {len(leaves)} leaves close")
    asked = 0
    for ask in prompts:
        ask.events["Triggered"].fire(None)
        asked += 1
    locked = [q for q in leaves if q.attributes.get("Locked")]
    check(all(q.attributes["IsOpen"] != bool(q.attributes.get("Locked")) for q in leaves), f"and with their {asked} prompts, they open, but for the {len(locked)} that are locked")
    move.Fire(locked[0].attributes["Group"], True)
    check(locked[0].attributes["IsOpen"], "that the game can open")
    check(all(np.abs(spot(q).p - s.p).max() < 1e-6 and np.abs(spot(q).r - s.r).max() < 1e-6 for q, s, o in zip(leaves, start, were) if o), f"to where the model has them ({were.count(False)} are shut in it)")

    props = Instance("Folder", "InteractiveProps", storage)
    for name in ("Locker", "ToolChest", "SupplyCrate", "WoodCrate", "AmmoCan", "MedCabinet", "Desk"):
        one = Instance("Model", name, props)
        Instance("Part", "Body", one, CFrame=CFrame(5, 5, 5), Size=Vector3(3, 6, 2))
    count = call("containers", props)
    kinds = collections.Counter(m.get("prop") for m in data["marks"] if m["n"] == "Container")
    print("     containers() changed", count, "of", sum(kinds.values()), dict(kinds))
    check(count > 0, "containers() puts those with loot")
    try:
        call("build")
        check(False, "build() twice stops")
    except luau_error:
        check(True, "build() twice stops")

    call("restore")
    after = picture(space, terrain)
    check(after[0] == before[0], "restore(): each thing of the map is back in its place")
    check(all((a == b).all() for a, b in zip(after[1:], before[1:])), "restore(): the ground is the same, cell by cell")
    check(not storage.FindFirstChild("NuclearPlantOriginal") and not space.FindFirstChild("NuclearPlant"), "restore(): nothing is left")
    call("restore")
    check(True, "restore() twice does nothing")

    # If something fails halfway, the map comes back.
    paste, terrain.WriteVoxelChannels = terrain.WriteVoxelChannels, None
    turns = [0]

    def broken(*a):
        turns[0] += 1
        if turns[0] > 20:
            raise luau_error("made to fail")
        paste(*a)

    terrain.WriteVoxelChannels = broken
    try:
        call("build")
        check(False, "a failure halfway is said")
    except luau_error as e:
        check("The map is as it was" in str(e), f"a failure halfway is said: {e}")
    after = picture(space, terrain)
    check(after[0] == before[0] and all((a == b).all() for a, b in zip(after[1:], before[1:])), "and the map is as it was")
    return data


import luau

luau_error = luau.LuaError
store = kit.Store()
base.library(store)
build.build(kit.Kit(store, "Planta"))
reference = model(store)
run(1, reference)
run(0, reference)
print("\nWRONG", len(bad), *bad, sep="\n  ")
