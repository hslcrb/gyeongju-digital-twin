"""Dated public frontage reconstruction at Jungang-ro 29beon-gil 4, Gyeongju."""
import argparse, gzip, json, math, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

root = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('out', type=Path)
p.add_argument('--render', action='store_true')
p.add_argument('--before', type=Path, help='Optional prior editable model for same-camera comparison')
p.add_argument('--font-hangul', type=Path, default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
p.add_argument('--font-latin', type=Path, default=Path('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'))
a = p.parse_args(sys.argv[sys.argv.index('--')+1:])
a.out.mkdir(parents=True, exist_ok=True)
d = json.loads((root/'data/premium-dance-building.odbl.json').read_text())
ring = [Vector(v) for v in d['footprint'][:-1]]
origin = ring[0]; pts = [v-origin for v in ring]
span = pts[5].y
slope = pts[5].x / span
center = sum(ring, Vector((0,0))) / len(ring)
grid = json.load(gzip.open(root/'data/gyeongju-scene.json.gz'))['grid']
u,v = (center.x-grid['x'])/grid['step'],(center.y-grid['y'])/grid['step']
i,j = math.floor(u),math.floor(v)
u,v = u-i,v-j
A,B = grid['heights'][j][i:i+2]; C,D = grid['heights'][j+1][i:i+2]
terrainLevel = 2*(A+(B-A)*u+(D-B)*v if u>=v else A+(D-C)*u+(C-A)*v)
level = d['streetGroundAlignment']['siteReferenceLevelMetres']
sillGrade = d['streetGroundAlignment']['eastSillGradeAfterEntry']
def grade(y):
    return sillGrade*max(0,min(y,span)-1.9)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
def collection(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c
def material(name,rgb,roughness=.72,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    ps=m.node_tree.nodes.get('Principled BSDF')
    ps.inputs['Base Color'].default_value=(*rgb,1)
    ps.inputs['Roughness'].default_value=roughness
    ps.inputs['Metallic'].default_value=metal
    return m
mats = {
    'd': material('2024 charcoal painted mineral cladding',(.041,.052,.058),.81),
    'd2': material('Charcoal plinth alternate',(.049,.060,.067),.83),
    'joint': material('Recessed cladding seam',(.027,.035,.039),.85),
    'rear': material('Neutral unverified side elevation',(.274,.252,.217),.87),
    'rear2': material('Neutral upper floor side envelope',(.333,.311,.268),.83),
    'pale': material('Observed gray upper cladding',(.39,.42,.42),.74),
    'pale2': material('Observed gray upper cladding variation',(.46,.48,.467),.74),
    'grout': material('Pale simulated panel joint',(.235,.26,.259),.82),
    'glass': material('Neutral green-grey reflection glazing',(.098,.169,.167),.20,.20),
    'darkGlass': material('Recessed street shop glazing',(.036,.066,.063),.23,.20),
    'glass2': material('Upper turquoise reflection glazing',(.135,.24,.223),.27,.20),
    'glass3': material('Upper turquoise opaque reflection variation',(.12,.195,.178),.22,.20),
    'lightMetal': material('Pale anodised aluminium window frames',(.53,.559,.533),.34,.24),
    'frame': material('Charcoal aluminium reveal',(.021,.027,.028),.47,.19),
    'rail': material('Dark rails visible through central window',(.035,.044,.042),.53,.08),
    'base': material('Weathered pale concrete threshold',(.222,.225,.202),.83),
    'cream': material('Observed satin white sign panel',(.73,.745,.724),.73),
    'glyph': material('Observed dark sign text',(.010,.016,.018),.73),
    'silver': material('Observed raised white shop letters',(.72,.73,.688),.48,.13),
    'brick': material('Observed brick-colour parapet lip',(.262,.171,.132),.87),
    'brick2': material('Terracotta lintel soft variation',(.304,.205,.160),.87),
    'roof': material('Neutral roof infill; no survey',(.114,.129,.127),.94),
    'street': material('QA street neutral background',(.183,.193,.184),.92),
    'walk': material('QA sepia sidewalk herringbone hint',(.237,.223,.177),.88),
}

building=collection('Jungang-ro 29beon-gil 4 · reconstructed exterior')
stage=collection('QA only · exterior render staging (not exported)')
main=bpy.data.objects.new('Premium_Dance_Address',None)
building.objects.link(main)
main['documented_tenant_floor']=2
main['documented_above_grade_floors']=3
main['photo_date']='2024-10-31'
main['observed_elevation']='east'
geos={}
def component(group,mat,verts,faces):
    vs,fs=geos.setdefault((group,mat),([],[]))
    j=len(vs);vs.extend(verts)
    fs.extend(tuple(j+i for i in f) for f in faces)
def rectangle(group,mat,x0,x1,y0,y1,z0,z1,align=False):
    verts=[(x+(slope*y if align else 0),y,z+(grade(y) if align and z<=.215 else 0))
           for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    component(group,mat,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def east(group,mat,y0,y1,z0,z1,lo=-.025,hi=.07):
    rectangle(group,mat,lo,hi,y0,y1,z0,z1,True)
def shell(group,mat,z0,z1,open_east=False):
    n=len(pts);flat=[Vector((q.x,q.y,0)) for q in pts]
    tri=[tuple(i if isinstance(i,int) else flat.index(i) for i in f)
         for f in tessellate_polygon([flat])]
    tri=[f if (flat[f[1]]-flat[f[0]]).cross(flat[f[2]]-flat[f[0]]).z>0 else f[::-1] for f in tri]
    # The OSM ring winds clockwise, so reverse its side faces.
    walls=[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)
           if not(open_east and i==n-1)]
    component(group,mat,[(q.x,q.y,z+(grade(q.y) if 0<=z<=.12 else 0)) for z in (z0,z1) for q in pts],
        [f[::-1] for f in tri]+[tuple(n+i for i in f) for f in tri]+walls)

shell('Address_Map_Foundation','base',terrainLevel-level-.35,.08)
shell('1F_RC_Envelope','rear',.08,3.43,True)
shell('2F_Confirmed_Tenant_Level_Host','rear',3.43,6.94,True)
shell('3F_Public_Register_Envelope','rear2',6.94,10.21,True)
shell('Upper_Roof_Neutral_Fill','roof',10.21,10.32)
east('East_Upper_Roof_Warm_Brick_Parapet','brick',0,span,10.25,10.79,-.18,.07)
east('East_Modest_Metal_Roof_Edge','frame',0,span,10.70,10.77,-.08,.13)
east('East_Sidewalk_Threshold','base',0,span,.016,.13,-.10,.22)

def block_cladding(group,mat,alternate,y0,y1,z0,z1,rows,cols,lo,hi):
    east(group+'_RecessJoint','joint' if mat=='d' else 'grout',y0,y1,z0,z1,lo-.025,lo)
    for i in range(rows):
        z_a=z0+(z1-z0)*i/rows
        z_b=z0+(z1-z0)*(i+1)/rows
        edges = [y0+(y1-y0)*j/cols for j in range(cols+1)]
        for j,(a0,b0) in enumerate(zip(edges,edges[1:])):
            east(group,alternate if (i*17+j*11)%19 in (2,5,11) else mat, a0+.006,b0-.006,z_a+.008,z_b-.008,lo,hi)
def opening(group,y0,y1,z0,z1,glass='glass',trim='frame',mullions=(),plate=-.13):
    east(group+'_InsetGlazing',glass,y0+.065,y1-.065,z0+.055,z1-.055,plate,plate+.018)
    for y in [y0,y1-.066,*mullions]:
        east(group+'_VerticalFrame',trim,y,y+.066,z0,z1,-.17,.075)
    for z in [z0,z1-.075]:
        east(group+'_HorizontalFrame',trim,y0,y1,z,z+.075,-.17,.078)

# Street level: observed separate glass entrance and shop glass. The interior,
# 1F merchandise, opening mechanism and actual floor layout are not represented.
east('East_South_Corner_Column','d2',0,1.22,.08,3.40,-.12,.06)
opening('East_Academy_Separate_Glass_Entrance',1.22,2.72,.13,2.88,'darkGlass','frame',(2.54,))
east('East_Academy_Door_Vertical_Pull','lightMetal',2.22,2.244,.87,1.23,-.03,.049)
east('East_Academy_Entrance_Threshold','lightMetal',1.24,2.72,.13,.18,-.12,.045)
opening('East_Wellmade_Display_South',2.72,9.63,.13,2.93,'darkGlass','frame',(4.98,7.61))
opening('East_Wellmade_Main_Double_Doors',9.63,11.75,.13,2.93,'darkGlass','frame',(10.68,))
for y in [10.51,10.83]:
    east('East_Storefront_Observed_Handle','lightMetal',y,y+.026,.88,1.20,-.055,.052)
opening('East_Wellmade_Display_North',11.75,span-.21,.13,2.86,'darkGlass','frame',(14.13,16.57))
east('East_Northern_Closure','d',span-.21,span,.08,3.41,-.13,.071)
east('East_Separate_Wellmade_Awning','frame',1.24,span-.17,2.89,3.07,-.21,.36)
east('East_Retail_Panel_Lower_Moulding','lightMetal',1.24,span-.17,3.055,3.079,-.16,.214)
block_cladding('East_Street_Branding_Frontal_Transom','d','d2',1.17,span,3.07,3.80,2,9,-.08,.09)

# Second floor: south-side broad opening and the dated academy sign across it.
# North-side charcoal panel carries the retail sign, not an academy tenant proxy.
block_cladding('East_Charcoal_South_Jamb','d','d2',0,1.12,3.41,6.90,9,2,-.075,.07)
opening('East_Observed_2F_Panoramic_Window',1.12,11.38,3.80,6.58,'glass','frame',(5.98,))
east('East_2F_Middle_Stone_Pier','pale',5.936,6.11,3.82,6.58,-.115,.041)
east('East_2F_Visible_Window_Rail_Top','rail',1.31,11.20,4.49,4.525,-.104,-.064)
for i in range(29):
    y=1.36+i*(9.72/28)
    east('East_2F_Visible_Window_Rail_Infill','rail',y,y+.021,3.88,4.49,-.102,-.073)
east('East_2F_Slim_Exterior_Lintel','frame',.18,11.61,6.55,6.66,-.127,.27)
block_cladding('East_Charcoal_North_Sign_Panel','d','d2',11.38,span,3.80,6.91,7,4,-.075,.07)
east('East_Academy_Observed_White_Fascia','cream',.08,9.96,6.66,7.19,-.121,.25)
east('East_Academy_Observed_Small_White_Entrance_Plaque','cream',.064,1.15,2.09,2.80,-.10,.163)
east('East_WhiteFascia_Shallow_Protection_Edge','lightMetal',.075,9.965,6.648,6.683,-.11,.27)

# Third floor. Project records corroborate three storeys; heights are visual
# estimates. Do not infer the occupant behind the observed windows.
east('East_Observed_Upper_Dark_Overhang','frame',0,span,7.19,7.30,-.127,.35)
block_cladding('East_Pale_Upper_Baseboard','pale','pale2',0,span,7.30,7.52,1,10,-.088,.07)
opening('East_Upper_Observed_South_Turquoise_Pane',.50,5.84,7.52,9.44,'glass2','lightMetal',(2.13,4.12))
opening('East_Upper_Observed_Ribbon',5.84,span-.63,7.52,9.44,'glass3','lightMetal',(7.54,9.68,11.82,13.66,15.40,17.02))
east('East_Upper_Pier_At_Glazing_Break','pale2',5.81,6.12,7.49,10.24,-.12,.14)
block_cladding('East_Upper_Observed_Spandrel_Stone_Panels','pale','pale2',0,span,9.44,10.31,3,10,-.088,.072)
block_cladding('East_Upper_Observed_Pale_South_Return','pale','pale2',0,.50,7.52,9.44,4,1,-.088,.074)
block_cladding('East_Upper_Observed_Pale_North_Return','pale','pale2',span-.63,span,7.52,9.44,4,1,-.088,.074)

def lettering(body,group,material_key,font,y,z,height,width,x,depth=.013):
    data=bpy.data.curves.new(group,'FONT')
    data.body=body;data.font=font;data.align_x='CENTER';data.size=1;data.extrude=depth
    ob=bpy.data.objects.new(group,data);building.objects.link(ob)
    bpy.context.view_layer.update()
    obj=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    msh=obj.to_mesh()
    if not msh.vertices: raise RuntimeError('Font failed to produce mesh for '+body)
    X=[v.co.x for v in msh.vertices];Y=[v.co.y for v in msh.vertices]
    scale=min(height/(max(Y)-min(Y)),width/(max(X)-min(X)))
    ys=(max(X)+min(X))/2
    component(group,material_key,
       [(x+slope*(y+(v.co.x-ys)*scale)+v.co.z,
         y+(v.co.x-ys)*scale,z+(v.co.y-min(Y))*scale) for v in msh.vertices],
       [tuple(poly.vertices) for poly in msh.polygons])
    obj.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.curves.remove(data)

if not a.font_hangul.is_file() or not a.font_latin.is_file():
    p.error('Configured Noto Korean and Liberation serif authoring fonts must be installed')
ko=bpy.data.fonts.load(str(a.font_hangul))
latin=bpy.data.fonts.load(str(a.font_latin))
lettering('프리미엄 댄스학원','East_Academy_Observed_Korean_Main_Lettering','glyph',ko,4.66,6.762,.345,7.11,.279)
lettering('프리미엄','East_Academy_Entry_Plaque_Line_1','glyph',ko,.731,2.46,.126,.66,.177)
lettering('댄스학원','East_Academy_Entry_Plaque_Line_2','glyph',ko,.731,2.316,.118,.66,.177)
for i,t in enumerate(['PREMIUM','DANCE','STUDIO']):
    lettering(t,'East_Academy_Door_Stacked_'+t,'silver',ko,1.86,1.536-i*.147,.123,.66,-.08,.004)
lettering('WELLMADE','East_Wellmade_Observed_Raised_Branding','silver',latin,14.54,5.41,.527,6.15,.116,.022)
lettering('INDIAN','East_Retail_Observed_Indian_Transom','silver',latin,8.88,3.34,.215,2.15,.121)
lettering('CHRIS.CHRISTY','East_Retail_Observed_Transom_South','silver',latin,5.03,3.34,.215,4.9,.121)
lettering('웰메이드 경주점','East_Wellmade_Observed_Korean_Subtitle','silver',ko,17.65,3.32,.17,2.0,.123)

# A simple two-outline-triangle geometry follows the sign's visible mark. No
# copied SVG, printed phone numbers, social icon set, posters or photo texture.
def logo(group,cy,cz,w,h,x):
    points=[(-.47,-.42),(.18,-.39),(-.30,.34),(.24,.48),(-.47,-.42)]
    for (ay,az),(by,bz) in zip(points,points[1:]):
        y0,z0=cy+ay*w,cz+az*h;y1,z1=cy+by*w,cz+bz*h
        length=math.hypot(y1-y0,z1-z0)
        dy=-(z1-z0)*.035*h/length;dz=(y1-y0)*.035*h/length
        v=[(x+slope*y,y,z) for y,z in [(y0+dy,z0+dz),(y1+dy,z1+dz),(y1-dy,z1-dz),(y0-dy,z0-dz)]]
        component(group,'glyph',v,[(3,2,1,0)])
logo('East_Academy_Observed_Outline_Mark_Main',.91,6.91,1.47,.455,.266)
logo('East_Academy_Observed_Outline_Mark_Entry',.316,2.524,.329,.382,.174)

items=[]
for (name,mat),(vs,fs) in geos.items():
    me=bpy.data.meshes.new(name)
    me.from_pydata(vs,[],fs);me.validate();me.update()
    obj=bpy.data.objects.new(name,me);building.objects.link(obj);obj.parent=main
    obj.data.materials.append(mats[mat]);items.append(obj)

def staging_box(n,mat,x0,x1,y0,y1,z0,z1):
    m=bpy.data.meshes.new(n)
    m.from_pydata([(x,y,z+grade(y)) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[],[(4,5,6,7)])
    ob=bpy.data.objects.new(n,m);stage.objects.link(ob);m.materials.append(mats[mat])
staging_box('QA rest-ground','street',-70,70,-60,65,-.09,-.065)
staging_box('QA footway strip','walk',0,2.5,-.6,span+.65,-.026,.021)
cam=bpy.data.objects.new('QA East camera',bpy.data.cameras.new('QA East camera'))
stage.objects.link(cam);sc.camera=cam
def point(eye,at,lens):
    cam.location=eye
    cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
point((24.6,6.2,5.75),(0,9.57,5.48),39)
world=bpy.data.worlds.new('Muted daylight proof')
sc.world=world;world.use_nodes=True
nt=world.node_tree;sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA'
sky.sun_elevation=.67;sky.sun_rotation=.34;sky.sun_disc=False
nt.links.new(sky.outputs[0],nt.nodes['Background'].inputs[0])
nt.nodes['Background'].inputs[1].default_value=.43
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.58
sc.render.resolution_x=1120;sc.render.resolution_y=780;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=90
sc['scope']=d['scope'];sc['footprint_source']=d['osmSource']
sc['observed_sources']='; '.join(q['url'] for q in d['roadview'])
sc['world origin metres']=(origin.x,origin.y,level)
filepath=lambda s:str((a.out/s).resolve())
bpy.ops.wm.save_as_mainfile(filepath=filepath('premium-dance-building.blend'),compress=True)
def render(filename):
    sc.render.filepath=filepath(filename);bpy.ops.render.render(write_still=True)
if a.render:
    render('premium-dance-front-after.jpg')
    if a.before:
        building.hide_render=True
        before=collection('Before QA only · original schematic building')
        with bpy.data.libraries.load(str(a.before.resolve()),link=False) as (source,target):
            target.collections=[n for n in source.collections if n.startswith('Exact map envelope')]
        if len(target.collections)!=1: raise RuntimeError('Baseline collection not found')
        baseline=target.collections[0]
        oldOrigin=(ring[0]+ring[1])*.5
        aa=math.atan2((ring[0]-ring[1]).y,(ring[0]-ring[1]).x)
        pose=Matrix.Translation(Vector((oldOrigin.x-origin.x,oldOrigin.y-origin.y,terrainLevel-level)))@Matrix.Rotation(aa,4,'Z')
        for obj in list(baseline.objects):
            if obj.type!='MESH': continue
            k=obj.copy();before.objects.link(k);k.parent=None;k.matrix_world=pose@obj.matrix_basis
        render('premium-dance-front-before.jpg')
        bpy.data.collections.remove(before);building.hide_render=False
    point((16.2,-10.0,4.9),(0,5.40,4.55),46)
    render('premium-dance-entry-after.jpg')

main.location=(origin.x*.001,origin.y*.001,level*.001)
main.scale=(.001,)*3
bpy.ops.object.select_all(action='DESELECT')
for obj in [main,*items]: obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=filepath('premium-dance-building.raw.glb'),export_format='GLB',use_selection=True,
                          export_cameras=False,export_lights=False)
print('EXTERIOR_WORLD_ORIGIN',tuple(main.location),'PUBLIC_MESHES',len(items))
