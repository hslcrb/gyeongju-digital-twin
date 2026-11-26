"""Photo-based exterior of the present Hwangnyongsa History and Culture Center."""
import argparse,gzip,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
p=argparse.ArgumentParser()
p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
repo=Path(__file__).resolve().parents[1]
ref=json.loads((repo/'data/hwangnyong-history-center.json').read_text());out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(1421035189)
palette={
 'shell':(.155,.176,.155,.91),'stone':(.566,.603,.614,.79),'stone-warm':(.569,.558,.515,.81),'stone-dark':(.329,.369,.376,.79),
 'stone-stipple':(.304,.34,.356,.91),'granite-step':(.468,.498,.493,.84),'pavement':(.294,.346,.392,.93),'pave-mid':(.267,.32,.365,.89),
 'pave-light':(.327,.358,.389,.92),'pave-joint':(.169,.216,.253,.96),'tactile':(.596,.386,.090,.80),'mullion':(.074,.102,.107,.58),
 'teal-glass':(.094,.229,.225,.27),'jade-glass':(.063,.145,.154,.32),'deep-glass':(.047,.103,.102,.29),
 'window-umber':(.183,.157,.103,.54),'tree-ochre':(.16,.228,.059,.89),'bark':(.189,.124,.073,.96),
 'wood':(.34,.156,.067,.82),'wood-warm':(.475,.249,.115,.76),'wood-red':(.319,.116,.040,.78),'wood-dark':(.132,.073,.034,.90),
 'plaster':(.636,.578,.443,.88),'soffit':(.485,.477,.387,.86),'wood-screen':(.295,.201,.123,.86),
 'steel':(.124,.154,.155,.74),'tile_a':(.092,.117,.134,.73),'tile_b':(.109,.131,.142,.71),'tile_c':(.108,.105,.093,.76),
 'tile_dark':(.075,.093,.103,.83),'ridge':(.121,.134,.135,.79),'ridge-shadow':(.078,.095,.100,.83),'crest':(.133,.156,.144,.77),
 'plaque':(.068,.081,.038,.78),'plaque-trim':(.236,.144,.055,.78),'gold':(.675,.468,.190,.60),
 'native-grass':(.214,.27,.133,.94),'native-verge':(.285,.311,.158,.96),'leaf-dark':(.058,.11,.024,.92),
 'leaf-mid':(.122,.237,.024,.91),'leaf-light':(.174,.295,.041,.91),
}
mats={}
for k,c in palette.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c[:3],1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c[:3],1);bs.inputs['Roughness'].default_value=c[3]
 if k in ('stone','stone-stipple','granite-step','pavement','pave-mid','pave-light','native-grass','native-verge','wood','wood-warm','bark','tile_a'):
  n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=11. if k in ('stone','pavement','stone-stipple') else 5.;n.inputs['Detail'].default_value=3.2
  b=m.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.28;b.inputs['Distance'].default_value=.045 if k.startswith('native') else .026
  t=m.node_tree.nodes.new('ShaderNodeTexCoord')
  m.node_tree.links.new(t.outputs['Object'],n.inputs['Vector']);m.node_tree.links.new(n.outputs['Fac'],b.inputs['Height']);m.node_tree.links.new(b.outputs[0],bs.inputs['Normal'])
 mats[k]=m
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

def volume(g,mat,ring,l,h):
    if sum(x*Y-X*y for (x,y),(X,Y) in zip(ring,ring[1:]+ring[:1]))<0:ring=list(reversed(ring))
    face(g,mat,[(x,y,l) for x,y in reversed(ring)])
    face(g,mat,[(x,y,h) for x,y in ring])
    for (x,y),(X,Y) in zip(ring,ring[1:]+ring[:1]):face(g,mat,[(x,y,l),(X,Y,l),(X,Y,h),(x,y,h)])
def box(g,m,x,y,z,w,d,h):
    points=[(x+xx*w/2,y+yy*d/2,z+zz*h/2) for xx,yy,zz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):face(g,m,[points[i] for i in f])
X,Y=ref['projectedCenter']
grid=json.load(gzip.open(repo/'data/gyeongju-scene.json.gz','rt'))['grid'];H=grid['heights']
def display_height(x,y):
 a,b=(X+x-grid['x'])/grid['step'],(Y+y-grid['y'])/grid['step'];i,j=math.floor(a),math.floor(b);u,v=a-i,b-j
 A,B,C,D=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
 return 2*(A+(B-A)*u+(D-B)*v if u>=v else A+(D-C)*u+(C-A)*v)
