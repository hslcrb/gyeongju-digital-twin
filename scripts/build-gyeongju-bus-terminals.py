"""Original closed above-ground exteriors of two separate Gyeongju terminals."""
import argparse,math,json,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
root=Path(__file__).resolve().parents[1]
ref=json.loads((root/'data/gyeongju-bus-terminals-exterior.json').read_text())
base=json.loads((root/'data/gyeongju-bus-terminal-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(1334007333)
palette={
 'white-panel':(.67,.703,.719,.82),'white-warm':(.645,.655,.617,.83),'concrete':(.435,.452,.447,.94),'concrete-dark':(.263,.275,.272,.91),
 'silver':(.546,.584,.612,.76),'grey-green':(.149,.246,.187,.86),'green-roof':(.105,.223,.142,.86),'light-roof':(.498,.523,.489,.88),
 'roof-dark':(.293,.351,.301,.88),'gravel':(.326,.362,.340,.95),'opaque-window':(.069,.129,.175,.37),'azure-window':(.098,.185,.241,.36),
 'slate-window':(.089,.143,.179,.36),'back-window':(.121,.155,.151,.56),'frame':(.152,.184,.199,.63),
 'blue':(.089,.213,.464,.71),'light-blue':(.134,.281,.495,.76),'sign-white':(.835,.867,.886,.65),
 'express-panel':(.480,.498,.467,.81),'express-light':(.605,.615,.569,.82),'express-grey':(.255,.272,.263,.85),
 'paver-grey':(.455,.43,.391,.91),'paver-warm':(.586,.532,.437,.93),'paver-sand':(.535,.493,.425,.94),
 'paver-line':(.408,.350,.303,.89),'paver-joint':(.287,.280,.247,.94),
 'planter':(.430,.224,.148,.88),'soil':(.158,.115,.068,.99),'flower-red':(.63,.035,.083,.81),
 'flower-dark':(.405,.024,.051,.83),'flower-light':(.79,.091,.177,.84),'leaf':(.077,.191,.055,.91),'context-earth':(.38,.405,.348,.94),
}
mats={}
for name,c in palette.items():
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c[:3],1)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c[:3],1);bs.inputs['Roughness'].default_value=c[3]
 if name.startswith(('white','concrete','paver','planter','green-roof')):
  nt=m.node_tree;noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=21 if name.startswith('paver') else 12.
  noise.inputs['Detail'].default_value=2.7;coord=nt.nodes.new('ShaderNodeTexCoord');n=nt.nodes.new('ShaderNodeBump');n.inputs['Strength'].default_value=.23;n.inputs['Distance'].default_value=.014
  nt.links.new(coord.outputs['Object'],noise.inputs['Vector']);nt.links.new(noise.outputs['Fac'],n.inputs['Height']);nt.links.new(n.outputs[0],bs.inputs['Normal'])
 mats[name]=m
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
def hz(X,Y):
 for A,B,C in base['ground']:
  dx,dy=B[0]-A[0],B[1]-A[1];ex,ey=C[0]-A[0],C[1]-A[1];D=dx*ey-dy*ex
  if abs(D)<1.e-8:continue
  u=((X-A[0])*ey-(Y-A[1])*ex)/D;v=(dx*(Y-A[1])-dy*(X-A[0]))/D
  if min(u,v,1-u-v)>=-1.e-6:return A[2]+u*(B[2]-A[2])+v*(C[2]-A[2])
 raise ValueError(f'Point outside actual terrain triangles: {X},{Y}')
x0,y0=ref['projectedCenter'];z0=hz(x0,y0)
states={}
def site(key):
 global N,X,Y,c,s,D
 N=key;dat=ref['buildings'][key]
 X,Y=dat['center'];a=math.radians(dat['rotationDegrees']);c,s=math.cos(a),math.sin(a);D=hz(X,Y)
 states[key]=(X,Y,c,s,D)
 return [Vector((x,y,0)) for x,y in dat['localMeters']]
def xy(x,y):return X+x*c-y*s,Y+x*s+y*c
def grade(x,y):return hz(*xy(x,y))-D
def domain(u,v,w=0):
 x,y=u-X,v-Y
 return Vector((x*c+y*s,-x*s+y*c,w-D))
def model_label(key):return key.capitalize()+'_'
def f(g,m,P):face(model_label(N)+g,m,P)
def beam(g,m,a,b,w,h=None):prism(model_label(N)+g,m,a,b,w,h)
def taperLocal(g,m,a,b,r0,r1,n):taper(model_label(N)+g,m,a,b,r0,r1,n)
def normal(a,b):return (b-a).normalized().cross(Z)
def box(g,m,x,y,z,w,d,h):
 pts=[(x+a*w/2,y+b*d/2,z+q*h/2) for a,b,q in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):f(g,m,[pts[i] for i in q])
