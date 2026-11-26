"""Photo-informed exterior portals only; additive natural-coast sublayer from native baseline."""
from pathlib import Path
import bpy,sys,math,json,random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.noise import noise_vector,noise as mnoise
from math import sin,cos,pi,exp
BASE,OUT,PACKED=map(Path,sys.argv[sys.argv.index('--')+1:])
OUT=OUT.resolve();OUT.mkdir(parents=True,exist_ok=True)
E,N=25872.74766300386,-4436.522798400221 # exact existing projection of OSM node 13763695160
D=(15.595414580375,6.001128)
rect=(-28,-46,80,33)
SEED=776014
rng=random.Random(SEED)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
with bpy.data.libraries.load(str(BASE),link=False) as (a,b):
    b.objects=[n for n in a.objects if n=='Terrain_GampoNature_암벽']
assert b.objects[0]
terrain=b.objects[0]
bpy.context.scene.collection.objects.link(terrain);bpy.context.view_layer.update()
terrain.data.calc_loop_triangles()
srcv=[((v.co.x*1000-E),(v.co.y*1000-N),v.co.z*1000) for v in terrain.data.vertices]
srcf=[tuple(i.vertices) for i in terrain.data.loop_triangles]
vc=terrain.data.color_attributes.get('coastalColor')
srcC=[tuple(x.color[:3]) for x in vc.data] if vc else []
bpy.data.objects.remove(terrain,do_unlink=True)
packed=json.loads(PACKED.read_text())
srcv,srcf,srcC=packed['v'],packed['f'],packed['c']
bvh=BVHTree.FromPolygons(srcv,srcf,all_triangles=True,epsilon=0)
def clamp(t):return min(1,max(0,t))
def smooth(t):
    t=clamp(t);return t*t*(3-2*t)
def noise(x,y,z,s=1):
    return mnoise(Vector((s*x+17.1,s*y-12.9,s*z+9.8)),noise_basis='PERLIN_ORIGINAL')
def ref(x,y):
    q,no,i,_=bvh.ray_cast((x,y,150),(0,0,-1),350)
    if q is None:return (-.36,False,(.23,.30,.145))
    colors=[srcC[k] for k in srcf[i]] if srcC else None
    return (q.z,True,tuple(sum(c[j] for c in colors)/3 for j in range(3)) if colors else (.23,.30,.145))
def patchweight(x,y):
    b=min(x-rect[0],y-rect[1],rect[2]-x,rect[3]-y)
    return smooth(b/7)
def grade(x,y,b):
    edge=patchweight(x,y)
    ymid=-.142*x-1.5+1.2*sin(x*.095)
    width=8.35+max(0,x)*.14
    w1=1-smooth((abs(y-ymid)-width)/(8.1+max(0,x)*.028))
    w2=1-smooth((abs(y-(5.6-.13*(x-15.59)))-4.5)/8.2)
    s1=smooth((x+22)/9.3)*w1
    s2=smooth((x+3)/10)*w2
    w=edge*max(s1,s2)
    gl=max(0,-x-1)*.062
    if y<-8:gl+=.26*smooth((-y-8)/12)
    new=-.29+gl+.21*noise(x,y,1,.37)+.08*noise(x,y,0,1.29)
    if x>44:new-=smooth((x-44)/13)*.08
    rim=edge*(1-w)/2
    # exposed, anisotropic outer slope, fading all authored relief before edge.
    n=(.60*noise(x*.81,y,3.,.19)+.34*noise(x*.62,y,0,.80))*rim
    return (min(b,new)*w+b*(1-w)+n,w)
def coll(n):
    c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
