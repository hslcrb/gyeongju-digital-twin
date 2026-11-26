"""Rebuild eight mapped façades, with day and night verification renders in Gyeongju world coordinates; render source-free previews."""
import argparse
import gzip
import json
import math
import random
import sys
from pathlib import Path
from datetime import datetime, timezone

import bpy
from mathutils import Matrix, Vector

SOURCE_ROOT = Path(__file__).resolve().parent.parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("output", type=Path)
p.add_argument("--render", action="store_true")
p.add_argument("--places", type=Path)
p.add_argument("--font", type=Path, default=Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"))
p.add_argument("--only", help="Render just this model; export always includes all storefronts.")
p.add_argument("--new-renders", action="store_true", help="Render new sites and two updated legacy storefronts.")
p.add_argument("--night", action="store_true", help="Render two additional night street portraits.")
p.add_argument("--night-only", action="store_true", help="Only the night portraits when rendering.")
p.add_argument("--photo-sky", type=Path, default=SOURCE_ROOT/"assets/sky/hwangridan-day.jpg")
p.add_argument("--batang", type=Path, required=True, help="GowunBatang-Bold.ttf")
p.add_argument("--dodum", type=Path, required=True, help="GowunDodum-Regular.ttf")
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
    {"id":"olivee","name":"올리브 · 사정로57번길 7-6","osmWay":1483480080,
     "mapPoint":[35.8372103751,129.2090464569],"address":"사정로57번길 7-6",
     "facing":(0,1),"width":8.0,"wall":2.75,"style":"olive",
     "source":"https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7295&mnu_uid=2287",
     "photo":"https://kr.trip.com/moments/detail/gyeongju-431-119446416/",
     "position":"https://gyeongju.webforai.kr/places/ollibeu/",
     "detail":"공개 사진 재구성 · 연두색 골목 문, 밝은 회벽, 목제 통유리, 정원 · 배치 근사"},
    {"id":"no-words","name":"노워즈 · 태종로 744","osmWay":1479836716,
     "mapPoint":[35.8392661,129.209417],"address":"태종로 744",
     "facing":(0,1),"width":7.15,"wall":5.85,"style":"words",
     "source":"https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=22&mnu_uid=2287",
     "photo":"https://kr.trip.com/moments/detail/gyeongju-431-144822344/",
     "position":"https://82rg.com/nearby/restaurant/469700",
     "detail":"공개 사진 재구성 · 초록 출입구, 흰 사각 타일, 붉은 상단 간판, 2층 작은 가게 · 배치 근사"},
    {"id":"hwangnam-jutaek","name":"황남주택 · 포석로1050번길 45-8","osmWay":1481128700,
     "mapPoint":[35.8348088,129.2148407],"address":"포석로1050번길 45-8",
     "facing":(0,-1),"width":12.8,"wall":2.58,"style":"jutaek",
     "source":"https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=379&mnu_uid=4812",
     "photo":"https://www.coteacote.co.kr/INNERCIRCLE/?bmode=view&idx=6681657",
     "position":"https://findby.co.kr/details/38166-471304716228-st-652b3d988c641f9e389cc2e5",
     "detail":"공개 사진 재구성 · 흰 회벽에 검은 창호, 세로 상호, 자갈 마당과 야외 좌석 · 배치 근사"},
    {"id":"hwangnam-toad","name":"황남 두꺼비식당 · 포석로1050번길 16","osmWay":1481581496,
     "mapPoint":[35.834491289,129.2109158042],"address":"포석로1050번길 16",
     "facing":(0,1),"width":7.35,"wall":2.9,"style":"toad",
     "source":"https://www.gyeongju.go.kr/tour_bak/page.do?cmd=2&con_uid=7482&mnu_uid=2287",
     "photo":"https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=fe89168c-6d2f-44c1-8236-9e7ebbe070e0",
     "position":"https://gyeongju.webforai.kr/places/hwangnamdukkeobisikdang/",
     "detail":"공개 사진 재구성 · 붉은 전구 포털, 낮은 검은 기와, 대나무와 입간판 · 배치 근사"},

    {"id":"premium-dance-studio","name":"프리미엄댄스학원 · 중앙로29번길 4","osmWay":1479834501,
     "mapPoint":[35.8426486,129.2114958],"address":"중앙로29번길 4, 2층 (노동동 104-2)",
     "facing":(0,-1),"width":15.9,"wall":6.55,"style":"dance","approximate":True,
     "source":"https://www.youtube.com/channel/UCBatunD4YgAwzy8Xrd1ucOw",
     "position":"https://findby.co.kr/details/38154-471304716089-st-652b12fc8c641f9e388efc9e",
     "detail":"공식 채널 주소·2층 및 OSM 윤곽 확인 · 외관 사진 미확인, 창호·간판은 개념 표현"},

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
    outward=Vector(building.get("facing",(1 if building.get("eastFacing") else -1,0)))
    cross_hint=Vector((-outward.y,outward.x))
    def score(edge):
        a,b=edge;t=(b-a).normalized();mid=(a+b)*.5
        return (b-a).length*abs(t.dot(cross_hint))+2.5*outward.dot(mid-center)-abs(t.dot(outward))*(b-a).length
    edges=list(zip(ring,ring[1:]+ring[:1]))
    a,b=max(edges,key=score)
    across=(b-a).normalized()
    if across.dot(cross_hint)<0:across=-across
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
COLORS.update({
    "LimeDoor":((.49,.63,.33),.67),"GreenPaint":((.044,.31,.19),.56),
    "ButterWash":((.89,.785,.535),.89),"Paper":((.94,.92,.82),.85),
    "IvoryTile":((.86,.86,.78),.68),"TileGrout":((.53,.53,.47),.94),
    "PebbleDark":((.315,.28,.21),.95),"Gravel":((.53,.48,.39),.98),
    "PebbleLight":((.68,.605,.498),.97),"Sprig":((.24,.39,.109),.93),
    "Cinnabar":((.71,.029,.017),.55),"WarmBulb":((1.,.62,.195),.39),
    "PaperRed":((.81,.15,.085),.81),"Stucco":((.66,.64,.551),.88),
})
mats={}
for k,(color,rough) in COLORS.items():
    m=bpy.data.materials.new(k);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value=(*color,1);bs.inputs["Roughness"].default_value=rough
    if k.startswith("Reflect"):
        bs.inputs["Coat Weight"].default_value=.38
        bs.inputs["Metallic"].default_value=.16
    if k in {"Oak","WoodLight","Walnut","Beam","Plaster","ButterWash","Stucco","Paper","Tile","TileLight","TileDark","Concrete","Gravel","Cinnabar","GreenPaint","BlueTin","RedBrick","GreyBrick","Gold","Mustard","Chili"}:
        tree=m.node_tree
        coord=tree.nodes.new("ShaderNodeTexCoord")
        stretch=tree.nodes.new("ShaderNodeVectorMath");stretch.operation="MULTIPLY"
        wood=k in {"Oak","WoodLight","Walnut","Beam"}
        tree.links.new(coord.outputs["Object"],stretch.inputs[0])
        # Object coordinates are local metres for the authored mesh. The
        # unit conversion on the parent makes them kilometres in world space.
        stretch.inputs[1].default_value=(6.8,41,3.15) if wood else (30,30,30)
        noise=tree.nodes.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=1
        noise.inputs["Detail"].default_value=2.6
        tree.links.new(stretch.outputs["Vector"],noise.inputs["Vector"])
        ramp=tree.nodes.new("ShaderNodeValToRGB")
        paint=k in {"Gold","Mustard","Chili","Cinnabar","GreenPaint","BlueTin"}
        amplitude=.11 if paint else .24
        for element,factor in zip(ramp.color_ramp.elements,(1-amplitude,1+amplitude)):
            element.color=(*(min(1,c*factor) for c in color),1)
        tree.links.new(noise.outputs["Fac"],ramp.inputs["Fac"])
        tree.links.new(ramp.outputs["Color"],bs.inputs["Base Color"])
        bump=tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value=.14 if paint else .22
        bump.inputs["Distance"].default_value=.000012 if wood else .000009
        tree.links.new(noise.outputs["Fac"],bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"],bs.inputs["Normal"])
    if k=="WarmBulb":
        bs.inputs["Emission Color"].default_value=(1,.55,.13,1)
        bs.inputs["Emission Strength"].default_value=1.6
    mats[k]=m
fonts={"legacy":bpy.data.fonts.load(str(font_path)),
       "batang":bpy.data.fonts.load(str(args.batang.resolve())),
       "dodum":bpy.data.fonts.load(str(args.dodum.resolve()))}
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
def text_mesh(root,name,text,x,y,z,size,width,mat,fill=False,face="legacy"):
    curve=bpy.data.curves.new(name,"FONT");curve.font=fonts[face];curve.body=text;curve.resolution_u=12 if face=="legacy" else 5;curve.align_x="CENTER";curve.align_y="CENTER";curve.size=size;curve.extrude=.005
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

def glass_run(x0,x1,z0,z1,n,frame,reflect,front=0):
    w=x1-x0
    box("GlassBackground", "ReflectDark",(x0+x1)/2,.026+front,(z0+z1)/2,w,.055,z1-z0)
    for i in range(n):
        x=x0+(i+.5)*w/n
        box("Glass",reflect,x,-.013+front,(z0+z1)/2,w/n-.085,.028,z1-z0-.095)
        box("GlassHighlight","Steel",x,-.032+front,z1-.18,w/n-.094,.017,.027)
    for i in range(n+1):
        box("WindowMullions",frame,x0+w*i/n,-.048+front,(z0+z1)/2,.072,.093,z1-z0+.05)
    for z in (z0,z1):
        box("WindowRails",frame,(x0+x1)/2,-.053+front,z,w+.045,.10,.085)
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

def shell(ring,wall,finish="Plaster"):
    if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]+ring[:1]))<0:
        ring=list(reversed(ring))
    for a,b in zip(ring,ring[1:]+ring[:1]):
        poly("MappedExterior",finish,[(a[0],a[1],-.42),(b[0],b[1],-.42),(b[0],b[1],wall),(a[0],a[1],wall)])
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

