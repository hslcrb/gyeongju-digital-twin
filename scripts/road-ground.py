"""Height queries against the same rendered land meshes as the city viewer."""
import json
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# World X and northing in metres; the viewer uses X/Z in km with inverted north.
CITY=(-850,-330,1120,2390)
GAMPO=(25000,-4000,27375,-1750)

def covers(box,x,y):
    return box[0]<=x<=box[2] and box[1]<=y<=box[3]

def tree(verts,faces):
    return BVHTree.FromPolygons(verts,faces,all_triangles=True)

def from_asset(path, match):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(Path(path).resolve()))
    added=set(bpy.data.objects)-before
    verts=[]; faces=[]
    for o in added:
        if o.type!='MESH' or not match(o.name):continue
        offset=len(verts)
        verts.extend((o.matrix_world@v.co)*1000 for v in o.data.vertices)
        o.data.calc_loop_triangles()
        faces.extend(tuple(offset+i for i in t.vertices) for t in o.data.loop_triangles)
    for o in added:bpy.data.objects.remove(o,do_unlink=True)
    if not faces:raise ValueError(f'No terrain triangles in {path}')
    return tree(verts,faces)

def joins(path):
    for p in json.loads(Path(path).read_text()):
        x0,z0,x1,z1=p['rect']; nx,nz=p['nx'],p['nz']
        v=[(1000*(x0+(x1-x0)*i/nx),-1000*(z0+(z1-z0)*j/nz),1000*p['heights'][j*(nx+1)+i])
           for j in range(nz+1) for i in range(nx+1)]
        f=[]
        for j in range(nz):
            for i in range(nx):
                a=j*(nx+1)+i;b=a+nx+1
                f.extend(((a,b,b+1),(a,b+1,a+1)))
        yield ((1000*x0,-1000*z1,1000*x1,-1000*z0),tree(v,f))

def make_level(assets, join_path, fallback):
    regional=from_asset(assets/'gyeongju.glb',lambda n:'DSM' in n)
    coastal=from_asset(assets/'gampo.glb',lambda n:'DSM' in n)
    urban=from_asset(assets/'city-detail.glb',lambda n:n.startswith('terrain'))
    overrides=list(joins(join_path))
    down=Vector((0,0,-1))
    def level(x,y):
        ray=(x,y,3000)
        for bounds,layer in overrides:
            if covers(bounds,x,y):
                v=layer.ray_cast(ray,down,4000)[0]
                if v is not None:return v.z
        # Coastal terrain has holes at sea; use the common base if no land was hit.
        local=coastal if covers(GAMPO,x,y) else urban if covers(CITY,x,y) else regional
        v=local.ray_cast(ray,down,4000)[0]
        if v is None and local is not regional:v=regional.ray_cast(ray,down,4000)[0]
        return v.z if v is not None else fallback(x,y)
    return level
