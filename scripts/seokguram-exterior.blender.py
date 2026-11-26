"""Editable public protection-hall exterior; no grotto volume or access layout."""
import argparse
import gzip
import json
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector

p=argparse.ArgumentParser()
p.add_argument('output',type=Path)
p.add_argument('--render',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
repo=Path(__file__).resolve().parents[1]
site=json.loads((repo/'data/seokguram-exterior.json').read_text())['shell']
out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
rng=random.Random(372401044)
mats={}
palette={
    'Vermilion':(.30,.073,.047),'VermilionDark':(.202,.043,.028),'Walnut':(.113,.061,.038),
    'TannedWall':(.55,.39,.22),'TannedWallLight':(.661,.506,.313),'OchreBand':(.382,.269,.144),
    'Jade':(.071,.226,.177),'PineGreen':(.061,.163,.120),'PaleGreen':(.170,.344,.264),
    'Turquoise':(.062,.274,.248),'DoorDepth':(.044,.106,.093),'DoorRim':(.078,.303,.260),
    'DancheongGold':(.549,.350,.117),'DancheongCream':(.511,.484,.365),'DancheongBlue':(.063,.201,.249),
    'DancheongRust':(.417,.109,.066),'BlueTile':(.084,.107,.125),'TileMid':(.102,.125,.144),
    'TileDust':(.127,.145,.147),'TileShadow':(.050,.065,.075),'TileEnds':(.231,.267,.275),
    'GraniteFine':(.464,.434,.348),'GraniteWarm':(.353,.315,.246),'RockMoss':(.154,.169,.100),
    'RockCool':(.304,.316,.285),'Ground':(.339,.274,.147),'GroundTrim':(.234,.239,.128),
}
for name,color in palette.items():
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=.88
    if 'Tile' in name or 'Granite' in name or 'Rock' in name or name.startswith('Ground'):
        nt=m.node_tree;texture=nt.nodes.new('ShaderNodeTexNoise')
        texture.inputs['Scale'].default_value=34
        tex=nt.nodes.new('ShaderNodeTexCoord')
        bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.015
        nt.links.new(tex.outputs['Object'],texture.inputs['Vector'])
        nt.links.new(texture.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    mats[name]=m
batches={}
def face(g,m,vertices,smooth=False):
    v,f,s=batches.setdefault((g,m),([],[],[]))
    f.append(tuple(range(len(v),len(v)+len(vertices))))
    v.extend(vertices);s.append(smooth)
def box(g,m,x,y,z,w,d,h):
    if min(w,d,h)<.003:return
    pts=[(x+a*w/2,y+b*d/2,z+c*h/2) for a,b,c in
        [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    for k in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        face(g,m,[pts[i] for i in k])
def beam(g,m,A,B,width,depth=None):
    A,B=Vector(A),Vector(B)
    along=(B-A).normalized()
    u=along.cross(Vector((0,0,1)))
    if u.length<.001:u=along.cross(Vector((1,0,0)))
    u.normalize();v=along.cross(u)
    pts=[tuple(p+a*width*u/2+b*(depth or width)*v/2)
         for p in [A,B] for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for k in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        face(g,m,[pts[j] for j in k])
def disc_front(g,m,x,y,z,r,n=10):
    face(g,m,[(x+r*math.cos(i*math.tau/n),y,z+r*math.sin(i*math.tau/n)) for i in range(n)])

W,D=site['width'],site['depth']
# Photo-based eaves only slightly overhang the mapped shell. The solid
# envelope means roof and panel detail never expose any invented interior.
w=W*.848;d=D*.775;front=-d/2
grid=json.load(gzip.open(repo/'data/gyeongju-scene.json.gz','rt'))['grid']
ca,sa=math.cos(site['angle']),math.sin(site['angle'])
def z_floor(localx,localy):
    x=site['center'][0]+ca*localx-sa*localy
    y=site['center'][1]+sa*localx+ca*localy
    u,v=(x-grid['x'])/grid['step'],(y-grid['y'])/grid['step']
    i,j=math.floor(u),math.floor(v);u,v=u-i,v-j
    h=grid['heights'];a,b,c,d=h[j][i],h[j][i+1],h[j+1][i],h[j+1][i+1]
    return 2*(a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v)-site['datum']
# Closed granite footing under this building only. This interpolates the
# coarse terrain visual join; it is not an asserted exterior terrace level.
gf='01_ShellFootingOnly'
box(gf,'GraniteFine',0,0,.08,w+.68,d+.52,.27)
box(gf,'GraniteWarm',0,0,-.115,w+.55,d+.45,.125)
for edge in range(4):
    a,b=[(-w/2-.24,-d/2-.19),(w/2+.24,-d/2-.19),
         (w/2+.24,d/2+.19),(-w/2-.24,d/2+.19)][edge:edge+2] if edge<3 else [(-w/2-.24,d/2+.19),(-w/2-.24,-d/2-.19)]
    distance=math.dist(a,b);count=math.ceil(distance/.57)
    for j in range(count):
        t0=j/count;t1=(j+1)/count
        x0=(1-t0)*a[0]+t0*b[0];y0=(1-t0)*a[1]+t0*b[1]
        x1=(1-t1)*a[0]+t1*b[0];y1=(1-t1)*a[1]+t1*b[1]
        lo0=z_floor(x0,y0)-.06;lo1=z_floor(x1,y1)-.06
        top=-.16;num=math.ceil(max(0,top-min(lo0,lo1))/.37)
        for row in range(num):
            z0=top-row*.37;z1=top-(row+1)*.37
            if z0<min(lo0,lo1):continue
            mat=rng.choice(['GraniteWarm','RockCool','GraniteWarm','RockMoss'])
            low0=min(z0,max(z1+.024,lo0));low1=min(z0,max(z1+.024,lo1))
            # Thin chamfer-style pad expressed only on the visible outer face.
            face(gf,mat,[(x0,y0,low0),(x1,y1,low1),(x1,y1,z0-.013),(x0,y0,z0-.014)])
box('02_ClosedTimberEnvelope','TannedWall',0,0,1.80,w,d,3.22)
box('02_ClosedTimberEnvelope','VermilionDark',0,0,.29,w+.08,d+.08,.27)
box('03_PaintedBeams','VermilionDark',0,0,3.28,w+.48,d+.36,.225)
box('03_PaintedBeams','PineGreen',0,0,3.48,w+.58,d+.44,.21)
box('03_PaintedBeams','Jade',0,0,3.66,w+.72,d+.53,.19)
xb=[-w/2,-w*.175,w*.175,w/2]
for x in xb:
    box('04_VermilionColumns','Vermilion',x,front-.05,1.78,.30,.34,3.13)
    box('04_VermilionColumns','VermilionDark',x,front-.087,.38,.38,.40,.19)
    box('04_VermilionColumns','GraniteFine',x,front-.084,.24,.49,.46,.13)
    box('04_VermilionColumns','VermilionDark',x,front-.065,3.11,.41,.40,.231)
    for dz,ww,deep in [(3.31,.43,.51),(3.53,.59,.61),(3.73,.73,.72)]:
        box('05_BracketBays','Jade',x,front-.13,dz,ww,deep,.146)
        box('05_BracketBays','DancheongRust',x,front-.14,dz+.077,ww*.92,deep*.96,.054)
        box('05_BracketBays','PaleGreen',x,front-.14,dz+.116,ww*.71,deep*1.03,.047)
    for offset in (-.29,.29):
        beam('05_BracketBays','PineGreen',(x+offset,front-.11,3.24),(x+offset*.48,front-.56,3.68),.157,.18)
# Painted, opaque front elevation. No glazed sight line, entrance or gate model.
for side in (-1,1):
    cx=side*w*.334;wallw=w*.272
    box('06_OchreInfill','TannedWallLight',cx,front-.035,1.34,wallw,.11,1.91)
    box('06_OchreInfill','OchreBand',cx,front-.089,2.68,wallw,.068,.42)
    box('06_OchreInfill','TannedWallLight',cx,front-.127,2.69,wallw*.88,.021,.24)
    box('07_TurquoiseLattice','DoorDepth',cx,front-.10,1.93,wallw*.90,.13,.515)
    box('07_TurquoiseLattice','DoorRim',cx,front-.18,1.66,wallw*.93,.13,.08)
    box('07_TurquoiseLattice','DoorRim',cx,front-.18,2.20,wallw*.93,.13,.08)
    for i in range(14):
        xx=cx+(i-6.5)*wallw*.058
        box('07_TurquoiseLattice','Turquoise' if i%4 else 'Jade',xx,front-.175,1.93,.063,.105,.52)
midw=w*.311
box('07_TurquoiseLattice','DoorDepth',0,front-.11,1.713,midw,.21,2.72)
for sign in (-1,1):
    xx=sign*midw*.237
    box('07_TurquoiseLattice','Turquoise',xx,front-.224,1.71,midw*.465,.083,2.61)
    box('07_TurquoiseLattice','PineGreen',xx,front-.278,1.81,midw*.417,.022,1.73)
    for j in range(10):
        xxx=xx+(j-4.5)*midw*.037
        box('07_TurquoiseLattice','Turquoise',xxx,front-.304,1.81,.037,.036,1.74)
    for zz in (.43,.93,1.19,1.60,2.26,2.67,3.01):
        box('07_TurquoiseLattice','DoorRim',xx,front-.31,zz,midw*.48,.06,.050)
box('07_TurquoiseLattice','VermilionDark',0,front-.224,3.116,midw+.07,.29,.13)
# Public side silhouette with conservative solid panels, not opening details.
for sign in (-1,1):
    x=sign*w*.5
    for j in range(3):
        y=(j-1)*d*.33
        box('08_SolidSidePanelling','TannedWallLight',x,y,1.48,.13,d*.28,2.20)
        box('08_SolidSidePanelling','Vermilion',x,y-d*.153,1.77,.22,.174,3.13)
        box('08_SolidSidePanelling','PineGreen',x,y,2.66,.19,d*.284,.23)
        box('08_SolidSidePanelling','VermilionDark',x,y,2.89,.23,d*.335,.115)
# Layered front frieze and small painted motifs do not reproduce inscriptions.
for i in range(round(w/.32)):
    x=-w/2+.15+i*.32;y=front-.293
    box('09_DancheongFrieze','PineGreen',x,y,3.52,.304,.09,.135)
    box('09_DancheongFrieze','DancheongRust',x,y-.075,3.704,.307,.033,.068)
    disc_front('09_DancheongFrieze','DancheongCream',x,y-.064,3.527,.056)
    disc_front('09_DancheongFrieze','DancheongGold' if i%3 else 'DancheongBlue',x,y-.070,3.527,.027)
    verts=[(x-.072,y-.073,3.67),(x,y-.073,3.75),(x+.072,y-.073,3.67)]
    face('09_DancheongFrieze','PaleGreen',verts)
# Curved two-way hipped gable: real pitched mesh and individually profiled tiles.
R=w*.448;X=w/2+.77;D2=d/2+.92
eave=3.95
def roof(l,t,sgn):
    width=R+(X-R)*t
    rise=1.83*(1-t)**1.46+.308*t**3*(abs(l)**4)
    return (l*width,sgn*t*D2,eave+rise)
def end_roof(l,t,sgn):
    width=R+(X-R)*t
    return (sgn*width,l*t*D2,eave+1.83*(1-t)**1.46+.308*t**3*(abs(l)**4))
def roof_tiles(g,fn,side,cols=None,rows=17):
    tiles=['BlueTile','TileMid','BlueTile','TileDust','TileShadow','BlueTile']
    for j in range(rows):
        a,b=j/rows,(j+1)/rows
        n=cols or max(3,round(D2*2*(a+b)/2/.249))
        for k in range(n):
            l0,l1=-1+2*k/n,-1+2*(k+1)/n
            LL=[l0,l0+(l1-l0)*.20,(l0+l1)/2,l1-(l1-l0)*.20,l1]
            shade=rng.choice(tiles)
            nodes=[]
            for t in (a,b):
                row=[]
                for u,recess in zip(LL,(0,.044,.068,.044,0)):
                    px,py,pz=fn(u,t,side)
                    row.append((px,py,pz+recess))
                nodes.append(row)
            A,B=nodes
            for q in range(4):
                v=[A[q],A[q+1],B[q+1],B[q]]
                if (Vector(v[1])-Vector(v[0])).cross(Vector(v[2])-Vector(v[0])).z<0:v.reverse()
                face(g,shade,v)
        # dark narrow lead line on every horizontal tile course
        for k in range(n):
            u0,u1=-1+2*k/n,-1+2*(k+1)/n
            pp=fn(u0,b,side);qq=fn(u1,b,side)
            if math.dist(pp,qq)>.002:
                beam('11_TileCourseLips','TileShadow',pp,qq,.027,.017)
for sign in (-1,1):
    roof_tiles('10_HippedGableTiles',roof,sign,37)
    roof_tiles('10_HippedGableTiles',end_roof,sign,rows=17)
    for j in range(49):
        A=roof(-1+j*2/49,1,sign);B=roof(-1+(j+1)*2/49,1,sign)
        beam('12_EaveFascia','Walnut',(A[0],A[1],A[2]-.082),(B[0],B[1],B[2]-.080),.17,.20)
    for j in range(38):
        l=-1+(j+.49)*2/38
        x,y,z=roof(l,1,sign)
        if sign<0:disc_front('12_EaveFascia','TileEnds',x,y-.070,z+.007,.068)
        rafter=(x*.92,y*.86,z-.261)
        beam('13_ExposedRafters','DancheongRust',rafter,(x,y,z-.135),.124,.092)
for i in range(35):
    t0=i/35;t1=(i+1)/35
    A=(-R+t0*2*R,0,eave+1.87+.26*abs(2*t0-1)**4)
    B=(-R+t1*2*R,0,eave+1.87+.26*abs(2*t1-1)**4)
    beam('14_CurvedRoofRidges','TileShadow',A,B,.245,.186)
    beam('14_CurvedRoofRidges','TileDust',(A[0],A[1],A[2]+.125),(B[0],B[1],B[2]+.125),.141,.122)
for sign in (-1,1):
    for end in (-1,1):
        for n in range(20):
            a,b=n/20,(n+1)/20
            P=roof(end,a,sign);Q=roof(end,b,sign)
            beam('14_CurvedRoofRidges','TileMid',(P[0],P[1],P[2]+.083),(Q[0],Q[1],Q[2]+.083),.126,.103)
# Render-only scene ground follows the coarse DSM. It is deliberately not
# exported as site access, landscape, outer stairs or an inferred terrace.
for j in range(34):
    for i in range(44):
        u=(i-22)*1.04;v=(j-17)*1.04
        pts=[(a,b,z_floor(a,b)-.035) for a,b in [(u,v),(u+1.04,v),(u+1.04,v+1.04),(u,v+1.04)]]
        g='90_PreviewDSM'
        face(g,'GroundTrim' if j>17 or i%9==7 else 'Ground',pts)
collections={}
for (name,m),(v,f,s) in batches.items():
    if name not in collections:
        c=bpy.data.collections.new(name);scene.collection.children.link(c);collections[name]=c
    mesh=bpy.data.meshes.new(name+'_'+m);mesh.from_pydata(v,[],f);mesh.update()
    for poly,sm in zip(mesh.polygons,s):poly.use_smooth=sm
    o=bpy.data.objects.new(mesh.name,mesh);collections[name].objects.link(o);o.data.materials.append(mats[m])
scene['Public reference']='Historic exterior images and OSM 372401044. Modern timber cover only, not the Silla-era chamber.'
scene['Scope']='No passage, entrance operation, protected areas, cave, stairs, route, terrace or internal iconography.'
world=bpy.data.worlds.new('Toham mountain daylight');world.use_nodes=True;scene.world=world
nt=world.node_tree;bg=nt.nodes['Background'];sky=nt.nodes.new('ShaderNodeTexSky')
sky.sky_type='NISHITA';sky.sun_disc=False;sky.sun_elevation=.76;sky.sun_rotation=-1.19
nt.links.new(sky.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.17
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object
sun.rotation_euler=(.55,-.60,-.39);sun.data.energy=1.8;sun.data.angle=.17
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
def camera(at,look,lens):
    cam.location=at;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
camera((-8.7,-16.0,6.7),(0,-.10,2.02),39)
scene.render.engine='CYCLES';scene.cycles.samples=32
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1360;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'seokguram-exterior.blend'),compress=True)
if args.render:
    scene.render.filepath=str(out/'seokguram-exterior.jpg');bpy.ops.render.render(write_still=True)
    camera((5.2,-9.0,5.65),(.7,-1.75,3.6),47)
    scene.render.filepath=str(out/'seokguram-exterior-detail.jpg');bpy.ops.render.render(write_still=True)
x,y=site['center'];z=site['datum']
m=Matrix.Translation((x*.001,y*.001,z*.001)) @ Matrix.Rotation(site['angle'],4,'Z') @ Matrix.Scale(.001,4)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type=='MESH' and not o.name.startswith('90_PreviewDSM'):
        o.matrix_world=m @ o.matrix_world
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'seokguram-exterior.glb'),export_format='GLB',use_selection=True)
