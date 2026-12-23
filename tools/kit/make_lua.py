"""
Writes src/shared/Kit/WeaponData.lua and AccessoryData.lua from the *_Data.lua files of the
VisionaryMontaje kit: where the hands, the muzzle and the rails of each weapon are, which pieces
make up each of its parts, and how each accessory goes on a weapon.

	python tools/kit/make_lua.py <folder "modelos" of the kit>

Only the models that are in ReplicatedStorage (see UPLOADED) are written.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import luadata  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "src", "shared", "Kit")

# Never uploaded to Roblox, so they have no model.
NOT_UPLOADED = {"BenelliM3", "Mossberg590A1", "RPK74"}

# The names of the parts of a weapon in the kit, and in the game.
PART_NAMES = {
    "Cuerpo": "Body",
    "Mecanismo": "Action",
    "Cañon": "Barrel",
    "Boca": "Muzzle",
    "Guardamanos": "Handguard",
    "Empuñadura": "Grip",
    "Culata": "Stock",
    "Cargador": "Magazine",
    "Gatillo": "Trigger",
    "Miras": "Sights",
    "Bipode": "Bipod",
}
# The family of the weapons whose data does not say it.
PLATFORMS = {"MP5": "MP5", "MP5A3": "MP5", "M24": "M24", "Saiga12": "Saiga12", "M1911A1": "M1911", "Bizon": "Bizon", "ColtPython": "Revolver"}

RAIL_NORMALS = {"RailTop": (0, 1, 0), "RailBottom": (0, -1, 0), "RailLeft": (0, 0, -1), "RailRight": (0, 0, 1)}


def number(value):
    text = ("%.4f" % value).rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def vector(value):
    assert value[0] == "V", value
    return "v(%s, %s, %s)" % tuple(number(x) for x in value[1:4])


def color(value):
    return "Color3.fromRGB(%d, %d, %d)" % tuple(int(x) for x in value[1:4])


def lua(value):
    if isinstance(value, tuple):
        return vector(value) if value[0] == "V" else color(value)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return number(value)
    if isinstance(value, str):
        return '"%s"' % value.replace('"', '\\"')
    if isinstance(value, list):
        return "{ %s }" % ", ".join(lua(x) for x in value)
    raise TypeError(value)


def mounts_of(data, name):
    """The mounts of a weapon or of an accessory, as Lua lines."""
    lines = []
    for mount, value in sorted((data.get("Mounts") or {}).items()):
        if mount in RAIL_NORMALS:
            segments = value if isinstance(value, list) else [value]
            for segment in segments:
                normal = tuple(round(x) for x in segment["Normal"][1:4])
                assert normal == RAIL_NORMALS[mount], (name, mount, normal)
            lines.append("\t\t\t%s = { %s }," % (mount, ", ".join(
                "{ from = %s, to = %s }" % (vector(s["From"]), vector(s["To"])) for s in segments)))
        else:
            fields = ["at = %s" % vector(value["Point"])]
            if mount == "Muzzle":
                assert tuple(round(x) for x in value["Normal"][1:4]) == (1, 0, 0), name
            lines.append("\t\t\t%s = { %s }," % (mount, ", ".join(fields)))
    return lines


def weapon_lines(name, data):
    lines = ["\t%s = {" % name]
    platform = data.get("Platform") or PLATFORMS.get(name)
    if platform:
        lines.append('\t\tplatform = "%s",' % platform)
    points = data["Points"]
    lines.append("\t\tpoints = { %s }," % ", ".join(
        "%s = %s" % (key.lower(), vector(points[key])) for key in ("Grip", "Support", "Muzzle", "Feed", "Sight") if key in points))
    lines.append("\t\tmounts = {")
    lines += mounts_of(data, name)
    lines.append("\t\t},")
    lines.append("\t\tparts = {")
    for part, pieces in sorted(data["Components"].items(), key=lambda kv: PART_NAMES[kv[0]]):
        lines.append("\t\t\t%s = %s," % (PART_NAMES[part], lua(pieces)))
    lines.append("\t\t},")
    lines.append("\t},")
    return lines


ACCESSORY_FIELDS = [
    ("Mount", "mount"), ("Platform", "platform"), ("AttachTo", "attachTo"), ("AttachPoint", "attachPoint"),
    ("Length", "length"), ("Zoom", "zoom"), ("Capacity", "capacity"), ("CapacityBonus", "capacityBonus"),
    ("ExtraShells", "extraShells"), ("Vision", "vision"), ("Mode", "mode"), ("Ammo", "ammo"), ("Pair", "pair"),
    ("Cant", "cant"), ("Raise", "raise"), ("ShiftBack", "shiftBack"), ("Blank", "blank"), ("Tracer", "tracer"),
    ("LaserColor", "laserColor"), ("Reticle", "reticle"), ("ReticleRadius", "reticleRadius"),
    ("ScopeReticle", "scopeReticle"), ("Tube", "tube"),
]


def accessory_lines(name, data):
    lines = ["\t%s = {" % name]
    for key, field in ACCESSORY_FIELDS:
        if data.get(key) is not None and data.get(key) != "":
            lines.append("\t\t%s = %s," % (field, lua(data[key])))
    for key, field in (("Replaces", "replaces"), ("Folds", "folds")):
        if data.get(key):
            lines.append("\t\t%s = %s," % (field, lua([x.strip() for x in data[key].split(",") if x.strip()])))
    points = {k: v for k, v in data["Points"].items() if k != "Mount"}
    assert data["Points"].get("Mount", ("V", 0, 0, 0))[1:4] == (0, 0, 0), name
    if points:
        lines.append("\t\tpoints = { %s }," % ", ".join(
            "%s = %s" % (key[0].lower() + key[1:], vector(value)) for key, value in sorted(points.items())))
    mounts = mounts_of(data, name)
    if mounts:
        lines.append("\t\tmounts = {")
        lines += mounts
        lines.append("\t\t},")
    lines.append("\t},")
    return lines


HEADER = """--[[
	{name} (ModuleScript, shared)

	Generated by tools/kit/make_lua.py from the VisionaryMontaje kit. Do not edit by hand.

{about}
]]

