"""Georeference Donggungwon's publicly documented glass-and-metal conservatory exteriors."""
import argparse,json,math,runpy,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser(description=__doc__)
for k in ('source','terrain','out','font','repo'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
data=json.loads(a.source.read_text());mx=111320*math.cos(math.radians(35.832))
def proj(lo,la):return Vector(((lo-129.211)*mx,(la-35.832)*111132))
tree=runpy.run_path(str(a.repo/'scripts/road-ground.py'))['from_asset'](a.terrain,lambda n:'DSM' in n)
def level(p):
 h=tree.ray_cast((*p,1700),(0,0,-1),2700)[0]
 if not h:raise ValueError('Site off terrain')
 return h.z
anchor=proj(*data['referenceLonLat']);Z=level(anchor)
root=bpy.data.objects.new('bomun-donggungwon-focus',None);root.location=(anchor.x*.001,anchor.y*.001,Z*.001)
bpy.context.scene.collection.objects.link(root)
root['scope']='only two conservatory public shells and visible approach, image-derived approximate; no animal park or interiors'
mats={};pal={'glass':(.128,.269,.277),'shade':(.119,.23,.24),'pale':(.184,.342,.348),'roof':(.179,.319,.324),'roofAlt':(.205,.379,.395),'silver':(.566,.60,.574),'white':(.713,.701,.629),'stone':(.477,.455,.395),'warm':(.708,.47,.168),'grass':(.286,.334,.122),'soil':(.40,.356,.24),'dusk':(.221,.267,.225),'black':(.029,.069,.065)}
for k,c in pal.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Metallic'].default_value=.35 if k in ('silver','warm') else .07;b.inputs['Roughness'].default_value=.27 if k in ('glass','shade','pale','roof','roofAlt') else .72;mats[k]=m
F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
font=bpy.data.fonts.load(str(a.font))
class Hall:
 def __init__(self,row):
  self.row=row;self.c=proj(*row['centerLonLat']);t=math.radians(row['widthFacingDeg'])
  self.U=Vector((math.cos(t),math.sin(t)));self.V=Vector((-math.sin(t),math.cos(t)));self.z=level(self.c)+.28
  self.p=[((proj(*loc)-self.c).dot(self.U),(proj(*loc)-self.c).dot(self.V)) for loc in row['outlineLonLat'][:-1]]
  if sum(x*b[1]-y*b[0] for (x,y),b in zip(self.p,self.p[1:]+self.p[:1]))<0:self.p.reverse()
  self.batch={}
  self.x0,self.x1=min(x for x,y in self.p),max(x for x,y in self.p)
  self.y0,self.y1=min(y for x,y in self.p),max(y for x,y in self.p)
  self.w,self.l=self.x1-self.x0,self.y1-self.y0
  # Put the photographed entrance at the rendered approach rather than the raised DSM beneath the main roof.
  if row['id']=='main':self.z=level(self.p2(0,self.y0-4.7))+.11
 def p2(self,x,y):return self.c+self.U*x+self.V*y
 def g(self,x,y):return level(self.p2(x,y))-self.z
 def add(self,n,k,p,f):
  v,fs=self.batch.setdefault((n,k),([],[]));i=len(v)
  for x,y,h in p:
   q=self.p2(x,y)-anchor;v.append((q.x*.001,q.y*.001,(self.z-Z+h)*.001))
  fs.extend(tuple(i+j for j in g) for g in f)
 def box(self,n,k,x,y,h,w,l,d):
  self.add(n,k,[(x+i*w/2,y+j*l/2,h+c*d/2) for c in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],F)
 def tube(self,n,k,a,b,r,S=6):
  A,B=Vector(a),Vector(b);w=(B-A).normalized();u=w.cross(Vector((0,0,1)) if abs(w.z)<.94 else Vector((1,0,0))).normalized();v=w.cross(u)
  self.add(n,k,[tuple(q+r*(u*math.cos(i*math.tau/S)+v*math.sin(i*math.tau/S))) for q in (A,B) for i in range(S)],[(i,(i+1)%S,(i+1)%S+S,i+S) for i in range(S)]+[tuple(range(S-1,-1,-1)),tuple(range(S,2*S))])
 def slab(self):
  N=len(self.p);v=[Vector((x,y,0)) for x,y in self.p]
  f=[tuple(i if isinstance(i,int) else v.index(i) for i in q) for q in tessellate_polygon([v])]
  f=[q if (v[q[1]]-v[q[0]]).cross(v[q[2]]-v[q[0]]).z>0 else q[::-1] for q in f]
  self.add('verified OSM footprint stone plinth','stone',
    [(x,y,min(-1.35,self.g(x,y)-.16)) for x,y in self.p]+[(x,y,1.06) for x,y in self.p],
    [*(q[::-1] for q in f),*(tuple(N+q for q in t) for t in f),*((i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N))])
 def frame(self,x0,x1,y0,y1,z,h,step,decor=False):
  W=x1-x0;L=y1-y0
  for axis,sign in [(0,-1),(0,1),(1,-1),(1,1)]:
   a,b=(x0,x1) if axis==0 else (y0,y1);K=math.ceil((b-a)/step)
   t=(y0 if sign==-1 else y1) if axis==0 else (x0 if sign==-1 else x1)
   def at(s,h,offset=0.):return (s,t+sign*offset,h) if axis==0 else (t+sign*offset,s,h)
   for i in range(K):
    ss=a+(b-a)*i/K;ee=a+(b-a)*(i+1)/K
    R=math.ceil((h-z)/1.21)
    for j in range(R):
     z0=z+(h-z)*j/R;z1=z+(h-z)*(j+1)/R
     self.add('opaque tinted glass exterior panes',('glass','pale','shade')[(i+2*j)%3],
       [at(ss+.038,z0+.037),at(ee-.038,z0+.037),at(ee-.038,z1-.037),at(ss+.038,z1-.037)],[(0,1,2,3)])
     if decor and axis==0 and sign==-1 and i%3==1 and j in (1,2):
      self.tube('visible decorative lattice diagonals','silver',at(ss+.14,z0+.18,.04),at(ee-.1,z1-.18,.04),.026,4)
    self.tube('primary glass curtainwall uprights','silver',at(ss+.015,z,.07),at(ss+.015,h,.07),.055,4)
   for j in range(math.ceil((h-z)/1.21)+1):
    v=z+(h-z)*j/math.ceil((h-z)/1.21)
    self.tube('horizontal glazed wall frame','silver',at(a,v,.06),at(b,v,.06),.043,4)
 def hip(self,x0,x1,y0,y1,base,rise,crest,over):
  x0-=over;x1+=over;y0-=over;y1+=over
  cx=(x0+x1)/2;cy=(y0+y1)/2;W=x1-x0;D=y1-y0
  NX,NY=math.ceil(W/1.38),math.ceil(D/1.08)
  def v(i,j):
   x,y=x0+W*i/NX,y0+D*j/NY
   u,t=(x-cx)/(W*.5),(y-cy)/(D*.5)
   H=base+rise*min(max(0.,(1-abs(u))/(1-crest)),max(0.,1-abs(t)))**1.36 + .19*abs(u*t)**5
   return x,y,H
  for i in range(NX):
   for j in range(NY):
    self.add('reflective hipped roof glazing','roof' if (i+j)%5 else 'roofAlt',
       [v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1)],[(0,1,2,3)])
  for i in range(NX+1):
   for j in range(NY):
    A,B=v(i,j),v(i,j+1)
    self.tube('roof structural lattice','silver',(A[0],A[1],A[2]+.028),(B[0],B[1],B[2]+.028),.036,4)
  for i in range(NX):
   for j in range(NY+1):
    A,B=v(i,j),v(i+1,j)
    self.tube('roof structural lattice','silver',(A[0],A[1],A[2]+.028),(B[0],B[1],B[2]+.028),.036,4)
  for e in (-1,1):
   x=cx+e*W*.5*crest
   self.tube('warm ridge-tip ornament from public photos','warm',(x,cy,base+rise),(x+e*.49,cy,base+rise+.62),.17,6)
  for j in (0,NY):
   for i in range(NX):self.tube('bright projecting roof edges','silver',v(i,j),v(i+1,j),.10)
 def label(self,text,y,z,x=0):
  self.box('small exterior sign carrier','dusk',x,y+.15,z,9.8,.22,1.15)
  c=bpy.data.curves.new('public exterior wordmark','FONT');c.body=text;c.font=font;c.size=.76;c.extrude=.012;c.align_x='CENTER';c.align_y='CENTER'
  o=bpy.data.objects.new('tmp',c);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh()
  self.add('exterior greenhouse letters','white',[(x+v.co.x,y-v.co.z,z+v.co.y) for v in me.vertices],[tuple(f.vertices) for f in me.polygons]);e.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True)
 def flush(self):
  for (name,k),(v,f) in self.batch.items():
   obj=self.row['id']+' · '+name+' · '+k
   m=bpy.data.meshes.new(obj);m.from_pydata(v,[],f);m.update();m.materials.append(mats[k])
   o=bpy.data.objects.new(obj,m);bpy.context.scene.collection.objects.link(o);o.parent=root;o['osm_way']=self.row['osmWay']
  return {'id':self.row['id'],'centerXYM':[round(e,3) for e in self.c],
      'visualBaseM':round(self.z,3),'axisM':[round(t,2) for t in (self.w,self.l)],'frontEN':[-v for v in self.V],'meshCount':len(self.batch),'osmWay':self.row['osmWay']}

