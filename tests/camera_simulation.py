# Regression simulation for src/client/CameraController.lua (QA bugs #1-#6). Run: python tests/camera_simulation.py
# Mirrors the Luau logic in Python because no Luau runtime is available locally; keep it in sync when the camera math changes.
"""Numerical simulation of CameraController (old vs fixed) — mirrors the Luau logic 1:1.
CFrame is modelled as (R 3x3, p 3-vector); look = -Z column, like Roblox."""
import math, random

# ---------- minimal CFrame ----------
def matmul(a, b): return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def matvec(a, v): return [sum(a[i][k]*v[k] for k in range(3)) for i in range(3)]
def transpose(a): return [[a[j][i] for j in range(3)] for i in range(3)]
I3 = [[1,0,0],[0,1,0],[0,0,1]]

class CF:
    def __init__(s, R=None, p=(0,0,0)): s.R = R or I3; s.p = list(p)
    def __mul__(s, o): return CF(matmul(s.R, o.R), [a+b for a, b in zip(matvec(s.R, o.p), s.p)])
    def inv(s):
        Rt = transpose(s.R); return CF(Rt, [-x for x in matvec(Rt, s.p)])
    @property
    def look(s): return [-s.R[0][2], -s.R[1][2], -s.R[2][2]]
    def rot(s): return CF(s.R, (0,0,0))
    def __eq__(s, o): return s.R == o.R and s.p == o.p

def pos(p): return CF(I3, p)
def angY(a):
    c, s_ = math.cos(a), math.sin(a); return CF([[c,0,s_],[0,1,0],[-s_,0,c]])
def angX(a):
    c, s_ = math.cos(a), math.sin(a); return CF([[1,0,0],[0,c,-s_],[0,s_,c]])
def yaw_of(cf): l = cf.look; return math.atan2(-l[0], -l[2])
def clamp(x, lo, hi):
    if lo > hi: raise ValueError("invalid argument #3 to 'clamp' (max must be greater than or equal to min)")
    return max(lo, min(hi, x))
def dist(a, b): return math.dist(a, b)
def wrap(a): return (a + math.pi) % (2*math.pi) - math.pi

DRAG_INTENSITY, DRAG_MAX, DRAG_RESPONSE, MIN_H = 0.012, math.radians(3), 18, 0.05

# ---------- OLD implementation ----------
class Old:
    def __init__(s): s.prev=None; s.drag=0; s.rendered=False; s.base=None; s.applied=None
    def restore(s, cam):
        if s.rendered and cam['cf'] == s.applied: cam['cf'] = s.base
        s.rendered = False
    def step(s, cam, dt):
        cf = cam['cf']; l = cf.look; yaw = math.atan2(-l[0], -l[2]); t = 0
        if s.prev is not None and dt > 0:
            t = clamp(-wrap(yaw - s.prev)/dt*DRAG_INTENSITY, -DRAG_MAX, DRAG_MAX)
        s.prev = yaw
        s.drag += (t - s.drag)*(1-math.exp(-DRAG_RESPONSE*dt))
        if abs(s.drag) < 1e-4: return
        s.base = cf; s.rendered = True
        cam['cf'] = pos(cf.p) * angY(s.drag) * cf.rot(); s.applied = cam['cf']

# ---------- NEW implementation (mirrors CameraController.lua) ----------
class New:
    def __init__(s): s.prev=None; s.drag=0; s.rendered=False; s.offset=None; s.applied=None; s.base=None; s.displayed=None
    def restore(s, cam):
        if s.rendered and cam.get('type', 'Custom') == 'Custom':
            cur = cam['cf']
            cam['cf'] = s.base if cur == s.applied else s.offset.inv() * cur
        s.rendered = False; s.offset = None; s.applied = None
    def target(s, l, dt):
        h = math.sqrt(l[0]**2 + l[2]**2)
        if h < MIN_H: s.prev = None; return 0
        yaw = math.atan2(-l[0], -l[2]); t = 0
        if s.prev is not None and dt > 0:
            t = clamp(-wrap(yaw - s.prev)/dt*DRAG_INTENSITY, -DRAG_MAX, DRAG_MAX) * h
        s.prev = yaw; return t
    def step(s, cam, dt):
        cf = cam['cf']; s.base = cf; s.displayed = cf
        t = s.target(cf.look, dt)
        s.drag += (t - s.drag)*(1-math.exp(-DRAG_RESPONSE*dt))
        if abs(s.drag) < 1e-4: return
        P = cam['focus']
        off = pos(P) * angY(s.drag) * pos([-x for x in P])
        s.rendered = True; s.offset = off
        cam['cf'] = off * cf; s.applied = cam['cf']; s.displayed = s.applied
    def aim(s, cam): return s.displayed or cam['cf']

