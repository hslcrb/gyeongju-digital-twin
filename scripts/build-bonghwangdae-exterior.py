"""Native Blender exterior meshes. OSM plan + official dimensions + terrain-ray datum."""
import bpy,sys,math,json,os,random,runpy
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
R=Path(sys.argv[sys.argv.index('--')+1]); SRC=Path(sys.argv[sys.argv.index('--')+2]); OUT=Path(sys.argv[sys.argv.index('--')+3])
D=json.loads(SRC.read_text()); bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils.bvhtree import BVHTree
T=json.loads((SRC.parent.parent/'raw/city-terrain-part.json').read_text()); G=T[next(k for k in T if k.startswith('terrain'))]; tree=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def g(x,y):
 v=tree.ray_cast((x,y,1000),(0,0,-1),1600)[0]
 assert v is not None,(x,y)
 return v.z
X,Y=D['center']; poly=Polygon(D['ways']['382249600']['xy']); ring=list(poly.exterior.coords)[:-1]
if not poly.exterior.is_ccw:ring.reverse()
rimGround=sorted(g(*q) for q in ring); base=(rimGround[15]+rimGround[16])/2
zoom=115
ROOT=bpy.data.objects.new('bonghwangdae-focus',None); bpy.context.collection.objects.link(ROOT); ROOT.location=(X/1000,Y/1000,base/1000)
ROOT['OSM']=382249600; ROOT['visible_only']=True
def collection(name):
 c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);return c
M=collection('봉황대 • 봉분과 서 있는 고목'); P=collection('노동리 • 공개 동선과 광장'); V=collection('렌더 검토용 • 주변 지형과 조명 (GLB 미포함)')
MATS={}
def mat(n,col,vc=False,rough=.91):
 z=bpy.data.materials.new(n);z.diffuse_color=(*col,1);z.use_nodes=True
 s=z.node_tree.nodes.get('Principled BSDF');s.inputs['Roughness'].default_value=rough
 s.inputs['Base Color'].default_value=z.diffuse_color
 if vc:
  a=z.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='Col';z.node_tree.links.new(a.outputs['Color'],s.inputs['Base Color'])
 MATS[n]=z;return n
grass=mat('잔디 / 토색 필드',(.19,.29,.08),True)
# Blender proof uses micro-grass normal/material variation; the exported GLB keeps the vertex color.
# A copy is swapped in after export, since runtime does not rely on Blender procedural shaders.
lawn=mat('짧게 관리된 잔디',(.225,.281,.118),True)
bark=mat('거친 회갈색 수피',(.105,.069,.029),True)
leaf=mat('고목 • 명암이 있는 입체 낱잎',(.17,.29,.061),True)
gravel=mat('밝은 흙·다짐길',(.49,.403,.264),True)
plaza=mat('회갈색 다공성 광장',(.428,.391,.31),True)
edge=mat('노출 토양 / 봉분 측면 기초',(.159,.12,.061))
ground=mat('컨텍스트 • 장면 지형',(.17,.207,.108),True)
counter={}; exported=[ROOT]
def make(name,vs,fs,key,copy=M,smooth=False,col=None):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([((x-X)/1000,(y-Y)/1000,(z-base)/1000) for x,y,z in vs],[],fs);mesh.update()
 ob=bpy.data.objects.new(name,mesh);copy.objects.link(ob);ob.parent=ROOT
 mesh.materials.append(MATS[key])
 if smooth:
  for f in mesh.polygons:f.use_smooth=True
 if col:
  attr=mesh.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT')
  for c,p in zip(attr.data,vs): c.color=(*col(*p),1)
 if copy!=V: exported.append(ob);counter[name]={'vertices':len(vs),'faces':len(fs)}
 return ob
sins=lambda x,y: .5*math.sin(x*.43+y*.21)+.25*math.sin(x*1.815-y*.662)+.25*math.cos(x*4.3+y*8.2)
def tint(color,m=.17):
 return lambda x,y,z:tuple(max(.003,a*(1+m*sins(x,y))) for a in color)
