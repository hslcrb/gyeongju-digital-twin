"""Validate local and world assets without changing them."""
import bpy, json, math, struct, sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index("--")+1])
bpy.ops.wm.open_mainfile(filepath=str(out/"silla-great-bell.blend"))
objects=list(bpy.data.collections["신라대종 종각 | public pavilion"].objects)
assert len(objects)>55 and all(o.type=="MESH" for o in objects)
assert not any(im.filepath and not im.packed_file for im in bpy.data.images if im.source=="FILE")
assert not list(bpy.data.libraries)
bell={
 "신라대종 hollow bronze casting","cast border lines","upper lotus bosses","upper bell pattern squares",
 "stylized lotus strike medallions","lotus ring cast nodes","abstract skirt relief","sound tube","stylized suspension crown",
 "abstract bell drapery relief","abstract bell scroll relief",
}
z=[(o.matrix_world@v.co).z for o in objects if o.name.split(" | ")[0] in bell for v in o.data.vertices]
assert abs((max(z)-min(z))-3.66)<1e-5
assert sum(o.name in ["신라대종","新羅大鐘"] for o in objects)==2
for obj in objects:
    assert obj.data.vertices and all(math.isfinite(v) for p in obj.data.vertices for v in p.co)
    obj.data.calc_loop_triangles()
local_triangles=sum(len(o.data.loop_triangles) for o in objects)
assert 25_000<local_triangles<180_000,local_triangles
def glb_json(path):
    with path.open("rb") as f:
        magic,version,length=struct.unpack("<4sII",f.read(12))
        n,ty=struct.unpack("<I4s",f.read(8))
        assert magic==b"glTF" and version==2 and ty==b"JSON" and length==path.stat().st_size
        return json.loads(f.read(n))
local_glb=glb_json(out/"silla-great-bell.glb")
world=glb_json(out/"silla-great-bell-city.glb")
assert len(local_glb["meshes"])==len(objects)
assert len(world["meshes"])>=50 and "EXT_meshopt_compression" in world["extensionsRequired"]
assert not world.get("cameras") and not world.get("images")
assert all(not b.get("uri") for b in world["buffers"])
name_set={o.get("name","") for o in world["nodes"]}
assert "신라대종공원 지면 연결 · interpretive apron" in name_set
assert all("Preview only" not in n for n in name_set)
placement=json.loads((out/"silla-great-bell-placement.json").read_text())
assert placement["proxyBuildingWay"]==712570851
assert placement["sourceTerrainVsApronEdgeErrorMaxMeters"]<1e-6
bpy.ops.wm.open_mainfile(filepath=str(out/"silla-great-bell-city.blend"))
coll=bpy.data.collections["신라대종 종각 | public pavilion"]
assert len(coll.objects)==len(objects)+1
expected=placement["worldGLTFCenter"]
geom=coll.objects["신라대종 hollow bronze casting | bronze"]
source_center=geom.matrix_world@Vector((0,0,0))
assert (source_center-Vector((expected[0],-expected[2],expected[1]))).length<1e-6
print(json.dumps({
    "editableLocalObjects":len(objects),
    "editableWorldObjects":len(coll.objects),
    "localTriangles":local_triangles,"nativeBellHeightM":round(max(z)-min(z),6),
    "worldMeshedNodes":len(world["meshes"]),
    "worldGLBBytes":(out/"silla-great-bell-city.glb").stat().st_size,
    "worldPositionVerified":True,
    "terrainSeamMaxErrorMeters":placement["sourceTerrainVsApronEdgeErrorMaxMeters"],
},ensure_ascii=False))
