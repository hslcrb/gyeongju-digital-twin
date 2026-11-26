"""Build old round and newer pagoda-form Songdaemal exteriors and just their nearshore rock."""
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
def project(x,y):return Vector(((x-129.211)*mx,(y-35.832)*111132))
ground=runpy.run_path(str(a.repo/'scripts/road-ground.py'))['from_asset'](a.terrain,lambda n:'DSM' in n)
def level(q,fallback=None):
 h=ground.ray_cast((*q,1500),(0,0,-1),2300)[0]
 if h:return h.z
 if fallback is not None:return fallback
 raise ValueError('lighthouse footing beyond Gampo terrain')
anchor=project(*D['anchorLonLat'])
root=bpy.data.objects.new('songdaemal-lighthouse-focus',None);bpy.context.scene.collection.objects.link(root)
z0=level(anchor);root.location=(anchor.x*.001,anchor.y*.001,z0*.001)
root['osm_anchor']=str(D['newLighthouseNode']);root['scope']='old and new Songdaemal public exteriors + immediate natural rocks; no lights operation/navigation charts or interiors'
P={'oldWhite':(.865,.851,.764),'oldTrim':(.77,.762,.687),'newStone':(.762,.731,.628),'pagodaEdge':(.676,.652,.561),'metal':(.114,.129,.126),
   'glass':(.053,.116,.133),'tile':(.094,.118,.105),'tileRib':(.154,.18,.16),'redWood':(.332,.112,.067),'greenWood':(.115,.229,.171),
   'lawnStone':(.338,.356,.312),'terraceEarth':(.209,.261,.116),'rockSlate':(.287,.295,.258),'rockDark':(.199,.206,.183),'rockBrown':(.301,.265,.217),'rockWet':(.166,.184,.164)}
mats={}
for k,c in P.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=.26 if k=='glass' else .78;mats[k]=m
batch={};F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
class Local:
 def __init__(self,name,o,d=0.,z=None):
  self.name=name;self.o=o;self.z=level(o) if z is None else z
  self.U=Vector((math.cos(d),math.sin(d)));self.V=Vector((-math.sin(d),math.cos(d)))
 def pos(self,x,y):return self.o+self.U*x+self.V*y
 def add(self,name,k,q,f):
  v,fs=batch.setdefault((self.name+' · '+name,k),([],[]));n=len(v)
  for x,y,h in q:
   P=self.pos(x,y)-anchor;v.append((P.x*.001,P.y*.001,(h+self.z-z0)*.001))
  fs.extend(tuple(n+i for i in g) for g in f)
 def box(self,n,k,x,y,h,w,d,s):
  self.add(n,k,[(x+i*w/2,y+j*d/2,h+t*s/2) for t in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],F)
 def turn(self,n,k,rings,s=44,x=0,y=0):
  q=[(x+r*math.cos(math.tau*i/s),y+r*math.sin(math.tau*i/s),h) for h,r in rings for i in range(s)]
  f=[(j*s+i,j*s+(i+1)%s,(j+1)*s+(i+1)%s,(j+1)*s+i) for j in range(len(rings)-1) for i in range(s)]
  f.extend([tuple(reversed(range(s))),tuple(range(s*(len(rings)-1),s*len(rings)))])
  self.add(n,k,q,f)
 def tube(self,n,k,a,b,r,s=6):
  A,B=Vector(a),Vector(b);w=(B-A).normalized();u=w.cross(Vector((0,0,1)) if abs(w.z)<.91 else Vector((1,0,0))).normalized();v=w.cross(u)
  q=[tuple(P+r*(u*math.cos(i*math.tau/s)+v*math.sin(i*math.tau/s))) for P in (A,B) for i in range(s)]
  self.add(n,k,q,[(i,(i+1)%s,(i+1)%s+s,i+s) for i in range(s)]+[tuple(range(s-1,-1,-1)),tuple(range(s,2*s))])
