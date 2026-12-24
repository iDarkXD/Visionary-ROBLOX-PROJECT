# Pulls the vehicles of the bunker file into a library: one mesh per vehicle, centred on its own base.
import bpy,bmesh,sys,re,math
from mathutils import Vector,Matrix
from collections import defaultdict
out=sys.argv[sys.argv.index('--')+1]
WANT={'Tank','Carrier','ArmoredCar','Truck','Van','Mrap','Jet','Helicopter','Patriot','Ciws','Interceptor','Launcher','RadarLorry','Tug','WeaponCart','GunNest','Dish','Airlifter','Transport','JetEngine','Cargo','CargoPlane'}
groups=defaultdict(list); names=set()
for o in bpy.data.objects:
    if o.type!='MESH': continue
    n=re.sub(r'( B\d+)?(\.\d+)?$','',o.name); names.add(n)
    if n in WANT:
        c=o.users_collection[0].name if o.users_collection else ''
        groups[(n,c,tuple(round(v,1) for v in o.location))].append(o)
print('NAMES',sorted(names))
seen={}
keep=[]
for (n,c,l),obs in sorted(groups.items()):
    sig=(n,len(obs),sum(len(o.data.polygons) for o in obs),tuple(sorted({m.name for o in obs for m in o.data.materials if m})))
    if sig in seen: continue
    seen[sig]=1
    print(n,c,l,len(obs),sig[2],'rot',tuple(round(math.degrees(a)) for a in obs[0].rotation_euler),'mats',len(sig[3]))
    bpy.ops.object.select_all(action='DESELECT')
    new=[]
    for o in obs:
        k=o.copy(); k.data=o.data.copy(); bpy.context.scene.collection.objects.link(k); new.append(k); k.hide_set(False); k.select_set(True)
    bpy.context.view_layer.objects.active=new[0]
    if len(new)>1: bpy.ops.object.join()
    r=bpy.context.view_layer.objects.active; r.name='LIB_%s_%d'%(n,sum(1 for k in keep if k.name.startswith('LIB_'+n+'_'))); r.data.name=r.name
    keep.append(r)
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
x=0
for o in keep:
    o.location=(0,0,0); print(o.name,[round(v,1) for v in o.dimensions],len(o.data.polygons),'low',round(min(v.co.z for v in o.data.vertices),2))
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