def lawn(h,base):
 # Simple public face foreground, no invitation for onsite navigation; slabs follow extrapolated mesh terrain.
 for i in range(22):
  y=base-(i+.32)*1.25
  z=h.g(0,y)+.122
  h.box('public front stepped stone approach — layout approximation','stone',0,y,z,4.05,1.01,.13)
 for x in (-11.5,11.5):
  y=base-8.8;z=h.g(x,y)+.12
  for H,W,D in ((.11,1.28,.22),(.34,.94,.25),(.56,.67,.21),(1.48,.31,1.62),(2.43,.62,.23),(2.68,.61,.42),(2.97,.96,.22),(3.29,.32,.46)):
   h.box('stone lantern pair seen outside main hall','white',x,y,z+H,W,W,D)
 for i in range(7):
  y=base-4-i*2.5
  for j in range(12):
   q=-math.pi/2+j*math.pi/12;r=-math.pi/2+(j+1)*math.pi/12
   def step(k):
    x=2.72*math.sin(k);return (x,y,h.g(x,y)+.13+3.2*math.cos(k))
   h.tube('photographed approach arch series','warm',step(q),step(r),.043)
def main(h):
 h.slab()
 x0,x1,y0,y1=h.x0+1.6,h.x1-1.6,h.y0+2,h.y1-1.6
 h.frame(x0,x1,y0,y1,1.06,6.9,2.38,True)
 h.hip(x0,x1,y0,y1,7.0,4.5,.58,.61)
 h.frame(x0+8.7,x1-8.7,y0+6.3,y1-6.3,9.80,13.76,2.46,True)
 h.hip(x0+8.5,x1-8.5,y0+6.05,y1-6.05,13.68,3.80,.64,.74)
 h.hip(-8.6,8.6,y0-4.75,y0+.36,4.19,1.24,.51,.37)
 h.frame(-8.6,8.6,y0-4.3,y0+.07,1.03,4.23,2.20,True)
 h.label('식물원 본관',y0-4.47,3.76)
 lawn(h,y0-5.)
