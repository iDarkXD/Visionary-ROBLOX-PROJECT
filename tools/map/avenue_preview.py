"""Write a local zoomable overview directly from baked Luau coordinates."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[2]
def layout(name):
    data={}
    for raw in (root/'tools/environment'/f'{name}Layout.lua').read_text().splitlines():
        if raw.endswith('={'):
            section=raw[:-2]
            data[section]=[]
        elif raw.startswith('{'):
            data[section].append(json.loads(raw[:-1].replace('{','[').replace('}',']')))
    return data

html="""<!doctype html><html lang="es"><meta charset="utf-8">
<title>Visionary · Atlas urbano</title>
<style>
body{margin:0;color:#ede6d7;background:#172321;font:15px system-ui}header{display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding:16px}b{letter-spacing:.12em;margin-right:18px}button{font:inherit;border:1px solid #7f8c7c;border-radius:5px;background:#263732;color:inherit;padding:7px 12px;cursor:pointer}button.active{background:#e4bf82;color:#202321}canvas{width:100%;height:calc(100vh - 135px);display:block;touch-action:none;cursor:grab}footer{padding:13px;color:#cbd2bd}
</style>
<header><b>VISIONARY / PLANO</b><button>Dead City</button><button>Cinder Borough y central</button><button>Parque circular</button><button>Ambas ciudades</button></header>
<canvas></canvas><footer>Usa la rueda para ampliar y arrastra para recorrer. Las huellas son aproximadas. El contorno dorado marca la reserva de la central.</footer>
<script>
const maps=DATA,canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d'),buttons=[...document.querySelectorAll('button')];
let x,y,s,pointer,selected=0;
const views=[[560,220,2450,2450],[1280,-2435,2010,1850],[1323,987,1020,960],[790,-966,3130,4910]];
function reset(i){selected=i;buttons.forEach((b,j)=>b.classList.toggle('active',i===j));let w,h;[x,y,w,h]=views[i];s=Math.min(canvas.clientWidth/w,canvas.clientHeight/h);draw()}
function line(a,b,c,d,w,color){ctx.strokeStyle=color;ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(a,b);ctx.lineTo(c,d);ctx.stroke()}
function disk(a,b,r,color){ctx.fillStyle=color;ctx.beginPath();ctx.arc(a,b,r,0,7);ctx.fill()}
function draw(){
 const width=canvas.clientWidth,height=canvas.clientHeight;
 canvas.width=2*width;canvas.height=2*height;ctx.scale(2,2);ctx.translate(width/2,height/2);ctx.scale(s,s);ctx.translate(-x,-y);ctx.lineCap='round';
 maps.forEach((m,i)=>{ctx.save();ctx.translate(...(i?[1140,-3300]:[-610,-950]));
 ctx.fillStyle=i?'#605953':'#6b7169';ctx.fillRect(0,0,...(i?[1050,1730]:[2340,2340]));
 for(const [a,b,c,d,w] of m.roads)line(a,b,c,d,w,'#333d3e');
 for(const [a,b,c,d,w] of m.roads)if(w>31)line(a,b,c,d,1.6,'#cbaf79');
 disk(...(i?[684,1310,137]:[1933,1937,252]),'#485f3d');
 for(const [a,b,r] of m.yards)disk(a,b,r*.7,'#536749');
 for(const [a,b,r] of m.trees)disk(a,b,10*r,'#88a36c');
 for(const [a,b,angle,w,d,id] of m.lots){ctx.save();ctx.translate(a,b);ctx.rotate(-angle);ctx.fillStyle='#27312f';ctx.fillRect(3-w/2,4-d/2,w,d);ctx.fillStyle=i?(a<460?'#9e7a60':'#bfaa94'):(w>65?'#e3d8bf':'#c0b39f');ctx.fillRect(-w/2,-d/2,w,d);ctx.restore()}
 ctx.restore()});
 ctx.strokeStyle='#e5b566';ctx.lineWidth=4;ctx.strokeRect(370,-3150,690,640);
 disk(722,-2848,44,'#ae8360');ctx.fillStyle='#f6deac';ctx.font='bold 34px system-ui';ctx.fillText('CENTRAL',630,-2732);
}
buttons.forEach((b,i)=>b.onclick=()=>reset(i));window.onresize=()=>reset(selected);
canvas.onwheel=e=>{e.preventDefault();let f=Math.min(4,Math.max(.05,s*Math.exp(-e.deltaY*.0015)));x+=(e.offsetX-canvas.clientWidth/2)*(1/s-1/f);y+=(e.offsetY-canvas.clientHeight/2)*(1/s-1/f);s=f;draw()};
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointer=e};
canvas.onpointermove=e=>{if(pointer){x-=(e.clientX-pointer.clientX)/s;y-=(e.clientY-pointer.clientY)/s;pointer=e;draw()}};
canvas.onpointerup=canvas.onpointercancel=()=>pointer=null;reset(0)</script></html>"""
(root/'previews/Avenues.html').write_text(html.replace("DATA",json.dumps([layout("Angeles"),layout("Cinder")])),encoding='utf8')
