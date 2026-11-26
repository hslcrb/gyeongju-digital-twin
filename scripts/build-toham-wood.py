"""Editable Jun-2023-photo-informed shrub/young-tree section in the actual mapped park."""
import bpy,sys,math,json,os,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Polygon,Point,LineString
from shapely.prepared import prep
D,SRC,O=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
D=json.loads(D.read_text());G=next(iter(json.loads(SRC.read_text()).values()))
bpy.ops.wm.read_factory_settings(use_empty=True)
BV=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def z(x,y):
 h,*_=BV.ray_cast((x,y,1800),(0,0,-1),2100)
 assert h is not None,(x,y)
 return h.z
def group(n):
 C=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(C);return C
C=[group(n) for n in ['01 관목과 나이가 어린 수관 · 실제 낱잎·줄기', '02 원경용 같은 뿌리와 연속 풀잎','03 기존 Copernicus DSM·카메라 (웹 제외)']]
P=Polygon(D['patch']['outer'],D['patch']['holes'])
guard=[(LineString(a['coords']),a['buffer']) for a in D['sourcePaths']]
X,Y=D['referenceCoordinate'];Z=z(X,Y)
root=bpy.data.objects.new('toham-woody-slope-focus',None);C[0].objects.link(root);root.location=(X/1000,Y/1000,Z/1000)
root['survey_scope']='Public 2023 photo + marked ortho woody cap; not exact stem or species inventory';root['untouched_base']=True
assets=[root]
def p0(x,y,h):return ((x-X)/1000,(y-Y)/1000,(h-Z)/1000)
def material(n,r):
 m=bpy.data.materials.new(n);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=r
 c=m.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='Col';m.node_tree.links.new(c.outputs['Color'],bs.inputs['Base Color'])
 return m
F=material('낱잎 · 목질 가지와 풀잎 정점색',.82);Con=material('기존 원 DSM에 포함된 지면색',.90)
def geom(name,v,faces,colors,mat=F,context=False):
 m=bpy.data.meshes.new(name);m.from_pydata([p0(*x) if context else tuple(Vector(x)*.001) for x in v],[],faces);m.update()
 c=m.color_attributes.new(name='Col',domain='POINT',type='FLOAT_COLOR')
 for i,q in enumerate(colors):c.data[i].color=(*q,1)
 m.materials.append(mat);return m
def rings(a,b,r,rr,n):
 u=(b-a).normalized();p=u.cross(Vector((.17,.71,.43))).normalized();q=u.cross(p).normalized()
 return [o+R*(math.cos(k*math.tau/n)*p+math.sin(k*math.tau/n)*q) for o,R in [(a,r),(b,rr)] for k in range(n)]
