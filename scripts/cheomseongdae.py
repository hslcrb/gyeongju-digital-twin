"""Generate an evidence-led, editable exterior of Gyeongju Cheomseongdae.

Run under Blender 4.3: blender -b --factory-startup -t 4 --python scripts/cheomseongdae.py -- OUT
The authoring .blend is in local metres. The GLB is aligned to the city in km.
"""
from math import asin, cos, sin, pi, radians
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector

root = Path(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '.').resolve()
for folder in ('assets', 'models', 'docs/renders'):
    (root / folder).mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = Random(310027)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene['source'] = 'https://encykorea.aks.ac.kr/Article/E0002925'
scene['reference'] = 'Exterior reconstruction, not a scan. Individual stone boundaries estimated.'
scene['datum'] = 'Blender local metres; Gyeongju GLB E=720.5m / N=300.3m / display Z=88.4m.'

def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

stone_collection = collection('Cheomseongdae · measured envelope')
context_collection = collection('Presentation context · not surveyed')

def material(name, rgb, rough=.87):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb,1)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*rgb,1)
    p.inputs['Roughness'].default_value = rough
    return m

colors = [(0.27,.233,.192),(.32,.273,.213),(.37,.324,.263),(.41,.367,.306),(.35,.319,.277),
          (.33,.299,.281),(.43,.391,.321),(.31,.293,.243),(.39,.335,.250),(.222,.194,.158)]
stones = [material('Granite %02d' % i, c) for i,c in enumerate(colors)]
sand = material('Compact sandy gravel', (.47,.366,.232))
grass = material('Open meadow context', (.15,.195,.075))

def natural_grain(m, color, detail, bump_strength, bump_distance):
    nodes, links = m.node_tree.nodes, m.node_tree.links
    coord = nodes.new('ShaderNodeTexCoord')
    tex = nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = detail
    tex.inputs['Detail'].default_value=3.2
    tex.inputs['Roughness'].default_value=.74
    links.new(coord.outputs['Object'],tex.inputs['Vector'])
    ramp = nodes.new('ShaderNodeValToRGB')
    r=ramp.color_ramp
    r.elements[0].position=.17
    r.elements[0].color=(*(v*.48 for v in color),1)
    r.elements[1].position=.82
    r.elements[1].color=(*(v*1.81 for v in color),1)
    links.new(tex.outputs['Fac'],ramp.inputs['Fac'])
    p=nodes['Principled BSDF']
    links.new(ramp.outputs['Color'],p.inputs['Base Color'])
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=bump_strength
    bump.inputs['Distance'].default_value=bump_distance
    links.new(tex.outputs['Fac'],bump.inputs['Height'])
    links.new(bump.outputs['Normal'],p.inputs['Normal'])

# Each vertical course is a true set of beveled, closed wedge meshes in one draw batch.
# Measure only the published profile constraints; per-stone sizes remain reconstructed.
body_z0, body_top = .79,8.87
rise=(body_top-body_z0)/27
front = radians(-74)  # south 16 degrees east
course_profile=[(0,16/(2*pi)),(.10,2.43),(.23,2.21),(.40,1.98),(13.5/27,11.7/(2*pi)),
                (.64,1.66),(.78,1.525),(.91,1.478),(1,9.2/(2*pi))]

def diameter_profile(t):
    for (a,ra),(b,rb) in zip(course_profile,course_profile[1:]):
        if t<=b:
            return ra+(rb-ra)*(t-a)/(b-a)
    return course_profile[-1][1]

def mesh(name, verts, faces, mats, idx, dest=stone_collection):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.update()
    obj=bpy.data.objects.new(name,m)
    for mat in mats: m.materials.append(mat)
    for poly,ci in zip(m.polygons,idx): poly.material_index=ci
    dest.objects.link(obj)
    return obj

