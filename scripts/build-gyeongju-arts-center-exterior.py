"""Model the public Arts Center structures and fountain plaza in city coordinates."""
import argparse,json,math,runpy,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser(description=__doc__)
for k in ('source','terrain','out','repo'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
terrain=runpy.run_path(str(a.repo/'scripts/road-ground.py'))['from_asset'](a.terrain,lambda n:'DSM' in n)
D=json.loads(a.source.read_text());m=111320*math.cos(math.radians(35.832))
def xy(lon,lat):return Vector(((lon-129.211)*m,(lat-35.832)*111132))
C=xy(*D['centerLonLat'])
def gr(x,y):
 q=terrain.ray_cast((x,y,1800),(0,0,-1),2400)[0]
 if not q:raise ValueError('coordinate off terrain')
 return q.z
z=gr(*C)+.2
root=bpy.data.objects.new('gyeongju-arts-center-focus',None)
root.location=(*[x*.001 for x in C],z*.001);root['osm_node']=str(D['node']);root['scope']='public exterior and outdoor plaza; visual approximations'
bpy.context.scene.collection.objects.link(root)
colors={'white':(.83,.812,.744),'whiteWarm':(.74,.722,.649),'porcelain':(.76,.747,.70),'bronze':(.47,.402,.305),
 'aluminum':(.39,.485,.503),'glass':(.069,.23,.258),'glassB':(.103,.3,.323),'glassC':(.06,.17,.205),
 'mullion':(.23,.293,.30),'shadow':(.072,.074,.070),'step':(.59,.56,.465),'stone':(.53,.513,.473),
 'stoneDark':(.373,.365,.33),'water':(.052,.154,.164),'nozzle':(.22,.243,.247)}
bank={}
for k,c in colors.items():
 mat=bpy.data.materials.new(k);mat.diffuse_color=(*c,1);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=mat.diffuse_color;bs.inputs['Metallic'].default_value=.46 if k in ('aluminum','bronze','mullion','nozzle') else 0.
 bs.inputs['Roughness'].default_value=.25 if k in ('glass','glassB','water') else .68;bank[k]=mat
F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
class Set:
 def __init__(self,name,origin,direction,oid):
  self.name=name;self.o=Vector(origin);self.V=Vector(direction).normalized();self.U=Vector((self.V.y,-self.V.x))
  self.base=gr(*self.o)+.44;self.meshes={};self.id=oid
 def p(self,x,y):
  return self.o+self.U*x+self.V*y
 def local(self,q):
  o=Vector(q)-self.o;return o.dot(self.U),o.dot(self.V)
 def h(self,x,y):
  return gr(*self.p(x,y))-self.base
 def add(self,g,mat,pts,faces,smooth=False):
  mv,mf=self.meshes.setdefault((g,mat,smooth),([],[]));o=len(mv)
  for x,y,h in pts:
   q=self.p(x,y)-C
   mv.append((q.x*.001,q.y*.001,(self.base-z+h)*.001))
  mf.extend(tuple(o+i for i in f) for f in faces)
 def box(self,g,mat,x,y,h,w,l,d):
  self.add(g,mat,[(x+i*w/2,y+j*l/2,h+k*d/2) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],F)
 def slab(self,g,mat,poly,top,low):
  if sum(x*b[1]-y*b[0] for (x,y),b in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
  n=len(poly);q=[Vector((x,y,0)) for x,y in poly]
  ff=[tuple(i if isinstance(i,int) else q.index(i) for i in p) for p in tessellate_polygon([q])]
  rs=lambda v,x,y:v(x,y) if callable(v) else v
  self.add(g,mat,[(x,y,rs(v,x,y)) for v in (low,top) for x,y in poly],
    [*(f[::-1] for f in ff),*(tuple(i+n for i in f) for f in ff),*((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))])
 def tube(self,g,mat,a,b,R,sides=6):
  A,B=Vector(a),Vector(b);w=(B-A).normalized();u=w.cross(Vector((0,0,1)) if abs(w.z)<.94 else Vector((1,0,0))).normalized();v=w.cross(u)
  pts=[tuple(P+R*(math.cos(math.tau*i/sides)*u+math.sin(math.tau*i/sides)*v)) for P in (A,B) for i in range(sides)]
  self.add(g,mat,pts,[*((i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)),tuple(range(sides-1,-1,-1)),tuple(range(sides,2*sides))])
 def flush(self):
  for (g,k,smooth),(v,f) in self.meshes.items():
   nam=f"{self.name} · {g} · {k}"
   me=bpy.data.meshes.new(nam);me.from_pydata(v,[],f);me.update();me.materials.append(bank[k])
   if smooth:
    for p in me.polygons:p.use_smooth=True
   o=bpy.data.objects.new(nam,me);o.parent=root;o['osm_source']=str(self.id);bpy.context.scene.collection.objects.link(o)
  return len(self.meshes)
def ring(w,l,segments=72):
 return [(w*math.cos(k*math.tau/segments),l*math.sin(k*math.tau/segments)) for k in range(segments)]

def place_building(idx):
 v=[xy(*p) for p in D['buildings'][idx]['outlineLonLat'][:-1]]
 o=sum(v,Vector((0.,0.)))/len(v)
 if idx==0:
  o=(v[0]+v[1]+v[2]+v[-1])*.25
 S=Set('main' if idx==0 else 'pavilion',o,(.26,.966),D['buildings'][idx]['id'])
 return S,[S.local(p) for p in v]
main,p=place_building(0)
u0,u1=min(x for x,y in p),max(x for x,y in p);v0,v1=min(y for x,y in p),max(y for x,y in p)
W,L=(u1-u0),v1-v0;mid=(u0+u1)/2
main.slab('mapped building envelope supporting plinth','stone',p,2.6,lambda x,y:min(-2.8,main.h(x,y)-.68))
# The primary south face follows the tan/black aluminum swept cover behind glazed wings and a white vessel-like central projection.
fac=v0+9.3; fw=W*.82; left,right=mid-fw/2,mid+fw/2
main.box('opaque mass behind visible glass','shadow',mid,(fac+v1-5)/2,16.8,fw,v1-fac-5,28.4)
for j in range(23):
 x=left+fw*(j+.5)/23
 for i in range(14):
  k=('glass','glassB','glassC')[(j+2*i)%3]
  main.box('south blue-green curtain wall',k,x,fac-.21,4.0+i*1.78,fw/23-.07,.13,1.71)
 main.box('vertical facade mullions', 'mullion',left+fw*j/23,fac-.32,15.58,.12,.13,24.0)
for z2 in [4.+i*1.78-.9 for i in range(15)]:
 main.box('horizontal facade shelf joints','mullion',mid,fac-.34,z2,fw,.15,.095)
for side in (-1,1):
 xx=mid+side*(fw/2+.06)
 for j in range(30):
  y=fac+2+j*((v1-fac-9)/30)
  for i in range(9):
   main.box('side curtain wall panels',('glass','glassC')[i%2],xx,y,4.7+i*2.62,.13,(v1-fac-9)/30-.15,2.49)
  main.box('side vertical metal fins','mullion',xx+side*.075,y,15.3,.18,.11,23.)
# White tapered exterior central form with a teal glazed crown. Front protrusion matched to the photographed public side.
shellY=fac+1.3
profile=[(5.55,6.9,3.70),(7.2,8.45,5.3),(10.2,10.2,6.7),(15.6,11.4,7.6),(21.5,12.0,7.9),(26.1,12.05,7.65)]
N=80
def vessel(pts,group,mat):
 v=[(mid+a*math.cos(math.tau*i/N),shellY+b*math.sin(math.tau*i/N),h) for h,a,b in pts for i in range(N)]
 faces=[(k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i) for k in range(len(pts)-1) for i in range(N)]
 main.add(group,mat,v,faces,True)
vessel(profile,'porcelain convex central vessel','white')
vessel([(26.03,12.06,7.63),(29.64,11.63,7.24),(31.47,10.28,6.53)],'teal glass collar above vessel','glassB')
for i in range(38):
 d=i*math.tau/38
 main.tube('glazed collar sashes','mullion',(mid+12.08*math.cos(d),shellY+7.68*math.sin(d),26.2),(mid+10.33*math.cos(d),shellY+6.62*math.sin(d),31.45),.075)
backY=v1-5
main.box('rear service-volume exterior silhouette only','porcelain',mid,backY-16,18.50,W*.84,27,31.)
# Curved aluminum roof: raised outer corners, softly swept roof plane, no artificial gable.
nx,ny=36,56
def lid(x,y):
 q=(x-mid)/(W*.57);t=(y-v0)/(v1-v0)
 return 32.2+3.75*q*q+(2.8-.22*math.cos(3*t))*((t-.53)/.64)**2
xygrid=[(mid+W*.57*(2*i/nx-1),v0-3+(L+6)*j/ny) for j in range(ny+1) for i in range(nx+1)]
Ngrid=len(xygrid);top=[(x,y,lid(x,y)) for x,y in xygrid];bot=[(x,y,h-.66) for x,y,h in top]
qf=[(i,i+1,i+nx+2,i+nx+1) for j in range(ny) for i in range(j*(nx+1),j*(nx+1)+nx)]
main.add('swept aluminum roof surface','aluminum',top,qf,True)
main.add('warm aluminum soffit','bronze',bot,[f[::-1] for f in qf],True)
for j in (0,ny):
 for i in range(nx):
  ia=j*(nx+1)+i;main.add('curved roof fascia','bronze',(top[ia],top[ia+1],bot[ia+1],bot[ia]),[(0,1,2,3)])
for i in (0,nx):
 for j in range(ny):
  ia=j*(nx+1)+i;ib=ia+nx+1;main.add('curved roof fascia','bronze',(top[ia],top[ib],bot[ib],bot[ia]),[(0,1,2,3)])
main.box('shadow line across public portal','shadow',mid,fac-7.2,3.25,37,2.6,2.9)
for i in range(-7,8):
 main.box('public entrance exterior glazing','glass',mid+i*2.30,fac-8.65,3.18,2.17,.10,2.65)
for i in range(-8,9):main.box('slender exterior entrance sashes','mullion',mid+i*2.30,fac-8.76,3.16,.09,.13,2.75)
for k in range(10):
 y=fac-9.8-k*.55
 h=2.57-k*.22
 main.box('front terrace steps • scale inferred','step',mid,y,h-.15,35.5+k*1.14,.58,.30)
pav,Q=place_building(1);i0,i1=min(x for x,y in Q),max(x for x,y in Q);j0,j1=min(y for x,y in Q),max(y for x,y in Q)
pm=(i0+i1)*.5;extent=(i1-i0)*.5
pav.slab('mapped low pavilion outline','stone',Q,1.20,lambda x,y:min(-1.5,pav.h(x,y)-.5))
def pcurve(t):
 w=extent*((.62+.38*math.sin(math.pi*t))*max(.18,1-((t-.46)/.67)**4))
 h=2.0+14.6*math.sin(math.pi*t)**.93
 return w,h
def pv(u,t):
 w,h=pcurve(t);x=pm+u*w;y=j0+(j1-j0)*t
 return x,y,.90+h*(1-u*u)**.66
for j in range(40):
 t0,t1=j/40,(j+1)/40
 for i in range(28):
  u,v=-1+2*i/28,-1+2*(i+1)/28
  pav.add('low curved white shell','whiteWarm',[pv(u,t0),pv(v,t0),pv(v,t1),pv(u,t1)],[(0,1,2,3)],True)
# South glass bow: a readable leaning glass skirt beneath the white outer lip.
def bow(u,top):
    w=extent*.83;arc=max(0.,1.-u*u)
    return pm+w*u,j0+3.+(1.-arc)*7.8+(4.2 if top else 0.),1.23+(10.2*arc**.60 if top else 0.)
for i in range(25):
 u,v=-.97+1.94*i/25,-.97+1.94*(i+1)/25
 A,B,C2,D2=bow(u,False),bow(v,False),bow(v,True),bow(u,True)
 pav.add('low curved green-glazed exterior','glassB',[A,B,C2,D2],[(0,1,2,3)],True)
 pav.tube('angled pavilion window ribs','mullion',A,D2,.064)
 pav.tube('outer lip rim along pavilion glass','whiteWarm',D2,C2,.285)
# Fountain precinct is in the circular south forecourt, not an interior/stage layout.
fxy=xy(*D['fountain']['lonLat']);plaza=Set('plaza',fxy,(.26,.966),D['fountain']['id'])
for k,r in enumerate((14.0,16.3,19.2,22.0)):
 p=ring(r,r*.98);plaza.slab('mapped fountain plaza radial paving','stone' if k%2 else 'stoneDark',p,lambda x,y:plaza.h(x,y)+.18-k*.035,lambda x,y:plaza.h(x,y)-.04-k*.035)
r=6.1
plaza.slab('modelled round fountain inner basin','water',ring(r,r),lambda x,y:plaza.h(x,y)+.215,lambda x,y:plaza.h(x,y)+.09)
plaza.slab('radial paving and approach apron','stone',[(-12,-33),(12,-33),(10,-14),(-10,-14)],lambda x,y:plaza.h(x,y)+.04,lambda x,y:plaza.h(x,y)-.09)
for i in range(14):
 d=i*math.tau/14;x,y=3.2*math.cos(d),3.2*math.sin(d);h=plaza.h(x,y)+.22
 plaza.tube('inactive stylized fountain nozzle','nozzle',(x,y,h),(x,y,h+.14),.12)
counts={r.name:r.flush() for r in (main,pav,plaza)}
a.out.mkdir(parents=True,exist_ok=True)
stem='gyeongju-arts-center-exterior'
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/(stem+'.blend')).resolve()))
bpy.ops.export_scene.gltf(filepath=str((a.out/(stem+'.glb')).resolve()),export_format='GLB',export_extras=True)
met={'centerXYM':[round(v,3) for v in C],'visualBaseM':round(z,3),'worldFocus':'gyeongju-arts-center-focus','mainGroundXYM':[round(v,3) for v in main.o],
     'fountainXYM':[round(v,3) for v in fxy],'mainAxisM':[round(W,2),round(L,2)],'meshByZone':counts,
     'osmBuildings':[i['id'] for i in D['buildings']],'osmFountain':D['fountain']['id']}
(a.out/(stem+'-metrics.json')).write_text(json.dumps(met,indent=2)+'\n')