def plant(k,far):
 V=[];faces=[];cols=[]
 def add(v,f,c):
  a=len(V);V.extend(map(tuple,v));faces.extend(tuple(a+i for i in q) for q in f);cols.extend(c)
 def branch(a,b,r,rr,n):
  a,b=Vector(a),Vector(b)
  pts=rings(a,b,r,rr,n)
  shade=[(.088+.014*(i%4),.045+.010*(i%4),.020+.007*(i%4)) for i in range(len(pts))]
  add(pts,[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],shade)
 up=Vector((0,0,1));rg=random.Random(50178+k*5867)
 if k==3:
  # Narrow ribbon blades, same contours/collars where an individual blade exists at both distances.
  for i in range(19):
   r=random.Random(6984+i*731);a=i*2.39996+r.uniform(-.355,.355);u=Vector((math.cos(a),math.sin(a),0));v=Vector((-u.y,u.x,0))
   start=u*r.uniform(.00,.105);height=r.uniform(.09,.36);L=r.uniform(.105,.235)
   W=r.uniform(.006,.014)*(1.19 if far else 1)
   if far and i%3==1:continue
   p1=start+u*L*.11+up*height*.46;p2=start+u*L*.42+up*height*.82;end=start+u*L+up*height*.94
   green=[(.030,.074,.007),(.047,.114,.009),(.069,.169,.019),(.091,.205,.029),(.133,.232,.036)]
   if far:add([start-v*W*.34,start+v*W*.35,p2-v*W*.83,p2+v*W*.83,end],[(0,1,2),(1,3,2),(2,3,4)],[green[0],green[0],green[3],green[3],green[-1]])
   else:add([start-v*W*.34,start+v*W*.35,p1-v*W,p1+v*W,p2-v*W*.68,p2+v*W*.68,end],[(0,1,2),(1,3,2),(2,3,4),(3,5,4),(4,5,6)],
            [green[0],green[0],green[1],green[2],green[3],green[3],green[4]])
  return geom('TohamGrass_'+str(far),V,faces,cols)
 H=[.73,1.16,2.35][k];S=[.48,.69,1.02][k]
 main=Vector((rg.uniform(-.15,.15),rg.uniform(-.15,.15),0))
 trunk=[Vector((0,0,0)),main*.28+up*H*.35,main*.65+up*H*.71,main+up*H*.96]
 for i in range(3):
  thick=H*(.028 if k==2 else .029)*(1-.26*i)
  branch(trunk[i],trunk[i+1],thick,thick*.56,9 if not far else 6)
 # Woody young trees express one main fork; the low view's blanks are planted shrub canopies.
 leafSites=[]
 for i in range(12):
  a=i*2.39996+rg.uniform(-.31,.32);u=Vector((math.cos(a),math.sin(a),0));v=Vector((-u.y,u.x,0))
  h=i/11;pos=main*h+up*H*(.20+h*.55 if k==2 else .065+h*.49)
  stay=.63+ .52*math.sin(h*math.pi)*rg.uniform(.74,1.19)
  L=S*stay
  M=pos+u*L*.62+up*H*rg.uniform(.18,.27);end=pos+u*L+up*H*rg.uniform(.30,.45)
  thick=H*(.015 if k==2 else .015)*(1-.56*h)
  branch(pos,M,thick,thick*.65,7 if not far else 4)
  branch(M,end,thick*.66,thick*.13,6 if not far else 4)
  for j in range(5):
   med=M.lerp(end,(j+.3)/5);dx=(1.-h*.65)*S
   bend=rg.uniform(.15,.37)*dx;out=med+v*(1-2*(j%2))*bend+u*rg.uniform(.08,.27)*dx+up*H*rg.uniform(.06,.17)
   if not far:branch(med,out,thick*.21,thick*.039,4)
   leafSites.append((out,u,v,S*rg.uniform(.53,.84)))
 for i,(p,ds,ms,S0) in enumerate(leafSites):
  for j in range(19):
   if far and j%3:continue
   r=random.Random(127784+k*5037+i*12931+j*159);a=r.random()*math.tau;d=Vector((math.cos(a),math.sin(a),r.uniform(-.10,.63)));d.normalize()
   v=d.cross(up).normalized()
   sx=r.uniform(-.20,.20)*S0;sy=r.uniform(-.34,.34)*S0;sz=r.uniform(-.20,.18)*S0
   base=p+ds*sx+ms*sy+up*sz
   L=r.uniform(.078,.158)*(.84 if k==0 else 1.0 if k==1 else 1.26);wake=L*(.53 if far else .355)
   t=base+d*L*.51;bend=t+up*L*.135;tip=base+d*L
   c=(.036,.111,.013) if k==0 else (.074,.180,.026) if k==1 else (.051,.143,.020)
   M=r.uniform(.66,1.35);pallet=[tuple(ch*M*q for ch in c) for q in (.69,.92,1.29,.96,1.11)]
   add([base,t+v*wake,tip,t-v*wake,bend],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],pallet)
 return geom('TohamStem_'+str(k)+'_'+str(far),V,faces,cols)
near=[plant(k,False) for k in range(4)];far=[plant(k,True) for k in range(4)]
for i,m in enumerate(far):
 o=bpy.data.objects.new('TohamFarPrototype_'+str(i),m);C[1].objects.link(o);o.parent=root;o.hide_render=True;assets.append(o)
R=[max(math.hypot(v.co.x,v.co.y) for v in m.vertices)*1000 for m in near]
stored=[];batches={};r=random.Random(201371)
def place(x,y,k,m,rotation,container):
 idx=(k,math.floor((x-X)/8),math.floor((y-Y)/8))
 b=batches.get(idx)
 if b is None:
  b=bpy.data.objects.new('TohamPlantBucket_%d_%d_%d'%idx,None);C[container].objects.link(b);b.parent=root
  b.location=p0(X+(idx[1]+.5)*8,Y+(idx[2]+.5)*8,Z);assets.append(b);batches[idx]=b
 h=z(x,y)
 o=bpy.data.objects.new(f'TohamStem_{k}_{len(stored)}',near[k]);C[container].objects.link(o);o.parent=b
 o.location=Vector(p0(x,y,h-.022))-b.location
 o.rotation_euler=(0,0,rotation);o.scale=m;assets.append(o);stored.append([x,y,h,k,*m])
 return o
