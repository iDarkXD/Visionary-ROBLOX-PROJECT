"""Lo que hace la ventana por dentro: subir a Roblox los archivos del mapa, vigilar la moderación y preparar el plugin de Studio.
Solo usa lo que trae Python. La clave llega de la ventana y no se escribe en ningún archivo."""
import concurrent.futures as futuros
import json
import os
import re
import shutil
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
import zlib
from collections import namedtuple

AQUI = os.path.dirname(os.path.abspath(__file__))
API = os.environ.get("VISIONARY_API", "https://apis.roblox.com/assets/v1")  # la variable solo se usa en las pruebas
GRUPO = "8078665"  # el dueño de todo: no se puede cambiar en la ventana
PLUGIN = "Visionary_Mapa.rbxmx"
TIPOS = {".fbx": "model/fbx", ".png": "image/png", ".jpg": "image/jpeg"}
LUGARES = ("campamento", "cantera", "coliseo", "radio")
VARIANTES = "variantes"  # la última fila: superficies del resto del pueblo y colores de las mutaciones

Archivo = namedtuple("Archivo", "k lote tipo nombre crc largo fase muestra")


class Rechazado(Exception):
    """La moderación no lo acepta. Ese archivo no se vuelve a mandar igual."""


class NoAceptado(RuntimeError):
    """Roblox contestó que no, sin decir que sea moderación ("Unknown Error"). Se aparta y se prueba al final, solo."""


class Fatal(Exception):
    """Algo que afecta a todo: no tiene sentido seguir con los demás."""


class Catalogo:
    def __init__(self, carpeta=AQUI):
        with open(os.path.join(carpeta, "catalogo.json"), encoding="utf-8") as f:
            c = json.load(f)
        self.carpeta, self.lisos, self.mallas = carpeta, c["lisos"], c["mallas"]
        self.tanda = c.get("tanda", 1)  # cada muestra tiene su visto bueno: ver Estado.muestra_bien
        self.archivos = [Archivo(**a) for a in c["archivos"]]  # ya vienen en el orden de subida
        self.lotes = {**c["lotes"], VARIANTES: "Colores y variantes (al final)"}

    def de(self, lote):
        if lote == VARIANTES:
            return [a for a in self.archivos if a.fase == 2]
        return [a for a in self.archivos if a.lote == lote and a.fase < 2]

    def muestra(self):
        return [a for a in self.archivos if a.muestra]

    def contenido(self, a):
        with open(os.path.join(self.carpeta, "archivos", *a.k.split("/")), "rb") as f:
            datos = f.read()
        if zlib.crc32(datos) != a.crc or len(datos) != a.largo:
            raise RuntimeError("el archivo del PC no es el revisado: no se sube")
        return datos


class Estado:
    """Lo que ya se ha subido, una línea por hecho. Solo se añade al final: un corte no lo estropea."""

    def __init__(self, carpeta=AQUI):
        # muestra_bien: hasta qué muestra dio el visto bueno. La primera se apuntó como true, que vale 1.
        self.ruta = os.path.join(carpeta, "subido_mapa_grupo_%s.jsonl" % GRUPO)
        self.ids, self.ops, self.vistos, self.no, self.malos = {}, {}, set(), {}, {}
        self.resueltos, self.muestra_bien, self.candado = set(), False, threading.RLock()
        if os.path.exists(self.ruta):
            with open(self.ruta, encoding="utf-8") as f:
                for linea in f:
                    try:
                        self._apuntar(json.loads(linea))
                    except (ValueError, KeyError):
                        continue  # la última línea de un corte

    def _apuntar(self, d):
        if "muestra_bien" in d:
            self.muestra_bien = d["muestra_bien"]
            return
        c = d["k"], d["crc"]
        if "id" in d:
            self.ids[c] = d["id"], d.get("t", 0)
            self.ops.pop(c, None)
            self.no.pop(c, None)
        elif "op" in d:
            self.ops[c] = d["op"]
        elif "sin_op" in d:
            self.ops.pop(c, None)
        elif "visto" in d:
            self.vistos.add(c)
        elif "no_aceptado" in d:
            self.no[c] = self.no.get(c, 0) + 1
            self.ops.pop(c, None)
        elif "rechazado" in d:
            self.malos[c] = str(d["rechazado"])
            self.resueltos.discard(c)
            self.ids.pop(c, None)
            self.ops.pop(c, None)
        elif "resuelto" in d:
            self.resueltos.add(c)

    def escribir(self, **d):
        d["t"] = int(time.time())
        with self.candado:
            # Una línea a medias por un corte no debe comerse la siguiente.
            corte = b""
            if os.path.exists(self.ruta) and os.path.getsize(self.ruta):
                with open(self.ruta, "rb") as f:
                    f.seek(-1, os.SEEK_END)
                    corte = b"" if f.read(1) == b"\n" else b"\n"
            with open(self.ruta, "ab") as f:
                f.write(corte + (json.dumps(d) + "\n").encode("utf-8"))
                f.flush()
                os.fsync(f.fileno())
            self._apuntar(d)

    def id(self, a):
        return self.ids.get((a.k, a.crc), (None, 0))[0]

    def rechazado(self, a):
        return (a.k, a.crc) in self.malos

    def avisos(self):
        """Los rechazos que nadie ha dado todavía por resueltos. Mientras haya uno no se sube nada."""
        return [(k, crc, n) for (k, crc), n in self.malos.items() if (k, crc) not in self.resueltos]


