import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
from random import Random
plan,out=sys.argv[sys.argv.index('--')+1:]; P=json.loads(Path(plan).read_text()); OUT=Path(out); OUT.mkdir(parents=True,exist_ok=True)
W,D=P['w'],P['d']; E,N,A=(P[k] for k in ('E','N','A')); Z=98.55
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
root=bpy.data.objects.new('CheonbukCommunity_PublicNorthFacadeAnchor',None); scene.collection.objects.link(root)
def mat(name,rgb,rough=.76,metal=0):
 m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes.get('Principled BSDF')
 n.inputs['Base Color'].default_value=(*rgb,1); n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal;m.diffuse_color=(*rgb,1);return m
brick=mat('Brick | muted warm kiln red',(.36,.121,.065))
bmat=[mat('Brick tone %s'%i,(.29+i*.018,.086+i*.007,.049+i*.0038)) for i in range(6)]
grout=mat('Mortar | light warm grey',(.45,.36,.31))
shell=mat('Unsurveyed secondary envelope | neutral masonry',(.45,.37,.30))
slab=mat('Rounded neutral concrete',(.22,.24,.235))
clad=mat('Upper cladding | matte white',(.78,.80,.78),.57)
off=mat('Upper cladding | warm white',(.68,.72,.72),.64)
blue=mat('Glazed cladding | dusty ultramarine',(.053,.228,.413),.42)
green=mat('Glazed cladding | desaturated fir',(.082,.261,.188),.45)
frame=mat('Frame | dark warm grey',(.056,.065,.062),.38,.35)
glass=mat('Window | opaque blue grey reflection',(.078,.140,.190),.20,.36)
glass2=mat('Window | opaque alternate blue reflection',(.112,.184,.244),.24,.24)
par=mat('Roof flashing | charcoal',(.065,.079,.076),.49,.14)
roof=mat('Roof | low prominence cool grey',(.53,.56,.56),.83)
B={}
def add(name,vs,fs,m):
 key=name,m.name; V,F=B.setdefault(key,([],[])); k=len(V);V.extend(vs);F.extend(tuple(k+i for i in f) for f in fs)
def cube(name,m,x0,x1,y0,y1,z0,z1):
 v=[(x,y,z) for z in (z0,z1) for y in (y0,y1) for x in (x0,x1)]
 add(name,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m)
def face(name,m,p,dy=-.135):
 if len(p)>2:add(name,[(x,dy,z) for x,z in p],[tuple(range(len(p)))],m)
def clip(p,key,o,keep):
 if not p:return []
 out=[]
 for i,b in enumerate(p):
  a=p[i-1]; f,g=keep*(a[key]-o),keep*(b[key]-o)
  if (f>=0)!=(g>=0):
   u=f/(f-g); out.append((a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1])))
  if g>=0:out.append(b)
 return out
def crop(poly,x0,x1,z0,z1):
 for key,limit,sg in [(0,x0,1),(0,x1,-1),(1,z0,1),(1,z1,-1)]: poly=clip(poly,key,limit,sg)
 return poly
def complement(x0,x1,z0,z1, holes):
 xs=sorted({x0,x1,*[p for h in holes for p in h[:2] if x0<p<x1]})
 zs=sorted({z0,z1,*[p for h in holes for p in h[2:] if z0<p<z1]})
 for a,b in zip(xs,xs[1:]):
  for c,d in zip(zs,zs[1:]):
   if not any(l<(a+b)/2<r and b0<(c+d)/2<t for l,r,b0,t in holes): yield a,b,c,d