results = []
def check(name, ok, detail=""):
    results.append(ok); print(("PASS" if ok else "FAIL"), name, detail)

# ---------- Frame simulation ----------
def simulate(impl, frames, mouse_yaw_rate, external=None, third_person=0.0, pitch=0.0, dt=1/60):
    """Native camera model: holds 'true' yaw/pitch it reads back from camera.CFrame each frame
    (like Roblox CameraModule reading the restored pose), adds mouse input, rebuilds CFrame."""
    head = [0, 5, 0]
    cam = {'cf': None, 'focus': head}
    for f in range(frames):
        # 1) Input-1: our restore
        if cam['cf'] is not None: impl.restore(cam)
        # 2) Camera priority: CameraModule reads current rotation and applies mouse delta
        if cam['cf'] is None: y, pt = 0.0, pitch
        else:
            l = cam['cf'].look; y = yaw_of(cam['cf']); pt = math.asin(max(-1, min(1, l[1])))
        y += mouse_yaw_rate(f)*dt
        rot = angY(y) * angX(pt)
        cam['cf'] = pos(head) * rot * pos([0, 0, third_person])
        # 3) Last: drag
        impl.step(cam, dt)
        # 4) After Last (another script, Heartbeat...): optional external modification
        if external: external(cam, f)
    impl.restore(cam)
    return cam

# Expected yaw with no drag at all
def expected_yaw(frames, rate, dt=1/60): return wrap(sum(rate(f)*dt for f in range(frames)))

# --- Bug #2: drift with recoil/shake after Last ---
rate = lambda f: 6.0 if f < 60 else 0.0   # fast turn then stop
def recoil(cam, f): cam['cf'] = cam['cf'] * angX(1e-6 if f % 2 else -1e-6)  # tiny local shake
for label, Impl in (("old", Old), ("new", New)):
    cam = simulate(Impl(), 180, rate, external=recoil)
    err = math.degrees(abs(wrap(yaw_of(cam['cf']) - expected_yaw(180, rate))))
    if label == "old": print(f"     old implementation yaw drift = {err:.3f} deg (bug reproduced: {err > 0.5})"); old_drift = err
    else: check("Bug#2 no permanent drift with external modifications", err < 1e-6, f"drift={err:.2e} deg (old={old_drift:.3f})")
cam = simulate(New(), 180, rate)
check("Bug#2 no drift without external scripts", abs(wrap(yaw_of(cam['cf']) - expected_yaw(180, rate))) < 1e-9)

# --- Bug #1: aim CFrame equals what is on screen at every phase ---
impl = New(); head=[0,5,0]; cam={'cf':None,'focus':head}; ok=True; y=0
for f in range(120):
    shown = cam['cf']
    if shown is not None:
        # input event / Heartbeat before next RenderStepped: aim must equal the rendered frame
        ok &= impl.aim(cam) == shown
        impl.restore(cam)
        # between restore and Last camera.CFrame is the base, but aim must still be the displayed frame
        ok &= impl.aim(cam) == shown
    y += 5/60; cam['cf'] = pos(head)*angY(y)
    impl.step(cam, 1/60)
    ok &= impl.aim(cam) == cam['cf']
check("Bug#1 GetAimCFrame consistent with rendered view in all frame phases", ok)

# --- Bug #3: third person orbit keeps character centred ---
def centre_offset(cf, focus):
    v = [a-b for a, b in zip(focus, cf.p)]; l = cf.look; d = sum(a*b for a, b in zip(v, l))
    return math.dist(v, [d*x for x in l])
