"""Photo- and map-informed public exterior of Bunhwangsa's surviving stone pagoda."""
import argparse,gzip,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
from mathutils.geometry import tessellate_polygon

p=argparse.ArgumentParser()
p.add_argument('output',type=Path)
p.add_argument('--render',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
repo=Path(__file__).resolve().parents[1]
site=json.loads((repo/'data/bunhwangsa-exterior.json').read_text())
out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
rng=random.Random(48003)
materials={}
palette={
    'DarkAndesite':(.114,.133,.138),'SlateAndesite':(.146,.160,.162),'WarmAndesite':(.159,.151,.134),
    'GreyAndesite':(.177,.183,.172),'EdgeStone':(.200,.196,.178),'StoneMortar':(.078,.086,.081),
    'MossOlive':(.105,.127,.065),'MossWeather':(.127,.145,.091),
    'GraniteLight':(.382,.346,.270),'GraniteShade':(.265,.252,.204),'Sculpture':(.332,.307,.236),
    'WearPale':(.451,.424,.352),'PortalDepth':(.042,.034,.024),'GroundSand':(.350,.286,.178),
    'GroundPebble':(.286,.247,.194),'GrassEdge':(.186,.214,.089),
    'TempleWood':(.212,.072,.045),'TempleDarkWood':(.126,.051,.034),
    'TemplePlaster':(.440,.351,.231),'TempleRoof':(.094,.117,.119),'TempleRoofRidge':(.158,.172,.156),
}
for name,rgb in palette.items():
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value=(*rgb,1)
    n.inputs['Roughness'].default_value=.94
    # Offline-only fine surface relief, without external texture dependencies.
    if not name.startswith('Temple') and name!='PortalDepth':
        nt=m.node_tree
        noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=32 if 'Ground' not in name else 53
        noise.inputs['Detail'].default_value=2.3
        coordinates=nt.nodes.new('ShaderNodeTexCoord')
        nt.links.new(coordinates.outputs['Object'],noise.inputs['Vector'])
        bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.35
        bump.inputs['Distance'].default_value=.020 if 'Ground' not in name else .010
        nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],n.inputs['Normal'])
    materials[name]=m
batches={}
def face(g,m,pts,smooth=False):
    v,f,s=batches.setdefault((g,m),([],[],[]));f.append(tuple(range(len(v),len(v)+len(pts))));v.extend(pts);s.append(smooth)
def tr(p,center=(0,0,0),angle=0):
    x,y,z=p;c,s=math.cos(angle),math.sin(angle)
    return (center[0]+x*c-y*s,center[1]+x*s+y*c,center[2]+z)
