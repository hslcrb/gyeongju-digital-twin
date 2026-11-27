"""Photo-backed three exterior wings in the exact Poseok-ro 1058-3 footprints."""
import argparse,json,math,random,sys
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import bpy
p=argparse.ArgumentParser(description=__doc__)
for n in ('plan','host','materials','out'):p.add_argument('--'+n,type=Path,required=True)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);args.out.mkdir(parents=True,exist_ok=True)
D=json.loads(args.plan.read_text()); H=json.loads(args.host.read_text())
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
base=(-95.0,402.9,ground(-95.0,402.9))
def mat(n,c,rough,tex=None,metal=0,normal=.35):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 nt=m.node_tree;s=nt.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=m.diffuse_color;s.inputs['Roughness'].default_value=rough;s.inputs['Metallic'].default_value=metal
 if tex:
  for k in ('diff','nor_gl'):
   family={'roof':'rock','soil':'rock','stake':'wood'}.get(tex,tex) if k=='nor_gl' else tex
   n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str((args.materials/f'{family}-{k}.jpg').resolve()),check_existing=True);n.image.pack()
   if k=='diff':nt.links.new(n.outputs['Color'],s.inputs['Base Color'])
   else:
    n.image.colorspace_settings.name='Non-Color';b=nt.nodes.new('ShaderNodeNormalMap');b.inputs['Strength'].default_value=normal
    nt.links.new(n.outputs['Color'],b.inputs['Color']);nt.links.new(b.outputs['Normal'],s.inputs['Normal'])
 return m

stone=mat('Pale stone foundation and weathered flagstone',(.40,.382,.325),.89,'granite',normal=.30)
rubble=mat('Natural yard-edge and bedding fieldstone',(.36,.34,.27),.93,'rock',normal=.28)
tile=mat('Charcoal ceramic giwa · phototexture surrogate',(.08,.08,.074),.83,'roof',normal=.24)
wood=mat('Dark lacquered hanok wood · photographic grain',(.22,.126,.067),.72,'wood',normal=.24)
stain=mat('Amber face of timber glazing grids',(.31,.134,.044),.59)
shadow=mat('Deep brown unlit recess behind verandas',(.040,.029,.021),.94)
paper=mat('Warm gray paper-white lime plaster',(.65,.606,.50),.90)
grey=mat('Muted mortar and warm joints',(.204,.186,.137),.93)
glass=mat('Subtle reflective glass from street only · interior not included',(.069,.091,.081),.29,metal=.46)
cream=mat('Warm wicker chair exterior color',(.54,.347,.117),.86)
cloth=mat('Dark wood table top',(.137,.092,.046),.84,'wood')
leaf=[mat('Courtyard crown leaf tone '+str(i),c,.88) for i,c in enumerate([(.134,.205,.034),(.217,.306,.045),(.277,.355,.069),(.073,.119,.018)])]
bark=mat('Courtyard trunk bark',(.235,.197,.128),.87,'wood',normal=.18)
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
def polygon_ccw(r):
 return r if sum(A[0]*B[1]-B[0]*A[1] for A,B in zip(r,r[1:]+r[:1]))>0 else list(reversed(r))
def tri2(r):
 r=polygon_ccw(r); return [[r[i] if isinstance(i,int) else tuple(i) for i in p] for p in tessellate_polygon([[Vector(v) for v in r]])]
def normalized(a,b):
 L=math.dist(a,b);return tuple((y-x)/L for x,y in zip(a,b))
def around(A,B,back):
 v=normalized(A,B);n=(-v[1],v[0]);return tuple(back[0]*n[i]+back[1]*v[i]+A[i] for i in range(2))
def width_rect(A,B,w):
 u=normalized(A,B);n=(-u[1],u[0]);return [(a[0]+m*n[0],a[1]+m*n[1]) for a,m in ((A,-w),(B,-w),(B,w),(A,w))]
owners={b['way']:b for b in D['candidates'] if b['way'] in D['owners']}
rings={w:polygon_ccw([tuple(p) for p in b['ring']]) for w,b in owners.items()}
floor=[(-103.48,392.01),(-88.15,389.96),(-84.13,404.75),(-96.0,411.39),(-101.6,410.65)]
cl=tri2(floor)
for i in range(-104,-84):
 for j in range(389,412):
  for K in cl:
   q=clip([(i,j),(i+1,j),(i+1,j+1),(i,j+1)],polygon_ccw(K))
   if len(q)>2 and abs(sum(x*Y-y*X for (x,y),(X,Y) in zip(q,q[1:]+q[:1])))>.01:
    prism('01_CourtyardStoneSettingBed',grey,q,lambda x,y:ground(x,y)+.032,.125)
