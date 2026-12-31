import numpy as np,json,sys
o=sys.argv[1]
z=np.load('previews/Carreteras/relieve.npz'); x,zz,h=z['x'],z['z'],z['height']
i=(x>=2300)&(x<=5960); j=(zz>=2000)&(zz<=4460)
H=h[np.ix_(i,j)].T.astype(float); k=4
H=np.kron(H,np.ones((k,k)))
from numpy import gradient
K=5
def blur(a):
    for ax in (0,1):
        a=sum(np.roll(a,s,ax) for s in range(-2,3))/5
    return a
H=blur(H); gy,gx=gradient(H,2.0)
sh=np.clip(0.95-0.35*gx-0.35*gy,0.45,1.35)
b=np.array([-60,12,40,80,120,136,160,190,230,600]); C=np.array([(70,120,90),(105,150,100),(150,170,105),(200,185,115),(225,170,95),(250,205,120),(215,130,80),(170,95,70),(235,235,235)],float)
c=C[np.clip(np.digitize(H,b)-1,0,8)]*sh[...,None]
c=np.clip(c,0,255).astype(np.uint8)
open(o+'/band.ppm','wb').write(b'P6 %d %d 255\n'%(c.shape[1],c.shape[0])+c.tobytes())
d=json.load(open('previews/Carreteras/trazado.json',encoding='utf8'))
L={n:[(p[0],p[2],p[1]) for p in r['points'] if p[0]>2250 and p[2]>1950] for n,r in d['roads'].items()}
L['M']=[(p[0],p[2],p[1]) for p in d['metro']['points'] if p[0]>2250 and p[2]>1950]
json.dump({k:v for k,v in L.items() if v},open(o+'/lines.json','w'))
