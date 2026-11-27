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
unit=coll('01 · 나정 공공 안내실 공개 외부');front=coll('02 · 붉은 챙과 오목한 창 패널');ground=coll('03 · 지역 DSM 기존 접지');ctx=coll('04 · 기존 경주 지면 · 렌더 대조만');rig=coll('05 · 실제 Cycles 사진 각도')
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
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
from mathutils.geometry import tessellate_polygon
reg=next(q for q in D['stage'] if q['kind']=='ground')
G=BVHTree.FromPolygons([Vector(v) for v in reg['v']],reg['f'],all_triangles=True)
def grade(x,y):
 p=G.ray_cast(Vector((x,y,200)),Vector((0,0,-1)))[0]
 if p is None:raise ValueError((x,y))
 return p.z
white=mat('Warm neutral rainscreen module',(.673,.658,.601),.76,.10,(25,.16,.019))
graphite=mat('Anthracite exterior panel',(.061,.072,.072),.72,.22,(30,.08,.012))
silica=mat('Graphite exterior panel corner trim',(.123,.139,.136),.65,.27)
red=[mat('Outdoor coral red sheet #'+str(i),q,.59,.10) for i,q in enumerate([(.650,.031,.045),(.592,.024,.037),(.488,.021,.030)])]
redcloth=mat('Muted coated red canopy',(.575,.048,.068),.64,.04,(37,.11,.009))
dark=mat('Opaque window shadow',(.029,.049,.053),.75,.12)
glass=[mat('Opaque seaside reflective shade #'+str(i),q,.32,.28) for i,q in enumerate([(.036,.110,.138),(.049,.132,.163),(.061,.164,.196),(.065,.145,.152)])]
silver=mat('Window satin light aluminium',(.538,.559,.539),.46,.32)
metal=mat('Bluish roof roll edge',(.138,.146,.141),.59,.22)
pale=mat('Short static concrete foundation',(.487,.464,.400),.95,0,(30,.13,.018))
roof=mat('Flat graphite rooftop cap',(.187,.190,.177),.86,.06)
letter=mat('Public name matte white',(.83,.84,.82),.65,.06)
skyTerrain=mat('South coastal terrain, contextual only',(.34,.30,.207),.94,0,(2,.12,.04))
skyShore=mat('Original dry shoreline, contextual only',(.60,.499,.323),.94,0)
skySea=mat('Existing South East Sea visual layer',(.018,.21,.29),.50,.11)
B={};foot=[]
def b(n,m,g=unit):
 if n not in B:B[n]=(Batch(),m,g)
 return B[n][0]
P=D['outlineLocal'];W=P[1][0];H=2.80;depth=4.55
def ring(P,M=.25):
 v=[]
 for a,c in zip(P,P[1:]+P[:1]):
  n=ceil(dist(a,c)/M)
  v.extend((a[0]+(c[0]-a[0])*j/n,a[1]+(c[1]-a[1])*j/n) for j in range(n))
 return v
def top(n,P,z,m,g=unit):
 V=[Vector((x,y,z)) for x,y in P]
 for tri in tessellate_polygon([V]):
  q=[V[k] if isinstance(k,int) else k for k in tri]
  if (q[1]-q[0]).cross(q[2]-q[0]).z<0:q=q[::-1]
  b(n,m,g).add(q,[(0,1,2)])
def band(n,P,z0,z1,m,g=unit,closed=True):
 N=len(P);b(n,m,g).add([(x,y,z) for z in [z0,z1] for x,y in P],
 [(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N if closed else N-1)])
