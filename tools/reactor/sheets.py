"""One sheet for each floor of the main building: seen from above, with the name of each room, and three of its rooms.

sheets.py <folder with the pictures plan_N.jpg and room_N_M.jpg> <folder of the sheets>
sheets.py <folder with pictures> <folder of the sheets> militar | zonas | lago | parecidos -- for those of GROUPS, by pairs. For the Python of the computer, with PIL.
"""

import sys

from PIL import Image, ImageDraw, ImageFont

WIDE = 246  # Studs that the plan covers from side to side.
FLOORS = {
    1: ("Piso 1 · Entrada, control, vestidores y descontaminación", [
        ("Vestíbulo", 8, -48), ("Zona controlada", 6, -16), ("Vestidor A", -104, -48), ("Vestidor B", -46, -48), ("Ropa limpia", -75, -4), ("Control de seguridad", 101, -38), ("Guardias", 66, -40), ("Ropa contaminada", -104, 60),
        ("Se quitan la ropa", -69, 48), ("Duchas", -36, 58), ("Se visten", -11, 48), ("Dosimetría", 24, 32), ("Sala de conteo", 27, 57), ("Muelle de carga", 84, 32), ("Escalera", -96, 25), ("Escalera", 107, 5)],
        ("El vestíbulo y los arcos de dosimetría", "Antes de las duchas de descontaminación", "Control de seguridad")),
    2: ("Piso 2 · Seguridad", [
        ("Cámaras", -92, -30), ("Servidores", -109, -6), ("Comedor de guardias", -26, -8), ("Dormitorio", -26, -58), ("Sala de instrucciones", 28, -30), ("Enfermería de radiación", 70, -44), ("Aislamiento", 104, -52),
        ("Armería (tras las rejas)", -45, 47), ("Entrada de la armería", -40, 29), ("Celdas", 37, 45), ("Archivo", 98, 34), ("Escalera", -96, 25), ("Escalera", 107, 5)],
        ("La sala de cámaras", "La armería, con rejas de pared a pared y un solo acceso", "Las celdas")),
    3: ("Piso 3 · Turbinas, generadores y bombas", [
        ("Turbina 1", -60, -60), ("Turbina 2", 52, -60), ("Sala de turbinas", 60, -20), ("Control de turbinas", -33, -7), ("Bombas", -40, 38), ("Generadores", 66, 40), ("Escalera", -96, 25), ("Escalera", 107, 5)],
        ("La sala de turbinas", "Las bombas de agua", "Los generadores de emergencia")),
    4: ("Piso 4 · Laboratorio, uranio y residuos", [
        ("Combustible de uranio", -82, -62), ("Control del uranio", -82, -8), ("Laboratorio", 10, -24), ("Sala limpia", 91, -20), ("Muestras", 91, -58), ("Residuos radiactivos", -52, 44), ("Entrada", -30, 26), ("Celdas calientes: control", 66, 32),
        ("Celda 1", 35, 68), ("Celda 2", 71, 68), ("Celda 3", 105, 68), ("Puente al reactor 1", -104, 9), ("Escalera", -96, 25), ("Escalera", 107, 5)],
        ("El almacén de uranio", "Los residuos, con un barril que se derramó", "El laboratorio")),
    5: ("Piso 5 · Centro de mando y dirección", [
        ("Mando del reactor 1", -75, -20), ("Mando del reactor 2 (en ruinas)", -62, 56), ("Galería", -112, -36), ("Puerta blindada", -99, 9.6), ("Sala de crisis", 25, -22), ("Secretaría", 84, -14), ("Dirección", 84, -44), ("Servidores", 55, 60), ("Control de servidores", 55, 28), ("Escalera", -96, 25), ("Escalera", 107, 5)],
        ("La sala de crisis", "El mando del reactor 2, en ruinas", "La sala de servidores")),
}
GROUPS = {
    "militar": {
        "1_Puesto_de_mando_y_contencion": ("Puesto de mando y línea de contención", (("m1", "El puesto de mando, junto al control radiactivo"), ("m2", "Adentro: el plano de la planta, las radios y la última orden"), ("m3", "La línea de contención, con su nido de sacos"), ("m4", "Donde se quedó: solo estacas y cinta"))),
        "2_Helicoptero_y_bomberos": ("El helicóptero caído y los bomberos", (("h1", "Cayó junto a la chimenea 2, con el balde de agua al lado"), ("h2", "Quemado, partido en dos y con el surco que abrió"), ("h3", "Uno de los camiones, con las mangueras tendidas"), ("h4", "Otro de los camiones, calcinado"))),
        "3_Evacuacion_y_triaje": ("La evacuación que falló y el triaje", (("e1", "El primer bus quedó atravesado y nadie más pudo salir"), ("e2", "Las filas, el registro y el equipaje abandonado"), ("e3", "El triaje junto a la zona médica, por colores"), ("e4", "Una de las carpas"))),
        "4_Campamento_de_los_Visionarios": ("El campamento de los Visionarios", (("c1", "Muro de láminas, contenedores, autos y buses"), ("g2", "La entrada del este"), ("c3", "Desde arriba"), ("c4", "La fogata y el mástil"), ("c5", "El sitio del jefe"), ("c6", "Lo que se llevaron del convoy"))),
        "5_Pisos_abandonados": ("Los pisos 1 a 4, abandonados y saqueados", (("a1", "Piso 1: la evacuación apurada"), ("a3", "Piso 1: el pasillo"), ("a4", "Piso 1: vestidor saqueado"), ("b1", "Piso 2: la barricada a medio hacer"), ("b3", "Piso 2: enfermería"), ("b4", "Piso 2: sala de cámaras"), ("f3", "Piso 3: bombas"), ("d2", "Piso 4: laboratorio"))),
    },
    "zonas": {
        "1_Control_radiactivo": ("Control radiactivo", (("r1", "Entre el lado contaminado y el limpio"), ("r2", "Donde dejaban la ropa"), ("r3", "Las duchas"), ("r4", "Los arcos de dosimetría, antes de salir"), ("r5", "El lavado de vehículos, con uno a medio lavar"), ("r6", "El lavado, visto desde el lado contaminado"))),
        "2_Zona_medica": ("Zona médica, de dos pisos", (("p1", "El edificio, con su entrada de emergencias"), ("p2", "La recepción"), ("p3", "La sala de camas"), ("p4", "Uno de los quirófanos"), ("p5", "Piso 2: aislamiento, cada cama tras un vidrio"), ("p6", "Piso 2: laboratorio"))),
        "3_Bomberos_y_helipuerto": ("Bomberos y helipuerto", (("i1", "La estación, con la torre para secar mangueras"), ("i2", "El helipuerto"), ("i3", "El único camión que no salió"), ("i4", "La sala de alarmas"))),
        "4_Combustible_gastado": ("Almacén de combustible gastado", (("u1", "Por fuera"), ("u2", "La piscina, con la grúa detenida a medio camino"), ("u3", "Los contenedores y las bombas"), ("u4", "El control, tras una puerta blindada"))),
        "5_Talleres_y_almacen": ("Talleres y almacén", (("t1", "Por fuera"), ("t2", "El rotor de una turbina, en reparación"), ("t3", "La nave de máquinas"), ("t4", "El almacén, con una jaula para lo valioso"))),
        "6_Subestacion_y_tanques": ("Subestación eléctrica y tanques de agua", (("s1", "La subestación y sus líneas"), ("s2", "Un transformador, entre muros contra incendio"), ("s3", "Los tres tanques; al primero se puede subir"), ("s4", "Las tuberías que los unen"))),
        "7_Residuos_vehiculos_y_autos": ("Residuos, vehículos de los liquidadores y parqueadero", (("w1", "Residuos: bóvedas, zanjas y barriles regados"), ("w2", "Lo que se derramó"), ("w3", "Los vehículos contaminados, en filas"), ("w4", "Entre las filas"), ("w5", "El parqueadero del turno de noche"), ("w6", "Nadie volvió por los autos"))),
        "8_Arreglos": ("Lo que se corrigió", (("x1", "El helicóptero, con ventanas, puertas y estructura a la vista"), ("x3", "Una de sus palas, clavada en el suelo"), ("x2", "La parte trasera del camión de bomberos"), ("x4", "Los postes, de acero liso"))),
    },
    "lago": {
        "1_Antes_y_despues": ("El lago tóxico: antes y después", (("antes_E", "Antes, desde arriba"), ("E", "Ahora: orilla con bandas, fondo oscuro y mancha del canal"), ("antes_A", "Antes, desde el sur"), ("A", "Ahora"), ("antes_B", "Antes, visto desde el canal"), ("B", "Ahora"))),
        "2_Antes_y_despues": ("El lago tóxico: antes y después", (("antes_D", "Antes, desde el este"), ("D", "Ahora: la estación, el muelle y la orilla seca"), ("antes_F", "Antes, desde el suroeste"), ("F", "Ahora: la cerca, con los avisos hacia afuera"))),
        "3_Muelle_y_estacion": ("El muelle de muestras y la estación de medición", (("p1", "La estación, el muelle y la regla del nivel"), ("p2", "El muelle cedió por la punta; el bote se hundió"), ("p4", "Los frascos de agua que nadie recogió"), ("p3", "Adentro de la estación, con cosas para saquear"))),
        "4_Camion_canal_y_orilla": ("El camión atascado, la boca del canal y la orilla", (("t1", "El camión de los liquidadores, hundido en el barro"), ("t2", "Rompió la cerca; se ven los surcos y el cable"), ("o2", "El lodo que trajo el canal y las boyas de contención rotas"), ("o1", "Lo mismo, desde la orilla norte"), ("v2", "Barro agrietado, juncos secos y una boya varada"), ("w1", "La cerca y sus avisos"))),
    },
    "parecidos": {
        "6_1_Parecidos_corregidos": ("Lo que se parecía a algo prohibido: antes y después", (
            ("antes_p", "Antes: la nieve de las cámaras 3 y 5 se parecía a un QR"), ("p", "Ahora: fondo liso, con NO SIGNAL"),
            ("antes_b", "Antes: mangueras enrolladas en la pared de los bomberos"), ("b", "Ahora: 5 gabinetes cerrados"),
            ("antes_c", "Antes: la malla usaba un mapa de metal en blanco y negro"), ("c", "Ahora: la misma malla, sin ese mapa"),
            ("antes_d", "Antes: cobre con pátina, con otro mapa en blanco y negro"), ("d", "Ahora: cobre liso, sin ese mapa"))),
    },
}
type_ = lambda size: ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", size)


