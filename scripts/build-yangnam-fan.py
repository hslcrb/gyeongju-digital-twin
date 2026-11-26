"""Yangnam EC-2 area exposed fan-shaped columnar jointing; geometry only, no coastal navigation data."""
from pathlib import Path
import bpy,sys,math,json,random,bisect,hashlib
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.noise import noise as mn
from math import sin,cos,pi,exp,sqrt,hypot
IN,DSM,OUT=map(Path,sys.argv[sys.argv.index('--')+1:]);OUT=OUT.resolve();OUT.mkdir(parents=True,exist_ok=True)
A=json.loads(IN.read_text());S=json.loads(DSM.read_text());E,N=A['projectOriginEN']
P=A['coreXY'][:-1]; Q=A['northXY'][:-1]
CV=A['coastXY']
x0,y0,x1,y1=-86,-136,278,156
replacement=(x0,y0,x1,y1);SeaZ=-.80
bvh=BVHTree.FromPolygons(S['v'],S['f'],all_triangles=True)
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
r=random.Random(2011536)
def clamp(t):return min(1,max(0,t))
def sm(t):
    v=clamp(t);return v*v*(3-2*v)
def mix(a,b,k):return a+(b-a)*k
def noise(x,y,z,s=1):return mn(Vector((s*x+11.91,s*y-9.29,s*z+17.79)),noise_basis='PERLIN_ORIGINAL')
def signed(poly,x,y):
    b=False;D=1e10
    for a,c in zip(poly,poly[1:]+poly[:1]):
        u,v=c[0]-a[0],c[1]-a[1]
        t=clamp(((x-a[0])*u+(y-a[1])*v)/max(.00000001,u*u+v*v))
        D=min(D,(x-a[0]-u*t)**2+(y-a[1]-v*t)**2)
        if (a[1]>y)!=(c[1]>y) and x<a[0]+(c[0]-a[0])*((y-a[1])/(c[1]-a[1])):b=not b
    return sqrt(D)*(1 if b else -1)
def ground(x,y):
    q,_,i,_=bvh.ray_cast((x,y,150),(0,0,-1),350)
    if q is None: raise ValueError(f'DSM no hit {(x,y)}')
    tx=S['f'][i];co=[S['c'][j] for j in tx]
    return q.z,tuple(sum(p[k] for p in co)/3 for k in range(3))
def coll(s):
    a=bpy.data.collections.new(s);scene.collection.children.link(a);return a
ter=coll('01 · 보이는 해안 접합')
rocks=coll('02 · EC-2 부채꼴 주상절리 외부')
env=coll('03 · 렌더용 동해, 포말, 카메라')
def paint(name,c,rough=.79,metal=0,bump=None,vertex=True):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    nodes=m.node_tree.nodes;l=m.node_tree.links;p=nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if vertex:
        v=nodes.new('ShaderNodeVertexColor');v.layer_name='BasaltRockColor';l.new(v.outputs['Color'],p.inputs['Base Color'])
    if bump:
        tc=nodes.new('ShaderNodeTexCoord');b=nodes.new('ShaderNodeTexNoise');b.inputs['Scale'].default_value=bump[0];b.inputs['Detail'].default_value=4.2
        l.new(tc.outputs['Object'],b.inputs['Vector'])
        n=nodes.new('ShaderNodeBump');n.inputs['Strength'].default_value=bump[1];n.inputs['Distance'].default_value=bump[2]
        l.new(b.outputs['Fac'],n.inputs['Height']);l.new(n.outputs['Normal'],p.inputs['Normal'])
    return m
bas=paint('Yangnam basalt · weathered independent outcrop faces',(.23,.22,.205),.83,bump=(19.3,.61,.036))
seaStone=paint('Yangnam basalt · splash darkening',(.095,.118,.100),.61,bump=(22.5,.68,.038))
groundMat=paint('Yangnam OSM coast / exact DSM rim',(.20,.28,.14),.9,bump=(14,.44,.034))
waterMat=paint('동해 시각적 렌더용 수면',(.038,.225,.29),.245,.12,(7.1,.48,.075),vertex=False)
foamMat=paint('정지 포말 · 렌더 전용',(.66,.81,.76),.45,.05,bump=(29,.17,.010))
def mesh(n,v,f,m,c,col=None,smooth=False):
    d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update()
    o=bpy.data.objects.new(n,d);c.objects.link(o);d.materials.append(m)
    if col:
        p=d.color_attributes.new(name='BasaltRockColor',type='FLOAT_COLOR',domain='POINT')
        p.data.foreach_set('color',[x for a in col for x in (*a,1)])
    if smooth:
        for poly in d.polygons:poly.use_smooth=True
    return o
