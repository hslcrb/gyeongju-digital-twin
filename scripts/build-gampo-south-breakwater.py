"""감포항 남방파제 등대 · 실외 경관 복원, 실제 항해/운영 기능 없음.
blender -b --python build-gampo-south-breakwater.py -- base-gampo.blend output/
"""
from pathlib import Path
import bpy, sys, math, json, random
from mathutils import Vector, Matrix
from math import sin,cos,pi
def afterdash(): return sys.argv[sys.argv.index('--')+1:]
BASE,OUT=map(Path,afterdash())
OUT=OUT.resolve();OUT.mkdir(parents=True,exist_ok=True)
lng0,lat0=129.211,35.832
LAT,LNG=35.8040522,129.5092362
E=(LNG-lng0)*111320*cos(math.radians(lat0));N=(LAT-lat0)*111132
YAW=math.radians(-65)
def rot(x,y):return (x*cos(YAW)-y*sin(YAW),x*sin(YAW)+y*cos(YAW))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
with bpy.data.libraries.load(str(BASE),link=False) as (a,b):
    b.objects=[n for n in a.objects if ('OSM 면형 기반' in n and '방파제' in n) or n.startswith('동해 ·')]
assert len(b.objects)==2
shore,sea=next(o for o in b.objects if '방파제' in o.name),next(o for o in b.objects if '평면' in o.name)
for o in (shore,sea):scene.collection.objects.link(o)
bpy.context.view_layer.update()
def hit(o,x,y):
    inv=o.matrix_world.inverted(); hit,v,*_=o.ray_cast(inv@Vector((x,y,1)),inv.to_3x3()@Vector((0,0,-1)))
    return (o.matrix_world@v).z if hit else None
deck=hit(shore,E/1000,N/1000)
assert deck is not None and abs(deck-.0032)<.000002
sample=[]
for i,j in [(0,0),(-4.6,-4.6),(-4.6,4.6),(4.6,-4.6),(4.6,4.6),(0,-10),(0,5)]:
    a,b=rot(i,j);v=hit(shore,(E+a)/1000,(N+b)/1000)
    assert v is not None and abs(v-deck)<.000002,[i,j,v]
    sample.append([i,j,round(v*1000,4)])
for o in (shore,sea):bpy.data.objects.remove(o,do_unlink=True)
deck=.0032
def collection(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
tower=collection('감포항 남방파제등대 | 공공 외관')
stage=collection('렌더용 바다와 방파제 | Excluded from exports')
mats={}
def lin(h):return tuple((t/255/12.92 if t<=10.31475 else ((t/255+.055)/1.055)**2.4) for t in bytes.fromhex(h))
def mat(name,h,metal=0,rough=.64,emit=0):
    m=bpy.data.materials.new(name);c=lin(h);m.use_nodes=True;m.diffuse_color=(*c,1)
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
    mats[name]=m
    return m
mat('염해 처리 백색 콘크리트','F0F1EC',0,.58)
mat('노출 절개면 · 차가운 백회색','C4CECC',0,.60)
mat('경미한 콘크리트 면 분할','CBD1CE',0,.83)
mat('기단 · 실외 석회색 포장','C6C4AE',0,.88)
mat('기단 모서리 · 바닷물 풍화','A0A294',0,.85)
mat('스테인리스 난간','AAB7B6',.71,.32)
mat('검정 구조 난간','354047',.48,.36)
mat('등롱 흰색 에나멜','EEEEE4',.21,.36)
mat('등롱 반사 유리 · 렌더용, 비동작','28566A',.53,.22)
mat('등롱 금속띠','5C7279',.43,.24)
mat('조형면 그림자','A7BCBC',0,.72)
mat('외부 등기구 케이스 · 비동작','54656B',.30,.5)
mat('항구 콘크리트 · 렌더 배경','ACAC97',0,.84)
mat('항구 콘크리트 이음 · 렌더 배경','777D72',0,.88)
mat('레일 배경 · 렌더 전용','9AAFB1',.55,.42)
water=mat('동해 · 렌더 시각화','267496',.12,.25)
bump=water.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.11
noise=water.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=8.5;noise.inputs['Detail'].default_value=2.9;noise.inputs['Roughness'].default_value=.62
coord=water.node_tree.nodes.new('ShaderNodeTexCoord')
links=water.node_tree.links
links.new(coord.outputs['Object'],noise.inputs['Vector']);links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],water.node_tree.nodes.get('Principled BSDF').inputs['Normal'])
for name,col in [('소파블록 A','878A78'),('소파블록 B','969985'),('소파블록 C','A6A38C'),('소파블록 D','84897E')]:mat(name,col)
bw='염해 처리 백색 콘크리트';br='노출 절개면 · 차가운 백회색'; ss='스테인리스 난간';bb='검정 구조 난간';lc='등롱 흰색 에나멜';glass='등롱 반사 유리 · 렌더용, 비동작';stone='기단 · 실외 석회색 포장'; concrete='항구 콘크리트 · 렌더 배경'; join='항구 콘크리트 이음 · 렌더 배경'
geo={}
def geoadd(name,mn,vs,fs,c='tower',smooth=False):
    v,f=geo.setdefault((name,mn,c,smooth),([],[]));k=len(v);v.extend(vs);f.extend(tuple(k+i for i in face) for face in fs if len(set(face))>=3)
