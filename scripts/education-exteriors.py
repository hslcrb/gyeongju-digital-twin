"""Generate a separate, reference-only landmark layer in the city's existing axes."""
import gzip
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
snapshot = root / "data/gyeongju-scene.json.gz"
data = json.loads(gzip.decompress(snapshot.read_bytes()))
grid = data["grid"]
coordinates = json.loads((root / "scripts/education-exteriors.json").read_text())
output = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else root
origin_lon, origin_lat = 129.211, 35.832
scale, elevation_multiplier = .001, 2
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
layer = bpy.data.collections.new("교육시설 · 외곽 참조 다이어그램")
scene.collection.children.link(layer)

def point(lon, lat):
    return [round((lon-origin_lon)*111320*math.cos(math.radians(origin_lat)), 1),
            round((lat-origin_lat)*111132, 1)]

def elevation(x, y):
    col, row = (x-grid["x"])/grid["step"], (y-grid["y"])/grid["step"]
    i,j = int(col), int(row)
    heights = grid["heights"]
    if not (0 <= col < len(heights[0])-1 and 0 <= row < len(heights)-1):
        raise ValueError("Landmark outside source DEM grid")
    u,v = col-i, row-j
    a,b,c,d=heights[j][i],heights[j][i+1],heights[j+1][i],heights[j+1][i+1]
    return a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v

def material(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = .83
    return mat

def mesh(name, material, parent, vertices, faces):
    data = bpy.data.meshes.new(name)
    data.from_pydata([tuple(axis*scale for axis in item) for item in vertices],[],faces)
    data.update()
    obj = bpy.data.objects.new(name,data)
    layer.objects.link(obj)
    obj.parent = parent
    obj.data.materials.append(material)
    return obj

def cube(name, material, parent, cx, cy, base, width, depth, height):
    x0,x1=cx-width/2,cx+width/2
    y0,y1=cy-depth/2,cy+depth/2
    verts=[(x,y,z) for z in [base,base+height] for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
    return mesh(name,material,parent,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

def disc(name, material, parent, bottom, radius, height):
    n=18
    verts=[(radius*math.cos(math.tau*i/n),radius*math.sin(math.tau*i/n),z)
           for z in [bottom,bottom+height] for i in range(n)]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name,material,parent,verts,faces)

stone=material("그래픽용 받침",(.31,.35,.38))
ivory=material("그래픽용 층 구분",(.72,.66,.48))
places=[]
for site in coordinates:
    ident=site["id"]
    x,y=point(site["lon"],site["lat"])
    z=elevation(x,y)
    place = {k:site[k] for k in ("id","name","group","lat","lon","zoom","detail","sources","locationConfidence","exteriorConfidence")}
    place.update(xy=[x,y],elevation=round(z,4))
    places.append(place)
    parent=bpy.data.objects.new("Education_"+ident,None)
    layer.objects.link(parent)
    parent.location=Vector((x*scale,y*scale,z*scale*elevation_multiplier))
    parent["scope"]="public exterior reference diagram only"
    parent["accuracy"]=site["exteriorConfidence"]
    finish=material(site["name"]+" · 다이어그램",site["color"])
    disc(ident+"-reference-base",stone,parent,-.5,16,.8)
    disc(ident+"-reference-top",finish,parent,.3,15,.35)
    if site.get("storeys"):
        for index, count in enumerate(site["storeys"]):
            # Side-by-side diagram by design, no actual compass alignment or floor plan.
            cx=(-6.2,6.6)[index]
            for floor in range(count):
                cube(f"{ident}-volume-{index+1}-storey-{floor+1}",finish,parent,cx,0,.65+floor*3.75,10,12,3.5)
                cube(f"{ident}-band-{index+1}-{floor+1}",ivory,parent,cx,0,4.15+floor*3.75,10.1,12.1,.25)
    else:
        disc(ident+"-reference-pin",ivory,parent,.65,3.6,5.7)
        disc(ident+"-reference-cap",finish,parent,6.35,5.9,2.4)

for path in (output/"models",output/"assets",output/"src"):
    path.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(output/"models/education-exteriors.blend"),compress=True)
bpy.ops.export_scene.gltf(filepath=str(output/"assets/education-exteriors.glb"),export_format="GLB",export_yup=True,export_extras=True,export_cameras=False,export_lights=False)
(output/"src/education-exteriors.json").write_text(json.dumps(places,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
