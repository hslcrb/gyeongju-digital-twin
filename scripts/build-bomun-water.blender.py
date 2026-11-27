"""Build one Blender mesh exactly inside the already-rendered regional reservoir outline."""
import bpy, json, sys, os, math
from pathlib import Path
from mathutils import Vector
if 'BLENDER_VENDOR' in os.environ:sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box, Point
from shapely.geometry.polygon import orient

params=sys.argv[sys.argv.index('--')+1:]
D=json.loads(Path(params[0]).read_text()); O=Path(params[1]); O.mkdir(exist_ok=True,parents=True)
P=orient(Polygon(D['outline'])); assert P.is_valid and abs(P.area-D['areaSqM'])<.01

step=11
a,b,c,d=P.bounds
V=[]; F=[]; ix={}; distances=[]; boundary=P.boundary
def vertex(x,y):
    k=(round(x,7),round(y,7))
    if k not in ix:
        ix[k]=len(V);V.append((x/1000,y/1000,D['planeDisplayM']/1000))
        distances.append(min(1,boundary.distance(Point(x,y))/100))
    return ix[k]
def polys(q):
    if q.geom_type=='Polygon':
        if q.area>1e-8:yield q
    else:
        for child in getattr(q,'geoms',()): yield from polys(child)
for i in range(math.floor(a/step),math.ceil(c/step)):
    for j in range(math.floor(b/step),math.ceil(d/step)):
        for part in polys(P.intersection(box(i*step,j*step,(i+1)*step,(j+1)*step))):
            for triangle in constrained_delaunay_triangles(part).geoms:
                q=[vertex(x,y) for x,y in orient(triangle).exterior.coords[:-1]]
                if len(set(q))==3:F.append(q)
assert len(V)<18000 and len(F)<30000
S=bpy.context.scene;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
m=bpy.data.meshes.new('보문호 · 호안 그대로 삼각화한 수면')
m.from_pydata(V,[],F);m.update()
assert not m.validate()
o=bpy.data.objects.new('BomunLakeWaterSurface28419792',m);S.collection.objects.link(o)
o['mapped_osm_way']='28419792';o['known_display_waterline_metres']=D['planeDisplayM'];o['not_bathymetry']=True
uv=m.uv_layers.new(name='ShoreOptics01')
for p in m.polygons:
    for i in p.loop_indices:uv.data[i].uv=(distances[m.loops[i].vertex_index],.5)
mat=bpy.data.materials.new('보문호 담수 · 광학 검수 재질');mat.use_nodes=True;mat.diffuse_color=(.085,.21,.22,.74);m.materials.append(mat)
bs=mat.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=(.11,.32,.29,1);bs.inputs['Roughness'].default_value=.245;bs.inputs['IOR'].default_value=1.333
bs.inputs['Transmission Weight'].default_value=.65;bs.inputs['Alpha'].default_value=.87
# Runtime geometry motion and short ripples are implemented by the browser;
# these editable nodes provide a corresponding static Cycles preview.
N=mat.node_tree.nodes; L=mat.node_tree.links
tex=N.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=4800;tex.inputs['Detail'].default_value=3.
coord=N.new('ShaderNodeTexCoord');L.new(coord.outputs['Object'],tex.inputs['Vector'])
bump=N.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.000017
L.new(tex.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],bs.inputs['Normal'])
o.select_set(True);bpy.context.view_layer.objects.active=o
# Runtime uses the exact shape and optical UV from Blender; avoid transporting Cycles material extensions.
bpy.ops.export_scene.gltf(filepath=str(O/'bomun-water.glb'),export_format='GLB',use_selection=True,
    export_materials='NONE',export_texcoords=True,export_normals=True,export_extras=True,export_yup=True)
# --export-materials NONE may omit UVs in some add-on versions; the GLB test requires TEXCOORD_0.
bpy.ops.wm.save_as_mainfile(filepath=str(O/'bomun-water.blend'),compress=True)
area=sum(abs((V[q][0]-V[p][0])*(V[r][1]-V[p][1])-(V[q][1]-V[p][1])*(V[r][0]-V[p][0]))*.5e6 for p,q,r in F)
assert abs(area-P.area)<.01
(O/'bomun-water-metrics.json').write_text(json.dumps(dict(sourceVertices=D['sourceVertices'],sourceTriangles=D['sourceTriangles'],
    vertices=len(V),triangles=len(F),outlineMetres=[a,b,c,d],areaSqM=area,planeDisplayM=D['planeDisplayM'],sourceSha256=D['regionalSha256']),indent=2)+'\n')
