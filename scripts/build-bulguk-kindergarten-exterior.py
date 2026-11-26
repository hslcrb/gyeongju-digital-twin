"""Build photographed roadside exterior and approximate roof mass in city coordinates."""
import argparse,json,math,sys,runpy
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

p=argparse.ArgumentParser(description=__doc__)
for name in ['source','terrain','out','repo']:p.add_argument('--'+name,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
terrain=runpy.run_path(str(a.repo/'scripts/road-ground.py'))['from_asset'](a.terrain,lambda n:'DSM' in n)
row=json.loads(a.source.read_text())
M=111320*math.cos(math.radians(35.832))
ln,lt=row['anchorLonLat'];east,north=(ln-129.211)*M,(lt-35.832)*111132
hit=terrain.ray_cast((east,north,1000),(0,0,-1),1800)[0]
if not hit:raise ValueError('base DSM does not cover kindergarten')
base=hit.z+.28
root=bpy.data.objects.new('bulguk-kindergarten-exterior-focus',None)
bpy.context.scene.collection.objects.link(root);root.location=(.001*east,.001*north,.001*base)
root['evidence']=row['exteriorConfidence']
root['scope']=row['scope']
P={'brick':(.35,.119,.074),'joint':(.235,.108,.077),'tile':(.121,.236,.121),'cement':(.62,.585,.48),'glass':(.045,.145,.141),'glassLight':(.10,.245,.21),'frame':(.055,.063,.060),'roadmin':(.23,.082,.064),'sap':(.21,.27,.145),'curved-glass':(.032,.105,.102),'curved-glass-alt':(.046,.129,.133),'curved-glass-shadow':(.024,.079,.080),'curve-mullion':(.192,.264,.246),'curve-pale-coping':(.597,.648,.604)}
mats={}
for k,v in P.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*v,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=.25 if 'glass' in k else .79;mats[k]=m
meshbank={}
def geom(label,mat,pts,faces):
 vv,ff=meshbank.setdefault((label,mat),([],[]));j=len(vv);vv.extend(tuple(v*.001 for v in p) for p in pts);ff.extend(tuple(j+i for i in f) for f in faces)
def facebox(label,mat,pt,theta,width,depth,z,h):
 u=Vector((math.cos(theta),math.sin(theta)));v=Vector((-u.y,u.x))
 verts=[(*(Vector(pt)+i*width*.5*u+j*depth*.5*v),z+k*h*.5) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
 geom(label,mat,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
poly=[((lo-ln)*M,(la-lt)*111132) for lo,la in row['footprintLonLat'][:-1]]
if sum(x*p[1]-y*p[0] for (x,y),p in zip(poly,poly[1:]+poly[:1]))<0:poly.reverse()
n=len(poly);q=[Vector((x,y,0)) for x,y in poly]
def prism(name,mat,lo,hi,body=True):
 v=[(x,y,h) for h in (lo,hi) for x,y in poly]
 faces=[] if not body else [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 for f in tessellate_polygon([q]):
  f=tuple(j if isinstance(j,int) else q.index(j) for j in f)
  if (q[f[1]]-q[f[0]]).cross(q[f[2]]-q[f[0]]).z<0:f=f[::-1]
  faces.append(tuple(j+n for j in f));faces.append(f[::-1])
 geom(name,mat,v,faces)
prism('Aerial footprint solid · documented material on street side','brick',-.50,8.1)
prism('Green roof traced from publicly viewable aerial','tile',8.1,8.32)
prism('Pale parapet, detail approximated','cement',8.3,8.54)
prism('Visible green field inside roof edge','tile',8.54,8.61)
# Long road-facing wall is selected from the existing traced outline. A single photographic angle guides its cladding and bays.
candidates=[]
for A,B in zip(poly,poly[1:]+poly[:1]):
 A,B=Vector(A),Vector(B);D=B-A
 if D.length>5 and D.y>0:candidates.append((A.x+B.x+D.length*.13,A,B))
_,A,B=max(candidates,key=lambda r:r[0]);D=B-A;size=D.length;T=D.normalized();O=Vector((T.y,-T.x));heading=math.atan2(T.y,T.x)
local_height=[]
for u in (0,.25,.5,.75,1):
 p=A+D*u
 h=terrain.ray_cast((east+p.x,north+p.y,1000),(0,0,-1),1800)[0]
 if h:local_height.append(h.z)
raise_by=max(0.,max(local_height)-base+.22) if local_height else 0.
if raise_by>0.05:
 root.location.z= .001*(base+raise_by)
 # The exposed ground slopes across the old photograph's camera angle; retain an unwindowed plinth below the mass.
 prism('Approximate foundation to meet sloped terrain','brick',-3.20-raise_by,-.49)
 base+=raise_by
def box(label,mat,station,w,z,h,d=.09,out=.02):
 facebox(label,mat,A+T*station+O*out,heading,w,d,z,h)
for h in (.7,3.85,6.9):box('Brick wall belt seam','joint',size*.50,size,h,.11)
s=size*.43
box('Tall green glazing bay · visible in 2018 roadside photograph','glassLight',s,1.42,4.8,6.18)
for d in (-.75,.75):
 box('Vertical glazing frame','frame',s+d,.08,4.8,6.29,.14,.04)
for z in (2.,3.2,4.4,5.6,6.8,7.9):
 box('Horizontal glazing mullions','frame',s,1.43,z,.08,.14,.06)
s=size*.72
box('Large dark roadside window','glass',s,2.42,5.23,1.82)
for i in (-.82,0,.82):box('Dark window grid · near road','frame',s+i,.085,5.23,1.91,.12,.055)
box('Cream roadside canopy lintel','cement',s,3.11,3.03,.24,.81,.37)
box('Glazed outer face below lintel','glass',s,2.83,1.53,2.47)
# The official website shows the other (west-facing) elevation, not a
# repaint of the separately sourced 2018 roadside facade. Stay on the single
# rounded corner (the traced footprint's points 13..9); lower portions are
# hidden in the photograph and intentionally remain as they were.
# These panes are opaque, receive real shadows and cannot depict an interior.
arc=[Vector(((row['footprintLonLat'][i][0]-ln)*M,
             (row['footprintLonLat'][i][1]-lt)*111132)) for i in range(13,8,-1)]
T=[(right-left).normalized() for left,right in zip(arc,arc[1:])]
normal=[Vector((d.y,-d.x)) for d in T]
corners=[normal[0],*[(left+right).normalized()/max(.85,(left+right).normalized().dot(right))
                     for left,right in zip(normal,normal[1:])],normal[-1]]
arcNames=('Historic_SW_Curved_Teal_Upper_Panes','Historic_SW_Curved_Teal_Mullions','Historic_SW_Curved_Pale_Upper_Edge')
def arc_strip(label,mat,i,l,r,z0,z1,offset):
    A=(arc[i]+corners[i]*offset).lerp(arc[i+1]+corners[i+1]*offset,l)
    B=(arc[i]+corners[i]*offset).lerp(arc[i+1]+corners[i+1]*offset,r)
    geom(label,mat,[(A.x,A.y,z0),(B.x,B.y,z0),(B.x,B.y,z1),(A.x,A.y,z1)],[(0,1,2,3)])
styles=('curved-glass','curved-glass-alt','curved-glass-shadow')
for i,d in enumerate(T):
    # Panel widths are inferred from photographed bay rhythm; the official
    # photo is not a survey and the current 2026 colour is not verified.
    count=2 if (arc[i+1]-arc[i]).length>2.92 else 1
    for j in range(count):
        l=j/count;r=(j+1)/count
        for k,(z0,z1) in enumerate(((4.14,5.73),(5.73,7.96))):
            mat=styles[(i+2*j+k)%3]
            arc_strip(arcNames[0],mat,i,l,r,z0,z1,.029)
        if j:arc_strip(arcNames[1],'curve-mullion',i,l-.011,l+.011,4.11,8.04,.063)
    for l,r in ((0.,.013),(.987,1.)):
        arc_strip(arcNames[1],'curve-mullion',i,l,r,4.11,8.04,.063)
    for za,zb in ((4.104,4.16),(5.701,5.748),(7.928,7.987)):
        arc_strip(arcNames[1],'curve-mullion',i,0,1,za,zb,.064)
    arc_strip(arcNames[2],'curve-pale-coping',i,0,1,8.005,8.235,.079)
for label,mat in meshbank:
 name=f'{label} [{mat}]';mesh=bpy.data.meshes.new(name);mesh.from_pydata(*[meshbank[label,mat][0],[],meshbank[label,mat][1]]);mesh.update();mesh.materials.append(mats[mat])
 ob=bpy.data.objects.new(name,mesh)
 if label in arcNames:
  collection=bpy.data.collections.get('공식 대표 이미지로 확인한 서남 곡면')
  if collection is None:
   collection=bpy.data.collections.new('공식 대표 이미지로 확인한 서남 곡면')
   bpy.context.scene.collection.children.link(collection)
  collection.objects.link(ob)
  ob['evidence']='School website representative image: server modified 2023-11-07 (capture date unknown); roof geometry cross-checked with 2024-02-10 aerial. Historic visible facade, not verified present-day colour.'
 else:bpy.context.scene.collection.objects.link(ob)
 ob.parent=root
# The regional grid cannot resolve the street-side pad. One surface joins
# exactly to the rendered DSM at the window edge and keeps the lintel exposed.
rect=[2516.,2017.,2575.,2081.]; nx,ny=40,44
def soft(t):
 t=max(0.,min(1.,t))
 return t*t*(3-2*t)
x0,y0,x1,y1=rect
v=[];f=[];cp=[]
for j in range(ny+1):
 Y=y0+(y1-y0)*j/ny
 for i in range(nx+1):
  X=x0+(x1-x0)*i/nx
  here=terrain.ray_cast((X,Y,1000),(0,0,-1),1800)[0]
  if here is None:raise ValueError('DSM missing at grade window')
  h=here.z
  edge=soft(min(X-x0,x1-X,Y-y0,y1-Y)/12)
  wx,wy=X-east,Y-north
  centre=soft((1.07-max(abs((wx-2)/18),abs(wy/21)))/.32)*edge
  z=h*(1-centre)+(base-.19+.025*wy)*centre
  v.append((wx*.001,wy*.001,(z-base)*.001))
  t=min(1,(max(0,z/2)/920)**.64)
  surrounding=(.25-.12*t,.37-.16*t,.20-.05*t)
  gravel=(.232,.218,.175)
  cp.append(tuple(a*(1-centre*.52)+b*centre*.52 for a,b in zip(surrounding,gravel))+(1.,))
  if i and j:
   a0=j*(nx+1)+i; b0=a0-(nx+1)
   f.extend(((b0-1,b0,a0),(b0-1,a0,a0-1)))
me=bpy.data.meshes.new('Kindergarten terrain patch');me.from_pydata(v,[],f);me.update()
site=bpy.data.objects.new('Terrain_BulgukKindergarten_Apron',me)
bpy.context.scene.collection.objects.link(site);site.parent=root
la=me.color_attributes.new(name='Kindergarten_terrain_tint',type='FLOAT_COLOR',domain='POINT')
for q,c in zip(la.data,cp):q.color=c
mat=bpy.data.materials.new('Grade transition and gravel');mat.use_nodes=True
nt=mat.node_tree;vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name=la.name
nt.links.new(vc.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
me.materials.append(mat)
for face in me.polygons:face.use_smooth=True
a.out.mkdir(parents=True,exist_ok=True)
stem='bulguk-kindergarten-exterior'
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/(stem+'.blend')).resolve()))
bpy.ops.export_scene.gltf(filepath=str((a.out/(stem+'.glb')).resolve()),export_format='GLB',export_extras=True)
(a.out/'bulguk-kindergarten-metrics.json').write_text(json.dumps({'centerXYM':[round(east,3),round(north,3)],'visualBaseM':round(base,3),'modelHeightM':8.61,'meshCount':len(meshbank)+1,'terrainWindowXYM':rect,'roadsideFacadeAcrossM':round(size,3),'footprintCorners':n,'viewNode':root.name},indent=2)+'\n')
