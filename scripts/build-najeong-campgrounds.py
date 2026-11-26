"""Najeong campground's ground and pitch markings; no buildings, road edit or survey claims.
Local stereo reconstruction from the project's established aerial tile registration."""
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
from random import Random
import bpy,json,sys,math

src,out=map(Path,sys.argv[sys.argv.index('--')+1:][:2]);out.mkdir(parents=True,exist_ok=True)
D=json.loads(src.read_text());E,N=D['anchor'];yaw=D['yaw'];C,S=math.cos(yaw),math.sin(yaw);Z=D['Z']
tx,ty=D['sourceTileOrigin'];terrain=next(q for q in D['stage'] if q['kind']=='ground')
bvh=BVHTree.FromPolygons([Vector(v) for v in terrain['v']],terrain['f'],all_triangles=True)
def local(px,py):
    lon=(tx*256+px)/134217728*360-180
    lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*(ty*256+py)/134217728))))
    x=(lon-129.211)*111320*math.cos(math.radians(35.832))-E
    y=(lat-35.832)*111132-N
    return (C*x+S*y,-S*x+C*y)
def g(px,py,offset=0):
    x,y=local(px,py)
    h=bvh.ray_cast(Vector((x,y,300)),Vector((0,0,-1)))[0]
    if h is None:raise ValueError(f"No ground at {(px,py,x,y)}")
    return x,y,h.z+offset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def collection(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
grounds,markings,context,rig=[collection(n) for n in ('01 · 나정 야영장 포장','02 · 야영면 구획선과 야외 페인트','03 · 주변 지형과 사진 각도 확인용','04 · 블렌더 렌더')]
def material(name,rgb,rough=.85):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1)
    node=m.node_tree.nodes.get('Principled BSDF');node.inputs['Base Color'].default_value=(*rgb,1);node.inputs['Roughness'].default_value=rough
    return m
def mesh(name,V,F,mat,coll=grounds,flip=True):
    me=bpy.data.meshes.new(name)
    if flip:F=[tuple(reversed(f)) if (Vector(V[f[1]])-Vector(V[f[0]])).cross(Vector(V[f[2]])-Vector(V[f[0]])).z<0 else f for f in F]
    me.from_pydata(V,[],F);me.update()
    o=bpy.data.objects.new(name,me);coll.objects.link(o);me.materials.append(mat)
    return o
class B:
    def __init__(self):self.v=[];self.f=[]
    def face(self,coords):
        n=len(self.v);self.v.extend(coords);self.f.append(tuple(range(n,n+len(coords))))
rng=Random(12949)
pave=[material('Exterior paving ash '+str(i),(.215+d,.205+d,.188+d)) for i,d in enumerate((-.019,-.009,0,.006,.013,.021))]
pave[1].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.98
paverJoint=material('Pale grassy joints of campground impermeable surface',(.209,.222,.149))
white=material('Weathered warm white campsite stripe',(.475,.459,.406))
green=material('Weathered celadon painted accent',(.299,.439,.294))
salmon=material('Weathered coral painted accent',(.503,.316,.287))
seafoam=material('Weathered blue painted accent',(.212,.351,.449))
gold=material('Weathered mustard circular paint',(.470,.385,.230))
# Mapped coherent visible paved block; conservative western inset, with booth/road at its own layer.
# Boundaries are intentionally inside the visible edges where the aerial is partially obscured.
def xwest(y):return 354.6+min(max(y-86,0),794)*.0047
def xeast(y):return 433.8+min(max(y-86,0),794)*.009
def grid(a,b,c,d,z,target):
    target.face([g(a,c,z),g(b,c,z),g(b,d,z),g(a,d,z)])
pP=[B() for m in pave]
V,F=[],[]
ys=[88+i*(882-88)/159 for i in range(160)]
for row,y in enumerate(ys):
    for j in range(17):
        t=j/16;V.append(g(xwest(y)+(xeast(y)-xwest(y))*t,y,.043))
    if row:
        for j in range(16):
            i=(row-1)*17+j;F.append((i,i+1,i+18,i+17))
obj=mesh('NajeongCampGrounds_PitchSlabFollowCoastalTerrain',V,F,pave[2])
for m in pave[1:]:obj.data.materials.append(m)
for p in obj.data.polygons:p.material_index=rng.choices(range(6),(1,4,6,13,5,1))[0]
# Short observed entry paving band, east of the information kiosk and away from the west roadway.
apron=B()
for y in range(882,940,3):
    for x in range(374,436,3):
        if 375<=x<=431:
            grid(x,x+2.96,y,y+2.96,.056,apron)
mesh('NajeongCampGrounds_EntranceInterlockBlocks',apron.v,apron.f,paverJoint)
# Pitch stripes: official booking schematic labels A1–A32/B1–B9, with a northern auxiliary
# row. Here the readable rows on the aerial are reproduced, not an exact reservation map.
lines=B()
def line(a,b,c,d,w,batch=lines,z=.071):
    dx,dy=c-a,d-b;L=math.hypot(dx,dy);U,V=-dy/L*w/2,dx/L*w/2
    for i in range(math.ceil(L/5)):
        i0=i/math.ceil(L/5);i1=(i+1)/math.ceil(L/5)
        x1,y1,x2,y2=a+i0*dx,b+i0*dy,a+i1*dx,b+i1*dy
        batch.face([g(x1+U,y1+V,z),g(x2+U,y2+V,z),g(x2-U,y2-V,z),g(x1-U,y1-V,z)])
for i in range(10):
    y=103+i*30.1;line(356.7,y,383,y,.69)
line(383,103,383,373.9,.59)
for i in range(17):
    y=386+i*31.0
    line(357.2+(y-386)*.005,y,381.4,y,.69)
