"""Reconstructed Woljeonggyo exterior: metric Blender source, city GLB in km."""
import argparse
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("output", type=Path)
p.add_argument("--render", action="store_true")
opt = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
out = opt.output.resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = random.Random(760)
palette = {
    "granite": ((.48, .43, .35), .91), "granite-light": ((.58, .51, .41), .93),
    "granite-dark": ((.38, .34, .29), .91), "stone-joint": ((.27, .25, .21), .96),
    "wood": ((.23, .085, .040), .72), "red": ((.40, .085, .046), .65),
    "deep-red": ((.235, .049, .028), .69), "green": ((.105, .235, .185), .72),
    "jade": ((.168, .307, .248), .7), "paint-cream": ((.62, .46, .24), .79),
    "plaster": ((.72, .63, .49), .9), "tile": ((.055, .063, .074), .82),
    "tile-warm": ((.073, .073, .078), .84), "tile-edge": ((.104, .114, .122), .82),
    "gray": ((.278, .279, .266), .87), "grass": ((.165, .225, .078), .95),
    "grass-light": ((.224, .287, .093), .94), "water": ((.204, .313, .273), .20),
    "nameboard": ((.063, .047, .03), .83), "gold": ((.75, .56, .29), .64),
}
materials, meshdata = {}, {}
for n, (c, rough) in palette.items():
    m = bpy.data.materials.new(n)
    m.diffuse_color = (*c, 1)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = rough
    if n == "water":
        b.inputs["IOR"].default_value = 1.333
    materials[n] = m

def face(g, mat, coords):
    v, f = meshdata.setdefault((g, mat), ([], []))
    f.append(tuple(range(len(v), len(v) + len(coords))))
    v.extend(coords)

def box(g, mat, x, y, z, w, d, h):
    v = [(x + w*a, y + d*b, z + h*c) for a,b,c in
         [(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),
          (-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)]]
    for f in [(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]:
        face(g, mat, [v[i] for i in f])

def rod(g, mat, a, b, r, n=8, r1=None):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.cross(Vector((1,0,0)))
    if u.length < .01:
        u = axis.cross(Vector((0,1,0)))
    u.normalize()
    v = axis.cross(u)
    rs = [r, r if r1 is None else r1]
    rings = [[Vector(pt) + rs[k]*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n))
              for j in range(n)] for k,pt in enumerate((a,b))]
    lo,hi = rings
    for i in range(n):
        j=(i+1)%n
        face(g, mat,[lo[i],lo[j],hi[j],hi[i]])
    face(g, mat,list(reversed(lo)));face(g, mat,hi)

def stone_pier(y, number):
    g = f"01 Stone pier {number} | masonry and cutwaters"
    # Lens ends face the flow; the central portion is a rectangular masonry core.
    def outline(a,b):
        return [(-a,0),(-a*.62,-b),(.57*a,-b),(a,0),(.57*a,b),(-a*.62,b)]
    for k in range(10):
        z = -5.20 + k*.49
        a, b = 4.30-k*.103, 1.92-k*.030
        poly = outline(a,b)
        box(g,"stone-joint",0,y,z+.23,a*1.13,b*1.85,.49)
        for i,(q,r) in enumerate(zip(poly,poly[1:]+poly[:1])):
            steps=max(2,int(math.dist(q,r)/.68))
            for j in range(steps):
                u=j/steps+.004;v=(j+1)/steps-.004
                x0=q[0]+(r[0]-q[0])*u; x1=q[0]+(r[0]-q[0])*v
                y0=q[1]+(r[1]-q[1])*u+y; y1=q[1]+(r[1]-q[1])*v+y
                rise=.47-rng.uniform(0,.019)
                mat=rng.choice(["granite","granite","granite-light","granite-dark"])
                face(g,mat,[(x0,y0,z),(x1,y1,z),(x1,y1,z+rise),(x0,y0,z+rise)])
                face(g,"stone-joint",[(x0,y0,z+rise),(x1,y1,z+rise),(x1,y1,z+.491),(x0,y0,z+.491)])
        if k == 9:
            face(g,"granite-dark",[(x,y+dy,z+.485) for x,dy in poly])
    for k in range(4):
        box(g,"deep-red" if k%2 else "wood",0,y,-.19+k*.19,7.05+k*.52,2.98+k*.58,.19)

def sweep(g, mat, pts, radius, sides=6):
    rings=[]
    for i,point in enumerate(pts):
        tangent=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
        u=tangent.cross(Vector((0,0,1))).normalized()
        v=tangent.cross(u).normalized(); p=Vector(point)
        rings.append([p+radius*(u*math.cos(j*math.tau/sides)+v*math.sin(j*math.tau/sides)) for j in range(sides)])
    for lo,hi in zip(rings,rings[1:]):
        for j in range(sides):
            k=(j+1)%sides
            face(g,mat,[lo[j],lo[k],hi[k],hi[j]])

