"""Gampo's actual public-facing civic office exterior, in editable local metres."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/gampo-office-footing.json').read_text());context=json.loads((R/'data/gampo-office-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
center_x,center_y=ref['center'];theta=ref['yaw'];datum=40.94
rng=random.Random(ref['owner'])
palette={
 'stone':(.68,.660,.609,.91),'stone-blue':(.629,.628,.597,.91),'stone-warm':(.703,.682,.619,.90),
 'grout':(.420,.410,.365,.95),'plinth':(.401,.383,.344,.94),
'roof':(.241,.261,.262,.92),'flashing':(.338,.348,.341,.70),
 'frame':(.617,.643,.640,.57),'frame-dark':(.350,.410,.425,.63),
 'blue':(.076,.245,.415,.28),'dark-blue':(.026,.113,.237,.32),'sky-blue':(.107,.337,.552,.27),
 'canopy':(.032,.053,.054,.54),'name':(.881,.886,.869,.67),'ground':(.159,.218,.110,.97),'asphalt':(.183,.181,.156,.92)}
mats={}
for n,(*c,r) in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);ns=m.node_tree.nodes;bs=ns.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if n.startswith(('stone','plinth','roof')):
  tc=ns.new('ShaderNodeTexCoord');noise=ns.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=13.;noise.inputs['Detail'].default_value=3.
  bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.017
  links=m.node_tree.links;links.new(tc.outputs['Object'],noise.inputs['Vector']);links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],bs.inputs['Normal'])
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
# One public-facing exterior body. Solid backing avoids revealing unmodeled interior.
stone=('stone','stone','stone','stone-blue','stone-warm')
glass=('blue','dark-blue','sky-blue','blue','dark-blue')
X,Y=21.91,6.617
arcR=1.48
F=-Y
H=8.35
def bounds(w,d,r):
 p=[(-w+r,-d),(w-r,-d)]
 for x,y,t0 in [(w-r,-d+r,-90),(w-r,d-r,0),(-w+r,d-r,90),(-w+r,-d+r,180)]:
  p.extend((x+math.cos(math.radians(t0+i*15))*r,y+math.sin(math.radians(t0+i*15))*r) for i in range(7))
 pts=[]
 for x,y in p:
  if pts and abs(pts[-1].x-x)+abs(pts[-1].y-y)<1e-5:continue
  pts.append(Vector((x,y,0)))
 if (pts[0]-pts[-1]).length<1e-5:pts.pop()
 return pts
P=bounds(X,Y,arcR)
# Lower shell geometrically intersects actual terrain, never a broad raised ground sheet.
for a,b in zip(P,P[1:]+P[:1]):
 quad('01_비탈에_묻히는_낮은_돌기단','plinth',a,b,-2.47,.32)
 if abs(a.y-F)<1e-6 and abs(b.y-F)<1e-6:continue
 quad('02_폐합된_측후면','stone-blue',a,b,.32,H)
 if abs(a.y-F)<1.49 and abs(b.y-F)<1.49:
  for j in range(3):
   quad('03_둥근_모서리_블루_유리','blue',a,b,.64+j*2.23,2.52+j*2.23,.032)
   for z in (.65+j*2.23,1.62+j*2.23,2.53+j*2.23):
    prism('03_둥근_모서리_블루_유리','frame',a+nrm(a,b)*.070+Z*z,b+nrm(a,b)*.070+Z*z,.041,.041)
  prism('03_둥근_모서리_블루_유리','frame',a+nrm(a,b)*.071+Z*.63,a+nrm(a,b)*.071+Z*7.0,.056,.044)
for a,b in zip(P,P[1:]+P[:1]):
 edge=[(a,b)]
 if abs(a.y-F)<1e-6 and abs(b.y-F)<1e-6:edge=[(a,Vector((-4.25,F,0))),(Vector((3.54,F,0)),b)]
 for A,B in edge:
  for lo,hi,m in [(6.99,8.18,'stone-warm'),(8.18,8.29,'flashing')]:
   quad('04_연속_라운드_상부_석재띠',m,A,B,lo,hi,.146)
  prism('04_연속_라운드_상부_석재띠','flashing',A+nrm(A,B)*.147+Z*8.28,B+nrm(A,B)*.147+Z*8.28,.077,.101)
polyfloor('05_양쪽_낮은_평지붕','roof',P,8.23)
def tiles(g,l,r,y,z0,z1):
 nx=max(1,math.ceil((r-l)/.98));nz=max(1,math.ceil((z1-z0)/.75))
 panel(g,'grout',l,r,y+.012,z0,z1)
 for i in range(nx):
  a=l+i*(r-l)/nx;b=l+(i+1)*(r-l)/nx
  for j in range(nz):
   lo=z0+j*(z1-z0)/nz;hi=z0+(j+1)*(z1-z0)/nz
   panel(g,rng.choice(stone),a+.007,b-.007,y,lo+.007,hi-.007)
def window(g,l,r,y,z0,z1,nx,nz):
 for j in range(nz):
  lo=z0+j*(z1-z0)/nz;hi=z0+(j+1)*(z1-z0)/nz
  for i in range(nx):
   a=l+i*(r-l)/nx;b=l+(i+1)*(r-l)/nx
   panel(g,glass[(i+j*2+int(abs(l)))%5],a,b,y+.051,lo,hi)
 for j in range(nz+1):
  z=z0+j*(z1-z0)/nz
  prism(g,'frame',(l,y+.022,z),(r,y+.022,z),.061,.053)
 for i in range(nx+1):
  x=l+i*(r-l)/nx
  prism(g,'frame',(x,y+.020,z0),(x,y+.020,z1),.062,.052)
# Repeated and recessed strips are separated by stone pilasters visible in the public elevation.
for g,l,r,count in [('06_서측_낮은_공개_입면',-20.43,-4.26,4),('07_동측_낮은_공개_입면',3.53,20.43,4)]:
 for a,b in ((.32,.95),(2.43,5.22),(6.77,7.01)):tiles(g,l,r,F,a,b)
 for j in range(count):
  a=l+j*(r-l)/count;b=l+(j+1)*(r-l)/count
  for lo,hi in ((.95,2.43),(5.22,6.77)):
   tiles(g,a,a+.48,F,lo,hi);tiles(g,b-.53,b,F,lo,hi)
   window(g,a+.48,b-.53,F+.052,lo+.08,hi-.055,2 if (j+len(g))%3 else 3,1)
  if j:
   box('08_공개_벽의_돌_세로기둥',rng.choice(stone),a-.19,F-.154,.36,a+.24,F+.093,6.95)
   for z in (1.01,1.70,2.39,3.08,3.77,4.46,5.15,5.84,6.53):
    panel('08_공개_벽의_돌_세로기둥','grout',a-.186,a+.236,F-.156,z,z+.008)
# The stepped tower and big blue semicircular glazing, built pane-by-pane.
l,r=-4.25,3.54;y=F-.065;T=11.65
back=1.05
box('09_아치창_중앙_돌출_탑','stone-blue',l+0.021,y+.165,7.92,r-.021,back,T-.013)
box('09_아치창_중앙_돌출_탑','flashing',l-.095,y-.11,T-.035,r+.095,back+.09,T+.085)
tiles('10_아치_주변의_석재벽',l,r,y,10.67,T-.03)
m=-.36;rad=2.52;sill=4.39;spring=8.05
tiles('10_아치_주변의_석재벽',l,m-rad,y,3.45,10.67);tiles('10_아치_주변의_석재벽',m+rad,r,y,3.45,10.67)
tiles('10_아치_주변의_석재벽',m-rad,m+rad,y,3.48,sill)
window('11_사각창살과_짙은_반사유리',m-rad,m+rad,y+.035,sill,spring,6,5)
def polar(ang,rr,dy=0):
 return Vector((m+math.cos(ang)*rr,y+dy,spring+math.sin(ang)*rr))
for i in range(24):
 a=i*math.pi/24;b=(i+1)*math.pi/24
 A,B=polar(a,rad,.006),polar(b,rad,.006)
 face('10_아치_주변의_석재벽',rng.choice(stone),[B,A,Vector((A.x,y,10.69)),Vector((B.x,y,10.69))])
 for lo,hi in ((0.,.26),(.26,.61),(.61,1.)):
  xy=[polar(a,rad*lo,.075),polar(a,rad*hi,.075),polar(b,rad*hi,.075)]
  if lo:xy.append(polar(b,rad*lo,.075))
  face('12_아치_방사형_분절_반사유리',glass[(int(i/2)+int(lo*10))%5],xy)
 for rr in (rad*.26,rad*.61,rad):
  prism('13_아치_금속_살','frame',polar(a,rr,.026),polar(b,rr,.026),.047,.049)
 if i%2==0:prism('13_아치_금속_살','frame',polar(a,.04,.024),polar(a,rad,.024),.045,.049)
tiles('10_아치_주변의_석재벽',l,l+.59,y,.32,3.45);tiles('10_아치_주변의_석재벽',r-.58,r,y,.32,3.45)
window('14_공개_정면_불투명_하부_유리',l+.59,r-.58,y-.005,.32,3.49,5,2)
# Flat public overhang, columns and anonymous fabricated public-name panel. No path or stair layout.
C=-1.89; D=-10.56
box('15_검은_직사각_공개_캐노피','canopy',C-4.58,D,3.43,C+4.58,F+.084,4.14)
box('15_검은_직사각_공개_캐노피','flashing',C-4.61,D-.033,4.14,C+4.61,F+.097,4.20)
box('15_검은_직사각_공개_캐노피','canopy',C-4.06,D-.056,3.58,C+4.06,D+.017,4.05)
for x in (C-3.64,C+3.64):
 taper('16_외관_캐노피_원형_기둥','stone-warm',(x,D+.55,-1.02),(x,D+.55,3.46),.49,.435,24)
 taper('16_외관_캐노피_원형_기둥','plinth',(x,D+.55,-.96),(x,D+.55,.16),.51,.50,24)
def font_mesh():
 if not args.font.exists():raise RuntimeError('Noto Sans CJK font required for faithful Hangul mesh')
 font=bpy.data.fonts.load(str(args.font));cv=bpy.data.curves.new('공공 시설명 표기','FONT')
 cv.body='감포읍행정복지센터';cv.align_x='CENTER';cv.align_y='CENTER';cv.size=.399;cv.extrude=.0015;cv.font=font
 ob=bpy.data.objects.new('17_공개_시설명_한글_판',cv);bpy.context.collection.objects.link(ob);cv.materials.append(mats['name'])
 ob.rotation_euler=(math.pi/2,0,0);ob.location=(C,D-.061,3.83);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 bpy.ops.object.convert(target='MESH');ob.select_set(False);return ob
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
objColl=coll('감포로8길 14-8 | 공공 본동의 외피')
studio=coll('실제 DSM 프리뷰 · 카메라와 빛은 오프라인')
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
 o=bpy.data.objects.new(g,mesh);objColl.objects.link(o);assets.append(o)
sign=font_mesh()
if sign:
 for c in list(sign.users_collection):c.objects.unlink(sign)
 objColl.objects.link(sign);assets.append(sign)
# Preview uses only the decoded, unmodified base layers; the Blender export excludes preview.
for i,o in enumerate(context):
 v=[(x,y,z-datum) for x,y,z in o['v']]
 m=bpy.data.meshes.new(o['name']);m.from_pydata(v,[],o['f']);m.update();m.materials.append(mats[('ground','asphalt')[i]])
 item=bpy.data.objects.new('참고 전용 · '+o['name'],m);studio.objects.link(item)
 for f in m.polygons:f.use_smooth=i==0
cam=bpy.data.objects.new('공개 외관 촬영 각 2종',bpy.data.cameras.new('Camera'));studio.objects.link(cam);scene.camera=cam
views=[('facade',(-14,-57,13.1),(.62,-1.8,5.2),37),('arch',(7.8,-25,8.1),(-.88,-6,6.47),44)]
def view(eye,at,lens):
 cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=350
def light(name,loc,power,color):
 l=bpy.data.lights.new(name,'SUN');o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler();l.energy=power;l.color=color;l.angle=.085
light('온화한 오후',(-31,-25,42),2.6,(1.,.929,.835));light('푸른 하늘 확산광',(18,-22,18),.58,(.73,.87,1.));light('연한 반사광',(19,21,25),.7,(1.,.96,.86))
w=bpy.data.worlds.new('감포 하늘');w.use_nodes=True;scene.world=w
N=w.node_tree;b=N.nodes.get('Background');s=N.nodes.new('ShaderNodeTexSky');s.sky_type='HOSEK_WILKIE';s.sun_direction=Vector((-.49,-.43,.76));b.inputs[1].default_value=.62;N.links.new(s.outputs[0],b.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1500;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.50
scene['coordinate_origin_world_metres']=[center_x,center_y,datum]
scene['source']='Gyeongju City public address; GJFocus public elevation; OSM W1499891752; ground sampled directly from gampo.glb.'
scene['scope']='One standing civic exterior only; no interior, stairs/routes, lot, parking, occupants, operating details or signage copied from photos.'
view(*views[0][1:]);bpy.ops.wm.save_as_mainfile(filepath=str(out/'gampo-office.blend'),compress=True)
bpy.context.view_layer.update()
origin=Matrix.Translation(Vector((center_x,center_y,datum))*.001) @ Matrix.Rotation(theta,4,'Z') @ Matrix.Scale(.001,4)
poses={}
for o in assets:
 poses[o]=o.matrix_world.copy();o.matrix_world=origin @ poses[o];o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gampo-office.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for o in assets:o.matrix_world=poses[o];o.select_set(False)
print('GROUND',ref['focus'],'datum',datum,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens)
  if name=='arch':scene.render.resolution_x=1280;scene.render.resolution_y=940
  scene.render.filepath=str(out/('gampo-office-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
