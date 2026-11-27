"""포석로1050번길 쌈지공원. Mesh only; host carriageways are read-only."""
import argparse,json,math,random,sys
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
import bpy
p=argparse.ArgumentParser(description=__doc__)
for n in ('plan','host','materials','out'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
D=json.loads(a.plan.read_text()); H=json.loads(a.host.read_text()); P=D['footprint']
assert all(H[k]['hash']==v for k,v in D['revisions'].items())
bpy.ops.wm.read_factory_settings(use_empty=True)
R=random.Random(105033); TAU=math.tau
terr=[t for k,host in H.items() for m in host['meshes'] if m['o']=='terrainland' for t in m['t']]
def ground(x,y):
 for ((a,b,z),(c,d,h),(e,f,g)) in terr:
  den=(d-f)*(a-e)+(e-c)*(b-f)
  if abs(den)<1e-12:continue
  u=((d-f)*(x-e)+(e-c)*(y-f))/den;v=((f-b)*(x-e)+(a-e)*(y-f))/den
  if u>=-1e-7 and v>=-1e-7 and u+v<=1+1e-7:return u*z+v*h+(1-u-v)*g
 raise ValueError((x,y,'no city ground support'))
base=(167.4,274.5,ground(167.4,274.5))
def mat(n,c,rough,tex=None,metal=0,normal=.35):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 nt=m.node_tree;s=nt.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=m.diffuse_color;s.inputs['Roughness'].default_value=rough;s.inputs['Metallic'].default_value=metal
 if tex:
  for k in ('diff','nor_gl'):
   family={'roof':'rock','soil':'rock','stake':'wood'}.get(tex,tex) if k=='nor_gl' else tex
   n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str((a.materials/f'{family}-{k}.jpg').resolve()),check_existing=True);n.image.pack()
   if k=='diff':nt.links.new(n.outputs['Color'],s.inputs['Base Color'])
   else:
    n.image.colorspace_settings.name='Non-Color';b=nt.nodes.new('ShaderNodeNormalMap');b.inputs['Strength'].default_value=normal
    nt.links.new(n.outputs['Color'],b.inputs['Color']);nt.links.new(b.outputs['Normal'],s.inputs['Normal'])
 return m
g=mat('Gray granite · photo scan albedo + GL tangent normal',(.43,.44,.44),.81,'granite',normal=.26)
stone=mat('Stone fracture · CC0 photogrammetry material',(.44,.42,.37),.91,'rock',normal=.29)
wood=mat('Weathered timber · CC0 fine grain',(.15,.073,.030),.76,'wood',normal=.22)
grout=mat('Damp gray fine joints',(.17,.164,.154),.95)
wire=mat('Weathered galvanized gabion wire',(.151,.152,.142),.56,metal=.58)
soil=mat('Pale gravel and dormant bed',(.335,.265,.163),.96,'soil',normal=.19)
tile=mat('Traditional charcoal ceramic roof tiles',(.067,.067,.062),.79,'roof',normal=.19)
aged=mat('Clay and ochre course',(.305,.173,.077),.91)
char=mat('Black metal lantern frame',(.028,.026,.021),.66,metal=.35)
glass=mat('Opaque paper-like lantern diffuser · no fake runtime glow',(.77,.741,.625),.66)
stake=mat('Raw wooden tree support',(.39,.256,.124),.86,'stake')
bark=mat('Dormant multi-stem bark',(.176,.13,.091),.87,'wood',normal=.27)
tie=mat('Gray-black tree tie',(.048,.041,.03),.86)
batches=defaultdict(lambda:[[],[]])
def shape(n,m,v,f,uv=None):
 vs,fs=batches[n,m];o=len(vs);vs.extend(v)
 for face in f:
  if uv: q=uv(face)
  else:
   u=Vector(v[face[1]])-Vector(v[face[0]]);w=Vector(v[face[2]])-Vector(v[face[0]])
   norm=u.cross(w); axis=max(range(3),key=lambda i:abs(norm[i])); dims=[[1,2],[0,2],[0,1]][axis]
   q=[((v[i][dims[0]]-base[dims[0]])*.81,(v[i][dims[1]]-base[dims[1]])*.81) for i in face]
  fs.append(([o+j for j in face],q))