def label(root,name,words,x,y,z,size,width,mat="Ivory",face="dodum"):
    return text_mesh(root,name,words,x,y,z,size,width,mat,face=face)

def mullions(w,a,b,frame="Oak",reflect="ReflectAmber",cols=3,front=0):
    glass_run(-w*a,w*a,b[0],b[1],cols,frame,reflect,front)
    for z in (b[0]+.28,b[1]-.24):
        box("WindowCrossbar",frame,0,-.123+front,z,2*w*a,.056,.047)

def hanok_roof(w,wall,depth,side_drop=.49):
    # Lower eave is inside the building's main span. Its curved ceramic channels
    # run to a shared ridge; the back is geometry, not a billboard.
    ridge=max(depth*.49,1.75)
    eave=wall+.07
    cap=eave+max(.85,min(1.35,depth*.22))
    roof_tiles(-w/2-.37,w/2+.37,-.49,ridge,eave,cap)
    roof_tiles(-w/2-.37,w/2+.37,depth+.27,ridge,eave-side_drop,cap)
    for side in (-1,1):
        x=side*(w/2+.35)
        poly("RoofGable","Beam",[(x,0,wall),(x,ridge,cap),(x,depth,eave-side_drop)])
    for i in range(max(1,int(w/.22))):
        x=-w/2+(i+.5)*.22
        box("RidgeCapping","TileLight",x,ridge,cap+.093,.21,.32,.16)
    for x in (-w/2-.24,w/2+.24):
        box("RaisedRidgeTip","TileDark",x,ridge,cap+.18,.40,.39,.23)