# Exact polyline toes. Subdivide each edge without changing it; asymmetrical shoulders are photo-fit.
n0=len(ring); N=4*n0
RIM=[tuple(a+(b-a)*j/4 for a,b in zip(ring[k],ring[(k+1)%n0])) for k in range(n0) for j in range(4)]
TOE=[g(*q) for q in RIM]
def w(x,y):
 # Compact summit setback represents the NRICH surface collapse, not an opening into the mound.
 dx=x-X;dy=y-Y
 return max(.0,1-((dx-.62)/2.8)**2-((dy-1.25)/2.47)**2)**2 * .66
TOPXY=(X-1.4,Y+.65)
K=52
def zprofile(t,x,y,gtoe):
 u=math.atan2(y-TOPXY[1],x-TOPXY[0])
 h=21.1*(1-t*t)**1.34
 variation=(.71*math.sin(2*u+.3)+.46*math.sin(3*u-1.2)+.20*math.cos(5*u+.4))*t*(1-t)
 return base+(gtoe-base)*t**4+h+variation-w(x,y)+.15
VV=[];FF=[]
for j in range(K):
 t=1-j/K
 for (x,y),z in zip(RIM,TOE):
  a=TOPXY[0]+(x-TOPXY[0])*t;b=TOPXY[1]+(y-TOPXY[1])*t
  VV.append((a,b,zprofile(t,a,b,z)))
VV.append((*TOPXY,zprofile(0,*TOPXY,base)))
for j in range(K-1):
 for i in range(N):
  i2=(i+1)%N
  FF.append((j*N+i,j*N+i2,(j+1)*N+i2,(j+1)*N+i))
FF.extend(((K-1)*N+i,(K-1)*N+(i+1)%N,K*N) for i in range(N))
skirt0=len(VV);VV.extend((x,y,min(base-.7,z-.85)) for (x,y),z in zip(RIM,TOE))
for i in range(N):
 k=(i+1)%N; FF.append((i,skirt0+i,skirt0+k,k))
FF.append(tuple(reversed(range(skirt0,skirt0+N))))
tomb=make('봉황대_봉분_382249600',VV,FF,grass,smooth=True,col=tint((.183,.254,.081),.24));tomb['crest_reference_m']=21.1
tomb['official_height_m']=22;tomb['tomb_base_display_m']=base
tomb.data.materials.append(MATS[edge])
for p in tomb.data.polygons:
 if p.index>=len(FF)-N-1:p.material_index=1;p.use_smooth=False
bpy.context.view_layer.update()
def level_mound(x,y):
 rr=Vector((x/1000-X/1000,y/1000-Y/1000,.100))
 ok,v,*_=tomb.ray_cast(rr,Vector((0,0,-1)))
 assert ok,(x,y)
 return v.z*1000+base
# Mesh surfaces drape on the exact existing terrain; generate only within sourced extents.
def surface(name,shape,mat_,tone,height,step=3,coll=P):
 amin,bmin,amax,bmax=shape.bounds;vs=[];fs=[];keyed={}
 def idx(x,y):
  p=(round(x,5),round(y,5))
  if p not in keyed:
   keyed[p]=len(vs);vs.append((*p,g(*p)+height))
  return keyed[p]
 for x in range(int(math.floor(amin)),math.ceil(amax),step):
  for y in range(int(math.floor(bmin)),math.ceil(bmax),step):
   q=shape.intersection(box(x,y,x+step,y+step))
   for piece in getattr(q,'geoms',[q]):
    if piece.geom_type!='Polygon' or piece.area<.00001:continue
    for tri in constrained_delaunay_triangles(piece).geoms:
     ps=list(tri.exterior.coords)[:3]
     if not tri.exterior.is_ccw:ps.reverse()
     pp=tuple(idx(*c) for c in ps)
     if len(set(pp))==3:fs.append(pp)
 return make(name,vs,fs,mat_,coll,True,tint(tone,.27))
