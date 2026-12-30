"""Leaves the folder of the uploader of the map ready to open: preparar.py original folder base central bunker piezas pueblo mesas zombis mutaciones images places

original: the uploader that already works, only read: its fbx.py, its catalogue and the ids of what it uploaded.
Each file goes as it will be sent: the .fbx straight, with no pictures nor names of materials, and the pictures with their colour.
So the uploader only has to send bytes, and their crc says what is already up."""

import io
import json
import math
import os
import re
import shutil
import struct
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zlib
from xml.sax.saxutils import escape

from PIL import Image, ImageChops

# Studio joins the images of each material in a "TexturePack" of its own, and those of these came out broken in Roblox: they are seen plain, and
# asking again gives the same pack. With another flat tone of metal it is another pack. The stone gets a metal of zero, that changes nothing.
METAL = {"MallaCentral_Negra_0": "75", "MallaCentral_Natural_0": "75", "RejillaCentral_Negra_0": "92", "RejillaCentral_Galvanizada_0": "92", "Piedra_Gris_0": "00"}

HERE = os.path.dirname(os.path.abspath(__file__))
ORIGINAL, OUT, BASE, CENTRAL, BUNKER, PROPS, TOWN, TABLES, ZOMBIES, MUTANTS, PICTURES, PLACES = sys.argv[1:13]
sys.dont_write_bytecode = True
sys.path.insert(0, ORIGINAL)
import fbx

fbx.MAXIMO = 2000.0  # Two pieces of the plant have 1,065 and 1,054 studs, and Roblox takes up to 2,048.
LOTS = {"pueblo": "Pueblo", "mesas": "Mesas del pueblo", "piezas": "Piezas sueltas", "base": "Base militar", "central": "Central nuclear", "bunker": "Búnker", "campamento": "Campamento", "cantera": "Cantera y mina", "coliseo": "Coliseo", "radio": "Torre de radio", "zombis": "Zombis", "mutaciones": "Mutaciones"}
NEW = {"campamento": "camp", "cantera": "quarry", "coliseo": "coliseum", "radio": "radio"}  # What lugares.py wrote for each one.
ROUND = 2  # Of the sample: the first one was approved on 2026-12-26. This is what is new since then: one whole place, and a piece of each other.
SAMPLE = {
    "central/Arreglos_1.fbx", "bunker/Bunker_22.fbx", *("campamento/Campamento_Obra_0%d.fbx" % n for n in range(1, 6)), "campamento/Campamento_Piezas_01.fbx", "campamento/imagenes/campamento_warmap.png",
    "cantera/Cantera_Terreno_03.fbx", "coliseo/Coliseo_Piezas_01.fbx", "radio/Torre_de_radio_Piezas_02.fbx", "radio/imagenes/radio_screen_airdrop.png",
}
WORDS = (("AceroNegro", "AceroOscuro"), ("Negro", "Carbon"), ("Negra", "Carbon"), ("Explosivo", "Hinchado"), ("Espada", "Hoja"), ("Danos", "Desgaste"), ("HQ", "Edificio central"), ("Abandono", "Desorden"), ("Combustible gastado", "Piscina de barras"), ("Left", ""), ("target", "disco de practica"))
ALIAS = {"RejillaCentral": "RejillaMetalica", "MallaCentral": "MallaTitanio"}  # See PLAIN in airbase/mats.py: today both have a flat tone.


def read(path):
    with open(path, "rb") as f:
        return f.read()


def load(path):
    return json.loads(read(path).decode("utf-8"))


def plain(name):
    name = "".join(c for c in unicodedata.normalize("NFD", name) if not unicodedata.combining(c))
    return re.sub(r"[^\w.-]+", "_", name)


def shown(lot, stem):
    """The name that is sent to Roblox."""
    name = stem.replace("_", " ")
    for old, new in WORDS:
        name = name.replace(old, new)
    name = re.sub(r"\s+", " ", name).strip()
    if lot in NEW and name.startswith(lot + " "):
        name = name[len(lot) + 1 :]
    title = plain(LOTS[lot]).replace("_", " ")
    first = title.split()[0]
    if lot == "piezas" or name == first:
        name = name.replace(first, "").strip() or "general"
    return (name if name.startswith(first) else title + " " + name)[:50]


