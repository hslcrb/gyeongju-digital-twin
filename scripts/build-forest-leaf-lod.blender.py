"""Generate editable Blender foliage cards, branches and their packed atlas."""
import argparse, math, random, struct, sys, zlib
from pathlib import Path
import bpy

p=argparse.ArgumentParser()
p.add_argument('--output',required=True,type=Path)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
out=args.output.resolve()
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene['Method']='Species-specific planes, vein/needle silhouettes, no solid crown geometry. Canonical world placements remain in gyeongju-forest-data.ts.'
species=('pine','oak','cherry','ginkgo')
tints=((53,83,34),(72,105,43),(168,117,103),(158,140,60))
size=128
w,h=size*4,size*3
pixels=bytearray(w*h*4)
def rgba(x,y,c):
    if 0<=x<w and 0<=y<h:
        q=4*(y*w+x)
        pixels[q:q+4]=bytes(c)
def ellipse(x,y,rx,ry,c,theta=0):
    grid=int(max(rx,ry)+1)
    ct,st=math.cos(theta),math.sin(theta)
    for v in range(-grid,grid+1):
        for u in range(-grid,grid+1):
            width=(u*ct+v*st)/rx
            tall=(v*ct-u*st)/ry
            if width*width+tall*tall<=1:
                rgba(round(x)+u,round(y)+v,c)
def line(x,y,X,Y,width,col):
    n=max(1,round(math.hypot(X-x,Y-y)))
    for i in range(n+1):
        a=i/n
        ellipse(x+(X-x)*a,y+(Y-y)*a,width,width,col)
def shade(rgb,z):
    return tuple(max(0,min(255,round(x*z))) for x in rgb)+(255,)
for i,(kind,tint) in enumerate(zip(species,tints)):
    rng=random.Random(1652+i)
    cx=i*size+64
    bark=shade((95,70,48),.80+i*.045)
    # Top two atlas rows are a full mature elevation and a single
    # perspective-independent leafy branch. The third is low scrub.
    line(cx,121,cx+2,30,1.65,bark)
    if kind=='pine':
        sets=[(-34,72,20,7), (32,65,23,8), (-25,50,23,8), (23,42,21,7),(-12,29,19,8),(5,20,15,7)]
    elif kind=='ginkgo':
        sets=[(-19,79,15,10),(17,73,16,10),(-17,58,18,12),(14,42,16,11),(-8,32,16,13),(4,22,13,10)]
    else:
        W=1.0 if kind=='oak' else .95
        sets=[(-33,64,19,13),(33,67,21,14),(-26,51,21,13),(22,41,24,15),(-15,32,24,15),(5,23,19,13)]
        sets=[(x*W,y,rx,ry) for x,y,rx,ry in sets]
    for dx,y,rx,ry in sets:
        line(cx, min(102,y+28),cx+dx*.68,y+3,1.05,bark)
        for j in range(120):
            a=rng.uniform(0,math.tau)
            r=math.sqrt(rng.random())
            X,Y=cx+dx+math.cos(a)*rx*r,y+math.sin(a)*ry*r
            ellipse(X,Y,rng.uniform(1,3.1),rng.uniform(.7,1.4) if kind=='pine' else rng.uniform(1.0,2.55),
                    shade(tint,rng.uniform(.69,1.44)),a)
    mid_y=192
    line(cx-48,mid_y+28,cx+43,mid_y-16,1.3,bark)
    for j in range(205):
        a=rng.uniform(0,math.tau)
        r=math.sqrt(rng.random())
        X,Y=cx+math.cos(a)*54*r,mid_y-5+math.sin(a)*(28 if kind=='pine' else 40)*r-math.cos(a)*8*r
        if j%14==0:line(cx-34,mid_y+17,X,Y,.65,bark)
        ellipse(X,Y,rng.uniform(1.8,4.1),rng.uniform(.65,1.5) if kind=='pine' else rng.uniform(1.7,3.3),
                shade(tint,rng.uniform(.67,1.55)),a)
    base=373
    for branch in [-1,-.55,-.15,.44,.91]:
        end_x=cx+branch*41
        end_y=base-58-rng.random()*23
        line(cx+branch*5,base,end_x,end_y,1.0,bark)
        for j in range(70):
            a=rng.uniform(0,math.tau)
            r=math.sqrt(rng.random())
            ellipse(end_x+math.cos(a)*17*r,end_y+math.sin(a)*24*r,rng.uniform(1.6,4.2),rng.uniform(1,2.4),
                    shade(tint,rng.uniform(.64,1.24)),a)
