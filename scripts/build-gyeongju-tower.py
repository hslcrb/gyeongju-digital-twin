"""82 m exterior geometric interpretation. No operating/access or floor model."""
import bpy,sys,math,json,random
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi
cli=sys.argv[sys.argv.index('--')+1:];PACK,OUT=map(Path,cli[:2]);OUT=OUT.resolve();OUT.mkdir(parents=True,exist_ok=True)
S=json.loads(PACK.read_text());E,N=7066.130724219952,-64.06759800012114
B=BVHTree.FromPolygons(S['v'],S['f'],all_triangles=True)
def ref(x,y):
    p,n,i,l=B.ray_cast((x,y,400),(0,0,-1),500)
    if not p:raise ValueError((x,y))
    C=[S['c'][j] for j in S['f'][i]]
    return p.z, tuple(sum(o[k] for o in C)/3 for k in range(3))
Z0=ref(0,0)[0]
YAW=math.radians(-2.30)
W,D=38.4,31.4
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
r=random.Random(820976)
def coll(n):
    c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
tower=coll('경주타워 공개 외피 | 지지체 시스템 없음')
plaza=coll('지형 접합 및 공개 앞마당')
studio=coll('렌더 전용 바깥 경관 | GLB 제외')
def col(v):
    return tuple(x/255/12.92 if x<=10.31475 else ((x/255+.055)/1.055)**2.4 for x in bytes.fromhex(v))
def mat(n,h,metal=0,rough=.68,vm=False):
    m=bpy.data.materials.new(n);m.diffuse_color=(*col(h),1);m.use_nodes=True
    ns=m.node_tree.nodes;p=ns.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if vm:
        c=ns.new('ShaderNodeVertexColor');c.layer_name='ParkFace';m.node_tree.links.new(c.outputs['Color'],p.inputs['Base Color'])
    return m
glass=[mat('청록 외피 색조 '+str(i+1),h,.38,.19+i%3*.037) for i,h in enumerate(['658B8B','749A96','75958C','6B8E8C','69908E','5A7C7D','578381','809889','779393','658885','94A49D','9FAD9A','829D90','758584'])]
observation=[mat('상부 전망층 반사 유리 '+h,h,.24,.30) for h in ['AB9869','B5A479','968963','7C8373']]
metal=mat('청회색 외장 격자','91A5A2',.57,.31)
edge=mat('바깥 모서리 밝은 구조색','A8B5AD',.50,.37)
side=mat('측면 밝은 외부 수직 띠','9AABA6',.43,.41)
liner=mat('탑 윤곽 흑자색 청동 절개면','624D4F',.25,.57,True)
trim=mat('절개면 바깥의 얇은 브론즈 코핑','806A63',.30,.41)
returnSeam=mat('절개면 줄눈의 낮은 명도','49383B',.08,.7)
roof=mat('외부 옥상 불투명 실루엣','536666',.25,.76)
granite=mat('공개 외부 기단 석재','B7B3A5',.0,.79)
dark=mat('기단 윗단 줄눈','8C8A80',.0,.85)
stone=[mat('공개 앞마당 포장석 '+str(h),h,0,.88) for h in ['C2B8A6','BEB4A3','B4AF9F','C1B9AD','B5AA98','A89F93','CBBFAE']]
rims=mat('보문단지 판형 지형 접합','838C60',0,.91,True)
terrainMat=mat('렌더 맥락 주변 잔디','637C52',0,.90,False)
greens=[mat('스튜디오 식생 '+h,h,0,.93) for h in ['385836','53653D','476445','60774F','68835A']]
bark=mat('스튜디오 껍질','534535',0,.85)
batch={}
def mesh(n,V,F,m,C=None,g=tower,smooth=False):
    d=bpy.data.meshes.new(n);d.from_pydata(V,[],F);d.update()
    o=bpy.data.objects.new(n,d);g.objects.link(o);d.materials.append(m)
    if C:
        v=d.color_attributes.new(name='ParkFace',type='FLOAT_COLOR',domain='POINT')
        v.data.foreach_set('color',[k for c in C for k in (*c,1.)])
    for f in d.polygons:f.use_smooth=smooth
    return o
