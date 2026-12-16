"""Bake the supplied aerial layout in map space. Requires Shapely 2.1."""
from pathlib import Path
from math import sin,cos,radians,degrees,atan2,hypot,pi
from random import Random
from shapely import LineString,Point,Polygon,union_all,constrained_delaunay_triangles
from shapely.ops import polygonize
here=Path(__file__).parent
# Pixel coordinates exclude the image's bottom caption. A line can end at any
# crossing. The union below splits it into actual junction-to-junction links.
downtown=[
(40,[0,277,170,342,280,409,401,442,583,477,752,503]),
(38,[0,559,134,559,290,590,519,600,881,612,1300,638]),
(34,[0,760,250,772,493,781,828,801,1300,825]),
(30,[0,892,252,892,556,906,829,930,904,954]),
(38,[684,391,805,474,894,613,832,682,828,801,983,904]),
(36,[0,32,220,38,505,48,795,50,1300,53]),
(24,[213,151,502,156,680,163,890,166,1300,169]),
(25,[207,279,488,281,679,290,895,290,1132,293]),
(29,[282,378,498,386,684,391,896,402,1300,427]),
(21,[1122,507,1300,528]),
(26,[294,679,566,699]),
(21,[735,505,517,489]),
(24,[0,993,247,994,534,1009]),
(23,[0,1087,296,1086,539,1098]),
(22,[0,1197,247,1199,438,1203]),
(23,[548,1175,824,1199,884,1198]),
(23,[678,1062,829,1078,875,1078]),
(23,[675,1253,850,1265,991,1261]),
(27,[78,0,78,140,80,304]),
(24,[78,138,221,139]),
(35,[218,0,221,139,207,284,170,342,120,493,0,542]),
(24,[0,179,79,182]),
(24,[114,562,135,487,220,461,288,463]),
(23,[297,386,294,576,289,785]),
(24,[352,277,347,585]),
(28,[496,0,502,156,489,287,494,396]),
(20,[598,160,592,390]),
(28,[679,0,680,163,679,290,684,391,657,498]),
(23,[887,0,890,166,896,402,894,613]),
(22,[1137,0,1132,293,1120,628]),
(19,[962,411,951,628]),
(25,[1014,406,1001,628]),
(22,[1106,629,1093,819]),
(20,[956,615,941,815]),
(24,[755,439,728,609]),
(22,[517,486,507,597]),
(21,[565,589,552,794]),
(22,[241,0,240,37]),
(23,[138,548,128,769]),
(26,[678,604,669,792,681,927,672,1300]),
(26,[835,811,823,1000,829,1078,824,1199,859,1300]),
(27,[557,773,549,912,536,1110,535,1300]),
(26,[259,768,247,896,243,999,247,1199,250,1300]),
(22,[435,1004,433,1300]),
(22,[71,886,71,1300]),
(21,[0,673,132,676]),
(24,[1224,816,1186,920]),
(24,[1241,1211,1300,1237])]
satellite=[
(39,[0,210,320,210,675,185,1050,190]),
(33,[0,555,354,545,608,538,1050,561]),
(24,[0,370,350,369,660,350,1050,361]),
(26,[0,805,340,804,661,829,1050,792]),
(25,[0,1023,370,1044,760,1030,1050,1022]),
(25,[0,1290,384,1272,492,1272]),
(25,[0,1510,376,1505,537,1520]),
(22,[875,1272,1050,1256]),
(24,[815,1512,1050,1500]),
(34,[344,0,320,210,350,369,354,545,340,804,370,1044,384,1272,376,1505,373,1730]),
(24,[159,0,166,555,180,812]),
(25,[679,0,675,185,660,350,608,538,661,829,760,1030,761,1092]),
(23,[862,186,851,542,878,809]),
(21,[523,358,511,542]),
(22,[185,1032,186,1286]),
(24,[0,921,180,812,354,545,675,185]),
(27,[0,610,341,803,748,1030]),
(23,[940,1026,958,1729]),
(22,[511,1509,521,1730])]
def bake(small):
    rng=Random(884 if small else 581)
    scale=1 if small else 1.8
    W,H=(1050,1730) if small else (1300,1300)
    cx,cy,r=(684,1310,232) if small else (1074,1076,193)
    lines=[]
    def line(width,coords):
        lines.append((LineString([(x*scale,y*scale) for x,y in zip(coords[::2],coords[1::2])]),width))
    line(23,[0,0,W,0,W,H,0,H,0,0])
    for width,coords in (satellite if small else downtown):line(width,coords)
    # Extend dangling streets to meet nearby centre lines.
    from shapely.ops import nearest_points
    for i,(ls,w) in enumerate(lines):
        if not i:continue
        pts=list(ls.coords)
        for idx in [0,-1]:
            end=Point(pts[idx])
            seg=min((l for j,(l,_) in enumerate(lines) if j!=i),key=end.distance)
            if end.distance(seg)<16*scale:
                near=nearest_points(end,seg)[1]
                a,b=near.coords[0]
                # Tiny overshoot connects oblique T junctions.
                pts[idx]=(a+(a-end.x)*.003,b+(b-end.y)*.003)
        lines[i]=(LineString(pts),w)
    circle=Point(cx*scale,cy*scale).buffer(r*scale,quad_segs=16)
    for i,(ls,w) in enumerate(lines):
        if not i:continue
        pts=list(ls.coords)
        for k in [0,-1]:
            a,b=pts[k]
            dist=hypot(a-cx*scale,b-cy*scale)
            if abs(dist-r*scale)<38*scale:
                pts[k]=(cx*scale+(a-cx*scale)*(r*scale-3)/dist,cy*scale+(b-cy*scale)*(r*scale-3)/dist)
        lines[i]=(LineString(pts),w)
    lines.append((circle.exterior,32))
    net=union_all([l for l,w in lines])
    asphalt=union_all([l.buffer(w/2+1,quad_segs=2) for l,w in lines])
    data={k:[] for k in ['roads','paving','lots','trees','courts','parking','yards']}
    def add(k,*v):data[k].append(v)
    for g in net.geoms:
        for a,b in zip(g.coords,list(g.coords)[1:]):
            if Point(a).distance(Point(b))<1:continue
            mid=LineString([a,b]).interpolate(.5,normalized=True)
            width=max(w for l,w in lines if l.distance(mid)<.1)
            add('roads',*a,*b,width)
    faces=[]
    for poly in polygonize(net):
        inside=poly.difference(asphalt)
        for p in getattr(inside,'geoms',[inside]):
            if p.area>900 and not p.contains(Point(cx*scale,cy*scale)):
                faces.append(p.simplify(4,preserve_topology=True))
    lots=[]
    def lot(x,z,angle,w,d,kind,p):
        u,v=cos(angle),sin(angle)
        def rect(W,D):
            return Polygon([(x+u*a-v*b,z+v*a+u*b) for a,b in [(-W,-D),(W,-D),(W,D),(-W,D)]])
        box=rect(w/2+2,d/2+4)
        if not p.contains(box) or any(box.intersects(q) for q in taken):return False
        taken.append(box)
        lots.append([x,z,-angle,w,d,kind,box])
        return True
    # Buildings around the circular park follow its tangent.
    radius=r*scale
    cnt=15 if small else 28
    taken=[]
    for i in range(cnt):
        a=(i+.5)*2*pi/cnt
        rad=radius-54
        lot(cx*scale+rad*cos(a),cy*scale+rad*sin(a),a-pi/2,49 if small else 53,44 if small else 48,1,circle)
    for i in range(45 if small else 94):
        a=rng.random()*2*pi
        rad=(radius-105)*rng.random()**.5
        add('trees',cx*scale+rad*cos(a),cy*scale+rad*sin(a),rng.uniform(.68,1.62))
    squares=0
    for p in sorted(faces,key=lambda v:-v.area):
        taken=[]
        for tri in constrained_delaunay_triangles(p).geoms:
            if tri.area>3:add('paving',*[n for point in list(tri.exterior.coords)[:3] for n in point])
        c=p.representative_point()
        style=1 if c.x>W*scale*.69 or c.y<H*scale*.18 or (c.x<W*scale*.5 and .39<c.y/(scale*H)<.62) else 2
        if small:style=1
        if not small and squares<2 and c.x>400 and c.x<1800 and p.contains(c.buffer(80)):
            taken.append(c.buffer(80))
            add("courts",c.x,c.y)
            squares+=1
        edges=list(zip(p.exterior.coords,list(p.exterior.coords)[1:]))
        edges.sort(key=lambda ab:-Point(ab[0]).distance(Point(ab[1])))
        for (x,z),(a,b) in edges:
            length=hypot(a-x,b-z)
            if length<54:continue
            angle=atan2(b-z,a-x)
            u,v=cos(angle),sin(angle)
            if not p.contains(Point((a+x)/2-v*2,(b+z)/2+u*2)):
                angle+=pi
                u,v=-u,-v
                x,z=a,b
            pos=5
            while pos<length-42:
                choices=[(53,43),(46,42)] if small else ([(83,60),(62,56),(53,45)] if style==1 else [(119,60),(84,64),(62,56),(53,45)])
                if not small and style==1 and rng.random()<.65:choices=choices[1:]
                for w,d in choices:
                    if pos+w>length:continue
                    dep=d/2+rng.uniform(7,12)
                    if lot(x+u*(pos+w/2)-v*dep,z+v*(pos+w/2)+u*dep,angle+pi,w,d,style,p):
                        pos+=w+rng.uniform(5,13)
                        break
                else:pos+=8
        if p.area>4000:
            if p.contains(c.buffer(33)) and all(q.distance(c)>34 for q in taken):
                add('parking',c.x,c.y)
                taken.append(c.buffer(33))
            minx,minz,maxx,maxz=p.bounds
            for j in range(25):
                v=Point(rng.uniform(minx,maxx),rng.uniform(minz,maxz))
                if p.contains(v) and p.boundary.distance(v)>12 and all(q.distance(v)>10 for q in taken):
                    add('trees',v.x,v.y,rng.uniform(.59,1.1))
                    if j>6:break
        if p.area>8500:
            # Independent seed so additions do not move the existing street lots.
            from shapely import maximum_inscribed_circle
            if taken:
                free=p.difference(union_all(taken).buffer(5,quad_segs=2))
            else:free=p
            for patch in getattr(free,'geoms',[free]):
                if patch.area<1850:continue
                disc=maximum_inscribed_circle(patch,tolerance=1.5)
                if disc.length<19:continue
                x0,z0=disc.coords[0]
                add('yards',x0,z0,min(disc.length-2,57))
    print('faces',len(faces),'lots',len(lots))
    return data,lots,faces

