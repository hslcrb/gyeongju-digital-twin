"""Two Cycles views on the terrain. Reference imagery is never used as texture."""
import argparse,importlib.util,json,math,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('metrics','terrain','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True);m=json.loads(a.metrics.read_text())
src=importlib.util.spec_from_file_location('g',a.ground_script);g=importlib.util.module_from_spec(src);src.loader.exec_module(g)
ray=g.from_asset(a.terrain,lambda n:n.startswith('terrain'))
bpy.context.view_layer.update()
# Explicitly scale the anchor once; leave model world metres intact.
root=bpy.data.objects[m['focusNode']];root.matrix_world=Matrix.Scale(1000,4)@root.matrix_world
x,y=m['centerXYM'];h=m['visualBaseM']
xs=[x+i*3 for i in range(-55,56)]
ys=[y+i*3 for i in range(-58,59)]
V=[];F=[]
for w in ys:
 for u in xs:
  q=ray.ray_cast((u,w,2500),(0,0,-1),4000)[0];V.append((u,w,q.z if q else h-12))
for j in range(len(ys)-1):
 for i in range(len(xs)-1):
  b=j*len(xs)+i;c=b+len(xs);F += [(b,b+1,c),(c,b+1,c+1)]
me=bpy.data.meshes.new('Regional DSM verification context');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o)
for name,rgb in [('park lawn',(.17,.196,.073)),('warm surface',(.284,.245,.170)),('worn dust',(.316,.276,.204)),('earth',(.234,.207,.152))]:
 k=bpy.data.materials.new(name);k.diffuse_color=(*rgb,1);k.use_nodes=True;k.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*rgb,1);me.materials.append(k)
for z in me.polygons:
 p,q,_=z.center
 z.use_smooth=True;z.material_index=min(3,int(max(0,1.7+(math.sin(p*.032+q*.08)+math.cos(q*.027-p*.063))*.77)))
s=bpy.context.scene;bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=320;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.52,-.59,.31));sun=bpy.context.object;sun.data.energy=2.91;sun.data.color=(1,.92,.79);sun.data.angle=.097
s.world=bpy.data.worlds.new('Mild autumn sunlight');s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.62,.72,.84,1);bg.inputs[1].default_value=.46
s.render.engine='CYCLES';s.cycles.samples=22;s.cycles.use_denoising=False;s.render.resolution_x=1300;s.render.resolution_y=820;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
dx,dy=m['frontWorldUnit'];ux,uy=dy,-dx
def orient(u,v,z):return (x+ux*u+dx*v,y+uy*u+dy*v,h+z)
for name,target,place,lens,night in [
 ('sorabol-cultural-hall-front',orient(-1,5,5),orient(-12,72,14.1),34,False),
 ('sorabol-cultural-hall-dusk',orient(0,6,4.3),orient(30,70,24),36,True)]:
 if night:
  sun.data.energy=.22;sun.data.color=(.48,.61,1)
  bg.inputs[0].default_value=(.092,.132,.245,1);bg.inputs[1].default_value=.48
  for i in range(10):
   u=(i-4.5)*5.0;loc=orient(u,21.8,1.28);pt=orient(u,11.8,6.7)
   bpy.ops.object.light_add(type='SPOT',location=loc)
   spot=bpy.context.object;spot.rotation_euler=(Vector(pt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
   spot.data.color=(1,.59,.19);spot.data.energy=2900;spot.data.spot_size=.83;spot.data.spot_blend=.73;spot.data.shadow_soft_size=.2
  s.cycles.samples=28
 cam.location=place;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(name+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
