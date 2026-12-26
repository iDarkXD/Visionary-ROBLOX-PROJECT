"""The pieces of Roblox that the modules of the tools use, for luau.py: instances with their properties, places, and the voxels of the terrain.

It is strict: a property, a service or an enum that is not written here stops the module, and so does a value of another type.
It is not Roblox. It does not draw, nor load meshes, nor stream; what it says is that the module runs and where it leaves each thing.
"""

import json
import math

import numpy as np

import luau
from luau import LuaError, Multi, Table

NUMBER = (int, float)


def number(v):
    assert type(v) in (int, float) or isinstance(v, np.floating), f"a number was expected, not {v!r}"
    return float(v)


class Vector3:
    __slots__ = ("v",)

    def __init__(self, x=0, y=0, z=0):
        self.v = (number(x), number(y), number(z))

    def lua_get(self, k):
        if k == "Magnitude":
            return math.sqrt(sum(q * q for q in self.v))
        return self.v["XYZ".index(k)]

    def _with(self, o, f):
        return Vector3(*map(f, self.v, o.v if isinstance(o, Vector3) else (o, o, o)))

    __add__ = lambda a, b: a._with(b, lambda p, q: p + q)
    __sub__ = lambda a, b: a._with(b, lambda p, q: p - q)
    __mul__ = lambda a, b: a._with(b, lambda p, q: p * q)
    __rmul__ = __mul__
    __truediv__ = lambda a, b: a._with(b, lambda p, q: p / q)
    __neg__ = lambda a: a * -1
    __eq__ = lambda a, b: type(a) is type(b) and a.v == b.v
    __hash__ = lambda a: hash(a.v)
    __repr__ = lambda a: "%g, %g, %g" % a.v

    def Min(self, o):
        return Vector3(*map(min, self.v, o.v))

    def Max(self, o):
        return Vector3(*map(max, self.v, o.v))


class Vector3int16:
    def __init__(self, x=0, y=0, z=0):
        self.v = tuple(int(q) for q in (x, y, z))
        assert all(-32768 <= q <= 32767 and q == p for q, p in zip(self.v, (x, y, z))), self.v


class CFrame:
    __slots__ = ("r", "p")

    def __init__(self, *a):
        if a and isinstance(a[0], Vector3):
            assert len(a) == 1
            a = a[0].v
        assert len(a) in (0, 3, 12), len(a)
        self.p = np.array([number(q) for q in a[:3]] or (0.0, 0, 0))
        self.r = np.array([number(q) for q in a[3:]]).reshape(3, 3) if len(a) == 12 else np.eye(3)

    @staticmethod
    def of(r, p):
        new = CFrame.__new__(CFrame)
        new.r, new.p = r, p
        return new

    @staticmethod
    def Angles(x, y, z):
        c, s = np.cos((x, y, z)), np.sin((x, y, z))
        rx = np.array([[1, 0, 0], [0, c[0], -s[0]], [0, s[0], c[0]]])
        ry = np.array([[c[1], 0, s[1]], [0, 1, 0], [-s[1], 0, c[1]]])
        rz = np.array([[c[2], -s[2], 0], [s[2], c[2], 0], [0, 0, 1]])
        return CFrame.of(rx @ ry @ rz, np.zeros(3))

    def lua_get(self, k):
        if k == "Position":
            return Vector3(*self.p.tolist())
        return float(self.p["XYZ".index(k)])

    def __mul__(self, o):
        if isinstance(o, Vector3):
            return Vector3(*(self.r @ o.v + self.p).tolist())
        assert isinstance(o, CFrame), o
        return CFrame.of(self.r @ o.r, self.r @ o.p + self.p)

    def Orthonormalize(self):
        u, _, v = np.linalg.svd(self.r)
        return CFrame.of(u @ v, self.p)

    def Inverse(self):
        return CFrame.of(self.r.T, -self.r.T @ self.p)

    def ToObjectSpace(self, o):
        return self.Inverse() * o

    def PointToObjectSpace(self, v):
        d = [a - b for a, b in zip(v.v, self.p.tolist())]
        r = self.r
        return Vector3(*(float(r[0, i] * d[0] + r[1, i] * d[1] + r[2, i] * d[2]) for i in range(3)))

    def Lerp(self, o, t):
        assert t in (0, 1), "only its ends are done"
        return o if t else self


