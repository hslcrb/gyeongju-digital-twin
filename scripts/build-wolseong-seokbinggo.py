"""경주 석빙고: 현존 공개 외관만, 작동 요소·실내 없이."""
import bpy,sys,math,json,random,os
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.noise import noise as mn
from math import cos,sin,pi,exp
terrain,OUT=map(Path,sys.argv[sys.argv.index('--')+1:]);OUT=OUT.resolve();OUT.mkdir(parents=True,exist_ok=True)
S=json.loads(terrain.read_text());B=BVHTree.FromPolygons(S['v'],S['f'],all_triangles=True)
E,N=1168.64,117.99;YAW=math.radians(8.6)
cf,sf=cos(YAW),sin(YAW)
def rotate(x,y):return (x*cf-y*sf,x*sf+y*cf)
def old(x,y):
    x,y=rotate(x,y)
    p=B.ray_cast((x,y,200),(0,0,-1),400)[0]
    if p is None:raise ValueError((x,y))
    return p.z
z0=old(0,0)
def grade(x,y):return old(x,y)-z0
def clamp(t):return min(1,max(0,t))
def sm(t):
    t=clamp(t);return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
def noise(x,y,z,s=1):
    return mn(Vector((s*x+4.71,s*y-7.86,s*z+9.63)),noise_basis='PERLIN_ORIGINAL')
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
r=random.Random(174166)
def coll(n):
    c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
front=coll('석빙고 · 현존 공개 석축 입면')
earth=coll('잔디 봉토와 기존 지형에 얹은 바깥 마당')
env=coll('렌더 배경 전용 | 내보내지 않음')
def kin(h):return tuple(a/255/12.92 if a<=10.31475 else ((a/255+.055)/1.055)**2.4 for a in bytes.fromhex(h))
def mat(n,h,m=0,rh=.85,bump=None,vertex=False):
    mtl=bpy.data.materials.new(n);mtl.diffuse_color=(*kin(h),1);mtl.use_nodes=True
    ns=mtl.node_tree.nodes;links=mtl.node_tree.links;p=ns.get('Principled BSDF')
    p.inputs['Base Color'].default_value=mtl.diffuse_color;p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=rh
    if vertex:
        a=ns.new('ShaderNodeVertexColor');a.layer_name='StoneColor';links.new(a.outputs['Color'],p.inputs['Base Color'])
    if bump:
        tex=ns.new('ShaderNodeTexCoord');q=ns.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=bump[0];q.inputs['Detail'].default_value=4.5
        b=ns.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump[1];b.inputs['Distance'].default_value=bump[2]
        links.new(tex.outputs['Object'],q.inputs['Vector']);links.new(q.outputs['Fac'],b.inputs['Height']);links.new(b.outputs['Normal'],p.inputs['Normal'])
    return mtl
granite=mat('노출된 황회색 화강석 · 새 모델', 'AA9879',.0,.90,(48,.72,.024),True)
sill=mat('오래된 석재의 어두운 면', '8B7D6A',.0,.86,(51,.62,.023),True)
mortar=mat('그늘진 석축 줄눈', '5F5944',0,.95)
wood=mat('사진상 바깥의 목재 문살', '614530',0,.76,(32,.45,.012))
woodDark=mat('문짝 빛바랜 나뭇결', '785A44',0,.83,(34,.47,.013))
closed=mat('전시용 비공개 영역 불투명 단면', '191714',0,.95)
wordmat=mat('바깥 편액형 이맛돌 음각 톤', '625549',0,.91)
grass=mat('겨울을 지난 엷은 봉토 잔디', '70834A',0,.84,(36,.50,.023),True)
turf=mat('잔디 가장자리와 다져진 흙', '9C8B68',0,.94,(58,.73,.022),True)
green=mat('사진에서 보이는 소규모 절제된 녹색 울타리', '35533D',.20,.65)
grassTips=mat('잔디 묘사 · 렌더 전용', '73824A',0,.93,None,True)
courtContext=mat('렌더 전용 연속 흙 광장','AD9B7D',0,.93,(36,.58,.021))
earthContext=mat('렌더 전용 잔디 공원', '6C7B4E',0,.88,(14,.35,.023))
bark=mat('렌더 전용 수목 껍질', '514A35',0,.87)
leaf=[mat('렌더 전용 수관 톤 '+str(i),h,0,.93) for i,h in enumerate(['3A572F','465C35','57703D','60784A','799259','3C5237'])]
def mesh(n,V,F,m,C=None,g=front,smth=False):
    d=bpy.data.meshes.new(n);d.from_pydata(V,[],F);d.update()
    o=bpy.data.objects.new(n,d);g.objects.link(o);d.materials.append(m)
    if C:
        c=d.color_attributes.new(name='StoneColor',type='FLOAT_COLOR',domain='POINT')
        c.data.foreach_set('color',[k for b in C for k in (*b,1.)])
    if smth:
        for p in d.polygons:p.use_smooth=True
    return o