datum=display_height(11,-9)
outline=ref['boundaryMetres']
volume('01_OSM1421035189_ClosedFacadeEnvelope','shell',outline,-.73,7.44)
def vector(p,z=0):return Vector((p[0],p[1],z))
Z=Vector((0,0,1))
def slab(g,m,a,b,lo,hi,d=0):
 u=(b-a).normalized();n=Vector((u.y,-u.x,0));a=a+n*d;b=b+n*d
 face(g,m,[a+Z*lo,b+Z*lo,b+Z*hi,a+Z*hi])
for i,(aa,bb) in enumerate(zip(outline,outline[1:]+outline[:1])):
 A,B=vector(aa),vector(bb);v=B-A;L=v.length;direction=v.normalized()
 n=Vector((direction.y,-direction.x,0))
 bays=max(4,round(L/(2.62 if i in (3,4) else 2.94)))
 def block(g,m,s,t,l,h,d,thickness):
  a=A+direction*s+n*d;b=A+direction*t+n*d
  prism(g,m,a+Z*((l+h)/2),b+Z*((l+h)/2),thickness,h-l)
 def strip(g,m,s,t,l,h,d):slab(g,m,A+direction*s,A+direction*t,l,h,d)
 # Pale stone lower storey, read directly from the long public elevation.
 block('02_StoneLowerFrieze','granite-step',0,L,-.14,.39,.034,.17)
 block('02_StoneLowerFrieze','stone',0,L,3.10,3.34,.10,.21)
 block('02_StoneLowerFrieze','stone',0,L,4.07,4.38,.19,.38)
 block('02_StoneLowerFrieze','stone-warm',0,L,4.36,4.53,.07,.29)
 step=L/bays
 for j in range(bays):
  a,b=j*step,(j+1)*step
  col=['teal-glass','jade-glass','deep-glass'][(j+i+int(j/3))%3]
  if i in (1,2):col=['teal-glass','jade-glass','deep-glass'][j%3]
  strip('03_OpaqueExteriorGlazing',col,a+.15,b-.13,.41,3.11,.024)
  strip('04_StoneCladdingCassettes','stone-stipple' if (j+i)%5 else 'stone-dark',a+.14,b-.14,3.36,4.05,.051)
  for f in (.06,.50,.935):
   q=a+(b-a)*f
   block('03_ExteriorGlazingMullions','mullion',q-.035,q+.035,.39,3.15,.056,.061)
  for f in (.38,.68):
   q=a+(b-a)*f
   strip('04_StoneCladdingFineBands','stone-dark',a+.12,b-.10,3.36+f*.65,3.39+f*.65,.055)
  pa=a-.127;pb=a+.127
  block('02_StoneLowerPiers','stone',pa,pb,.31,4.21,.115,.28)
  block('02_StoneLowerPiers','stone-warm',pa-.08,pb+.08,3.02,3.35,.141,.31)
  # Behind the timber bays is opaque visual facade geometry only.
  zbase=4.50
  start=a+.15;stop=b-.15
  upper=['wood-screen','window-umber','jade-glass','wood-screen'][(j+i)%4]
  if i in (1,2):upper=['teal-glass','jade-glass','deep-glass'][j%3]
  strip('05_WoodAndUpperGlass',upper,start,stop,zbase,6.78,.039)
  strip('05_WoodAndUpperGlass','plaster',start,stop,6.78,7.50,.046)
  block('05_VisibleUpperTimber', 'wood-warm' if i in (2,3) else 'wood',a-.083,a+.083,4.52,7.63,.079,.181)
  block('05_VisibleUpperTimber','wood',a,b,6.69,6.81,.071,.131)
  block('05_VisibleUpperTimber','wood-dark',a,b,7.48,7.63,.088,.258)
  for mix in (.34,.66):
   loc=a+mix*(b-a)
   block('05_VisibleUpperTimber','mullion' if i in (1,2) else 'wood-screen',loc-.025,loc+.025,4.52,6.78,.060,.060)
  if i in (0,4,5) and j in range(2,bays-2):
   # A shallow photographed terrace band, no circulation or interiors.
   for k in range(1,7):
    pos=a+k*step/7
    block('06_UpperExteriorRailRhythm','wood-dark',pos-.022,pos+.022,4.53,5.40,.25,.09)
   block('06_UpperExteriorRailRhythm','wood',a,b,5.32,5.45,.25,.115)