def norm(pts):
 q=list(pts)
 return q if sum(a.x*b.y-b.x*a.y for a,b in zip(q,q[1:]+q[:1]))>0 else q[::-1]
def wall(g,m,a,b,low,high,depth=0):
 n=normal(a,b)*depth;A=a+n;B=b+n
 f(g,m,[A+Z*low,B+Z*low,B+Z*high,A+Z*high])
def panel(g,m,a,b,lo,hi,depth,t,h=None):
 n=normal(a,b)*depth
 beam(g,m,a+n+Z*(lo+hi)/2,b+n+Z*(lo+hi)/2,t,hi-lo if h is None else h)
def envelope(g,p,top,m,roof):
 P=norm(p);f(g,roof,[k+Z*top for k in P])
 for a,b in zip(P,P[1:]+P[:1]):
  f(g,m,[a+Z*(grade(a.x,a.y)-.35),b+Z*(grade(b.x,b.y)-.35),b+Z*top,a+Z*top])
def strip(g,m,a,b,offset):
 n=normal(a,b)
 f(g,m,[a+Z*offset,a+n*.12+Z*offset,b+n*.12+Z*offset,b+Z*offset])
def cross(A,B,C):return (B.x-A.x)*(C.y-A.y)-(B.y-A.y)*(C.x-A.x)
def cut(poly,A,B):
 pp=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  u,v=cross(A,B,a),cross(A,B,b)
  if u>=-1.e-9:pp.append(a)
  if (u>=0)!=(v>=0) and abs(u-v)>1.e-12:pp.append(a.lerp(b,u/(u-v)))
 return pp
def splitline(poly,y,north):
 return cut(poly,Vector((0,y,0)) if north else Vector((1,y,0)),Vector((1,y,0)) if north else Vector((0,y,0)))
def outline_proxy(k,pts):
 # Independent per-footprint verification witness is a visible concrete apron
 # below the exact owner edge, not a second proxy building.
 P=norm(pts)
 for A,B in zip(P,P[1:]+P[:1]):
  n=normal(A,B)*.005
  f('ExactMappedFoundationEdge','concrete',[A+Z*(grade(A.x,A.y)-.28),B+Z*(grade(B.x,B.y)-.28),B+n+Z*(grade(B.x,B.y)+.16),A+n+Z*(grade(A.x,A.y)+.16)])
terrain=[]
def drape(g,m,ring,offset):
 p=norm([Vector((x,y,0)) for x,y in ring])
 for seq in tessellate_polygon([p]):
  q=[p[i] for i in seq] if all(isinstance(v,int) for v in seq) else list(seq)
  if cross(*q)<0:q.reverse()
  for R in terrain:
   C=q
   for a,b in zip(R,R[1:]+R[:1]):
    if len(C)<3:break
    C=cut(C,a,b)
   if len(C)<3:continue
   for i in range(1,len(C)-1):
    T=[C[0],C[i],C[i+1]]
    if abs(cross(*T))>.000003:f(g,m,[(w.x,w.y,grade(w.x,w.y)+offset) for w in T])

P=site('intercity');terrain=[norm([domain(*q) for q in A]) for A in base['ground']]
envelope('OSM1334007333_PublicOpaqueEnvelope',P,7.83,'white-panel','green-roof')
outline_proxy('intercity',P)
for i,(a,b) in enumerate(zip(norm(P),norm(P)[1:]+norm(P)[:1])):
 L=(b-a).length
 if L<.8:continue
 width=max(2,int(round(L/3.42)));n=normal(a,b)
 # Above the clear street-side canopy, photo shows silver-white siding
 # broken by large recessed blue upper rectangles with narrow frames.
 for lo,hi,mat in ((.12,.41,'concrete'),(3.46,3.78,'silver'),(7.58,7.83,'silver')):
  panel('ExternalPanelBands',mat,a,b,lo,hi,.065,.122)
 for j in range(width):
  e=a.lerp(b,(j+.032)/width);f1=a.lerp(b,(j+.96)/width)
  if (f1-e).length<.23:continue
  u=(f1-e).normalized();jmat=['opaque-window','azure-window','slate-window'][(j+i)%3]
  photoWest=n.x<-.80
  if photoWest or i in (1,3,4):
   for lo,hi in ((.46,3.41),(4.90,7.34)):
    if not photoWest and lo<1:continue
    wall('ExteriorOpaqueGlazing',jmat,e+u*.13,f1-u*.13,lo,hi,.061)
    for k in (.1,.52,.91):
     a0=e.lerp(f1,k)+n*.082
     beam('ExteriorWindowExtrusions','frame',a0+Z*lo,a0+Z*hi,.042,.063)
  else:
   wall('SidePanelGaps','white-warm',e,f1,.51,3.21,.024)
  for h in (1.06,2.29,4.37,6.08,7.47):
   if not photoWest:wall('SidePanelGaps','concrete',e,f1,h,h+.025,.051)
  a0=e+n*.075
  beam('WhiteVerticalPanelReveals','white-warm',a0+Z*.43,a0+Z*7.56,.103,.128)
 # Map-visible perimeter cap; no equipment, deck circulation or roof access.
 panel('GreenFlatRoofPerimeter','grey-green',a,b,7.84,8.115,.03,.104)