# Dilate RGB into transparent pixels so color filtering does not produce black rims.
for _ in range(2):
    previous=pixels[:]
    for y in range(h):
        for x in range(w):
            q=(y*w+x)*4
            if any(previous[q:q+4]):continue
            for a,b in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
                if 0<=a<w and 0<=b<h:
                    s=(b*w+a)*4
                    if any(previous[s:s+4]):
                        pixels[q:q+3]=previous[s:s+3];break
def chunk(tag, body):
    return struct.pack('>I',len(body))+tag+body+struct.pack('>I',zlib.crc32(tag+body))
atlas=out/'forest-leaf-atlas.png'
atlas.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,6,0,0,0))+
                  chunk(b'IDAT',zlib.compress(b''.join(b'\x00'+pixels[y*w*4:(y+1)*w*4] for y in range(h)),9))+chunk(b'IEND',b''))
mat=bpy.data.materials.new('Packed atlas · branched crown / leaf spray / low scrub')
mat.use_nodes=True
m=mat.node_tree
bsdf=m.nodes.get('Principled BSDF')
tex=m.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(atlas));tex.image.pack()
m.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
alpha=m.nodes.new('ShaderNodeMath');alpha.operation='GREATER_THAN';alpha.inputs[1].default_value=.31
m.links.new(tex.outputs['Alpha'],alpha.inputs[0]);m.links.new(alpha.outputs[0],bsdf.inputs['Alpha'])
bsdf.inputs['Roughness'].default_value=.91
for i,kind in enumerate(species):
    for tier in ('far','mid','under','shrub')+(('close',) if kind=='oak' else ()):
        base=[]
        # (yaw, plane centre, width, height, tilt, atlas row).
        far_width=(.77,.92,.90,.57)[i]
        if tier=='far':
            base=[(a,0,.50,0,far_width,1,0,0) for a in (0,math.pi*.50)]
        elif tier=='close':
            # Replace the licensed oak asset's solid low-poly crown only:
            # narrower sprays leave genuine holes and retain its woody mesh.
            for j in range(44):
                a=j*2.399963
                t=(j+.5)/44
                height=.20-.07*t
                width=.26-.12*t
                z=.60+.30*t+.036*math.sin(j*2.17)
                r=.29*math.sin((.18+t*.81)*math.pi)
                base.append((a+.62,math.cos(a)*r,z,math.sin(a)*r,width,height,
                             (-1 if j%2 else 1)*(.42+.30*math.sin(j*1.21)),1))
        elif tier=='shrub':
            base=[(a,0,.50,0,.98,1,t,2) for a,t in [(0,0),(2.09,0),(4.19,0),(1.0,.47)]]
        else:
            # Retain the woody outline but layer individual, transparent
            # branch sprays through volume so oblique viewpoints reveal holes.
            base=[(a,0,.50,0,far_width,1,0,0) for a in (0,math.pi*.5)]
            n=9 if tier=='mid' else 13
            for j in range(n):
                a=j*2.399963 + i*.28
                t=j/max(1,n-1)
                z=(.50 if kind=='pine' else .48)+.38*t
                radius=(.26 if kind=='oak' else .19 if kind=='ginkgo' else .23)*(1-.54*t)
                width=(.49 if kind in ('oak','cherry') else .42)*(1-.40*t)
                base.append((a+.48,math.cos(a)*radius,z,math.sin(a)*radius,width,.17 if i==0 else .23,
                             (-1 if j%2 else 1)*(.53 if tier=='mid' else .68),1))
        vertices=[]; polys=[]; uv=[]
        for a,x,z,y,width,height,tilt,row in base:
            co,si=math.cos(a),math.sin(a)
            for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
                X=width*u*.5;Y=height*v*.5
                vertices.append((x+co*X-si*Y*math.sin(tilt),y+si*X+co*Y*math.sin(tilt),z+Y*math.cos(tilt)))
            n=len(vertices)-4
            polys.extend(((n,n+1,n+2),(n,n+2,n+3)))
            ul=(i*size+.5)/w; ur=((i+1)*size-.5)/w
            vt=1-(row*size+.5)/h; vb=1-((row+1)*size-.5)/h
            uv.extend(((ul,vb),(ur,vb),(ur,vt),(ul,vb),(ur,vt),(ul,vt)))
        mesh=bpy.data.meshes.new(f'{kind}-{tier}-leaf-planes')
        mesh.from_pydata(vertices,[],polys);mesh.update();mesh.materials.append(mat)
        layer=mesh.uv_layers.new(name='AtlasUV')
        for loop, coord in zip(layer.data,uv):loop.uv=coord
        obj=bpy.data.objects.new(f'leaf_{kind}_{tier}',mesh)
        scene.collection.objects.link(obj)
        obj['Mesh triangles']=len(polys)
        obj['Model generation']='Deterministic hand-shaped leaf and branch atlas; no third-party texture.'