def course(k):
    z0=body_z0+k*rise+.006
    z1=body_z0+(k+1)*rise-.006
    r0=diameter_profile(k/27)
    r1=diameter_profile((k+1)/27)
    rc=(r0+r1)*.5
    count=round(2*pi*rc/.92)
    window=12<=k<=14
    gap_at=asin(.475/rc) if window else 0.
    # Start and end the course on opposite edges of the real opening, not a painted square.
    start=front+gap_at if window else front+(k%2)*pi/count+rng.uniform(-.07,.07)
    end=front+2*pi-gap_at if window else start+2*pi
    large_jamb=window
    weights=[rng.uniform(.69,1.32) for _ in range(count)]
    if large_jamb: weights[0]=weights[-1]=.70
    ticks=[start]
    for w in weights: ticks.append(ticks[-1]+(end-start)*w/sum(weights))
    vertices, faces, ids=[],[],[]
    for s in range(count):
        v0=len(vertices)
        a0,a1=ticks[s:s+2]
        ca=(a0+a1)/2
        width=a1-a0
        lip0=0. if window and s==0 else rng.uniform(.008,.022)/rc
        lip1=0. if window and s==count-1 else rng.uniform(.008,.022)/rc
        pa,pb=a0+lip0,a1-lip1
        rough=[rng.uniform(-.018,.020) for _ in range(4)]
        step_z=rng.uniform(-.014,.014)
        tcols=4
        def section(z,outer,inset):
            radial=[]
            for j in range(tcols):
                t=j/(tcols-1)
                ang=pa+(pb-pa)*t
                if window and s in (0,count-1):
                    bound=front+(asin(.475/outer) if s==0 else 2*pi-asin(.475/outer))
                    ang += (bound-(pa if s==0 else pb))*((1-t) if s==0 else t)
                ang+=(.014/rc)*inset*(1-2*t)
                r=outer+.007*inset+rough[j]-.028*inset
                radial.append((r*cos(ang),r*sin(ang),z+step_z))
            # Irregular inner stone tails are dimly visible through the aperture.
            ri=1.03 if window else rc-.62
            for ang in (pb-.04,pa+.04):
                radial.append((ri*cos(ang),ri*sin(ang),z+step_z))
            return radial
        vertices+=section(z0,r0,1)+section(z0+.039,r0+.018,0)
        vertices+=section(z1-.027,r1+.015,0)+section(z1,r1,1)
        n=tcols+2
        tone=rng.choices(range(9),weights=[12,13,15,14,11,13,6,6,8])[0]
        if window and s in (0,count-1): tone=4 if s==0 else 2
        faces += [tuple(v0+j for j in reversed(range(n))), tuple(v0+3*n+j for j in range(n))]
        ids += [tone,tone]
        for h in range(3):
            for j in range(n):
                q=(j+1)%n
                faces.append((v0+h*n+j,v0+h*n+q,v0+(h+1)*n+q,v0+(h+1)*n+j))
                ids.append(tone if j<tcols-1 or h==1 else (9 if rng.random()<.24 else tone))
    obj=mesh('Course %02d' %(k+1),vertices,faces,stones,ids)
    obj['course_number']=k+1
    if window: obj['aperture_width_metres']=.95

def block(name, xyz, dim, angle, shade, bevel=.027):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz)
    obj=bpy.context.object
    obj.name=name
    obj.dimensions=dim
    bpy.ops.object.transform_apply(location=False, rotation=False,scale=True)
    obj.rotation_euler.z=angle
    obj.data.materials.append(stones[shade])
    mod=obj.modifiers.new('Hand-worn edge arris','BEVEL')
    mod.width=bevel
    mod.segments=2
    for c in list(obj.users_collection): c.objects.unlink(obj)
    stone_collection.objects.link(obj)
    return obj

# Two square plinths. The four slabs per course are interpretive joints, not a claim of stone count.
a=radians(19)
for tier,w in enumerate((5.36,5.18)):
    for j,(u,v) in enumerate([(-1,-1),(1,-1),(-1,1),(1,1)]):
        x,y=u*w/4,v*w/4
        block('Plinth %d sector %d' %(tier+1,j+1),(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),.1975+.395*tier),
              (w/2-.009,w/2-.009,.391),a, (5+j+tier)%8,.028)
for i in range(27): course(i)
# The opening has a real recessed sill and a shallower lintel within the course envelope.
for desc, k, depth, out, tone in [('Sill',12,.79,1.55,4),('Lintel',15,.58,1.47,3)]:
    z=body_z0+k*rise+(-.10 if desc=='Sill' else .105)
    block(desc,(out*cos(front),out*sin(front),z),(depth,1.03,.195),front,tone,.026)
# Exposed tips of the documented through-stone pairs, as visible on the elevation.
for k,offset in ((19,0),(20,90),(25,90),(26,0)):
    r=diameter_profile((k-.5)/27)
    a=radians(19+offset)
    for s in (-1,1):
        for lane in (-.44,.44):
            u=s*(r+.018)
            block('Tie tip C%02d' %k,(u*cos(a)-lane*sin(a),u*sin(a)+lane*cos(a),body_z0+(k-.5)*rise),
                (.32,.32,.219),a,3,.022)
# The crown is crossed granite beams and remains open, not a single extruded box.
a=radians(-8)
for layer in range(2):
    for quadrant in range(4):
        q=a+quadrant*pi/2
        # Alternate extended ends to suggest the overlapping joints seen obliquely.
        p=1.26
        z=8.87+(layer+.5)*.32
        block('Crown layer %d beam %d' %(layer+1,quadrant+1),(p*cos(q),p*sin(q),z),( .32,3.06,.314),
            q, [3,4,5,6][(quadrant+layer)%4],.031)
