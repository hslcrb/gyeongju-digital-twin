"""Publicly visible Munmu rock outcrops only; no submerged structure or bathymetry."""
import json, math, os, random, sys
from pathlib import Path

import bpy
from mathutils import Vector
if 'BLENDER_VENDOR' in os.environ:sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon,Point

layout,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
data=json.loads(layout.read_text());ox,oy=data['visualCoreOriginEN']
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
def material(name,color,rough=.75,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    return m
stone=material('Daewangam fracture layers and wetted base',(1.,1.,1.))
node=stone.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='Stone tones'
stone.node_tree.links.new(node.outputs['Color'],stone.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
def smooth(v):
    t=max(0,min(1,v));return t*t*(3.-2.*t)
def polygons(s):
    if s.geom_type=='Polygon' and not s.is_empty:yield s
    elif hasattr(s,'geoms'):
        for g in s.geoms:yield from polygons(g)
def parts(poly,spacing):
    # Irregular triangles, with a narrow deterministic sampling band at the actual outline.
    from shapely import delaunay_triangles
    from shapely.geometry import MultiPoint
    q=random.Random(1927+round(poly.bounds[0]*30))
    lx,ly,hx,hy=poly.bounds
    ring=[]
    coords=list(poly.exterior.coords)
    for a,b in zip(coords,coords[1:]):
        length=math.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,math.ceil(length/spacing))
        ring.extend((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n))
    for iy in range(math.floor(ly/spacing),math.ceil(hy/spacing)):
        for ix in range(math.floor(lx/spacing),math.ceil(hx/spacing)):
            x=(ix+q.random())*spacing;y=(iy+q.random())*spacing
            if poly.contains(Point(x,y)):ring.append((x,y))
    for tri in delaunay_triangles(MultiPoint(ring)).geoms:
        for g in constrained_delaunay_triangles(tri.intersection(poly)).geoms:
            if g.geom_type=='Polygon' and g.area>.000001:
                outline=list(g.exterior.coords)[:-1]
                yield outline if g.exterior.is_ccw else outline[::-1]

def mesh(name,verts,faces,materials):
    me=bpy.data.meshes.new(name);me.from_pydata([((ox+x)*.001,(oy+y)*.001,z*.001) for x,y,z in verts],[],faces);me.update()
    ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob)
    for m in materials:ob.data.materials.append(m)
    return ob

saved=[];rng=random.Random(158)
for i,b in enumerate(data['northUpVisibleRocks']):
    poly=Polygon(b['outline'])
    assert poly.is_valid, b['id']
    px,py,maxz=b['peak'];phase=rng.uniform(0,math.pi)
    triangles=list(parts(poly,.31))
    v=[];f=[];unique={};rings={}
    distcap=poly.boundary.distance(Point(px,py))
    for face in triangles:
        inds=[]
        for x,y in face:
            k=(round(x,6),round(y,6))
            if k not in unique:
                edge=poly.boundary.distance(Point(x,y))
                line=x*.62+y*.78+.43*math.sin(y*.38-x*.31)
                shear=x*.80-y*.54+.37*math.sin(x*.53+y*.62)
                f1=abs(math.sin(line*1.45+phase))
                f2=abs(math.sin(shear*1.21+phase*.41))
                cracks=max(max(0,1-f1*4.)*.44,max(0,1-f2*6.)*.19)
                wedge=.86+.075*math.sin(line*.78)+.10*math.sin(shear*.71+phase)
                ramp=smooth(edge/max(distcap*.42,.42))
                ridge=math.exp(-((x-px)*.107)**2-((y-py)*.124)**2)
                texture=math.sin(x*4.73+y*2.77)*math.sin(x*1.45-y*3.9)
                val=ramp*(wedge-cracks)*(.74+.26*ridge)+ramp*.07*texture
                jitter=.115*math.sin(shear*2.5)*(1-smooth(edge))
                unique[k]=len(v);v.append((x,y,val,jitter))
                if edge<3e-6:rings[unique[k]]=poly.exterior.project(Point(x,y))
            inds.append(unique[k])
        f.append(tuple(inds))
    vmax=max(r[2] for r in v)
    verts=[(x,y,-.18+j+(.18+maxz)*a/vmax) for x,y,a,j in v]
    base=[];ring=sorted(rings,key=rings.get)
    for j in ring:
        x,y,z=verts[j];base.append(len(verts));verts.append((x,y,-.94))
    for i0,a in enumerate(ring):
        i1=(i0+1)%len(ring);b0=ring[i1]
        f.append((b0,a,base[i0],base[i1]))
    f.append(tuple(base[::-1]))
    ob=mesh('Daewangam_'+b['id'],verts,f,[stone]);saved.append(ob)
    colors=ob.data.color_attributes.new(name='Stone tones',type='FLOAT_COLOR',domain='POINT')
    for idx,(x,y,z) in enumerate(verts):
        first=x*.62+y*.78+.43*math.sin(y*.38-x*.31)
        second=x*.80-y*.54+.37*math.sin(x*.53+y*.62)
        grain=.51+.25*math.sin(first*2.4+.7*y)+.20*math.sin(y*17+x*11)
        fracture=min(1,abs(math.sin(first*1.45+phase))*3.9)
        mottled=max(.25,fracture)*(.75+.25*min(1,abs(math.sin(second*1.21+phase*.41))*3.8))
        wet=smooth((z+.06)/.99)
        dark=(.027,.029,.024);dry=(.45+grain*.24,.354+grain*.195,.235+grain*.150)
        color=tuple(a+(b*mottled-a)*wet for a,b in zip(dark,dry))
        colors.data[idx].color=(*color,1.)
    ob['Origin']='Observed visible layout; not a survey or bathymetry'

