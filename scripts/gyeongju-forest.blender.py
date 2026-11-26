"""Editable ESA DSM/cover forest excerpt; invoked after preparing Blender stock."""
import argparse
import math
import random
import struct
import sys
from pathlib import Path
import bpy
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument('--stock', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
args = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
root = Path(__file__).resolve().parents[1]
args.output.mkdir(parents=True, exist_ok=True)
data = (root / 'assets/gyeongju-forest.bin').read_bytes()
magic, version, nx, ny, x0, y0, cell, gx, gy, sx, sy, stride, coverage = struct.unpack_from('<4s12i', data)
assert magic == b'GFOR' and version == 1
elev = 52 + (nx * ny + 7) // 8
focus_x, focus_y = 11450, -3650

def covered(x, y):
    i, j = int((x - x0) // cell), int((y - y0) // cell)
    if not (0 <= i < nx and 0 <= j < ny):
        return False
    serial = i + j * nx
    return bool(data[52 + serial // 8] & (1 << (serial % 8)))

def height(x, y):
    u, v = (x - gx) / stride, (y - gy) / stride
    i, j = math.floor(u), math.floor(v)
    s, t = u - i, v - j
    def z(a, b):
        return .1 * struct.unpack_from('<h', data, elev + 2 * (b * sx + a))[0]
    a, b, c, d = z(i, j), z(i + 1, j), z(i, j + 1), z(i + 1, j + 1)
    return 2 * (a + (b - a) * s + (d - b) * t if s >= t else a + (d - c) * s + (c - a) * t)

datum = height(focus_x, focus_y)

def pos(x, y, offset=0):
    return (x - focus_x, y - focus_y, height(x, y) - datum + offset)

def tint(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*rgb, 1)
    return m

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene['Coverage source'] = 'ESA WorldCover 2021 v200, class 10; CC BY 4.0'
scene['Elevation source'] = 'Regional Copernicus WorldDEM DSM; legacy 2x visualization height'
scene['Forest inventory'] = 'Representative plants; not an inventory or measured trees'
scene['Scene scope'] = 'Editable To-ham mountain west flank excerpt; not the canonical city scene.'
scene['World offset in metres'] = (focus_x, focus_y, datum)
for name in ('Terrain — DSM & canopy', 'Forest — representative instances', 'Studio — species sample'):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
terrain, forest, studio = (scene.collection.children[k] for k in range(3))
species = ('pine', 'oak', 'cherry', 'ginkgo')
stock = {}
for name in species:
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(args.stock / (name + '.gltf')))
    imported = bpy.context.selected_objects[:]
    c = bpy.data.collections.new('CC0 source mesh · ' + name)
    c.use_fake_user = True
    bpy.context.view_layer.update()
    bounds = []
    for obj in imported:
        if obj.type != 'MESH':
            continue
        if name == 'ginkgo' and all('grate_' in (m.name if m else '') for m in obj.data.materials):
            continue
        # Strip grate/soil faces where the glTF importer merged primitives.
        if name == 'ginkgo':
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            excluded = [f for f in bm.faces if 'grate_' in obj.data.materials[f.material_index].name]
            if excluded:
                bmesh.ops.delete(bm, geom=excluded, context='FACES')
                bm.to_mesh(obj.data)
            bm.free()
        clone = obj.copy()
        clone.parent = None
        clone.matrix_world = obj.matrix_world.copy()
        c.objects.link(clone)
        bounds.extend(clone.matrix_world @ v.co for v in clone.data.vertices)
    for obj in imported:
        bpy.data.objects.remove(obj, do_unlink=True)
    if not bounds:
        raise RuntimeError('No usable mesh for ' + name)
    minz, maxz = min(v.z for v in bounds), max(v.z for v in bounds)
    c.instance_offset = ((min(v.x for v in bounds) + max(v.x for v in bounds)) / 2,
                         (min(v.y for v in bounds) + max(v.y for v in bounds)) / 2, minz)
    stock[name] = c, maxz - minz

# Keep source alphas, including subpixel needles, and tune the offline lighting
# rather than letting the tiny cutout foliage disappear under the default cutoff.
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    if not bsdf:
        continue
    alpha = bsdf.inputs['Alpha']
    if alpha.links and alpha.links[0].from_node.type == 'MATH':
        cutoff = alpha.links[0].from_node
        if cutoff.operation == 'GREATER_THAN':
            cutoff.inputs[1].default_value = .20
    if m.name == 'leafMid':
        bsdf.inputs['Base Color'].default_value = (.095,.185,.034,1)
    if 'pine_needles' in m.name:
        color_input = bsdf.inputs['Base Color']
        if color_input.links:
            source = color_input.links[0].from_socket
            mod = m.node_tree.nodes.new('ShaderNodeMixRGB')
            mod.blend_type = 'MULTIPLY'
            mod.inputs[0].default_value = .55
            mod.inputs[2].default_value = (.34,.60,.22,1)
            m.node_tree.links.new(source, mod.inputs[1])
            m.node_tree.links.new(mod.outputs[0], color_input)

def tree(col, kind, point, size, rot, layer="specimen", width=1):
    ob = bpy.data.objects.new(layer + " · " + kind, None)
    ob.instance_type = 'COLLECTION'
    ob.instance_collection, base = stock[kind]
    ob.location, ob.rotation_euler.z = point, rot
    ob.scale = (width * size / base, width * size / base, size / base)
    ob['Canopy layer'] = layer
    ob['Illustrative height m'] = size
    col.objects.link(ob)

grid = 24
width, depth = 83, 73
xmin, ymin = focus_x - grid * (width // 2), focus_y - grid * (depth // 2)
vertices = [pos(xmin + i * grid, ymin + j * grid) for j in range(depth) for i in range(width)]
faces, indexes = [], []
rng = random.Random(28581)
for j in range(depth - 1):
    for i in range(width - 1):
        a = i + width * j
        faces.extend([(a, a + 1, a + width + 1), (a, a + width + 1, a + width)])
        class10 = covered(xmin + (i + .5) * grid, ymin + (j + .5) * grid)
        indexes.extend([(0 if class10 else 3) + rng.randrange(3)] * 2)
mesh = bpy.data.meshes.new('Regional DSM sampled at 24 m from 250 m surface')
mesh.from_pydata(vertices, [], faces)
mesh.update()
ground = bpy.data.objects.new('24 m soil / WorldCover class 10', mesh)
terrain.objects.link(ground)
for shade, rgb in enumerate(((.035,.068,.025),(.045,.084,.032),(.054,.095,.039),(.105,.133,.055),(.117,.139,.066),(.100,.115,.054))):
    mat = tint('Surface ' + str(shade + 1), rgb)
    nt = mat.node_tree
    tex = nt.nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = .16 if shade < 3 else .36
    tex.inputs['Detail'].default_value = 3.5
    nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Object'], tex.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*(c * .55 for c in rgb), 1)
    ramp.color_ramp.elements[1].color = (*(c * 1.34 for c in rgb), 1)
    nt.links.new(tex.outputs['Fac'], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], nt.nodes.get('Principled BSDF').inputs['Base Color'])
    mesh.materials.append(mat)
for poly, index in zip(mesh.polygons, indexes):
    poly.material_index = index
    poly.use_smooth = True
# Same scene-height bands as the web canopy profiles; positions in this
# sample use a separate deterministic offline point placement.
bands = dict(
    pine=((17,29),(6.5,12.5),(1.2,3.4)),
    oak=((16,27),(6,12),(.9,3.7)),
    cherry=((12,19),(4.8,10),(1.1,3.2)),
    ginkgo=((15,24),(6,11),(1.2,3.4)),
)
counts = dict(canopy=0, sapling=0, shrub=0)
# More samples near camera, progressively thin the distant editable stand.
for y in range(ymin + 10, ymin + (depth - 1) * grid - 10, 7):
    for x in range(xmin + 10, xmin + (width - 1) * grid - 10, 7):
        xx, yy = x + rng.uniform(-3.3, 3.3), y + rng.uniform(-3.3, 3.3)
        near = math.hypot(xx - focus_x, yy - focus_y) < 410
        if not covered(xx, yy):
            continue
        metre = height(xx, yy) / 2
        nearby = [height(xx+96,yy)/2, height(xx-96,yy)/2,
                  height(xx,yy+96)/2, height(xx,yy-96)/2]
        local_slope = math.hypot(nearby[0]-nearby[1],nearby[2]-nearby[3])/192
        crest = max(0,metre - sum(nearby)/4)
        inward = sum(covered(xx+u*34, yy+v*34) for u,v in ((-1,0),(1,0),(0,1),(0,-1)))/4
        patches = .73+.15*math.sin(xx*.017+math.sin(yy*.023))*math.cos(yy*.012+math.sin(xx*.026))
        probability = (1.50 if near else 1.02)*patches*(.45+inward*.55)*max(.48,1-.51*local_slope-.013*crest)
        if rng.random() > probability:
            continue
        h = metre
        r = rng.random()
        kind = 'ginkgo' if h < 180 and r > .994 else 'cherry' if h < 450 and r > .992 else 'pine' if r < .43 else 'oak'
        tallness = rng.random()
        stratum = 0 if tallness < .21 else 1 if tallness < .52 else 2
        layer = ('canopy','sapling','shrub')[stratum]
        counts[layer] += 1
        low, high = bands[kind][stratum]
        size = low + (high-low) * ((rng.random()+rng.random())/2)
        width_factor = (1.02,.80,1.44)[stratum] + rng.uniform(-.08,.10)
        tree(forest, kind, pos(xx, yy, -.20), size, rng.random() * math.tau, layer, width_factor)
scene['Representative forest layer counts'] = str(counts)
scene['Representative excerpt instances'] = len(forest.objects)
# Explicit seasonal specimen lineup separate from the geographic placement.
for i, kind in enumerate(species):
    tree(studio, kind, ((i - 1.5) * 23, 4200, 0), (25,22,16,20)[i], i * .31)
    tree(studio, kind, ((i - 1.5) * 23 + 8, 4188, 0), (3.0,2.4,2.8,2.1)[i], i * .41, 'shrub', 1.35)
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 4200, -.6))
stage = bpy.context.object
stage.name = 'Species studio backdrop'
stage.scale = (200, 150, .6)
stage.data.materials.append(tint('Warm studio slate', (.105,.135,.100)))
for c in list(stage.users_collection):
    c.objects.unlink(stage)
studio.objects.link(stage)

def camera(name, where, target, lens):
    c = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name, c)
    scene.collection.objects.link(obj)
    obj.location = where
    obj.rotation_euler = (Vector(target) - Vector(where)).to_track_quat('-Z','Y').to_euler()
    c.lens, c.clip_end = lens, 10000
    return obj

