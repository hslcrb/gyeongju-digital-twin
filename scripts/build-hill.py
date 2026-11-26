"""Ortho-checked isolated ridge crowns; author genuine tree and branch geometry without editing the regional ground."""
import bpy,sys,math,json,os,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Point,LineString
D,SRC,O=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
D=json.loads(D.read_text());G=next(iter(json.loads(SRC.read_text()).values()))
bpy.ops.wm.read_factory_settings(use_empty=True)
BV=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def z(x,y):
 h,*_=BV.ray_cast((x,y,2300),(0,0,-1),2600)
 assert h is not None,(x,y)
 return h.z
def group(n):
 C=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(C);return C
C=[group(n) for n in ['01 남쪽 능선 장목 · 굴곡 줄기와 솔잎','02 어린 수관과 관목 · 줄기와 작은 낱잎','03 원 DSM과 검수 카메라 (웹 제외)']]
X,Y=D['center'];Z=z(X,Y)
root=bpy.data.objects.new('danseok-hill-wood-edge-focus',None);C[0].objects.link(root);root.location=(X/1000,Y/1000,Z/1000)
root['original_ground_unchanged']=True;root['world_anchor_display_m']=[X,Y,Z];root['specimen_positions_are_representative']=True
def material(n,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough
 c=m.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='Col';m.node_tree.links.new(c.outputs['Color'],bs.inputs['Base Color'])
 return m
grassM=material('침엽 · 마른 목질 줄기 · 낱잎',.84)
context=material('검수 전용 원 Copernicus DSM',.98)
def p0(x,y,z):return ((x-X)/1000,(y-Y)/1000,(z-Z)/1000)
def prototype_mesh(n,v,f,co,m=grassM,world=False):
 g=bpy.data.meshes.new(n);g.from_pydata([p0(*p) if world else tuple(Vector(p)*.001) for p in v],[],f);g.update()
 colors=g.color_attributes.new(name='Col',domain='POINT',type='FLOAT_COLOR')
 for i,c in enumerate(co):colors.data[i].color=(*c,1)
 g.materials.append(m);return g
def tube(v,f,a,b,r,n=6,r2=None):
 a=Vector(a);b=Vector(b)
 if (b-a).length<1e-6:return
 t=(b-a).normalized();u=t.cross(Vector((.237,.512,.817))).normalized();w=t.cross(u).normalized()
 I=len(v)
 for base,c in [(a,r),(b,r if r2 is None else r2)]:
  for j in range(n):v.append(tuple(base+(math.cos(j*math.tau/n)*u+math.sin(j*math.tau/n)*w)*c*(1+.10*math.sin(j*3.883)+.054*math.cos(j*2.73))))
 f.extend((I+j,I+(j+1)%n,I+n+(j+1)%n,I+n+j) for j in range(n))
 f.extend([tuple(I+j for j in reversed(range(n))),tuple(I+n+j for j in range(n))])

def prototype(j,far=False):
 """Old hill pine: bent fluted stem, forked main stems, rays of small needles."""
 rng=random.Random(72598+905*j);v=[];f=[];co=[]
 def wood(path,rr,n):
  if len(path)>=4:
   points=[]; radii=[]
   for i in range(len(path)-1):
    a,b,c,d=[path[max(0,min(len(path)-1,m))] for m in (i-1,i,i+1,i+2)]
    for h in (0,.5):
     points.append(.5*((2*b)+(-a+c)*h+(2*a-5*b+4*c-d)*h*h+(-a+3*b-3*c+d)*h*h*h))
     radii.append(rr[i]*(1-h)+rr[i+1]*h)
   path=points+[path[-1]];rr=radii+[rr[-1]]
  I=len(v)
  for i,(p,R) in enumerate(zip(path,rr)):
   t=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
   u=t.cross(Vector((.24,.52,.81))).normalized();w=t.cross(u).normalized()
   for k in range(n):
    a=k*math.tau/n; shade=.68+.27*(.5+.5*math.cos(k*3.866))+.15*(.5+.5*math.cos(k*2.1-i*.9))
    ridge=1+(.10 if n>7 else .042)*math.cos(k*2.397)+.075*math.cos(k*3.882+i*.21)
    v.append(tuple(p+(u*math.cos(a)+w*math.sin(a))*R*ridge))
    co.append(tuple(shade*c for c in (.175,.091,.046)))
   if i:
    Q=I+(i-1)*n
    f.extend((Q+k,Q+(k+1)%n,Q+n+(k+1)%n,Q+n+k) for k in range(n))
  f.extend((tuple(I+k for k in reversed(range(n))),tuple(I+(len(path)-1)*n+k for k in range(n))))
 H=(7.7,9.65)[j];lean=(-2.3,2.85)[j]
 def trunk(t):
  return Vector((lean*(t*.64+.36*math.sin(t*2.1)),.65*math.sin(t*2.9)-.5*t*t,H*t))
 wood([trunk(s) for s in (0,.09,.19,.32,.47,.61,.74,.85,.94,1)], [(.40,.37,.29,.238,.184,.139,.102,.072,.036,.012)[i]*(1+j*.14) for i in range(10)],8 if far else 18)
 up=Vector((0,0,1))
 spray=[]
 for i in range(15):
  a=i*2.39996+rng.uniform(-.41,.39);u=Vector((math.cos(a),math.sin(a),0));w=Vector((-u.y,u.x,0))
  t=.35+i*.041;p=trunk(t); l=(4.3-2.45*(i/15)**1.85)*rng.uniform(.7,1.27)
  if i==2 or i==5:l*=1.07
  e0=p+u*l*.24+up*l*.22
  e1=p+u*l*.65+up*l*.27+w*l*.14*math.sin(i*.9)
  tip=p+u*l+up*l*(.43 if i<9 else .32)+w*l*.12*math.sin(i*.91)
  rw=.185*(1-i*.043) if i in (2,5,8) else .108*(1-i*.045)
  wood([p,e0,e1,tip],[rw,rw*.81,rw*.40,.008],5 if far else 8)
  for k in range(4):
   center=e1.lerp(tip,(k+.25)/4.0)
   for sgn in (-1,1):
    slide=u*rng.uniform(.11,.40)+w*sgn*rng.uniform(.34,.91)+up*rng.uniform(.19,.45)
    point=center+slide*(1-.023*i)
    if not far:wood([center,center.lerp(point,.60),point],[.021,.011,.0022],4)
    spray.append((point,u,w,(1-i*.028)*rng.uniform(.79,1.17)))
 for end,u,w,R in spray:
  seed=int(end.x*6005+end.y*1257+end.z*6039);r=random.Random(seed)
  # Same outer sample distribution for near and far; only individual fan tessellation differs.
  for q in range(20):
   r=random.Random(seed+q*1103)
   a=q*2.39996+r.uniform(-.5,.5);d=u*math.cos(a)+w*math.sin(a)
   rad=r.random()**.59;h=.28*math.sqrt(max(0,1-rad*rad))+.14*r.uniform(-.72,.72)
   p=end+d*rad*R*.66+up*h*R
   kink=d*.48+u*.26+up*r.uniform(.30,1.45);kink.normalize()
   cross=kink.cross(up).normalized()
   # Fork into two/three thin leaf meshes rather than cover the needles with big solid triangles.
   for l in range(1 if far else 2):
    direction=(kink+cross*(1 if l else -1)*.36*(.5+.5*r.random())).normalized()
    L=r.uniform(.19,.37)*R+(0.08*R if far else 0)
    W=r.uniform(.023,.046)*R*(2.05 if far else 1.0)
    mid=p+direction*.56*L+up*L*.13;tip=p+direction*L
    k=len(v)
    v.extend(map(tuple,[p,mid-cross*W,tip,mid+cross*W+up*W*.46]))
    f.extend([(k,k+1,k+3),(k+1,k+2,k+3)])
    shade=r.uniform(.74,1.34);co.extend([(a*shade,b*shade,c*shade) for a,b,c in [(.038,.080,.023),(.057,.123,.035),(.099,.178,.045),(.068,.152,.039)]])
 return prototype_mesh('HillPine_'+str(j),v,f,co)


def compact(j,far):
 """Young tree / multi-stem scrub, with a persistent fan envelope and true smaller leaf quads."""
 r=random.Random(303321+j*317);v=[];f=[];c=[];sprays=[]
 up=Vector((0,0,1));H={2:4.55,3:1.64,4:8.4}[j];R={2:1.9,3:.83,4:4.05}[j];is_tree=j!=3
 def bark(a,b,r0,r1):
  i=len(v);tube(v,f,a,b,r0,5 if far else 7,r1);c.extend([(.10*((k%6)*.13+1),.058,.031) for k in range(len(v)-i)])
 for k in range(10 if j==4 else (8 if is_tree else 6)):
  a=k*2.39996+r.uniform(-.20,.2);d=Vector((math.cos(a),math.sin(a),0));s=Vector((-d.y,d.x,0));q=k/(9 if j==4 else (7 if is_tree else 5))
  base=up*H*(.25+q*.40) if is_tree else Vector((.05*d.x,.05*d.y,0))
  mid=d*R*(.48-.17*q)+up*H*(.59+q*.20);end=d*R*(.74+.16*math.sin(k))+up*H*(.72+q*.16)
  bark(base,mid,H*(.027 if j==4 and k<3 else (.017 if is_tree else .013)),H*.008);bark(mid,end,H*.008,H*.002)
  for l in range(5):
   p=mid.lerp(end,.35+l*.132);t=p+s*(1-2*(l%2))*R*r.uniform(.15,.24)+up*H*r.uniform(.095,.20)
   if not far:bark(p,t,H*.004,H*.0013)
   sprays.append((t,d,s,R*r.uniform(.36,.51)))
 if is_tree:
  bark((0,0,0),(0,.05,H*.34),H*.050,H*.032)
  bark((0,.05,H*.34),(0,.08,H*.72),H*.035,H*.009)
 for t,d,s,w in sprays:
  seed=int(t.x*50391+t.y*8977+t.z*73691)
  # Exactly the same spatial sampling in both LODs; far keeps every third visible leaf and expands its thin edge.
  for k in range(47 if j==4 else 36):
   if far and k%3:continue
   rr=random.Random(seed+k*1301)
   a=rr.random()*math.tau;d0=Vector((math.cos(a),math.sin(a),rr.uniform(-.15,.7))).normalized();b=d0.cross(up).normalized();L=rr.uniform(.26,.44)*w
   o=t+Vector((rr.uniform(-w,w),rr.uniform(-w,w),rr.uniform(-.27*w,.33*w)))*.53
   W=L*(.375 if far else .25)
   i=len(v);v.extend(map(tuple,[o,o+d0*L*.48+b*W,o+d0*L,o+d0*L*.42-b*W*.97,o+d0*L*.45+up*L*.12]))
   f.extend([(i,i+1,i+4),(i+1,i+2,i+4),(i+2,i+3,i+4),(i+3,i,i+4)])
   k0=rr.uniform(.7,1.19);c.extend([(a*k0,b*k0,d*k0) for a,b,d in [(.079,.143,.033),(.109,.186,.048),(.157,.253,.058),(.119,.207,.047),(.124,.221,.047)]])
 return prototype_mesh('HillCompact_'+str(j),v,f,c)

assets=[root]
high=[prototype(j,False) if j<2 else compact(j,False) for j in range(5)]
low=[prototype(j,True) if j<2 else compact(j,True) for j in range(5)]
for j,m in enumerate(low):
 o=bpy.data.objects.new(f'GardenFarPrototype_pine_{j}',m);C[0 if j<2 else 1].objects.link(o);o.parent=root;o.hide_render=True;assets.append(o)
radius=[max(math.hypot(p.co.x,p.co.y) for p in m.vertices)*1000 for m in high]
figures=[]
placeR=random.Random(2511003)
ways=[LineString(line) for a in D['guard'] for line in a['lines']]
assert ways
for i,t in enumerate(D['trees']):
 x,y=t['xy'];p=Point(x,y);A=t['archetype'];j=(0 if i%2 else 1) if A==0 else A+1
 scale=t['scale'];w0=placeR.uniform(.89,1.12);clear=min(p.distance(w) for w in ways)
 fit=min(w0,(clear-.6)/(radius[j]*scale))
 if fit<.68:continue
 assert not any(math.hypot(x-r['x'],y-r['y'])<2.25 for r in figures)
 ag=placeR.uniform(0,math.tau)
 o=bpy.data.objects.new(f'Pine_{j}_{i}',high[j]);C[0 if A in (0,3) else 1].objects.link(o);o.parent=root
 o.location=p0(x,y,z(x,y)-.067);o.rotation_euler=(0,0,ag);o.scale=(scale*fit,scale*fit,scale);assets.append(o)
 figures.append(dict(key=f'single_{j}_{i}',x=x,y=y,z=z(x,y),archetype=A,radius=radius[j]*scale*fit,wayDistance=clear,extentZ=max(v.co.z for v in high[j].vertices)*1000*scale,ortho=t['pixel']))
# Thin blade ribbons loosely interpret the maintained open grass visible in the official view.
# Only use verified open grassy rings with a little fall-off, no plated lawn or new continuous overlay.
patches=[]
grass_rng=random.Random(27699)
for i,t in enumerate(figures):
 if t['ortho'] not in [[451,385],[444,328],[380,372],[355,420],[512,496]]:continue
 v=[];ff=[];cc=[]
 for k in range(920):
  a=grass_rng.random()*math.tau;rr=grass_rng.random()**.5*9.6
  if rr<.53 or (rr>6.6 and grass_rng.random()>max(0,(9.6-rr)/3)):continue
  x=t['x']+math.cos(a)*rr;y=t['y']+math.sin(a)*rr
  if min(Point(x,y).distance(w) for w in ways)<2.0:continue
  for n in range(grass_rng.randrange(3,7)):
   J=grass_rng.random()*math.tau;dx,dy=math.cos(J),math.sin(J)
   x0=x+grass_rng.uniform(-.16,.16);y0=y+grass_rng.uniform(-.16,.16);g=z(x0,y0)
   L=grass_rng.uniform(.063,.215);W=grass_rng.uniform(.012,.032)
   j0=len(v);v.extend([(x0-dy*W,y0+dx*W,g-.008),(x0+dy*W,y0-dx*W,g-.008),(x0+dx*L*.44,y0+dy*L*.44,g+L*.82)])
   ff.append((j0,j0+1,j0+2));u=grass_rng.uniform(.77,1.24);cc.extend([(q[0]*u,q[1]*u,q[2]*u) for q in [( .092,.125,.041),(.098,.153,.041),(.169,.244,.059)]])
 name='DanseokRealGrass_'+str(i)
 o=bpy.data.objects.new(name,prototype_mesh(name,v,ff,cc,world=True));C[1].objects.link(o);o.parent=root;assets.append(o)
 patches.append([name,len(ff)])
og=bpy.data.objects.new('Reference_only_Original_Copernicus_DSM',prototype_mesh('Reference_only_Original_Copernicus_DSM',G['v'],G['f'],G['rgb'],context,True));C[2].objects.link(og);og.parent=root
for face in og.data.polygons:face.use_smooth=True
bpy.ops.object.select_all(action='DESELECT')
for ob in assets:ob.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(O/'danseok-hill-wood-edge.glb'),use_selection=True,export_format='GLB',export_gpu_instances=False,export_extras=True,export_yup=True,export_vertex_color='MATERIAL')
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=False
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=94;S.render.resolution_x=1110;S.render.resolution_y=720
S.world=bpy.data.worlds.new('Late summer sky');S.world.use_nodes=True;BG=S.world.node_tree.nodes.get('Background');BG.inputs[0].default_value=(.57,.69,.87,1);BG.inputs[1].default_value=.82
sun=bpy.data.lights.new('Mountain afternoon','SUN');sun.energy=4.8;sun.angle=.17;ob=bpy.data.objects.new('Mountain afternoon',sun);C[2].objects.link(ob);ob.rotation_euler=Vector((-.55,-.45,-.74)).to_track_quat('-Z','Y').to_euler()
def cam(n,a,b,l):
 d=bpy.data.cameras.new(n);d.clip_start=.00012;d.clip_end=8;d.lens=l;ob=bpy.data.objects.new(n,d);C[2].objects.link(ob)
 ob.location=Vector(a)*.001;ob.rotation_euler=(Vector(b)*.001-ob.location).to_track_quat('-Z','Y').to_euler();return ob
a,b=D['view'];q=z(a,b)
cams=[('hill',cam('능선 초지의 수관 분포',(X+73,Y-104,Z+29),(X-38,Y+44,Z+12),43)),('pine',cam('장목 솔잎, 나무껍질과 낮은 관목',(a+13,b+13,z(a+13,b+13)+3.8),(a-1,b-2,q+4.25),39))]
S.camera=cams[0][1];bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/'danseok-hill-wood-edge.blend'),compress=True)
metrics=dict(root=[X,Y,Z],view=[a,b,q],nativeCounts=[[len(a.vertices),len(b.vertices),len(a.polygons),len(b.polygons)] for a,b in zip(high,low)],figures=figures,grassPatches=patches,minMappedLineClearance=min(p['wayDistance']-p['radius'] for p in figures))
(O/'hill-metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
if '--render' in sys.argv:
 for n,cam0 in cams:
  S.camera=cam0;S.render.filepath=str(O/f'danseok-wood-{n}.jpg');bpy.ops.render.render(write_still=True)