F=ring(P);n=len(F)
L=[(x,y,grade(x,y)-.135) for x,y in F];foot.extend(L)
b('GroundedThinPlinthBottom',pale,ground).add(L+[(x,y,.19) for x,y in F],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
gradeRange=[min(grade(x,y) for x,y in F),max(grade(x,y) for x,y in F)]
band('SealedGraphiteOuterBox',P,.145,H,graphite)
top('FlatOpaqueRoof',P,H,roof)
cap=[(-.045,-.048),(W+.048,-.048),(W+.016,4.64),(.008,4.588)]
band('PhysicalRolledFlatRoofRim',cap,H-.08,H+.055,metal)
top('WeatherproofThinRoofCap',cap,H+.055,roof)
# Contrasting vertical end cheeks, finely spaced fascia seams, no replacements outside this exterior shell.
block=b('CharcoalFrontPanelDepth',graphite,front); block.box(.035,W-.044,-.071,.085,.19,2.598)
b('PublicRedLeftEndCarvedCheek',red[0],front).box(.021,.86,-.113,.055,.186,2.707)
b('PublicRedLeftReturnAtCorner',red[0],front).box(-.057,.091,.00,.86,.184,2.714)
b('PublicEndFrameCap',red[1],front).box(-.059,.05,.006,4.048,2.664,2.776)
b('PublicEndFrameCap',red[1],front).box(-.04,.099,4.012,4.121,.235,2.751)
b('FaceParapetShadow',silica,front).box(.891,W-.061,-.116,.020,2.510,2.689)
for x in [.119,.273,.426,.583,.737]:
 b('WavyOutdoorPanelSeams',red[2],front).box(x,x+.014,-.117,-.105,.205,2.684)
for x in [1.06,1.78,2.49,3.22,3.95,4.67,5.39]:
 b('LowerGraphitePanelSeams',dark,front).box(x,x+.014,-.088,-.065,.241,.895)
# Glazed outside band with separate opaque backing and outlined nonfunctional service panes.
for j,(a,c) in enumerate([(1.049,2.65),(2.83,4.10),(4.28,5.59)]):
 outline=b('OpaqueFrontWindowShadow',dark,front);outline.box(a-.042,c+.042,-.146,-.069,.894,2.314)
 b('VisibleBlueOpaqueFacadePanes'+str(j),glass[j],front).box(a+.037,c-.038,-.159,-.139,1.514,2.271)
 rail=b('ExteriorLightAluminiumWindowFrames',silver,front)
 rail.box(a-.024,c+.024,-.188,-.134,.917,.950)
 rail.box(a-.024,c+.024,-.191,-.135,1.463,1.501)
 for x in [a-.028,(a+c)*.5-.015,c-.006]:
  rail.box(x,x+.040,-.194,-.134,.922,1.483)
 for k in range(2):
  x=a+(c-a)*k*.5+.045;X=a+(c-a)*(k+1)*.5-.028
  b('OpaqueSlidingPaneAppearance'+str((j+k)%4),glass[(j+k)%4],front).box(x,X,-.184,-.146,.956,1.45)
b('SideSealedOpaqueGlassField',glass[1],front).box(-.062,.045,1.12,3.56,.940,2.307)
b('SideDarkArchitecturalFrame',dark,front).box(-.046,.047,1.10,3.60,.895,2.377)
b('SideSealedOpaqueGlassField',glass[0],front).box(-.078,-.050,1.154,3.541,.953,2.302)
b('OutsideSillSeries',silver,front).box(-.10,.048,1.12,3.55,.931,.971)
for y in [1.143,2.35,3.53]: b('OutsideSillSeries',silver,front).box(-.107,-.067,y,y+.035,.982,2.316)
for y in [1.01,1.94,2.88,3.81]:
 b('UnembellishedSidePanelSeams',silica).box(-.021,.041,y-.02,y,.318,.862)
# Red canopy fabric is a fixed exterior surface and trim, not an operating assembly.
ax=.969;bx=5.69;y0=-.131;y1=-.58
sections=18;v=[];f=[]
for j in range(sections+1):
 t=j/sections; y=y0+(y1-y0)*t; z=2.58-.165*t-.032*sin(pi*t)
 v.extend([(ax,y,z),(bx,y,z),(ax,y,z-.031),(bx,y,z-.031)])
for t in range(sections):
 j=t*4
 f.extend([(j+1,j,j+4,j+5),(j+2,j+3,j+7,j+6),(j,j+2,j+6,j+4),(j+3,j+1,j+5,j+7)])
f.extend([(0,1,3,2),(4*sections,4*sections+2,4*sections+3,4*sections+1)])
mesh('NajeongCampInfo_BowedRedFacadeCanopy',v,f,redcloth,front,True)
b('BrushedLowCanopyLip',red[1],front).box(ax-.016,bx+.016,-.604,-.547,2.367,2.428)
b('InertMetalHeaderTrim',metal,front).box(ax-.022,bx+.021,-.167,-.092,2.552,2.624)
b('NeutralPublicWindowNamePanel',graphite,front).box(4.10,5.65,-.172,-.121,2.193,2.346)
b('NeutralPublicEndNamePanel',graphite,front).box(-.076,.010,1.185,3.86,2.331,2.654)
def title(n,text,x,y,z,w,h,side=False):
 d=bpy.data.curves.new(n,'FONT');d.font=bpy.data.fonts.load(os.getenv('NAJEONG_CAMP_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),check_existing=True)
 d.body=text;d.align_x='CENTER';d.align_y='CENTER';d.resolution_u=5;d.extrude=.004
 o=bpy.data.objects.new(n,d);front.objects.link(o);o.data.materials.append(letter);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 mx,my,_=o.dimensions
 for p in o.data.vertices:
  U,V,A=p.co;p.co=(x-A,y-U*w/mx,z+V*h/my) if side else (x+U*w/mx,y-A,z+V*h/my)
title('NajeongCampInfo_ObservedFrontKoreanLetters','캠핑장 안내실',4.885,-.180,2.269,1.359,.102)
title('NajeongCampInfo_ObservedSideKoreanLetters','캠핑장 안내실',-.084,2.528,2.482,2.31,.209,True)
for f in list(bpy.data.fonts):
 if f.filepath.endswith(('.ttc','.ttf','.otf')):bpy.data.fonts.remove(f,do_unlink=True)
for n,(g,m,c) in B.items():g.mesh('NajeongCampInfo_'+n,m,c)
blockade=[(.45,.75),(1.23,1.25),(1.52,1.8),(2.28,2.02),(3.25,1.27),(3.94,1.8),(4.57,2.07),(5.09,1.34),(5.63,.74)]
casing=[(x,y) for x in [1.35,2.5,3.3,4.25,5.3] for y in [-.49,-.29]]
for q in D['stage']:
 ob=mesh('ExistingContext_'+q['name'],q['v'],q['f'],{'ground':skyTerrain,'shore':skyShore,'sea':skySea}[q['kind']],ctx,True)
 if q['kind']=='ground':
  me=ob.data;att=me.color_attributes.new(name='Actual coastal terrain tint',type='FLOAT_COLOR',domain='POINT')
  for i,rgb in enumerate(q['cols']):att.data[i].color=(*rgb,1)
  me.normals_split_custom_set_from_vertices(q['normals'])
  nt=skyTerrain.node_tree; node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name=att.name
  nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
def camera(n,p,t,l):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=l;d.clip_end=1200;return o
shots=[('facade',(2.72,-10.3,2.40),(2.85,.55,1.63),45),('corner',(-3.45,-7.8,2.72),(2.4,1.55,1.66),39)]
cams=[(n,camera(n,p,t,l)) for n,p,t,l in shots]
sun=bpy.data.lights.new('Clear afternoon sun','SUN');o=bpy.data.objects.new(sun.name,sun);rig.objects.link(o);sun.energy=3.4;sun.angle=.15;o.rotation_euler=(.40,-.63,-.41)
scene.world=bpy.data.worlds.new('Exterior cool sky');scene.world.use_nodes=True;a=scene.world.node_tree.nodes['Background'];a.inputs[0].default_value=(.688,.796,.99,1);a.inputs[1].default_value=.76
scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=False
scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94;scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'najeong-camp-info-exterior.blend').resolve()),compress=True)
for n,k in ([] if '--mesh-only' in args else cams):
 scene.camera=k;scene.render.filepath=str((out/f'najeong-camp-info-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
ANCHOR=D['anchor'];origin=bpy.data.objects.new('NajeongCampInfo_WorldOriginMetersToKilometers',None);unit.objects.link(origin)
origin.matrix_world=Matrix.Translation(Vector((ANCHOR[0]/1000,ANCHOR[1]/1000,Z/1000))) @ Matrix.Rotation(YAW,4,'Z') @ Matrix.Scale(.001,4)
for ob in [*scene.objects]:
 if ob.type=='MESH':
  m=ob.matrix_basis.copy();ob.parent=origin;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=m
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'najeong-camp-info-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'najeong-camp-info-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W(x,y,z):return [(ANCHOR[0]+C0*x-S0*y)/1000,(Z+z)/1000,-(ANCHOR[1]+S0*x+C0*y)/1000]
json.dump(dict(name='나정고운모래해변 오토캠핑장 · 캠핑장 안내실',anchorWgs84=D['facadeAnchorWgs84'],tourismSitePin=D["tourismSitePin"],osmWay=D['osmWay'],registrationCorrection=D.get('registrationCorrection'),anchorWorld=W(0,0,0),anchorMeters=[*ANCHOR,Z],yaw=YAW,shots=[dict(id=n,camera=W(*p),target=W(*t)) for n,p,t,l in shots],foundationSamples=foot,windowSamples=blockade,casingSamples=casing,outlineLocal=P,terrainLayer=D["baseLayer"],campSiteWay=D["campSiteWay"],footingRangeMetres=gradeRange,groundCuts=[],routeAdded=False,interiorAdded=False),open(out/'najeong-camp-info-placement.json','w'),ensure_ascii=False,separators=(',',':'))