for D in (8, 12, 400):
    head=[0,5,0]; base = pos(head)*angY(0.3)*pos([0,0,D])
    old_cf = pos(base.p)*angY(DRAG_MAX)*base.rot()
    off = pos(head)*angY(DRAG_MAX)*pos([-x for x in head]); new_cf = off*base
    co, cn = centre_offset(old_cf, head), centre_offset(new_cf, head)
    check(f"Bug#3 D={D}: focus stays centred (old off-centre {co:.2f} studs)", cn < 1e-9 and abs(math.dist(new_cf.p, head) - D) < 1e-9, f"new={cn:.1e}")

# --- Bug #4: stability near vertical ---
def max_target(Impl_target, pitch_deg, jitter=0.02, frames=200):
    rnd = random.Random(1); prev = None; worst = 0; s = New()
    for f in range(frames):
        cf = angY(rnd.uniform(-jitter, jitter) * 50) * angX(math.radians(pitch_deg) + rnd.uniform(-1e-3, 1e-3))
        worst = max(worst, abs(Impl_target(s, cf.look)))
    return math.degrees(worst)
def old_target(s, l):
    yaw = math.atan2(-l[0], -l[2]); t = 0
    if s.prev is not None: t = clamp(-wrap(yaw - s.prev)*60*DRAG_INTENSITY, -DRAG_MAX, DRAG_MAX)
    s.prev = yaw; return t
for p in (89.9, 88, 80):
    o, n = max_target(old_target, p), max_target(lambda s, l: s.target(l, 1/60), p)
    check(f"Bug#4 pitch {p}: drag attenuated near pole", n <= 3*math.cos(math.radians(p)-1e-3)+1e-9 and n < o + 1e-9, f"old max={o:.2f} deg new max={n:.3f} deg")
check("Bug#4 straight down: yaw ignored (no NaN/jump)", New().target([0,-1,0], 1/60) == 0)
s = New(); s.target(angY(0).look, 1/60)
check("Bug#4 horizontal turn keeps full effect", abs(math.degrees(s.target(angY(-1/60*10).look, 1/60)) - 3) < 1e-9)

# --- Bug #5: clamp never errors / guards ---
bad = 0
for mn in (0.5, 5, 8, 12, 50, 400):
    for mx in (0.5, 4, 8, 12, 400):
        try:
            t = clamp(8, mn, max(mn, mx)); assert mn <= t
        except ValueError: bad += 1
try: clamp(8, 50, 12); old_err = False
except ValueError: old_err = True
check("Bug#5 zoom clamp never raises (old raised on min>max)", bad == 0 and old_err)

def zoom_push_sim(cam_distances, dt=1/60, timeout=1.0, target=8, tol=0.5):
    """returns frame index where min zoom gets restored (new rule) — old rule restores at frame 0"""
    t = 0
    for i, d in enumerate(cam_distances):
        if d >= target - tol or t >= timeout: return i
        t += dt
    return None
spring = [0.5 + 7.5*(1-math.exp(-8*i/60)) for i in range(200)]
r = zoom_push_sim(spring)
check("Bug#5 min zoom restored only after camera reaches 3rd-person distance", r is not None and spring[r] >= 7.5 and r > 0, f"restored at frame {r} (d={spring[r]:.2f}); old restored at frame 0 (d=0.50)")
r = zoom_push_sim([2.0]*200)
check("Bug#5 wall behind player: timeout fallback restores min zoom", r == 60, f"frame {r}")

# --- Bug #6: V is the only way to change perspective ---
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
def source(path): return (ROOT / path).read_text(encoding="utf-8")
def const(path, name): return float(re.search(rf"local {name} = ([\d.]+)", source(path)).group(1))
CAM = "src/client/CameraController.lua"
MIN_3P = const(CAM, "THIRD_PERSON_MIN_DISTANCE"); MAX_3P = const(CAM, "THIRD_PERSON_MAX_DISTANCE")
PUSH_3P = const(CAM, "THIRD_PERSON_DISTANCE")

