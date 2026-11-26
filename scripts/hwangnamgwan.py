"""Hwangnamgwan street frontage: reference-based, editable Blender geometry."""
from pathlib import Path
import argparse
import gzip
import json
import math
import random
import sys

import bpy
from mathutils import Vector, Matrix

HERE = Path(__file__).resolve().parent.parent
args = argparse.ArgumentParser(description=__doc__)
args.add_argument("output", type=Path)
args.add_argument("--render", action="store_true")
opts = args.parse_args(sys.argv[sys.argv.index("--")+1:])
out = opts.output.resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(1038)
materials = {}
geo = {}
# Material base values are linear RGB, not photo textures. / 원본 사진을 텍스처로 사용하지 않는다.
palette = {
    "기와": ((.047,.054,.065),.80), "기와 밝음": ((.061,.069,.082),.83),
    "기와 어두움": ((.035,.042,.052),.84), "회청 기와 끝": ((.09,.101,.113),.82),
    "소나무 목재": ((.30,.132,.056),.56), "밝은 목재": ((.42,.213,.092),.58),
    "그늘 목재": ((.206,.085,.034),.62), "단면": ((.66,.45,.25),.7),
    "회벽": ((.72,.675,.56),.89), "창호지": ((.65,.567,.407),.85),
    "유리": ((.074,.20,.22),.27), "유리 밝음": ((.117,.264,.267),.33),
    "현판 바탕": ((.025,.029,.021),.72), "현판 틀": ((.035,.075,.043),.58),
    "글자": ((.78,.68,.49),.65), "철물": ((.035,.032,.032),.48),
    "화강석": ((.27,.252,.223),.9), "화강석 밝음": ((.38,.364,.331),.9),
    "아스팔트": ((.080,.085,.086),.96), "황색 실선": ((.81,.53,.095),.7),
    "흰 도색": ((.70,.702,.66),.84), "마당 흙": ((.16,.137,.079),.97),
    "녹색 줄눈": ((.165,.201,.091),.95), "벽돌기단": ((.14,.13,.12),.88),
}
for name,(color,roughness) in palette.items():
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*color,1)
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=roughness
    if name in ("유리","유리 밝음"):
        bs.inputs["Coat Weight"].default_value=.38
    materials[name]=m

def face(section, mat, points):
    vs,fs=geo.setdefault((section,mat),([],[]))
    fs.append(tuple(range(len(vs),len(vs)+len(points))))
    vs.extend(points)

def box(section,mat,x,y,z,w,d,h):
    p=[(x+a*w/2,y+b*d/2,z+c*h/2) for a,b,c in
       ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
    for f in ((3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
        face(section,mat,[p[i] for i in f])

def tube(section,mat,points,radii,n=8,smooth=True,ends=None):
    # Sweep a continuous ring section, preserving round end grain and the roof profile.
    ring=[]
    for i,p0 in enumerate(points):
        p=Vector(p0)
        t=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])).normalized()
        u=t.cross(Vector((1,0,0)))
        if u.length < .01:u=t.cross(Vector((0,0,1)))
        u.normalize()
        v=t.cross(u).normalized()
        ring.append([p+radii[i]*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n)) for j in range(n)])
    for a,b in zip(ring,ring[1:]):
        for i in range(n):
            j=(i+1)%n
            face(section,mat,[a[j],a[i],b[i],b[j]])
    face(section,ends or mat,list(reversed(ring[0])))
    face(section,ends or mat,ring[-1])