def roof(label,cx,cy,w,d,base,top,ridge,orientation='X',spacing=.25,flip=.33,material='tile_a'):
 # Planes gather from four curved rectangular eaves into a ridge line.
 corners=[Vector((cx-w/2,cy-d/2,0)),Vector((cx+w/2,cy-d/2,0)),Vector((cx+w/2,cy+d/2,0)),Vector((cx-w/2,cy+d/2,0))]
 q=Vector((ridge/2,0,0)) if orientation=='X' else Vector((0,ridge/2,0))
 C=Vector((cx,cy,0))
 targets=[C+q*(-1 if (i in (0,3) if orientation=='X' else i in (0,1)) else 1) for i in range(4)]
 def at(i,t,u,dz=0):
  j=(i+1)%4;E=corners[i].lerp(corners[j],t);T=targets[i].lerp(targets[j],t)
  xy=E.lerp(T,u)
  corner=(abs(2*t-1)**3.4)*flip*(1-u)**2.5
  return xy+Z*(base+(top-base)*u**1.62+corner+dz)
 for i in range(4):
  L=(corners[i]-corners[(i+1)%4]).length
  count=max(12,round(L/spacing));N=max(8,min(11,round(L/1.2)))
  for k in range(count):
   t=k/count;T=(k+1)/count
   for h in range(N):
    u,v=h/N,(h+1)/N
    f=[at(i,t,u),at(i,T,u),at(i,T,v),at(i,t,v)]
    if (targets[i]-targets[(i+1)%4]).length>.001:
     face(label+'_CeramicFaces',material if (k+h)%7 else 'tile_b',f)
    elif h==N-1:
     face(label+'_CeramicFaces',material,[f[0],f[1],f[2]])
    else:face(label+'_CeramicFaces',material if (k+h)%6 else 'tile_b',f)
   x=at(i,t,0);y=at(i,T,0);e=at(i,t,.02)
   prism(label+'_EavesFascia','tile_dark',x-Z*.09,y-Z*.09,.20,.18)
   if k%2==0:
    taper(label+'_ExposedRafters','soffit',x-Z*.18,at(i,t,.12)-Z*.40,.088,.117,6)
   # Real curved longitudinal raised tile lips, not a diffuse stripe. Put
   # section caps on the eave only; smooth strips share longitudinal spans.
   points=[at(i,t,h/7,.045) for h in range(8)]
   R=spacing*.34
   for h,(P,Q) in enumerate(zip(points,points[1:])):
    tangent=(Q-P).normalized();cross=tangent.cross(Z).normalized()
    qR=R*(1-(.56 if (targets[i]-targets[(i+1)%4]).length<.1 else .23)*h/7)
    pR=qR*(1-.02)
    for j in range(3):
     a,b=j*math.pi/3,(j+1)*math.pi/3
     c0=math.cos(a)*cross+math.sin(a)*Z;c1=math.cos(b)*cross+math.sin(b)*Z
     face(label+'_Individual_Tile_Ribs','ridge' if k%8==0 else material,[P+c0*qR,Q+c0*pR,Q+c1*pR,P+c1*qR])
   taper(label+'_TileEndCaps','crest',e,x+Z*.044,spacing*.29,spacing*.34,8)
  prev=at(i,0,0,.13)
  for b in range(1,17):
   nxt=at(i,0,b/16,.13)
   taper(label+'_HippedRaisedRidges','ridge',prev,nxt,.147,.132,8);prev=nxt
  c=at(i,0,0,.12)
  pivot=at(i,0,.047,.03)
  steer=(c-pivot).normalized()
  taper(label+'_UpturnedCornerEnds','crest',pivot,c+steer*.14+Z*.24,.134,.077,8)
 if ridge>.1:
  A=C-q;B=C+q
  for offset,r,m in ((.13,.173,'ridge'),(.28,.137,'ridge-shadow'),(.43,.108,'ridge')):
   taper(label+'_TerracottaCrest',m,A+Z*(top+offset),B+Z*(top+offset),r,r,12)
  for j in (-1,1):
   z=C+q*j+Z*(top+.40);u=q.normalized()*j
   taper(label+'_TerracottaCrest','crest',z,z+.47*u+Z*.33,.21,.16,12)
   taper(label+'_TerracottaCrest','crest',z+.47*u+Z*.33,z+.28*u+Z*.65,.16,.062,12)
 # opaque underside; no interior surfaced / no aerial opening recreation
 face(label+'_SoffitSkin','soffit',[at(i,0,0,-.22) for i in range(3,-1,-1)])