def add(n,m,V,F,g=tower):
    A,B0=batch.setdefault((n,m,g),([],[]));k=len(A);A.extend(V);B0.extend(tuple(k+i for i in f) for f in F)
def flat(n,m,V,g=tower):add(n,m,V,[tuple(range(len(V)))],g)
def box(n,m,p,d,g=tower):
    V=[tuple(p[k]+q[k]*d[k]/2 for k in range(3)) for q in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    add(n,m,V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],g)
def beam(n,m,A0,B0,w,d=None,g=tower):
    a,b=Vector(A0),Vector(B0);v=b-a
    if v.length<.00001:return
    v=v.normalized();c=v.cross(Vector((0,1,0)) if abs(v.y)<.96 else Vector((1,0,0))).normalized();k=v.cross(c)
    V=[tuple(o+c*u*w/2+k*z*(d or w)/2) for o in [a,b] for u,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    add(n,m,V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],g)
# Nine eaves digitized against the proportional, publicly photographed profile.
# (eave crest height, body half width, outward edge half width) are interpretive.
EA=[(4.92,10.10,13.28),(13.99,9.43,12.74),(22.17,8.84,11.90),(29.59,8.16,10.98),
    (36.03,7.49,10.22),(41.86,6.84,9.54),(47.08,6.39,8.88),(51.73,6.02,8.27),(56.02,5.75,8.11)]
PR=[(0.0,10.42),(1.14,10.38),(3.42,10.21)]
for i,(z,w,u) in enumerate(EA):
    # Turndown/upturned breaklines come from exterior proportions only.
    PR.extend([(z-1.01,w),(z-.63,w+.36),(z-.34,u-.76),(z-.095,u-.23),(z+.14,u),
      (z+.30,u-.60),(z+.47,w+1.35),(z+.88,w+.42),(z+1.17,w-.06)])
PR.pop();PR.pop();PR.pop()
# Paired curved roof shoulders and narrow upper decoration open into the actual sky.
PR.extend([(56.72,6.22),(57.38,4.68),(58.06,3.17),(58.68,1.54),(59.01,.77),
 (59.44,.50),(60.05,.51),(60.63,.83),(61.20,.91),(61.84,.69),(62.34,.43),
 (63.08,.44),(64.09,.42),(64.76,.42),(65.34,.69),(66.34,.60),(67.09,.47),(67.81,.32),
 (68.44,.25),(68.96,.12),(69.28,0.0),(82.,0.)])
PR=sorted(dict(PR).items())
def wid(z):
    if z<=0:return PR[0][1]
    for (a,x),(b,y) in zip(PR,PR[1:]):
        if z<=b:return x+(y-x)*(z-a)/(b-a)
    return 0
def clip(poly,w0,w1,z0,z1):
    def f(p):return p[0]-(w0+(w1-w0)*(p[1]-z0)/(z1-z0))
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        A,B0=f(a),f(b)
        if A>=-1e-7:out.append(a)
        if (A>=0)!=(B0>=0):
            t=A/(A-B0);out.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
    return out
levels=sorted(set([v[0] for v in PR]+[i*1.97 for i in range(42) if i*1.97<82]+[70.4,71.28,73.2,75.12,76.5,77.02,81.62]))
cells=[i*(W/2)/12 for i in range(13)]
def G(i,j,z,sgn):
    c=r.choices([1,2,3,4,6,7,8,9],[25,18,14,13,2,5,4,11])[0] # varied from public teal exterior
    if 71.28<z<75.12 and i<=5:return observation[r.choices(range(4),[2,3,2,1])[0]]
    if 75.12<=z<77.2 and i<10:c=r.choice([2,8,10,11,12,13])
    elif 69.6<z<72.3 and i%3!=0:c=r.choice([1,2,5,8,12,13])
    return glass[c]
