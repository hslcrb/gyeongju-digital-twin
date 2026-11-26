"""Build the visible Nawon-ri pagoda in city-world metres; no interiors."""
import argparse,importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import noise,Vector
A='nawon-five-story-pagoda'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('ground',a.ground_script);ref=importlib.util.module_from_spec(sp);sp.loader.exec_module(ref)
base=ref.from_asset(a.terrain,lambda n:'DSM' in n)
lon,lat=d['centerLonLat'];mlon,mlat=d['originLonLat']
X,Y=(lon-mlon)*111194.926644559*math.cos(math.radians(mlat)),(lat-mlat)*111194.926644559
def dsm(e,n):
 h=base.ray_cast((e,n,2500),(0,0,-1),4000)[0]
 if h is None: raise ValueError('missing DSM')
 return h.z
Z=dsm(X,Y);R=math.radians(d['visualRotationDegrees']);S,C=math.sin(R),math.cos(R)
def turn(x,y):return(C*x-S*y,S*x+C*y)
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
minx,miny,maxx,maxy=d['cutRelativeEastNorthM']
def surface(e,n):
 raw=dsm(e+X,n+Y)
 core=math.sqrt(((e+.3)/11.5)**2+((n+.40)/10.0)**2)
 edge=smooth(min(e-minx,n-miny,maxx-e,maxy-n)/5)
 weight=smooth((1.65-core)/1.0)*edge
 g=Z+.024+.005*n-.008*e
 return raw*(1-weight)+g*weight
root=bpy.data.objects.new('nawon-five-story-pagoda-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['osm_site_identity']='10690523546';root['present_day']='five surviving exterior tiers, no missing ornaments reconstructed'
mat={}
def base_material(n,col,rough):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough
 mat[n]=m
 return m,bs
m,bs=base_material('granite',(.64,.60,.516),.88)
attr=m.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='COLOR_0';m.node_tree.links.new(attr.outputs['Color'],bs.inputs['Base Color'])
for n,c in [
 ('rust',(.103,.079,.054)),('grass-warm',(.175,.220,.077)),('grass-green',(.144,.203,.063)),
 ('grass-shade',(.122,.173,.061)),('grass-light',(.187,.228,.099)),('earth',(.201,.186,.123))]:base_material(n,c,.97)
P=Path
rng=random.Random(10690523546)
tone={'pale':(.641,.592,.486),'wall':(.666,.622,.531),'weather':(.485,.465,.405),'dark':(.436,.43,.375),'seam':(.351,.333,.279),'renew':(.691,.676,.596)}
class Batch:
 def __init__(self):self.v=[];self.f=[];self.c=[]
 def add(self,pts,faces,col): 
  k=len(self.v);self.v+=pts
  for q in faces:self.f.append(tuple(i+k for i in q));self.c.append(col)
 def quad(self,ap,b,c,d,col):self.add([ap,b,c,d],[(0,1,2,3)],col)
 def emit(self,name,world=False,**extra):
  me=bpy.data.meshes.new(name);me.from_pydata([(*(q*.001 for q in ([u,v] if world else turn(u,v))),z*.001) for u,v,z in self.v],[],self.f);me.update()
  o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=root
  keys=list(dict.fromkeys('granite' if c in tone else c for c in self.c))
  for k in keys:me.materials.append(mat[k])
  colored=any(c in tone for c in self.c)
  if colored:arr=me.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='CORNER')
  for q,k in zip(me.polygons,self.c):
   q.material_index=keys.index('granite' if k in tone else k)
   if not colored:continue
   color=tone.get(k,(.4,.4,.4))
   for i in q.loop_indices:
    u,v,z=self.v[me.loops[i].vertex_index]
    grazed=noise.fractal(Vector((u*2.6+3.4,v*2.6+.7,z*2.6-8)),1.25,2.14,3) 
    big=noise.noise_vector(Vector((u*.73+3.7,v*.73-3,z*.73+1.8)))[0]
    p=max(0,big+.13)**2*.46
    val=.98+grazed*.16+big*.08-p
    arr.data[i].color=(min(1,color[0]*val+(p*.06)),min(1,color[1]*val+p*.065),min(1,color[2]*val-p*.02),1)
  for k,v in extra.items():o[k]=v
  return o