park=Polygon(D['ways']['42435533']['xy']);sq=Polygon(D['ways']['76822319']['xy'])
paths=unary_union([LineString(p).buffer({76822321:1.62,76822322:1.84,76824329:1.64}[int(k)],cap_style='flat',quad_segs=4) for k,p in D['routes'].items()]+[LineString(D['orthoNorthEastTrail']).buffer(1.35,cap_style='flat',quad_segs=4)])
paths=paths.difference(poly.buffer(.28)).difference(sq)
sur=park.intersection(box(-85,977,52,1081)).difference(poly).difference(paths).difference(sq)
surface('노동리고분군_공개잔디_42435533',sur,lawn,(.225,.276,.093),.14,4)
surface('봉황대_외곽_다짐_산책길',paths,gravel,(.46,.394,.296),.16,2)
surface('봉황대_동편_공개_광장_76822319',sq,plaza,(.415,.376,.29),.17,3)
make('검토용_도시지형_원본_삼각망',G['v'],G['f'],ground,V,True,tint((.157,.209,.108),.21))
# Individually authored branching, furrows and actual leaf faces; no opaque canopy primitives.
# World positions from interpreted photo/orthophoto; silhouettes not surveyed tree clones.
def trees():
 for ti,t in enumerate(D['trees']):
  rng=random.Random(t['seed']);x,y=t['xy'];H=t['heightVisualM'];S=t['spreadVisualM'];yaw=t['yaw']
  z=level_mound(x,y)-.58
  B=[]; BF=[]; L=[]; LF=[]
  def tube(points,radii,n):
   ids=[]
   for j, (p,r) in enumerate(zip(points,radii)):
    d=(points[min(j+1,len(points)-1)]-points[max(j-1,0)]).normalized()
    u=d.cross(Vector((1,0,0))).normalized(); v=d.cross(u).normalized()
    k=len(B); ids.append(k)
    for k0 in range(n):
     a=k0*math.tau/n; fr=1+rng.uniform(-.10,.10)
     B.append(tuple(p+(u*math.cos(a)+v*math.sin(a))*r*fr))
   for a,b in zip(ids,ids[1:]):
    for i in range(n): BF.append((a+i,a+(i+1)%n,b+(i+1)%n,b+i))
   BF.append(tuple(range(ids[-1],ids[-1]+n)))
  q=Vector((x,y,z)); lean=Vector((math.cos(yaw)*H*.18,math.sin(yaw)*H*.18,0))
  def tr(f):return q+Vector((0,0,H*f))+lean*(f**.97)
  tps=[tr(f) for f in (0,.18,.40,.63,.79,.94)]
  tube(tps,[H*f for f in (.082,.057,.046,.036,.022,.003)],10)
  for i in range(6):
   a=yaw+i*math.tau/6+rng.uniform(-.33,.33); v=Vector((math.cos(a),math.sin(a),.02)); pp=q+v*rng.uniform(1.1,2.15)
   pp.z=level_mound(pp.x,pp.y)-.18 if poly.buffer(-.1).covers(Point(pp.x,pp.y)) else z
   mid=q*.54+pp*.46;mid.z=max(mid.z,level_mound(mid.x,mid.y))+.13
   tube([tr(.139),mid,pp],[H*.031,H*.018,H*.0022],6)
  for i in range(10):
   a=yaw+i*2.39996+rng.uniform(-.18,.18); edgepos=rng.uniform(.73,1); u=Vector((math.cos(a),math.sin(a),0)); v=Vector((-u.y,u.x,0)); sky=Vector((0,0,1))
   f=.34+.05*i+rng.uniform(-.04,.04); start=tr(f)
   reach=S*edgepos*(1-.44*(i/10)**3)
   elbow=start+u*reach*.53+v*rng.uniform(-.5,.5)+sky*H*.16
   tip=start+u*reach*.88+sky*H*rng.uniform(.20,.32)
   thick=H*rng.uniform(.018,.038)*(1-.35*i/10)
   tube([start,elbow,tip],[thick,thick*.42,thick*.052],7)
   for j in range(6):
    p=elbow.lerp(tip,j/6); d=1 if j%2 else -1
    dp=u*rng.uniform(.25,1.1)+v*d*rng.uniform(.55,1.82)+sky*rng.uniform(.30,1.62)
    rt=p+dp; tube([p,p+dp*.48+sky*.3,rt],[thick*.27,thick*.12,thick*.023],5)
    for l in range(74):
     a0=rng.uniform(0,math.tau); k=rng.uniform(-1,1); r=rng.random()**.55; vv=math.sqrt(1-k*k)
     d0=Vector((r*1.51*vv*math.cos(a0),r*1.55*vv*math.sin(a0),r*k*1.21))
     anchor=rt+d0
     d1=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.55,.9))).normalized(); d2=d1.cross(Vector((.1,.38,1))).normalized()
     sz=rng.uniform(.135,.38)
     ii=len(L); L.extend([tuple(anchor-d1*sz),tuple(anchor+d2*sz*.60),tuple(anchor+d1*sz*1.24),tuple(anchor-d2*sz*.60),tuple(anchor+Vector((0,0,sz*.21)))])
     LF.extend([(ii,ii+1,ii+4),(ii+1,ii+2,ii+4),(ii+2,ii+3,ii+4),(ii+3,ii,ii+4)])
  loc=make(f'고목_{ti+1}_줄기_뿌리_가지',B,BF,bark,smooth=True,col=tint((.127,.091,.045),.44))
  loc['approx_image_canopy_xy']=t['xy'];loc['species_not_inferred']=True
  colors=[(.189,.253,.076),(.151,.212,.058),(.282,.255,.060),(.142,.245,.066)]
  make(f'고목_{ti+1}_개별_접힌_잎',L,LF,leaf,col=tint(colors[ti],.52))
