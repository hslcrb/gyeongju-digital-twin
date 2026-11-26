"""Render two editorial views of the actual exterior meshes (neutral presentation ground)."""
import argparse,math,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--out',type=Path,required=True)
cfg=p.parse_args(sys.argv[sys.argv.index('--')+1:]);cfg.out.mkdir(parents=True,exist_ok=True)
o=bpy.data.objects['gyeongju-sipwonppang-1083-frontage'];o.matrix_world=Matrix.Identity(4)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=36;s.cycles.use_denoising=False
s.render.resolution_x=1080;s.render.resolution_y=900;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=89
s.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('Neutral muted sky');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.64,.77,1);w.node_tree.nodes['Background'].inputs[1].default_value=.45
def simple(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);return m
def box(n,loc,sc,m):
 bpy.ops.mesh.primitive_cube_add(size=2,location=loc);o=bpy.context.object;o.name=n;o.scale=sc;o.data.materials.append(m)
dark=simple('neutral ground',(.198,.188,.166))
box('Render-only Neutral Ground',(0,0,-.316),(24,24,.267),dark)
brick=simple('neutral slab',(.259,.230,.187));stone=simple('curb',(.445,.42,.386))
for j in range(9):
 for i in range(22):
  x=(i-11)*.67+(.335 if j%2 else 0);y=-.203-j*.334
  box('Render-only Sidewalk',(x,y,-.077),(.33,.162,.024),brick)
box('Render-only Curb',(0,-3.177,-.09),(9,.067,.052),stone)
d=bpy.data.lights.new('Warm late afternoon','SUN');d.energy=2.1;d.angle=math.radians(12);d.color=(1,.905,.762);o=bpy.data.objects.new(d.name,d);bpy.context.collection.objects.link(o);o.rotation_euler=(.48,-.49,-.37)
a=bpy.data.lights.new('Open shade','AREA');a.shape='DISK';a.size=9;a.energy=355;o=bpy.data.objects.new(a.name,a);bpy.context.collection.objects.link(o);o.location=(3,-7,6)
o.rotation_euler=(Vector((0,-.1,2.3))-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Facade analysis');c=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(c);s.camera=c
for name,pos,aim,lens in [('front',(.30,-10.8,2.51),(0,0,2.67),45),('oblique',(5.3,-7.1,3.25),(.11,.26,2.71),39)]:
 c.location=pos;c.rotation_euler=(Vector(aim)-c.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens
 s.render.filepath=str(cfg.out/f'gyeongju-sipwonppang-frontage-{name}.jpg')
 bpy.ops.render.render(write_still=True)