# Visible silhouette components pinned to the named OSM outline and aerial.
roof('07_HighSouthwestTowerHall',-10.13,-17.25,27.75,31.70,7.49,15.36,1.25,'X',.28,.52)
taper('07_HighSouthwest_SmallFinial','crest',(-10.13,-17.25,15.52),(-10.13,-17.25,16.22),.23,.06,12)
roof('08_SouthLowerConnection',-.95,1.55,44.10,14.4,7.47,10.90,32.8,'X',.26,.41)
roof('09_EastLongGallery',13.60,15.25,16.9,38.6,7.41,12.62,28.0,'Y',.27,.47)
roof('10_NorthernBroadRoof',-1.87,29.97,44.51,12.90,7.53,11.72,34.8,'X',.28,.44)
roof('11_WesternLinkRoof',-16.7,15.2,13.6,39.5,7.43,11.20,30.2,'Y',.27,.47)
box('12_AerialVisibleOpaqueTopPlane','stone-warm',-.96,15.3,7.57,13.7,18.6,.192)
# Added south-facing timber approach roof appears as an exterior annex in
# both the map photograph and the tourism close-up (not a separate hall).
entryX,entryY=11.64,-8.95
roof('13_PhotographedEntrancePorch',entryX,entryY-1.04,11.70,7.55,4.63,6.82,8.64,'X',.192,.46,'tile_c')
for n,x in enumerate((entryX-4.03,entryX+4.03)):
 for y in (entryY-2.22,entryY+1.47):
  taper('14_PorchGraniteAndWoodColumns','granite-step',(x,y,.42),(x,y,2.37),.297,.290,14)
  taper('14_PorchGraniteAndWoodColumns','wood-warm',(x,y,2.29),(x,y,4.83),.278,.249,14)
  taper('14_PorchGraniteAndWoodColumns','wood-red',(x,y,4.43),(x,y,4.69),.306,.282,12)
  for i in range(5):
   r=.19+.085*i
   box('15_TimberBracketLayeredEnds','wood-warm' if i%2 else 'wood-red',x,y-.12*(i/4),4.13+i*.111,1.08+2*r,.421,.13)
   box('15_TimberBracketLayeredEnds','wood' if i%2 else 'wood-warm',x+.042,y,4.17+i*.123,.42,.43+2*r,.12)
prism('15_EntranceLintel','wood',(entryX-4.56,entryY-2.31,4.18),(entryX+4.56,entryY-2.31,4.18),.44,.32)
prism('15_EntranceLintel','wood-warm',(entryX-4.03,entryY-2.31,3.79),(entryX+4.03,entryY-2.31,3.79),.35,.34)
# This is only the opaque silhouette of photographed closed storefront glazing.
box('16_EntryGlazingPublicFace','mullion',entryX,-5.16,2.16,6.62,.12,3.36)
for i in range(4):
 x=entryX+(-1.5+i)*1.47
 box('16_EntryGlazingPublicFace','teal-glass' if 1<=i<=2 else 'deep-glass',x,-5.231,1.99,1.42,.048,2.43)
 box('16_EntryGlazingPublicFace','mullion',x+.711,-5.26,1.99,.045,.061,2.48)
 box('16_EntryGlazingPublicFace','window-umber',x,-5.26,3.48,1.43,.04,.49)
for j in range(3):
 width=10.17-j*.24;z=.09+j*.153
 box('17_PublicGraniteSteps','granite-step' if j%2 else 'stone',entryX,-9.06+j*.32,z,width,5.30-.64*j,.18)
box('17_PublicGraniteSteps','stone-warm',entryX,-8.31,.447,9.45,4.80,.12)
box('18_PlaqueBoard','wood',entryX,entryY-3.585,3.92,4.46,.195,.57)
box('18_PlaqueBoard','plaque-trim',entryX,entryY-3.700,3.92,4.31,.096,.52)
box('18_PlaqueBoard','plaque',entryX,entryY-3.755,3.92,4.16,.056,.43)
# Distinct ornament bands on photographed door glass; no mechanism or layout.
for x in (entryX-.13,entryX+.13):
 box('16_EntryGlazingPublicFace','gold',x,-5.301,1.85,.055,.027,.91)
