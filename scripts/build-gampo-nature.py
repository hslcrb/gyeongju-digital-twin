"""Create editable Gampo natural coast Blender master, web GLB and optional Cycles proof stills."""
from pathlib import Path
from mathutils import Vector
import bpy,sys,json,gzip,math,random
params=sys.argv[sys.argv.index('--')+1:]; src,out=map(Path,params[:2]);out.mkdir(exist_ok=True,parents=True)
d=json.load(gzip.open(src,'rt'));R=random.Random(1125)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def coll(name):
    g=bpy.data.collections.new(name);scene.collection.children.link(g);return g
ce=coll('01 · 감포 해안 지형과 세 해변')
cw=coll('02 · 동해 물과 광학상 얕은 띠')
ct=coll('03 · 해송과 모래사장 뒤 식생')
cr=coll('04 · 송대말 갯바위와 전촌 용굴')
rig=coll('05 · Blender 렌더 카메라와 조명')
keeper=(ce,cw,cr)  # web reuses the city's leaf mesh layer, no duplicate stock
def material(name,rgb,rough=.84,vertex=False,bump=None):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=rough
    if vertex:
        v=m.node_tree.nodes.new('ShaderNodeVertexColor');v.layer_name='coastalColor'
        m.node_tree.links.new(v.outputs['Color'],bs.inputs['Base Color'])
    if bump:
        geo=m.node_tree.nodes.new('ShaderNodeNewGeometry');no=m.node_tree.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=bump[0];no.inputs['Detail'].default_value=3.
        m.node_tree.links.new(geo.outputs['Position'],no.inputs['Vector'])
        bu=m.node_tree.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bump[1];bu.inputs['Distance'].default_value=bump[2]
        m.node_tree.links.new(no.outputs['Fac'],bu.inputs['Height']);m.node_tree.links.new(bu.outputs['Normal'],bs.inputs['Normal'])
    return m
def mesh(name,vs,fs,m,c,colors=None,smooth=False):
    data=bpy.data.meshes.new(name);data.from_pydata([tuple(n/1000 for n in p) for p in vs],[],fs);data.update()
    ob=bpy.data.objects.new(name,data);c.objects.link(ob);data.materials.append(m)
    if colors:
        a=data.color_attributes.new(name='coastalColor',type='FLOAT_COLOR',domain='POINT')
        a.data.foreach_set('color',[t for p in colors for t in (*p,1.)])
    for p in data.polygons:p.use_smooth=smooth
    return ob
terrain=material('Ground_GampoNature_DSM',(.23,.30,.14),.91,True,(3200,.21,.000035))
sea=material('Sea_GampoNature_ShoreDepth',(.025,.15,.19),.26,True,(1900,.31,.00031))
dry=material('Sand_GampoNature_Dry',(.50,.42,.27),.91,True,(14400,.28,.000025))
wet=material('Sand_GampoNature_Wet',(.26,.21,.145),.57,True,(8000,.18,.000021))
rock=material('Rock_Gampo_LayeredShale',(.22,.205,.18),.90,True,(3900,.34,.00008))
for n,(v,f,c) in d['meshes'].items():
    m=dry if n.startswith('BeachDry_') else wet if n.startswith('BeachWet_') else terrain if n.startswith('Terrain_') else sea
    ob=mesh(n,v,f,m,cw if m==sea else ce,c,smooth=True)
    if m==sea:ob['appearance']='Optical nearshore colour only; not bathymetry'
class Batch:
    def __init__(self):self.v=[];self.f=[];self.c=[]
    def add(self,v,f,cols):
        n=len(self.v);self.v.extend(v);self.f.extend(tuple(n+i for i in q) for q in f);self.c.extend(cols)
    def loft(self,x,y,z,rx,ry,levels,angle,col,count=9):
        v=[];c=[];f=[]
        for level,r,dx,dy in levels:
            for i in range(count):
                a=math.tau*i/count;rad=R.uniform(.82,1.15);px=math.cos(a)*rx*r*rad+dx;py=math.sin(a)*ry*r*rad+dy
                v.append((x+px*math.cos(angle)-py*math.sin(angle),y+px*math.sin(angle)+py*math.cos(angle),z+level+R.uniform(-.08,.08)*min(rx,ry)))
                q=R.uniform(.78,1.21);c.append(tuple(k*q for k in col))
        for j in range(len(levels)-1):
            k=j*count
            for i in range(count):
                a=k+i;b=k+(i+1)%count
                f.extend([(a,b,b+count),(a,b+count,a+count)])
        f.extend([tuple(reversed(range(count))),tuple((len(levels)-1)*count+i for i in range(count))])
        self.add(v,f,c)
    def mesh(self,n,m,group):
        if self.f:mesh(n,self.v,self.f,m,group,self.c)
