"""Assert that the restored city opens as one self-contained, animated scene."""
import bpy
import json

scene = bpy.context.scene
collections = {item.name for item in scene.collection.children}
required = {
    'City · gyeongju', 'City · road-detail', 'City · road-below-grade',
    'City · road-network-central', 'City · hwangridan-streetfronts',
    'City · gyeongju-world-park', 'City · Draken × Mugunghwaho',
}
if not required <= collections:
    raise RuntimeError(f'Missing world layers: {sorted(required - collections)}')

unpacked = [
    image.name for image in bpy.data.images
    if image.source in {'FILE', 'TILED', 'SEQUENCE', 'MOVIE'} and image.filepath
    and not image.packed_files
]
if bpy.data.libraries or unpacked:
    raise RuntimeError(f'External Blender libraries or unpacked image files: {len(bpy.data.libraries)}, {unpacked}')

if not any(item.type == 'MESH' and item.name.startswith('Park_DrakenDragon') for item in scene.objects):
    raise RuntimeError('Detailed Draken dragon mesh is absent')
cars = [scene.objects.get(name) for name in ('DrakenLocomotive', 'DrakenCoach')]
if any(car is None or not car.animation_data or not car.animation_data.action for car in cars):
    raise RuntimeError('An animated vehicle is absent')
frame = scene.frame_current
try:
    scene.frame_set(scene.frame_start)
    dock = [car.location.copy() for car in cars]
    scene.frame_set((scene.frame_start + scene.frame_end) // 2)
    if any((car.location - start).length < 1 for car, start in zip(cars, dock)):
        raise RuntimeError('A vehicle did not depart the station')
    scene.frame_set(scene.frame_end)
    if any((car.location - start).length > .001 for car, start in zip(cars, dock)):
        raise RuntimeError('A vehicle did not return to the station')
finally:
    scene.frame_set(frame)

print(json.dumps({
    'scene': scene.name, 'objects': len(scene.objects), 'collections': len(collections),
    'external_blend_libraries': len(bpy.data.libraries), 'unpacked_images': unpacked,
    'first_frame': scene.frame_start, 'last_frame': scene.frame_end, 'same_station_return': True
}, ensure_ascii=False))
