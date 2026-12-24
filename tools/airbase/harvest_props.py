import bpy,sys,numpy as np
from mathutils import Matrix,Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2])
dg=bpy.context.evaluated_depsgraph_get()
want={'Locker':'Locker','Armario de armas':'WeaponCabinet','Máquina expendedora':'VendingMachine','Archivador':'FilingCabinet','Carro de herramientas':'ToolCart','Caja militar':'MilitaryCrate','Caja de madera':'WoodenCrate','Caja de munición':'AmmoBox','Botiquín de pared':'WallMedkit','Silla':'Chair','Banco de espera':'Bench','Sofá':'Sofa','Botonera con poste':'KeypadPost','Palanca':'Lever','Consola':'Console','Panel de lanzamiento':'LaunchPanel','Botonera de pared':'KeypadWall','Consola de Helios':'BigConsole'}
keep=[]
for old,new in want.items():
    c=bpy.data.collections[old]
    obs=[]
    for o in c.all_objects:
        if o.type!='MESH': continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
        me.transform(o.matrix_world)
        n=bpy.data.objects.new('t',me); obs.append(n)
    scene=bpy.context.scene
    for o in obs: scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    for o in obs:
        for u in [u.name for u in o.data.uv_layers if u.name!='Visionary' and len(o.data.uv_layers)>1]: 
            if 'pantalla' not in o.name: o.data.uv_layers.remove(o.data.uv_layers[u])
    bpy.ops.object.join(); j=bpy.context.view_layer.objects.active
    P=np.array([v.co for v in j.data.vertices]); lo,hi=P.min(0),P.max(0)
    j.data.transform(Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2])))
    j.name='LIB_'+new; j.data.name=j.name; keep.append(j)
    print(new,'tris',sum(len(p.vertices)-2 for p in j.data.polygons),[round(v,1) for v in hi-lo],[u.name for u in j.data.uv_layers],len(j.data.materials),[m.name for m in j.data.materials if m and not m.get('studs')])
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o)
for _ in range(3): bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