def postrow(w,wall):
    for x in (-w*.48,-w*.25,0,w*.25,w*.48):
        box("TimberPosts","Beam",x,-.080,wall/2,.13,.19,wall)
        box("GraniteFoot","Concrete",x,-.077,.12,.22,.28,.22)
    box("TimberLintel","Oak",0,-.077,wall-.21,w,.20,.18)
    box("StoneSill","Gravel",0,-.105,.24,w,.31,.27)
    for i in range(round(w/.36)):
        box("LowStoneCourses",rng.choice(("GreyBrick","GreyBrickLight","GreyBrickDark")),
            -w/2+(i+.5)*.36,-.305,.18,.35,.11,.25)

def stoneyard(w,depth=2.5):
    box("GravelCourtyard","Gravel",0,-depth/2,-.017,w,depth,.055)
    for _ in range(round(w*depth*18)):
        x=rng.uniform(-w*.48,w*.48);y=-rng.uniform(.1,depth-.07)
        a=rng.uniform(.022,.068)
        poly("GravelGrains",rng.choice(("PebbleDark","PebbleLight")),
             [(x-a,y,.014),(x,y-a*.54,.018),(x+a*.72,y,.016),(x,y+a*.59,.015)])

def planter(x,y,palette="Terra",bamboo=False):
    xy=[];n=10
    for i in range(n):
        a=i*math.tau/n;xy.append((math.cos(a),math.sin(a)))
    for j in range(n):
        a,b=xy[j-1],xy[j]
        poly("Planter",palette,[(x+.13*a[0],y+.13*a[1],.03),(x+.13*b[0],y+.13*b[1],.03),
            (x+.19*b[0],y+.19*b[1],.31),(x+.19*a[0],y+.19*a[1],.31)])
    poly("PotSoil","Ink",[(x+.175*a,y+.175*b,.308) for a,b in xy])
    for i in range(13 if bamboo else 10):
        a=rng.uniform(0,math.tau); length=rng.uniform(.35,.75) if bamboo else rng.uniform(.14,.31)
        dx,dy=math.cos(a),math.sin(a)
        poly("PlantLeaves",rng.choice(("Leaf","Sprig")),
              [(x,y,.31),(x+dx*length*.5-dy*.11,y+dy*length*.5+dx*.11,.46+length*.42),
               (x+dx*length,y+dy*length,.42+length),
               (x+dx*length*.5+dy*.08,y+dy*length*.5-dx*.08,.48+length*.32)])
        if bamboo:
            box("BambooStem","Leaf",x+dx*.10,y+dy*.10,.48,.025,.025,.88)

