"""Independent exterior shells of Oksan Seowon Yeongnakmun and Mubyeonru from public imagery."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/gyeongju-oksan-seowon-exterior.json').read_text());context=json.loads((R/'data/gyeongju-oksan-seowon-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(791068675)
center_x,center_y=ref['projectedCenter'];theta=math.radians(ref['rotationDegrees']);U,V=math.cos(theta),math.sin(theta)
def world(x,y):return (center_x+U*x-V*y,center_y+V*x+U*y)
def regional_height(x,y):
 x,y=world(x,y)
 for A,B,C in context['regionalGround']:
  dx,dy=B[0]-A[0],B[1]-A[1];ex,ey=C[0]-A[0],C[1]-A[1];D=dx*ey-dy*ex
  if abs(D)<1.e-8:continue
  a=((x-A[0])*ey-(y-A[1])*ex)/D;b=(dx*(y-A[1])-dy*(x-A[0]))/D
  if min(a,b,1-a-b)>=-1.e-6:return A[2]+a*(B[2]-A[2])+b*(C[2]-A[2])
 raise ValueError(f'Barycentric height outside sampled DSM: {x},{y}')
datum=regional_height(0,0)
def height(x,y):return regional_height(x,y)-datum
def local(v):
 x,y,z=v;x-=center_x;y-=center_y
 return Vector((U*x+V*y,-V*x+U*y,z-datum))

palette={
'granite':(.462,.463,.433,.90),'granite-light':(.588,.578,.529,.88),'granite-grey':(.374,.397,.394,.91),
'brick-floor':(.298,.280,.220,.96),'stone-joint':(.313,.323,.302,.94),'red-old':(.249,.079,.059,.90),
'red-light':(.316,.108,.073,.90),'red-dark':(.206,.047,.036,.91),'red-end':(.431,.145,.073,.88),
'green-door':(.093,.242,.163,.87),'green-joint':(.067,.159,.103,.88),'green-light':(.156,.341,.237,.87),
'wood-blue':(.172,.220,.214,.91),'wood-blue-light':(.232,.268,.235,.90),'wood-blue-shadow':(.118,.166,.173,.94),'ochre-wall':(.369,.277,.156,.93),'rail-old':(.293,.134,.096,.86),'rail-blue':(.176,.232,.206,.89),'gate-red':(.269,.045,.030,.89),'taegeuk-mute-red':(.460,.107,.078,.88),'taegeuk-dark-blue':(.073,.093,.157,.86),'taegeuk-cream':(.586,.500,.344,.89),'rough-stone':(.317,.343,.307,.95),'rough-stone-a':(.387,.394,.322,.95),'rough-stone-b':(.274,.299,.263,.96),'green-eave':(.103,.261,.163,.91),'jade-line':(.176,.382,.249,.91),'teal-line':(.137,.293,.276,.90),
'ochre':(.551,.342,.121,.92),'cream':(.65,.576,.394,.91),'black-name':(.052,.052,.038,.84),
'iron':(.060,.062,.052,.72),'charcoal':(.061,.076,.082,.85),'tile-base':(.102,.119,.127,.85),'tile-shadow':(.077,.087,.095,.89),
'tile-highlight':(.151,.174,.180,.85),'tile-tip':(.261,.276,.265,.87),'side-gable':(.304,.252,.180,.91),
'ground':(.243,.262,.169,.95),
}
mats={}
for n,(*c,r) in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if n.startswith(('granite','red-','green-door','tile-base')):
  nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');N=nt.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=17.;N.inputs['Detail'].default_value=3.
  B=nt.nodes.new('ShaderNodeBump');B.inputs['Strength'].default_value=.26;B.inputs['Distance'].default_value=.012
  nt.links.new(tc.outputs['Object'],N.inputs['Vector']);nt.links.new(N.outputs['Fac'],B.inputs['Height']);nt.links.new(B.outputs[0],bs.inputs['Normal'])
 mats[n]=m
buf={}
def face(g,m,pts):
    v,f=buf.setdefault((g,m),([],[]))
    f.append(tuple(range(len(v),len(v)+len(pts))));v.extend([tuple(p) for p in pts])
def prism(g,m,a,b,width,depth=None):
    a,b=Vector(a),Vector(b)
    if (a-b).length<.01:return
    along=(b-a).normalized();u=along.cross(Vector((0,0,1)))
    if u.length<.001:u=along.cross(Vector((1,0,0)))
    u.normalize();v=along.cross(u)
    pts=[p+w*width*u/2+d*(depth or width)*v/2 for p in (a,b) for w,d in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        face(g,m,[pts[i] for i in f])
def taper(g,m,a,b,r1,r2,n=12):
    a,b=Vector(a),Vector(b);along=(b-a).normalized()
    u=along.cross(Vector((0,1,0)))
    if u.length<.001:u=along.cross(Vector((1,0,0)))
    u.normalize();v=along.cross(u)
    rings=[[p+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*v) for i in range(n)] for p,r in ((a,r1),(b,r2))]
    face(g,m,rings[0][::-1]);face(g,m,rings[1])
    for i in range(n):
        j=(i+1)%n
        face(g,m,[rings[0][i],rings[0][j],rings[1][j],rings[1][i]])

Z=Vector((0,0,1))
def ring(d):return [Vector((x,y,0)) for x,y in d]
def cross(a,b,c):return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
def ccw(p):
 return p if sum(a.x*b.y-b.x*a.y for a,b in zip(p,p[1:]+p[:1]))>=0 else p[::-1]
def nrm(a,b):return (b-a).normalized().cross(Z)
def cut(p,A,B):
 q=[]
 for a,b in zip(p,p[1:]+p[:1]):
  u,v=cross(A,B,a),cross(A,B,b)
  if u>=-1.e-9:q.append(a)
  if (u>=0)!=(v>=0) and abs(u-v)>1.e-11:q.append(a.lerp(b,u/(u-v)))
 return q
def tess(p):
 for q in tessellate_polygon([p]):
  r=[p[i] for i in q] if all(isinstance(i,int) for i in q) else list(q)
  yield ccw(r)
def quad(g,m,a,b,lo,hi,offset=0):
 N=nrm(a,b)*offset
 face(g,m,[a+N+Z*lo,b+N+Z*lo,b+N+Z*hi,a+N+Z*hi])
def rect(a,b,c,d):return ring([(a,b),(c,b),(c,d),(a,d)])
def box(g,m,x1,y1,z1,x2,y2,z2):
 p=rect(x1,y1,x2,y2)
 for a,b in zip(p,p[1:]+p[:1]):quad(g,m,a,b,z1,z2)
 face(g,m,[p+Z*z2 for p in p]);face(g,m,[p+Z*z1 for p in p[::-1]])
def panel(g,m,X0,X1,y,z0,z1):
 face(g,m,[(X0,y,z0),(X1,y,z0),(X1,y,z1),(X0,y,z1)])
def polyfloor(g,m,P,z):
 for t in tess(ccw(P)):face(g,m,[p+Z*z for p in t])
def rr(g,m,a,b,r1,r2,n=11):taper(g,m,a,b,r1,r2,n)
def span(g,m,x1,x2,y,z,w,d=None):prism(g,m,(x1,y,z),(x2,y,z),w,d or w)
terrain=[ccw([local(v) for v in t]) for t in context['previewGround']]
P=ccw(ring(ref['buildings']['pavilion']['ring']));G=ccw(ring(ref['buildings']['gate']['ring']))
GX,GY=ref['buildings']['gate']['center'];MX,MY=ref['buildings']['pavilion']['center']
gateBase=max(height(p.x,p.y) for p in G)+.74
pavBase=max(height(p.x,p.y) for p in P)+.27
def podium(g,ring0,level,rough):
 for j,(A,B) in enumerate(zip(ring0,ring0[1:]+ring0[:1])):
  face(g,'stone-joint',[A+Z*(height(A.x,A.y)-.18),B+Z*(height(B.x,B.y)-.18),B+Z*(level-.09),A+Z*(level-.09)])
  quad(g,'rough-stone-a' if rough else 'granite',A,B,level-.09,level+.025,.022)
  n=nrm(A,B);u=(B-A).normalized();N=max(4,round((B-A).length/.48))
  for row in range(13):
   zz=level-.11-row*.284
   for k in range(N+1):
    s=max(0.,(k-.5*(row%2))/N);t=min(1.,(k+.934-.5*(row%2))/N)
    if s>=t-.001:continue
    p,q=A.lerp(B,s),A.lerp(B,t)
    lo=max(min(height(p.x,p.y),height(q.x,q.y))+.01,zz-.267)
    if lo>=zz-.014:continue
    # Irregular low relief, no wider platform. Each photo-visible block is
    # a coherent polygon, with randomized colour and corner chamfers.
    m=['rough-stone','rough-stone-a','rough-stone-b'][(j*13+row*43+k*51)%14%3]
    u0=.018+((k*3+row*5+j)%6)*.009
    pp=p+n*(.019+((k*5+j)%3)*.006);qq=q+n*(.020+((row*k+j)%4)*.008)
    face(g,m,[pp+u*u0+Z*lo,qq-u*u0+Z*lo,qq+Z*(lo+.043+((row+k)%5)*.007),qq-u*u0+Z*(zz-.014),pp+u*u0+Z*zz,pp+Z*(zz-.034-((j+k)%4)*.008)])
 polyfloor(g,'granite' if rough else 'granite-grey',ring0,level+.021)
podium('01_Gate_Mapped_Stone_Footing',G,gateBase,True)
podium('11_Pavilion_Mapped_Stone_Footing',P,pavBase,False)
# Original closed gates on the west public face only.
GYF=GY-1.15; GYB=GY+1.13; GH=gateBase+2.57
for y in (GYF,GYB):
 for i,x in enumerate((-3.31,-1.17,1.17,3.31)):
  x+=GX
  rr('02_Gate_Red_Round_Posts','granite-light',(x,y,gateBase),(x,y,gateBase+.16),.182,.175,10)
  rr('02_Gate_Red_Round_Posts','red-old' if i%2 else 'red-light',(x,y,gateBase+.161),(x,y,GH),.153,.131,12)
for i,(aa,bb) in enumerate(zip((-3.17,-1.01,1.30),(-1.34,1.01,3.17))):
 a,b=GX+aa,GX+bb;m=(a+b)/2;fy=GYF+.103
 box('03_Gate_Three_Closed_Timber_Bays','red-dark',a,fy,gateBase+.028,b,GYB-.08,GH-.195)
 # Narrow side greens and darker wooden gate board with vertical joints.
 for x in (a+.16,b-.25):
  box('03_Gate_Three_Closed_Timber_Bays','green-eave',x,fy-.046,gateBase+.127,x+.097,fy+.001,GH-.306)
 for j in range(12):
  x=a+.25+j*(b-a-.50)/12
  panel('04_Gate_Wood_Panel_Lines','gate-red',x,x+.021,fy-.015,gateBase+.07,GH-.255)
 # Approximation of its three documented circular paint fields, not a logo.
 rad=.327 if i==1 else .235
 za=gateBase+1.29;Y0=fy-.051
 rr('05_Gate_Approximate_Painted_Taegeuk','taegeuk-cream',(m,Y0+.007,za),(m,Y0,za),rad,rad,32)
 for j in range(26):
  t=-1.+2*j/26;u=-1.+2*(j+1)/26
  g=lambda x:(x*x-1)
  L=lambda a:math.sqrt(max(0,1-a*a))
  v1=m+t*rad*.84;v2=m+u*rad*.84
  zl=za+math.sin(math.pi*.5*t)*rad*.355;zr=za+math.sin(math.pi*.5*u)*rad*.355
  face('05_Gate_Approximate_Painted_Taegeuk','taegeuk-mute-red',[(v1,Y0-.002,zl),(v2,Y0-.002,zr),(v2,Y0-.002,za+rad*.87*L(u)),(v1,Y0-.002,za+rad*.87*L(t))])
  face('05_Gate_Approximate_Painted_Taegeuk','taegeuk-dark-blue',[(v1,Y0-.002,za-rad*.87*L(t)),(v2,Y0-.002,za-rad*.87*L(u)),(v2,Y0-.002,zr),(v1,Y0-.002,zl)])
for Y in (GYF-.135,GYB+.135):
 for z,d,m in [(GH-.23,.13,'red-dark'),(GH-.098,.12,'green-eave'),(GH+.09,.13,'teal-line')]:
  span('06_Gate_Painted_Roof_Ties',m,GX-3.51,GX+3.51,Y,z,d,d+.027)
 for k in range(17):
  X=GX-3.39+k*.424
  box('06_Gate_Painted_Roof_Ties','ochre',X,Y-.031,GH-.175,X+.14,Y+.032,GH-.159)
  box('06_Gate_Painted_Roof_Ties','jade-line',X-.019,Y-.042,GH-.035,X+.158,Y+.043,GH-.018)
box('07_Gate_Black_Name_Board','black-name',GX-.62,GYF-.248,GH-.211,GX+.62,GYF-.165,GH+.127)
# Independent dark two-story main façade, five principal bays; its documented
# side canopies form the larger seven-bay silhouette. Closed exterior only.
mCore=6.47; shade=3.10; fy=MY-shade; by=MY+shade
z0=pavBase+.033; z1=z0+2.338; z2=z1+2.127; EH=z2+.272
box('12_Pavilion_Closed_Exterior_Wood_Shell','red-dark',MX-mCore,fy+.113,z0,MX+mCore,by-.119,z2+.053)
for side in (-1,1):
 Y0=MY+side*(shade+.033)
 for i in range(6):
  x=MX-mCore+i*2*mCore/5
  rr('13_Pavilion_Tall_Reddish_Columns','red-old' if i%2 else 'red-light',(x,Y0,z0),(x,Y0,z2+.058),.176,.135,12)
  rr('13_Pavilion_Tall_Reddish_Columns','granite-grey',(x,Y0,z0-.056),(x,Y0,z0+.088),.223,.192,9)
 for j in range(5):
  a=MX-mCore+j*2*mCore/5+.19;b=MX-mCore+(j+1)*2*mCore/5-.18
  for lvl in (0,1):
   lo,hi=(z0+.08,z1-.126) if lvl==0 else (z1+.338,z2-.185)
   w=b-a
   c,d=(a+.15,b-.15) if j in (0,4) else (a+.046,b-.05)
   if lvl and j in (0,4):
    hi-=.19;lo+=.21
    box('14_Pavilion_Closed_Upper_Side_Shutter_Trim','ochre',a-.051,Y0-.057,lo-.19,b+.048,Y0+.057,hi+.178)
   fy1=Y0+side*.021
   for l in range(4):
    x=c+(d-c)*l/4;Y1=c+(d-c)*(l+1)/4
    box('15_Pavilion_Weathered_Blue_Gray_Panels',['wood-blue','wood-blue-light','wood-blue-shadow'][(lvl+j+side*2+l)%3],x+.011,fy1-.045,lo,Y1-.011,fy1+.041,hi)
    for t in range(3):
     X=x+.047+(Y1-x)*t/3
     box('16_Pavilion_Relief_Battens','wood-blue-shadow',X,fy1-.051,lo+.056,X+.011,fy1+.051,hi-.058)
   for yy in (lo+.036,hi-.052):
    span('16_Pavilion_Relief_Battens','red-light',a,b,fy1+side*.029,yy,.044,.055)
  for z,m in ((z0+.036,'red-old'),(z1,'red-old'),(z1+.168,'red-light'),(z2-.057,'teal-line'),(EH-.123,'green-eave')):
   span('17_Pavilion_Structure_Belt_Ties',m,a-.20,b+.20,Y0,z,.145,.161)
  # Painted visible exterior tie faces under the actual upswept roof.
  for j2 in range(5):
   X=a+(b-a)*(j2+.5)/5
   box('18_Restrained_Exterior_Dancheong','ochre',X-.083,Y0-.099,z2-.096,X+.083,Y0+.099,z2-.068)
   box('18_Restrained_Exterior_Dancheong','jade-line',X-.097,Y0-.102,z2+.126,X+.097,Y0+.102,z2+.142)
   rr('18_Restrained_Exterior_Dancheong','green-eave',(X,Y0,z2+.11),(X,Y0+side*.45,z2+.32),.072,.095,7)
for k in (-1,1):
 x=MX+k*mCore
 # Side exterior screens as seen in the official oblique reference. 
 box('19_Pavilion_Quiet_Side_Screens','ochre-wall',x-.081,MY-2.56,z0+.08,x+.081,MY+2.57,z2-.15)
 for y in (MY-2.68,MY,MY+2.68):
  rr('13_Pavilion_Tall_Reddish_Columns','red-old',(x,y,z0),(x,y,z2),.144,.111,10)
 # Lean-to apron and rail on each external side, without room/furnished space.
 a=x; b=x+k*2.37
 aa,bb=min(a,b),max(a,b)
 box('20_Pavilion_Raised_Exterior_Wing_Soffit','red-dark',aa,MY-3.03,z1+.038,bb,MY+3.03,z1+.207)
 for y in (MY-2.78,MY+2.78):
  X=MX+k*8.47
  baseZ=height(X,y)
  rr('21_Pavilion_Exposed_Side_Posts','granite-grey',(X,y,baseZ-.18),(X,y,baseZ+.205),.182,.176,9)
  rr('21_Pavilion_Exposed_Side_Posts','red-old',(X,y,baseZ+.204),(X,y,z2-.399),.137,.112,10)
 for y in (MY-2.97,MY+2.97):
  for z,t in ((z1+.373,'rail-blue'),(z1+.873,'rail-old')):
   span('22_Pavilion_Side_Rail_Boards',t,aa,bb,y,z,.103,.112)
  for j in range(5):
   u=aa+(bb-aa)*j/4
   rr('22_Pavilion_Side_Rail_Boards','red-old',(u,y,z1+.221),(u,y,z1+.981),.048,.048,8)
 for z,t in ((z1+.36,'rail-blue'),(z1+.871,'red-old')):
  prism('22_Pavilion_Side_Rail_Boards',t,(b,MY-2.97,z),(b,MY+2.97,z),.104,.113)
 for j in range(12):
  y=MY-2.965+5.93*j/11
  rr('22_Pavilion_Side_Rail_Boards','red-old',(b,y,z1+.221),(b,y,z1+.961),.048,.047,8)
  if j<11:
   face('23_Pavilion_Shaped_Rail_Infill','rail-blue',[(b,y+.077,z1+.386),(b,y+.464,z1+.386),(b,y+.431,z1+.555),(b,y+.101,z1+.555)])
# Genuine curved two-slope roofs, with repeated tile crests and rafter
# silhouettes. Thin geometry grouped by material rather than individual objects.
def matte(g,a,y,r,d,eave,ridge,curve):
 def fn(x,sg,t):
  p=abs(x)/r
  return Vector((a+x,y+sg*d*(1-t),eave+(ridge-eave)*t**1.19+curve*p**5*(1-.35*t)))
 for sg in (-1,1):
  count=max(34,round(r*2/.236))
  for i in range(34):
   x0=-r+i*2*r/34;x1=x0+2*r/34
   for j in range(11):
    v=[fn(x0,sg,j/11),fn(x1,sg,j/11),fn(x1,sg,(j+1)/11),fn(x0,sg,(j+1)/11)]
    face(g+'_Curve_Surface','tile-base',v[::-1] if sg>0 else v)
  for j in range(count):
   x=-r+(j+.59)*2*r/count
   for k in range(9):
    lo,hi=k/9,(k+1)/9
    A=fn(x-.052,sg,lo);B=fn(x,sg,lo)+Z*.053;C=fn(x,sg,hi)+Z*.053;D=fn(x-.052,sg,hi)
    V=[A,B,C,D];face(g+'_Repeated_Tile_Crests','tile-highlight' if j%3 else 'tile-shadow',V[::-1] if sg>0 else V)
    V=[B,fn(x+.052,sg,lo),fn(x+.052,sg,hi),C];face(g+'_Repeated_Tile_Crests','tile-shadow',V[::-1] if sg>0 else V)
   P=fn(x,sg,0)
   rr(g+'_Rafters_and_Round_Caps','tile-tip',P-Z*.021,P+Vector((0,sg*.107,-.028)),.067,.065,7)
   if j%2==0:
    rr(g+'_Rafters_and_Round_Caps','red-dark',P-Z*.125,fn(x*.89,sg,.27)-Z*.318,.050,.073,7)
  for j in range(31):
   xl=-r+j*2*r/31;xr=xl+2*r/31
   A=fn(xl,sg,0);B=fn(xr,sg,0)
   prism(g+'_Edge_Ridges','charcoal',A-Z*.043,B-Z*.043,.145,.116)
   prism(g+'_Edge_Ridges','red-dark',A-Z*.156,B-Z*.156,.119,.082)
  for side in (-1,1):
   for j in range(14):prism(g+'_Edge_Ridges','tile-shadow',fn(side*r,sg,j/14)+Z*.015,fn(side*r,sg,(j+1)/14)+Z*.015,.190,.165)
 for j in range(40):
  xl=-r+j*2*r/40;xr=xl+2*r/40
  A,B=fn(xl,1,1),fn(xr,1,1)
  for k in range(3):
   prism(g+'_Edge_Ridges','tile-shadow' if k<2 else 'tile-highlight',A+Z*(.051+k*.064),B+Z*(.051+k*.064),.170-k*.026,.104)
 return fn
gat=matte('08_Gate_Tile_Roof',GX,GY,4.23,1.97,GH+.172,gateBase+4.15,.267)
pav=matte('24_Pavilion_Main_Gable_Roof',MX,MY,7.07,3.77,EH+.11,pavBase+7.18,.293)
# Side lean-to planes shown in the public elevation: short extensions from
# the main gable at lower roof level, not guessed attached private structures.
for side in (-1,1):
 def lean(u,v):
  x=MX+side*(6.93+2.25*u);y=MY+v*(3.63-.42*u)
  return Vector((x,y,EH+.513-.885*u+.180*u**4+.284*abs(v)**3*(1-.31*u)))
 for i in range(13):
  u=i/13;U=(i+1)/13
  for j in range(24):
   v=-1+j/12;V0=v+1/12
   q=[lean(u,v),lean(U,v),lean(U,V0),lean(u,V0)]
   face('25_Pavilion_Lower_Side_LeanTo_Roofs','tile-base',q if side>0 else q[::-1])
 for j in range(32):
  v=-1+(j+.55)/16
  for i in range(8):
   a=i/8;b=(i+1)/8
   q=[lean(a,v-.013),lean(b,v-.013),lean(b,v)+Z*.049,lean(a,v)+Z*.049]
   face('25_Pavilion_Lower_Side_LeanTo_Roofs','tile-highlight' if j%4 else 'tile-shadow',q if side>0 else q[::-1])
  A=lean(1.,v)
  rr('26_Pavilion_Side_Clay_Caps_and_Eaves','tile-tip',A-Z*.014,A+Vector((side*.094,0,-.018)),.064,.066,7)
 for j in range(20):
  A=lean(1.,-1+j/10);B=lean(1.,-1+(j+1)/10)
  prism('26_Pavilion_Side_Clay_Caps_and_Eaves','tile-shadow',A-Z*.033,B-Z*.033,.171,.14)
  prism('26_Pavilion_Side_Clay_Caps_and_Eaves','red-dark',A-Z*.177,B-Z*.177,.135,.14)
 # Filled external gable under main roof and above the lean-to, not an opening.
 x=side*6.861
 for sign in (-1,1):
  for j in range(13):
   u,v=j/13,(j+1)/13
   A,B=pav(x,sign,u),pav(x,sign,v)
   face('27_Pavilion_Closed_Upper_Gable_Ends','side-gable',[A-Z*.067,B-Z*.067,(B.x,B.y,EH-.027),(A.x,A.y,EH-.027)])
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
gc=coll('역락문 | 공개 외피');pc=coll('무변루 | 공개 두 층 외피');studio=coll('Cycles 문루 구도 | 온라인 제외')
assets=[];G={}
for (g,m),part in buf.items():G.setdefault(g,[]).append((m,part))
for g,parts in G.items():
 vs=[];fs=[];mi=[]
 for i,(m,(v,f)) in enumerate(parts):
  k=len(vs);vs.extend(v);fs.extend(tuple(k+j for j in a) for a in f);mi.extend([i]*len(f))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 if mesh.validate():print('Mesh repaired degeneracy',g)
 for m,_ in parts:mesh.materials.append(mats[m])
 for f,i in zip(mesh.polygons,mi):f.material_index=i
 o=bpy.data.objects.new(g,mesh);(gc if int(g[:2])<10 else pc).objects.link(o);assets.append(o)
if args.font.exists():
 from mathutils import Euler
 tx=bpy.data.curves.new('亦樂門','FONT');tx.body='門樂亦';tx.align_x='CENTER';tx.align_y='CENTER';tx.font=bpy.data.fonts.load(str(args.font),check_existing=True);tx.extrude=.002;tx.resolution_u=5
 ob=bpy.data.objects.new('09_Gate_Outlined_Plain_Name',tx);gc.objects.link(ob);tx.materials.append(mats['cream'])
 bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.convert(target='MESH');ob=bpy.context.view_layer.objects.active;ob.select_set(False)
 W=max(v.co.x for v in ob.data.vertices)-min(v.co.x for v in ob.data.vertices)
 H=max(v.co.y for v in ob.data.vertices)-min(v.co.y for v in ob.data.vertices)
 rot=Euler((math.pi/2,0,0),'XYZ').to_matrix()
 for v in ob.data.vertices:v.co=rot@Vector((v.co.x*.97/W,v.co.y*.224/H,v.co.z))+Vector((GX,GYF-.259,GH-.045))
 assets.append(ob)
vs=[];fs=[];uniq={}
for t in terrain:
 I=[]
 for p in t:
  k=tuple(round(n,5) for n in (p.x,p.y,p.z-.022))
  if k not in uniq:uniq[k]=len(vs);vs.append(k)
  I.append(uniq[k])
 fs.append(tuple(I))
mesh=bpy.data.meshes.new('Native preview DSM slope');mesh.from_pydata(vs,[],fs);mesh.materials.append(mats['ground'])
for f in mesh.polygons:f.use_smooth=True
ob=bpy.data.objects.new('Preview only source terrain with smoothed normals',mesh);studio.objects.link(ob)
cam=bpy.data.objects.new('Public exterior view',bpy.data.cameras.new('Perspective lens'));studio.objects.link(cam);scene.camera=cam
def view(eye,at,lens):
 cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=1400
def light(name,tp,loc,power,color,at):
 l=bpy.data.lights.new(name,tp);o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();l.energy=power;l.color=color;return l
l=light('Warm reflected late morning','SUN',(-12,-17,24),2.61,(1.,.86,.738),(0,0,2));l.angle=.126
l=light('Muted shade fill','SUN',(17,-18,12),.58,(.68,.78,1.),(0,0,2));l.angle=.29
w=bpy.data.worlds.new('Native spring sky preview');w.use_nodes=True;scene.world=w
nt=w.node_tree;b=nt.nodes.get('Background');s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='HOSEK_WILKIE';s.turbidity=2.7;s.sun_direction=Vector((-.32,-.52,.78));b.inputs[1].default_value=.46;nt.links.new(s.outputs[0],b.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=23;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1500;scene.render.resolution_y=930;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.61
views=[('paired',(-23,-34,15),(0,.5,3.2),48),('pavilion',(18,-16,8),(MX,MY,4.92),45)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[center_x,center_y,datum];scene['world_rotation_degrees']=ref['rotationDegrees']
scene['scope']='Only two publicly photographed Oksan Seowon wood exteriors in their actual footprints, no open interior, walls or landscape changes'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-oksan-seowon-exterior.blend'),compress=True)
for o in assets:o.location=(center_x*.001,center_y*.001,datum*.001);o.rotation_euler.z=theta;o.scale=(.001,.001,.001);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-oksan-seowon-exterior.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for o in assets:o.location=(0,0,0);o.rotation_euler.z=0;o.scale=(1,1,1);o.select_set(False)
print('GROUND',datum,'gate',gateBase,'pavilion',pavBase,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens);scene.render.filepath=str(out/('gyeongju-oksan-seowon-exterior-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