safety=[]
for t in D['plants']:
 x,y=t['xy'];k=t['archetype'];p=Point(x,y);s=t['scale']
 clear=min(p.distance(l)-b for l,b in guard);d=min(clear,P.boundary.distance(p))
 fac=min(r.uniform(.88,1.08),(d-.10)/(R[k]*s))
 if fac<.67:continue
 place(x,y,k,(s*fac,s*fac,s),r.random()*math.tau,0);safety.append([x,y,k,R[k]*s*fac,clear])
# Herbaceous infill exists in the photos, kept distinct from the overhead source's marked tree crowns.
grid=.46;a,b,c,d=P.bounds;inside=prep(P.buffer(-.35))
for i in range(math.floor(a/grid),math.ceil(c/grid)):
 for j in range(math.floor(b/grid),math.ceil(d/grid)):
  x=(i+r.uniform(.10,.91))*grid;y=(j+r.uniform(.10,.89))*grid;p=Point(x,y)
  if not inside.covers(p):continue
  if min(p.distance(l)-q for l,q in guard)<.43:continue
  if r.random()>.60+.20*math.sin(x*.34+y*.42)+.14*math.cos(y*.72-x*.31):continue
  s=r.uniform(.62,1.19)
  place(x,y,3,(s,s,s),r.random()*math.tau,1)
ctx=bpy.data.objects.new('Reference_only_Original_Copernicus_DSM',geom('OldDSM',G['v'],G['f'],G['rgb'],Con,True))
C[2].objects.link(ctx);ctx.parent=root
for f in ctx.data.polygons:f.use_smooth=True
bpy.ops.object.select_all(action='DESELECT')
for o in assets:o.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(O/'toham-woody-slope.raw.glb'),use_selection=True,export_format='GLB',export_gpu_instances=True,export_yup=True,export_extras=True,export_vertex_color='MATERIAL')
for o in assets:
 if o.name.startswith('TohamFarPrototype_'):o.hide_set(True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=28;S.cycles.use_denoising=False
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=94;S.render.resolution_x=1120;S.render.resolution_y=720
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.world=bpy.data.worlds.new('능선의 초여름 낮');S.world.use_nodes=True;BG=S.world.node_tree.nodes.get('Background');BG.inputs[0].default_value=(.46,.66,.86,1);BG.inputs[1].default_value=.66
sun=bpy.data.lights.new('사광','SUN');sun.energy=4.25;sun.angle=.17;ob=bpy.data.objects.new('사광',sun);C[2].objects.link(ob);ob.rotation_euler=Vector((.52,-.46,-.72)).to_track_quat('-Z','Y').to_euler()
def cam(n,a,b,l):
 d=bpy.data.cameras.new(n);d.clip_start=.00008;d.clip_end=5;d.lens=l;ob=bpy.data.objects.new(n,d);C[2].objects.link(ob)
 ob.location=Vector(a)*.001;ob.rotation_euler=(Vector(b)*.001-ob.location).to_track_quat('-Z','Y').to_euler();return ob
p,q=D['detailCoordinate'];h=z(p,q)
cams=[('slope',cam('토함산 수목경관숲 상단 묘사',[X+5,Y-23,z(X+5,Y-23)+6.2],[X-4,Y+3,Z+1.29],39)),
      ('leaves',cam('낮은 관목과 어린 수관의 줄기·낱잎',[p+2.8,q-3.55,z(p+2.8,q-3.55)+1.68],[p-.50,q+.46,h+1.08],41))]
S.camera=cams[0][1];bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/'toham-woody-slope.blend'),compress=True)
(O/'toham-metrics.json').write_text(json.dumps(dict(center=[X,Y,Z],detail=[p,q,h],roots=safety,counts=[sum(x[3]==j for x in stored) for j in range(4)],batches=len(batches),farPolys=[len(p.polygons) for p in far],nearPolys=[len(p.polygons) for p in near]),ensure_ascii=False,indent=2)+'\n')
if '--render' in sys.argv:
 for n,c in cams:
  S.camera=c;S.render.filepath=str(O/f'toham-woody-{n}.jpg');bpy.ops.render.render(write_still=True)
