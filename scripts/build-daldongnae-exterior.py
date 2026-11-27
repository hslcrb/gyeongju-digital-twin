"""Build the photo-referenced exterior exhibit vignettes at the official Hadong location."""
import bpy,sys,random,math,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree

root=Path(__file__).resolve().parents[1];out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
data=json.loads((root/'data/daldongnae-ground.json').read_text());terrain=BVHTree.FromPolygons(data['v'],data['f'],all_triangles=True)
E,N=9138.845185160211,-3153.706942849809
yaw=math.radians(7)
c,s=math.cos(yaw),math.sin(yaw)
def height(x,y):
 p=terrain.ray_cast((x*c-y*s,x*s+y*c,600),(0,0,-1),750)[0]
 if p is None:raise ValueError((x,y))
 return p.z
z0=height(0,0)
def z(x,y):return height(x,y)-z0

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def coll(name):
 a=bpy.data.collections.new(name);scene.collection.children.link(a);return a
central=coll('01 · 공개 도착 마당과 국기 입면')
street=coll('02 · 장수약국 앞 경사 전시 골목')
details=coll('03 · 공개 소품과 글자 메시')
mats={}
rng=random.Random(21608)
def mat(k,h,rough=.74,metal=0):
 r=tuple(a/255/12.92 if a/255<.04045 else ((a/255+.055)/1.055)**2.4 for a in bytes.fromhex(h));m=bpy.data.materials.new(k)
 m.use_nodes=True;m.diffuse_color=(*r,1);p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*r,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 mats[k]=m
for k,v in dict(timber='634339',darkwood='342C27',fadedwood='826758',plaster='CCBDA4',ochre='DDC781',brick='934A36',brick2='A85D43',slate='494C46',slate_edge='303831',cap='5C5145',steel='585955',stucco='C2B398',red='AB4035',blue='3F6586',white='E5DFCA',black='231F1A',leaf='4D7661',gold='D4AC4A',glass='41544E',gravel='918575',ground='A09984',rock='887E6F',pot='663C2E',pot2='996148',paper='C8BA9A',shadow='221D19',ropes='362B25',gray='B7ABA0').items():mat(k,v,.38 if k in ['glass','steel','pot'] else .82,.21 if k=='steel' else 0)
buffer={}
def mesh(k,m,V,F,g=central):
 key=(k,m,g);v,f=buffer.setdefault(key,([],[]));off=len(v);v.extend(V);f.extend(tuple(i+off for i in q) for q in F)
def face(k,m,v,g=central):mesh(k,m,v,[tuple(range(len(v)))],g)
def box(k,m,x,y,h,dx,dy,dz,g=central):
 vv=[(x+a*dx/2,y+b*dy/2,h+d*dz/2) for a,b,d in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 mesh(k,m,vv,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],g)
def beam(k,m,a,b,w,d=None,g=central):
 a,b=Vector(a),Vector(b);q=(b-a).normalized()
 u=q.cross(Vector((0,0,1)))
 if u.length<.005:u=q.cross(Vector((0,1,0)))
 u.normalize();v=q.cross(u)
 vv=[tuple(P+i*w/2*u+j*(d or w)/2*v) for P in [a,b] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 mesh(k,m,vv,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],g)
def terrain_patch(k,m,coords,g):
 D=.035
 face(k,m,[(x,y,z(x,y)+D) for x,y in coords],g)
 for (ax,ay),(bx,by) in zip(coords,coords[1:]+coords[:1]):
  face(k,m,[(ax,ay,z(ax,ay)+D),(ax,ay,z(ax,ay)-.047),(bx,by,z(bx,by)-.047),(bx,by,z(bx,by)+D)],g)
def foundation(k,m,x,y,wx,dy,top,g):
 points=[(x-wx/2,y-dy/2),(x+wx/2,y-dy/2),(x+wx/2,y+dy/2),(x-wx/2,y+dy/2)]
 for A,B in zip(points,points[1:]+points[:1]):
  p,q=A;u,v=B
  face(k,m,[(p,q,min(z(p,q)-.19,top-.08)),(u,v,min(z(u,v)-.19,top-.08)),(u,v,top),(p,q,top)],g)
def body(k,m,x,y,wx,dy,base,h,g):
 foundation(k+' 접지 돌림','cap',x,y,wx,dy,base,g)
 box(k,m,x,y,base+h*.5,wx,dy,h,g)
