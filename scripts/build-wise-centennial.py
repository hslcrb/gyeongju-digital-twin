from pathlib import Path
from mathutils import Vector
from math import *
from random import Random
import bpy,sys,json,os
args=sys.argv[sys.argv.index('--')+1:];src,out=map(Path,args[:2]);out.mkdir(parents=True,exist_ok=True)
D=json.loads(src.read_text());A=D['anchor'];Z=D['Z'];YAW=D['yaw'];C0,S0=cos(YAW),sin(YAW);R=Random(8234)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def coll(n):
 g=bpy.data.collections.new(n);scene.collection.children.link(g);return g
unit=coll('01 · 동국대 WISE 100주년기념관 외관');front=coll('02 · 석재와 청색 그리드');ground=coll('03 · 최소 지역 DSM 접지');ctx=coll('04 · 기존 경주 지면 · 렌더 대조만');rig=coll('05 · 실제 Cycles 사진 각도')
def mat(n,rgb,rough=.84,metal=0,bump=None):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*rgb,1); node=m.node_tree.nodes.get('Principled BSDF');node.inputs['Base Color'].default_value=(*rgb,1);node.inputs['Roughness'].default_value=rough;node.inputs['Metallic'].default_value=metal
 if bump:
  nt=m.node_tree;p=nt.nodes.new('ShaderNodeNewGeometry');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bump[0];n.inputs['Roughness'].default_value=.77;n.inputs['Detail'].default_value=4.0;nt.links.new(p.outputs['Position'],n.inputs[0]);b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump[1];b.inputs['Distance'].default_value=bump[2];nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],node.inputs['Normal'])
 return m
def mesh(n,V,F,m,g=unit,smooth=False):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);g.objects.link(o);me.materials.append(m)
 if smooth:
  for p in me.polygons:p.use_smooth=True
 return o
