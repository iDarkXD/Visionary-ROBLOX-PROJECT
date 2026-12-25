"""The volumes of the plan, to judge its sizes: massing.py <picture.jpg> [samples]. Not the model of the plant."""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

import plan

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
made = {}


def paint(name, color, rough=0.85, glow=0):
    if name not in made:
        m = made[name] = bpy.data.materials.new(name)
        m.use_nodes = True
        s = m.node_tree.nodes["Principled BSDF"]
        s.inputs["Base Color"].default_value = (*[(c / 255) ** 2.2 for c in color], 1)
        s.inputs["Roughness"].default_value = rough
        if glow:
            s.inputs["Emission Color"].default_value = s.inputs["Base Color"].default_value
            s.inputs["Emission Strength"].default_value = glow
    return made[name]


def mesh(points, faces, mat):
    m = bpy.data.meshes.new("m")
    m.from_pydata([tuple(p) for p in points], [], faces)
    m.materials.append(mat)
    o = bpy.data.objects.new("o", m)
    scene.collection.objects.link(o)
    return o


def box(mat, x0, y0, z0, x1, y1, z1, tilt=None):
    p = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    if tilt:
        c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, z0))
        from mathutils import Euler

        e = Euler([math.radians(a) for a in tilt]).to_matrix()
        p = [tuple(e @ (Vector(q) - c) + c) for q in p]
    return mesh(p, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)


def lathe(mat, x, y, profile, sides=72, cut=None, smooth=True):
    pts = [(x + math.cos(2 * math.pi * i / sides) * r, y + math.sin(2 * math.pi * i / sides) * r, z) for r, z in profile for i in range(sides)]
    faces = []
    for k in range(len(profile) - 1):
        for i in range(sides):
            if cut and profile[k + 1][1] > cut(2 * math.pi * (i + 0.5) / sides):
                continue
            j = (i + 1) % sides
            faces.append((k * sides + i, k * sides + j, (k + 1) * sides + j, (k + 1) * sides + i))
    o = mesh(pts, faces, mat)
    if smooth:
        o.data.shade_smooth()
    return o


rng = np.random.default_rng(4)
concrete, light, dark = paint("concrete", (150, 146, 136)), paint("light", (178, 172, 158)), paint("dark", (74, 72, 70))
burnt, rust, asphalt = paint("burnt", (52, 47, 44)), paint("rust", (112, 66, 42)), paint("asphalt", (62, 62, 64))
teal, glass, red, white = paint("teal", (78, 116, 122)), paint("glass", (60, 84, 96), 0.15), paint("red", (164, 48, 38)), paint("white", (214, 210, 200))
steel, yellow = paint("steel", (120, 124, 126), 0.5), paint("yellow", (200, 160, 40))
mesh([(-6000, -6000, -0.6), (6000, -6000, -0.6), (6000, 6000, -0.6), (-6000, 6000, -0.6)], [(0, 1, 2, 3)], paint("land", (104, 98, 72)))
x0, y0, x1, y1 = plan.FENCE
box(paint("yard", (122, 118, 106)), x0, y0, -0.5, x1, y1, 0)
x, y, r = plan.LAKE
toxic = paint("toxic", (110, 170, 34), 0.1, 0.15)
lathe(toxic, x, y, [(0.1, -0.3), (r, -0.3)], smooth=False)
for a, b in zip(plan.CANAL, plan.CANAL[1:]):
    n = np.array([b[1] - a[1], a[0] - b[0]], float)
    n *= 17 / np.linalg.norm(n)
    mesh([(a[0] - n[0], a[1] - n[1], 0.1), (a[0] + n[0], a[1] + n[1], 0.1), (b[0] + n[0], b[1] + n[1], 0.1), (b[0] - n[0], b[1] - n[1], 0.1)], [(0, 1, 2, 3)], toxic)
for road in plan.ROADS:
    for (ax, ay), (bx, by) in zip(road, road[1:]):
        r = plan.ROAD / 2
        box(asphalt, min(ax, bx) - r, min(ay, by) - r, 0, max(ax, bx) + r, max(ay, by) + r, 0.3)


def fence(rect, mat, high, gaps):
    a, b, c, e = rect
    for (px, py), (qx, qy) in (((a, b), (c, b)), ((c, b), (c, e)), ((c, e), (a, e)), ((a, e), (a, b))):
        n = round(math.dist((px, py), (qx, qy)) / 20)
        for i in range(n):
            u, v = i / n, (i + 1) / n
            mx, my = px + (qx - px) * (u + v) / 2, py + (qy - py) * (u + v) / 2
            if any(math.dist((mx, my), g) < 24 for g in gaps):
                continue
            s, t = (px + (qx - px) * u, py + (qy - py) * u), (px + (qx - px) * v, py + (qy - py) * v)
            box(mat, min(s[0], t[0]) - 0.4, min(s[1], t[1]) - 0.4, 0, max(s[0], t[0]) + 0.4, max(s[1], t[1]) + 0.4, high)