def forget(node):
    """The folders of this PC, that Blender writes in the file."""
    for p in node.props:
        if isinstance(p[1], bytes) and re.search(rb"[A-Za-z]:[\\/]|\.blend\b", p[1]):
            p[1] = b""
    for child in node.hijos:
        forget(child)


def texts(node):
    """What is written in it. Not the numbers: they are compressed, and may say anything."""
    for p in node.props:
        if isinstance(p[1], bytes):
            yield p[1]
    for child in node.hijos:
        yield from texts(child)


def model(data):
    """The .fbx to send, the names of its meshes and their boxes: middle and size, as they are to be in Studio.

    Roblox turns half a turn around Y each model that it takes (measured on 2026-12-26 with those of the sample): here they go turned the
    other way, and arrive straight. And it leaves out the vertices that no face uses: they do not count for the box."""
    data = fbx.enderezar(data)
    version, nodes = fbx.leer(data)
    root = {n.nombre: n for n in nodes}
    for p in root[b"GlobalSettings"].hijo(b"Properties70").hijos:
        if p.props[0][1] in (b"UnitScaleFactor", b"OriginalUnitScaleFactor"):
            p.props[4][1] = 1.0  # As those already uploaded: one unit, one stud.
    for node in nodes:
        if node.nombre != b"Objects":
            forget(node)
    names, n, boxes, who = [], 0, {}, {c.props[1][1]: c.props[2][1] for c in root[b"Connections"].hijos}
    called = {}
    for o in root[b"Objects"].hijos:
        if o.nombre == b"Material":
            n += 1
            o.props[1][1] = b"Material %d" % n + b"\x00\x01Material"
        elif o.nombre == b"Model":
            name = re.sub(rb"\.\d{3}$", b"", o.props[1][1].split(b"\x00")[0])  # Blender numbers those that have the name of another.
            o.props[1][1] = name + b"\x00\x01Model"
            names.append(name.decode("ascii"))
            called[o.props[0][1]] = names[-1]
            assert not any(fbx._p70(o, b"Lcl Translation", (0, 0, 0))[0]), name
        elif o.nombre == b"Geometry":
            v = fbx._numeros(o.hijo(b"Vertices").props[0])
            size = max(max(v[i::3]) - min(v[i::3]) for i in range(3))
            index = fbx._numeros(o.hijo(b"PolygonVertexIndex").props[0])
            corners = tris = 0
            for i in index:
                corners += 1
                if i < 0:
                    tris, corners = tris + corners - 2, 0
            assert size < 2048 and 0 < tris < 20000, (o.props[1][1], size, tris)
            some = {i if i >= 0 else ~i for i in index}
            low, high = [[f(v[3 * i + k] for i in some) for k in range(3)] for f in (min, max)]
            boxes[who[o.props[0][1]]] = [(a + b) / 2 for a, b in zip(low, high)], [b - a for a, b in zip(low, high)], [(max(v[k::3]) + min(v[k::3])) / 2 for k in range(3)]
            half = [(0, -1), (1, 1), (2, -1)]
            fbx._girar(v, half, 1)
            fbx._poner(o.hijo(b"Vertices").props[0], v)
            for layer in o.hijos:
                for kind in (b"Normals", b"Binormals", b"Tangents"):
                    if layer.hijo(kind):
                        a = fbx._numeros(layer.hijo(kind).props[0])
                        fbx._girar(a, half, 1)
                        fbx._poner(layer.hijo(kind).props[0], a)
    assert len(set(names)) == len(names)
    out = fbx.escribir(version, nodes)
    assert not any(re.search(rb"(?i)[a-z]:[\\/]users|\.blend\b|\.png|\.jpg", t) for node in nodes for t in texts(node))
    return out, names, {called[k]: v for k, v in boxes.items()}


def measure(meshes, boxes):
    """Puts right the meshes whose box counted vertices that are not drawn. Gives how many."""
    n = 0
    for name, look in meshes.items():
        middle, size, whole = boxes[name]
        assert max(abs(a - b) for a, b in zip(whole, look["c"])) < 0.02, (name, whole, look["c"])
        if max(abs(a - b) for a, b in zip([*middle, *size], [*look["c"], *look["s"]])) > 0.025:
            look["c"], look["s"], n = [round(q, 4) for q in middle], [round(max(q, 0.02), 4) for q in size], n + 1
    return n


