"""Append public forecourt meshes to an unchanged, pre-surroundings campus Blender."""
import argparse,json,math,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser()
p.add_argument('baseline',type=Path);p.add_argument('out',type=Path);p.add_argument('--brush-font',type=Path,required=True)
p.add_argument('--render',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
repo=Path(__file__).resolve().parents[1]
site=json.loads((repo/'data/gyeongju-cityhall-exterior.json').read_text())['main']
scope=json.loads((repo/'data/gyeongju-cityhall-public-surroundings.json').read_text())
terrain=json.loads((repo/'data/gyeongju-cityhall-public-ground.json').read_text())
road=json.loads((repo/'data/gyeongju-cityhall-public-roads.json').read_text())['triangles']
c,s=math.cos(site['angle']),math.sin(site['angle'])
T=BVHTree.FromPolygons(terrain['v'],terrain['f'],all_triangles=True)
def ground(x,y):
 q=T.ray_cast((x*c-y*s,x*s+y*c,500),(0,0,-1),700)[0]
 if not q:raise ValueError((x,y))
 return q.z-site['datum']
bpy.ops.wm.open_mainfile(filepath=str(a.baseline.resolve()))
scene=bpy.context.scene
assert not any(o.name.startswith('PublicSurrounding') for o in scene.objects),'Use the preceding campus .blend, not the generated output'
g=bpy.data.collections.new('경주시청 공개 주변 · 마당 주차선 및 붓글씨');scene.collection.children.link(g)
mats={}
for key,d in dict(Asphalt=((.165,.173,.159),.95),White=((.77,.76,.67),.9),Blue=((.094,.361,.495),.84),
 Zebra=((.61,.588,.500),.93),Curb=((.41,.403,.351),.91),Grate=((.117,.135,.132),.74),
 Lawn=((.14,.196,.08),.96),Limestone=((.536,.514,.456),.91),Brush=((.061,.039,.025),.61),
 Gold=((.474,.263,.074),.55), Bollard=((.34,.377,.369),.48),BollardRed=((.45,.045,.035),.5)).items():
 m=bpy.data.materials.new('Public '+key);m.use_nodes=True;m.diffuse_color=(*d[0],1)
 P=m.node_tree.nodes.get('Principled BSDF');P.inputs['Base Color'].default_value=m.diffuse_color;P.inputs['Roughness'].default_value=d[1]
 if key in ('Gold','Bollard','Brush'):P.inputs['Metallic'].default_value=.33
 mats[key]=m
batch={}
def face(name,mat,vertices):
 v,f=batch.setdefault((name,mat),([],[]));ids=tuple(range(len(v),len(v)+len(vertices)));f.append(ids);v.extend(vertices)
def area(poly):
 return sum(x*Y-X*y for (x,y),(X,Y) in zip(poly,poly[1:]+poly[:1]))*.5
def half(poly,A,B,wanted):
 def f(p):return ((B[0]-A[0])*(p[1]-A[1])-(B[1]-A[1])*(p[0]-A[0]))*wanted
 o=[]
 for x,y in zip(poly,poly[1:]+poly[:1]):
  a,b=f(x),f(y)
  if a>=-1e-9:o.append(x)
  if (a>=0)!=(b>=0):
   r=a/(a-b);o.append((x[0]+(y[0]-x[0])*r,x[1]+(y[1]-x[1])*r))
 return o if len(o)>2 and area(o)>1e-6 else []
def subtract(poly,clip):
 rejected=[]
 for i in range(3):
  a,b=clip[i],clip[(i+1)%3]
  outside=half(poly,a,b,-1)
  if outside:rejected.append(outside)
  poly=half(poly,a,b,1)
  if not poly:break
 return rejected
clippers=[]
for dr in road:
 t=[(x,y) for x,y,z in dr];mx=sum(x for x,y in t)/3;my=sum(y for x,y in t)/3
 # Clip with exact pavement outline. Accepted input triangles already have CCW normals.
 clippers.append((t,(min(x for x,y in t),max(x for x,y in t),min(y for x,y in t),max(y for x,y in t))))
def exposed(ring):
 out=[ring];xs=[x for x,y in ring];ys=[y for x,y in ring]
 a,b,c,d=min(xs),max(xs),min(ys),max(ys)
 for clip,(x0,x1,y0,y1) in clippers:
  if b<x0 or a>x1 or d<y0 or c>y1:continue
  out=[p for piece in out for p in subtract(piece,clip)]
  if not out:break
 return out
def quad(name,mat,x0,y0,x1,y1,off,clip=True):
 Q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
 for ring in exposed(Q) if clip else [Q]:
  face(name,mat,[(x,y,ground(x,y)+off) for x,y in ring])
def trim(name,mat,x0,y0,x1,y1,w,height=.06):
 dx,dy=x1-x0,y1-y0;d=math.hypot(dx,dy);k=(-dy/d*w*.5,dx/d*w*.5)
 ring=[(x0-k[0],y0-k[1]),(x1-k[0],y1-k[1]),(x1+k[0],y1+k[1]),(x0+k[0],y0+k[1])]
 for ring in exposed(ring):
  upper=[(x,y,ground(x,y)+height) for x,y in ring];lower=[(x,y,ground(x,y)+.008) for x,y in ring]
  face(name,mat,upper)
  if height>.07:
   for i in range(len(ring)):
    j=(i+1)%len(ring);face(name,mat,[lower[i],lower[j],upper[j],upper[i]])
x0,y0,x1,y1=scope['parkingEnvelopeLocalMetres']
# Tiled out of final DSM comparisons so host boundaries are followable.
nx,ny=35,17
for i in range(nx):
 for j in range(ny):
  x=x0+(x1-x0)*i/nx;X=x0+(x1-x0)*(i+1)/nx
  y=y0+(y1-y0)*j/ny;Y=y0+(y1-y0)*(j+1)/ny
  # Stays below all verified road host geometry, including when that optional tile is not mounted.
  quad('PublicSurrounding_AsphaltExactGrade','Asphalt',x,y,X,Y,.032,clip=False)
# Six published imagery-inspired row segments; not occupancy/type/number data.
for i,row in enumerate(scope['visibleBands']):
 (a0,a1),(b0,b1)=row['x'],row['y'];n=round((a1-a0)/2.60);step=(a1-a0)/n
 back=b0 if i in [0,1,4,5] else b1
 trim('PublicSurrounding_ParkingRowBack','White',a0,back,a1,back,.11,.052)
 for j in range(n+1):
  x=a0+j*step
  trim('PublicSurrounding_ParkingBayDividers','White',x,b0,x,b1,.105,.052)
# Thin walking crossing between split banks, independent from Yangjeong-ro road tiles.
for car in range(12):
 y=-59.1+2.20*car
 quad('PublicSurrounding_InternalWalkBars','Zebra',-.99,y,1.31,y+.40,.052)
for x in [-.99,1.31]:
 trim('PublicSurrounding_InternalWalkEdges','White',x,-59.5,x,-33.61,.080,.052)
# Distinguishable blue front markings only, not a surveyed accessible-space designation count.
for x in [21.15,23.85]:
 quad('PublicSurrounding_BlueFrontBay','Blue',x,-38.78,x+2.54,-34.14,.045)
 trim('PublicSurrounding_BlueFrontInset','White',x+.29,-36.7,x+2.25,-36.7,.12,.061)
for a0,a1 in [(-39,-8),(2.2,30.8)]:
 for j in range(round((a1-a0)/2.3)):
  lo=a0+(a1-a0)*j/round((a1-a0)/2.3);hi=a0+(a1-a0)*(j+1)/round((a1-a0)/2.3)
  trim('PublicSurrounding_SouthCurb','Curb',lo,-63.28,hi-.035,-63.28,.29,.155)
  quad('PublicSurrounding_SouthPlantedBand','Lawn',lo,-64.12,hi,-63.39,.063)
for i in range(13):
 xx=-35.4+i*4.81
 trim('PublicSurrounding_GrainedDrain','Grate',xx,-61.85,xx+.65,-61.85,.32,.054)
# Front bollards in the apron only. Their footing relates to the preserved native forecourt.
def post(x,y):
 z=ground(x,y)+.09
 for mat,r,a0,a1 in [('Bollard',.078,0,.74),('BollardRed',.080,.704,.728),('Gold',.080,.675,.702)]:
  A=[(x+r*math.cos(i*math.tau/10),y+r*math.sin(i*math.tau/10),z+a0) for i in range(10)]
  B=[(x+r*math.cos(i*math.tau/10),y+r*math.sin(i*math.tau/10),z+a1) for i in range(10)]
  face('PublicSurrounding_ForecourtBollards',mat,B)
  for i in range(10):j=(i+1)%10;face('PublicSurrounding_ForecourtBollards',mat,[A[i],A[j],B[j],B[i]])
for x in [-18.4,-14.6,-10.8,-7.,7.,10.8,14.6,18.4]:post(x,-21.42)
# City phrase, using reusable OFL brush letter forms, not tracing the installed artwork.
font=bpy.data.fonts.load(str(a.brush_font.resolve()))
prefix='PublicSurrounding_BrushSlogan'
cu=bpy.data.curves.new(prefix,'FONT');cu.body=scope['slogan'];cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.011;cu.bevel_depth=0;cu.resolution_u=2
o=bpy.data.objects.new(prefix,cu);g.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.object.convert(target='MESH')
assert o.type=='MESH' and len(o.data.vertices)>150
xx=[v.co.x for v in o.data.vertices];yy=[v.co.y for v in o.data.vertices]
xf=21.7/(max(xx)-min(xx));zf=.737/(max(yy)-min(yy));cx=(min(xx)+max(xx))/2;cy=(min(yy)+max(yy))/2
signFront=-site['coreDepth']/2-.559
for v in o.data.vertices:
  x,y,h=v.co;v.co=(.7+(x-cx)*xf,signFront-h*1.25,13.99+(y-cy)*zf)
o.data.materials.append(mats['Brush']);o['visibleText']=scope['slogan']
if font.users==0:bpy.data.fonts.remove(font)
# Original symmetric scroll-like flourishes, modelled as small tapered geometric leaves.
for sign in [-1,1]:
 for j in range(9):
  t=j/8;x=.7+sign*(11.2+1.91*t);z=13.82+.24*t**2;r=.17-.080*t
  face('PublicSurrounding_FasciaFlourishes','Gold',[(x-sign*r,signFront,z-r*.38),(x+sign*r*.60,signFront-.013,z+.02),(x+sign*r*.56,signFront-.01,z+r*.65),(x+sign*r*.02,signFront,z+r*.88)][::sign])
for (name,mat),(v,f) in batch.items():
 m=bpy.data.meshes.new(name+'_'+mat);m.from_pydata(v,[],f);m.update()
 ob=bpy.data.objects.new(m.name,m);g.objects.link(ob);m.materials.append(mats[mat])
scene['PublicSurroundings']=scope['scope']
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-cityhall-public-surroundings.blend'),compress=True)
# Render a true paired scene under identical studio light, with the add-on hidden only for 'before'.
if a.render:
 cam=scene.camera
 b=bpy.data.meshes.new('Exact host pavement proof')
 b.from_pydata([v for tri in road for v in tri],[],[(i,i+1,i+2) for i in range(0,len(road)*3,3)]);b.update();b.materials.append(mats['Asphalt'])
 context=bpy.data.objects.new('90_PreviewTerrain Existing road pavement',b);scene.collection.objects.link(context)
 scene.cycles.samples=17;scene.cycles.use_denoising=False
 scene.render.resolution_x=1260;scene.render.resolution_y=820;scene.render.resolution_percentage=100
 for kind,eye,fit,lens in [('parking',(65,-114,104),(1,-29,2),37),('brush',(5.5,-38.5,14),(1,-9.7,13.97),37)]:
  cam.location=eye;cam.rotation_euler=(Vector(fit)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
  for variant in ['before','after']:
   g.hide_render=variant=='before'
   scene.render.filepath=str(out/('cityhall-public-'+kind+'-'+variant+'.jpg'));bpy.ops.render.render(write_still=True)
 g.hide_render=False
x,y=site['center'];z=site['datum'];mx=Matrix.Translation((x*.001,y*.001,z*.001)) @ Matrix.Rotation(site['angle'],4,'Z') @ Matrix.Scale(.001,4)
bpy.ops.object.select_all(action='DESELECT')
for ob in scene.objects:
 if ob.type=='MESH' and not ob.name.startswith('90_PreviewTerrain'):
  ob.matrix_world=mx @ ob.matrix_world;ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-cityhall-public-surroundings-raw.glb'),export_format='GLB',use_selection=True)
