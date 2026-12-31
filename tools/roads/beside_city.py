"""Tries the joints beside the real model of the city: brings from its file only what is near them."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, math
os.environ["SHOTS"]=","
import shots
from shots import *
P="C:/Users/gtmur/OneDrive/Escritorio/Visionary ROBLOX PROJECT - town/previews/Ciudad_Principal/Ciudad_Principal.blend"
with bpy.data.libraries.load(P,link=True) as (a,b):
    b.objects=[o for o in a.objects if not o.startswith("LIB_")]
C=(-3028,156.5,-5.75)
from mathutils import Matrix, Vector
col=bpy.data.collections.new("Ciudad"); bpy.context.scene.collection.children.link(col)
near=[(-1998,156),(-2100,470),(-2330,590),(-3028,1077),(-2902,-1013),(-3688,-575),(-2180,-909)]
n=0
root=bpy.data.objects.new("Ciudad",None); root.location=C; col.objects.link(root)
for o in b.objects:
    if o is None or o.type!="MESH" or o.data is None: continue
    m=o.matrix_world if o.matrix_world!=Matrix() else o.matrix_basis
    c=m@(sum((Vector(v) for v in o.bound_box),Vector())/8); size=max(o.dimensions)
    if c.z<-12 or not any(math.hypot(c.x+C[0]-x,c.y+C[1]-y)<230+size/2 for x,y in near): continue
    q=bpy.data.objects.new("C",o.data); q.matrix_world=Matrix.Translation(C)@m
    for i,sl in enumerate(o.material_slots):
        if sl.link=="OBJECT": q.material_slots[i].link="OBJECT"; q.material_slots[i].material=sl.material
    col.objects.link(q); n+=1
print("from the city",n,"of",len(b.objects))
_g=stage.ground
def low(*a,**k):
    o=_g(*a,**k); o.location.z-=0.4; return o
stage.ground=low
for name in sys.argv[sys.argv.index("--")+1:]:
    shots.VIEWS[name]("j_"+name)