scene['Atlas license']='Project-authored dedicated CC0 leaf atlas/mesh; original near CG stock retains upstream CC0 notices.'
bpy.ops.export_scene.gltf(filepath=str(out/'forest-leaf-lod.glb'),export_format='GLB')

# Render an explorable inspection sheet without changing the packed source or GLB.
from mathutils import Vector
for obj in list(scene.objects):
    if not obj.name.startswith('leaf_'):
        continue
    _,kind,tier=obj.name.split('_')
    i=species.index(kind)
    if tier=='close':
        obj.hide_render=True
        obj.location=(-1.35,0,0)  # editable next to the inspection lineup
        continue
    row=('far','mid','under','shrub').index(tier)
    obj.location=(i*1.27,row*1.27,0)
bpy.ops.mesh.primitive_plane_add(size=11,location=(1.9,1.9,-.025))
ground=bpy.context.object
floor=bpy.data.materials.new('Background · warm grey')
floor.diffuse_color=(.43,.40,.33,1)
ground.data.materials.append(floor)
cam=bpy.data.cameras.new('Exploded leaf tiers camera')
camera=bpy.data.objects.new(cam.name,cam)
scene.collection.objects.link(camera)
camera.location=(7.5,-8.0,9.5)
camera.rotation_euler=(Vector((1.88,1.89,.22))-camera.location).to_track_quat('-Z','Y').to_euler()
cam.type='ORTHO';cam.ortho_scale=7.45
scene.camera=camera
for name,location,energy in [('Soft key',(-3,-4,7),1300),('Soft rim',(6,2,6),950)]:
    light=bpy.data.lights.new(name,'AREA');light.energy=energy;light.shape='DISK';light.size=5
    ob=bpy.data.objects.new(name,light);scene.collection.objects.link(ob)
    ob.location=location;ob.rotation_euler=(Vector((1.9,1.9,0))-ob.location).to_track_quat('-Z','Y').to_euler()
world=bpy.data.worlds.new('Neutral examination light')
world.use_nodes=True;world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.32
scene.world=world
scene.render.engine='CYCLES';scene.cycles.samples=24
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=960;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.render.filepath=str(out/'gyeongju-forest-leaf-sheet.jpg')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-forest-leaf-lod.blend'),compress=True)
bpy.ops.render.render(write_still=True)