class Ritmo:
    """Reparte las peticiones: empieza despacio, acelera poco a poco y frena del todo cuando Roblox contesta 429."""

    def __init__(self, pausa=4.0, minima=1.2):
        self.pausa, self.minima, self.siguiente = pausa, minima, 0.0
        self.quejas, self.ultima_queja, self.candado = 0, 0.0, threading.Lock()

    def turno(self, parar):
        while not parar.is_set():
            with self.candado:
                ahora = time.monotonic()
                if ahora >= self.siguiente:
                    self.siguiente = ahora + self.pausa
                    return ahora
                falta = self.siguiente - ahora
            parar.wait(min(1.0, falta))
        raise InterruptedError

    def frenar(self, salida, pedido):
        """Devuelve los segundos de espera, o 0 si esa petición salió antes de haber frenado ya."""
        with self.candado:
            ahora = time.monotonic()
            self.siguiente = max(self.siguiente, ahora + pedido)
            if salida <= self.ultima_queja:
                return 0
            self.quejas += 1
            self.ultima_queja = ahora
            self.pausa = min(self.pausa * 1.5, 10)
            segundos = max(pedido, min(2 ** self.quejas, 600))
            self.siguiente = max(self.siguiente, ahora + segundos)
            return segundos

    def aceptada(self):
        with self.candado:
            self.quejas = 0
            self.pausa = max(self.minima, self.pausa * 0.98)


def despierto(si):
    """Evita que Windows suspenda el PC mientras se sube. La pantalla sí puede apagarse."""
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if si else 0x80000000)