def tone(x,y,z,t=1):
    wet=sm((z-SeaZ+.18)/1.60)
    w=mix(.53,1,wet)
    b=.147+.074*noise(x,y,z,.43)+.038*noise(x+.74,y-.2,z,6.1)+.025*sin(.77*y-.37*x+.95*z)
    a=sm((noise(x,y,z,1.61)+.4)*1.02)
    iron=.024*a
    return (min(.56,max(.024,(b+iron)*w*t)),min(.53,max(.021,(b+.016-.01*a)*w*t)),min(.50,max(.02,(b-.006-.013*a)*w*t)))
# Visible coast near the translated mapped outcrop. City-scale main shoreline extents
# remain source data; the metre-scale separation follows the view from the observatory.
shore=sorted([(float(y),float(x)) for x,y in CV if y<-25 or y>71]+[
(-24.2,27.7),(-17.6,26.55),(-8.0,27.0),(1.8,28.2),(9.3,31.8),(17.1,33.6),(24.0,35.5),(31.7,42.8),(37.7,47.0),(45.0,56.1),(55.5,65.8),(67.0,61.5)])
Ylist=[p[0] for p in shore]
def shorex(y):
    i=max(1,min(len(shore)-1,bisect.bisect_left(Ylist,y)));a,b=shore[i-1],shore[i]
    return mix(a[1],b[1],clamp((y-a[0])/(b[0]-a[0])))
def rimwt(x,y):
    return sm((x-x0)/48)*sm((y-y0)/64)*sm((y1-y)/65)*sm((x1-x)/31)
def shoregrade(x,y,z0):
    d=shorex(y)-x
    shape=.42*noise(x,y,2,.124)+.28*noise(x,y,4,.61)
    if d>0:
        zz=SeaZ+.19+17.5*(1-exp(-d/18.4))+shape*(1.0 if d<20 else .72)
    else:
        # This is an optical carve to uncover the app's baseline ocean plane.
        zz=SeaZ-.11-.40*sm(-d/11)+shape*.075
        if x>shorex(y)+105:
            zz=SeaZ-.20
    # Preserve equivalent model exactly at the exterior perimeter.
    k=rimwt(x,y)*(1-sm((d-2)/18)) if d>0 else rimwt(x,y)
    return mix(z0,zz,k),k,d
def axis(vals):
    a=[]
    for q in sorted(vals):
        if not a or q-a[-1]>.001:a.append(q)
    return a
XX={x0,x1};YY={y0,y1}
XX.update(x for x in range(x0,x1,4));YY.update(y for y in range(y0,y1,4))
XX.update(x for x in range(17,85,2));YY.update(y for y in range(-33,99,2))
# Exact packed DSM rim facet crossing intervals.
for t in S['f']:
    for i,j in zip(t,t[1:]+t[:1]):
        a,b=S['v'][i],S['v'][j]
        for z,planes,out,low,high in [(0,[x0,x1],YY,y0,y1),(1,[y0,y1],XX,x0,x1)]:
            z0,z1=a[z],b[z]
            if abs(z0-z1)<1e-9:continue
            for p in planes:
                q=(p-z0)/(z1-z0)
                v=mix(a[1-z],b[1-z],q)
                if 0<=q<=1 and low+.001<v<high-.001:out.add(round(v,7))
