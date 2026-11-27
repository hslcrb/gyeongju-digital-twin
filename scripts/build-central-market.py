"""Build Blender-authored, public-only Jungang Market streetfront.
Usage: blender -b --python build-central-market.py -- city-detail.blend out
"""
from pathlib import Path
import sys, math, random, json
from mathutils import Vector, Matrix
from math import sin,cos,pi
import bpy
args=sys.argv[sys.argv.index('--')+1:]; TERRAIN,OUT=map(Path,args[:2]); PREVIEW='--mesh-only' not in args
OUT=OUT.resolve(); OUT.mkdir(parents=True,exist_ok=True)
rng=random.Random(37)
# Current city native coordinate: x=east, y=north, 1 unit=1 kilometre.
X,Y=-429.65,1396.45
scale=.001
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
with bpy.data.libraries.load(str(TERRAIN),link=False) as (a,b): b.objects=['terrain/land']
terrain=b.objects[0]; scene.collection.objects.link(terrain); bpy.context.view_layer.update(); inverse=terrain.matrix_world.inverted()
def ground(x,y):
    ret=terrain.ray_cast(inverse@Vector(((X+x)*scale,(Y+y)*scale,2)),inverse.to_3x3()@Vector((0,0,-1)))
    if not ret[0]: raise ValueError((x,y))
    return (terrain.matrix_world@ret[1]).z / scale
grade=ground(0,5)
def coll(s):
    c=bpy.data.collections.new(s);scene.collection.children.link(c);return c
market=coll('경주 중앙시장 | Public exteriors')
studio=coll('렌더 배경 | Excluded from asset')
mats={}
def rgb(h):
    return tuple((c/255/12.92 if c<=10.31475 else ((c/255+.055)/1.055)**2.4) for c in bytes.fromhex(h))