# White opaque roof corner visible in public map imagery, non-operational solid.
box('Aerial_PaleRoofBreak','light-roof',-7.30,-.52,7.931,8.20,12.10,.176)
# South of the outer turn, the outer street facade is shorter than the main
# west run. The blue canopy is explicitly visible on the public city photo.
for x,ya,yb in ((-12.95,2.2,22.75),(-9.63,-23.4,-3.0)):
 mid=(ya+yb)/2;L=yb-ya
 box('PhotographedBluePublicCanopy','blue',x-.28,mid,4.16,1.05,L,.76)
 box('PhotographedBluePublicCanopy','silver',x-.313,mid,3.737,1.21,L,.096)
 for j in range(6):
  yy=ya+(j+.5)*L/6
  box('WhiteCanopyDripSlats','silver',x-.25,yy,3.677,1.08,.047,.065)
# Public paved frontage copied from aerial edge; the rings are photographs'
# visible surface feature, not a marked operational route or vehicle plan.
plaza=[(-33.7,22.6),(-13.,22.85),(-13.,-.70),(-9.65,-.77),(-9.76,-24.69),(-14.99,-25.34),(-18.2,-16.6),(-22.2,-6.7),(-26.9,4.9),(-31.1,14.2)]
drape('PublicFrontage_ExactDrape','paver-warm',plaza,.06)
for k,(cx,cy,R) in enumerate([(-24.35,16.20,5.8),(-14.83,-3.04,3.15)]):
 for i in range(64):
  a,b=i*math.tau/64,(i+1)*math.tau/64
  for r,w in ((R,.125),(R*.75,.105),(R*.44,.087)):
   ring=[(cx+math.cos(t)*rr,cy+math.sin(t)*rr) for t,rr in [(a,r-w/2),(a,r+w/2),(b,r+w/2),(b,r-w/2)]]
   drape('Photographed_Concentric_Stone_Bands','paver-line',ring,.074)
# Photo-visible decorative flowerpot, not an inventory or navigation marker.
px,py=-17.6,8.6;b=grade(px,py)+.06
taperLocal('Public_Planter_Silhouette','planter',(px,py,b),(px,py,b+.66),.36,.77,24)
taperLocal('Public_Planter_Silhouette','planter',(px,py,b+.62),(px,py,b+.744),.81,.86,28)
taperLocal('Public_Planter_Silhouette','soil',(px,py,b+.744),(px,py,b+.788),.73,.71,22)
for i in range(110):
 a=rng.uniform(0,math.tau);r=rng.uniform(.05,.65);x,y=px+math.cos(a)*r,py+math.sin(a)*r;z=b+.73+rng.uniform(.10,.49)
 Ø=Vector((x,y,z));end=Ø+Z*.084
 f('Public_Planter_Petals','leaf',[(x,y,z-.17),(x+.035,y-.029,z),(x-.028,y+.04,z)])
 for k in range(5):
  tt=k*math.tau/5;u=Vector((math.cos(tt),math.sin(tt),.10))*.082
  p=Vector((-u.y,u.x,.006))*.63
  f('Public_Planter_Petals',['flower-red','flower-dark','flower-light'][i%3],[end,end+u+p,end+u*1.27,end+u-p])

