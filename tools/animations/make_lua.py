"""Brings the animator's export (the "Visionary Animations" folder) into the game.

    python tools/animations/make_lua.py "<...>/Visionary Animations/Exportadas"

Writes:
    src/shared/AnimationCatalog.lua    every animation uploaded to Roblox: id, length, loop, what it moves
    src/client/LegPoses.lua            the legs of the walks, for BodyAnimator to keep them under
                                       animations of the whole body (see BodyAnimator)
    src/client/FirstPerson/*.lua       the arms in first person, as the animator wrote them (ViewModel)
    src/client/WeaponMotions/*.lua     what the parts of the weapons do in each animation

The .rbxmx of the weapons and of the workshop were written as if they were 24 frames a second, and
they are 60: they last 2.5 times longer than they should. `rate` in the catalog makes up for it.
"""
import os
import re
import shutil
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SLOW = ("Arma_", "Taller_")
SLOW_RATE = 2.5

# Pose (a part) -> the joint that moves it (see Body.lua and HeldItem.lua).
JOINT_OF = {"LowerTorso": "Root", "UpperTorso": "Waist", "Head": "Neck", "Handle": "Grip"}
for side in ("Right", "Left"):
    JOINT_OF.update({side + "UpperArm": side + "Shoulder", side + "LowerArm": side + "Elbow", side + "Hand": side + "Wrist",
                     side + "UpperLeg": side + "Hip", side + "LowerLeg": side + "Knee", side + "Foot": side + "Ankle"})
LEGS = [s + p for s in ("Right", "Left") for p in ("UpperLeg", "LowerLeg", "Foot")]

# The walks whose legs are kept under the animations of the whole body: those that go on while one
# of those plays (with a weapon in the hands, for instance).
LEG_POSES = ["Jugador_Caminar", "Jugador_Caminar_Atras", "Jugador_Caminar_Der", "Jugador_Caminar_Izq",
             "Jugador_Correr", "Jugador_Agachado", "Jugador_Agachado_Caminar", "Jugador_Saltar",
             "Jugador_Caer", "Jugador_Aterrizar", "Jugador_Cojear"]
LEG_STEP = 1 / 30  # Seconds between keys, at least.
LEG_STEP_LONG = 1 / 10  # For the long ones (still).


