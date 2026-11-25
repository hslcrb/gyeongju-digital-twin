"""Blender-backed, source-bound detail scene for Hwangridan and the north downtown blocks."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
import math
import os
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector
if os.environ.get("BLENDER_VENDOR"):
    sys.path.insert(0, os.environ["BLENDER_VENDOR"])
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union, triangulate

# Keep the city origin and 2× relief of the existing regional file.
LIMITS = (-850, -330, 1120, 2390)
WINDOW = box(*LIMITS)
SCALE = .001
ROAD = {"primary": (12.5,"arterial"), "secondary": (10,"arterial"),
        "tertiary": (7,"asphalt"), "residential": (4.5,"asphalt"),
        "living_street": (4.1,"pavers"), "pedestrian": (4.6,"pavers"),
        "service": (3.3,"asphalt"), "unclassified": (4,"asphalt"),
        "footway": (1.7,"walk"), "cycleway": (2.1,"walk"),
        "steps": (1.9,"walk"), "path": (1.4,"walk")}
COLORS = {
    "land": (.30,.37,.24), "asphalt": (.115,.113,.111), "arterial": (.16,.156,.15),
    "walk": (.40,.35,.28), "pavers": (.52,.43,.34), "lawn": (.19,.32,.13),
    "wall": (.37,.33,.29), "cap": (.14,.15,.17), "earth": (.27,.40,.17),
    "roof_dark": (.105,.13,.16), "roof_blue": (.14,.25,.31), "roof_warm": (.34,.20,.15),
    "tile": (.085,.095,.12), "facade_cream": (.65,.56,.42), "facade_ochre": (.45,.32,.21),
    "facade_grey": (.44,.45,.43), "facade_white": (.67,.68,.63),
    "leaf": (.16,.31,.15), "leaf_deep": (.084,.20,.103), "wood": (.26,.17,.091),
}

def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))

def terrain(grid, x, y):
    heights = grid["heights"]
    col = min(len(heights[0])-1.000001,max(0,(x-grid["x"])/grid["step"]))
    row = min(len(heights)-1.000001,max(0,(y-grid["y"])/grid["step"]))
    i,j = int(col),int(row)
    u,v=col-i,row-j
    a,b,c,d=heights[j][i],heights[j][i+1],heights[j+1][i],heights[j+1][i+1]
    return 2*(a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v)

def components(g, kind):
    if g.is_empty:
        return
    if g.geom_type == kind:
        yield g
    else:
        for fragment in getattr(g, "geoms", ()):
            yield from components(fragment,kind)

def finite_number(x, default):
    try: n=float(x)
    except (ValueError,TypeError): return default
    return n if math.isfinite(n) else default

def pts(poly):
    return list(poly.exterior.coords)[:-1]

def floor_triangles(poly):
    for tri in triangulate(poly):
        if poly.covers(tri):
            yield pts(tri)

def soup_face(face, color, category):
    if len(face) < 3:
        return
    mat, packing = (color, category), batches
    verts, faces, index = packing[mat]
    indices = []
    for xyz in face:
        pos = tuple(round(c*SCALE, 8) for c in xyz)
        if pos not in index:
            index[pos] = len(verts)
            verts.append(pos)
        indices.append(index[pos])
    if len(set(indices)) >= 3:
        faces.append(tuple(indices))

def drape(poly, color, category, offset):
    for tri in floor_triangles(poly):
        soup_face([(x,y,terrain(grid,x,y)+offset) for x,y in tri],color,category)

def terrain_mesh():
    for x in range(LIMITS[0],LIMITS[2],30):
        for y in range(LIMITS[1],LIMITS[3],30):
            X,Y=min(x+30,LIMITS[2]),min(y+30,LIMITS[3])
            corners=[(q,r,terrain(grid,q,r)) for q,r in ((x,y),(X,y),(X,Y),(x,Y))]
            soup_face([corners[i] for i in (0,1,2)],"land","terrain")
            soup_face([corners[i] for i in (0,2,3)],"land","terrain")

def dense_line(line):
    for a,b in zip(line.coords,list(line.coords)[1:]):
        n=max(1,math.ceil(math.dist(a,b)/10))
        for j in range(n):
            yield tuple(x+(y-x)*j/n for x,y in zip(a,b))
    yield line.coords[-1]

def curb_route(geometry, width, material):
    for l in components(geometry,"LineString"):
        points=list(dense_line(l))
        for ind,(a,b) in enumerate(zip(points,points[1:])):
            length=math.dist(a,b)
            if length < .01: continue
            nx,ny=-(b[1]-a[1])/length,(b[0]-a[0])/length
            corners=[(p[0]+nx*width*d*.5,p[1]+ny*width*d*.5) for p,d in
                     ((a,-1),(b,-1),(b,1),(a,1))]
            lift={"walk":.20,"asphalt":.23,"arterial":.26,"pavers":.29}[material]
            soup_face([(x,y,terrain(grid,x,y)+lift) for x,y in corners],material,"streets")
            # Small fan join, instead of a hole between angled road quads.
            if ind:
                prev=points[ind-1]
                prev_len=math.dist(prev,a)
                if prev_len < .01: continue
                cosine=((a[0]-prev[0])*(b[0]-a[0])+(a[1]-prev[1])*(b[1]-a[1]))/(prev_len*length)
                if cosine > .996: continue
                c=(a[0],a[1],terrain(grid,*a)+lift)
                ring=[(a[0]+math.cos(i*math.tau/8)*width*.5,
                       a[1]+math.sin(i*math.tau/8)*width*.5) for i in range(8)]
                for k in range(8):
                    v,w=ring[k],ring[(k+1)%8]
                    soup_face([c,(*v,terrain(grid,*v)+lift),(*w,terrain(grid,*w)+lift)], material,"street-joints")

def wall(geometry):
    for l in components(geometry,"LineString"):
        line=list(dense_line(l))
        for a,b in zip(line,line[1:]):
            length=math.dist(a,b)
            if length<.01: continue
            nx,ny=-(b[1]-a[1])/length,(b[0]-a[0])/length
            pts2=[(p[0]+nx*d*.25,p[1]+ny*d*.25) for p,d in ((a,-1),(b,-1),(b,1),(a,1))]
            low=[(*p,terrain(grid,*p)-.15) for p in pts2]
            top=[(x,y,z+1.75) for x,y,z in low]
            for i in range(4):
                j=(i+1)%4
                soup_face([low[i],low[j],top[j],top[i]],"wall","mapped-walls")
            soup_face(top,"cap","mapped-walls")

def add_house(poly,tags,ident):
    center=poly.centroid
    z=terrain(grid,center.x,center.y)
    rng=random.Random(ident)
    traditional = (-275<center.x<100 and 70<center.y<980 and poly.area<235
                   and tags.get("building:levels") in (None,"1") and tags["building"] in {"yes","house","retail"})
    pres=tags.get("roof:shape") in {"gabled","hipped"}
    levels=min(14,max(1,finite_number(tags.get("building:levels"),1 if traditional or poly.area<160 else 2)))
    top=z+levels*3.0
    material=rng.choice(["facade_cream","facade_ochre","facade_grey","facade_white"])
    roof=rng.choice(["roof_dark","roof_blue","roof_warm"])
    perimeter=pts(poly)
    for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]):
        az=min(z,terrain(grid,*a))-.32
        bz=min(z,terrain(grid,*b))-.32
        soup_face([(*a,az),(*b,bz),(*b,top),(*a,top)],material,"building-facades")
    bounds=poly.minimum_rotated_rectangle
    if (traditional or pres) and poly.area/bounds.area>.90 and len(perimeter)<=9:
        r=pts(bounds)
        if math.dist(r[0],r[1]) < math.dist(r[1],r[2]):
            r=r[1:]+r[:1]
        eaves=[(q+(q-center.x)*.045,w+(w-center.y)*.045) for q,w in r]
        a,b,c,d=eaves
        t0=tuple((x+y)*.5 for x,y in zip(a,d))
        t1=tuple((x+y)*.5 for x,y in zip(b,c))
        inset=.19 if traditional or tags.get("roof:shape")=="hipped" else .02
        u=tuple(x+(y-x)*inset for x,y in zip(t0,t1))
        v=tuple(x+(y-x)*inset for x,y in zip(t1,t0))
        rise=min(3.1,math.dist(a,d)*.28)
        def low(p): return (*p,top)
        def high(p): return (*p,top+rise)
        color="tile" if traditional else roof
        for face in ([low(a),low(b),high(v),high(u)],
                     [low(c),low(d),high(u),high(v)],
                     [low(d),low(a),high(u)],[low(b),low(c),high(v)]):
            soup_face(face,color,"mapped-or-inferred-pitch")
        counts["pitch"]+=1
    else:
        for tri in floor_triangles(poly):
            soup_face([(*p,top) for p in tri],roof,"flat-roofs")

def ring(x,y,z,rx,ry,n=8):
    return [(x+rx*math.cos(j*math.tau/n),y+ry*math.sin(j*math.tau/n),z) for j in range(n)]

def skin(lower,upper,material,category):
    for i in range(len(lower)):
        j=(i+1)%len(lower)
        soup_face([lower[i],lower[j],upper[j],upper[i]],material,category)

def tree(x,y,ident):
    rng=random.Random(ident)
    z=terrain(grid,x,y)
    h=rng.uniform(4,9)
    trunk=h*.035
    skin(ring(x,y,z,trunk,trunk,6),ring(x,y,z+h*.68,trunk*.63,trunk*.63,6),"wood","mapped-trees")
    radii=[(.57,.26),(.74,.40),(.92,.30),(1.06,.05)]
    levels=[ring(x,y,z+h*a,h*b,h*b*.84,7) for a,b in radii]
    for i,(a,b) in enumerate(zip(levels,levels[1:])):
        skin(a,b,"leaf" if i else "leaf_deep","mapped-trees")
    soup_face(levels[-1],"leaf","mapped-trees")

def mound(poly):
    # Footprint-derived relief only; no claim about survey height or buried structures.
    center=poly.centroid
    area=poly.area
    base=terrain(grid,center.x,center.y)
    rim=pts(poly.simplify(1.0,preserve_topology=True))
    rise=min(12,math.sqrt(area)*.24)
    levels=[]
    for radius,delta in ((1,0),(.82,.48),(.58,.81),(.29,.97),(.06,1)):
        levels.append([(center.x+(x-center.x)*radius,center.y+(y-center.y)*radius,
                        (terrain(grid,x,y) if radius==1 else base)+rise*delta+.15) for x,y in rim])
    for a,b in zip(levels,levels[1:]): skin(a,b,"earth","mapped-tomb-relief")
    soup_face(levels[-1],"earth","mapped-tomb-relief")

def populate(d):
    terrain_mesh()
    for ident, coords, tags in d["ways"]:
        if len(coords)>=4 and coords[0]==coords[-1]:
            raw=Polygon(coords)
            polys=list(components((raw if raw.is_valid else raw.buffer(0)).intersection(WINDOW),"Polygon"))
            for poly in polys:
                if tags.get("building") not in (None,"no") and poly.area>8:
                    add_house(poly,tags,ident);counts["buildings"]+=1
                elif tags.get("historic")=="tomb" and poly.area>35:
                    mound(poly);counts["tomb_footprints"]+=1
                elif tags.get("leisure") in {"park","garden","pitch"} or tags.get("landuse") in {"grass","meadow","forest"}:
                    # Retain green coloration without lying to the camera about a surveyed edge mesh.
                    for ox in range(int(poly.bounds[0]),int(poly.bounds[2])+1,22):
                        for oy in range(int(poly.bounds[1]),int(poly.bounds[3])+1,22):
                            for p in components(poly.intersection(box(ox,oy,ox+22,oy+22)),"Polygon"):
                                drape(p,"lawn","mapped-green",.10)
                    counts["greens"]+=1
        if tags.get("highway") in ROAD and tags.get("bridge") not in {"yes","viaduct"} and tags.get("tunnel") not in {"yes","building_passage"}:
            kind=tags["highway"]
            w,m=ROAD[kind]
            w=min(24,max(1,finite_number(tags.get("width"),w)))
            l=LineString(coords).intersection(WINDOW)
            if not l.is_empty:
                curb_route(l,w,m);counts["road_ways"]+=1
        if tags.get("barrier") in {"wall","retaining_wall","city_wall"}:
            l=LineString(coords).intersection(WINDOW)
            if not l.is_empty: wall(l);counts["mapped_walls"]+=1
    for i,(x,y),tags in d["points"]:
        if tags.get("natural")=="tree" and WINDOW.covers(Point(x,y)):
            tree(x,y,i);counts["mapped_trees"]+=1

def output(out,render):
    scene=bpy.context.scene
    root=bpy.data.collections.new("경주 역사 도심 확대 · OSM 기반")
    scene.collection.children.link(root)
    mats={}
    for name,c in COLORS.items():
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        mat.diffuse_color=(*c,1)
        b=mat.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value=(*c,1)
        b.inputs["Roughness"].default_value=.85
        mats[name]=mat
    for (color,category),(v,f,_) in sorted(batches.items()):
        title=f"{category}/{color}"
        mesh=bpy.data.meshes.new(title);mesh.from_pydata(v,[],f);mesh.update()
        ob=bpy.data.objects.new(title,mesh);root.objects.link(ob);ob.data.materials.append(mats[color])
    scene.world.color=(.4,.4,.4)
    def camera(name,target,offset,lens):
        ca=bpy.data.cameras.new(name); ca.lens=lens; ca.clip_start=.00065;ca.clip_end=30
        ob=bpy.data.objects.new(name,ca);scene.collection.objects.link(ob)
        p=Vector((target[0],target[1],terrain(grid,*target)))*SCALE
        ob.location=p+Vector(offset);ob.rotation_euler=(p-ob.location).to_track_quat('-Z','Y').to_euler()
        return ob
    cam1=camera("황리단길",(-122,455),(.44,-.67,.53),38)
    cam2=camera("북쪽 도심",(105,1460),(.68,-.92,.71),41)
    scene.camera=cam1
    light=bpy.data.lights.new("가을 오후","SUN");light.energy=2.2;light.angle=.15
    sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=(.44,-.57,.23)
    scene.render.resolution_x=1200;scene.render.resolution_y=760;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="JPEG";scene.render.image_settings.quality=88
    scene.render.engine="CYCLES";scene.cycles.samples=24;scene.cycles.use_denoising=False
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"city-detail.blend"),compress=True)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in root.objects: ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/"city-detail.glb"),use_selection=True,
                              export_format="GLB",export_yup=True,export_cameras=False,export_lights=False)
    if render:
        for name,cam in (("hwangridan-nightfall",cam1),("gyeongju-north-blocks",cam2)):
            scene.camera=cam
            scene.render.filepath=str(out/(name+".jpg"))
            bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("base",type=Path)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--render",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    target=args.output.resolve();target.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    grid=read(args.base)["grid"]
    counts=Counter()
    batches=defaultdict(lambda:([],[],{}))
    populate(read(args.source))
    output(target,args.render)
    (target/"city-metrics.json").write_text(json.dumps({"bounds":LIMITS,**counts,"mesh_batches":len(batches),
        "faces":sum(len(v[1]) for v in batches.values())},indent=2)+"\n")