# Separate Blender surface over the original global water level. Green is a
# dimensionless visible-shore blend mask, not a claim about depth below water.
water_outline=[Polygon(b['outline']) for b in data['northUpVisibleRocks']]
maskmat=material('Sea_Munmu_Shore optical fade',(1.,1.,1.),.45)
vertex=maskmat.node_tree.nodes.new('ShaderNodeVertexColor');vertex.layer_name='Shore optics'
maskmat.node_tree.links.new(vertex.outputs['Color'],maskmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
step=1.0;nx=110;ny=94
wv=[(-50+i*step,-53+j*step,-.760) for j in range(ny+1) for i in range(nx+1)]
wf=[]
for j in range(ny):
    for i in range(nx):
        a=j*(nx+1)+i;b=a+nx+1;wf.extend(((a,a+1,b+1),(a,b+1,b)))
wm=mesh('동해 · 수심 · Daewangam visible rock wash',wv,wf,[maskmat])
colors=wm.data.color_attributes.new(name='Shore optics',type='FLOAT_COLOR',domain='POINT')
for k,(x,y,z) in enumerate(wv):
    site=Point(x,y)
    dist=min(p.distance(site) for p in water_outline)
    fade=max(0,1.-dist/(9.0+1.9*math.sin(y*.41-x*.22)))
    # Filter to zero at every edge of the replacement, even if a new satellite rock is added.
    edge=smooth(min(x+50,60-x,y+53,41-y)/7.0)
    intensity=fade*edge
    colors.data[k].color=(.020,.116+.081*intensity,.147,1.)
saved.append(wm)
for obj in saved:obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((out/'munmu-daewangam.raw.glb').resolve()),export_format='GLB',use_selection=True)
# Render only. The web asset uses the existing East Sea surface, not a second sea.
sea=material('Render-only East Sea near the rock',(.022,.107,.113),.27,.15)
bs=sea.node_tree.nodes.get('Principled BSDF');bs.inputs['IOR'].default_value=1.333
coords=sea.node_tree.nodes.new('ShaderNodeNewGeometry')
noise=sea.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1100
sea.node_tree.links.new(coords.outputs['Position'],noise.inputs['Vector'])
ripple=sea.node_tree.nodes.new('ShaderNodeBump');ripple.inputs['Strength'].default_value=.35;ripple.inputs['Distance'].default_value=.00055
sea.node_tree.links.new(noise.outputs['Fac'],ripple.inputs['Height']);sea.node_tree.links.new(ripple.outputs[0],bs.inputs['Normal'])
water=mesh('Render only · water preview',[(-95,-100,-.810),(112,-100,-.810),(112,100,-.810),(-95,100,-.810)],[(0,1,2,3)],[sea])
# Render a broken fringe in Blender, distinct from the runtime moving surf.
# The white strokes are not exported over the original ocean.
wm.hide_render=True
foam=material('Render only · broken salt-water foam',(.68,.77,.73),.62)
fv=[];ff=[]
for pol in water_outline:
    for band in (.35,1.0,2.1,4.1):
        curve=pol.buffer(band,quad_segs=7).exterior
        count=max(8,int(curve.length/.56))
        for k in range(count):
            t=k/count;a=curve.interpolate(t,normalized=True);b=curve.interpolate((k+1)/count,normalized=True)
            if rng.random()>.56+.24*math.sin(a.x*.5-a.y*.37)-.027*band:continue
            n=len(fv)
            width=rng.uniform(.09,.31)*(1.0+.16*band)
            u,v=b.x-a.x,b.y-a.y;norm=math.hypot(u,v) or 1.
            a1,b1=-v/norm*width,u/norm*width
            fv.extend(((a.x,a.y,-.750),(b.x,b.y,-.750),(b.x+a1,b.y+b1,-.750),(a.x+a1,a.y+b1,-.750)))
            ff.append((n,n+1,n+2,n+3))
mesh('Render only · fractured white shore froth',fv,ff,[foam])
def V(x,y,z):return Vector(((ox+x)*.001,(oy+y)*.001,z*.001))
bpy.ops.object.camera_add(location=V(-65,-69,56))
camera=bpy.context.object;target=V(2,-8,.6)
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.lens=47;camera.data.clip_start=.0001;camera.data.clip_end=3.;scene.camera=camera
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object;sun.rotation_euler=(.85,-.48,.43);sun.data.energy=2.5;sun.data.angle=.14
scene.world=bpy.data.worlds.new('Sun over the East Sea');scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.37,.58,.78,1.)
scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.69
scene.render.engine='CYCLES';scene.cycles.samples=20
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1200;scene.render.resolution_y=780;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
scene.render.filepath=str((out/'munmu-daewangam.jpg').resolve())
bpy.ops.wm.save_as_mainfile(filepath=str((out/'munmu-daewangam.blend').resolve()),compress=True)
bpy.ops.render.render(write_still=True)