lo=[(1.35,4.65,.56,2.70),(5.9,9.1,.56,2.70),(11.6,15.65,.40,2.70),(16.25,21.5,.08,2.70),(25.55,30.15,.48,2.70),(31.25,34.68,.49,2.70)]
up=[(1.35,4.30,4.37,5.88),(5.89,8.15,4.37,5.88),(9.27,11.68,4.37,5.88),(13.1,16.35,4.04,5.88),(18.83,22.08,4.58,5.88),(29.39,31.56,4.32,5.88)]
cube('OpaqueBacking',shell,0,W,.13,D,-.25,7.44)
cube('TopRoof',roof,.04,W-.04,.09,D-.09,7.39,7.52)
cube('FrontParapet',par,-.01,W+.01,-.12,-.052,7.34,7.47)
cube('LeftEave',par,-.055,.0,.0,D,7.28,7.42)
cube('RightEave',par,W,W+.055,.0,D,7.28,7.42)
cube('BackEave',par,0,W,D,D+.055,7.28,7.42)
base={(int(x),int(y)):v-Z-.18 for x,y,v in P['gradeSamples']}
def g(x,y):
 ix=min(36,max(0,int(x)));iy=min(19,max(0,int(y)))
 a=max(0,min(1,x-ix));b=max(0,min(1,y-iy))
 return (1-a)*(1-b)*base[ix,iy]+a*(1-b)*base[ix+1,iy]+(1-a)*b*base[ix,iy+1]+a*b*base[ix+1,iy+1]
def footing(a,b,n):
 ps=[]
 for i in range(n+1):
  t=i/n;x,y=a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])
  ps.extend([(x,y,g(x,y)),(x,y,.17)])
 add('GroundFittedValance',ps,[(i+2,i+3,i+1,i) for i in range(0,2*n,2)],brick)
footing((0,0),(W,0),37);footing((W,0),(W,D),20);footing((W,D),(0,D),37);footing((0,D),(0,0),20)
rng=Random(20231010)
for a,b,c,d in complement(0,W,-.50,3.26,lo):
 cube('MortarBacking',grout,a,b,-.079,.16,c,d)
 for iz in range(math.floor(c/.107),math.ceil(d/.107)):
  c0,c1=max(c,iz*.107+.009),min(d,(iz+1)*.107-.002)
  if c1-c0<.015:continue
  phase=(iz%2)*.139
  for ix in range(math.floor((a-phase)/.278),math.ceil((b-phase)/.278)):
   a0,a1=max(a,ix*.278+phase+.006),min(b,(ix+1)*.278+phase-.005)
   if a1-a0>.015:face('FrontBrickCourses',rng.choice(bmat),[(a0,c0),(a1,c0),(a1,c1),(a0,c1)],-.092)
for a,b,c,d in complement(0,W,3.23,7.38,up): cube('CladdingJointBacking',slab,a,b,-.117,-.09,c,d)
# Re-create the documented diagonal joints and selected blue/green rhombi as real face geometry.
# Window apertures crop the tile faces; the unphotographed flanks remain neutral shells.
fields=list(complement(0,W,3.29,7.36,up)); h=1.16; gap=.017
for i in range(-2,37):
 for j in range(-1,7):
  cx=1.06+i*h;cz=3.56+j*h
  if (i+j)%2:continue
  poly=[(cx,cz-h+gap),(cx+h-gap,cz),(cx,cz+h-gap),(cx-h+gap,cz)]
  for a,b,c,d in fields:
   if cx+h<=a or cx-h>=b or cz+h<=c or cz-h>=d:continue
   m=clad if (i*7+j*2)%11 else off
   if i>17 and ((i,j) in ((18,2),(21,3),(22,0),(24,2),(25,5),(27,1),(31,3))): m=blue
   if i>17 and ((i,j) in ((19,1),(24,4),(28,2),(32,4))):m=green
   face('DiagonalFacadePanels',m,crop(poly,a,b,c,d))