# Full-height public glass at the south indoor gallery's exterior edge.
# Closed tinted geometry, no exhibits or viewing into a modeled floor plan.
def tallwall(a,b,split):
 a,b=vector(a),vector(b);D=b-a;normalized=D.normalized();N=Vector((normalized.y,-normalized.x,0))
 span=D.length/split
 for i in range(split):
  m=rng.choice(['teal-glass','jade-glass','deep-glass'])
  e=a+normalized*(i*span);f=e+normalized*span
  slab('19_SouthGlassHallExternalCurtainWall',m,e+normalized*.042,f-normalized*.043,.43,7.08,.16)
  prism('19_SouthGlassHallExternalCurtainWall','mullion',e+N*.172+Z*.43,e+N*.175+Z*7.08,.084,.078)
  for z in (.48,3.18,5.07,7.0):
   prism('19_SouthGlassHallExternalCurtainWall','mullion',e+N*.174+Z*z,f+N*.176+Z*z,.112,.058)
tallwall(outline[1],outline[2],9);tallwall(outline[2],outline[3],10)
# Publicly visible paving only. Blend the height to the existing ground rather
# than making an invented broad garden or corridor network. The polygon stops
# at the near apron identified on the aerial and the public photograph.
def apron_h(x,y):return max(display_height(x,y)-datum,.01)+.027
for l in range(16):
 y=-24+l*1.155
 for k in range(15):
  x=4.50+k*1.138
  coords=[(x+.024,y+.027),(x+1.12,y+.027),(x+1.12,y+1.137),(x+.024,y+1.137)]
  mat=rng.choices(['pavement','pave-mid','pave-light'],[65,15,20])[0]
  face('20_Immediate_Photographed_Paving',mat,[(a,b,apron_h(a,b)) for a,b in coords])
for j in range(31):
 y=-23.42+j*.38;x=10.43
 face('21_PhotoVisibleTactilePavers','tactile',[(a,b,apron_h(a,b)+.008) for a,b in [(x,y),(x+.396,y),(x+.396,y+.375),(x,y+.375)]])
 for i in range(5):
  a=x+.047+i*.073
  for k in range(3):
   b=y+.067+k*.102
   face('21_PhotoVisibleTactilePavers','tactile',[(s,t,apron_h(s,t)+.016) for s,t in [(a,b),(a+.038,b),(a+.038,b+.035),(a,b+.035)]])
# Compact ornamental pine is plainly visible in the tourism entrance photo;
# shape and crown positions are representative; no plant inventory.
def pine(x,y):
 g='22_PhotoVisibleOrnamentalPine';z=apron_h(x,y)
 O=vector((x,y),z);P=O+Vector((.10,.02,1.8));Q=P+Vector((-.30,.03,1.98))
 taper(g,'bark',O,P,.235,.121,10);taper(g,'bark',P,Q,.121,.052,10)
 for k in range(9):
  th=math.tau*k/9+.5*(k%2);u=Vector((math.cos(th),math.sin(th),0))
  A=P.lerp(Q,.06+.087*k);B=A+u*(1.65-.09*k)+Z*.35;C=B+u*.73+Z*.26
  taper(g,'bark',A,B,.087,.041,8);taper(g,'bark',B,C,.041,.012,7)
  for s in range(168):
   F=B.lerp(C,rng.uniform(-.35,1.82))+Vector((rng.gauss(0,.34),rng.gauss(0,.34),rng.gauss(.19,.17)))
   a=rng.uniform(0,math.tau);vec=Vector((math.cos(a),math.sin(a),rng.uniform(-.33,.56))).normalized();cross=vec.cross(Z)*.031
   for v in range(3):
    J=F+cross*v;tip=J+vec*(.22+.15*rng.random())+Z*.11
    face(g,['leaf-dark','leaf-mid','leaf-light'][rng.randrange(3)],[J,J+cross*.7,tip])
pine(20.62,-8.42)