patch=coll('01 · 해안 연결 표면과 암반')
caves=coll('02 · 사룡굴·단용굴 공개 입구 조형')
reef=coll('03 · 근경 노출 암반')
studio=coll('04 · 렌더용 바다·대기 (배포 제외)')
def mat(n,color,rough=.84,metal=.0,attr=False,bump=None):
    m=bpy.data.materials.new(n);m.diffuse_color=(*color,1); m.use_nodes=True
    nodes=m.node_tree.nodes;l=m.node_tree.links;p=nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if attr:
        a=nodes.new('ShaderNodeVertexColor');a.layer_name='CoastalRockColor';l.new(a.outputs['Color'],p.inputs['Base Color'])
    if bump:
        ns=nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=bump[0];ns.inputs['Detail'].default_value=4.1
        tex=nodes.new('ShaderNodeTexCoord');l.new(tex.outputs['Object'],ns.inputs['Vector'])
        bn=nodes.new('ShaderNodeBump');bn.inputs['Strength'].default_value=bump[1];bn.inputs['Distance'].default_value=bump[2]
        l.new(ns.outputs['Fac'],bn.inputs['Height']);l.new(bn.outputs['Normal'],p.inputs['Normal'])
    return m
soil=mat('Yonggul · terrain tint / closes to existing DSM',(.21,.22,.13),.92,attr=True,bump=(21,.29,.016))
wall=mat('Yonggul · layered angular grey-brown exterior masonry',(.29,.29,.275),.87,attr=True,bump=(16,.65,.046))
wet=mat('Yonggul · wet silver-green rock',(.15,.175,.16),.52,attr=True,bump=(18,.50,.025))
lake=mat('Sea_GampoNature_ShoreDepth_YonggulOpticalOnly',(.034,.154,.182),.31,.14,True,(9,.37,.027))
sea=mat('Exterior water preview only',(.025,.12,.18),.26,.16,False,(7.5,.40,.055))
moss=mat('Coastal scrub colours',(.16,.20,.095),.92,attr=True,bump=(18,.60,.018))
def mesh(name,V,F,m,c,C=None,sm=False):
    data=bpy.data.meshes.new(name);data.from_pydata(V,[],F);data.update()
    o=bpy.data.objects.new(name,data);c.objects.link(o);data.materials.append(m)
    if C:
        ca=data.color_attributes.new(name='CoastalRockColor',type='FLOAT_COLOR',domain='POINT')
        ca.data.foreach_set('color',[t for rgb in C for t in (*rgb,1.)])
    if sm:
        for p in data.polygons:p.use_smooth=True
    return o
def lith(x,y,z, shade=1, tint=0):
    s=(z+.40*x-.14*y)*3.7 + 2.12*noise(x*.9,y,5,.61)
    fract=abs(s-round(s))
    strata=(.74+.26*smooth(fract/.22)+.10*sin(s*.131))*(1+.35*noise(x,y,z,1.21)+.20*noise(x,y,z,.37))
    warm=.5+.5*sin(s*.406+1.4*noise(x,y,z,.21))
    depth=clamp((z+.02)/1.5)
    base=[.235+warm*.094,.243+warm*.037,.235-warm*.031]
    g=depth+(1-depth)*.59
    return tuple(max(.02,min(.73,v*strata*g*shade + tint*(.018 if i==1 else 0))) for i,v in enumerate(base))
# 1 m replacement window follows native samples at all boundary nodes; no tangent jump
# is introduced outside the visual carve. Surface triangles are split on alternating diagonals.
X0,Y0,X1,Y1=rect
xx=set(float(x) for x in range(X0,X1+1)); yy=set(float(y) for y in range(Y0,Y1+1))
# Add every intersection of the final packed terrain's triangle edges with our
# rim. On each interval the old rim is planar, so the fitted boundary is exact.
for tri in srcf:
    for i,j in zip(tri,tri[1:]+tri[:1]):
        a,b=srcv[i],srcv[j]
        for refaxis,refvals,outvals,lo,hi in [(0,[X0,X1],yy,Y0,Y1),(1,[Y0,Y1],xx,X0,X1)]:
            t0,t1=a[refaxis],b[refaxis]
            if abs(t1-t0)<1e-8:continue
            for q in refvals:
                k=(q-t0)/(t1-t0)
                if not 0<=k<=1:continue
                other=1-refaxis
                u=a[other]+(b[other]-a[other])*k
                if lo+.001<u<hi-.001:outvals.add(round(u,5))
def clean(vals):
    out=[]
    for x in sorted(vals):
        if not out or x-out[-1]>.001:out.append(x)
    return out
