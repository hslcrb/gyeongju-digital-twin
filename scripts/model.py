"""Build an editable Blender master, two verification renders and its web GLB."""
import bpy
import json
import gzip
import math
import sys
import os
if "BLENDER_VENDOR" in os.environ:
    sys.path.insert(0,os.environ["BLENDER_VENDOR"])
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import contains_xy

params=sys.argv[sys.argv.index('--')+1:]
src,out=map(Path,params[:2])
out.mkdir(parents=True,exist_ok=True)
s=json.loads(gzip.decompress(src.read_bytes()) if src.suffix=='.gz' else src.read_bytes())
g=s['grid']; heights=g['heights']; rows=len(heights); cols=len(heights[0])
step=g['step']; xmin=g['x']; ymin=g['y']
bounds=unary_union([Polygon(poly[0],poly[1:]).buffer(0) for poly in s['polygons']])

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
def coll(name):
    o=bpy.data.collections.new(name)
    scene.collection.children.link(o)
    return o
surface=coll('01 · 경주 전체 지형과 동해')
routes=coll('02 · 시 경계와 교통')
district=coll('03 · 황리단길 골목과 건물')
features=coll('04 · 실제 위치와 개념 모델')
studio=coll('05 · 확인용 조명과 카메라')

def material(name,c):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*c,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1)
    bs.inputs['Roughness'].default_value=.87
    return m

def mesh(name,verts,faces,mat,collection):
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    me.update()
    ob=bpy.data.objects.new(name,me)
    collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

def h(x,y):
    col=max(0,min(cols-1.001,(x-xmin)/step)); row=max(0,min(rows-1.001,(y-ymin)/step))
    i,j=int(col),int(row); u,v=col-i,row-j
    a,b,c,d=heights[j][i],heights[j][i+1],heights[j+1][i],heights[j+1][i+1]
    # Interpolate the same two triangles Blender renders, not a different height surface.
    return a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v