XX,YY=axis(XX),axis(YY);w=len(XX)
V=[];F=[];C=[]
for j,y in enumerate(YY):
    for i,x in enumerate(XX):
        g,c=ground(x,y);z,k,d=shoregrade(x,y,g)
        V.append((x,y,z))
        v=.08+.014*noise(x,y,z,.31)
        rock=tone(x,y,z,.81)
        gray=mix(0.10,.28,sm((d-2)/13))
        rgba=tuple(mix(rock[n],v+(.075 if n==1 else .015 if n==0 else -.015),gray) for n in range(3))
        C.append(tuple(mix(c[n],rgba[n],k) for n in range(3)))
for j in range(len(YY)-1):
    for i in range(len(XX)-1):
        a=j*w+i;b=a+1;c=b+w;d=a+w
        F.extend([(a,b,c),(a,c,d)] if (i+j)%2 else [(a,b,d),(b,c,d)])
p=mesh('Yangnam regional coastline fitted DSM rim',V,F,groundMat,ter,C,True)
p['source_reference']='Packed regional DSM exact boundary; interior exposure corrected to reference above-sea OSM/profile'
p['not_bathymetry']=True
# Minimal preview contextual sea. No painted overlay, water or new sea triangle exported.
wv=[(-2400,-2400,SeaZ),(2400,-2400,SeaZ),(2400,2400,SeaZ),(-2400,2400,SeaZ)]
mesh('양남 모형 렌더용 바다',wv,[(0,1,2,3)],waterMat,env)
# Mapped landform skin, with stepped outcrop plateau kept below exposed manufactured
# beam tops. The polygon boundary follows OSM, not a rectangle around the station.
vcache={}
try:
    from mathutils.geometry import delaunay_2d_cdt
except ImportError:
    raise SystemExit('Blender 4.x Delaunay triangulation required')
def substrate(poly,name,north=False):
    points=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        num=max(2,math.ceil(hypot(b[0]-a[0],b[1]-a[1])/.58))
        points.extend((mix(a[0],b[0],i/num),mix(a[1],b[1],i/num)) for i in range(num))
    l=len(points)
    mnx,mxx=min(v[0] for v in poly),max(v[0] for v in poly)
    mny,mxy=min(v[1] for v in poly),max(v[1] for v in poly)
    for k in range(math.floor(mnx),math.ceil(mxx)+1):
        for j in range(math.floor(mny),math.ceil(mxy)+1):
            X,Y=k+r.uniform(-.19,.21),j+r.uniform(-.2,.2)
            if signed(poly,X,Y)>.27:points.append((X,Y))
    vv,ed,ff,*_=delaunay_2d_cdt([Vector(p) for p in points],[(i,(i+1)%l) for i in range(l)],[list(range(l))],1,1e-6)
    V=[]; C=[]
    for P2 in vv:
        X,Y=P2[:]
        zedge=max(0,signed(poly,X,Y))
        fanDip=(.68*exp(-((X-51)**2+(Y+7)**2)/78)) if not north else .0
        zz=SeaZ-.045+sm(zedge/2.8)*(1.64-fanDip)+(.29*noise(X,Y,4,.53)+.33*noise(X,Y,7,.18))*sm(zedge/3)
        if north:
            zz+=sm(zedge/4)*(.66+.51*sin(X*.35+Y*.23))
        V.append((X,Y,zz));C.append(tone(X,Y,zz,.79))
    F=[]
    for face in ff:
        X=sum(V[i][0] for i in face)/len(face);Y=sum(V[i][1] for i in face)/len(face)
        if signed(poly,X,Y)<-1e-3:continue
        F.append(tuple(face))
    ob=mesh(name,V,F,seaStone,rocks,C,False)
    ob['basis']='OSM mapped exposed rock only; relief shape is approximate.'
    return ob
core=substrate(P,'1210815300 · 읍천 주상절리 매핑 노출암 윤곽')
substrate(Q,'1210831785 · 인접 노출암 맥락 윤곽',True)
# Actual every longitudinal element has an irregular, closed polygonal basalt cross section.
data={}
all_axes=[]
class Part:
    def __init__(self):self.V=[];self.F=[];self.C=[]
    def add(self,V,F,C):
        k=len(self.V);self.V.extend(V);self.F.extend(tuple(i+k for i in f) for f in F);self.C.extend(C)
