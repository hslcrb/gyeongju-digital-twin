"""Build editable photoreference-derived bent stems, toothed petals, wet-area-excluded dry-bank geometry."""
import bpy,sys,math,json,os,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Polygon,Point,LineString
from shapely.prepared import prep
D,SRC,ROAD,O=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+5])
D=json.loads(D.read_text());G=next(v for k,v in json.loads(SRC.read_text()).items() if 'Copernicus_DSM' in k)
roads=json.loads(ROAD.read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
BV=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def z(x,y):
 h,*_=BV.ray_cast((x,y,800),(0,0,-1),1000)
 assert h is not None,(x,y)
 return h.z
def group(n):
 C=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(C);return C
C=[group(n) for n in ['01 북쪽 건조 비탈 · 6월 초화 실제 메시','02 원형 줄기·꽃잎 · 원거리 메시','03 원 지형과 도로 · 검수 전용']]
P=Polygon(D['clip']['outer'],D['clip']['holes'])
X,Y=D['center'];Z=z(X,Y)
root=bpy.data.objects.new('bukcheon-flower-verge-focus',None);C[0].objects.link(root);root.location=(X/1000,Y/1000,Z/1000)
root['reference_season']='June 2025; no live bloom or water-level claim';root['source_osm_river']=361265541;root['preserve_original_terrain']=True
assets=[root]
def p0(x,y,h):return ((x-X)/1000,(y-Y)/1000,(h-Z)/1000)
def material(n,r):
 m=bpy.data.materials.new(n);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=r
 c=m.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='Col';m.node_tree.links.new(c.outputs['Color'],bs.inputs['Base Color'])
 return m
F=material('꽃부리의 황색·주홍 기저와 줄기·잎',.70);Con=material('기존 도시 DSM/도로 검수용',.88)
def geom(name,v,faces,colors,mat=F,context=False):
 m=bpy.data.meshes.new(name);m.from_pydata([p0(*x) if context else tuple(Vector(x)*.001) for x in v],[],faces);m.update()
 c=m.color_attributes.new(name='Col',domain='POINT',type='FLOAT_COLOR')
 for i,q in enumerate(colors):c.data[i].color=(*q,1)
 m.materials.append(mat);return m
def proto(k,far):
 V=[];faces=[];cols=[]
 def add(v,f,c):
  a=len(V);V.extend(map(tuple,v));faces.extend(tuple(a+i for i in q) for q in f);cols.extend(c)
 u0=Vector((0,0,1));rng=random.Random(12702+k*4713)
 for j in range(2 if k!=2 else 3):
  ox,oy=((0,0),(.11,-.11),(-.10,.08))[j]
  h=rng.uniform(.35,.67)*(1-.19*j);d=Vector((rng.uniform(-.092,.085),rng.uniform(-.088,.097),0))
  def tip(t):return Vector((ox,oy,h*t))+d*t*t
  Rs=([(0,.0031),(.52,.0024),(1,.0018)] if not far else [(0,.0025),(1,.0014)])
  n=5 if not far else 3
  v=[tip(t)+Vector((r*math.cos(a*math.tau/n),r*math.sin(a*math.tau/n),0)) for t,r in Rs for a in range(n)]
  add(v,[(i*n+s,i*n+(s+1)%n,(i+1)*n+(s+1)%n,(i+1)*n+s) for i in range(len(Rs)-1) for s in range(n)],[(.055,.130,.018) if i%3 else (.109,.245,.024) for i in range(len(v))])
  for i in range(4):
   ang=i*2.39996+rng.uniform(-.5,.5);q=tip(i*.18+.12)
   au=Vector((math.cos(ang),math.sin(ang),.17));side=Vector((-au.y,au.x,0));l=rng.uniform(.063,.151)*(1-i*.09)
   if far and i not in (0,2):continue
   w=l*.124;c=q+au*l*.48;top=c+u0*.009
   add([q,c-side*w,q+au*l+u0*l*.17,c+side*w,top],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],[(.056,.129,.023),(.093,.18,.023),(.152,.259,.040),(.085,.181,.025),(.14,.257,.047)])
  if k==3: # Narrow non-bloom leaves mixed with loose natural gaps.
   continue
  center=tip(1);rad=rng.uniform(.024,.043)*(1-j*.11)
  dir1=Vector((1,0,rng.uniform(-.54,.54)));dir2=Vector((0,1,rng.uniform(-.47,.47)))
  c=[(.94,.61,.02),(.80,.279,.009),(.98,.73,.039)] if k!=1 else [(.92,.52,.009),(.72,.241,.007),(.97,.63,.018)]
  for i in range(8):
   a=i*math.tau/8+rng.uniform(-.09,.09);p=dir1*math.cos(a)+dir2*math.sin(a);q=dir1*-math.sin(a)+dir2*math.cos(a)
   rr=rad*rng.uniform(.87,1.15);w=rr*rng.uniform(.245,.37)
   if far:
    add([center+p*.18*rr,center+p*.76*rr+q*w*.80,center+p*rr+u0*rr*.18,center+p*.76*rr-q*w*.80],[(0,1,2),(0,2,3)],[c[1],c[0],c[2],c[0]])
   else:
    add([center+p*.15*rr,center+p*.68*rr+q*w*.54,center+p*.92*rr+q*w*.98-u0*rr*.13,
         center+p*rr+q*w*.53,center+p*rr*.89+q*w*.12,center+p*rr*1.05-q*w*.19,
         center+p*.92*rr-q*w*.71-u0*rr*.15,center+p*.66*rr-q*w*.57,center+p*.61*rr+u0*.20*rr],
         [(8,t,(t+1)%8) for t in range(8)],[c[1],c[0],c[2],c[2],c[0],c[2],c[2],c[0],c[0]])
  n=8 if far else 12
  disk=[center+u0*rad*.30]+[center+rad*.19*(dir1*math.cos(i*math.tau/n)+dir2*math.sin(i*math.tau/n))+u0*rad*.105 for i in range(n)]
  add(disk,[(0,i+1,(i+1)%n+1) for i in range(n)],[(.733,.234,.006)]+[(.548,.159,.006)]*n)
  if not far:
   for i in range(13):
    r=(i/13)**.68*rad*.15; ang=i*2.39996;c0=center+u0*rad*.235+(dir1*math.cos(ang)+dir2*math.sin(ang))*r
    add([c0+dir1*rad*.043,c0+dir2*rad*.04,c0+u0*rad*.079,c0-dir1*rad*.036],[(0,1,2),(1,3,2)],[(.79,.258,.009),(.55,.135,.007),(.85,.379,.016),(.70,.17,.006)])
 # Low curved leaf blades keep the undergrowth natural and avoid disconnected bare stems.
 for i in range(12):
  if far and i%3:continue
  r=random.Random(716*k+i*859+35);a=i*2.39996+r.uniform(-.3,.3)
  D=Vector((math.cos(a),math.sin(a),0));W=Vector((-D.y,D.x,0));o=D*r.uniform(.016,.085)
  mx=r.uniform(.064,.18);h=r.uniform(.06,.26);w=r.uniform(.006,.014)*(1.34 if far else 1.0)
  m=o+D*mx*.26+u0*h*.76;E=o+D*mx+u0*h*.93
  add([o-W*w*.44,o+W*w*.45,m-W*w,m+W*w,E],[(0,1,2),(1,3,2),(2,3,4)],[(.034,.105,.010),(.048,.134,.013),(.077,.195,.027),(.086,.203,.027),(.124,.237,.039)])
 return geom(('BukFar_' if far else 'BukNear_')+str(k),V,faces,cols)