XX,YY=clean(xx),clean(yy);nx,ny=len(XX)-1,len(YY)-1
verts=[];col=[];mask=[]
for j,y in enumerate(YY):
    for i,x in enumerate(XX):
        b,land,col0=ref(x,y)
        z,w=grade(x,y,b)
        if (i in (0,nx) or j in (0,ny)) and land:assert abs(z-b)<1e-6
        verts.append((x,y,z));mask.append(land)
        mix=max(w,patchweight(x,y)*.55)
        red=lith(x,y,z,.82)
        col.append(tuple(col0[k]*(1-mix)+red[k]*mix for k in range(3)))
F=[]
for j in range(ny):
    for i in range(nx):
        a=j*(nx+1)+i;b=a+1;c=b+nx+1;d=c-1
        if not any(mask[k] or verts[k][2]>.044 for k in (a,b,c,d)):continue
        F.extend([(a,b,c),(a,c,d)] if (i+j)%2 else [(a,b,d),(b,c,d)])
bank=mesh('YonggulTerrainPatch · 북쪽/서쪽 DSM 접합',verts,F,soil,patch,col,True)
bank['maskWorldXZ']=[(E+X0)/1000,-(N+Y1)/1000,(E+X1)/1000,-(N+Y0)/1000]
bank['outerGradeSource']='Terrain_GampoNature_암벽'
# Add a thin skirt only at sampled land chunk rim, where ray resampling can otherwise produce a hairline.
edge=list(range(nx+1))+[i*(nx+1)+nx for i in range(1,ny+1)]+[ny*(nx+1)+i for i in reversed(range(nx))]+[i*(nx+1) for i in reversed(range(1,ny))]
SV=[];SF=[];SC=[]
for a,b in zip(edge,edge[1:]+edge[:1]):
    if not (mask[a] and mask[b]):continue
    A,B=verts[a],verts[b]
    if min(A[2],B[2])<.09:continue
    k=len(SV);SV.extend([A,B,(B[0],B[1],B[2]-.44),(A[0],A[1],A[2]-.44)])
    SC.extend([col[a],col[b],col[b],col[a]]);SF.append((k,k+1,k+2,k+3))
mesh('YonggulTerrainSeam · 얇은 접합 하단',SV,SF,soil,patch,SC)
# Flat geometry is only an optical continuation of the existing sea sheet within lowered source land.
# It says nothing about depths, tide, or navigability.
WV=[];WF=[];WC=[]
for j in range(ny):
    for i in range(nx):
        a=j*(nx+1)+i;b=a+1;c=b+nx+1;d=c-1
        if not any(mask[k] for k in (a,b,c,d)):continue
        if min(verts[k][2] for k in (a,b,c,d))>.13:continue
        x,y,_=verts[a]
        # Suppress redundant sheet right at old shoreline; sea there already renders.
        if patchweight(x+.5,y+.5)<.07:continue
        k=len(WV)
        for p in (a,b,c,d):
            X,Y,Z=verts[p]
            WV.append((X,Y,.018+.003*sin(.25*X)))
            C=(.034,.161,.176);gain=max(.82,1+.20*noise(X,Y,81,.36))
            WC.append(tuple(c*gain for c in C))
        WF.extend([(k,k+1,k+2),(k,k+2,k+3)])
