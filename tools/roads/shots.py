"""Builds everything and takes the pictures. SHOTS=a,b: only those. SAVE=file.blend: also saves it, with the ground around the roads."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
import numpy as np

import net as nets
import base
import build
import emit
import kit
import metro
import stage

OUT = os.environ.get("OUT", "C:/Users/gtmur/AppData/Local/Temp/claude/s/117259613842/scratchpad")
N = nets.net()
R = N.roads


def outside(name, eye, target, lens=24, size=900, exposure=0.0):
    """eye and target: (road, s, lat, height) or (x, y, height over the ground)."""
    def point(p):
        if isinstance(p[0], str):
            x, y, z = R[p[0]].at(p[1], p[2])
            return x, y, max(z + p[3], stage.height(x, y) + 5 if abs(p[2]) > R[p[0]].half else -1e9)
        return p[0], p[1], stage.height(p[0], p[1]) + p[2]
    a, b = point(eye), point(target)
    stage.ground(b[0], b[1], size)
    emit.shoot(f"{OUT}/{name}.jpg", a, b, lens, exposure=exposure)


def lot(name, stop, eye, target, lens=22, inside=False):
    v = N.data["lots"][stop]
    t = nets.pad_turn(v)
    c, q = math.cos(t), math.sin(t)
    p = lambda a: (v["at"][0] + a[0] * c - a[1] * q, -v["at"][1] + a[0] * q + a[1] * c, v["height"] + a[2])
    stage.ground(v["at"][0], -v["at"][1], 800)
    lamps = [glow(p((eye[0], eye[1], eye[2] + 1.6)), 2600), glow(p((target[0], target[1], eye[2] + 2)), 2600)] if inside else []
    emit.shoot(f"{OUT}/{name}.jpg", p(eye), p(target), lens, exposure=0.7 if inside else 0)
    for o in lamps:
        bpy.data.objects.remove(o)


def glow(at, power, color=(1, 0.93, 0.8)):
    d = bpy.data.lights.new("Linterna", "POINT")
    d.energy, d.color, d.shadow_soft_size = power, color, 0.6
    o = bpy.data.objects.new("Linterna", d)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    return o


def under(name, eye, target, lens=20, frame=None, power=6500, exposure=1.0):
    """In the metro: eye and target are (s, lat, height over the rail), or in the frame that is given. One carries a lamp."""
    if frame is not None:
        p = lambda a: tuple(frame.m[:3, :3] @ np.array(a, float) + frame.m[:3, 3])
    else:
        p = lambda a: tuple(metro.line().at(a[0], a[1]) + (0, 0, a[2]))
    a, b = p(eye), p(target)
    lamps = [glow((a[0], a[1], a[2] + 1.5), power * 0.6), glow((b[0], b[1], b[2] + 5), power)]
    others = [c for c in [*emit.collection("Red vial").children, emit.collection("Terreno de muestra")] if not c.name.startswith(("Metro", "Estacion"))]
    for c in others:  # Nothing of outside is seen from there, and it takes long.
        c.hide_render = True
    emit.shoot(f"{OUT}/{name}.jpg", a, b, lens, exposure=exposure)
    for c in others:
        c.hide_render = False
    for o in lamps:
        bpy.data.objects.remove(o)


F = lambda s: metro.frame(kit.Kit(kit.Store(), "x"), s, 0, 0, True)
VIEWS = {
    "road_jam": lambda n: outside(n, ("A1", 250, 6, 24), ("A1", 420, 14, 4)),
    "road_under": lambda n: outside(n, ("R7", 2150, 10, 10), ("R7", 2300, 0, 8)),
    "road_under_high": lambda n: outside(n, ("R7", 2060, -110, 60), ("R7", 2290, 0, 14)),
    "road_convoy": lambda n: outside(n, ("A2", 330, 4, 26), ("A2", 520, -10, 4)),
    "road_plant": lambda n: outside(n, ("R1", 250, -13, 13), ("R1", 400, 4, 4)),
    "road_lorry": lambda n: outside(n, ("A1", 3030, 2, 22), ("A1", 3160, 14, 6)),
    "road_tunnel": lambda n: outside(n, ("A1", 5270, 26, 11), ("A1", 5376, 10, 10)),
    "road_ridge": lambda n: outside(n, ("A1", 6000, 90, 60), ("A1", 6350, 0, 0), size=1200),
    "road_snow": lambda n: outside(n, ("R12", 1180, 4, 14), ("R12", 1300, 0, 4)),
    "road_canyon": lambda n: outside(n, ("R14", 1780, 4, 12), ("R14", 1900, 0, 6)),
    "road_forest": lambda n: outside(n, ("R16", 2170, 13, 14), ("R16", 2300, -4, 4)),
    "road_diamond": lambda n: outside(n, ("R6", 120, -150, 80), ("R6", 370, 0, 6), size=1300),
    "road_circle": lambda n: outside(n, (-1700 + 170, 150 - 240, 60), (-1700, 150, 6), size=1200),
    "city_east": lambda n: outside(n, (-1870, 60, 40), (-1990, 156, -4)),
    "city_east_low": lambda n: outside(n, ("A1b", 440, -10, 9), ("A1b", 375, 0, 3)),
    "city_ramp": lambda n: outside(n, (-1960, 250, 60), (-2060, 425, 0)),
    "city_ramp_low": lambda n: outside(n, (-2150, 380, 14), (-2060, 430, 4)),
    "city_ramp_top": lambda n: outside(n, ("A1a", 90, -26, 12), ("A1a", 260, 0, 0), size=1200),
    "city_north": lambda n: outside(n, ("R3", 560, 60, 34), ("R3", 420, 0, 0)),
    "city_south": lambda n: outside(n, ("R23", 640, -70, 46), ("R23", 780, 30, 0)),
    "city_stop": lambda n: outside(n, ("R23", 960, -40, 34), ("R23", 800, 40, 4)),
    "city_bridge": lambda n: outside(n, ("R25", 690, 90, 34), ("R25", 830, 0, 0)),
    "city_bridge_low": lambda n: outside(n, ("R25", 676, 0, 9), ("R25", 800, 0, 2)),
    "vegas_west": lambda n: outside(n, ("A1", 7010, 30, 34), ("A1", 7230, 0, 8)),
    "vegas_west_low": lambda n: outside(n, ("A1", 7206, 14, 9), (4300, -3360, 8)),
    "vegas_north": lambda n: outside(n, ("R14", 3230, 40, 26), ("R14", 3376, 0, 6)),
    "vegas_metro": lambda n: under(n, (7655, 9, 9), (7735, 9, 8), 18),
    "vegas_south": lambda n: outside(n, (4000, -4330, 420), (4850, -3600, 130), size=2600),
    "vegas_east": lambda n: outside(n, (5850, -4250, 330), (4800, -3500, 0), size=2600),
    "vegas_gap": lambda n: outside(n, ("A1", 6560, 150, 75), ("A1", 6900, -60, 0), size=1800),  # The motorway beside the wall of the west
    "vegas_field": lambda n: outside(n, (3560, -2700, 330), (3030, -3200, 60), 20, size=2600, exposure=0.7),  # and with the bridge and the airfield.
    "city_metro_door": lambda n: outside(n, tuple((F(618).m @ np.array([22, -44, 54, 1.0]))[:3]), tuple((F(618).m @ np.array([44, -8, 50, 1.0]))[:3])),
    "city_metro": lambda n: outside(n, (-2180 + 60, -909 + 40, 24), (-2180, -909, 4)),
    "city_metro_in": lambda n: under(n, (36, -8.5, 8), (50, 5, 9), 15, F(618), power=1500),
    "road_stub": lambda n: outside(n, (-3688 - 210, 601.5 - 150, 26), (-3688 - 40, 601.5, 16)),
    "span_viaduct": lambda n: outside(n, ("R23", 3000, 260, 50), ("R23", 3210, 0, -20), 24, 1200),
    "span_viaduct2": lambda n: outside(n, ("R21", 1050, -300, 70), ("R21", 1350, 0, -30), 24, 1200),
    "span_viaduct3": lambda n: outside(n, ("R21", 1100, -3, 9), ("R21", 1240, 0, 4), 24, 1200),
    "span_arch": lambda n: outside(n, ("R6", 1560, 110, 22), ("R6", 1650, 0, -2)),
    "span_truss": lambda n: outside(n, ("R5", 1110, 6, 10), ("R5", 1236, 0, 8)),
    "span_bailey": lambda n: outside(n, ("R25", 740, 46, 20), ("R25", 840, 0, 3)),
    "span_a1a": lambda n: outside(n, (-2368 + 330, 601.5 - 210, 40), (-2368 + 130, 601.5 - 40, 10)),
    "stop_gas": lambda n: lot(n, "Gasolinera de la Autopista", (66, -112, 32), (-6, 6, 4)),
    "stop_shop": lambda n: lot(n, "Gasolinera de la Autopista", (-2, 19, 7), (-40, 38, 3), 17, True),
    "stop_motel": lambda n: lot(n, "Motel del Desierto", (52, -88, 34), (-10, 14, 2)),
    "stop_room": lambda n: lot(n, "Motel del Desierto", (-34, 32, 7), (-46, 44, 2), 16, True),
    "stop_diner": lambda n: lot(n, "Restaurante de Carretera", (-46, -74, 20), (4, 8, 5)),
    "stop_diner_in": lambda n: lot(n, "Restaurante de Carretera", (-14, 3, 7), (22, 15, 3), 17, True),
    "stop_rest": lambda n: lot(n, "Área de descanso", (-60, -72, 24), (0, 16, 3)),
    "stop_jungle": lambda n: lot(n, "Gasolinera de la Jungla", (-10, -72, 22), (2, 6, 6)),
    "stop_control": lambda n: lot(n, "Control de la Milicia", (52, -84, 26), (0, -8, 6)),
    "stop_plough": lambda n: lot(n, "Depósito de Quitanieves", (8, -72, 22), (4, 10, 6)),
    "stop_trucks": lambda n: lot(n, "Parada de Camiones", (30, -96, 30), (-4, 4, 6)),
    "stop_trucks_in": lambda n: lot(n, "Parada de Camiones", (-32, 20, 7), (-58, 38, 3), 17, True),
    "metro_train": lambda n: under(n, (940, -6, 8), (1040, 5, 6)),
    "metro_car": lambda n: under(n, (1012, 9.5, 8.6), (1060, 9.5, 6.4), 17, power=2200),
    "metro_flood": lambda n: under(n, (1960, 12, 8), (2060, -4, 3)),
    "metro_fall": lambda n: under(n, (2560, 15, 9), (2620, -6, 9)),
    "metro_station": lambda n: under(n, (30, -14, 12), (46, 60, 8), 17, F(3195)),
    "metro_camp": lambda n: under(n, (19, -34, 13), (37, -100, 4), 18, F(3195)),
    "metro_hall": lambda n: under(n, (98, -28, 34), (134, 16, 29.5), 15, F(3195)),
    "metro_crash": lambda n: under(n, (4040, 13, 9), (4090, -10, 6)),
    "metro_closed": lambda n: under(n, (5372, -9, 8), (5426, 3, 6)),
    "metro_rock": lambda n: under(n, (5700, -7, 8), (5800, 2, 7)),
    "metro_street": lambda n: outside(n, tuple(np.array(F(3195).m[:3, :3] @ (226, -40, 0) + F(3195).m[:3, 3])[:2]) + (11,), tuple(np.array(F(3195).m[:3, :3] @ (180, 0, 0) + F(3195).m[:3, 3])[:2]) + (7,)),
}


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    store = kit.Store()
    k = kit.Kit(store, "x")
    base.library(store)
    build.build(k)
    print(emit.emit(store, "Red vial"))
    for m in [m for m in bpy.data.meshes if not m.users]:
        bpy.data.meshes.remove(m)
    emit.setup(int(os.environ.get("W", 1280)), int(os.environ.get("H", 720)), int(os.environ.get("SAMPLES", 16)))
    stage.day()
    emit.add_lights(store)
    ask = os.environ.get("SHOTS", "all")
    for name in VIEWS if ask == "all" else [n for n in ask.split(",") if n]:
        VIEWS[name](name)
    if os.environ.get("SAVE"):
        save(store, os.environ["SAVE"])


def save(store, path):
    import json

    where = emit.collection("Terreno de muestra")
    for ob in list(where.objects):
        bpy.data.objects.remove(ob)
    stage.whole(16.0)
    marks = emit.collection("Marcas")
    for zone, name, m, data in store.marks:
        ob = bpy.data.objects.new(name, None)
        ob.matrix_world = emit.matrix(m)
        ob.empty_display_size = 3
        ob["zone"] = zone
        ob["data"] = json.dumps(data, default=float)
        marks.objects.link(ob)
    solid = [[z, *np.round(p, 2).tolist(), *np.round(np.array(m), 4).ravel().tolist(), *np.round(np.array(s, float), 2).tolist()] for z, p, m, s in emit.every_collider(store)]
    with open(os.path.join(os.path.dirname(path), "choques.json"), "w", encoding="utf-8") as f:
        json.dump({"about": "boxes that stop who walks or drives, in Blender's space: zone, middle (3), turn (9, by rows), size (3)", "boxes": solid}, f, separators=(",", ":"))
    for group in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.images):  # What was loaded and is nowhere, with its textures.
        for one in [b for b in group if b.users == 0]:
            group.remove(one)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)


main()