def part(g):return data.setdefault(g,Part())
def prism(group,A,B,W,D,n=None,split=False,bend=.05,tint=1):
    A=Vector(A);B=Vector(B);rvec=B-A;L=rvec.length
    if L<.38:return
    n=n or r.choices([4,5,6,7,8],[15,37,39,7,2])[0]
    assert n>=4
    tangent=rvec.normalized();side=tangent.cross(Vector((0,0,1))).normalized();up=side.cross(tangent).normalized()
    a0=r.uniform(.08,.45);a=[(j+a0)*2*pi/n+r.uniform(-.12,.12) for j in range(n)]
    shapes=[(sin(x)*r.uniform(.87,1.12),cos(x)*r.uniform(.91,1.10)) for x in a]
    if split and L>3.05:
        a=r.uniform(.29,.46);b=r.uniform(.58,.80);g=r.uniform(.019,.061)/L
        pieces=[(0,a-g),(a+g,b-g),(b+g,1)] if L>6.7 and r.random()<.62 else [(0,b-g),(b+g,1)]
    else:pieces=[(0,1)]
    airy=r.uniform(-.115,.14)
    for start,end in pieces:
        V=[];C=[];F=[]
        for j,z in enumerate([start,start+(end-start)*.15,start+(end-start)*.66,end]):
            p=A+rvec*z + side*(sin(pi*z)*bend)+up*(bend*.3*sin(pi*z))
            w=W*mix(.77,1.05,z)*r.uniform(.94,1.045)
            d=D*mix(.80,1.05,z)*r.uniform(.90,1.065)
            for sx,sy in shapes:
                # Tiny axial step in fractured cap, not an engineered cut plane.
                q=tuple(p+side*(w*sx)+up*(d*sy)+tangent*(airy*mix(.6,1,z)*(sx+.36*sy)))
                V.append(q); C.append(tone(*q,tint*(.92+.15*clamp(sy*.52+.55))*r.uniform(.90,1.065)))
        for k in range(3):
            for i in range(n):
                a=k*n+i;b=k*n+(i+1)%n;c=b+n;d=a+n
                F.append((a,d,c,b))
        F.append(tuple(range(n)));F.append(tuple(reversed(range(3*n,4*n))))
        part(group).add(V,F,C)
    all_axes.append({'zone':group,'start':list(A),'end':list(B),'sides':n,'lengthM':L,'tiltDeg':math.degrees(math.asin(tangent.z))})
def radius(poly,C,aa,minR=0,maxR=30):
    x,y=C
    dl=.22;d=minR
    while d<maxR and signed(poly,x+d*cos(aa),y+d*sin(aa))>0:d+=dl
    return max(0,d-dl)