G={}
def add(n,m,V,F,C=None,g=front):
    a,b,c=G.setdefault((n,m,g),([],[],[]));i=len(a);a.extend(V);b.extend(tuple(i+j for j in f) for f in F)
    if C:c.extend(C)
def flat(n,m,V,g=front):add(n,m,V,[tuple(range(len(V)))],None,g)
fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(n,m,p,d,a=0,g=front):
    x,y,z=p;j,k,l=(v/2 for v in d)
    V=[(x+u*j*cos(a)-v*k*sin(a),y+u*j*sin(a)+v*k*cos(a),z+w*l) for u,v,w in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    add(n,m,V,fs,None,g)
def rod(n,m,A,B0,rad,g=front,sides=6):
    a,b=Vector(A),Vector(B0);v=b-a
    if v.length<.0001:return
    v=v.normalized();c=v.cross(Vector((0,1,0)) if abs(v.y)<.96 else Vector((1,0,0))).normalized();d=v.cross(c)
    V=[tuple(o+rad*(c*cos(pi*2*i/sides)+d*sin(pi*2*i/sides))) for o in [a,b] for i in range(sides)]
    F=[tuple(range(sides-1,-1,-1)),tuple(range(sides,2*sides))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
    add(n,m,V,F,None,g)
def stone(n,m,p,d,a,fac=1):
    x,y,z=p;w,l,h=(v/2 for v in d)
    if min(w,l,h)<.022:return
    # Independent rounded arris across the same rectangular granite block; worn ends are not cubes.
    rim=r.uniform(.046,.109)
    raw=[(-1+rim,-1),(1-rim,-1),(1,-1+rim),(1,1-rim),(1-rim,1),(-1+rim,1),(-1,1-rim),(-1,-1+rim)]
    variation=[(r.uniform(-.069,.064),r.uniform(-.138,.092)) for _ in raw]
    V=[]; C=[];F=[]
    ash=r.choice([(1.08,.87,.68),(.97,.91,.77),(1.12,.97,.72),(.81,.78,.71),(1.0,.97,.84)])
    for k,(vly,sc) in enumerate([(-1,.87),(-.89,1.01),(-.09,1.),(.87,.95),(1,.84)]):
        for o,((u,v),(j,k0)) in enumerate(zip(raw,variation)):
            X=u*w*sc+j*w;Y=l*vly+r.uniform(-.05,.05)*l;Z=v*h*sc+k0*h
            q=(x+X*cos(a)-Y*sin(a),y+X*sin(a)+Y*cos(a),z+Z)
            V.append(q)
            lev=fac*r.uniform(.90,1.14)*(.244 + .106*noise(*q,1.8) + .053*noise(*q,11.2))
            if q[2]<grade(q[0],q[1])+.16:lev*=.84
            C.append(tuple(lev*k for k in ash))
    for k in range(4):
        for i in range(8):
            a0=k*8+i;a1=k*8+(i+1)%8
            F.append((a0,a1,a1+8,a0+8))
    F += [tuple(range(7,-1,-1)),tuple(range(32,40))]
    add(n,m,V,F,C)
# Southern face from the present public exterior. Width and heights inferred by sight.
def Ltop(x):
    P=[(-9.15,1.02),(-7.84,1.13),(-6.43,1.55),(-5.45,1.76),(-4.48,2.19),(-3.61,2.60),(-2.85,2.63),
      (-1.20,2.61),(0.,2.59),(2.55,2.60),(3.18,2.52)]
    if x<=P[0][0]:return P[0][1]
    for (a,b),(u,v) in zip(P,P[1:]):
        if x<=u:return mix(b,v,(x-a)/(u-a))
    return P[-1][1]
def blocks(a,b,yheight,xx,short=False):
    # Five unequal ashlar courses, interrupted only by the visible front recess.
    Z=[-.33,.32,.86,1.36,1.90,2.42]
    for j,(zlo,zhi) in enumerate(zip(Z,Z[1:])):
        s=a;size=r.uniform(.44,.72) if j%2 else r.uniform(.79,1.08)
        while s<b-.08:
            p=min(b,s+size);u=(s+p)/2
            zlo0=zlo if j else min(grade(u,-.08)-.10,-.25)
            cap=min(zhi,yheight(u)-.10)
            if cap>zlo0+.07:
                y=.20+xx+r.uniform(-.036,.063)
                stone('남쪽 외관 큰 화강석 쌓기',granite,(u,y,(cap+zlo0)/2),(p-s-.016,r.uniform(.47,.65),cap-zlo0-.012),r.uniform(-.032,.025),r.uniform(.82,1.08))
            s=p;size=r.uniform(.56,1.40) if not short else r.uniform(.51,.92)
blocks(-9.15,-1.10,Ltop,.0)
blocks(1.12,3.18,Ltop,.01,True)
# Slender top rubble row with carved title stone and step-back reveal. It is visually sealed.
for i in range(26):
    u=-9.10+(i+.5)*.469;w=r.uniform(.37,.48);t=Ltop(u)
    stone('잔디 밑 석축 상단 고임돌',sill,(u,.18,t-.103),(w,.54,r.uniform(.13,.22)),r.uniform(-.045,.045),.86)
OPEN_W=2.04;OPEN_H=1.74
# Solid rectangular lintel marked with the publicly photographed title. No historic relocation inscription copied.
stone('앞쪽 이맛돌과 제목',granite,(.0,.07,2.16),(2.59,.64,.52),0,1.02)
stone('외부 하단 돌턱',sill,(0,-.12,.02),(2.38,.72,.133),0,.86)
# Visible shallow doorway reveal only; opaque closure is in front of any possible unseen interior.
for s in [-1,1]:
    for j in range(4):
        n=.115+j*.39
        stone('보이는 외부 안쪽 석재 프레임',granite,(s*(OPEN_W/2+.093),.39,n+.18),(.26,.76,.36),0,.79)
    box('닫힌 외부 문틀',wood,(s*.88,.48,.83),(.109,.114,1.55))
box('닫힌 목재 문틀 외곽 윗선',wood,(0,.48,1.596),(1.87,.11,.111))
box('닫힌 목재 문틀 외곽 아랫선',wood,(0,.48,.115),(1.87,.11,.105))
box('닫힌 목재 문틀 중앙',wood,(0,.475,.85),(.109,.095,1.48))
box('검은 정면 한정 차폐 면 · 내부 없음',closed,(0,.59,.88),(1.88,.058,1.52))
for s in [-1,1]:
    for i in range(7):
        x=s*(.116+i*.104);box('사진에 보이는 닫힌 문살',woodDark,(x,.454,1.02),(.044,.072,1.01))
    box('닫힌 바깥 목재 하단판',woodDark,(s*.448,.451,.31),(.753,.081,.337))
    box('목재 하단판 가장자리',wood,(s*.447,.399,.466),(.764,.058,.058))
# Side masonry arm turns toward the viewer, falling with the grass flank. No interior.
pts=[(2.87,-.02,2.49),(3.09,-1.40,2.23),(3.40,-2.90,1.87),(3.75,-4.45,1.47),(4.05,-5.97,1.04),(4.24,-6.86,.73)]
for a,b in zip(pts,pts[1:]):
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy);ang=math.atan2(dy,dx)
    for row,(zlo,zhi) in enumerate([(-.11,.40),(.42,.92),(.94,1.38),(1.40,1.89),(1.91,2.33)]):
        k0=0
        while k0<L-.08:
            k1=min(L,k0+r.uniform(.49,1.02));f=(k0+k1)/2/L
            x,y=mix(a[0],b[0],f),mix(a[1],b[1],f)
            cap=min(zhi,mix(a[2],b[2],f)-.106)
            zb=min(zlo,grade(x,y)-.064) if row==0 else zlo
            if cap>zb+.12:
                stone('현존 우측 비스듬한 외부 석축',granite,(x,y,(cap+zb)/2),(k1-k0-.016,.55,cap-zb),ang,r.uniform(.86,1.12))
            k0=k1
    for j in range(max(1,int(L/.51))):
        f=(j+.5)/max(1,int(L/.51));p=(mix(a[0],b[0],f),mix(a[1],b[1],f),mix(a[2],b[2],f)-.075)
        stone('우측 석축 낮아지는 고임돌',sill,p,(r.uniform(.41,.50),.61,r.uniform(.14,.21)),ang,.88)
# Photo title in right-to-left arrangement. Mesh outlines are original typography, not a decal.
ft=bpy.data.fonts.load(os.environ.get('SEOK_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'))
fd=bpy.data.curves.new('石氷庫 · 외부 제목','FONT');fd.body='庫 氷 石';fd.font=ft;fd.align_x='CENTER';fd.align_y='CENTER';fd.size=.42;fd.space_character=1.24;fd.extrude=.002;fd.resolution_u=6
o=bpy.data.objects.new('石氷庫 · 바깥 제목',fd);front.objects.link(o);o.location=(0,-.260,2.163);o.rotation_euler=(pi/2,0,0);fd.materials.append(wordmat)
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
# Ground-fitting solid earthen blanket: only published surface and no geometry below it.
def mound(x,y):
    if y<.10 or y>29.4:one=-.036
    else:
        width=(7.93+.97*sm((y-.5)/6.8))*(1-.45*sm((y-23.4)/6.45))
        cx=-1.11-.22*sin(y*.173)
        v=abs(x-cx)/width
        q=sm((1-v)*1.34)
        frontblend=sm((y-.10)/.67)
        back=1-sm((y-24)/5.3)
        spine=3.14+.43*sin(y*.119)-.12*cos(y*.229)
        if y<1.24:
            # Stone frontage carries the steep end; no turf drawn through the photographed doorway.
            spine=min(spine,Ltop(x)+.372) if x<3.15 else spine
        one=-.038+frontblend*back*(spine*q+.070*noise(x,y,2,.74)*q+.044*noise(x,y,.03,3.6)*q)
    # Shape behind the projecting retaining arm, tapering completely into the site lawn.
    side=0
    if -7.1<y<3.8 and x>2.7:
        wx=2.88+.188*max(0,-y)
        bb=(1-sm((x-wx-1.2)/3.80))*sm((x-wx)/.43)
        side=bb*(1.20+.19*(y+5))*(1-sm((-.8-y)/6.36))*(1-.69*sm((y-1.5)/4.0))
    # Keep the exterior recess fully visible in front of the opaque closure.
    if abs(x)<1.37 and -.1<y<1.22:
        one=-.038+max(0,one+.038)*sm((y-.94)/.25)
    return max(one,-.038+side)
V=[];F=[];C=[];NX,NY=122,131
def gs(x,y,z):
    b=kin('5F7734');d=kin('938252');e=kin('84964D')
    p=clamp(.54+.41*noise(x,y,z,.45)+.24*noise(x,y,z,2.7))
    q=clamp(.14+noise(x,y,z,.71)*.55)
    if -.35<y<1.68:q=clamp(q+.50*(1-sm((y-.2)/1.62)))
    return tuple(mix(mix(b[k],e[k],p),d[k],q)*(.93+.12*noise(x,y,z,10.3)) for k in range(3))
for j in range(NY+1):
    y=-7.4+j*(37.3/NY)
    for i in range(NX+1):
        x=-11.06+i*(21.90/NX);c=grade(x,y);z=c+mound(x,y)
        V.append((x,y,z));C.append(gs(x,y,z))
for j in range(NY):
    for i in range(NX):
        a=j*(NX+1)+i;b=a+1;c=b+NX+1;d=c-1
        if max(mound(V[k][0],V[k][1]) for k in (a,b,c,d))<-.018:continue
        F.extend([(a,b,c),(a,c,d)] if (i+j)%2 else [(a,b,d),(b,c,d)])
m=mesh('석빙고 잔디 봉토 · 지금 보이는 위 표면만',V,F,grass,C,earth,True)
m['scope']='No cavity or room; top terrain only.'
# Exterior stone silhouettes set into the visible crest. They have no open holes.
for j,(x,y) in enumerate([(-.32,12.0),(-.78,16.17),(-1.15,20.05)]):
    z=grade(x,y)+mound(x,y)
    stone('봉토 위 작은 바깥 돌 윤곽',sill,(x,y,z+.038),(.37,.43,.17),r.uniform(-.29,.27),.92)
# Dirt forecourt is additive and fits the regional reference, with a margin to OSM public footway.
A=[];F=[];C=[];NX,NY=41,18
for j in range(NY+1):
    y=-3.08+3.03*j/NY
    for i in range(NX+1):
        x=-10.0+14.12*i/NX
        edge=min(i,NX-i,j,NY-j)
        z=grade(x,y)+.024
        A.append((x,y,z));g=kin('B5A181');b=kin('97896A')
        p=.27+.37*noise(x,y,z,.57)+.25*noise(x,y,z,16.8)
        p=max(.16,min(.84,p+(.19 if edge<1 else 0)))
        C.append(tuple(mix(g[k],b[k],p) for k in range(3)))
for j in range(NY):
    for i in range(NX):
        a=j*(NX+1)+i;b=a+1;c=b+NX+1;d=c-1
        if i<=1 and (j<3 or j>12):continue
        if i>=NX-3 and j<4:continue
        if i>=NX-2 and j>11:continue
        F.extend([(a,b,c),(a,c,d)])
p=mesh('외관 앞 흙마당 짧은 접합 · 기존 길 그대로',A,F,turf,C,earth,True)
# Small generic fragments of exposed lawn edge rails, no lock or gate detail.
for side,x,y0,y1 in [(-1,-8.94,1.8,17.8),(1,7.15,1.6,11.8)]:
    ys=[y0+(y1-y0)*i/10 for i in range(11)]
    seq=[]
    for j,y in enumerate(ys):
        xx=x+side*.29*sin(y*.22)
        z=grade(xx,y)+max(0,mound(xx,y))
        seq.append((xx,y,z))
        rod('바깥 잔디 가장자리 보호책 일부',green,(xx,y,z-.021),(xx,y,z+.61),.025,sides=5)
    for a,b in zip(seq,seq[1:]):
        for z in [.36,.60]:
            rod('바깥 잔디 가장자리 보호책 일부',green,(a[0],a[1],a[2]+z),(b[0],b[1],b[2]+z),.018)
# Studio ground follows old base near the asset. Context/reference trees are not exported.
SX=[-90,-60,-40,-22,-15,-9,-4,0,4,9,15,22,40,60,90];SY=[-70,-40,-24,-12,-7,-3,0,4,9,17,26,39,64,91]
sv=[];sf0=[]
for y in SY:
    for x in SX:sv.append((x,y,grade(x,y)-.037))
for j in range(len(SY)-1):
    for i in range(len(SX)-1):
        a=j*len(SX)+i;sf0.append((a,a+1,a+len(SX)+1,a+len(SX)))
mesh('렌더 전용 잔디 광장',sv,sf0,earthContext,g=env,smth=True)
PXY=[(-15.6,-13),(-11.6,-14.9),(-5.4,-14.2),(0,-13.46),(6.94,-10.65),(8.32,-6.95),(6.48,-1.2),
     (3.3,-.4),(-7.81,-.39),(-11.3,-2.1),(-14.75,-5.7)]
flat('렌더 전용 남쪽 연속 흙 광장',courtContext,[(x,y,grade(x,y)+.014) for x,y in PXY],env)
def treeball(x,y,z,w,d,h,m):
    V=[];F=[];n=8
    for k,(s,t) in enumerate([(.0,.47),(.27,.90),(.65,1.),(.90,.53),(1.,.26)]):
        for j in range(n):
            a=j*pi*2/n+k*.20;X=cos(a)*w*t*r.uniform(.86,1.11);Y=sin(a)*d*t*r.uniform(.84,1.12)
            V.append((x+X,y+Y,z+s*h+r.uniform(-.05,.064)*h))
    for k in range(4):
        for j in range(n):
            a=k*n+j;b=k*n+(j+1)%n;F.extend([(a,b,b+n),(a,b+n,a+n)])
    F.extend([tuple(reversed(range(n))),tuple(4*n+i for i in range(n))])
    add('렌더 전용 수목 캐노피',m,V,F,None,env)
for x,y,h in [(-13,3,9.4),(-8.1,13.3,9.),(12.9,3.8,11.1),(15.4,16.7,9.1),(-12.2,24.6,10.2),(4.2,36.3,11.2),
 (-21,9,11.5),(21,9,9),(21,28,9.2),(-23,28,10.1),(-14,39,10),(13,39,10),(2,47,11),(-15,48,11),(17,50,9.5),(-25,46,9.9)]:
    z=grade(x,y);R=r.uniform(1.7,3.35)
    rod('렌더 전용 수목 줄기',bark,(x,y,z),(x+.32,y-.08,z+h*.74),.20,env,7)
    for i in range(10):
        X,Y=x+r.uniform(-R,R),y+r.uniform(-R,R)
        ht=r.uniform(.35,.71)*h
        rod('렌더 전용 수관 가지',bark,(x,y,z+h*.48),(X,Y,z+ht),.073,env,5)
        treeball(X,Y,z+ht,r.uniform(1.0,2.25),r.uniform(1.0,2.21),r.uniform(1.6,3.1),r.choice(leaf))
# Slight outdoor foreground treatment, not in the city scene.
vv=[];ff=[];cc=[]
for i in range(4650):
    x=r.uniform(-9.8,8.6);y=r.uniform(-1,27)
    z=grade(x,y)+mound(x,y)
    if mound(x,y)<.32 or y<.64:continue
    h=r.uniform(.028,.090);w=r.uniform(.009,.035);j=len(vv)
    a=r.uniform(0,pi*2)
    vv.extend([(x-w*cos(a),y-w*sin(a),z-.01),(x+w*cos(a),y+w*sin(a),z-.01),(x+h*.38*sin(a),y+h*.24*cos(a),z+h)])
    ff.append((j,j+1,j+2));cc.extend([tuple(k*r.uniform(.84,1.2) for k in gs(x,y,z))]*3)
mesh('렌더 전용 봉토 잔디 잎사귀',vv,ff,grassTips,cc,env)
for (name,m,g),(V,F,C) in G.items():mesh(name,V,F,m,C if C else None,g,g==env)
d=bpy.data.cameras.new('남쪽에서 보는 외관');cam=bpy.data.objects.new(d.name,d);env.objects.link(cam);scene.camera=cam
def camPose(pos,tgt,lens):
    cam.location=pos;cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=420
def light(n,direction,e,color,angle):
    L=bpy.data.lights.new(n,'SUN');L.energy=e;L.color=color;L.angle=angle
    o=bpy.data.objects.new(n,L);env.objects.link(o);o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
light('늦은 오전 석재 측광',(.53,.57,-.83),2.49,(1,.91,.77),.20)
light('조용한 초록 반사',(-.57,-.31,-.62),.32,(.72,.82,1),.48)
world=bpy.data.worlds.new('초여름의 경주 하늘');world.use_nodes=True;scene.world=world
bg=world.node_tree.nodes.get('Background');sky=world.node_tree.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_disc=False
sky.sun_elevation=math.radians(42);sky.sun_rotation=math.radians(135);sky.ozone_density=.79
world.node_tree.links.new(sky.outputs['Color'],bg.inputs[0]);bg.inputs[1].default_value=.31
scene.render.engine='CYCLES';scene.cycles.samples=27;scene.cycles.use_denoising=False
scene.render.resolution_x=1440;scene.render.resolution_y=960;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX'
def render(fn):
    scene.render.filepath=str(OUT/fn);bpy.ops.render.render(write_still=True)
def export(fn):
    bpy.ops.object.select_all(action='DESELECT')
    for g in [front,earth]:
        for o in g.objects:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/fn),use_selection=True,export_format='GLB',export_extras=True)