def roof(k,x,y,w,d,h,r,g):
 # Continuous bowed tile slopes with raised eave corners. Sub-segments keep the ridge readable at eye level.
 def P(u,v):
  return (x+u*w*.5,y+v*d*.5,h+r*(1-abs(v))**1.45+.27*abs(u)**3*abs(v)**2-.13*abs(v))
 u=[i/6-1 for i in range(13)];v=[-1,-.81,-.55,-.26,0,.26,.55,.81,1]
 for a,b in zip(u,u[1:]):
  for f,t in zip(v,v[1:]):
   face(k,'slate',[P(a,f),P(b,f),P(b,t),P(a,t)],g)
 for side in [-1,1]:
  for i in range(27):
   a,b=-1+i*2/27,-1+(i+1)*2/27
   beam(k+' 처마','slate_edge',P(a,side),P(b,side),.16,.16,g)
  for i in range(41):
   a=-1+i*.05
   for v0,v1 in zip([0,side*.26,side*.55,side*.81],[side*.26,side*.55,side*.81,side]):
    beam(k+' 기와골','slate_edge',P(a,v0),P(a,v1),.044,.041,g)
 beam(k+' 용마루','slate_edge',P(-1,0),P(1,0),.26,.26,g)
# Text is converted to mesh. GLB contains no font assets and no photos.
font=next((Path(p) for p in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if Path(p).is_file()),None)
assert font,'Install Noto Sans CJK first'
font=bpy.data.fonts.load(str(font));labels=[]
def text(label,x,y,h,width,ma='black',g=details,where='south'):
 curve=bpy.data.curves.new(label,'FONT');curve.body=label;curve.font=font;curve.align_x='CENTER';curve.align_y='CENTER';curve.size=1;curve.extrude=.007;curve.resolution_u=3
 o=bpy.data.objects.new('글자 · '+label,curve);g.objects.link(o)
 with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o],selected_editable_objects=[o]):
  o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
 o.select_set(False);o.data.materials.append(mats[ma])
 xs=[v.co.x for v in o.data.vertices]
 if max(xs)-min(xs)<1.e-5:raise ValueError(label)
 scale=width/(max(xs)-min(xs))
 for v in o.data.vertices:
  a,b,d=v.co;v.co=(x+a*scale,y-d,h+b*scale) if where=='south' else (x-d,y-a*scale,h+b*scale)
 labels.append(o)
# Local exterior limits, no parking reconstruction, public traffic road changes or interior.
zA=z(-1,-3.5)+.47
body('깃발 건물 공개 외벽','fadedwood',-1,2,15.8,11,zA,5.57,central)
for X in [-8.85,-5,-.75,3.5,6.83]:box('외벽 기둥 모서리','darkwood',X,-3.57,zA+2.72,.22,.17,5.45)
face('현대 전시 건물 붉은 삼각 박공','brick',[(-8.9,-3.51,zA+5.54),(6.9,-3.51,zA+5.54),(-1,-3.51,zA+7.54)])
# Main building ridge runs north/south. Rotation swaps dimensions; stays independent of attribution.
roof('기와 본채',-1,2,12.1,17.2,zA+5.57,1.87,central)
# Replace roof axis while keeping entrance reference and limits: rotate generated roof coordinates.
for (k,m,g),(v,f) in buffer.items():
 if not k.startswith('기와 본채'):continue
 v[:]=[(-1-(Y-2),2+(X+1),Z) for X,Y,Z in v]
# The photo displays a white Taegeuk panel and separate green movement-panel side-by-side.
def stripe(k,m,x0,x1,y,zlo,zhi,g=central):
 face(k,m,[(x0,y,zlo),(x1,y,zlo),(x1,y,zhi),(x0,y,zhi)],g)
stripe('태극기 직사각형 판','white',-6.94,-.66,-3.68,zA+2.79,zA+5.11)
stripe('녹색 새마을 기 표지판','leaf',-.61,4.06,-3.68,zA+2.79,zA+5.11)
def disk(k,m,x,y,zz,r,g=details):
 face(k,m,[(x+r*math.cos(i*math.tau/36),y,zz+r*math.sin(i*math.tau/36)) for i in range(36)],g)
