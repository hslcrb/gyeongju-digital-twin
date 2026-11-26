"""Two Cycles views on the terrain. Reference imagery is never used as texture."""
import argparse,importlib.util,json,math,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('metrics','terrain','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True);m=json.loads(a.metrics.read_text())
src=importlib.util.spec_from_file_location('g',a.ground_script);g=importlib.util.module_from_spec(src);src.loader.exec_module(g)
ray=g.from_asset(a.terrain,lambda n:'DSM' in n)
bpy.context.view_layer.update()
# Explicitly scale the anchor once; leave model world metres intact.
root=bpy.data.objects[m['focusNode']];root.matrix_world=Matrix.Scale(1000,4)@root.matrix_world
x,y=m['centerXYM'];h=m['visualBaseM'];cx0,cz0,cx1,cz1=m['terrainCutKm'];e=[cx0*1000,cx1*1000];n=[-cz1*1000,-cz0*1000]
xs=sorted([x+i*6 for i in range(-70,45) if not e[0]<x+i*6<e[1]]+e)
ys=sorted([y+i*6 for i in range(-54,54) if not n[0]<y+i*6<n[1]]+n)
# Edge samples corresponding to the patch are extended along a few adjacent triangles.
xs=sorted(set(xs+[e[0]+(e[1]-e[0])*i/54 for i in range(1,54)]))
ys=sorted(set(ys+[n[0]+(n[1]-n[0])*i/48 for i in range(1,48)]))
V=[];F=[]
for w in ys:
 for u in xs:
  q=ray.ray_cast((u,w,2500),(0,0,-1),4000)[0];V.append((u,w,q.z if q else h-12))
for j in range(len(ys)-1):
 for i in range(len(xs)-1):
  if e[0]<=xs[i] and xs[i+1]<=e[1] and n[0]<=ys[j] and ys[j+1]<=n[1]:continue
  b=j*len(xs)+i;c=b+len(xs);F += [(b,b+1,c),(c,b+1,c+1)]
me=bpy.data.meshes.new('Regional DSM verification context');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o)
for name,rgb in [('dark grass',(.118,.148,.051)),('foot-hill',(.148,.177,.062)),('warm floor',(.177,.197,.072)),('low grasses',(.133,.169,.068))]:
 k=bpy.data.materials.new(name);k.diffuse_color=(*rgb,1);k.use_nodes=True;k.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*rgb,1);me.materials.append(k)
for z in me.polygons:
 p,q,_=z.center
 z.use_smooth=True;z.material_index=min(3,int(max(0,1.7+(math.sin(p*.032+q*.08)+math.cos(q*.027-p*.063))*.77)))
s=bpy.context.scene;bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=450;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.39,.55,-.35));sun=bpy.context.object;sun.data.energy=2.91;sun.data.color=(1,.92,.79);sun.data.angle=.097
s.world=bpy.data.worlds.new('Mild autumn sunlight');s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.62,.72,.84,1);bg.inputs[1].default_value=.46
s.render.engine='CYCLES';s.cycles.samples=22;s.cycles.use_denoising=False;s.render.resolution_x=1300;s.render.resolution_y=820;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
for name,target,place,lens in [
 ('nawon-five-story-pagoda-face',(x,y,h+4.1),(x+10,y-22,h+4.4),43),
 ('nawon-five-story-pagoda-slope',(x+1,y,h+3.4),(x+29,y+5,h+22),42)]:
 cam.location=place;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(name+'.jpg')).resolve())
 bpy.ops.render.render(write_still=True)
