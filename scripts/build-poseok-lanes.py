"""Author terrain-fitted physical road paint at the Poseok–Cheomseong junction."""
import argparse, gzip, json, math, runpy, sys
from pathlib import Path
import bpy
from mathutils import Vector

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--survey',type=Path,required=True)
p.add_argument('--base',type=Path,required=True,help='Editable road-network-central.glb')
p.add_argument('--out',type=Path,required=True)
p.add_argument('--metrics',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
helper=runpy.run_path(str(Path(__file__).with_name('road-ground.py')))
profiles=runpy.run_path(str(Path(__file__).with_name('road-detail.py')))
bpy.ops.wm.read_factory_settings(use_empty=True)
bvh=helper['from_asset'](a.base,lambda n:n.startswith('Surface_Public_Asphalt'))
rows=json.loads(gzip.decompress(a.survey.read_bytes()))
anchor=436597965
anchor_xy=next(xy for n,xy,t in rows['signalNodes'] if n==anchor and t.get('highway')=='traffic_signals')
anchor_surface=bvh.ray_cast(Vector((*anchor_xy,950)),Vector((0,0,-1)),1200)[0]
if anchor_surface is None: raise ValueError('no rendered asphalt under the junction center')
collection=bpy.data.collections.new('Poseok and Cheomseong · inferred physical paint')
bpy.context.scene.collection.children.link(collection)
colors={'EdgeWhite':(.83,.837,.755),'CenterYellow':(.91,.53,.075),'StopWhite':(.94,.939,.87)}
metrics={'license':rows['license'],'source':rows['source'],'surveySha256':rows['rawSha256'],'osmJunctionNode':anchor,'asphaltCenterM':[*anchor_xy,round(anchor_surface.z,3)],
         'inference':'The surveyed tags constrain road, asphalt, traffic signal, listed lane count and direction only. All paint geometry is an approximation.','meshClearanceM':[.015,.025],'arms':[]}

def material(k):
    material=bpy.data.materials.get(k) or bpy.data.materials.new(k)
    material.diffuse_color=(*colors[k],1)
    material.use_nodes=True
    material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=material.diffuse_color
    material.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.86
    return material

def course(record):
    way,t,nodes,xy=record
    assert t['surface']=='asphalt' and anchor in (nodes[0],nodes[-1])
    reverse=nodes[-1]==anchor
    pts=xy[::-1] if reverse else xy
    ms=profiles['members'](pts)
    w,_=profiles['road_params'](t)
    normal=lambda s:profiles['at'](pts,ms,s)
    lower={'EdgeWhite':[], 'CenterYellow':[], 'StopWhite':[]}
    down=Vector((0,0,-1))
    def mesh_strip(color,start,end,offset,width):
        coords=[]
        pieces=max(1, math.ceil((end-start)/.50))
        for step in range(pieces+1):
            x,y,tx,ty=normal(start+(end-start)*step/pieces)
            divisions=max(1,math.ceil(width/.30))
            for j in range(divisions+1):
                d=offset-width/2+width*j/divisions
                px,py=x-ty*d,y+tx*d
                hit=bvh.ray_cast(Vector((px,py,950)),down,1200)[0]
                if hit is None: raise ValueError(f'{way} marking falls beyond asphalt at {(px,py)}')
                coords.append((px,py,hit.z))
        lower[color].append((coords,pieces,divisions+1))
    for sign in (-1,1):
        # Keep paint inboard of the seam and any separate curb mesh.
        mesh_strip('EdgeWhite',8.2,60,sign*(w/2-.64),.145)
    oneway=t.get('oneway')=='yes'
    if not oneway:
        mesh_strip('CenterYellow',8.5,60,0,.16)
    # Approach sides follow right-hand traffic; north is mapped one-way toward junction.
    if not oneway or reverse:
        mesh_strip('StopWhite',7.4,7.75,0 if oneway else w/4,w-.94 if oneway else w/2-.81)
    for color,strips in lower.items():
        if not strips:continue
        verts=[];faces=[]
        for grid,n,k in strips:
            off=len(verts)
            span=len(grid)
            verts.extend((.001*x,.001*y,.001*(z+lift)) for lift in (.015,.025) for x,y,z in grid)
            for i in range(n):
                for j in range(k-1):
                    b=off+i*k+j
                    face=(b,b+k,b+k+1,b+1)
                    faces.append(tuple(reversed(face)))
                    faces.append(tuple(v+span for v in face))
            border=[off+j for j in range(k)]+[off+i*k+k-1 for i in range(1,n+1)]+[off+n*k+j for j in range(k-2,-1,-1)]+[off+i*k for i in range(n-1,0,-1)]
            for u,v in zip(border,border[1:]+border[:1]):
                faces.append((v,u,u+span,v+span))
        name=f'Inferred paint · {way} · {color}'
        m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();m.materials.append(material(color))
        o=bpy.data.objects.new(name,m);collection.objects.link(o)
        o['osm_way']=way
        o['marking']='inferred'
    metrics['arms'].append({'osmWay':way,'name':t['name'],'tags':t,'widthModelM':w,
                            'towardJunctionIfOneway':reverse if oneway else None,
                            'prisms':{k:len(v) for k,v in lower.items()},'fitSamples':sum(len(g) for vv in lower.values() for g,*_ in vv)})
for way in (202234976,1000945164,1435101778,1472938463):
    course(next(r for r in rows['ways'] if r[0]==way))
bpy.ops.export_scene.gltf(filepath=str(a.out.resolve()),export_format='GLB',export_extras=True)
a.metrics.write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