def tae(k,x,y,zz,r):
 # Two half-discs and two inset circular lobes give an unobscured red-over-blue taegeuk.
 for label,M,start in [('위','red',0),('아래','blue',math.pi)]:
  face(k+label,M,[(x,y,zz)]+[(x+r*math.cos(start+i*math.pi/28),y,zz+r*math.sin(start+i*math.pi/28)) for i in range(29)],details)
 disk(k+' 붉은 굽이','red',x+r*.5,y-.002,zz,r*.5)
 disk(k+' 푸른 굽이','blue',x-r*.5,y-.002,zz,r*.5)
 for cx,cz,phi,broken in [(x-1.58,zz+.73,-.69,()),(x+1.58,zz-.73,-.69,(0,1,2)),(x+1.58,zz+.73,.69,(0,2)),(x-1.58,zz-.73,.69,(1,))]:
  for j in range(3):
   for a,b in ([(-.42,-.05),(.05,.42)] if j in broken else [(-.42,.42)]):
    l=(j-1)*.16
    A=(cx+a*math.cos(phi)-l*math.sin(phi),y-.004,cz+a*math.sin(phi)+l*math.cos(phi))
    B=(cx+b*math.cos(phi)-l*math.sin(phi),y-.004,cz+b*math.sin(phi)+l*math.cos(phi))
    beam(k+' 네 모서리 괘','black',A,B,.089,.013,details)
tae('태극기 패널',-3.79,-3.701,zA+3.97,.73)
disk('새마을 기 황색 도안 바탕','gold',1.73,-3.704,zA+4.13,.64)
for i in [-1,1]:
 u=[(1.73,zA+3.65),(1.73+i*.42,zA+4.21),(1.73+i*.08,zA+4.10),(1.73+i*.11,zA+4.54)]
 face('새마을 기 잎 무늬','leaf',[(a,-3.713,b) for a,b in u],details)
text('새 마 을',1.76,-3.732,zA+3.19,2.61,'white')
for j,x in enumerate([-7.3,-5.8,-3.8,-1.6,1.1,3.45,5.5]):
 box('마당 공개 창문','darkwood',x,-3.62,zA+1.12,1.17,.17,1.65)
 stripe('낡은 유리와 판재','glass',x-.46,x+.46,-3.716,zA+.42,zA+1.81)
 box('낡은 창틀 가로줄','fadedwood',x,-3.742,zA+1.3,.96,.055,.046)
 for i in [.0,.34,.68]:
  px=x-.41+i*.8
  box('색이 바랜 포스터 종이','paper',px,-3.795,zA+1.94+(j%3)*.05,.23,.024,.37)
# Small public plaza and limited gravel spread. The test checks surface contact.
for x in range(-12,12,2):
 for y in range(-16,-4,2):
  if x in (4,6,8) and y in (-10,-8,-6):continue  # leave lane tiles sole ownership
  terrain_patch('마당 자갈 격자', 'gravel',[(x,y),(x+2,y),(x+2,y+2),(x,y+2)],central)
# Controlled silhouette sample of the bowls and jars visible in city photos.
def vessel(k,m,x,y,zb,scale,g=details,n=12):
 r=[(.0,.52),(.1,.68),(.38,1.),(.7,.82),(.82,.58),(.86,.58),(.88,.38),(.72,.34)]
 V=[]
 for zz,t in r:
  V+= [(x+scale*t*.45*math.cos(j*math.tau/n),y+scale*t*.45*math.sin(j*math.tau/n),zb+scale*zz) for j in range(n)]
 faces=[tuple(reversed(range(n)))]
 for a in range(len(r)-1):
  for j in range(n):q=a*n+j;t=a*n+(j+1)%n;faces.append((q,t,t+n,q+n))
 mesh(k,m,V,faces,g)
for i in range(15):
 x=rng.uniform(4,9.7);y=rng.uniform(-12,-7.2)
 vessel('광장 옹기 소품','pot' if i%3 else 'pot2',x,y,z(x,y)+.04,rng.uniform(.29,.91))
for i in range(12):
 x=2+i*.7;y=-12.6+.085*(i-5)**2
 vessel('마당 둥근 돌 경계','rock',x,y,z(x,y)-.09,rng.uniform(.26,.44),n=9)
# Pharmacy is a photo-reading of the publicly visible exhibit front, not an operating pharmacy.
x,y=14,4.5
zB=z(x,y-3.15)+.36
body('장수약국 황토색 이층 외피','ochre',x,y,8.1,6.3,zB,5.12,street)
box('약국 낮은 판넬 지붕','slate',x,y,zB+5.24,8.49,6.69,.27,street)
box('약국 1층 회벽','plaster',x,y-3.18,zB+1.45,8.14,.18,2.94,street)
box('약국 1층 함석 차양','darkwood',x,y-3.77,zB+2.9,8.39,1.08,.20,street)
for i in range(5):
 px=x-3.18+i*1.56
 for zh,ww,hh,M in [(zB+1.33,1.38,2.27,'fadedwood'),(zB+4.08,1.32,1.26,'timber')]:
  box('약국 나무창 격자',M,px,y-3.31,zh,ww,.11,hh,street)
  stripe('약국 빛바랜 유리','glass',px-ww*.417,px+ww*.417,y-3.375,zh-hh*.41,zh+hh*.41,street)
  for q in [-ww*.19,ww*.19]:
   box('약국 창틀 세로살','timber',px+q,y-3.397,zh,.043,.034,hh*.86,street)