near=[proto(k,False) for k in range(4)];low=[proto(k,True) for k in range(4)]
for k,m in enumerate(low):
 o=bpy.data.objects.new(f'BukFarPrototype_{k}',m);C[1].objects.link(o);o.parent=root;o.hide_render=True;assets.append(o)
sh=prep(P.buffer(-.52));a,b,c,d=P.bounds;r=random.Random(390712);s=.43;batches={};inst=[];photoRoots=[]
margins=[]
for ix in range(math.floor(a/s),math.ceil(c/s)):
 for iy in range(math.floor(b/s),math.ceil(d/s)):
  x=(ix+r.uniform(.09,.94))*s;y=(iy+r.uniform(.07,.96))*s
  if not sh.covers(Point(x,y)):continue
  edge=P.boundary.distance(Point(x,y))
  wave=.52+.28*math.sin(x*.245+y*.37)+.18*math.cos(x*.61-y*.21)
  if r.random()>min(.98,.27+wave*.33+edge*.54):continue
  k=3 if r.random()<.155+.145*math.sin(x*.361-y*.185) else r.choices((0,1,2),(7,3,6))[0]
  m=(k,math.floor(x/9),math.floor(y/9))
  if m not in batches:
   ob=bpy.data.objects.new('BukFlowerBucket_%d_%d_%d'%m,None);C[0].objects.link(ob);ob.parent=root
   ob.location=p0((m[1]+.5)*9,(m[2]+.5)*9,Z);assets.append(ob);batches[m]=ob
  group0=batches[m];o=bpy.data.objects.new(f'BukPlant_{k}_{len(inst)}',near[k]);C[0].objects.link(o);o.parent=group0
  h=z(x,y);o.location=Vector(p0(x,y,h-.019))-group0.location;o.rotation_euler=(r.uniform(-.12,.12),r.uniform(-.12,.12),r.random()*math.tau)
  sz=r.uniform(.64,1.36);o.scale=(sz*r.uniform(.79,1.21),sz*r.uniform(.85,1.20),sz);assets.append(o)
  inst.append([x,y,h,k]);margins.append(edge)
  if k!=3:photoRoots.append((math.hypot(x-D['detail'][0],y-D['detail'][1]),o,x,y,h,k,sz))