B=Batch();NX,NY=54,48
for j in range(NY+1):
 for i in range(NX+1):
  x=minx+(maxx-minx)*i/NX;y=miny+(maxy-miny)*j/NY
  B.v.append((x,y,surface(x,y)-Z))
for j in range(NY):
 for i in range(NX):
  z=i+j*(NX+1);u=z+NX+1;B.f.extend([(z,z+1,u),(u,z+1,u+1)])
  x,y,_=B.v[z];m=math.cos(x*.41+y*.14)+.55*math.sin(y*.68-x*.25)+.30*math.sin(y*.21+x*.94)
  c='earth' if abs(x)<3.5 and abs(y)<3.5 and m<-.20 else 'grass-shade' if m<-.75 else 'grass-green' if m<.18 else 'grass-warm' if m<1.08 else 'grass-light'
  B.c.extend([c,c])
B.emit('Nawon_DSM_PhysicalInset',True,scope='short present grass clearing, no routes')
def ring(B,profile,col,split=16,top=True,offset=(0,0)):
 # each profile item (square width, absolute height, corner lift).
 def corners(w):
  return [(-w/2,-w/2),(w/2,-w/2),(w/2,w/2),(-w/2,w/2)]
 P=[]
 for j,(width,z,lift) in enumerate(profile):
  sides=corners(width);rr=[]
  for side,(u,v) in enumerate(sides):
   uu,vv=sides[(side+1)%4]
   for i in range(split):
    t=i/split
    f=abs(2*t-1)**5
    n=noise.noise_vector(Vector(((u+(uu-u)*t)*2.7+1.63,(v+(vv-v)*t)*2.7-.44,z*3.7+2.2)))[1]
    mag=.008 if z<2.4 else .006
    rr.append((u+(uu-u)*t+offset[0],v+(vv-v)*t+offset[1],z+lift*f+n*mag))
  P.append(rr)
 q=split*4
 for lay in range(len(P)-1):
  for i in range(q):
   j=(i+1)%q
   B.quad(P[lay][i],P[lay][j],P[lay+1][j],P[lay+1][i],col(lay) if callable(col) else col)
 if top:
  for i in range(q):
   j=(i+1)%q;c=((offset[0],offset[1],profile[-1][1]+.006))
   B.add([c,P[-1][i],P[-1][j]],[(0,1,2)],col(len(P)-1) if callable(col) else col)
def strip_block(B,wide,z0,z1,tint,axis,u,v,dep=.07):
 # thin raised external pilaster with a chamfered edge, not a separated structural block
 W=wide/2
 outline=[(-W,-dep*.15), (W,-dep*.15),(W,dep*.31),(W-.025,dep),(-W+.025,dep),(-W,dep*.31)]
 ca,sa=math.cos(axis),math.sin(axis);V=[]
 for z in (z0,z1):
  for x,y in outline:V.append((u+ca*x-sa*y,v+sa*x+ca*y,z))
 n=len(outline);fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
 fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 B.add(V,fs,tint)
def pilasters(B,W,z0,z1,n,col):
 for ang in [0,math.pi/2,math.pi,math.pi*1.5]:
  ca,sa=math.cos(ang),math.sin(ang)
  for i in range(n+2):
   k=(i/(n+1)-.5)*(W-.30)
   u,v=ca*k-sa*(W*.5-.009),sa*k+ca*(W*.5-.009)
   strip_block(B,.245 if z0<2.5 else max(.11,W*.087),z0+.015,z1-.02,col,ang,u,v,.059 if z0<2.5 else .037)
