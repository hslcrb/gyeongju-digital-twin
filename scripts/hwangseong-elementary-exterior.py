"""Publish a photo-informed, public, exterior-only elevation of Hwangseong elementary."""
import argparse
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
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
root=Path(__file__).resolve().parents[1]
site=json.loads((root/'data/hwangseong-exterior.json').read_text())
out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
palette={
    'PeachBrick':((.50,.292,.177),.91),'PeachDark':((.405,.219,.127),.95),'PeachLight':((.60,.393,.270),.91),
    'Plinth':((.51,.519,.485),.88),'PlinthDark':((.263,.281,.263),.91),
    'IvoryPowder':((.76,.78,.737),.56),'WarmJoints':((.315,.25,.186),.89),
    'WarmFrame':((.59,.565,.466),.65),'GlassBlue':((.152,.273,.32),.31),'GlassLight':((.233,.380,.443),.32),
    'GlassShadow':((.079,.151,.19),.41),'TowerTeal':((.075,.247,.254),.27),'TowerGlassLight':((.177,.375,.373),.26),
    'TowerFrame':((.068,.141,.139),.54),'RoofCap':((.30,.29,.267),.88),'RoofRed':((.315,.109,.115),.74),
    'RoofShadow':((.13,.066,.076),.84),'CanopySilver':((.43,.462,.456),.66),
    'Ground':((.43,.39,.291),.97),'Earth':((.287,.233,.152),.97),
}
mats={}
for key,(color,rough) in palette.items():
    m=bpy.data.materials.new(key);m.diffuse_color=(*color,1);m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Roughness'].default_value=rough
    if 'Glass' in key or key=='TowerTeal':
        shader.inputs['Coat Weight'].default_value=.24
    mats[key]=m
batches={}
def face(g,m,p):
    vv,ff=batches.setdefault((g,m),([],[]));ff.append(tuple(range(len(vv),len(vv)+len(p))));vv.extend(p)