def context(name,v,faces,colors):
 if not faces:return
 o=bpy.data.objects.new(name,geom(name,v,faces,colors,Con,True));C[2].objects.link(o);o.parent=root
 for f in o.data.polygons:f.use_smooth=True
context('Reference_only_Original_Copernicus_DSM',G['v'],G['f'],G['rgb'])
for name,g in roads.items():
 if len(g['v']):
  color=(.10,.096,.088) if 'Asphalt' in name else (.136,.133,.123)
  context('Reference_only_Original_'+name,g['v'],g['f'],[color]*len(g['v']))
bpy.ops.object.select_all(action='DESELECT')
for o in assets:o.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(O/'bukcheon-flower-verge.raw.glb'),use_selection=True,export_format='GLB',export_gpu_instances=True,export_extras=True,export_yup=True,export_vertex_color='MATERIAL')
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=28;S.cycles.use_denoising=False
S.view_settings.view_transform='Standard';S.view_settings.exposure=-.12
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=94;S.render.resolution_x=1120;S.render.resolution_y=720
S.world=bpy.data.worlds.new('6월 낮');S.world.use_nodes=True;BG=S.world.node_tree.nodes.get('Background');BG.inputs[0].default_value=(.53,.68,.9,1);BG.inputs[1].default_value=.68
sun=bpy.data.lights.new('June afternoon','SUN');sun.energy=3.9;sun.angle=.17;ob=bpy.data.objects.new('June afternoon',sun);C[2].objects.link(ob);ob.rotation_euler=Vector((-.55,.18,-.80)).to_track_quat('-Z','Y').to_euler()
def cam(n,a,b,l):
 d=bpy.data.cameras.new(n);d.clip_start=.000045;d.clip_end=5;d.lens=l;ob=bpy.data.objects.new(n,d);C[2].objects.link(ob)
 ob.location=Vector(a)*.001;ob.rotation_euler=(Vector(b)*.001-ob.location).to_track_quat('-Z','Y').to_euler();return ob
_,ho,p,q,h,k,ss=min(photoRoots,key=lambda a:a[0])
# Locate the primary flower's TRUE centre through the placed instance transformation.
rM=random.Random(12702+k*4713);headH=rM.uniform(.35,.67);headXY=(rM.uniform(-.092,.085),rM.uniform(-.088,.097))
bpy.context.view_layer.update()
head=(ho.matrix_world@Vector((headXY[0]*.001,headXY[1]*.001,headH*.001)))*1000
cams=[('slope',cam('공식 자료 위치의 마른 북안 초화',[X+8,Y-12,z(X+8,Y-12)+5.7],[X-7,Y+4,Z+0.37],33)),
      ('petals',cam('큰금계국의 톱니형 꽃잎과 중심부',head+Vector((.34,-.41,.36)),head,57))]
S.camera=cams[0][1];bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/'bukcheon-flower-verge.blend'),compress=True)
(O/'buk-metrics.json').write_text(json.dumps(dict(center=[X,Y,Z],detail=[head.x,head.y,z(head.x,head.y)],macroHeight=head.z-z(head.x,head.y),count=len(inst),counts=[sum(r[3]==k for r in inst) for k in range(4)],batches=len(batches),minInsideMargin=min(margins),nearPolys=[len(p.polygons) for p in near],farPolys=[len(p.polygons) for p in low],limits='Reference month only'),ensure_ascii=False,indent=2)+'\n')
if '--render' in sys.argv:
 for n,c in cams:
  S.camera=c;S.render.filepath=str(O/f'bukcheon-verge-{n}.jpg');bpy.ops.render.render(write_still=True)
