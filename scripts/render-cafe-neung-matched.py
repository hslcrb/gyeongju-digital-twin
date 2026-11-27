"""Matched pre-existing host and photo-matched mesh frontage, from project scene triangles."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector,Matrix
b,ctx,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
d=json.loads(ctx.read_text())
def mat(k,rgb):
 m=bpy.data.materials.new(k);m.diffuse_color=(*rgb,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*rgb,1);n.inputs['Roughness'].default_value=.88;return m
for stage in ['before','after']:
 if stage=='before':bpy.ops.wm.read_factory_settings(use_empty=True)
 else:
  bpy.ops.wm.open_mainfile(filepath=str(b.resolve()));r=bpy.data.objects.get('cafe-neung-frontage-anchor');r.matrix_world=Matrix.Identity(4);bpy.context.view_layer.update()
 s=bpy.context.scene
 look={'terrainland':(.296,.287,.255),'building-facadesfacade_cream':(.59,.568,.491),'building-facadesfacade_grey':(.43,.427,.393),'building-facadesfacade_ochre':(.466,.380,.228),'building-facadesfacade_white':(.651,.642,.586),'flat-roofsroof_dark':(.131,.145,.151),'flat-roofsroof_warm':(.246,.235,.209),'mapped-or-inferred-pitchtile':(.152,.168,.173)}
 for group,items in d['models'].items():
  for o in items:
   n=o['name'];tris=o['tris'];mesh=bpy.data.meshes.new(n);mesh.from_pydata([v for t in tris for v in t],[],[(i,i+1,i+2) for i in range(0,len(tris)*3,3)]);mesh.update()
   ob=bpy.data.objects.new(n,mesh);s.collection.objects.link(ob);mesh.materials.append(mat(n,look.get(n,(.145,.156,.155))))
 target=Vector((0.0,0.04,1.69));eye=Vector((0,-7.55,2.72))
 bpy.ops.object.camera_add(location=eye)
 cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=21.75;cam.data.clip_start=.06;cam.data.clip_end=200;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler();s.camera=cam
 bpy.ops.object.light_add(type='SUN',rotation=(.525,-.42,-.50));bpy.context.object.data.energy=2.7;bpy.context.object.data.angle=.145
 s.world=bpy.data.worlds.new('Soft cloud blue');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.53,.67,.88,1);bg.inputs[1].default_value=.61
 s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.resolution_x=1190;s.render.resolution_y=560;s.render.resolution_percentage=100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
 s.render.filepath=str((out/f'cafe-neung-public-{stage}.jpg').resolve());bpy.ops.render.render(write_still=True)
