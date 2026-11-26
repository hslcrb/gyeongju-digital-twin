"""Editable mesh of one public façade, attached to existing local city terrain."""
import argparse,importlib.util,json,math,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
A='seongdong-market-entrance'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','out','ground-script','font'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('g',a.ground_script);G=importlib.util.module_from_spec(sp);sp.loader.exec_module(G)
terrain=G.from_asset(a.terrain,lambda n:n.startswith('terrain'))
lon,lat=d['centerLonLat'];mlon,mlat=d['originLonLat']
X,Y=(lon-mlon)*111194.926644559*math.cos(math.radians(mlat)),(lat-mlat)*111194.926644559
q=math.radians(d['outwardBearingClockwiseFromNorthDeg']);s,c=math.sin(q),math.cos(q)
def en(x,y): return -x*c-y*s,x*s-y*c
def ground(x,y):
 e,n=en(x,y)
 h=terrain.ray_cast((X+e,Y+n,2500),(0,0,-1),4000)[0]
 if h is None:raise ValueError((x,y))
 return h.z
Z=ground(0,0)
root=bpy.data.objects.new('seongdong-market-entrance-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['public_arch_label']=d['publicArchLabel'];root['scope']='one public gate exterior with short facade return, no shops or interior'
root['market_area_context_way']=str(d['osmMarketWay']);root['actual_dimensions_surveyed']=False
M={}
for k,col,metal,r in [
 ('azure',(.023,.179,.498),.22,.47),('blueEdge',(.017,.110,.269),.40,.52),('blueSeam',(.019,.139,.365),.3,.61),
 ('orange',(.690,.076,.023),.06,.55),('golden',(.934,.488,.041),.02,.57),('goldShadow',(.707,.346,.025),.08,.65),
 ('ivory',(.84,.823,.702),.05,.59),('white',(.94,.949,.881),.06,.49),('metal',(.269,.288,.280),.62,.61),
 ('paleMetal',(.511,.535,.500),.61,.52),('darkSteel',(.081,.124,.127),.64,.63),('warmGrey',(.41,.379,.302),.14,.74),
 ('rimGold',(.936,.740,.189),.25,.53),('ink',(.070,.075,.066),.02,.65),('redInk',(.635,.050,.029),.03,.66),
 ('mintCoat',(.050,.385,.546),.02,.65),('pinkCoat',(.651,.127,.352),.03,.67),('flesh',(.895,.660,.376),.0,.71),
 ('pearlAccent',(.730,.778,.811),.2,.52),('seam',(.248,.248,.214),.2,.73)]:
 m=bpy.data.materials.new(k);m.diffuse_color=(*col,1);m.use_nodes=True
 b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=r;M[k]=m
class Batch:
 def __init__(self):self.v=[];self.f=[];self.m=[]
 def add(self,v,f,k,sm=False):
  off=len(self.v);self.v+=v
  for t in f:self.f.append(tuple(off+i for i in t));self.m.append((k,sm))
 def extr(self,p,front,back,k):
  n=len(p);a=sum(p[j][0]*p[(j+1)%n][1]-p[(j+1)%n][0]*p[j][1] for j in range(n))
  if a<0:p=list(reversed(p))
  v=[(x,y,z) for y in [front,back] for x,z in p]
  self.add(v,[tuple(range(n)),tuple(reversed(range(n,n*2)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],k)
 def box(self,x,y,z,w,l,h,k):
  self.extr([(x-w/2,z-h/2),(x+w/2,z-h/2),(x+w/2,z+h/2),(x-w/2,z+h/2)],y-l/2,y+l/2,k)
 def oval(self,x,z,rx,rz,front,back,k,n=32,angle=0):
  c,s=math.cos(angle),math.sin(angle);P=[]
  for j in range(n):
   q=math.tau*j/n;U,V=rx*math.cos(q),rz*math.sin(q);P.append((x+U*c-V*s,z+U*s+V*c))
  self.extr(P,front,back,k)
 def bar(self,p,q,w,front,back,k):
  X,Z=p;U,V=q;dx,dz=U-X,V-Z;size=math.hypot(dx,dz);x,z=-dz/size*w/2,dx/size*w/2
  self.extr([(X+x,Z+z),(X-x,Z-z),(U-x,V-z),(U+x,V+z)],front,back,k)
 def emit(self,name,**extras):
  vs=[]
  for x,y,z in self.v:
   E,N=en(x,y);vs.append((E*.001,N*.001,z*.001))
  me=bpy.data.meshes.new(name);me.from_pydata(vs,[],self.f);me.update()
  o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=root
  keys=list(dict.fromkeys(k for k,_ in self.m))
  for k in keys:me.materials.append(M[k])
  for poly,(k,sm) in zip(me.polygons,self.m):poly.material_index=keys.index(k);poly.use_smooth=sm
  for k,v in extras.items():o[k]=v
  return o

# Two narrow post bases sit on existing actual DSM; no road, slab, or bay is exported.
B=Batch();contacts=[];columns=[-2.014,2.014]
for j,x in enumerate(columns):
 base=ground(x,.11)-Z
 E,N=en(x,.11);contacts.append([X+E,Y+N,base+Z])
 B.box(x,.11,(base+3.32)*.5,.344,.393,3.32-base,'metal')
 B.box(x,.085,base+.111,.443,.49,.228,'warmGrey')
 B.box(x-.145,.11,(base+3.32)*.5,.042,.434,3.32-base,'darkSteel')
 B.box(x+.144,.11,(base+3.32)*.5,.039,.430,3.32-base,'paleMetal')
 for z in [base+.25,2.54,2.92]:
  for off in [-.114,.114]:B.oval(x+off,z,.024,.024,-.100,-.09,'paleMetal',12)
B.emit('Seongdong_Portal_Paired_Posts',surveyed=False)
B=Batch();B.box(0,.060,3.14,4.56,.57,.182,'metal')
B.box(0,-.24,3.218,4.58,.11,.087,'warmGrey')
B.box(0,-.30,3.13,4.57,.065,.039,'paleMetal')
for i in range(49):
 x=(i-24)*.092
 B.box(x,-.009,3.066,.093,.557,.032,'paleMetal' if i%5 else 'warmGrey')
 B.box(x+.038,-.011,3.045,.016,.566,.035,'darkSteel')
B.emit('Seongdong_Corrugated_Public_Entrance_Eave',clear_opening_m=3.67)
# Evenly spaced ivory upper louvres; golden lower fascia and inset face perimeter.
def zz(x):return 5.545-1.435*(abs(x)/2.289)**2.08
def zi(x):return zz(x)-.438-.070*(abs(x)/2.289)**2
B=Batch()
P=[(-2.17,3.27),(2.17,3.27)]+[(2.17-4.34*j/54,zi(2.17-4.34*j/54)+.094) for j in range(55)]
B.extr(P,-.046,.112,'ivory')
for i in range(15):
 z=3.45+.112*i
 xx=min(2.16,2.29*max(.0,(5.093-z)/1.54)**(1/2.08))
 if xx<.08:continue
 B.box(0,-.052,z,2*xx,.023,.018,'paleMetal')
B.emit('Seongdong_Upper_Ivory_Metal_Louvres')
B=Batch()
for j in range(6):
 x1=-2.176+4.352*j/6;x2=-2.176+4.352*(j+1)/6
 pp=[(x1+.008,3.278),(x2-.008,3.278),(x2-.008,4.27+.036*x2),(x1+.008,4.27+.036*x1)]
 B.extr(pp,-.093,-.040,'golden')
B.box(0,-.09,3.288,4.366,.038,.044,'goldShadow')
# Small floral accents under and beside clock graphics, not raster copy.
for x,z,r in [(-1.89,3.49,.052),(-1.77,4.051,.061),(-1.08,3.63,.038),(-.34,3.50,.047),(.36,3.78,.056),(.90,3.43,.046),(1.71,3.57,.044),(1.86,4.13,.071),(2.04,3.54,.061)]:
 for j in range(6):
  t=math.tau*j/6;B.oval(x+math.cos(t)*r*.54,z+math.sin(t)*r*.54,r*.41,r*.41,-.105,-.091,'rimGold',8)
 B.oval(x,z,r*.34,r*.34,-.108,-.090,'ivory',12)
B.emit('Seongdong_Golden_Greeting_Fascia')
B=Batch()
for j in range(64):
 x=-2.28+4.56*j/64;u=-2.28+4.56*(j+1)/64
 B.extr([(x,zi(x)),(u,zi(u)),(u,zz(u)),(x,zz(x))],-.238,-.036,'azure')
 B.bar((x,zi(x)),(u,zi(u)),.025,-.251,-.221,'blueEdge')
 if j%8==0:B.bar((x,zi(x)+.028),(x,zz(x)-.021),.010,-.247,-.232,'blueSeam')
for sg in [-1,1]:
 P=[(sg*x,z) for x,z in [(1.77,3.946),(2.288,3.965),(2.287,4.73),(2.226,4.701),(2.192,4.474),(2.061,4.236),(1.815,4.105)]]
 B.extr(P,-.257,-.024,'orange')
 B.bar((sg*1.82,3.947),(sg*2.25,3.964),.041,-.277,-.233,'goldShadow')
B.emit('Seongdong_Azure_Crest_And_Orange_Endcaps',lettering=d['publicArchLabel'],height_m_estimated=5.545)
# An external clock face with a fixed decorative hand pose; no actual clock mechanisms.
B=Batch();cx,cz=.018,4.474
B.oval(cx,cz,.475,.475,-.228,-.04,'darkSteel',80)
B.oval(cx,cz,.451,.451,-.248,-.202,'azure',80)
B.oval(cx,cz,.355,.355,-.266,-.223,'ivory',80)
B.oval(cx,cz,.025,.025,-.298,-.263,'darkSteel',28)
for j in range(60):
 a0=math.tau*j/60;r0=.306 if j%5==0 else .326
 B.bar((cx+math.sin(a0)*r0,cz+math.cos(a0)*r0),(cx+math.sin(a0)*.344,cz+math.cos(a0)*.344),.015 if j%5==0 else .008,-.276,-.261,'darkSteel')
for deg,L,w in [(112,.250,.022),(-63,.177,.026),(167,.268,.008)]:
 t=math.radians(deg)
 B.bar((cx-.049*math.sin(t),cz-.049*math.cos(t)),(cx+math.sin(t)*L,cz+math.cos(t)*L),w,-.302,-.271,'darkSteel' if w>.012 else 'redInk')
B.emit('Seongdong_Analog_Clock_Exterior',fixed_visual_only=True)
# Stylized relief accents, hand-built from generic geometric crown and garment shapes.
B=Batch()
for sg in [-1,1]:
 x=sg*.94;z=4.28;coat='pinkCoat' if sg>0 else 'mintCoat'
 B.oval(x,z-.13,.252,.256,-.133,-.094,'blueEdge' if sg<0 else 'redInk',32,sg*.18)
 B.oval(x,z-.12,.233,.227,-.149,-.13,coat,32,sg*.18)
 B.oval(x+sg*.044,z+.151,.232,.247,-.169,-.134,'warmGrey',34,sg*.18)
 B.oval(x+sg*.033,z+.145,.211,.224,-.185,-.169,'flesh',34,sg*.18)
 B.oval(x-sg*.023,z+.182,.026,.015,-.195,-.172,'ink',15)
 B.oval(x+sg*.105,z+.164,.026,.013,-.195,-.173,'ink',15)
 B.bar((x-sg*.045,z+.062),(x+sg*.044,z+.041),.013,-.195,-.170,'warmGrey')
 B.oval(x+sg*.245,z+.207,.089,.116,-.151,-.105,'flesh',26)
 B.bar((x+sg*.237,z+.23),(x+sg*.230,z+.336),.042,-.174,-.142,'flesh')
 B.extr([(x-.197,z+.293),(x+.217,z+.239),(x+.168,z+.427),(x+.094,z+.369),(x+.034,z+.438),(x-.015,z+.372),(x-.118,z+.438)],-.192,-.159,'rimGold')
 for i in range(3):B.oval(x+(i-1)*.101,z+.325,.021,.020,-.206,-.191,coat,12)
 B.bar((x-.13,z-.05),(x+.082,z-.15),.015,-.164,-.146,'ivory')
B.emit('Seongdong_Graphic_Crown_Motifs_Interpretive',no_original_artwork=True)
# Only the exterior riveted edge of the barrel canopy; no arcade bay, floor, or vendor objects.
B=Batch();width=3.70
def crest(x):return 2.92+.44*max(0,1-(x/(width/2))**2)
for j in range(28):
 x=width*(j/28-.5);u=width*((j+1)/28-.5);P=[(x,.11,crest(x)),(u,.11,crest(u)),(u,.82,crest(u)),(x,.82,crest(x))]
 B.add(P,[(0,1,2,3),(3,2,1,0)],'paleMetal' if j%3==0 else 'darkSteel',True)
 for y in [.16,.76]:B.bar((x,crest(x)-.015),(u,crest(u)-.015),.034,y-.022,y+.022,'metal')
 B.box(x,.46,crest(x)-.015,.016,.705,.017,'seam')
B.emit('Seongdong_Public_Canopy_Lip_Only',return_m=.82)

# Actual displayed text made of thick mesh from an installed Korean outline font.
font=bpy.data.fonts.load(str(a.font.resolve()))
def txt(body,x,y,z,size,k,tilt=0,extrude=.014):
 C=bpy.data.curves.new(body,'FONT');C.body=body;C.font=font;C.size=size;C.align_x='CENTER';C.align_y='CENTER'
 C.extrude=extrude;C.resolution_u=5;C.materials.append(M[k])
 ob=bpy.data.objects.new(f'Seongdong_Glyph_{body}',C);bpy.context.collection.objects.link(ob);ob.parent=root
 e,n=en(x,y);sc,cc=math.sin(tilt),math.cos(tilt)
 # Font x is screen right; font y is up; font z extrudes toward the public-facing north.
 f=Matrix((( -c*cc,c*sc,s,e), (s*cc,-s*sc,c,n), (sc,cc,0,z), (0,0,0,1)))
 f.translation=f.translation*.001;ob.matrix_basis=f@Matrix.Scale(.001,4)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 bpy.ops.object.convert(target='MESH');ob.select_set(False)
 return ob
xs=[-1.690,-1.036,-.355,.355,1.036,1.690]
for j,(x,k) in enumerate(zip(xs,d['publicArchLabel'])):
 tilt=math.atan2(zz(x+.02)-zz(x-.02),.04)*.80
 txt(k,x,-.268,(zz(x)+zi(x))*.5,.658,'white',tilt,.022)['heading_index']=j
for sg,body in zip([-1,1],d['publicGreeting']):
 txt(body,sg*1.105,-.118,3.690,.620,'ivory',sg*.032,.012)
 txt(body,sg*1.105,-.141,3.691,.570,'redInk',sg*.032,.010)
for j in range(12):
 q=math.tau*j/12
 txt(str(j or 12),cx+.401*math.sin(q),-.278,cz+.401*math.cos(q),.121,'white',0,.004)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/f'{A}.glb').resolve()),export_extras=True)
m={'focusNode':root.name,'centerXYM':[X,Y],'visualBaseM':Z,'placeElevation':Z*.5,
 'frontThree':[s,.14,-c], 'meshCount':len(root.children),'columnContactProbesM':contacts,'worldBBoxPreservesRoad':True,
 'terrainCut':None,'genericProxyCut':None,'assumedPublicExtentXYM':[[*en(u,v)] for u,v in [(-2.29,-.30),(2.29,-.30),(2.29,.82),(-2.29,.82)]]}
(a.out/f'{A}-metrics.json').write_text(json.dumps(m,indent=2)+'\n')