mesh('동해_수평면_전촌용굴_입구경관',WV,WF,lake,patch,WC,True)
# The roofs are authored with explicit high and low geological slab profiles, not smooth U-shaped tubes.
# Portal axes point into sea generally east; only immediate externally visible model, no route.
PROFILES={
 'Sar':[
 (-3.74,-.52),(-3.89,.35),(-3.53,1.05),(-3.24,1.64),(-3.30,2.12),(-2.80,2.39),(-2.41,3.01),
 (-1.89,3.33),(-1.33,3.31),(-.84,3.91),(-.18,4.02),(.32,3.74),(.78,3.56),(1.34,3.08),
 (2.04,2.97),(2.55,2.41),(2.92,2.32),(3.28,1.75),(3.39,.89),(3.73,.22),(3.94,-.52)],
 'Dan':[
 (-2.72,-.45),(-2.88,.28),(-2.66,.75),(-2.61,1.25),(-2.21,1.48),(-1.82,1.84),(-1.50,2.33),
 (-1.01,2.66),(-.55,2.82),(-.14,2.73),(.39,2.70),(.87,2.53),(1.45,2.44),(1.84,1.98),
 (2.17,1.91),(2.12,1.56),(2.43,1.12),(2.43,.75),(2.68,.34),(2.86,.14),(2.91,-.45)],
}
STANCE={
 'Sar':(0,0,-.32, 8.1, 14.6, '사룡굴'),
 'Dan':(D[0],D[1],-.20, 6.4, 9.3, '단용굴'),
}
def portal_xyz(k,depth,u,z):
    X,Y,ang,*_=STANCE[k]
    return (X+depth*cos(ang)-u*sin(ang),Y+depth*sin(ang)+u*cos(ang),z)
def profilecurve(p,sub=3):
    c=[]
    for i,(a,b) in enumerate(zip(p,p[1:])):
        for j in range(sub):
            t=j/sub
            c.append((a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t))
    c.append(p[-1]);return c
def cave(k):
    X,Y,ang,r,H,name=STANCE[k]
    P=profilecurve(PROFILES[k],4)
    outer=[]
    for i,(u,z) in enumerate(P):
        t=i/(len(P)-1);s=sin(pi*t)
        uout=-r*cos(t*pi)+.34*sin(17*t)+.26*sin(53*t)
        zout=-.51+H*(s**.74)+s*(1.3*sin(5*pi*t)+.65*sin(13*pi*t)+.22*sin(52*pi*t))
        outer.append((uout,zout))
    V=[];C=[];F=[];count=len(P)
    rows=[(-2.40,1.12,-.41,1.02),(-.65,1.045,-.16,1.),(.14,1.,0,1.),(1.34,.96,.18,1.04),
          (2.81,.88,-.28,1.10),(5.35,.81,-.21,1.13),(7.48,.85,.13,1.07),(8.78,1.02,.34,.91)]
    if k=='Dan':rows=[(.80*a,b,c,.96*d) for a,b,c,d in rows]
    for type in ['inner','outer']:
        for row,(d,pr,off,ho) in enumerate(rows):
            for i,((u,z),(U,Z)) in enumerate(zip(P,outer)):
                t=i/(count-1);s=sin(pi*t)
                bend=(.36*sin(8*pi*t+d*.67)+.25*sin(23*pi*t-d*1.8)+.17*noise(d,u,z,1.33))*s
                if type=='inner':
                    cutd=d+.47*sin(t*8*pi+d*.41)+.19*sin(t*39*pi)
                    q=portal_xyz(k,cutd,u*pr+off+(.12*bend),z*pr+.13*bend)
                    C.append(lith(*q,shade=.68+.25*smooth(abs(d-3)/5)))
                else:
                    cutd=d-1.15*(Z/max(1,H))+.77*sin(t*10*pi+d*.25)+.25*sin(t*37*pi)+.45*bend
                    q=portal_xyz(k,cutd,U*(1+.055*sin(d*.81+7*t))+off*.4,Z*ho+.45*bend)
                    C.append(lith(*q,.96,noise(*q,.81)))
                V.append(q)
    M=len(rows)
    def index(layer,row,i):return (layer*M+row)*count+i
    def cell(a,b,c,d,reverse=False):
        if reverse:a,d,c,b=b,c,d,a
        F.extend([(a,b,d),(b,c,d)] if (a+b)%2 else [(a,b,c),(a,c,d)])
    for l in range(2):
        for j in range(M-1):
            for i in range(count-1):
                cell(index(l,j,i),index(l,j,i+1),index(l,j+1,i+1),index(l,j+1,i),l==0)
    for r in [0,M-1]:
        # Dense concentric exposed rim gives sheared strata and broken facet structure.
        ring=[]
        if r==0:
            for s in range(1,8):
                t=s/8; ids=[]
                for i in range(count):
                    a=V[index(0,r,i)];b=V[index(1,r,i)]
                    x,y,z=[a[j]*(1-t)+b[j]*t for j in range(3)]
                    f=sin(pi*t)*(0.63*noise(x,y,z,.86)+.25*sin((z+x*.31)*7.5)+.16*sin((z+x*.415)*18.2))
                    q=(x+f*cos(ang),y+f*sin(ang),z+f*.23)
                    ids.append(len(V));V.append(q);C.append(lith(*q))
                ring.append(ids)
        rings=[[index(0,r,i) for i in range(count)]]+ring+[[index(1,r,i) for i in range(count)]]
        if r==0:
            F.extend([tuple(ring[0] for ring in rings),tuple(reversed([ring[-1] for ring in rings]))])
        for j in range(len(rings)-1):
            for i in range(count-1):cell(rings[j][i],rings[j][i+1],rings[j+1][i+1],rings[j+1][i],r==0)
    for i in [0,count-1]:
        for j in range(M-1):
            cell(index(0,j,i),index(1,j,i),index(1,j+1,i),index(0,j+1,i),i==0)
    o=mesh(name+' | 사진 기반 각진 해식 입구와 보이는 부분',V,F,wall,caves,C,False)
    o['osm_anchor']='13763695160' if k=='Sar' else '13763695163'
    o['scope']='외부에서 보이는 암반만, 동굴 내부 조사 아님'