box('약국 공개 간판 판','paper',x-1.72,y-3.46,zB+3.21,3.72,.09,.61,street);text('장수약국',x-1.72,y-3.52,zB+3.19,3.18)
box('약국 세로 현판','white',x+1.12,y-3.61,zB+1.39,.43,.06,1.96,street)
for i,ch in enumerate('한약조제'):text(ch,x+1.12,y-3.67,zB+2.02-i*.40,.32)
for xo in [10.8,12.2,14.3]:
 for h in [zB+.51,zB+.91,zB+1.24]:
  box('약국 창문 안쪽 불투명 진열선','cap',xo,y-3.264,h,1.06,.038,.039,street)
# Exterior exhibit lane only: strips follow real project surface and include parts suggested by official photos.
for j in range(9):
 yy=-9+j*2
 for u,v in [(5.85,7.85),(7.85,9.85)]:
  terrain_patch('경사 골목 포장','ground',[(u,yy),(v,yy),(v,yy+2),(u,yy+2)],street)
for i in range(11):
 xx=5.4;yy=-1.6+i*.79;g=z(xx,yy)
 box('골목 옆 낮은 줄눈 돌담','rock',xx,yy,g+.39,.47,.76,.82,street)
 for h in [.1,.46]:
  box('골목 돌담 줄눈','cap',xx+.24,yy,g+h,.024,.77,.026,street)
for x,y in [(8.75,-4.8),(10.1,9.7)]:
 g=z(x,y)
 beam('거리 전신주','timber',(x,y,g-.08),(x,y,g+5.8),.24,.23,street)
 beam('거리 전신주 가로대','timber',(x-.55,y,g+5.35),(x+.48,y,g+5.35),.105,.085,street)
pts=[]
for i in range(12):
 t=i/11;x=8.75+1.35*t;y=-4.8+14.5*t;h=(1-t)*(z(8.75,-4.8)+5.45)+t*(z(10.1,9.7)+5.45)-.78*math.sin(math.pi*t)
 pts.append((x,y,h))
for a,b in zip(pts,pts[1:]):beam('거리 처진 전화선','ropes',a,b,.027,.027,street)
# Batch by authored semantic label and material; all visible components are meshes.
for (name,mat_,group),(vertices,faces) in buffer.items():
 d=bpy.data.meshes.new(name);d.from_pydata(vertices,[],faces);d.update()
 o=bpy.data.objects.new(name,d);group.objects.link(o);d.materials.append(mats[mat_])
 if '옹기' in name:
  for f in d.polygons:f.use_smooth=True
scene['site']='경주시 보불로 216-8 · 추억의 달동네 공개 전시세트 외관'
scene['placement']=[E,N,z0,yaw]
scene['source_scope']='Visible plaza and representative outdoor alley only. No measured buildings, operation, interior or complete lot map.'
bpy.ops.wm.save_as_mainfile(filepath=str((out/'daldongnae-exterior.blend').resolve()),compress=True)
# Keep Blender source editable in metres; world translation and scale live on glTF parent.
o=bpy.data.objects.new('Daldongnae placement root',None);scene.collection.objects.link(o)
for other in list(scene.objects):
 if other.type=='MESH':other.parent=o
o.location=(E*.001,N*.001,z0*.001);o.scale=(.001,)*3;o.rotation_euler.z=yaw
bpy.ops.export_scene.gltf(filepath=str((out/'daldongnae-exterior-raw.glb').resolve()),export_format='GLB',export_yup=True,export_apply=False)
report={'anchorWorld':[E*.001,z0*.001,-N*.001],'orientationDeg':math.degrees(yaw),'coordinateSource':'https://www.gyeongju.go.kr/tour/page.do?area_uid=82&cmd=2&code_uid=1015&listType=&mnu_uid=4717&pageNo=2&sortKwd=&srchKwd=', 'latLon':[35.80362197258351,129.31226004921962], 'scope':'Photo-referenced exterior vignettes, approximate meter footprint; no full campus survey.'}
(out/'daldongnae-placement.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(report)