def longitudinal_roof(section,cx,cy,z,width,depth,rise,ends=.24):
    """Curved two-slope roof with upturned end corners and individual tile runs."""
    a,b=width/2,depth/2
    def point(x,t):
        end=(abs(x)/a)**7
        return (cx+x,cy+b*t,z+rise*(1-abs(t))**1.72+ends*end*(.54+.46*t*t))
    cols=math.ceil(width/.26)
    xs=[-a+width*i/cols for i in range(cols+1)]
    ts=[i/8 for i in range(-8,9)]
    for i,(x0,x1) in enumerate(zip(xs,xs[1:])):
        for j,(t0,t1) in enumerate(zip(ts,ts[1:])):
            face(section,rng.choice(("기와","기와","기와 밝음","기와 어두움")),
                 [point(x0,t0),point(x1,t0),point(x1,t1),point(x0,t1)])
        # Tile ribs follow the full cross section; rafters are separate visible geometry.
        tube(section,"기와",[(x,y,h+.021) for x,y,h in (point(x0,t) for t in ts)],[.072]*len(ts),6)
        for t in (-1,1):
            x,y,h=point(x0,t)
            tube(section,"회청 기와 끝",[(x,y-.056,h+.015),(x,y+.056,h+.015)],[.074,.074],8)
    ridge=[point(x,0) for x in xs[::max(1,cols//20)]]
    if ridge[-1]!=point(xs[-1],0):ridge.append(point(xs[-1],0))
    tube(section,"기와 어두움",[(x,y,h+.08) for x,y,h in ridge],[.132]*len(ridge),10)
    for t in (-1,1):
        line=[point(x,t) for x in xs]
        tube(section,"그늘 목재",[(x,y,h-.16) for x,y,h in line],[.083]*len(line),6)
        for x in xs[::2]:
            a0=point(x,t*.49); a1=point(x,t*.975)
            tube(section,"밝은 목재",[(a0[0],a0[1],z-.15),(a1[0],a1[1],a1[2]-.15)],[.092,.107],9,ends="단면")
    # White gables are recessed behind timber fascia. / 합각 벽은 목재 안쪽에 둔다.
    for x in (-a+.32,a-.32):
        for t0,t1 in zip(ts,ts[1:]):
            if max(abs(t0),abs(t1))>.75: continue
            p,q=point(x,t0),point(x,t1)
            face(section,"회벽",[(p[0],p[1],z-.1),(q[0],q[1],z-.1),(q[0],q[1],q[2]),(p[0],p[1],p[2])])
    for x in (-a,a):
        for t0,t1 in zip(ts,ts[1:]):
            p,q=point(x,t0),point(x,t1)
            tube(section,"기와 어두움",[p,q],[.079,.079],7)
        p=point(x,0)
        tube(section,"기와 어두움",[(p[0]-math.copysign(.25,x),p[1],p[2]+.11),p,(p[0]+math.copysign(.10,x),p[1],p[2]+.30)],[.13,.10,.056],9)
def post(section,x,y,bottom,top,width=.33):
    box(section,"화강석",x,y,bottom+.115,width+.14,width+.16,.23)
    box(section,"소나무 목재",x,y,(top+bottom+.20)/2,width,width,top-bottom-.20)
    box(section,"그늘 목재",x,y,top-.14,width+.25,width+.22,.22)
    box(section,"밝은 목재",x,y,top-.27,width+.12,width+.11,.09)

def glazing(section,x,y,z,w,h,grid=False,transom=False):
    box(section,"그늘 목재",x,y,z,w+.13,.15,h+.15)
    box(section,"창호지" if grid else "유리",x,y-.081,z,w-.056,.026,h-.054)
    for xx in (-w/2,0,w/2):
        box(section,"밝은 목재",x+xx,y-.111,z,.064,.071,h+.06)
    for zz in (-h/2,h/2):
        box(section,"밝은 목재",x,y-.112,z+zz,w+.06,.070,.066)
    if grid:
        for dx in (-.39,-.29,-.20,.20,.29,.39):
            box(section,"소나무 목재",x+dx*w,y-.104,z,.022,.022,h*.94)
        for dz in (-.34,-.14,.06,.26):
            box(section,"소나무 목재",x,y-.105,z+dz*h,w,.025,.026)
    else:
        box(section,"유리 밝음",x,y-.101,z+h*.27,w-.10,.01,h*.34)
    if transom:
        box(section,"그늘 목재",x,y-.025,z+h/2+.14,w+.08,.12,.2)
        for i in range(8):
            box(section,"밝은 목재",x-w*.44+w*.125*i,y-.099,z+h/2+.14,.025,.033,.16)

def volume(section,cx,w,cy,d,ground,top,step):
    front=cy-d/2
    rear=cy+d/2
    box(section,"벽돌기단",cx,cy,ground+.20,w+.32,d+.34,.40)
    box(section,"화강석 밝음",cx,cy,ground+.43,w+.42,d+.45,.15)
    box(section,"회벽",cx,rear,ground+(top-ground)/2,w,.23,top-ground-.14)
    for x in (cx-w/2,cx+w/2):
        box(section,"회벽",x,cy,ground+(top-ground)/2,.23,d,top-ground-.14)
    for i in range(step+1):
        x=cx-w/2+i*w/step
        for y in (front,rear): post(section,x,y,ground+.31,top,.34)
    for y in (front,rear):
        box(section,"소나무 목재",cx,y,top-.08,w+.67,.40,.34)
        box(section,"그늘 목재",cx,y,ground+.57,w+.55,.34,.20)
    return front

ground=0
# The 2026 roadside photograph fixes this left-to-right arrangement.
L="01 로비 | 낮고 긴 유리 창열"
f=volume(L,-12.1,21.6,4.1,7.5,0,3.18,7)
for i in range(7):
    x=-22.9+(i+.5)*(21.6/7)
    h=2.15 if i in (0,6) else 1.60
    glazing(L,x,f,.51+h/2+(0 if i in (0,6) else .19),2.62,h,grid=False,transom=True)
    if i not in (0,6): box(L,"소나무 목재",x,f,.68,2.64,.13,.28)
longitudinal_roof(L,-12.72,4.1,3.48,21.8,9.1,1.27,.25)

R="02 누각 | 층별 창호와 목제 난간"
f=volume(R,13.7,21.7,4.8,8.8,0,6.15,7)
for x in range(8):
    p=2.85+x*21.7/7
    box(R,"밝은 목재",p,f,3.64,.34,.15,4.95)
for i in range(7):
    x=2.85+(i+.5)*21.7/7
    glazing(R,x,f,.55+1.05,2.62,1.77,grid=True)
    glazing(R,x,f,4.40,2.64,1.78,grid=True,transom=True)
    box(R,"소나무 목재",x,f,5.53,2.73,.17,.32)
box(R,"그늘 목재",13.7,f-.50,3.21,22.25,1.48,.26)
box(R,"밝은 목재",13.7,f-.56,3.36,22.25,1.34,.08)
for i in range(21):
    x=2.68+i*1.09
    box(R,"소나무 목재",x,f-1.10,3.91,.118,.13,1.12)
    box(R,"단면",x,f-1.10,4.49,.142,.16,.08)
    box(R,"그늘 목재",x,f-.41,3.08,.16,1.55,.18)
    if i<20:
        for dx in (.28,.54,.81):
            box(R,"밝은 목재",x+dx,f-1.1,3.85,.054,.063,.69)
box(R,"소나무 목재",13.7,f-1.10,4.29,22.33,.14,.113)
box(R,"그늘 목재",13.7,f-1.10,3.52,22.33,.11,.09)
longitudinal_roof(R,13.7,4.8,6.52,23.9,10.6,1.73,.40)

G="03 황남관 정문 | 열린 통로"
for x in (-1.63,2.54):
    for y in (.33,4.65): post(G,x,y,0,3.14,.35)
    box(G,"회벽",x,2.50,1.34,.18,3.98,2.35)
    box(G,"그늘 목재",x,2.50,2.55,.36,4.52,.45)
for y in (.33,4.65):
    box(G,"밝은 목재",.455,y,2.94,4.50,.42,.34)
    for i in range(15):
        box(G,"소나무 목재",-1.3+i*.25,y,3.16,.048,.18,.22)
longitudinal_roof(G,.455,2.50,3.42,4.88,5.90,.78,.17)
for x in (-1.35,2.26):
    for k in range(7):
        y=.60+k*.238
        box(G,("소나무 목재","밝은 목재","소나무 목재")[k%3],x,y,1.19,.105,.231,2.15)
        for zz in (.27,.93,1.67):
            tube(G,"철물",[(x-math.copysign(.052,x),y,zz),(x-math.copysign(.065,x),y,zz)],[.032,.029],7)
    box(G,"철물",x,1.24,1.13,.13,.135,.10)
box(G,"현판 틀",.455,-.004,2.92,2.15,.17,.49)
box(G,"현판 바탕",.455,-.099,2.92,2.00,.03,.355)
for x in (-.97,1.89):
    box(G,"철물",x,.19,2.56,.17,.18,.25)
    box(G,"창호지",x,.087,2.57,.12,.015,.16)
font_candidates=(Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'),)
font_path=next((p for p in font_candidates if p.exists()),None)
if font_path is None: raise RuntimeError("Noto Serif CJK Bold is required for the sign geometry")
label=bpy.data.curves.new("현판 자체 조판 (공개 사진 글씨를 트레이싱하지 않음)","FONT")
label.font=bpy.data.fonts.load(str(font_path))
label.body="皇 南 館"
label.align_x="CENTER"
label.align_y="CENTER"
label.size=.74
label.extrude=.005
obj=bpy.data.objects.new("皇南館 | 3D 현판 글자",label)
bpy.context.scene.collection.objects.link(obj)
obj.location=(.455,-.123,2.92)
obj.rotation_euler=(math.pi/2,0,0)
obj.data.materials.append(materials["글자"])
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
bpy.ops.object.convert(target='MESH')
obj.select_set(False)

P="04 도로 · 전면 주차 마당"
box(P,"아스팔트",0,-12.75,-.20,57,9.5,.25)
box(P,"황색 실선",0,-8.51,-.071,56,.103,.013)
for i in range(5):box(P,"흰 도색",-19+i*9,-14.25,-.071,4.0,.14,.013)
box(P,"화강석",0,-7.93,-.09,57,.84,.22)
box(P,"화강석",0,-4.26,-.061,57,6.71,.16)
for i in range(19):
    x=-25.8+i*2.86
    if abs(x-.46)<2.35: continue
    box(P,"흰 도색",x,-4.60,.022,.095,4.75,.014)
    box(P,"벽돌기단",x+1.27,-2.15,.039,1.82,.27,.077)
for i in range(49):
    x=-27.36+i*1.14
    box(P,"화강석 밝음",x,-7.83,.04,1.10,.71,.106)
C="05 문 너머 마당 | 확인된 가시 영역만"
box(C,"녹색 줄눈",.4,10.2,-.145,11.0,20.5,.24)
for row in range(32):
    y=.22+row*.64
    for i in range(8):
        x=-2.67+i*.83+(row%2)*.115
        box(C,rng.choice(("화강석","화강석 밝음","화강석 밝음")),x,y,.021,.79,.602,.094)
for side in (-1,1):
    x=.45+side*3.40
    for i in range(5):
        box(C,"벽돌기단",x,5.15+i*.54,.14,.57,.52,.30)
        box(C,"화강석",x,5.15+i*.54,.316,.70,.54,.095)

# The entry photo shows a low tiled planter in the central sightline and clipped
# pine silhouettes on either side. No unseen guest rooms or interior layout.
box(C,"벽돌기단",.53,13.5,.19,3.60,1.95,.44)
box(C,"화강석 밝음",.53,13.5,.42,3.69,2.02,.15)
box(C,"마당 흙",.53,13.5,.512,3.29,1.62,.06)
for side in (-1,1):
    for i in range(15):
        x=-1.29+i*.26
        tube(C,"기와 어두움",[(x,13.50+side*.72,.55),(x,13.50+side*1.03,.46)],[.07,.076],7)
    x=.53+side*3.02
    tube(C,"그늘 목재",[(x,9.6,.09),(x-.18*side,9.61,1.00),(x-.50*side,9.67,1.73)],[.135,.092,.052],8)
    for k in range(6):
        u=x+side*(.21*k-.62)
        y=9.62+.31*math.sin(k*2.2)
        z=1.45+.18*(k%3)
        tube(C,"그늘 목재",[(x-.16*side,9.61,.99),(u,y,z)],[.036,.023],7)
        for j in range(26):
            a=rng.random()*math.tau
            r=.53*rng.random()**.5
            cx,cy=u+r*math.cos(a),y+r*.76*math.sin(a)
            top=z+rng.uniform(-.08,.16)
            for theta in (a,a+math.pi/2):
                dx,dy=.115*math.cos(theta),.115*math.sin(theta)
                face(C,"녹색 줄눈",[(cx-dx,cy-dy,top-.065),(cx+dx,cy+dy,top-.065),(cx,cy,top+.17)])
                face(C,"녹색 줄눈",[(cx,cy,top+.17),(cx+dx,cy+dy,top-.065),(cx-dx,cy-dy,top-.065)])

# Only the elevation glimpsed through the gate, not an invented floor plan.
B="06 마당 끝 | 정문에서 보이는 낮은 배경 전면"
for cx,w,top in ((-3.25,4.26,2.48),(3.45,4.60,2.55),(.58,2.89,3.01)):
    front=19.55
    box(B,"회벽",cx,front+.41,top/2,w,.41,top)
    box(B,"벽돌기단",cx,front,.21,w+.25,.56,.42)
    for dx in (-w/2,w/2):
        post(B,cx+dx,front,.28,top,.21)
    glazing(B,cx,front,.46+top*.37,w*.72,top*.68,grid=True)
    box(B,"소나무 목재",cx,front,top-.10,w+.26,.28,.24)
    longitudinal_roof(B,cx,front+.70,top+.16,w+.66,2.72,.75,.18)

# Merge by architectural group and material so the texture-independent GLB stays light.
scene=bpy.context.scene
groups={}
for (section,mat),(verts,faces) in geo.items():
    if section not in groups:
        c=bpy.data.collections.new(section)
        scene.collection.children.link(c)
        groups[section]=c
    m=bpy.data.meshes.new(section+" | "+mat)
    m.from_pydata(verts,[],faces)
    m.update()
    o=bpy.data.objects.new(mat,m)
    groups[section].objects.link(o)
    o.data.materials.append(materials[mat])
    o.select_set(True)
    bpy.context.view_layer.objects.active=o
    # Weld seams and orient normals while retaining hard architectural edges.
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=.00005)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    o.select_set(False)

scene.world=bpy.data.worlds.new("경주 맑은 낮")
scene.world.use_nodes=True
world=scene.world.node_tree.nodes["Background"]
world.inputs["Color"].default_value=(.55,.69,.89,1)
world.inputs["Strength"].default_value=.48
bpy.ops.object.light_add(type="SUN",location=(-18,-26,42))
sun=bpy.context.object
sun.rotation_euler=(math.radians(28),math.radians(-26),math.radians(-19))
sun.data.energy=2.15
sun.data.angle=.12
bpy.ops.object.camera_add()
camera=bpy.context.object
scene.camera=camera
camera.data.lens=41
camera.data.clip_end=180
scene.render.engine="CYCLES"
scene.cycles.samples=48
scene.cycles.use_denoising=False
scene.view_settings.view_transform="AgX"
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=88
scene.render.resolution_x=1320
scene.render.resolution_y=810
def view(location,look,lens):
    camera.location=location
    camera.rotation_euler=(Vector(look)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.lens=lens
view((-6,-39,3.0),(.3,1.5,3.55),26)
scene["source"] = "2026-10-04 road photo, 2026 reference / measured survey not available"
scene["geometry_scope"] = "lobby exterior, opened roofed gate, two-storey facade, road forecourt"
bpy.ops.wm.save_as_mainfile(filepath=str(out/"hwangnamgwan.blend"),compress=True)
if opts.render:
    scene.render.resolution_y=620
    scene.render.filepath=str(out/"hwangnamgwan-street.jpg")
    bpy.ops.render.render(write_still=True)
    scene.render.resolution_y=810
    view((.32,-7.05,1.82),(.46,2.0,2.24),33)
    scene.render.filepath=str(out/"hwangnamgwan-gate.jpg")
    bpy.ops.render.render(write_still=True)

# In the city asset: local X runs south, +Y leads east, Z uses the existing city relief.
# 도시 GLB만 좌표를 변환한다. Blender 원본은 미터 단위로 유지한다.
grid=json.load(gzip.open(HERE/"data/gyeongju-scene.json.gz"))["grid"]
east,north=-126.0,200.7
col=(east-grid["x"])/grid["step"]
row=(north-grid["y"])/grid["step"]
i,j=int(col),int(row)
u,v=col-i,row-j
heights=grid["heights"]
a,b,c,d=heights[j][i],heights[j][i+1],heights[j+1][i],heights[j+1][i+1]
level=2*(a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v)
placement=Matrix.Translation((east/1000,north/1000,level/1000)) @ Matrix.Rotation(-math.pi/2,4,'Z') @ Matrix.Scale(.001,4)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type=="MESH":
        o.matrix_world=placement @ o.matrix_world
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/"hwangnamgwan-raw.glb"),export_format="GLB",use_selection=True)
print(json.dumps({"anchorXY":[east,north],"elevation":level/2,"groups":len(groups),"meshes":len(geo)+1},ensure_ascii=False))