# The two visible podium levels, each with its own capital/ledge and three/two intermediary pilasters.
B=Batch()
ring(B,[(5.50,.014,0),(5.48,.11,0),(5.43,.22,.008),(5.32,.28,.006),(5.21,.43,0),(5.15,.53,0)],lambda k: ['weather','pale','dark','weather','wall'][k] if k<5 else 'pale')
ring(B,[(4.92,.50,0),(4.98,.63,.015),(5.20,.70,.022),(5.14,.75,.018),(4.59,.83,0),(4.43,.90,0)],lambda k:'dark' if k==0 else 'pale')
pilasters(B,5.386,.20,.52,3,'pale')
B.emit('Nawon_lower_podium_three_pilasters_each_face',intermediary_pilasters=3)
B=Batch()
ring(B,[(4.38,.83,0),(4.36,.96,.005),(3.89,1.04,0),(3.87,1.14,0),(3.79,2.38,0),(3.89,2.45,.009)],lambda k:'weather' if k<2 else 'wall')
pilasters(B,3.84,1.16,2.43,2,'pale')
ring(B,[(4.21,2.43,0),(4.42,2.49,.012),(4.45,2.58,.023),(4.35,2.63,.017),(3.44,2.71,0),(3.04,2.76,0)],lambda k:'dark' if k==0 else 'renew' if k==2 else 'pale')
B.emit('Nawon_upper_podium_two_pilasters_each_face',intermediary_pilasters=2)
# Tall first body; all upper bodies progressively shorter. No interior representations.
for r in d['modelTiers']:
 i=r['story'];lo=r['bodyBottomM'];hi=r['bodyTopM'];w=r['bodyWidthM'];tip=r['roofTipWidthM'];end=r['roofTopM']
 b=Batch();fr=min(.032,(hi-lo)*.13)
 ring(b,[(w*1.025,lo,0),(w,lo+fr,0),(w*.984,hi-fr,0),(w*.997,hi,0)],lambda j:'weather' if j==0 else 'wall')
 pilasters(b,w*.986,lo+fr,hi-fr,0,'pale')
 b.emit(f'Nawon_story_{i}_body',story=i)
 b=Batch();step=(end-hi)*.495/5
 lastW=w*.99
 for j in range(5):
  k=j+1;w0=min(w*.99+j*(tip-w)*.109,tip*.84)
  ring(b,[(lastW,hi+j*step,0),(w0+.036,hi+j*step,0),(w0+.043,hi+(j+.25)*step,0),(w0+.039,hi+k*step,0)],lambda l:'weather' if l==0 else 'pale',16,False)
  lastW=w0+.039
 e0=hi+5*step
 ring(b,[(lastW,e0-.004,0),(tip*.941,e0,0),(tip,e0+.07,(end-hi)*.07),
  (tip*.994,e0+.132,(end-hi)*.12),(tip*.86,e0+.142,(end-hi)*.079),(tip*.61,end-.126,.013),
  (tip*.53,end-.062,.010),(tip*.51,end,.0)],lambda j:'weather' if j<2 else 'dark' if j==2 else 'wall')
 b.emit(f'Nawon_story_{i}_roof_five_stepped_corbels',story=i,corbel_rows=5,visible_piece_join=i in [1,2])
B=Batch()
ring(B,[(.84,9.55,0),(.83,9.61,.021),(.71,9.72,.014),(.65,9.77,.009),(.55,9.85,.026)],'weather',8,offset=(.011,.023))
ring(B,[(.132,9.84,0),(.108,9.95,.013),(.098,10.0,.012)],'rust',4,offset=(.013,-.018))
B.emit('Nawon_remaining_finial_base_and_short_stub',complete_finial=False)
bpy.context.preferences.filepaths.save_version=0;bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/f'{A}.glb').resolve()),export_extras=True)
p_out={'focusNode':root.name,'centerXYM':[X,Y],'visualBaseM':Z,'courtCenterM':surface(0,0),'modelHeightM':10.012,'meshCount':len(root.children),'insetNode':'Nawon_DSM_PhysicalInset',
 'terrainCutKm':[(X+minx)*.001,-(Y+maxy)*.001,(X+maxx)*.001,-(Y+miny)*.001],
 'perimeterProbeM':[[X+e,Y+n,dsm(X+e,Y+n)] for e,n in [(minx,0),(0,miny),(maxx,0),(0,maxy)]],
 'baseProbeM':[[X+e,Y+n,surface(e,n)] for e,n in [(0,0),(-2,-1),(1.5,1.5),(-1.3,1.4)]]}
(a.out/f'{A}-metrics.json').write_text(json.dumps(p_out,indent=2)+'\n')
