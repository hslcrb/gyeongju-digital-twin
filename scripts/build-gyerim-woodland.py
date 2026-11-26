"""Blender mesh authoring for the mapped public trails through Gyerim."""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Matrix, Vector

p = argparse.ArgumentParser()
for arg in ('data','city','blend','glb','render'):
    p.add_argument('--'+arg, required=True, type=Path)
p.add_argument('--oak',required=True,type=Path)
p.add_argument('--leaf-atlas',required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
spec=importlib.util.spec_from_file_location('ground',Path(__file__).with_name('road-ground.py'))
ground=importlib.util.module_from_spec(spec); spec.loader.exec_module(ground)
surface=ground.from_asset(a.city,lambda n:n.startswith('terrain'))
d=json.loads(a.data.read_text())
def height(x,y):
    point=surface.ray_cast((x,y,700),(0,0,-1),1000)[0]
    if point is None: raise ValueError(f'Trail outside city terrain: {x},{y}')
    return point.z

def material(name,rgba):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgba,1.);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=.89
    return m

gravel=[material('Weathered path gravel '+str(i),(.32+i*.018,.238+i*.015,.139+i*.010)) for i in range(5)]
earth=material('Packed trail edge',(.19,.137,.080))

def mesh(name,v,f,materials,indices=None):
    me=bpy.data.meshes.new(name);me.from_pydata([(x*.001,y*.001,z*.001) for x,y,z in v],[],f);me.update()
    ob=bpy.data.objects.new(name,me);s.collection.objects.link(ob)
    for m in materials:me.materials.append(m)
    if indices:
        for poly,i in zip(me.polygons,indices):poly.material_index=i
    return ob

def resample(points):
    out=[Vector(points[0])]
    for x,y in zip(points,points[1:]):
        x,y=Vector(x),Vector(y); count=max(1,math.ceil((y-x).length/1.15))
        out.extend(x.lerp(y,i/count) for i in range(1,count+1))
    return out

v=[];f=[];banks=[];idx=[];rng=random.Random(382133881)
for route in d['routes']:
    ps=resample(route['points']); start=len(v)
    for i,point in enumerate(ps):
        step=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        n=Vector((-step.y,step.x))
        radius=route['widthM']*(.50+.05*math.sin(i*.47))
        left=point+n*radius;right=point-n*radius
        hl,hr=height(*left),height(*right)
        v.extend([(*left,hl+.030),(*right,hr+.030),(*left,hl-.085),(*right,hr-.085)])
    for j in range(len(ps)-1):
        i=start+4*j
        f.append((i,i+1,i+5,i+4));idx.append(rng.choices(range(5),weights=[1,3,8,3,1])[0])
        banks.extend(((i,i+4,i+6,i+2),(i+1,i+3,i+7,i+5),(i+2,i+6,i+7,i+3)))
    last=start+4*(len(ps)-1)
    banks.extend(((start,start+2,start+3,start+1),(last,last+1,last+3,last+2)))
top=mesh('Gyerim_walkway_gravel',v,f,gravel,idx)
side=mesh('Gyerim_walkway_edges_and_base',v,banks,[earth])
# One locally authored woodland stand. Only the boundary/trails are observed;
# no tree locations, heights, or species are inferred from individual survey data.
def inside(x,y,ring):
    return sum((ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax
               for (ax,ay),(bx,by) in zip(ring,ring[1:]))%2
def distance(p,a,b):
    vx,vy=b-a
    t=max(0.,min(1.,(p-a).dot(b-a)/max(vx*vx+vy*vy,.00001)))
    return (p-a-t*(b-a)).length

before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(a.oak.resolve()))
added=set(bpy.data.objects)-before
stock=[]
for ob in added:
    if ob.type!='MESH' or all(m.name.startswith('leafMid') for m in ob.data.materials):continue
    bark=ob.data.copy();bark.transform(ob.matrix_world);bark.materials.clear()
    bark.materials.append(material('Gyerim oak bark',(.19,.135,.094)))
    stock.append(bark)
