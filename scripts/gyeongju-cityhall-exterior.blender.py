"""Public City Hall main frontage, based on archived exterior photos and map outline."""
import argparse,gzip,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser()
p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
repo=Path(__file__).resolve().parents[1]
site=json.loads((repo/'data/gyeongju-cityhall-exterior.json').read_text())['main']
out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
rng=random.Random(1138401440)
palette={
 'Limestone':((.65,.671,.655),.73),'WarmLimestone':((.587,.581,.528),.79),'DeepStone':((.422,.439,.405),.83),
 'Concrete':((.42,.443,.428),.84),'SandGranite':((.42,.395,.324),.91),'StepGranite':((.485,.474,.429),.89),
 'GlazingBlue':((.085,.173,.242),.29),'GlazingGrey':((.142,.206,.249),.31),'GlazingSun':((.174,.235,.273),.36),
 'GlazingDeep':((.052,.091,.109),.41),'GlazingBrown':((.107,.084,.074),.42),'Mullion':((.073,.098,.111),.64),
 'Shade':((.069,.077,.073),.86),'RoofSeam':((.187,.228,.236),.86),'Roof':((.102,.138,.155),.8),
 'PVBlue':((.052,.117,.204),.33),'PVMid':((.074,.154,.255),.33),'PVDark':((.036,.079,.137),.38),
 'PVGrid':((.27,.327,.359),.62),'PVEdge':((.50,.564,.579),.58),
 'Sign':((.111,.155,.199),.8),'SignGold':((.50,.357,.149),.64),
 'Paving':((.314,.322,.303),.96),'PavingLight':((.443,.436,.381),.91),
 'Grass':((.175,.225,.100),.93),'PineDeep':((.057,.129,.088),.96),'PineLight':((.104,.208,.111),.96),
 'PineBark':((.174,.111,.076),.94),
}
mats={}
for name,(rgb,rough) in palette.items():
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=rough
    if name.startswith('Glazing'):bs.inputs['Coat Weight'].default_value=.28
    if name in ('Limestone','Paving','PavingLight','StepGranite','SandGranite','Grass','PineBark'):
        nt=m.node_tree;noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=9
        coord=nt.nodes.new('ShaderNodeTexCoord');bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.29;bump.inputs['Distance'].default_value=.011
        nt.links.new(coord.outputs['Object'],noise.inputs['Vector']);nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    mats[name]=m
batches={}
def face(g,m,pts):
    v,f=batches.setdefault((g,m),([],[]));f.append(tuple(range(len(v),len(v)+len(pts))));v.extend(pts)
