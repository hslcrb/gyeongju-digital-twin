import bpy,sys,math,json
from random import Random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P,O=map(Path,sys.argv[sys.argv.index('--')+1:][:2]);O.mkdir(exist_ok=True)
D=json.loads(P.read_text());R=random=Random(62417);A=D['anchor']
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def coll(n):
 c=bpy.data.collections.new(n);S.collection.children.link(c);return c
f=coll('01 · 나정 육지 쪽 마른 모래와 풀');ctx=coll('02 · 증빙 렌더의 기존 주변 지표, 내보내지 않음');rig=coll('03 · 기존 경계 확인 카메라')
def material(n,col,rough=.92,vertex=True,bump=False):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*col,1)
 nt=m.node_tree;b=nt.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
 if vertex:
  a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='NajeongTint';nt.links.new(a.outputs['Color'],b.inputs['Base Color'])
 if bump:
  geo=nt.nodes.new('ShaderNodeNewGeometry');no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=16;no.inputs['Detail'].default_value=3;nt.links.new(geo.outputs['Position'],no.inputs['Vector'])
  bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.19;bu.inputs['Distance'].default_value=.034;nt.links.new(no.outputs['Fac'],bu.inputs['Height']);nt.links.new(bu.outputs['Normal'],b.inputs['Normal'])
 return m