oldXY=project(*D['oldCylinderApproxLonLat']);old=Local('old-round',oldXY,math.radians(-12))
def fit(site,w,l):
 samples=[level(site.pos(x,y),site.z) for x,y in ((0,0),(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2))]
 site.z=sorted(samples)[len(samples)//2]+.16
 return samples
og=fit(old,5.0,5.0)
def footing(site,name,mat,x,y,w,l):
 pts=[(x-w/2,y-l/2),(x+w/2,y-l/2),(x+w/2,y+l/2),(x-w/2,y+l/2)]
 groundZ=[level(site.pos(a,b),site.z)-site.z for a,b in pts]
 site.add(name,mat,[(a,b,min(-.26,groundZ[i]-.24)) for i,(a,b) in enumerate(pts)]+[(a,b,.12) for a,b in pts],F)
 return min(min(-.26,h-.24) for h in groundZ)+site.z
oldFoot=footing(old,'square plinth seated into cape terrain','oldTrim',0,0,5.4,5.6)
old.box('square shaft pedestal','oldWhite',0,0,.49,4.72,4.88,.98)
old.turn('tapered cylindrical white shaft','oldWhite',[(.90,1.76),(1.27,1.68),(2.17,1.57),(6.4,1.36),(9.2,1.28),(10.48,1.45),(11.30,1.42),(12.30,1.43)])
old.turn('subtle collar moldings under round balcony','oldTrim',[(8.75,1.31),(8.87,1.46),(9.02,1.49),(9.17,1.4),(9.34,1.34)])
old.turn('broad round viewing balcony','oldWhite',[(11.67,1.43),(12.0,1.62),(12.33,2.12),(12.46,2.26),(12.61,2.28),(12.78,2.24)])
old.turn('dark exterior lantern glazing','glass',[(12.72,1.39),(14.52,1.39)],24)
old.turn('preserved cream lantern cap','oldWhite',[(14.48,1.45),(14.58,1.50),(14.76,1.29),(15.04,1.08),(15.13,.28)])
for i in range(20):
 t=math.tau*i/20;c,s=math.cos(t),math.sin(t)
 old.tube('lantern window dividing ribs','oldTrim',(c*1.4,s*1.4,12.75),(c*1.4,s*1.4,14.47),.039)
 old.tube('dark round gallery railing','metal',(c*2.12,s*2.12,12.75),(c*2.12,s*2.12,13.45),.025)
 for H in (13.13,13.44):
  T=math.tau*(i+1)/20;old.tube('dark round gallery railing','metal',(c*2.12,s*2.12,H),(math.cos(T)*2.12,math.sin(T)*2.12,H),.026)
for H,r in ((5.35,1.44),(10.2,1.47)):
 old.tube('round dark porthole inset', 'glass',(r-.09,0,H),(r+.025,0,H),.183,18)
old.box('photographed front entrance recess','glass',0,-1.85,2.50,1.12,.22,2.72)
for x in (-.75,.75):old.box('light entrance jambs','oldWhite',x,-1.97,2.62,.22,.27,3.1)
for i in range(16):
 t=math.pi*i/16;T=math.pi*(i+1)/16
 old.tube('small arched entrance hood','oldWhite',(.77*math.cos(t),-1.99,3.92+.51*math.sin(t)),(.77*math.cos(T),-1.99,3.92+.51*math.sin(T)),.13)
for i in range(6):
 old.box('white entrance-front steps','oldTrim',0,-2.31-i*.25,.91-i*.125,2.52,.31,.26)
newXY=project(*D['newTowerVisualTraceLonLat']);new=Local('new-pagoda',newXY,math.radians(88.0))
bf=[project(*q) for q in D['heritageRoofApproxLonLat'][:-1]]
bounds=[((q-newXY).dot(new.U),(q-newXY).dot(new.V)) for q in bf]
x0,x1=min(q[0] for q in bounds),max(q[0] for q in bounds);y0,y1=min(q[1] for q in bounds),max(q[1] for q in bounds)
w,l=x1-x0,y1-y0;cx,cy=(x0+x1)/2,(y0+y1)/2
ng=fit(new,w*.75,l*.75)
newFoot=footing(new,'main building masonry footing seated into grade','lawnStone',cx,cy,w-.28,l-.30)
# A shallow draped shoulder at the cape terrace keeps the coarse DSM slope joined to the plinth.
# This is a visual transition, not an additional mapped feature or a path.
inner=[(cx+i*(w/2+.06),cy+j*(l/2+.06)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
outer=[(cx+i*(w/2+8.5),cy+j*(l/2+8.5)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
for k in range(4):
 a2=Vector(inner[k]);b2=Vector(inner[(k+1)%4]);oa=Vector(outer[k]);ob=Vector(outer[(k+1)%4])
 count=max(2,math.ceil((b2-a2).length/1.7));pts=[]
 for j in range(count+1):
  p2=a2.lerp(b2,j/count);zPhys=level(new.pos(*p2),new.z)-new.z
  for f in (0.,.27,.65,1.):
   r=p2.lerp(oa.lerp(ob,j/count),f);zz=level(new.pos(*r),new.z)-new.z
   rz=max(zz+.013,max(-.73,zPhys)*(1-f)+zz*f) if f else max(-.73,zPhys)
   pts.append((*r,rz))
 fs=[(i,i+1,i+5,i+4) for k in range(count) for i in range(k*4,k*4+3)]
 new.add('terrain transition beneath projected terrace','terraceEarth',pts,fs)

new.box('refitted hanok-shaped base pale masonry','newStone',cx,cy,2.22,w-2.4,l-1.5,4.20)
for side in (-1,1):
 for i in range(10):
  x=x0+2.5+i*(w-5)/9
  new.box('dark glazed carriage-bay outlines','glass',x,cy+side*(l*.45),2.02,1.65,.21,2.03)
  new.box('red-brown visible pillar bays','redWood',x-.99,cy+side*(l*.46),2.16,.19,.28,3.78)
 new.box('green trim on wooden eave assembly','greenWood',cx,cy+side*(l*.46),4.12,w-1,.25,.23)
def hanok():
 n=math.ceil(w/.48);k=14
 def cell(i,j):
  x=cx+(w+1.2)*(i/n-.5);y=cy+(l+1.15)*(j/k-.5)
  e=abs(2*j/k-1);return x,y,4.62+3.0*max(0.,1-e)**1.31+.37*abs(2*i/n-1)**5*e
 vs=[cell(i,j) for j in range(k+1) for i in range(n+1)]
 ff=[(p,p+1,p+n+2,p+n+1) for j in range(k) for p in range(j*(n+1),j*(n+1)+n)]
 new.add('hanok-base dark gabled clay roof','tile',vs,ff)
 for i in range(n+1):
  for j in range(k):
   A,B=cell(i,j),cell(i,j+1)
   new.tube('hanok-base structural tile ridges','tileRib',(A[0],A[1],A[2]+.04),(B[0],B[1],B[2]+.04),.054)
 new.tube('hanok base long roof ridge','tile',cell(0,k//2),cell(n,k//2),.14)
hanok()
for i,(width,start) in enumerate(((5.7,6.25),(4.75,9.61),(3.94,12.36))):
 height=(2.60,2.19,1.92)[i]
 new.box(f'pagoda stage {i+1} limestone wall','newStone',0,0,start+height*.51,width,width,height*1.02)
 new.box(f'pagoda stage {i+1} rim moulding','pagodaEdge',0,0,start+.16,width+.46,width+.46,.24)
 W=width+1.85;N=4
 q=[(x*a/2,y*a/2,z) for a,z in [(W,start+height-.05),(width-.12,start+height+.61)] for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
 new.add(f'pagoda stage {i+1} flared stone eaves','newStone',q,F)
new.turn('new pagoda cap dark glazing','glass',[(14.31,1.46),(15.97,1.46)],28)
new.turn('small dark pagoda lantern rim','metal',[(14.25,1.64),(14.40,1.70)])
new.turn('shallow bronze-grey lantern pavilion cap','metal',[(15.96,1.55),(16.13,1.65),(16.35,1.21),(16.56,.28)])
for i in range(14):
 t=math.tau*i/14;co,si=math.cos(t),math.sin(t)
 new.tube('lantern glazing dark slim mullions','metal',(1.48*co,1.48*si,14.34),(1.48*co,1.48*si,16.10),.037)
# Actual nearshore rock traces, not inferred continuous beach or farther reefs. Drape each footprint's sampled terrain.
local=Local('shore-rocks',anchor,0,0);rng=random.Random(576409430)
for row in D['rockTraces']:
 polygon=[project(*ll) for ll in row['outlineLonLat'][:-1]];c=sum(polygon,Vector((0,0)))/len(polygon)
 if sum(A.x*B.y-A.y*B.x for A,B in zip(polygon,polygon[1:]+polygon[:1]))<0:polygon.reverse()
 n=len(polygon);R=6;q=[]
 for k in range(R):
  r=1.-k/R
  for i,v in enumerate(polygon):
   p=c.lerp(v,r);h=min(5.0,max(-.1,level(p,-.19)))+(1-r*r)**1.6*row['reliefModelM']*(.79+.077*math.cos(i*1.8))
   q.append((p.x-anchor.x,p.y-anchor.y,h))
 q.append((c.x-anchor.x,c.y-anchor.y,min(5.0,max(0,level(c,-.11)))+row['reliefModelM']*.86))
 f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(R-1) for i in range(n)]
 f.extend(((R-1)*n+i,(R-1)*n+(i+1)%n,R*n) for i in range(n));f.append(tuple(range(n-1,-1,-1)))
 for p in f:
  mat=rng.choice(['rockSlate','rockDark','rockBrown','rockWet'])
  local.add(row['id']+' irregular close-shore rock platform',mat,[q[i] for i in p],[tuple(range(len(p)))])
 for A,B in zip(polygon,polygon[1:]+polygon[:1]):
  L=(B-A).length
  if L<2.2:continue
  for j in range(max(1,int(L/2.8))):
   if rng.random()<.51:continue
   p=A.lerp(B,(j+rng.uniform(.23,.71))/max(1,int(L/2.8))).lerp(c,rng.uniform(.08,.60));v=p-anchor
   h=min(5.0,max(-.15,level(p,-.20)))+.23;s=rng.uniform(.54,1.32)
   local.add('additional stratified rocks hugging traced edge',rng.choice(['rockSlate','rockBrown','rockDark']),
    [(v.x+s*dx,v.y+s*dy*.72,h+H*s) for H,scale in ((-.21,1),(.32,.87),(.61,.62)) for dx,dy in ((-scale,-scale),(scale,-scale),(scale,scale),(-scale,scale))],
    [(3,2,1,0),(8,9,10,11),*((j+i,j+(i+1)%4,j+(i+1)%4+4,j+i+4) for j in (0,4) for i in range(4))])
for (name,k),(v,f) in batch.items():
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();me.materials.append(mats[k])
 ob=bpy.data.objects.new(name+' · '+k,me);ob.parent=root;bpy.context.scene.collection.objects.link(ob)
 ob['part']=name.split(' · ')[0]
a.out.mkdir(parents=True,exist_ok=True);stem='songdaemal-lighthouse-exterior'
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/(stem+'.blend')).resolve()))
bpy.ops.export_scene.gltf(filepath=str((a.out/(stem+'.glb')).resolve()),export_format='GLB',export_extras=True)
(a.out/(stem+'-metrics.json')).write_text(json.dumps({'focusNode':root.name,'centerXYM':[round(v,3) for v in anchor],'visualBaseM':round(z0,4),
 'towerParts':[{ 'id':s.name,'centerXYM':[round(v,3) for v in s.o],'visualBaseM':round(s.z,4),'terrainProbeM':[round(r,4) for r in t],
   'plinthMinZVisualM':round(oldFoot if s is old else newFoot,4)} for s,t in [(old,og),(new,ng)]],
 'oldHeightModelM':15.13,'newHeightModelM':16.56,'roofPlanApproxM':[round(w,2),round(l,2)],'rockTraceCount':len(D['rockTraces']),'meshCount':len(batch)},indent=2)+'\n')
