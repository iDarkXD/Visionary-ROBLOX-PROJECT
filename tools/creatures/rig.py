"""The skeleton of the game (R15) for the creatures, and the animator's clips on it.

The bones have the names and the directions of those of `Visionary Animations/*.blend`, so its
rotations are valid as they are; only the places of the joints are those of each body.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

from kit import smooth, unit

PARTS = ["LowerTorso", "UpperTorso", "Head"] + [s + b for s in ("Right", "Left") for b in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot")]
PARENT = {"LowerTorso": None, "UpperTorso": "LowerTorso", "Head": "UpperTorso"}
for _s in ("Right", "Left"):
    PARENT.update({_s + "UpperArm": "UpperTorso", _s + "LowerArm": _s + "UpperArm", _s + "Hand": _s + "LowerArm",
                   _s + "UpperLeg": "LowerTorso", _s + "LowerLeg": _s + "UpperLeg", _s + "Foot": _s + "LowerLeg"})


def _line(P, *pts):
    """Distance to a line of several points."""
    best = np.full(len(P), 9.0)
    for a, b in zip(pts, pts[1:]):
        d = b - a
        t = np.clip((P - a) @ d / (d @ d), 0, 1)
        best = np.minimum(best, np.linalg.norm(P - a - t[:, None] * d, axis=1))
    return best


def weights(P, J, p, head=None):
    """(n, 15) weights at points of the body as it was sculpted, with the arms open."""
    x, y, z = P.T.astype(float)
    b = p["bulk"]
    W = {k: np.zeros(len(P)) for k in PARTS}
    # Torso and head.
    up = smooth(J["UpperTorso"][2] - 0.16, J["UpperTorso"][2] + 0.20, z)
    hd = smooth(J["Head"][2] - 0.06, J["Head"][2] + 0.14, z + 0.35 * np.clip(-y - 0.12, -0.2, 0.15)) * smooth(p["sho"] * 0.85, p["sho"] * 0.6, np.abs(x))
    if head:                                    # The chin goes with the head, not with the neck.
        u, v, w = head.local(*P.T.astype(np.float32))
        hd = np.maximum(hd, smooth(-0.68, -0.58, w) * smooth(0.02, -0.10, v) * smooth(0.55, 0.42, np.abs(u)))
    W["LowerTorso"], W["UpperTorso"], W["Head"] = 1 - up, up * (1 - hd), hd
    for name, s in (("Right", -1), ("Left", 1)):
        S, E, H = (J[name + k] for k in ("UpperArm", "LowerArm", "Hand"))
        d1, d2 = unit(E - S), unit(H - E)
        # What is beyond the armpit, across the direction of the arm.
        t = (P - S) @ d1
        inner = (P - S) @ unit(np.array([d1[2] * -s * -1, 0, 0]) + np.array([0, 0, d1[0]]) * 1.0)
        arm = smooth(-0.17 * b, 0.13 * b, t + 0.10 * b)
        side = smooth(p["sho"] - 0.36 * b - 0.02, p["sho"] - 0.12 * b, x * s + np.maximum(S[2] - z, 0) * -0.42 + 0.0)
        a = arm * side
        # What hangs from the forearm (a blade, a shield, claws) is of the arm, although it is near a leg.
        own = _line(P, E + d2 * 0.1, H, H + d2 * 3) - 0.10
        G, K, F = (J[name + k] for k in ("UpperLeg", "LowerLeg", "Foot"))
        others = np.minimum(_line(P, G, K, F) - 0.17 * b, _line(P, J["LowerTorso"], J["UpperTorso"], J["Head"]) - 0.36 * b)
        a = np.where(((P - E) @ d2 > 0.05) & (x * s > 0), np.maximum(a, smooth(0.04, -0.04, own - others)), a)
        lower = smooth(-0.10 * b, 0.10 * b, (P - E) @ unit(d1 + d2))
        hand = smooth(-0.06 * b, 0.06 * b, (P - H) @ d2)
        for k in ("LowerTorso", "UpperTorso", "Head"):
            W[k] = W[k] * (1 - a)
        W[name + "UpperArm"], W[name + "LowerArm"], W[name + "Hand"] = a * (1 - lower), a * lower * (1 - hand), a * lower * hand
        G, K, F = (J[name + k] for k in ("UpperLeg", "LowerLeg", "Foot"))
        mid = smooth(-0.025, 0.025, x * s)
        if p.get("skirt"):                      # Loose cloth is shared by both legs.
            wide = smooth(0.15, 0.21, np.minimum(_line(P, G, K, F), _line(P * (-1, 1, 1), G, K, F)))
            mid = mid * (1 - wide) + smooth(-0.32, 0.32, x * s) * wide
        leg = smooth(G[2] + 0.12, G[2] - 0.22, z + 0.25 * np.abs(x * s - G[0] * s)) * mid
        leg = np.where(a > 0.5, 0, leg)
        low = smooth(K[2] + 0.11, K[2] - 0.11, z)
        foot = smooth(F[2] + 0.04, F[2] - 0.08, z)
        for k in PARTS[:3]:
            W[k] = W[k] * (1 - leg)
        W[name + "UpperLeg"], W[name + "LowerLeg"], W[name + "Foot"] = leg * (1 - low), leg * low * (1 - foot), leg * low * foot
    M = np.stack([W[k] for k in PARTS], 1)
    # Four at most, as Roblox takes.
    cut = np.sort(M, 1)[:, -4][:, None]
    M = np.where(M >= np.maximum(cut, 0.015), M, 0)
    return M / np.maximum(M.sum(1, keepdims=True), 1e-9)


def lower_arms(J, p):
    """Joints with the arms down, and the movement of each part to get there."""
    J2, T = dict(J), {k: np.eye(4) for k in PARTS}
    a = math.radians(p.get("rest", 6 if p["bulk"] < 1.15 else 15))
    for name, s in (("Right", -1), ("Left", 1)):
        S, E, H = (J[name + k] for k in ("UpperArm", "LowerArm", "Hand"))
        down = Vector((math.sin(a) * s, 0, -math.cos(a)))
        R1 = np.array(Vector(unit(E - S)).rotation_difference(down).to_matrix())
        R2 = np.array(Vector(unit(H - E)).rotation_difference(down).to_matrix())
        E2 = S + R1 @ (E - S)
        for part, R, c, c2 in (("UpperArm", R1, S, S), ("LowerArm", R2, E, E2), ("Hand", R2, E, E2)):
            m = np.eye(4)
            m[:3, :3], m[:3, 3] = R, c2 - R @ c
            T[name + part] = m
        J2[name + "LowerArm"], J2[name + "Hand"] = E2, E2 + R2 @ (H - E)
        if name + "HandEnd" in J:
            J2[name + "HandEnd"] = E2 + R2 @ (J[name + "HandEnd"] - E)
    return J2, T


def deform(P, W, T):
    H = np.concatenate([P, np.ones((len(P), 1))], 1)
    out = np.zeros_like(H)
    for i, k in enumerate(PARTS):
        out += (H @ T[k].T) * W[:, i:i + 1]
    return out[:, :3].astype(np.float32)


CLIPS = None


def source(folder, file):
    """The animator's rig, brought in from one of the files. Only read."""
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(os.path.join(folder, file), link=False) as (a, b):
        b.objects = ["Personaje"]
        b.actions = list(a.actions)
    ob = next(o for o in bpy.data.objects if o not in before and o.type == "ARMATURE")
    bpy.context.scene.collection.objects.link(ob)
    return ob