def prism(n,m,q,z,d,tex=False):
 t=[z(x,y) if callable(z) else z for x,y in q]; N=len(q)
 v=[(x,y,t[i]-d) for i,(x,y) in enumerate(q)]+[(x,y,t[i]) for i,(x,y) in enumerate(q)]
 f=[list(reversed(range(N))),list(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 l=min(x for x,y in q);b=min(y for x,y in q)
 shape(n,m,v,f,(lambda ids:[(.16+(v[k][0]-l)*.78,.16+(v[k][1]-b)*.78) for k in ids]) if tex else None)
def box(n,m,x,y,z,W,L,h,angle=0):
 c,s=math.cos(angle),math.sin(angle)
 q=[(x+i*c-j*s,y+i*s+j*c) for i,j in [(-W/2,-L/2),(W/2,-L/2),(W/2,L/2),(-W/2,L/2)]]
 prism(n,m,q,z+h,h)
def beam(n,m,A,B,r,q=None,sides=7):
 P=Vector(A);Q=Vector(B);F=(Q-P).normalized(); U=F.cross(Vector((0,0,1) if abs(F.z)<.86 else (1,0,0))).normalized();V=F.cross(U)
 q=r if q is None else q
 vs=[tuple(P0+(math.cos(TAU*j/sides)*U+math.sin(TAU*j/sides)*V)*rr) for P0,rr in [(P,r),(Q,q)] for j in range(sides)]
 ff=[list(reversed(range(sides))),list(range(sides,2*sides))]+[(j,(j+1)%sides,(j+1)%sides+sides,j+sides) for j in range(sides)]
 shape(n,m,vs,ff,lambda ids:[((k%sides)/sides,.05 if k<sides else (Q-P).length*.9) for k in ids])
def radial(x,y,r,i,count):
 t=TAU*i/count;return x+r*math.cos(t),y+r*math.sin(t)
def ring(n,m,x,y,z,r,w,h,N=42,joint=0):
 for i in range(N):
  q=[radial(x,y,r,i+joint,N),radial(x,y,r,i+1-joint,N),radial(x,y,r-w,i+1-joint,N),radial(x,y,r-w,i+joint,N)]
  prism(n,m,q,z,h)
def cross(A,B,C):return (B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0])
def clip(poly,Q):
 for A,B in zip(Q,Q[1:]+Q[:1]):
  out=[]
  if not poly:return out
  for M,N in zip(poly,poly[1:]+poly[:1]):
   c,d=cross(A,B,M),cross(A,B,N)
   if (c>=0)!=(d>=0):
    w=c/(c-d);k=tuple(m+(n-m)*w for m,n in zip(M,N))
    if c>=0:out.extend((M,k))
    else:out.append(k)
   elif c>=0:out.append(M)
  poly=out
 return poly
# Near-flush gray paving, actual staggered slab thickness with narrow physical recess.
top=lambda x,y:ground(x,y)+.034
prism('01_GroutLoadBearingSlab',grout,P,lambda x,y:top(x,y)-.010,.151)
tiles=0
for j in range(18):
 for i in range(18):
  x=160+i*.82+(j%2)*.41;y=269+j*.57
  q=clip([(x+.004,y+.004),(x+.816,y+.004),(x+.816,y+.566),(x+.004,y+.566)],P)
  if len(q)<3 or abs(sum(x*Y-y*X for (x,y),(X,Y) in zip(q,q[1:]+q[:1])))<.004:continue
  prism('02_IndividualGraniteWalkingSlabs',g,q,top,.023,True);tiles+=1
# Linear dressed-stone border confined to court; no claim of subsurface drainage or road kerb.
def strip(n,m,A,B,width,N):
 z=math.dist(A,B); t=((B[0]-A[0])/z,(B[1]-A[1])/z);normal=(-t[1],t[0])
 for i in range(N):
  A0=(z/N)*i+.008;B0=(z/N)*(i+1)-.008
  q=[(A[0]+l*t[0]+d*normal[0],A[1]+l*t[1]+d*normal[1]) for l,d in [(A0,.02),(B0,.02),(B0,width),(A0,width)]]
  q=clip(q,P)
  if len(q)>2:prism(n,m,q,lambda x,y:top(x,y)+.016,.14,True)
strip('03_PhysicalStreetEdgeStone',g,P[0],P[1],.17,24)
strip('03_PhysicalStreetEdgeStone',g,P[3],P[0],.17,18)
# Backdrop wall is the pocket park's wall, not the long Daereungwon wall.
def irregular(n,m,x,y,z,W,D,H,turn=0):
 C,S=math.cos(turn),math.sin(turn)
 q=[(x+(u*W*C-v*D*S),y+(u*W*S+v*D*C)) for u,v in [(-.48,-.22),(-.30,-.49),(.38,-.49),(.50,-.24),(.46,.37),(.03,.50),(-.47,.36)]]
 prism(n,m,q,z+H,H)
for side in ((161.48,278.48,172.99,278.46),(172.99,278.46,173.17,274.66)):
 x,y,x2,y2=side;d=math.hypot(x2-x,y2-y);u,v=(x2-x)/d,(y2-y)/d;ang=math.atan2(v,u)
 P0=lambda t:(x+u*t,y+v*t)
 for row,(zz,h,W) in enumerate(((.015,.165,.43),(.198,.095,.365),(.312,.084,.37),(.415,.075,.35),(.509,.061,.35))):
  parts=math.ceil(d/(.28 if row==0 else .39));m=stone if row in (0,2,4) else aged
  for i in range(parts):
   t=(i+.5)*d/parts;X,Y=P0(t);irregular('04_PocketParkStoneAndClayWall',m,X,Y,top(X,Y)+zz,d/parts-.015,R.uniform(.84,1.0)*W,h,ang+R.uniform(-.055,.055))
 for i in range(math.ceil(d/.23)):
  dt=d/math.ceil(d/.23); t=(i+.5)*dt;X,Y=P0(t)
  # Convex barrel tile lip, flat interval inserts and neighboring lowered skirts are actual geometry.
  box('04_PocketParkStoneAndClayWall',aged,X,Y,top(X,Y)+.575,dt,.46,.053,ang)
  for sign in [-1,1]:
   A=(X-sign*v*.013,Y+sign*u*.013,top(X,Y)+.722);B=(X-sign*v*.265,Y+sign*u*.265,top(X,Y)+.62)
   beam('05_OverlappingGiwaCaps',tile,A,B,.086,.083,9)
 # Tall adjacent structures remain in the unchanged underlying city GLB.
def branches(n,A,d,r,z,depth):
 A=Vector(A);D=Vector(d);B=A+D
 beam(n,bark,A,B,r,z,6)
 if depth<1:return
 k=3 if depth>2 else 2
 for i in range(k):
  at=A+D*(.52+.38*i/max(1,k-1))
  q=Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(.35,1.17))).normalized()
  dir0=(D.normalized()*.50+q*.66).normalized()*D.length*R.uniform(.49,.75)
  branches(n,at,dir0,r*.52,z*.55,depth-1)
