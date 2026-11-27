"""Create a single-owner forecourt, through-ramp and grading inset at East Gyeongju toll."""
import bisect,gzip,json,math,os,sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union,substring

src,grid_file,baked_file,toll_file,out=map(Path,sys.argv[sys.argv.index('--')+1:][:5])
out.mkdir(parents=True,exist_ok=True)
a=json.loads(src.read_text())
baked=json.loads(baked_file.read_text())
g=json.load(gzip.open(grid_file,'rt'))['grid']
xmin,ymin,xmax,ymax=a['rect']
roi=box(xmin,ymin,xmax,ymax)
X,Y=a['xs'],a['ys']
H=a['highGrid']
road_paths={}
for w in a['ways']:
    if w['tags'].get('tunnel')=='yes':continue
    assert len(w['paths'])==1
    r=LineString(w['paths'][0])
    local=r.intersection(roi.buffer(12,join_style='mitre'))
    assert local.geom_type=='LineString',w['id']
    road_paths[w['id']]=local

def smooth(v):
    t=min(1,max(0,v))
    return t*t*(3-2*t)

def low(x,y):
    u=(x-g['x'])/g['step'];v=(y-g['y'])/g['step']
    i,j=int(u),int(v)
    f,h=u-i,v-j
    Z=g['heights']
    A,B,C,D=Z[j][i],Z[j][i+1],Z[j+1][i],Z[j+1][i+1]
    return 2*(A+(B-A)*f+(D-B)*h if f>=h else A+(D-C)*f+(C-A)*h)

def sample(tris,x,y):
    found=None
    for A,B,C in tris:
        ax,ay=A[:2];bx,by=B[:2];cx,cy=C[:2]
        if not min(ax,bx,cx)-1e-4<=x<=max(ax,bx,cx)+1e-4 or not min(ay,by,cy)-1e-4<=y<=max(ay,by,cy)+1e-4:continue
        u,v=bx-ax,by-ay;w,h=cx-ax,cy-ay
        d=u*h-v*w
        if abs(d)<1e-10:continue
        s=((x-ax)*h-(y-ay)*w)/d
        t=(u*(y-ay)-v*(x-ax))/d
        if min(s,t,1-s-t)<-1e-5:continue
        q=[p+s*(q-p)+t*(r-p) for p,q,r in zip(A[2:],B[2:],C[2:])]
        if found is None or q[0]>found[0]:found=q
    return found

def original(x,y):
    p=sample(baked['terrain'],x,y)
    return p if p else [low(x,y),.224,.332,.186]

def approach_source(x,y):
    road=sample(baked['roads'],x,y)
    return road[0] if road and abs(road[0]-low(x,y)-.39)<.20 else low(x,y)+.39

def high(x,y):
    i=max(0,min(len(X)-2,bisect.bisect_right(X,x)-1))
    j=max(0,min(len(Y)-2,bisect.bisect_right(Y,y)-1))
    u=(x-X[i])/(X[i+1]-X[i]);v=(y-Y[j])/(Y[j+1]-Y[j])
    return (1-v)*((1-u)*H[j][i]+u*H[j][i+1])+v*((1-u)*H[j+1][i]+u*H[j+1][i+1])

def rim(x,y):
    return max(0,min(x-xmin,xmax-x,y-ymin,ymax-y))

def ramp_deck(x,y):
    # Hold the existing canopy datum and ramp away gently. Tie back to the
    # complete-network pavement at the ownership edge, not the duplicate road.
    z=approach_source(x,y) if rim(x,y)<5 else low(x,y)+.39
    stable=131.50+.009*(x-20252)+.008*(y+5972)
    stable+=.081*max(0,20219-x)+.102*max(0,x-20285)
    return z+(stable-z)*smooth(rim(x,y)/42)

ramps=(389527422,550097604)
roads=[]
for oid,r in road_paths.items():
    width=7 if oid in ramps else 3.3
    roads.append(r.buffer(width/2,cap_style='flat',join_style='round'))
# Pair only the two public approach lines near the canopy. The shoulders
# taper naturally into the single carriageways; no crossing of other routes.
corners=[]
for oid in ramps:
    r=road_paths[oid]
    s=r.project(Point(20252,-5972))
    corners.append(substring(r,s-31,s+30).buffer(4.25,cap_style='round'))