def armature(name, src, J):
    """An armature with the bones of the game, in the joints of this body."""
    rest = {k: src.data.bones[k].matrix_local.copy() for k in PARTS}
    size = {k: src.data.bones[k].length for k in PARTS}
    ar = bpy.data.armatures.new(name + "_Rig")
    ob = bpy.data.objects.new(name + "_Rig", ar)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for k in PARTS:
        b = ar.edit_bones.new(k)
        b.head, b.tail = (0, 0, 0), (0, 0, size[k])
        m = rest[k].copy()
        m.translation = Vector(J[k])
        b.matrix = m
        b.length = size[k] * 1.2
    for k in PARTS:
        if PARENT[k]:
            ar.edit_bones[k].parent = ar.edit_bones[PARENT[k]]
    bpy.ops.object.mode_set(mode="OBJECT")
    ar.display_type = "STICK"
    ob.show_in_front = True
    return ob


def play(src, action):
    if not src.animation_data:
        src.animation_data_create()
    src.animation_data.action = action
    if hasattr(src.animation_data, "action_slot") and action.slots:
        src.animation_data.action_slot = action.slots[0]


def copy_clip(src, rig, action, J, step=2, name=None):
    """A clip of the animator, on this body."""
    play(src, action)
    leg = (J["LowerTorso"][2]) / 2.0
    first, last = (int(round(v)) for v in action.frame_range)
    frames = list(range(first, last + 1, step))
    rest = {k: src.data.bones[k].matrix_local for k in PARTS}
    local = {k: (rest[PARENT[k]].inverted() @ rest[k]) if PARENT[k] else rest[k] for k in PARTS}
    keys = {k: [] for k in PARTS}
    for f in frames:
        bpy.context.scene.frame_set(f)
        for k in PARTS:
            pb = src.pose.bones
            m = (pb[PARENT[k]].matrix.inverted() @ pb[k].matrix) if PARENT[k] else pb[k].matrix
            keys[k].append(local[k].inverted() @ m)
    if not rig.animation_data:
        rig.animation_data_create()
    act = bpy.data.actions.new(name or (rig.name.replace("_Rig", "") + "_" + action.name))
    rig.animation_data.action = act
    for k in PARTS:
        b = rig.pose.bones[k]
        b.rotation_mode = "QUATERNION"
        last_q = None
        for f, m in zip(frames, keys[k]):
            loc, q, _ = m.decompose()
            if last_q and q.dot(last_q) < 0:
                q.negate()
            last_q = q.copy()
            b.location = loc * (leg if k == "LowerTorso" else 1.0)
            b.rotation_quaternion = q
            b.keyframe_insert("rotation_quaternion", frame=f)
            if k == "LowerTorso" or loc.length > 0.002:
                b.keyframe_insert("location", frame=f)
    act.use_fake_user = True
    return act
