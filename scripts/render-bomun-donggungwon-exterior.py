"""Verify the two public conservatory facades and their location relationship in Blender."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('metrics','terrain','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
m=json.loads(a.metrics.read_text());before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(a.terrain.resolve()))
for o in set(bpy.data.objects)-before:
 if o.type=='MESH' and 'DSM' not in o.name:bpy.data.objects.remove(o,do_unlink=True)
for o in bpy.context.scene.objects:
 if not o.parent:o.matrix_world=Matrix.Scale(1000,4)@o.matrix_world
s=bpy.context.scene;bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=560;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.23,-.61,-.37));l=bpy.context.object;l.data.energy=2.3;l.data.color=(1,.92,.75);l.data.angle=.13
s.world=bpy.data.worlds.new('Bomun diffuse daylight QA');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.39,.52,.71,1);bg.inputs[1].default_value=.53
s.render.engine='CYCLES';s.cycles.samples=18;s.cycles.use_denoising=False
s.render.resolution_x=1300;s.render.resolution_y=840;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91
configs=[]
for row in m['zones']:
 x,y=row['centerXYM'];h=row['visualBaseM'];fx,fy=row['frontEN'];keep=99 if row['id']=='main' else 64
 configs.append(('bomun-donggungwon-'+row['id'],(x+fx*15,y+fy*15,h+(6.5 if row['id']=='main' else 4.0)),(x+fx*keep,y+fy*keep,h+17),36))
x0,y0=m['zones'][0]['centerXYM'];x1,y1=m['zones'][1]['centerXYM'];h=m['visualBaseM']
configs.append(('bomun-donggungwon-overview',((x0+x1)/2,(y0+y1)/2,h+6),((x0+x1)/2-110,(y0+y1)/2+24,h+91),33))
for name,t,q,f in configs:
 cam.location=q;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
 s.render.filepath=str((a.out/(name+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