def box(g,m,x,y,z,w,d,h):
    if min(w,d,h)<.002:return
    pts=[(x+a*w/2,y+b*d/2,z+c*h/2) for a,b,c in
        [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        face(g,m,[pts[i] for i in f])
def beam(g,m,A,B,w,d=None):
    A,B=Vector(A),Vector(B)
    if (A-B).length<.007:return
    along=(B-A).normalized();u=along.cross(Vector((0,0,1)))
    if u.length<.001:u=along.cross(Vector((1,0,0)))
    u.normalize();v=along.cross(u)
    pts=[tuple(p+w*a*u/2+(d or w)*b*v/2) for p in (A,B) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        face(g,m,[pts[i] for i in f])
def volume(g,mat,ring,l,h):
    if sum(x*Y-X*y for (x,y),(X,Y) in zip(ring,ring[1:]+ring[:1]))<0:ring=list(reversed(ring))
    face(g,mat,[(x,y,l) for x,y in reversed(ring)])
    face(g,mat,[(x,y,h) for x,y in ring])
    for (x,y),(X,Y) in zip(ring,ring[1:]+ring[:1]):face(g,mat,[(x,y,l),(X,Y,l),(X,Y,h),(x,y,h)])
W,D=site['frontWidth'],site['coreDepth'];y=-D/2
volume('01_MappedMainShell','GlazingDeep',site['outline'],-.8,13.64)
volume('02_WestLowWing','WarmLimestone',site['westWing'],-.82,8.37)
volume('02_WestLowWing','RoofSeam',site['westWing'],8.37,8.57)
box('03_StoneBaseAndBands','Concrete',0,y-.13,.46,W+.38,.68,.74)
box('03_StoneBaseAndBands','Limestone',0,y-.14,10.89,W+.57,.67,1.23)
box('03_StoneBaseAndBands','Limestone',0,y-.14,13.99,W+.94,.77,1.06)
box('03_StoneBaseAndBands','WarmLimestone',0,y-.13,14.63,W+1.06,.64,.28)
# Four visible facade rows: three grid bands behind tall pale piers,
# followed by the shallow fourth row between broad limestone bands.
rows=[1.87,4.87,7.86]
bays=13
g='04_DeepPublicCurtainWall'
border=.56;cell=(W-2*border)/bays
for j in range(bays):
    x=-W/2+border+(j+.5)*cell
    for row,z in enumerate(rows):
        h=2.71
        box(g,'GlazingDeep',x,y-.051,z,cell-.11,.184,h+.059)
        for k in range(4):
            xx=x+(k-1.5)*(cell-.17)/4
            for l in range(2):
                zc=z+(l-.5)*h*.483
                m=rng.choices(['GlazingDeep','GlazingBrown','GlazingBlue','GlazingGrey','GlazingSun'],
                              [18,14,40,24,4])[0]
                box(g,m,xx,y-.155,zc,(cell-.17)/4-.040,.034,h*.483-.045)
        for k in range(5):
            xx=x+(k-2)*(cell-.17)/4
            box('05_GridMullions','Mullion',xx,y-.180,z,.060,.072,h+.026)
        for zz in (z-h/2,z,z+h/2):
            box('05_GridMullions','Mullion',x,y-.184,zz,cell-.06,.087,.067)
    # tall, slender vertical stone piers in front of darkest frame
    box('06_PaleTallPiers','Limestone',x-cell/2,y-.28,5.44,.29,.52,9.64)
    box('06_PaleTallPiers','WarmLimestone',x-cell/2+.142,y-.36,5.43,.067,.21,9.57)
box('06_PaleTallPiers','Limestone',W/2-.20,y-.29,5.44,.36,.56,9.62)
for i in range(39):
    celltop=(W-.64)/39;x=-W/2+.32+(i+.5)*celltop
    box('07_FourthFloorRibbon','GlazingDeep',x,y-.061,12.43,celltop-.11,.152,1.35)
    box('07_FourthFloorRibbon','GlazingBlue' if i%5 else 'GlazingGrey',x,y-.149,12.48,celltop-.26,.035,1.04)
    box('07_FourthFloorRibbon','Limestone',x-celltop*.48,y-.19,12.43,.13,.29,1.64)
    box('07_FourthFloorRibbon','Mullion',x,y-.168,12.25,celltop-.23,.045,.059)
# The rooftop has a restrained hipped/eased silhouette plus the visible PV rows.
def roof(x,v,sgn):
    return (x,sgn*(D*.51+.43)*v,16.08-1.26*v+.19*(abs(x)/(W/2+.8))**7)
for side in (-1,1):
    for i in range(22):
        a=-W/2-.81+i*(W+1.62)/22;b=-W/2-.81+(i+1)*(W+1.62)/22
        u=(roof(a,0,side),roof(b,0,side),roof(b,1,side),roof(a,1,side))
        face('08_LowPitchedRoof','Roof',u if side>0 else u[::-1])
        a1=roof(a,1,side);b1=roof(b,1,side)
        beam('08_LowPitchedRoof','RoofSeam',a1,b1,.14,.141)
    if side>0:continue
    for col in range(42):
        L=-W/2+.64+col*(W-1.28)/42;R=L+(W-1.28)/42-.028
        for row in range(6):
            a=.10+.137*row;b=a+.132
            def top(x,t,d=.075):
                X,Y,Z=roof(x,t,side)
                return X,Y,Z+d
            fl=[top(L,a),top(L,b),top(R,b),top(R,a)]
            face('09_VisibleSolarRows',rng.choice(['PVMid','PVBlue','PVBlue','PVDark']),fl)
            for f in range(4):beam('09_VisibleSolarRows','PVEdge',fl[f],fl[(f+1)%4],.019,.016)
            for k in range(1,4):
                x=L+(R-L)*k/4
                beam('10_PVCellGrid','PVGrid',top(x,a,.083),top(x,b,.083),.009,.007)
            for k in range(1,3):
                v=a+(b-a)*k/3
                beam('10_PVCellGrid','PVGrid',top(L,v,.083),top(R,v,.083),.009,.007)
# Visible shallow stone canopy and plinth, with closed opaque reflective panels
# behind it. No entry operations, internal volumes, or parking circulation.
CW=W*.236;cy=y-2.68
box('11_PublicCanopy','DeepStone',0,cy,4.28,CW+1.0,5.3,.41)
box('11_PublicCanopy','Limestone',0,cy,4.56,CW+1.27,5.57,.19)
box('11_PublicCanopy','WarmLimestone',0,cy-2.63,4.11,CW+1.19,.24,.283)
box('11_PublicCanopy','Mullion',0,cy-2.763,4.16,CW*.82,.06,.163)
box('11_PublicCanopy','Concrete',0,cy,3.94,CW+.79,5.22,.275)
for s in (-1,1):
    x=s*(CW/2-.59)
    box('11_PublicCanopy','Limestone',x,cy-2.13,2.06,.67,.70,3.76)
    box('11_PublicCanopy','DeepStone',x,cy-2.13,.37,.83,.84,.26)
for i in range(14):
    x=(i-6.5)*CW/14
    box('12_ClosedLowerFrontage','GlazingDeep' if i%4 else 'GlazingGrey',x,y-.288,1.80,CW/14-.034,.064,2.48)
    box('12_ClosedLowerFrontage','Mullion',x-CW/28,y-.341,1.81,.043,.066,2.52)
box('12_ClosedLowerFrontage','WarmLimestone',0,cy-1.1,.19,CW+2.22,3.73,.335)
box('12_ClosedLowerFrontage','StepGranite',0,cy-2.81,.056,CW+2.8,1.29,.135)
# Public façade at the short low wing, existing outline; no annex details.
wx=-W/2-7.0;wy=min(y for x,y in site['westWing'])
for i in range(7):
    x=wx+(i-3)*1.45
    for yy,z in [(wy,1.86),(wy,4.93),(wy,7.15)]:
        box('13_WestWingFrontBays','GlazingGrey',x,yy-.08,z,1.16,.14,1.24)
        box('13_WestWingFrontBays','Mullion',x,yy-.17,z,.057,.062,1.26)

# A thin approximate visual strip below the public building as seen in aerial
# and street photos. Suppresses neither the regional ground nor the street.
grid=json.load(gzip.open(repo/'data/gyeongju-scene.json.gz','rt'))['grid']
ca,sa=math.cos(site['angle']),math.sin(site['angle'])
def grade(x,y):
    X=site['center'][0]+ca*x-sa*y;Y=site['center'][1]+sa*x+ca*y
    a,b=(X-grid['x'])/grid['step'],(Y-grid['y'])/grid['step']
    i,j=math.floor(a),math.floor(b);u,v=a-i,b-j
    H=grid['heights'];p,q,r,s=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
    return 2*(p+(q-p)*u+(s-q)*v if u>=v else p+(s-r)*u+(r-p)*v)-site['datum']
def strip(g,L,R,A,B,m,size=1.7,lift=.078):
    cx,cy=math.ceil((R-L)/size),math.ceil((B-A)/size)
    for i in range(cx):
        for j in range(cy):
            X,X2=L+i*(R-L)/cx,L+(i+1)*(R-L)/cx;Y,Y2=A+j*(B-A)/cy,A+(j+1)*(B-A)/cy
            face(g,m,[(x,y,grade(x,y)+lift) for x,y in [(X,Y),(X2,Y),(X2,Y2),(X,Y2)]])
strip('terrain/CityHall_PublicForecourt',-W*.46,W*.476,y-21,y-.36,'Paving')
for s in (-1,1):
    l,r=sorted((s*W*.454,s*W*.171))
    strip('14_LowPlantingEdges',l,r,y-6.6,y-.81,'Grass',1.23,.124)
    for k in range(17):
        a=l+(r-l)*k/17;b=l+(r-l)*(k+1)/17;z=grade((a+b)/2,y-6.59)
        box('14_LowPlantingEdges','StepGranite',(a+b)/2,y-6.59,z+.13,b-a-.026,.23,.25)
def pine(x,y,H,idx):
    z=grade(x,y)+.13
    beam('15_PinesExterior','PineBark',(x,y,z),(x+.29,y-.13,z+H*.68),H*.085)
    for k in range(6):
        ang=k*2.399963+idx*.71;r=H*(.32-(k*.027))
        X=x+math.cos(ang)*r;Y=y+math.sin(ang)*r;Z=z+H*(.45+.079*k)
        beam('15_PinesExterior','PineBark',(x+.18,y,z+H*(.4+.06*k)),(X,Y,Z),H*.040)
        for n in range(37):
            a=rng.random()*math.tau;d=H*.31*math.sqrt(rng.random())
            px=X+math.cos(a)*d;py=Y+math.sin(a)*d;pz=Z+rng.uniform(-.13,.24)
            w=rng.uniform(.09,.27)
            m='PineLight' if n%4 else 'PineDeep'
            face('15_PinesExterior',m,[(px-w,py,pz),(px,py+w*.81,pz+.06),
                                      (px+w,py,pz+.015),(px,py-w*.81,pz-.075)])
            face('15_PinesExterior',m,[(px,py-w,pz-.045),(px,py,pz+w*.45),
                                      (px,py+w,pz+.034),(px,py,pz-w*.41)])
for k,(x,yy,h) in enumerate([(-22,y-4.0,4.2),(-15.3,y-3.9,3.25),(16,y-4.16,3.97),(22.7,y-3.74,4.25)]):pine(x,yy,h,k)
# A render-only preview ground, excluded from the web asset.
strip('90_PreviewTerrain',-96,91,y-101,y+37,'Paving',5,.018)
groups={}
for (g,m),(v,f) in batches.items():
    if g not in groups:
        c=bpy.data.collections.new(g);scene.collection.children.link(c);groups[g]=c
    mesh=bpy.data.meshes.new(g+'_'+m);mesh.from_pydata(v,[],f);mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh);groups[g].objects.link(obj);obj.data.materials.append(mats[m])
# Static name only; reuse public place name without municipal messaging.
if args.font.is_file():
    font=bpy.data.fonts.load(str(args.font))
    curve=bpy.data.curves.new('PublicCityName','FONT');curve.body='경주시청';curve.font=font
    curve.align_x='CENTER';curve.size=.55;curve.extrude=.010
    o=bpy.data.objects.new('16_PublicNameMesh',curve);scene.collection.objects.link(o)
    o.location=(W*.416,y-.546,13.91);o.rotation_euler=(math.pi/2,0,0);o.data.materials.append(mats['Sign'])
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH')
scene['Scope']='Public first-sight exterior only. No floorplans, interior, adjacent departments, public operation or access details.'
scene['Sources']='Public city aerial https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1584; broadsheet exterior photos; OSM 1138401440.'
world=bpy.data.worlds.new('Gyeongju civic daylight');world.use_nodes=True;scene.world=world
nt=world.node_tree;bg=nt.nodes['Background'];sky=nt.nodes.new('ShaderNodeTexSky')
sky.sky_type='NISHITA';sky.sun_disc=False;sky.sun_elevation=.86;sky.sun_rotation=-.85
nt.links.new(sky.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.18
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object
sun.rotation_euler=(.62,-.42,-.39);sun.data.energy=2.0;sun.data.angle=.11
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
def camera(at,look,lens):
    cam.location=at;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
camera((7.8,-88.,18.0),(-6,-7.3,7.7),36)
scene.render.engine='CYCLES';scene.cycles.samples=29
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1360;scene.render.resolution_y=820;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-cityhall-exterior.blend'),compress=True)
if args.render:
    scene.render.filepath=str(out/'gyeongju-cityhall-exterior.jpg');bpy.ops.render.render(write_still=True)
    camera((-18,-45.4,10.6),(0,y-1.65,7.2),41)
    scene.render.filepath=str(out/'gyeongju-cityhall-exterior-detail.jpg');bpy.ops.render.render(write_still=True)
x,y=site['center'];z=site['datum']
mx=Matrix.Translation((x*.001,y*.001,z*.001)) @ Matrix.Rotation(site['angle'],4,'Z') @ Matrix.Scale(.001,4)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type=='MESH' and not o.name.startswith('90_PreviewTerrain'):
        o.matrix_world=mx @ o.matrix_world;o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-cityhall-exterior.glb'),export_format='GLB',use_selection=True)