def second(h):
 h.slab()
 x0,x1,y0,y1=h.x0+1.6,h.x1-1.7,h.y0+.95,h.y1-1.
 h.frame(x0,x1,y0,y1,1.05,6.62,2.09,True)
 h.hip(x0,x1,y0,y1,6.63,3.46,.50,.55)
 h.frame(-11.9,11.9,y0-3.65,y0+.22,1.05,3.55,2.02,True)
 h.hip(-12.05,12.05,y0-4.08,y0+.23,3.54,.95,.64,.46)
 h.label('동궁식물원 2관',y0-3.85,3.33)
 for i in range(7):
  y=y0-4.2-i*1.1;h.box('forecourt pavers visible outside second hall','stone',0,y,h.g(0,y)+.12,7.9-i*.17,.97,.12)
count=[]
for d in data['conservatories']:
 h=Hall(d);(main if d['id']=='main' else second)(h);count.append(h.flush())
a.out.mkdir(parents=True,exist_ok=True);stem='bomun-donggungwon-exterior'
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/(stem+'.blend')).resolve()))
bpy.ops.export_scene.gltf(filepath=str((a.out/(stem+'.glb')).resolve()),export_format='GLB',export_extras=True)
(a.out/(stem+'-metrics.json')).write_text(json.dumps({'centerXYM':[round(x,3) for x in anchor],'visualBaseM':round(Z,3),'focusNode':root.name,'zones':count},indent=2)+'\n')