def roof(g,x,y,z,length,width,rise,turn=.32,hip=0):
    """Local u runs along ridge; v is signed slope. Half-hipped slopes close at the ends."""
    a,b=length/2,width/2
    def pt(u,v):
        center_end = abs(u/a)**7
        shorten = hip*(1-abs(v))*max(0,(abs(u)/a-.64)/.36)
        return (x+v*b,y+u-math.copysign(shorten,u),z+rise*(1-abs(v))**1.72+turn*center_end)
    n=math.ceil(length/.29)
    us=[length*(i/n-.5) for i in range(n+1)]
    vs=[i/6 for i in range(-6,7)]
    for i,(u,v) in enumerate(zip(us,us[1:])):
        for s,t in zip(vs,vs[1:]):
            face(g,"tile" if i%4 else "tile-warm",[pt(u,t),pt(v,t),pt(v,s),pt(u,s)])
        sweep(g,"tile-edge" if i%5==0 else "tile",
              [(X,Y,Z+.042) for X,Y,Z in [pt(u,t) for t in vs]],.067,5)
        for sign in (-1,1):
            e=pt(u,sign);q=pt(u,sign*.86)
            rod(g,"tile-edge",(e[0]-.044,e[1],e[2]+.034),(e[0]+.046,e[1],e[2]+.034),.080,8)
            if i%2==0:
                rod(g,"jade",(q[0],q[1],q[2]-.13),(e[0],e[1],e[2]-.16),.086,7)
    for t,r,mat,dz in [(0,.139,"tile-edge",.097),(-1,.098,"green",-.19),(1,.098,"green",-.19)]:
        sweep(g,mat,[(X,Y,Z+dz) for X,Y,Z in [pt(u,t) for u in us[::3]+[us[-1]+.0001]]],r,8)
    for u in (-a,a):
        for s,t in zip(vs,vs[1:]):
            P,Q=pt(u,s),pt(u,t)
            rod(g,"tile-edge",P,Q,.10,8)
            face(g,"deep-red",[(P[0],y+u*.92,z-.11),(Q[0],y+u*.92,z-.11),
                               (Q[0],Q[1],Q[2]-.04),(P[0],P[1],P[2]-.04)])
    return pt

DECK=0.78
SPAN=66.15
for n, y in enumerate((-24.,-8.,8.,24.),1):
    stone_pier(y,n)

g="02 Covered timber crossing | open bays, deck and dancheong"
box(g,"wood",0,0,.31,9,SPAN,1.0)
for x in (-4.58,4.58):
    box(g,"deep-red",x,0,.18,.32,SPAN,.41)
    box(g,"green",x,0,.70,.22,SPAN,.23)
for i in range(132):
    box(g,"wood" if i%4 else "red",0,(i-65.5)*.5,.800,8.7,.496,.062)
for s in (-1,1):
    x=s*4.32
    for i in range(23):
        y=-32.1+i*2.919
        rod(g,"red",(x,y,.86),(x,y,4.48),.225,12,.203)
        box(g,"deep-red",x,y,4.13,.61,.43,.27)
        for t in range(3):
            box(g,"green" if t%2==0 else "jade", x+s*t*.14,y,4.32+t*.18,.73+t*.25,.55+t*.17,.164)
        for a in (-.38,.38):
            box(g,"paint-cream",x+s*.25,y+a,4.70,.155,.21,.096)
    for z,mat in [(1.33,"deep-red"),(1.47,"red"),(4.22,"deep-red"),(4.68,"jade")]:
        box(g,mat,x,0,z,.23,SPAN,.18)
    for i in range(69):
        box(g,"red",x,(i-34)*.95,1.08,.16,.094,.45)
roof("03 Corridor tile roof and exposed rafters",0,0,5.00,67.1,11.30,2.68,.25,1.0)