if '--pine-stock' in params:
    treepath=Path(params[params.index('--pine-stock')+1])
    bpy.ops.import_scene.gltf(filepath=str(treepath.resolve()))
    imported=bpy.context.selected_objects[:]
    cc=bpy.data.collections.new('Tevy Scots Pine · CC0 explicit leaf mesh source')
    cc.use_fake_user=True
    bpy.context.view_layer.update()
    bounds=[]
    for obj in imported:
        if obj.type!='MESH':continue
        tree=obj.copy();tree.parent=None;tree.matrix_world=obj.matrix_world.copy()
        cc.objects.link(tree)
        bounds.extend(tree.matrix_world@v.co for v in tree.data.vertices)
    for obj in imported:bpy.data.objects.remove(obj,do_unlink=True)
    if not bounds:raise ValueError('No usable leaf-bearing CC0 pine asset')
    rho=max(v.z for v in bounds)-min(v.z for v in bounds)
    cc.instance_offset=((min(v.x for v in bounds)+max(v.x for v in bounds))/2,
                        (min(v.y for v in bounds)+max(v.y for v in bounds))/2,min(v.z for v in bounds))
    for site,pines in d['pines'].items():
        for j,(x,y,z,h) in enumerate(pines):
            ob=bpy.data.objects.new(f'CC0 Pine {site} {j+1}',None);ob.instance_type='COLLECTION'
            ob.instance_collection=cc;ob.location=(x/1000,y/1000,(z-.12)/1000);ob.rotation_euler.z=R.random()*math.tau
            scale=h/(1000*rho);ob.scale=(scale*1.20,scale*1.20,scale);ct.objects.link(ob)
    for m in bpy.data.materials:
        bs=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
        if bs and bs.inputs['Alpha'].links:
            n=bs.inputs['Alpha'].links[0].from_node
            if n.type=='MATH' and n.operation=='GREATER_THAN':n.inputs[1].default_value=.20
    bpy.ops.file.pack_all()

# Rocky environmental contexts are approximate, and are grouped separately from mapped terrain.
forms=Batch()
sx,sy=d['rocks']['Songdaemal']
for _ in range(46):
    x=sx+R.uniform(2,74);y=sy+R.uniform(-78,53)
    if ((x-sx-15)/57)**2+((y-sy+8)/78)**2>1.12:continue
    w=R.uniform(.9,8); h=R.uniform(.5,3.8)
    z=-.65 if x>sx+17 else -.14
    forms.loft(x,y,z,w,w*R.uniform(.4,.77),[(0,1,0,0),(h*.64,.92,-w*.11,w*.08),(h,.59,-w*.17,w*.14)],-.57,R.choice([(.199,.199,.186),(.286,.259,.215),(.238,.227,.200)]))
forms.mesh('RockShelf_Songdaemal',rock,cr)
def grotto(x,y,k):
    b=Batch()
    # Right-open, enclosed shell. Local aperture profile is visual, not a measured cave plan.
    angle=.24+k*.125;front=Vector((math.cos(angle),math.sin(angle)));side=Vector((-front.y,front.x))
    width=4.15+k*.4; height=5.7+k*.45; p=[];f=[];colors=[]
    for depth,thick,outer in [(1.,1.,False),(-7.,.78,False),(-10.,1.12,True),(1.,1.45,True)]:
        for j in range(11):
            a=math.pi*j/10
            u=math.cos(a)*width*thick*(1.+.095*math.sin(3*a+k));v=math.sin(a)*height*thick
            pp=Vector((x,y))+depth*front+u*side
            p.append((*pp,-.43+v));colors.append((.21,.181,.146) if outer else (.095,.088,.075))
    for r in range(4):
        for j in range(10):
            a=r*11+j;b1=(r+1)%4*11+j
            f.append((a,a+1,b1+1,b1))
    # floor connects the two open at-grade mesh sides without blocking the mouth.
    f.extend([(0,11,22,33),(10,43,32,21)])
    b.add(p,f,colors)
    for i in range(16):
        xx=x+R.uniform(-16,2);yy=y+R.uniform(-18,18);w=R.uniform(1,4);h=R.uniform(.75,4.9)
        if abs(yy-y)<width+1 and xx>x-5:continue
        b.loft(xx,yy,-.58,w,w*.57,[(0,1,0,0),(h*.61,.83,-.1,.23),(h,.60,-.14,.18)],R.uniform(-.7,.5),(.23,.213,.177))
    b.mesh('RockGrotto_'+['Saryong','Danyong'][k],rock,cr)
for i,(x,y) in enumerate(d['rocks']['YonggulMouth']):grotto(x,y,i)

scene['source']='OpenStreetMap contributors / ODbL 1.0 | Copernicus DEM GLO-30 | Gyeongju City official beach guide'
scene['coordinate_contract']='129.211E, 35.832N; Blender x,y km, heights ×2; GLTF x up→y, north→negative z.'
scene['limits']=d['approximation']
def rig_obj(name,data):
    o=bpy.data.objects.new(name,data);rig.objects.link(o);return o
sun=rig_obj('Coastal daylight',bpy.data.lights.new('Coastal daylight','SUN'))
sun.data.energy=2.35;sun.data.angle=.12;sun.rotation_euler=(.48,-.54,-.36)
world=bpy.data.worlds.new('East Sea daylight');world.use_nodes=True;scene.world=world
world.node_tree.nodes.get('Background').inputs[0].default_value=(.36,.49,.63,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.72
cams={}
shot_specs={
'Oryu':((27144,-1323,67),(26978,-1155,7),34),
'Jeonchon':((25490,-5070,58),(25320,-4914,6),35),
'Najeong':((25460,-5470,63),(25308,-5410,4),38),
}
for name,(eye,target,lens) in shot_specs.items():
    camera=rig_obj(name,bpy.data.cameras.new(name));camera.location=Vector(eye)*.001
    camera.rotation_euler=(Vector(target)*.001-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.clip_start=.00008;camera.data.clip_end=45
    camera.data.lens=lens;cams[name]=camera
scene.camera=cams['Oryu']
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=1260;scene.render.resolution_y=794;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gampo-nature-coast.blend').resolve()),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for col in keeper:
    for obj in col.objects:obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((out/'gampo-nature-coast.glb').resolve()),export_format='GLB',use_selection=True,export_apply=True,export_extras=True)
if '--render' in params:
    for name,camera in cams.items():
        scene.camera=camera;scene.render.filepath=str((out/f'gampo-nature-{name.lower()}.jpg').resolve())
        bpy.ops.render.render(write_still=True)
