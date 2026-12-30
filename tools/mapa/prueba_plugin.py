"""Prueba el plugin de Studio sin Studio, con el simulador de tools/reactor (luau.py y engine.py):
prueba_plugin.py prueba.rbxmx carpeta_de_la_ventana. prueba.rbxmx lo escribe prueba_subida.py: el plugin con todo como subido.

Roblox entrega cada modelo como sale de su .fbx de verdad: con los nombres y las medidas que tiene dentro. No es Studio: no dibuja, y lo
que dice es que el código corre, que no falta ninguna malla y dónde deja cada cosa."""

import collections
import json
import math
import os
import re
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "reactor"))
sys.path.insert(0, "C:/Users/gtmur/Downloads/Visionary_subida_roblox/Visionary_Universal")
sys.dont_write_bytecode = True
import numpy as np

import engine
import fbx
import luau
from engine import CFrame, Color3, Instance, Vector3
from luau import Library, LuaError, Multi, Table

PLUGIN, VENTANA = sys.argv[1:3]
bien = True


def ver(si, que):
    global bien
    bien = bien and bool(si)
    print(("bien  " if si else "MAL   ") + que, flush=True)


# ------------------------------------------------------------------------------- Lo que le falta al simulador


def patron(p):
    out, i = "", 0
    clases = {"a": "[A-Za-z]", "d": r"\d", "x": "[0-9a-fA-F]", "w": "[A-Za-z0-9]", "s": r"\s"}
    while i < len(p):
        c = p[i]
        if c == "%":
            i += 1
            out += clases.get(p[i], re.escape(p[i]))
        elif c == "-":
            out += "*?"
        else:
            out += c
        i += 1
    return re.compile(out.replace("$", r"\Z") if out.endswith("$") else out)


def grupos(m):
    if not m:
        return None
    return Multi(m.groups()) if m.re.groups else m[0]


def buscar(s, p, desde=1, plano=None):
    if plano:
        i = s.find(p, desde - 1)
        return Multi((i + 1, i + len(p))) if i >= 0 else None
    m = patron(p).search(s, desde - 1)
    return Multi((m.start() + 1, m.end())) if m else None


S = luau.STRING
S.match = staticmethod(lambda s, p: grupos(patron(p).search(s)))
S.gmatch = staticmethod(lambda s, p: [tuple(m.groups()) for m in patron(p).finditer(s)])
S.find = staticmethod(buscar)
S.split = staticmethod(lambda s, by: Table(s.split(by)))
S.format = staticmethod(lambda s, *a: s % tuple(int(q) if type(q) is float and q.is_integer() else luau.text(q) if type(q) in (bool, type(None)) else q for q in a))
avisos = []


def siguiente(t):
    return next((Multi(kv) for kv in t.pairs()), None)


def hallar(t, v):
    return next((i for i, q in enumerate(t.arr) if i and q is v), None)


luau.LIBRARY.update({"pairs": lambda t: t, "ipairs": lambda t: Table(t.arr[1:]), "next": siguiente, "tonumber": lambda t: (float(t) if "." in t else int(t)) if t else None, "warn": lambda *a: avisos.append(" ".join(map(luau.text, a))), "os": Library(clock=time.time)})
luau.LIBRARY["table"].unpack = lambda t: Multi(t.arr[1:])
luau.LIBRARY["table"].find = hallar
luau.LIBRARY["math"].rad = math.radians

