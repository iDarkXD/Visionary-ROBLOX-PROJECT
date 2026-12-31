from PIL import Image,ImageDraw,ImageFont,ImageEnhance
import json,math
K=1.5  # pixels per 2 studs
X0,Z0,X1,Z1=2304,2404,5764,4264
im=Image.open('band.ppm').convert('RGB'); im=im.crop((0,(Z0-2004)//2,(X1-2304)//2,(Z1-2004)//2)); im=im.resize((int(im.width*K),int(im.height*K)),Image.LANCZOS)
im=ImageEnhance.Color(im).enhance(0.45)
im=im.convert('RGBA'); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
P=lambda x,z:((x-X0)/2*K,(z-Z0)/2*K)
F=lambda s:ImageFont.truetype('segoeuib.ttf',s)
L=json.load(open('lines.json'))
def road(n,w,c):
    d.line([P(a,b) for a,b,_ in L[n]],fill=c,width=round(w/2*K),joint='curve')
def zone(pts,c,dash=False):
    q=[P(*p) for p in pts]; d.polygon(q,fill=(*c,165)); d.line(q+[q[0]],fill=(255,255,255,255),width=4,joint='curve')
rect=lambda a,b,c,e:[(a,c),(b,c),(b,e),(a,e)]
zone(rect(4080,5540,3060,4034),(208,138,46))
zone(rect(3260,4080,3450,4000),(47,143,86))
nw=[(3560,3060),(4080,3060),(4080,3308),(3860,3322),(3760,3326),(3660,3318),(3560,3278)]
zone(nw,(47,120,196))
zone(rect(4080,4560,2600,3060),(120,120,125)); zone(rect(4900,5540,2822,3060),(120,120,125))
a=math.radians(26); c,s=math.cos(a),math.sin(a)
zone([(2740+u*c-v*s,3020+u*s+v*c) for u,v in ((-300,-60),(300,-60),(300,60),(-300,60))],(196,71,127))
road('A1',82,(40,40,40,255)); road('R14',32,(40,40,40,255)); road('R15',19,(107,74,42,255))
def bridge(p,q,w):
    d.line([P(*p),P(*q)],fill=(255,255,255,255),width=round(w/2*K)+8); d.line([P(*p),P(*q)],fill=(215,45,40,255),width=round(w/2*K))
bridge((3260,3480),(3045,3155),40); bridge((3660,3455),(3660,3312),40)
def T(t,x,z,s,al='mm'):
    d.multiline_text(P(x,z),t,font=F(s),fill=(255,255,255,255),anchor=al,align='center',stroke_width=4,stroke_fill=(15,15,15,255),spacing=4)
T('CIUDAD ACTUAL\n1.460 x 974',4810,3520,46)
T('1. OESTE\n820 x 550\nse rellena el valle (+32 %)',3680,3735,34)
T('2. NOROESTE\n520 x 270 (+10 %)',3830,3175,25)
T('3. LA OTRA MESETA\n600 x 120, misma altura',2745,2790,27)
T('4. CAÑÓN DEL NORTE\n480 x 460 (+16 %)',4320,2790,27)
T('5. NORESTE\n640 x 238 (+11 %)',5220,2940,27)
T('Puente de 370',2960,3440,26); T('Paso de 130\nsobre la autopista',3395,3405,22)
T('Autopista 1',3100,2820,24); T('Carretera\ndel Hielo',4745,2560,22); T('Cueva',5110,2580,22)
T('Montañas del borde del mapa',4500,4185,32); T('Montañas',3830,2700,28); T('Montañas',2780,3800,28)
im=Image.alpha_composite(im,ov).convert('RGB')
bar=Image.new('RGB',(im.width,im.height+64),(29,32,36)); bar.paste(im,(0,0)); e=ImageDraw.Draw(bar)
e.text((24,im.height+14),'Hasta dónde puede crecer Lost Vegas. El norte está arriba. Medidas en studs. Rojo: puente o paso.',font=F(27),fill=(240,240,235))
L5=500/2*K; e.line([(im.width-L5-40,im.height+46),(im.width-40,im.height+46)],fill=(240,240,235),width=5); e.text((im.width-40-L5/2,im.height+22),'500 studs',font=F(20),fill=(240,240,235),anchor='mm')
o='C:/Users/gtmur/OneDrive/Escritorio/Visionary ROBLOX PROJECT - town/previews/Las_Vegas/14_Hasta_donde_puede_crecer.png'
bar.save(o); print(bar.size)
