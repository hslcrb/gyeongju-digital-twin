"""Present publicly photographed exteriors of Gyeongju's Choi House."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
p=argparse.ArgumentParser()
p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);repo=Path(__file__).resolve().parents[1];out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
ref=json.loads((repo/'data/gyochon-choi-exterior.json').read_text());context_data=json.loads((repo/'data/gyochon-choi-context.json').read_text())
X,Y=ref['projectedCenter'];theta=math.radians(ref['rotationDegrees']);cs,sn=math.cos(theta),math.sin(theta)
def xy(x,y):return X+cs*x-sn*y,Y+sn*x+cs*y
def height(x,y):
 a,b=xy(x,y)
 for P,Q,R in context_data['ground']:
  dx,dy=Q[0]-P[0],Q[1]-P[1];ex,ey=R[0]-P[0],R[1]-P[1];t=dx*ey-dy*ex
  if abs(t)<1.e-8: continue
  u=((a-P[0])*ey-(b-P[1])*ex)/t;v=(dx*(b-P[1])-dy*(a-P[0]))/t
  if min(u,v,1-u-v)>=-1.e-7:return P[2]+u*(Q[2]-P[2])+v*(R[2]-P[2])
 raise ValueError('Photographed geometry is outside the extracted urban DSM patch')
datum=height(0,0)
def hg(x,y):return height(x,y)-datum
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(1483493690)
palette={
 'old-pine':(.190,.081,.038,.88),'old-pine-hi':(.276,.123,.052,.83),'old-pine-dark':(.106,.052,.025,.93),
 'aged-plank':(.154,.098,.066,.86),'aged-plank-light':(.252,.157,.090,.92),'lacquer':(.085,.073,.046,.82),
 'clay':(.450,.376,.248,.94),'clay-dark':(.318,.254,.164,.94),'cream':(.587,.519,.356,.91),'screen':(.260,.182,.102,.89),
 'inner-shadow':(.063,.056,.038,.95),'tile':(.102,.120,.134,.73),'tile_b':(.080,.096,.110,.75),
 'tile_c':(.117,.129,.141,.79),'tile-edge':(.132,.146,.152,.80),'half-ceramic':(.277,.270,.223,.86),'soffit':(.197,.112,.060,.92),
 'stone-a':(.352,.335,.276,.96),'stone-b':(.413,.39,.322,.93),'stone-c':(.265,.273,.240,.95),'stone-joint':(.246,.223,.173,.95),
 'granite':(.409,.392,.333,.93),'sand':(.519,.436,.316,.98),'sand-dark':(.380,.33,.242,.97),'dry-grass':(.273,.303,.145,.96),
 'leaf-dark':(.073,.140,.033,.90),'leaf-mid':(.122,.226,.041,.89),'leaf-light':(.214,.309,.071,.89),'bark':(.204,.119,.071,.94),
 'gold':(.627,.452,.190,.69),'metal':(.160,.168,.154,.74),
}
mats={}
for k,c in palette.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c[:3],1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c[:3],1);bs.inputs['Roughness'].default_value=c[3]
 if k in ('old-pine','aged-plank','clay','clay-dark','cream','sand','stone-a','stone-b','stone-c','granite','dry-grass','bark','tile'):
  n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=12. if k in ('stone-a','stone-b','stone-c','sand') else 5.5;n.inputs['Detail'].default_value=3.1
  b=m.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.36;b.inputs['Distance'].default_value=.028 if k!='sand' else .017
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

def vec(p,z=0):return Vector((p[0],p[1],z))
Z=Vector((0,0,1))
def cube(g,m,x,y,z,w,d,h):
 P=[(x+a*w/2,y+b*d/2,z+c*h/2) for a,b,c in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):face(g,m,[P[i] for i in f])
def norm(pts):
 return list(pts) if sum(x*Y-X*y for (x,y),(X,Y) in zip(pts,pts[1:]+pts[:1]))>0 else list(reversed(pts))
def bound_shell(g,m,pts,hi):
 Q=norm(pts);face(g,m,[(*v,hi) for v in Q])
 for A,B in zip(Q,Q[1:]+Q[:1]):
  face(g,m,[(*A,hg(*A)-.14),(*B,hg(*B)-.14),(*B,hi),(*A,hi)])
def vertical(g,m,a,b,l,h,d=0):
 n=(b-a).normalized().cross(Z)*d
 face(g,m,[a+n+Z*l,b+n+Z*l,b+n+Z*h,a+n+Z*h])
def exterior(label,key,top,sill=0.49,features='house',base=0.):
 top+=base;sill+=base
 Q=norm(ref['buildings'][key]['localMeters'])
 bound_shell(label+'_MappedClosedEnvelope','clay-dark' if features=='gate' else 'inner-shadow',Q,top-.06)
 for i,(A,B) in enumerate(zip(Q,Q[1:]+Q[:1])):
  a,b=vec(A),vec(B);L=(b-a).length;direction=(b-a).normalized();N=direction.cross(Z)
  slots=max(1,round(L/(1.88 if features=='store' else 2.37)))
  stride=L/slots
  # Visible plinth cannot float over the exact urban terrain surface.
  for j in range(slots):
   p=a+direction*j*stride;q=p+direction*stride
   for m,s,t in (('stone-joint',.001,.15),('granite',.018,.30),('stone-a',.032,sill)):
    P=p+N*s;Q=q+N*s
    a0=hg(P.x,P.y)-.07 if m=='stone-joint' else max(sill-t-.16,hg(P.x,P.y)-.06)
    b0=hg(Q.x,Q.y)-.07 if m=='stone-joint' else max(sill-t-.16,hg(Q.x,Q.y)-.06)
    h=sill if m=='stone-a' else sill-.19
    face(label+'_StoneBase',m,[P+Z*a0,Q+Z*b0,Q+Z*h,P+Z*h])
   if features=='gate':continue
   for e in (0,1):
    K=(p if e==0 else q)+N*.12
    prism(label+'_TimberColumns','old-pine-hi' if j%5==1 else 'old-pine',K+Z*(sill-.04),K+Z*(top+.07),.19,.206)
   T=p+direction*.117;U=q-direction*.117
   if (U-T).length<.2:continue
   if features=='store':
    vertical(label+'_VisibleBoardShutters','aged-plank',T,U,sill,top-.62,.025)
    vertical(label+'_VisibleJoistInfill','clay',T,U,top-.57,top-.12,.021)
    for k in range(1,10):
     r=T.lerp(U,k/10)+N*.057;prism(label+'_VisibleJoistInfill','old-pine-dark',r+Z*(sill+.015),r+Z*(top-.58),.033,.052)
    for z in (sill+.232,(top+sill)/2,top-.62):
     prism(label+'_VisibleJoistInfill','old-pine',T+N*.064+Z*z,U+N*.064+Z*z,.118,.074)
   else:
    # Door-sized closed or dark exterior infill; no interiors or corridor.
    panel=('aged-plank-light' if (j+i)%2 else 'aged-plank')
    vertical(label+'_ClosedExteriorPanels',panel,T,U,sill,top-.15,.043)
    for o in (.09,.28,.53,.77,.92):
     K=T.lerp(U,o)+N*.081;prism(label+'_ExteriorLattice','old-pine',K+Z*(sill+.24),K+Z*(top-.30),.079,.057)
    for h in (sill+.215,sill+.63,sill+1.07,top-.35):
     if h<top-.26:prism(label+'_ExteriorLattice','old-pine-hi',T+N*.099+Z*h,U+N*.099+Z*h,.05,.046)
   prism(label+'_VisibleEaveBeam','old-pine',p+N*.11+Z*(top-.043),q+N*.11+Z*(top-.043),.203,.215)

def roof(label,cx,cy,w,d,eave,peak,ridge,orient='X',turn=0.,corner=.34,base=0.):
 eave+=base;peak+=base
 # Swept tiling with modelled visible tile ribs and upturned corners.
 r=math.radians(turn);U,V=math.cos(r),math.sin(r)
 def loc(x,y):return Vector((cx+x*U-y*V,cy+x*V+y*U,0))
 corners=[loc(-w/2,-d/2),loc(w/2,-d/2),loc(w/2,d/2),loc(-w/2,d/2)]
 ridgeA,ridgeB=(loc(-ridge/2,0),loc(ridge/2,0)) if orient=='X' else (loc(0,-ridge/2),loc(0,ridge/2))
 target=[ridgeA if (i in (0,3) if orient=='X' else i in (0,1)) else ridgeB for i in range(4)]
 def f(i,t,u,add=0.):
  j=(i+1)%4
  e=corners[i].lerp(corners[j],t);g=target[i].lerp(target[j],t)
  z=eave+(peak-eave)*u**1.64+corner*abs(2*t-1)**3.05*(1-u)**2.45
  return e.lerp(g,u)+Z*(z+add)
 for i in range(4):
  j=(i+1)%4;L=(corners[i]-corners[j]).length
  n=max(10,round(L/.25));gabled=(target[i]-target[j]).length<.00001
  for k in range(n):
   t,u=k/n,(k+1)/n
   for row in range(8):
    r1,r2=row/8,(row+1)/8
    A,B=f(i,t,r1),f(i,u,r1);C,D=f(i,u,r2),f(i,t,r2)
    face(label+'_TileSkin',['tile','tile_b','tile_c'][0 if k%6 else 1+(row%2)],[A,B,C] if gabled and row==7 else [A,B,C,D])
   A,B=f(i,t,0),f(i,u,0)
   prism(label+'_VisibleEaves','soffit',A-Z*.113,B-Z*.113,.175,.166)
   if k%2==0:
    taper(label+'_VisibleRafters','old-pine-hi',A-Z*.205,f(i,t,.115)-Z*.265,.072,.079,6)
   flow=[f(i,t,n/7,.033) for n in range(8)]
   for r,(a,b) in enumerate(zip(flow,flow[1:])):
    cross=(b-a).normalized().cross(Z).normalized()
    radius=.078*(1-r*(.066 if gabled else .027))
    for j in range(3):
     r0,r1=j*math.pi/3,(j+1)*math.pi/3
     P=cross*math.cos(r0)+Z*math.sin(r0);Q=cross*math.cos(r1)+Z*math.sin(r1)
     face(label+'_Individual_Ceramic_Ribs','tile_b' if k%9==0 else 'tile',[a+P*radius,b+P*radius,b+Q*radius,a+Q*radius])
   taper(label+'_HandmadeRoundEndTiles','half-ceramic',f(i,t,.017,.026),A+Z*.026,.076,.081,7)
  prev=f(i,0,0,.139)
  for k in range(1,14):
   nxt=f(i,0,k/13,.139)
   taper(label+'_RoofHipRidge','tile-edge',prev,nxt,.11,.091,8);prev=nxt
  A=f(i,0,.045,.12);B=f(i,0,0,.12)
  taper(label+'_UpturnedCornerTips','tile-edge',A,B+Z*.15,.116,.082,8)
  if gabled and ridge>3:
   mid=f(i,.5,.61,-.16)
   a=f(i,.24,.28,-.18);b=f(i,.76,.28,-.18)
   face(label+'_BoardedGableAccent','old-pine-dark',[a,b,mid])
 for l,R in ((.12,.15),(.267,.103)):
  taper(label+'_RidgeCrown','tile-edge',ridgeA+Z*(peak+l),ridgeB+Z*(peak+l),R,R,9)
 for p,q in ((ridgeA,ridgeB),(ridgeB,ridgeA)):
  outward=(p-q).normalized();a=p+Z*(peak+.224)
  b=a+outward*.34+Z*.22;c=a+outward*.29+Z*.39
  taper(label+'_RidgeCrown','tile-edge',a,b,.126,.068,8);taper(label+'_RidgeCrown','tile-edge',b,c,.074,.025,8)
exterior('01_Sarangchae','sarangchae',2.75,.57,'house',.42)
exterior('02_WestVisibleWing','west-facing-wing',2.57,.43,'store',-.17)
exterior('03_EastVisibleStorehouse','east-storehouse',2.55,.37,'store',.56)
exterior('04_SoseulGatePublicBank','public-gate-bank',2.06,.26,'gate',-.46)
# The photographed compound is interpreted as the group of externally
# visible roofs only. Historic or neighbouring private wings omitted.
roof('10_Sarangchae_MainLeftRoof',-7.75,14.05,15.9,9.75,2.72,4.98,10.1,'X',.06,.36,base=0.42)
roof('11_Sarangchae_LongLowerLink',11.3,15.06,22.01,7.62,2.64,4.32,20.25,'X',-.08,.272,base=0.42)
roof('12_Sarangchae_PublicProjection',-.026,10.18,9.28,12.79,2.78,5.16,10.09,'Y',.05,.38,base=0.42)
roof('13_WestWing_PublicSilhouette',-16.82,5.35,7.09,18.65,2.57,4.66,15.72,'Y',-.6,.274,base=-0.17)
roof('14_WestWing_ShortRoof',-19.28,-2.36,6.95,6.68,2.32,3.83,4.84,'Y',.14,.28,base=-0.17)
roof('15_EastStorehouse_PublicRoof',20.18,-1.99,9.46,16.6,2.51,5.00,14.73,'Y',-4.55,.31,base=0.56)
roof('16_GateLowRoofWest',-13.12,-6.99,4.63,7.01,2.08,3.56,3.27,'Y',-.14,.29,base=-0.46)
roof('17_GateRaisedCentralRoof',-9.67,-7.10,5.84,7.64,2.68,4.55,4.3,'X',.07,.35,base=-0.46)
roof('18_GateLowRoofEast',-2.18,-6.95,13.55,7.09,2.06,3.80,11.36,'X',.03,.29,base=-0.46)
# Board infill, clay and posts visible only from the exterior public face.
for side in (-1,1):
 y=-10.205 if side==-1 else -3.786
 for a,b in [(-14.81,-11.87),(-7.47,4.03)]:
  cube('20_VisibleGateClayInfill','clay',(a+b)/2,y,.64,b-a,.103,1.78)
  for h in (-.16,.81,1.49):
   cube('20_VisibleGateTimberFrame','old-pine-dark',(a+b)/2,y+side*.065,h,b-a,.097,.115)
  for x in (a,(a+b)/2,b):
   cube('20_VisibleGateTimberFrame','old-pine',x,y+side*.063,.66,.121,.11,1.88)
 for x in (-11.69,-7.61):
  cube('20_VisibleGateWoodenPosts','old-pine',x,y+side*.119,.85,.205,.19,2.42)
 for j in range(16):
  x=-11.53+(j+.5)*.237
  cube('21_GateClosedOpaqueWoodBoards','aged-plank' if j%3 else 'aged-plank-light',x,y-side*.047,.76,.234,.076,2.08)
 for h in (.10,.68,1.46):
  cube('21_GateClosedOpaqueWoodBoards','old-pine',-9.64,y+side*.015,h,3.86,.106,.074)
 cube('21_GateClosedOpaqueWoodBoards','old-pine-dark',-9.65,y+side*.007,2.03,4.41,.18,.21)
# Main publicly viewable south facade plinth steps; don't model private
# circulation, mechanisms or permit physical entry through closed doors.
for j in range(3):
 z=.401+j*.154
 for x,w in ((-8.93,2.97),(1.74,2.29)):
  y=3.99+j*.25 if x>0 else 9.44+j*.27
  cube('22_ExteriorStoneBaseSteps','granite',x,y,z,w,.98-.19*j,.184)
# Weathered stone base bands shown in the published main hall photographs.
def stone(g,mat,x,y,z,rx,ry,rz,n=7):
 rings=[]
 for dz,s in ((-.4,.73),(-.08,1),(.36,.73)):
  rings.append([(x+math.cos(j*math.tau/n)*rx*s*rng.uniform(.87,1.11),
                 y+math.sin(j*math.tau/n)*ry*s*rng.uniform(.87,1.11),
                 z+rz*(dz+rng.uniform(-.064,.062))) for j in range(n)])
 for a,b in zip(rings,rings[1:]):
  for i in range(n):
   j=(i+1)%n;face(g,mat,[a[i],a[j],b[j],b[i]])
 face(g,mat,rings[-1])
# Small shown front wall segment, not a full compound perimeter.
for j in range(17):
 x=4.29+(j+.5)*.35;y=-10.03+.018*j;z0=hg(x,y)
 for k in range(4):
  stone('23_PhotographedShortStoneWall',rng.choice(['stone-a','stone-b','stone-c']),x+(.08 if k%2 else -.065),y,z0+.16+k*.24,.24,.195,.31)
 for s in range(2):
  RX=x-.076 if s==0 else x+.077
  taper('23_PhotographedShortStoneWallTileCap','tile_b',(RX,y-.28,z0+1.000),(RX,y+.28,z0+1.000),.099,.10,8)
# A compact bed and trees are motifs on the confirmed open square, not
# measurements of plant positions or of a modern full-property garden.
from mathutils.geometry import tessellate_polygon
def spot(g,m,coords,z):
 pts=[Vector((x,y,z(x,y))) for x,y in norm(coords)]
 for tris in tessellate_polygon([pts]):face(g,m,[pts[i] for i in tris] if all(isinstance(x,int) for x in tris) else tris)
def sand(x,y):return hg(x,y)+.065
def local(x,y,z):
 x,y=x-X,y-Y
 return Vector((x*cs+y*sn,-x*sn+y*cs,z-datum))
def cross(a,b,c):return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
def cut(subject,A,B):
 clipped=[]
 for p,q in zip(subject,subject[1:]+subject[:1]):
  u,v=cross(A,B,p),cross(A,B,q)
  if u>=-1.e-9:clipped.append(p)
  if (u>=0)!=(v>=0) and abs(u-v)>1.e-10:clipped.append(p.lerp(q,u/(u-v)))
 return clipped
# Each sand triangle is clipped exactly to one actual city terrain triangle.
# This keeps a 6.5cm render separation across terrain diagonals, instead of
# allowing a long artist-generated triangle to cross the DSM mesh.
courtpoly=[Vector((x,y,0)) for x,y in norm(ref['publicForecourtLocalRing'])]
for raw in tessellate_polygon([courtpoly]):
 subject=[courtpoly[i] for i in raw] if all(isinstance(x,int) for x in raw) else list(raw)
 if cross(*subject)<0:subject.reverse()
 for rawTerrain in context_data['ground']:
  border=[local(*v) for v in rawTerrain]
  if cross(*border)<0:border.reverse()
  visible=subject
  for A,B in zip(border,border[1:]+border[:1]):
   if len(visible)<3:break
   visible=cut(visible,A,B)
  if len(visible)>=3:
   for i in range(1,len(visible)-1):
    q=[visible[0],visible[i],visible[i+1]]
    if abs(cross(*q))>.000003:
     face('24_PublicForecourt_Draped_Sand','sand',[(v.x,v.y,sand(v.x,v.y)) for v in q])
bed=[(-7.47,-1.04),(-1.74,-.86),(-1.66,2.54),(-7.39,2.53)]
spot('25_PhotographedLowPlanter','sand-dark',bed,lambda x,y:sand(x,y)+.30)
for a,b in zip(bed,bed[1:]+bed[:1]):
 A,B=Vector(a),Vector(b)
 n=max(3,round((B-A).length/.58))
 for z in range(n):
  x,y=A.lerp(B,(z+.5)/n)
  for k in range(2):
   stone('25_PhotographedLowPlanter',rng.choice(['stone-a','stone-b','stone-c']),x,y,sand(x,y)+.08+.17*k,.32,.27,.20)
# Crown details are representative: real branch tips and separated leaves.
def tree(i,x,y,H,R):
 G=f'26_PublicYardTree{i:02}';O=Vector((x,y,sand(x,y)+.29));P=O+Vector((-.16,.074,H*.44));Q=O+Vector((.12,-.12,H*.88))
 taper(G+'_Trunk','bark',O,P,R*.151,R*.077,9);taper(G+'_Trunk','bark',P,Q,R*.077,R*.025,8)
 for j in range(11):
  th=j*2.39996+i*.7;d=Vector((math.cos(th),math.sin(th),0));s=P.lerp(Q,.08+j*.076);r=R*(.9-.028*j)*rng.uniform(.8,1.21)
  a=s+d*(r*.67)+Z*.57;b=s+d*r+Z*(.60+j*.022)
  taper(G+'_Branch','bark',s,a,R*.045,R*.023,6);taper(G+'_Branch','bark',a,b,R*.022,.008,6)
  for k in range(3):
   f=a.lerp(b,k*.39);e=f+d*.21+Vector((rng.uniform(-.48,.48),rng.uniform(-.41,.41),rng.uniform(.10,.49)))
   taper(G+'_Branch','bark',f,e,.018,.005,5)
   for l in range(29):
    t=f.lerp(e,rng.uniform(.28,1.49))+Vector((rng.gauss(0,R*.14),rng.gauss(0,R*.14),rng.gauss(0,R*.10)))
    u=Vector((math.cos(l),math.sin(l),rng.uniform(-.68,.68))).normalized()*rng.uniform(.05,.15)
    v=u.cross(Z).normalized()*u.length*.44
    face(G+'_VisibleLeaves',rng.choice(['leaf-dark','leaf-mid','leaf-light']),[t-u,t-v,t+u,t+v])
tree(0,-6.30,1.39,2.75,1.33);tree(1,-3.05,1.10,3.91,1.60)
for i,(x,y) in enumerate(((-4.8,-.25),(-6.52,-.04),(-2.2,.18)),2):tree(i,x,y,.84,.49)

# In named municipal images the main closed facade has small boards;
# don't invent a lettering transcription or turn them into the place UI.
for x,w in ((-9.0,1.46),(-6.15,1.16)):
 cube('27_VisibleHangingBoards','lacquer',x,9.741,2.78,w,.058,.216)
def groups(name):c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
main=groups('최부자댁 | 공개 지붕과 외장')
court=groups('확인된 공개 정면 마당')
setup=groups('Cycles 연출용 | 웹에는 미포함')
assets=[]
M={}
for (g,m),f in buf.items():M.setdefault(g,[]).append((m,f))
for g,ff in M.items():
 v=[];f=[];mi=[]
 for j,(m,(V,F)) in enumerate(ff):
  n=len(v);v.extend(V);f.extend(tuple(k+n for k in o) for o in F);mi.extend([j]*len(F))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(v,[],f);mesh.update()
 for m,_ in ff:mesh.materials.append(mats[m])
 for p,j in zip(mesh.polygons,mi):p.material_index=j
 o=bpy.data.objects.new(g,mesh);(court if g[:2] in ('24','25','26') else main).objects.link(o);assets.append(o)
# Standalone Cycles ground: these are actual city triangles clipped to a
# small domain. No invented neighbouring buildings or modeled private layout.
vs=[];fs=[]
for a,b,c in context_data['ground']:
 q=[]
 for u,v,w in (a,b,c):
  x,y=u-X,v-Y;q.append((x*cs+y*sn,-x*sn+y*cs,w-datum-.018))
 if sum(s.x*t.y-t.x*s.y for s,t in zip(list(map(Vector,q)),list(map(Vector,q[1:]+q[:1]))))<0:q.reverse()
 j=len(vs);vs.extend(q);fs.append([j,j+1,j+2])
mesh=bpy.data.meshes.new('Real city context preview mesh');mesh.from_pydata(vs,[],fs);mesh.materials.append(mats['dry-grass'])
ground=bpy.data.objects.new('Preview only actual urban terrain',mesh);setup.objects.link(ground)
base=bpy.data.meshes.new('Distant studio ground only');base.from_pydata([(-270,-270,-2.7),(270,-270,-2.7),(270,270,-2.7),(-270,270,-2.7)],[],[(0,1,2,3)]);base.materials.append(mats['dry-grass'])
o=bpy.data.objects.new('Preview-only distant catch surface',base);setup.objects.link(o)
cam=bpy.data.objects.new('Selected public facade view',bpy.data.cameras.new('Natural viewpoint'));setup.objects.link(cam);scene.camera=cam
def frame(p,t,lens):
 cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
def light(name,type,location,strength,target=(0,0,0)):
 L=bpy.data.lights.new(name,type);o=bpy.data.objects.new(name,L);setup.objects.link(o);o.location=location;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();L.energy=strength;return L
sun=light('Public square sunlight','SUN',(17,-32,42),2.4);sun.angle=.061;sun.color=(1,.915,.803)
world=bpy.data.worlds.new('Regional Sky');scene.world=world;world.use_nodes=True
n=world.node_tree;sky=n.nodes.new('ShaderNodeTexSky');sky.sky_type='HOSEK_WILKIE';sky.turbidity=2.7;sky.sun_direction=Vector((.32,-.53,.78));bg=n.nodes.get('Background');bg.inputs[1].default_value=.60;n.links.new(sky.outputs[0],bg.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=25;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1440;scene.render.resolution_y=940;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.58
frame((51,-61,38),(1,4,1.8),53)
scene['coordinate_origin_world_metres']=[X,Y,datum];scene['bearing_degrees_world_east_north']=ref['rotationDegrees']
scene['source_scope']='Public-facing heritage roofs, tiles, short stone wall and open forecourt only'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyochon-choi-exterior.blend'),compress=True)
transforms={}
for o in assets:
 transforms[o]=o.location.copy(),o.rotation_euler.copy(),o.scale.copy()
 x,y=xy(o.location.x,o.location.y)
 o.location=(x*.001,y*.001,(datum+o.location.z)*.001)
 o.rotation_euler.z+=theta
 o.scale*=.001;o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyochon-choi-exterior.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for o,(a,b,c) in transforms.items():o.select_set(False);o.location=a;o.rotation_euler=b;o.scale=c
if args.render:
 for name,eye,target,lens in [('compound',(51,-61,38),(1,4,1.8),53),('yard',(10,-1.9,3.25),(-5.5,11.8,2.5),34)]:
  frame(eye,target,lens);scene.render.filepath=str(out/f'gyochon-choi-exterior-{name}.jpg');bpy.ops.render.render(write_still=True)
