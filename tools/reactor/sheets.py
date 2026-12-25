"""One sheet for each floor of the main building: seen from above, with the name of each room, and three of its rooms.

sheets.py <folder with the pictures plan_N.jpg and room_N_M.jpg> <folder of the sheets>. For the Python of the computer, with PIL.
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


if __name__ == "__main__":
    main(*sys.argv[1:3])