def tag(d, x, y, words, font, fill="white", back=(18, 22, 26)):
    a, b, c, e = d.textbbox((x, y), words, font=font, anchor="mm")
    d.rounded_rectangle((a - 9, b - 6, c + 9, e + 6), 6, fill=back, outline=(240, 190, 40), width=2)
    d.text((x, y), words, font=font, fill=fill, anchor="mm")


def main(source, target):
    for n, (title, rooms, captions) in FLOORS.items():
        plan = Image.open(f"{source}/plan_{n}.jpg").convert("RGB")
        w, h = plan.size
        d = ImageDraw.Draw(plan)
        for words, x, y in rooms:
            tag(d, w / 2 + x * w / WIDE, h / 2 - y * w / WIDE, words, type_(17 if words == "Escalera" else 23))
        third = w // 3
        small = [Image.open(f"{source}/room_{n}_{i}.jpg").convert("RGB") for i in range(1, 4)]
        small = [s.resize((third, s.height * third // s.width), Image.LANCZOS) for s in small]
        out = Image.new("RGB", (w, 84 + h + small[0].height), (18, 22, 26))
        out.paste(plan, (0, 84))
        d = ImageDraw.Draw(out)
        d.text((28, 42), title, font=type_(42), fill="white", anchor="lm")
        for i, (s, words) in enumerate(zip(small, captions)):
            out.paste(s, (i * third, 84 + h))
            d.rectangle((i * third, out.height - 34, (i + 1) * third, out.height), fill=(18, 22, 26))
            d.text((i * third + 12, out.height - 17), words, font=type_(20), fill="white", anchor="lm")
        out.save(f"{target}/Piso_{n}.jpg", quality=84, optimize=True)
        print(n, out.size)


def pairs(source, target, group):
    w, h, bar, dark = 1000, 562, 34, (18, 22, 26)
    for name, (title, some) in GROUPS[group].items():
        out = Image.new("RGB", (2 * w + 6, 84 + (len(some) + 1) // 2 * (h + bar)), dark)
        d = ImageDraw.Draw(out)
        d.text((28, 42), title, font=type_(42), fill="white", anchor="lm")
        for i, (key, words) in enumerate(some):
            x, y = i % 2 * (w + 6), 84 + i // 2 * (h + bar)
            out.paste(Image.open(f"{source}/{key}.jpg").convert("RGB").resize((w, h), Image.LANCZOS), (x, y))
            d.text((x + 12, y + h + bar // 2), words, font=type_(21), fill="white", anchor="lm")
        out.save(f"{target}/{name}.jpg", quality=82, optimize=True)
        print(name, out.size)


if __name__ == "__main__":
    pairs(*sys.argv[1:4]) if len(sys.argv) > 3 else main(*sys.argv[1:3])
