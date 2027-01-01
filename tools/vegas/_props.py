import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, importlib
import base,kit,build
st=kit.Store(); base.library(st); k=kit.Kit(st,"x")
for m in build.MODULES:
    importlib.import_module(m).build(k)
out=[]
for n,p in sorted(st.props.items()):
    v=np.vstack([s[1] for g in p["solids"].values() for s in g]) if p["solids"] else np.zeros((1,3))
    a,b=v.min(0),v.max(0); out.append("%s %.1f..%.1f %.1f..%.1f %.1f..%.1f"%(n,a[0],b[0],a[1],b[1],a[2],b[2]))
open(os.environ["OUT"]+"/props.txt","w").write("\n".join(out)); print(len(out))
