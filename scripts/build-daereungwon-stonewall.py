"""Create photo-informed Daereungwon masonry with the live city DSM as immutable support."""
import argparse,math,os,random,runpy,sys,json
from pathlib import Path
import bpy
from mathutils import Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('plan','terrain','repo','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
D=json.loads(a.plan.read_text())
helper=runpy.run_path(str(a.repo/'scripts/road-ground.py'))
tree=helper['from_asset'](a.terrain,lambda n:n.startswith('terrain'))
terrainAccess={}
def gr(x,y):
 tag=(round(x,5),round(y,5))
 if tag in terrainAccess:return terrainAccess[tag]
 v=tree.ray_cast((x,y,1400),(0,0,-1),1800)[0]
 if v is None:raise ValueError(f'Outside immutable terrain: {x} {y}')
 terrainAccess[tag]=v.z;return v.z
def coll(n):
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
masonry=coll('01 · 서남 돌담길 맞춤 석재와 모르타르')
roofC=coll('02 · 암키와와 숫키와를 분리한 지붕')
report={};stats={'stoneFaces':0,'tileRepetitions':0,'wallIntervals':0,'safetyMarginM':D['baselineSafetyM'],'totalLengthM':D['totalLengthM']}
origin=(-24.0,650.,gr(-24.0,650.0));R=random.Random(42435919)
binder=bpy.data.objects.new('daereungwon-stonewall-focus',None);masonry.objects.link(binder)
binder.location=[k*.001 for k in origin];binder['osm_way']=D['osmWay'];binder['confidence']='mapped route; profile reconstructed from public photographs, not historic construction specification'
def mat(n,c,rough):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=rough;return m
joint=mat('묵은 연회색 회반죽 줄눈',(.352,.334,.292),.91)
capbed=mat('낮은 재래 기와 받침',(.393,.396,.354),.90)
foot=mat('오래된 하부 받침돌',(.158,.154,.134),.93)
stones=[mat(f'개별 돌 회색 계열 {i+1}',c,.94) for i,c in enumerate([
 (.211,.203,.176),(.282,.260,.213),(.330,.322,.286),(.188,.198,.189),(.368,.349,.311),
 (.231,.243,.230),(.294,.294,.260),(.265,.251,.225),(.193,.215,.159)])]
tiles=[mat(f'회청색 옛기와 {i+1}',c,.85) for i,c in enumerate([(.102,.114,.119),(.122,.132,.135),(.144,.147,.147),(.086,.091,.092)])]
class B:
 def __init__(self):self.v=[];self.f=[];self.mi=[]
 def face(self,v,f,i=0):
  j=len(self.v);self.v.extend(v);self.f.extend([tuple(j+a for a in t) for t in f]);self.mi.extend([i]*len(f))
 def finish(self,n,m,c):
  md=bpy.data.meshes.new(n);md.from_pydata([tuple((v-origin[i])*.001 for i,v in enumerate(q)) for q in self.v],[],self.f)
  md.update();o=bpy.data.objects.new(n,md);c.objects.link(o);o.parent=binder
  for i in m:md.materials.append(i)
  for i,p in enumerate(md.polygons):p.material_index=self.mi[i]
  report[n]=len(md.polygons)
  return o
core,stone,roof,tile=B(),B(),B(),B()
def rects(a,b,half,z0,z1,L,idx):
 v=[L(i,j,k) for k in (z0,z1) for i,j in ((a,-half),(b,-half),(b,half),(a,half))]
 core.face(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],idx)