for k in PROFILES:cave(k)
# Layered slate-like wedge/talus rock clusters. Fracture band passes through each visible face,
# with directed, tilted planes, split facets, waterline darkening and nonuniform profiles.
def slab(x,y,z,rx,ry,h,a,idx):
    L=[0,.11,.37,.56,.74,.92,1.]
    n=9+(idx%4);V=[];C=[];F=[]
    base=[1+rng.uniform(-.19,.23) for i in range(n)]
    for j,t in enumerate(L):
        width=[1.,1.05,.99,.87,.72,.57,.33][j]
        for i in range(n):
            k=(i+.16*noise(x,y,j,.73))*2*pi/n
            scale=width*base[i]*(1+rng.uniform(-.07,.07))
            u=cos(k)*rx*scale + (t**.92-.2)*rx*.53;v=sin(k)*ry*scale+rng.uniform(-.061,.044)*ry
            H=z+h*t + h*(.14*cos(k)+.08*sin(k))*scale + rng.uniform(-.08,.08)*h
            q=(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),H)
            V.append(q);C.append(lith(*q,.82+.32*rng.random()))
    for j in range(len(L)-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n;c=b+n;d=a+n
            F.extend([(a,b,d),(b,c,d)] if (i+j)%2 else [(a,b,c),(a,c,d)])
    F.extend([tuple(reversed(range(n))),tuple(n*(len(L)-1)+j for j in range(n))])
    return V,F,C
def squad(n,c,m,blobset):
    V=[];F=[];C=[]
    for i,b in enumerate(blobset):
        W,Q,T=slab(*b,i);l=len(V);V.extend(W);C.extend(T);F.extend(tuple(l+j for j in f) for f in Q)
    return mesh(n,V,F,m,c,C)
squad('사룡굴 | 남측 사선 쐐기 암반',caves,wall,[
 (-6.1,-6.9,-.5,3.6,2.58,8.7,.76),(-3.4,-8.17,-.47,2.68,2.19,6.10,.93),
 (2.65,-10.95,-.41,4.65,2.49,4.42,1.08),(4.1,-8.72,-.23,2.02,1.51,4.93,.95),
 (-1.40,-7.27,-.41,2.40,1.73,3.12,.74),(1.1,-8.48,-.49,2.80,1.90,2.95,.72),
 (-9.75,-6.84,-.05,3.22,1.55,4.16,.83)])
squad('단용굴 | 북측 낮은 엇비늘 암대',caves,wall,[
 (11.99,11.2,-.25,4.12,2.16,4.36,.68),(15.46,12.7,-.12,3.32,1.93,7.96,.85),
 (22.90,10.2,-.23,2.27,1.42,4.82,.93),(25.78,8.82,-.32,2.72,1.63,2.89,.85),
 (19.66,10.93,-.15,2.57,1.66,4.84,.73),(26.13,12.90,.17,2.41,1.63,3.97,.79)])
squad('해식 경관 | 수면 가까운 편평 암반',reef,wet,[
 (3.4,-2.8,-.28,1.08,.63,.94,.9),(7.1,-3.6,-.34,1.45,.73,.89,.78),(16.5,.63,-.28,1.68,.74,1.14,.8),
 (26.5,-3.3,-.41,1.78,1.08,.91,.71),(33.4,-6.2,-.41,2.7,1.22,1.37,.77),
 (38.9,-8.5,-.44,3.13,1.64,1.45,.93),(43.2,-13.2,-.48,2.42,1.37,1.26,.59),
 (46.1,-8.1,-.45,3.98,1.74,1.42,.62),(49.2,-7.7,-.45,2.10,1.25,1.60,.65),
 (52,-9.8,-.41,4.26,1.80,1.90,.7),(59.4,-8.32,-.49,3.96,1.38,1.65,.55)])
# Public rocky gravel, avoiding the represented line of sight of both apertures.
boulders=[]
for j in range(130):
    x=rng.uniform(-21,62);y=rng.uniform(-23,15)
    b,_,_=ref(x,y);z,w=grade(x,y,b)
    if z>4.2 or w<.66:continue
    if (abs(y+(.32*x))<2.25 and x<9) or (abs(y-D[1]+.20*(x-D[0]))<1.9 and 8<x<26):continue
    a=.10+1.17*(rng.random()**2.9)
    if rng.random()<.48:a*=.5
    boulders.append((x,y,z-.097,a,a*rng.uniform(.36,.79),.35*a+.16,.68+rng.uniform(-.26,.26)))
squad('해식 경관 | 돌무더기와 쇄설 자갈',reef,wet,boulders)
# Supplemental shore scrub clumps on safe high-level cap, not trees on a surveyed path.
scrub=[]
for k in PROFILES:
    for _ in range(28):
        t=rng.uniform(.19,.76);d=rng.uniform(.4,4.0)
        X,Y,ang,r,H,_=STANCE[k]
        z=-.51+H*(sin(pi*t)**.74)+sin(pi*t)*(1.30*sin(5*pi*t)+.65*sin(13*pi*t)+.22*sin(52*pi*t))
        u=-r*cos(t*pi)+.34*sin(17*t)+.26*sin(53*t)
        a=portal_xyz(k,d,u,z-.35)
        w=rng.uniform(.11,.65)
        scrub.append((*a,w,w*.60,w*rng.uniform(.41,.77),rng.uniform(.2,1.1)))
obs=squad('자생 저목 색상 · 위치 근사',reef,moss,scrub)
vc=obs.data.color_attributes.get('CoastalRockColor')
for i,v in enumerate(vc.data):
    k=.80+.21*sin(i*1.04)
    v.color=(.11*k,.19*k,.053*k,1)
# Preview-only outer water sheet and native terrain context, no new coast contours beyond authored window.
mesh('외해 렌더 배경',[(-2100,-2100,-.015),(2100,-2100,-.015),(2100,2100,-.015),(-2100,2100,-.015)],[(0,1,2,3)],sea,studio)
G=[];GF=[];GC=[]
for count,fac in enumerate(srcf):
    A=[srcv[i] for i in fac]
    if any(X0+1.1<x<X1-1.1 and Y0+1.1<y<Y1-1.1 for x,y,z in A):continue
    # A minimal broad panorama only; limit near triangles from the reference native grid.
    if not any(-310<x<300 and -230<y<220 for x,y,z in A):continue
    j=len(G);G.extend(A);GC.extend([srcC[i] if srcC else (.23,.30,.145) for i in fac]);GF.append((j,j+1,j+2))
mesh('기존 DSM 주변 맥락 · 렌더 전용',G,GF,soil,studio,GC,True)
def light(n,d,E,col,ang):
    l=bpy.data.lights.new(n,'SUN');l.energy=E;l.angle=ang;l.color=col
    o=bpy.data.objects.new(n,l);studio.objects.link(o);o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
light('동해 맑은 측광',(.44,.22,-.87),2.60,(1,.90,.79),.18)
light('하늘과 바다 반사',(-.43,-.66,-.34),.78,(.64,.78,1),.33)
W=bpy.data.worlds.new('사룡굴 해안 하늘');W.use_nodes=True;scene.world=W
W.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.53,.83,1)
W.node_tree.nodes.get('Background').inputs[1].default_value=.73
d=bpy.data.cameras.new('공개 입구 경관 시점');cam=bpy.data.objects.new(d.name,d);studio.objects.link(cam);scene.camera=cam
def camera(p,t,f):
    cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();d.lens=f;d.clip_end=2500
