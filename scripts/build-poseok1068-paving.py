"""Blender source for a bounded, photo-registered paving interpretation."""
import hashlib, json, math, os, random, subprocess, sys
from pathlib import Path
import bpy

fit_path, output = map(Path,sys.argv[sys.argv.index('--')+1:])
fit=json.loads(fit_path.read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
(s0,s1),(t0,t1)=fit['srange'],fit['trange']
(x0,y0),(x1,y1)=fit['datum']
d=math.hypot(x1-x0,y1-y0)
ux,uy=(x1-x0)/d,(y1-y0)/d
rng=random.Random(1068912)

def world(s,t):return x0+ux*s-uy*t,y0+uy*s+ux*t
def vertical(x,y):
    hits=[]
    for a,b,c in fit['hostFaces']:
        dx,dy=b[0]-a[0],b[1]-a[1];ex,ey=c[0]-a[0],c[1]-a[1]
        X,Y=x-a[0],y-a[1];det=dx*ey-dy*ex
        if abs(det)<1e-9:continue
        s,t=(X*ey-Y*ex)/det,(dx*Y-dy*X)/det
        if min(s,t)>=-1e-7 and s+t<=1+1e-7:
            hits.append(a[2]+s*(b[2]-a[2])+t*(c[2]-a[2]))
    if not hits:raise ValueError(f'No matched road surface at {x},{y}')
    return max(hits)

min_offset=float('inf'); max_offset=0.
def p(s,t,r):
    global min_offset,max_offset
    assert s0-1e-7<=s<=s1+1e-7 and t0-1e-7<=t<=t1+1e-7
    x,y=world(s,t)
    min_offset=min(min_offset,r);max_offset=max(max_offset,r)
    return x*.001,y*.001,(vertical(x,y)+r)*.001

def material(name,c,vertex=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
    sh=m.node_tree.nodes.get('Principled BSDF')
    sh.inputs['Base Color'].default_value=(*c,1);sh.inputs['Roughness'].default_value=.92
    if vertex:
        col=m.node_tree.nodes.new('ShaderNodeVertexColor');col.layer_name='StoneTint'
        m.node_tree.links.new(col.outputs['Color'],sh.inputs['Base Color'])
    return m

def batch(name,verts,faces,mat,colors=None):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    if colors:
        ca=me.color_attributes.new(name='StoneTint',type='BYTE_COLOR',domain='POINT')
        for i,c in enumerate(colors):ca.data[i].color=(*c,1)
        me.color_attributes.active_color=ca
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);me.materials.append(mat)
    return ob

def course(name,lo,hi,raise_m,mat):
    v=[p(s0+(s1-s0)*i/180,t,raise_m) for i in range(181) for t in (lo,hi)]
    f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(180)]
    return batch(name,v,f,mat)

course('P1068_Pale_Joint_Bed',t0,t1,.012,material('P1068 worn mineral joints',(.50,.49,.45)))

verts=[];faces=[];colors=[];pieces=0
n=16
rows=[t0]+[t0+(t1-t0)*i/n+rng.uniform(-.034,.034) for i in range(1,n)]+[t1]
for j,(a,b) in enumerate(zip(rows,rows[1:])):
    w=s0+(.145 if j%2 else .30)
    keys=[s0]
    while w<s1-.13:
        keys.append(w)
        w+=rng.uniform(.23,.425)
    keys.append(s1)
    tilt=[0]+[rng.uniform(-.035,.035) for _ in keys[1:-1]]+[0]
    for i,(l,r) in enumerate(zip(keys,keys[1:])):
        inset=rng.uniform(.009,.013)
        cut=(rng.uniform(.012,.025),rng.uniform(.014,.028),rng.uniform(.01,.023),rng.uniform(.013,.027))
        u,v=a+inset,b-inset
        ll,rr=l+inset,r-inset
        lt,rt=l+tilt[i]+inset,r+tilt[i+1]-inset
        c0,c1,c2,c3=cut
        poly=[(ll+c0,u),(rr-c1,u),(rr,u+c1),(rt,v-c2),(rt-c2,v),(lt+c3,v),(lt,v-c3),(ll,u+c0)]
        mid=(sum(a[0] for a in poly)/8,(u+v)/2)
        base=rng.uniform(.100,.156)
        rgb=(base*.95,base,base*1.025)
        offset=rng.uniform(.024,.032)
        ix=len(verts)
        for j2,(setback,h) in enumerate(((0,.008),(0,offset-.006),(.06,offset))):
            verts += [p(s+(mid[0]-s)*setback,t+(mid[1]-t)*setback,h) for s,t in poly]
            factor=(.70,.69,1.)[j2]
            colors += [tuple(c*factor for c in rgb)]*8
        faces.append(tuple(ix+q for q in reversed(range(8))))
        for level in (0,8):
            faces.extend((ix+level+q,ix+level+(q+1)%8,ix+level+(q+1)%8+8,ix+level+q+8) for q in range(8))
        faces.append(tuple(ix+16+q for q in range(8)))
        pieces+=1
batch('P1068_Stone_Relief_Batch',verts,faces,material('P1068 muted slate, tint per block',(.13,.136,.14),True),colors)
# Paint follows the same grade and stays inside the photographed street envelope.
paint=material('P1068 painted edge bands',(.72,.455,.023))
course('P1068_South_Edge_Paint',-1.635,-1.559,.034,paint)
course('P1068_North_Edge_Paint',1.541,1.617,.034,paint)

output.mkdir(exist_ok=True,parents=True)
scene=bpy.context.scene
scene['P1068 source notes']='Local photo interpretation; material method, exact joint layout and sizes are not surveyed.'
bpy.ops.wm.save_as_mainfile(filepath=str(output/'poseok1068-paving.blend'),compress=True)
raw=output/'poseok1068-paving.raw.glb'
bpy.ops.export_scene.gltf(filepath=str(raw),export_format='GLB',export_normals=True,
                          export_animations=False,export_texcoords=False,export_tangents=False)
glb=output/'poseok1068-paving.glb'
pack=output/'poseok1068-paving-pack.json'
subprocess.run([os.environ.get('GLTFPACK',str(Path('node_modules/.bin/gltfpack').resolve())),
                '-i',str(raw),'-o',str(glb),'-cc','-kn','-km','-vp','16','-vn','10','-r',str(pack)],check=True)
pack_stats=json.loads(pack.read_text())['render']
raw.unlink();pack.unlink()
report={'modelSHA256':hashlib.sha256(glb.read_bytes()).hexdigest(),'ownerSHA256':fit['ownerSHA256'],
        'footprintModelMetres':[s1-s0,t1-t0],'pieces':pieces,'drawGroups':pack_stats['drawCount'],'triangles':pack_stats['triangleCount'],'glbBytes':glb.stat().st_size,
        'fitProbes':fit['fitProbes'],'reliefOverHostModelMetres':[min_offset,max_offset]}
(output/'poseok1068-paving-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