class Color3:
    def __init__(self, r=0, g=0, b=0):
        self.v = (number(r), number(g), number(b))

    @staticmethod
    def fromRGB(r, g, b):
        return Color3(r / 255, g / 255, b / 255)

    @staticmethod
    def fromHex(h):
        assert len(h) == 6, h
        return Color3.fromRGB(*(int(h[i : i + 2], 16) for i in (0, 2, 4)))


class Region3:
    def __init__(self, low, high):
        self.low, self.high = low.v, high.v
        assert all(a < b for a, b in zip(low.v, high.v))


class Region3int16:
    def __init__(self, low, high):
        self.low, self.high = low.v, high.v
        assert all(a <= b for a, b in zip(low.v, high.v))


class Plain:
    def __init__(self, *a):
        self.v = a


class Vector2(Plain):
    pass


class NumberRange(Plain):
    pass


class NumberSequenceKeypoint(Plain):
    pass


class NumberSequence:
    def __init__(self, points):
        self.v = points.arr[1:]
        assert self.v[0].v[0] == 0 and self.v[-1].v[0] == 1


class ColorSequence(Plain):
    pass


class TweenInfo(Plain):
    pass


class EnumItem:
    def __init__(self, kind, name):
        self.kind, self.Name = kind, name

    def __repr__(self):
        return f"Enum.{self.kind}.{self.Name}"


ENUMS = {
    "Material": "Plastic SmoothPlastic Neon Wood WoodPlanks Marble Slate Concrete Granite Brick Pebble Cobblestone CorrodedMetal DiamondPlate Foil Metal Grass Sand Fabric Ice Glass ForceField Asphalt Ground Plaster Rubber CeramicTiles Cardboard Carpet LeafyGrass Limestone Pavement Rock Snow Mud Basalt CrackedLava Glacier Salt Sandstone",
    "ModelStreamingMode": "Default Atomic Persistent PersistentPerPlayer Nonatomic", "RenderFidelity": "Automatic Precise Performance", "CollisionFidelity": "Default Hull Box PreciseConvexDecomposition",
    "NormalId": "Top Bottom Front Back Left Right", "PartType": "Ball Block Cylinder Wedge CornerWedge", "EasingStyle": "Linear Sine Quad", "EasingDirection": "In Out InOut",
}


class EnumList:
    def __init__(self, kind, names):
        self.items, self.kind = {n: EnumItem(kind, n) for n in names.split()}, kind

    def lua_get(self, k):
        if k not in self.items:
            raise LuaError(f"{k} is not a valid member of Enum.{self.kind}")
        return self.items[k]


class Enums:
    all = {k: EnumList(k, v) for k, v in ENUMS.items()}

    def lua_get(self, k):
        return self.all[k]


ENUM = Enums()

# ------------------------------------------------------------------------------- Instances