def box(g,m,x,y,z,w,d,h):
    if min(w,d,h)<=0:return
    p=[(x+sx*w/2,y+sy*d/2,z+sz*h/2)
       for sx,sy,sz in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
    for f in ((3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
        face(g,m,[p[i] for i in f])
def segment(g,m,A,B,width):
    start,end=Vector(A),Vector(B)
    direction=(end-start).normalized()
    u=direction.cross(Vector((0,0,1)))
    if u.length<.01:u=direction.cross(Vector((1,0,0)))
    u.normalize();v=direction.cross(u);idx=[]
    for q in (start,end):
        idx.extend([q+width*.5*(sx*u+sy*v) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    for ix in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        face(g,m,[tuple(idx[i]) for i in ix])

w=site['main']['width'];d=site['main']['depth']
y=-d/2
rng=random.Random(37701)
floors=[2.03,5.75,9.45]
# Solid backing, with window and tower front offsets modeled ahead of it.
outline=site['main']['localOuterRing']
def volume(group,material,bottom,top):
    pts=[(x,y,z) for z in (bottom,top) for x,y in outline]
    n=len(outline)
    face(group,material,[pts[i] for i in range(n-1,-1,-1)])
    face(group,material,[pts[n+i] for i in range(n)])
    for i in range(n):
        k=(i+1)%n
        face(group,material,[pts[i],pts[k],pts[n+k],pts[n+i]])
volume('01_BuildingShell','PeachBrick',.18,11.17)
volume('01_BuildingShell','PlinthDark',-.90,.46)
volume('01_BuildingShell','RoofCap',11.17,11.50)
box('01_BuildingShell','PeachDark',0,-d/2-.06,11.03,w+.45,.29,.36)
box('01_BuildingShell','IvoryPowder',0,y-.08,11.21,w+.56,.35,.095)
count=23
for i in range(count):
    cell=w/count
    x=-w/2+(i+.5)*cell
    if i in (6,17):continue
    span=cell*(.79 if i%5 not in (2,3) else .57)
    tone=['PeachBrick','PeachLight','PeachDark','PeachBrick'][i%4]
    box('02_PeachBrickPanels',tone,x,y-.012,5.58,cell-.09,.024,10.76)
    box('02_PeachBrickPanels','WarmJoints',x-cell/2+.041,y-.016,5.68,.035,.055,10.67)
    for z in floors:
        height=1.74 if z>3 else 1.61
        x0,x1=x-span/2,x+span/2
        box('03_RecessedWindows','PlinthDark',x,y-.024,z,span+.095,.12,height+.079)
        frame='IvoryPowder'
        box('03_RecessedWindows','GlassShadow',x,y-.101,z,span-.08,.03,height-.09)
        for panel in range(4):
            px=x0+(panel+.5)*span/4
            color=('GlassBlue','GlassLight','GlassBlue','GlassShadow')[(i+panel+int(z))%4]
            box('03_RecessedWindows',color,px,y-.121,z,span/4-.055,.022,height-.134)
        for xx in [x0,x0+span/4,x0+span/2,x0+3*span/4,x1]:
            box('03_RecessedWindows',frame,xx,y-.162,z,.055,.077,height+.03)
        for zz in [z-height/2,z+height*.145,z+height/2]:
            box('03_RecessedWindows',frame,x,y-.16,zz,span+.055,.074,.061)
        box('03_RecessedWindows','Plinth',x,y-.19,z-height/2-.12,span+.125,.31,.10)
    for row in range(8):
        zz=.77+row*1.26+rng.uniform(-.08,.08)
        if any(abs(zz-z)<1.03 for z in floors):continue
        for col in range(5):
            x2=x-cell*.41+col*cell*.195+rng.uniform(-.15,.15)
            box('04_MasonryCourses',('PeachLight','PeachBrick','PeachDark')[(i+row+col)%3],
                x2,y-.045,zz,cell*.17,.019,.056)

for j,i in enumerate((6,17)):
    cell=w/count
    x=-w/2+(i+.5)*cell
    tower_w=cell*(1.02 if j==0 else 1.10)
    yy=y-.32
    eave=12.17+(j*.15); peak=eave+1.19
    box('05_TealTowerBacking','Plinth',x,yy+.385,5.96,tower_w,.77,11.91)
    box('05_TealTowerBacking','TowerFrame',x,yy-.01,6.33,tower_w*.80,.122,9.02)
    for row in range(6):
        for col in range(4):
            ww=tower_w*.80/4
            x2=x+(col-1.5)*ww
            z=2.63+1.42*row
            color='TowerTeal' if (row+col+j)%4 else 'TowerGlassLight'
            box('06_TealCurtainWall',color,x2,yy-.091,z,ww-.062,.033,1.34)
    for k in range(5):
        box('06_TealCurtainWall','TowerFrame',x+(k-2)*tower_w*.80/4,yy-.135,6.16,.061,.103,8.59)
    for z in (1.91,3.33,4.75,6.17,7.59,9.01,10.43):
        box('06_TealCurtainWall','TowerFrame',x,yy-.137,z,tower_w*.79,.115,.065)
    face('07_RedGables','IvoryPowder',[(x-tower_w/2,yy,11.83),(x+tower_w/2,yy,11.83),
                                       (x+tower_w/2,yy,eave),(x,yy,peak),(x-tower_w/2,yy,eave)])
    for sign in [-1,1]:
        v1=(x,yy-.38,peak+.07);v2=(x+sign*(tower_w/2+.33),yy-.38,eave-.035)
        v3=(v2[0],yy+1.29,v2[2]);v4=(v1[0],yy+1.29,v1[2])
        face('07_RedGables','RoofRed',[v1,v2,v3,v4] if sign>0 else [v2,v1,v4,v3])
        segment('07_RedGables','RoofShadow',v1,v2,.11)
    if j==1:
        # Simplified outer curve of the public canopy; no access configuration
        # or functional technical elements are modeled.
        r=tower_w*.77
        for k in range(18):
            l=(k/18*2-1)*r;rr=((k+1)/18*2-1)*r
            zl=3.22+.84*(1-(l/r)**2);zr=3.22+.84*(1-(rr/r)**2)
            face('08_OuterCanopy','CanopySilver',[(x+l,yy-2.8,zl),(x+rr,yy-2.8,zr),
                                                  (x+rr,yy+.12,zr+.13),(x+l,yy+.12,zl+.13)])
            segment('08_OuterCanopy','PlinthDark',(x+l,yy-2.84,zl),(x+rr,yy-2.84,zr),.085)
# Context apron confined to the nominal shell; no route, gate, field layout,
# named individual, service hardware, or security fixture is part of this model.
box('09_PreviewGround','Ground',0,-d*.68,-.12,w+21,d*1.87,.21)
collections={}
for (group,m), (verts,polys) in batches.items():
    if group not in collections:
        coll=bpy.data.collections.new(group)
        scene.collection.children.link(coll);collections[group]=coll
    mesh=bpy.data.meshes.new(group+'_'+m)
    mesh.from_pydata(verts,[],polys);mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh)
    collections[group].objects.link(obj);obj.data.materials.append(mats[m])

scene['Public reference']='Current official homepage public banner (capture date unavailable) + 2013 Gyeongju newspaper public façade.'
scene['Scope']='Public exterior impression; no people, routes, interiors or facilities; no photographs embedded.'
scene['Georeference']=json.dumps(site['main'],ensure_ascii=False)
scene.world=bpy.data.worlds.new('Daytime')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.59,.70,.84,1);bg.inputs['Strength'].default_value=.50
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object
sun.rotation_euler=(.57,-.59,-.42)
sun.data.energy=2
sun.data.angle=.16
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
def camera(pos,target,lens):
    cam.location=pos; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
camera((-.17*w,-1.07*w,.145*w),(0,y-.7,6.5),32)
scene.render.engine='CYCLES'
scene.cycles.samples=28
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1360;scene.render.resolution_y=760;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'hwangseong-elementary-exterior.blend'),compress=True)
if a.render:
    scene.render.filepath=str(out/'hwangseong-elementary-exterior.jpg');bpy.ops.render.render(write_still=True)
    camera((w*.46,y-w*.31,12.0),(w*.22,y+.5,7),40)
    scene.render.filepath=str(out/'hwangseong-elementary-exterior-detail.jpg');bpy.ops.render.render(write_still=True)
site=site['main']
east,north=site['center']
transform=Matrix.Translation((east*.001,north*.001,site['surfaceWorldY'])) @ Matrix.Rotation(site['angleRadians'],4,'Z') @ Matrix.Scale(.001,4)
bpy.ops.object.select_all(action='DESELECT')
for obj in scene.objects:
    if obj.type=='MESH' and not obj.name.startswith('09_PreviewGround'):
        obj.matrix_world=transform @ obj.matrix_world
        obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'hwangseong-elementary-exterior.glb'),export_format='GLB',use_selection=True)
