"""Rebuild three evidence-backed façades in Gyeongju world coordinates; render source-free previews."""
import argparse
import gzip
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

SOURCE_ROOT = Path(__file__).resolve().parent.parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("output", type=Path)
p.add_argument("--render", action="store_true")
p.add_argument("--places", type=Path)
p.add_argument("--font", type=Path, default=Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"))
p.add_argument("--only", choices=("hwangnam-jjondeugi", "gyeongju-sipwonppang", "gabae-hyangju"))
args = p.parse_args(sys.argv[sys.argv.index("--")+1:])
out=args.output.resolve();out.mkdir(parents=True, exist_ok=True)
font_path=args.font
if not font_path.is_file():
    p.error("Install Noto Sans CJK Bold or specify its path using --font.")
osm=json.load(gzip.open(SOURCE_ROOT/"data/city-detail.json.gz"))
grid=json.load(gzip.open(SOURCE_ROOT/"data/gyeongju-scene.json.gz"))["grid"]
ways={i: points for i,points,tags in osm["ways"] if "building" in tags}
ROOT_SCALE=.001
evidence=[
    {"id":"hwangnam-jjondeugi","name":"황남쫀드기 · 포석로 1078","osmWay":1480931697,
     "mapPoint":[35.8372026,129.2098217],"address":"포석로 1078 (황남동 283-2)",
     "buildingNumber":"4713011000102830002009809",
     "eastFacing":False,"width":7.10,"wall":3.08,"style":"jjondeugi",
     "source":"https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=a8264a27-3b43-4d3a-9f9b-d1312b293148",
     "detail":"한국관광공사 외관 사진 기반 · 목제 창호, 청회색 처마, 붉은 하부"},
    {"id":"gyeongju-sipwonppang","name":"경주 황금십원빵 · 포석로 1083","osmWay":1480372693,
     "mapPoint":[35.83772912128946,129.20958434423258],"address":"포석로 1083 (황남동 278-1)",
     "buildingNumber":"4713011000102780001009702",
     "eastFacing":True,"width":9.0,"wall":3.25,"style":"bread",
     "source":"https://www.diningcode.com/profile.php?rid=6gSqby0EyG05",
     "detail":"포석로 1083 외관 사진 및 공개 주소 데이터 · 노란 간판과 목재 박공"},
    {"id":"gabae-hyangju","name":"가배향주 · 포석로 1063","osmWay":1483599815,
     "mapPoint":[35.8360202365618,129.209468698177],"address":"포석로 1063 (황남동 303-9)",
     "eastFacing":True,"width":6.75,"wall":3.25,"style":"cafe",
     "source":"https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=6866&mnu_uid=2287",
     "detail":"경주시 관광자료 기반 · 벽돌과 넓은 유리창"},
]

def relief(east,north):
    col=(east-grid["x"])/grid["step"];row=(north-grid["y"])/grid["step"]
    i,j=math.floor(col),math.floor(row);u,v=col-i,row-j
    h=grid["heights"];a,b,c,d=h[j][i],h[j][i+1],h[j+1][i],h[j+1][i+1]
    return a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v

def project(point):
    lat,lon=point
    return Vector(((lon-129.211)*111320*math.cos(math.radians(35.832)),(lat-35.832)*111132))

def basis(building):
    ring=[Vector(xy) for xy in ways[building["osmWay"]][:-1]]
    center=sum(ring,Vector((0,0)))/len(ring)
    direction=1 if building["eastFacing"] else -1
    outward=Vector((direction,0))
    def score(edge):
        a,b=edge;t=(b-a).normalized();mid=(a+b)*.5
        return (b-a).length*abs(t.y)+2.5*outward.dot(mid-center)-1.0*abs(t.x)*(b-a).length
    edges=list(zip(ring,ring[1:]+ring[:1]))
    a,b=max(edges,key=score)
    across=(b-a).normalized()
    if across.y*direction<0:across=-across
    inward=Vector((-across.y,across.x))
    midpoint=(a+b)*.5
    record=project(building["mapPoint"])
    # Address locators may be front-door points rather than footprint centroids.
    # Keep a street-facing section inside the same OSM edge, not a marker floating on the road.
    length=(b-a).length
    width=min(building["width"],length-.34)
    along=max(-(length-width)/2+.04,min((length-width)/2-.04,(record-midpoint).dot(across)))
    anchor=midpoint+across*along
    local=[((q-anchor).dot(across),(q-anchor).dot(inward)) for q in ring]
    elevation=relief(*anchor)
    margin=.30
    cut=[(min(q.x for q in ring)-margin)*ROOT_SCALE,(-max(q.y for q in ring)-margin)*ROOT_SCALE,
         (max(q.x for q in ring)+margin)*ROOT_SCALE,(-min(q.y for q in ring)+margin)*ROOT_SCALE]
    return ring,anchor,across,inward,local,width,elevation,cut

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
COLORS={
    "Plaster":((.79,.73,.55),.79),"Oak":((.25,.125,.059),.75),"Beam":((.125,.046,.027),.73),
    "Walnut":((.096,.052,.033),.82),"WoodLight":((.43,.21,.092),.67),"CutEnd":((.68,.55,.37),.81),
    "BlueTin":((.204,.31,.46),.66),"Tile":((.040,.069,.112),.55),"TileLight":((.055,.104,.17),.55),
    "TileDark":((.023,.041,.069),.67),"Mastic":((.14,.16,.15),.8),"Steel":((.11,.13,.14),.44),
    "Chili":((.73,.034,.035),.66),"Salmon":((.99,.25,.22),.73),"Ivory":((.96,.91,.76),.59),
    "Ink":((.030,.028,.025),.87),"Gold":((.91,.469,.024),.67),"Mustard":((.74,.39,.018),.65),
    "Coin":((.54,.29,.063),.42),"Blond":((.71,.461,.205),.71),"Terra":((.284,.08,.045),.87),
    "RedBrick":((.42,.16,.106),.91),"RedBrickDark":((.33,.115,.064),.89),
    "RedBrickLight":((.514,.22,.142),.88),"Concrete":((.29,.28,.25),.94),"Leaf":((.12,.29,.084),.87),
    "ReflectBlue":((.15,.258,.29),.26),"ReflectAmber":((.22,.157,.085),.26),
    "ReflectDark":((.054,.076,.072),.36),"WarmPanel":((.91,.72,.44),.49),
    "GreyBrick":((.48,.455,.368),.91),"GreyBrickLight":((.58,.552,.444),.90),
    "GreyBrickDark":((.36,.343,.28),.92),"Anodised":((.45,.48,.465),.57),
}
mats={}
for k,(color,rough) in COLORS.items():
    m=bpy.data.materials.new(k);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value=(*color,1);bs.inputs["Roughness"].default_value=rough
    if k.startswith("Reflect"):
        bs.inputs["Coat Weight"].default_value=.38
        bs.inputs["Metallic"].default_value=.16
    mats[k]=m
font=bpy.data.fonts.load(str(font_path))
rng=random.Random(10831078)
current={}

def poly(part,mat,coords):
    verts,faces=current.setdefault((part,mat),([],[]))
    faces.append(tuple(range(len(verts),len(verts)+len(coords))))
    verts.extend(coords)
def box(part,mat,x,y,z,w,d,h):
    v=[(x+w*i/2,y+d*j/2,z+h*k/2) for i,j,k in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
    for f in ((3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
        poly(part,mat,[v[i] for i in f])
def disc(part,mat,x,y,z,r,thickness,n=24):
    front=[(x+r*math.cos(i*math.tau/n),y-thickness/2,z+r*math.sin(i*math.tau/n)) for i in range(n)]
    back=[(a,y+thickness/2,c) for a,b,c in front]
    poly(part,mat,front)
    poly(part,mat,list(reversed(back)))
    for i in range(n):
        j=(i+1)%n;poly(part,mat,[front[j],front[i],back[i],back[j]])
def text_mesh(root,name,text,x,y,z,size,width,mat,fill=False):
    curve=bpy.data.curves.new(name,"FONT");curve.font=font;curve.body=text;curve.align_x="CENTER";curve.align_y="CENTER";curve.size=size;curve.extrude=.005
    ob=bpy.data.objects.new(name,curve);scene.collection.objects.link(ob)
    ob.location=(x,y,z);ob.rotation_euler.x=math.pi/2
    curve.materials.append(mats[mat])
    bpy.context.view_layer.update()
    if fill or ob.dimensions.x>width:
        ob.scale.x=width/ob.dimensions.x
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.convert(target="MESH");ob.parent=root
    return ob

def glass_run(x0,x1,z0,z1,n,frame,reflect):
    w=x1-x0
    box("GlassBackground", "ReflectDark",(x0+x1)/2,.026,(z0+z1)/2,w,.055,z1-z0)
    for i in range(n):
        x=x0+(i+.5)*w/n
        box("Glass",reflect,x,-.013,(z0+z1)/2,w/n-.085,.028,z1-z0-.095)
        box("GlassHighlight","Steel",x,-.032,z1-.18,w/n-.094,.017,.027)
    for i in range(n+1):
        box("WindowMullions",frame,x0+w*i/n,-.048,(z0+z1)/2,.072,.093,z1-z0+.05)
    for z in (z0,z1):
        box("WindowRails",frame,(x0+x1)/2,-.053,z,w+.045,.10,.085)
def roof_tiles(x0,x1,y0,y1,z0,z1):
    # Longitudinal rounded roof channels with regular courses and open eaves.
    run=x1-x0;count=round(run/.235);step=run/count
    def pt(xi,j,l):
        theta=math.pi*l/5
        t=j/4
        return (x0+(xi+.5)*step+.105*math.cos(theta),y0+(y1-y0)*t,z0+(z1-z0)*t+.115*math.sin(theta)+.06*t*t)
    for i in range(count):
        for j in range(4):
            for l in range(5):
                poly("TileChannels",rng.choice(("Tile","Tile","TileLight","TileDark")),[pt(i,j,l+1),pt(i,j,l),pt(i,j+1,l),pt(i,j+1,l+1)])
        disc("RafterEnds","CutEnd",x0+(i+.5)*step,y0+.045,z0-.128,.046,.07,10)
    box("EaveBeam","Beam",(x0+x1)/2,y0+.065,z0-.165,run,.19,.18)
    poly("RoofUnderlay","TileDark",[(x0,y0,z0-.022),(x1,y0,z0-.022),(x1,y1,z1-.022),(x0,y1,z1-.022)])

def bricks(part,x0,x1,z0,z1,y=0):
    if x1<=x0:return
    box(part,"Mastic",(x0+x1)/2,y+.037,(z0+z1)/2,x1-x0,.09,z1-z0)
    for k in range(int((z1-z0)/.089)):
        for j in range(-1,math.ceil((x1-x0)/.202)+1):
            a=max(x0,x0+j*.202+(k%2)*.101+.003)
            b=min(x1,x0+(j+1)*.202+(k%2)*.101-.003)
            if b>a+.008:box(part,rng.choice(("GreyBrick","GreyBrick","GreyBrick","GreyBrickDark","GreyBrickLight")),(a+b)/2,y-.014,z0+(k+.5)*.089,b-a,.029,.083)

def shell(ring,wall):
    if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]+ring[:1]))<0:
        ring=list(reversed(ring))
    for a,b in zip(ring,ring[1:]+ring[:1]):
        poly("MappedExterior","Plaster",[(a[0],a[1],-.42),(b[0],b[1],-.42),(b[0],b[1],wall),(a[0],a[1],wall)])
    poly("MappedRoof","TileDark",[(a[0],a[1],wall) for a in ring])
    poly("Base","Concrete",[(a[0],a[1],-.025) for a in reversed(ring)])
def jjon(root,w):
    box("Frieze","Plaster",0,-.037,2.76,w,.13,.48)
    box("Cladding","BlueTin",0,.195,3.10,w+.15,.45,.39)
    box("Threshold","Concrete",0,-.18,.066,w+.13,.38,.13)
    box("Infill","Walnut",-w*.366,-.055,1.30,w*.236,.095,2.30)
    for i in range(9):
        box("BoardSeams","Beam",-w*.478+i*w*.027,-.109,1.3,.018,.019,2.28)
    for x in (-w*.49,-w*.239,-w*.006,w*.487):
        box("Post","Oak",x,-.095,1.37,.10,.17,2.55)
    glass_run(-w*.231,-w*.014,.90,2.48,3,"Oak","ReflectAmber")
    glass_run(w*.049,w*.477,.87,2.48,4,"Oak","ReflectDark")
    for u,l in ((-w*.23,-w*.012),(w*.05,w*.48)):
        box("Counter","Oak",(u+l)/2,-.125,.85,l-u+.04,.20,.10)
        box("LowerPanel","Chili",(u+l)/2,-.081,.465,l-u,.13,.67)
        for i in range(1,10):
            box("PanelPrint","Salmon",u+(l-u)*i/10,-.151,.465,.027,.012,.63)
    box("SignBacking","Steel",w*.255,-.070,2.73,w*.47,.105,.36)
    text_mesh(root,"StoreSign","황남쫀드기",w*.262,-.145,2.73,.67,w*.425,"Ivory",True)
    poly("Icon","Chili",[(.37,-.13,2.62),(.66,-.13,2.62),(.72,-.13,2.83),(.31,-.13,2.83)])
    disc("SideSign","Chili",w*.493,-.18,2.25,.22,.08)
    text_mesh(root,"SideSignPrint","쫀",w*.493,-.231,2.25,.41,.30,"Ivory")
    roof_tiles(-w*.52,w*.52,-.55,.31,3.105,3.32)

def bread(root,w):
    # Two apparent bays and a coin-shaped badge; do not reconstruct the currency graphic.
    box("Threshold","Concrete",0,-.22,.056,w+.1,.46,.112)
    box("GoldenFrieze","Gold",0,-.043,2.805,w,.18,.681)
    box("FriezeLip","Mustard",0,-.168,2.442,w,.211,.084)
    ww=w*.265
    for x in (-w*.254,w*.254):
        glass_run(x-ww*.86,x+ww*.86,.38,2.38,3,"WoodLight","ReflectAmber")
        box("Counter","Blond",x,-.11,.856,ww*1.65,.16,.104)
        box("BasePanel","Oak",x,-.07,.479,ww*1.64,.12,.652)
        box("MenuSlab","WarmPanel",x,-.081,2.119,ww*1.60,.113,.306)
    for x in (-w*.487,0,w*.487):
        box("GoldenPosts","Gold",x,-.11,1.22,.22,.20,2.44)
    for i in range(2):
        disc("TenCoin","Coin",0,-.231,1.07+.76*i,.26,.036)
        text_mesh(root,f"CoinSign{i}","10",0,-.256,1.07+.76*i,.43,.29,"Gold")
    text_mesh(root,"NameSignOutline","경주 황금십원빵",-w*.063,-.157,2.86,1.05,w*.71,"Ivory",True)
    text_mesh(root,"StoreSign","경주 황금십원빵",-w*.063,-.184,2.86,.97,w*.675,"Walnut",True)
    text_mesh(root,"BranchSign","본점",w*.405,-.179,2.862,.79,w*.145,"Chili",True)
    poly("GableBackground","Oak",[(-w*.52,.097,3.06),(w*.52,.097,3.06),(0,.097,4.03)])
    for side in (-1,1):
        poly("GableRoof","TileDark",[(0,-.35,4.045),(side*w*.52,-.35,3.065),(side*w*.52,2,3.065),(0,2,4.045)])
    for i in range(21):
        x=-w*.449+i*w*.9/21
        top=3.01+.99*(1-abs(x)/(w*.48))
        if top>3.19:
            box("GableBoards",rng.choice(("Oak","WoodLight","Beam")),x,.072,(3.13+top)/2,w*.043,.12,top-3.13)
    for side in (-1,1):
        for i in range(29):
            x=side*i*w*.018;z=4.026-i*.034
            box("GableTileEdge",rng.choice(("Tile","TileLight")),x,-.076,z,.18,.57,.086)
    disc("GableCoin","Gold",w*.225,-.188,3.284,.295,.058)
    text_mesh(root,"GableCoinSign","10",w*.225,-.227,3.284,.49,.35,"Walnut")

def cafe(root,w):
    # Official street-facing gallery photo: grey scored brick, aluminium rails,
    # offset door, full-height right glazing and a small blue number plaque.
    for a,b in ((-w/2,-w*.454),(-w*.036,w*.040),(w*.459,w/2)):
        bricks("BrickPier",a,b,.13,3.205,-.055)
    bricks("BrickLintel",-w/2,w/2,2.70,3.266,-.055)
    for x in (-w*.48,w*.48):
        box("EndFrame","Anodised",x,-.11,1.536,.075,.125,2.43)
    glass_run(-w*.452,-w*.267,.228,2.644,1,"Anodised","ReflectAmber")
    glass_run(-w*.262,-w*.163,.228,2.644,1,"Anodised","ReflectDark")
    glass_run(-w*.160,-w*.045,.228,2.644,1,"Anodised","ReflectDark")
    glass_run(w*.049,w*.454,.236,2.66,2,"Anodised","ReflectBlue")
    for a,b in ((-w*.452,-w*.045),(w*.049,w*.454)):
        box("Transom","Anodised",(a+b)/2,-.074,2.425,b-a,.118,.062)
    box("HouseNumberSign","BlueTin",w*.006,-.145,1.968,.262,.085,.164)
    text_mesh(root,"HouseNumberSignText","1063",w*.006,-.197,1.97,.18,.22,"Ivory")
    box("MiniSign","Oak",w*.046,-.224,.958,.40,.060,.22)
    text_mesh(root,"StoreSign","가배향주",w*.046,-.275,.958,.172,.325,"Ivory")
    box("Cap","Concrete",0,-.014,3.304,w+.10,.285,.13)
    box("Threshold","Concrete",0,-.19,.048,w+.13,.37,.096)

def finish_meshes(root):
    for (name,mat),(v,faces) in current.items():
        me=bpy.data.meshes.new(name+"_"+mat);me.from_pydata(v,[],faces);me.update()
        ob=bpy.data.objects.new(name+"_"+mat,me);scene.collection.objects.link(ob);me.materials.append(mats[mat]);ob.parent=root
    current.clear()

locations=[]
for q in evidence:
    _,anchor,across,inward,ring,w,elevation,cut=basis(q)
    root=bpy.data.objects.new("shop_"+q["id"],None);scene.collection.objects.link(root)
    root["address"]=q["address"];root["osm_way"]=q["osmWay"];root["evidence"]=q["detail"]
    shell(ring,q["wall"])
    {"jjondeugi":jjon,"bread":bread,"cafe":cafe}[q["style"]](root,w)
    finish_meshes(root)
    matrix=Matrix(((across.x,inward.x,0,anchor.x),(across.y,inward.y,0,anchor.y),
                   (0,0,1,2*elevation),(0,0,0,1)))
    root.matrix_world=Matrix.Scale(ROOT_SCALE,4)@matrix
    latitude=35.832+anchor.y/111132
    longitude=129.211+anchor.x/(111320*math.cos(math.radians(35.832)))
    locations.append((q,root,{"id":q["id"],"name":q["name"],"group":"황리단길 · 상점 외관",
        "lon":round(longitude,10),"lat":round(latitude,10),"zoom":13,"detail":q["detail"],
        "source":q["source"],"osm":"https://www.openstreetmap.org/way/"+str(q["osmWay"]),
        "xy":[round(k,4) for k in anchor],"elevation":round(elevation,5),
        "mapPoint":q["mapPoint"],"address":q["address"],"modelNode":root.name,
        "frameDirection":[round(-inward.x,4),.15,round(inward.y+.12,4)],
        "cut":[round(v,7) for v in cut],**({"buildingNumber":q["buildingNumber"]} if "buildingNumber" in q else {})}))

if args.places:
    args.places.write_text(json.dumps([place for q,root,place in locations],ensure_ascii=False,indent=2)+"\n")
bpy.context.view_layer.update()
scene.world=bpy.data.worlds.new("Warm daylight");scene.world.use_nodes=True
bg=scene.world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value=(.55,.68,.86,1);bg.inputs["Strength"].default_value=.62
bpy.ops.object.light_add(type="SUN");sun=bpy.context.object
sun.rotation_euler=(math.radians(29),math.radians(-29),math.radians(-23));sun.data.energy=3.;sun.data.angle=.16
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
cam.data.clip_start=.00004;cam.data.clip_end=4
scene.render.engine="CYCLES";scene.cycles.samples=20;scene.cycles.use_denoising=False
scene.render.resolution_x=1280;scene.render.resolution_y=750
scene.render.image_settings.file_format="JPEG";scene.render.image_settings.quality=91
scene.view_settings.view_transform="AgX"
def frame(q,root):
    mat=root.matrix_world
    look=mat@Vector((0,-.08,1.80))
    distance=16 if q["style"]=="bread" else 13.0
    cam.location=mat@Vector((distance*.19,-distance,3.1))
    cam.rotation_euler=(look-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=49
    sun.rotation_euler=(math.radians(29),math.radians(-31 if q["eastFacing"] else 31),math.radians(-22))
frame(locations[0][0],locations[0][1])
scene["purpose"]="Photo-derived exterior approximations with OSM footprints and address evidence"
bpy.ops.wm.save_as_mainfile(filepath=str(out/"hwangridan-streetfronts.blend"),compress=True)
if args.render:
    for q,root,place in locations:
        if args.only and q["id"]!=args.only:continue
        frame(q,root)
        # Site-neutral, render-only ground card. Not in Blender source or GLB.
        bpy.ops.mesh.primitive_plane_add(size=24)
        preview_floor=bpy.context.object;preview_floor.name="RenderOnly | pavement"
        preview_floor.parent=root;preview_floor.location=(0,-3.5,-.091)
        preview_floor.data.materials.append(mats["Concrete"])
        scene.render.filepath=str(out/(q["id"]+".jpg"))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(preview_floor,do_unlink=True)
bpy.ops.object.select_all(action="DESELECT")
for q,root,place in locations:
    root.select_set(True)
    for ob in root.children:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/"hwangridan-streetfronts-raw.glb"),export_format="GLB",use_selection=True)
