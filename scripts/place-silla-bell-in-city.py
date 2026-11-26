"""Seat the pavilion into the city's km-scaled, double-relief view; export only new facade and apron."""
from pathlib import Path
import argparse, json, math, sys
import bpy
from mathutils import Matrix, Vector

cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument("city_blend",type=Path)
cli.add_argument("out",type=Path)
args=cli.parse_args(sys.argv[sys.argv.index("--")+1:])
out=args.out.resolve()
out.mkdir(parents=True,exist_ok=True)
origin=(129.211,35.832)
lat,lon=35.840383,129.211922
xm=(lon-origin[0])*111320*math.cos(math.radians(origin[1]))
ym=(lat-origin[1])*111132
yaw=math.radians(-1.91)
s=0.001

with bpy.data.libraries.load(str(args.city_blend), link=False) as (source,dest):
    dest.objects=[name for name in source.objects if name=="terrain/land"]
assert len(dest.objects)==1
scene=bpy.context.scene
terrain=dest.objects[0]
scene.collection.objects.link(terrain)
bpy.context.view_layer.update()
inverse=terrain.matrix_world.inverted()
def ground(x,y):
    p=Vector((s*x,s*y,1.9))
    ok,v,*_=terrain.ray_cast(inverse@p,inverse.to_3x3()@Vector((0,0,-1)))
    if not ok:
        raise RuntimeError(f"City fine terrain unavailable at {x},{y}")
    return (terrain.matrix_world@v).z
z=ground(xm,ym)
building=bpy.data.collections["신라대종 종각 | public pavilion"]
T=Matrix.Translation((xm*s,ym*s,z)) @ Matrix.Rotation(yaw,4,"Z") @ Matrix.Diagonal((s,s,s,1))
for obj in building.objects:
    obj.matrix_world=T@obj.matrix_world
    obj["wgs84_pin"]="35.8403891,129.2119365"
    obj["osm_generic_proxy"]=712570851

W,H=12,13
gridx,gridy=24,26
vs=[]
source_errors=[]
transition=[]
for j in range(gridy+1):
    for i in range(gridx+1):
        dx=(2*i/gridx-1)*W
        dy=(2*j/gridy-1)*H
        bg=ground(xm+dx,ym+dy)
        t=max(0,min(1,max((abs(dx)-8.0)/(W-8.0),(abs(dy)-8.65)/(H-8.65))))
        t=t*t*(3-2*t)
        ht=z+(bg-z)*t
        vs.append(((xm+dx)*s,(ym+dy)*s,ht))
        if i==0 or j==0 or i==gridx or j==gridy:
            source_errors.append(abs(ht-bg))
        transition.append(bg-z)
faces=[]
for j in range(gridy):
    for i in range(gridx):
        a=j*(gridx+1)+i
        faces.append((a,a+1,a+gridx+2,a+gridx+1))
mesh=bpy.data.meshes.new("Interpretive paver apron, measured edge fit")
mesh.from_pydata(vs,[],faces)
mesh.update()
mesh.materials.append(bpy.data.materials["plaza-warm"])
mesh.materials.append(bpy.data.materials["plaza-light"])
mesh.materials.append(bpy.data.materials["plaza-red"])
for p in mesh.polygons:
    q=(p.index*47+(p.index//gridx)*13)%59
    p.material_index=2 if q<3 else 1 if q<16 else 0
pad=bpy.data.objects.new("신라대종공원 지면 연결 · interpretive apron",mesh)
building.objects.link(pad)
pad["limits"]="Local digital-twin placement grade; not a surveyed paving map."
bpy.data.objects.remove(terrain,do_unlink=True)
preview=bpy.data.collections.get("Preview only | excluded from GLB")
for obj in list(preview.objects):
    bpy.data.objects.remove(obj,do_unlink=True)
bpy.data.collections.remove(preview)
scene["placement"]="WGS84 approximate local city grid; 1 world unit = 1km XY; foundation seated on matched perimeter."
scene["height_world"]=z
scene["ground_cut_world"]=[s*(xm-W),-s*(ym+H),s*(xm+W),-s*(ym-H)]
bpy.ops.wm.save_as_mainfile(filepath=str(out/"silla-great-bell-city.blend"),compress=True)
bpy.ops.object.select_all(action="DESELECT")
for ob in building.objects: ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/"silla-great-bell-city-raw.glb"),export_format="GLB",use_selection=True,export_extras=True)
report={
    "referencePin":[35.8403891,129.2119365],
    "proxyBuildingWay":712570851,
    "placeCenter":[lat,lon],
    "worldGLTFCenter":[xm*s,z,-ym*s],
    "yawDegrees":-1.91,
    "terrainAndProxyCutWorldXZ":[s*(xm-W),-s*(ym+H),s*(xm+W),-s*(ym-H)],
    "sourceTerrainVsApronEdgeErrorMaxMeters":max(source_errors)/s,
    "gradeRelativeToCenterRangeMeters":[min(transition)/s,max(transition)/s],
    "interpretation":"Pavilion details from public exterior reference; relief simplified, support gallery not modeled.",
}
(out/"silla-great-bell-placement.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
print("PLACEMENT",json.dumps(report,ensure_ascii=False))