slabs=0
# Real edges, not a painted flagstone pattern: convex Voronoi cells clipped to the actual paved court.
sites=[(x*.94-.01+R.uniform(-.39,.39),y*.91+R.uniform(-.36,.36))
       for x in range(-112,-88) for y in range(426,455)]
for c in sites:
 if not -104<c[0]<-82 or not 389<c[1]<413:continue
 q=[(c[0]-2,c[1]-2),(c[0]+2,c[1]-2),(c[0]+2,c[1]+2),(c[0]-2,c[1]+2)]
 for d in sites:
  dist=math.dist(c,d)
  if not 1e-10<dist<3.4:continue
  M=tuple((v+w)/2 for v,w in zip(c,d));T=(-(d[1]-c[1]),d[0]-c[0]);K=(M[0]+T[0],M[1]+T[1])
  vals=[]
  for A,B in zip(q,q[1:]+q[:1]):
   v,w=cross(M,K,A),cross(M,K,B)
   if v>=0:vals.append(A)
   if (v>=0)!=(w>=0):vals.append(tuple(a+(b-a)*v/(v-w) for a,b in zip(A,B)))
  q=vals
 for tri in cl:
  P=clip(q,polygon_ccw(tri))
  if len(P)<3 or abs(sum(x*Y-y*X for (x,y),(X,Y) in zip(P,P[1:]+P[:1])))<.05:continue
  P=[(x+(c[0]-x)*.026,y+(c[1]-y)*.026) for x,y in P]
  prism('02_IndividualGreyFlagstones',stone,P,lambda x,y:ground(x,y)+.060,.037,True);slabs+=1
assert slabs>130,slabs
def window_edge(A,B,h,high,detail):
 L=math.dist(A,B);u=normalized(A,B);n=(-u[1],u[0]);angle=math.atan2(u[1],u[0])
 # CCW outline has the exterior on its right; strips sit just outside the source ring.
 def xy(s,o):return tuple(A[i]+s*u[i]-o*n[i] for i in range(2))
 if detail:
  K=max(1,round(L/1.27));s=L/K
  for j in range(K):
   a,b=s*(j+.5),s-.175
   x,y=xy(a,.065)
   box('04_DeepGlazingRecess',glass,x,y,h+.66,b,.038,high-.70,angle)
   box('05_TimberLowerShutters',stain,x,y,h+.21,b,.073,.455,angle)
   for i in range(1,4):
    X,Y=xy(a+(i-2)*b/4,.099)
    box('06_CarpenteredFenestration',wood,X,Y,h+.65,.042,.061,high-.687,angle)
   for i in range(5):
    X,Y=xy(a,.106)
    box('06_CarpenteredFenestration',stain,X,Y,h+.65+i*(high-.69)/4,b,.052,.035,angle)
  for j in range(K+1):
   X,Y=xy(j*s,.045)
   box('07_TimberColumnsAndSills',wood,X,Y,h+.14,.115,.157,high-.14,angle)
  X,Y=xy(L*.5,.107)
  for z,th in [(.15,.105),(.63,.071),(high-.13,.133)]:
   box('07_TimberColumnsAndSills',wood,X,Y,h+z,L,.12,th,angle)
 else:
  X,Y=xy(L*.5,.009)
  box('08_BackAndEndLimePlaster',paper,X,Y,h+.23,L,.048,high-.25,angle)
  for s in [0,L]:
   X,Y=xy(s,.021);box('07_TimberColumnsAndSills',wood,X,Y,h+.17,.095,.098,high-.17,angle)
def roof_pan(polygon,hp):
 z=[hp(x,y) for x,y in polygon];q=[(x,y,v) for (x,y),v in zip(polygon,z)]
 # The roof shell is opaque. Only its top and a dropped leading lip are exposed; hidden tile undersides are not meshed.
 N=len(q);edge=min(range(N),key=lambda i:(q[i][2]+q[(i+1)%N][2])/2)
 u,v=q[edge],q[(edge+1)%N]
 vs=q+[(u[0],u[1],u[2]-.046),(v[0],v[1],v[2]-.046)]
 shape('10_LappedCeramicRoofPans',tile,vs,[list(range(N)),(edge,(edge+1)%N,N+1,N)])