S=.001
EX=2.0
def v(x,y,z): return (x*S,y*S,z*S)
def p(x,y,offset=0):return v(x,y,h(x,y)*EX+offset)
terrain_mat=material('표고·경계 시각화',(0.19,.33,.16))
nodes=terrain_mat.node_tree.nodes
c=nodes.new('ShaderNodeVertexColor'); c.layer_name='terrain'
terrain_mat.node_tree.links.new(c.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
vs=[]; colors=[]
for j,line in enumerate(heights):
    for i,z in enumerate(line):
        x,y=xmin+i*step,ymin+j*step
        vs.append(v(x,y,z*EX))
        inside=contains_xy(bounds,x,y)
        # A 0 m coastal sample is a DEM surface, not a depth estimate.
        if z<=0.2 and x>20500:
            color=(.035,.18,.26)
        else:
            t=max(0,min(1,(max(0,z)/920)**.64))
            color=(.25-.12*t,.37-.16*t,.20-.05*t) if inside else (.15-.05*t,.21-.07*t,.16-.05*t)
            if inside and abs(x)<1600 and abs(y)<1000: color=(.29,.31,.22)
        colors.append((*color,1))
fs=[]
for j in range(rows-1):
    for i in range(cols-1):
        a=j*cols+i;b=a+1;c=a+cols;d=c+1
        fs.extend([(a,b,d),(a,d,c)])
o=mesh('경주시 전역 · Copernicus DSM',vs,fs,terrain_mat,surface)
ca=o.data.color_attributes.new(name='terrain',type='FLOAT_COLOR',domain='POINT')
ca.data.foreach_set('color',[x for rgba in colors for x in rgba])
for f in o.data.polygons: f.use_smooth=True
# Water is a separate tinted sheet beyond the eastern shore. No invented bathymetry.
water=material('동해 표면',(.026,.19,.29))
maxx=xmin+(cols-1)*step
mesh('동해 수평면',[v(21000,ymin,-.8),v(maxx+12000,ymin,-.8),v(maxx+12000,ymin+(rows-1)*step,-.8),v(21000,ymin+(rows-1)*step,-.8)],[(0,1,2,3)],water,surface)

def strips(name, lines, width, dz, mat, collection):
    vertices=[]; faces=[]
    for line in lines:
        for a,b in zip(line,line[1:]):
            dx,dy=b[0]-a[0],b[1]-a[1]
            d=math.hypot(dx,dy)
            if d<.05: continue
            # More samples prevent long map segments from cutting through slopes.
            n=max(1,math.ceil(d/(65 if width>30 else 28)))
            nx,ny=-dy/d*width*.5,dx/d*width*.5
            start=len(vertices)
            for j in range(n+1):
                x,y=a[0]+dx*j/n,a[1]+dy*j/n
                z=max(h(x,y), h(x+nx,y+ny), h(x-nx,y-ny))*EX+dz
                vertices.extend([v(x+nx,y+ny,z),v(x-nx,y-ny,z)])
                if j:
                    q=start+2*j
                    faces.append((q-2,q-1,q+1,q))
    if faces: return mesh(name,vertices,faces,mat,collection)

for oid,xy in s.get('waters',[]):
    if len(xy)<3:continue
    poly=Polygon(xy)
    if not poly.is_valid or not bounds.covers(poly.representative_point()):continue
    ring=xy if poly.exterior.is_ccw else list(reversed(xy))
    # The DSM reports the lake surface; sample at its centroid to avoid banks.
    z=h(*poly.centroid.coords[0])*EX+1.5
    points=[Vector((*q,0)) for q in ring]
    tris=[tuple(vv for vv in t) for t in tessellate_polygon([points])]
    mesh('수역 '+str(oid),[v(*q,z) for q in ring],tris,water,surface)

outline=material('행정 경계 / 금색',(.91,.64,.28))
strips('경주시 외곽선', [r for poly in s['polygons'] for r in poly],46,9,outline,routes)
groups={}
for kind,oid,pts in s['paths']:
    if len(pts)<2: continue
    line=LineString(pts).intersection(bounds)
    segments=[line] if line.geom_type=='LineString' else [x for x in getattr(line,'geoms',[]) if x.geom_type=='LineString']
    groups.setdefault(kind,[]).extend([list(x.coords) for x in segments if not x.is_empty])
for kind,items in groups.items():
    width,offset,color={
        'motorway':(25,2.5,(.69,.47,.22)),'motorway_link':(13,2.7,(.65,.44,.21)),
        'trunk':(19,2.3,(.61,.49,.31)),'primary':(15,2.1,(.62,.54,.41)),
        'secondary':(11,1.7,(.56,.50,.42)),'rail':(9,3.5,(.42,.30,.27))}.get(kind,(5,.25,(.29,.26,.22)))
    strips(kind,items,width,offset,material(kind,color),routes if width>=9 else district)

wall=material('벽면 · 황토와 석회',(.62,.47,.32))
roof=material('기와 · 회청색',(.10,.13,.14))
wall_modern=material('현대 벽체 · 차분한 미색',(.49,.46,.39))
stone=material('유산 표지 · 석재',(.46,.37,.25))
wood=material('관문·교량 · 목재',(.37,.14,.075))
roof_green=material('관문·교량 · 어두운 기와',(.08,.16,.145))
field=material('고분 · 잔디',(.22,.37,.13))
asphalt=material('요금소 · 아스팔트',(.065,.069,.068))
lane_paint=material('요금소 · 백색 도색',(.72,.68,.55))
neutral=material('요금소 · 석재 기단',(.37,.38,.36))
booth=material('요금소 · 부스 유리색',(.13,.24,.26))
beams=material('요금소 · 캐노피 목재',(.25,.098,.046))

def box(name,x,y,z,dx,dy,dz,mat,collection,rot=0):
    vx=[]
    for xx,yy,zz in [(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
        a,b=xx*dx/2,yy*dy/2
        vx.append(v(x+a*math.cos(rot)-b*math.sin(rot), y+a*math.sin(rot)+b*math.cos(rot),z+zz*dz))
    return mesh(name,vx,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,collection)

def hip(name,x,y,z,dx,dy,rise,mat,collection,rot=0):
    def r(a,b,c): return v(x+a*math.cos(rot)-b*math.sin(rot),y+a*math.sin(rot)+b*math.cos(rot),z+c)
    verts=[r(-dx/2,-dy/2,.27),r(dx/2,-dy/2,.27),r(dx/2,dy/2,.27),r(-dx/2,dy/2,.27),
           r(-dx*.28,0,rise),r(dx*.28,0,rise)]
    return mesh(name,verts,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],mat,collection)

def eaved_roof(name,x,y,z,dx,dy,rise,rotation):
    n=16
    verts=[];fs=[]
    profile=[(-.5,.26),(-.34,.12),(-.19,.53),(0,1),(.19,.53),(.34,.12),(.5,.26)]
    for j in range(n+1):
        t=2*j/n-1
        for w,height in profile:
            a=t*dx*.5*(1-.47*height)
            b=w*dy
            f=height*rise + abs(t)**4*(.48*(1-height)+.13)
            verts.append(v(x+a*math.cos(rotation)-b*math.sin(rotation),y+a*math.sin(rotation)+b*math.cos(rotation),z+f))
        if j:
            for k in range(len(profile)-1):
                i=j*len(profile)+k
                fs.append((i-len(profile),i,i+1,i+1-len(profile)))
    o=mesh(name,verts,fs,roof_green,features)
    for f in o.data.polygons: f.use_smooth=True
    return o

def footprint(oid,levels,points):
    poly=Polygon(points)
    if not poly.is_valid or poly.area<11 or not bounds.covers(poly.representative_point()):return
    x,y=poly.centroid.coords[0]
    z=min(h(*pt) for pt in points)*EX-.45
    top=max(h(*pt) for pt in points)*EX+levels*3.0
    nv=len(points)
    order=points if poly.exterior.is_ccw else list(reversed(points))
    verts=[v(*q,z) for q in order]+[v(*q,top) for q in order]
    flat=[Vector((*q,0)) for q in order]
    faces=[(i,(i+1)%nv,(i+1)%nv+nv,i+nv) for i in range(nv)]
    faces += [tuple(q+nv for q in tri) for tri in tessellate_polygon([flat])]
    old=abs(x)<680 and -520<y<540 and levels<3
    mesh('외곽 '+str(oid),verts,faces,wall if old else wall_modern,district)
    # Approximate ridge only for near-rectangular one/two-story buildings. Not a roof survey.
    rect=list(poly.minimum_rotated_rectangle.exterior.coords)[:4]
    edge=[(rect[(i+1)%4][0]-rect[i][0],rect[(i+1)%4][1]-rect[i][1]) for i in range(4)]
    dim=sorted((math.hypot(*q),q) for q in edge)
    if old and poly.area / max(1,dim[0][0]*dim[-1][0])>.79:
        long,axis=dim[-1]; short=dim[0][0]
        hip('기와형 추정 '+str(oid),x,y,top-.08,long*1.035,short*1.04,min(3.3,short*.27),roof,district,math.atan2(axis[1],axis[0]))
for record in s['footprints']: footprint(*record)

def round_shape(name,x,y,z,profile,mat,n=32):
    verts=[v(x+r*math.cos(2*math.pi*k/n),y+r*math.sin(2*math.pi*k/n),z+a) for a,r in profile for k in range(n)]
    faces=[tuple(range((len(profile)-1)*n,len(profile)*n))]
    for j in range(len(profile)-1):
        for k in range(n):
            i=j*n+k; t=j*n+(k+1)%n
            faces.append((i,t,t+n,i+n))
    ob=mesh(name,verts,faces,mat,features)
    for f in ob.data.polygons[1:]: f.use_smooth=True
    return ob

for place in s['places']:
    x,y=place['xy']
    if not bounds.buffer(80).covers(Point(x,y)):
        print('Marker outside city:',place['id'])
    z=h(x,y)*EX
    id=place['id']
    if id=='toll':
        rot=math.radians(place.get('bearing',90))
        def loc(a,b):return x+a*math.cos(rot)-b*math.sin(rot), y+a*math.sin(rot)+b*math.cos(rot)
        # The lane widths and cubicles are unmeasured visual cues, not traffic plans.
        def level(a,b,offset=0):
            xx,yy=loc(a,b)
            return v(xx,yy,h(x,y)*EX+3.1+b*.014+offset)
        cs=[(-15,-85),(17,-85),(29,-35),(29,35),(17,85),(-15,85),(-29,35),(-29,-35)]
        mesh('요금소 포장 광장과 테이퍼',[level(a,b) for a,b in cs],[tuple(range(len(cs)))],asphalt,features)
        def lane(a,b):
            pts=[(a-.085,b),(a+.085,b),(a+.085,b+4.5),(a-.085,b+4.5)]
            mesh('개념 차선 표시',[level(i,j,.055) for i,j in pts],[(0,1,2,3)],lane_paint,features)
        for i in range(-4,5):
            a,b=loc(i*6.4,0)
            box('요금소 기둥',a,b,z,.64,1.25,6.5,wood,features,rot)
            box('요금소 기둥 기단',a,b,z+3.13,1.16,2.12,.52,neutral,features,rot)
            if -4<i<4:
                box('요금 부스',a,b,z+3.43,1.9,2.4,1.9,booth,features,rot)
            for y0 in (-44,-30,-15,15,30,44):
                lane(i*6.4,y0)
        box('경주 요금소 횡단 캐노피',x,y,z+6.43,59,7.4,.72,beams,features,rot)
        eaved_roof('경주 요금소 · 중앙 기와 관문 개념형',x,y,z+7.12,33,12,4.2,rot)
        for a in (-22.1,22.1):
            xx,yy=loc(a,0)
            eaved_roof('경주 요금소 · 측면 지붕',xx,yy,z+7.05,16,9,2.5,rot)
    elif id=='cheomseongdae':
        box('첨성대 하부 사각 받침',x,y,z,5.4,5.4,.6,stone,features)
        round_shape('첨성대 · 병형 외곽',x,y,z+.6,[(0,2.28),(2,2.0),(4.3,1.62),(6.8,1.46),(8,1.42)],stone)
        box('첨성대 상부 정자석 개념',x,y,z+8.6,2.9,2.9,.75,stone,features)
    elif id=='daereungwon':
        # Multiple mounds indicate topography of a tumulus park, not individual surveyed rings.
        for k,(dx,dy,r) in enumerate([(-47,3,29),(-1,53,20),(58,10,36),(38,-70,34),(-71,-62,22)]):
            round_shape('대릉원 고분 개념 '+str(k+1),x+dx,y+dy,h(x+dx,y+dy)*EX-1,
                         [(0,r),(.15*r,r*.94),(.34*r,r*.74),(.48*r,r*.47),(.54*r,.04)],field)
    elif id in {'woljeonggyo','bulguksa','donggung'}:
        length=64 if id=='woljeonggyo' else 24
        box(place['name']+' 하부',x,y,z,length,8,2.5,stone,features)
        box(place['name']+' 목가구 개념',x,y,z+2.5,length,6,3.2,wood,features)
        hip(place['name']+' 기와 지붕 개념',x,y,z+5.6,length+2,9,3.0,roof_green,features)
    elif id=='station':
        box('경주역 역동 개념',x,y,z,78,31,8,wall_modern,features)
        hip('경주역 지붕 개념',x,y,z+8,82,32,5,roof,features)

world=scene.world or bpy.data.worlds.new('World')
scene.world=world
world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.43,.54,.66,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.58

sun_data=bpy.data.lights.new('동남쪽 낮빛','SUN')
sun_data.energy=2.15
sun=bpy.data.objects.new('동남쪽 낮빛',sun_data);studio.objects.link(sun)
sun.rotation_euler=(math.radians(29),math.radians(-31),math.radians(-35))
camera=bpy.data.objects.new('검산 카메라',bpy.data.cameras.new('경주'))
studio.objects.link(camera);scene.camera=camera
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples=24
scene.render.resolution_x=1280;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=89
def camera_at(target,delta,scale):
    camera.location=Vector(target)+Vector(delta)
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type='ORTHO'
    camera.data.ortho_scale=scale
    camera.data.clip_start=.00025
    camera.data.clip_end=300
camera_at((2.2,3.1,0),(26,-49,73),102)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju.blend'),compress=True)
# The master above keeps individual buildings editable. Batch the web export
# only, so each material does not require one draw call per building.
batches={}
for ob in list(district.objects)+list(features.objects):
    if ob in list(features.objects) and not ob.name.startswith(('개념 차선','요금 부스','요금소 기둥')):continue
    batches.setdefault((ob.users_collection[0].name,ob.data.materials[0].name), []).append(ob)
for (collection,mat),items in batches.items():
    if len(items)<2: continue
    bpy.ops.object.select_all(action='DESELECT')
    for ob in items:ob.select_set(True)
    bpy.context.view_layer.objects.active=items[0]
    bpy.ops.object.join()
    items[0].name=('황리단길 묶음 · ' if collection==district.name else '요금소 묶음 · ')+mat
bpy.ops.object.select_all(action='DESELECT')
for layer in (surface,routes,district,features):
    for ob in layer.objects: ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju.glb'),export_format='GLB',use_selection=True,export_attributes=False,export_apply=True)
if '--render' in params:
    scene.render.filepath=str(out/'gyeongju-overview.jpg');bpy.ops.render.render(write_still=True)
    for id,delta,scale in [('hwangridan',(.55,-.85,.63),1.05),('toll',(.103,.071,.046),.151)]:
        place=next((q for q in s['places'] if q['id']==id),None)
        if not place: continue
        x,y=place['xy'];camera_at(p(x,y,5),delta,scale)
        scene.render.filepath=str(out/('gyeongju-'+id+'.jpg'));bpy.ops.render.render(write_still=True)
