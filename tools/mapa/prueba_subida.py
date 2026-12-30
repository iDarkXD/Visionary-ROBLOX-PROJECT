"""Prueba nucleo.py contra un Roblox de mentira en este PC: prueba_subida.py carpeta_de_la_ventana. No sale nada a internet."""
import collections
import http.server
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time

sys.dont_write_bytecode = True
ORIGEN = os.path.abspath(sys.argv[1])


class Roblox(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def contestar(self, codigo, d, **cabeceras):
        b = json.dumps(d).encode()
        self.send_response(codigo)
        for k, v in cabeceras.items():
            self.send_header(k.replace("_", "-"), str(v))
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        s = self.server
        cuerpo = self.rfile.read(int(self.headers["Content-Length"]))
        pedido = json.loads(re.search(rb"application/json\r\n\r\n(.*?)\r\n--", cuerpo, re.S)[1])
        cabeza, resto = cuerpo.split(b'name="fileContent"', 1)
        datos = resto.split(b"\r\n\r\n", 1)[1].rsplit(b"\r\n--", 1)[0]
        with s.candado:
            s.horas.append(time.monotonic())
            s.claves.add(self.headers["x-api-key"])
            if s.limite_en and len(s.horas) == s.limite_en:
                s.limite_en = 0
                s.abre = time.monotonic() + 3
                return self.contestar(429, {}, Retry_After=3)
            if time.monotonic() < s.abre:
                s.antes_de_tiempo += 1
            nombre = pedido["displayName"]
            s.envios.append((nombre, zlib.crc32(datos), pedido))
            if s.que.get(nombre) == "400":
                return self.contestar(400, {"code": "INVALID_ARGUMENT", "message": "Unknown Error"})
            if s.que.get(nombre) == "todo400":
                return self.contestar(400, {"message": "bad"})
            s.n += 1
            n = 1000 + s.n
            s.nombre[n] = nombre
            s.vistas[n] = 0
        self.contestar(200, {"path": "operations/op%d" % n, "operationId": "op%d" % n, "done": False})

    def do_GET(self):
        s = self.server
        ultimo = self.path.split("/")[-1]
        if ultimo.startswith("op"):
            n = int(ultimo[2:])
            with s.candado:
                s.vistas[n] += 1
            if s.que.get(s.nombre[n]) == "error":
                return self.contestar(200, {"done": True, "error": {"message": "Unknown Error"}})
            mal = s.que.get(s.nombre[n]) == "rechazado ya"
            return self.contestar(200, {"done": True, "response": {"assetId": str(n), "moderationResult": {"moderationState": "Rejected" if mal else "Reviewing"}}})
        n = int(ultimo)
        with s.candado:
            s.miradas[n] += 1
        q = s.que.get(s.nombre[n])
        estado = "Rejected" if q == "rechazado luego" else "Reviewing" if q == "lento" and s.miradas[n] < 2 else "Approved"
        self.contestar(200, {"assetId": str(n), "moderationResult": {"moderationState": estado}})


import zlib


def servidor(que=None, limite_en=0):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Roblox)
    s.daemon_threads = True
    s.candado, s.que, s.limite_en, s.abre, s.antes_de_tiempo = threading.Lock(), que or {}, limite_en, 0, 0
    s.horas, s.claves, s.envios, s.n, s.nombre, s.vistas, s.miradas = [], set(), [], 0, {}, {}, collections.Counter()
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


os.environ["VISIONARY_API"] = "http://127.0.0.1:9/no"
sys.path.insert(0, ORIGEN)
import nucleo

ok = True


def ver(si, que):
    global ok
    ok = ok and bool(si)
    print(("bien  " if si else "MAL   ") + que, flush=True)


