"""Georeferenced solid/steel exterior of the operating KTX Gyeongju Station."""
import argparse,json,math,runpy,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser(description=__doc__)
for k in ['source','terrain','out','repo','font']:p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
terrain=runpy.run_path(str(a.repo/'scripts/road-ground.py'))['from_asset'](a.terrain,lambda n:'DSM' in n)
row=json.loads(a.source.read_text())
M=111320*math.cos(math.radians(35.832))
def xy(lon,lat):return Vector(((lon-129.211)*M,(lat-35.832)*111132))
C=xy(*row['lonLat'])
r=math.radians(row['longAxisDeg']); U=Vector((math.cos(r),math.sin(r)));V=Vector((-U.y,U.x))
fp=[((xy(*ll)-C).dot(U),(xy(*ll)-C).dot(V)) for ll in row['footprintLonLat'][:-1]]
if sum(x*b[1]-y*b[0] for (x,y),b in zip(fp,fp[1:]+fp[:1]))<0:fp.reverse()
def grd(x,y):
 q=C+U*x+V*y
 hit=terrain.ray_cast((*q,1800),(0,0,-1),2500)[0]
 if not hit:raise ValueError('station beyond the terrain')
 return hit.z
z=grd(0,0)+.4
root=bpy.data.objects.new('gyeongju-station-exterior-focus',None);root['osm_way']=row['osmWay'];root['scope']='public exterior only · approximate elevation and construction'
bpy.context.scene.collection.objects.link(root);root.location=(*[v*.001 for v in C],z*.001)
palette={'silver':(.66,.70,.69),'mastic':(.12,.148,.146),'light':(.63,.62,.56),'pane':(.055,.235,.253),'paneAlt':(.095,.302,.32),'roof':(.105,.15,.163),'roofSky':(.09,.25,.31),'step':(.48,.48,.43),'plaza':(.32,.185,.147),'sign':(.062,.071,.070),'white':(.94,.97,.96),'brickFrame':(.31,.155,.112)}
mats={}
for k,c in palette.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=.27 if 'pane' in k else .69;mats[k]=m
groups={};facesbox=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def mesh(label,mat,pts,faces):
 v,f=groups.setdefault((label,mat),([],[]));off=len(v)
 v.extend((.001*(U.x*x+V.x*y),.001*(U.y*x+V.y*y),.001*h) for x,y,h in pts)
 f.extend(tuple(off+i for i in s) for s in faces)
def box(label,m,x,y,h,w,d,H):
 mesh(label,m,[(x+i*w*.5,y+j*d*.5,h+k*H*.5) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],facesbox)
def tube(label,m,a,b,r,n=6):
 A,B=Vector(a),Vector(b);w=(B-A).normalized();u=w.cross(Vector((0,0,1)) if abs(w.z)<.92 else Vector((1,0,0))).normalized();v=w.cross(u)
 q=[tuple(P+r*(math.sin(i*math.tau/n)*u+math.cos(i*math.tau/n)*v)) for P in (A,B) for i in range(n)]
 mesh(label,m,q,[*((i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)),tuple(range(n)),tuple(reversed(range(n,2*n)))])
def footprint():
 n=len(fp);q=[Vector((x,y,0)) for x,y in fp]
 ts=[tuple(i if isinstance(i,int) else q.index(i) for i in f) for f in tessellate_polygon([q])]
 ts=[f if (q[f[1]]-q[f[0]]).cross(q[f[2]]-q[f[0]]).z>0 else f[::-1] for f in ts]
 # Supplied OSM outline is full exterior plan; perimeter is not a survey of the glass hall only.
 lower=[(x,y,min(-.9,grd(x,y)-z-.32)) for x,y in fp]
 upper=[(x,y,3.1) for x,y in fp]
 mesh('Mapped station envelope · perimeter and lower mass','step',lower+upper,
    [*[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],*[tuple(j+n for j in f) for f in ts],*[f[::-1] for f in ts]])
footprint()
# Outer long roof wings are simplified silhouettes. The plaza façade is modelled individually.
for x,w in ((-122,92),(127,101)):
 for y in (-26,26):
  box('Exterior wing canopy silhouettes · aerial reference only','roof',x,y,7.25,w,16,1.05)
  for d in (-7.95,7.95):box('Wing eave edge','silver',x,y+d,7.18,w,.24,.60)
  for dx in (-w*.42,0,w*.42):
   tube('Wing canopy support silhouettes','silver',(x+dx,y,3.1),(x+dx,y,7.1),.21)
for x,w in ((-76,20),(74,22)):
 box('Central side wall volume','mastic',x,1,8, w,78,9.2)
box('Opaque back of glazed entrance hall','mastic',0,0,7.9,145,77.9,9.6)
for idx in range(47):
 x=-69.0+3*idx
 for j in range(3):
  box('Gridded exterior glass field','pane' if (idx+j)%4 else 'paneAlt',x,39.22,4.6+j*2.35,2.94,.110,2.29)
 box('Vertical facade metal mullions','silver',x-1.5,39.38,7.1,.095,.10,7.1)
 if idx%2==0:box('Upper brick-toned framing','brickFrame',x,39.47,12.03,.29,.20,2.57)
 if abs(x)>19:box('Upper lighting/transom band','paneAlt',x,39.25,11.95,2.94,.135,2.4)
