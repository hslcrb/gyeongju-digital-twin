"""Generate a short photo-informed western sidewalk bay on original Poseok-ro asphalt."""
import hashlib,json,math,os,random,subprocess,sys
from pathlib import Path
import bpy
fit_path,out=map(Path,sys.argv[sys.argv.index('--')+1:])
fit=json.loads(fit_path.read_text())
stem='poseok-main-sidewalk'
bpy.ops.wm.read_factory_settings(use_empty=True)
(s0,s1),(t0,t1)=fit['srange'],fit['trange']
(x0,y0),(x1,y1)=fit['datum']
n=math.hypot(x1-x0,y1-y0);ux,uy=(x1-x0)/n,(y1-y0)/n
rng=random.Random(108910)
def p(s,t,dz):
    x,y=x0+ux*s+uy*t,y0+uy*s-ux*t
    zs=[]
    for a,b,c in fit['hostFaces']:
        dx,dy,ex,ey=b[0]-a[0],b[1]-a[1],c[0]-a[0],c[1]-a[1]
        X,Y=x-a[0],y-a[1];det=dx*ey-dy*ex
        if abs(det)<1e-9:continue
        q,r=(X*ey-Y*ex)/det,(dx*Y-dy*X)/det
        if q>=-1e-7 and r>=-1e-7 and q+r<=1+1e-7:zs.append(a[2]+q*(b[2]-a[2])+r*(c[2]-a[2]))
    if not zs:raise ValueError((s,t,x,y))
    return x*.001,y*.001,(max(zs)+dz)*.001

def mat(name,c,vertex=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.95
    if vertex:
        node=m.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='PavingTint'
        m.node_tree.links.new(node.outputs['Color'],bs.inputs['Base Color'])
    return m
def mesh(name,v,f,m,cols=None):
    g=bpy.data.meshes.new(name);g.from_pydata(v,[],[tuple(reversed(a)) for a in f]);g.update();g.materials.append(m)
    if cols:
        a=g.color_attributes.new(name='PavingTint',type='BYTE_COLOR',domain='POINT')
        for q,c in zip(a.data,cols):q.color=(*c,1)
        g.color_attributes.active_color=a
    o=bpy.data.objects.new(name,g);bpy.context.scene.collection.objects.link(o)

def layer(name,lo,hi,high,base,m):
    v=[];f=[]
    for i in range(111):
        s=s0+i*.1
        v += [p(s,lo,base),p(s,hi,base),p(s,lo,high),p(s,hi,high)]
    for k in range(0,440,4):
        f.extend(((k+2,k+6,k+7,k+3),(k,k+4,k+6,k+2),(k+1,k+3,k+7,k+5),(k,k+1,k+5,k+4)))
    f += [(0,2,3,1),(440,441,443,442)]
    mesh(name,v,f,m)
edge=-2.49;curb=-2.30
layer('Surface_Public_Poseok_Sidewalk_Support',t0,edge,.105,.005,mat('dark joint bed',(.075,.063,.056)))
layer('Poseok_Granite_Gutter',curb,t1,.024,.006,mat('granite channel slab',(.25,.25,.24)))
def block(v,f,c,s,e,a,b,low,high,bevel,tint):
    i=len(v)
    for inset,d in ((0.,low),(0.,high-bevel),(bevel,high)):
        v.extend(p(q,r,d) for q,r in ((s+inset,a+inset),(e-inset,a+inset),(e-inset,b-inset),(s+inset,b-inset)))
        c.extend([tint]*4)
    f.extend(((i+3,i+2,i+1,i),(i+8,i+9,i+10,i+11)))
    for k in (0,4):
        for j in range(4):
            h=(j+1)%4;f.append((i+k+j,i+k+h,i+k+h+4,i+k+j+4))

tiles=0;v,f,c=[],[],[]
rows=16
for r in range(rows):
    a=t0+(edge-t0)*r/rows
    b=t0+(edge-t0)*(r+1)/rows
    joints=[s0]+[s0+(k+(.5 if r%2 else 0))*.236 for k in range(1,47) if s0+.084<s0+(k+(.5 if r%2 else 0))*.236<s1-.08]+[s1]
    for s,e in zip(joints,joints[1:]):
        k=rng.uniform(.9,1.15);tone=tuple(a*k for a in (.155,.129,.110))
        block(v,f,c,s+.0035,e-.0035,a+.0035,b-.0035,.099,.121,rng.uniform(.0025,.0038),tone)
        tiles+=1
mesh('Poseok_Running_Bond_Paver_Batch',v,f,mat('warm grey rectangular pavers',(.155,.129,.110),True),c)
v,f,c=[],[],[]
for k in range(18):
    l=s0+(s1-s0)*k/18;r=s0+(s1-s0)*(k+1)/18; tone=rng.uniform(.35,.43)
    block(v,f,c,l+.005,r-.005,edge,curb,.015,.129,.009,(tone,tone*.99,tone*.94))
mesh('Poseok_Granite_Kerb_Units',v,f,mat('worn light granite',(.40,.40,.37),True),c)

out.mkdir(exist_ok=True,parents=True); bpy.context.scene['Source']='2026 field photo, bounded approximation; no textures or asphalt repaint.'
bpy.ops.wm.save_as_mainfile(filepath=str(out/(stem+'.blend')),compress=True)
raw=out/(stem+'.raw.glb'); glb=out/(stem+'.glb'); stats=out/(stem+'-pack.json')
bpy.ops.export_scene.gltf(filepath=str(raw),export_format='GLB',export_animations=False,export_texcoords=False,export_tangents=False)
subprocess.run([os.environ.get('GLTFPACK',str(Path('node_modules/.bin/gltfpack').resolve())),
 '-i',str(raw),'-o',str(glb),'-cc','-kn','-km','-vp','16','-vn','10','-r',str(stats)],check=True)
render=json.loads(stats.read_text())['render']
raw.unlink();stats.unlink()
report={'modelSHA256':hashlib.sha256(glb.read_bytes()).hexdigest(),'ownerSHA256':fit['ownerSHA256'],'pieces':tiles,'kerbPieces':18,
 'drawGroups':render['drawCount'],'triangles':render['triangleCount'],'glbBytes':glb.stat().st_size,'fitProbes':fit['fitProbes']}
(out/(stem+'-proof.json')).write_text(json.dumps(report,indent=2)+'\n')
print(report)