class Subida:
    ESPERA = 180  # segundos entre la subida de un archivo y la comprobación de si lo moderaron
    VUELTAS = 5  # veces que se mira un archivo que sigue en revisión, antes de dejarlo para la próxima vez
    SEGUIDOS = 3  # fallos seguidos que hacen pensar que el problema no es de cada archivo

    def __init__(self, catalogo, estado, clave, avisar=print, a_la_vez=2, ritmo=None):
        self.cat, self.estado, self.clave, self.al_avisar, self.a_la_vez = catalogo, estado, clave, avisar, a_la_vez
        self.parar, self.ritmo, self.fatal = threading.Event(), ritmo or Ritmo(), None
        self.cola, self.candado, self.sin_mas = [], threading.Lock(), threading.Event()
        self.al_mirar = lambda faltan: None

    def avisar(self, texto):
        self.anotar(texto)
        self.al_avisar(texto)

    def anotar(self, texto):
        with self.estado.candado, open(os.path.join(os.path.dirname(self.estado.ruta), "registro.txt"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S  ") + texto.replace(self.clave or "\0", "***") + "\n")

    def _fatal(self, texto):
        with self.candado:
            self.fatal = self.fatal or Fatal(texto)
        self.parar.set()

    # --- HTTP

    def _pedir(self, metodo, url, cuerpo=None, tipo=None):
        espera, fallos, motivo = 2, 0, ""
        while fallos < 6:
            salida = self.ritmo.turno(self.parar) if metodo == "POST" else time.monotonic()
            if self.parar.is_set():
                raise InterruptedError
            cabeceras = {"x-api-key": self.clave}
            if tipo:
                cabeceras["Content-Type"] = tipo
            try:
                with urllib.request.urlopen(urllib.request.Request(url, cuerpo, cabeceras, method=metodo), timeout=180) as r:
                    respuesta = json.loads(r.read().decode("utf-8") or "{}")
                if metodo == "POST":
                    self.ritmo.aceptada()
                return respuesta
            except urllib.error.HTTPError as e:
                texto = e.read().decode("utf-8", "replace")[:400]
                if e.code == 429:
                    try:
                        pedido = max(0, int(float(e.headers.get("Retry-After"))))
                    except (TypeError, ValueError):
                        pedido = 0
                    if metodo == "POST":
                        segundos = self.ritmo.frenar(salida, pedido)
                        if segundos:
                            self.avisar("Roblox pide ir más despacio (429). Espero %d s y sigo solo." % segundos)
                    else:
                        self.parar.wait(max(pedido, 5))
                    continue
                if e.code in (401, 403) and re.search(r"moderat|suspend|banned|terminated", texto, re.I):
                    raise Fatal("Roblox tiene la cuenta parada por moderación. Entra en roblox.com para ver el aviso y no sigas subiendo. "
                                "Respuesta: " + texto) from None
                if e.code in (401, 403):
                    raise Fatal("Roblox no acepta la clave (%d). Tiene que ser del grupo %s, con Assets API en Read y Write y tu IP permitida. "
                                "Respuesta: %s" % (e.code, GRUPO, texto)) from None
                if metodo == "POST" and re.search(r"moderat|inappropriate", texto, re.I):
                    raise Rechazado("HTTP %d: %s" % (e.code, texto)) from None
                if e.code < 500:
                    raise (NoAceptado if metodo == "POST" else RuntimeError)("HTTP %d: %s" % (e.code, texto)) from None
                motivo = "HTTP %d" % e.code
            except (OSError, ValueError) as e:  # red cortada o respuesta a medias
                motivo = str(e)
            fallos += 1
            self.parar.wait(espera)
            espera = min(espera * 2, 60)
        raise ConnectionError("Roblox no responde tras varios intentos (%s)" % motivo)

    def _crear(self, a, contenido, nombre):
        ext = os.path.splitext(a.k)[1].lower()
        peticion = json.dumps({"assetType": a.tipo, "displayName": nombre[:50], "description": "Visionary map",
                               "creationContext": {"creator": {"groupId": GRUPO}}})
        limite = "----visionary" + uuid.uuid4().hex
        cuerpo = ('--%s\r\nContent-Disposition: form-data; name="request"\r\nContent-Type: application/json\r\n\r\n%s\r\n'
                  '--%s\r\nContent-Disposition: form-data; name="fileContent"; filename="%s"\r\nContent-Type: %s\r\n\r\n'
                  % (limite, peticion, limite, nombre + ext, TIPOS[ext])).encode("utf-8")
        cuerpo += contenido + ("\r\n--%s--\r\n" % limite).encode("ascii")
        op = self._pedir("POST", API + "/assets", cuerpo, "multipart/form-data; boundary=" + limite)
        return op, op.get("operationId") or op.get("path", "").split("/")[-1]

    @staticmethod
    def _moderacion(r):
        return str((r.get("moderationResult") or {}).get("moderationState", "")).upper()

    def _esperar(self, op, op_id):
        espera, limite = 2.0, time.monotonic() + 600
        while not op.get("done"):
            if time.monotonic() > limite:
                raise TimeoutError("Roblox sigue procesándolo: se mirará otra vez la próxima vez, sin volver a mandarlo")
            if self.parar.wait(espera):
                raise InterruptedError
            espera = min(espera * 1.6, 15)
            op = self._pedir("GET", "%s/operations/%s" % (API, op_id))
        if op.get("error"):
            texto = json.dumps(op["error"], ensure_ascii=False)[:300]
            raise (Rechazado if re.search(r"moderat|inappropriate", texto, re.I) else NoAceptado)(texto)
        r = op.get("response") or {}
        if not r.get("assetId"):
            raise NoAceptado("Roblox no devolvió el id: " + json.dumps(op)[:300])
        if "REJECTED" in self._moderacion(r):
            raise Rechazado(r["assetId"])
        return int(r["assetId"])

    # --- un archivo

    def _uno(self, a, nombre=None):
        """Lo sube, o pregunta por él si ya se mandó y no dio tiempo a saber su id."""
        e, op, op_id = self.estado, {}, self.estado.ops.get((a.k, a.crc))
        try:
            if not op_id:
                contenido = self.cat.contenido(a)
                op, op_id = self._crear(a, contenido, nombre or a.nombre)
                if not op_id:
                    raise NoAceptado("Roblox no devolvió la operación: " + json.dumps(op)[:300])
                e.escribir(k=a.k, crc=a.crc, op=op_id)
            n = self._esperar(op, op_id)
        except Rechazado as x:
            e.escribir(k=a.k, crc=a.crc, rechazado=str(x))
            self._moderado(a, x)
            raise
        except NoAceptado as x:
            e.escribir(k=a.k, crc=a.crc, no_aceptado=str(x)[:200])
            raise
        e.escribir(k=a.k, crc=a.crc, id=n)
        with self.candado:
            self.cola.append([time.monotonic() + self.ESPERA, a, n, 0])
        return n

    def _moderado(self, a, detalle):
        self._fatal("La moderación de Roblox rechazó \"%s\" (%s; %s). He parado toda la subida y ese archivo no se vuelve a mandar igual. "
                    "Mira el aviso en roblox.com y pásale este nombre a Claude para corregirlo y buscar otros parecidos." % (a.nombre, a.k, detalle))

    # --- la moderación que llega después

    def _mirar(self, a, n):
        """True si ya está comprobado, False si Roblox lo sigue revisando."""
        estado = self._moderacion(self._pedir("GET", "%s/assets/%d" % (API, n)))
        if "REJECTED" in estado:
            self.estado.escribir(k=a.k, crc=a.crc, rechazado=str(n))
            self._moderado(a, "id %d" % n)
            raise Rechazado(n)
        if "REVIEWING" in estado:
            return False
        self.estado.escribir(k=a.k, crc=a.crc, visto=estado or "SIN DATO")
        return True

    def _vigilar(self):
        """Mira cada archivo 3 minutos después de subirlo. Termina cuando no quedan y ya no se va a subir nada más."""
        while not self.parar.is_set():
            with self.candado:
                self.cola.sort(key=lambda x: x[0])
                toca = self.cola.pop(0) if self.cola and self.cola[0][0] <= time.monotonic() else None
                faltan = len(self.cola) + bool(toca)
            self.al_mirar(faltan)
            if not toca:
                if not faltan and self.sin_mas.is_set():
                    return
                self.parar.wait(min(1.0, self.ESPERA / 4))
                continue
            _, a, n, vueltas = toca
            try:
                if not self._mirar(a, n) and vueltas + 1 < self.VUELTAS:
                    with self.candado:
                        self.cola.append([time.monotonic() + self.ESPERA, a, n, vueltas + 1])
            except (Rechazado, InterruptedError):
                return
            except Fatal as x:
                return self._fatal(str(x))
            except Exception as x:  # noqa: BLE001 - se queda sin comprobar y se mira la próxima vez
                self.avisar("No pude comprobar %s: %s" % (a.nombre, x))
            self.parar.wait(0.3)

    def sin_ver(self):
        return [a for a in self.cat.archivos if self.estado.id(a) and (a.k, a.crc) not in self.estado.vistos]

    # --- todos

    def pendientes(self, archivos):
        """Lo que falta. Lo rechazado no sale nunca; lo que Roblox no aceptó dos veces, tampoco."""
        e = self.estado
        return [a for a in archivos if not e.id(a) and not e.rechazado(a) and e.no.get((a.k, a.crc), 0) < 2]

    def lanzar(self, archivos, progreso=lambda hechos, total: None):
        """Sube la lista en su orden. Devuelve [(archivo, motivo)] con lo que no se pudo."""
        if self.estado.avisos():
            raise Fatal("Hay un archivo moderado sin resolver: %s. Resuélvelo antes de seguir." % self.estado.avisos()[0][0])
        lista = self.pendientes(archivos)
        self.anotar("Empieza una subida de %d archivos." % len(lista))
        despierto(True)
        vigia = None
        try:
            # Primero, lo de la última vez que quedó sin comprobar: si hay un rechazo, no se sube nada más.
            for a in self.sin_ver():
                n, cuando = self.estado.ids[a.k, a.crc]
                falta = self.ESPERA - (time.time() - cuando)
                if falta > 0 or not self._mirar(a, n):
                    self.cola.append([time.monotonic() + max(falta, self.ESPERA / 4), a, n, 0])
            vigia = threading.Thread(target=self._vigilar, daemon=True)
            vigia.start()
            return self._todos(lista, progreso)
        except (Rechazado, InterruptedError):
            return []
        except Fatal as x:
            self._fatal(str(x))
            return []
        finally:
            self.sin_mas.set()
            if vigia:
                vigia.join()  # al parar acaba enseguida; si no, espera a que esté todo comprobado
            despierto(False)
            self.anotar("Fin: %s" % (self.fatal or ("parada." if self.parar.is_set() else "terminada.")))

    def _todos(self, lista, progreso):
        apartados = [a for a in lista if (a.k, a.crc) in self.estado.no]
        normales, total, hechos, seguidos = [a for a in lista if a not in apartados], len(lista), 0, 0
        for vuelta in (1, 2):
            red = []
            with futuros.ThreadPoolExecutor(self.a_la_vez) as grupo:
                cola, en_curso = iter(normales), {}
                while True:
                    while not self.parar.is_set() and len(en_curso) < self.a_la_vez:
                        a = next(cola, None)
                        if a is None:
                            break
                        en_curso[grupo.submit(self._uno, a)] = a
                    if not en_curso:
                        break
                    for f in futuros.wait(en_curso, return_when=futuros.FIRST_COMPLETED)[0]:
                        a = en_curso.pop(f)
                        try:
                            f.result()
                            hechos, seguidos = hechos + 1, 0
                            progreso(hechos, total)
                        except (InterruptedError, Rechazado):
                            pass
                        except Fatal as x:
                            self._fatal(str(x))
                        except NoAceptado as x:
                            seguidos += 1
                            apartados.append(a)
                            self.avisar("Aparto %s para el final: %s" % (a.nombre, x))
                            if seguidos >= self.SEGUIDOS:
                                self._fatal("Roblox no aceptó %d archivos seguidos. Paro por si es algo de todos y no de cada archivo." % seguidos)
                        except Exception as x:  # noqa: BLE001 - un archivo malo no debe parar a los demás
                            red.append((a, str(x) or type(x).__name__))
                            self.avisar("No se pudo subir %s: %s" % (a.nombre, red[-1][1]))
            if self.parar.is_set() or not red or vuelta == 2:
                break
            normales = [a for a, _ in red]
        fallos = red
        # Los apartados, de uno en uno y con un nombre neutro. Al primero que vuelva a fallar se dejan.
        for i, a in enumerate(apartados):
            if self.parar.is_set():
                break
            try:
                self._uno(a, "Visionary map %08x" % a.crc)
                hechos += 1
                progreso(hechos, total)
            except (InterruptedError, Rechazado):
                break
            except Fatal as x:
                self._fatal(str(x))
                break
            except Exception as x:  # noqa: BLE001
                fallos += [(a, str(x))] + [(b, "sin reintentar") for b in apartados[i + 1:]]
                self.avisar("Roblox tampoco aceptó %s con otro nombre: %s" % (a.nombre, x))
                break
        return fallos


class Candado:
    """Dos ventanas a la vez subirían lo mismo dos veces."""

    def __init__(self, carpeta=AQUI):
        self.f = open(os.path.join(carpeta, "abierta.lock"), "a+b")
        try:
            if os.name == "nt":
                import msvcrt
                self.f.seek(0)
                msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.f.close()
            raise Fatal("La ventana ya está abierta.") from None


# ------------------------------------------------------------------------------------------------ plugin de Studio

def _leer(*ruta):
    with open(os.path.join(*ruta), encoding="utf-8") as f:
        return f.read()


class _Arbol:
    def __init__(self):
        self.n = 0

    def item(self, clase, nombre, propiedades="", hijos=()):
        self.n += 1
        esc = nombre.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return ('<Item class="%s" referent="MAPA%d"><Properties><string name="Name">%s</string>%s</Properties>%s</Item>'
                % (clase, self.n, esc, propiedades, "".join(hijos)))

    def codigo(self, clase, nombre, fuente, hijos=()):
        return self.item(clase, nombre, '<ProtectedString name="Source"><![CDATA[%s]]></ProtectedString>' % fuente.replace("]]>", "]]]]><![CDATA[>"), hijos)

    def datos(self, nombre, texto):
        """Un texto largo, en trozos: un StringValue no admite más de 200.000 letras."""
        assert texto.isascii()
        trozos = [texto[i:i + 150000] for i in range(0, len(texto), 150000)]
        esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return self.item("Folder", nombre, hijos=[self.item("StringValue", "%03d" % i, '<string name="Value">%s</string>' % esc(t)) for i, t in enumerate(trozos)])


def montaje(cat, estado):
    """El texto del plugin con lo que hay subido, y cuántos modelos e imágenes lleva."""
    arbol, studio = _Arbol(), os.path.join(cat.carpeta, "studio")
    modelos, imagenes = {}, {k: "rbxassetid://%d" % n for k, n in cat.lisos.items()}
    fotos = {"base": {}, "central": {}}
    for a in cat.archivos:
        n = estado.id(a)
        if not n:
            continue
        nombre = os.path.splitext(a.k.split("/")[-1])[0]
        if a.tipo == "Model":
            modelos.setdefault(a.lote, []).append({"id": n, "archivo": nombre, "mallas": cat.mallas[a.k]})
        elif a.lote in fotos:
            fotos[a.lote][nombre] = "rbxassetid://%d" % n
        else:
            imagenes[nombre] = "rbxassetid://%d" % n
    # Los lugares nuevos usan pantallas de la base y de la central además de las suyas.
    nuevos = {os.path.splitext(a.k.split("/")[-1])[0] for a in cat.archivos if a.tipo == "Image" and a.lote in LUGARES}
    para_lugares = {**fotos["base"], **fotos["central"], **{k: v for k, v in imagenes.items() if k in nuevos}}
    total = {lote: sum(a.tipo == "Model" and a.lote == lote for a in cat.archivos) for lote in cat.lotes if lote != VARIANTES}
    subido = {"modelos": modelos, "imagenes": imagenes, "fotos": para_lugares, "total": total, "nombres": {k: cat.lotes[k] for k in total}}
    hijos, datos = [], [arbol.datos("subido", json.dumps(subido, separators=(",", ":")))]
    for nombre in sorted(os.listdir(studio)):
        if nombre.endswith(".server.lua"):  # apagado: dentro del plugin no corre, solo en el sitio donde se ponga
            hijos.append(arbol.item("Script", nombre[:-11], '<bool name="Disabled">true</bool><ProtectedString name="Source"><![CDATA[%s]]></ProtectedString>' % _leer(studio, nombre)))
        elif nombre.endswith(".lua"):
            hijos.append(arbol.codigo("Script" if nombre == "Panel.lua" else "ModuleScript", nombre[:-4], _leer(studio, nombre)))
    for nombre in sorted(os.listdir(os.path.join(studio, "datos"))):
        texto = _leer(studio, "datos", nombre)
        if nombre.endswith(".json"):
            datos.append(arbol.datos(nombre[:-5], json.dumps(json.loads(texto), separators=(",", ":"))))
        else:  # AirBase.rbxmx y NuclearPlant.rbxmx: el módulo que ya existía, con los ids de sus imágenes
            lote = {"AirBase.rbxmx": "base", "NuclearPlant.rbxmx": "central"}[nombre]
            tabla = "{ %s }" % ", ".join('["%s"] = "%s"' % kv for kv in sorted(fotos[lote].items()))
            texto, veces = re.subn(r"(\w+\.PICTURES = )\{\}", lambda m: m[1] + tabla, texto)
            assert veces == 1, nombre
            hijos.append(texto)
    cuerpo = arbol.item("Folder", "VisionaryMapa", hijos=hijos + [arbol.item("Folder", "Datos", hijos=datos)])
    return ('<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            'xsi:noNamespaceSchemaLocation="http://www.roblox.com/roblox.xsd" version="4">%s</roblox>' % cuerpo,
            sum(map(len, modelos.values())), len(imagenes) - len(cat.lisos) + sum(map(len, fotos.values())))


def preparar_studio(cat, estado):
    """Escribe el plugin junto a la ventana y lo copia donde Studio busca los suyos. Devuelve (modelos, imágenes, ruta o None)."""
    texto, modelos, imagenes = montaje(cat, estado)
    ruta = os.path.join(cat.carpeta, PLUGIN)
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)
    carpeta = os.environ.get("VISIONARY_PLUGINS")  # solo en las pruebas
    if not carpeta:
        roblox = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox")
        if not os.environ.get("LOCALAPPDATA") or not os.path.isdir(roblox):
            return modelos, imagenes, None
        carpeta = os.path.join(roblox, "Plugins")
    os.makedirs(carpeta, exist_ok=True)
    return modelos, imagenes, shutil.copyfile(ruta, os.path.join(carpeta, PLUGIN))