def picture(path):
    """None has pure black nor white. Those with almost no colour take a little: the dark, blue, and the light, cream."""
    data = read(path)
    if not re.search(r"_color\.", path, re.I):
        return data
    with Image.open(io.BytesIO(data)) as im:
        if im.mode != "RGB":
            return data
        kind = im.format
        im = im.copy()
    small = im.resize((64, 64), Image.BOX)
    grey = sum(max(p) - min(p) for p in small.get_flattened_data()) / 4096
    if grey >= 6 or "Pelo" in path:
        return data
    y, cb, cr = im.convert("YCbCr").split()
    curve = lambda dark, middle, light: [round(128 + (dark + (middle - dark) * v / 110 if v < 110 else middle + (light - middle) * min(1, (v - 110) / 90))) for v in range(256)]
    new = Image.merge("YCbCr", (y, ImageChops.add(cb, y.point(curve(5, 4, -7)), 1, -128), ImageChops.add(cr, y.point(curve(-1, -2, 2)), 1, -128))).convert("RGB")
    out = io.BytesIO()
    new.save(out, kind, **({"quality": 92, "subsampling": 0} if kind == "JPEG" else {"optimize": True}))
    print("  teñida", os.path.basename(path), round(grey, 1))
    return out.getvalue()


files, meshes_of, seen = [], {}, {}
folder = os.path.join(OUT, "archivos")