def num(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def read_ids(folder):
    ids = {}
    with open(os.path.join(folder, "Animaciones_IDs.tsv"), encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) == 2 and parts[1].isdigit():
                ids[parts[0]] = int(parts[1])
    return ids


def quat(r):
    """(qx, qy, qz, qw) of a rotation matrix given by rows."""
    (m00, m01, m02), (m10, m11, m12), (m20, m21, m22) = r
    tr = m00 + m11 + m22
    if tr > 0:
        s = (tr + 1) ** 0.5 * 2
        w, x, y, z = s / 4, (m21 - m12) / s, (m02 - m20) / s, (m10 - m01) / s
    elif m00 > m11 and m00 > m22:
        s = (1 + m00 - m11 - m22) ** 0.5 * 2
        w, x, y, z = (m21 - m12) / s, s / 4, (m01 + m10) / s, (m02 + m20) / s
    elif m11 > m22:
        s = (1 + m11 - m00 - m22) ** 0.5 * 2
        w, x, y, z = (m02 - m20) / s, (m01 + m10) / s, s / 4, (m12 + m21) / s
    else:
        s = (1 + m22 - m00 - m11) ** 0.5 * 2
        w, x, y, z = (m10 - m01) / s, (m02 + m20) / s, (m12 + m21) / s, s / 4
    if w < 0:
        x, y, z, w = -x, -y, -z, -w
    return x, y, z, w


def read_rbxmx(path):
    """-> loop, priority, [(seconds, {part: (pos, quat)})] with only the poses that count (Weight 1)."""
    tree = ET.parse(path)
    seq = tree.getroot().find("Item")
    props = seq.find("Properties")
    loop = props.find("bool[@name='Loop']").text == "true"
    priority = int(props.find("token[@name='Priority']").text)
    frames = []

    def walk(item, poses):
        for child in item.findall("Item"):
            if child.get("class") != "Pose":
                continue
            p = child.find("Properties")
            name = p.find("string[@name='Name']").text
            weight = float(p.find("float[@name='Weight']").text)
            if weight > 0:
                cf = p.find("CoordinateFrame[@name='CFrame']")
                v = {t.tag: float(t.text) for t in cf}
                rows = ((v["R00"], v["R01"], v["R02"]), (v["R10"], v["R11"], v["R12"]), (v["R20"], v["R21"], v["R22"]))
                poses[name] = ((v["X"], v["Y"], v["Z"]), quat(rows))
            walk(child, poses)

    for kf in seq.findall("Item"):
        if kf.get("class") != "Keyframe":
            continue
        t = float(kf.find("Properties").find("float[@name='Time']").text)
        poses = {}
        walk(kf, poses)
        frames.append((t, poses))
    frames.sort(key=lambda f: f[0])
    return loop, priority, frames


def lua_cframe(pq):
    (x, y, z), (qx, qy, qz, qw) = pq
    return "c(" + ", ".join(num(v) for v in (x, y, z, qx, qy, qz, qw)) + ")"


def main(folder):
    ids = read_ids(folder)
    catalog, legs = [], []
    for name in sorted(ids):
        path = os.path.join(folder, name + ".rbxmx")
        loop, priority, frames = read_rbxmx(path)
        rate = SLOW_RATE if name.startswith(SLOW) else 1
        length = frames[-1][0] / rate
        moved = set()
        for _, poses in frames:
            moved |= set(poses)
        full = any(p in moved for p in LEGS)
        catalog.append(f'\t{name} = {{ id = {ids[name]}, length = {num(length)}, loop = {"true" if loop else "false"}, '
                       f'rate = {num(rate)}, full = {"true" if full else "false"}, held = {"true" if "Handle" in moved else "false"} }},')
        if name in LEG_POSES:
            step = LEG_STEP_LONG if length > 3 else LEG_STEP
            kept, last = [], -1
            for i, (t, poses) in enumerate(frames):
                if t - last >= step - 1e-6 or i == len(frames) - 1:
                    kept.append((t / rate, poses))
                    last = t
            lines = [f"\t{name} = {{", f"\t\tlength = {num(length)},", "\t\ttimes = { " + ", ".join(num(t) for t, _ in kept) + " },"]
            for part in ["LowerTorso"] + LEGS:
                rest = (((0, 0, 0), (0, 0, 0, 1)))
                lines.append(f"\t\t{JOINT_OF[part]} = {{ " + ", ".join(lua_cframe(p.get(part, rest)) for _, p in kept) + " },")
            lines.append("\t},")
            legs.append("\n".join(lines))

    with open(os.path.join(ROOT, "src/shared/AnimationCatalog.lua"), "w", encoding="utf-8", newline="\n") as f:
        f.write('''--[[
	AnimationCatalog (ModuleScript, shared). Made by tools/animations/make_lua.py: do not change it here.

	The animations of the game, made in Blender for the body of Body and uploaded to Roblox. Their
	names say whose they are: Jugador_ (players), Arma_ (with weapons), Zombi_, Juggernaut_, Oficio_,
	Pose_, Gesto_, Atender_ and Saludo (the people of the town), Taller_ (the workshop).

		AnimationCatalog.ANIMATIONS[name] = {
			id        of the asset
			length    seconds that it lasts, played at `rate`
			loop      it goes on until it is stopped
			rate      speed it has to be played at, to last `length`
			full      it moves the legs too (the others, from the waist up, leave them to the rest)
			held      it moves what is in the hands (the joint of HeldItem)
		}
]]

local AnimationCatalog = {}

AnimationCatalog.ANIMATIONS = {
''' + "\n".join(catalog) + '''
}

return AnimationCatalog
''')

    with open(os.path.join(ROOT, "src/client/LegPoses.lua"), "w", encoding="utf-8", newline="\n") as f:
        f.write('''--[[
	LegPoses (ModuleScript, client only). Made by tools/animations/make_lua.py: do not change it here.

	The hips and the legs of some animations of AnimationCatalog, key by key: what BodyAnimator puts
	back under an animation of the whole body (with a weapon, for instance) while the body walks.

		LegPoses[name] = { length, times = { seconds... }, [joint] = { Motor6D.Transform... } }
]]

local c = CFrame.new

return {
''' + "\n".join(legs) + '''
}
''')

    for sub, dest in (("Primera_Persona", "src/client/FirstPerson"), ("Armas", "src/client/WeaponMotions")):
        out = os.path.join(ROOT, dest)
        shutil.rmtree(out, ignore_errors=True)
        os.makedirs(out)
        src = os.path.join(folder, sub)
        for dirpath, _, files in os.walk(src):
            for file in files:
                if file.endswith(".lua"):
                    name = file[:-4]
                    if sub == "Primera_Persona" and not name.startswith("Arma_"):
                        name = "Jugador_" + name  # The same names as in the catalog.
                    shutil.copyfile(os.path.join(dirpath, file), os.path.join(out, name + ".lua"))
    print(len(catalog), "animations,", len(legs), "leg poses")


if __name__ == "__main__":
    main(sys.argv[1])