def box(g,m,x,y,z,w,d,h,angle=0):
    if min(w,d,h)<.005:return
    pts=[tr((sx*w/2,sy*d/2,sz*h/2),(x,y,z),angle) for sx,sy,sz in
         [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    for ind in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        face(g,m,[pts[i] for i in ind])
def stone(g,m,x,y,z,w,d,h,angle=0,bevel=.018):
    # Three polygonal bands form individually chipped weight-bearing stones.
    c=min(bevel,w*.15,d*.16,h*.18)
    verts=[]
    for layer,pz in enumerate((-h/2,-h/2+c,h/2-c,h/2)):
        ex=w/2-c*(layer in (0,3));ey=d/2-c*(layer in (0,3))
        corner=min(c,ex*.35,ey*.35)
        ring=[(-ex+corner,-ey),(ex-corner,-ey),(ex,-ey+corner),(ex,ey-corner),
              (ex-corner,ey),(-ex+corner,ey),(-ex,ey-corner),(-ex,-ey+corner)]
        verts.append([tr((px,py,pz+rng.uniform(-c*.11,c*.11)),(x,y,z),angle) for px,py in ring])
    face(g,m,list(reversed(verts[0])))
    face(g,m,verts[-1])
    for a,b in zip(verts,verts[1:]):
        for i in range(8):
            k=(i+1)%8
            face(g,m,[a[i],a[k],b[k],b[i]])
def lobe(g,m,c,r,angle=0,n=10,k=6):
    # Small hand-shaped stone component, linked by overlapping silhouette.
    rings=[]
    for j in range(1,k):
        phi=-math.pi/2+j*math.pi/k
        ring=[tr((r[0]*math.cos(phi)*math.cos(i*math.tau/n),
                  r[1]*math.cos(phi)*math.sin(i*math.tau/n),r[2]*math.sin(phi)),c,angle) for i in range(n)]
        rings.append(ring)
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(n):
            o=(i+1)%n
            face(g,m,[a[i],a[o],b[o],b[i]],True)
    for i in range(n):
        o=(i+1)%n
        face(g,m,[(c[0],c[1],c[2]-r[2]),rings[0][o],rings[0][i]],True)
        face(g,m,[rings[-1][i],rings[-1][o],(c[0],c[1],c[2]+r[2])],True)

span=site['pagoda']['bodyWidth']
depth=site['pagoda']['bodyDepth']
contour=site['pagoda']['aspect']
grade=site['pagoda']['surfaceWorldY']*1000
body=span
foundation=site['pagoda']['foundationWidth']
foundationDepth=site['pagoda']['foundationDepth']
stoneMix=['DarkAndesite','SlateAndesite','WarmAndesite','GreyAndesite','SlateAndesite','EdgeStone']
angles=[i*math.pi/2 for i in range(4)]
angle=site['pagoda']['angleRadians']
# Base and irregular natural-rock retaining faces. Floor mass stays solid.
box('01_FoundationCore','MossWeather',0,0,.37,foundation-.18,foundationDepth-.18,.76)
for k,a in enumerate(angles):
    normal=foundationDepth/2 if not k%2 else foundation/2
    w=foundation if not k%2 else foundationDepth
    facew=w/18
    for row in range(3):
        for j in range(18):
            x=-w/2+(j+.5)*facew+(rng.uniform(-.105,.105) if j not in (0,17) else 0)
            pos=tr((x,-normal+.050,.15+row*.247),(0,0,0),a)
            m=rng.choice(['GraniteShade','GraniteLight','SlateAndesite','MossWeather','WarmAndesite'])
            stone('02_NaturalFoundation',m,*pos,facew-rng.uniform(.031,.077),.42,rng.uniform(.196,.253),a,.054)
for i in range(52):
    a=rng.random()*math.tau;r=rng.uniform(.42,.98)
    x=math.cos(a)*foundation*.49*r;y=math.sin(a)*foundationDepth*.49*r
    if abs(x)<body*.51 and abs(y)<depth*.51:continue
    box('03_FoundationWeather','MossOlive' if i%3 else 'GroundPebble',x,y,.764+rng.uniform(-.011,.011),
        rng.uniform(.28,.72),rng.uniform(.14,.35),rng.uniform(.012,.03),a)
# Distinct lower plinth and walls, with four genuinely recessed but blind niches.
box('04_LowerPlinth','GraniteLight',0,0,.876,body*1.062,depth*1.062,.244)
doorWidth=body*.162
portalZ=(.96,2.57)
for side,a in enumerate(angles):
    w=body if not side%2 else depth
    rather=depth if not side%2 else body
    y=-rather*.5
    def put(type_,m,x,y,z,W,D,H):
        X,Y,Z=tr((x,y,z),(0,0,0),a)
        box(type_,m,X,Y,Z,W,D,H,a)
    # Back plane is visually dark; no inferred passage or interior modeled.
    put('05_RecessedNiches','PortalDepth',0,y+.47,(portalZ[0]+portalZ[1])/2,doorWidth,.04,portalZ[1]-portalZ[0])
    for sgn in (-1,1):
        put('05_RecessedNiches','GraniteShade',sgn*doorWidth*.5,y+.17,1.78,.105,.58,1.67)
        post=sgn*doorWidth*.69
        put('06_PortalStoneFrames','GraniteLight',post,y-.035,1.77,doorWidth*.32,.26,1.68)
        put('06_PortalStoneFrames','GraniteShade',post,y-.11,1.03,doorWidth*.39,.36,.19)
        # Partial hand-carved silhouettes (not scans). Different arm stance on each side.
        g='07_GuardianRelief'
        def relief(x,z,rr,mat='Sculpture'):
            lobe(g,mat,tr((x,y-.185,z),(0,0,0),a),rr,a,8,5)
        relief(post,2.20,(.101,.045,.154),'GraniteShade')
        relief(post,2.16,(.080,.075,.093),'GraniteLight')
        relief(post+sgn*.015,1.979,(.134,.083,.185))
        relief(post-sgn*.122,1.99,(.056,.072,.152))
        relief(post+sgn*.115,1.916,(.058,.068,.116))
        relief(post-sgn*.064,1.73,(.076,.070,.159))
        relief(post+sgn*.073,1.64,(.070,.062,.153))
        relief(post,1.58,(.107,.048,.096),'WearPale')
    put('06_PortalStoneFrames','GraniteLight',0,y-.065,2.63,doorWidth*1.83,.36,.25)
    put('06_PortalStoneFrames','GraniteShade',0,y-.032,1.06,doorWidth*1.49,.32,.115)
    # True modeled courses. Backer is broken around the portal to keep its depth.
    for lo,hi in [(-w/2,-doorWidth*.48),(doorWidth*.48,w/2)]:
        put('08_FirstStoreyBacking','StoneMortar',(lo+hi)/2,y+.09,2.43,hi-lo,.26,2.89)
    put('08_FirstStoreyBacking','StoneMortar',0,y+.09,3.21,w,.26,1.35)
    for row in range(21):
        z=1.05+row*.135
        n=round(w/.289)
        ww=w/n
        for j in range(n):
            x=-w/2+(j+.5)*ww+(.095 if row%2 and j<n-1 else 0)
            if z<2.68 and abs(x)<doorWidth*.73:continue
            pos=tr((x,y-.06+rng.uniform(-.014,.017),z+rng.uniform(-.010,.009)),(0,0,0),a)
            m=rng.choice(stoneMix if rng.random()>.069 else ['MossWeather','WearPale','GraniteShade'])
            if (row+side+j)%13==0:
                stone('09_FirstStoreyAndesite',m,*pos,ww*rng.uniform(.90,1),.125,rng.uniform(.112,.135),a,.014)
            else: box('09_FirstStoreyAndesite',m,*pos,ww*rng.uniform(.89,1),.13,rng.uniform(.111,.135),a)

def course(g,z,width,thick,texture=True):
    D=width*contour
    box(g,'DarkAndesite',0,0,z,width,D,thick)
    if not texture:return
    for k,a in enumerate(angles):
        w=width if not k%2 else D;deep=D if not k%2 else width
        n=round(w/.43)
        for j in range(n):
            u=w/n
            x=-w/2+(j+.5)*u
            X,Y,Z=tr((x,-deep/2+rng.uniform(-.025,-.012),z+rng.uniform(-.010,.010)),(0,0,0),a)
            box(g,rng.choice(stoneMix),X,Y,Z,u*rng.uniform(.90,1),.114,thick*rng.uniform(.74,.98),a)
for i in range(7):
    course('10_Storey1_SteppedEaves',3.95+i*.123,body*(.995+i*.022),.124)
for i in range(6):
    course('10_Storey1_SteppedEaves',4.82+i*.13,body*(1.123-i*.031),.13)
for i in range(10):
    course('11_Storey2_AndesiteCore',5.53+i*.128,body*.774,.13)
for i in range(6):
    course('12_Storey2_SteppedEaves',6.81+i*.123,body*(.776+i*.023),.125)
for i in range(5):
    course('12_Storey2_SteppedEaves',7.55+i*.105,body*(.88-i*.033),.105)
for i in range(7):
    course('13_Storey3_AndesiteCore',8.01+i*.106,body*.645,.108)
for i in range(6):
    course('14_Storey3_UpturnedCornice',8.73+i*.060,body*(.659+i*.027),.061)
# Raised corners around the upper roof and pale granite lotus finial.
r=body*.397
for k,a in enumerate(angles):
    for j in range(4):
        P=tr((r*(.80+j*.060),-r*(.81+j*.060),8.98+j*.029),(0,0,0),a)
        box('14_Storey3_UpturnedCornice','EdgeStone',*P,.27,.26,.080,a)
lobe('15_GraniteLotus','GraniteLight',(0,0,9.055),(.55,.55,.093),0,16,5)
for j in range(12):
    a=j*math.tau/12
    x,y=.32*math.cos(a),.32*math.sin(a)
    lobe('15_GraniteLotus','GraniteShade' if j%3 else 'WearPale',(x,y,9.16),(.26,.113,.094),a,8,6)
lobe('15_GraniteLotus','GraniteLight',(0,0,9.216),(.162,.161,.084),0,12,7)
# Individually shaped corner guardian lions, weather-worn without false inscriptions.
for k,a in enumerate(angles):
    xc=(foundation*.428 if k in (0,1) else -foundation*.428)
    yc=(foundationDepth*.408 if k in (1,2) else -foundationDepth*.408)
    face_angle=math.atan2(yc,xc)+math.pi*.5
    g='16_FourGraniteLions'
    box(g,'GraniteShade',xc,yc,.831,.57,.71,.125,face_angle)
    def lion(px,py,z,rad,mat='Sculpture',n=10):
        lobe(g,mat,tr((px,py,z),(xc,yc,0),face_angle),rad,face_angle,n,6)
    lion(0,.057,1.206,(.233,.289,.336))
    lion(0,.109,1.073,(.257,.335,.176),'GraniteShade')
    lion(0,-.097,1.471,(.181,.206,.237),'GraniteLight')
    lion(0,-.248,1.402,(.136,.119,.081))
    lion(0,-.321,1.433,(.079,.044,.049),'GraniteShade')
    for s in [-1,1]:
        lion(s*.142,-.159,1.129,(.066,.088,.184),'GraniteShade')
        lion(s*.141,-.231,1.013,(.093,.161,.070))
        lion(s*.136,-.10,1.61,(.060,.067,.074),'GraniteShade')
        lion(s*.095,-.233,1.502,(.044,.024,.030),'GraniteShade')
# Grounds and subsidiary building outlines are generated below from the
# mapped coordinates, in the local frame of the pagoda.
def to_local(x,y,z=0):
    X=x-site['pagoda']['center'][0];Y=y-site['pagoda']['center'][1]
    return tr((X,Y,z),(0,0,0),-angle)
precinct=[to_local(*xy) for xy in site['precinct']['ring']]
if sum(x*Y-X*y for (x,y,_),(X,Y,_) in zip(precinct,precinct[1:]+precinct[:1]))<0:precinct.reverse()
grid=json.load(gzip.open(repo/'data/gyeongju-scene.json.gz','rt'))['grid']
def ground_at(x,y):
    X,Y,_=tr((x,y,0),(site['pagoda']['center'][0],site['pagoda']['center'][1],0),angle)
    u,v=(X-grid['x'])/grid['step'],(Y-grid['y'])/grid['step']
    i,j=math.floor(u),math.floor(v);u,v=u-i,v-j
    rows=grid['heights']
    a,b,c,d=rows[j][i],rows[j][i+1],rows[j+1][i],rows[j+1][i+1]
    return 2*(a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v)-grade
def precinct_triangle(p,q,r):
    if max((p-q).length,(q-r).length,(r-p).length)>3.2:
        pq=(p+q)*.5;qr=(q+r)*.5;rp=(r+p)*.5
        for a,b,c in [(p,pq,rp),(pq,q,qr),(rp,qr,r),(pq,qr,rp)]:
            precinct_triangle(a,b,c)
        return
    points=[(x,y,ground_at(x,y)+.10) for x,y,z in (p,q,r)]
    if (q-p).cross(r-p).z<0:points.reverse()
    face('terrain/Bunhwangsa_Courtyard','GroundSand',points)
outline=[Vector(p) for p in precinct]
for ia,ib,ic in tessellate_polygon([outline]):
    precinct_triangle(outline[ia],outline[ib],outline[ic])
# Low edging in the precise mapped boundary footprint; descriptive only.
for i,(a,b) in enumerate(zip(precinct,precinct[1:]+precinct[:1])):
    if i%3==0:continue
    ax,ay,_=a;bx,by,_=b
    distance=math.hypot(bx-ax,by-ay)
    if distance<5:continue
    count=max(1,round(distance/.88))
    for j in range(count):
        t=(j+.5)/count
        x=ax*(1-t)+bx*t;y=ay*(1-t)+by*t
        box('17_CourtyardEdging','GraniteShade',x,y,.232+ground_at(x,y),distance/count-.039,.41,.39,math.atan2(by-ay,bx-ax))
# Unnamed mapped context volumes only, distinct from the archaeologically
# verified surviving pagoda. No hypothetical Silla-period halls are erected.
for item in site['buildings']:
    ring=[to_local(*xy) for xy in item['ring']]
    if len(ring)<4:continue
    primary=Vector(ring[1])-Vector(ring[0])
    if primary.length<1:continue
    yaw=math.atan2(primary.y,primary.x)
    center=sum((Vector(p) for p in ring),Vector())/len(ring)
    center.z=ground_at(center.x,center.y)
    xy=[tr((x-center.x,y-center.y,0),(0,0,0),-yaw) for x,y,_ in ring]
    w=max(x for x,y,z in xy)-min(x for x,y,z in xy)
    d=max(y for x,y,z in xy)-min(y for x,y,z in xy)
    if d>w:yaw+=math.pi/2;w,d=d,w
    z=1.9+center.z;eave=3.18
    box('18_ContextTimberMassing','TempleWood',center.x,center.y,z,w,d,3.25,yaw)
    for sgn in (-1,1):
        for j in range(6):
            X,Y,Z=tr(((j-2.5)*w*.159,sgn*d/2,1.62),tuple(center),yaw)
            box('18_ContextTimberMassing','TempleDarkWood',X,Y,Z,.17,.24,3.18,yaw)
            if j<5:
                X,Y,Z=tr(((j-2)*w*.159,sgn*d/2,1.67),tuple(center),yaw)
                box('18_ContextTimberMassing','TemplePlaster',X,Y,Z,w*.139,.12,2.13,yaw)
        for v in range(6):
            a0=v/6;a1=(v+1)/6
            y0=sgn*(d/2+.52)*a0;y1=sgn*(d/2+.52)*a1
            z0=eave+1.45*(1-a0)**1.56;z1=eave+1.45*(1-a1)**1.56
            pair=[(-w/2-.49,y0,z0),(w/2+.49,y0,z0),(w/2+.49,y1,z1),(-w/2-.49,y1,z1)]
            sides=[tr(v,tuple(center),yaw) for v in (pair if sgn>0 else list(reversed(pair)))]
            face('19_ContextCurvedRoof','TempleRoof',sides)
        for j in range(round(w/.49)):
            x=-w/2-.18+j*.49
            X,Y,Z=tr((x,sgn*(d/2+.42),eave+.05),tuple(center),yaw)
            box('19_ContextCurvedRoof','TempleRoofRidge',X,Y,Z,.083,.21,.12,yaw)
    X,Y,Z=tr((0,0,eave+1.47),tuple(center),yaw)
    box('19_ContextCurvedRoof','TempleRoofRidge',X,Y,Z,w+.61,.22,.16,yaw)

collections={}
for (name,m),(v,f,s) in batches.items():
    if name not in collections:
        c=bpy.data.collections.new(name);scene.collection.children.link(c);collections[name]=c
    part=name[:2]
    if part in ('01','02','03'):
        v=[(x,y,z*1.06/.76) for x,y,z in v]
    if part in ('04','05','06','07','08','09'):
        v=[(x,y,1.06+(z-.76)*(3.95-1.06)/(3.95-.76)) for x,y,z in v]
    if part=='16':
        v=[(x,y,z+.30) for x,y,z in v]
    mesh=bpy.data.meshes.new(name+'_'+m)
    mesh.from_pydata(v,[],f);mesh.update()
    for poly,smooth in zip(mesh.polygons,s):poly.use_smooth=smooth
    obj=bpy.data.objects.new(mesh.name,mesh);collections[name].objects.link(obj);obj.data.materials.append(materials[m])
scene['Scope']='Public exterior of surviving stone pagoda; approximate sculpture and contextual envelopes, not an official survey.'
scene['Documented height metres']=9.3
scene['Attribution']='Gyeongju City; Korea Heritage Service; Academy of Korean Studies; OpenStreetMap contributors.'
world=bpy.data.worlds.new('Soft Gyeongju daylight');world.use_nodes=True;scene.world=world
nt=world.node_tree;bg=nt.nodes['Background'];sky=nt.nodes.new('ShaderNodeTexSky')
sky.sky_type='NISHITA';sky.sun_disc=False;sky.sun_elevation=.73;sky.sun_rotation=-1.25
nt.links.new(sky.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.19
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object
sun.rotation_euler=(.68,-.50,-.36);sun.data.energy=1.7;sun.data.angle=.17
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
def camera(at,look,lens):
    cam.location=at;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
camera((-15,-24,10.5),(0,0,4.1),43)
scene.render.engine='CYCLES';scene.cycles.samples=28
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1360;scene.render.resolution_y=880;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'bunhwangsa.blend'),compress=True)
if args.render:
    scene.render.filepath=str(out/'bunhwangsa.jpg');bpy.ops.render.render(write_still=True)
    camera((6.5,-14.,6.1),(-.65,-.35,3.0),44)
    scene.render.filepath=str(out/'bunhwangsa-detail.jpg');bpy.ops.render.render(write_still=True)
x,y=site['pagoda']['center']
mx=Matrix.Translation((x*.001,y*.001,grade*.001)) @ Matrix.Rotation(angle,4,'Z') @ Matrix.Scale(.001,4)
bpy.ops.object.select_all(action='DESELECT')
for obj in scene.objects:
    if obj.type=='MESH':
        obj.matrix_world=mx @ obj.matrix_world
        obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'bunhwangsa.glb'),export_format='GLB',use_selection=True)