for Span in D['resolvedSpans']:
 x,y=Span['start'];X,Y=Span['end'];L=Span['lengthM'];u,v=(X-x)/L,(Y-y)/L;nx,ny=-v,u
 def P(s,t,h):
  a,b=x+s*u+t*nx,y+s*v+t*ny
  return a,b,gr(a,b)+h
 N=math.ceil(L/1.22)
 for i in range(N):
  ab,ae=L*i/N,L*(i+1)/N
  rects(ab,ae,.302,-.133,.188,P,0)
  rects(ab,ae,.258,.17,1.292,P,1)
  rects(ab,ae,.284,1.267,1.376,P,2)
  stats['wallIntervals']+=1
 # Variable stones are modeled as a noisily laid four-course face, not a rectangular image overlay.
 for side in [-1,1]:
  for row in range(4):
   cum=0;z=.202+row*.264
   while cum<L-.043:
    j=min(cum+R.uniform(.28,.73),L);w=j-cum
    if w<.051:break
    lo=.018; hi=w-.017;h=R.uniform(.223,.251)
    array=[(lo+.046,z),(hi-.045,z+.005),(hi,z+.051),(hi-R.uniform(.00,.015),z+h-.040),
           (hi-.051,z+h),(lo+.035,z+h+.003),(lo,z+h-.036),(lo-.002,z+.032)]
    outer=.279+R.uniform(-.001,.015); mid=.304+R.uniform(-.012,.016)
    c=[P(cum+s,side*outer,t) for s,t in array]
    c += [P(cum+.5*w+(s-.5*w)*.84,side*mid,z+.5*h+(t-z-.5*h)*.80) for s,t in array]
    f=[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]+[tuple(range(8,16))]
    if side>0:f=[tuple(reversed(t)) for t in f]
    stone.face(c,f,R.choices(range(9),[8,12,7,7,5,9,6,9,1])[0])
    cum=j;stats['stoneFaces']+=1
 # Basic thickness under opposing roof pitches, with curved eaves and repeated ridged tiles.
 outline=[(-.409,1.404),(-.353,1.395),(-.235,1.447),(-.109,1.522),(0,1.566),
           (.109,1.522),(.235,1.447),(.353,1.395),(.409,1.404)]
 for i in range(N):
  l,r=i*L/N,(i+1)*L/N
  verts=[P(d,w,h) for d in (l,r) for w,h in outline]
  roof.face(verts,[(j+9,j+10,j+1,j) for j in range(8)],2)
 n=math.ceil(L/.375)
 for i in range(n):
  l,r=i*L/n,(i+1)*L/n
  base=(l+r)*.5
  for side in [-1,1]:
   rows=[]
   for k in range(4):
    q=(k-1.5)/3
    s=base+q*(r-l)*.75
    rows.extend(P(s,w*side,h+.015+.021*(1-(q*2)**2)) for w,h in outline[4:])
   uv=[(j*5+k,j*5+k+1,(j+1)*5+k+1,(j+1)*5+k) for j in range(3) for k in range(4)]
   if side>0:uv=[tuple(reversed(f)) for f in uv]
   tile.face(rows,uv,R.choices(range(4),[8,4,2,2])[0])
  rv=[P(distance,.115*(j-2)/2,1.586+.080*math.sin(j*math.pi/4)) for distance in (l,r-.006) for j in range(5)]
  tile.face(rv,[(j+5,j+6,j+1,j) for j in range(4)],R.choices(range(4),[6,3,2,2])[0])
  stats['tileRepetitions']+=1
core.finish('DaereungwonWall_IrregularCore', [foot,joint,capbed],masonry)
stone.finish('DaereungwonWall_IndividualFacingStones',stones,masonry)
roof.finish('DaereungwonWall_ContinuousRoof',tiles,roofC)
tile.finish('DaereungwonWall_ShapedRoofTileCourses',tiles,roofC)
scene=bpy.context.scene;scene.name='대릉원 · 돌담길 실측이 아닌 지도 정합'
bpy.context.view_layer.update()
for scr in bpy.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   a0=area.spaces.active;a0.clip_start=.00001;a0.clip_end=10
   a0.region_3d.view_location=Vector((.011,.603,.057));a0.region_3d.view_distance=.15
   a0.region_3d.view_rotation=Vector((.65,.5,-.49)).to_track_quat('-Z','Y')
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/'daereungwon-stonewall.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/'daereungwon-stonewall-raw.glb').resolve()),export_format='GLB',export_extras=True)
(a.out/'daereungwon-stonewall-metrics.json').write_text(json.dumps({**stats,'sourceM':origin,'geom':report,'maxProfileWidthM':.818,'layerHeightAboveGradeM':1.666,'fitSamples':len(terrainAccess),'noGroundAlteration':True},ensure_ascii=False,indent=2)+'\n')
