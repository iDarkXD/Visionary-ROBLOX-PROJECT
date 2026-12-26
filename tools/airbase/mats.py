"""Materials of the base. Each short name says which texture of the game it wears, its dye and the studs that a tile covers.

The Blender material is called as the MaterialVariant of the place ("ConcretoReforzado_Gris_0"), with its dye after it.
VISIONARY_TEXTURES is the folder with the images of the texture packs; pictures (screens, boards) are in ./pictures.
"""

import glob
import os

import bpy

TEXTURES = os.environ.get("VISIONARY_TEXTURES", "")
PICTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures")

# name: (texture, dye, studs of a tile)
TABLE = {
    # Outside: concrete, as in the walls of the references.
    "wall": ("ConcretoReforzado_Gris", None, 16),
    "wall_warm": ("ConcretoReforzado_Arena", None, 16),
    "wall_dark": ("ConcretoReforzado_Oscuro", None, 16),
    "band": ("ConcretoEncofrado_BlancoTotal", "3F5A49", 14),
    "band_red": ("ChapaRemachada_BlancoTotal", "A5402F", 10),
    "smooth": ("ConcretoPulido_GrisClaro", None, 20),
    "coping": ("ConcretoPulido_BlancoTotal", "B9B6AC", 14),
    "slab": ("ConcretoDesgastado_Gris", None, 26),
    "runway": ("ConcretoDesgastado_Oscuro", None, 34),
    "asphalt": ("Pavimento_Negro", None, 22),
    "asphalt_old": ("Pavimento_GrisGastado", None, 26),
    "walk": ("ConcretoArmado_Gris", None, 14),
    "gravel": ("Grava_Beige", None, 12),
    "earth": ("Tierra_Marron", None, 40),
    "ground": ("TierraSeca_Ocre", None, 60),
    "grass": ("Pasto_Seco", "CDD0B8", 22),
    "paint_white": ("ConcretoPulido_BlancoTotal", "E4E2DA", 12),
    "paint_yellow": ("ConcretoPulido_BlancoTotal", "D9A521", 12),
    "paint_red": ("ConcretoPulido_BlancoTotal", "A8322A", 12),
    "paint_green": ("ConcretoPulido_BlancoTotal", "46604F", 12),
    "paint_black": ("ConcretoPulido_BlancoTotal", "23262A", 12),
    # Metal
    "steel": ("AceroSolido_Grafito", None, 8),
    "steel_light": ("AceroGalvanizado_Natural", None, 7),
    "steel_dark": ("BunkerAceroNegro_NegroMate", None, 7),
    "steel_green": ("ChapaRemachada_BlancoTotal", "4A5B4B", 9),
    "steel_grey": ("ChapaRemachada_BlancoTotal", "8E9698", 9),
    "steel_white": ("ChapaRemachada_BlancoTotal", "D8D8D2", 9),
    "steel_yellow": ("BunkerAceroNegro_BlancoTotal", "D6A11F", 7),
    "steel_red": ("BunkerAceroNegro_BlancoTotal", "A33327", 7),
    "steel_navy": ("BunkerAceroNegro_BlancoTotal", "49586A", 7),
    "tank_plate": ("ChapaRemachada_BlancoTotal", "A7B4BA", 16),
    "steel_slate": ("BunkerAceroNegro_BlancoTotal", "6E7780", 7),
    "steel_sand": ("BunkerAceroNegro_BlancoTotal", "B9A57F", 7),
    "steel_olive": ("BlindajeMilitar_VerdeOliva", None, 9),
    "armor": ("BlindajeMilitar_GrisNaval", None, 10),
    "rust": ("MetalOxidado_Marron", None, 8),
    "corrugated": ("ChapaCorrugada_Zinc", None, 12),
    "corrugated_green": ("AceroCorten_BlancoTotal", "56685A", 10),
    "corrugated_rust": ("AceroCorten_BlancoTotal", "A29C92", 10),
    "plate": ("PlanchaDiamantada_Acero", None, 5),
    "plate_yellow": ("PlanchaDiamantada_Amarilla", None, 5),
    "grate": ("RejillaMetalica_Galvanizada", None, 4),
    "grate_dark": ("RejillaMetalica_Negra", None, 4),
    "mesh": ("MallaTitanio_Negra", None, 5),
    "vent": ("BunkerVentilacion_Grafito", None, 5),
    "vent_white": ("BunkerVentilacion_BlancoMate", None, 5),
    "duct": ("BunkerDucto_Galvanizado", None, 7),
    "copper": ("AceroSolido_Natural", "B8754C", 6),  # Not CobrePatina: see PLAIN.
    "brass": ("Laton_Viejo", None, 3),
    "alloy": ("AluminioCepillado_Natural", None, 6),
    "iron": ("HierroFundido_Negro", None, 6),
    "armor_sand": ("BlindajeMilitar_Arena", None, 9),
    # Inside
    "plaster": ("PlacaYeso_Blanco", None, 16),
    "plaster_cream": ("PlacaYeso_Crema", None, 16),
    "plaster_blue": ("PlacaYeso_GrisAzulado", None, 16),
    "two_tone": ("BunkerParedDosTonos_BlancoGrafito", None, 16),
    "bunker": ("BunkerConcreto_GrisClaro", None, 14),
    "bunker_dark": ("BunkerConcreto_Grafito", None, 14),
    "blast": ("BunkerMuroAntiexplosion_GrisClaro", None, 16),
    "panel": ("BunkerMamparo_GrisClaro", None, 12),
    "panel_dark": ("BunkerMamparo_Grafito", None, 12),
    "foam": ("EspumaAcustica_Antracita", None, 6),
    "padded": ("BunkerParedAcolchada_Arena", None, 7),
    "tile": ("AzulejoBano_Blanco", None, 8),
    "tile_mint": ("AzulejoBano_Menta", None, 8),
    "ceiling": ("BunkerTechoPaneles_BlancoMate", None, 12),
    "ceiling_dark": ("BunkerTechoPaneles_Grafito", None, 12),
    "epoxy": ("BunkerPisoEpoxico_GrisClaro", None, 20),
    "epoxy_dark": ("BunkerPisoEpoxico_Grafito", None, 20),
    "epoxy_white": ("BunkerPisoEpoxico_BlancoMate", None, 20),
    "epoxy_green": ("BunkerPisoEpoxico_BlancoTotal", "6F8573", 20),
    "floor_dark": ("ConcretoPulido_Grafito", None, 22),
    "terrazzo": ("Terrazo_Claro", None, 14),
    "terrazzo_dark": ("Terrazo_Oscuro", None, 14),
    "tech_floor": ("BunkerPisoTecnico_Grafito", None, 8),
    "rubber": ("GomaAntideslizante_Negra", None, 4),
    "carpet": ("Alfombra_AzulNoche", None, 10),
    "carpet_red": ("Alfombra_RojoVino", None, 10),
    "carpet_grey": ("Alfombra_Antracita", None, 10),
    "wood": ("MaderaNogal_Natural", None, 9),
    "wood_dark": ("MaderaNogal_Oscuro", None, 9),
    "wood_light": ("MaderaPino_Natural", None, 7),
    "wood_old": ("MaderaEnvejecida_Marron", None, 7),
    "plywood": ("MaderaAbedul_Natural", None, 9),
    "leather": ("Cuero_NegroMate", None, 3),
    "leather_brown": ("Cuero_Marron", None, 3),
    # Cloth, plastic and small things
    "canvas": ("LonaMilitar_VerdeOliva", None, 6),
    "canvas_grey": ("LonaMilitar_GrisOscuro", None, 6),
    "sheet": ("LonaMilitar_BlancoTotal", "D9D6CB", 6),
    "towel": ("LonaMilitar_BlancoTotal", "7FA3A0", 4),
    "blue_cloth": ("TejidoBalistico_BlancoTotal", "5B86A8", 3),
    "ballistic": ("TejidoBalistico_VerdeOliva", None, 3),
    "ballistic_tan": ("TejidoBalistico_Coyote", None, 3),
    "ballistic_black": ("TejidoBalistico_NegroMate", None, 3),
    "ballistic_grey": ("TejidoBalistico_BlancoTotal", "6E7478", 3),
    "flag_red": ("TejidoBalistico_BlancoTotal", "8F2D26", 4),
    "flag_green": ("TejidoBalistico_BlancoTotal", "34513F", 4),
    "flag_gold": ("TejidoBalistico_BlancoTotal", "C9A23C", 4),
    "sandbag": ("SacosArena_Arpillera", None, 5),
    "net": ("RedCamuflaje_Bosque", None, 9),
    "cream": ("PlasticoIndustrial_Crema", None, 9),
    "plastic_dark": ("PlasticoIndustrial_GrisOscuro", None, 5),
    "plastic_blue": ("PlasticoIndustrial_AzulContenedor", None, 5),
    "plastic_red": ("PlasticoIndustrial_RojoCaja", None, 5),
    "first_aid": ("PlasticoIndustrial_BlancoTotal", "2F7A4F", 5),  # Never the red cross, that is a protected emblem.
    "plastic_white": ("PlasticoIndustrial_BlancoTotal", "E6E7E4", 5),
    "plastic_orange": ("PlasticoIndustrial_BlancoTotal", "D8661E", 5),
    "case": ("PlasticoIndustrial_BlancoTotal", "34383D", 5),
    "linen": ("TejidoBalistico_BlancoTotal", "DEDBD0", 3),
    "card": ("CartonCorrugado_Kraft", None, 4),
    "ammo": ("BunkerCajaMunicion_VerdeOliva", None, 5),
    "ammo_sand": ("BunkerCajaMunicion_Arena", None, 5),
    "locker": ("BunkerAceroNegro_BlancoTotal", "66766B", 7),
    "locker_grey": ("BunkerAceroNegro_BlancoTotal", "7C868B", 7),
    "ceramic": ("Ceramica_Blanca", None, 6),
    "control": ("BunkerPanelControl_Grafito", None, 5),
    "servers": ("BunkerRackServidores_Grafito", None, 6),
    "tyre": ("GomaAntideslizante_Negra", None, 6),
    "leaves": ("Hojarasca_Verde", None, 5),
    "water": ("VidrioVentana_Azulado", None, 9),
    "shell": ("BunkerAceroNegro_BlancoTotal", "C9CDC8", 7),
    # What the war left
    "broken": ("ConcretoRoto_Gris", None, 9),
    "broken_dark": ("ConcretoRoto_Oscuro", None, 9),
    "crack": ("ConcretoRoto_Oscuro", "5C5A56", 6),
    "rebar": ("MetalOxidado_Naranja", "B09A8C", 4),
    "ash": ("Ceniza_Parda", None, 16),
    "soot": ("Ceniza_Oscura", "3A3530", 10),
    "grime": ("Ceniza_Oscura", "6A6257", 12),
    "burnt": ("MetalOxidado_Oscuro", "8A7F78", 8),
    "burnt_dark": ("AceroCarbonatado_Negro", None, 6),
    "frost": ("VidrioEsmerilado_Blanco", None, 6),
    # Glass
    "glass": ("VidrioVentana_Azulado", None, 9),
    "glass_armor": ("VidrioBlindado_Verdoso", None, 9),
    "glass_dark": ("VidrioTemplado_Gris", None, 9),
}