# Solid part of north/south curtain wall only; no polygon, bar or floor bridges the cut.
for faceSign in [-1,1]:
    Y=faceSign*(D/2)
    for (z0,z1) in zip(levels,levels[1:]):
        if z1-z0<.018:continue
        w0,w1=wid(z0),wid(z1);j=int((z1+z0)/3.94)
        for i,(a,b) in enumerate(zip(cells,cells[1:])):
            for sideSign in [-1,1]:
                xy=clip([(a,z0),(b,z0),(b,z1),(a,z1)],w0,w1,z0,z1)
                if len(xy)<3:continue
                q=[(sideSign*x,Y,z) for x,z in xy]
                if faceSign*sideSign>0:q=list(reversed(q))
                flat('양면 외부 유리 커튼월 | 개구부 외곽만',G(i,j,(z0+z1)/2,faceSign),q)
    # Merge contiguous segments to avoid stacked copies of identical rails.
    for a in cells[:-1]:
        spans=[]
        for (z0,z1) in zip(levels,levels[1:]):
            w0,w1=wid(z0),wid(z1)
            if a<min(w0,w1)+.017:continue
            ez0,ez1=z0,z1
            if a<max(w0,w1)+.017 and abs(w1-w0)>1e-7:
                qz=z0+(z1-z0)*(a-.017-w0)/(w1-w0)
                if w1>w0:ez1=min(z1,qz)
                else:ez0=max(z0,qz)
            if ez1<ez0+.001:continue
            if spans and abs(spans[-1][1]-ez0)<.002:spans[-1]=(spans[-1][0],ez1)
            else:spans.append((ez0,ez1))
        for a0,a1 in spans:
            for sign in [-1,1]:
                if a==0 and sign==1:continue
                beam('두 주입면 세로 커튼월 격자',metal,(sign*a,Y+faceSign*.036,a0),(sign*a,Y+faceSign*.036,a1),.045,.048)
    for z in [i*1.97 for i in range(42) if 0<i*1.97<82]+[70.45,74.41,77.03,81.60]:
        a=wid(z)
        for s in [-1,1]:
            beam('두 주입면 가로 외장 격자',metal,(s*(a+.018),Y+faceSign*.034,z),(s*(W/2),Y+faceSign*.034,z),.052,.053)
    for s in [-1,1]:
        beam('긴 외부 코너 에지',edge,(s*(W/2+.008),Y,0),(s*(W/2+.008),Y,81.91),.19,.18)
# Full-height side wall grid + distinctive pale vertical ribs seen in oblique photo.
for s in [-1,1]:
    x=s*W/2
    for i in range(16):
        a=-D/2+D*i/16;b=a+D/16
        for j in range(41):
            z0=j*2;z1=z0+2
            g=glass[r.choices([0,1,2,4,5,6,7,9],[10,20,16,12,7,11,19,5])[0]]
            p=[(x,a,z0),(x,b,z0),(x,b,z1),(x,a,z1)]
            flat('동서측 외부 유리 표면',g,p if s>0 else p[::-1])
        beam('동서 외장 세로 유리 구획',metal,(x+s*.041,a,.0),(x+s*.041,a,81.93),.064,.063)
    for z in range(2,82,2):
        beam('동서 외장 가로 유리 구획',metal,(x+s*.033,-D/2,z),(x+s*.033,D/2,z),.068)
    for y in [-D/2,-11.7,-7.12,-2.39,2.48,7.22,11.84,D/2]:
        beam('측면 외부 구조 장식 | 연속 수직선',side,(x+s*.10,y,.13),(x+s*.10,y,81.75),.29,.23)
    for j in range(9):
        z=6.2+8.30*j
        beam('측면 절제된 짧은 패널 띠',edge,(x+s*.162,-14.5,z),(x+s*.162,14.5,z),.18,.15)
# Closing roof shell only, not any modeled room or floor. Exactly 82m envelope.
box('82m 외부 옥상 덮개',roof,(0,0,81.925),(W,D,.15))
for s in [-1,1]:
    beam('옥상 테두리 금속 코핑',edge,(s*W/2,-D/2,81.88),(s*W/2,D/2,81.88),.12,.15)
    beam('옥상 테두리 금속 코핑',edge,(-W/2,s*D/2,81.88),(W/2,s*D/2,81.88),.12,.15)
