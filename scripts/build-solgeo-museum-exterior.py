"""Author exterior masses, near-shore draped water and OSM public approach at Solgeo."""
import argparse,json,math,random,runpy,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser(description=__doc__)
for k in ('source','terrain','out','repo'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
D=json.loads(a.source.read_text());mx=111320*math.cos(math.radians(35.832))
def xy(lo,la):return Vector(((lo-129.211)*mx,(la-35.832)*111132))
terrain=runpy.run_path(str(a.repo/'scripts/road-ground.py'))['from_asset'](a.terrain,lambda n:'DSM' in n)
def gr(q):
 hit=terrain.ray_cast((*q,1500),(0,0,-1),2200)[0]
 if hit is None:raise ValueError('outside region')
 return hit.z
root=bpy.data.objects.new('solgeo-museum-focus',None);bpy.context.scene.collection.objects.link(root)
C=xy(*D['referenceLonLat']);z=gr(C)
root.location=(C.x*.001,C.y*.001,z*.001);root['scope']='reference-derived public exterior, near-site OSM outdoor paths and Apyeongji only; no art or inside'
P={'wall':(.587,.546,.435),'wallBlue':(.539,.531,.463),'wallLight':(.652,.605,.479),'boards':(.456,.435,.375),'roof':(.18,.19,.162),'edge':(.565,.545,.464),'wood':(.255,.150,.087),'slat':(.333,.208,.123),'glass':(.057,.136,.138),'glassDark':(.034,.083,.087),'metal':(.142,.154,.136),'pave':(.449,.442,.381),'step':(.506,.475,.419),'pond':(.048,.137,.137),'stone':(.449,.441,.373),'stoneLight':(.533,.502,.422)}
M={}
for k,c in P.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=.29 if 'glass' in k or k=='pond' else .8;M[k]=m
F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
batch={}
def add(name,k,pts,faces,osm=None):
 vs,fs=batch.setdefault((name,k,osm),([],[]));o=len(vs)
 for x,y,h in pts:vs.append(((x-C.x)*.001,(y-C.y)*.001,(h-z)*.001))
 fs.extend(tuple(o+i for i in q) for q in faces)
def shell(name,k,P2,low,high,osm=None):
 q=[Vector((*v,0.)) for v in P2]
 if sum(u[0]*v[1]-u[1]*v[0] for u,v in zip(P2,P2[1:]+P2[:1]))<0:q.reverse()
 n=len(q)
 fs=[tuple(i if isinstance(i,int) else q.index(i) for i in t) for t in tessellate_polygon([q])]
 fs=[t if ((q[t[1]]-q[t[0]]).cross(q[t[2]]-q[t[0]])).z>0 else t[::-1] for t in fs]
 V=[(a,b,g(Vector((a,b))) if callable(g) else g) for g in (low,high) for a,b,_ in q]
 add(name,k,V,[*(t[::-1] for t in fs),*(tuple(n+k for k in t) for t in fs),*((k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n))],osm)
def box(name,k,pt,axis,zv,W,D,H,osm=None):
 axis=Vector(axis);t=Vector((-axis.y,axis.x));mid=Vector(pt)
 vs=[(*(mid+axis*W/2*i+t*D/2*j),zv+H/2*k) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
 add(name,k,vs,F,osm)
def ccw(poly):
 return poly if sum(u.x*v.y-u.y*v.x for u,v in zip(poly,poly[1:]+poly[:1]))>=0 else poly[::-1]
def facade(poly,base,top,id):
 # Board-form lines run with the exposed wall; bands and small joints do not claim surveyed panel sizes.
 for index,(u,v) in enumerate(zip(poly,poly[1:]+poly[:1])):
  line=(v-u);length=line.length;t=line.normalized();out=Vector((t.y,-t.x))
  if length<2.1:continue
  for l,h in enumerate([base+.34+j*.79 for j in range(max(2,math.floor((top-base-.14)/.79)))]):
   if h>top-.08:break
   n=math.ceil(length/2.1)
   for k in range(n):
    a=(k+.5)*length/n
    shade=('wallBlue','wallLight','wall','wall')[(index+l*3+k)%4]
    box('subdued board-formed exterior segments',shade,u+t*a+out*.014,t,h,length/n-.014,.026,.766)
   box('exposed horizontal board-form lines','boards',(u+v)*.5+out*.029,t,h-.394,length,.014,.021)
  if index==0:continue
  if id not in ('east-pond-edge','east-terraced-bar','middle-long','center-north','upper-bar'):continue
  if out.x<.48:continue
  # All glazing is a facade skin, no gallery inferred behind it.
  w=min(6.65,length*.66);c=(u+v)*.5+out*.086;zmid=top-2.65
  box('pond-facing recessed window trim','metal',c,t,zmid,w+.22,.095,2.8)
  for j in range(4):
   center=c+t*((j+.5)/4-.5)*w
   box('closed exterior glass panels','glassDark' if j%2 else 'glass',center+out*.060,t,zmid,w*.25-.08,.073,2.54)
  if id=='middle-long':
   for j in range(math.ceil(w/.25)):
    box('timber louvre screen seen outside','slat',c+t*(-.49*w+.25*j)+out*.12,t,zmid,w*.017,.076,2.66)
roofs=[]
for row in D['roofs']:
 points=ccw([xy(*ll) for ll in row['footprintLonLat'][:-1]])
 mid=sum(points,Vector((0,0)))/len(points)
 grades=sorted(gr(v) for v in points)
 base=gr(mid)+.18;top=max(base,grades[-1]-.44)+row['heightModelM']
 k='wall' if row['id'] not in ('middle-long','west-terraced-bar') else 'wallBlue'
 shell(row['id']+' mapped visible roof trace concrete mass',k,points,lambda q:min(base-.65,gr(q)-.36),top-.28)
 shell(row['id']+' matte surface and roof rim','roof',points,top-.29,top)
 expanded=[mid+(v-mid)*1.010 for v in points]
 for a0,b0 in zip(expanded,expanded[1:]+expanded[:1]):
  t=(b0-a0).normalized();box('thin cap at rim of stepped blocks','edge',(a0+b0)*.5,t,top+.02,(b0-a0).length,.165,.16)
 facade(points,base,top-.25,row['id'])
 roofs.append({'id':row['id'],'baseM':round(base,3),'crestM':round(top,3),'centroidXYM':[round(v,3) for v in mid]})
def sample(points,step):
 out=[]
 for a,b in zip(points,points[1:]):
  n=max(1,math.ceil((b-a).length/step))
  out.extend(a.lerp(b,j/n) for j in range(n))
 return [*out,points[-1]]
for i,row in enumerate(D['publicWaySegments']):
 q=sample([xy(*p) for p in row['lonLat']],2.2);S=len(q);top=[]
 for j,p in enumerate(q):
  d=(q[min(j+1,S-1)]-q[max(0,j-1)]).normalized();v=Vector((-d.y,d.x))
  for sign in (-1,1):
   s=p+1.05*sign*v;top.append((*s,gr(s)+.48))
 verts=top+[(x,y,h-.12) for x,y,h in top];N=2*S
 faces=[]
 for j in range(0,N-2,2):
  faces.extend(((j,j+2,j+3,j+1),(j+N+1,j+N+3,j+N+2,j+N),(j,j+N,j+N+2,j+2),(j+1,j+3,j+N+3,j+N+1)))
 faces.extend(((0,1,N+1,N),(N-1,N-2,2*N-2,2*N-1)))
 add(f'existing public park path {i+1}','pave',verts,faces,row['osmWay'])
for i,row in enumerate(D.get('visibleApronTracesLonLat',[])):
 poly=ccw([xy(*j) for j in row[:-1]])
 shell(f'visible outdoor apron trace {i+1}','step',poly,lambda q:gr(q)-.015,lambda q:gr(q)+.10)
pond=ccw([xy(*p) for p in D['pond']['outlineLonLat'][:-1]])
def refine(A,B,C,N):
 uv=[A+(B-A)*i/N+(C-A)*j/N for i in range(N+1) for j in range(N+1-i)]
 k=lambda i,j:i*(N+1)-(i*(i-1))//2+j
 T=[]
 for i in range(N):
  for j in range(N-i):
   T.append((k(i,j),k(i+1,j),k(i,j+1)))
   if j<N-i-1:T.append((k(i+1,j),k(i+1,j+1),k(i,j+1)))
 return uv,T
vg=[Vector((p.x,p.y,0)) for p in pond]
for face in tessellate_polygon([vg]):
 tri=[vg[i] if isinstance(i,int) else i for i in face]
 V,T=refine(*[Vector((v.x,v.y)) for v in tri],8)
 add('Apyeongji public pond shoreline surface','pond',[(p.x,p.y,gr(p)+.09) for p in V],T,D['pond']['osmWay'])
rng=random.Random(1009742242)
for v,w in zip(pond,pond[1:]+pond[:1]):
 direction=(w-v).normalized(); outward=Vector((direction.y,-direction.x))
 if ((w+v)*.5-C).length>95 or outward.x>-.12:continue
 for p in sample([v,w],1.9):
  pos=p+outward*rng.uniform(.30,1.6);h=gr(pos)+.12;s=rng.uniform(.24,.86)
  # Modest local riprap modeled after the photograph. No artwork or distinct sculpture is copied.
  pts=[(*pos,h+s*.73),(*pos,h-s*.36)]
  for theta in range(6):
   pos2=pos+s*Vector((math.cos(theta*math.tau/6),math.sin(theta*math.tau/6)))
   pts.append((*pos2,h+.09))
  add('western shoreline riprap stones, positions approximate','stone' if rng.random()<.61 else 'stoneLight',pts,[(0,2+i,2+(i+1)%6) for i in range(6)]+[(1,2+(i+1)%6,2+i) for i in range(6)],D['pond']['osmWay'])
for (name,k,osm),(v,f) in batch.items():
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();me.materials.append(M[k])
 obj=bpy.data.objects.new(name+' · '+k,me);obj.parent=root;bpy.context.scene.collection.objects.link(obj)
 if osm:obj['osm_source']=osm
 else:obj['source']='aerial outline + public facade reference; height/trim approximate'
a.out.mkdir(parents=True,exist_ok=True);s='solgeo-museum-exterior'
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/(s+'.blend')).resolve()))
bpy.ops.export_scene.gltf(filepath=str((a.out/(s+'.glb')).resolve()),export_format='GLB',export_extras=True)
(a.out/(s+'-metrics.json')).write_text(json.dumps({'focusNode':root.name,'centerXYM':[round(v,3) for v in C],'visualBaseM':round(z,3),'roofSections':roofs,'meshCount':len(batch),'pathCount':len(D['publicWaySegments']),'pondWay':D['pond']['osmWay']},indent=2)+'\n')