# Lights: Neon in Roblox. name: (color, strength in the render)
GLOW = {
    "glow": ("FFF3DC", 6),
    "glow_cold": ("E6F1FF", 6),
    "glow_red": ("FF3A24", 5),
    "glow_green": ("4CFF7A", 4),
    "glow_amber": ("FFB32E", 5),
    "glow_blue": ("4FA8FF", 5),
}

CLEAR = {"soot": 0.66, "grime": 0.74, "glass": 0.6, "glass_armor": 0.55, "glass_dark": 0.35, "water": 0.2}
# The image of the metal of these is a grid of black and white, that the moderation of Roblox can take for a QR code: a number
# does its work, and in Studio they are other variants, with the same images but that one. That of CobrePatina was alike.
PLAIN = {"mesh": ("MallaCentral_Negra", 0.7), "grate": ("RejillaCentral_Galvanizada", 0.7), "grate_dark": ("RejillaCentral_Negra", 0.7)}
made = {}


def scale(name):
    return TABLE[name][2] if name in TABLE else 8


def whole(name):
    return name.startswith("pic_")


def linear(color):
    c = [int(color[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]


def _find(stem):
    found = glob.glob(os.path.join(TEXTURES, stem + ".*"))
    return found[0] if found else None


def _image(path, color):
    image = bpy.data.images.load(path, check_existing=True)
    image.colorspace_settings.name = "sRGB" if color else "Non-Color"
    return image


def full_name(name):
    """What the material is called in Blender, and in Studio."""
    if name in TABLE:
        texture, dye, _ = TABLE[name]
        texture = PLAIN.get(name, (texture,))[0]
        return f"{texture}_0" + (f" #{dye}" if dye else "")
    if name in GLOW:
        return "Neon #" + GLOW[name][0]
    return "Imagen " + name[4:]


def get(name):
    title = full_name(name)
    if title in made:
        return made[title]
    material = bpy.data.materials.new(title)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]

    def picture(path, y, color=False):
        node = nodes.new("ShaderNodeTexImage")
        node.image, node.location = _image(path, color), (-700, y)
        return node.outputs["Color"]

    material["roblox_transparency"] = 0.0
    if name in GLOW:
        color, strength = GLOW[name]
        shader.inputs["Base Color"].default_value = (*linear(color), 1)
        shader.inputs["Emission Color"].default_value = (*linear(color), 1)
        shader.inputs["Emission Strength"].default_value = strength
        material["roblox_material"], material["roblox_variant"], material["roblox_color"] = "Neon", "", color
    elif whole(name):
        path = os.path.join(PICTURES, name[4:] + ".png")
        assert os.path.exists(path), path
        seen = picture(path, 300, True)
        links.new(seen, shader.inputs["Base Color"])
        shader.inputs["Roughness"].default_value = 0.45
        if name.startswith("pic_screen"):
            links.new(seen, shader.inputs["Emission Color"])
            shader.inputs["Emission Strength"].default_value = 1.6
        material["roblox_material"], material["roblox_variant"], material["roblox_color"] = "SmoothPlastic", "", "FFFFFF"
        material["roblox_picture"] = name[4:]
    else:
        texture, dye, _ = TABLE[name]
        path = _find(texture + "_0_Color")
        assert path, f"No texture {texture}"
        seen = picture(path, 300, True)
        if dye:
            mix = nodes.new("ShaderNodeMix")
            mix.data_type, mix.blend_type, mix.location = "RGBA", "MULTIPLY", (-350, 300)
            mix.inputs["Factor"].default_value = 1
            mix.inputs[7].default_value = (*linear(dye), 1)
            links.new(seen, mix.inputs[6])
            seen = mix.outputs[2]
        links.new(seen, shader.inputs["Base Color"])
        base = texture.split("_")[0]
        for kind, socket, y in (("Roughness", "Roughness", 0), ("Metalness", "Metallic", -300)):
            path = _find(f"{base}_0_{kind}")
            if kind == "Metalness" and name in PLAIN:
                shader.inputs[socket].default_value = PLAIN[name][1]
            elif path:
                links.new(picture(path, y), shader.inputs[socket])
        path = _find(f"{base}_0_Normal")
        if path:
            bump = nodes.new("ShaderNodeNormalMap")
            bump.location = (-350, -600)
            links.new(picture(path, -600), bump.inputs["Color"])
            links.new(bump.outputs[0], shader.inputs["Normal"])
        clear = CLEAR.get(name, 0)
        if clear:
            shader.inputs["Alpha"].default_value = 1 - clear
            material.surface_render_method = "BLENDED"
            material["roblox_transparency"] = clear
        material["roblox_material"], material["roblox_variant"] = "", PLAIN.get(name, (texture,))[0] + "_0"
        material["roblox_color"] = dye or "FFFFFF"
    made[title] = material
    return material
