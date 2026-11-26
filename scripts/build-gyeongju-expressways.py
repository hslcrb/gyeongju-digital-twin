"""Build editable closed-scale expressway geometry from OSM and the project DSM."""
import bpy,sys,math,gzip,json,collections
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];rd,dem,out=map(Path,args[:3]);out.mkdir(parents=True,exist_ok=True)
R=json.load(gzip.open(rd,'rt')); G=json.load(gzip.open(dem,'rt'))['grid']
H=G['heights']; D=G['step']
def z(x,y):
    u=max(0.,min(len(H[0])-1.000001,(x-G['x'])/D))
    v=max(0.,min(len(H)-1.000001,(y-G['y'])/D))
    i,j=int(u),int(v);a,b=u-i,v-j
    v00,v10,v01,v11=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
    return 2*(v00+(v10-v00)*a+(v11-v10)*b if a>=b else v00+(v11-v01)*a+(v01-v00)*b)
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
def coll(n):x=bpy.data.collections.new(n);scene.collection.children.link(x);return x
export=coll('01 · 선형과 차로를 분리한 고속도로 체적')
context=coll('02 · 실제 DSM · Blender 참고 전용')
rig=coll('03 · 검증용 카메라와 조명')
def mat(n,c,rough=.83):
    m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough
    return m
M={
 'road':mat('Expressway rough asphalt',(.059,.063,.067)),
 'bridge':mat('Expressway bridge asphalt',(.072,.075,.078)),
 'shoulder':mat('Expressway asphalt shoulders',(.096,.102,.106)),
 'edge':mat('Expressway edge lines, white',(.68,.69,.65)),
 'lane':mat('Expressway lane lines, white',(.67,.68,.64)),
 'side':mat('Expressway pavement section',(.034,.039,.043)),
 'railing':mat('Expressway concrete parapet, tagged bridges',(.31,.32,.30)),
 'context':mat('Copernicus DSM GLO-30, context only',(.23,.32,.19)),
}
class B:
    def __init__(self):self.vertices=[];self.faces=[];self.mi=[]
    def push(self,v,f,material):
        n=len(self.vertices);self.vertices.extend(v)
        self.faces.extend(tuple(n+i for i in k) for k in f);self.mi.extend(material)
    def draw(self,name,g):
        if not self.faces:return None
        me=bpy.data.meshes.new(name);me.from_pydata([tuple(v/1000 for v in p) for p in self.vertices],[],self.faces);me.update()
        ob=bpy.data.objects.new(name,me);g.objects.link(ob)
        paths=list(dict.fromkeys(self.mi));ids={v:i for i,v in enumerate(paths)}
        for k in paths:me.materials.append(M[k])
        for p,k in zip(me.polygons,self.mi):p.material_index=ids[k]
        return ob
def stations(raw,width,bridge):
    points=[];raw=[p for i,p in enumerate(raw) if not i or math.dist(p,raw[i-1])>.02]
    for a,b in zip(raw,raw[1:]):
        n=math.ceil(math.dist(a,b)/19)
        for j in range(n):
            t=j/n;points.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
    if raw:points.append(tuple(raw[-1]))
    if len(points)<2:return []
    if not bridge:
        refined=[points[0]]
        def refine(a,b,d=0):
            length=math.dist(a,b);nx,ny=-(b[1]-a[1])/length,(b[0]-a[0])/length
            mid=((a[0]+b[0])*.5,(a[1]+b[1])*.5)
            err=0.
            for t in (.24,.5,.76):
                xx,yy=a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])
                for side in (-width*.5,0,width*.5):
                    f=z(a[0]+side*nx,a[1]+side*ny)*(1-t)+z(b[0]+side*nx,b[1]+side*ny)*t
                    err=max(err,abs(z(xx+side*nx,yy+side*ny)-f))
            if err>.075 and d<6 and length>.28:refine(a,mid,d+1);refine(mid,b,d+1)
            else:refined.append(b)
        for a,b in zip(points,points[1:]):refine(a,b)
        points=refined
    return points