def roof_cap(A,B,R=.038):
 # Open underside (below the neighbouring pans), 4 exposed faces of the convex rain cap.
 S,T=Vector(A),Vector(B);U=Vector((T.y-S.y,S.x-T.x,0)).normalized()
 V=Vector((0,0,1));xyz=[tuple(K+(math.cos(math.pi*i/4)*U+math.sin(math.pi*i/4)*V)*r) for K,r in [(S,R),(T,R*.94)] for i in range(5)]
 shape('11_ConvexRainTileCaps',tile,xyz,[(i,i+1,i+6,i+5) for i in range(4)])
sizes={1481128744:(2.89,1.62,(-92.22,393.67),(-87.82,406.16)),
       1481128745:(2.54,1.11,(-102.68,401.45),(-104.13,395.73)),
       1481128746:(2.76,1.50,(-102.20,411.23),(-80.58,409.34))}
tiles=0
for W,poly in rings.items():
 h=max(ground(*p) for p in poly)+.031
 hi,rise,AA,BB=sizes[W];u=normalized(AA,BB);n=(-u[1],u[0])
 pp=lambda X,Y:(u[0]*X+u[1]*Y,n[0]*X+n[1]*Y)
 rr=lambda X,Y:(u[0]*X+n[0]*Y,u[1]*X+n[1]*Y)
 # Native shape matches irregular OSM polygon; its eave extrudes only ~0.15 m.
 center=tuple(sum(p[i] for p in poly)/len(poly) for i in range(2))
 P=[tuple(v+(v-center[i])*.034 for i,v in enumerate(p)) for p in poly]
 Q=[pp(*p) for p in P];l,r=min(p[0] for p in Q),max(p[0] for p in Q);B,T=min(p[1] for p in Q),max(p[1] for p in Q)
 def hp(x,y):
  crossfall=max(0,1-abs(2*(y-(B+T)*.5)/(T-B)))
  hip=max(.0,min(1,min(x-l,r-x)/(min(T-B,r-l)*.28)))
  rise_here=rise*min(crossfall**1.37,.29+.71*hip**.82)
  return h+hi+.047+rise_here+.175*abs(2*(x-(l+r)*.5)/(r-l))**3.4*(1-crossfall*.71)
 Qs=tri2(Q)
 for E in tri2(poly):
  prism('03_DeepFoundationAndWallCore',shadow,polygon_ccw(E),h+hi,hi-.215)
  prism('03_DeepFoundationAndWallCore',stone,polygon_ccw(E),h+.232,.35)
 for A,BB in zip(poly,poly[1:]+poly[:1]):
  middle=tuple((a+b)/2 for a,b in zip(A,BB));u0=normalized(A,BB);N=(u0[1],-u0[0]);door=center
  toyard=(-95.6-middle[0],402.8-middle[1])
  visible=N[0]*toyard[0]+N[1]*toyard[1]>0 or (N[1]<-.68 and middle[1]<401)
  A1=tuple(v+u0[i]*.015 for i,v in enumerate(A));B1=tuple(v-u0[i]*.015 for i,v in enumerate(BB))
  window_edge(A1,B1,h,hi,visible)
  for j in range(max(1,math.ceil(math.dist(A,BB)/.267))):
   f=(j+.5)/math.ceil(math.dist(A,BB)/.267);P0=tuple(A[i]+(BB[i]-A[i])*f for i in range(2))
   Q0=tuple(P0[i]+N[i]*.25 for i in range(2))
   ze=hp(*pp(*Q0))-.11
   beam('09_EaveRaftersAndEndGrain',wood,(*P0,ze+.036),(*Q0,ze),.047,.039,6)
   if visible:
    beam('09_EaveRaftersAndEndGrain',paper,(*Q0,ze),(Q0[0]+.01*N[0],Q0[1]+.01*N[1],ze),.037,.036,7)
 # Roof body and rows of overlapping ridged pans conformed to pitched concave planes.
 du=.265;dv=.345
 for i in range(math.floor(l/du),math.ceil(r/du)):
  for j in range(math.floor(B/dv),math.ceil(T/dv)):
   x,y=i*du,j*dv
   for K in Qs:
    t=clip([(x,y),(x+du-.002,y),(x+du-.002,y+dv),(x,y+dv)],polygon_ccw(K))
    if len(t)<3 or abs(sum(x*Y-y*X for (x,y),(X,Y) in zip(t,t[1:]+t[:1])))<.009:continue
    st=[rr(*pt) for pt in t]
    roof_pan(polygon_ccw(st),lambda X,Y:hp(*pp(X,Y)));tiles+=1
   # True separate convex cover cap down each channel, only if inside a triangulated footprint.
   def inq(pt):return any(all(cross(C[k],C[(k+1)%len(C)],pt)>=-1e-7 for k in range(len(C))) for C in map(polygon_ccw,Qs))
   U=(x+.015,y+.012);V=(x+.015,y+dv-.009)
   if inq(U) and inq(V):
    roof_cap((*rr(*U),hp(*U)+.014),(*rr(*V),hp(*V)+.006))
 # Crown and local gable filling trace the computed canopy, not a flat roof plate.
 middle=(B+T)*.5
 for i in range(math.floor(l/.19),math.ceil(r/.19)):
  a,b=(i+.06)*.19,(i+.95)*.19
  if not inq((a,middle)) or not inq((b,middle)):continue
  beam('12_SegmentedMainRidge',tile,(*rr(a,middle),hp(a,middle)+.08),(*rr(b,middle),hp(b,middle)+.08),.101,.101,8)
 for A,B0 in zip(P,P[1:]+P[:1]):
  len0=math.dist(A,B0);N=max(1,math.ceil(len0/.24))
  for j in range(N):
   aa,bb=[tuple(v+(B0[i]-v)*f/N for i,v in enumerate(A)) for f in (j,j+1)]
   z1,z2=hp(*pp(*aa)),hp(*pp(*bb))
   edge=[(*aa,h+hi-.048),(*bb,h+hi-.048),(*bb,z2-.054),(*aa,z1-.054)]
   shape('13_ClosedTimberGableFascia',wood,edge,[(0,1,2,3)])
