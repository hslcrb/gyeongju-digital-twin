"""Export the project administrative map symbols as two editable Blender meshes in city metres."""
import bpy
import gzip,json,math,sys
from pathlib import Path

project=Path(__file__).resolve().parents[1]
terrain=json.loads(gzip.decompress((project/'data/gyeongju-scene.json.gz').read_bytes()))['grid']
doc=json.loads((project/'src/gyeongju-admin-boundaries.json').read_text())
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene['note']='Map-only overlays; neither roads nor legal or offshore surveys.'
annotations=bpy.data.collections.new("Administrative reference · optional map layer")
scene.collection.children.link(annotations)

def h(x,y):
    step=terrain['step'];heights=terrain['heights']
    q=(x-terrain['x'])/step;r=(y-terrain['y'])/step
    i=min(len(heights[0])-2,max(0,int(q)));j=min(len(heights)-2,max(0,int(r)))
    u=max(0,min(1,q-i));v=max(0,min(1,r-j))
    a,b,c,d=heights[j][i],heights[j][i+1],heights[j+1][i],heights[j+1][i+1]
    return 2*max(0,a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v)

def mesh(label,rings,width,lift,color,dashed):
    vertices=[];faces=[]
    def quad(x,y,vx,vy,a,b):
        nx,ny=-vy*width/2,vx*width/2
        pts=[(x+vx*p+nx*s,y+vy*p+ny*s) for p,s in ((a,-1),(b,-1),(b,1),(a,1))]
        i=len(vertices)
        vertices.extend((x1,y1,h(x1,y1)+lift) for x1,y1 in pts)
        faces.append(tuple(range(i,i+4)))
    for ring in rings:
        accumulated=0.
        for (x,y),(X,Y) in zip(ring,ring[1:]):
            L=math.hypot(X-x,Y-y)
            if not L:continue
            ux,uy=(X-x)/L,(Y-y)/L
            at=0.
            while at<L-.0001:
                phase=(at+accumulated)%560.
                on=phase<340 if dashed else True
                width_phase=(340.-phase if on else 560.-phase) if dashed else 120.
                limit=min(L,at+max(.001,min(width_phase,120.)))
                if on and limit-at>.001:quad(x,y,ux,uy,at,limit)
                at=limit
            accumulated+=L
    me=bpy.data.meshes.new(label);me.from_pydata(vertices,[],faces);me.update()
    ob=bpy.data.objects.new(label,me);annotations.objects.link(ob)
    mat=bpy.data.materials.new(label);mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Emission Color'].default_value=(*color,1)
    bs.inputs['Emission Strength'].default_value=.65
    me.materials.append(mat)

mesh('Map · municipal outline and islet',doc['city'],38,10,(.77,.77,1),True)
mesh('Map · administrative 읍면동 boundaries',doc['divisions'],25,8,(.25,.70,.86),False)
dest.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