block('Crown east half slab',(.43,.0,8.756),(.86,2.40,.10),0,5,.018)
# Dim soil backing is hidden below the sill. No walkthrough or interior reconstruction.
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.56,depth=3.60,location=(0,0,2.58))
obj=bpy.context.object
obj.name='Backing · hidden below aperture'
obj.data.materials.append(stones[9])
for c in list(obj.users_collection): c.objects.unlink(obj)
stone_collection.objects.link(obj)
# Interior shadow baffle sits beyond the aperture. Keep a genuine traversable ray
# to the rear wall but avoid drawing daylight through simplified masonry joints.
wall_r=.94
sill=body_z0+12*rise
lintel=body_z0+15*rise
wall_zs=[sill-.19,sill,lintel,8.79]
wall_n=72
wall_points=[(wall_r*cos(front+i*2*pi/wall_n),wall_r*sin(front+i*2*pi/wall_n),z)
             for z in wall_zs for i in range(wall_n)]
wall_faces=[]
for row in range(len(wall_zs)-1):
    for i in range(wall_n):
        if row==1 and (i<8 or i>=wall_n-8): continue
        j=(i+1)%wall_n
        wall_faces.append((row*wall_n+j,row*wall_n+i,(row+1)*wall_n+i,(row+1)*wall_n+j))
mesh('Shadow liner · no additional interior detail',wall_points,wall_faces,[stones[9]],[0]*len(wall_faces))

def plane(name,z,mat,extent):
    b=extent
    return mesh(name,[(-b,-b,z),(b,-b,z),(b,b,z),(-b,b,z)],[(0,1,2,3)],[mat],[0],context_collection)
plane('Presentation · meadow',-.047,grass,200)
def sand_patch(radius=8.2):
    n=72
    return mesh('Local gravel · presentation boundary',[(0,0,-.013)]+[(radius*(1+.025*cos(i*.5))*cos(i*2*pi/n),radius*(1+.025*cos(i*.5))*sin(i*2*pi/n),-.013) for i in range(n)],
             [(0,i+1,(i+1)%n+1) for i in range(n)],[sand],[0],context_collection)
sand_patch()

def aim(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

world=bpy.data.worlds.new('Render sky')
scene.world=world
world.use_nodes=True
nt=world.node_tree
bg=nt.nodes['Background']
tex=nt.nodes.new('ShaderNodeTexSky')
tex.sky_type='NISHITA'
tex.sun_disc=False
tex.sun_elevation=radians(33)
tex.sun_rotation=radians(227)
nt.links.new(tex.outputs['Color'],bg.inputs['Color'])
bg.inputs['Strength'].default_value=.22
sun_data=bpy.data.lights.new('Sidelight','SUN')
sun_data.energy=2.65
sun_data.angle=radians(6)
sun=bpy.data.objects.new('Sidelight',sun_data)
context_collection.objects.link(sun)
sun.location=(-12,-5,16)
aim(sun,(0,0,0))
camera_data=bpy.data.cameras.new('Front three-quarter')
cam=bpy.data.objects.new('Front three-quarter',camera_data)
context_collection.objects.link(cam)
cam.location=(9.6,-19.9,5.25)
aim(cam,(0,0,4.63))
camera_data.lens=53
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=40
scene.cycles.use_denoising=False
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.render.resolution_x=960
scene.render.resolution_y=760
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=91
scene.render.filepath=str(root/'docs/renders/cheomseongdae-exterior.jpg')
# Export clean, compact physically based flat materials; procedural grain is offline-only.
bpy.ops.object.select_all(action='DESELECT')
for o in stone_collection.objects:
    o.select_set(True)
    o['local_height_m']=9.51
site=bpy.data.objects.new('CHEOMSEONGDAE · georeferenced kilometre root',None)
scene.collection.objects.link(site)
site.empty_display_size=1
for o in list(stone_collection.objects): o.parent=site
site.location=(.7205,.3003,.0884)
site.scale=(.001,)*3
site.select_set(True)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(root/'assets/cheomseongdae.raw.glb'),
    export_format='GLB',use_selection=True,export_yup=True,export_extras=True)
site.location=(0,0,0)
site.scale=(1,1,1)
for o in stone_collection.objects: o.select_set(False)
site.select_set(False)
for i,m in enumerate(stones): natural_grain(m,colors[i],32,.36,.037)
natural_grain(sand,(.47,.366,.232),45,.2,.025)
natural_grain(grass,(.15,.195,.075),13,.17,.025)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'models/cheomseongdae.blend'),compress=True)
bpy.ops.render.render(write_still=True)