Q=site('express');terrain=[norm([domain(*q) for q in A]) for A in base['ground']]
south=splitline(Q,2.98,False);north=splitline(Q,2.98,True)
envelope('OSM1334007334_SouthPublicVolume',south,6.15,'express-panel','light-roof')
envelope('OSM1334007334_LowRoofNorthReturn',north,3.27,'express-grey','roof-dark')
outline_proxy('express',Q)
# Official aerial supplies the flat/green roof masses; no unsupported signs
# for tenants, rear bays, access routes, or building operation.
box('Aerial_Weathered_Roof_Inset','green-roof',-27.80,-3.25,6.237,29.12,10.78,.167)
box('Aerial_Pale_Flat_Roof_Front','light-roof',-3.29,-3.3,6.24,22.78,11.99,.175)
for P,z in ((south,6.15),(north,3.27)):
 for a,b in zip(norm(P),norm(P)[1:]+norm(P)[:1]):
  if (b-a).length>.08:panel('Plain_Outer_Parapet','express-light',a,b,z,z+.255,.04,.131)
P=norm(south)
for i,(a,b) in enumerate(zip(P,P[1:]+P[:1])):
 L=(b-a).length
 if L<1:continue
 n=normal(a,b)
 for lo,hi,m in ((.16,.42,'concrete'),(3.23,3.48,'express-light'),(5.91,6.21,'express-light')):
  panel('Neutral_Closed_Frontage_Bands',m,a,b,lo,hi,.065,.134)
 for j in range(max(2,round(L/3.39))):
  count=max(2,round(L/3.39));e=a.lerp(b,(j+.037)/count);f0=a.lerp(b,(j+.967)/count)
  if n.y<-.8:
   wall('Neutral_Exterior_Only_Glazing',['opaque-window','slate-window','back-window'][j%3],e,f0,.49,3.10,.049)
   wall('Neutral_Exterior_Only_Glazing','slate-window' if j%3 else 'opaque-window',e,f0,4.21,5.65,.064)
   for q in (.12,.48,.88):
    V=e.lerp(f0,q)+n*.078
    beam('Neutral_Exterior_Only_Frames','frame',V+Z*.49,V+Z*3.09,.048,.072)
    beam('Neutral_Exterior_Only_Frames','frame',V+Z*4.21,V+Z*5.64,.045,.057)
   V=e+n*.079
   beam('Neutral_Exterior_Only_Frames','express-light',V+Z*.431,V+Z*5.79,.137,.178)
drape('Public_Front_Strip_Exact_Drape','paver-sand',[(-43.39,-9.98),(8.35,-10.62),(8.46,-13.19),(-43.74,-14.31)],.055)
# Plain project wayfinding text on a neutral panel, not a claim of the exact
# present facade lettering; it introduces no third-party trademark.
box('Wayfinding_Display_Plain_Panel','express-grey',-10.23,-10.27,3.746,10.48,.270,.64)

def col(name):
 o=bpy.data.collections.new(name);scene.collection.children.link(o);return o
groups={'express':col('경주고속터미널 | 남측 공개 외관'),'intercity':col('경주시외터미널 | 서측 공개 외관')}
studio=col('카메라·조명·도심 지형 미리보기 | 웹 미포함')
from mathutils import Matrix
def into_scene(k,p):
 a,b,U,V,h=states[k]
 x,y,z=p
 return (a+U*x-V*y-x0,b+V*x+U*y-y0,h+z-z0)
assets=[]
M={}
for (g,m),shape in buf.items():M.setdefault(g,[]).append((m,shape))
for g,ff in M.items():
 v=[];fout=[];mi=[]
 k=g.split('_')[0].lower()
 for j,(m,(V,F)) in enumerate(ff):
  n=len(v);v.extend(into_scene(k,z) for z in V);fout.extend(tuple(p+n for p in q) for q in F);mi.extend([j]*len(F))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(v,[],fout);mesh.update()
 for m,_ in ff:mesh.materials.append(mats[m])
 for p,j in zip(mesh.polygons,mi):p.material_index=j
 ob=bpy.data.objects.new(g,mesh);groups[k].objects.link(ob);assets.append(ob)