def save(fn):bpy.ops.wm.save_as_mainfile(filepath=str(OUT/fn),compress=True)
CAMS=[((-4.2,-14.8,3.08),(-1.47,.55,1.57),36.5),((11.9,-14.25,8.30),(-1.34,6.04,1.66),29.5)]
camPose(*CAMS[0]);scene['scope']='현존 공개 외관, 사진 기반 근사. 내부 복원, 동선, 성벽 전 구간, 출입 조건 아님.'
save('wolseong-seokbinggo-exterior.blend')
export('wolseong-seokbinggo-exterior.glb')
render('wolseong-seokbinggo-frontage.jpg')
camPose(*CAMS[1]);render('wolseong-seokbinggo-mound.jpg')
for o in list(env.objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(env);scene.camera=None;bpy.context.view_layer.update()
T=Matrix.Translation((E*.001,N*.001,z0*.001))@Matrix.Rotation(YAW,4,'Z')@Matrix.Diagonal((.001,.001,.001,1))
for g in [front,earth]:
    for o in g.objects:o.matrix_world=T@o.matrix_world
scene['placement']='1 world unit=1km, WGS84 approximated facade anchor.'
save('wolseong-seokbinggo-exterior-city.blend')
export('wolseong-seokbinggo-exterior-city-raw.glb')
def world(x,y,z):
    u,v=rotate(x,y);return [(E+u)*.001,(z0+z)*.001,-(N+v)*.001]
note={
 'name':'경주 석빙고 · 월성 현존 공개 외관','osmNode':4164260490,'osmHistoricAreaWay':42437237,
 'osmReferencePinWgs84':[35.8330832,129.2238452],
 'modeledFacadeAnchorWgs84':[35.832+N/111132,129.211+E/(111320*cos(math.radians(35.832)))],
 'modeledFacadeAnchorWorldXYZ':world(0,0,0),'frontageCameraWorld':world(*CAMS[0][0]),'frontageFocusWorld':world(*CAMS[0][1]),
 'moundCameraWorld':world(*CAMS[1][0]),'moundFocusWorld':world(*CAMS[1][1]),
 'modelYawDeg':math.degrees(YAW),'cutWorldXZ':[],'scope':'닫힌 외부 입면과 잔디 봉토, 실내·경로·없어진 궁궐 및 미모델 동쪽 성벽 제외.',
 'borrowedWolsungParkTerrainUntouched':True,'modeledExteriorDoorFrameM':[OPEN_W,OPEN_H],
 'measurements':'OSM historic interpretation pin distinct from approximate visible threshold based on public aerial position. Frame size is approximate, no actual current access indication.'
}
(OUT/'wolseong-seokbinggo-placement.json').write_text(json.dumps(note,ensure_ascii=False,indent=2)+'\n')
print('SEOKBINGGO READY',note)