for ob in added:bpy.data.objects.remove(ob,do_unlink=True)
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(a.leaf_atlas.resolve()))
added=set(bpy.data.objects)-before
leaf=next(ob for ob in added if ob.name=='leaf_oak_close')
crowns=[]
for i in range(4):
    me=leaf.data.copy();me.transform(Matrix.Diagonal((17.5,17.5,23.8,1.))@leaf.matrix_world)
    original=me.materials[0].copy();original.name=f'Gyerim transparent oak foliage {i+1}'
    # Preserve imported glTF alpha/material linkage so runtime and Cycles match.
    me.materials[0]=original;crowns.append(me)
for ob in added:bpy.data.objects.remove(ob,do_unlink=True)
for ob in bpy.context.selected_objects: ob.select_set(False)
ring=d['boundary']; xs,ys=zip(*ring)
segments=[(Vector(a),Vector(b)) for route in d['routes'] for a,b in zip(route['points'],route['points'][1:])]
clearings=[(518,80,26),(650,-57,29),(715,89,27)]
seeds=[]; trees=[]
for _ in range(1900):
    if len(seeds)>=91: break
    x,y=rng.uniform(min(xs),max(xs)),rng.uniform(min(ys),max(ys))
    q=Vector((x,y))
    if not inside(x,y,ring) or any(math.hypot(x-u,y-v)<r for u,v,r in clearings):continue
    if any(distance(q,z,w)<3.4 for z,w in segments):continue
    scale=rng.uniform(.56,1.12)
    if any((q-pos).length<(5.8+(scale+ss)*3.0) for pos,ss in seeds):continue
    seeds.append((q,scale))
    variant=rng.randrange(4); yaw=rng.uniform(0,math.tau); tilt=rng.uniform(-.078,.078)
    pose=(Matrix.Translation((x*.001,y*.001,height(x,y)*.001))
          @ Matrix.Rotation(yaw,4,'Z') @ Matrix.Rotation(tilt,4,'Y')
          @ Matrix.Diagonal((scale*.00083,scale*.00083,scale*.001,1.)))
    for j,model in enumerate([*stock,crowns[variant]]):
        ob=bpy.data.objects.new(f'Gyerim_tree_{len(seeds):03d}_{j}',model)
        s.collection.objects.link(ob);ob.matrix_world=pose;trees.append(ob)
assert len(seeds)>=55
s['Gyerim stand']='Visual placement within OSM woodland; not a tree census'
a.glb.parent.mkdir(parents=True,exist_ok=True)
for ob in [top,side,*trees]:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(a.glb.resolve()),export_format='GLB',use_selection=True,export_gpu_instances=True)

# The render uses the same existing Blender city meshes for context; only the new trails export.
pre=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(a.city.resolve()))
for ob in set(bpy.data.objects)-pre:
    if ob.type=='MESH' and not ob.name.startswith(('terrain','mapped-trees','mapped-green','building-','flat-roofs','mapped-or-inferred-pitch')):
        bpy.data.objects.remove(ob,do_unlink=True)
center=Vector((620,18,height(620,18)))*.001
bpy.ops.object.camera_add(location=center+Vector((.155,-.164,.215)))
cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=.335;cam.data.clip_start=.001;cam.data.clip_end=9.;s.camera=cam
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object;sun.rotation_euler=(.37,-.50,-.55);sun.data.energy=2.18;sun.data.angle=.19
s.world=bpy.data.worlds.new('Woodland soft daylight');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.33,.43,.57,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.62
s.render.engine='CYCLES';s.cycles.samples=28;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91
s.render.filepath=str(a.render.resolve())
for out in (a.blend,a.render):out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(a.blend.resolve()),compress=True)
bpy.ops.render.render(write_still=True)