line(381.4,386,381.4,882,.65)
for i in range(17):
    y=386+i*31
    line(419.4,y,434.8+(y-386)*.004,y,.69)
line(419.4,386,419.4,882,.65)
mesh('NajeongCampGrounds_AerialPitchLineRhythm',lines.v,lines.f,white,markings)
# A quiet subset of circles and alternating lane stripes seen in the imagery.
def disk(cx,cy,r,mat,name):
    v=[g(cx,cy,.081)]+[g(cx+r*math.cos(i*math.tau/30),cy+r*math.sin(i*math.tau/30),.081) for i in range(30)]
    mesh('NajeongCampGrounds_'+name,v,[(0,i+1,1+(i+1)%30) for i in range(30)],mat,markings)
for i,(x,y,r,m) in enumerate(((413,103,14,salmon),(393,120,5,salmon),(385,136,4.5,green),(414,290,9,salmon),(410,326,9,green),(391,539,7,salmon),(405,612,7,salmon),(406,832,6,salmon),(401,901,6,gold))):
    disk(x,y,r,m,'OutdoorPaintDisk'+str(i))
for mat,segments in [(salmon,((405,140),(405,251),(406,347))), (green,((411,430),(418,546),(418,651),(419,844)))]:
    acc=B()
    for x,y in segments:
        for i in range(4):line(x+i*6,y,x+i*6,y+20,3.1,acc,.077)
    mesh('NajeongCampGrounds_'+mat.name,acc.v,acc.f,mat,markings)
# The visible south-central whale is a new simplified Blender silhouette, not a decal/texture copy.
# Subdivide into small conforming triangles so the paint hugs the coast mesh.
shape=[(409,648),(416,654),(422,670),(428,695),(433,726),(431,755),(422,775),
       (420,788),(414,802),(403,814),(393,831),(385,853),(382,864),(376,858),
       (367,847),(367,834),(359,828),(356,817),(362,819),(370,826),(378,825),
       (384,817),(386,800),(386,779),(381,770),(385,752),(389,737),(388,719),
       (392,695),(398,677),(404,662)]
paint=B()
pxv=[Vector((max(q[0],xwest(q[1])+.65),q[1],0)) for q in shape]
def split(a,b,c):
    L=max((a-b).length,(b-c).length,(c-a).length)
    if L<7.5:
        paint.face([g(p.x,p.y,.075) for p in (a,b,c)]);return
    m,n,k=(a+b)/2,(b+c)/2,(c+a)/2
    split(a,m,k);split(m,b,n);split(k,n,c);split(m,n,k)
for batch in tessellate_polygon([pxv]):
    t=[pxv[v] if isinstance(v,int) else v for v in batch];split(*t)
mesh('NajeongCampGrounds_HandModeledWhalePaint',paint.v,paint.f,seafoam,markings)
# Local render context is not exported; the protected runtime already has these source meshes.
for q in D['stage']:
    cs={'ground':(.26,.253,.183),'shore':(.62,.48,.31),'sea':(.045,.22,.30)}
    c=mesh('ExistingContext_'+q['name'],q['v'],q['f'],material(q['kind'],cs[q['kind']]),context)
    if q['kind']=='ground':
        att=c.data.color_attributes.new(name='TerrainReferenceTint',type='FLOAT_COLOR',domain='POINT')
        for i,rgb in enumerate(q['cols']):att.data[i].color=(*rgb,1)
        nt=c.data.materials[0].node_tree;v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name=att.name
        nt.links.new(v.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
def camera(n,eye,target,lens):
    c=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,c);rig.objects.link(o);o.location=eye
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=1300.;return o
a,b=local(385,505)
cam1=camera('A · 서쪽 입구에서 북쪽 야영 구획',(a+103,b+17,145),(a,b,0),29)
cam2=camera('B · 캠핑장 남측의 포장과 파스텔 노면',(a+25,10,27),(*local(397,788),.1),38)
sun=bpy.data.lights.new('Bright coastal sunlight','SUN');sun.energy=3.25;sun.angle=.11;o=bpy.data.objects.new(sun.name,sun);rig.objects.link(o);o.rotation_euler=(.44,-.64,-.42)
world=bpy.data.worlds.new('Clear sky impression');world.use_nodes=True;scene.world=world
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.67,.80,.96,1);bg.inputs[1].default_value=.72
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=1360;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
for c,label in [(cam1,'overview'),(cam2,'arrival')]:
    scene.camera=c;scene.render.filepath=str(out/f'najeong-campgrounds-{label}.jpg');bpy.ops.render.render(write_still=True)
for o in [*context.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(context);bpy.data.collections.remove(rig)
origin=bpy.data.objects.new('NajeongCampGrounds_WorldAnchor',None);grounds.objects.link(origin)
origin.matrix_world=Matrix.Translation(Vector((E/1000,N/1000,Z/1000))) @ Matrix.Rotation(yaw,4,'Z') @ Matrix.Scale(.001,4)
for o in [*scene.objects]:
    if o.type=='MESH':
        old=o.matrix_basis.copy();o.parent=origin;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=old
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'najeong-campgrounds-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'najeong-campgrounds-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
stats=dict(areaWidthApproxMetres=(xwest(882)-xeast(882))/-4.13,areaApproxLengthMetres=(882-88)/4.13,
    footprint=[local(xwest(88),88),local(xeast(88),88),local(xeast(940),940),local(xwest(940),940)],
    anchorMeters=[E,N,Z],yaw=yaw,baseLayer='gampo-nature-coast.glb',campSiteWay=1507441182,
    survey=False,osmWaysModified=False,sourcePointsAdded=False)
(out/'najeong-campgrounds-metrics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
