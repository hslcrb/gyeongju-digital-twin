"""Actual habitat from pinned project surfaces under the same fixed proof camera."""
import sys,json,math,bpy,runpy
from pathlib import Path
from mathutils import Vector
kind,route,fixture,cameras,out=sys.argv[sys.argv.index('--')+1:]
after=kind=='after'
if not after:bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
D=json.loads(Path(fixture).read_text());m=json.loads(Path(cameras).read_text())[route]
x,y,z=m['target'];a,b=m['axis'];cx,cy=x-31*a-23*b,y-31*b+23*a
for o in list(bpy.data.objects):
 if not o.name.startswith('Expressway_') or not o.type=='MESH':continue
 if math.hypot(o.location.x*1000-x,o.location.y*1000-y)>510:o.hide_render=True
def material(name,c,r=.85):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF')
 n.inputs['Base Color'].default_value=(*c,1);n.inputs['Roughness'].default_value=r;return m
M={}
def ctx(p):
 name=p['material'] if p['family']!='terrain' else 'Regional Copernicus DSM review'
 if name not in M:
  c=(.20,.275,.145) if p['family']=='terrain' else (.094,.10,.103) if p['family']=='shoulder' else (.061,.068,.071) if p['family']=='lane' else (.68,.69,.65)
  M[name]=material(name,c)
 i=p['indices'];base=p['coords'];V=[];F=[]
 for j in range(0,len(i),3):
  c=[base[i[j+k]] for k in range(3)]
  if max(p[0] for p in c)<x-188 or min(p[0] for p in c)>x+188 or max(p[1] for p in c)<y-188 or min(p[1] for p in c)>y+188:continue
  F.append(tuple(range(len(V),len(V)+3)));V.extend([tuple(z/1000 for z in p) for p in c])
 if F:
  me=bpy.data.meshes.new('Pinned '+p['name']+' '+name);me.from_pydata(V,[],F);me.materials.append(M[name])
  ob=bpy.data.objects.new(me.name,me);scene.collection.objects.link(ob)
for p in D['ground']['part']:ctx(p)
for p in D['host']['part']:
 if after and p['family']=='paint':continue
 ctx(p)
if after:
 fn=runpy.run_path(str(Path(__file__).with_name('expressway-asphalt-material.blender.py')))['install_expressway_asphalt']
 for m in M.values():fn(m,1000)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(cx/1000,cy/1000,(z+23)/1000));cam=bpy.context.object
aim(cam,((x+18*a)/1000,(y+18*b)/1000,z/1000))
cam.data.lens=32;cam.data.clip_start=.0002;cam.data.clip_end=30;scene.camera=cam
bpy.ops.object.light_add(type='SUN',location=(cx/1000-.2,cy/1000+.3,1))
sun=bpy.context.object;aim(sun,(x/1000,y/1000,z/1000));sun.data.energy=2.1;sun.data.angle=.14
scene.world=bpy.data.worlds.new('Review daylight');scene.world.color=(.34,.43,.50)
scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=False
scene.render.resolution_x=980;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=86
scene.render.filepath=str(Path(out).resolve());bpy.ops.render.render(write_still=True)