V = Vector3
V.__floordiv__ = lambda a, b: a._with(b, lambda p, q: p // q)
V.Dot = lambda a, b: sum(p * q for p, q in zip(a.v, b.v))
V.Cross = lambda a, b: Vector3(*np.cross(a.v, b.v).tolist())
antes_v, antes_c = V.lua_get, CFrame.lua_get
V.lua_get = lambda a, k: a / antes_v(a, "Magnitude") if k == "Unit" else antes_v(a, k)


def de_marco(c, k):
    if k in ("XVector", "YVector", "ZVector"):
        return Vector3(*c.r[:, "XYZ".index(k[0])].tolist())
    return CFrame.of(c.r, np.zeros(3)) if k == "Rotation" else antes_c(c, k)


CFrame.lua_get = de_marco
CFrame.__add__ = lambda c, v: CFrame.of(c.r, c.p + v.v)
CFrame.fromMatrix = staticmethod(lambda p, x, y, z: CFrame.of(np.array([x.v, y.v, z.v]).T, np.array(p.v)))
Color3.lua_get = lambda c, k: c.v["RGB".index(k)]
Color3.Lerp = lambda a, b, t: Color3(*(p + (q - p) * t for p, q in zip(a.v, b.v)))


class V2(engine.Vector2):
    def __init__(self, x, y):
        self.x, self.y = x, y

    def lua_get(self, k):
        return {"X": self.x, "Y": self.y}[k]

    __add__ = lambda a, b: V2(a.x + b.x, a.y + b.y)
    __sub__ = lambda a, b: V2(a.x - b.x, a.y - b.y)
    __truediv__ = lambda a, k: V2(a.x / k, a.y / k)


class UDim2(engine.Plain):
    pass


for tipo, nombres in {"AlphaMode": "Overlay Transparency", "MaterialPattern": "Regular Organic", "HumanoidRigType": "R6 R15", "Font": "SourceSans SourceSansBold"}.items():
    engine.Enums.all[tipo] = engine.EnumList(tipo, nombres)
engine.Enums.all["Material"] = engine.EnumList("Material", engine.ENUMS["Material"] + " Air Water Leather RoofShingles ClayRoofTiles")
mapas = {"ColorMap": str, "NormalMap": str, "RoughnessMap": str, "MetalnessMap": str}
N = engine.NUMBER
C = engine.CLASSES
C["MeshPart"][1].update(DoubleSided=bool, Massless=bool)
C["Part"][1].update(Massless=bool)
C["Model"][1].update(WorldPivot=CFrame)
C["MaterialVariant"] = ((), {"BaseMaterial": "Material", "StudsPerTile": N, "MaterialPattern": "MaterialPattern", **mapas})
C.update({
    "SurfaceAppearance": ((), {**mapas, "Color": Color3, "AlphaMode": "AlphaMode"}), "Attachment": ((), {"Position": Vector3, "CFrame": CFrame}), "RunService": ((), {}), "LogService": ((), {"MessageOut": object}), "AssetService": ((), {}), "InsertService": ((), {}), "Camera": ((), {"Focus": CFrame}),
    "BillboardGui": ((), {"Size": UDim2, "StudsOffsetWorldSpace": Vector3, "MaxDistance": N, "Adornee": object}), "Decal": ((), {"Transparency": N}),
    "TextLabel": ((), {"Size": UDim2, "BackgroundTransparency": N, "TextScaled": bool, "Font": "Font", "TextColor3": Color3, "TextStrokeTransparency": N, "Text": str}),
    "Motor6D": ((), {"Part0": object, "Part1": object, "C0": CFrame, "C1": CFrame}), "WeldConstraint": ((), {"Part0": object, "Part1": object}), "Humanoid": ((), {"RigType": "HumanoidRigType", "HipHeight": N}), "Animator": ((), {}), "OverlapParams": ((), {"MaxParts": N}),
})
I = Instance
DE_FABRICA = {"Transparency": 0, "CastShadow": True, "CanCollide": True, "CanQuery": True, "MaterialVariant": "", "Enabled": True}
leer_ = I.lua_get
I.lua_get = lambda s, k: DE_FABRICA[k] if k in DE_FABRICA and k in s.known and k not in s.props else leer_(s, k)
I.HasTag = lambda s, t: t in getattr(s, "tags", ())
I.AddTag = lambda s, a, t=None: setattr(a if t else s, "tags", {*getattr(a if t else s, "tags", ()), t or a})
I.RemoveTag = lambda s, t: setattr(s, "tags", set(getattr(s, "tags", ())) - {t})
I.JSONEncode = lambda s, v: json.dumps(v.arr[1:])
I.IsStudio, I.IsRunning = lambda s: True, lambda s: False
I.IsDescendantOf = lambda s, o: o in list(arriba(s))
I.FindFirstChildWhichIsA = lambda s, k, hondo=False: next((q for q in (s.below() if hondo else s.kids.values()) if q.IsA(k)), None)
clon = I.Clone


def clonar(s):
    n = clon(s)
    n.tags = set(getattr(s, "tags", ()))
    return n


I.Clone = clonar


def escalar(s, k):
    base = s.GetPivot()
    for q in s.below():
        if "Size" in q.props:
            r = base.ToObjectSpace(q.props["CFrame"])
            q.lua_set("Size", q.props["Size"] * k)
            q.lua_set("CFrame", base * CFrame.of(r.r, r.p * k))


I.ScaleTo = escalar
pivote = I.GetPivot
I.GetPivot = lambda s: s.props["WorldPivot"] if s.kind == "Model" and s.props.get("WorldPivot") and not s.props.get("PrimaryPart") else pivote(s)
mover = I.PivotTo


def llevar(s, a):
    mover(s, a)
    if s.props.get("WorldPivot"):
        s.props["WorldPivot"] = a


I.PivotTo = llevar
tierra_de = dict(vars(engine.Terrain))
engine.Terrain.FillBlock = lambda *a: None
engine.Terrain.CopyRegion = lambda s, r: Instance("TerrainRegion")
engine.Terrain.PasteRegion = lambda *a: None


def en_caja(s, cf, medida, _=None):
    """Las partes cuyo centro cae en la caja."""
    r, lado = cf.r, np.array(medida.v) / 2
    return Table([q for q in s.below() if "CFrame" in q.props and "Size" in q.props and (abs(r.T @ (q.props["CFrame"].p - cf.p)) < lado).all()])


I.GetPartBoundsInBox = en_caja


def arriba(q):
    q = q.up
    while q is not None:
        yield q
        q = q.up


# ------------------------------------------------------------------------------- Roblox entrega los modelos

catalogo = json.load(open(os.path.join(VENTANA, "catalogo.json"), encoding="utf-8"))
ficha = {5000 + i: a for i, a in enumerate(catalogo["archivos"])}
pedidos = collections.Counter()
romper, vueltos, oyen = set(), set(), []


def entregar(_, n):
    n = int(n)
    pedidos[n] += 1
    a = ficha[n]
    assert a["tipo"] == "Model"
    _, nodos = fbx.leer(open(os.path.join(VENTANA, "archivos", *a["k"].split("/")), "rb").read())
    raiz = {x.nombre: x for x in nodos}
    objetos = raiz[b"Objects"].hijos
    geo = {o.props[0][1]: o for o in objetos if o.nombre == b"Geometry"}
    nombre = {o.props[0][1]: o.props[1][1].split(b"\0")[0].decode() for o in objetos if o.nombre == b"Model"}
    caja = Instance("Model")
    dentro = Instance("Model", a["nombre"], caja)
    for c in raiz[b"Connections"].hijos:
        hijo, padre = c.props[1][1], c.props[2][1]
        if hijo in geo and padre in nombre:
            v = np.array(fbx._numeros(geo[hijo].hijo(b"Vertices").props[0])).reshape(-1, 3)
            usados = np.array(fbx._numeros(geo[hijo].hijo(b"PolygonVertexIndex").props[0])).astype(int)
            v = v[np.where(usados < 0, ~usados, usados)] * (-1, 1, -1)  # Como Roblox: sin los vértices sueltos y con media vuelta.
            low, high = v.min(0), v.max(0)
            medida = high - low
            if n in romper:
                medida = medida[[0, 2, 1]]
            if n in vueltos:
                low, high = low * (-1, 1, -1), high * (-1, 1, -1)
            m = Instance("MeshPart", nombre[padre], dentro, Size=Vector3(*medida.tolist()), CFrame=CFrame(*((low + high) / 2).tolist()))
            Instance("SurfaceAppearance", None, m)
    return caja


Instance.LoadAssetAsync = entregar


def lanzar(f, *a):
    f(*a)


def mundo():
    terreno = engine.Terrain((-600, -30, -600), (1, 1, 1), 1)
    w = engine.world(terreno)
    for s in ("AssetService", "InsertService", "RunService"):
        Instance(s, s, w["game"])
    Instance("LogService", "LogService", w["game"], MessageOut=Library(Connect=lambda *a: oyen.append(a[-1])))
    Instance("Camera", "CurrentCamera", w["workspace"], Focus=CFrame(10, 3, 20))
    w["task"] = Library(wait=lambda *_: 0, spawn=lanzar)
    w["CFrame"].identity, w["CFrame"].fromMatrix = CFrame(), CFrame.fromMatrix
    w["UDim2"] = Library(new=UDim2, fromScale=UDim2)
    w["Vector2"] = Library(new=V2)
    w["OverlapParams"] = Library(new=lambda: Instance("OverlapParams"))
    cargados = {}

    def requerir(m):
        if id(m) not in cargados:
            cargados[id(m)] = luau.load(m.props["Source"], m.name, {**w, "require": requerir, "script": m}), m
        return cargados[id(m)][0]

    w["require"] = requerir
    raiz = engine.read(PLUGIN, Instance("Folder", "Plugins", w["game"]))
    return w, raiz, requerir


def tramos(t):
    for a, b in re.findall(r"(\d+)-?(\d*)", t or ""):
        yield from range(int(a), int(b or a) + 1)


def dato(nombre):
    return json.load(open(os.path.join(VENTANA, "studio", "datos", nombre + ".json"), encoding="utf-8"))


def huella(raiz):
    """Todo lo que hay debajo, para comparar antes y después."""
    r = collections.Counter()
    for q in raiz.below():
        cf = q.props.get("CFrame")
        vivos = tuple(sorted((k, str(v)) for k, v in q.attributes.items() if v is not None))
        r[q.up.name, q.name, q.kind, tuple(cf.p.round(3)) if cf else 0, q.props.get("Transparency", 0) or 0, q.props.get("CanCollide"), q.props.get("CastShadow"), q.props.get("MaterialVariant") or "", vivos, tuple(sorted(getattr(q, "tags", ())))] += 1
    return r


w, raiz, requerir = mundo()
espacio, guarda, materiales = w["workspace"], w["game"].FindFirstChild("ServerStorage"), w["game"].FindFirstChild("MaterialService")
parte = lambda n, arriba_, cf=None, s=(1, 1, 1), **k: Instance("Part", n, arriba_, CFrame=cf or CFrame(), Size=Vector3(*s), Transparency=0, CastShadow=True, CanCollide=True, CanQuery=True, Color=Color3(1, 1, 1), Material=engine.ENUM.lua_get("Material").lua_get(k.pop("m", "Wood")), MaterialVariant="", **k)
montar = requerir(raiz.FindFirstChild("Montar"))
llamar = lambda f, *a: luau.one(montar.get(f)(*a))
LOTES = montar.get("LOTES").arr[1:]
luau.Compiler(raiz.FindFirstChild("Panel").props["Source"], "Panel").python()
ver(True, "todos los módulos se leen, también el panel")

# --- traer
t = time.time()
for lote in LOTES:
    r = montar.get("cargar")(lote)
    ver(r[0] == len(montar.get("subido").get("modelos").get(lote).arr) - 1 and not r[1].arr[1:], f"traer {lote}: {r[0]} archivos, con todas sus mallas y sus medidas")
total = sum(pedidos.values())
montar.get("cargar")("mesas")
ver(total == sum(a["tipo"] == "Model" for a in catalogo["archivos"]) == sum(pedidos.values()), "lo ya traído no se vuelve a pedir")
casa = guarda.FindFirstChild("VisionaryMapa")
casa.FindFirstChild("zombis").ClearAllChildren()
malo = next(n for n, a in ficha.items() if a["k"] == "zombis/Zombis_01.fbx")
romper.add(malo)
r = montar.get("cargar")("zombis")
ver(r[0] == 0 and "girada" in r[1].arr[1], f"si un modelo llega tumbado, lo dice: {r[1].arr[1]}")
romper.clear()
vueltos.add(malo)
r = montar.get("cargar")("zombis")
ver(r[0] == 0 and "media vuelta" in r[1].arr[1], f"y si llega con media vuelta, también: {r[1].arr[1]}")
vueltos.clear()
montar.get("cargar")("zombis")
print(f"      {time.time() - t:.0f} s")

# --- filas
n, m = montar.get("filas")(Table(LOTES))
filas = espacio.FindFirstChild("VisionaryFilas")
cajas = []
for seccion in filas.kids.values():
    for modelo in seccion.kids.values():
        if modelo.kind != "Model":
            continue
        p = np.array([(q.props["CFrame"].p, abs(q.props["CFrame"].r) @ np.array(q.props["Size"].v) / 2) for q in modelo.below() if q.kind == "MeshPart"])
        cajas.append((modelo.name, (p[:, 0] - p[:, 1]).min(0), (p[:, 0] + p[:, 1]).max(0)))
A, B = np.array([c[1] for c in cajas]), np.array([c[2] for c in cajas])
pisan = sum(int(((A[i, [0, 2]] < B[i + 1 :, [0, 2]] - 0.01) & (B[i, [0, 2]] - 0.01 > A[i + 1 :, [0, 2]])).all(1).sum()) for i in range(len(A)))
ver(len(cajas) == n and pisan == 0, f"filas: {n} modelos en {len(filas.kids) - m} secciones y {m} materiales; ninguno pisa a otro")
print("     ", {s.name: sum(q.kind == "Model" for q in s.kids.values()) for s in filas.kids.values() if s.kind == "Folder"})
ver(abs(A[:, 1] - 1500).max() < 0.01, "todos apoyados a la misma altura")
print("      ocupan", (B.max(0) - A.min(0)).round().tolist())
for lote, seccion, zonas_, hojas in (("base", "Base militar", 51, 31), ("central", "Central nuclear", 117, 128)):
    entera = [q for q in filas.FindFirstChild(seccion).kids.values() if q.kind == "Model"]
    ver(len(entera) == 1, f"{seccion}: sale entera, en un solo modelo")
    entera = entera[0]
    puertas, lejos = entera.FindFirstChild("Doors"), []
    escaleras = sum(q.kind == "TrussPart" for q in entera.below())
    zonas = [q for q in entera.kids.values() if q.kind == "Model"]
    ver(len(zonas) == zonas_ and len(puertas.kids) == hojas and escaleras > 25, f"{seccion}: {len(zonas)} zonas, {len(puertas.kids)} hojas de puerta y {escaleras} escaleras de mano, juntas")
    for modelo in zonas:
        cajas = [[(q.props["CFrame"].p, abs(q.props["CFrame"].r) @ np.array(q.props["Size"].v) / 2) for q in modelo.below() if (q.kind == "MeshPart") == malla and (malla or q.name == "Solid")] for malla in (True, False)]
        if min(map(len, cajas)) > 3:
            m_, s_ = (np.array(c) for c in cajas)
            # De cada bloque de choque, si alguna malla lo toca.
            toca = (abs(s_[:, None, 0] - m_[None, :, 0]) <= s_[:, None, 1] + m_[None, :, 1] + 0.3).all(2).any(1).mean()
            lejos.append((round(float(toca), 2), modelo.name))
    ver(min(lejos)[0] > 0.9, f"{seccion}: en sus {len(lejos)} zonas las mallas están donde los bloques de choque; las que menos: {sorted(lejos)[:4]}")
bunker = {q.name: q for q in filas.FindFirstChild("Búnker").kids.values() if q.kind == "Model"}
ver(len(bunker) == 3 and len(bunker["Búnker entero"].kids) == 74, f"búnker: entero, con {len(bunker['Búnker entero'].kids)} salas juntas; aparte, {sorted(set(bunker) - {'Búnker entero'})}")
usadas = {v["n"] for v in dato("materiales")}
ver({q.name for q in materiales.kids.values()} == usadas and all(q.props["ColorMap"].startswith("rbxassetid://") for q in materiales.kids.values()), f"en MaterialService solo hay los {len(usadas)} materiales que usa el mapa")
llamar("quitarFilas")
ver(not espacio.FindFirstChild("VisionaryFilas"), "las filas se quitan")
for q in list(materiales.kids.values()):
    q.Destroy()

# --- en un lugar que no es el juego: cada lote en su parcela, sin pisarse, y se quita del todo
placa = parte("Baseplate", espacio, CFrame(0, -8, 0), (2048, 16, 2048))
Instance("Folder", "Town", espacio)  # Una carpeta vacía con ese nombre no es el pueblo.
# El terreno de verdad, solo donde va la central, que es quien lo talla. Con algo de antes, para ver si vuelve.
tierra = espacio.terrain
tierra.low, talla = np.array((240, -30, -384)), (560, 72, 620)
tierra.slot, tierra.solid, tierra.wet = np.zeros(talla, np.int16), np.zeros(talla, np.float32), np.zeros(talla, np.float32)
tierra.slot[60:70, 20:25, 200:220], tierra.solid[60:70, 20:25, 200:220] = 3, 1
de_antes = tierra.slot.copy(), tierra.solid.copy()
copiar, pegar = tierra_de["CopyRegion"], tierra_de["PasteRegion"]
dentro = lambda low: low[0] >= 240


echado = []


def rellenar(s, cf, medida, material):
    echado.append((str(material).split(".")[-1], cf, medida))
    low, high = (cf.p - np.array(medida.v) / 2) / 4, (cf.p + np.array(medida.v) / 2) / 4
    if dentro(low):
        w_ = s.window(low.round(), high.round())
        s.slot[w_], s.solid[w_] = 5, 1


engine.Terrain.FillBlock = rellenar
engine.Terrain.CopyRegion = lambda s, r: copiar(s, r) if dentro(r.low) else Instance("TerrainRegion")
engine.Terrain.PasteRegion = lambda s, one, *a: pegar(s, one, *a) if hasattr(one, "data") else None
antes, antes_guarda = huella(espacio), huella(guarda)
ver(llamar("dePrueba"), "sabe que no es el juego")
sitios = {}
for lote in LOTES:
    t, ya = time.time(), {id(q) for q in espacio.below()}
    dicho = llamar("poner", lote)
    mallas = [q for q in espacio.below() if id(q) not in ya and q.kind in ("MeshPart", "Part") and q.name != "Cartel"]
    p = np.array([q.props["CFrame"].p for q in mallas])
    e = np.array([abs(q.props["CFrame"].r) @ np.array(q.props["Size"].v) / 2 for q in mallas])
    if lote == "bunker":  # El satélite va en órbita.
        p, e = p[p[:, 1] < 1000], e[p[:, 1] < 1000]
    sitios[lote] = (p - e).min(0), (p + e).max(0)
    ver(len(mallas) > 5, f"prueba, {lote}: {dicho}; {len(mallas)} partes de {sitios[lote][0].round().tolist()} a {sitios[lote][1].round().tolist()} ({time.time() - t:.0f} s)")
# Los cuatro lugares del sur: sus bloques, sus marcas y lo que cambia de estado.
agua = [q for q in echado if q[0] == "Water"]
for lote, nombre in (("campamento", "VisionaryCamp"), ("cantera", "Quarry"), ("coliseo", "Coliseum"), ("radio", "RadioTower")):
    d = dato(lote)
    m = espacio.FindFirstChild("VisionaryPrueba").FindFirstChild(lote).FindFirstChild(nombre)
    quiere = sum(len(z["solid"]) for z in d["zones"].values()) + sum(len(h["solid"]) for h in d["leaves"])
    hay, hojas = sum(q.name == "Solid" for q in m.below()), m.FindFirstChild("Leaves").kids.values()
    puertas = m.FindFirstChild("PuertasDePrueba")
    ver(hay == quiere and len(m.FindFirstChild("Places").kids) == len(d["marks"]) and len(hojas) == len(d["leaves"]) and bool(puertas) == bool(d["leaves"]), f"{lote}: {hay} bloques de choque, {len(d['marks'])} marcas y {len(hojas)} hojas")
    mal = [h for h in hojas if h.GetAttribute("State") != 1 and any(q.props.get("Transparency") != 1 or q.props.get("CanCollide") for q in h.kids.values())]
    ver(not mal, f"{lote}: lo que aún no toca ver está escondido y no choca")
    if puertas:  # Se pulsa cada botón una vuelta entera.
        antes_, codigo = huella(m.FindFirstChild("Leaves")), luau.load(puertas.props["Source"], "PuertasDePrueba", {**w, "script": puertas})
        grupos_ = {h["g"] for h in d["leaves"]}
        distintos = 0
        pulsar = [q for q in m.below() if q.kind == "ProximityPrompt"]
        for q in pulsar:
            q.events["Triggered"].fire()
        distintos = huella(m.FindFirstChild("Leaves")) != antes_
        for q in pulsar:
            for _ in range(2 if q.props["ObjectText"] == "Rocas" else 1):
                q.events["Triggered"].fire()
        vuelve = huella(m.FindFirstChild("Leaves"))
        queda = lambda h: collections.Counter({(*k[1:5], k[5] is not False): n for k, n in h.items()})
        igual = queda(vuelve) == queda(antes_)
        ver(len(pulsar) == len(grupos_) and distintos and igual, f"{lote}: {len(pulsar)} botones para pasar en la prueba")
torre = espacio.FindFirstChild("VisionaryPrueba").FindFirstChild("radio").FindFirstChild("RadioTower")
ver(torre.HasTag("RadioTower") and torre.FindFirstChild("Console", True) and torre.GetAttribute("Origin"), "la torre lleva su etiqueta, su consola y su centro")
ver(len(agua) == len(dato("cantera")["water"]), f"el lago de la mina: {len(agua)} cajas de agua")
nombres = list(sitios)
pisan = [(a, b) for i, a in enumerate(nombres) for b in nombres[i + 1 :] if all(sitios[a][0][k] < sitios[b][1][k] and sitios[b][0][k] < sitios[a][1][k] for k in (0, 2))]
hondo = ((tierra.solid[16:504, :, 24:560].sum(1) - 24) * 4).round(1)  # La altura del suelo en cada columna.
ver(hondo.min() < -12 and hondo.max() <= 4.1, f"la central talla su lago y su canal: el suelo va de {hondo.min()} a {hondo.max()}")
ver(not pisan, f"ninguno pisa a otro {pisan}")
centro = [lote for lote, (a, b) in sitios.items() if a[0] < 160 and b[0] > -30 and a[2] < 240 and b[2] > -30]
ver(not centro, f"el centro del lugar queda libre {centro}")
ver(all(q.up for q in (placa,)), "la placa sigue ahí")
n = sum(1 for _ in espacio.below())
llamar("poner", "mesas")
ver(sum(1 for _ in espacio.below()) == n, "montar otra vez no duplica")
for lote in LOTES:
    llamar("quitar", lote)
ver(huella(espacio) == antes and huella(guarda) == antes_guarda, "al quitarlo todo queda como estaba")
ver(all((a == b).all() for a, b in zip(de_antes, (tierra.slot, tierra.solid))), "y el terreno de antes, también")
for lote in LOTES:
    llamar("quitar", lote)
ver(True, "y quitar cuando no hay nada no da error")
placa.Destroy()
espacio.FindFirstChild("Town").Destroy()
engine.Terrain.FillBlock = lambda *a: None
engine.Terrain.CopyRegion = lambda s, r: Instance("TerrainRegion")
engine.Terrain.PasteRegion = lambda *a: None
for q in list(materiales.kids.values()):
    q.Destroy()

# --- texturas lisas
from_studio = "TexturePack asset creation has failed after multiple attempts."
muro = parte("Muro", espacio)
muro.props["MaterialVariant"] = "Prueba"
prueba = Instance("MaterialVariant", "Prueba", materiales, ColorMap="rbxassetid://1", NormalMap="", RoughnessMap="", MetalnessMap="")
for f in oyen:
    f(from_studio)
ver("Reintentar" in llamar("texturas"), "si Studio no pudo con una textura, lo dice")
fotos = montar.get("subido").get("imagenes")
hecho = [(llamar("reintentar", Table([muro]), lambda *_: None), prueba.props["MetalnessMap"])]
prueba.lua_set("MetalnessMap", fotos.get("TonoLiso_92"))
hecho.append((llamar("reintentar", Table([muro]), lambda *_: None), prueba.props["MetalnessMap"]))
ver(hecho == [(1, fotos.get("TonoLiso_00")), (1, fotos.get("TonoLiso_75"))] and prueba.props["ColorMap"] == "rbxassetid://1" and llamar("texturas") == "", "y al reintentar pide otro paquete: misma imagen y el tono de metal más parecido")
muro.Destroy()
prueba.Destroy()

# --- pueblo
pueblo = Instance("Model", "Town", espacio)
plaza = Instance("Model", "Square", pueblo)
parte("Losa", plaza, CFrame(0, 0, 80), (60, 1, 60), m="Brick")
granja = Instance("Model", "Farm", pueblo)
parte("Field", granja, CFrame(100, 0.12, 0), (50, 0.2, 40), m="Ground")
giro = CFrame(30, 5, -40) * CFrame.Angles(0, 0.7, 0)
hogar = Instance("Model", "House", pueblo)
parte("Floor", hogar, giro * CFrame(0, 0.1, 0), (24, 0.2, 22))
parte("Door", hogar, giro * CFrame(0, 4, 11), (4, 8, 0.3)).props["Color"] = Color3.fromHex("4E706A")
parte("Roof", hogar, giro * CFrame(0, 14, 0), (28, 1, 26))
parte("Walls", hogar, giro * CFrame(0, 6, 0), (24, 11, 22), m="Plaster")
farola = Instance("Model", "LampPost", plaza)
parte("Base", farola, CFrame(4, 0.6, 60), (2, 1.2, 2))
antes = huella(espacio)
dicho = llamar("poner", "pueblo")
detalle = pueblo.FindFirstChild("PuebloDetalle")
casa2 = detalle.FindFirstChild("Casa2") if detalle else None
info = dato("pueblo")["meshes"]
lejos = 0
puestas = [q for q in casa2.below() if q.kind == "MeshPart"]
suyas = [(k, v) for k, v in info.items() if k.startswith("Casa2__")]
for k, v in suyas:
    quiere = (giro * CFrame(*v["c"])).p
    lejos = max(lejos, min(np.abs(q.props["CFrame"].p - quiere).max() for q in puestas if np.allclose(q.props["Size"].v, v["s"])))
ver(len(puestas) == len(suyas) and lejos < 1e-3, f"pueblo: {dicho}; la casa cae sobre la de antes ({lejos:.4f} studs)")
piel = [q for q in detalle.below() if q.kind == "SurfaceAppearance"]
ver(all(q.props.get("ColorMap") and q.props.get("NormalMap") and q.props.get("RoughnessMap") for q in piel), f"sus {len(piel)} pieles tienen todas sus imágenes")
ver(hogar.FindFirstChild("Roof").props["Transparency"] == 1 and hogar.FindFirstChild("Walls").props["MaterialVariant"] == "Pueblo_Plaster", "lo viejo queda escondido y las paredes toman la textura nueva")
llamar("quitar", "pueblo")
ver(huella(espacio) == antes, "al quitarlo el pueblo queda como estaba")

# --- mesas
viejas = Instance("Folder", "Tables", espacio)
v = Instance("Model", "GearBench", viejas)
v.lua_set("PrimaryPart", parte("Base", v, CFrame(200, 0.1, 50) * CFrame.Angles(0, 1, 0), (8, 0.2, 3)))
antes = huella(espacio)
dicho = llamar("poner", "mesas")
mesas = espacio.FindFirstChild("Tables")
n = sum(q.kind == "MeshPart" for q in mesas.below())
ver(n == 301 and len(mesas.kids) == 4, f"mesas: {dicho}; {n} mallas")
ver(np.allclose(mesas.FindFirstChild("GearBench").props["PrimaryPart"].props["CFrame"].p, (200, 0.1, 50)), "la que ya estaba se cambia en su sitio")
impresas = [q for q in mesas.below() if q.kind == "MeshPart" and q.props.get("TextureID")]
girada = {tuple(q.props["CFrame"].r.round(2).ravel()) for q in mesas.FindFirstChild("WeaponBench").below() if q.kind == "MeshPart"}
ver(impresas and len(girada) == 3, f"{len(impresas)} con la imagen de los papeles, y la madera con su veta girada")
ver(not espacio.FindFirstChild("MesasSueltas"), "no deja nada suelto")
llamar("quitar", "mesas")
ver(huella(espacio) == antes, "al quitarlas vuelve la mesa de antes")


# --- piezas y búnker
def armar(modelo, d, sueltas):
    lugar = {}
    for sala, r in d["rooms"].items():
        una = modelo
        if sueltas:
            una = Instance("Model", sala.split("/")[-1], modelo)
            una.SetAttribute("Home", CFrame(50, 0, 0))
            una.lua_set("PrimaryPart", parte("Main", una, CFrame(50, 0, 0) if len(lugar) % 2 else CFrame(80, 7, 9) * CFrame.Angles(0, 1.2, 0)))
        for i in [*tramos(d["all"][sala]), *sorted({q["l"] for q in r["items"] if "l" in q} - set(tramos(d["all"][sala])))]:  # Las que no se ven no están en "all".
            p = parte("P", una, CFrame(i % 100, i // 100, 0))
            p.SetAttribute("Piece", i)
            lugar[i] = p
    if not sueltas:
        base = modelo.props["WorldPivot"]
        for c in d["copies"]:  # La puerta que se copia, como la hace Kit.Door, y cada parte donde está su malla.
            puerta = Instance("Model", "PoolFreightDoor", modelo)
            puerta.AddTag("BunkerDoor")
            puerta.lua_set("WorldPivot", base * CFrame(116, -90, -462))
            for r in d["rooms"].values():
                for i in r["items"]:
                    suyas = [j for j in tramos(i.get("r")) if j + c["more"] in NUEVAS(d)]
                    if not suyas:
                        continue
                    casa = puerta
                    if "l" in i or len(suyas) < 3:
                        nombre = f"Leaf{i['l']}" if "l" in i else f"Switch{(suyas[0] - 35293) // 3}"
                        casa = puerta.FindFirstChild(nombre) or Instance("Model", nombre, puerta)
                        casa.AddTag("BunkerLeaf" if "l" in i else "BunkerSwitch")
                        if nombre == "Switch0":
                            casa.SetAttribute("IsInside", True)
                    for j in suyas:
                        lugar[j].lua_set("Parent", casa)
                        lugar[j].lua_set("CFrame", base * CFrame(*i["f"]))
        for q in d["shorter"]:
            a, b = np.array(q["at"]), np.array(q["to"])
            for j in tramos(q["r"]):  # Una pared de 60 que acaba donde dice, a 45 grados.
                lugar[j].lua_set("Size", Vector3(60, 30, 3))
                lugar[j].lua_set("CFrame", base * CFrame(*a) * CFrame.Angles(0, math.pi / 4, 0) * CFrame(-30, 0, 0))
    return lugar


def NUEVAS(d):
    """Los números de las partes que salen de copiar."""
    return {j for r in d["rooms"].values() for i in r["items"] for j in tramos(i.get("r")) if j >= 100000}


for lote, sueltas, quiero in (("piezas", True, 360), ("bunker", False, 13888)):
    t, d = time.time(), dato(lote)
    if sueltas:
        modelo = Instance("Model", "InteractiveProps", guarda)
        modelo.SetAttribute("MeshSet", "Props")
    else:
        modelo = Instance("Model", "Bunker", Instance("Folder", "Places", Instance("Folder", "Map", espacio)))
        modelo.lua_set("WorldPivot", CFrame(-300, 12, 700) * CFrame.Angles(0, math.pi / 2, 0))
    modelo.SetAttribute("Pieces", d["pieces"])
    lugar = armar(modelo, d, sueltas)
    antes = huella(modelo)
    dicho = llamar("poner", lote)
    llamar("poner", lote)  # Dos veces: no se duplica.
    puestas = [q for q in modelo.below() if q.kind == "MeshPart"]
    ver(len(puestas) == quiero, f"{lote}: {dicho}")
    if not sueltas:
        base, rejilla = modelo.props["WorldPivot"], collections.defaultdict(list)
        for q in puestas:
            rejilla[tuple(q.props["CFrame"].p.round(1))].append(q)
        mal = 0
        for r in d["rooms"].values():
            for i in r["items"]:
                for k, l in i.get("n", ()):
                    info, asp = d["meshes"][k], d["looks"][l]
                    cf = base * CFrame(*i["f"]) * CFrame(*info["c"])
                    mal += not any(q.name == k and np.allclose(q.props["CFrame"].r, cf.r, atol=1e-4) and np.allclose(q.props["Size"].v, info["s"], atol=2e-3) and q.props.get("MaterialVariant", "") == asp["v"] for q in rejilla[tuple(cf.p.round(1))])
        ver(mal == 0, "cada malla está en su sitio, con su giro, su medida y su material")
        nuevas = {q.GetAttribute("Piece"): q for q in modelo.below() if (q.GetAttribute("Piece") or 0) >= 100000}
        ver(set(nuevas) >= NUEVAS(d) and len([q for q in modelo.kids.values() if q.GetAttribute("MeshCopy")]) == 1, f"la puerta nueva está una vez, con sus {len(nuevas)} partes")
        lejos = [j for r in d["rooms"].values() for i in r["items"] for j in tramos(i.get("r")) if j >= 100000 for c in [base * CFrame(*i["f"])] if not (np.allclose(nuevas[j].props["CFrame"].p, c.p, atol=1e-2) and np.allclose(nuevas[j].props["CFrame"].r, c.r, atol=1e-3))]
        ver(not lejos, f"y cada parte suya, donde su malla {lejos[:5]}")
        lugar.update(nuevas)
        for q in d["shorter"]:
            p = [lugar[j] for j in tramos(q["r"])]
            punta = [base.r.T @ ((x.props["CFrame"] * CFrame(x.props["Size"].v[0] / 2, 0, 0)).p - base.p) for x in p]
            ver(all(x.props["Size"].v[0] < 59 and abs((y - np.array(q["to"])) @ np.array([1, 0, -1])) < 0.1 for x, y in zip(p, punta)), f"la pared acaba en {punta[0].round(1)}")
    malo = 0
    for sala, r in d["rooms"].items():
        borradas = set(tramos(d["all"][sala])) - set(tramos(r["mine"]))
        malo += sum(lugar[i].props["Transparency"] != 1 or lugar[i].props["CanCollide"] for i in borradas)
        for i in r["items"]:
            if "n" in i:
                malo += sum(lugar[j].props["Transparency"] != 1 or not lugar[j].props["CanCollide"] for j in tramos(i.get("r")))
    ver(malo == 0, "las partes de antes quedan sin verse y se siguen tocando; las borradas, no")
    llamar("quitar", lote)
    if not sueltas:
        ver(all(lugar[j].props["Size"].v[0] == 60 for q in d["shorter"] for j in tramos(q["r"])), "la pared recupera su medida")
    ver(huella(modelo) == antes, f"al quitarlo queda como estaba ({time.time() - t:.0f} s)")

# --- criaturas
for lote, quiero in (("zombis", 6), ("mutaciones", 11)):
    dicho = llamar("poner", lote)
    casa = guarda.FindFirstChild("VisionaryCriaturas")
    d, malas = dato(lote)["creatures"], 0
    for nombre, f in d.items():
        c = casa.FindFirstChild(nombre)
        motores = [q for q in c.below() if q.kind == "Motor6D"]
        for q in motores:
            a, b = q.props["Part0"], q.props["Part1"]
            p, r = a.props["CFrame"] * q.props["C0"], b.props["CFrame"] * q.props["C1"]
            malas += not np.allclose(p.p, r.p, atol=1e-6)
        pieles = [q for q in c.below() if q.kind == "SurfaceAppearance"]
        malas += len(motores) != 15 or len(pieles) != len(f["parts"]) or any(not q.props.get("ColorMap") or not q.props.get("RoughnessMap") for q in pieles)
        pies = min(q.props["CFrame"].p[1] - q.props["Size"].v[1] / 2 for q in c.kids.values() if q.kind == "MeshPart")
        malas += abs(pies) > 0.15
        malas += c.FindFirstChild("Head").props["CFrame"].p[1] < 4
    ver(malas == 0 and len(d) == quiero, f"{lote}: {dicho}, con sus 15 uniones, sus imágenes y los pies en el suelo")
llamar("quitar", "zombis")
llamar("quitar", "mutaciones")
ver(not guarda.FindFirstChild("VisionaryCriaturas").kids, "y se quitan")

# --- base: su módulo ya existía; aquí, que lo encuentra todo y lleva sus imágenes
modulo = raiz.FindFirstChild("AirBase")
ver(modulo.props["Source"].count("rbxassetid://5") >= 15 and raiz.FindFirstChild("NuclearPlant").props["Source"].count("rbxassetid://5") >= 9, "AirBase y NuclearPlant llevan los ids de sus imágenes")
try:
    zona = Instance("Model", "Airfield", espacio.FindFirstChild("Map").FindFirstChild("Places"))
    parte("Tarmac", zona, CFrame(1500, 10, 900), (560, 1, 60))
    Instance.GetPartBoundsInBox = lambda s, *a: Table(())
    dicho = llamar("poner", "base")
    n = sum(q.kind == "MeshPart" for q in espacio.FindFirstChild("AirBase").below())
    ver(n > 5000, f"base: {dicho}; {n} mallas puestas")
    llamar("quitar", "base")
    ver(not espacio.FindFirstChild("AirBase"), "y se quita")
except Exception as e:  # noqa: BLE001
    import traceback
    traceback.print_exc(limit=-6)
    ver(False, f"base: {e}")

# --- lo que tiene que fallar bien
casa = guarda.FindFirstChild("VisionaryMapa").FindFirstChild("bunker")
next(iter(casa.kids.values())).Destroy()
antes = huella(espacio)
try:
    llamar("poner", "bunker")
    ver(False, "con algo sin traer no monta")
except LuaError as e:
    ver(huella(espacio) == antes, f"con algo sin traer no toca el juego: {e}")
print("avisos:", collections.Counter(re.sub(r"Bunker: \S+", "Bunker: X", a)[:90] for a in avisos))
print("TODO BIEN" if bien else "HAY FALLOS")