roof=next(x for x in json.loads(src.with_name('gyeongju-toll-footprints.json').read_text())['gates'] if x['id']=='dong-toll')
world_x=111320*math.cos(math.radians(35.832))
roof_area=Polygon([((lon-129.211)*world_x,(lat-35.832)*111132) for lon,lat in roof['footprintLonLat']])
forecourt=unary_union([*corners,roof_area.buffer(1.6)]).convex_hull
roads_shape=unary_union([*roads,forecourt]).intersection(roi).buffer(0)
assert roads_shape.is_valid and roads_shape.area>6000

def shape_parts(s):
    if isinstance(s,Polygon):
        if not s.is_empty:yield s
    else:
        for q in getattr(s,'geoms',[]):yield from shape_parts(q)

def terrain(x,y):
    p=Point(x,y)
    dist=roads_shape.distance(p)
    base=original(x,y)[0]
    mid=smooth(rim(x,y)/40)
    finer=base+max(-6.0,min(6.0,high(x,y)-base))*.38*mid
    # Tie the local cut-and-fill slopes to the same pavement solution rather
    # than raising asphalt over the untouched hillside or deleting the hill.
    return finer+(ramp_deck(x,y)-.21-finer)*(1-smooth(dist/33))*mid

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
asset=bpy.data.collections.new('01 · 동경주 요금광장과 연속 진입로')
scene.collection.children.link(asset)
def material(name,color,roughness=.88):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=roughness
    return m
grass=material('Copernicus context earth',(.15,.238,.128))
asphalt=material('Donggyeongju asphalt',(.078,.087,.088))
mark=material('Pavement edge paint (interpretive)',(.61,.63,.61))
edge=material('Closed compacted pavement sides',(.047,.052,.049))
# Small baked microstructure embedded as vertex color; no texture fetch.
for m in (grass,asphalt):
    v=m.node_tree.nodes.new('ShaderNodeVertexColor');v.layer_name='SurfaceTone'
    m.node_tree.links.new(v.outputs['Color'],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])