scene.render.engine='CYCLES';scene.cycles.samples=27;scene.cycles.use_denoising=False
scene.render.resolution_x=1440;scene.render.resolution_y=935
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX'
scene['title']='전촌 용굴 · 외부 암반 두 입구'
scene['scope']='실측 동굴도, 이용 동선, 수심·조석, 출입 상황 데이터가 아니다.'
def render(fn):
    scene.render.filepath=str(OUT/fn);bpy.ops.render.render(write_still=True)
groups=[patch,caves,reef]
def export(fn):
    bpy.ops.object.select_all(action='DESELECT')
    for c in groups:
        for o in c.objects:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/fn),use_selection=True,export_format='GLB',export_extras=True)
camera((-12.3,4.3,3.6),(.8,-.4,4.56),24.5)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'gampo-yonggul-exterior.blend'),compress=True)
export('gampo-yonggul-exterior.glb')
scene.view_settings.exposure=.86
render('gampo-yonggul-saryong.jpg')
scene.view_settings.exposure=0
camera((30.2,1.9,3.4),(17.4,5.87,3.63),27)
render('gampo-yonggul-danyong.jpg')
camera((39.0,-35.0,22.0),(11.0,2.6,4.8),31)
render('gampo-yonggul-coast-context.jpg')
for o in list(studio.objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(studio);scene.camera=None;bpy.context.view_layer.update()
T=Matrix.Translation((E*.001,N*.001,0))@Matrix.Diagonal((.001,.001,.001,1))
for c in groups:
    for o in c.objects:o.matrix_world=T@o.matrix_world
scene['coord_srs']='WGS84 public position / local world unit=1km. GLTF x=east, y up, -z north.'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'gampo-yonggul-exterior-city.blend'),compress=True)
export('gampo-yonggul-exterior-city-raw.glb')
def w(x,y,z):return [(E+x)*.001,z*.001,-(N+y)*.001]
report={
 'name':'전촌 용굴 외부 암반','baseAsset':'gampo-nature-coast.glb','legacyHideOnlyWhenReady':['RockGrotto_Saryong','RockGrotto_Danyong'],
 'cutTerrainOnlyNode':'Terrain_GampoNature_암벽','terrainCutWorldXZ':bank['maskWorldXZ'][:],
 'widthLengthM':[X1-X0,Y1-Y0],'noCuts':['existing beach','existing coast sea surface','existing roads'],
 'seaOpticalNode':'동해_수평면_전촌용굴_입구경관',
 'saryong':{'osmNode':13763695160,'wgs84':[35.7920788,129.4976747],'approxMouthSpanM':7.7,'approxTopOfOpeningM':4.02,'openingAxisDeg':math.degrees(STANCE['Sar'][2]),'anchorWorld':w(0,0,0),'cameraExampleWorld':w(-12.3,4.3,3.6),'focusWorld':w(.8,-.4,4.56)},
 'danyong':{'osmNode':13763695163,'wgs84':[35.7921328,129.4978475],'approxMouthSpanM':5.8,'approxTopOfOpeningM':2.82,'openingAxisDeg':math.degrees(STANCE['Dan'][2]),'anchorWorld':w(*D,0),'cameraExampleWorld':w(30.2,1.9,3.4),'focusWorld':w(17.4,5.87,3.63)},
 'intent':'공식 경주시 공개 사진 기반 외부 윤곽. 실측, 조석·수심, 경로 및 출입 안전 정보 아님.'
}
(OUT/'gampo-yonggul-exterior-placement.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('YONGGUL GEOMETRY READY',report)
