"""Create a compact route display layer plus an editable contextual Blender master."""
import bpy
import gzip,json,math,sys
from mathutils import Vector
from pathlib import Path

import importlib.util
spec=importlib.util.spec_from_file_location('corridor_road_mesh',Path(__file__).with_name('corridor-road-mesh.py'))
road_geometry=importlib.util.module_from_spec(spec);spec.loader.exec_module(road_geometry)

params=sys.argv[sys.argv.index('--')+1:]
data,out=map(Path,params[:2])
out.mkdir(exist_ok=True,parents=True)
def read(path): return json.loads(gzip.decompress(path.read_bytes()))
d=read(data/'gampo-corridor-osm.odbl.json.gz')
g=read(data/'gampo-corridor-dsm.json.gz')
arr=g['heights'];x0,y0,step=(g[k] for k in ('x','y','step'))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
def coll(name):
    c=bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c
overlay=coll('감포 연결축 · 웹 내보내기')
context=coll('경주 DSM · Blender 조감에만 사용')
rig=coll('검증 조명과 카메라')

def material(name,value,glow=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*value,1)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*value,1)
    p.inputs['Roughness'].default_value=.84
    p.inputs['Emission Color'].default_value=(*value,1)
    p.inputs['Emission Strength'].default_value=glow
    return m

def mesh(name,verts,faces,mat,group=overlay):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(c*.001 for c in v) for v in verts],[],faces);m.update()
    ob=bpy.data.objects.new(name,m);group.objects.link(ob);m.materials.append(mat);return ob

def elevation(x,y):
    c=max(0,min(len(arr[0])-1.000001,(x-x0)/step))
    r=max(0,min(len(arr)-1.000001,(y-y0)/step))
    i,j=int(c),int(r);u,v=c-i,r-j
    a,b,k,q=arr[j][i],arr[j][i+1],arr[j+1][i],arr[j+1][i+1]
    return 2*(a+(b-a)*u+(q-b)*v if u>=v else a+(q-k)*u+(k-a)*v)

style={
 'national':('국도4호선_포장_메시',(.066,.071,.070)),
 'local':('감포연결_포장_메시',(.071,.074,.073)),
 'bridge':('OSM_교량_데크_메시',(.079,.082,.081))}
widths={'trunk':9.2,'primary':8.4,'secondary':7.8,'tertiary':6.5,
        'unclassified':5.3,'residential':4.9,'living_street':4.2,'service':3.7}
groups={k:[[],[]] for k in style}
portal=[]
for segment in d['links']:
    classification=segment['classification']
    if classification=='tunnel':
        portal.extend((segment['points'][0],segment['points'][-1]));continue
    kind='bridge' if classification=='bridge' else 'national' if segment['national4'] else 'local'
    vertices,faces=groups[kind]
    v,f=road_geometry.road_shell(segment['points'],widths.get(segment['kind'],5.3),elevation,classification)
    offset=len(vertices)
    vertices.extend(v);faces.extend(tuple(offset+i for i in face) for face in f)
for kind,(vertices,faces) in groups.items():
    title,color=style[kind]
    if faces:
        road=mesh(title,vertices,faces,material(title,color))
        road['source']='OSM centerline; width and deck heights illustrative'
        road['geometry']='closed solid sidewalls with separate top and bottom'

def symbol(name,x,y,r,mat):
    verts=[];faces=[]
    for i in range(20):
        a=i*math.tau/20
        for rr in (r,r*.51):
            xx,yy=x+rr*math.cos(a),y+rr*math.sin(a)
            verts.append((xx,yy,elevation(xx,yy)+19))
    for i in range(20):
        a,b=2*i,2*((i+1)%20)
        faces.append((a,b,b+1,a+1))
    return mesh(name,verts,faces,mat)
teal=material('행정 지명 표기',(.08,.62,.63),.6)
purple=material('터널 입구 위치 표기 · 모형 없음',(.59,.29,.82),.62)
anchor=material('시작·끝 위치 표기 · 실제 구조물 아님',(.84,.87,.69),.45)
for p in d['contextPlaces']:
    sym=symbol(p['name'],*p['xy'],105 if p['kind']=='town' else 68,teal)
    sym['osm_id']=p['id']
for i,p in enumerate(portal):
    symbol(f'토함산터널 표시 링크 끝 {i+1}',*p,123,purple)
symbol('도심 연결축 시작 · 황리단길 인근',*d['links'][0]['points'][0],130,anchor)
symbol('감포항 연결축 끝 · 항구 인근',*d['links'][-1]['points'][-1],130,anchor)

# The context is saved for the concept render only, never included in the web layer.
p=[];f=[];colors=[]
width=len(arr[0])
for j,row in enumerate(arr):
    for i,z in enumerate(row):
        x=x0+i*step;y=y0+j*step
        p.append((x,y,z*2))
        t=max(0,min(1,max(z,0)/670))**.7
        c=(.042,.14,.24) if z<=.2 and x>20500 else (.275-.13*t,.33-.13*t,.19-.053*t)
        colors.extend((*c,1))
for j in range(len(arr)-1):
    for i in range(width-1):
        a=j*width+i;b=a+1;c=a+width;q=c+1
        f.extend(((a,b,q),(a,q,c)))
terrain=material('조감 배경 · Copernicus DSM',(.31,.40,.26))
ob=mesh('조감 전용 부모 DSM 표본',p,f,terrain,context)
ca=ob.data.color_attributes.new(name='terrain',type='FLOAT_COLOR',domain='POINT')
ca.data.foreach_set('color',colors)
vc=terrain.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='terrain'
terrain.node_tree.links.new(vc.outputs['Color'],terrain.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
for face in ob.data.polygons:face.use_smooth=True
scene['description']='Road visual approximation. Exact OSM graph; no tunnel interior, surveyed elevations or lane counts.'
scene['attribution']='© OpenStreetMap contributors (ODbL); Copernicus DSM GLO-30'
bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[rig.name]
bpy.ops.object.light_add(type='SUN',location=(2,-7,16))
sun=bpy.context.object;sun.data.energy=2.4;sun.rotation_euler=(.36,-.48,-.28)
world=bpy.data.worlds.new('Corridor daylight')
scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.15,.23,.29,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.73
bpy.ops.object.camera_add(location=(11.7,-22.5,28))
cam=bpy.context.object;cam.rotation_euler=(Vector((12.3,-.4,0))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=34.8;cam.data.clip_end=175
scene.camera=cam
scene.render.engine='BLENDER_EEVEE_NEXT';scene.eevee.taa_render_samples=32
scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gampo-corridor.blend').resolve()),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in overlay.objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((out/'gampo-corridor.glb').resolve()),export_format='GLB',
                         use_selection=True,export_apply=True)
if '--render' in params:
    scene.render.filepath=str((out/'gampo-corridor-preview.jpg').resolve())
    bpy.ops.render.render(write_still=True)