class Prueba:
    def __init__(self, que=None, **mas):
        self.carpeta = tempfile.mkdtemp(prefix="mapa_")
        shutil.copy(os.path.join(ORIGEN, "catalogo.json"), self.carpeta)
        self.cat = nucleo.Catalogo(self.carpeta)
        self.cat.carpeta = ORIGEN
        self.s = servidor(que, **mas)
        nucleo.API = "http://127.0.0.1:%d" % self.s.server_port
        self.dicho = []

    def subida(self, espera=1.0, pausa=0.01):
        self.estado = nucleo.Estado(self.carpeta)
        u = nucleo.Subida(self.cat, self.estado, "CLAVE-SECRETA", avisar=self.dicho.append, ritmo=nucleo.Ritmo(pausa, pausa))
        u.ESPERA = espera
        return u


def main():
    p = Prueba()
    e = [a for a in p.cat.archivos if a.largo < 400000]
    imagenes, modelos = [a for a in e if a.tipo == "Image"], [a for a in e if a.tipo == "Model"]
    lista = modelos[:8] + imagenes[:12]

    u = p.subida()
    f = u.lanzar(lista)
    por = {n: (c, q) for n, c, q in p.s.envios}
    ver(not f and not u.fatal and len(p.s.envios) == 20, "sube 20 archivos, una vez cada uno")
    ver(all(por[a.nombre][0] == a.crc and por[a.nombre][1]["assetType"] == a.tipo and por[a.nombre][1]["creationContext"] == {"creator": {"groupId": "8078665"}} for a in lista), "los bytes, el tipo y el grupo son los del catálogo")
    ver(not u.sin_ver() and len(p.estado.vistos) == 20 and p.s.miradas.total() == 20, "comprueba cada uno antes de terminar")
    ver(not p.subida().pendientes(lista), "al volver a abrir no queda nada por subir")
    u = p.subida()
    u.lanzar(lista)
    ver(len(p.s.envios) == 20, "no repite nada")
    texto = "".join(open(os.path.join(p.carpeta, n), encoding="utf-8").read() for n in os.listdir(p.carpeta))
    ver("CLAVE-SECRETA" not in texto and p.s.claves == {"CLAVE-SECRETA"}, "la clave no queda en ningún archivo")

    e = p.estado
    e.escribir(muestra_bien=True)
    ver(e.muestra_bien < p.cat.tanda and nucleo.Estado(p.carpeta).muestra_bien < p.cat.tanda, "el visto bueno de la primera muestra no vale para la segunda")
    e.escribir(muestra_bien=p.cat.tanda)
    ver(nucleo.Estado(p.carpeta).muestra_bien >= p.cat.tanda, "y el de la segunda, sí")

    p = Prueba(limite_en=5)
    u = p.subida()
    u.lanzar(lista)
    ver(len({c for _, c, _ in p.s.envios}) == 20 == len(p.s.envios) and p.s.antes_de_tiempo <= 1 and any("429" in t for t in p.dicho), "429: espera lo que pide Retry-After y sigue solo (%d peticiones en vuelo)" % p.s.antes_de_tiempo)

    p = Prueba({lista[3].nombre: "rechazado ya"})
    u = p.subida(pausa=0.2)
    u.lanzar(lista)
    n = len(p.s.envios)
    ver(u.fatal and n <= 6 and p.estado.avisos()[0][0] == lista[3].k, "rechazado al momento: para tras %d envíos y avisa" % n)
    v = p.subida()
    try:
        v.lanzar(lista)
        ver(False, "bloqueada hasta resolver")
    except nucleo.Fatal:
        ver(len(p.s.envios) == n, "con un aviso sin resolver no manda nada")
    k, crc, _ = p.estado.avisos()[0]
    p.estado.escribir(k=k, crc=crc, resuelto=True)
    v = p.subida()
    v.lanzar(lista)
    ver(not v.fatal and sum(c == lista[3].crc for _, c, _ in p.s.envios) == 1 and len({c for _, c, _ in p.s.envios}) == 20, "resuelto: sigue con los demás y ese no se vuelve a mandar")

    p = Prueba({lista[2].nombre: "rechazado luego"})
    u = p.subida(espera=0.6, pausa=0.15)
    u.lanzar(lista)
    ver(u.fatal and len(p.s.envios) < 15 and p.estado.rechazado(lista[2]), "rechazado minutos después: también para (%d enviados)" % len(p.s.envios))

    p = Prueba({lista[2].nombre: "rechazado luego"})
    u = p.subida(espera=50)
    h = threading.Thread(target=u.lanzar, args=(lista[:6],))
    h.start()
    while len(p.s.envios) < 6 or len(u.estado.ids) < 6:
        time.sleep(0.05)
    u.parar.set()
    h.join()
    v = p.subida(espera=0)
    v.lanzar(lista)
    ver(v.fatal and len(p.s.envios) == 6, "cerrada antes de comprobar: al volver mira primero lo pendiente y no sube más")

    p = Prueba({lista[1].nombre: "400", lista[5].nombre: "error"})
    u = p.subida()
    f = u.lanzar(lista)
    ultimos = [n for n, _, _ in p.s.envios[-2:]]
    ver(not f and not u.fatal and all(n.startswith("Visionary map ") for n in ultimos) and len(p.estado.ids) == 20, "Unknown Error: los aparta y al final entran solos, con nombre neutro")

    p = Prueba({a.nombre: "todo400" for a in lista})
    u = p.subida()
    u.lanzar(lista)
    ver(u.fatal and len(p.s.envios) <= 4, "si falla todo seguido, para (%d envíos)" % len(p.s.envios))

    p = Prueba({lista[0].nombre: "lento"})
    u = p.subida(espera=0.3)
    u.lanzar(lista[:3])
    ver(not u.sin_ver() and p.s.miradas.total() == 4, "si sigue en revisión, lo vuelve a mirar")

    p = Prueba()
    u = p.subida(pausa=0.1)
    h = threading.Thread(target=u.lanzar, args=(lista,))
    h.start()
    time.sleep(0.8)
    u.parar.set()
    h.join()
    a = len(p.s.envios)
    v = p.subida()
    with open(v.estado.ruta, "ab") as x:
        x.write(b'{"k": "a medias')
    v = p.subida()
    v.lanzar(lista)
    ver(0 < a < 20 and len(p.s.envios) == 20 and len(p.estado.ids) == 20 and len(nucleo.Estado(p.carpeta).ids) == 20, "parar a mitad (%d) y seguir no repite, ni con una línea cortada" % a)

    p = Prueba()
    u = p.subida(pausa=0.5)
    u.lanzar(lista[:6])
    t = [b - a for a, b in zip(p.s.horas, p.s.horas[1:])]
    ver(min(t) > 0.4, "respeta la pausa entre archivos")
    ver(nucleo.Ritmo().pausa == 4 and nucleo.Ritmo().minima * 50 >= 60, "de verdad empieza a uno cada 4 s y nunca pasa de 50 por minuto")
    malos = [a.k for a in p.cat.archivos if zlib.crc32(p.cat.contenido(a)) != a.crc]
    ver(not malos and max(a.largo for a in p.cat.archivos) < 20e6, "los %d archivos están y pesan menos de 20 MB" % len(p.cat.archivos))
    os.environ["VISIONARY_PLUGINS"] = os.path.join(p.carpeta, "Plugins")
    cat = nucleo.Catalogo(ORIGEN)
    cat.carpeta = ORIGEN
    for i, a in enumerate(cat.archivos):
        p.estado.ids[a.k, a.crc] = 5000 + i, 0
    texto, m, n = nucleo.montaje(cat, p.estado)
    import xml.etree.ElementTree as ET
    ET.fromstring(texto)
    refs = re.findall(r'referent="([^"]+)"', texto)
    ver(m == sum(a.tipo == "Model" for a in cat.archivos) and m + n == len(cat.archivos) and len(refs) == len(set(refs)), "el plugin lleva %d modelos y %d imágenes (%.1f MB)" % (m, n, len(texto) / 1e6))
    with open(os.path.join(sys.argv[2] if len(sys.argv) > 2 else p.carpeta, "prueba.rbxmx"), "w", encoding="utf-8") as x:
        x.write(texto)
    print("TODO BIEN" if ok else "HAY FALLOS")


main()