def roblox_subject_distance(mode, desired, mn, mx):
    # BaseCamera:SetCameraToSubjectDistance, copied from Roblox's own PlayerModule
    if mode == "LockFirstPerson": return 0.5
    d = clamp(desired, mn, mx)
    return 0.5 if d < 1.0 else d
def is_view_first_person(mode): return mode == "LockFirstPerson"
def toggle(mode): return "Classic" if is_view_first_person(mode) else "LockFirstPerson"

wheel_in = roblox_subject_distance("Classic", 0.5, MIN_3P, MAX_3P)
check("Bug#6 wheel cannot reach first person in Classic (one V press always toggles)", wheel_in == MIN_3P and wheel_in >= 1 and toggle("Classic") == "LockFirstPerson")
check("Bug#6 LockFirstPerson + V -> third person at the push distance", toggle("LockFirstPerson") == "Classic" and roblox_subject_distance("Classic", 0.5, PUSH_3P, MAX_3P) == PUSH_3P)
check("R3#1 minimum zoom does not break first person", roblox_subject_distance("LockFirstPerson", 8, MIN_3P, MAX_3P) == 0.5)
check("R3#1 restoring the minimum keeps the pushed distance", roblox_subject_distance("Classic", PUSH_3P, MIN_3P, MAX_3P) == PUSH_3P)
check("R3#1 CameraController does not depend on private PlayerModule APIs", "PlayerModule" not in source(CAM) and "GetCameras" not in source(CAM))

# --- Pointer policy with native first-person capture and custom third-person shift-lock ---
def pointer_policy(first_person, native_locked=True, l_held=False, active=True):
    if not active or (first_person and not native_locked):
        return "native", False, None
    if first_person:
        return "hidden", False, 0 if l_held else 0.55
    return "hidden", True, None

check("Third person hides the pointer and forces shift-lock", pointer_policy(False) == ("hidden", True, None))
check("Holding L in third person leaves the pointer hidden", pointer_policy(False, l_held=True) == pointer_policy(False))
check("First person shows a translucent pointer", pointer_policy(True) == ("hidden", False, 0.55))
check("Holding L makes the first-person pointer opaque", pointer_policy(True, l_held=True) == ("hidden", False, 0))
check("Menu, touch, or an unfocused window leaves pointer ownership to Roblox", pointer_policy(False, active=False) == ("native", False, None))
check("A Roblox modal that releases first-person capture keeps the native cursor", pointer_policy(True, native_locked=False) == ("native", False, None))

# ================= QA round 2 regressions =================
# --- R2 Bug #1: camera switched to Scriptable after the drag was applied ---
impl = New(); head = [0, 5, 0]; cam = {'cf': pos(head) * angY(0.0), 'focus': head}
impl.step(cam, 1/60); y = 0
for f in range(10):  # build up drag
    impl.restore(cam); y += 6/60; cam['cf'] = pos(head) * angY(y); impl.step(cam, 1/60)
assert impl.rendered
cutscene = pos([300, 40, -120]) * angY(1.2)
cam['type'] = 'Scriptable'; cam['cf'] = cutscene   # menu/cutscene/spectator takes over
impl.restore(cam)
check("R2#1 Scriptable camera is not orbited around the old pivot", cam['cf'] == cutscene and not impl.rendered)

# --- R2 Bug #2: shoulder offset with other systems editing CameraOffset ---
SHOULDER = 1.75
def shoulder_cycle(restore_mode, toggles=5, crouch=-1.0):
    offset = 0.0
    for _ in range(toggles):
        base = offset; offset += SHOULDER          # enter third person
        offset += crouch * 0.1                     # crouch/bobbing edits CameraOffset meanwhile
        if restore_mode == "old":
            if offset == base + SHOULDER: offset = base
        else:
            offset -= SHOULDER                     # new: subtract our own delta
        offset -= crouch * 0.1                     # crouch ends
    return offset
old_off, new_off = shoulder_cycle("old"), shoulder_cycle("new")
check("R2#2 shoulder offset never accumulates", abs(new_off) < 1e-9, f"after 5 toggles: old={old_off:.2f} studs, new={new_off:.2e}")

