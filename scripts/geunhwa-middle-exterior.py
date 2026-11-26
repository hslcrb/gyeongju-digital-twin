"""Geunhwa Girls' Middle School, visual reconstruction of the documented exterior only."""
import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
parser.add_argument("--render", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = random.Random(191462)
palette = {
    "BrickWarm": ((.258, .107, .064), .91),
    "BrickDark": ((.199, .074, .044), .90),
    "BrickLight": ((.304, .134, .082), .88),
    "Mortar": ((.17, .129, .107), .99),
    "WarmIvory": ((.73, .684, .565), .84),
    "CreamShadow": ((.55, .501, .398), .94),
    "RoofCap": ((.32, .306, .287), .77),
    "Sill": ((.49, .464, .415), .75),
    "Frame": ((.306, .359, .374), .46),
    "GlassGrey": ((.19, .291, .344), .29),
    "GlassBlue": ((.116, .224, .295), .28),
    "GlassSky": ((.25, .348, .397), .39),
    "GlassTeal": ((.104, .277, .282), .25),
    "GlassDeep": ((.058, .177, .189), .27),
    "EntryFrame": ((.068, .124, .174), .53),
    "Dial": ((.80, .772, .658), .51),
    "Hand": ((.092, .094, .083), .80),
    "ExteriorChevronIvory": ((.66, .665, .625), .67),
    "Foreground": ((.37, .309, .199), .98),
    "Terrace": ((.28, .253, .223), .98),
    "StoneWarm": ((.33, .30, .27), .96),
    "StoneShade": ((.24, .22, .20), .98),
    "Mulch": ((.21, .165, .112), .98),
    "FoliageShade": ((.062, .081, .030), .94),
    "FoliageWarm": ((.117, .127, .050), .93),
}
materials = {}
for key, (color, rough) in palette.items():
    material = bpy.data.materials.new(key)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    bsdf = material.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if key.startswith("Glass"):
        bsdf.inputs["Coat Weight"].default_value = .28
    materials[key] = material

# 동일 재질·건축 부재를 묶어 웹의 그리기 비용을 제한한다.
# Batch by architectural feature and material, without flattening the window recesses.
batches = {}
def face(group, material, coords):
    vertices, faces = batches.setdefault((group, material), ([], []))
    faces.append(tuple(range(len(vertices), len(vertices) + len(coords))))
    vertices.extend(coords)

def box(group, material, x, y, z, w, d, h):
    pts = [(x + sx*w/2, y + sy*d/2, z + sz*h/2) for sx,sy,sz in
           ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
    for indices in ((3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
        face(group, material, [pts[i] for i in indices])

def beam(group, material, start, end, width):
    a,b = Vector(start),Vector(end)
    along=(b-a).normalized()
    u=along.cross(Vector((0,1,0)))
    if u.length<.01:
        u=along.cross(Vector((1,0,0)))
    u.normalize()
    v=along.cross(u)
    corners=[tuple(p+width/2*(i*u+j*v)) for p in (a,b) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for indices in ((3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
        face(group,material,[corners[i] for i in indices])

def block(group, x, y, w, h, base=1.0):
    box(group,"Mortar",x,y,base+h/2,w,.40,h)
    # A few large patches per surface avoid moiré at city-view distances.
    for k in range(int(h/.44)):
        offset=.48*(k%2)
        for i in range(-1, math.ceil(w/.97)+1):
            a=max(-w/2,-w/2+i*.97+offset+.017)
            b=min(w/2,-w/2+(i+1)*.97+offset-.017)
            if b-a>.10:
                mat=rng.choices(("BrickWarm","BrickDark","BrickLight"),(9,1,2))[0]
                box(group,mat,x+(a+b)/2,y-.212,base+(k+.5)*.44,b-a,.033,.401)

def window(group,x,y,z,w,h,n=4):
    box(group,"Frame",x,y,z,w+.15,.19,h+.14)
    for i in range(n):
        u=x+w*(i+.5)/n-w/2
        g=rng.choices(("GlassGrey","GlassBlue","GlassSky"),(7,3,2))[0]
        box(group,g,u,y-.108,z,w/n-.055,.025,h-.070)
        box(group,"Frame",u,y-.131,z-h*.066,w/n-.035,.055,.047)
    box(group,"Sill",x,y-.127,z-h/2-.06,w+.22,.24,.095)

ground="01_Context"
box(ground,"Foreground",0,-3,-.23,100,28,.46)
box(ground,"Terrace",0,-6,.52,92,8,1.04)
box(ground,"Sill",0,-9.99,1.0,92,.30,.14)

school="02_Enclosure"
box(school,"CreamShadow",0,5.50,8.63,86,11,15.25)
box(school,"RoofCap",0,5.36,16.27,86.7,11.5,.64)
box(school,"WarmIvory",0,5.38,16.84,86.74,11.64,.50)
for x in (-42.7,42.7):
    box(school,"BrickWarm",x,5.5,8.81,1.18,11.42,15.22)

bands="03_RibbonWindows"
piers="04_BrickPiers"
for x in (-35.6,-29.0,-22.4,-15.8,-9.2,3.5,10.1,22.4,29,35.6,40.8):
    w=4.3 if x==40.8 else 5.72
    for family in range(4):
        zz=4.2+3.17*family
        box(bands,"WarmIvory",x,-.28,zz-.96,w+ .52,.52,1.35)
        window(bands,x,-.255,zz,w,1.26)
    box(bands,"WarmIvory",x,-.30,15.32,w+.53,.54,1.23)
for x in (-39,-32.3,-25.7,-19.1,-12.5,-5.8,.2,6.8,13.38,19.0,25.7,32.3,38.8,43.0):
    box(piers,"BrickWarm",x,-.43,9.29,1.0,1.13,16.58)
    box(piers,"BrickDark",x,-.475,1.37,1.05,1.20,.71)
    box(piers,"BrickLight",x,-.48,17.56,1.11,1.18,.29)
wing="05_WestBrickWing"
box(wing,"BrickWarm",-43.8,3.10,8.59,7.4,8.45,15.18)
block(wing,-43.8,-1.32,7.42,15.26)
box(wing,"RoofCap",-43.8,3.12,16.25,7.60,8.61,.24)
for family in range(4):
    for x in (-45.97,-43.85,-41.72):
        window(wing,x,-1.57,4.2+3.17*family,1.15,1.11,2)

clock="06_ClockBay"
block(clock,-3.2,-.43,8.24,17.95)
box(clock,"BrickWarm",-3.2,1.32,10.12,8.30,3.74,17.95)
block(clock,-3.2,-1.02,8.28,17.95)
box(clock,"RoofCap",-3.2,1.05,19.08,8.64,4.65,.27)
box(clock,"EntryFrame",-3.25,-1.25,10.70,5.62,.23,8.65)
for i in range(4):
    for j in range(8):
        box(clock,("GlassBlue","GlassGrey","GlassSky")[min(2,(i+j)//4)],
            -3.25+(i-1.5)*1.34,-1.379,10.72+(j-3.5)*1.055,1.25,.057,.963)
cx,cz=-3.34,17.36
ring=[(cx+.53*math.cos(i*math.tau/32),-1.31,cz+.53*math.sin(i*math.tau/32)) for i in range(32)]
face(clock,"Dial",ring)
for t in range(12):
    a=t*math.tau/12
    beam(clock,"Hand",(cx+.40*math.cos(a),-1.324,cz+.40*math.sin(a)),
         (cx+.49*math.cos(a),-1.324,cz+.49*math.sin(a)),.033)
beam(clock,"Hand",(cx,-1.346,cz),(cx-.23,-1.346,cz+.13),.042)
beam(clock,"Hand",(cx,-1.346,cz),(cx+.135,-1.346,cz+.26),.031)

teal="07_TurquoiseBay"
box(teal,"CreamShadow",16.4,.23,9.87,4.95,2.38,17.68)
for x in (14.2,18.6):
    box(teal,"WarmIvory",x,-1.15,9.58,.54,.62,16.95)
box(teal,"Frame",16.4,-1.06,9.22,3.89,.29,13.56)
for i in range(11):
    box(teal,"GlassTeal" if i%3 else "GlassDeep",16.4,-1.228,3.05+1.247*i,3.68,.049,1.14)
for i in range(2):
    box(teal,"WarmIvory",16.4,-.31,17.66+.75*i,5.06,3.03,.64)
    box(teal,"BrickDark",16.4,-1.85,17.33+.75*i,5.03,.093,.14)

entry="08_EntryCanopy"
for x,w in ((-10.25,10.7),(4.75,9.9)):
    box(entry,"BrickWarm",x,-3.21,3.81,w,4.60,5.62)
    block(entry,x,-5.53,w,5.62)
    box(entry,"RoofCap",x,-3.2,6.78,w+.22,4.82,.23)
    box(entry,"BrickDark",x,-5.68,6.57,w+.17,.16,.21)
    for dx in (-.86,.49):
        window(entry,x+dx,-5.77,4.10,.85,1.25,2)
# The photographed point is represented by a sealed exterior glazing plane only.
box(entry,"EntryFrame",-2.50,-3.48,3.62,5.11,4.41,5.18)
box(entry,"GlassDeep",-2.50,-5.74,3.70,4.87,.072,4.48)
for i in range(5):
    box(entry,"Frame",-4.85+1.175*i,-5.81,3.71,.071,.13,4.57)
for z in (1.7,3.4,5.77):
    box(entry,"EntryFrame",-2.50,-5.83,z,4.92,.18,.14)
for y0,y1 in ((-6.15,-4.9),(-4.9,-3.65),(-3.65,-2.4),(-2.4,-1.12)):
    for s in (-1,1):
        a=(-2.5+s*2.85,y0,5.92);b=(-2.5+s*2.85,y1,5.92)
        c=(-2.5,y1,8.46);d=(-2.5,y0,8.46)
        face(entry,"GlassTeal" if y0<-4 else "GlassDeep",[a,b,c,d] if s>0 else [d,c,b,a])
        beam(entry,"Frame",a,d,.097);beam(entry,"Frame",a,b,.12)
    beam(entry,"Frame",(-2.5,y0,8.46),(-2.5,y1,8.46),.112)
face(entry,"GlassDeep",[(-5.35,-6.15,5.92),(.35,-6.15,5.92),(-2.5,-6.15,8.46)])

# Secondary relief is separate from the primary wall and keeps the original
# silhouette and city anchor. Dimensions and repetitive subdivision are visual.
trim = "09_RibbonTrim"
for x in (-35.6,-29.0,-22.4,-15.8,-9.2,3.5,10.1,22.4,29,35.6,40.8):
    w=4.3 if x==40.8 else 5.72
    for level in range(4):
        z=4.2+3.17*level
        box(trim,"Frame",x,-.382,z+.669,w+.17,.25,.087)
        box(trim,"Sill",x,-.451,z-.724,w+.27,.29,.065)
        for j in (-1,0,1):
            box(trim,"Frame",x+j*w/4,-.397,z,.057,.11,1.29)
    box(trim,"WarmIvory",x,-.381,15.956,w+.53,.46,.095)
for x in (-39,-32.3,-25.7,-19.1,-12.5,-5.8,.2,6.8,13.38,19.0,25.7,32.3,38.8,43.0):
    for z in (4.88,8.05,11.22,14.39):
        box(trim,"BrickDark",x,-1.00,z,1.02,.045,.042)
        box(trim,"BrickLight",x,-1.027,z+.042,1.025,.057,.047)

masonry="10_ClockMasonryDetail"
for x in (-6.09,-.40):
    box(masonry,"BrickLight",x,-1.34,10.72,.13,.24,8.86)
for z in (6.33,15.10):
    box(masonry,"Sill",-3.25,-1.49,z,5.99,.43,.13)
box(masonry,"BrickDark",-3.2,-1.23,18.73,8.37,.65,.14)
ring_outer=[(cx+.61*math.cos(i*math.tau/32),-1.31,cz+.61*math.sin(i*math.tau/32)) for i in range(32)]
for j in range(32):
    k=(j+1)%32
    face(masonry,"Sill",[ring[j],ring_outer[j],ring_outer[k],ring[k]])
for z in (3.57,6.08,8.59,11.10,13.61,16.12):
    box(masonry,"Frame",16.4,-1.292,z,3.75,.115,.059)
box(masonry,"Frame",16.4,-1.312,9.25,.064,.13,13.63)

# Approximate the low foreground stonework and planted contrast visible in
# the reference photo, not the school's actual access layout. No route meshes.
edge="11_ForecourtEdge"
plant="12_ForecourtPlanting"
garden_rng=random.Random(184)
for left,right in ((-44.,-17.),(10.,43.)):
    width=right-left
    mid=(left+right)/2
    box(edge,"StoneShade",mid,-11.04,.19,width,.46,.38)
    box(edge,"StoneWarm",mid,-11.04,.417,width+.18,.59,.085)
    box(plant,"Mulch",mid,-10.12,.047,width,1.44,.093)
    for row in range(2):
        for i in range(math.ceil(width/1.45)):
            lo=left+i*1.45+.035
            hi=min(right,left+(i+1)*1.45-.038)
            if hi-lo>.07:
                box(edge,"StoneWarm" if (i+row)%4 else "StoneShade",
                    (lo+hi)/2,-11.285,.10+.175*row,hi-lo,.079,.162)
    for i in range(int(width/2.8)):
        x=left+1.25+i*2.8+garden_rng.uniform(-.3,.3)
        y=-10.24+garden_rng.uniform(-.29,.29)
        for j in range(3):
            a=math.tau*j/3+garden_rng.uniform(-.27,.27)
            rx,ry=x+.32*math.cos(a),y+.29*math.sin(a)
            r=garden_rng.uniform(.30,.52); h=garden_rng.uniform(.47,.82)
            base=[(rx+r*math.cos(a+i*math.tau/5),ry+r*math.sin(a+i*math.tau/5),.34) for i in range(5)]
            mat="FoliageWarm" if (i+j)%4==0 else "FoliageShade"
            for k in range(5):
                side=(k+1)%5
                face(plant,mat,[base[k],base[side],(rx,ry,.34+h)])
                face(plant,mat,[base[side],base[k],(rx,ry,.05)])

# The school's published home banner corroborates a single ivory V-shaped
# exterior element in the rightmost glazed bay beside the end brick pier.
# A little of the bay below is obscured in that photo and is not inferred.
chevron = "13_EastRibbonPublicChevron"
tip = (40.88, -.80, 9.67)
for end in ((39.17, -.80, 11.40), (42.59, -.80, 11.40)):
    # One shared vertical mitre at the tip, not two open-ended visual strips.
    dx,dz=end[0]-tip[0],end[2]-tip[2]
    L=math.hypot(dx,dz)
    wx=-math.copysign(1,dx)*dz/L*.07
    wz=abs(dx)/L*.07
    miter=.07*L/abs(dx)
    outline=[(tip[0],tip[2]-miter),(end[0]-wx,end[2]-wz),
             (end[0]+wx,end[2]+wz),(tip[0],tip[2]+miter)]
    if dx<0:outline.reverse()
    corners=[(x,tip[1]+side,z) for side in (-.07,.07) for x,z in outline]
    for indices in ((0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)):
        face(chevron,"ExteriorChevronIvory",[corners[i] for i in indices])

group_collections = {}
for (name, mat), (verts, faces) in batches.items():
    if name not in group_collections:
        collection = bpy.data.collections.new(name)
        scene.collection.children.link(collection)
        group_collections[name] = collection
    mesh = bpy.data.meshes.new(name+"_"+mat)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name+"_"+mat, mesh)
    group_collections[name].objects.link(obj)
    obj.data.materials.append(materials[mat])

scene["scope"] = "2023 published exterior with one school-banner verified V-shaped exterior detail; no interior, access routes, security or operations."
scene["georeference"] = "Existing shared site point. Frontage orientation and dimensions are approximations."
scene.world=bpy.data.worlds.new("Soft winter daylight")
scene.world.use_nodes=True
background=scene.world.node_tree.nodes["Background"]
background.inputs["Color"].default_value=(.60,.69,.81,1)
background.inputs["Strength"].default_value=.68
bpy.ops.object.light_add(type="SUN")
sun=bpy.context.object
sun.rotation_euler=(math.radians(29),math.radians(-28),math.radians(-31))
sun.data.energy=2.0
sun.data.angle=.20
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
scene.render.engine="CYCLES"
scene.cycles.samples=24
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options, "openimagedenoise", False))
scene.view_settings.view_transform="AgX"
scene.render.resolution_x=1360
scene.render.resolution_y=760
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=89
def camera(at, target, lens):
    cam.location=at
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=lens

camera((-28,-112,14),(-1,-.7,8.5),35)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"geunhwa-middle-exterior.blend"),compress=True)
source=Path(__file__).resolve().parent.parent/"src/education-exteriors.json"
place=next(p for p in json.loads(source.read_text()) if p["id"]=="geunhwa-girls-middle")
east,north=place["xy"]
elevation=place["elevation"]
transform=Matrix.Translation((east/1000,north/1000,elevation/500)) @ Matrix.Scale(.001,4)
bpy.ops.object.select_all(action="DESELECT")
for obj in scene.objects:
    if obj.type=="MESH":
        obj.matrix_world=transform @ obj.matrix_world
        obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/"geunhwa-middle-exterior-raw.glb"),export_format="GLB",use_selection=True)


# Restore authored transforms for the Cycles comparison; the saved native file
# already preserves the local-metre origins and the original main collection.
if args.render:
    inv=transform.inverted()
    for obj in scene.objects:
        if obj.type=="MESH":
            obj.matrix_world=inv @ obj.matrix_world
    camera((-27,-112,15),(-.4,-.7,8.7),36)
    scene.render.filepath=str(out/"geunhwa-public-chevron-facade.jpg")
    bpy.ops.render.render(write_still=True)
    camera((38.8,-21.5,11.7),(39.4,-.5,10.15),53)
    scene.render.resolution_x=1280
    scene.render.resolution_y=920
    scene.render.filepath=str(out/"geunhwa-public-chevron-detail.jpg")
    bpy.ops.render.render(write_still=True)