cube('CladdingHorizontalDatum',par,0,W,-.145,-.035,3.185,3.268)
def aperture(a,b,c,d,j,high):
 if high:b0=.087;M=par
 else:b0=.082;M=frame
 cube('OpaqueWindowSocket',frame,a,b,-.05,.114,c,d)
 for x0,x1,z0,z1 in [(a,a+b0,c,d),(b-b0,b,c,d),(a,b,c,c+b0),(a,b,d-b0,d)]:
  cube('SolidAluminiumFrame',M,x0,x1,-.171,-.02,z0,z1)
 div=3 if b-a>3.25 else 2
 for k in range(div):
  xl=a+b0+(b-a-2*b0)*k/div; xr=a+b0+(b-a-2*b0)*(k+1)/div
  cube('OpaqueWindowPane',glass if (k+j)%3 else glass2,xl+.022,xr-.022,-.086,-.048,c+b0+.018,d-b0-.018)
  if k>0:cube('SolidMullion',frame,xl-.026,xl+.026,-.14,-.045,c+b0,d-b0)
 if not high:
  cube('GroundLevelPanelBar',frame,a+b0,b-b0,-.132,-.042,c+(d-c)*.74,c+(d-c)*.74+.064)
  cube('ReferenceHorizontalSill',slab,a-.08,b+.08,-.21,-.082,c-.075,c-.02)
for j,p in enumerate(lo):aperture(*p,j,False)
for j,p in enumerate(up):aperture(*p,j,True)
for (name,mname),(V,F) in sorted(B.items()):
 me=bpy.data.meshes.new(name+' '+mname);me.from_pydata(V,[],F);me.update()
 ob=bpy.data.objects.new('CheonbukCommunity_'+name+'__'+mname,me);scene.collection.objects.link(ob);ob.parent=root;me.materials.append(bpy.data.materials[mname])
# native placement, edit on meter geometry; glTF carries runtime kilometre coordinates.
root.rotation_euler.z=A;root.location=(E,N,Z)
scene['scope']='Visible civic north facade only / no routes, grounds, interiors or adjacent structures'
scene['local_axes']='EPSG-like scene approximation, object coordinates in metres'
scene['evidence']='Gyeongju municipality news 265157 & official public calendar: 천북면 동산리 55-1'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'cheonbuk-community-exterior.blend'),compress=True)
root.location=(E/1000,N/1000,Z/1000);root.scale=(.001,.001,.001)
bpy.ops.export_scene.gltf(filepath=str(OUT/'cheonbuk-raw.glb'),export_format='GLB')
# Portable before-layout review: only this same exterior model, a generic studio plane, no terrain alterations shipped.
root.location=(0,0,0);root.rotation_euler.z=0;root.scale=(1,1,1)
bpy.ops.mesh.primitive_plane_add(size=140,location=(W/2,5,-.57));p=bpy.context.object;p.name='Review only - neutral matte ground';p.data.materials.append(mat('Review neutral floor',(.15,.166,.165)))
scene.world=bpy.data.worlds.new('Quiet cool daylight');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.695,.758,.855,1);bg.inputs[1].default_value=.37
def aim(obj,pos):obj.rotation_euler=(Vector(pos)-obj.location).to_track_quat('-Z','Y').to_euler()
def light(name,pos,power,size,t):
 bpy.ops.object.light_add(type='AREA',location=pos);ob=bpy.context.object;ob.name=name;ob.data.energy=power;ob.data.shape='DISK';ob.data.size=size;ob.data.color=t;aim(ob,(W/2,0,3))
light('Soft sunlit facade',(8,-28,26),6400,27,(1,.87,.73));light('Blue reflected fill',(40,-9,20),2700,22,(.68,.83,1))
scene.render.engine='CYCLES';scene.cycles.samples=36;scene.cycles.use_denoising=False
scene.render.resolution_x=1240;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
scene.view_settings.view_transform='AgX'
def cam(name,pos,target,lens):
 bpy.ops.object.camera_add(location=pos);o=bpy.context.object;o.name=name;o.data.lens=lens;aim(o,target);return o
cams=[(cam('Exterior only | north facade',(14,-46,9.4),(18,1,3.47),36),'facade'),(cam('Exterior only | northeast corner',(2,-20,5.1),(18,.1,3.83),48),'detail')]
scene.camera=cams[0][0];bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'cheonbuk-community-review.blend'),compress=True)
for camera,label in cams:
 scene.camera=camera;scene.render.filepath=str(OUT/('cheonbuk-community-'+label+'.jpg'));bpy.ops.render.render(write_still=True)
