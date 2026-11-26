from pathlib import Path
from mathutils import Vector
from math import sin,cos,tau
from random import Random
import bpy,sys,json,math
src,out=map(Path,sys.argv[sys.argv.index('--')+1:][:2]);out.mkdir(parents=True,exist_ok=True)
d=json.loads(src.read_text());A=d['anchor'];r=Random(22071)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def collection(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
north=collection('01 · 도로 육지 쪽 해송 수관');south=collection('02 · 도로 해변 쪽 해송 수관')
ctx=collection('03 · 기존 해안 대조 전용 · 내보내지 않음');rig=collection('04 · Cycles 카메라와 빛')
def mat(n, rgb, rough, vertex=True,needle=False):
 m=bpy.data.materials.new(n);m.use_nodes=True; m.diffuse_color=(*rgb,1)
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=rough
 if vertex:
  o=m.node_tree.nodes.new('ShaderNodeVertexColor');o.layer_name='ShorePineTint';m.node_tree.links.new(o.outputs['Color'],b.inputs['Base Color'])
 if needle:
  b.inputs['Subsurface Weight'].default_value=.055
 return m
bark=mat('갈색·적색 수피 / branch bark',(.17,.09,.04),.94)
leaf=mat('돌려난 녹색 바늘 실잎 / real needle ribbons',(.08,.19,.043),.77,True,True)
def mesh(n,v,f,c,m,cl):
 g=bpy.data.meshes.new(n);g.from_pydata(v,[],f);g.update()
 a=g.color_attributes.new(name='ShorePineTint',type='FLOAT_COLOR',domain='POINT')
 a.data.foreach_set('color',[q for p in c for q in (*p,1.)])
 o=bpy.data.objects.new(n,g);cl.objects.link(o);o.data.materials.append(m);return o
def rndvec():
 v=Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1)))
 return v.normalized() if v.length>.0001 else Vector((0,0,1))
class Batch:
 def __init__(self):self.v=[];self.f=[];self.c=[]
 def add(self,vs,fs,cols):
  off=len(self.v);self.v+=vs;self.f.extend(tuple(i+off for i in f) for f in fs);self.c+=cols
 def stem(self,ps,rs,seg,base):
  vs=[];cs=[];fs=[]
  for j,p in enumerate(ps):
   axis=(ps[min(len(ps)-1,j+1)]-ps[max(0,j-1)]).normalized();side=axis.cross(Vector((0,1,0))).normalized();other=side.cross(axis)
   for i in range(seg):
    a=i*tau/seg;w=rs[j]*r.uniform(.82,1.13)
    vs.append(p+w*(cos(a)*side+sin(a)*other));shade=r.uniform(.64,1.36)*(1.+.14*j/len(ps))
    cs.append(tuple(k*shade for k in base))
  for j in range(len(ps)-1):
   for i in range(seg):
    a=j*seg+i;b=j*seg+(i+1)%seg;fs.append((a,b,b+seg,a+seg))
  fs+=[tuple(reversed(range(seg))),tuple((len(ps)-1)*seg+i for i in range(seg))]
  self.add(vs,fs,cs)
 def needle(self,p,axis,side,ln,w,col):
  side=side.cross(axis).normalized()*w
  mid=p+ln*.5*axis;tip=p+ln*axis-Vector((0,0,ln*.14))
  self.add([p,mid+side,tip,mid-side],[(0,1,2),(0,2,3)],[tuple(x*k for x in col) for k in (.72,1.02,1.15,.92)])