# --- R2 Bug #3/#5: pointer policy with explicit UI unlock and wall compression ---
def pointer_policy2(mode, unlock_reasons=(), native_locked=True):
    first = is_view_first_person(mode)        # camera distance is not an input: walls cannot change it
    if unlock_reasons or (first and not native_locked): return "native", False
    return ("pointer", False) if first else ("hidden", True)
check("R2#3 modal UI in third person frees the mouse", pointer_policy2("Classic", ("Inventory",)) == ("native", False))
check("R2#3 closing the modal restores shift-lock", pointer_policy2("Classic") == ("hidden", True))
check("R2#3 modal UI in first person frees the mouse", pointer_policy2("LockFirstPerson", ("Shop",)) == ("native", False))
check("R2#5 third person keeps shift-lock even against a wall", pointer_policy2("Classic", native_locked=False) == ("hidden", True))

# --- R2 Bug #4: never restore a locked state ---
def sanitize_mouse(b): return "Default" if b in ("LockCenter", "LockCurrentPosition") else b
def sanitize_rot(r): return "MovementRelative" if r == "CameraRelative" else r
check("R2#4 saved MouseBehavior is never a lock state",
      all(sanitize_mouse(b) == e for b, e in (("LockCenter", "Default"), ("LockCurrentPosition", "Default"), ("Default", "Default"))))
check("R2#4 saved RotationType is never CameraRelative",
      sanitize_rot("CameraRelative") == "MovementRelative" and sanitize_rot("MovementRelative") == "MovementRelative")

# ================= QA round 3 regressions =================
# --- R3 Bug #2/#3: respawn (mirrors src/server/Main.server.lua) ---
def needs_character(current, replaced): return current is None or current == replaced
def respawn_attempts(fails, current="corpse", replaced="corpse", rule=needs_character):
    """Loads attempted until one succeeds; None when the loop gives up and the player stays dead."""
    attempts = 0
    while rule(current, replaced) or attempts == 0:
        attempts += 1
        if attempts > fails: return attempts
        if attempts > 50: return None
    return None
check("R3#2 old rule gave up after one failed respawn (bug reproduced)", respawn_attempts(2, rule=lambda c, r: c is None) is None)
check("R3#2 failed respawn retries while the corpse is still the Character", respawn_attempts(2) == 3 and respawn_attempts(10) == 11)
check("R3#3 respawn also works when the character was destroyed (Character nil)", respawn_attempts(2, current=None) == 3)
check("R3#2 a newer character is never replaced by a stale retry", not needs_character("newer", "corpse"))
check("R3#2 a Play request never replaces a living character", not needs_character("alive", None))
check("R3#3 WaitForChild('Humanoid') has a timeout", 'WaitForChild("Humanoid", HUMANOID_TIMEOUT)' in source("src/server/Main.server.lua"))

# --- R3 Bug #4: nothing blocks the menu waiting for MenuCamera ---
check("R3#4 client does not wait forever for MenuCamera", 'WaitForChild("MenuCamera")' not in source("src/client/Main.client.lua"))

# --- R4: blank screen on entry (menu waited forever for PlayerModule) ---
check("R4 no client script waits for Roblox's PlayerModule",
      not any('WaitForChild("PlayerModule")' in f.read_text(encoding="utf-8") for f in (ROOT / "src/client").glob("*.lua")))

# --- R3 Bug #6: safe zone bounds, read from TestWorld.lua ---
m = re.search(r'"SafeZoneBounds", Vector3\.new\(([^)]*)\), Vector3\.new\(([^)]*)\)', source("src/server/TestWorld.lua"))
size, centre = ([float(v) for v in g.split(",")] for g in m.groups())
def safe(x, y, z): return all(abs(a - c) <= d / 2 for a, c, d in zip((x, y, z), centre, size))
check("R3#6 floor level and slightly below are safe", safe(0, 0, 0) and safe(0, -0.01, 0) and safe(32, 4, 0))
check("R3#6 outside the gate and far below are not safe", not safe(33, 4, 0) and not safe(0, -10, 0))

print(f"\n{sum(results)}/{len(results)} checks passed")
