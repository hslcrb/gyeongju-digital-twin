"""Two Cycles views on the terrain. Reference imagery is never used as texture."""
import argparse,importlib.util,json,math,random,struct,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('metrics','terrain','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--forest',type=Path);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True);m=json.loads(a.metrics.read_text())
src=importlib.util.spec_from_file_location('g',a.ground_script);g=importlib.util.module_from_spec(src);src.loader.exec_module(g)
# Blender glTF import respects the current unit scale; the sampler expects the same
# unit scale as the empty authoring scene. Change only in this transient render.
bpy.context.scene.unit_settings.scale_length=1
ray=g.from_asset(a.terrain,lambda n:'DSM' in n)
bpy.context.scene.unit_settings.scale_length=1000
bpy.context.view_layer.update()
# Explicitly scale the anchor once; leave model world metres intact.
root=bpy.data.objects[m['focusNode']];root.matrix_world=Matrix.Scale(1000,4)@root.matrix_world
x,y=m['centerXYM'];h=m['visualBaseM']
q=(m['inlayRect'][2]-m['inlayRect'][0])*500
xs=sorted([x+i*2.2 for i in range(-48,49)]+[x-q,x+q])
ys=sorted([y+i*2.2 for i in range(-48,49)]+[y-q,y+q])
V=[];F=[]
for w in ys:
 for u in xs:
  hit=ray.ray_cast((u,w,2500),(0,0,-1),4000)[0];V.append((u,w,hit.z if hit else h-12))
for j in range(len(ys)-1):
 for i in range(len(xs)-1):
  if abs((xs[i]+xs[i+1])*.5-x)<q and abs((ys[j]+ys[j+1])*.5-y)<q:continue
  b=j*len(xs)+i;c=b+len(xs);F += [(b,b+1,c),(c,b+1,c+1)]
me=bpy.data.meshes.new('Regional DSM verification context');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o)
for name,rgb in [('park lawn',(.151,.193,.076)),('warm autumn lawn',(.211,.245,.091)),('lawn highlight',(.231,.262,.115)),('earth',(.192,.216,.093))]:
 k=bpy.data.materials.new(name);k.diffuse_color=(*rgb,1);k.use_nodes=True;k.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*rgb,1);me.materials.append(k)
for z in me.polygons:
 p,q,_=z.center
 z.use_smooth=True;z.material_index=min(3,int(max(0,1.7+(math.sin(p*.032+q*.08)+math.cos(q*.027-p*.063))*.77)))

# Optional render-only context uses covered ESA cells, not real individual tree positions.
if a.forest:
 rng=random.Random(9027);data=a.forest.read_bytes()
 sig,version,cols,rows,x0,y0,cell,*more=struct.unpack_from('<4s12i',data);assert sig==b'GFOR'
 tv=[];tf=[];tm=[]
 for v in range(-11,18):
  for u in range(-15,16):
   if rng.random()<.16:continue
   e=x+u*5.4+rng.uniform(-2.0,2.0);n=y+v*5.1+rng.uniform(-2.1,2.1)
   if math.hypot(e-x,n-y)<16 or n-y<-5:continue
   i,j=math.floor((e-x0)/cell),math.floor((n-y0)/cell);idx=j*cols+i
   if not (0<=i<cols and 0<=j<rows and (data[52+(idx//8)]>>(idx%8))&1):continue
   hit=ray.ray_cast((e,n,2500),(0,0,-1),4000)[0]
   if hit is None:continue
   h0=hit.z;h1=rng.uniform(6.8,13)
   def leafrow(ce,cn,lo,hi,r,phase,k,tip=.28):
    z=len(tv);N=8
    for dep,rh in [(lo,r*.59),(lo+(hi-lo)*.30,r),(lo+(hi-lo)*.68,r*.69),(hi,r*tip)]:
     for j in range(N):
      q=math.tau*j/N+phase;rr=rh*(.73+.43*rng.random())
      tv.append((ce+rr*math.cos(q),cn+rr*math.sin(q),dep+rr*.085*rng.uniform(-1,1)))
    for j in range(3):
     for i in range(N):
      a=z+j*N+i;b=z+j*N+(i+1)%N;tf.append((a,b,b+N,a+N));tm.append(k)
    tf.append(tuple(z+3*N+i for i in range(N)));tm.append(k)
   leafrow(e,n,h0,h0+h1*.87,.18,0,0,.32)
   for z0,r0 in [(h1*.37,2.06),(h1*.55,2.51),(h1*.70,2.11),(h1*.85,1.50)]:
    leafrow(e+rng.uniform(-.45,.45),n+rng.uniform(-.50,.50),h0+z0,h0+min(h1,z0+h1*.34),r0*rng.uniform(.85,1.26),rng.random(),rng.randint(1,4))
 forest=bpy.data.meshes.new('ESA staging woods – samples not individual surveyed trees');forest.from_pydata(tv,[],tf);forest.update()
 fo=bpy.data.objects.new(forest.name,forest);bpy.context.collection.objects.link(fo)
 for name,c in enumerate([(.128,.081,.051),(.061,.111,.041),(.078,.143,.052),(.042,.084,.031),(.103,.159,.051)]):
  m0=bpy.data.materials.new('Staging wood '+str(name));m0.use_nodes=True;m0.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);forest.materials.append(m0)
 for poly,k in zip(forest.polygons,tm):poly.material_index=k;poly.use_smooth=True
s=bpy.context.scene;bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=360;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.84,.58,.17));sun=bpy.context.object;sun.data.energy=3.10;sun.data.color=(1,.92,.79);sun.data.angle=.09
s.world=bpy.data.worlds.new('Mild autumn sunlight');s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.48,.65,.91,1);bg.inputs[1].default_value=.49
for name in ['granite','darkstone','capstone','railgranite','grass','inlay']:
 mat=bpy.data.materials.get(name)
 if not mat or not mat.use_nodes:continue
 nd=mat.node_tree.nodes;lk=mat.node_tree.links
 tex=nd.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=92 if name not in ('grass','inlay') else 33
 tex.inputs['Detail'].default_value=3;tex.inputs['Roughness'].default_value=.77
 coord=nd.new('ShaderNodeTexCoord');lk.new(coord.outputs['Object'],tex.inputs['Vector'])
 bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.30;bump.inputs['Distance'].default_value=.021 if name not in ('grass','inlay') else .038
 lk.new(tex.outputs['Fac'],bump.inputs['Height']);lk.new(bump.outputs['Normal'],nd['Principled BSDF'].inputs['Normal'])
s.render.engine='CYCLES';s.cycles.samples=30;s.cycles.use_denoising=False;s.render.resolution_x=1250;s.render.resolution_y=800;s.render.resolution_percentage=100
# Separate fill for the shallow bas-relief while retaining stone cast shadows.
bpy.ops.object.light_add(type='AREA');fill=bpy.context.object
fill.location=(x+8.6,y-3.33,h+1.83)
fill.rotation_euler=(Vector((x+7.23,y-4.14,h+.60))-fill.location).to_track_quat('-Z','Y').to_euler()
fill.data.energy=42;fill.data.size=.26;fill.data.color=(1,.93,.82)
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
for name,target,place,lens in [
 ('kim-yusin-tomb-precinct',(x,y,h+3.05),(x+10,y-27,h+5.65),43),
 ('kim-yusin-tomb-hoseok',(x+7.25,y-4.16,h+.626),(x+8.16,y-4.55,h+.63),24)]:
 fill.hide_render=name!='kim-yusin-tomb-hoseok';cam.location=place;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(name+'.jpg')).resolve())
 bpy.ops.render.render(write_still=True)
