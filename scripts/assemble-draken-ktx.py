"""Add the fictional KTX–Sancheon ride as a separate scene in one Blender file.

Run with the existing world open; writes the destination only after completing
the new scene. The original scene, its Mugunghwa, and its animation are kept.
"""
from bisect import bisect_right
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Matrix, Vector

SCENE_NAME = '경주 · 드라켄 KTX-산천'


def add_draken_ktx(root, assets):
    original = bpy.context.scene
    assert bpy.data.scenes.get(SCENE_NAME) is None, 'KTX scene already exists'
    assert any('gyeongju-world-park' in c.name for c in original.collection.children), 'Authored park collection missing'
    hidden = {o.name for o in original.objects if o.hide_get(view_layer=bpy.context.view_layer)}
    window = bpy.context.window
    assert window is not None, 'Cannot select authoring scene'
    cfg = json.loads((root / 'src/draken-ktx.json').read_text())
    route = json.loads((root / 'src/draken-track.json').read_text())
    start = route['stationIndex']
    points = route['points']
    ups = route.get('ups', [[0, 1, 0]] * len(points))
    positions = [Vector((1000*x, -1000*z, 1000*y)) for x,y,z in points[start:] + points[:start]]
    normals = [Vector((x, -z, y)) for x,y,z in ups[start:] + ups[:start]]
    positions.append(positions[0])
    normals.append(normals[0])
    marks = [0.]
    for a, b in zip(positions, positions[1:]):
        marks.append(marks[-1] + (a-b).length)
    length = marks[-1]

    def track(distance, values):
        distance %= length
        i = min(len(marks)-2, bisect_right(marks, distance)-1)
        return values[i].lerp(values[i+1], (distance-marks[i]) / (marks[i+1]-marks[i]))

    scale = cfg['scale']
    parts = [(assets / f'ktx-sancheon-{name}.glb').resolve() for name in ('power','coach')]
    assert all(path.is_file() for path in parts), 'Both canonical KTX GLBs are required'
    scene = bpy.data.scenes.new(SCENE_NAME)
    scene.unit_settings.system = 'METRIC'
    scene.world = original.world
    scene['note'] = 'Shortened, scaled fictional train on authored Draken rails; not railway or coaster engineering data.'
    scene['source'] = 'Canonical Korail digital twin KTX-Sancheon GLB derivatives. Existing world collections are shared.'
    for c in original.collection.children:
        if c.name != 'City · Draken × Mugunghwaho':
            scene.collection.children.link(c)
    for obj in original.collection.objects:
        scene.collection.objects.link(obj)
    scene.camera = original.camera
    stock = bpy.data.collections.new('City · Draken × KTX-Sancheon')
    scene.collection.children.link(stock)
    window.scene = scene
    try:
        for label in hidden:
            obj=scene.objects.get(label)
            if obj and obj.name in bpy.context.view_layer.objects:
                obj.hide_set(True,view_layer=bpy.context.view_layer)
        templates = []
        for part in parts:
            before = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=str(part))
            added = sorted(set(bpy.data.objects)-before, key=lambda o:o.name)
            assert any(obj.type=='MESH' for obj in added), f'{part.name} contains no mesh'
            templates.append(added)
        train = (
            (0,cfg['powerMetres'],cfg['powerHalfBogieMetres'],False),
            (1,cfg['coachMetres'],cfg['coachHalfBogieMetres'],False),
            (1,cfg['coachMetres'],cfg['coachHalfBogieMetres'],False),
            (0,cfg['powerMetres'],cfg['powerHalfBogieMetres'],True),
        )
        cars = []
        behind = 0.
        for i, (source, extent, bogie, reversed_car) in enumerate(train):
            if i:
                behind += (train[i-1][1]/2+extent/2+cfg['coupledClearanceMetres'])*scale
            car = bpy.data.objects.new(f'DrakenKTXCar{i+1}', None)
            stock.objects.link(car)
            car.rotation_mode = 'QUATERNION'
            car.scale = [scale]*3
            mount = bpy.data.objects.new(f'KTXSancheonMount{i+1}', None)
            stock.objects.link(mount)
            mount.parent = car
            if reversed_car:
                mount.rotation_euler = Euler((0,0,math.pi))
            copies = {obj:obj.copy() for obj in templates[source]}
            for obj, copy in copies.items():
                stock.objects.link(copy)
                copy.parent = copies.get(obj.parent, mount)
                copy.matrix_parent_inverse = obj.matrix_parent_inverse.copy()
                copy.matrix_basis = obj.matrix_basis.copy()
            cars.append((car,bogie*scale,behind))
        for template in templates:
            for obj in template:
                bpy.data.objects.remove(obj,do_unlink=True)
        tube = bpy.data.meshes.new('KTX visual connection piece')
        vertices=[(.20*math.cos(i*math.tau/8),.20*math.sin(i*math.tau/8),z)
                  for z in (-.5,.5) for i in range(8)]
        faces=[tuple(reversed(range(8))),tuple(range(8,16))]
        faces.extend((i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8))
        tube.from_pydata(vertices,[],faces)
        rubber=bpy.data.materials.new('KtX visual connection rubber')
        rubber.diffuse_color=(.025,.03,.04,1)
        tube.materials.append(rubber)
        links=[]
        for i in range(len(cars)-1):
            link=bpy.data.objects.new(f'DrakenKTXLink{i+1}',tube)
            stock.objects.link(link)
            link.rotation_mode='QUATERNION'
            links.append(link)
        fps, accel = 24, 5.
        ramp = min(27/accel, math.sqrt(length/accel))
        speed, ramp_dist = accel*ramp, accel*ramp*ramp/2
        cruise = max(0, (length-2*ramp_dist)/speed)
        end = 1+math.ceil((4+2*ramp+cruise)*fps)
        previous = {}
        for frame in (*range(1,end,2),end):
            t = (frame-1)/fps-4
            if t <= 0: distance=0.
            elif t < ramp: distance=accel*t*t/2
            elif t < ramp+cruise: distance=ramp_dist+speed*(t-ramp)
            else: distance=length-accel*max(0,2*ramp+cruise-t)**2/2
            for car,bogie,behind in cars:
                d = distance-behind
                front, rear = track(d+bogie,positions),track(d-bogie,positions)
                forward = (front-rear).normalized()
                right = track(d,normals).cross(forward)
                if right.length_squared<1e-8: right=Vector((1,0,0)).cross(forward)
                right.normalize()
                up = forward.cross(right)
                car.location = (front+rear)*.5
                quat = Matrix((right,-forward,up)).transposed().to_quaternion()
                if car in previous: quat.make_compatible(previous[car])
                previous[car]=quat.copy()
                car.rotation_quaternion=quat
                car.keyframe_insert(data_path='location',frame=frame,group='Draken route')
                car.keyframe_insert(data_path='rotation_quaternion',frame=frame,group='Draken route')
            for i,link in enumerate(links):
                lead,trail=cars[i][0],cars[i+1][0]
                a=lead.location+lead.rotation_quaternion@Vector((0,(train[i][1]/2-.20)*scale,1.13*scale))
                b=trail.location+trail.rotation_quaternion@Vector((0,-(train[i+1][1]/2-.20)*scale,1.13*scale))
                delta=b-a
                link.location=(a+b)*.5
                link.scale=(scale,scale,max(delta.length,.001))
                quat=delta.to_track_quat('Z','Y') if delta.length>1e-6 else link.rotation_quaternion.copy()
                if link in previous: quat.make_compatible(previous[link])
                previous[link]=quat.copy()
                link.rotation_quaternion=quat
                for attr in ('location','rotation_quaternion','scale'):
                    link.keyframe_insert(data_path=attr,frame=frame,group='Visual connection')
        for obj in [*(car for car,_,_ in cars),*links]:
            for curve in obj.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation='LINEAR'
        scene.render.fps = fps
        scene.frame_end = end
        for label,frame in (('Docked',1),('Departure',1+4*fps),('Same station',end)):
            scene.timeline_markers.new(label,frame=frame)
        scene.frame_set(1)
    finally:
        window.scene = original
    return scene


if __name__ == '__main__':
    root=Path(__file__).resolve().parents[1]
    destination=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    if not bpy.data.filepath or destination==Path(bpy.data.filepath).resolve():
        raise ValueError('Supply a separate output .blend; input canonical file is not overwritten')
    if destination.suffix.lower() != '.blend':
        raise ValueError('Output must be a .blend file')
    add_draken_ktx(root,root/'assets')
    destination.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(destination),compress=True)