def create(name,shape,step,elev,mat,tint=None,closed=False):
    verts=[];faces=[];idx={}
    x0,y0,x1,y1=shape.bounds
    # Split at every regional DSM grid kink as well as the triangulation
    # diagonals for an exact rim. Within each sector, use small grid cells.
    xgrid=sorted({x0,x1,*[x for x in range(math.floor(x0)+1,math.ceil(x1),step)],
                  *[x for x in range(g['x'],math.ceil(x1),g['step']) if x0<x<x1]})
    ygrid=sorted({y0,y1,*[y for y in range(math.floor(y0)+1,math.ceil(y1),step)],
                  *[y for y in range(g['y'],math.ceil(y1),g['step']) if y0<y<y1]})
    # Align the four box boundaries to the piecewise-affine 250 m source.
    # The DSM cell diagonal has constant x-y modulo the base grid step.
    K=g['x']-g['y']
    def tris(s):
        for p in shape_parts(s):
            for t in constrained_delaunay_triangles(p).geoms:
                if t.area>1e-7:yield t
    for yb,yt in zip(ygrid,ygrid[1:]):
        for xl,xr in zip(xgrid,xgrid[1:]):
            c=shape.intersection(box(xl,yb,xr,yt))
            if c.is_empty:continue
            d=math.ceil(((xl-yt)-K)/g['step'])*g['step']+K
            du=xr-yb
            if d<du and abs(d-(xl-yt))>1e-7:
                whole=LineString([(xl-2,xl-2-d),(xr+2,xr+2-d)])
                from shapely.ops import split
                bits=[s2 for s1 in shape_parts(c) for s2 in split(s1,whole).geoms]
            else:bits=[c]
            for bit in bits:
                for t in tris(bit):
                    points=list(t.exterior.coords)[:-1]
                    if not t.exterior.is_ccw:points.reverse()
                    indices=[]
                    for x,y in points:
                        p=(round(x,6),round(y,6))
                        if p not in idx:
                            idx[p]=len(verts)
                            verts.append((p[0],p[1],elev(*p)))
                        indices.append(idx[p])
                    if len(set(indices))==3:faces.append(tuple(indices))
    top=len(faces); n=len(verts)
    if closed:
        original=faces[:]
        verts.extend((x,y,z-.58) for x,y,z in verts[:])
        faces.extend(tuple(n+j for j in reversed(f)) for f in original)
        es={}
        for f in original:
            for j,k in zip(f,(*f[1:],f[0])):
                q=tuple(sorted((j,k)))
                last=es.get(q)
                es[q]=False if last else (j,k)
        for pair in es.values():
            if pair:
                j,k=pair
                faces.append((j,n+j,n+k,k))
    # Local object origin keeps floating-point precision at the city coordinates.
    ox,oy=20252.,-5972.
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([((x-ox)*.001,(y-oy)*.001,z*.001) for x,y,z in verts],[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);asset.objects.link(o);o.location=(ox*.001,oy*.001,0)
    o.data.materials.append(mat)
    if closed:
        o.data.materials.append(edge)
        for p in o.data.polygons:
            if p.index>=top:p.material_index=1
    else:
        for p in o.data.polygons:p.use_smooth=(mat==grass)
    if tint:
        color=mesh.color_attributes.new(name='SurfaceTone',type='FLOAT_COLOR',domain='POINT')
        color.data.foreach_set('color',[k for x,y,z in verts for k in (*tint(x,y,z),1.)])
    return o,top,verts[:n]

def ground_color(x,y,z):
    no=.5*math.sin(x*.068+y*.051)+.27*math.sin(x*.137-y*.106)
    adj=smooth(roads_shape.distance(Point(x,y))/5)
    c=original(x,y)[1:]
    w=smooth(rim(x,y)/38)
    return tuple(a + w*b for a,b in zip(c,(.018*no+.016*(1-adj),.024*no-.048*(1-adj),.014*no-.022*(1-adj))))
def pavement_color(x,y,z):
    jitter=.004*math.sin(x*1.7+y*.82)+.003*math.sin(x*.51-y*1.39)
    return (.076+jitter,.086+jitter,.089+jitter)

# Terrain and pavement compose one XY partition; both are registered with
# the camera as ground, so skipped soil beneath the asphalt is not a hole.
inner=roads_shape
outer=roi.difference(inner)
dirt=create('DongToll_DSM_PhysicalInset',outer,3,terrain,grass,ground_color)
pavement=create('DongToll_Closed_Pavement',inner,3,ramp_deck,asphalt,pavement_color,True)
# The roof photo did not establish lane count. The thin visual edge on the
# two mapped ramps follows arc-length offsets, and fades before the plaza.
mark_shapes=[]
for oid in ramps:
    line=road_paths[oid]
    plaza_s=line.project(Point(20252,-5972))
    for a1,b1 in ((0,plaza_s-38),(plaza_s+38,line.length)):
        if b1-a1<6:continue
        segment=substring(line,a1,b1)
        offset=segment.offset_curve(2.75,join_style='round')
        mark_shapes.append(offset.buffer(.065,cap_style='flat').intersection(roads_shape.buffer(-.25)).intersection(roi.buffer(-2)))
road_marks=unary_union(mark_shapes)
create('DongToll_White_Edge_Only',road_marks,3,lambda x,y:ramp_deck(x,y)+.045,mark)
# The old road sampled the hillside unevenly, so several fixture feet
# begin 1–4m from the corrected deck. Keep their XY and case dimensions.
with bpy.data.libraries.load(str(toll_file.resolve()),link=False) as (ss,tt):
    tt.collections=[name for name in ss.collections if 'dong-toll' in name]
assert len(tt.collections)==1
old=tt.collections[0]
scene.collection.children.link(old)
bpy.context.view_layer.update()
pick=('섬과 방호턱','수납 부스','섬 보호장치','차로 시선유도 표식','캐노피 받침')
old_members=[q for q in old.all_objects if q and q.type=='MESH']
theta=math.radians(roof['acrossAngleDeg'])
ox,oy=roof_area.centroid.x,roof_area.centroid.y
def split_booth(p):
    return (p.x-ox)*math.cos(theta)+(p.y-oy)*math.sin(theta)>0
def wp(ob):
    return [ob.matrix_world@k.co*1000 for k in ob.data.vertices]
islands=next(o for o in old_members if '섬과 방호턱' in o.name)
shifts={}
for side in (False,True):
    vs=[p for p in wp(islands) if split_booth(p)==side]
    assert len(vs)==8
    x=sum(p.x for p in vs)/len(vs)
    y=sum(p.y for p in vs)/len(vs)
    shifts[side]=ramp_deck(x,y)-min(p.z for p in vs)-.08
    assert -3 < shifts[side] < 3

fixture_count=0
for q in old_members:
    if not any(n in q.name for n in pick):continue
    vs=wp(q)
    canopy='캐노피 받침' in q.name
    if canopy:
        assert len(vs)==32
        for j in range(0,len(vs),8):
            pts=vs[j:j+8]
            x=sum(p.x for p in pts)/8;y=sum(p.y for p in pts)/8
            foot=ramp_deck(x,y)-.08
            assert forecourt.covers(Point(x,y)) and foot<max(v.z for v in pts)-3
            for p in pts:
                if p.z<max(v.z for v in pts)-.1:p.z=foot
    else:
        for p in vs:p.z+=shifts[split_booth(p)]
    name='DongToll_Canopy_Grounded_Columns' if canopy else 'DongToll_Fixture_'+str(fixture_count)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([((p.x-20252)*.001,(p.y+5972)*.001,p.z*.001) for p in vs],[],
                     [tuple(f.vertices) for f in q.data.polygons]);mesh.update()
    copy=bpy.data.objects.new(name,mesh);copy['unchanged_plan_fixture']=q.name
    asset.objects.link(copy);copy.location=(20.252,-5.972,0)
    for m in q.data.materials:mesh.materials.append(m)
    fixture_count+=1
assert fixture_count==7
for q in list(old.all_objects):
    if q:bpy.data.objects.remove(q,do_unlink=True)
bpy.data.collections.remove(old)

# Embedded local 3D approach geometry only. Road sources and exact policy are
# checked by the build, not inferred from node names in an arbitrary GLB.
scene.unit_settings.system='METRIC'
scene['terrain_source']=a['originalDSM']
scene['height_warning']='Visual geometry; road elevations, lane count, and engineering details are not surveyed.'
scene['area_metres']=list(a['rect'])
bpy.ops.wm.save_as_mainfile(filepath=str((out/'dong-toll-approach.blend').resolve()),compress=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str((out/'dong-toll-approach-raw.glb').resolve()),use_selection=True,export_format='GLB',export_extras=True)
seam_terrain=[abs(z-original(x,y)[0]) for x,y,z in dirt[2] if rim(x,y)<.00005]
seam_road=[abs(z-approach_source(x,y)) for x,y,z in pavement[2] if rim(x,y)<.00005]
earthwork=roads_shape.buffer(4,quad_segs=3).intersection(roi).simplify(.25,preserve_topology=True)
planting=[{'outer':[[round(x,2),round(y,2)] for x,y in p.exterior.coords],
           'holes':[[[round(x,2),round(y,2)] for x,y in ring.coords] for ring in p.interiors]} for p in shape_parts(earthwork)]
proof={'keptSurfaceWays':list(road_paths),'excludedBelowGradeWays':[1010955828],'assumedLaneCount':None,
       'rect':[round(t*.001,5) for t in (xmin,-ymax,xmax,-ymin)],
       'mesh':{'topTriangles':pavement[1]+dirt[1],
         'roadTriangles':pavement[1],'terrainTriangles':dirt[1],
         'terrainSeamVertices':len(seam_terrain),'roadSeamVertices':len(seam_road),
         'maxTerrainSeamErrorM':max(seam_terrain),'maxRoadSeamErrorM':max(seam_road),
         'innerPlazaSlope':math.hypot(.009,.008),
         'groundedFixtureMeshes':fixture_count,'plazaSquareMetres':round(forecourt.area,2),'roadSquareMetres':round(roads_shape.area,2)},
        'planting':planting}
(out/'metrics.json').write_text(json.dumps(proof,ensure_ascii=False,separators=(',',':'))+'\n')
