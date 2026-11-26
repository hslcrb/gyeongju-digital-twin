"""Model only the existing Muyeol mound top and externally visible stonework."""
import argparse,importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import noise,Vector
A='muyeol-royal-tomb-exterior'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
params=p.parse_args(sys.argv[sys.argv.index('--')+1:]);params.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('ground',params.ground_script);ref=importlib.util.module_from_spec(sp);sp.loader.exec_module(ref)
base=ref.from_asset(params.terrain,lambda n:'DSM' in n)
f=111194.926644559;mlon,mlat=d['originLonLat']
def xy(lon,lat):return ((lon-mlon)*f*math.cos(math.radians(mlat)),(lat-mlat)*f)
X,Y=xy(*d['moundCenterLonLat'])
def dsm(x,y):
 h=base.ray_cast((x,y,2500),(0,0,-1),4000)[0]
 if h is None:raise ValueError((x,y))
 return h.z
Z=dsm(X,Y);Sx,Sy=xy(*d['steleCenterLonLat']);Ax,Ay=xy(*d['apronCenterLonLat'])
root=bpy.data.objects.new('muyeol-royal-tomb-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['osm_parcel']='477256798';root['scope']='present public exterior only, no rubbing or inscription'
mat={}
spec={'grass':(.197,.249,.094),'granite':(.45,.426,.370),'woodred':(.292,.066,.046),'gree':(.063,.25,.183),'greenpale':(.14,.364,.243),'gold':(.48,.322,.146),'roof':(.044,.059,.065),'roofblue':(.075,.098,.108),'roofdark':(.047,.067,.077),'standstone':(.312,.32,.295),'soil':(.243,.211,.147)}
for n,c in spec.items():
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.88
 if n in ['grass','granite']:
  attr=m.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='COLOR_0';m.node_tree.links.new(attr.outputs['Color'],bs.inputs['Base Color'])
 mat[n]=m
rng=random.Random(477256798)
class Batch:
 def __init__(self):self.v=[];self.f=[];self.c=[]
 def add(self,pts,f,mat,smooth=False):
  n=len(self.v);self.v+=pts
  for t in f:self.f.append(tuple(n+i for i in t));self.c.append((mat,smooth))
 def q(self,P,mat,smooth=False):self.add(P,[(0,1,2,3)],mat,smooth)
 def box(self,x,y,z,w,l,h,m):
  P=[(x+u*w*.5,y+v*l*.5,z+w0*h*.5) for w0 in [-1,1] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  self.add(P,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 def ell(self,x,y,z,a,b,c,m,N=20,L=12,rot=0):
  C,S=math.cos(rot),math.sin(rot);P=[];T=[]
  for j in range(L+1):
   q=math.pi*j/L
   for i in range(N):
    u=math.tau*i/N;p=math.sin(q)*math.cos(u)*a;r=math.sin(q)*math.sin(u)*b
    P.append((x+C*p-S*r,y+S*p+C*r,z+c*math.cos(q)))
  for j in range(L):
   for i in range(N):
    k=(i+1)%N;T.append((j*N+i,(j+1)*N+i,(j+1)*N+k,j*N+k))
  self.add(P,T,m,True)
 def pipe(self,P,r,m,N=7):
  V=[];F=[]
  for i,v in enumerate(P):
   at=Vector(v);dv=Vector(P[min(i+1,len(P)-1)])-Vector(P[max(i-1,0)])
   T=dv.normalized();axis=Vector((0,0,1))
   if abs(T.dot(axis))>.91:axis=Vector((0,1,0))
   u=T.cross(axis).normalized();p=T.cross(u).normalized()
   for j in range(N):
    q=math.tau*j/N;V.append(tuple(at+r*(u*math.cos(q)+p*math.sin(q))))
  for i in range(len(P)-1):
   for j in range(N):
    k=(j+1)%N;F.append((i*N+j,i*N+k,(i+1)*N+k,(i+1)*N+j))
  self.add(V,F,m,True)
 def emit(self,name,x0=X,y0=Y,z0=Z,angle=0,**ex):
  cs,sn=math.cos(angle),math.sin(angle);delta=[x0-X,y0-Y,z0-Z]
  me=bpy.data.meshes.new(name);me.from_pydata([((delta[0]+x*cs-y*sn)*.001,(delta[1]+x*sn+y*cs)*.001,(delta[2]+z)*.001) for x,y,z in self.v],[],self.f);me.update()
  o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=root
  names=list(dict.fromkeys(c for c,_ in self.c))
  for k in names:me.materials.append(mat[k])
  col=me.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='CORNER') if any(k in names for k in ['grass','granite']) else None
  for q,(k,s) in zip(me.polygons,self.c):
   q.material_index=names.index(k);q.use_smooth=s
   if col is None:continue
   for i in q.loop_indices:
    x,y,z=self.v[me.loops[i].vertex_index];u=noise.noise(Vector((x*1.6+.2,y*1.6-3,z*1.6)));v=noise.noise(Vector((x*.19+5,y*.19-.2,z*.19+10)))
    q0=1+.12*u+.16*v
    c=spec[k];col.data[i].color=(*(min(1,p*q0) for p in c),1)
  for k,v in ex.items():o[k]=v
  return o
# Actual rounded outer mound. Terrain continuation at the skirt, no void or underground geometry.
B=Batch();N=146;Nr=43;a,b=d['moundRenderedRadiusEastM'],d['moundRenderedRadiusNorthM']
def centerBase(x,y):return dsm(X+x,Y+y)-Z
def profile(t,q):
 e=math.cos(q);n=math.sin(q);pert=1+.018*math.cos(q*3)+.010*math.sin(q*5)
 x=a*t*e*pert-1.0*(1-t)**2;y=b*t*n*pert+.3*(1-t)**2
 h=13*max(0,math.cos(math.pi/2*t))**1.32
 if t>.82:
  smooth=(t-.82)/.18
  h*=1-.22*smooth**1.7
 h-=.078*t**19
 return x,y,centerBase(x,y)+h
B.v.append(profile(0,0))
for j in range(1,Nr+1):
 for k in range(N):B.v.append(profile(j/Nr,math.tau*k/N))
for k in range(N):B.f.append((0,k+1,(k+1)%N+1));B.c.append(('grass',True))
for j in range(1,Nr):
 for k in range(N):
  p=(j-1)*N+1;q=j*N+1;t=(k+1)%N
  B.f.extend(((p+k,q+k,q+t),(p+k,q+t,p+t)));B.c += [('grass',True),('grass',True)]
B.emit('Muyeol_Royal_Mound_GrassExterior',published_height_m=13.0,published_circumference_m=112)
# Individual irregular exposed pieces in sparse patches, not the full retaining ring.
B=Batch()
for ac0,nc in [(.11,5),(3.9,6),(5.22,5),(5.89,2)]:
 for i in range(nc):
  q=ac0+i*.028+rng.uniform(-.007,.007);x,y,z=profile(.963+rng.uniform(-.012,.025),q)
  B.ell(x,y,z+.067,rng.uniform(.12,.21),rng.uniform(.095,.17),rng.uniform(.09,.17),'granite',7,4,q)
B.emit('Muyeol_scattered_rough_stones_visible_only')
# Small exterior apron immediately outside the mound, not a road or reconstructed historic part.
B=Batch();apZ=dsm(Ax,Ay)
for j in range(10):
 for i in range(7):
  x=(i-3)*.69;y=(j-4.5)*.72
  z=dsm(Ax+x,Ay+y)-apZ
  B.box(x,y,z+.046,.682,.711,.101,'granite' if (i+j)%4 else 'standstone')
B.emit('Muyeol_short_visible_paving_apron',Ax,Ay,apZ)
# Stone portrait is freestanding and visible outdoors from the pavilion perimeter.
A0=math.radians(-37);cc,ss=math.cos(A0),math.sin(A0)
def stele_ground(x,y):
 return dsm(Sx+x*cc-y*ss,Sy+x*ss+y*cc)
Sbase=dsm(Sx,Sy);deck=max(stele_ground(x,y) for x in (-3.0,0,3.0) for y in (-2.9,0,2.9))+.12
B=Batch()
for j in range(14):
 for i in range(14):
  x=(i-6.5)*.43;y=(j-6.5)*.43
  B.box(x,y,deck-Sbase-.10,.418,.422,.205,'granite' if (i+2*j)%3 else 'standstone')
# Edge plinth faces extend into the actual hillside rather than floating at the level deck.
st=deck-Sbase
for x in (-3.01,3.01):
 for j in range(7):
  y=(j-3)*.85;g=stele_ground(x,y)-Sbase-.08
  B.box(x,y,(g+st)*.5,.19,.833,st-g,'granite')
for y in (-3.01,3.01):
 for j in range(7):
  x=(j-3)*.85;g=stele_ground(x,y)-Sbase-.08
  B.box(x,y,(g+st)*.5,.834,.18,st-g,'granite')
B.emit('Muyeol_open_shelter_visible_platform',Sx,Sy,Sbase,A0)
B=Batch()
B.box(0,0,.054,2.49,3.80,.108,'granite')
B.ell(0,.21,.37,1.162,1.38,.49,'granite',42,21)
# Stretched neck is a tapered set of smoothly transitioning silhouettes.
B.ell(0,-.82,.40,.45,.72,.31,'granite',29,16)
B.ell(0,-1.186,.56,.342,.653,.297,'granite',26,16)
B.ell(0,-1.556,.716,.340,.315,.25,'granite',30,17)
B.ell(0,-1.779,.626,.265,.133,.141,'granite',24,14)
for s in (-1,1):
 B.ell(s*.258,-1.60,.764,.073,.093,.056,'granite',14,8)
 B.ell(s*.127,-1.838,.708,.051,.021,.021,'standstone',12,7)
 for y,phi in [(-.69,-.32),(.99,.27)]:
  B.ell(s*1.00,y,.187,.25,.36,.164,'granite',21,12,s*phi)
  for k in range(4):
   B.ell(s*(.915+k*.076),y-.257,.129,.064,.108,.081,'granite',12,8,s*(phi+.05))
B.ell(0,1.493,.158,.124,.29,.081,'granite',18,9)
B.box(0,.25,.823,1.73,.86,.145,'granite')
B.emit('Muyeol_stele_turtle_pale_granite_exterior',Sx,Sy,deck,A0,heritage_length_m=3.8,heritage_width_m=2.49)
# Shallow ring geometric relief is representational; no inscription or rubbing.
B=Batch()
def shell(x,y):
 D=(x/1.162)**2+((y-.21)/1.38)**2
 return .37+.49*math.sqrt(max(0,1-D))
for row in range(-2,4):
 for j in range(-2,3):
  x=(j+.48*(row%2))*.331;y=.10+row*.372
  if (x/.93)**2+((y-.21)/1.16)**2>.81 or abs(x)<.70 and .0<y<.61:continue
  for radius in (.141,.166):
   out=[]
   for f0 in range(19):
    q=math.tau*f0/18
    # interpolate sides of a hexagon rather than drawing a circular line.
    ray=(q/(math.pi/3));k=math.floor(ray);p=ray-k;aa,bb=k*math.pi/3,(k+1)*math.pi/3
    u=x+radius*(math.cos(aa)*(1-p)+math.cos(bb)*p);v=y+radius*(math.sin(aa)*(1-p)+math.sin(bb)*p)
    out.append((u,v,shell(u,v)+.014))
   B.pipe(out,.0085,'granite',5)
for sg in (-1,1):
 for m in range(3):
  B.pipe([(sg*(.26+.021*m+.009*math.sin(i*.15)),-1.32+i*.021,.62-.016*i) for i in range(13)],.010,'granite',5)
B.emit('Muyeol_turtle_shallow_shell_and_neck_relief',Sx,Sy,deck,A0,exact_rubbing=False)
# Crown stone only, with a blank panel. The original stele shaft is missing.
B=Batch()
T=[(-.683,.915),(.683,.915),(.687,1.62),(.615,1.75),(.411,1.846),(.167,1.923),(-.154,1.943),(-.431,1.849),(-.626,1.75),(-.685,1.62)]
v=[(x,y,z) for y in [.11,.47] for x,z in T]
n=len(T);f=[tuple(range(n)),tuple(reversed(range(n,n*2)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
B.add(v,f,'granite')
for s in (-1,1):
 for j in range(3):
  P=[]
  for k in range(33):
   t=k/32
   x=s*(.28+j*.087+(.087+.016*j)*math.sin(t*math.tau+.6*j))
   z=.985+t*(.825-.07*j)+.037*math.sin(t*math.tau+j)
   P.append((x,.091+.010*math.sin(t*math.tau*2),z))
  B.pipe(P,.025+.003*j,'granite',7)
  B.ell(s*(.28+j*.087),.091,1.78-.058*j,.037,.026,.039,'granite',12,8)
B.emit('Muyeol_surviving_crown_with_unmarked_face',Sx,Sy,deck,A0,inscription_reproduced=False,missing_shaft_reconstructed=False)
B=Batch()
for x in (-2.40,2.40):
 for y in (-2.24,2.24):
  B.ell(x,y,.071,.37,.368,.078,'granite',18,8)
  B.ell(x,y,1.54,.183,.178,1.51,'woodred',18,11)
  for k in range(4):B.box(x,y,2.72+k*.114,.41+k*.11,.43+k*.093,.103,['woodred','gree','greenpale','gree'][k])
for y in (-2.24,2.24):
 B.box(0,y,2.70,5.13,.28,.232,'gree');B.box(0,y,2.91,5.44,.36,.15,'greenpale')
 # only a lower decorative rail visible behind the historic element; no gate/lock.
 if y>0:B.box(0,y,.88,4.75,.129,.16,'woodred')
 for i in range(9):
  x=(i-4)*.54
  B.box(x,y-(.151 if y<0 else -.151),2.71,.089,.057,.119,'gold')
for x in (-2.40,2.40):
 B.box(x,0,2.70,.29,4.64,.228,'gree')
 B.box(x,0,2.91,.37,4.86,.155,'greenpale')
 B.box(x,0,.83,.113,4.46,.14,'woodred')
 for j in range(16):
  B.box(x,(j-7.5)*.265,.48,.075,.061,.82,'woodred')
B.emit('Muyeol_open_public_shelter_columns_and_beams',Sx,Sy,deck,A0)
B=Batch();T=Batch()
L,W=3.72,3.31
def roof(s,t,q):
 apex=(t*.96+.04);return(s*(L*(1-.51*t)),q*W*(1-t),3.06+1.41*t**1.33+.25*abs(s)**4*(1-t)+.068*abs(s)**12*t)
for q in [-1,1]:
 for i in range(41):
  s0=i/20.5-1;s1=(i+1)/20.5-1
  for j in range(13):
   t0=j/13;t1=(j+1)/13
   P=[roof(s0,t0,q),roof(s1,t0,q),roof(s1,t1,q),roof(s0,t1,q)]
   if q>0:P.reverse()
   B.q(P,'roof',True)
 for i in range(30):
  s=(i/29-.5)*1.95
  T.pipe([roof(s,j/16,q) for j in range(17)],.061,'roofblue' if i%4 else 'roofdark',7)
 for s in (-1,1):
  P=[roof(s,i/18,q) for i in range(19)]
  T.pipe(P,.089,'roofdark',7)
 for j in range(18):
  t0=j/18;t1=(j+1)/18
  for s in [-1,1]:
   roofA,B0=roof(s,t0,q),roof(s,t1,q);P=[roofA,(roofA[0],0,roofA[2]-.09*(1-t0)),(B0[0],0,B0[2]-.09*(1-t1)),B0]
   if s*q<0:P.reverse()
   B.q(P,'roof',True)
T.pipe([(i*.10,0,4.57+.12*abs(i/18)**6) for i in range(-18,19)],.10,'roofdark',10)
B.emit('Muyeol_open_shelter_roof_silhouette',Sx,Sy,deck,A0)
T.emit('Muyeol_open_shelter_roof_tile_geometry',Sx,Sy,deck,A0)
bpy.context.preferences.filepaths.save_version=0;bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.ops.wm.save_as_mainfile(filepath=str((params.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((params.out/f'{A}.glb').resolve()),export_extras=True)
me={'focusNode':root.name,'centerXYM':[X,Y],'visualBaseM':Z,'steleXYM':[Sx,Sy],'steleRawVisualBaseM':Sbase,'steleFloorVisualM':deck,'apronXYM':[Ax,Ay],
'meshCount':len(root.children),'moundPerimeterProbeM':[[X+x,Y+y,dsm(X+x,Y+y)] for x,y,z in (profile(.998,i*math.tau/10) for i in range(10))],
'shelterGroundProbeM':[[Sx+x*cc-y*ss,Sy+x*ss+y*cc,stele_ground(x,y),deck] for x,y in [(-3.01,-.28),(3.01,.22),(.23,-3.01),(-.18,3.01)]]}
(params.out/f'{A}-metrics.json').write_text(json.dumps(me,indent=2)+'\n')