def mesh(n,v,fc,colors,m,col,smooth=False):
 g=bpy.data.meshes.new(n);g.from_pydata(v,[],fc);g.update()
 a=g.color_attributes.new(name='NajeongTint',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',[o for q in colors for o in (*q,1)])
 for p in g.polygons:p.use_smooth=smooth
 ob=bpy.data.objects.new(n,g);col.objects.link(ob);g.materials.append(m);return ob
def mix(a,b,t):return tuple(u+(v-u)*t for u,v in zip(a,b))
def smooth(x):x=max(0.,min(1.,x));return x*x*(3-2*x)
n=D['columns'];nn=D['rows'];grid=D['ribbon']
def fill(i):
 p=grid[i];x,y,*_=p
 if p[2] is not None:return p[2],p[3]
 q=sorted([a for a in grid[max(0,i-3*n):i+3*n] if a[2]!=None],key=lambda a:(a[0]-x)**2+(a[1]-y)**2)[:4]
 w=[1/max(.025,(a[0]-x)**2+(a[1]-y)**2) for a in q]
 return sum(a[2]*v for a,v in zip(q,w))/sum(w),[sum(a[3][k]*v for a,v in zip(q,w))/sum(w) for k in range(3)]
V=[];C=[];F=[];checks=[]
for i,p in enumerate(grid):
 x,y=p[:2];t,L=p[-2:];z,old=fill(i)
 wiggle=.5+.5*math.sin(y*.96+x*2.7)+.11*math.sin(y*3.67-x*.68)
 part=math.exp(-((t-.32)/.26)**2)*smooth(L/.09)*smooth((1-L)/.09)
 feather=smooth(t/.14)*smooth((1-t)/.30)*smooth(L/.06)*smooth((1-L)/.06)
 height=-.024+feather*(.066+.103*part*(.42+.58*wiggle))
 base=(.43,.34,.212)
 brown=mix(base,(.25,.252,.092),smooth((.56-t)/.37)*(.61+.15*math.sin(y*.7)))
 weight=math.sin(math.pi*t)**.81*smooth(L/.065)*smooth((1-L)/.065)*.93
 V.append((x,y,z+height));C.append(mix(old,brown,weight));checks.append([x,y,z,height,p[2]!=None])
for i in range(nn-1):
 for j in range(n-1):
  k=i*n+j
  F.extend([(k,k+n,k+n+1),(k,k+n+1,k+1)])
M=material('Najeong dry grains and mild olive fringe',(.46,.37,.22),bump=True)
mesh('Najeong_LandwardSandFringe',V,F,C,M,f,True)
bvh=BVHTree.FromPolygons([Vector(q) for q in V],F,all_triangles=True)
g0=material('Dry blades and coastal fringe green',(.17,.204,.057),.93)
gs=[[],[],[]];count=0;grassroots=[];blades=[]
for p in D['grass']:
 x,y=p[:2];z=p[2];j,k=p[-2:]
 if z is None:continue
 # nearest deterministic location on the raised cap to keep blades attached
 i=min(range(len(V)),key=lambda i:(V[i][0]-x)**2+(V[i][1]-y)**2)
 z=max(V[i][2],z)-.010
 if min(p[0] for p in V)>x or min(p[1] for p in V)>y:continue
 col=(.24,.23,.074) if k>.67 else (.126,.171,.046)
 count+=1;grassroots.append([x,y,z])
 for _ in range(R.randint(11,22)):
  a=R.uniform(0,math.tau);rad=R.random()**.7*R.uniform(.075,.23); si,co=math.sin(a),math.cos(a);w=R.uniform(.012,.042);L=R.uniform(.067,.23)*(1. if j<5.2 else .72)
  gx,gy=x+co*rad,y+si*rad
  hit=bvh.ray_cast(Vector((gx,gy,30)),Vector((0,0,-1)))[0]
  if hit is None:continue
  z=hit.z-.022
  a0=(gx,gy,z);blades.append(a0);mid=(a0[0]+co*.42*L,a0[1]+si*.35*L,z+L*.56)
  vs=[a0,(mid[0]-si*w,mid[1]+co*w,mid[2]),(mid[0]+si*w,mid[1]-co*w,mid[2]),(a0[0]+co*.91*L,a0[1]+si*.83*L,z+L)];off=len(gs[0]);gs[0].extend(vs);gs[1].extend([(off,off+2,off+1),(off+1,off+2,off+3)])
  tint=R.uniform(.76,1.24);gs[2].extend(tuple(o*tint*v for o in col) for v in (.49,.89,.97,1.22))
mesh('Najeong_SmallDryGrass',*gs,g0,f)
for s in D['stage']:
 title=s['name'];default=(.25,.30,.15) if 'Terrain' in title else (.53,.42,.26) if 'Dry' in title else (.37,.28,.18) if 'Wet' in title else (.045,.19,.225)
 m=material('Baseline '+title,default,.90 if '수평' not in title else .27,'수평' not in title,'수평' not in title)
 mesh(title,s['v'],s['f'],[tuple(p) for p in s['c']],m,ctx,True)
def cam(n,p,target,lens):
 d=bpy.data.cameras.new(n);c=bpy.data.objects.new(n,d);rig.objects.link(c);c.location=p;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=350;return c
cams=[('sand',cam('A · 백사장에서 바라본 낮은 양지 접점',(12,-15,5.7),(2,2,3.0),37)),('fringe',cam('B · 낮은 접점을 따라 바다 방향',(-2,-28,7.5),(9,5,2.5),39))]
l=bpy.data.lights.new('Sun afternoon','SUN');lo=bpy.data.objects.new(l.name,l);rig.objects.link(lo);l.energy=3.1;l.angle=.12;lo.rotation_euler=(.49,-.64,.48)
S.world=bpy.data.worlds.new('Coast soft daylight');S.world.use_nodes=True;bg=S.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.72,.84,.96,1);bg.inputs[1].default_value=.7
S.render.engine='CYCLES';S.cycles.samples=36;S.cycles.use_denoising=False
S.render.resolution_x=1400;S.render.resolution_y=900;S.render.resolution_percentage=100;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
S.camera=cams[0][1];bpy.ops.wm.save_as_mainfile(filepath=str((O/'najeong-sand-fringe.blend').resolve()),compress=True)
for n,c in cams:
 S.camera=c;S.render.filepath=str((O/f'najeong-sand-fringe-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
for a in S.objects:
 for v in a.data.vertices:v.co*=.001
 a.location=(A[0]/1000,A[1]/1000,0)
bpy.ops.wm.save_as_mainfile(filepath=str((O/'najeong-sand-fringe-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((O/'najeong-sand-fringe-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False,export_vertex_color='MATERIAL')
def w(x,y,z):return [(x+A[0])/1000,z/1000,-(y+A[1])/1000]
json.dump(dict(name='나정고운모래해변 · 육지 쪽 모래-잔풀 경계',anchorMeters=A,anchorWorld=w(0,0,0),lookWorld=w(2,2,3),cameraWorld=w(12,-15,5.7),baselineGapInterpolations=sum(not a[-1] for a in checks),testVertices=checks,grassRootCount=count,bladeSample=blades[31::43],shoreChanged=False,wavesChanged=False,addedMasks=[]),open(O/'najeong-sand-fringe-placement.json','w'),ensure_ascii=False,indent=None)