for end in (-1,1):
    y=end*(SPAN/2+4.35)
    base=f"04 {'North' if end>0 else 'South'} gatehouse | stone platform and five-bay pavilion"
    # Stone abutments flank the through axis; the visitor opening is not a solid box.
    for s in (-1,1):
        for k in range(8):
            z=-4.08+k*.57
            for i in range(8):
                x=s*(2.27+(i+.48)*(6.58/8))
                for dy in (-4.58,4.58):
                    box(base,rng.choice(("granite","granite-light","granite-dark")),x,y+dy,z,.807,.26,.553)
        box(base,"granite-dark",s*5.56,y,-1.78,6.57,8.99,4.78)
        box(base,"granite-light",s*5.54,y,.59,6.71,9.84,.34)
    box(base,"stone-joint",0,y,.35,4.55,9.6,.71)
    box(base,"wood",0,y,.76,4.55,9.6,.13)
    for iy in range(4):
        yy=y-4.8+iy*3.2
        for ix in range(6):
            x=-8.85+ix*3.54
            if abs(x)<2 and iy not in (0,3): continue
            rod(base,"red",(x,yy,.81),(x,yy,6.22),.29,14,.265)
            box(base,"gray",x,yy,.88,.68,.68,.19)
        for x in (-7.08,-3.54,3.54,7.08):
            if iy in (0,3):
                box(base,"plaster",x,yy,3.26,3.09,.21,4.22)
                box(base,"deep-red",x,yy,1.10,3.11,.28,.28)
    for x in (-8.66,8.66):
        for yy in (y-3.2,y,y+3.2):
            box(base,"plaster",x,yy,3.28,.23,2.66,4.16)
    box(base,"green",0,y,6.18,17.97,9.87,.63)
    box(base,"deep-red",0,y,6.58,17.53,9.21,.33)
    for yy in (y-4.9,y+4.9):
        for i in range(19):
            x=(i-9)*.92
            box(base,"green",x,yy,6.02,.50,.38,.33)
            box(base,"jade",x,yy,6.35,.64,.55,.28)
            box(base,"paint-cream",x,yy,6.36,.27,.58,.085)
    # Smaller upper floor over the lower hip roof. Local roof function uses a N–S ridge;
    # transpose generated gatehouse geometry so both gatehouse ridges run E–W.
    for yy in (y-3.14,y+3.14):
        box(base,"deep-red",0,yy,8.80,13.28,.20,2.70)
        for i in range(11):
            x=(i-5)*1.11
            box(base,"red",x,yy,8.91,.98,.28,1.93)
            for j in (-.34,-.17,0,.17,.34):
                box(base,"deep-red",x+j,yy-.14,8.98,.052,.048,1.72)
        box(base,"green",0,yy,10.18,13.62,.31,.37)
    for x in (-6.60,6.60):
        box(base,"deep-red",x,y,8.85,.22,6.2,2.71)
    # Transpose about the gate center. Winding is preserved by the accompanying sign flip.
    for tier,L,W,Z,rise in ((1,20.05,12.25,6.94,3.11),(2,17.73,10.62,10.55,4.83)):
        sect=f"05 {end:+d} Roof tier {tier} | hipped eaves and tiles"
        roof(sect,0,0,Z,L,W,rise,.29,2.35 if tier==1 else 1.76)
        for key,(vs,fs) in meshdata.items():
            if key[0]==sect:
                vs[:]=[(b,y-a,c) for a,b,c in vs]
    # Keep the axial portal visually open, like the photographed gate bays.
    for yy in (y-4.90,y+4.90):
        box(base,"green",0,yy,5.70,4.79,.38,.36)
        box(base,"nameboard",0,yy,5.67,2.65,.43,.69)
        box(base,"gold",0,yy-.024,5.36,2.53,.421,.045)

ground="06 Exterior context | river water, stone banks, and paths"
# Deliberately limited local surround, excluded from monument dimension assertions.
face(ground,"water",[(-38,-33,-4.65),(38,-33,-4.65),(38,33,-4.65),(-38,33,-4.65)])
for s in (-1,1):
    for i in range(6):
        y=s*(33.2+i*1.50)
        z=-4.50+i*.70
        box(ground,"stone-joint",0,y,z,75,1.66,.67)
        for j in range(44):
            x=(j-21.5)*1.69
            box(ground,rng.choice(("granite","granite-dark","granite-light")),x,y,z+.27,1.66,1.63,.14)
    box(ground,"grass",0,s*50.1,-.49,76,17.4,.51)
    box(ground,"gray",0,s*48.8,-.194,76,2.1,.061)

for (g,mat),(verts,faces) in meshdata.items():
    name=g+" | "+mat
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob);me.materials.append(materials[mat])
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=.00006);bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT");ob.select_set(False)

scene.world=bpy.data.worlds.new("Namcheon daylight")
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value=(.56,.70,.93,1);bg.inputs["Strength"].default_value=.65
bpy.ops.object.light_add(type="SUN")
sun=bpy.context.object;sun.rotation_euler=(math.radians(29),math.radians(-34),math.radians(-24));sun.data.energy=2.4;sun.data.angle=.11
bpy.ops.object.camera_add()
cam=bpy.context.object;scene.camera=cam;cam.location=(-101,-35,20)
cam.rotation_euler=(Vector((0,0,3.3))-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.lens=40
scene.render.engine="CYCLES";scene.cycles.samples=30;scene.cycles.use_denoising=False
scene.view_settings.view_transform="AgX"
scene.render.resolution_x=1340;scene.render.resolution_y=760
scene.render.image_settings.file_format="JPEG";scene.render.image_settings.quality=90
scene["source"]="Gyeongju city restoration dimensions, KHS, and public contemporary photographs"
scene["limits"]="Architectural exterior, approximate paint and local riverbank; not a conservation survey or interior"
bpy.ops.wm.save_as_mainfile(filepath=str(out/"woljeonggyo.blend"),compress=True)
if opt.render:
    scene.render.filepath=str(out/"woljeonggyo-exterior.jpg")
    bpy.ops.render.render(write_still=True)
# OSM way 712570832 is almost N–S. Parent place marker + 2× relief, km units on web.
world=Matrix.Translation((.6429,-.3047,.0968)) @ Matrix.Rotation(math.radians(.47),4,"Z") @ Matrix.Scale(.001,4)
bpy.ops.object.select_all(action="DESELECT")
for ob in scene.objects:
    if ob.type=="MESH":
        ob.matrix_world = world @ ob.matrix_world
        ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/"woljeonggyo-raw.glb"), export_format="GLB", use_selection=True)