local function v(x, y, z)
	return Vector3.new(x, y, z)
end

return {{
"""

WEAPON_ABOUT = """	Of each weapon model of ReplicatedStorage.ItemModels, in studs of the model at its own size, with
	+X to the muzzle and +Y up:
		platform   the family it belongs to, for accessories that only fit that one
		points     where the hands hold it, where bullets come out and go in, and what is aimed with
		mounts     where accessories go: Muzzle and Magazine are points, and each rail a list of
		           segments (see WeaponBuild)
		parts      the pieces of the model of each of its parts (see WeaponBuild)"""

ACCESSORY_ABOUT = """	How each model of ReplicatedStorage.WeaponAccessories goes on a weapon, in studs of the model with
	its origin where it is mounted:
		mount        where: Muzzle, Magazine, RailTop, RailBottom, RailLeft, RailRight, Origin (the
		             origin of the weapon: pieces that take the place of others), Accessory (on
		             another accessory: attachTo, at its attachment attachPoint) or Free
		platform     the only family of weapons it fits, if it says
		replaces     pieces of the weapon that it takes the place of
		length       of rail that it takes
		points       sight, muzzle, laser...: what it adds, where
		mounts       the ones it brings, as those of WeaponData
		reticle      what is seen in it, for sights (see Kit.ReticleData); reticleRadius, of the glass
		             where it always is, for red dots; scopeReticle, the one of the scope of a sight
		             that has both; tube, if its glass is at the end of a tube that starts at `sight`
		And what each kind has: zoom, capacity, raise, cant..."""


def write(path, name, about, lines):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(HEADER.format(name=name, about=about))
        handle.write("\n".join(lines))
        handle.write("\n}\n")


def main(models):
    os.makedirs(OUT, exist_ok=True)

    def read_group(group):
        found = {}
        for name in sorted(os.listdir(os.path.join(models, group)), key=str.lower):
            path = os.path.join(models, group, name, name + "_Data.lua")
            if os.path.exists(path) and name not in NOT_UPLOADED:
                found[name] = luadata.read(path)
        return found

    weapons, accessories = read_group("armas"), read_group("accesorios")
    lines = []
    for name, data in weapons.items():
        lines += weapon_lines(name, data)
    write(os.path.join(OUT, "WeaponData.lua"), "WeaponData", WEAPON_ABOUT, lines)
    lines = []
    for name, data in accessories.items():
        lines += accessory_lines(name, data)
    write(os.path.join(OUT, "AccessoryData.lua"), "AccessoryData", ACCESSORY_ABOUT, lines)
    print("%d weapons, %d accessories" % (len(weapons), len(accessories)))


if __name__ == "__main__":
    main(sys.argv[1])
