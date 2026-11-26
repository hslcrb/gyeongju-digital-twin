"""Hyangdan public-facing raised gate bay from exterior photos, verified roof vicinity."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/hyangdan-gate.json').read_text());context=json.loads((R/'data/hyangdan-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(787561507)
center_x,center_y=ref['projectedCenter'];theta=math.radians(ref['orientationDegrees']);U,V=math.cos(theta),math.sin(theta)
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
 'granite':(.361,.326,.264,.95),'granite-light':(.487,.435,.348,.93),'granite-grey':(.305,.301,.263,.96),'stone-joint':(.247,.229,.184,.98),
 'wood-oak':(.211,.152,.105,.93),'wood-aged':(.251,.184,.120,.93),'wood-dark':(.128,.092,.061,.95),'wood-end':(.302,.222,.141,.96),
 'door-dark':(.151,.119,.085,.94),'door-mid':(.200,.161,.118,.94),'door-lighter':(.221,.179,.131,.95),
 'charcoal':(.066,.078,.079,.91),'tile-base':(.093,.108,.112,.90),'tile-shadow':(.073,.089,.095,.90),
 'tile-highlight':(.132,.146,.146,.88),'tile-tip':(.207,.222,.220,.91),
 'ground':(.133,.171,.080,.96)
}
mats={}
for n,(*c,r) in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if n.startswith(('granite','wood-','door-','tile-base')):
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
P=ccw(ring(ref['footprint']))
levels=[height(p.x,p.y) for p in P]
zz=max(levels)+.125
# The only grade adjustment is rear depth of the existing gate's stone
# footing. This has no additional paving, public stairs or boundary walls.
for i,(A,B) in enumerate(zip(P,P[1:]+P[:1])):
 n=nrm(A,B);u=(B-A).normalized()
 face('00_Small_DSM_Shaped_Stone_Footing','stone-joint',[A+Z*(height(A.x,A.y)-.055),B+Z*(height(B.x,B.y)-.055),B+Z*(zz-.022),A+Z*(zz-.022)])
 quad('00_Small_DSM_Shaped_Stone_Footing','granite-light',A,B,zz-.09,zz+.024,.014)
 for j in range(8):
  z=zz-.094-j*.217;N=round((B-A).length/.347)
  for k in range(N+1):
   t0=max(0.,(k-.4*(j%2))/N);t1=min(1.,(k+.938-.4*(j%2))/N)
   if t1<t0+.008:continue
   a,b=A.lerp(B,t0),A.lerp(B,t1);h=max(min(height(a.x,a.y),height(b.x,b.y))+.012,z-.204)
   if h>z-.019:continue
   d=.013+((j*k+k+i)%5)*.003;a+=n*d;b+=n*d;q=.033
   face('00_Small_DSM_Shaped_Stone_Footing',['granite','granite-grey','granite-light'][(2+i*7+k*9+j*13)%4%3],
        [a+u*q+Z*h,b-u*q+Z*h,b+Z*(h+.041),b-u*q+Z*(z-.012),a+u*q+Z*z,a+Z*(z-.041)])
polyfloor('00_Small_DSM_Shaped_Stone_Footing','granite',P,zz+.022)
front=-1.15;back=1.10
eave=zz+3.17;ridge=zz+3.875
for j,x in enumerate((-1.22,1.22)):
 for v in (front,back):
  rr('01_Visible_Stone_Pad_and_Round_Timber_Posts','granite-grey',(x,v,zz-.006),(x,v,zz+.153),.188,.157,10)
  rr('01_Visible_Stone_Pad_and_Round_Timber_Posts','wood-oak' if j%2 else 'wood-aged',(x,v,zz+.148),(x,v,zz+2.968),.139,.116,14)
  for k in range(4):
   width=.213+k*.045;lo=eave-.53+k*.108
   box('02_Weathered_Visible_Eave_Brackets',['wood-aged','wood-dark','wood-end','wood-oak'][k],x-width*.5,v-width*.54,lo,x+width*.5,v+width*.52,lo+.095)
for v in (front,back):
 for z,ywidth,zheight,m in [(eave-.69,.191,.133,'wood-dark'),(eave-.34,.225,.205,'wood-aged'),(eave-.092,.271,.144,'wood-oak')]:
  box('03_Exterior_Tie_Beams',m,-1.55,v-ywidth/2,z-zheight/2,1.55,v+ywidth/2,z+zheight/2)
for x in (-1.22,1.22):
 for z,w,d,m in [(eave-.34,.21,.22,'wood-dark'),(eave-.097,.24,.13,'wood-aged')]:
  box('03_Exterior_Tie_Beams',m,x-w/2,-1.61,z-d/2,x+w/2,1.61,z+d/2)
# Opaque, straight dark timber facing: no movable hinge, interior, secured
# features, access points, plaque or entrances are reconstructed.
y=-1.283
box('04_Closed_Public_Facing_Timber_Opaque','wood-dark',-1.072,y+.012,zz+.057,1.072,back+.083,zz+2.771)
for i in range(24):
 x=-1.064+i*2.128/24;w=2.128/24
 m=['door-mid','door-lighter','door-mid','door-dark'][(i*11+i//3)%4]
 box('05_Exterior_Weathered_Vertical_Boards',m,x+.003,y-.012-(i%4)*.001,zz+.067,x+w-.002,y+.028,zz+2.29+(i%3)*.007)
for x in (-1.07,.004,1.066):
 box('06_Exterior_Door_Facing_Stiles','wood-dark',x-.027,y-.022,zz+.073,x+.027,y+.048,zz+2.324)
for k,(z,m) in enumerate(((zz+.069,'wood-oak'),(zz+2.31,'wood-dark'),(zz+2.60,'wood-aged'))):
 box('06_Exterior_Door_Facing_Stiles',m,-1.104,y-.041,z-.038,1.104,y+.084,z+.038)
# Upper narrow vertical lines seen from outside; backed with a solid shell,
# not translucent into the private structure behind.
for j in range(20):
 x=-1.055+j*.108
 box('07_Public_Visible_Transom_Wood_Lines','wood-aged' if j%5==0 else 'wood-dark',x-.013,y-.024,zz+2.339,x+.013,y+.048,zz+2.560)
def matte(g,a,y,r,d,eave,ridge,curve):
 def fn(x,sg,t):
  p=abs(x)/r
  return Vector((a+x,y+sg*d*(1-t),eave+(ridge-eave)*t**1.19+curve*p**5*(1-.35*t)))
 for sg in (-1,1):
  count=max(25,round(r*2/.152))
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
   rr(g+'_Rafters_and_Round_Caps','wood-dark',P-Z*.125,fn(x*.89,sg,.27)-Z*.318,.050,.073,7)
  for j in range(31):
   xl=-r+j*2*r/31;xr=xl+2*r/31
   A=fn(xl,sg,0);B=fn(xr,sg,0)
   prism(g+'_Edge_Ridges','charcoal',A-Z*.043,B-Z*.043,.145,.116)
   prism(g+'_Edge_Ridges','wood-dark',A-Z*.156,B-Z*.156,.119,.082)
  for side in (-1,1):
   for j in range(14):prism(g+'_Edge_Ridges','tile-shadow',fn(side*r,sg,j/14)+Z*.015,fn(side*r,sg,(j+1)/14)+Z*.015,.190,.165)
 for j in range(40):
  xl=-r+j*2*r/40;xr=xl+2*r/40
  A,B=fn(xl,1,1),fn(xr,1,1)
  for k in range(3):
   prism(g+'_Edge_Ridges','tile-shadow' if k<2 else 'tile-highlight',A+Z*(.051+k*.064),B+Z*(.051+k*.064),.170-k*.026,.104)
 return fn

rf=matte('08_Present_Raised_Tile_Roof',0,0,2.11,1.89,eave,ridge,.236)
# Recessed, documented traditional timber gable faces, not transparent into
# the structure. No reconstruction of the side or rear part of the complex.
for sg in (-1,1):
 X=sg*1.229
 for j in range(16):
  y0=-1.25+j*2.5/16;y1=y0+2.5/16
  zs=lambda y:rf(X,1 if y>=0 else -1,1-abs(y)/1.89).z-.115
  v=[(X,y0+.003,eave-.185),(X,y1-.003,eave-.185),(X,y1-.003,zs(y1)),(X,y0+.003,zs(y0))]
  face('09_Recessed_Exterior_Timber_Gables',['wood-oak','wood-aged','wood-dark'][(j*13+sg)%3],v if sg>0 else v[::-1])

def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
assetColl=coll('향단 | 외부에서 보이는 높은 한 칸')
studio=coll('외관 검수 Cycles · 미리보기 지형')
assets=[];GG={}
for (g,m),part in buf.items():GG.setdefault(g,[]).append((m,part))
for g,parts in GG.items():
 vs=[];fs=[];mi=[]
 for i,(m,(v,f)) in enumerate(parts):
  k=len(vs);vs.extend(v);fs.extend(tuple(k+j for j in a) for a in f);mi.extend([i]*len(f))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 if mesh.validate():print('Minor mesh repair',g)
 for m,_ in parts:mesh.materials.append(mats[m])
 for f,i in zip(mesh.polygons,mi):f.material_index=i
 o=bpy.data.objects.new(g,mesh);assetColl.objects.link(o);assets.append(o)
vs=[];fs=[];uniq={}
for t in terrain:
 I=[]
 for p in t:
  k=tuple(round(n,5) for n in (p.x,p.y,p.z-.016))
  if k not in uniq:uniq[k]=len(vs);vs.append(k)
  I.append(uniq[k])
 fs.append(tuple(I))
mesh=bpy.data.meshes.new('Native preview relaxed DSM normals');mesh.from_pydata(vs,[],fs);mesh.materials.append(mats['ground'])
for f in mesh.polygons:f.use_smooth=True
o=bpy.data.objects.new('Preview only actual regional interpolation',mesh);studio.objects.link(o)
cam=bpy.data.objects.new('Two public exterior perspectives',bpy.data.cameras.new('Photographic lens'));studio.objects.link(cam);scene.camera=cam
def view(eye,at,lens):
 cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=2600
def light(name,tp,loc,power,color,at):
 l=bpy.data.lights.new(name,tp);o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();l.energy=power;l.color=color;return l
l=light('Soft slightly golden side sunlight','SUN',(-31,-13,38),2.2,(1.,.916,.818),(0,0,3));l.angle=.106
l=light('Sky reflection from valley','SUN',(22,-35,17),.62,(.72,.82,1.),(0,0,2));l.angle=.28
l=light('Sunrise bounce near right face','SUN',(26,13,21),1.35,(1.,.95,.82),(0,0,2));l.angle=.31
w=bpy.data.worlds.new('Open native valley sky');w.use_nodes=True;scene.world=w
nt=w.node_tree;b=nt.nodes.get('Background');s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='HOSEK_WILKIE';s.turbidity=2.6;s.sun_direction=Vector((-.41,-.51,.75));b.inputs[1].default_value=.56;nt.links.new(s.outputs[0],b.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=22;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1580;scene.render.resolution_y=950;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.71
views=[('front',(-3.6,-11.8,3.7),(0,0,zz+1.51),38),('tiles',(6.2,-7.65,5.45),(0,-.12,zz+2.16),35)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[center_x,center_y,datum];scene['world_rotation_degrees']=ref['orientationDegrees']
scene['scope']='One outward-facing closed tall bay of modern exterior gate. No private space, paths, stairs or adjoining building.'
(out/'grade.json').write_text(json.dumps({'centre':datum,'footing':datum+zz,'corners':[datum+c for c in levels]},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'hyangdan-gate.blend'),compress=True)
for o in assets:o.location=(center_x*.001,center_y*.001,datum*.001);o.rotation_euler.z=theta;o.scale=(.001,.001,.001);o.select_set(True)
# glTF cannot translate Blender's procedural stone albedo. Export the same
# calibrated base palette, then restore node links for native Cycles.
rewire=[]
for m in mats.values():
 nt=m.node_tree
 bs=nt.nodes.get('Principled BSDF')
 for link in list(bs.inputs['Base Color'].links):
  rewire.append((nt,link.from_socket,link.to_socket));nt.links.remove(link)
bpy.ops.export_scene.gltf(filepath=str(out/'hyangdan-gate.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for nt,u,v in rewire:nt.links.new(u,v)
for o in assets:o.location=(0,0,0);o.rotation_euler.z=0;o.scale=(1,1,1);o.select_set(False)
print('GROUND',datum,zz,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens)
  if name=='tiles':scene.render.resolution_x=1060;scene.render.resolution_y=1340
  scene.render.filepath=str(out/('hyangdan-gate-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
