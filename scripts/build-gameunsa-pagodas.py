"""Gameunsa's two documented public pagoda exteriors and a narrow 30 m DSM inset."""
import math,random,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
src,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
data=json.loads(src.read_text());east,west=data['pagodas'];region=data['plateauExtentEN']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
rng=random.Random(112)
def mat(name,color,rough=.89,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 return m
rocks=[mat('Gameunsa weathered stone %02d'%i,(c,c*.94,c*.838)) for i,c in enumerate((.235,.283,.322,.358,.398,.436,.472))]
mortar=mat('Gameunsa shadow in masonry joint',(.17,.165,.145))
metal=mat('Modern visible finial rod',(.19,.202,.192),.42,.40)
guard=mat('Public-reference interpretation: low turquoise pagoda barrier',(.054,.246,.187),.87)
pathmat=mat('Mapped Gameunsa footpath, surface approximation',(.24,.176,.107))
grass=mat('Gameunsa grass and soil edge',(1,1,1),.87)
node=grass.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='GameunsaBackdrop'
grass.node_tree.links.new(node.outputs['Color'],grass.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
originW=west['center'];originE=east['center']
yaw=math.atan2(originE[1]-originW[1],originE[0]-originW[0])
co,si=math.cos(yaw),math.sin(yaw)
def sm(a):
 t=max(0,min(1,a));return t*t*(3-2*t)
class Pieces:
 def __init__(self):self.v=[];self.f=[];self.m=[]
 def add(self,verts,faces,m):
  start=len(self.v);self.v.extend(verts);self.f.extend(tuple(start+j for j in f) for f in faces)
  self.m.extend([m]*len(faces) if isinstance(m,int) else m)
 def slab(self,x,y,z0,z1,a,b=None,cap=None,k=None):
  b=a if b is None else b
  A,B=(a,b) if cap is None else cap
  v=[(x+sx*w/2,y+sy*d/2,z) for z,w,d in [(z0,a,b),(z1,A,B)] for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  k=rng.choices(range(7),weights=(1,2,4,6,5,3,2))[0] if k is None else k
  self.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
 def pole(self,z0,z1,r,rt,k):
  n=10
  v=[(radius*math.cos(j*math.tau/n),radius*math.sin(j*math.tau/n),z) for z,radius in ((z0,r),(z1,rt)) for j in range(n)]
  self.add(v,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],k)
 def roofCap(self,z0,z1,span,top):
  n=8;v=[]
  for t in (0,.16,.33,.56,.77,1.):
   a=(span+(top-span)*t)/2
   for k in range(4):
    for j in range(n):
     u=j/n*2-1
     x,y=[(u*a,-a),(a,u*a),(-u*a,a),(-a,-u*a)][k]
     z=z0+(z1-z0)*t+.095*(1-t)*u**2+.014*math.sin(j*2.3+k)
     v.append((x,y,z))
  f=[]
  for r in range(5):
   for j in range(4*n):
    a=r*4*n+j;b=r*4*n+(j+1)%(4*n)
    f.append((a,b,b+4*n,a+4*n))
  self.add(v,f,[3+(1 if (j//8+j//32)%4==1 else 0) for j,_ in enumerate(f)])
 def make(self,name,transform,mats):
  me=bpy.data.meshes.new(name);me.from_pydata([tuple(x*.001 for x in transform(*w)) for w in self.v],[],self.f);me.update()
  ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob)
  for m in mats:me.materials.append(m)
  for face,ind in zip(me.polygons,self.m):face.material_index=ind
  return ob
def pieces(t):
 x0,y0=t['center'];z=t['base'];key=t['key'].capitalize()
 transform=lambda x,y,h:(x0+x*co-y*si,y0+x*si+y*co,z+h)
 sections={k:Pieces() for k in ('Two_tier_pedestal','Stone_wall_blocks','Eaves_and_beds','Finial')}
 block,wall,roof,fin=sections.values()
 # Foundation depths are modelling allowances, not underground remains.
 for z0,z1,w,a in ((-.55,.19,6.66,6.55),(.19,.42,6.55,6.27),(.42,.56,6.29,6.06),(.56,.76,6.03,5.62),
                    (.76,.86,5.68,5.65),(1.20,1.32,5.59,5.80),(1.32,1.51,5.83,6.06),
                    (1.51,1.67,6.04,5.38),(1.67,1.77,5.38,5.03),(2.51,2.62,4.82,5.15),(2.62,2.82,5.19,5.43)):
  block.slab(0,0,z0,z1,w,cap=(a,a))
 def jointed(a,z0,z1,cols):
  wall.slab(0,0,z0,z1,a-.045,k=7)
  for k in range(4):
   for j in range(cols):
    width=a/cols-.014;pos=(j+.5-cols/2)*(a/cols)
    xx,yy=(-a/2+.009,pos) if k==0 else ((a/2-.009,pos) if k==1 else ((pos,-a/2+.009) if k==2 else (pos,a/2-.009)))
    wall.slab(xx,yy,z0+.012,z1-.013,.071 if k<2 else width,width if k<2 else .071,k=rng.randint(2,6))
   for q in (-1,1):
    x,y=((k*2-1)*(a/2-.105),q*(a/2-.11)) if k<2 else (q*(a/2-.11),((k-2)*2-1)*(a/2-.105))
    wall.slab(x,y,z0,z1,.22,.22,k=rng.randint(3,5))
 jointed(5.48,.86,1.20,4);jointed(4.77,1.77,2.51,4)
 for base,ceiling,w,edge in [(2.82,5.02,3.62,6.62),(5.90,7.72,2.77,5.10),(8.42,9.67,2.14,4.15)]:
  jointed(w,base,ceiling,3)
  bed=(5.90 if base<3 else 8.42 if base<7 else 10.47)-ceiling
  for k in range(5):
   bottom=ceiling+k*bed*.106
   s=edge-(4-k)*bed*.26
   roof.slab(0,0,bottom,bottom+bed*.083,s,cap=(s+.10,s+.10),k=rng.randint(2,5))
  roof.roofCap(ceiling+bed*.512,ceiling+bed,edge,w*.76)
 fin.slab(0,0,10.46,10.76,1.44,cap=(1.28,1.28),k=4)
 fin.slab(0,0,10.76,10.97,1.1,cap=(.82,.82),k=4)
 fin.slab(0,0,10.98,11.14,.73,cap=(.53,.53),k=3)
 fin.pole(11.13,13.4,.046,.020,8)
 for k,b in sections.items():b.make('Gameunsa_'+key+'_'+k,transform,[*rocks,mortar,metal])
 # Photos show low modern teal rail around each separate plinth.
 # Scale and offset are illustrative, not surveyed or a statement about access.
 fence=Pieces()
 for q in (-1,1):
  for z0,dz in ((.28,.055),(.46,.058),(.65,.062)):
   fence.slab(q*4.10,0,z0,z0+dz,.042,8.2,k=0)
   fence.slab(0,q*4.10,z0,z0+dz,8.2,.042,k=0)
  for i in range(13):
   r=-4.10+i*8.20/12
   fence.slab(q*4.10,r,.12,.74 if i%3==0 else .69,.062,.062,k=0)
   if 0<i<12:fence.slab(r,q*4.10,.12,.74 if i%3==0 else .69,.062,.062,k=0)
 fence.make('Gameunsa_'+key+'_Photo_reference_outer_guard',transform,[guard])
for dataT in (east,west):pieces(dataT)
h=data['terrainVisualM'];m=Pieces();ax,ay,bx,by=region;step=data['extentStepM']
m.v=[(ax+i*step,ay+j*step,z) for j,row in enumerate(h) for i,z in enumerate(row)]
for j in range(len(h)-1):
 for i in range(len(h[0])-1):
  a=j*len(h[0])+i;b=a+len(h[0])
  m.f.extend(((a,a+1,b+1),(a,b+1,b)));m.m.extend((0,0))
local=m.make('Gameunsa_DSM_PhysicalInset',lambda *w:w,[grass])
vc=local.data.color_attributes.new(name='GameunsaBackdrop',type='FLOAT_COLOR',domain='POINT')
for k,(x,y,z) in enumerate(m.v):
 fade=sm(min(x-ax,bx-x,y-ay,by-y)/32);t=max(0,min(1,(max(0,z*.5)/920)**.64))
 terrain=(.25-.12*t,.37-.16*t,.20-.05*t)
 fleck=.011*math.sin(x*.26+y*.12)*math.sin(y*.42)
 center=(.175+fleck,.235+fleck,.078+fleck)
 vc.data[k].color=(*(a+(b-a)*fade for a,b in zip(terrain,center)),1.)
for f in local.data.polygons:f.use_smooth=True
# Route strips use only lines explicitly recorded as footways. Never draw them
# outside the approved ground inset, onto a pagoda foot or into the basin.
def ground_at(x,y):
 u=(x-ax)/step;v=(y-ay)/step;i,j=min(len(h[0])-2,max(0,int(u))),min(len(h)-2,max(0,int(v)))
 a,b=u-i,v-j;p,q,r,s=h[j][i],h[j][i+1],h[j+1][i],h[j+1][i+1]
 return p+(q-p)*a+(s-q)*b if a>=b else p+(s-r)*a+(r-p)*b
paths=Pieces()
for line in data.get('visibleFootways',[]):
 for (x,y),(u,v) in zip(line['centerline'],line['centerline'][1:]):
  count=max(1,math.ceil(math.hypot(u-x,v-y)/1.2))
  dot=math.hypot(u-x,v-y)
  if dot<.03:continue
  sx,sy=-(v-y)*.61/dot,(u-x)*.61/dot
  for j in range(count):
   a=x+(u-x)*j/count;b=y+(v-y)*j/count;c=x+(u-x)*(j+1)/count;d=y+(v-y)*(j+1)/count
   f=[(a+sx,b+sy),(a-sx,b-sy),(c-sx,d-sy),(c+sx,d+sy)]
   if not all(ax+1<i<bx-1 and ay+1<k<by-1 for i,k in f):continue
   if any(math.hypot((a+c)/2-t['center'][0],(b+d)/2-t['center'][1])<5.1 for t in (east,west)):continue
   g=[(i,k,ground_at(i,k)+.042) for i,k in f]
   paths.add(g,[(0,1,2,3)],0)
if paths.f:paths.make('Gameunsa_mapped_public_footways',lambda *v:v,[pathmat])
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str((out/'gameunsa-pagodas.raw.glb').resolve()),export_format='GLB',use_selection=True)
mid=((originE[0]+originW[0])/2,(originE[1]+originW[1])/2,34)
origin=Vector(mid)*.001
bpy.ops.object.camera_add(location=origin+Vector((.011,-.073,.024)))
cam=bpy.context.object;cam.rotation_euler=(origin-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=43
cam.data.clip_start=.0002;cam.data.clip_end=3.;scene.camera=cam
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.rotation_euler=(.68,-.56,-.74);sun.data.energy=2.70;sun.data.angle=.14
scene.world=bpy.data.worlds.new('Gameunsa coastal daylight');scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.39,.54,.71,1)
scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.66
scene.render.engine='CYCLES';scene.cycles.samples=22
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1200;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
scene.render.filepath=str((out/'gameunsa-pagodas.jpg').resolve())
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gameunsa-pagodas.blend').resolve()),compress=True)
bpy.ops.render.render(write_still=True)
