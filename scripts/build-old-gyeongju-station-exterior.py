"""Author the preserved, publicly visible former Gyeongju railway station exterior."""
import argparse,json,math,random,runpy,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser(description=__doc__)
for k in ('source','terrain','out','font','repo'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
gr=runpy.run_path(str(a.repo/'scripts/road-ground.py'))['from_asset'](a.terrain,lambda n:n.startswith('terrain'))
D=json.loads(a.source.read_text());M=111320*math.cos(math.radians(35.832))
def xy(lon,lat):return (M*(lon-129.211),111132*(lat-35.832))
E,N=xy(*D['originLonLat'])
def u2xy(x,y):return E+y,N-x
def local(xy):return N-xy[1],xy[0]-E
def ground(x,y):
 h=gr.ray_cast((*u2xy(x,y),1200),(0,0,-1),1900)[0]
 if h is None:raise ValueError('outside mapped city')
 return h.z
z=ground(0,-6)+.21
root=bpy.data.objects.new('old-gyeongju-station-focus',None);bpy.context.scene.collection.objects.link(root)
root['osm_way']=D['footprintWay'];root['scope']='preserved 2026 public exterior; not the current KTX station or an interior model'
root.location=(E*.001,N*.001,z*.001)
P={'brick':(.37,.125,.071),'brickLight':(.405,.151,.089),'brickDim':(.314,.102,.058),'mortar':(.496,.348,.27),
 'stone':(.45,.449,.393),'stoneEdge':(.57,.561,.476),'porch':(.48,.527,.456),'wood':(.250,.083,.043),'roof':(.117,.094,.078),
 'tileRib':(.245,.180,.132),'ridge':(.212,.155,.107),'glass':(.049,.157,.181),'glassLight':(.109,.238,.274),
 'frame':(.533,.556,.508),'ink':(.04,.049,.046),'white':(.86,.85,.76),'grass':(.218,.392,.068),'pave':(.437,.401,.334)}
mats={}
for k,c in P.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=.32 if 'glass' in k else .71;mats[k]=m
batch={}
F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def add(n,k,pts,faces):
 v,f=batch.setdefault((n,k),([],[]));offset=len(v)
 v.extend((.001*y,-.001*x,.001*h) for x,y,h in pts)
 f.extend(tuple(offset+i for i in p) for p in faces)
def box(n,k,x,y,z,w,l,d):
 add(n,k,[(x+i*w*.5,y+j*l*.5,z+h*d*.5) for h in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],F)
def slab(n,k,poly,l,h):
 if sum(x*d[1]-y*d[0] for (x,y),d in zip(poly,poly[1:]+poly[:1]))<0:poly.reverse()
 q=[Vector((x,y,0)) for x,y in poly];N2=len(q)
 tris=[tuple(i if isinstance(i,int) else q.index(i) for i in f) for f in tessellate_polygon([q])]
 tris=[f if (q[f[1]]-q[f[0]]).cross(q[f[2]]-q[f[0]]).z>0 else f[::-1] for f in tris]
 add(n,k,[(x,y,v(x,y) if callable(v) else v) for v in (l,h) for x,y in poly],
    [*(f[::-1] for f in tris),*(tuple(i+N2 for i in p) for p in tris),*((i,(i+1)%N2,(i+1)%N2+N2,i+N2) for i in range(N2))])
def tube(n,k,a,b,r,s=5):
 A,B=Vector(a),Vector(b);w=(B-A).normalized();u=w.cross(Vector((0,0,1)) if abs(w.z)<.93 else Vector((1,0,0))).normalized();v=w.cross(u)
 add(n,k,[tuple(P+r*(u*math.sin(i*math.tau/s)+v*math.cos(i*math.tau/s))) for P in (A,B) for i in range(s)],
     [*((i,i+s,(i+1)%s+s,(i+1)%s) for i in range(s)),tuple(range(s)),tuple(reversed(range(s,2*s)))])
fp=[local(xy(*p)) for p in D['footprintLonLat'][:-1]]
slab('OSM-mapped old station outline foundation','stone',fp,lambda x,y:min(-.7,ground(x,y)-z-.19),1.05)
def oldroof(label,X,Y,W,L,base,H):
 nx,ny=math.ceil(W/.34),16
 def rz(x,y):
  t=abs((y-Y)/(L/2));u=abs((x-X)/(W/2))
  hip=max(0,1-u)*4
  return base+H*min(1,hip)*max(0.,1-t)**1.43+.42*u**7+.19*t**2*u**3
 G=[(X-W/2+W*i/nx,Y-L/2+L*j/ny) for j in range(ny+1) for i in range(nx+1)]
 pp=[(x,y,rz(x,y)) for x,y in G]
 ff=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
 add(label+' · curved clay tile surface','roof',pp,ff)
 for j in range(ny):
  for i in range(nx+1):
   a,b=pp[j*(nx+1)+i],pp[(j+1)*(nx+1)+i]
   tube(label+' · clay tile ridges','tileRib',(a[0],a[1],a[2]+.028),(b[0],b[1],b[2]+.028),.042,5)
 if W>20:
  for j in range(2):
   tube(label+' · raised ridge','ridge',(X-W*.37,Y,rz(X-W*.37,Y)+.08+j*.10),(X+W*.37,Y,rz(X+W*.37,Y)+.08+j*.10),.13)
  for d in (-1,1):
   x=X+d*W*.366
   tube(label+' · ridge upturn','ridge',(x,Y,rz(x,Y)+.12),(x+d*.39,Y,rz(x,Y)+.46),.12)
 for side in (-1,1):
  Yv=Y+side*L/2
  for i in range(nx):
   a,b=X-W/2+W*i/nx,X-W/2+W*(i+1)/nx
   tube(label+' · red eave band','wood',(a,Yv,rz(a,Yv)-.10),(b,Yv,rz(b,Yv)-.10),.104)
  box(label+' · painted roof eaves','wood',X,Y+side*(L/2-.38),base-.10,W-.42,.67,.22)
vols=[(-22.0,0.55,23.3,13.8,4.1,'north wing'),
      (7.2,2.25,47.0,18.0,5.65,'historic middle roof'),
      (46.8,2.45,30.4,18.8,3.5,'low south annex')]
for x,y,w,l,h,n in vols:
 box(n+' · masonry exterior','brick',x,y,(h+1.02)*.5,w,l,h-1.02)
 box(n+' · stone plinth band','stoneEdge',x,y-l/2-.04,1.03,w,.11,.28)
 box(n+' · mortar field','mortar',x,y-l/2-.029,(h+1.11)*.5,w,.025,h-1.11)
 rng=random.Random(560878472+int(x))
 for j in range(int((h-1.14)/.15)):
  for i in range(int(w/.40)):
   bx=x-w/2+.22+i*.40+(j%2)*.20
   if bx>x+w/2-.18:continue
   box('running bond visible brickwork',rng.choices(['brick','brickLight','brickDim'],[7,2,1])[0],bx,y-l/2-.06,1.24+j*.15,.382,.040,.133)
 oldroof(n,x,y,w+.77,l+.88,h,2.8 if n=='historic middle roof' else 1.46)
# Current glazed public exterior behind the restored pale projecting canopy.
X=7.53;Y=-11.67
oldroof('small central porch gable',X,-6.1,13.8,3.45,5.66,1.01)
box('stone porch brackets and roof slab','porch',X,Y-.32,4.30,16.1,4.15,.43)
box('stone porch cornice','stoneEdge',X,Y-2.36,4.52,16.4,.33,.21)
for x in (X-7.45,X-.25,X+7.41):
 box('three exterior square porch piers','porch',x,Y-1.7,2.22,.68,.62,3.90)
 box('porch pier cap','stoneEdge',x,Y-1.7,4.05,.84,.79,.20)
box('porch windows background','ink',X,Y+.75,2.39,13.7,.16,3.51)
for i in range(10):
 x=X-6.25+i*1.38
 box('current public glass portal','glassLight' if i%3 else 'glass',x,Y+.61,2.42,1.33,.055,3.46)
 box('portal metal floor-to-ceiling mullions','frame',x-.68,Y+.57,2.44,.052,.05,3.52)
box('glazed portal upper sash','frame',X,Y+.55,2.98,13.8,.05,.064)
box('white preserved old station nameboard','white',X,Y-2.42,5.1,7.25,.24,1.13)
font=bpy.data.fonts.load(str(a.font))
cr=bpy.data.curves.new('old sign lettering','FONT');cr.body='(구) 경주역';cr.font=font;cr.size=1.04;cr.align_x='CENTER';cr.align_y='CENTER';cr.extrude=.012
o=bpy.data.objects.new('temp letters',cr);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update()
ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());j=ev.to_mesh()
add('preserved west nameboard characters','ink',[(X+p.co.x,Y-2.56-p.co.z,5.1+p.co.y) for p in j.vertices],[tuple(p.vertices) for p in j.polygons]);ev.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True)
def window(x,y,w,h,floor):
 box('window frame in photograph-based bays','frame',x,y-.13,floor+h/2,w+.15,.08,h+.15)
 box('dark unlit glass without exhibition art','glass',x,y-.19,floor+h/2,w,.05,h)
 box('window sash horizontal','frame',x,y-.24,floor+h*.37,w,.04,.05)
 for dx in (-w/6,w/6):box('window sash vertical','frame',x+dx,y-.25,floor+h/2,.039,.04,h)