def bench(x,y,w=1.3):
    for j in range(4):
        box("BenchSlats","WoodLight",x,y-.18+j*.10,.48,w,.092,.063)
    for a in (-.38,.38):
        box("BenchLeg","Steel",x+w*a,y,.22,.071,.32,.46)

def menu_board(root,x,y,words):
    box("MenuBoard","Beam",x,y,.55,.45,.066,.64)
    box("MenuPaper","Paper",x,y-.040,.58,.38,.010,.53)
    for i in range(3):
        box("MenuDivider","Oak",x-.020,y-.048,.51-i*.087,.23,.005,.010)
    label(root,"MenuSign",words,x,y-.058,.73,.108,.34,"Ink")
    for off in (-.16,.16):
        box("MenuLeg","Oak",x+off,y,.21,.052,.10,.60)

def olive(root,w,d):
    stoneyard(w+.14,1.47)
    hanok_roof(w,2.75,d)
    postrow(w,2.75)
    box("CreamOverpanel","ButterWash",0,-.038,2.38,w,.078,.48)
    # The wooden framed lights and bench sit behind the smaller freestanding street gate.
    glass_run(-w*.438,-w*.10,.37,2.07,2,"Oak","ReflectAmber")
    glass_run(w*.02,w*.445,.20,2.15,3,"WoodLight","ReflectBlue")
    for x in (.14*w,.27*w):
        box("DoorPull","Anodised",x,-.112,1.174,.039,.12,.27)
    label(root,"StoreSign","Olivee",w*.18,-.154,2.38,.365,w*.33,"Beam","batang")
    gx=-w*.27
    box("GardenGate","LimeDoor",gx,-1.06,1.08,w*.29,.087,2.06)
    for i in range(9):
        box("GatePanelSeam","Sprig",gx-w*.134+i*w*.033,-1.11,1.09,.013,.013,2.01)
    for x in (gx-w*.151,gx+w*.151):
        box("GatePillar","Paper",x,-1.04,1.12,.20,.26,2.22)
    box("GateLintel","Paper",gx,-1.06,2.24,w*.33,.24,.15)
    label(root,"GardenGateSign","Olivee",gx,-1.124,1.59,.27,w*.19,"Beam","batang")
    box("AddressPlate","BlueTin",gx-w*.098,-1.122,.50,.28,.020,.13)
    label(root,"AddressSign","7-6",gx-w*.098,-1.142,.50,.10,.24)
    bench(w*.27,-.47,w*.22)
    for x,y in ((-.45*w,-.49),(.45*w,-.85),(.09*w,-1.15)):
        planter(x,y,"GreyBrickDark")

def words(root,w,d):
    # The café occupies a two-storey urban infill, not a generic hanok silhouette.
    box("Parapet","Concrete",0,-.026,5.88,w+.1,.28,.18)
    box("SecondFloorApron","Stucco",0,-.060,4.26,w,.16,2.62)
    mullions(w,.43,(3.25,5.23),"GreenPaint","ReflectBlue",4,-.17)
    box("ProjectingSill","Concrete",0,-.20,3.18,w+.08,.35,.118)
    box("TiledLowerWall","TileGrout",0,-.063,1.52,w,.13,2.86)
    for j in range(round(w/.195)):
        for k in range(13):
            x=-w/2+(j+.5)*.195;z=.22+k*.198
            if x>w*.476 or (-w*.32<x<w*.078 and z<2.39):continue
            box("GridTile","IvoryTile",x,-.144,z,.184,.025,.184)
    glass_run(-w*.31,w*.081,.14,2.40,2,"GreenPaint","ReflectBlue",-.17)
    box("EntryTransom","GreenPaint",-w*.114,-.36,2.10,w*.397,.154,.105)
    box("Handle","Gold",-w*.11,-.357,1.03,.026,.09,.28)
    box("ShopPanel","Cinnabar",-w*.115,-.208,2.72,w*.45,.12,.31)
    label(root,"StoreSign","NOWORDS",-w*.115,-.28,2.72,.248,w*.39,"Ivory")
    for i,l in enumerate(("COFFEE","DRINKS","WINE · BEER","2F")):
        label(root,"TileWallSign",l,.246*w,-.174,1.82-i*.27,.15,w*.245,"Ink")
    for i in range(3):
        box("EntryStep","Concrete",-w*.115,-.23-i*.10,.045-i*.012,w*.42,.24,.09-i*.024)
    menu_board(root,w*.416,-.46,"노워즈")

