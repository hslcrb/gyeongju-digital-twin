"""Photo-informed public exterior rim of the Hwangseong Park track stadium."""
import argparse,gzip,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser()
p.add_argument('output',type=Path)
p.add_argument('--render',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
repo=Path(__file__).resolve().parents[1]
data=json.loads((repo/'data/gyeongju-civic-stadium-exterior.json').read_text())
site=data['stadium'];out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(640767501)
palette={
    'RimWhite':(.683,.699,.674),'RimWeather':(.543,.573,.55),'RimJoints':(.374,.412,.39),
    'ConcreteCool':(.457,.492,.474),'ConcreteWarm':(.522,.51,.466),'TrimDark':(.217,.253,.24),
    'GlassDark':(.078,.106,.104),'GlassMuted':(.121,.163,.156),'GlassLight':(.19,.214,.201),
    'CanopyGreen':(.155,.275,.201),'CanopyBlue':(.132,.194,.182),'CanopyTrim':(.369,.43,.393),
    'RimSalmon':(.526,.251,.185),'RimBlue':(.091,.225,.409),'RimTeal':(.097,.294,.222),'RimRed':(.468,.123,.096),
    'MastGrey':(.409,.471,.449),'MastWhite':(.619,.674,.64),'LampDark':(.144,.171,.162),
    'LampFace':(.646,.688,.650),'Pavement':(.345,.367,.33),'FieldPreview':(.262,.315,.125),
}
mats={}
for name,rgb in palette.items():
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Roughness'].default_value=.89 if not name.startswith('Glass') else .37
    if name in ('RimWhite','RimWeather','ConcreteCool','ConcreteWarm','Pavement'):
        nt=m.node_tree;n=nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value=5.2;n.inputs['Detail'].default_value=2.
        co=nt.nodes.new('ShaderNodeTexCoord');bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.113
        nt.links.new(co.outputs['Object'],n.inputs['Vector'])
        nt.links.new(n.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    mats[name]=m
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

src=[Vector(x) for x in site['ring']]
if sum(a.x*b.y-b.x*a.y for a,b in zip(src,src[1:]+src[:1]))<0:src.reverse()
grid=json.load(gzip.open(repo/'data/gyeongju-scene.json.gz','rt'))['grid']
H=grid['heights']
def grade(x,y):
    x+=site['center'][0];y+=site['center'][1]
    A,B=(x-grid['x'])/grid['step'],(y-grid['y'])/grid['step']
    i,j=math.floor(A),math.floor(B)
    u,v=A-i,B-j;h1,h2,h3,h4=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
    return 2*(h1+(h2-h1)*u+(h4-h2)*v if u>=v else h1+(h4-h3)*u+(h3-h1)*v)-site['datum']
# Preserve every mapped vertex; subspans round the photographic oval, with
# max 0.65 m movement off each line chord.
path=[]
n=len(src)
for i in range(n):
    a,b,c,d=src[(i-1)%n],src[i],src[(i+1)%n],src[(i+2)%n]
    for j in range(5):
        t=j/5;line=b.lerp(c,t)
        rounded=.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)
        delta=rounded-line
        path.append(line+delta.normalized()*min(.65,delta.length) if delta.length>.000001 else line)
shape=[]
for i,p in enumerate(path):
    v=(path[(i+1)%len(path)]-path[i-1]).normalized()
    inward=Vector((-v.y,v.x))
    # West high exterior, east and curved ends lower, read from photograph.
    strength=0 if p.x>=-40 else min(1,(-p.x-40)/26)*max(0,1-abs(p.y+15)/74)
    base=grade(p.x,p.y)-.14
    top=6.65+2.95*strength+.34*math.cos(i/len(path)*math.tau)
    shape.append((p,inward,base,top,strength))
def P(u,of,z):
    p,N,*_=u
    return (p.x+N.x*of,p.y+N.y*of,z)
def skin(g,m,a,b,r1,r2,z1,z2):
    face(g,m,[P(a,r1,z1[0]),P(b,r1,z1[1]),P(b,r2,z2[1]),P(a,r2,z2[0])])
for k,(a,b) in enumerate(zip(shape,shape[1:]+shape[:1])):
    _,_,q0,z0,s0=a;_,_,q1,z1,s1=b
    base=(q0,q1);top=(z0,z1)
    s=(s0+s1)/2
    skin('01_WorldAlignedOuterShell','ConcreteCool' if k%6 else 'ConcreteWarm',a,b,0,0,base,(z0-1.83,z1-1.83))
    skin('01_WorldAlignedOuterShell','RimWeather',a,b,0,-.20,(z0-1.83,z1-1.83),(z0-1.71,z1-1.71))
    skin('02_WhiteUpperRibbon','RimWhite' if k%7 else 'RimWeather',a,b,-.20,-.20,(z0-1.71,z1-1.71),top)
    skin('02_WhiteUpperRibbon','RimWhite',a,b,-.20,.93,top,top)
    skin('02_WhiteUpperRibbon','RimWeather',a,b,.93,.93,top,(z0-1.07,z1-1.07))
    skin('03_TopSilhouette','RimJoints',a,b,.93,3.10,(z0-1.07,z1-1.07),(z0-1.52,z1-1.52))
    px,py=(a[0].x+b[0].x)/2,(a[0].y+b[0].y)/2
    if px>=-47 or abs(py)>48:
        m='RimSalmon' if px>36 and abs(py-7)<49 else 'RimBlue' if py<-49 else 'RimTeal' if py>32 else 'RimRed'
        skin('03_TopSilhouette',m,a,b,3.10,5.58,(z0-1.52,z1-1.52),(z0-1.97,z1-1.97))
    # External visible reinforced ribs, approximate rhythm; no gates/walks.
    p,N,baseV,topV,_=a
    if k%2==0 or s>.34:
        X,Y=p.x-.18*N.x,p.y-.18*N.y
        prism('04_ExteriorVerticalRibs','ConcreteWarm',(X,Y,baseV),(X,Y,topV-1.15),.42,.52)
    if s>.32:
        # The city's aerial photograph shows two horizontal dark facade rhythms
        # behind pale concrete edges. These are closed, approximate cladding.
        lo0=z0-4.15;lo1=z1-4.15
        for band in (0,1):
            drop=0 if band==0 else 1.92
            base0,base1=lo0-drop,lo1-drop
            if min(base0,base1)<min(q0,q1)+.45:continue
            skin('05_WestGrandstandFacade','GlassDark',a,b,-.31,-.31,(base0,base1),(base0+(1.56 if not band else 1.17),base1+(1.56 if not band else 1.17)))
            skin('05_WestGrandstandFacade','RimWhite',a,b,-.35,-.35,(base0-.33,base1-.33),(base0+.10,base1+.10))
            for j in range(4):
                u=(j+.11)/4;v=(j+.91)/4
                A=Vector(P(a,-.366,base0+.18)).lerp(Vector(P(b,-.366,base1+.18)),u)
                B=Vector(P(a,-.366,base0+.18)).lerp(Vector(P(b,-.366,base1+.18)),v)
                h=1.13 if not band else .84
                face('05_WestGrandstandFacade','GlassMuted' if (k+j+band)%5 else 'GlassLight',
                     [A,B,B+Vector((0,0,h)),A+Vector((0,0,h))])
        skin('05_WestGrandstandFacade','RimWhite',a,b,-.34,-.34,(z0-2.57,z1-2.57),(z0-2.20,z1-2.20))
        prism('05_WestGrandstandFacade','RimWhite',P(a,-.44,lo0-1.98),P(a,-.44,z0-2.31),.35,.44)
        # Roof panel geometry remains only over the main facade margin.
        o=(z0+1.02,z1+1.02);inside=(z0-.62,z1-.62)
        skin('06_WestCanopy','CanopyGreen' if k%3 else 'CanopyBlue',a,b,.69,9.66,o,inside)
        skin('06_WestCanopy','CanopyTrim',a,b,9.66,9.90,inside,(z0-.78,z1-.78))
        prism('06_WestCanopy','CanopyTrim',P(a,.75,z0+1.04),P(a,9.80,z0-.62),.23,.15)
        prism('06_WestCanopy','RimWhite',P(a,.81,z0-.24),P(a,.75,z0+1.00),.15,.16)
# Four floodlight silhouettes are publicly visible in the aerial. Placements
# and heights are only approximate, with no optical/electrical details.
for target in ((-63,-69),(49,-88),(-47,70),(70,74)):
    X,Y=target
    q=grade(X,Y)
    height=27 if X<0 else 25.5
    taper('07_FloodlightSkyline','MastGrey',(X,Y,q),(X,Y,q+height),.37,.164,12)
    taper('07_FloodlightSkyline','MastWhite',(X,Y,q+.02),(X,Y,q+.76),.61,.56,12)
    theta=math.atan2(-Y,-X)
    forward=Vector((math.cos(theta),math.sin(theta),0))
    across=Vector((-forward.y,forward.x,0))
    c=Vector((X,Y,q+height))+.24*forward
    A=c-1.34*across;B=c+1.34*across
    prism('08_FloodlightOpaquePanel','LampDark',A,B,.29,1.42)
    for j in range(8):
        x=-1.135+j*.323
        for row in range(4):
            local=c+x*across+Vector((0,0,-.48+row*.318))+.18*forward
            taper('08_FloodlightOpaquePanel','LampFace',local,local+.062*forward,.103,.101,8)
# Preview-only ground preserving polygon visibility. Never exported as a
# fill of the stadium, pitch, track or visitor circulation.
def preview():
    for y in range(-235,226,9):
        for x in range(-205,208,9):
            pts=[(a,b,grade(a,b)-.12) for a,b in [(x,y),(x+9,y),(x+9,y+9),(x,y+9)]]
            face('90_DSMPreview','FieldPreview',pts)
preview()
collections={}
for (g,m),(v,f) in buf.items():
    if g not in collections:
        c=bpy.data.collections.new(g);scene.collection.children.link(c);collections[g]=c
    mesh=bpy.data.meshes.new(g+'_'+m);mesh.from_pydata(v,[],f);mesh.update()
    o=bpy.data.objects.new(mesh.name,mesh);collections[g].objects.link(o);o.data.materials.append(mats[m])
scene['Scope']='Outdoor stadium envelope only. No field, track, seats, rooms, routes, gates or operations.'
scene['Public proof']='Gyeongju municipality aerial supplied 2026-05; KHN P FC and 2024 public images; OSM 640767501.'
scene['Map model width and length in metres']=(site['width'],site['length'])
world=bpy.data.worlds.new('Park daylight');world.use_nodes=True;scene.world=world
nt=world.node_tree;bg=nt.nodes['Background'];sky=nt.nodes.new('ShaderNodeTexSky')
sky.sky_type='NISHITA';sky.sun_disc=False;sky.sun_elevation=.81;sky.sun_rotation=-.57
nt.links.new(sky.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.21
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object
sun.rotation_euler=(.62,-.42,-.39);sun.data.energy=2.2;sun.data.angle=.12
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
def camera(a,b,l):
    cam.location=a;cam.rotation_euler=(Vector(b)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=l
camera((-252,-225,119),(0,0,7),51)
scene.render.engine='CYCLES';scene.cycles.samples=29
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1360;scene.render.resolution_y=820;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-civic-stadium-exterior.blend'),compress=True)
if args.render:
    scene.render.filepath=str(out/'gyeongju-civic-stadium-exterior.jpg');bpy.ops.render.render(write_still=True)
    camera((-158,-56,21),(-56,-14,5.71),45)
    scene.render.filepath=str(out/'gyeongju-civic-stadium-exterior-detail.jpg');bpy.ops.render.render(write_still=True)
x,y=site['center'];z=site['datum']
mx=Matrix.Translation((x*.001,y*.001,z*.001)) @ Matrix.Scale(.001,4)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type=='MESH' and not o.name.startswith('90_DSMPreview'):
        o.matrix_world=mx @ o.matrix_world;o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-civic-stadium-exterior.glb'),export_format='GLB',use_selection=True)
