"""Mapped commercial building envelope and documented 2F tenant visual marker."""
import argparse,gzip,json,math,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('out',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
d=json.loads((root/'data/premium-dance-building.odbl.json').read_text());ring=d['footprint'][:-1]
x0,y0=[sum(i)/len(i) for i in zip(*ring)]
grid=json.load(gzip.open(root/'data/gyeongju-scene.json.gz'))['grid']
u,v=(x0-grid['x'])/grid['step'],(y0-grid['y'])/grid['step'];i,j=math.floor(u),math.floor(v);u-=i;v-=j
A,B=grid['heights'][j][i:i+2];C,D=grid['heights'][j+1][i:i+2]
level=2*(A+(B-A)*u+(D-B)*v if u>=v else A+(D-C)*u+(C-A)*v)
# Road-facing edge is the southern OSM wall, inferred from plan, not a street photograph.
A,B=ring[1],ring[0];e=Vector((B[0]-A[0],B[1]-A[1])).normalized()
N=Vector((-e.y,e.x));mid=Vector(((A[0]+B[0])/2,(A[1]+B[1])/2))
R=[((Vector(v)-mid).dot(e),(Vector(v)-mid).dot(N)) for v in ring]
W=(Vector(A)-Vector(B)).length
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.unit_settings.system='METRIC'
pal={'charcoal':(.11,.126,.135),'glass':(.075,.148,.173),'frame':(.241,.273,.274),
     'studio':(.285,.342,.374),'parapet':(.35,.37,.356),'base':(.266,.253,.225),
     'light':(.77,.68,.44),'address':(.58,.639,.61),'roof':(.105,.12,.125)}
mats={}
for k,c in pal.items():
    m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1)
    bs.inputs['Roughness'].default_value=.39 if k=='glass' else .81
    mats[k]=m
main=bpy.data.objects.new('Premium_Dance_Address',None);scene.collection.objects.link(main)
outer=bpy.data.collections.new('Exact map envelope and representative floor bands');scene.collection.children.link(outer)
geos={}
def face(group,mat,v,f):
    vs,fs=geos.setdefault((group,mat),([],[]));i=len(vs);vs.extend(v);fs.extend(tuple(i+j for j in g) for g in f)
def box(group,mat,x,y,z,w,d,h):
    v=[(x+o*w/2,y+p*d/2,z+c*h) for c in (0,1) for o,p in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    face(group,mat,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def shell(group,m,z,h):
    P=[Vector((x,y,0)) for x,y in R];n=len(P)
    tris=[tuple(t if isinstance(t,int) else P.index(t) for t in f) for f in tessellate_polygon([P])]
    tris=[q if (P[q[1]]-P[q[0]]).cross(P[q[2]]-P[q[0]]).z>0 else q[::-1] for q in tris]
    v=[(x,y,z+c*h) for c in (0,1) for x,y in R]
    fs=[q[::-1] for q in tris]+[tuple(n+i for i in t) for t in tris]
    face(group,m,v,fs+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
shell('Mapped foundation','base',-.38,.49)
shell('Ground_floor_unspecified','charcoal',.11,3.13)
shell('Mapped_2F_shell','studio',3.24,3.11)
shell('Mapped_roof_and_parapet','roof',6.35,.30)
box('Floor_division','parapet',0,-.02,3.19,W,.20,.12)
box('Front_cornice','parapet',0,-.10,6.29,W+.12,.30,.22)
for j in range(6):
    x=(j-2.5)*W*.148
    box('Ground_floor_unspecified_glazing','glass',x,-.044,.43,W*.126,.11,2.27)
    box('Ground_floor_depth_reveal','frame',x-W*.067,-.075,.36,.165,.12,2.47)
    box('2F_schematic_glazing','glass',x,-.048,3.63,W*.122,.10,1.76)
    box('2F_schematic_window_frame','frame',x-W*.063,-.088,3.60,.106,.15,1.87)
    box('2F_schematic_lower_rail','frame',x,-.093,3.57,W*.128,.105,.065)
box('2F_solid_letter_panel','charcoal',0,-.112,5.50,W*.71,.14,.48)
box('Model_address_panel','charcoal',W*.424,-.119,1.34,.62,.14,.36)
if a.font.is_file():
    font=bpy.data.fonts.load(str(a.font))
    def lettering(name,group,x,y,z,size,mat):
        c=bpy.data.curves.new(name,'FONT');c.body=name;c.font=font;c.align_x='CENTER';c.size=size;c.extrude=.012
        q=bpy.data.objects.new(name,c);outer.objects.link(q);bpy.context.view_layer.update()
        ob=q.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ob.to_mesh()
        face(group,mat,[(x+v.co.x,y-v.co.z,z+v.co.y) for v in me.vertices],[list(p.vertices) for p in me.polygons])
        ob.to_mesh_clear();bpy.data.objects.remove(q,do_unlink=True)
    lettering('2F  프리미엄댄스학원','Floor_2_verified_occupancy_visual_marker',0,-.194,5.62,.36,'light')
    lettering('4','Address_number_4',W*.424,-.203,1.431,.21,'address')
else:
    # Preserve a distinct, honest marker even if optional authoring font is unavailable.
    box('Floor_2_verified_occupancy_visual_marker','light',0,-.196,5.60,W*.62,.018,.12)
objects=[]
for (group,mat),(v,f) in geos.items():
    me=bpy.data.meshes.new(group);me.from_pydata(v,[],f);me.validate();me.update()
    ob=bpy.data.objects.new(group,me);outer.objects.link(ob);ob.parent=main;me.materials.append(mats[mat]);objects.append(ob)
base=bpy.data.collections.new('QA foreground only');scene.collection.children.link(base)
me=bpy.data.meshes.new('temporary asphalt');me.from_pydata([(-80,-80,-.39),(80,-80,-.39),(80,80,-.39),(-80,80,-.39)],[],[(0,1,2,3)])
g=bpy.data.objects.new('QA street ground',me);base.objects.link(g);me.materials.append(mats['base'])
cam=bpy.data.objects.new('QA camera',bpy.data.cameras.new('QA camera'));base.objects.link(cam);scene.camera=cam
cam.location=(W*.48,-W*1.42,5.7);cam.rotation_euler=(Vector((0,3,3.2))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=43
world=bpy.data.worlds.new('Neutral sky');scene.world=world;world.use_nodes=True
nt=world.node_tree;sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=.71;sky.sun_rotation=1.97
nt.links.new(sky.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=.34
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-1.19
scene.render.resolution_x=1140;scene.render.resolution_y=760
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=89
scene['scope']=d['scope'];scene['public source']=d['tenant']['source']
scene['world origin in metres']=(mid.x,mid.y,level)
bpy.ops.wm.save_as_mainfile(filepath=str(a.out/'premium-dance-building.blend'),compress=True)
if a.render:
    scene.render.filepath=str(a.out/'premium-dance-building.jpg');bpy.ops.render.render(write_still=True)
main.location=(mid.x*.001,mid.y*.001,level*.001);main.rotation_euler.z=math.atan2(e.y,e.x);main.scale=(.001,)*3
bpy.ops.object.select_all(action='DESELECT')
for ob in [main,*objects]:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(a.out/'premium-dance-building.raw.glb'),export_format='GLB',use_selection=True)
