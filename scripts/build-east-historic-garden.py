"""Create physically modelled grasses and seasonal flowers on surveyed-map public sites."""
import bpy, json, os, sys, math, random
from pathlib import Path
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.prepared import prep
DATA,TERR,OUT=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
D=json.loads(DATA.read_text()); T=json.loads(TERR.read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
G=next(v for k,v in T.items() if k.startswith('terrain')); B=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def z(x,y):
 p=B.ray_cast((x,y,400),(0,0,-1),800)[0]
 assert p is not None,(x,y)
 return p.z
X,Y=D['targets'][0]; Z=z(X,Y)
def pos(x,y,h):return ((x-X)/1000,(y-Y)/1000,(h-Z)/1000)
def coll(n):
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
site=coll('01 동부사적지 공개 길·꽃밭 지면'); natives=[coll('02 첨성대 동편 야생화정원'),coll('03 월성 해자 방향 봄꽃밭')]; context=coll('04 렌더 검수용 원래 도시 지형·조명 (GLB 제외)')
root=bpy.data.objects.new('east-historic-garden-focus',None);site.objects.link(root);root.location=(X/1000,Y/1000,Z/1000)
root['scene']='May–early June reference, NOT observation of current date'
export=[root]
def material(n,rough=.88):
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 a=m.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='Col';m.node_tree.links.new(a.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough
 return m
mat=material('동부꽃단지 지면 정점색')
veg=material('초화 꽃부리와 잎 정점색',.65)
def make(name,vertices,faces,colors,collection=site,add=True,mat_=mat,local=False):
 m=bpy.data.meshes.new(name);m.from_pydata(vertices if local else [pos(*v) for v in vertices],[],faces);m.update();m.materials.append(mat_)
 cc=m.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT')
 for a,p in zip(cc.data,colors):a.color=(*p,1)
 if collection is None:return m
 o=bpy.data.objects.new(name,m);collection.objects.link(o);o.parent=root
 if add:export.append(o)
 return o
shapes=[Polygon(r['rings']['outer'],r['rings']['holes']) for r in D['beds']]
def pol(p):return [x for x in getattr(p,'geoms',[p]) if x.geom_type=='Polygon' and x.area>.005]
def paint(p,color,noise=.24):
 x,y,z=p;t=1+noise*(.48*math.sin(x*.58-y*.19)+.17*math.sin(x*1.96+y*.72)+.35*math.cos(14*x+11*y))
 return tuple(t*c for c in color)
def ground(name,p,offset,color,step,skirt=False):
 vs=[];fs=[];cs=[]; inds={}
 def ins(x,y):
  s=(round(x,6),round(y,6))
  if s not in inds:
   inds[s]=len(vs);v=(*s,z(*s)+offset);vs.append(v);cs.append(paint(v,color))
  return inds[s]
 for shape in pol(p):
  a,b,c,d=shape.bounds
  for x in range(math.floor(a),math.ceil(c),step):
   for y in range(math.floor(b),math.ceil(d),step):
    for q in pol(shape.intersection(box(x,y,x+step,y+step))):
     for t in constrained_delaunay_triangles(q).geoms:
      rr=list(t.exterior.coords)[:-1]
      if not t.exterior.is_ccw:rr.reverse()
      j=tuple(ins(*w) for w in rr)
      if len(set(j))==3:fs.append(j)
  if skirt:
   ee=list(shape.exterior.coords)
   if not shape.exterior.is_ccw:ee.reverse()
   for a,b in zip(ee,ee[1:]):
    i,j=ins(*a),ins(*b);k=len(vs)
    for q in a,b:
     vs.append((*q,z(*q)-.03));cs.append(paint(vs[-1],tuple(x*.78 for x in color)))
    fs.append((i,k,k+1,j))
 return make(name,vs,fs,cs)
tone={'poppy':(.176,.205,.066),'pink':(.175,.226,.085),'eschscholzia':(.194,.234,.069)}
for i,q in enumerate(shapes):
 ground(f'초화_식재면_{i+1:02d}',q,.127,tone[D['beds'][i]['species']],3)
public=[]
for s,arr in enumerate(D['paths'].values()):
 p=unary_union([LineString(j['coords']).buffer(j['width']*.5,quad_segs=6,cap_style='flat') for j in arr])
 public.append(p)
 ground(f'공개_보행면_{s+1}',p,.235 if s==0 else .249,(.435,.349,.250) if s==0 else (.386,.326,.261),3,True)
ctxC=[paint(v,(.139,.214,.075),.11) for v in G['v']]
make('검수용_DSM_도심_실제지형',G['v'],G['f'],ctxC,context,False)
# Low pale stone edge seen in the official walkway photograph; no invented fencing or signs.
stone=[];stonef=[];stonec=[];rng=random.Random(270769)
north=unary_union(shapes[:8]); nEdge=[]
for a in D['paths']['0']:
 if a['way'] not in (372158939,372158932):continue
 l=LineString(a['coords'])
 for sgn in (-1,1):
  e=l.offset_curve(sgn*.98)
  for p in (q for q in getattr(e,'geoms',[e]) if q.geom_type=='LineString'):
   for k in range(int(p.length/.58)):
    q=p.interpolate((k+.5)*.58);x,y=q.coords[0]
    if not north.buffer(5.0).covers(q):continue
    start=len(stone); rr=rng.uniform(.147,.232)
    vv=[]
    for h in (.169,.311,.355):
     for i in range(6):
      a0=i*math.tau/6;k0=(1 if h<.351 else .67)*rng.uniform(.79,1.07)
      vv.append((x+rr*k0*math.cos(a0),y+rr*k0*math.sin(a0),z(x,y)+h+rng.uniform(-.012,.012)))
    ff=[(j*6+i,j*6+(i+1)%6,(j+1)*6+(i+1)%6,(j+1)*6+i) for j in (0,1) for i in range(6)]+[tuple(range(12,18))]
    stone+=vv;stonef += [tuple(start+i for i in t) for t in ff];stonec +=[paint(v,(.315,.321,.253),.19) for v in vv]
make('야생화정원_길가_낮은_자연석_경계',stone,stonef,stonec)
# Plant stock: separate geometry for slender octagonal stem, angled tapered leaf with midrib, calyx,
# folded overlapping petals with material gradient, and central pistil/stamens. No textures/cards.
pal={
 'poppy':[[(.77,.017,.010),(.320,.013,.007),(.96,.079,.017)],[(.81,.061,.076),(.321,.017,.032),(.92,.177,.161)]],
 'eschscholzia':[[(.88,.265,.014),(.63,.094,.014),(.95,.522,.037)],[(.96,.447,.03),(.76,.184,.008),(.98,.665,.081)]],
 'pink':[[(.82,.165,.291),(.47,.058,.155),(.96,.341,.49)],[(.91,.725,.686),(.74,.306,.375),(.93,.872,.795)]],
 'green':[[(.159,.244,.077),(.12,.177,.053),(.24,.32,.097)],[(.20,.283,.089),(.134,.228,.076),(.32,.385,.14)]]
}
def plantModel(spec,kind):
 R=random.Random(91973+sum(map(ord,spec))*31+kind*173)
 vs=[];fs=[];cs=[]
 def add(vv,ff,cc):
  n=len(vs);vs.extend([tuple(Vector(p)*.001) for p in vv]);fs.extend([tuple(n+p for p in f) for f in ff]);cs.extend(cc)
 h={'poppy':R.uniform(.56,.71),'eschscholzia':R.uniform(.33,.48),'pink':R.uniform(.54,.68),'green':R.uniform(.27,.58)}[spec]
 dx,dy=R.uniform(-.08,.08),R.uniform(-.062,.062)
 def o(t):return Vector((dx*t*t,dy*t**2,h*t))
 # Three/four ring solid connected stem.
 for k,(t,rr) in enumerate([(0,.008),(.4,.008),(.76,.006),(1,.0045)]):
  c=o(t)
  for i in range(5):
   a=i*math.tau/5
   if k==0 and i==0: vv=[]
   vv.append(c+Vector((rr*math.cos(a),rr*math.sin(a),0)))
 ff=[(k*5+i,k*5+(i+1)%5,(k+1)*5+(i+1)%5,(k+1)*5+i) for k in range(3) for i in range(5)]
 add(vv,ff,[(.102,.225,.047) if i%5<=2 else (.135,.262,.053) for i in range(20)])
 for k in range(5 if spec=='green' else 4):
  at=.15+.68*(k+R.random()*.28)/(5 if spec=='green' else 4);a=R.uniform(0,math.pi/3)+k*2.4
  u=Vector((math.cos(a),math.sin(a),0));v=Vector((-u.y,u.x,0));up=Vector((0,0,1))
  l=R.uniform(.085,.165)*(1-.49*at);w=l*(.105 if spec in ('eschscholzia','pink') else .235)
  c=o(at);m=c+u*l*.5+up*l*.22;q=c+u*l+up*l*R.uniform(.2,.63)
  add([c,m-v*w,q,m+v*w,m+up*.016],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],[(.08,.169,.034),(.105,.211,.051),(.174,.270,.065),(.118,.222,.046),(.147,.291,.053)])
 # Native folded basal leaves and grass provide a lower continuous vegetation layer.
 for k in range(10 if spec=='green' else 8):
  a=k*2.39996+R.uniform(-.36,.36); u=Vector((math.cos(a),math.sin(a),0));v=Vector((-u.y,u.x,0));up=Vector((0,0,1))
  extent=R.uniform(.13,.32); height=R.uniform(.15,.45); base=u*R.uniform(.05,.20)
  a0=base-v*.012;b0=base+v*.011;c0=base+u*extent+up*height*.72; d0=base+u*(extent*.28)+up*(height*.83)
  add([a0,b0,c0,d0],[(0,1,3),(1,2,3)],[(.065,.144,.038),(.075,.195,.039),(.162,.292,.061),(.09,.217,.039)])
 if spec!='green':
  col0,col1,col2=pal[spec][kind]
  variants=2 if spec=='poppy' else 2 if spec=='eschscholzia' else 3
  for j in range(variants):
   center=o(1-j*.29)+Vector((j*.105*math.cos(2*j),j*.12*math.sin(2*j),0))
   if j:
    a=Vector((0,0,h*(.52 if j==1 else .43)));par=o(.66 if j==1 else .52)
    q=center.lerp(par,.43); vv=[]
    for v0,r0 in [(par,.0048),(q,.0033),(center,.0024)]:
     for p in range(4):
      aa=p*math.tau/4;vv.append(v0+Vector((math.cos(aa)*r0,math.sin(aa)*r0,0)))
    add(vv,[(q0*4+p,q0*4+(p+1)%4,(q0+1)*4+(p+1)%4,(q0+1)*4+p) for q0 in range(2) for p in range(4)],[(.108,.237,.049)]*12)
   num=4 if spec!='pink' else 5
   radius={'poppy':.071,'eschscholzia':.052,'pink':.037}[spec]*R.uniform(.83,1.19)*(1-j*.14)
   tilt=R.uniform(-.3,.34)
   for t in range(num):
    a=t*math.tau/num+R.uniform(-.13,.13);u=Vector((math.cos(a),math.sin(a),math.sin(a)*tilt)); v=Vector((-math.sin(a),math.cos(a),math.cos(a)*tilt)); up=Vector((0,0,1))
    w=radius*R.uniform(.47,.72);r=radius*R.uniform(.87,1.1)
    # Triangulated curved petal: broad shoulders, lifted outside lip, colored base.
    vv=[center+u*radius*.19,center+u*r*.62+v*w*.54+up*radius*.24,center+u*r*.88+v*w+up*radius*.40,
        center+u*r*1.10+up*radius*.39,center+u*r*.93-v*w*.94+up*radius*.34,
        center+u*r*.53-v*w*.65+up*radius*.20,center+u*r*.68+up*radius*.18]
    add(vv,[(6,i,(i+1)%6) for i in range(6)],[col1,col0,col2,col2,col0,col0,col0])
   midc=(.09,.035,.023) if spec=='poppy' else (.82,.48,.034)
   vv=[center+Vector((0,0,radius*.39))]+[center+Vector((radius*.24*math.cos(k*math.tau/7),radius*.24*math.sin(k*math.tau/7),radius*.15)) for k in range(7)]
   add(vv,[(0,i+1,(i+1)%7+1) for i in range(7)],[midc]*8)
 return make(f'원본 식물_{spec}_{kind}',vs,fs,cs,None,False,veg,True)
stock={(tag,j):plantModel(tag,j) for tag in pal for j in range(2)}
# Far prototypes are editable, but hidden in native validation cameras. Web reuses the exact
# positions/rotations of the high meshes, so changing level cannot move or relocate a flower.
for (tag,j),full in stock.items():
 r=random.Random(91973+sum(map(ord,tag))*31+j*173)
 h={'poppy':r.uniform(.56,.71),'eschscholzia':r.uniform(.33,.48),'pink':r.uniform(.54,.68),'green':r.uniform(.27,.58)}[tag]
 dx,dy=r.uniform(-.08,.08),r.uniform(-.062,.062)
 rr={'poppy':.072,'eschscholzia':.053,'pink':.046,'green':.07}[tag]
 v=[(-.012,0,0),(.012,0,0),(dx+.008,dy,h),(dx-.007,dy,h),
    (0,-.008,0),(0,.008,0),(dx,dy+.005,h),(dx,dy-.005,h),
    (dx*.24,dy*.24,h*.43),(dx*.35-.14,dy*.35+.04,h*.55),(dx*.35-.07,dy*.35+.03,h*.61),
    (dx*.27,dy*.27,h*.28),(dx*.33+.15,dy*.39-.068,h*.45),(dx*.33+.12,dy*.39-.025,h*.49)]
 f=[(0,1,2),(0,2,3),(4,5,6),(4,6,7),(8,9,10),(11,12,13)]
 colors=[(.100,.22,.048)]*len(v)
 if tag!='green':
  for t in range(2):
   u=.95 if t==0 else .61; x=dx*u*u+(0 if t==0 else -.046); y=dy*u*u+(0 if t==0 else .108); h1=h*u; q=rr*(1 if t==0 else .73)
   k=len(v); v.extend([(x,y,h1),(x+q,y,h1+q*.29),(x,y+q,h1+q*.28),(x-q,y,h1+q*.29),(x,y-q,h1+q*.28)])
   f.extend([(k,k+1+m,k+1+(m+1)%4) for m in range(4)]); colors.extend([pal[tag][j][1],*[pal[tag][j][0]]*4])
 proto=make(f'GardenFarPrototype_{tag}_{j}',[tuple(Vector(p)*.001) for p in v],f,colors,site,True,veg,True)
 proto.hide_render=True
rand=random.Random(847612); counts=Counter(); batches={}
def inst(spec,j,x,y,scale,i):
 k=(i,spec,j,int((x-750)/45),int((y-100)/45))
 if k not in batches:
  b=bpy.data.objects.new('초화묶음_'+ '_'.join(map(str,k)),None);natives[i].objects.link(b);b.parent=root
  b.location=pos((k[3]+.5)*45+750,(k[4]+.5)*45+100,Z)
  export.append(b);batches[k]=b
 p=batches[k];ob=bpy.data.objects.new(f'{spec}_{j}_{counts[spec]:05d}',stock[(spec,j)])
 natives[i].objects.link(ob);ob.parent=p
 h=z(x,y)+.122
 ob.location=Vector(pos(x,y,h))-p.location
 ob.rotation_euler=(rand.uniform(-.17,.17),rand.uniform(-.15,.15),rand.uniform(0,math.tau));ob.scale=(scale*rand.uniform(.86,1.12),scale*rand.uniform(.88,1.11),scale)
 counts[spec]+=1;export.append(ob)
for k,(s,v) in enumerate(zip(shapes,D['beds'])):
 siteid=v['site'];sp=v['species'];a,b,c,d=s.bounds;inside=prep(s.buffer(-.06))
 # Irregular micro patches rather than flowers in exactly styled lines; spatially bounded draw groups.
 h=.62 if siteid==0 else .68
 for i in range(math.floor(a/h),math.ceil(c/h)):
  for j in range(math.floor(b/h),math.ceil(d/h)):
   x=(i+rand.uniform(.10,.91))*h;y=(j+rand.uniform(.11,.86))*h
   if not inside.covers(Point(x,y)):continue
   wav=math.sin(x*.147+y*.371)+.58*math.cos(x*.211-y*.692)
   prob=(v['relativeDensity']*h*h) * (.91+.20*wav)
   if rand.random()>min(.94,prob):continue
   actual=sp if rand.random()>.22+.1*math.sin(x*.3+y*.20) else 'green'
   alt=1 if rand.random()<(.22 if actual=='poppy' else .48) else 0
   inst(actual,alt,x,y,rand.uniform(.67,1.31),siteid)
# Optional lower bare stem foreground clipped to authored beds; no roots cross mapped public lanes.
OUT.mkdir(parents=True,exist_ok=True);bpy.ops.object.select_all(action='DESELECT')
for o in export:o.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(OUT/'east-historic-garden.raw.glb'),export_format='GLB',use_selection=True,export_gpu_instances=True,export_extras=True,export_vertex_color='MATERIAL',export_yup=True)
meta=dict(worldOrigin=[X,Y,Z],targetNaturalElevations=[z(*p)/2 for p in D['targets']],instances=dict(counts),spatialBatchCount=len(batches),plantPrototypeCount=len(stock),runtimeIsCurrentBloom=False,bedCount=len(shapes))
(OUT/'east-historic-garden-metrics.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=28;S.cycles.use_denoising=False;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=92;S.render.resolution_x=1180;S.render.resolution_y=700
S.world=bpy.data.worlds.new('따뜻한 봄 자연광');S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.533,.703,.965,1);bg.inputs[1].default_value=.43
sun=bpy.data.lights.new('연한 서쪽 햇빛','SUN');sun.energy=3.35;sun.angle=.1;o=bpy.data.objects.new('연한 서쪽 햇빛',sun);context.objects.link(o);o.rotation_euler=Vector((.54,-.57,-.63)).to_track_quat('-Z','Y').to_euler()
S.view_settings.view_transform='AgX'
def cam(n,site,target,l):
 ca=bpy.data.cameras.new(n);ca.clip_start=.00007;ca.clip_end=4;ca.lens=l
 ob=bpy.data.objects.new(n,ca);context.objects.link(ob);ob.location=Vector(site)/1000;ob.rotation_euler=(Vector(target)/1000-ob.location).to_track_quat('-Z','Y').to_euler();return ob
xc,yc=D['targets'][1]
cameras=[
 ('north',cam('야생화정원 곡선망',[X+75,Y-86,Z+72],[X,Y,Z],42)),
 ('south',cam('해자 방향 꽃띠',[xc-60,yc-70,z(xc,yc)+39],[xc+24,yc+13,z(xc,yc)],51)),
 ('petals',cam('양귀비 높이의 검토',[xc-4,yc+11,z(xc-4,yc+11)+1.56],[xc+12,yc+32,z(xc+12,yc+32)+.56],41))]
S.camera=cameras[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'east-historic-garden.blend'),compress=True)
if '--render' in sys.argv:
 for n,c in cameras:
  S.camera=c;S.render.filepath=str(OUT/f'east-historic-garden-{n}.jpg');bpy.ops.render.render(write_still=True)