# Build continuous intrados from one open facade to the opposite. The entire front
# section remains transparent to a geometric ray, independently of materials.
dys=[-D/2,-D/2+.48,-11.9,-7.86,-3.81,0,3.81,7.86,11.9,D/2-.48,D/2]
V=[];F=[];C=[]
PR0=[(z,v) for z,v in PR if z<=69.29]
n=len(PR0)
for sign in [-1,1]:
    base=len(V)
    for j,d in enumerate(dys):
        factor=abs(d)/(D/2)
        for i,(z,x) in enumerate(PR0):
            shift=(0.10+(.066*sin(z*2.86)))*sin(pi*factor) if x>.28 else 0
            value=max(0,x-shift)
            q=(sign*value,d,z)
            V.append(q)
            # Both actual exterior returns, not a dark facade decal. The ends
            # catch bronze light; underturned eaves carry the darkest panels.
            slope=PR0[min(i+1,n-1)][1]-PR0[max(0,i-1)][1]
            under=max(0,min(1,slope/.62))
            t=.60+.31*factor+(.034*sin(z*.67+j*.77))-.20*under
            if z>58.88:t*=.81
            C.append(tuple(k*t for k in (.210,.128,.136)))
    for j in range(len(dys)-1):
        for i in range(n-1):
            a=base+j*n+i;b=a+1;c=b+n;d=a+n
            F.append((a,b,c,d) if sign<0 else (a,d,c,b))
    for j,d in enumerate(dys[2:-2]):
        for (z0,w0),(z1,w1) in zip(PR0,PR0[1:]):
            if min(w0,w1)<.13:continue
            x0=w0-(.10+.066*sin(z0*2.86))*sin(pi*abs(d)/(D/2))
            x1=w1-(.10+.066*sin(z1*2.86))*sin(pi*abs(d)/(D/2))
            beam('절개면 세로 패널 줄눈',returnSeam,(sign*(x0-.009),d,z0),(sign*(x1-.009),d,z1),.026,.022)
    for i,(z,x) in enumerate(PR0):
        if x<.35 or z<2.5 or i%3:continue
        def seam_x(d):
            return x-(.10+.066*sin(z*2.86))*sin(pi*abs(d)/(D/2))
        for da,db in zip(dys,dys[1:]):
            # Inset single-sided ribbon: a cladding seam needs no closed volume.
            # Its small offset is only into the side, never across the opening.
            q=[(sign*(seam_x(d)-.028),d,z+v) for d,v in
                [(da,-.017),(db,-.017),(db,.017),(da,.017)]]
            flat('실루엣 절개면 수평 접합선',returnSeam,q if sign<0 else q[::-1])
    for d in [-D/2-.055,D/2+.055]:
        for (z0,w0),(z1,w1) in zip(PR0,PR0[1:]):
            if min(w0,w1)<.2:continue
            beam('실루엣 외곽 얇은 금속 보호띠',trim,(sign*w0,d,z0),(sign*w1,d,z1),.123,.125)
hole=mesh('황룡사 구층목탑 실루엣 관통부 | 양면 연결 절개면',V,F,liner,C)
hole['physical_opening']=True
hole['geometry_scope']='Publicly visible edges only; no access interpretation.'
# Visible external footing mass under each leg, strictly outside the void.
for s in [-1,1]:
    box('두 외부 발치 화강석 지대',granite,(s*15.56,0,.64),(8.52,33.,1.28))
    box('두 외부 발치 지대 윗띠',dark,(s*15.58,0,1.31),(8.44,32.9,.085))
    for y in [-16.52,16.52]:
        for j in range(6):
            x=s*(11.35+j*1.45)
            beam('발치 표면 석재 줄눈',dark,(x,y,.11),(x,y,1.25),.025)
# Terrain patch stays at project coordinates (not rotated); tower meshes rotate by aerial footprint axis.
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
def ground(x,y):
    g,clr=ref(x,y);w=sm((abs(x)-24.1)/9.9);v=sm((abs(y)-21.7)/12.3)
    t=1-(1-w)*(1-v)
    return (g-Z0)*t,clr,t
xx=set(float(x) for x in range(-34,35));yy=xx.copy()
for t in S['f']:
    for i,j in zip(t,t[1:]+t[:1]):
        a,b=S['v'][i],S['v'][j]
        for k,vals in [(0,yy),(1,xx)]:
            if abs(b[k]-a[k])<1e-8:continue
            for plane in [-34,34]:
                h=(plane-a[k])/(b[k]-a[k])
                z=a[1-k]+(b[1-k]-a[1-k])*h
                if 0<=h<=1 and -33.999<z<33.999:vals.add(round(z,6))