main = camera('To-ham west flank · geographic', (-385,-220,28), (390,112,178), 43)
sample = camera('Species lineup · illustrative', (5,4085,25), (0,4200,11), 46)
world = bpy.data.worlds.new('Physical sky')
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
sky = world.node_tree.nodes.new('ShaderNodeTexSky')
sky.sky_type = 'NISHITA'
sky.sun_disc = False
sky.sun_elevation, sky.sun_rotation = math.radians(32), math.radians(220)
world.node_tree.links.new(sky.outputs[0], bg.inputs[0])
bg.inputs['Strength'].default_value = .23
scene.world = world
sun = bpy.data.lights.new('Flank key', 'SUN')
sun.energy, sun.angle = 1.45, math.radians(4)
key = bpy.data.objects.new('Flank key', sun)
scene.collection.objects.link(key)
key.rotation_euler = (math.radians(33), math.radians(-26), math.radians(-46))
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.cycles.use_denoising = 'OPENIMAGEDENOISE' in {it.identifier for it in scene.cycles.bl_rna.properties['denoiser'].enum_items} and hasattr(bpy.app.build_options, 'openimagedenoise') and bpy.app.build_options.openimagedenoise
scene.render.resolution_x, scene.render.resolution_y = 1024, 660
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 91
scene.view_settings.view_transform = 'AgX'
scene.view_settings.exposure = -.40
scene.camera = main
for a in bpy.context.screen.areas:
    if a.type == 'VIEW_3D':
        a.spaces.active.region_3d.view_perspective = 'CAMERA'
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(args.output / 'gyeongju-forest-sample.blend'), compress=True)
for suffix, cam in (('toham', main), ('species', sample)):
    scene.camera = cam
    scene.render.filepath = str(args.output / ('gyeongju-forest-cycles-' + suffix + '.jpg'))
    bpy.ops.render.render(write_still=True)