def mat(n,h,metal=0,rough=.65,emission=0):
    m=bpy.data.materials.new(n);col=rgb(h);m.diffuse_color=(*col,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=emission
    mats[n]=m
mat('green-painted-steel','3F8652',.35)
mat('green-edge','356C43',.35)
mat('green-light','83B475',.2)
mat('green-vault','6E9D59',.12)
mat('pale-ribs','B6C9BF',.33)
mat('blue-louvre','8DA7AC',.34)
mat('louvre-shadow','60777E',.22)
mat('ivory-sign-band','DFD8BD')
mat('letter-red','AC3828',.2,.4,.13)
mat('letter-shadow','5B2D25',.2)
mat('warm-white','FFF3D0',.05,.53,1.1)
mat('lamp','FFE0A2',.02,.55,2.1)
mat('dark-label','272624')
mat('slab','A59683')
mat('granite','8E8980')
mat('edge-brown','827B70')
mat('concrete','A79E87')
mat('wall-umber','62594C')
mat('baked-brick','834A3A')
mat('window','34474A',.33,.22)
mat('public-dark','42534A')
mat('metal-grey','7A8686',.45)
mat('wood','6D4532')
mat('wood-dark','513922')
mat('roof-tile','59473D')
mat('roof-rib','86674C')
mat('board-black','292824')
mat('gold','DFB65E',.19,.42,.20)
mat('iron','313D3B',.35)
mat('paver','B1A689')
mat('paver-gray','ADA79A')
mat('paver-russet','9D7161')
mat('tactile','CA9D56')
mat('blue-gray-road','615F59')
mat('road-paint','E1E0D0')
mat('badge-purple','66569E')
mat('badge-aqua','63A4AB')
mat('badge-lime','90B862')
mat('shallow-arcade-deck','9AA7A7',.36,.71)
mat('arcade-painted-box','608978',.17,.64)
mat('stall-oiled-frame','7C5131',.03,.71)
mat('stall-neutral-opening','4E4438',.08,.81)
mat('stall-metal-sill','8B9291',.55,.46)
mat('bench-wood','84694C',.05,.78)
mat('public-lamp-casing','586B6C',.47,.36)
mat('warm-fitted-diffuser','FFDC9F',.02,.49,1.1)
mat('zigzag-diffuser','EDF6F2',.02,.53,.85)
mat('stall-sill-lamp','F7D6A5',.02,.48,1.18)
for i,c in enumerate(['859589','B99277','A3AD98','7D9CB0','B8A6A0','D9C096','999686','9D9FC0']):mat('panel-'+str(i),c)
batch={}
def geom(name,material,vs,fs,category='market'):
    k=(category,name,material);V,F=batch.setdefault(k,([],[]));i=len(V)
    V.extend(vs);F.extend(tuple(i+j for j in f) for f in fs)
def box(name,m,p,d,angle=0,c='market'):
    x,y,z=p; a,b,h=[j/2 for j in d]; uv=[(-a,-b),(a,-b),(a,b),(-a,b)]
    v=[(x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),z+k) for k in [-h,h] for u,v in uv]
    geom(name,m,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
def beam(name,m,p,q,w,d=None,c='market'):
    a,b=Vector(p),Vector(q); v=b-a
    if v.length<1e-7:return
    v=v.normalized(); basis=Vector((0,1,0)) if abs(v.y)<.965 else Vector((1,0,0))
    u=v.cross(basis).normalized()*w/2; k=v.cross(u).normalized()*(d or w)/2
    V=[tuple(o+i*u+j*k) for o in (a,b) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    geom(name,m,V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
def cyl(name,m,x,y,z0,z1,r,N=12):
    uv=[(x+r*cos(i*2*pi/N),y+r*sin(i*2*pi/N)) for i in range(N)]
    V=[(a,b,z) for z in [z0,z1] for a,b in uv]
    F=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
    geom(name,m,V,F)
def poly(name,m,vs):geom(name,m,vs,[tuple(range(len(vs)))])
def front_y(x):return 6.85-.0165*x
def back_y(x):return -.66-.0057*x
def zbase(x,y):return ground(x,y)-grade
# Continuous front follows OSM way 1414187048 approximately; frame dimensions estimated.
for side in [-1,1]:
    x=side*31.1;y=front_y(x)
    beam('end-caps','green-painted-steel',(x,y,4.00),(x,y-5.9,4.00),.22)
    beam('end-caps','green-edge',(x,y,8.05),(x,y-5.9,8.05),.30)
    for i in range(11):
        z=5.63+i*.218
        beam('side louvers','blue-louvre',(x,y,z),(x,y-5.65,z),.15,.11)
for z,m,h in [(4.02,'green-edge',.24),(5.51,'green-painted-steel',.14),(8.02,'green-edge',.38)]:
    beam('front fascia cap','green-edge',(-31.2,front_y(-31.2),z),(31.2,front_y(31.2),z),h,.20)
for x in [-31.2+i*3.12 for i in range(21)]:
    y=front_y(x)
    beam('pale louver dividers','pale-ribs',(x,y+.12,5.53),(x,y+.12,8.00),.077)
    beam('panel rail modules','green-painted-steel',(x,y+.08,4.13),(x,y+.08,5.42),.073)
for z in [5.59+i*.229 for i in range(11)]:
    for off,m,s in [(0,'blue-louvre',.129),(-.082,'louvre-shadow',.021)]:
        beam('industrial horizontal blue louvers',m,(-31.1,front_y(-31.1)+.12,z+off),(31.1,front_y(31.1)+.12,z+off),s,.123)
beam('louver backing','louvre-shadow',(-31.2,front_y(-31.2)-.09,6.77),(31.2,front_y(31.2)-.09,6.77),2.44,.16)
beam('public fascia panel','ivory-sign-band',(-31.2,front_y(-31.2),4.78),(31.2,front_y(31.2),4.78),1.44,.13)
# Geometry-only geometric motifs replace the archived photo mural: not official artwork.
for i in range(12):
    x=-29+i*5.25;y=front_y(x)+.079
    for j in range(5):
        w=rng.uniform(.7,1.35);u=x+(j-2)*.70;z=4.58+rng.uniform(-.12,.32)
        poly('interpretive abstract picture-frieze','panel-'+str((i+j)%8),[(u-w/2,y,z-.27),(u+w/2,y,z-.27),(u+w*.38,y,z+rng.uniform(.21,.65)),(u-w*.37,y,z+.19)])
for x in [-29,-23,-16,-8.5,.5,7.8,15.3,23.0,30.4]:
    yf=front_y(x)-.18
    cyl('round arcade green columns','green-painted-steel',x,yf,zbase(x,yf)-.21,4.05,.19)
    cyl('round arcade stone foot','granite',x,yf,zbase(x,yf)-.21,zbase(x,yf)+.17,.25)
    beam('arcade bracing','green-painted-steel',(x,yf,3.45),(x,yf-2.1,4.15),.085)
    beam('cantilever awning ribs','pale-ribs',(x,yf-.10,4.17),(x,yf+1.90,3.79),.085)
    beam('public awning underside lights','lamp',(x,yf+.50,3.97),(x+1.24,yf+.48,3.97),.054)
for i in range(20):
    x=-31.1+i*3.11;q=x+3.08;y1=front_y(x);y2=front_y(q)
    poly('mint glass-effect shallow awning',['green-vault','green-light','green-painted-steel'][i%3],[(x,y1-.10,4.17),(q,y2-.10,4.17),(q,y2+1.78,3.78),(x,y1+1.78,3.78)])
    beam('awning gutter','green-edge',(x,y1+1.78,3.78),(q,y2+1.78,3.78),.10)
# Four north-facing fan segments, adapted from archival City facade image.
for a,b,h in [(-30.9,-17.2,3.15),(-16.48,1.09,3.43),(1.82,16.78,2.69),(17.49,31.15,2.34)]:
    cx=(a+b)/2; rad=(b-a)/2
    def arc(t,d=0):return (cx+rad*cos(t),front_y(cx+rad*cos(t))-.27-d,8.04+h*sin(t))
    steps=32
    for i in range(steps):
        u,v=[pi*k/steps for k in [i,i+1]]
        A,B=arc(u),arc(v);C,D=arc(u,6.60),arc(v,6.60)
        poly('curved standing-seam barrel roofs','green-vault' if i%7 else 'green-light',[A,B,D,C])
        poly('green fanlight infill','green-vault',[(A[0],A[1],8.045),(B[0],B[1],8.045),B,A])
        beam('fan perimeter tubing','green-edge',A,B,.075)
        if i%2==0: beam('rooftop sheet seams','pale-ribs',A,C,.041)
    for i in range(1,14):
        t=i*pi/14;A=arc(t);P=(cx+rad*.15*cos(t),front_y(cx+rad*.15*cos(t))-.21,8.04+h*.22*sin(t))
        beam('fan ribs','pale-ribs',(A[0],A[1]+.041,A[2]),P,.088)
    for i in range(16):
        P=[]
        for t in [pi*i/16,pi*(i+1)/16]:
            Q=cx+rad*.15*cos(t);P.append((Q,front_y(Q)-.18,8.04+h*.22*sin(t)))
        beam('semicircular rim','pale-ribs',*P,.074)
# Short exterior sidelines. No tenant layout or reconstructed rooms.
for x in [-29,-20.5,-11,9,18.6,29.2]:
    y=1.77
    box('public-view wall fragments','wall-umber',(x,y,1.88),(3.35,.24,4.20))
    for j in range(3):
        box('outside shop-like glass panels','window',(x-1.07+j*1.07,y+.14,2.36),(.96,.056,1.81))
        box('window sills','metal-grey',(x-1.07+j*1.07,y+.19,1.43),(.96,.125,.11))
for x in [-30.5,30.5]:
    box('side-return cladding','concrete',(x,2.45,1.86),(.3,6.7,3.99))
    for y in [1.1,2.2,3.3,4.4,5.5]:box('cement board siding seams','edge-brown',(x+.16,y,2.18),(.03,.019,3.85))
# City's public imagery shows stalls beneath a continuous canopy. Counts,
# arrangement and furniture dimensions are representative, not merchant data.
KIOSKS=(-26.6,-22.3,-17.9,5.7,11.25,17.25,23.15,28.1)
for k,x in enumerate(KIOSKS):
    y=2.73+.09*sin(k*1.7); z=zbase(x,y); hw=1.63 if k%3==1 else 1.48; hd=.68
    for i in [-1,1]:
        for j in [-1,1]:
            u,v=x+i*hw,y+j*hd
            beam('public kiosk solid wood frame','stall-oiled-frame',(u,v,zbase(u,v)-.025),(u,v,z+2.18),.09)
    box('public kiosk lower service counter','wood-dark',(x,y+.24,z+.48),(2*hw,.96,.84))
    box('public kiosk stainless reveals','stall-metal-sill',(x,y+.33,z+.935),(2*hw+.145,.89,.08))
    box('public kiosk recess · opaque no tenant','stall-neutral-opening',(x,y-.63,z+1.37),(2*hw,.10,1.48))
    for sign in (-1,1):
        e=y+sign*.87
        p=[(x-hw-.17,y,z+2.75),(x+hw+.17,y,z+2.75),
           (x+hw+.17,e,z+2.34),(x-hw-.17,e,z+2.34)]
        if sign<0:p.reverse()
        poly('public kiosk shallow roof skins','roof-tile',p)
        beam('public kiosk fascia','stall-oiled-frame',(x-hw-.18,e,z+2.34),(x+hw+.18,e,z+2.34),.078)
        for i in range(11):
            u=x-hw+(2*hw*i/10);beam('public kiosk roof rolls','roof-rib',(u,y,z+2.755),(u,e,z+2.356),.042)
    box('public kiosk task light housing','public-lamp-casing',(x,y+.62,z+2.24),(2*hw-.44,.09,.07))
    box('public kiosk task diffuser','stall-sill-lamp',(x,y+.657,z+2.205),(2*hw-.48,.042,.025))
    if k in (0,2,4,6):
        bx,by=x+.04,4.76; gz=zbase(bx,by); span=1.58+(k%3)*.16
        for i in (-1,1):
            for j in (-1,1):
                u,v=bx+i*(span*.5-.12),by+j*.225
                beam('public low platform grounded legs','stall-oiled-frame',(u,v,zbase(u,v)-.012),(u,v,gz+.36),.059)
        for i in range(5):
            box('public low platform bench slats','bench-wood',(bx,by+.10*(i-2),gz+.38),(span,.096,.07))
# Short visible arcade ceiling only. A repeated folded strip (not a photograph)
# suggests the zig-zag lights visible in the City's public night market images.
for i in range(13):
    x=-30.85+4.72*i; q=x+4.72
    poly('folded covered arcade soffit','shallow-arcade-deck',[(x,6.46,4.32),(q,6.46,4.32),(q,1.45,4.31),(x,1.45,4.31)])
    beam('arcade ceiling cross channel','arcade-painted-box',(x,1.59,4.29),(x,6.49,4.29),.11,.16)
    a=(x+.22,4.24,4.22); mid=((x+q)*.5,3.73,4.22); b=(q-.22,4.24,4.22)
    for A,B in [(a,mid),(mid,b)]:
        beam('zigzag public light housing','public-lamp-casing',A,B,.058,.047)
        beam('zigzag public light line','zigzag-diffuser',(A[0],A[1],A[2]-.025),(B[0],B[1],B[2]-.025),.030,.024)
for x in [-25.9,-18.8,-10.5,-3.8,3.5,10.4,18.2,25.2]:
    for y in (3.64,5.65):
        beam('ceiling drop bracket','metal-grey',(x,y,4.31),(x,y,4.01),.057)
    beam('arcade suspended warm housing','public-lamp-casing',(x,3.64,4.00),(x,5.65,4.00),.075)
    beam('arcade suspended warm diffuser','warm-fitted-diffuser',(x,3.67,3.952),(x,5.62,3.952),.048,.032)
# The last few metres remain a plain opaque boundary; no unseen interiors
# or authentic vendor signage are inferred.
# Public setback ground follows exact local ray samples; does not mask terrain or alter roads.
for j in range(16):
    for i in range(71):
        x=-31.45+i*.885;q=x+.87
        y=1.32+j*.455;t=y+.446
        m='paver-russet' if j==2 else 'tactile' if j==14 and 21<i<44 else 'paver' if rng.random()<.56 else 'paver-gray'
        poly('terrain-following public walk apron',m,[(x,y,zbase(x,y)+.034),(q,y,zbase(q,y)+.034),(q,t,zbase(q,t)+.034),(x,t,zbase(x,t)+.034)])
font=bpy.data.fonts.load('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
def label(s,n,p,m,size,spread=1.0,extr=.036):
    f=bpy.data.curves.new(n,'FONT');f.body=s;f.font=font;f.size=size
    f.space_character=spread;f.extrude=extr
    primary='front lettering' in n or 'Public entry' in n
    f.bevel_depth=.008 if primary else 0
    f.resolution_u=5 if primary else 3;f.bevel_resolution=1 if primary else 0
    f.align_x='CENTER';f.align_y='CENTER';ob=bpy.data.objects.new(n,f);market.objects.link(ob);ob.location=p;ob.rotation_euler=(pi/2,0,pi);f.materials.append(mats[m])
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target='MESH')
    ob['representation']='Original mesh letterforms, not a third-party sign texture.'
label('경 주 중 앙 시 장','경주중앙시장 | Raised red front lettering',(-1.95,front_y(-1.95)+.48,6.69),'letter-red',2.48,1.0,.09)
bpy.context.view_layer.objects.active.scale=(2.40,1.45,1.0)
# The night-market name follows City magazine reference. Board dimensions and position are approximate.
sx=-4.5; y=front_y(sx)-.34
box('public night market visible threshold sign','board-black',(sx,y,3.10),(13.1,.14,1.46))
box('night sign gold trim','gold',(sx,y+.092,2.375),(13.1,.031,.059))
box('night masthead plaque','badge-purple',(sx+5.51,y+.09,3.47),(1.11,.055,.54))
label('夜','Night orientation monogram', (sx+5.51,y+.127,3.47),'warm-white',.35,1,.008)
label('중앙야시장','중앙야시장 | Public entry', (sx,y+.105,3.48),'warm-white',.86,.94,.027)
bpy.context.view_layer.objects.active.scale=(2.75,1.12,1)
label('Welcome to','Visible warm header', (sx,y+.106,2.92),'gold',.43,1,.016)
bpy.context.view_layer.objects.active.scale=(1.36,1,1)
label('Gyeongju Jungang Night Market','English explanatory sign', (sx,y+.103,2.60),'gold',.36,.95,.012)
bpy.context.view_layer.objects.active.scale=(1.20,1,1)
# Small hand-authored roof-symbol badge, no third-party photograph.
midx=13.5; yy=front_y(midx)+.34
poly('public facade badge silhouette','ivory-sign-band',[(midx-1.5,yy,5.88),(midx+1.5,yy,5.88),(midx+1.55,yy,6.99),(midx,yy,7.59),(midx-1.55,yy,6.99)])
for i,m in enumerate(['badge-purple','badge-aqua','badge-lime']):
    z=7.53-i*.13
    beam('public fascia roof-symbol',m,(midx+1.42,yy+.03,z-.52),(midx,yy+.03,z),.085)
    beam('public fascia roof-symbol',m,(midx,yy+.03,z),(midx-1.42,yy+.03,z-.52),.085)
label('중앙시장','Public market badge interpretation',(midx,yy+.08,6.35),'dark-label',.61)
# Preview-studio context: approximate street surface, not exported as city asset.
box('preview street surface','blue-gray-road',(0,20,-.175),(130,45,.30),c='studio')
box('preview backdrop foundation','slab',(0,-5,-.19),(130,28,.30),c='studio')
box('studio-only backdrop mass · adjacent unmodeled city shell','wall-umber',(0,-4.5,2.13),(62,8,4.55),c='studio')
for i in range(10):
    box('suggestive crosswalk in preview only','road-paint',(-9,12+i*.92,-.017),(8.75,.52,.018),c='studio')
for x in range(-57,58,8):
    box('road lane paint preview only','road-paint',(x,24,-.016),(4,.13,.013),c='studio')
for (group,name,m),(verts,faces) in batch.items():
    mesh=bpy.data.meshes.new(name+' · '+m);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name+' · '+m,mesh);(market if group=='market' else studio).objects.link(o)
    mesh.materials.append(mats[m])
    if group=='market':o['scope']='Public visible exterior only; photo-informed interpretation.'
bpy.data.objects.remove(terrain,do_unlink=True)
def light(n,typ,loc,energy,col,target,size):
    d=bpy.data.lights.new(n,typ);d.energy=energy;d.color=col
    if typ=='AREA':d.shape='DISK';d.size=size
    if typ=='SUN':d.angle=size
    o=bpy.data.objects.new(n,d);studio.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light('warm afternoon','SUN',(-26,18,30),2.55,(1,.88,.73),(0,0,0),.17)
light('canopy fill, render only','AREA',(12,10,12),1420,(1,.88,.76),(0,4,1),22)
light('cool air, render only','AREA',(-18,14,15),2200,(.78,.86,1),(0,3,2),25)
scene.world=bpy.data.worlds.new('Muted afternoon blue');scene.world.use_nodes=True
p=scene.world.node_tree.nodes.get('Background');p.inputs[0].default_value=(.50,.62,.79,1);p.inputs[1].default_value=.47
camd=bpy.data.cameras.new('North side public street')
cam=bpy.data.objects.new('North side public street',camd);studio.objects.link(cam);scene.camera=cam
def setup(loc,look,lens):
    cam.location=loc;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=lens
scene.render.engine='CYCLES';scene.cycles.samples=28;scene.cycles.use_denoising=False
scene.render.resolution_x=1560;scene.render.resolution_y=880;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
scene.view_settings.view_transform='AgX'
setup((-9,55,6.9),(0.45,4.2,5.25),24.6)
scene['scope']='화랑로 북편 공개 가로 전면 · 2020 City published visual baseline; interpretive, not a survey.'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'gyeongju-central-market.blend'),compress=True)
def render(filename):
    scene.render.filepath=str(OUT/filename);bpy.ops.render.render(write_still=True)