XX,YY=sorted(xx),sorted(yy);n=len(XX)
V=[];F=[];C=[]
for y in YY:
    for x in XX:
        z,co,t=ground(x,y)
        V.append((x,y,z))
        base=col('87946B') if abs(x)>21. or abs(y)>19.6 else col('A99F8D')
        C.append(tuple(base[k]*(1-t)+co[k]*t for k in range(3)))
for j in range(len(YY)-1):
    for i in range(n-1):
        a=j*n+i;b=a+1;c=b+n;d=a+n
        F.extend([(a,b,c),(a,c,d)] if (i+j)%2 else [(a,b,d),(b,c,d)])
seam=mesh('GyeongjuTower terrain fitted pad · packed DSM rim',V,F,rims,C,plaza,True)
# Limited real-appearance paving on exterior front and back only; it does not simulate an indoor floor or path network.
for yy0,yy1 in [(-25,-16.9),(16.9,25)]:
    for yyj in range(7):
        y0=yy0+(yy1-yy0)*yyj/7;y1=yy0+(yy1-yy0)*(yyj+1)/7-.013
        for i in range(32):
            x0=-21.8+i*1.365;x1=x0+1.345
            q=[(x,y,ground(x,y)[0]+.026) for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
            flat('밖에 보이는 앞마당 포장판',r.choice(stone),q,plaza)
# Studio neutral surrounding forecourt, park foliage and distant hills only.
q=[(-320,-320,-.35),(320,-320,-.35),(320,320,-.35),(-320,320,-.35)]
flat('렌더 전용 근경 바닥',terrainMat,q,studio)
# Nonexported long approach indicates scale but is not a path plan.
for j in range(62):
    y=25+j*1.56
    for i in range(7):
        x=-7.15+i*2.05
        v=[(x,y,-.325),(x+2.02,y,-.325),(x+2.02,y+1.54,-.325),(x,y+1.54,-.325)]
        flat('렌더 전용 축선 앞마당',stone[(i*13+j*17)%7],v,studio)
def lobe(n,m,x,y,z,rx,ry,rz):
    V=[];F=[];N=8
    for j,(h,rad) in enumerate([(.0,.66),(.31,.97),(.59,1.),(.82,.66),(1,.23)]):
        for i in range(N):
            a=2*pi*i/N+.10*j
            V.append((x+cos(a)*rx*rad*r.uniform(.82,1.16),y+sin(a)*ry*rad*r.uniform(.8,1.12),z+h*rz+rz*r.uniform(-.065,.065)))
    for j in range(4):
        for i in range(N):
            k=j*N+i;b=j*N+(i+1)%N
            F.extend([(k,b,b+N),(k,b+N,k+N)])
    F.append(tuple(range(4*N,5*N)))
    add(n,m,V,F,studio)
for i in range(96):
    x,y=r.uniform(-135,135),r.uniform(-135,132)
    if abs(x)<30 and abs(y)<36:continue
    if abs(x)<8.8:continue
    h=r.uniform(1.6,6.5);a=r.uniform(1.7,3.9)
    beam('렌더 전용 낮은 수목 줄기',bark,(x,y,-.32),(x+.24,y-.12,h*.67),.13,.15,studio)
    for k in range(3):
        X=x+r.uniform(-.61,.58);Y=y+r.uniform(-.74,.61)
        lobe('렌더 전용 수관',r.choice(greens),X,Y,h*.45+k*.39,a*(1-.12*k),a*(1-.12*k),h*.57)
for g in range(3):
    # Render-only abstract hills on a continuous base and at landscape viewing distance.
    VX=[];FX=[]
    for j in range(9):
        y=-305-g*74-j*30
        for k in range(61):
            x=-570+19*k
            z=(1.3+14.6*sin(pi*j/8)**.72)*(1.42+.38*sin(x*.011+g)+.36*sin(x*.025+g*.8))*(1+g*.25)
            VX.append((x,y,z-.4))
    for j in range(8):
        for k in range(60):
            a=j*61+k
            FX.append((a,a+1,a+62,a+61))
    mesh('렌더 전용 보문 먼 구릉',VX,FX,greens[3+min(g,1)],g=studio,smooth=True)
for (n,m,g),(v,f) in batch.items():mesh(n,v,f,m,None,g,False)
# Apply exact axis rotation only to the tower meshes in the local studio.
T=Matrix.Rotation(YAW,4,'Z')
for o in tower.objects:o.matrix_world=T@o.matrix_world
world=bpy.data.worlds.new('동해안 초여름 맑은 반사 대기');world.use_nodes=True;sc.world=world
bg=world.node_tree.nodes.get('Background');sky=world.node_tree.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_disc=False
sky.sun_elevation=math.radians(38);sky.sun_rotation=math.radians(110);sky.ozone_density=.76
world.node_tree.links.new(sky.outputs['Color'],bg.inputs[0]);bg.inputs[1].default_value=.23
def sun(name,direction,e,color,angle):
    L=bpy.data.lights.new(name,'SUN');L.energy=e;L.color=color;L.angle=angle
    o=bpy.data.objects.new(name,L);studio.objects.link(o);o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
sun('정면 석재와 유리 반사 광원',(.37,-.53,-.83),2.26,(1,.92,.82),.11)
sun('바깥 공기 색 보조',(-.59,.39,-.62),.22,(.62,.83,1),.40)
cameraD=bpy.data.cameras.new('북쪽 공개 외관')
cam=bpy.data.objects.new(cameraD.name,cameraD);studio.objects.link(cam);sc.camera=cam
def camera(p,t,l):
    cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cameraD.lens=l;cameraD.clip_end=1200
def render(p):
    sc.render.filepath=str(OUT/p);bpy.ops.render.render(write_still=True)
def export(p):
    bpy.ops.object.select_all(action='DESELECT')
    for c in [tower,plaza]:
        for o in c.objects:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/p),export_format='GLB',use_selection=True,export_extras=True)
