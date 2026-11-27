"""Actual Cycles stills with base project DSM; no added interactive routes or objects."""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector
model,patch,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(model.resolve()));scene=bpy.context.scene;D=json.loads(patch.read_text())
E,N,z,a=scene['placement'];c,s=math.cos(a),math.sin(a)
v=[(x*c+y*s,-x*s+y*c,h-z) for x,y,h in D['v']]
mesh=bpy.data.meshes.new('Existing DSM project patch');mesh.from_pydata(v,[],D['f']);mesh.update()
gray=bpy.data.materials.new('Proof-only preview color for existing DSM');gray.use_nodes=True;p=gray.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.20,.23,.133,1);p.inputs['Roughness'].default_value=.87
gray.diffuse_color=(.20,.23,.133,1);mesh.materials.append(gray)
obj=bpy.data.objects.new('Existing DSM proof only',mesh);scene.collection.objects.link(obj)
world=bpy.data.worlds.new('Actual Blender render background');world.use_nodes=True;scene.world=world
ns=world.node_tree.nodes;sky=ns.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=.67;sky.sun_rotation=1.29;sky.sun_disc=False
ns.get('Background').inputs[1].default_value=.42;world.node_tree.links.new(sky.outputs[0],ns.get('Background').inputs[0])
l=bpy.data.lights.new('Late autumn exhibition light','SUN');l.energy=2.1;l.angle=.10;l.color=(1,.91,.78)
o=bpy.data.objects.new(l.name,l);scene.collection.objects.link(o);o.rotation_euler=Vector((.20,.58,-.78)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Exterior only proof camera',bpy.data.cameras.new('Exterior Proof Lens'));scene.collection.objects.link(cam);scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=23;scene.cycles.use_denoising=False;scene.render.resolution_x=1430;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91;scene.view_settings.view_transform='AgX'
for name,eye,target,length in [('arrival',(-5.4,-27.8,4.3),(2.9,-2.1,2.4),31),('alley',(7.95,-13.65,2.5),(10.75,2.18,3.25),35)]:
 cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=length
 scene.render.filepath=str((out/('daldongnae-'+name+'-blender.jpg')).resolve());bpy.ops.render.render(write_still=True)