def export(filename):
    bpy.ops.object.select_all(action='DESELECT')
    for o in market.objects:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/filename),export_format='GLB',use_selection=True,export_extras=True)
export('gyeongju-central-market.glb')
if PREVIEW:render('gyeongju-central-market-exterior.jpg')
setup((-7,23,2.48),(-6,3.8,3.43),29.2)
if PREVIEW:render('gyeongju-central-market-gate.jpg')
if PREVIEW:
    for o in studio.objects:
        if o.type=='LIGHT':o.data.energy*=.067
    for j,x in enumerate((-22,-13,-6,8,19,27)):
        light('Studio night practical '+str(j),'AREA',(x,4.85,3.94),112,(1,.73,.47),(x,4.64,1),1.3)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=.11
    setup((13,5.94,3.17),(-5.85,4.75,2.26),25.4)
    render('gyeongju-central-market-arcade-night.jpg')
for o in list(studio.objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(studio);scene.camera=None
bpy.context.view_layer.update()
transform=Matrix.Translation((X*scale,Y*scale,grade*scale))@Matrix.Diagonal((scale,scale,scale,1))
for o in market.objects: o.matrix_world=transform@o.matrix_world
scene['placement']='WGS84 city grid, native x=east y=north; unit km; no road terrain cut.'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'gyeongju-central-market-city.blend'),compress=True)
export('gyeongju-central-market-city-raw.glb')
cut=[-.46113,-1.40388,-.39811,-1.3956]
world=[X*scale,grade*scale,-Y*scale]
doc={
    'name':'경주 중앙시장', 'focus':'화랑로 북편 공개 가로 전면과 중앙야시장 공개 진입부',
    'officialAddress':'경상북도 경주시 금성로 295', 'publicRoofLengthHistoricalCityM':75,
    'modelNorthFrontWidthM':62.4, 'approxRoofMaxAboveModelDatumM':11.47,
    'osmComplexBoundary':477075259, 'osmFootprintProxy':1414187048, 'osmPublicPerimeterPath':1167540438,
    'authoredPublicKioskModules':len(KIOSKS), 'countsAreRepresentative':True,
    'publicForecourtBenches':4,'nightEngagement':'generic public arcade, no opening schedule reproduced',
    'staticGlbWorldOriginXYZ':world, 'northEntranceFocusWorldXYZ':[(X-7)*scale,(grade+1.65)*scale,-(Y+6.7)*scale],
    'optionalProxyCutWorldXZ':cut, 'cutLayers':'Only generic facade, flat roof, pitched roof; exclude terrain/road.',
    'groundApronOffsetM':.034, 'approximation':'Geometry from public exterior visual references; color follows City archive; independent abstract picture band. Heights, structural depths, lettering and kiosk count are interpretive. No tenant or non-public plan.'
}
(OUT/'gyeongju-central-market-placement.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
print('MARKET COMPLETE',len(market.objects),'editable meshes',world,cut)