def put(lot, name, data, kind, phase):
    key = lot + ("/imagenes/" if kind == "Image" else "/") + name
    crc = zlib.crc32(data)
    assert len(data) < 19.5e6, (key, len(data))
    assert (crc, len(data)) not in seen, ("repetido", key, seen.get((crc, len(data))))
    seen[crc, len(data)] = key
    path = os.path.join(folder, *key.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    files.append({"k": key, "lote": lot, "tipo": kind, "nombre": shown(lot, os.path.splitext(name)[0]), "crc": crc, "largo": len(data), "fase": phase, "muestra": key in SAMPLE})


def rbxmx(path):
    """The text of the item, with its references renamed, and its data."""
    text = read(path).decode("utf-8")
    tag = os.path.basename(path)[:3]
    parts = [(i.find("Properties/string[@name='Name']").text, i.find("Properties/string[@name='Value']").text) for i in ET.fromstring(text).iter("Item") if i.get("class") == "StringValue"]
    inside = re.sub(r"^\s*<roblox[^>]*>|</roblox>\s*$", "", text).strip()
    return re.sub(r'referent="', 'referent="' + tag, inside), json.loads("".join(v for _, v in sorted(parts)))


def written(text, data):
    """The item with other data, in as many pieces."""
    whole = json.dumps(data, separators=(",", ":"))
    spots = sorted(((re.search(r'<string name="Name">([^<]*)<', i[0])[1], i) for i in re.finditer(r'<Item class="StringValue".*?</Item>', text, re.S)), key=lambda q: q[0])
    size, new = -(-len(whole) // len(spots)), []
    assert size < 199000
    for n, (_, i) in enumerate(spots):
        value = escape(whole[n * size : (n + 1) * size])
        new.append((i.start(), i.end(), re.sub(r'(<(?:string|ProtectedString) name="Value">).*?(</)', lambda m: m[1] + value + m[2], i[0], count=1, flags=re.S)))
    for a, b, item in sorted(new, reverse=True):
        text = text[:a] + item + text[b:]
    return text


def corrected(lot, data):
    """What does not make sense when one walks there, and is put right without touching a mesh."""
    marks = data["marks"]
    if lot == "base":  # The door of the towers of the corners gives onto the wall. Without it a niche is left; one goes in by the walkway.
        blind = [m for m in marks if m["n"] == "Door" and m["z"] == "Muralla" and abs(m["f"][0]) > 570 and abs(m["f"][2]) > 430]
        zone, places = data["zones"]["Muralla"], [m["f"] for m in blind]
        items = [i for i in zone["items"] if i["f"] not in places]
        solid = [s for s in zone["solid"] if not (s[12:15] == [4.88, 8.47, 0.36] and any(math.dist(s[:3], (f[0] + f[3] * 2.5, f[1] + 4.32, f[2] + f[9] * 2.5)) < 0.1 for f in places))]
        assert (len(blind), len(zone["items"]) - len(items), len(zone["solid"]) - len(solid)) == (4, 12, 4)
        zone["items"], zone["solid"] = items, solid
        data["marks"] = [m for m in marks if m not in blind]
    elif lot == "central" and not any(m["n"] == "Ladder" and m["z"] == "Torres de vigilancia" for m in marks):  # Their ladder was only drawn.
        guards = [m["f"] for m in marks if m["n"] == "Guard" and m["z"] == "Torres de vigilancia"]
        assert len(guards) == 8
        for f in guards:  # 6.2 behind the middle, facing out.
            turned = [-f[3], 0.0, -f[5], 0.0, 1.0, 0.0, -f[9], 0.0, -f[11]]
            marks.append({"n": "Ladder", "z": "Torres de vigilancia", "f": [round(f[0] - f[5] * 6.2, 4), 0.0, round(f[2] - f[11] * 6.2, 4), *turned], "height": 30.8, "width": 2.2})


def main():
    for old in (folder, os.path.join(OUT, "studio")):
        if os.path.isdir(old):
            shutil.rmtree(old)
    shutil.copytree(os.path.join(HERE, "subida"), OUT, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "config.json", "*.jsonl", "registro.txt"))
    data_folder = os.path.join(OUT, "studio", "datos")
    os.makedirs(data_folder)
    datos, used, boxes = {}, {}, {}
    for lot, source in (("pueblo", TOWN), ("mesas", TABLES), ("piezas", PROPS), ("base", os.path.join(BASE, "mallas")), ("central", os.path.join(CENTRAL, "mallas")), ("bunker", BUNKER), *((lot, os.path.join(PLACES, place, "mallas")) for lot, place in NEW.items()), ("zombis", ZOMBIES), ("mutaciones", MUTANTS)):
        for name in sorted(os.listdir(source)):
            if name.endswith(".fbx"):
                data, names, its = model(read(os.path.join(source, name)))
                name = plain(name.replace("Bunker_", "Piezas_") if lot == "piezas" else name)
                put(lot, name, data, "Model", 0)
                meshes_of[lot + "/" + name] = names
                boxes.setdefault(lot, {}).update(its)
        print(lot, sum(f["lote"] == lot for f in files), "fbx", flush=True)
        if lot in ("base", "central"):
            module = {"base": os.path.join(BASE, "AirBase.rbxmx"), "central": os.path.join(CENTRAL, "NuclearPlant.rbxmx")}[lot]
            text, datos[lot] = rbxmx(module)
            corrected(lot, datos[lot])
            fixed = measure(datos[lot]["meshes"], boxes[lot])
            with open(os.path.join(data_folder, os.path.basename(module)), "w", encoding="utf-8", newline="\n") as f:
                f.write(written(text, datos[lot]))
            assert rbxmx(f.name)[1] == datos[lot]
            used[lot] = {m["v"] for m in datos[lot]["meshes"].values()}
        elif lot in NEW:
            datos[lot] = load(os.path.join(os.path.dirname(source), lot + ".json"))
            fixed = measure(datos[lot]["meshes"], boxes[lot])
            with open(os.path.join(data_folder, lot + ".json"), "w", encoding="utf-8") as f:
                json.dump(datos[lot], f, separators=(",", ":"))
            used[lot] = {m["v"] for m in datos[lot]["meshes"].values()}
        else:
            datos[lot] = load(os.path.join(source, {"piezas": "bunker", "bunker": "bunker"}.get(lot, lot) + ".json"))
            fixed = measure(datos[lot]["meshes"], boxes[lot])
            with open(os.path.join(data_folder, lot + ".json"), "w", encoding="utf-8") as f:
                json.dump(datos[lot], f, separators=(",", ":"))
            used[lot] = {m["v"] for m in datos[lot].get("looks", ())} if lot in ("piezas", "bunker") else set()
            if lot == "bunker":  # To walk it where the real one is not: see bunker_solids.py.
                shutil.copy(os.path.join(source, "bunker_solidos.json"), data_folder)
        print("  medidas corregidas:", fixed)
        missing = set(datos[lot]["meshes"]) - {n for k, v in meshes_of.items() if k.startswith(lot + "/") for n in v}
        assert not missing, (lot, len(missing))

    # The pictures. The surfaces of the rest of the town and the stages of the mutations are the last ones.
    flats = {}
    looks = datos["pueblo"]["looks"]
    objects = {v for k, l in looks.items() if not re.match("T[A-Z]", k) for v in l.values()}
    for path in sorted(os.scandir(os.path.join(TOWN, "img")), key=lambda e: e.name):
        put("pueblo", path.name, picture(path.path), "Image", 1 if os.path.splitext(path.name)[0] in objects else 2)
    put("mesas", "Mesas_Atlas.png", picture(os.path.join(PICTURES, "Mesas_Atlas.png")), "Image", 1)
    for lot, source in (("base", BASE), ("central", CENTRAL), *((lot, os.path.join(PLACES, place)) for lot, place in NEW.items())):
        for path in sorted(os.scandir(os.path.join(source, "mallas", "imagenes")), key=lambda e: e.name):
            put(lot, path.name, picture(path.path), "Image", 1)
    owners = {}
    for lot in ("zombis", "mutaciones"):
        for creature in datos[lot]["creatures"].values():
            for l in creature["looks"].values():
                for v in l.values():
                    if isinstance(v, str) and not v.startswith("TonoLiso"):
                        owners.setdefault(v, lot)
    for name, lot in sorted(owners.items()):
        put(lot, name + ".png", picture(os.path.join(PICTURES, "criaturas", name + ".png")), "Image", 1 if lot == "zombis" else 2)
    assert SAMPLE == {f["k"] for f in files if f["muestra"]}, SAMPLE - {f["k"] for f in files if f["muestra"]}

    # The materials: their pictures are already in Roblox. Only those that the map uses.
    catalogue, gone = load(os.path.join(ORIGINAL, "catalogo.json")), load(os.path.join(ORIGINAL, "moderacion.json"))["retirados"]
    ids, bad = {}, set()
    with open(os.path.join(ORIGINAL, "subido_grupo_8078665.jsonl"), encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if "id" in d and gone.get(d["k"]) != d["crc"]:
                ids[d["k"]] = d["id"], d["crc"]
            elif "rechazado" in d:
                bad.add(d["k"])
    by_id = {m["id"]: m for m in catalogue["entorno"]["materiales"]}
    materials, outside, reused = {}, set(), set()
    for lot, names in used.items():
        for name in sorted(names - {""}):
            kind, color, level = (name.rsplit("_", 2) + ["", ""])[:3]
            m = by_id.get(ALIAS.get(kind, kind)) if level.isdigit() else None
            if not m:
                outside.add(name)
                continue
            base, ext = "%s/%s/%s" % (m["carpeta"], m["id"], m["id"]), m.get("ext", "png")
            maps = {"ColorMap": "%s_%s_%s_Color.jpg" % (base, color, level), "NormalMap": "%s_%s_Normal.%s" % (base, level, ext), "RoughnessMap": "%s_%s_Roughness.%s" % (base, level, ext)}
            if m["metalico"]:
                maps["MetalnessMap"] = m["metal"][level]
            if name in METAL:
                maps["MetalnessMap"] = "comunes/TonoLiso_%s.png" % METAL[name]
            for k in maps.values():
                assert k in ids and k not in bad and ids[k][1] == catalogue["archivos"].get(k, [ids[k][1]])[0], k
                reused.add(k)
            one = materials.setdefault(name, {"n": name, "base": m["base"], "studs": m["studs"], "org": bool(m["organico"]), "lotes": [], **{q: ids[k][0] for q, k in maps.items()}})
            one["lotes"].append(lot)
    for n in ("00", "25", "55", "75", "92"):
        flats["TonoLiso_" + n] = ids["comunes/TonoLiso_%s.png" % n][0]
    with open(os.path.join(data_folder, "materiales.json"), "w", encoding="utf-8") as f:
        json.dump(list(materials.values()), f, separators=(",", ":"))
    files.sort(key=lambda f: (f["fase"], list(LOTS).index(f["lote"]), f["k"]))
    with open(os.path.join(OUT, "catalogo.json"), "w", encoding="utf-8") as f:
        json.dump({"tanda": ROUND, "lotes": LOTS, "archivos": files, "lisos": flats, "mallas": meshes_of}, f, ensure_ascii=False, indent=0)
    assert not [f["nombre"] for f in files if re.search("negr", f["nombre"], re.I)]
    assert len({f["nombre"] for f in files}) == len(files), "nombres repetidos"
    print(len(files), "archivos:", {t: sum(f["tipo"] == t for f in files) for t in ("Model", "Image")}, "muestra", sum(f["muestra"] for f in files), round(sum(f["largo"] for f in files) / 1e6), "MB, mayor", max(f["largo"] for f in files) / 1e6)
    print("materiales", len(materials), "con", len(reused), "imágenes ya subidas; de la biblioteca del juego:", sorted(outside))


main()