# The white curb walls are interrupted at the actual public entry; their foundation doesn't enter the roadway.
A,B=floor[0],floor[1];L=math.dist(A,B);cut=[(0.07,3.38),(12.1,L-.14)]
for a0,b0 in cut:
 N=math.ceil((b0-a0)/.42)
 for k in range(N):
  u=a0+(b0-a0)*k/N;v=a0+(b0-a0)*(k+1)/N
  c,d=around(A,B,(.35,u)),around(A,B,(.35,v))
  prism('14_EntryWhiteShortWall',paper,width_rect(c,d,.14),lambda x,y:ground(x,y)+.62,.62)
  prism('15_EntryWallsGiwaWeatherCap',tile,width_rect(c,d,.23),lambda x,y:ground(x,y)+.69,.084)
# Irregular ground-level rock ring and live foliage mesh. The photo does not establish the species.
def rock_at(n,m,x,y,z,W,D,H,turn):
 C,S=math.cos(turn),math.sin(turn)
 p=[(x+(u*W*C-v*D*S),y+(u*W*S+v*D*C)) for u,v in [(-.47,-.26),(-.28,-.45),(.41,-.48),(.48,-.26),(.44,.38),(.03,.48),(-.48,.39)]]
 prism(n,m,p,z+H,H)
x,y=-97.28,399.53; z=ground(x,y)+.057
for i in range(15):
 a=i*TAU/15
 rock_at('16_PaleFieldstoneTreeRing',rubble,x+.98*math.cos(a),y+.98*math.sin(a),z,.37,.29,R.uniform(.16,.27),a)
disc=[(x+.9*math.cos(i*TAU/18),y+.9*math.sin(i*TAU/18)) for i in range(18)]
prism('16_PaleFieldstoneTreeRing',grey,disc,z+.132,.14)
def foliage(A,F,power):
 for i in range(13):
  B=Vector(A)+Vector((R.uniform(-.55,.55),R.uniform(-.55,.55),R.uniform(-.26,.26)))*power
  h=R.uniform(.056,.157);C=Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-.62,.62))).normalized()*h
  D=C.cross(Vector((0,0,1))).normalized()*h*.46
  shape('18_IndividuallyModeledCourtyardLeaves',R.choice(leaf),[tuple(v) for v in (B-C,B+D*.78,B+C,B-D*.76)],[(0,1,2,3)],lambda q:[(0,0),(0,1),(1,1),(1,0)])