BASE_PART = {"Size": Vector3, "CFrame": CFrame, "Anchored": bool, "CanCollide": bool, "CanTouch": bool, "CanQuery": bool, "CastShadow": bool, "Transparency": NUMBER, "Color": Color3, "Material": "Material", "MaterialVariant": str}
SPREAD = {"Name": str, "Parent": object}
CLASSES = {  # Its parents, and its properties.
    "Folder": ((), {}), "DataModel": ((), {}), "Workspace": (("Model", "PVInstance"), {}), "ServerStorage": ((), {}), "MaterialService": ((), {}), "HttpService": ((), {}), "CollectionService": ((), {}), "TweenService": ((), {}),
    "Model": (("PVInstance",), {"PrimaryPart": object, "ModelStreamingMode": "ModelStreamingMode"}),
    "Part": (("BasePart", "PVInstance"), {**BASE_PART, "Shape": "PartType"}), "MeshPart": (("BasePart", "PVInstance"), {**BASE_PART, "TextureID": str, "RenderFidelity": "RenderFidelity", "CollisionFidelity": "CollisionFidelity"}),
    "TrussPart": (("BasePart", "PVInstance"), BASE_PART), "Terrain": (("BasePart", "PVInstance"), {}), "TerrainRegion": ((), {}),
    "PointLight": (("Light",), {"Color": Color3, "Brightness": NUMBER, "Range": NUMBER, "Shadows": bool}), "ObjectValue": ((), {"Value": object}), "NumberValue": ((), {"Value": NUMBER}), "StringValue": ((), {"Value": str}),
    "ModuleScript": ((), {"Source": str}), "Script": ((), {"Source": str, "Disabled": bool}), "MaterialVariant": ((), {"BaseMaterial": "Material"}), "BindableEvent": ((), {}),
    "ProximityPrompt": ((), {"ObjectText": str, "ActionText": str, "HoldDuration": NUMBER, "MaxActivationDistance": NUMBER, "RequiresLineOfSight": bool}),
    "ParticleEmitter": ((), {"Texture": str, "Color": ColorSequence, "Size": NumberSequence, "Transparency": NumberSequence, "Lifetime": NumberRange, "Rate": NUMBER, "Speed": NumberRange, "Rotation": NumberRange, "RotSpeed": NumberRange,
                             "SpreadAngle": Vector2, "EmissionDirection": "NormalId", "Acceleration": Vector3, "LightInfluence": NUMBER, "LightEmission": NUMBER}),
}
EVENTS = {"BindableEvent": ("Event",), "NumberValue": ("Changed",), "ProximityPrompt": ("Triggered",)}
ATTRIBUTE = (str, bool, int, float, CFrame, Vector3, Color3)


class Signal:
    def __init__(self):
        self.calls = []

    def Connect(self, f, *_):
        self.calls.append(f)

    Once = Connect

    def fire(self, *a):
        for f in self.calls:
            f(*a)