for J,(x,y,r,height,kind) in enumerate(D['planters']):
 z=top(x,y); matN=kind=='gabion'
 disk=[radial(x,y,r-.13,i,36) for i in range(36)]
 prism('06_GravelSoilTreeBed',soil,disk,z+height-.048,height-.009)
 for row in range(4 if matN else 3):
  N=math.ceil(TAU*r/(.16 if matN else .32));step=TAU*r/N; z0=z+height*row/(4 if matN else 3)
  for k in range(N):
   val=k+(.43 if row%2 else 0);t=TAU*val/N
   X,Y=radial(x,y,r-.067,val,N)
   irregular('07_GabionFillAndAshlar',stone,X,Y,z0+.01,step*R.uniform(.87,.98),R.uniform(.139,.174),height/(4 if matN else 3)-.010,t+1.57+R.uniform(-.20,.20))
 if matN:
  N=48
  for i in range(N):
   X,Y=radial(x,y,r+.022,i,N);beam('08_GalvanizedGabionWire',wire,(X,Y,z+.022),(X,Y,z+height-.037),.0045,sides=4)
  for h in (.062,.19,.34,height-.044):
   for i in range(N):
    P0=radial(x,y,r+.022,i,N);P1=radial(x,y,r+.022,i+1,N)
    beam('08_GalvanizedGabionWire',wire,(*P0,z+h),(*P1,z+h),.0045,sides=4)
 ring('09_SegmentedTimberSeatCap',wood,x,y,z+height+.043,r+.065,.265,.064,N=45,joint=.022)
 if J==2:continue  # Fourth ring resolved; assignment of full trunk number from the photo unknown.
 for i in range(3):
  ang=TAU*i/3+.23*J
  A=(x+.70*math.cos(ang),y+.70*math.sin(ang),z+height-.035)
  B=(x+.119*math.cos(ang),y+.119*math.sin(ang),z+height+1.29+.16*J)
  beam('10_TimberStakesAndTreeTies',stake,A,B,.054,.037,8)
  C=(x+.039*math.cos(ang+.75),y+.039*math.sin(ang+.75),B[2]-.05)
  beam('10_TimberStakesAndTreeTies',tie,B,C,.021,.019,6)
 for idx in range(4):
  q=idx*TAU/4+J
  branches('11_DormantTreesTrunksAndBranching',(x,y,z+height-.045),(.35*math.cos(q),.38*math.sin(q),1.55+R.uniform(-.25,.4)),.074 if idx==0 else .056,.041,4)