gaps = [*plan.GATES.values(), *plan.OPENINGS, plan.WASH_GATE]
fence(plan.FENCE, steel, 13, gaps)
fence((x0 + 14, y0 + 14, x1 - 14, y1 - 14), steel, 11, [(g[0] + (14 if g[0] < -800 else 0), g[1] + (14 if g[1] < -400 else 0)) for g in gaps])
fence(plan.EXCLUSION, yellow, 11, gaps)
for tx in (x0, (x0 + x1) / 2, x1):
    for ty in (y0, (y0 + y1) / 2, y1):
        if (tx, ty) != ((x0 + x1) / 2, (y0 + y1) / 2):
            box(dark, tx - 5, ty - 5, 0, tx + 5, ty + 5, 34)
            box(light, tx - 9, ty - 9, 34, tx + 9, ty + 9, 44)

TOWER = [(125, 24), (112, 60), (98, 110), (86, 165), (79, 215), (77, 245), (79, 280), (84, 320)]
for key, cut in (("tower1", None), ("tower2", lambda a: 95 + 95 * math.sin(a * 0.5 + 0.5) ** 2 + 16 * math.sin(a * 7) + 12 * math.sin(a * 17 + 1))):
    _, _, x, y, *_ = plan.BUILDINGS[key]
    zs = np.linspace(24, 320, 60)
    rs = np.interp(zs, [z for _, z in TOWER], [r for r, _ in TOWER])
    mat = light if not cut else dark
    lathe(mat, x, y, list(zip(rs, zs)), 120, cut)
    lathe(dark, x, y, list(zip(rs - 3, zs)), 120, cut)
    for i in range(48):
        a = 2 * math.pi * i / 48
        o = box(mat, x + 127 * math.cos(a) - 1.6, y + 127 * math.sin(a) - 1.6, 0, x + 127 * math.cos(a) + 1.6, y + 127 * math.sin(a) + 1.6, 26)
_, _, x, y, *_ = plan.BUILDINGS["stack"]
for i in range(10):
    lathe(red if i % 2 else white, x, y, [(12 - i * 0.5, i * 30), (11.5 - i * 0.5, i * 30 + 30)], 32)


def windows(x0, y0, x1, y1, floors, high, base=4):
    for f in range(floors):
        z = f * high + base + 3
        for a, b, c, e in ((x0 - 0.5, y0 + 6, x0, y1 - 6), (x1, y0 + 6, x1 + 0.5, y1 - 6), (x0 + 6, y0 - 0.5, x1 - 6, y0), (x0 + 6, y1, x1 - 6, y1 + 0.5)):
            box(glass, a, b, z, c, e, z + 6)


a, b, c, e = plan.rect("main")
box(light, a, b, 0, c, e, 89)
windows(a, b, c, e, 5, 17)
box(teal, a - 1, b - 1, 85, c + 1, e + 1, 92)
box(teal, a + 40, b + 40, 92, c - 90, e - 40, 112)
box(glass, a - 14, b + 30, 72, a, e - 30, 84)  # The window of the command room, to both reactors.
box(concrete, 440, b - 26, 14, 500, b, 17)
a, b, c, e = plan.rect("reactor1")
box(concrete, a, b, 0, c, e, 52)
lathe(light, (a + c) / 2, (b + e) / 2, [(66, 52), (66, 66), (60, 82), (46, 96), (26, 104), (0.1, 107)], 64)
box(teal, a - 1, b - 1, 46, c + 1, e + 1, 53)
(ax, ay), (cx, cy), z = plan.BRIDGE
box(steel, ax, ay - 8, z, cx, ay + 8, z + 15)
a, b, c, e = plan.rect("reactor2")
for i in range(8):
    for j in range(8):
        if (i in (0, 7) or j in (0, 7)) and rng.random() < 0.9:
            px, py = a + i * (c - a) / 8, b + j * (e - b) / 8
            box(burnt, px, py, 0, px + 21, py + 21, rng.uniform(10, 70) * (0.4 + 0.6 * (j + 1) / 8))