def export(small):
    data,lots,faces=bake(small)
    free=set(range(len(lots)))
    rng=Random(993)
    if not small:
        inventory=[line.split() for line in (here/'metro-inventory.txt').read_text().splitlines()]
        def order(row):
            x,z,name,w,d=row
            return -int(w)*int(d)
        for sx,sz,name,ws,ds in sorted(inventory,key=order):
            w,d=int(ws),int(ds)
            def weight(i):
                x,z,angle,width,depth,style,_=lots[i]
                score=(width-w)*.9+(depth-d)*.52
                if name=='House':
                    score+=0 if style==1 else 55
                    if i<28:score-=79
                if name in ('Tower','Crown','Round','Hotel','Frame'):
                    score+=hypot(x-712,z-1020)*.042
                    if name=='Crown':score-=x*.012
                if name in ('Market','Motel','Garage'): score+=abs(z-340)*.012
                return score+rng.random()*7
            avail=[i for i in sorted(free) if lots[i][3]>=w and lots[i][4]>=d]
            assert avail,(name,w,d)
            index=min(avail,key=weight)
            free.remove(index)
            x,z,a,width,depth,style,_=lots[index]
            addrow=[x,z,a,w,d,int(sx),int(sz)]
            data['lots'].append(addrow)
        assert len(data['courts'])==2
    for i in sorted(free):
        x,z,a,w,d,style,_=lots[i]
        data['lots'].append([x,z,a,w,d,0,style])
    def fmt(n):
        return str(round(n,4) if type(n)==float else n)
    out=['-- Generated by tools/map/avenues.py from the street centre lines.','return {']
    for key,rows in data.items():
        out.append(key+'={')
        for row in rows:out.append('{'+','.join(map(fmt,row))+'},')
        out.append('},')
    out.append('}')
    name='CinderLayout' if small else 'AngelesLayout'
    print(name,{k:len(v) for k,v in data.items()})
    (here.parent/'environment'/(name+'.lua')).write_text('\n'.join(out)+'\n',encoding='utf8')
if __name__=='__main__':
    export(False)
    export(True)