def jutaek(root,w,d):
    hanok_roof(w,2.58,d)
    postrow(w,2.58)
    stoneyard(w,2.12)
    for a,b,n in ((-.455,-.270,2),(-.221,-.027,2),(.020,.213,2),(.277,.462,2)):
        glass_run(a*w,b*w,.47,1.91,n,"Walnut","ReflectDark")
        box("WindowCrossbar","Walnut",(a+b)*w/2,-.119,1.17,(b-a)*w,.052,.043)
    sx=w*.30
    box("GateWallNamesheet","Paper",sx,-.14,2.05,.30,.043,.96)
    for i,c in enumerate("황남주택"):
        label(root,"VerticalStoreSign",c,sx,-.171,2.34-i*.187,.17,.22,"Ink","batang")
    bench(-w*.32,-.66,w*.19)
    for tx in (-w*.26,w*.15,w*.36):
        # Horizontal tops, not a vertical decoration.
        n=14
        for j in range(n):
            t=j*math.tau/n;u=(j+1)*math.tau/n
            poly("CourtyardTablet","WoodLight",[(tx,-1.45,.73),(tx+.36*math.cos(t),-1.45+.29*math.sin(t),.73),(tx+.36*math.cos(u),-1.45+.29*math.sin(u),.73)])
        box("TableStem","Steel",tx,-1.45,.36,.065,.065,.72)
        for dx in (-.51,.51):
            box("OutdoorChair","Steel",tx+dx,-1.45,.43,.36,.37,.057)
            box("ChairBack","Steel",tx+dx,-1.61,.66,.36,.066,.43)
            for leg in (-.126,.126):
                box("ChairLeg","Steel",tx+dx+leg,-1.45,.21,.034,.285,.42)
    box("RopeLine","PaperRed",w*.23,-2.04,.68,w*.45,.033,.028)
    for x in (.007*w,.235*w,.45*w):
        box("RopePost","Steel",x,-2.04,.38,.044,.044,.76)
    planter(-w*.44,-.74)
    planter(w*.451,-1.25,"GreyBrickDark")

def toad(root,w,d):
    hanok_roof(w,2.90,d)
    # Deep enough to read as a lit passage rather than a closed front door.
    x=-w*.105; span=w*.56; h=2.42; y=-.73
    a,b=x-span*.405,x+span*.405
    for u,v in ((-w*.50,a),(b,w*.50)):
        box("TimberWallBase","Oak",(u+v)/2,-.043,.81,v-u,.18,1.55)
        for i in range(round((v-u)/.25)):
            box("WoodSeams","Beam",u+(i+.5)*.25,-.14,.86,.018,.024,1.56)
        glass_run(u+.09,v-.09,.85,2.10,2,"Oak","ReflectAmber")
    box("PassageBack","ReflectDark",x,-.074,1.13,b-a,.11,2.25)
    box("PassageLitWindow","WarmPanel",x+.12,-.137,1.03,(b-a)*.53,.016,1.66)
    for i in range(3):
        box("PassageSlat","Oak",x+(-.27+i*.27)*(b-a)*.53,-.161,1.09,.037,.032,1.69)
    for side in (-1,1):
        box("PortalReveal","Beam",x+side*span*.417,-.394,1.06,.065,.62,2.12)
    box("StonePassageFloor","GreyBrick",x,-.39,.006,b-a,.71,.055)
    for i in range(4):
        box("StonePassagePaver","GreyBrickLight",x,-.675+i*.15,.042,b-a-.08,.146,.025)
    # Street-facing red entry frame: individual bulbs are emissive meshes.
    box("PortalHeader","Cinnabar",x,y,h+.21,span+.24,.235,.50)
    box("PortalLintel","Cinnabar",x,y,2.34,span,.26,.27)
    for side in (-1,1):
        xx=x+side*span*.47
        box("PortalPosts","Cinnabar",xx,y,1.23,.23,.25,2.44)
        for i in range(13):
            disc("MarqueeBulbs","WarmBulb",xx,y-.151,.16+i*.170,.031,.032,9)
    for z in (h+.036,h+.40):
        for i in range(17):
            disc("MarqueeBulbs","WarmBulb",x-span*.44+i*span*.055,y-.141,z,.031,.032,9)
    label(root,"StoreSign","황남 두꺼비",x,y-.143,h+.218,.335,span*.79,"Ivory","batang")
    menu_board(root,w*.392,-.86,"두꺼비")
    planter(-w*.448,-.61,"Terra",True)
    planter(w*.448,-.41,"GreyBrickDark",True)
    stoneyard(w,.99)