trees()
# Ensure all named generated objects are selected for self-contained GLB, contextual render-only terrain excluded.
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
for ob in exported: ob.select_set(True)
bpy.context.view_layer.objects.active=ROOT
bpy.ops.export_scene.gltf(filepath=str(OUT/'bonghwangdae-exterior.raw.glb'),export_format='GLB',use_selection=True,export_extras=True,export_yup=True,export_vertex_color='MATERIAL')
metrics={'bounds':D['moundBoundsM'],'center':D['center'],'meanToeDisplayM':base,'groundUnderPeakDisplayM':g(*TOPXY),
         'meshPeakDisplayM':max(v[2] for v in VV),'measuredModelRiseM':max(v[2] for v in VV)-base,'toeNaturalDatumM':base/2,'viewTargetNaturalEquivalentM':52.9,
         'moundGeometry':counter,'officialWidthM':82,'renderedOsmWidthM':D['moundBoundsM'][2]-D['moundBoundsM'][0],'distanceFromExistingDaereungwonM':D['distanceFromDaereungwonM']}
(OUT/'bonghwangdae-exterior-metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
# Subtle native-only grass microrelief in the editable model/renders.
n=MATS[grass].node_tree
p=n.nodes.get('Principled BSDF')
coords=n.nodes.new('ShaderNodeTexCoord');noise=n.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=365;noise.inputs['Detail'].default_value=2.2;n.links.new(coords.outputs['Generated'],noise.inputs['Vector'])
bump=n.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.00006
n.links.new(noise.outputs['Fac'],bump.inputs['Height']);n.links.new(bump.outputs['Normal'],p.inputs['Normal'])
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=25;S.cycles.use_denoising=False
S.world=bpy.data.worlds.new('낮의 맑은 하늘');S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.46,.65,.94,1);S.world.node_tree.nodes.get('Background').inputs[1].default_value=.36
S.render.resolution_x=1140;S.render.resolution_y=700;S.render.resolution_percentage=100; S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=91
S.view_settings.view_transform='AgX'
sun=bpy.data.lights.new('늦은 아침 햇빛','SUN');sun.energy=2.6;sun.angle=.14;so=bpy.data.objects.new('늦은 아침 햇빛',sun);V.objects.link(so);so.rotation_euler=Vector((-.62,.35,-.60)).to_track_quat('-Z','Y').to_euler()
def cam(n,site,tar,lens):
 dat=bpy.data.cameras.new(n);dat.lens=lens;dat.clip_start=.00025;dat.clip_end=2
 ob=bpy.data.objects.new(n,dat);V.objects.link(ob);ob.location=Vector(site)*.001;ob.rotation_euler=(Vector(tar)*.001-ob.location).to_track_quat('-Z','Y').to_euler();return ob
S.camera=cam('광장에서 봉황대', (X+87,Y+27,g(X+87,Y+27)+3.35),(X,Y,base+12),32)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'bonghwangdae-exterior.blend'),compress=True)
if '--render' in sys.argv:
 for n,C in [('plaza',S.camera),('aerial',cam('봉분과 공개 광장',(X+82,Y+91,base+85),(X+10,Y-4,base+7),44)),('crest',cam('정상부 노출 외형',(X+44,Y+36,base+44),(X-8,Y-3,base+17),55))]:
  S.camera=C;S.render.filepath=str(OUT/f'bonghwangdae-{n}.jpg');bpy.ops.render.render(write_still=True)