# Freestanding original-style benches on the paved court at the terrace's rear.
for x,y,ang in [(166.9,277.47,.01),(171.83,274.52,1.60)]:
 z=top(x,y)
 for d in [-.61,.61]:
  box('12_PaleBenchLegs',g,x+d*math.cos(ang),y+d*math.sin(ang),z, .22,.43,.40,ang)
 for d in [-.14,0,.14]:
  box('13_IndependentBenchSlats',wood,x-d*math.sin(ang),y+d*math.cos(ang),z+.407,1.65,.131,.067,ang)
for x,y in [(162.9,271.18),(172.58,271.07)]:
 z=top(x,y)
 for z0,h,W in [(0,.04,.23),(.04,.23,.178),(.27,.55,.169),(.82,.043,.183)]:
  box('14_LanternMetalCases',char,x,y,z+z0,W,W,h)
 for row,h in enumerate((.11,.16,.14,.077)):
  Z=z+.325+sum((.11,.16,.14,.077)[:row])+.003
  for s in [-1,1]:
   for d,w in [(-.032,.049),(.035,.053)]:
    box('15_LanternInlay',glass,x+s*.085,y+d,Z,.012,w,h-.019)
    box('15_LanternInlay',glass,x+d,y+s*.085,Z,w,.012,h-.019)
root=bpy.data.objects.new('hwangridan-pocket-focus',None);bpy.context.scene.collection.objects.link(root)
root.location=[x*.001 for x in base]; root['confidence']='municipal photographs + registered aerial; approximate, material study not field measurement'
root['road ownership']='no replacement, no overlap with previous asphalt meshes'
layers=defaultdict(lambda:None)
for (n,m),(vs,fs) in batches.items():
 key=n[:2]; c=layers[key]
 if c is None:c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);layers[key]=c
 name='HwangridanPocket_'+n+'_'+m.name.split(' · ')[0]
 mesh=bpy.data.meshes.new(name); mesh.from_pydata([[.001*(k-base[i]) for i,k in enumerate(v)] for v in vs],[],[p[0] for p in fs]);mesh.update();mesh.materials.append(m)
 uv=mesh.uv_layers.new(name='Registered material UV')
 for P0,Q in zip(mesh.polygons,fs):
  for idx,q in zip(P0.loop_indices,Q[1]):uv.data[idx].uv=q
 o=bpy.data.objects.new(name,mesh);c.objects.link(o);o.parent=root
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/'hwangridan-pocket-streetscape.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/'hwangridan-pocket-raw.glb').resolve()),export_format='GLB',export_extras=True,export_materials='EXPORT',export_image_format='JPEG',export_jpeg_quality=88)
print('STREETSCAPE_RESULT',json.dumps(dict(tiles=tiles,meshBatches=len(batches),anchor=base,planters=len(D['planters']),triangles=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))))