lathe(paint("core", (255, 96, 30), 0.5, 6), (a + c) / 2, (b + e) / 2, [(0.1, 3), (22, 3)], smooth=False)
for _ in range(420):
    t, r = rng.uniform(0, 6.283), 60 + abs(rng.normal(0, 85))
    px, py, s = -330 + r * math.cos(t), 130 + r * math.sin(t), rng.uniform(2, 9)
    if not (a + 25 < px < c - 25 and b + 25 < py < e - 25):
        box([burnt, dark, concrete][rng.integers(3)], px - s, py - s * 0.6, -1, px + s, py + s * 0.6, s * 0.9, [rng.uniform(-30, 30) for _ in range(3)])
a, b, c, e = plan.rect("turbines2")
for i in range(9):
    py = b + i * (e - b) / 8
    for px in (a, c):
        box(rust, px - 2, py - 2, 0, px + 2, py + 2, 58 if i < 4 or px == a else rng.uniform(12, 40))
    if i < 5:
        box(rust, a, py - 1.5, 56, c, py + 1.5, 60)
box(burnt, a - 1, b, 0, a + 1, e, 34)
box(rust, a, b, 60, c, b + 84, 62)
for i in range(3):
    lathe(burnt, a + 45, b + 40 + i * 70, [(16, 0), (16, 14), (9, 20), (0.1, 21)], 24)
for key, mat, roof in (("control", light, yellow), ("medical", white, red), ("fire", red, dark), ("fuel", concrete, dark), ("workshop", teal, steel), ("pumps", concrete, steel), ("gatehouse", light, teal)):
    a, b, c, e = plan.rect(key)
    z = plan.BUILDINGS[key][6]
    box(mat, a, b, 0, c, e, z)
    box(roof, a - 1, b - 1, z, c + 1, e + 1, z + 2)
    windows(a, b, c, e, max(1, int(z // 16)), 16, 2)
a, b, c, e = plan.rect("substation")
for i in range(6):
    for j in range(4):
        px, py = a + 25 + i * 46, b + 25 + j * 56
        box(steel, px - 1, py - 1, 0, px + 1, py + 1, 36)
        box(steel, px - 1, py - 14, 34, px + 1, py + 14, 36)
        if j % 2:
            box(concrete, px - 8, py - 20, 0, px + 8, py - 6, 14)
for i in range(4):
    lathe(steel, 470 + i * 60, 665, [(26, 0), (26, 30), (0.1, 36)], 32)
a, b, c, e = plan.rect("waste")
for i in range(12):
    for j in range(7):
        lathe(yellow, a + 14 + i * 12, b + 16 + j * 14, [(4, 0), (4, 10), (0.1, 10)], 12)
a, b, c, e = plan.rect("camp")
box(dark, a + 15, b + 80, 0, c - 60, e - 15, 24)
for i in range(7):
    px, py = a + 25 + (i % 4) * 40, b + 20 + (i // 4) * 34
    box([paint("tent", (92, 98, 70)), rust][i % 2], px - 10, py - 8, 0, px + 10, py + 8, 10)
for key, n, rows, chance, high in (("parking", 20, 4, 0.55, 5), ("visitors", 13, 3, 0.4, 5), ("graveyard", 9, 5, 0.85, 9)):
    a, b, c, e = plan.rect(key)
    box(asphalt, a, b, 0, c, e, 0.25)
    for i in range(n):
        for j in range(rows):
            if rng.random() < chance:
                px, py = a + (i + 0.5) * (c - a) / n, b + (j + 0.5) * (e - b) / rows
                w = 3.4 if high == 5 else 5
                box([white, red, teal, rust, dark][rng.integers(5)] if high == 5 else [rust, paint("army", (84, 90, 62))][rng.integers(2)], px - w, py - 8, 0.4, px + w, py + 8, high)

world = scene.world = bpy.data.worlds.new("w")
world.use_nodes = True
back = world.node_tree.nodes["Background"]
back.inputs[0].default_value, back.inputs[1].default_value = (0.62, 0.68, 0.74, 1), 0.75
sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
sun.data.energy, sun.data.angle, sun.data.color = 3.6, 0.02, (1, 0.88, 0.72)
sun.rotation_euler = (math.radians(52), 0, math.radians(-50))
scene.collection.objects.link(sun)
cam = scene.camera = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
scene.collection.objects.link(cam)
cam.data.lens, cam.data.clip_end = 30, 9000
cam.location = (520, -1420, 760)
cam.rotation_euler = (Vector((-20, 150, 20)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.engine = "CYCLES"
scene.cycles.samples = int(sys.argv[2]) if len(sys.argv) > 2 else 48
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.3
scene.render.image_settings.file_format = "JPEG"
scene.render.filepath = sys.argv[1]
bpy.ops.render.render(write_still=True)