def dance(root,w,d):
    # Address-anchored study. With no confirmed street photograph this is
    # intentionally a sober infill, not a claim about the real facade/sign.
    box("SchematicCornice","Concrete",0,-.09,6.61,w+.14,.25,.18)
    box("SecondLevelBand","Anodised",0,-.075,4.64,w,.16,2.84)
    glass_run(-w*.461,w*.455,3.37,5.95,6,"Steel","ReflectBlue",-.18)
    for x in (-.48*w,.48*w):
        box("SidePier","Stucco",x,-.10,3.18,.29,.28,6.28)
    box("AcademyBand","Ink",0,-.225,5.48,w*.83,.17,.59)
    label(root,"StudioSign","PREMIUM DANCE STUDIO",0,-.321,5.56,.28,w*.77)
    label(root,"AcademySign","프리미엄댄스학원",0,-.321,5.29,.227,w*.60)
    glass_run(-w*.45,w*.27,.25,2.85,5,"Steel","ReflectDark")
    glass_run(w*.31,w*.467,.08,2.84,1,"Anodised","ReflectBlue")
    box("LevelSignPanel","BlueTin",w*.39,-.10,3.03,.37,.06,.18)
    label(root,"LevelSign","2F",w*.39,-.145,3.03,.14,.28)
    box("DoorSill","Concrete",w*.39,-.25,.052,w*.19,.47,.104)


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
    legacy={"jjondeugi":jjon,"bread":bread,"cafe":cafe}
    if q["style"] in legacy:
        shell(ring,q["wall"])
        legacy[q["style"]](root,w)
    else:
        finish={"olive":"ButterWash","words":"Stucco","jutaek":"Paper","toad":"Plaster","dance":"Stucco"}[q["style"]]
        shell(ring,q["wall"],finish)
        {"olive":olive,"words":words,"jutaek":jutaek,"toad":toad,"dance":dance}[q["style"]](root,w,max(v for u,v in ring))
    finish_meshes(root)
    matrix=Matrix(((across.x,inward.x,0,anchor.x),(across.y,inward.y,0,anchor.y),
                   (0,0,1,2*elevation),(0,0,0,1)))
    root.matrix_world=Matrix.Scale(ROOT_SCALE,4)@matrix
    latitude=35.832+anchor.y/111132
    longitude=129.211+anchor.x/(111320*math.cos(math.radians(35.832)))
    locations.append((q,root,{"id":q["id"],"name":q["name"],"group":"경주 도심 · 문화시설" if q.get("approximate") else "황리단길 · 상점 외관",
        "lon":round(longitude,10),"lat":round(latitude,10),"zoom":13,"detail":q["detail"],
        "source":q["source"],"osm":"https://www.openstreetmap.org/way/"+str(q["osmWay"]),
        "xy":[round(k,4) for k in anchor],"elevation":round(elevation,5),
        "mapPoint":q["mapPoint"],"address":q["address"],"modelNode":root.name,
        **({"photo":q["photo"]} if "photo" in q else {}),
        **({"positionSource":q["position"],"facadeFrame":[round(w,2),2.7 if q["style"] in {"words","dance"} else 1.88,round(max(7.9,min(12.6,w*1.05)),2)]} if "position" in q else {}),
        **({"approximate":True} if q.get("approximate") else {}),
        "frameDirection":[round(-inward.x,4),.15,round(inward.y+.12,4)],
        "cut":[round(v,7) for v in cut],**({"buildingNumber":q["buildingNumber"]} if "buildingNumber" in q else {})}))

if args.places:
    args.places.write_text(json.dumps([place for q,root,place in locations],ensure_ascii=False,indent=2)+"\n")