class Batch:
 def __init__(self):self.v=[];self.f=[]
 def add(self,v,f):
  n=len(self.v);self.v.extend(tuple(q) for q in v);self.f.extend(tuple(n+k for k in p) for p in f)
 def box(self,x0,x1,y0,y1,z0,z1):
  self.add([(x,y,z) for z in (z0,z1) for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def beam(self,P,Q,w,d):
  a,b=Vector(P),Vector(Q);uv=(b-a).normalized();r=uv.cross(Vector((0,1,0))).normalized()
  if r.length<.2:r=uv.cross(Vector((0,0,1))).normalized()
  u=uv.cross(r).normalized()
  self.add([q+w/2*i*r+d/2*j*u for q in (a,b) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def mesh(self,n,m,g=unit):return mesh(n,self.v,self.f,m,g) if self.f else None
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
p0=next(t for t in D['stage'] if t['kind']=='ground');v0=[Vector(v) for v in p0['v']];f0=p0['f']
g0=BVHTree.FromPolygons(v0,f0,all_triangles=True)
def existing(x,y):
 q,n,i,_=g0.ray_cast(Vector((x,y,230)),Vector((0,0,-1)))
 if q is None:raise RuntimeError((x,y))
 return q.z,i
def smooth(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
# The modified surface is a local blend only; the enclosing axis-aligned patch duplicates original grade elsewhere.
# Left and right photo terraces approach a low common architectural plinth; the verified campus loop stays untouched.
def correction(x,y,h):
 ax=max((x-40.3)/10.7,(-38.9-x)/12.6,0)
 ay=max((y-32.1)/16.0,(-5.0-y)/35.0,0)
 k=(1-smooth(ax))*(1-smooth(ay))
 # Center is the small portion of the existing plaza shown by the university's public front photograph.
 tilt=.055*x + .018*y
 return k*max(-3.3,min(3.3,3.60+tilt-h))
def grade(x,y):
 h,_=existing(x,y);return h+correction(x,y,h)
def colors_normals(x,y,i,z):
 pts=[v0[a] for a in f0[i]];ns=[Vector(p0['normals'][a]) for a in f0[i]];p=Vector((x,y,z))
 a,b,c=pts;den=(b.y-c.y)*(a.x-c.x)+(c.x-b.x)*(a.y-c.y)
 u=((b.y-c.y)*(p.x-c.x)+(c.x-b.x)*(p.y-c.y))/den
 v=((c.y-a.y)*(p.x-c.x)+(a.x-c.x)*(p.y-c.y))/den
 w=(u,v,1-u-v);cols=[p0['cols'][a] for a in f0[i]]
 color=tuple(sum(t*k[j] for t,k in zip(w,cols)) for j in range(3))
 normal=sum((n*t for n,t in zip(ns,w)),Vector()).normalized()
 return color,normal
# Mesh world-cut bounds [west,east] × [south,north] in metres relative to source anchor.
CUT=[-63.0,63.0,-50.0,60.0];NX,NY=76,72
lay=mat('WISE inset uses source DSM linear colors',(.26,.29,.17),.98)
nd=lay.node_tree.nodes.new('ShaderNodeVertexColor');nd.layer_name='COLOR_0';lay.node_tree.links.new(nd.outputs['Color'],lay.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
V=[];F=[];COL=[];NOR=[];samples=[];maximum=0;max_grade=0
for j in range(NY+1):
 north=CUT[2]+(CUT[3]-CUT[2])*j/NY
 for i in range(NX+1):
  east=CUT[0]+(CUT[1]-CUT[0])*i/NX
  x,y=C0*east+S0*north,-S0*east+C0*north
  h,fi=existing(x,y);delta=correction(x,y,h);z=h+delta
  maximum=max(maximum,abs(delta))
  V.append((x,y,z));col,n=colors_normals(x,y,fi,h);COL.append(col);NOR.append([n,min(1,abs(delta)/.52)])
  if ((i in (0,NX) and j%6==0) or (j in (0,NY) and i%7==0)): samples.append([x,y,h,*col,list(n)])
for j in range(NY):
 for i in range(NX):
  a=j*(NX+1)+i;F.extend([(a,a+1,a+NX+1),(a+NX+1,a+1,a+NX+2)])
for f in F:
 a,b,c=[Vector(V[j]) for j in f];n=(b-a).cross(c-a).normalized();max_grade=max(max_grade,hypot(n.x,n.y)/max(n.z,.0001))
o=mesh('WiseCentennial_ConditionalRegionalDSMInset',V,F,lay,ground,True)
col=o.data.color_attributes.new(name='COLOR_0',type='FLOAT_COLOR',domain='POINT')
for i,v in enumerate(COL):col.data[i].color=(*v,1)
normals=[]
for i in o.data.loops:
 n,t=NOR[i.vertex_index];normals.append(n.lerp(o.data.corner_normals[i.index].vector,t).normalized())
o.data.normals_split_custom_set(normals)
o['regional_dsm_reference']='gyeongju.glb / Copernicus DSM'
o['cut_only_when_model_verified']=True
gPatch=BVHTree.FromPolygons([Vector(q) for q in V],F,all_triangles=True)
def grade(x,y):
 q,_,_,_=gPatch.ray_cast(Vector((x,y,230)),Vector((0,0,-1)))
 return q.z if q else existing(x,y)[0]
print('WISE ground contour max intentional patch delta',maximum,'absolute rendered grade',max_grade,'boundary sample count',len(samples),flush=True)
# Public architecture; light granite mass, blue grid, side gable roofs and a brown crown.
stone0=mat('Shaded porcelain granite shading and joints',(.389,.385,.352),.82,0,(26,.16,.015))
grays=[mat('Pale split face masonry '+str(i),rgb,.86,0,(7.8,.32,.079)) for i,rgb in enumerate([(.55,.548,.503),(.624,.610,.555),(.593,.584,.549),(.65,.641,.594),(.578,.564,.513)])]
wall=mat('Uniform off-white limestone cladding',(.645,.631,.570),.77,0,(12,.19,.023))
brk=mat('Pale slate sill trims',(.434,.441,.401),.75,0,(21,.19,.023))
spandrel=mat('Charcoal sills',(.091,.123,.119),.78)
glass=[mat('Exterior opaque campus blue pane '+str(i),rgb,.28,.35) for i,rgb in enumerate([(.039,.155,.230),(.047,.224,.34),(.058,.267,.38),(.033,.109,.17),(.084,.315,.417)])]
frame=mat('Grey painted aluminum facade bars',(.275,.326,.330),.51,.32)
dark=mat('Roof fascia deep graphite',(.107,.112,.102),.78)
copper=mat('Soft charcoal brown tower crown',(.185,.147,.108),.77,0,(10,.13,.010))
roof=mat('Weathered dark blue-grey pitched roof',(.102,.144,.17),.79,.18,(19,.18,.017))
roof_seam=mat('Standing dark roof ridges',(.177,.219,.229),.62,.22)
gtint=mat('Blue glass-like canopy opaque outer pane',(.10,.303,.369),.41,.22)
rail=mat('Blue painted exterior frame',(.059,.114,.133),.76,.23)
top=mat('White approximated nameboard slate',(.69,.668,.597),.81)
foreground=mat('Existing context grass colour for studio only',(.232,.278,.195),.94,0,(4,.25,.07))
tile=mat('Pale weathered stone of public lower step',(.467,.464,.420),.90,0,(21,.19,.026))
renderRoad=mat('Baseline road reference for visual QC only',(.112,.116,.117),.92)
batch={}
def b(name,m,g=unit):
 if name not in batch:batch[name]=(Batch(),m,g)
 return batch[name][0]
foot=[]
def public_prism(label,x0,x1,y0,y1,ceiling,visible_floor):
 p=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
 ring=[]
 for i in range(4):
  a,c=p[i],p[(i+1)%4];n=ceil(dist(a,c)/.56)
  ring += [(a[0]+(c[0]-a[0])*k/n,a[1]+(c[1]-a[1])*k/n) for k in range(n)]
 N=len(ring);F=[(x,y,grade(x,y)-.155) for x,y in ring];foot.extend(F)
 V=F+[(x,y,min(visible_floor,grade(x,y)+1.11)) for x,y in ring]
 fs=[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(range(N,2*N))]
 b(label+'GroundPlinth',stone0,ground).add(V,fs)
 cx,cy=(x0+x1)/2,(y0+y1)/2
 core=[(cx+.998*(x-cx),cy+.998*(y-cy)) for x,y in ring]
 Vcore=[(x2,y2,min(visible_floor-.01,grade(x,y)+1.092)) for (x,y),(x2,y2) in zip(ring,core)]+[(x,y,ceiling) for x,y in core]
 b(label+'ClosedCore',wall).add(Vcore,fs)
# A lower granite skirt hides course-height changes without adding a fictitious exposed floor or internal model.
public_prism('WestWing',-39.35,-29.36,-3.35,32.81,23.08,5.98)
public_prism('EastWing',29.68,40.13,-2.45,32.87,23.08,6.02)
public_prism('MainLongFacade',-29.37,29.72,0,22.68,22.88,5.96)
public_prism('CentralGlassTower',-5.73,5.86,-1.96,9.15,29.56,5.55)
# Rear wing elevation receives only blank closure to the mapped roof bounds. No room or service feature is authored.
def roofForm(n,x0,x1,y0,y1,base,rise,across='x'):
 def P(s,t):
  x=x0+(x1-x0)*s;y=y0+(y1-y0)*t
  return (x,y,base+rise*(1-abs(2*(s if across=='x' else t)-1)))
 b(n+'GableVisibleRoof',roof).add([P(s,t) for s,t in [(0,0),(.5,0),(1,0),(0,1),(.5,1),(1,1)]] if across=='x' else [P(s,t) for s,t in [(0,0),(0,.5),(0,1),(1,0),(1,.5),(1,1)]],[(0,1,4,3),(1,2,5,4)] if across=='x' else [(0,3,4,1),(1,4,5,2)])
 for v in (0,1):
  if across=='x':
   p=[P(s,v) for s in [0,.5,1]]
   b(n+'StoneClosedPublicGable',wall).add(p,[(0,2,1)] if v==0 else [(0,1,2)])
  else:
   p=[P(v,t) for t in [0,.5,1]]
   b(n+'StoneClosedEndGable',wall).add(p,[(0,1,2)] if v==0 else [(0,2,1)])
  for a,c in zip(p,p[1:]):b(n+'SkirtTrimRoofEdge',dark).beam(a,c,.16,.19)
 K=ceil(((y1-y0) if across=='x' else (x1-x0))/.57)
 for i in range(K+1):
  u=i/K;p=[P(s,u) if across=='x' else P(u,s) for s in [0,.5,1]]
  for a,c in zip(p,p[1:]):b(n+'RaisedMetalRoofSeams',roof_seam).beam((a[0],a[1],a[2]+.042),(c[0],c[1],c[2]+.042),.04,.06)
roofForm('WestTerminal',-40.21,-28.87,-3.92,33.42,22.75,3.71)
roofForm('EastTerminal',29.15,40.95,-3.05,33.46,22.85,3.77)
roofForm('LongPublicWing',-29.3,29.72,-.49,23.31,22.28,2.06,'y')
b('TowerCrownBrownParapet',copper).box(-5.89,5.95,-2.12,9.30,27.75,31.93)
b('TowerCrownFineRoofLine',stone0).box(-6.17,6.17,-2.37,9.55,31.88,32.13)
# Window rows are patterned against the public photo; solid optical exterior, no transparent interior.
def window(x0,x1,y,z0,z1,k,wide=False):
 b('BlueOpaquePanes_'+str(k%len(glass)),glass[k%len(glass)],front).box(x0,x1,y-.045,y+.018,z0,z1)
 s=b('ExteriorFineSilverBars',frame,front)
 for x in [x0,x1] if not wide else [x0,(x0+x1)/2,x1]:s.box(x-.035,x+.033,y-.085,y-.023,z0,z1)
 for z in [z0,z1,(z0+z1)/2]:s.box(x0-.03,x1+.03,y-.084,y-.022,z-.035,z+.037)
 b('DarkShadowSills',spandrel,front).box(x0-.085,x1+.081,y-.095,y-.035,z0-.115,z0-.018)
# Long figure's continuous upper row and split wall bays underneath.
def wings(x0,x1):
 for k in range(12):
  x=x0+(x1-x0)*(k+.5)/12; g=(x1-x0)/12
  for j,(lo,hi,w) in enumerate([(7.12,10.00,.72),(11.32,13.95,.73),(15.23,17.55,.73),(19.29,21.57,.86)]):
   if j==0:
    lo=5.87;hi=9.45
   window(x-g*w/2,x+g*w/2,-.056,lo,hi,k+2*j)
  if k in (0,11):continue
  b('VerticalExteriorPaleWingPilasters',wall,front).box(x+g*.45,x+g*.51,-.037,.143,10.11,22.29)
 for z in [6.98,10.26,14.35,18.65,22.23]:
  b('HorizontalPaleCarvedSpandrelBand',brk,front).box(x0,x1,-.19,.095,z-.112,z+.140)
wings(-29.55,-5.82);wings(5.94,29.77)
# Fractured stone columns on the tall tower and terminal gables.
def stone_batches(tag,x0,x1,y,from_z,to_z,span=.78):
 N=ceil((to_z-from_z)/.51)
 for i in range(N):
  lo=from_z+i*(to_z-from_z)/N;h=(to_z-from_z)/N
  L0=x0+(.34 if i%2 else 0)
  for j in range(-1,ceil((x1-x0)/span)+1):
   a=max(x0,L0+j*span);c=min(x1,L0+(j+1)*span)
   if c-a>.065:
    k=R.randrange(len(grays));b(tag+'SplitAshlar_'+str(k),grays[k],front).box(a+.007,c-.008,y-.022-R.random()*.046,y+.018,lo+.009,lo+h-.011)
for x in (-5.88,4.06):
 stone_batches('TowerCorner',x,x+1.75,-2.05,5.69,27.89)
 b('TowerTopVisibleCap',wall,front).box(x-.18,x+1.91,-2.19,-1.79,27.75,28.09)
for x0,x1,y in [(-39.40,-29.26,-3.39),(29.63,40.15,-2.47)]:
 for x in (x0,x1-1.02):stone_batches('TerminalQuoins',x,x+1.03,y,5.97,22.72)
 c=(x1+x0)/2
 for k in (-1,0,1):
  x=c+k*1.34
  for j in range(5):
   lo=6.26
   z=lo+(20.0-lo)*j/4;window(x-.61,x+.61,y-.062,z,min(22.23,z+2.53),j+k+1)
 for z in (6.72,11.03,14.43,22.54):
  b('TerminalNarrowSilverSill',brk,front).box(x0,x1,y-.135,y+.028,z-.077,z+.080)
 # Round matte facade opening is opaque and decorative, not an interior vent.
 def ring(tx,y,z,r,w,style):
  V=[];n=22
  for i in range(n):
   t=i*tau/n
   for R0 in (r-w,r+w):V.append((tx+R0*cos(t),y,z+R0*sin(t)))
  b('GableCircularIvoryBorder',brk,front).add(V,[(2*i,2*i+1,2*((i+1)%n)+1,2*((i+1)%n)) for i in range(n)])
  pts=[(tx,y+.005,z)]+[(tx+(r-w+.007)*cos(i*tau/n),y+.005,z+(r-w+.007)*sin(i*tau/n)) for i in range(n)]
  b('GableOpaqueDarkCircle',dark,front).add(pts,[(0,i+1,1+(i+1)%n) for i in range(n)])
 ring(c,y-1.0,24.17,.42,.085,0)
# Tower has visibly stacked wide opaque panels with horizontal metallic lines.
for k in range(7):
 z=9.61+2.50*k
 for j in range(6):
  x=-4.08+j*1.342;window(x+.016,x+1.318,-2.092,z,z+2.41,j+2*k)
# Facade canopy and four visible opaque entry leaves.
for sign in (-1,1):
 for k in range(8):
  x=sign*(6.05+k*2.80);y=-2.44
  B=b('PaintedCyanLowerPublicHoodRibs',rail,front);B.beam((x,y,10.04),(x,0,10.34),.10,.138)
  for z in [6.33]:B.beam((x,y,z),(x,y,10.04),.096,.093)
b('MatteGlazedBlueCanopy',gtint,front).add([(-25.88,-2.49,10.05),(25.88,-2.49,10.05),(25.88,-.06,10.35),(-25.88,-.06,10.35)],[(0,1,2,3)])
b('CentralPublicEntranceStoneHood',brk,front).box(-4.80,4.84,-3.02,-1.86,8.93,9.61)
for i in range(4):
 x=-3.95+i*1.93;window(x,x+1.81,-2.19,4.67,8.89,i,True)
# A grounded, visibly short public-facing stone step. No route or campus-wide plaza authored.
stairs=[]
for j in range(6):
 y=-5.16+.51*j
 for i in range(22):
  x=-4.54+.408*i;z=grade(x+.20,y);H=z+.12+.215*j
  b('VisibleExteriorThresholdGraniteTreads',tile,ground).box(x+.004,x+.400,y,y+.548,z-.12,H)
  stairs.append([x+.204,y,z-.12])
# Official photos show a round crest on the tower; avoid inventing or reusing the emblem.
# A neutral circular medallion disc conveys documented shape without drawing official identity marks.
def disc(tag,xc,y,z,r,inner):
 P=[(xc,y,z)]+[(xc+r*cos(i*tau/30),y,z+r*sin(i*tau/30)) for i in range(30)]
 b(tag,inner,front).add(P,[(0,i+1,1+(i+1)%30) for i in range(30)])
disc('TowerPublicNeutralRoundMedallion',0,-2.153,30.02,1.30,roof_seam)
disc('TowerPublicNeutralRoundMedallionInner',0,-2.157,30.02,1.111,copper)
# Low exterior ashlar trim follows the rendered grade, without fake below-ground window rows.
for x0,x1,y in [(-39.25,-29.5,-3.42),(-29.36,-5.84,-.05),(5.95,29.65,-.05),(29.78,40.13,-2.52)]:
 for k in range(ceil((x1-x0)/.92)):
  a=x0+k*.92;c=min(x1,a+.90)
  z=grade((a+c)/2,y)
  for j in range(12):
   lo=max(z+.035,5.72-j*.44-.402);hi=5.72-j*.44
   if hi<lo+.02:continue
   g=(k+j)%5
   b('LowerExteriorRoughGraniteCourses_'+str(g),grays[g],front).box(a,c,y-.065,y+.015,lo,hi)
for n,(B,m,g) in batch.items():B.mesh('WiseCentennial_'+n,m,g)
for s in D['stage']:
 mesh('ExistingContext_'+s['name'],s['v'],s['f'],foreground if s['kind']=='ground' else renderRoad,ctx,True)
# Use the real looking local terrain inside the clip plane. Render-only baseline is cut geometrically for preview.
for ob in list(ctx.objects):
 if 'DSM' not in ob.name: continue
 # Camera background same original outside the patch; for the studio, exact patch supersedes original even where lowered.
 ob.hide_render=True
 XY=D['stage'][0];v=[Vector(p) for p in XY['v']];fc=XY['f']
 # Polygon split yields a hole for the local patch, avoiding artificial underlying DSM overlays.
 def carve(poly,axis,val,ge):
  out=[]
  for a,c in zip(poly,poly[1:]+poly[:1]):
   E,F=Vector((C0*a.x-S0*a.y,S0*a.x+C0*a.y)),Vector((C0*c.x-S0*c.y,S0*c.x+C0*c.y))
   e,f=E[axis],F[axis];ok=(e>=val)==ge;ok2=(f>=val)==ge
   if ok:out.append(a)
   if ok!=ok2:out.append(a.lerp(c,(val-e)/(f-e)))
  return out
 FB=Batch()
 for i in fc:
  pin=[v[j] for j in i];stack=[]
  for axis,val,ge in [(0,CUT[0],True),(0,CUT[1],False),(1,CUT[2],True),(1,CUT[3],False)]:
   stack.append(carve(pin,axis,val,not ge));pin=carve(pin,axis,val,ge)
  for p in stack:
   if len(p)>=3:FB.add(p,[tuple(range(len(p)))])
 ref=FB.mesh('ExactRegionalStudioContextOutsideInset',lay,ctx)
 Cref=ref.data.color_attributes.new(name='COLOR_0',type='FLOAT_COLOR',domain='POINT')
 for j,p in enumerate(FB.v):
  x,y,z=p
  try:d,i=existing(x,y)
  except RuntimeError:x,y=x*.999999,y*.999999;d,i=existing(x,y)
  c,_=colors_normals(x,y,i,d)
  Cref.data[j].color=(*c,1)
def newcam(n,p,t,lens):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=650
 return o
shots=[('facade',(1,-96,14.5),(0,5,16.5),36),('stone',(-27,-54,9.8),(-1.0,1.4,15.1),35)]
cams=[(n,newcam(n,p,t,l)) for n,p,t,l in shots]
sun=bpy.data.lights.new('Spring direct sun','SUN');o=bpy.data.objects.new(sun.name,sun);rig.objects.link(o);sun.energy=3.2;sun.angle=.19;o.rotation_euler=(.49,-.62,-.24)
scene.world=bpy.data.worlds.new('Sky');scene.world.use_nodes=True;h=scene.world.node_tree.nodes['Background'];h.inputs[0].default_value=(.63,.78,.987,1);h.inputs[1].default_value=.74
scene.render.engine='CYCLES';scene.cycles.samples=30;scene.cycles.use_denoising=False
scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'wise-centennial-exterior.blend').resolve()),compress=True)
for n,k in ([] if '--mesh-only' in args else cams):
 scene.camera=k;scene.render.filepath=str((out/f'wise-centennial-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
origin=bpy.data.objects.new('WiseCentennial_WorldOriginMetersToKilometers',None);unit.objects.link(origin)
origin.matrix_world=Matrix.Translation(Vector((A[0]/1000,A[1]/1000,Z/1000))) @ Matrix.Rotation(YAW,4,'Z') @ Matrix.Scale(.001,4)
for ob in [*scene.objects]:
 if ob.type=='MESH':
  m=ob.matrix_basis.copy();ob.parent=origin;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=m
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'wise-centennial-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'wise-centennial-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False, export_vertex_color="ACTIVE")
def W(x,y,z):return [(A[0]+C0*x-S0*y)/1000,(Z+z)/1000,-(A[1]+S0*x+C0*y)/1000]
region=[(A[0]+CUT[0])/1000,-(A[1]+CUT[3])/1000,(A[0]+CUT[1])/1000,-(A[1]+CUT[2])/1000]
json.dump(dict(name='동국대학교 WISE캠퍼스 100주년기념관 · 공개 외관',osmWay=D['osmWay'],anchorWgs84=D['facadeAnchorWgs84'],officialCampusMarker=D['officialCampusMarker'],anchorWorld=W(0,0,0),anchorMeters=[*A,Z],yaw=YAW,shots=[dict(id=n,camera=W(*p),target=W(*q)) for n,p,q,l in shots],foundationSamples=foot,transitionSamples=samples,stairsSamples=stairs,dsmCutIfMounted=region,baseDsm='gyeongju.glb',visualInsetMaxDeltaM=maximum,visualInsetMaxAbsoluteGrade=max_grade,existingOverlap=D['otherHits'],routeAdded=False,interiorAdded=False,surveyed=False),open(out/'wise-centennial-placement.json','w'),ensure_ascii=False,separators=(',',':'))