stats=[]
for ix,(sector,x,y,z,h) in enumerate(d['trees']):
 cl=north if sector==0 else south
 W=Batch(); L=Batch();root=Vector((x,y,z-.11));adult=h>9
 yaw=r.uniform(-1.15,1.1); push=Vector(((1 if sector==0 else -1)*cos(yaw),sin(yaw),0)); lean=h*r.uniform(.065,.21); wiggle=r.uniform(-.07,.13)*h
 N=Vector((push.y,-push.x,0)); baseR=h*r.uniform(.014,.019);clr=(.164,.091,.046) if r.random()<.5 else (.17,.117,.068)
 def at(t):return root+Vector((0,0,h*t))+push*(lean*(t*t+.12*t))+N*wiggle*sin(t*2.3)
 W.stem([at(t) for t in [0,.15,.33,.52,.68,.82,.91,1]], [baseR*t for t in [1.32,1,.69,.52,.33,.22,.13,.018]],9 if adult else 7,clr)
 omega=r.uniform(0,tau); crown=[] 
 for n in range(13 if adult else 8):
  t=([.39,.48,.53,.57,.62,.66,.69,.72,.76,.81,.85,.89,.95][n] if adult else .26+.7*n/8)+r.uniform(-.022,.023)
  heading=omega+2.39996*n+r.uniform(-.29,.29);direction=Vector((cos(heading),sin(heading),0))
  direction=(direction*.85+push*.34).normalized()
  width=h*(.37 if adult else .25)*(max(.18,1-(t-.49)*1.25))*r.uniform(.61,1.31)
  p=at(t); end=p+width*direction+Vector((0,0,h*r.uniform(.016,.10))); elbow=p.lerp(end,.56)+Vector((0,0,-.04*h))
  W.stem([p,elbow,end],[baseR*(.42*(1-t)+.11),baseR*.12,.005*h],6,clr)
  side=Vector((-direction.y,direction.x,0))
  for q in range(4 if adult else 3):
   hinge=elbow.lerp(end,.02+q*.23)
   qside=1 if q%2 else -1; extent=width*r.uniform(.23,.45)
   tip=hinge+side*qside*extent+direction*extent*.44+Vector((0,0,h*r.uniform(.02,.12)))
   W.stem([hinge,(hinge+tip)*.5,tip],[baseR*.18,baseR*.087,.002*h],4,clr)
   crown.append((tip,extent))
  crown.append((end,width*.29))
 crown.append((at(.965),h*.09))
 for tip,w in crown:
  for _ in range(6 if adult else 4):
   t=tip+rndvec()*r.uniform(.06,.84)*w
   t.z=tip.z+(t.z-tip.z)*.29
   axis=(rndvec()+Vector((0,0,.67))).normalized()
   fern=r.uniform(.14,.32)*(1. if adult else .64)
   tint=r.uniform(.68,1.39);col=(.057*tint,.163*tint,.026*tint)
   if r.random()<.12:col=(.082*tint,.178*tint,.032*tint)
   for q in range(13 if adult else 11):
    a=(q*2.39996+r.uniform(-.22,.22));side=Vector((cos(a),sin(a),r.uniform(-.28,.26)));direction=(axis*.57+side*.86).normalized()
    p=t+axis*(q/15)*fern
    L.needle(p,direction,rndvec(),fern*r.uniform(1.61,2.90),fern*r.uniform(.19,.28),col)
 # create one editable tree pair per real stand approximate centre
 n=f'JeonchonPine_{ix:02d}'+('_Sapling' if not adult else '_Canopy')
 wo=mesh(n+'_Bark',W.v,W.f,W.c,bark,cl);lo=mesh(n+'_Needles',L.v,L.f,L.c,leaf,cl)
 for obj in (wo,lo):
  for vertex in obj.data.vertices: vertex.co-=root
  obj.location=root
  obj['observed_scope']='Two aerial/photo-visible pine stands, replacing regional proxies only within authored polygons. Individual positions model estimates.'
 stats.append(dict(id=n,sector=sector,x=x,y=y,surface=z,height=h,needles=len(L.f)//2))
for s in d['stage']:
 title=s['name'];default=(.20,.257,.126) if 'Terrain' in title else (.52,.42,.26) if 'Dry' in title else (.37,.28,.18) if 'Wet' in title else (.059,.148,.183)
 m=mat('Reference '+title,default,.84 if '수평' not in title else .32,False)
 C=[default]*len(s['v']);ob=mesh(title,s['v'],s['f'],C,m,ctx)
 for face in ob.data.polygons: face.use_smooth=True
def camera(n,c,f,lens):
 item=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,item);rig.objects.link(o);o.location=c
 o.rotation_euler=(Vector(f)-o.location).to_track_quat('-Z','Y').to_euler();item.lens=lens;item.clip_end=520;return o
cams=[('edge',camera('A · 바다에서 보는 도로 양쪽 송림',(-65,-29,62),(30,18,25),39)),('canopy',camera('B · 송림 줄기와 치켜선 수관',(13,-40,36.5),(5,15,37.5),39))]
def light(n,ty,power,rot):
 m=bpy.data.lights.new(n,ty);o=bpy.data.objects.new(n,m);rig.objects.link(o);m.energy=power;o.rotation_euler=rot;return m
light('Afternoon Coast', 'SUN',3.0,(.54,-.51,-.91)).angle=.09
scene.world=bpy.data.worlds.new('Sky · coast render');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.65,.76,.90,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.78
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=1400;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX'
scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'jeonchon-pine-grove.blend').resolve()),compress=True)
for name,cam in ([] if '--mesh-only' in sys.argv else cams):
 scene.camera=cam;scene.render.filepath=str((out/f'jeonchon-pine-{name}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
for o in scene.objects:
 if o.type!='MESH': continue
 for v in o.data.vertices:v.co*=.001
 o.location=((o.location.x+A[0])*.001,(o.location.y+A[1])*.001,o.location.z*.001)
bpy.ops.wm.save_as_mainfile(filepath=str((out/'jeonchon-pine-grove-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'jeonchon-pine-grove-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False,export_extras=True,export_vertex_color='MATERIAL')
def toworld(v):return [(v[0]+A[0])/1000,v[2]/1000,-(v[1]+A[1])/1000]
json.dump(dict(scope='Public Jeonchon roadside grove, replacing parent regional canopy only in two image-traced polygons.',anchorMeters=A,anchorWorld=toworld([0,0,0]),lookWorld=toworld([30,18,25]),cameraWorld=toworld([-65,-29,62]),assetTrees=stats,forestReplacementPolygons=d['blockerPolys'],globeTerrainMasksToAdd=[],waterMeshChanged=False),open(out/'jeonchon-pine-grove-placement.json','w'),ensure_ascii=False,indent=2)