def make_collection(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
exterior=make_collection('현 황룡사 역사문화관 | 공개 외관')
foyer=make_collection('공식 사진에 보이는 정면 요소')
context=make_collection('Cycles 연출용 경관 | 웹에 미포함')
def mesh_list():
 grouped={}
 for (label,mat),shape in buf.items():grouped.setdefault(label,[]).append((mat,shape))
 obs=[]
 for label,parts in grouped.items():
  vs=[];fs=[];mis=[]
  for j,(m,(v,f)) in enumerate(parts):
   base=len(vs);vs.extend(v);fs.extend([[base+i for i in fs0] for fs0 in f]);mis.extend([j]*len(f))
  geo=bpy.data.meshes.new(label);geo.from_pydata(vs,[],fs);geo.update()
  for mat,_ in parts:geo.materials.append(mats[mat])
  for poly,mi in zip(geo.polygons,mis):poly.material_index=mi
  o=bpy.data.objects.new(label,geo);(foyer if label[:2].isdigit() and int(label[:2])>=13 else exterior).objects.link(o);obs.append(o)
 return obs
assets=mesh_list()
if args.font.exists():
 font=bpy.data.fonts.load(str(args.font),check_existing=True)
 label=bpy.data.curves.new('Historic Culture Center sign','FONT')
 label.font=font;label.body='황룡사역사문화관';label.align_x='CENTER';label.align_y='CENTER';label.size=.357;label.extrude=.006;label.bevel_depth=.001;label.resolution_u=5
 o=bpy.data.objects.new('23_PlaqueKoreanLettersMesh',label);foyer.objects.link(o);o.location=(entryX,entryY-3.787,3.923)
 o.rotation_euler=(math.pi/2,0,0);o.scale=(3.52,2.38,1);label.materials.append(mats['gold'])
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o=bpy.context.view_layer.objects.active;o.select_set(False)
 assets.append(o)

# Render set with an ordinary DSM ground only, without ruins or ancient
# buildings. Web brings its own extant city context; this set does not export.
corners=[(-390,-330),(405,-330),(405,350),(-390,350)]
v=[];f=[];N=60
for j in range(N+1):
 for i in range(N+1):
  x=corners[0][0]+(corners[1][0]-corners[0][0])*i/N
  y=corners[0][1]+(corners[3][1]-corners[0][1])*j/N
  v.append((x,y,display_height(x,y)-datum-.015))
for j in range(N):
 for i in range(N):
  a=j*(N+1)+i;f.append([a,a+1,a+N+2,a+N+1])
mesh=bpy.data.meshes.new('Preview ground mesh');mesh.from_pydata(v,[],f);mesh.materials.append(mats['native-grass'])
ground=bpy.data.objects.new('Preview-only regional DSM',mesh);context.objects.link(ground)
scene['coordinate_origin_world_metres']=[X,Y,datum]
scene['scope']='Current building exterior and immediate photographed frontage only; no historical reconstructed tower'
cam=bpy.data.objects.new('Architectural exterior camera',bpy.data.cameras.new('Architectural lens'));context.objects.link(cam);scene.camera=cam
def frame(eye,at,lens):
 cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=1800
def light(name,kind,pos,energy,color,target=(0,0,0)):
 l=bpy.data.lights.new(name,kind);o=bpy.data.objects.new(name,l);context.objects.link(o)
 o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();l.energy=energy;l.color=color;return l
day=light('Public front sunlight','SUN',(58,-69,55),2.5,(1,.909,.805));day.angle=.058
world=bpy.data.worlds.new('Exterior Sky');scene.world=world;world.use_nodes=True
nt=world.node_tree;bg=nt.nodes.get('Background');sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='HOSEK_WILKIE';sky.turbidity=2.9;sky.sun_direction=Vector((.45,-.60,.67))
nt.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.59
scene.render.engine='CYCLES';scene.cycles.samples=29;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1480;scene.render.resolution_y=940;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=95
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.6
frame((95,-93,31),(-1,2.5,7.4),51)
# Native file uses metres local to the culture center; asset export alone uses
# the same world kilometre axes and origin as the Gyeongju regional GLB.
bpy.ops.wm.save_as_mainfile(filepath=str(out/'hwangnyong-history-center.blend'),compress=True)
before={}
for o in assets:
 before[o]=o.location.copy()
 o.location=(o.location+Vector((X,Y,datum)))*.001;o.scale*=.001;o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'hwangnyong-history-center.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for o,pos in before.items():
 o.select_set(False);o.location=pos;o.scale*=1000.
if args.render:
 for suffix,eye,at,lens in [('overview',(95,-93,31),(-1,2.5,7.4),51),('front',(15,-33,4.9),(10,-4,4.1),49)]:
  frame(eye,at,lens);scene.render.filepath=str(out/('hwangnyong-history-center-'+suffix+'.jpg'));bpy.ops.render.render(write_still=True)
