"""Standing east/west Three-story Stone Pagodas in Cheongun-dong."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/cheongun-pagodas.json').read_text());context=json.loads((R/'data/cheongun-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(5450638273)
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
'granite':(.449,.404,.328,.93),'granite-light':(.532,.487,.402,.92),'granite-grey':(.396,.375,.319,.93),
'granite-shadow':(.315,.305,.263,.95),'granite-rose':(.463,.391,.306,.94),'edge-mid':(.385,.354,.277,.94),
'edge-muting':(.345,.327,.270,.95),'joint':(.221,.223,.194,.96),'lichen':(.379,.370,.260,.95),'relief-highlight':(.521,.462,.369,.94),
'ground':(.247,.259,.156,.95)
}
mats={}
for n,(*c,r) in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if n!='ground':
  nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord')
  N=nt.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=26.;N.inputs['Detail'].default_value=4.4
  M=nt.nodes.new('ShaderNodeTexNoise');M.inputs['Scale'].default_value=1.3;M.inputs['Detail'].default_value=4.
  R=nt.nodes.new('ShaderNodeValToRGB')
  R.color_ramp.elements[0].position=.18;R.color_ramp.elements[0].color=tuple(x*.62 for x in c)+(1,)
  R.color_ramp.elements[1].position=.81;R.color_ramp.elements[1].color=tuple(x*1.16 for x in c)+(1,)
  B=nt.nodes.new('ShaderNodeBump');B.inputs['Strength'].default_value=.28;B.inputs['Distance'].default_value=.023
  for x in (N,M):nt.links.new(tc.outputs['Object'],x.inputs['Vector'])
  nt.links.new(N.outputs['Fac'],B.inputs['Height']);nt.links.new(B.outputs[0],bs.inputs['Normal'])
  nt.links.new(M.outputs['Fac'],R.inputs['Fac']);nt.links.new(R.outputs['Color'],bs.inputs['Base Color'])
 mats[n]=m
buf={}
def face(g,m,pts):
    g=(tower_id+'_' if tower_id else '')+g
    pts=[(p[0]+OX,p[1]+OY,p[2]) for p in pts]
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
def rect(w):return ring([[-w,-w],[w,-w],[w,w],[-w,w]])
def quadZ(g,m,p,q,L,H):
 face(g,m,[p+Z*L,q+Z*L,q+Z*H,p+Z*H])
def shapeFoot(g,m,a,b,bottom,top):
 A=rect(a);B=rect(b)
 for i in range(4):
  j=(i+1)%4
  face(g,m,[A[i]+Z*bottom,A[j]+Z*bottom,B[j]+Z*top,B[i]+Z*top])
 polyZ(g,m,B,top)
def polyZ(g,m,P,z):
 for t in tess(ccw(P)):face(g,m,[u+Z*z for u in t])
def localFace(side,x,y,z):
 return Vector(((x,y,z),(-y,x,z),(-x,-y,z),(y,-x,z))[side])
def squareProfile(g,profiles,k):
 # Near-horizontal eave with weathered corners and subtle turnover.
 point=lambda t,ii,h,z: localFace(ii,t*h,h,z)
 phases=[0,1.12,2.17,3.14]
 tt=[-1,-.917,-.755,-.536,-.276,0,.245,.501,.755,.914,1]
 for j,((w,z,delta,m),(W,H,Delta,M)) in enumerate(zip(profiles,profiles[1:])):
  for side in range(4):
   for u,v in zip(tt,tt[1:]):
    def xyz(t,w,h,d,phase):
     cov=abs(t)
     # No disjoint corners: shifts are along Z and same at both endpoints.
     x0=point(t,side,w,h+d*cov**5)
     x0.z+=.006*math.sin(math.pi*(t+1)*2)*math.sin(phases[side]+phase)
     return x0
    a,b=xyz(u,w,z,delta,j),xyz(v,w,z,delta,j)
    c,d=xyz(u,W,H,Delta,j+1),xyz(v,W,H,Delta,j+1)
    mat=m if (int((v+1)*71)+k*7+side)%11 else 'edge-muting'
    face(g,mat,[b,a,c,d])
 polyZ(g,profiles[-1][3],rect(profiles[-1][0]),profiles[-1][1])
def extPanel(g,m,side,A,B,W,L,H):
 face(g,m,[localFace(side,B,W,S(L)),localFace(side,A,W,S(L)),localFace(side,A,W,S(H)),localFace(side,B,W,S(H))])


terrain=[ccw([local(v) for v in t]) for t in context['previewGround']]
topData={}
def build_tower(tower):
 global tower_id,OX,OY
 tower_id=tower['id']
 X,Y=tower['projectedCenter'];OX,OY,_=local((X,Y,datum))
 east=(tower_id=='east');half=tower['nominalBase']/2
 B=rect(half)
 grade=lambda p:height(p.x+OX,p.y+OY)
 edgeHeights=[grade(p) for p in B];grade_top=max(edgeHeights)+.022
 def zz(h):return grade_top+h
 # Sole is within its own aerial footprint, tolerating the coarse visible DSM.
 # No separate grade slab, path, ground or archaeological fabric exported.
 for a,b in zip(B,B[1:]+B[:1]):
  face('00_DSM_contact','granite-shadow',[a+Z*(grade(a)-.06),b+Z*(grade(b)-.06),b+Z*zz(.074),a+Z*zz(.074)])
 for k,(a,b,l,h,m) in enumerate([(half,half-.03,.065,.21,'edge-mid'),(half-.03,2.83,.21,.34,'granite-grey'),
  (2.80,2.73,.34,.67,'granite-grey'),(2.76,2.73,.67,.81,'granite-light'),
  (2.40,2.37,.81,2.32,'granite-light'),(2.41,2.54,2.31,2.43,'granite-shadow'),
  (2.54,2.56,2.43,2.60,'granite'),(2.56,2.47,2.60,2.67,'edge-mid'),
  (1.41,1.32,2.67,2.76,'granite-grey')]):
  g='01_Lower_stone_base' if h<1 else '02_Upper_stone_base'
  shapeFoot(g,m,a,b,zz(l),zz(h))
  if k not in (2,4):continue
  A,B=rect(a),rect(b)
  for j,(P,Q) in enumerate(zip(A,A[1:]+A[:1])):
   C,D=B[j],B[(j+1)%4];N=nrm(P,Q)
   for i in range(3):
    u=i/3+.004;v=(i+1)/3-.005
    col=['granite-grey','granite-light','granite','granite-rose'][(j+2*i+(not east))%4]
    face(g,col,[P.lerp(Q,u)+N*.013+Z*zz(l+.01),P.lerp(Q,v)+N*.011+Z*zz(l+.013),C.lerp(D,v)+N*.014+Z*zz(h-.012),C.lerp(D,u)+N*.011+Z*zz(h-.010)])
   for u in (.046,.335,.667,.956):
    p=P.lerp(Q,u)+N*.031;q=C.lerp(D,u)+N*.031
    prism('03_Shallow_engaged_columns', 'granite-light' if j%2 else 'granite',p+Z*zz(l+.019),q+Z*zz(h-.022),.161 if k==4 else .104,.034)
 # East and west are the same typological order, not duplicate geometry.
 # Stone slab projection details and corner curves vary slightly by tower.
 profiles=[(1.29,1.211,2.74,4.21,2.03,4.974),
           (.945,.902,4.97,5.33,1.68,5.912),
           (.739,.709,5.91,6.19,1.39,6.696)]
 for i,(a,b,L,H,W,T) in enumerate(profiles):
  name=f'{i+1:02d}'
  g=f'10{name}_Solid_body';r=f'20{name}_Square_eaves_roof_five_steps'
  adj=(.008 if east else -.008)*i
  shapeFoot(g,'granite-light' if east else 'granite-grey',a,b,zz(L),zz(H))
  for j in range(4):
   for p in (-.935,.935):
    P=localFace(j,p*a,a+.016,zz(L+.015));Q=localFace(j,p*b,b+.016,zz(H-.017))
    prism(g,'granite-light' if j%2==0 else 'granite',P,Q,.069 if i==0 else .048,.021)
  V=W+adj
  d=T-H;w=b*1.08;A=(V*.887-w)/5
  profile=[(w,H-.014,0.,'granite-shadow')]
  for k in range(5):
   z=H+d*(.065+.080*k)
   profile.extend([(w,z,0.,'granite-grey'),(w+A,z+.004,.003*k,'granite-shadow')]);w+=A
  profile.extend([(V*.948,H+d*.459,.030,'granite-rose'),(V,H+d*.530,.063,'edge-mid'),(V*.986,H+d*.664,.088 if east else .072,'granite-light'),
   (V*.814,H+d*.746,.061,'granite-grey'),(b*.981,H+d*.911,.011,'granite'),(b*.745,T,0.,'granite-light')])
  squareProfile(r,[(w,zz(h),d,m) for w,h,d,m in profile],i)
 # Retain only the partial upper ornament documented for the western tower.
 # Do not apply a knob, umbrella or elongated surviving spike to the eastern tower.
 if not east:
  def core(g,a,b,L,H,m):return taper(g,m,(0,0,zz(L)),(0,0,zz(H)),a,b,18)
  squareProfile('401_West_remnant_noban',[(.486,zz(6.686),0.,'granite-grey'),(.514,zz(6.758),.015,'edge-mid'),(.465,zz(6.849),.012,'granite-light'),(.411,zz(6.931),.013,'granite-grey')],7)
  core('402_West_remnant_only',.278,.265,6.927,7.056,'granite-grey')
  core('402_West_remnant_only',.265,.351,7.056,7.175,'edge-mid')
  core('402_West_remnant_only',.353,.315,7.174,7.252,'granite-light')
  core('402_West_remnant_only',.308,.195,7.252,7.348,'granite-grey')
  core('402_West_remnant_only',.197,.137,7.348,7.475,'granite-rose')
  core('402_West_remnant_only',.143,.074,7.475,7.70,'granite-grey')
 topData[tower_id]={'centreLocal':(OX,OY), 'base':datum+grade_top, 'gradeVariation':max(edgeHeights)-min(edgeHeights)}
for tower in ref['towers']:build_tower(tower)
tower_id='';OX=OY=0
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
cws={i:coll(f'{i} | 현존 외관') for i in ('east','west')}
studio=coll('두 각도 | 실제 DSM 미리보기; GLB 미포함')
assets=[];G={}
for (g,m),part in buf.items():G.setdefault(g,[]).append((m,part))
for g,parts in G.items():
 vs=[];fs=[];mi=[]
 for i,(m,(v,f)) in enumerate(parts):
  k=len(vs);vs.extend(v);fs.extend(tuple(k+j for j in a) for a in f);mi.extend([i]*len(f))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 if mesh.validate():print('Minor degeneracy repaired',g)
 for m,_ in parts:mesh.materials.append(mats[m])
 for f,i in zip(mesh.polygons,mi):f.material_index=i
 o=bpy.data.objects.new(g,mesh);cws[g.split('_')[0]].objects.link(o)
 assets.append(o)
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
l=light('Soft slightly golden side sunlight','SUN',(-31,-13,38),2.6,(1.,.916,.818),(0,0,3));l.angle=.106
l=light('Sky reflection from valley','SUN',(22,-35,17),.62,(.72,.82,1.),(0,0,2));l.angle=.28
w=bpy.data.worlds.new('Open native valley sky');w.use_nodes=True;scene.world=w
nt=w.node_tree;b=nt.nodes.get('Background');s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='HOSEK_WILKIE';s.turbidity=2.7;s.sun_direction=Vector((-.41,-.51,.75));b.inputs[1].default_value=.56;nt.links.new(s.outputs[0],b.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=36;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1580;scene.render.resolution_y=950;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.45
wx,wy=topData['west']['centreLocal']
views=[('pair',(-14,-59,6.4),(0,0,3.2),47),('west-detail',(wx-8.7,wy-15.0,5.55),(wx,wy,3.83),38)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[center_x,center_y,datum];scene['world_rotation_degrees']=ref['orientationDegrees']
scene['scope']='Standing Cheongun east/west pagodas; exteriors only. Terrain is preview-only.'
scene['modeled_visible_height_metres']=[7.7,6.7]
(out/'grade.json').write_text(json.dumps(topData,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'cheongun-pagodas.blend'),compress=True)
for o in assets:o.location=(center_x*.001,center_y*.001,datum*.001);o.rotation_euler.z=theta;o.scale=(.001,.001,.001);o.select_set(True)
# glTF cannot translate Blender's procedural stone albedo. Export the same
# calibrated base palette, then restore node links for native Cycles.
rewire=[]
for m in mats.values():
 nt=m.node_tree
 bs=nt.nodes.get('Principled BSDF')
 for link in list(bs.inputs['Base Color'].links):
  rewire.append((nt,link.from_socket,link.to_socket));nt.links.remove(link)
bpy.ops.export_scene.gltf(filepath=str(out/'cheongun-pagodas.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for nt,u,v in rewire:nt.links.new(u,v)
for o in assets:o.location=(0,0,0);o.rotation_euler.z=0;o.scale=(1,1,1);o.select_set(False)
print('GROUND',datum,topData,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens)
  if name=='west-detail':scene.render.resolution_x=1060;scene.render.resolution_y=1340
  scene.render.filepath=str(out/('cheongun-pagodas-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