bpy.context.view_layer.update()
scene.world=bpy.data.worlds.new("Warm daylight");scene.world.use_nodes=True
bg=scene.world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value=(.55,.68,.86,1);bg.inputs["Strength"].default_value=.62
bpy.ops.object.light_add(type="SUN");sun=bpy.context.object
sun.rotation_euler=(math.radians(29),math.radians(-29),math.radians(-23));sun.data.energy=3.;sun.data.angle=.092
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
cam.data.clip_start=.00004;cam.data.clip_end=4
scene.render.engine="CYCLES";scene.cycles.samples=20;scene.cycles.use_denoising=False
scene.render.resolution_x=1280;scene.render.resolution_y=750
scene.render.image_settings.file_format="JPEG";scene.render.image_settings.quality=91
scene.view_settings.view_transform="AgX"
def frame(q,root):
    mat=root.matrix_world
    look=mat@Vector((0,-.25,{"words":2.85,"jutaek":1.98,"dance":3.27}.get(q["style"],1.80)))
    distance={"bread":16,"olive":14.0,"words":17.1,"jutaek":22.3,"toad":14.5,"dance":26.0}.get(q["style"],13.0)
    cam.location=mat@Vector((distance*.25,-distance,{"jutaek":5.25,"words":3.6,"dance":4.7}.get(q["style"],3.3)))
    cam.rotation_euler=(look-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=49
    sun.rotation_euler=(math.radians(29),math.radians(-31 if q.get("eastFacing") else 31),math.radians(-22))
def photo_world():
    tree=scene.world.node_tree
    tex=tree.nodes.new("ShaderNodeTexEnvironment")
    tex.image=bpy.data.images.load(str(args.photo_sky.resolve()))
    tex.image.pack()
    b=tree.nodes.new("ShaderNodeBackground")
    tree.links.new(tex.outputs["Color"],b.inputs["Color"])
    b.inputs["Strength"].default_value=.85
    switch=tree.nodes.new("ShaderNodeMixShader")
    paths=tree.nodes.new("ShaderNodeLightPath")
    tree.links.new(paths.outputs["Is Camera Ray"],switch.inputs[0])
    tree.links.new(bg.outputs["Background"],switch.inputs[1])
    tree.links.new(b.outputs["Background"],switch.inputs[2])
    tree.links.new(switch.outputs["Shader"],tree.nodes["World Output"].inputs["Surface"])
    return switch,b
sky_control=photo_world()
frame(locations[0][0],locations[0][1])
scene["purpose"]="Photo-derived exterior approximations with OSM footprints and address evidence"
scene["day_sky"]="Kloofendal 48d Partly Cloudy Pure Sky — Greg Zaal, Jarod Guest, Poly Haven CC0"
scene["night_sky"]="Approximate Gyeongju star directions from d3-celestial catalogue, 2026-11-26 22:00 KST"
bpy.ops.wm.save_as_mainfile(filepath=str(out/"hwangridan-streetfronts.blend"),compress=True)
def preview_stars(anchor):
    day=datetime(2026,11,26,13,tzinfo=timezone.utc).timestamp()/86400+2440587.5-2451545
    century=day/36525
    sidereal=(280.46061837+360.98564736629*day+.000387933*century**2-century**3/38710000+129.210)%360
    l=math.radians(35.837)
    catalogue=json.loads((SOURCE_ROOT/"src/street-stars.json").read_text())
    positions=[];faces=[];levels=[]
    for _,ra,dec,mag in catalogue:
        h,d=math.radians(sidereal-ra),math.radians(dec)
        direction=Vector((-math.cos(d)*math.sin(h),math.cos(l)*math.sin(d)-math.sin(l)*math.cos(d)*math.cos(h),
            math.sin(l)*math.sin(d)+math.cos(l)*math.cos(d)*math.cos(h)))
        if direction.z<.053:continue
        x=direction.cross(Vector((0,0,1))).normalized();y=direction.cross(x).normalized()
        radius=.00030+.00082*(1-min(1,(mag+1.46)/7.2))**1.7
        center=anchor+direction*.80
        n=len(positions)
        positions.extend(center+radius*(math.cos(i*math.tau/8)*x+math.sin(i*math.tau/8)*y) for i in range(8))
        faces.append(tuple(range(n,n+8)));levels.append(0 if mag>2.1 else 1)
    mesh=bpy.data.meshes.new("CatalogueStars");mesh.from_pydata(positions,[],faces)
    ob=bpy.data.objects.new("RenderOnly | catalogued sky",mesh);scene.collection.objects.link(ob)
    for name,power in (("Stars faint",.55),("Stars bright",1.65)):
        material=bpy.data.materials.get(name) or bpy.data.materials.new(name);material.use_nodes=True
        tree=material.node_tree;tree.nodes.clear()
        e=tree.nodes.new("ShaderNodeEmission");e.inputs[0].default_value=(.71,.80,1,1);e.inputs[1].default_value=power
        lp=tree.nodes.new("ShaderNodeLightPath");s=tree.nodes.new("ShaderNodeMixShader")
        tr=tree.nodes.new("ShaderNodeBsdfTransparent");o=tree.nodes.new("ShaderNodeOutputMaterial")
        tree.links.new(lp.outputs["Is Camera Ray"],s.inputs[0]);tree.links.new(tr.outputs[0],s.inputs[1])
        tree.links.new(e.outputs[0],s.inputs[2]);tree.links.new(s.outputs[0],o.inputs["Surface"])
        mesh.materials.append(material)
    for polygon,level in zip(mesh.polygons,levels):polygon.material_index=level
    return ob

def preview_lamp(root,position,target,power,color,radius):
    data=bpy.data.lights.new("RenderOnly local light","AREA");data.energy=power;data.color=color;data.size=radius
    ob=bpy.data.objects.new(data.name,data);scene.collection.objects.link(ob)
    ob.location=root.matrix_world@Vector(position)
    ob.rotation_euler=((root.matrix_world@Vector(target))-ob.location).to_track_quat("-Z","Y").to_euler()
    return ob

def render_night(q,root):
    sun.hide_render=True
    tree=scene.world.node_tree
    bg.inputs["Color"].default_value=(.17,.25,.45,1);bg.inputs["Strength"].default_value=.13
    photoslot=sky_control[0].inputs[2]
    tree.links.remove(photoslot.links[0])
    tint=tree.nodes.new("ShaderNodeBackground");tint.inputs[0].default_value=(.019,.031,.061,1);tint.inputs[1].default_value=.52
    tree.links.new(tint.outputs[0],photoslot)
    data=[
       preview_lamp(root,(-.9,-1.06,2.55),(-.2,-2.45,.13),.00018,(1,.68,.37),.00062),
       preview_lamp(root,(3.3,-4.6,3.06),(.2,-.05,1.56),.00036,(1,.66,.36),.00130),
       preview_lamp(root,(-4.0,-3.1,4.0),(0,-.1,1.50),.00013,(.48,.64,1),.00190),
       preview_stars(root.matrix_world.translation),
    ]
    look=root.matrix_world@Vector((0,-.23,2.62))
    dist=17.5 if q["style"]=="toad" else 21
    cam.location=root.matrix_world@Vector((dist*.16,-dist,1.76))
    cam.rotation_euler=(look-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=41
    scene.cycles.samples=32
    scene.render.filepath=str(out/(q["id"]+"-night.jpg"))
    bpy.ops.render.render(write_still=True)
    scene.cycles.samples=20
    for ob in data:bpy.data.objects.remove(ob,do_unlink=True)
    tree.links.remove(photoslot.links[0]);tree.links.new(sky_control[1].outputs[0],photoslot)
    tree.nodes.remove(tint);sun.hide_render=False
    bg.inputs["Color"].default_value=(.55,.68,.86,1);bg.inputs["Strength"].default_value=.62
if args.render:
    for q,root,place in locations:
        if args.only and q["id"]!=args.only or args.new_renders and q["style"]=="cafe":continue
        if args.night_only and q["style"] not in {"toad","jutaek"}:continue
        for _,other,_ in locations:
            for mesh in other.children:mesh.hide_render=other!=root
        frame(q,root)
        # Site-neutral, render-only ground card. Not in Blender source or GLB.
        bpy.ops.mesh.primitive_plane_add(size=24)
        preview_floor=bpy.context.object;preview_floor.name="RenderOnly | pavement"
        preview_floor.parent=root;preview_floor.location=(0,-3.5,-.091)
        preview_floor.data.materials.append(mats["Concrete"])
        preview_floor.scale=(1.4,1.4,1.4)
        scene.render.filepath=str(out/(q["id"]+".jpg"))
        if not args.night_only:bpy.ops.render.render(write_still=True)
        if (args.night or args.night_only) and q["style"] in {"toad","jutaek"}:render_night(q,root)
        bpy.data.objects.remove(preview_floor,do_unlink=True)
    for _,root,_ in locations:
        for mesh in root.children:mesh.hide_render=False
# Keep Blend's node materials intact in the saved project. glTF gets their
# PBR base colors; the viewer supplies its own texture detail without bitmaps.
for m in mats.values():
    tree=m.node_tree
    shader=tree.nodes["Principled BSDF"]
    for name in ("Base Color","Normal"):
        for link in list(shader.inputs[name].links):tree.links.remove(link)
bpy.ops.object.select_all(action="DESELECT")
for q,root,place in locations:
    root.select_set(True)
    for ob in root.children:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/"hwangridan-streetfronts-raw.glb"),export_format="GLB",use_selection=True)