# Foliated radial fan on the southern half of the first documented outcrop.
C0=tuple(A['modeledFanPivot'][:2])
fan_counts=[]
for layer in range(3):
    # Multiple clusters, staggered and gradually tilted. No common vertical extrude.
    count=[57,45,40][layer]
    for i in range(count):
        a=math.radians(-122+i*204/(count-1)+r.uniform(-1.65,1.65))
        coreRadius=r.uniform(2.6,4.75)+(0.95 if layer else 0)
        m=radius(P,C0,a,0,22)
        if m<5.05:continue
        e=max(coreRadius+.75,m-r.uniform(.65,1.75)-(layer*.35))
        if e<coreRadius+.56:continue
        if layer==0:
            h0=r.uniform(-.05,.32)
            h1=1.36+1.10*sm((sin(a+.56)+.25)*.82)+.25*sin(a*6.8)+r.uniform(-.35,.40)
            if i in range(count//3,count//3+5):h1-=r.uniform(.35,.81)
        elif layer==1:
            h0=r.uniform(-.49,-.20);h1=.69+.50*cos(a-.24)+r.uniform(-.34,.28)
        else:
            h0=r.uniform(-.89,-.47);h1=.08+.32*sin(a-.35)+r.uniform(-.35,.33)
        p0=(C0[0]+coreRadius*cos(a),C0[1]+coreRadius*sin(a),h0)
        p1=(C0[0]+e*cos(a),C0[1]+e*sin(a),h1)
        W=[.60,.55,.56][layer]*(1+r.uniform(-.32,.27));D=[.34,.29,.35][layer]*(1+r.uniform(-.29,.32))
        g=['EC2 바다로 펼친 주 열 · 다각 단면','EC2 부채 하단 · 비스듬한 절리','EC2 젖은 방사형 절리 끝'][layer]
        prism(g,p0,p1,W,D,split=r.random()<.46,bend=r.uniform(-.14,.16),tint=r.uniform(.88,1.19))
# Slightly tilted section across the bay shoulders. Primary axes turn across the exposure.
for row in range(4):
    for j in range(32-row*2):
        y=-24.7+j*1.82+r.uniform(-.42,.42)
        X=43.7+row*.92+.14*y+2.2*sin(y*.144)+r.uniform(-.48,.56)
        if -14.5<y<5.1 and row>0:continue
        a=.89-.40*sin(y*.108)+r.uniform(-.23,.20)
        u=(X,y)
        if signed(P,*u)<1.0:continue
        L=radius(P,u,a,0,12.5)*r.uniform(.61,.92)
        if L<1.42:continue
        Z=.18+row*.42+.95*sm((y+12)/24)+r.uniform(-.27,.33)
        VZ=Z+.80+1.37*sm((y-10)/15)+r.uniform(-.50,.42)
        p0=(X,y,Z);p1=(X+cos(a)*L,y+sin(a)*L,VZ)
        prism('EC2 안쪽·북쪽 휘어진 완경사 기둥',p0,p1,r.uniform(.28,.47),r.uniform(.19,.35),split=r.random()<.51,bend=r.uniform(-.21,.18),tint=r.uniform(.9,1.23))
# Compact jumbled basal cross sections among the radial roots. Short modules at independent
# inclinations avoid repeated parallel plate appearance, but don't claim measured count.
for i in range(153):
    x=r.uniform(31,69);y=r.uniform(-28,31);d=signed(P,x,y)
    if d<.73:continue
    dist=hypot(x-C0[0],y-C0[1]);h=.57+r.uniform(-.36,.39)
    if 3.8<dist<10 and y<.9 and x>45:h*=.54
    if dist<3.8 and r.random()<.73:h+=.43
    a=r.uniform(-pi,pi)
    L=r.uniform(.60,1.68)
    nx,ny=x+L*cos(a),y+L*sin(a)
    if signed(P,nx,ny)<.19:continue
    z=-.18+h*.92+(.35 if y>12 else 0.0)
    prism('EC2 기저부 · 부서진 다각 노출 단면',(x,y,z),(nx,ny,z+r.uniform(-.58,.87)),r.uniform(.26,.55),r.uniform(.23,.46),bend=.08,tint=r.uniform(.64,1.25))
# Northern neighboring body retained as subtle, natural context. Detailed fan not repeated.
for j in range(68):
    x=r.uniform(12,66);y=r.uniform(22,92)
    if signed(Q,x,y)<.58:continue
    drift=r.uniform(-.54,.58);a=.4+drift
    L=min(radius(Q,(x,y),a,0,9)*.76,r.uniform(1.1,5.9))
    if L<.6:continue
    z=.39+.45*sm((x-30)/12)+r.uniform(-.22,.59)
    prism('북쪽 근경 · 분리된 암반 절리',(x,y,z),(x+L*cos(a),y+L*sin(a),z+r.uniform(-.55,1.22)),r.uniform(.24,.58),r.uniform(.2,.45),split=r.random()<.22,tint=r.uniform(.60,1.04))
# Mineral rock bed rises into the joined polygonal sections; keeping only the
# weathered caps and joints proud avoids floating rods on a flat pedestal.
examples=[a for a in all_axes if a['zone'].startswith('EC2')]
C=core.data.color_attributes.get('BasaltRockColor')
for i,v in enumerate(core.data.vertices):
    x,y,z=v.co;edge=signed(P,x,y)
    if edge<.04:continue
    target=z
    for a in examples:
        x0a,y0a,z0a=a['start'];x1a,y1a,z1a=a['end']
        dx,dy=x1a-x0a,y1a-y0a;L2=dx*dx+dy*dy
        t=clamp(((x-x0a)*dx+(y-y0a)*dy)/max(.0001,L2))
        dd=hypot(x-x0a-dx*t,y-y0a-dy*t)
        if dd>1.46:continue
        v0=mix(z0a,z1a,t)-.23+.072*noise(x,y,t,1.45)
        m=sm((1.46-dd)/.91)
        target=max(target,mix(z,v0,m))
    rt=.16*noise(x,y,3.,1.1)+.13*noise(x,y,2.0,2.44)
    v.co.z=z+(target-z+rt)*sm(edge/.87)
    C.data[i].color=(*tone(x,y,v.co.z,.87),1.)
core.data.update()
for g,a in data.items():
    m=seaStone if '젖은' in g else bas
    ob=mesh(g,a.V,a.F,m,rocks,a.C,False)
    ob['scope']='Closed, irregular 4–8 sided prisms, oriented individually; illustrative, not measured rock inventory.'
# Visible shore rubble land strip, not structures or a route.
b=Part()
for i in range(224):
    Y=r.uniform(-105,130);edge=shorex(Y);X=edge+r.uniform(-5.9,1.9)
    b0,_=ground(X,Y);z,_,_=shoregrade(X,Y,b0)
    rad=.11+r.uniform(.01,.57)*(r.random()**1.5)
    sc=r.uniform(.51,.91)
    n=r.randint(5,8)
    V=[];F=[];C=[]
    for row in range(3):
        for j in range(n):
            a=(j+.20*row)*2*pi/n
            q=(X+rad*cos(a)*r.uniform(.68,1.12)*[1,.94,.49][row],Y+rad*sc*sin(a)*r.uniform(.7,1.24)*[1,.88,.54][row],z+rad*[-.23,.37,.77][row]+rad*r.uniform(-.20,.17))
            V.append(q);C.append(tone(*q,r.uniform(.65,1.18)))
    for k in range(2):
        for j in range(n):
            a=k*n+j;c=k*n+(j+1)%n;F.append((a,c,c+n,a+n))
    F.extend([tuple(reversed(range(n))),tuple(2*n+j for j in range(n))]);b.add(V,F,C)
mesh('암반 해안 가장자리 · 낮은 파편',b.V,b.F,seaStone,rocks,b.C)
# Thin, static photographic hints of wash in the Cycles preview only. Never exported.
FV=[];FF=[];FC=[]
for poly in [P,Q]:
    for a,b in zip(poly,poly[1:]+poly[:1]):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L<.8:continue
        t=(Vector(b)-Vector(a)).normalized();fn=Vector((t.y,-t.x))
        m=(Vector(a)+Vector(b))*.5
        if signed(poly,*(m+fn*.9))>0:fn=-fn
        n=max(2,int(L/.46))
        for j in range(n):
            u=(j+r.uniform(.12,.82))/n;mid=Vector(a).lerp(Vector(b),u)+fn*r.uniform(.13,1.30)
            if r.random()<.45:continue
            ln=r.uniform(.12,.79);wd=r.uniform(.018,.173)
            pts=[mid+t*ln,mid+t*ln*.62+fn*wd*.67,mid-t*ln*.08+fn*wd,
                 mid-t*ln*.65+fn*wd*.45,mid-t*ln,mid-t*ln*.49-fn*wd*.56,
                 mid+t*ln*.24-fn*wd*.40]
            if any(signed(poly,*x)>.09 for x in pts):continue
            h=SeaZ+.011+r.uniform(.002,.022)
            k=len(FV);FV.extend([(*p,h) for p in pts]);FF.append(tuple(k+i for i in range(len(pts))));f=r.uniform(.40,.99)
            FC.extend([(.59*f,.75*f,.71*f)]*len(pts))
mesh('하얀 동해 연안 포말 참고 · 렌더 전용',FV,FF,foamMat,env,FC)
def sun(name,d,energy,col,size):
    L=bpy.data.lights.new(name,'SUN');L.energy=energy;L.color=col;L.angle=size
    o=bpy.data.objects.new(name,L);env.objects.link(o);o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
sun('동해의 밝은 측광',(-.58,.39,-.78),3.31,(1,.89,.77),.16)
sun('낮은 바다 반사',(.44,-.43,-.37),.61,(.67,.83,1),.30)
world=bpy.data.worlds.new('온화한 동해 하늘');world.use_nodes=True;scene.world=world
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.35,.53,.79,1);bg.inputs[1].default_value=.65
D=bpy.data.cameras.new('부채꼴 해상 노출 보기')
camera=bpy.data.objects.new(D.name,D);env.objects.link(camera);scene.camera=camera
def cam(p,t,l):
    camera.location=p;camera.rotation_euler=(Vector(t)-camera.location).to_track_quat('-Z','Y').to_euler();D.lens=l;D.clip_end=2700