sc.render.engine='CYCLES';sc.cycles.samples=31;sc.cycles.use_denoising=False
sc.render.resolution_x=1380;sc.render.resolution_y=1000;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
sc.view_settings.view_transform='AgX'
CAMS=[((6,150,42.2),(0,0,40.7),37.4),((-47,143,42.9),(0,0,40.7),36.9)]
camera(*CAMS[0]);sc['scope']='공개 외관에 대한 근사, 실측·운영·내부 도면·실제 이동 경로 아님.'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'gyeongju-tower.blend'),compress=True)
export('gyeongju-tower.glb')
if '--no-render' not in cli:
    render('gyeongju-tower-axis.jpg')
    camera(*CAMS[1]);render('gyeongju-tower-oblique.jpg')
for o in list(studio.objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(studio);sc.camera=None;bpy.context.view_layer.update()
Gm=Matrix.Translation((E*.001,N*.001,Z0*.001))@Matrix.Diagonal((.001,.001,.001,1))
for c in [tower,plaza]:
    for o in c.objects:o.matrix_world=Gm@o.matrix_world
sc['placement']='WGS84-anchored model on existing project grid; 1km units; zero cut on road layers.'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'gyeongju-tower-city.blend'),compress=True)
export('gyeongju-tower-city-raw.glb')
def wc(x,y,z):return [(E+x)*.001,(Z0+z)*.001,-(N+y)*.001]
report={
 'name':'경주타워 (경주엑스포대공원)','knownHeightM':82,'eyeDimensionsM':[W,D],'osmWay':566064609,
 'wgs84FootprintCentroid':[35.8314235,129.289294], 'worldAnchor':wc(0,0,0),'worldFocus':wc(*CAMS[0][1]),
 'frontCameraWorldExample':wc(*CAMS[0][0]),'obliqueCameraWorldExample':wc(*CAMS[1][0]),
 'footprintModelYawDeg':math.degrees(YAW),'terrainCutWorldXZ':[(E-34)*.001,-(N+34)*.001,(E+34)*.001,-(N-34)*.001],
 'terrainCutNode':'경주시_전역_·_Copernicus_DSM',
 'nineEaveProfile':[list(a) for a in EA],'profile':PR,'roadMask':False,
 'limits':'82m 공공 건축 높이 외 폭·깊이·층 윤곽은 사진 근사. 공개 외피와 보이는 바깥 포장만; 내부 및 시설 작동 없음.'
}
(OUT/'gyeongju-tower-placement.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('TOWER BUILT',report)