for h in (3.38,5.73,8.08,10.43,13.25):
 box('Horizontal facade sash bands','silver',0,39.39,h,142,.12,.136)
box('Station name dark louver panel','sign',0,39.55,11.98,33,.65,2.83)
for i in range(15):box('Name panel fine horizontal louvers','mastic',0,39.92,10.64+i*.18,32.8,.06,.045)
font=bpy.data.fonts.load(str(a.font));eng=bpy.data.fonts.get('Bfont')
def sign(text,typ,x,y,h,size):
 cr=bpy.data.curves.new(text,'FONT');cr.body=text;cr.size=size;cr.font=typ;cr.align_x='CENTER';cr.align_y='CENTER';cr.extrude=.025
 ob=bpy.data.objects.new(text,cr);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.update()
 ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
 mesh('Current station name · extruded geometry','white',[(x-v.co.x,y+v.co.z,h+v.co.y) for v in me.vertices],[tuple(f.vertices) for f in me.polygons]);ev.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True)
sign('경주역',font,0,40,12.08,2.25);sign('Gyeongju Station',eng,0,40,10.83,.66)
# Non-operational exterior glass portals, including tile-edged low entrance awning.
for x in range(-17,18,4):
 box('Exterior entrance glass','pane',x,39.60,4.25,3.52,.23,2.35)
 for e in (-1.73,1.73):box('Entrance door frame','silver',x+e,39.76,4.25,.11,.15,2.48)
box('Shallow tiled entrance awning','roof',0,42.5,6.08,36,6.7,.33)
for x in range(-17,18):tube('Awning roof tile ribs','silver',(x,39.4,6.20),(x,45.92,6.33),.11)
for x in (-17,17):tube('Entrance awning supports','silver',(x,45,3.12),(x,45,6.12),.16)
for i in range(12):
 y=42+(i+1)*.63;h=3.06-(i+1)*.18
 box('Broad plaza entry steps','step',0,y,h-.32,42,.65,.64)
box('Plaza footing · simplified','plaza',0,53.4,-.03,56,8.1,.55)

def rib_height(u,t):
 # South clamp and taller north eave. Cross-wave peaks at visible rib tips.
 return 13.45+3.0*math.sin(t*2.08)+(.43+2.95*t**3)*(.5+.5*math.cos(u*math.tau/7.2))
def point(x,t):return (x,-37+83*t,rib_height(x,t))
# 20 publicly visible repeating roof segments (model count and radii are approximate).
for j in range(20):
 x=-72+j*7.2
 for k in range(8):
  u=x+k*.90
  for i in range(12):
   l,r=i/12,(i+1)/12
   mesh('Shaped steel and glazing canopy','roofSky' if k in (2,3,4) else 'roof',
       [point(u,l),point(u+.90,l),point(u+.90,r),point(u,r)],[(0,1,2,3)])
 for i in range(12):
  t0,t1=i/12,(i+1)/12
  c,d=point(x,t0),point(x,t1)
  bc=(x,c[1],c[2]-.88);bd=(x,d[1],d[2]-.74)
  tube('Canopy rib and visible triangular truss','silver',c,d,.095)
  tube('Canopy rib and visible triangular truss','silver',bc,bd,.075)
  tube('Canopy rib and visible triangular truss','silver',bc,d,.048)
  tube('Canopy rib and visible triangular truss','silver',c,bc,.044)
  for jump in (3.6,7.2):
   p2=point(x+jump,t0)
   tube('Canopy cross bracing','silver',bc,p2,.033)
 for t in (0,1):
  l=point(x,t);r2=point(x+7.2,t)
  tube('Bright canopy eave edge','silver',l,r2,.11)
 if j%2==0:
  tube('Exposed inclined canopy support pairs','silver',(x+3.6,38.7,12.47),point(x,.94),.16)
  tube('Exposed inclined canopy support pairs','silver',(x+3.6,38.7,12.47),point(x+7.2,.94),.16)
for (label,mat),(v,f) in groups.items():
 me=bpy.data.meshes.new(label);me.from_pydata(v,[],f);me.update();me.materials.append(mats[mat])
 ob=bpy.data.objects.new(label+' ['+mat+']',me);bpy.context.scene.collection.objects.link(ob);ob.parent=root
a.out.mkdir(parents=True,exist_ok=True)
stem='gyeongju-station-exterior'
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/(stem+'.blend')).resolve()))
bpy.ops.export_scene.gltf(filepath=str((a.out/(stem+'.glb')).resolve()),export_format='GLB',export_extras=True)
(a.out/'gyeongju-station-exterior-metrics.json').write_text(json.dumps({'centerXYM':[round(k,3) for k in C],'visualBaseM':round(z,3),'footprintAxisM':[round(max(k[i] for k in fp)-min(k[i] for k in fp),2) for i in [0,1]],'meshCount':len(groups),'viewNode':root.name,'frontUnitEN':list(V),'osmWay':row['osmWay']},indent=2)+'\n')