if args.font.exists():
 font=bpy.data.fonts.load(str(args.font),check_existing=True)
 for k,word,pos,rot,width,height in (
   ('intercity','경주시외버스터미널',(-13.77,12.6,4.198),(math.pi/2,0,-math.pi/2),8.05,.501),
   ('express','경주고속버스터미널',(-10.23,-10.415,3.751),(math.pi/2,0,0),7.98,.450)):
  tx=bpy.data.curves.new(word,'FONT');tx.body=word;tx.font=font;tx.align_x='CENTER';tx.align_y='CENTER';tx.size=.54;tx.extrude=.0024;tx.resolution_u=4
  label=bpy.data.objects.new(model_label(k)+'Own_Korean_Name_Mesh',tx);groups[k].objects.link(label);tx.materials.append(mats['sign-white'])
  bpy.context.view_layer.objects.active=label;label.select_set(True);bpy.ops.object.convert(target='MESH')
  q=bpy.context.view_layer.objects.active;q.select_set(False)
  W=max(v.co.x for v in q.data.vertices)-min(v.co.x for v in q.data.vertices)
  H=max(v.co.y for v in q.data.vertices)-min(v.co.y for v in q.data.vertices)
  from mathutils import Euler
  R=Euler(rot,'XYZ').to_matrix()
  for v in q.data.vertices:
   x,y,z=v.co
   v.co=into_scene(k,R@Vector((x*width/W,y*height/H,z))+Vector(pos))
  q.data.update();assets.append(q)

verts=[];faces=[]
for t in base['ground']:
 j=len(verts);pts=[(x-x0,y-y0,z-z0-.025) for x,y,z in t]
 if cross(*map(Vector,pts))<0:pts.reverse()
 verts.extend(pts);faces.append((j,j+1,j+2))
mesh=bpy.data.meshes.new('Exact urban terrain samples for presentation');mesh.from_pydata(verts,[],faces);mesh.materials.append(mats['context-earth'])
ob=bpy.data.objects.new('Preview only City ground',mesh);studio.objects.link(ob)
# Continue the exact inner sample's elevation along each edge for a
# seamless studio background, without new roads or nearby structures.
xs=sorted({q[0] for t in base['ground'] for q in t});ys=sorted({q[1] for t in base['ground'] for q in t})
nm=(xs[0],ys[0],xs[-1],ys[-1]);xx=[xs[0]-345,*xs,xs[-1]+345];yy=[ys[0]-345,*ys,ys[-1]+345]
v=[];fout=[]
for y,y1 in zip(yy,yy[1:]):
 for x,x1 in zip(xx,xx[1:]):
  if nm[0]<=x and x1<=nm[2] and nm[1]<=y and y1<=nm[3]:continue
  q=len(v)
  for a,b in [(x,y),(x1,y),(x1,y1),(x,y1)]:
   ax=max(nm[0],min(nm[2],a));by=max(nm[1],min(nm[3],b))
   v.append((a-x0,b-y0,hz(ax,by)-z0-.025))
  fout.append((q,q+1,q+2,q+3))
mesh=bpy.data.meshes.new('Distant render tonal fill');mesh.from_pydata(v,[],fout);mesh.materials.append(mats['context-earth'])
ob=bpy.data.objects.new('Preview only near horizon',mesh);studio.objects.link(ob)
cam=bpy.data.objects.new('Terminal facade camera',bpy.data.cameras.new('Architectural lens'));studio.objects.link(cam);scene.camera=cam
def frame(k,eye,t,lens):
 cam.location=into_scene(k,eye);cam.rotation_euler=(Vector(into_scene(k,t))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
d=bpy.data.lights.new('Day sunlight','SUN');d.energy=2.4;d.angle=.075;d.color=(1.,.91,.825)
o=bpy.data.objects.new(d.name,d);studio.objects.link(o);o.location=(-78,-59,67);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('Public sky');scene.world=w;w.use_nodes=True
n=w.node_tree;sky=n.nodes.new('ShaderNodeTexSky');sky.sky_type='HOSEK_WILKIE';sky.turbidity=2.35;sky.sun_direction=Vector((-.58,-.49,.65))
bg=n.nodes.get('Background');bg.inputs[1].default_value=.53;n.links.new(sky.outputs[0],bg.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=26;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1440;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94;scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.59
scene['coordinate_origin_world_metres']=[x0,y0,z0];scene['scope']='Two actual public street exterior envelopes, visible paving only. No modeled operations or internal features.'
views=[('express',(15,-64,21),(-15.5,-4.5,3.2),41),('intercity',(-58,-20,17),(-10.7,2.3,3.1),41)]
frame(*views[0])
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-bus-terminals-exterior.blend'),compress=True)
for o in assets:o.location=(x0*.001,y0*.001,z0*.001);o.scale=(.001,.001,.001);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-bus-terminals-exterior.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for o in assets:o.location=(0,0,0);o.scale=(1,1,1);o.select_set(False)
if args.render:
 for v in views:
  frame(*v);scene.render.filepath=str(out/f'gyeongju-bus-terminals-exterior-{v[0]}.jpg');bpy.ops.render.render(write_still=True)