def unit(a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];m=math.hypot(dx,dy);return -dy/m,dx/m
def roadgeom(way):
    lanes=way['lanes']; link=way['highway']=='motorway_link'; bridge=way['shape']=='bridge'
    fallback=4.8 if link else 9.1
    lane=3.3 if link else 3.5
    # The statutory design-reference widths are not surveyed widths of these ways.
    width=way['width'] or ((lane*lanes)+(1.65 if link or bridge else 2.55) if lanes else fallback)
    pts=stations(way['p'],width,bridge)
    if len(pts)<2:return
    cumulative=[0.]
    for a,b in zip(pts,pts[1:]):cumulative.append(cumulative[-1]+math.dist(a,b))
    half=width*.5;laneArea=min(half-.47,lanes*lane*.5 if lanes else half-.73)
    thickness=1.0 if bridge else .63
    profiles=[]
    for i,((x,y),dist) in enumerate(zip(pts,cumulative)):
        a=unit(pts[i-1],pts[i]) if i else unit(*pts[:2])
        b=unit(pts[i],pts[i+1]) if i+1<len(pts) else a
        m=math.hypot(a[0]+b[0],a[1]+b[1]); nx,ny=((a[0]+b[0])/m,(a[1]+b[1])/m) if m>1e-6 else b
        skew=min(1.18,1/max(.85,nx*b[0]+ny*b[1]))
        surface=[]
        for side in [-half,-laneArea,0,laneArea,half]:
            X,Y=x+nx*side*skew,y+ny*side*skew
            anchor=.34+z(X,Y)
            if bridge and i:
                g=.34+z(*pts[0])+(z(*pts[-1])-z(*pts[0]))*dist/cumulative[-1]
                anchor=g+max(0,min(.8,math.sin(math.pi*dist/cumulative[-1])*.8))
            surface.append((X,Y,anchor+.026*(1-abs(side)/half)))
        profiles.append(surface)
    v=[];f=[]; ms=[]
    for prof in profiles:
        v.extend(prof);v.extend((x,y,z-thickness) for x,y,z in reversed(prof))
    core='bridge' if bridge else 'road'
    for i in range(1,len(profiles)):
        j=i*10
        for k in range(10):
            # Road sides and bottom remain genuinely closed.
            f.append((j-10+k,j+k,j+(k+1)%10,j-10+(k+1)%10))
            ms.append(('shoulder' if k in (0,3) else core) if k<4 else 'side')
    f.extend((tuple(range(10)),tuple(reversed(range(len(v)-10,len(v))))));ms.extend(('side','side'))
    # Only OSM-tagged multiple lanes get count-specific separators. Surface widths in meters are approximated.
    marksV=[];marksF=[];marksM=[]
    def station(s):
        i=max(0,min(len(cumulative)-2,__import__('bisect').bisect_right(cumulative,s)-1))
        q=(s-cumulative[i])/(cumulative[i+1]-cumulative[i]);a,b=profiles[i],profiles[i+1]
        return [tuple((1-q)*v+q*w for v,w in zip(u,v)) for u,v in zip(a,b)]
    def line(offset,s0,s1,material,ww):
        if s1-s0<.18:return
        ss=[s0]+[s for s in cumulative if s0<s<s1]+[s1]
        start=len(marksV)
        for s in ss:
            p=station(s);offs=[-half,-laneArea,0.,laneArea,half]
            for side in (offset-ww*.5,offset+ww*.5):
                i=max(0,min(3,__import__('bisect').bisect_right(offs,side)-1));q=(side-offs[i])/(offs[i+1]-offs[i])
                pt=[p[i][j]*(1-q)+p[i+1][j]*q for j in range(3)];pt[2]+=.052
                marksV.append(tuple(pt))
        for i in range(1,len(ss)):
            j=start+i*2;marksF.append((j-2,j,j+1,j-1));marksM.append(material)
    total=cumulative[-1]
    if total>6:
        for offset in (-laneArea,laneArea):line(offset,.6,total-.6,'edge',.15)
    if lanes and lanes>1 and total>25:
        for idx in range(1,lanes):
            offset=laneArea*(2*idx/lanes-1)
            for tick in range(7,math.ceil(total-5),20):line(offset,tick,min(tick+7,total-4),'lane',.17)
    return (v,f,ms),(marksV,marksF,marksM)