for x,w in ((-12,2.0),(-4.7,2.45),(19.8,2.3),(25.7,2.7),(31.7,2.4)):
 window(x,-6.97,w,2.35,1.22)
window(-24,-6.4,1.8,1.7,1.35)
for x in (41.8,49.0,56.2):window(x,-7.00,1.9,1.47,1.32)
box('front paved threshold','pave',X,Y-2.1,.20,22.,4.32,.35)
lawn=[local(xy(*p)) for p in D['plazaTraceLonLat'][:-1]]
slab('2023-present public lawn overlay • visible aerial outline','grass',lawn,lambda x,y:ground(x,y)-z-.06,lambda x,y:ground(x,y)-z+.095)
for (n,k),(v,f) in batch.items():
 m=bpy.data.meshes.new(n);m.from_pydata(v,[],f);m.update();m.materials.append(mats[k])
 o=bpy.data.objects.new(n+' · '+k,m);o.parent=root;bpy.context.scene.collection.objects.link(o)
a.out.mkdir(parents=True,exist_ok=True);stem='old-gyeongju-station-exterior'
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/(stem+'.blend')).resolve()))
bpy.ops.export_scene.gltf(filepath=str((a.out/(stem+'.glb')).resolve()),export_format='GLB',export_extras=True)
(a.out/(stem+'-metrics.json')).write_text(json.dumps({'focusNode':root.name,'centerXYM':[round(t,3) for t in (E,N)],'visualBaseM':round(z,3),'mappedExtentM':[round(max(t[i] for t in fp)-min(t[i] for t in fp),2) for i in (0,1)],'meshCount':len(batch),'osmWay':D['footprintWay'],'lawnTraceCorners':len(lawn)},indent=2)+'\n')