class Instance:
    count = 0

    def __init__(self, kind, name=None, parent=None, **props):
        self.kind, self.up, self.name, self.kids = kind, None, name or kind, {}
        self.props, self.attributes, self.gone = props, {}, False
        self.up_classes, self.known = CLASSES[kind]
        self.events = {k: Signal() for k in EVENTS.get(kind, ())}
        Instance.count += 1
        if parent is not None:
            self.lua_set("Parent", parent)

    def lua_get(self, k):
        if k == "Name":
            return self.name
        if k == "Parent":
            return self.up
        if k == "ClassName":
            return self.kind
        if k in self.props:
            return self.props[k]
        if k in self.events:
            return self.events[k]
        if k == "Position" and "CFrame" in self.known:
            return self.props["CFrame"].lua_get(k)
        if k in self.known:
            return {"CFrame": CFrame(), "Value": None}.get(k)
        if k == "Terrain" and self.kind == "Workspace":
            return self.terrain
        found = self.FindFirstChild(k)
        if found is None:
            raise LuaError(f"{k} is not a valid member of {self.kind} {self.name}")
        return found

    def lua_set(self, k, v):
        if k == "Name":
            assert type(v) is str and len(v) <= 100
            self.name = v
        elif k == "Parent":
            assert not self.gone, f"the parent of {self.name} is locked"
            assert v is None or isinstance(v, Instance), v
            q = v
            while q is not None:
                assert q is not self, "a thing inside itself"
                q = q.up
            if self.up is not None:
                self.up.kids.pop(id(self), None)
            self.up = v
            if v is not None:
                v.kids[id(self)] = self
        else:
            if k not in self.known:
                raise LuaError(f"{k} is not a valid member of {self.kind} {self.name}")
            want = self.known[k]
            if type(want) is str:
                assert isinstance(v, EnumItem) and v.kind == want, (k, v)
            elif want is not object:
                assert isinstance(v, want) and (want is bool or type(v) is not bool), (self.kind, k, v)
            if k == "Size" and isinstance(v, Vector3):
                least = 2 if self.kind == "TrussPart" else 0.001
                v = Vector3(*(min(2048.0, max(least, q)) for q in v.v))
            if k == "CFrame":
                assert np.isfinite(v.p).all() and np.abs(v.r @ v.r.T - np.eye(3)).max() < 1e-3, ("its turn is not a turn", self.name, v.r)
            if k == "Range":
                assert 0 <= v <= 60, v
            self.props[k] = v

    def __repr__(self):
        return self.name

    def IsA(self, k):
        return k in (self.kind, "Instance") or k in self.up_classes

    def GetChildren(self):
        return Table(self.kids.values())

    def below(self):
        stack = list(self.kids.values())[::-1]
        while stack:
            one = stack.pop()
            yield one
            stack.extend(list(one.kids.values())[::-1])

    def GetDescendants(self):
        return Table(self.below())

    def FindFirstChild(self, name, deep=False):
        return next((q for q in (self.below() if deep else self.kids.values()) if q.name == name), None)

    def WaitForChild(self, name, *_):
        found = self.FindFirstChild(name)
        assert found is not None, f"it would wait for {name} for ever"
        return found

    def FindFirstChildOfClass(self, kind):
        return next((q for q in self.kids.values() if q.kind == kind), None)

    def FindFirstAncestor(self, name):
        q = self.up
        while q is not None and q.name != name:
            q = q.up
        return q

    def Clone(self):
        new = Instance(self.kind, self.name, None, **self.props)
        new.attributes = dict(self.attributes)
        for q in self.kids.values():
            copy = q.Clone()
            copy.lua_set("Parent", new)
            if self.props.get("PrimaryPart") is q:
                new.props["PrimaryPart"] = copy
        return new

    def Destroy(self):
        for q in list(self.kids.values()):
            q.Destroy()
        self.lua_set("Parent", None)
        self.gone = True

    def ClearAllChildren(self):
        for q in list(self.kids.values()):
            q.Destroy()

    def GetAttribute(self, k):
        return self.attributes.get(k)

    def SetAttribute(self, k, v):
        assert k.replace("_", "").isalnum() and k.isascii() and len(k) <= 100 and not k.startswith("RBX"), f"the name {k!r} of an attribute"
        assert v is None or type(v) in ATTRIBUTE, f"the attribute {k} of {self.name} cannot be {v!r}"
        self.attributes[k] = v

    def GetPivot(self):
        if self.kind == "Model":
            first = self.props.get("PrimaryPart")
            return first.props["CFrame"] if first else self.GetBoundingBox()[0]
        return self.props.get("CFrame", CFrame())

    def PivotTo(self, to):
        move = to * self.GetPivot().Inverse()
        for q in [self, *self.below()]:
            if "CFrame" in q.props:
                q.lua_set("CFrame", move * q.props["CFrame"])

    def GetBoundingBox(self):
        some = [q for q in self.below() if "CFrame" in q.props]
        if not some:
            return Multi((CFrame(), Vector3()))
        first = self.props.get("PrimaryPart")
        turn = first.props["CFrame"].r if first else np.eye(3)
        corners = np.array([turn.T @ (q.props["CFrame"].r @ (np.array((a, b, c)) * q.props["Size"].v / 2) + q.props["CFrame"].p) for q in some for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)])
        low, high = corners.min(0), corners.max(0)
        return Multi((CFrame.of(turn, turn @ ((low + high) / 2)), Vector3(*(high - low).tolist())))

    # Those of the services.

    def GetService(self, name):
        found = self.FindFirstChild(name)
        assert found, f"there is no service {name}"
        return found

    def JSONDecode(self, text):
        def turn(v):
            return Table([turn(q) for q in v]) if type(v) is list else Table((), {k: turn(q) for k, q in v.items()}) if type(v) is dict else v

        return turn(json.loads(text))

    def AddTag(self, one, tag):
        one.tags = {*getattr(one, "tags", ()), tag}

    def Create(self, what, info, goal):
        def play():
            for k, v in goal.h.items():
                what.lua_set(k, v)
                what.events["Changed"].fire(v)
            tween.events["Completed"].fire()

        tween = luau.Library(events={"Completed": Signal()}, Play=play)
        tween.Completed = tween.events["Completed"]
        return tween

    def Fire(self, *a):
        self.events["Event"].fire(*a)


