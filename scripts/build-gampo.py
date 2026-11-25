"""Build the editable Gampo detail Blender master, same-origin GLB and verification image."""
from pathlib import Path
import bpy, gzip, json, math, sys
from mathutils import Vector

params=sys.argv[sys.argv.index('--')+1:]
source,out=map(Path,params[:2])
out.mkdir(parents=True,exist_ok=True)
s=json.loads(gzip.decompress(source.read_bytes()))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
layer=bpy.data.collections.new('감포 디테일 · 좌표 일치 레이어')
scene.collection.children.link(layer)
bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[layer.name]

def mat(name,color,rough=.78):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=rough
    return m

def mesh(name,verts,faces,material):
    m=bpy.data.meshes.new(name)
    m.from_pydata([(x*.001,y*.001,z*.001) for x,y,z in verts],[],faces)
    m.update()
    o=bpy.data.objects.new(name,m)
    layer.objects.link(o)
    m.materials.append(material)
    return o

palette={
    'land':('감포 일대 · 해안선 따라 절단한 DSM',(.20,.32,.13)),
    'sea':('동해 · 수심 없는 시각용 평면',(.022,.19,.30)),
    'concrete':('감포·척사 방파제 · OSM 면형 기반',(.43,.41,.33)),
    'roads':('감포 도로 · OSM 선형과 표시폭',(.115,.12,.111)),
    'lanes':('간선 중심선 · 순수 시각 가이드',(.52,.40,.18)),
    'walls':('감포 건물 · OSM 외곽 기반 근사 벽체',(.52,.43,.32)),
    'roofs':('감포 건물 · 근사 지붕',(.17,.22,.24)),
    'green':('해안 녹지 · OSM 경계',(.105,.234,.102)),
}
for kind,(pts,faces) in s['meshes'].items():
    if not faces: continue
    title,color=palette[kind]
    m=mat(title,color,.42 if kind=='sea' else .85)
    ob=mesh(title,pts,faces,m)
    if kind in {'land','sea'}:
        attribute=ob.data.color_attributes.new(name='localColors',type='FLOAT_COLOR',domain='POINT')
        vals=[]
        for x,y,z in pts:
            if kind=='land':
                high=max(0,min(1,z/175))
                factor=1+.045*math.sin(x*.035)*math.cos(y*.041)
                rgb=((.28-.10*high)*factor,(.37-.08*high)*factor,(.16-.023*high)*factor)
            else:
                rgb=color
            vals.extend((*rgb,1))
        attribute.data.foreach_set('color',vals)
        c=m.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='localColors'
        m.node_tree.links.new(c.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
        for f in ob.data.polygons: f.use_smooth=kind=='land'

stone=mat('등대 석회빛 · 개념 외장',(.68,.58,.44))
tile=mat('등대 짙은 맞배지붕 · 개념 외장',(.086,.111,.111))
glass=mat('등명기 개념 유리',(.20,.56,.62),.27)

def slab(name,x,y,z,dx,dy,h,material):
    vx=[(x+i*dx/2,y+j*dy/2,z+k*h) for k in (0,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    return mesh(name,vx,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material)
for _id,name,(x,y,z) in s['lights']:
    slab(name+' · 기단(근사)',x,y,z,18,13,2.2,stone)
    slab(name+' · 저층(근사)',x,y,z+2.2,15,10,4,stone)
    w,d,base=17,12,z+6.2
    mesh(name+' · 맞배지붕(근사)',[(x-w/2,y-d/2,base),(x+w/2,y-d/2,base),
      (x+w/2,y+d/2,base),(x-w/2,y+d/2,base),(x-w/2,y,base+3),(x+w/2,y,base+3)],
      [(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5)],tile)
    for i in range(3):
        start=base+3+i*3.0
        slab(name+f' · {i+1}단(근사)',x,y,start,5.4-i*.9,5.1-i*.8,2.3,stone)
        slab(name+f' · {i+1}단 지붕(근사)',x,y,start+2.3,7.7-i*1.1,7.4-i*1.1,.7,tile)
    slab(name+' · 등명기(근사)',x,y,base+12,2,2,1.8,glass)

# GLB retains the main scene's units and axes: world (x,2×height,−y) km.
scene['coordinate_contract']='129.211E, 35.832N; x/y in kilometres; vertical terrain exaggeration 2x'
scene['attribution']='© OpenStreetMap contributors (ODbL); Copernicus DSM GLO-30'
scene['disclaimer']='Visual reference only; no bathymetry, tide data, navigation aids or survey measurements.'
rig=bpy.data.collections.new('검증 렌더 카메라와 조명')
scene.collection.children.link(rig)
bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[rig.name]
bpy.ops.object.light_add(type='SUN', location=(30,-8,14))
sun=bpy.context.object
sun.data.energy=2.9
sun.rotation_euler=(math.radians(31),math.radians(-23),math.radians(-36))
world=bpy.data.worlds.new('Coastal daylight')
scene.world=world
world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.40,.59,.72,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.62
bpy.ops.object.camera_add(location=(28.27,-4.50,2.03))
camera=bpy.context.object
camera.rotation_euler=(Vector((26.23,-2.86,.00))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO';camera.data.ortho_scale=2.85
camera.data.clip_end=50
scene.camera=camera
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=1400;scene.render.resolution_y=1050;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gampo.blend').resolve()),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for ob in layer.objects:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((out/'gampo.glb').resolve()),export_format='GLB',
                          use_selection=True,export_apply=True)
if '--render' in params:
    scene.render.filepath=str((out/'gampo-preview.jpg').resolve())
    bpy.ops.render.render(write_still=True)
