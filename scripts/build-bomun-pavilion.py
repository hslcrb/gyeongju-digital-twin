"""Generate an original public-exterior interpretation of Bomunjeong."""
import argparse,gzip,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
parser=argparse.ArgumentParser()
parser.add_argument('output',type=Path)
parser.add_argument('--render',action='store_true')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
repo=Path(__file__).resolve().parents[1]
ref=json.loads((repo/'data/bomun-pavilion-exterior.json').read_text())
grid=json.load(gzip.open(repo/'data/gyeongju-scene.json.gz','rt'))['grid']
H=grid['heights']
x0,y0=ref['projectedCenter']
def height(x,y):
    a,b=(x+x0-grid['x'])/grid['step'],(y+y0-grid['y'])/grid['step']
    i,j=math.floor(a),math.floor(b)
    u,v=a-i,b-j
    A,B,C,D=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
    return 2*(A+(B-A)*u+(D-B)*v if u>=v else A+(D-C)*u+(C-A)*v)
datum=height(0,0)
out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(19400507)
palette={
 'tile':(.075,.072,.070),'tile-edge':(.110,.096,.081),'tile-gray':(.100,.104,.104),'crest':(.129,.117,.098),
 'cedar':(.201,.074,.031),'cedar-light':(.351,.146,.063),'cedar-dark':(.106,.038,.020),
 'brick-red':(.304,.078,.033),'teal':(.069,.157,.126),'gold':(.525,.313,.112),'jewel':(.089,.184,.164),
 'stone':(.282,.286,.249),'stone-warm':(.35,.337,.278),'soil':(.135,.118,.080),'grass':(.145,.216,.090),
 'moss':(.117,.193,.072),'water':(.048,.114,.124),'bark':(.144,.087,.052),'twig':(.240,.142,.087),
 'cream':(.925,.789,.774),'rose':(.793,.382,.535),'blush':(.938,.582,.729),'olive':(.208,.295,.075),
 'scarlet':(.608,.086,.033),'amber':(.740,.253,.047),'yellow':(.710,.378,.070),'maple-dark':(.346,.072,.031),
 'small-leaf':(.104,.210,.070),'small-leaf-lite':(.261,.363,.096),
}
mats={}
for k,c in palette.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1)
 bs.inputs['Roughness'].default_value=.12 if k=='water' else .85 if k not in ('tile','tile-gray','gold') else .66
 if k=='water':
  n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.8;n.inputs['Detail'].default_value=2.
  bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.024
  coords=m.node_tree.nodes.new('ShaderNodeTexCoord');m.node_tree.links.new(coords.outputs['Object'],n.inputs['Vector']);m.node_tree.links.new(n.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
 if k in ('stone','stone-warm','soil','grass','moss','bark','cedar','cedar-light'):
  n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=5.5 if k!='bark' else 11.;n.inputs['Detail'].default_value=4.
  coords=m.node_tree.nodes.new('ShaderNodeTexCoord');m.node_tree.links.new(coords.outputs['Object'],n.inputs['Vector'])
  scale=m.node_tree.nodes.new('ShaderNodeValToRGB');scale.color_ramp.elements[0].position=.12;scale.color_ramp.elements[1].position=.92
  scale.color_ramp.elements[0].color=(*(i*.56 for i in c),1);scale.color_ramp.elements[1].color=(*(i*1.33 for i in c),1)
  m.node_tree.links.new(n.outputs['Fac'],scale.inputs[0]);m.node_tree.links.new(scale.outputs[0],bs.inputs['Base Color'])
 mats[k]=m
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

def ring(r,z,a=0): return [Vector((r*math.cos(a+i*math.tau/8),r*math.sin(a+i*math.tau/8),z)) for i in range(8)]
angle=math.radians(ref['orientationDegrees'])
def rings(g,m,a,b):
 for i in range(8):
  j=(i+1)%8;face(g,m,[a[i],a[j],b[j],b[i]])
def stack(g,m,bottom,top,r0,r1):
 a,b=ring(r0,bottom,angle),ring(r1,top,angle)
 rings(g,m,a,b);face(g,m,a[::-1]);face(g,m,b)
def rod(g,m,a,b,w,d=None):prism(g,m,a,b,w,d)
stack('01_OctagonStoneBase','stone',-.17,.21,2.93,2.89)
stack('01_OctagonStoneBase','stone-warm',.21,.32,2.91,2.91)
stack('02_TimberDeck','cedar-dark',.32,.51,2.79,2.79)
stack('02_TimberDeck','cedar',.51,.60,2.81,2.81)
P=ring(2.37,0,angle)
for i,A in enumerate(P):
 B=P[(i+1)%8];x,y,*_=A
 taper('03_VisibleSupportPosts','stone',(x,y,-.13),(x,y,.56),.235,.201,10)
 taper('03_VisibleSupportPosts','cedar',(x,y,.52),(x*.981,y*.981,3.20),.123,.106,10)
 taper('03_VisibleSupportPosts','cedar-light',(x,y,.56),(x,y,.69),.132,.125,10)
 a,b=A.lerp(B,.046),A.lerp(B,.954)
 if i!=ref['openRailingBay']:
  for z,m,w in ((.70,'cedar',.10),(1.39,'cedar-light',.131),(.88,'cedar-dark',.055)):
   rod('04_ExteriorRail','cedar' if z==.7 else m,(a.x,a.y,z),(b.x,b.y,z),w,w)
  for j in range(1,10):
   p=A.lerp(B,j/10);z=1.39
   rod('04_ExteriorRail','cedar-light' if j%2 else 'cedar',(p.x,p.y,.71),(p.x,p.y,z),.054,.067)
 for z,m,w in ((2.89,'brick-red',.24),(3.01,'teal',.127),(3.16,'cedar-dark',.20)):
  rod('05_ExteriorBrackets',m,(A.x,A.y,z),(B.x,B.y,z),w,w)
 for t in (.10,.50,.90):
  b=A.lerp(B,t)
  for j,(m,h) in enumerate((('cedar-dark',.14),('teal',.21),('brick-red',.28),('jewel',.354))):
   o=b.normalized()*(.16+j*.09)
   rod('05_ExteriorBrackets',m,(b.x-o.x,b.y-o.y,2.80+h),(b.x+o.x,b.y+o.y,2.80+h),.146,.092)
# Eight curved tiled surfaces. Ridge and tile seam are explicit editable mesh.
corners=ring(3.68,0,angle)
def roof(side,t,u):
 a,b=corners[side],corners[(side+1)%8]
 p=a.lerp(b,t)*(1-u)
 z=3.13 + .40*abs(2*t-1)**2.0*(1-u)**2+1.99*u**1.8
 return Vector((p.x,p.y,z))
for i in range(8):
 for j in range(20):
  t0,t1=j/20,(j+1)/20
  for k in range(13):
   u0,u1=k/13,(k+1)/13
   d=[roof(i,t0,u0),roof(i,t1,u0),roof(i,t1,u1),roof(i,t0,u1)]
   face('06_EightCurvedRoofFaces','tile' if rng.random()>.23 else 'tile-gray',d)
   p,q=roof(i,t0,u0),roof(i,t0,min(1,u1+.009))
   p.z+=.024;q.z+=.024
   taper('07_IndividualTiledSeams','tile-edge' if j%6==0 else 'tile',p,q,max(.014,.060*(1-u0)),max(.012,.056*(1-u1)),7)
  a,b=roof(i,t0,0),roof(i,t1,0)
  rod('08_EavesFascia','cedar-dark',a-Vector((0,0,.085)),b-Vector((0,0,.085)),.163,.140)
  taper('08_EavesTileEnds','tile-edge',a,Vector((a.x*.98,a.y*.98,a.z)),.063,.060,8)
 for k in range(18):
  a,b=roof(i,0,k/18),roof(i,0,(k+1)/18)
  a.z+=.06;b.z+=.06
  taper('09_HipRidges','crest',a,b,.078*(1-.34*k/18),.074*(1-.34*k/18),9)
stack('10_TopTerracottaFinial','crest',5.02,5.16,.17,.20)
stack('10_TopTerracottaFinial','stone-warm',5.16,5.35,.21,.083)
stack('10_TopTerracottaFinial','gold',5.35,5.49,.082,.012)
water_ring=[Vector(p) for p in ref['primaryPondRing']]
def in_water(x,y):
 return sum(1 for a,b in zip(water_ring,water_ring[1:]+water_ring[:1]) if ((a.y>y)!=(b.y>y)) and x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x)%2==1
def shore_dist(x,y):
 p=Vector((x,y));d=1e9
 for a,b in zip(water_ring,water_ring[1:]+water_ring[:1]):
  w=b-a;t=max(0,min(1,(p-a).dot(w)/w.length_squared))
  d=min(d,(p-(a+t*w)).length)
 return -d if in_water(x,y) else d
bounds=ref['regionalJoinLocalMetres']
water=-.84
def local_grade(x,y):
 d=shore_dist(x,y)
 inset=water+max(-.20,min(1.20,d*.24))
 pavilion_blend=max(0,min(1,(6.0-math.hypot(x,y))/2.2))
 inset=(1-pavilion_blend)*inset+.03*pavilion_blend
 edge=min(x-bounds[0],bounds[2]-x,y-bounds[1],bounds[3]-y)
 alpha=max(0,min(1,edge/11));alpha=alpha*alpha*(3-2*alpha)
 gr=height(x,y)-datum
 return (1-alpha)*gr+alpha*inset
# The patch is display grade, tied to regional interpolated height precisely on
# its outside boundary. Interior lower triangles are solely to reveal ripples;
# this is not a bathymetry surface or a water obstacle.
def build_ground():
 sx,sy,ex,ey=bounds
 for y in range(sy,ey):
  for x in range(sx,ex):
   qp=[(x,y),(x+1,y),(x+1,y+1),(x,y+1)]
   vertices=[(a,b,local_grade(a,b)) for a,b in qp]
   n=shore_dist(x+.5,y+.5)
   m='soil' if n<-.35 else 'grass'
   name='BomunScenicBankMesh' if n>=0 else 'BomunDisplayOnlyWaterMask'
   face(name,m,vertices[:3]);face(name,m,[vertices[0],vertices[2],vertices[3]])
build_ground()
face('11_PrimaryPond_DisplaySurface','water',[(p.x,p.y,water) for p in water_ring[::-1]])
def stone(g,m,p,scale):
 x,y,z=p;r=scale
 layers=[]
 for h,s in ((-.28,.67),(-.07,1),(.29,.75),(.41,.30)):
  layers.append([(x+(s*r)*math.cos(i*math.tau/7)*(1+rng.uniform(-.16,.18)),y+(s*r*.67)*math.sin(i*math.tau/7)*(1+rng.uniform(-.16,.18)),z+h*r+rng.uniform(-.05,.05)*r) for i in range(7)])
 for a,b in zip(layers,layers[1:]):
  for i in range(7):
   j=(i+1)%7;face(g,m,[a[i],a[j],b[j],b[i]])
 face(g,m,layers[-1])
for a,b in zip(water_ring,water_ring[1:]+water_ring[:1]):
 for t in [rng.uniform(.07,.92) for _ in range(max(1,int((b-a).length/2.7)))]:
  p=a.lerp(b,t);d=(b-a).normalized();p+=Vector((-d.y,d.x))*rng.uniform(.55,1.35)
  z=local_grade(p.x,p.y)
  stone('12_VisibleShoreStones',rng.choice(['stone','stone-warm']), (p.x,p.y,z),rng.uniform(.24,.81))
# Seasonal plants are original open geometry. Local representatives, not an
# inventory. Each tree has distinct trunk, branch and leaf/petal objects.
def ellipse(g,m,P,U,V,a,b,count=7,bend=.12):
 p=Vector(P)
 ring=[p+U*(math.cos(i*math.tau/count)*a)+V*(math.sin(i*math.tau/count)*b) for i in range(count)]
 face(g,m,ring)
def leaf(g,m,P,angle,L,maple):
 p=Vector(P);u=Vector((math.cos(angle),math.sin(angle),rng.uniform(-.55,.55))).normalized()
 v=u.cross(Vector((rng.uniform(-.4,.4),rng.uniform(-.4,.4),1))).normalized()
 if maple:
  outline=[(-.66,0),(-.48,.25),(-.33,.54),(-.13,.29),(.38,.66),(.24,.25),(.97,0),(.24,-.25),(.38,-.66),(-.13,-.29),(-.33,-.54),(-.48,-.25)]
 else: outline=[(-.63,0),(-.35,.30),(.12,.34),(.70,0),(.12,-.34),(-.35,-.30)]
 vertices=[p+L*(a*u+b*v) for a,b in outline]
 face(g,m,vertices)
def plant(idx,species,x,y,Hh,context=False):
 spring=species=='spring-cherry';droop=idx in (0,3);scale=Hh/6.5
 group=('PreviewTree_' if context else '13_Tree_')+f'{idx:02}_{species}'
 pos=Vector((x,y,preview_grade(x,y) if context else local_grade(x,y)));apex=pos+Vector((rng.uniform(-.8,.8),rng.uniform(-.5,.5),Hh*.88))
 trunk=[pos,pos.lerp(apex,.36)+Vector((-.33,.17,0)),pos.lerp(apex,.70)+Vector((-.16,-.30,0)),apex]
 for k in range(3):
  taper(group+'_Trunk','bark',trunk[k],trunk[k+1],scale*[.23,.16,.095][k],scale*[.161,.095,.031][k],10)
 for i in range(11):
  theta=i*2.39996+idx*.61;start=pos.lerp(apex,.29+i*.041)
  r=(3.65-i*.18)*scale*rng.uniform(.66,1.14)
  f=Vector((math.cos(theta),math.sin(theta),0))
  mid=start+f*.64*r+Vector((0,0,(.85+.13*i)*scale))
  end=start+f*r+Vector((0,0,(1.30+.15*i-(.67 if droop else 0))*scale))
  f90=Vector((-f.y,f.x,0))*(rng.uniform(-.36,.37)*scale)
  elbow=start.lerp(mid,.54)+f90+Vector((0,0,-.18*scale))
  bend=mid.lerp(end,.52)-f90*.38+Vector((0,0,.075*scale))
  taper(group+'_Branch','bark',start,elbow,.094*scale,.075*scale,8)
  taper(group+'_Branch','bark',elbow,mid,.075*scale,.053*scale,8)
  taper(group+'_Branch','twig',mid,bend,.053*scale,.028*scale,7)
  taper(group+'_Branch','twig',bend,end,.028*scale,.010*scale,7)
  for k in range(5):
   T=mid.lerp(end,k/5)
   theta2=theta+rng.choice([-1,1])*rng.uniform(.3,1.25)
   off=Vector((math.cos(theta2),math.sin(theta2),(-.40 if droop else .61)+rng.uniform(-.15,.38)))*scale*rng.uniform(.8,1.8)
   tip=T+off
   taper(group+'_Twig','twig',T,tip,.028*scale,.004*scale,6)
   for j in range(30 if not context else 23):
    p=T.lerp(tip,rng.uniform(.29,1.14))+Vector((rng.gauss(0,.35),rng.gauss(0,.35),rng.gauss(0,.34)))*scale
    L=scale*rng.uniform(.105,.265)
    if spring:
     leaf('Autumn_'+group+'_MatureLeaves',rng.choice(['small-leaf','olive','small-leaf-lite']),p,theta2,L,False)
     m=rng.choices(['cream','rose','blush','small-leaf'],[52,19,22,7])[0]
     if m=='small-leaf':leaf('Spring_'+group+'_YoungLeaves',m,p,theta2,L,False)
     else:
      a=rng.uniform(0,math.tau);U=Vector((math.cos(a),math.sin(a),.22)).normalized();V=U.cross(Vector((0,0,1))).normalized()
      for j in range(5):
       t=j*math.tau/5;D=U*math.cos(t)+V*math.sin(t);Q=U*(-math.sin(t))+V*math.cos(t)
       ellipse('Spring_'+group+'_FivePetalBlossoms',m,p+D*L*.36,D,Q,L*.34,L*.24,5)
    else:
     m=rng.choices(['scarlet','amber','yellow','maple-dark'],[37,23,19,21])[0]
     leaf('Autumn_'+group+'_PalmateLeaves',m,p,theta2+rng.uniform(-1.9,1.9),L,True)
     leaf('Spring_'+group+'_PalmateLeaves',rng.choice(['olive','small-leaf-lite','small-leaf']),p,theta2+rng.uniform(-1.9,1.9),L,True)
for i,(s,x,y,h) in enumerate([
 ('spring-cherry',-52,6,7.0),('autumn-maple',-30,6,6.6),('autumn-maple',-42,-23,6.25),
 ('spring-cherry',-55,-17,7.3),('spring-cherry',-6,9,6.3),('autumn-maple',10,-11,7.5),
 ('spring-cherry',4,14,7.5),('autumn-maple',-17,-27,5.7),('spring-cherry',-25,16,7.9),
 ('autumn-maple',14,6,6.6),('spring-cherry',-61,-1,6.25),('autumn-maple',-12,18,6.0),
 ]):
 if in_water(x,y):raise ValueError(f'tree {i} inside water')
 plant(i,s,x,y,h)
def reeds(g,x,y,n):
 z=local_grade(x,y)
 for i in range(n):
  a=rng.uniform(0,math.tau);L=rng.uniform(.15,.66);w=rng.uniform(.02,.047)
  d=Vector((math.cos(a),math.sin(a),0));q=Vector((-d.y,d.x,0))*w;c=Vector((x,y,z))
  P=c+d*rng.uniform(.05,.27);M=P+d*L*.27+Vector((0,0,L*.58))
  face(g,rng.choice(['small-leaf','small-leaf-lite']),[P-q,P+q,M+q*.5,M-q*.5])
  face(g,rng.choice(['small-leaf','small-leaf-lite']),[M-q*.5,M+q*.5,P+d*L*.60+Vector((0,0,L))])
for _ in range(192):
 x=rng.uniform(-65,18);y=rng.uniform(-28,18)
 if math.hypot(x,y)>4.8 and 0.4<shore_dist(x,y)<4.5:reeds('14_ShorelineGrassBlades',x,y,rng.randrange(8,21))
# Standalone preview context only, omitted from GLB. Regional app already has a
# landscape/woodland; this just provides aggregate silhouettes to a Blender
# render, without fake buildings or claimed tree positions outside the asset.
def preview_grade(x,y):
 cX=min(bounds[2],max(bounds[0],x));cY=min(bounds[3],max(bounds[1],y))
 d=math.hypot(cX-x,cY-y)
 gr=local_grade(cX,cY)
 if d==0:return gr
 undulation=2.5*math.sin(x*.07)*math.cos(y*.06)+.04*max(0,y)
 return gr*(1-min(1,d/21))+undulation*min(1,d/21)
for y in range(-116,106,2):
 for x in range(-136,106,2):
  if bounds[0]<=x<bounds[2] and bounds[1]<=y<bounds[3]:continue
  points=[(a,b,preview_grade(a,b)) for a,b in [(x,y),(x+2,y),(x+2,y+2),(x,y+2)]]
  face('PreviewOnly_ContextGrade', 'grass',points)
for i in range(14):
 x=-76+i*8.7+rng.uniform(-2,2);y=25+rng.uniform(1,8)
 plant(i,'autumn-maple',x,y,rng.uniform(8.,11.2),True)
# Organize authoring collections; scene-local origin centres the editable file.
root=scene.collection
def collection(name):
 c=bpy.data.collections.new(name);root.children.link(c);return c
art=collection('Bomunjeong | public pavilion')
shr=collection('Primary pond | public scenery')
base=collection('Tree structure | all seasons')
seasons={name:collection(name+' | foliage variants') for name in ('Spring','Autumn')}
staging=collection('Preview studio | not exported')
assets=[]
def materialize():
 groups={}
 for (name,m),part in buf.items():groups.setdefault(name,[]).append((m,part))
 for name,items in groups.items():
  vs=[];fs=[];mis=[]
  for i,(m,(verts,faces)) in enumerate(items):
   a=len(vs);vs+=verts;fs += [tuple(a+x for x in f) for f in faces];mis += [i]*len(faces)
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update()
  for m,_ in items:mesh.materials.append(mats[m])
  for poly,i in zip(mesh.polygons,mis):poly.material_index=i
  o=bpy.data.objects.new(name,mesh)
  c=(seasons[name.split('_')[0]] if name.startswith(('Spring_','Autumn_')) else
      base if name.startswith('13_') else art if name[:2].isdigit() and int(name[:2])<=10 else shr)
  if name.startswith('Preview') or '_PreviewTree_' in name:
   if name.startswith(('Spring_','Autumn_')):c.objects.link(o)
   else:staging.objects.link(o)
  else:c.objects.link(o);assets.append(o)
materialize()
def set_season(k):
 for season,c in seasons.items():
  for o in c.objects:o.hide_render=o.hide_viewport=(k!=season)
 scene['season_preview']=k
scene['coordinate_origin_world_metres']=[x0,y0,datum]
scene['waterscape_notice']='Visual scene only; neither water depth nor garden layout is surveyed'
set_season('Spring')
# Native Blender save retains optional autumn fall foliage and world setup.
cam=bpy.data.objects.new('Camera | public shoreline view',bpy.data.cameras.new('Architectural lens'));staging.objects.link(cam);scene.camera=cam
def frame(p,target,lens):
 cam.location=p;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
def light(name,kind,pos,energy,color,target=(0,0,0)):
 l=bpy.data.lights.new(name,kind);o=bpy.data.objects.new(name,l);staging.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();l.energy=energy;l.color=color
 return l
sun=light('Warm Sun','SUN',(-33,-49,43),2.6,(1,.872,.72));sun.angle=.075
world=bpy.data.worlds.new('Horizon and Sun');scene.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');sky=world.node_tree.nodes.new('ShaderNodeTexSky');sky.sky_type='HOSEK_WILKIE';sky.turbidity=2.7;sky.sun_direction=Vector((-.45,-.65,.68));world.node_tree.links.new(sky.outputs['Color'],bg.inputs[0]);bg.inputs[1].default_value=.65
scene.render.engine='CYCLES'
scene.cycles.samples=22
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1440;scene.render.resolution_y=900
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.78
frame((-36,-21,3.5),(-12,-1.4,2.4),42)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'bomun-pavilion-exterior.blend'),compress=True)
# Actual glTF is authored in the same projected-rigid global projection.
for o in assets:
 o.location=(x0,y0,datum);o.scale=(.001,.001,.001)
 # Translation follows the same kilometre units used for local dimensions.
 o.location*=.001
 if not o.hide_viewport:o.select_set(True)
# Procedural color/bump nodes have no glTF equivalents. Preserve the
# original native network, while exporting the intended browser base colors.
restorations=[]
for key,m in mats.items():
 socket=m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']
 for link in tuple(socket.links):
  restorations.append((m.node_tree,link.from_socket,socket));m.node_tree.links.remove(link)
 socket.default_value=(*palette[key],1)
bpy.ops.export_scene.gltf(filepath=str(out/'bomun-pavilion-exterior.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for tree,source,target in restorations:tree.links.new(source,target)
for o in assets:o.select_set(False);o.location=(0,0,0);o.scale=(1,1,1)
if args.render:
 for season,eye,target,lens in [('Spring',(-36,-21,3.5),(-12,-1.4,2.4),42),('Autumn',(-21,-12,3.3),(-1,0,2.35),56)]:
  set_season(season);frame(eye,target,lens);scene.render.filepath=str(out/('bomun-pavilion-exterior-'+season.lower()+'.jpg'));bpy.ops.render.render(write_still=True)