class Terrain(Instance):
    """Voxels of 4 studs, from the cell `low`: what each is of, how full, and its water."""

    def __init__(self, low, size, inclusive):
        super().__init__("Terrain")
        self.low, self.inclusive = np.array(low), inclusive  # inclusive: whether the last cell of CopyRegion counts.
        self.slot, self.solid, self.wet = np.zeros(size, np.int16), np.zeros(size, np.float32), np.zeros(size, np.float32)
        self.written = 0

    def window(self, low, high):
        a, b = np.array(low) - self.low, np.array(high) - self.low
        assert (a >= 0).all() and (b <= self.solid.shape).all(), ("out of the terrain that there is", low, high)
        return tuple(slice(int(p), int(q)) for p, q in zip(a, b))

    def cells(self, region, cell):
        assert cell == 4
        low, high = np.array(region.low) / 4, np.array(region.high) / 4
        assert (low == low.round()).all() and (high == high.round()).all(), "the region is not on the grid"
        assert np.prod(high - low) <= 4194304
        return self.window(low, high)

    def ReadVoxelChannels(self, region, cell, names):
        w = self.cells(region, cell)
        channels = {"SolidMaterialIndex": self.slot, "SolidOccupancy": self.solid, "LiquidOccupancy": self.wet}
        return Table((), {n: Table([Table([Table(z) for z in y]) for y in channels[n][w].tolist()]) for n in names.arr[1:]})

    def WriteVoxelChannels(self, region, cell, channels):
        w = self.cells(region, cell)
        shape = self.solid[w].shape
        for n, target in (("SolidMaterialIndex", self.slot), ("SolidOccupancy", self.solid), ("LiquidOccupancy", self.wet)):
            new = np.array([[z.arr[1:] for z in y.arr[1:]] for y in channels.get(n).arr[1:]], np.float32)
            assert new.shape == shape, (new.shape, shape)
            target[w] = new
        solid, slot = self.solid[w], self.slot[w]
        assert (solid >= 0).all() and (solid <= 1).all() and ((solid > 0) <= (slot > 0)).all(), "something solid of air"
        self.written += 1

    def CopyRegion(self, region):
        w = self.window(region.low, np.array(region.high) + self.inclusive)
        new = Instance("TerrainRegion")
        new.data = [q[w].copy() for q in (self.slot, self.solid, self.wet)]
        return new

    def PasteRegion(self, one, corner, empty):
        assert empty is True
        w = self.window(corner.v, np.array(corner.v) + one.data[0].shape)
        for target, data in zip((self.slot, self.solid, self.wet), one.data):
            target[w] = data


def world(terrain):
    """A game with nothing in it: its globals for the modules."""
    game = Instance("DataModel", "Game")
    for name in ("Workspace", "ServerStorage", "MaterialService", "HttpService", "CollectionService", "TweenService"):
        Instance(name, name, game)
    workspace = game.FindFirstChild("Workspace")
    workspace.terrain = terrain
    terrain.lua_set("Parent", workspace)
    making = lambda kind, parent=None: Instance(kind, None, parent) if kind in CLASSES else (_ for _ in ()).throw(LuaError(f"there is no class {kind}"))
    new = lambda c, **more: luau.Library(new=c, **more)
    out = {"game": game, "workspace": workspace, "Enum": ENUM, "Instance": luau.Library(new=making), "task": luau.Library(wait=lambda *_: 0), "Vector3": new(Vector3, one=Vector3(1, 1, 1), zero=Vector3()), "CFrame": new(CFrame, Angles=CFrame.Angles),
           "Color3": new(Color3, fromRGB=Color3.fromRGB, fromHex=Color3.fromHex)}
    for c in (Vector3int16, Region3, Region3int16, Vector2, NumberRange, NumberSequence, NumberSequenceKeypoint, ColorSequence, TweenInfo):
        out[c.__name__] = new(c)
    loaded = {}

    def require(module):
        if id(module) not in loaded:
            loaded[id(module)] = luau.load(module.props["Source"], module.name, {**out, "script": module})
        return loaded[id(module)]

    out["require"] = require
    return out


def read(path, parent):
    """The instances of a .rbxmx."""
    import xml.etree.ElementTree as ET

    def item(node, up):
        new = Instance(node.get("class"))
        for p in node.find("Properties"):
            if p.get("name") == "Name":
                new.name = p.text
            else:
                new.lua_set(p.get("name"), p.text == "true" if p.tag == "bool" else p.text or "")
        new.lua_set("Parent", up)
        for q in node.findall("Item"):
            item(q, new)
        return new

    return [item(q, parent) for q in ET.parse(path).getroot().findall("Item")][0]