scene.render.engine='CYCLES';scene.cycles.samples=27;scene.cycles.use_denoising=False
scene.render.resolution_x=1500;scene.render.resolution_y=960;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX'
def render(fn):
    scene.render.filepath=str(OUT/fn);bpy.ops.render.render(write_still=True)
def export(name):
    bpy.ops.object.select_all(action='DESELECT')
    for group in [ter,rocks]:
        for o in group.objects:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/name),export_format='GLB',use_selection=True,export_extras=True)
def save(name):bpy.ops.wm.save_as_mainfile(filepath=str(OUT/name),compress=True)
def wc(x,y,z):return [(E+x)*.001,z*.001,-(N+y)*.001]
cam((27,-49.5,45),(49,-5,1.05),32)
scene['scope']='2026 공개 OSM 경계와 경주시·KTO 공개 사진의 노출 암반 윤곽. 수심·조석·동선·실측 모델 아님.'
save('yangnam-columnar-fan.blend')
export('yangnam-columnar-fan.glb')
render('yangnam-columnar-fan-oblique.jpg')
cam((70,-26,10.9),(51.7,-7.9,.65),35)
render('yangnam-columnar-fan-cross-sections.jpg')
for o in list(env.objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(env);scene.camera=None;bpy.context.view_layer.update()
T=Matrix.Translation((E*.001,N*.001,0))@Matrix.Diagonal((.001,.001,.001,1))
for g in [ter,rocks]:
    for o in g.objects:o.matrix_world=T@o.matrix_world
scene['placement']='World units 1 km; x east, Blender y north and GLTF minus-z north.'
save('yangnam-columnar-fan-city.blend')
export('yangnam-columnar-fan-city-raw.glb')
report={
'name':'경주 양남 부채꼴 주상절리','osmCoreWay':1210815300,'osmNorthContextWay':1210831785,'osmRegionalShoreWay':1322778692,'nearbyObservatoryNode':2478562998,'ec2ResearchStationWgs84':A['scientificStationEC2Wgs84'],
'fanPivotWorld':wc(*A['modeledFanPivot']),'fanPivotWgs84':[35.6860244-7.7/111132,129.4743453+51/(111320*cos(math.radians(35.832)))],
'modelOriginXY':A['projectOriginEN'],'fanModelFocusWorld':wc(49,-5,1.05),'obliqueCameraWorld':wc(27,-49.5,45),'detailCameraWorld':wc(70,-26,10.9),
'terrainCutOnly':'경주시_전역_·_Copernicus_DSM','terrainCutWorldXZ':[(E+x0)*.001,-(N+y1)*.001,(E+x1)*.001,-(N+y0)*.001],
'altitudeVisDatumExistingSeaM':SeaZ,'roadsAndExistingOceanUntouched':True,
'axes':{'count':len(all_axes),'polygonSideCounts':{str(n):sum(a['sides']==n for a in all_axes) for n in range(4,9)},
'fanCount':sum('EC2 바다로' in a['zone'] or 'EC2 부채' in a['zone'] or 'EC2 젖은' in a['zone'] for a in all_axes)},
'approximation':'공개 사진 기반 부채 및 노출면 방향·높이 근사. 조사 지점은 물리 배치 원점과 다르다. 1.7km 전 구간, 수심·조석, 비공개 세부 모두 제외.'
}
(OUT/'yangnam-columnar-fan-placement.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
(OUT/'yangnam-columnar-fan-axes.json').write_text(json.dumps(all_axes,ensure_ascii=False,indent=2)+'\n')
print('YANGNAM COMPLETE',report)