def box(name,m,p,d,c='tower'):
    vs=[tuple(p[j]+float(q[j])*d[j]/2 for j in range(3)) for q in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    geoadd(name,m,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
def rod(name,m,p,q,r=.025,c='tower',N=8,r1=None):
    a,b=Vector(p),Vector(q);v=(b-a)
    if v.length<.00001:return
    n=v.normalized();u=n.cross(Vector((0,1,0)) if abs(n.y)<.95 else Vector((1,0,0))).normalized();w=n.cross(u)
    V=[tuple(o+(u*cos(t*2*pi/N)+w*sin(t*2*pi/N))*rr) for o,rr in [(a,r),(b,r if r1 is None else r1)] for t in range(N)]
    F=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
    geoadd(name,m,V,F,c,True)
def ring(name,m,L,N=48,c='tower',closed=True,smooth=True):
    v=[(r*cos(i*2*pi/N),r*sin(i*2*pi/N),z) for r,z in L for i in range(N)]
    f=[(k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i) for k in range(len(L)-1) for i in range(N)]
    if closed:f+=[tuple(range(N-1,-1,-1)),tuple(range((len(L)-1)*N,len(L)*N))]
    geoadd(name,m,v,f,c,smooth)
def surface(n,m,a,c='tower'):
    geoadd(n,m,a,[tuple(range(len(a)))],c)
def inface(s,x,y,z):
    d=s*pi/2
    return (x*cos(d)-y*sin(d),x*sin(d)+y*cos(d),z)
def half(z):
    return 2.41-.051*z
def plate(f,x0,x1,y0,y1,z0,z1):
    return [inface(f,x0,y0,z0),inface(f,x1,y0,z0),inface(f,x1,y1,z0),inface(f,x0,y1,z0),inface(f,x0,y0,z1),inface(f,x1,y0,z1),inface(f,x1,y1,z1),inface(f,x0,y1,z1)]
# A 3D silhouette through the two external facing walls; not a dark texture or window.
sil=[(.12,0),(1.50,0),(1.501,1.62),(2.80,1.62),(2.83,1.44),(3.05,.69),(4.64,.66),
 (5.02,1.49),(5.18,1.49),(5.57,.69),(5.94,.58),(6.28,1.24),(6.39,1.24),(6.78,.52),
 (7.10,.47),(7.36,1.02),(7.49,1.02),(7.83,.23),(8.00,.23),(8.03,.035),(10.05,.023),(10.09,0),(12.56,0)]
def outer_y(z,delta=0): return -half(z)+delta
th=.32
for f in [0,2]:
    for j,((z0,a),(z1,b)) in enumerate(zip(sil,sil[1:])):
        x0,x1=half(z0),half(z1);y0,y1=outer_y(z0),outer_y(z1)
        for side in [-1,1]:
            # edge winding is outward and geometry ends exposed at the stepped contour.
            coords=[(side*a,y0,z0),(side*x0,y0,z0),(side*x1,y1,z1),(side*b,y1,z1)]
            q=[inface(f,*xyz) for xyz in (coords if side==1 else list(reversed(coords)))]
            surface('두 면 · 실제 관통한 삼층석탑 백색 벽',bw,q)
            qin=[inface(f,x,y+th,z) for x,y,z in reversed(coords if side==1 else list(reversed(coords)))]
            surface('절개 뒤쪽 벽체',br,qin)
            if max(a,b)>.0001:
                r=[inface(f,a*side,y0,z0),inface(f,a*side,y0+th,z0),inface(f,b*side,y1+th,z1),inface(f,b*side,y1,z1)]
                surface('삼층석탑 개구부 · 콘크리트 모서리',br,r if side==1 else list(reversed(r)))
# Other two faces: open perimeter piers and a shallower positive relief silhouette in the public artwork.
for f in [1,3]:
    for side in [-1,1]:
        a=half(.12); b=half(12.56)
        for m,delta in [(bw,0),(br,.32)]:
            q=[inface(f,side*(a-.50),-a+delta,.12),inface(f,side*a,-a+delta,.12),inface(f,side*b,-b+delta,12.56),inface(f,side*(b-.47),-b+delta,12.56)]
            surface('측면 네 기둥 · 백색 입면',m,q if side==1 else list(reversed(q)))
        for z0,z1 in [(.12,12.56)]:
            u,v=half(z0)-.50,half(z1)-.47
            q=[inface(f,side*u,outer_y(z0),z0),inface(f,side*v,outer_y(z1),z1),inface(f,side*v,outer_y(z1,th),z1),inface(f,side*u,outer_y(z0,th),z0)]
            surface('측면 기둥 안쪽 모서리',br,q if side==1 else list(reversed(q)))
    for z0,z1 in [(.12,1.31),(8.45,12.56)]:
        q=[inface(f,-half(z0),outer_y(z0),z0),inface(f,half(z0),outer_y(z0),z0),inface(f,half(z1),outer_y(z1),z1),inface(f,-half(z1),outer_y(z1),z1)]
        surface('측면 하단·상단 연결띠',bw,q)
    # Artistic side relief faces the open side; no operational/interior equipment recreated.
    for (z0,a),(z1,b) in zip(sil,sil[1:]):
        if z0<1.50 or z1>10.09 or max(a,b)<.001:continue
        y=-.73
        q=[inface(f,-a*.82,y,z0),inface(f,a*.82,y,z0),inface(f,b*.82,y,z1),inface(f,-b*.82,y,z1)]
        surface('측면 양각풍 석탑 윤곽 · 근사 조형',br,q)
        for k in [-1,1]:
            surface('측면 조형 두께','조형면 그림자',[inface(f,k*a*.82,y,z0),inface(f,k*b*.82,y,z1),inface(f,k*b*.82,y+.227,z1),inface(f,k*a*.82,y+.227,z0)])
# Circular exterior stone apron, public-facing thresholds and symmetrical stone stairs.
ring('원형 기단 외부 접점','기단 모서리 · 바닷물 풍화',[(4.12,-.045),(4.12,.10),(4.02,.17)],64,smooth=False)
ring('원형 상부 기단',stone,[(4.02,.16),(4.02,.22)],64,smooth=False)
for side in [-1,1]:
    for i in range(7):
        z=.22+i*.185; x=side*(3.67-i*.26)
        h=z+.155-.22; box('공개 외부 계단 · 단차 개략',stone,(x,0,.22+h/2),(.39,2.35,h))
    for f in [0,2]:
        # First tier rail in the actual broad-face opening. No route logic.
        pos=[inface(f,x,-2.17,1.51) for x in [-1.55,-.79,0,.79,1.55]]
        for x,y,z in pos:rod('전면 기단 실외 난간',bb,(x,y,z),(x,y,z+.91),.024)
        for z in [.31,.66,.91]:
            a=[(x,y,z+h) for x,y,h in pos]
            rod('전면 기단 난간 횡선',bb,a[0],a[-1],.019,r1=.019)
for signs in [(-1,1),(1,-1)]:
    s,_=signs;p1=.23 if s==1 else pi+.23;p2=pi-.20 if s==1 else 2*pi-.20
    # Both semicircular rails leave the stairs clear on east and west.
    arc=[(3.93*cos(a),3.93*sin(a)) for a in [p1+(p2-p1)*i/13 for i in range(14)]]
    for x,y in arc:rod('원형 기단 난간 지주',bb,(x,y,.22),(x,y,1.27),.027)
    for h in [.48,.77,1.05,1.27]:
        for a,b in zip(arc,arc[1:]):rod('원형 기단 난간 연결',bb,(*a,h),(*b,h),.020 if h<1.2 else .026)
# Top thick sill and square walkway with real rail geometry.
box('콘크리트 관람대 돌출 띠',bw,(0,0,12.61),(4.17,4.17,.32))
box('상부 옥외 덱 모서리',lc,(0,0,12.82),(4.27,4.27,.12))
for s in range(4):
    coords=[inface(s,x,-2.055,12.88) for x in [-2.06,-1.37,-.69,0,.69,1.37,2.06]]
    for x,y,z in coords: rod('상부 외부 난간 지주',ss,(x,y,z),(x,y,z+.78),.027)
    for h in [.23,.43,.64,.78]:
        a=[(x,y,z+h) for x,y,z in coords]
        rod('상부 외부 난간 횡선',ss,a[0],a[-1],.017 if h<.70 else .029)
    for k in [-1,1]:
        a=inface(s,1.45*k,-2.0,12.84);b=inface(s,1.62*k,-2.96,12.80)
        rod('외벽 조명 브래킷 · 작동 없음',ss,a,b,.024)
        rod('외벽 조명 외관 일부 · 작동 없음','외부 등기구 케이스 · 비동작',b,(b[0],b[1],b[2]-.105),.062)
# Round lantern with dark glass geometry, trim, enamel bell cap and little static finial.
ring('등롱 원통 하부 백색 단',lc,[(1.16,12.90),(1.16,13.20),(1.08,13.23),(1.08,13.49),(1.06,13.55)],64)
ring('등롱 기단 금속 띠','등롱 금속띠',[(1.055,13.47),(1.055,13.55)],64)
ring('청록 반사 유리 패널 · 실제 신호 없음',glass,[(1.008,13.55),(1.008,14.64)],16,smooth=False)
ring('등롱 상부 처마 밴드',lc,[(1.07,14.56),(1.11,14.67),(1.19,14.70),(1.19,14.81),(1.16,14.85)],64)
for i in range(8):
    a=(i+.02)*2*pi/8; x,y=1.025*cos(a),1.025*sin(a)
    rod('등롱 흰 세로 살',lc,(x,y,13.52),(x,y,14.70),.029)
ring('둥근 백색 등롱 지붕',lc,[(1.17,14.82),(1.14,14.94),(1.05,15.03),(.92,15.16),(.80,15.28),(.65,15.38),(.50,15.46),(.31,15.51),(.16,15.57),(.11,15.60)],64)
ring('백색 지붕 끝장식',lc,[(.11,15.56),(.16,15.59),(.22,15.66),(.22,15.74),(.16,15.83),(.08,15.86)],48)
rod('지붕 장식 꼭대기',ss,(0,0,15.80),(0,0,16.0),.016)
# Studio only. Generated geometry avoids textures, and never overwrites existing coastline.
rng=random.Random(43992)
box('렌더 전용 배경 바다','동해 · 렌더 시각화',(0,0,-3.292),(2000,2000,.16),'stage')
# Pier preview resembles viewpoint, while current in-world concrete remains authoritative.
V=[(-8.8,-87,-.018),(7.7,-87,-.018),(8.8,-15,-.018),(9.8,1,-.018),(8.25,9.2,-.018),(4.4,12.4,-.018),(-4.5,12.7,-.018),(-8.35,9.5,-.018),(-10,2.5,-.018),(-9.7,-15,-.018)]
surface('렌더 전용 거친 방파제 상면',concrete,V,'stage')
for a,b in zip(V,V[1:]+V[:1]):
    surface('렌더 전용 방파제 옆면',concrete,[a,b,(b[0],b[1],-3.35),(a[0],a[1],-3.35)],'stage')
    if -20<min(a[1],b[1]):
        rod('렌더 전용 방파제 낮은 가장자리',concrete,(a[0]*.93,a[1]*.98,.02),(b[0]*.93,b[1]*.98,.12),.17,'stage',6)
for s in [-1,1]:
    for j in range(19):
        y=-47+j*3; x=s*(7.7+max(0,min(1,(y+18)/18))*1.15)
        a=(x,y,.03);b=(x+s*.19,y,1.03)
        rod('렌더 전용 바닷가 난간 기둥','레일 배경 · 렌더 전용',a,b,.048,'stage')
        for h in [.35,.66,1.03]:
            rod('렌더 전용 바닷가 난간','레일 배경 · 렌더 전용',(x+s*h*.19,y,h),(x+s*h*.19,y+2.99,h),.031,'stage')
    for j in range(43):
        y=-56+j*1.74; x=s*(10.05+(max(0,min(1,(y+21)/21)))*1.15)
        for row in range(2):
            u=(x+s*(row*2.0+rng.uniform(-.48,.48)),y+rng.uniform(-.48,.48),-1.95-row*.60+rng.uniform(-.27,.21)); a=rng.uniform(0,2*pi); b=rng.uniform(-.35,.35)
            z=.98+rng.uniform(-.25,.26); m=['소파블록 A','소파블록 B','소파블록 C','소파블록 D'][rng.randrange(4)]
            for t in range(4):
                an=a+t*2*pi/3
                dv=(cos(an)*.82,sin(an)*.82,b) if t<3 else (b,0,1.13)
                end=tuple(j+k*z for j,k in zip(u,dv))
                rod('렌더 전용 규모 참고 소파블록',m,u,end,.44*z,'stage',8,.265*z)
# Render subtle joints only, avoiding road asset geometry.
for y in [-40,-32,-24,-16,-8,-4,4,8]:
    rod('렌더 전용 표면 이음',join,(-7.7,y,-.015),(7.7,y,-.015),.009,'stage')
for (name,m,c,smooth),(V,F) in geo.items():
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(V,[],F);mesh.update()
    ob=bpy.data.objects.new(name,mesh);(tower if c=='tower' else stage).objects.link(ob);mesh.materials.append(mats[m])
    for f in mesh.polygons:f.use_smooth=smooth
    if c=='tower':ob['scope']='공개 사진에서 확인되는 외관 조형만. 실제 점멸·항로·설비 작동을 구현하지 않음.'
# Public photo-style daylight.
def sun(name,direction,energy,col,size):
    d=bpy.data.lights.new(name,'SUN');d.energy=energy;d.color=col;d.angle=size
    o=bpy.data.objects.new(name,d);stage.objects.link(o);o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
sun('광원 · 남서측 맑은 하늘',(.46,.68,-.97),2.65,(1,.90,.79),.075)
sun('바다 반사 보조광',(-.56,.32,-.72),.29,(.68,.83,1),.4)
world=bpy.data.worlds.new('해안 쪽 얕은 푸른 하늘')
world.use_nodes=True;scene.world=world
nodes=world.node_tree.nodes
bg=nodes.get('Background');bg.inputs[0].default_value=(.28,.49,.78,1);bg.inputs[1].default_value=.58
scene.render.engine='CYCLES';scene.cycles.samples=46;scene.cycles.use_denoising=False
scene.render.image_settings.file_format='JPEG'; scene.render.image_settings.quality=94
scene.render.resolution_x,scene.render.resolution_y=1440,1040
scene.view_settings.view_transform='AgX'
d=bpy.data.cameras.new('공개 방파제 시점')
cam=bpy.data.objects.new(d.name,d);stage.objects.link(cam);scene.camera=cam
def camera(pos,tgt,lens):
    cam.location=pos;cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=2300
def render(name):
    scene.render.filepath=str(OUT/name);bpy.ops.render.render(write_still=True)
def export(name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in tower.objects:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/name),use_selection=True,export_format='GLB',export_extras=True)
scene['local model scope']='공개 외관 일치용. 부분 치수·개구부 단면은 사진 기반 근사.'
camera((-1.1,-28,2.3),(0.05,.1,7.0),37.2)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'gampo-south-breakwater-lighthouse.blend'),compress=True)
export('gampo-south-breakwater-lighthouse.glb')
render('gampo-south-breakwater-lighthouse-approach.jpg')
camera((15,-20.2,8.4),(0,0,7.30),34.5)
render('gampo-south-breakwater-lighthouse-angle.jpg')
for o in list(stage.objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(stage);scene.camera=None; bpy.context.view_layer.update()
T=Matrix.Translation((E*.001,N*.001,deck))@Matrix.Rotation(YAW,4,'Z')@Matrix.Diagonal((.001,.001,.001,1))
for o in tower.objects:o.matrix_world=T@o.matrix_world
scene['placement']='기존 gampo.glb 방파제 위치 그대로; 1 world unit = 1 km, 모든 해안 메시 유지.'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'gampo-south-breakwater-lighthouse-city.blend'),compress=True)
export('gampo-south-breakwater-lighthouse-city-raw.glb')
report={
 'name':'감포항 남방파제등대','wgs84':[LAT,LNG], 'osmLighthouseNode':13739109729,'osmBreakwaterWay':1500640502,'osmApproachWay':1500640503,
 'publicDocumentTowerHeightM':16,'modelHeightAboveDeckM':16,'deckHeightWorld':deck,
 'glTFWorldAnchor':[E*.001,deck,-N*.001],
 'glTFWorldFocus':[E*.001,deck+.0076,-N*.001],
 'cameraWorldExample':[26.8934,.0079,3.1184],
 'yawInBlenderDegrees':math.degrees(YAW),'clearanceVettedDeckPointsLocalM':sample,
 'cuts':[], 'limits':'외관 경관용. 등대 높이 외 세부 비례·단차·방향은 사진 및 OSM으로 근사. 기능/항해 데이터는 모델링하지 않음.'
}
(OUT/'gampo-south-breakwater-lighthouse-placement.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
tri=0
for o in tower.objects: o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
print('LIGHTHOUSE DELIVERED',len(tower.objects),tri,report)
