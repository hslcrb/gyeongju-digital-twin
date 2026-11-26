"""Position and animate the exact export's editable train mesh groups in the city Blender."""
from bisect import bisect_right
import json
import math
from pathlib import Path
from mathutils import Matrix, Vector
import bpy

def add_draken_train(asset, root):
    route = json.loads((root/'src/draken-track.json').read_text())
    vehicle = json.loads((root/'src/draken-vehicle.json').read_text())
    pos = route['stationIndex']
    def point(coords, factor):
        x,y,z=coords
        return Vector((x*factor,-z*factor,y*factor))
    def cyclic(field, factor):
        result=[point(x,factor) for x in field[pos:]+field[:pos]]
        return [*result,result[0]]
    positions=cyclic(route['points'],1000)
    ups=cyclic(route['ups'],1) if 'ups' in route else None
    marks=[0.]
    for a,b in zip(positions,positions[1:]):marks.append(marks[-1]+(b-a).length)
    length=marks[-1]
    def sample(distance, values):
        if values is None:return Vector((0,0,1))
        p=distance%length
        i=min(len(marks)-2,bisect_right(marks,p)-1)
        return values[i].lerp(values[i+1],(p-marks[i])/(marks[i+1]-marks[i]))
    before=set(bpy.data.objects)
    authored=root/'models/draken-mugunghwaho.blend'
    if authored.is_file():
        with bpy.data.libraries.load(str(authored.resolve())) as (lib,loaded):
            loaded.objects=lib.objects
        added={obj for obj in loaded.objects if obj is not None}
    else:
        bpy.ops.import_scene.gltf(filepath=str(asset.resolve()))
        added=set(bpy.data.objects)-before
    scene=bpy.context.scene
    collection=bpy.data.collections.new('City · Draken × Mugunghwaho')
    scene.collection.children.link(collection)
    collection['note']='Fictional ride. Asset position and train path are not engineering measurements.'
    previous={}
    cars=[]
    for label,bogie,lag in (('DrakenLocomotive',vehicle['engineHalfBogieMetres'],0),
                             ('DrakenCoach',vehicle['coachHalfBogieMetres'],vehicle['gapMetres'])):
        car=next(o for o in added if o.name==label)
        car.parent=None
        car.rotation_mode='QUATERNION'
        car.scale=[vehicle['scale']]*3
        cars.append((car,bogie*vehicle['scale'],lag))
    for obj in added:
        for old in tuple(obj.users_collection):old.objects.unlink(obj)
        collection.objects.link(obj)
    fps=24
    a=5.; ramp=min(27/a,math.sqrt(length/a)); v=a*ramp
    ramp_distance=v*ramp/2
    cruise=max(0,(length-2*ramp_distance)/v)
    duration=4+2*ramp+cruise
    end=1+math.ceil(duration*fps)
    for frame in [*range(1,end,2),end]:
        t=(frame-1)/fps-4
        if t<=0:travel=0
        elif t<ramp:travel=a*t*t/2
        elif t<ramp+cruise:travel=ramp_distance+v*(t-ramp)
        else:travel=length-a*max(0,duration-4-t)**2/2
        for car,bogie,lag in cars:
            d=travel+vehicle['stationLeadMetres']-lag
            front,rear=sample(d+bogie,positions),sample(d-bogie,positions)
            forward=(front-rear).normalized()
            right=sample(d,ups).cross(forward)
            if right.length_squared<1e-8:right=Vector((1,0,0)).cross(forward)
            right.normalize()
            upward=forward.cross(right)
            car.location=(front+rear)*.5-upward*vehicle['wheelTreadMetres']*vehicle['scale']
            orientation=Matrix((right,-forward,upward)).transposed().to_quaternion()
            if car in previous:orientation.make_compatible(previous[car])
            previous[car]=orientation.copy()
            car.rotation_quaternion=orientation
            car.keyframe_insert(data_path='location',frame=frame,group='Draken route')
            car.keyframe_insert(data_path='rotation_quaternion',frame=frame,group='Draken route')
    for car,_,_ in cars:
        for curve in car.animation_data.action.fcurves:
            for key in curve.keyframe_points:key.interpolation='LINEAR'
    scene.render.fps=fps
    scene.frame_end=end
    for marker,frame in (('Docked',1),('Departure',1+4*fps),('Same station',end)):
        scene.timeline_markers.new(marker,frame=frame)
    scene.frame_set(1)