def branches(A,dir,r,d):
 start=Vector(A);B=start+Vector(dir)
 beam('17_TrunkBranchAndStakes',bark,start,B,r,r*.42,6)
 if not d:foliage(B,dir,1.37);return
 for k in range(3):
  C=Vector(dir).normalized()*.48+Vector((R.uniform(-.94,.94),R.uniform(-.94,.94),R.uniform(.35,.79)))
  branches(start+Vector(dir)*(.506+.183*k),C.normalized()*Vector(dir).length*R.uniform(.52,.76),r*.46,d-1)
for i in range(4):
 ang=TAU*i/4
 branches((x,y,z+.12),(.73*math.cos(ang),.87*math.sin(ang),2.95+R.uniform(-.3,.27)),.145 if i==0 else .109,4)
for i in range(3):
 ang=TAU*i/3+.77
 beam('17_TrunkBranchAndStakes',stain,(x+.77*math.cos(ang),y+.77*math.sin(ang),z+.12),(x+.14*math.cos(ang),y+.14*math.sin(ang),z+1.17),.046,.032,6)
for K,(u,v) in enumerate([(-100.0,398.55),(-96.92,395.12),(-94.36,398.65),(-95.18,406.27),(-91.87,404.46),(-100.4,404.0)]):
 h=ground(u,v)+.059
 beam('19_CourtyardRoundTables',cloth,(u,v,h+.09),(u,v,h+.74),.040,.043,8)
 beam('19_CourtyardRoundTables',cloth,(u,v,h+.716),(u,v,h+.756),.377,.385,16)
 for a0 in (1.28+K*.16,3.49+K*.24,5.54+K*.20):
  X,Y=u+.67*math.cos(a0),v+.67*math.sin(a0);w=a0-1.57
  hh=ground(X,Y)+.057
  box('20_WickerCourtyardChairs',cream,X,Y,hh+.412,.41,.44,.05,w)
  for pp0 in (-.15,.15):
   for j in (-.16,.16):
    X0,Y0=X+pp0*math.cos(w)-j*math.sin(w),Y+pp0*math.sin(w)+j*math.cos(w)
    beam('20_WickerCourtyardChairs',cream,(X0,Y0,hh),(X0,Y0,hh+(.44 if j<0 else .72)),.022,.018,5)
  R0=(X+.16*math.cos(a0),Y+.16*math.sin(a0))
  C=[(R0[0]+u*math.cos(w),R0[1]+u*math.sin(w),hh+.70+.21*math.sqrt(max(0,1-(u/.194)**2))) for u in [i*.048 for i in range(-4,5)]]
  for A1,B1 in zip(C,C[1:]):
   beam('20_WickerCourtyardChairs',cream,A1,B1,.018,sides=5)
  for q in C[1:-1]:
   beam('20_WickerCourtyardChairs',cream,(q[0],q[1],hh+.49),q,.008,sides=4)
root=bpy.data.objects.new('skunkworks-hanok-focus',None);bpy.context.scene.collection.objects.link(root)
root.location=[x*.001 for x in base];root['source_owners']=','.join(str(x) for x in D['owners']);root['scope']='public three-wing exterior and court only; heights & furniture approximate, no interior'
for (n,m),(v,f) in batches.items():
 c=bpy.data.collections.get(n)
 if c is None:c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c)
 name='SkunkWorks_'+n+'_'+m.name.split(' · ')[0]
 q=bpy.data.meshes.new(name);q.from_pydata([[.001*(k-base[i]) for i,k in enumerate(w)] for w in v],[],[w[0] for w in f]);q.update();q.materials.append(m)
 UV=q.uv_layers.new(name='PBR texture coordinates')
 for p,F in zip(q.polygons,f):
  for j,uv in zip(p.loop_indices,F[1]): UV.data[j].uv=uv
 ob=bpy.data.objects.new(name,q);c.objects.link(ob);ob.parent=root
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.ops.wm.save_as_mainfile(filepath=str((args.out/'skunkworks-hanok-exterior.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((args.out/'skunkworks-raw.glb').resolve()),export_format='GLB',export_extras=True,export_materials='EXPORT',export_image_format='JPEG',export_jpeg_quality=88)
print('SKUNK_MODEL',json.dumps(dict(slabPieces=slabs,ceramicPans=tiles,meshBatches=len(batches),origin=base,triangles=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))))
