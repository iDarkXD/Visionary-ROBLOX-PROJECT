#!/usr/bin/env python3
"""La ventana que sube a Roblox el mapa de Visionary. Se abre con "Subir el mapa.bat". Python 3.8 o superior.
La clave se pega en la ventana, solo vive en la memoria y no se guarda en ningún archivo."""
import queue
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

import nucleo


def duracion(segundos):
    m = int(segundos / 60 + 0.5)
    return "%d h %02d min" % (m // 60, m % 60) if m >= 60 else "%d min" % max(1, m)


class Ventana:
    def __init__(self):
        self.cat, self.estado = nucleo.Catalogo(), nucleo.Estado()
        self.subida, self.cola, self.ocupada, self.filas, self.faltan_ver = None, queue.Queue(), False, {}, 0
        self.raiz = tk.Tk()
        self.raiz.title("Visionary: subir el mapa a Roblox")
        self.raiz.minsize(820, 660)
        self._construir()
        self.raiz.protocol("WM_DELETE_WINDOW", self._cerrar)
        self.raiz.after(100, self._atender)
        self.pintar(marcar=True)

    def _construir(self):
        marco = ttk.Frame(self.raiz, padding=12)
        marco.pack(fill="both", expand=True)
        marco.columnconfigure(0, weight=1)

        cuenta = ttk.LabelFrame(marco, text="Cuenta", padding=8)
        cuenta.grid(row=0, column=0, sticky="ew")
        cuenta.columnconfigure(2, weight=1)
        ttk.Label(cuenta, text="Dueño: grupo " + nucleo.GRUPO).grid(row=0, column=0, padx=(0, 16))
        ttk.Label(cuenta, text="Clave de Roblox:").grid(row=0, column=1, padx=(0, 4))
        self.clave = tk.StringVar()
        ttk.Entry(cuenta, textvariable=self.clave, show="•").grid(row=0, column=2, sticky="ew")
        ttk.Label(cuenta, text="Assets API, con Read y Write. No se guarda: hay que pegarla cada vez que abras la ventana.").grid(
            row=1, column=0, columnspan=3, sticky="w", pady=(6, 0))

        lotes = ttk.LabelFrame(marco, text="Qué subir", padding=8)
        lotes.grid(row=1, column=0, sticky="ew", pady=10)
        lotes.columnconfigure(0, weight=1)
        for col, texto in enumerate(("", "Modelos", "Imágenes", "Subidos", "Comprobados")):
            ttk.Label(lotes, text=texto).grid(row=0, column=col, sticky="e", padx=10)
        for i, (lote, nombre) in enumerate(self.cat.lotes.items(), 1):
            marcado = tk.BooleanVar(value=False)
            casilla = ttk.Checkbutton(lotes, text=nombre, variable=marcado, command=self._contar)
            casilla.grid(row=i, column=0, sticky="w")
            celdas = [ttk.Label(lotes) for _ in range(4)]
            for col, c in enumerate(celdas, 1):
                c.grid(row=i, column=col, sticky="e", padx=10)
            self.filas[lote] = marcado, celdas

        botones = ttk.Frame(marco)
        botones.grid(row=2, column=0, sticky="ew")
        self.b_muestra = ttk.Button(botones, text="1. Subir una muestra", command=lambda: self.subir(True))
        self.b_bien = ttk.Button(botones, text="La muestra se ve bien", command=self.muestra_bien)
        self.b_todo = ttk.Button(botones, text="2. Subir lo marcado", command=lambda: self.subir(False))
        self.b_studio = ttk.Button(botones, text="3. Preparar Studio", command=self.studio)
        self.b_parar = ttk.Button(botones, text="Parar", command=self.parar)
        self.b_resuelto = ttk.Button(botones, text="Ya resolví el aviso", command=self.resuelto)
        for i, b in enumerate((self.b_muestra, self.b_bien, self.b_todo, self.b_studio, self.b_parar, self.b_resuelto)):
            b.grid(row=0, column=i, padx=(0, 6))

        self.barra = ttk.Progressbar(marco)
        self.barra.grid(row=3, column=0, sticky="ew", pady=(10, 4))
        self.linea = ttk.Label(marco, wraplength=780, justify="left")
        self.linea.grid(row=4, column=0, sticky="w")
        caja = ttk.Frame(marco)
        caja.grid(row=5, column=0, sticky="nsew", pady=(6, 0))
        marco.rowconfigure(5, weight=1)
        caja.columnconfigure(0, weight=1)
        caja.rowconfigure(0, weight=1)
        self.texto = tk.Text(caja, height=8, wrap="word", state="disabled")
        self.texto.grid(row=0, column=0, sticky="nsew")
        barra = ttk.Scrollbar(caja, command=self.texto.yview)
        barra.grid(row=0, column=1, sticky="ns")
        self.texto["yscrollcommand"] = barra.set

    def escribir(self, texto):
        self.texto["state"] = "normal"
        self.texto.insert("end", texto + "\n")
        self.texto["state"] = "disabled"
        self.texto.see("end")

    # --- los hilos dejan funciones en la cola y la ventana las ejecuta

    def _atender(self):
        try:
            while True:
                self.cola.get_nowait()()
        except queue.Empty:
            pass
        self.raiz.after(100, self._atender)

    def _trabajar(self, tarea, al_acabar):
        self.ocupada = True
        self._botones()

        def hilo():
            try:
                r = tarea()
                fin = lambda: al_acabar(r)
            except Exception as e:  # noqa: BLE001 - se enseña en la ventana
                texto = str(e) if isinstance(e, nucleo.Fatal) else "%s: %s" % (type(e).__name__, e)
                fin = lambda: self._error(texto)

            def acabar():
                self.ocupada = False
                self.pintar()
                fin()

            self.cola.put(acabar)

        threading.Thread(target=hilo, daemon=True).start()

    def _error(self, texto):
        self.linea["text"] = "Parado."
        self.escribir(texto)
        messagebox.showerror("Visionary", texto)

    # --- recuento

    def muestra_lista(self):
        e = self.estado
        return all(e.id(a) and (a.k, a.crc) in e.vistos for a in self.cat.muestra())

    def _botones(self):
        libre, avisos = not self.ocupada, self.estado.avisos()
        muestra = not all(self.estado.id(a) for a in self.cat.muestra())
        for b, si in ((self.b_muestra, libre and not avisos and (muestra or not self.muestra_lista())),
                      (self.b_bien, libre and not avisos and self.muestra_lista() and self.estado.muestra_bien < self.cat.tanda),
                      (self.b_todo, libre and not avisos and self.estado.muestra_bien >= self.cat.tanda),
                      (self.b_studio, libre), (self.b_parar, not libre and self.subida and not self.subida.parar.is_set())):
            b["state"] = "normal" if si else "disabled"
        self.b_resuelto.grid() if avisos and libre else self.b_resuelto.grid_remove()

    def pintar(self, marcar=False):
        e, primero = self.estado, True
        for lote, (marcado, celdas) in self.filas.items():
            suyos = self.cat.de(lote)
            subidos = sum(bool(e.id(a)) for a in suyos)
            vistos = sum(bool(e.id(a)) and (a.k, a.crc) in e.vistos for a in suyos)
            for celda, n in zip(celdas, (sum(a.tipo == "Model" for a in suyos), sum(a.tipo == "Image" for a in suyos), subidos, vistos)):
                celda["text"] = str(n)
            if marcar and primero and subidos < len(suyos):  # por lotes: empieza marcado el primero que falta
                marcado.set(True)
                primero = False
        self._botones()
        self._contar()

    def _contar(self):
        if self.ocupada:
            return
        s = nucleo.Subida(self.cat, self.estado, "")
        avisos = self.estado.avisos()
        if avisos:
            self.linea["text"] = "Todo parado: Roblox moderó %s. Resuelve el aviso o la apelación antes de seguir." % avisos[0][0]
        elif self.estado.muestra_bien < self.cat.tanda and not self.muestra_lista():
            self.linea["text"] = "Primero, la muestra: %d archivos por subir." % len(s.pendientes(self.cat.muestra()))
        elif self.estado.muestra_bien < self.cat.tanda:
            self.linea["text"] = "La muestra está subida y comprobada. Pulsa 3, mírala en un lugar de prueba del grupo y, si se ve bien, dilo con el botón."
        else:
            faltan = s.pendientes(self.elegidos())
            self.linea["text"] = "%d archivos por subir de lo marcado (%d MB)." % (len(faltan), sum(a.largo for a in faltan) / 1e6 + 0.5)

    def elegidos(self):
        return [a for lote, (marcado, _) in self.filas.items() if marcado.get() for a in self.cat.de(lote)]

    # --- acciones

    def subir(self, muestra):
        clave = self.clave.get().strip()
        if self.ocupada:
            return
        if not clave:
            messagebox.showinfo("Visionary", "Falta pegar la clave de Roblox. El LEEME explica cómo crearla.")
            return
        if not muestra and self.estado.muestra_bien < self.cat.tanda:
            return
        s = self.subida = nucleo.Subida(self.cat, self.estado, clave, avisar=lambda t: self.cola.put(lambda: self.escribir(t)))
        archivos = self.cat.muestra() if muestra else self.elegidos()
        n, sin_ver = len(s.pendientes(archivos)), len(s.sin_ver())
        if not n and not sin_ver:
            self.escribir("No queda nada por subir de lo elegido.")
            return
        if not muestra and n and not messagebox.askyesno("Visionary", "Voy a subir %d archivos al grupo %s. ¿Empiezo?" % (n, nucleo.GRUPO)):
            return
        self.barra.configure(maximum=max(1, n), value=0)
        self.linea["text"] = "Subiendo %d archivos..." % n
        inicio, visto = time.time(), [None]

        def progreso(hechos, total):
            falta = (time.time() - inicio) / hechos * (total - hechos)

            def pintar():
                self.barra["value"] = hechos
                self.pintar()
                self.linea["text"] = "%d de %d. Faltan unos %s." % (hechos, total, duracion(falta))
            self.cola.put(pintar)

        def mirar(faltan):
            if s.sin_mas.is_set() and faltan != visto[0]:
                visto[0] = faltan
                self.cola.put(lambda: (self.pintar(), self.linea.configure(
                    text="Ya no queda nada por mandar. Compruebo si Roblox modera algo: faltan %d. No cierres todavía." % faltan)))

        s.al_mirar = mirar

        def fin(fallos):
            if s.fatal:
                return self._error(str(s.fatal))
            if s.parar.is_set():
                self.escribir("Parado. Al volver a pulsar el botón sigue donde se quedó.")
            elif s.sin_ver():
                self.escribir("Terminado, pero Roblox sigue revisando %d archivos. Vuelve a pulsar el botón en un rato para mirarlos." % len(s.sin_ver()))
            else:
                self.escribir("Terminado: todo lo subido está comprobado y nada moderado.")
            if fallos:
                self.escribir("%d no se pudieron subir: %s." % (len(fallos), ", ".join(a.nombre for a, _ in fallos[:5])))

        self._trabajar(lambda: s.lanzar(archivos, progreso), fin)

    def parar(self):
        if self.subida:
            self.subida.parar.set()
            self._botones()
            self.linea["text"] = "Parando..."

    def muestra_bien(self):
        if messagebox.askyesno("Visionary", "¿Montaste la muestra en un lugar de prueba del grupo y todo se ve bien: derecho, con su tamaño y con sus texturas?"):
            self.estado.escribir(muestra_bien=self.cat.tanda)
            self.pintar(marcar=True)

    def resuelto(self):
        avisos = self.estado.avisos()
        if messagebox.askyesno("Visionary", "Roblox moderó:\n\n%s\n\n¿Ya está resuelto el aviso o la apelación, y corregido lo que se le parece? "
                               "Ese archivo no se volverá a mandar igual." % "\n".join(k for k, _, _ in avisos)):
            for k, crc, _ in avisos:
                self.estado.escribir(k=k, crc=crc, resuelto=True)
            self.pintar()

    def studio(self):
        def fin(r):
            modelos, imagenes, ruta = r
            if not modelos:
                return self.escribir("Todavía no hay ningún modelo subido, así que no hay nada que montar.")
            self.escribir("Plugin listo, con %d modelos y %d imágenes. %s" % (modelos, imagenes, (
                "Cierra Studio, vuelve a abrirlo y pulsa Plugins > Visionary > Montar el mapa.") if ruta else
                "No encuentro la carpeta de Roblox: copia %s a la carpeta de plugins de Studio." % nucleo.PLUGIN))
        self.subida = None
        self._trabajar(lambda: nucleo.preparar_studio(self.cat, self.estado), fin)

    def _cerrar(self):
        if self.ocupada and self.subida:
            if not messagebox.askyesno("Visionary", "Todavía estoy subiendo o comprobando. ¿Paro y cierro? La próxima vez sigue donde se quedó."):
                return
            self.subida.parar.set()
        self.raiz.destroy()


def main():
    try:
        candado = nucleo.Candado()
    except nucleo.Fatal as e:
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showinfo("Visionary", str(e))
        return 0
    Ventana().raiz.mainloop()
    candado.f.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