batches=collections.defaultdict(B); counts=collections.Counter()
for w in R['ways']:
    if w['shape']=='tunnel':continue
    geometry=roadgeom(w)
    if not geometry:continue
    r=w['route'].replace('-','_')
    title='Bridge' if w['shape']=='bridge' else 'Ramp' if w['shape']=='ramp' else 'Main'
    batches[(title,r)].push(*geometry[0]);batches[('Marking',r)].push(*geometry[1]);counts[title]+=1

for (shape,route),b in batches.items():
    ob=b.draw('Expressway_'+shape+'_'+route,export)
    if ob:
        ob['attribution']='© OpenStreetMap contributors / ODbL 1.0'
        ob['routeRef']=route
        ob['limitations']='Approximate grade and shoulders; no survey, inferred barriers or toll layout'
print('Expressway emitted links',dict(counts))
# Real background DSM in the master/renders only; excludes duplicate roads.
contextB=B()
vs=[(G['x']+i*D,G['y']+j*D,h*2) for j,r in enumerate(H) for i,h in enumerate(r)]
w=len(H[0]); f=[]
for j in range(len(H)-1):
    for i in range(w-1):
        p=j*w+i;f.extend([(p,p+1,p+w+1),(p,p+w+1,p+w)])
contextB.push(vs,f,['context']*len(f));b=contextB.draw('Copernicus_DSM_Expressway_Reference',context)
for p in b.data.polygons:p.use_smooth=True
def rigob(n,d):o=bpy.data.objects.new(n,d);rig.objects.link(o);return o
sun=rigob('Verification daylight',bpy.data.lights.new('Verification daylight','SUN'));sun.data.energy=2.5;sun.rotation_euler=(.55,-.61,-.42);sun.data.angle=.15
world=bpy.data.worlds.new('Verification sky');world.use_nodes=True;scene.world=world
world.node_tree.nodes.get('Background').inputs[0].default_value=(.42,.60,.77,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.59
cams={}
for n,x,y,dx,dy,dz,mm in [
 ('gyeongju-ic',-1800.,-2300.,430.,-530.,300.,40),
 ('seo-gyeongju-ic',-11524.,961.3,520.,-690.,390.,36),
 ('dong-gyeongju-ic',20251.4,-5973.1,630.,-580.,400.,36),
]:
    camera=rigob(n,bpy.data.cameras.new(n));camera.location=Vector(((x+dx)/1000,(y+dy)/1000,(z(x,y)+dz)/1000))
    camera.rotation_euler=(Vector((x/1000,y/1000,z(x,y)/1000))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.clip_start=.0002;camera.data.clip_end=180.;camera.data.lens=mm;cams[n]=camera
scene.camera=next(iter(cams.values()));scene.render.engine='CYCLES';scene.cycles.samples=19;scene.cycles.use_denoising=False
scene.render.resolution_x=1200;scene.render.resolution_y=720;scene.render.image_settings.file_format='JPEG'
scene['description']='Expressway mainlines, ramps and bridges from actual mapped OSM centerways; tunnels kept in metadata, not fabricated on the surface.'
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gyeongju-expressways.blend').resolve()),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in export.objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((out/'gyeongju-expressways.glb').resolve()),export_format='GLB',use_selection=True,export_apply=True,export_extras=True)
if '--render' in args:
    for n,cam in cams.items():
        scene.camera=cam;scene.render.filepath=str((out/f'expressway-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
