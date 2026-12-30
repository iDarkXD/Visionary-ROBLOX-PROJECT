import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import base,kit,numpy as np
s=kit.Store(); base.library(s)
for n,p in sorted(s.props.items()):
    if "meshes" in p:
        P=np.array([v.co for _,m in p["meshes"] for v in m.vertices]); t=sum(len(q.vertices)-2 for _,m in p["meshes"] for q in m.polygons)
    else:
        P=np.vstack([g[1] for l in p["solids"].values() for g in l]); t=sum(kit.count(g[2]) for l in p["solids"].values() for g in l)
    a,b=P.min(0),P.max(0); print(n,t,"x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f"%(a[0],b[0],a[1],b[1],a[2],b[2]))
