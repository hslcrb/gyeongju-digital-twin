"""National Gyeongju Museum: four independently editable, geographically aligned exteriors."""
import argparse,gzip,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
from mathutils.geometry import tessellate_polygon

root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('out',type=Path)
p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
grid=json.load(gzip.open(root/'data/gyeongju-scene.json.gz'))['grid'];H=grid['heights']
raw=json.loads((root/'data/gyeongju-museum-footprints.odbl.json').read_text())
def height(x,y):
    u=(x-grid['x'])/grid['step'];v=(y-grid['y'])/grid['step'];i,j=math.floor(u),math.floor(v);u,v=u-i,v-j
    A,B=H[j][i:i+2];C,D=H[j+1][i:i+2]
    return 2*(A+(B-A)*u+(D-B)*v if u>=v else A+(D-C)*u+(C-A)*v)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(47721)
base=(1524,-316,108.)
colors={
 'stone':(.53,.520,.490),'stone_light':(.64,.613,.556),'stone_dark':(.379,.366,.328),'trim':(.747,.719,.657),
 'wall':(.47,.452,.409),'brick':(.278,.209,.168),'brick_dark':(.172,.131,.098),'brick_warm':(.342,.246,.175),
 'roof':(.067,.072,.084),'tile':(.094,.097,.108),'roof_edge':(.151,.156,.163),
 'glass':(.085,.157,.167),'window_dark':(.042,.078,.086),'metal':(.184,.217,.217),
 'pavers':(.40,.334,.253),'pavers_warm':(.406,.302,.232),'soil':(.194,.231,.119),
 'warning':(.583,.446,.144),'sign':(.688,.626,.496)
}
materials={}
for k,r in colors.items():
    m=bpy.data.materials.new(k);m.diffuse_color=(*r,1);m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*r,1)
    b.inputs['Roughness'].default_value=.34 if k=='glass' else .82
    materials[k]=m
font=bpy.data.fonts.load(str(a.font)) if a.font.is_file() else None
cube=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
root_scene=bpy.data.objects.new('Museum context · local origin',None);scene.collection.objects.link(root_scene)
stored=[]
class Hall:
    def __init__(self,r):
        self.r=r;self.u=r['axes'];cx,cy=r['center'];self.world=(cx,cy,height(cx,cy))
        self.w,self.d=r['width'],r['depth'];self.b={}
        self.c=bpy.data.collections.new(r['name']+' · mapped exterior');scene.collection.children.link(self.c)
        self.root=bpy.data.objects.new(r['node'],None);self.c.objects.link(self.root);self.root.parent=root_scene
        self.root.location=Vector(self.world)-Vector(base)
        self.root.rotation_euler.z=math.atan2(self.u[1],self.u[0])
        self.root['osmWay']=r['osm'];self.root['photo_reference_only']=r['photo']
        self.root['uncertainty']='Current dimensional survey and rear elevation not verified.'
    def parts(self,g,k,ps,fs):
        v,f=self.b.setdefault((g,k),([],[]));off=len(v);v.extend(ps);f.extend(tuple(off+j for j in q) for q in fs)
    def face(self,g,k,v):self.parts(g,k,list(v),[range(len(v))])
    def box(self,g,k,x,y,z,w,d,h):
        self.parts(g,k,[(x+w*u/2,y+d*v/2,z+h*t) for t in (0,1) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],cube)
    def round(self,g,k,x,y,z,rows,n=10):
        v=[(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n),z+h) for h,r in rows for i in range(n)]
        L=len(rows)-1
        f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(L) for i in range(n)]
        self.parts(g,k,v,f+[tuple(range(n-1,-1,-1)),tuple(range(L*n,(L+1)*n))])
    def stairs(self,x,y,z,width,count,length):
        for i in range(count):
            dy=length/count
            self.box('stairs','stone_light' if i%3==0 else 'stone',x,y+dy*i,z,width,dy*1.03,.171*(i+1))
            self.box('stairs nosing','stone_dark',x,y+dy*i-dy*.47,z+.171*(i+1)-.035,width,.063,.045)
        for e in (-1,1):
            for i in (0,count//3,count*2//3,count-1):
                xx=x+e*(width/2-.23);yy=y+i*length/count;zz=z+.17*i
                self.round('stairs handrail','metal',xx,yy,zz,[(0,.036),(1.02,.036)],7)
            p=Vector((x+e*(width/2-.23),y,z+1.01));q=Vector((p.x,y+length,z+1.01+.171*count))
            v=(q-p); ob=self.box('rails','metal',p.x,(p.y+q.y)/2,(p.z+q.z)/2,.07,v.length,.07)
            for u in list(self.b.keys())[-1:]:
                vs,fs=self.b[u];mid=Vector((p.x,(p.y+q.y)/2,(p.z+q.z)/2+.032))
                rot=Matrix.Rotation(math.atan2(v.z,v.y),3,'X')
                for k in range(len(vs)-8,len(vs)):vs[k]=tuple(mid+rot@(Vector(vs[k])-mid))
    def hip(self,z,w,d,rise,ridge,turn,traditional=False):
        W,D=w/2,d/2;x_r=ridge/2
        def point(i,t,j):
            ring=[(-W,-D),(W,-D),(W,D),(-W,D)]
            inner=[(-x_r,0),(x_r,0),(x_r,0),(-x_r,0)]
            k=(i+1)%4
            l=Vector(ring[i]).lerp(Vector(ring[k]),t)
            q=Vector(inner[i]).lerp(Vector(inner[k]),t)
            s=l.lerp(q,j)
            zz=z+rise*(j**1.54)+turn*((abs(t-.5)*2)**4)*(1-j)**2
            return (s.x,s.y,zz)
        for i in range(4):
            div=max(10,math.ceil((w if i%2==0 else d)/(.47 if traditional else 2.4)))
            for k in range(div):
                u,v=k/div,(k+1)/div
                for j in range(6):
                    lo,hi=j/6,(j+1)/6
                    poly=[point(i,u,lo),point(i,v,lo),point(i,v,hi),point(i,u,hi)]
                    if Vector(poly[2]).almost_equal(Vector(poly[3])) if hasattr(Vector,'almost_equal') else poly[2]==poly[3]:
                        poly.pop()
                    self.face('hip roof','roof',poly)
                    if traditional and j<5 and k%2==0:
                        t=(u+v)/2
                        A=point(i,t,lo);B=point(i,t,hi)
                        self.face('tile course','tile',[(A[0]-.026,A[1]-.018,A[2]+.045),
                          (A[0]+.026,A[1]+.018,A[2]+.045),(B[0]+.026,B[1]+.018,B[2]+.045),(B[0]-.026,B[1]-.018,B[2]+.045)])
                A=point(i,u,0);B=point(i,v,0)
                self.face('bright eave fascia','trim',[(A[0],A[1],A[2]-.40),(B[0],B[1],B[2]-.40),B,A])
        if ridge>1:self.box('long roof ridge','roof_edge',0,0,z+rise,ridge,.30,.22)
    def glazing(self,y,z,width,height,parts):
        for i in range(parts):
            x=(i+.5)*width/parts-width/2;w=width/parts-.16
            self.box('deep glazing','window_dark',x,y,z,w,.14,height)
            self.box('glazing reflection','glass',x,y-.078,z+.10,w-.15,.035,height*.85)
            self.box('metal mullions','metal',x-w/2,y-.105,z,.10,.08,height)
    def lettering(self,name,y,z,scale):
        if not font:return
        f=bpy.data.curves.new(name,'FONT');f.body=name;f.font=font;f.size=scale;f.align_x='CENTER'
        f.extrude=.008;obj=bpy.data.objects.new(name,f);self.c.objects.link(obj)
        bpy.context.view_layer.update()
        e=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh()
        self.parts('public name inscription','sign',[(v.co.x,y-v.co.z,z+v.co.y) for v in me.vertices],[q.vertices[:] for q in me.polygons])
        e.to_mesh_clear();bpy.data.objects.remove(obj,do_unlink=True)
    def flush(self):
        for (g,k),(v,f) in self.b.items():
            me=bpy.data.meshes.new(self.r['node']+' '+g);me.from_pydata(v,[],f);me.validate(verbose=False);me.update()
            o=bpy.data.objects.new(self.r['node']+' '+g,me);o.parent=self.root;self.c.objects.link(o);me.materials.append(materials[k]);stored.append(o)

def history(h):
    W,D=h.w,h.d
    h.box('plinth','stone_dark',0,0,-.38,W*.91,D*.9,.70)
    h.box('recessed lower body','brick',0,D*.025,.13,W*.76,D*.72,3.64)
    h.box('recessed upper body','wall',0,D*.025,3.73,W*.73,D*.70,5.55)
    h.box('balcony slab','trim',0,0,3.25,W*.87,D*.85,.65)
    h.box('wide pale eave','trim',0,0,8.81,W*.98,D*.97,1.01)
    h.hip(9.8,W,D,4.5,W*.055,.27)
    for sign in (-1,1):
        for axis in (0,1):
            for i in range(11 if axis==0 else 9):
                f=i/(10 if axis==0 else 8)-.5
                x=W*.436*f*2 if axis==0 else sign*W*.431
                y=sign*D*.426 if axis==0 else D*.384*f*2
                if axis==1 and abs(f)>.49:continue
                h.round('stone colonnade','stone_light',x,y,0,[(0,.71),(.20,.66),(.39,.47),(8.69,.42),(8.79,.59)],12)
        for j in range(51):
            x=(j-25)*W*.0159
            h.box('balcony stone balusters','stone_light',x,sign*D*.421,3.9,.15,.23,.61)
        h.box('balcony cap','trim',0,sign*D*.421,4.5,W*.82,.31,.14)
    h.stairs(0,-D*.58,.03,W*.29,20,9.0)
    h.glazing(-D*.336,4.04,W*.53,2.72,11)
    h.glazing(-D*.374,.43,W*.43,2.08,9)
    h.lettering(h.r['name'],-D*.388,7.66,.97)

def special(h):
    W,D=h.w,h.d
    h.box('granite plinth','stone_dark',0,0,-.24,W*.93,D*.94,.78)
    h.box('low volume','brick',0,.15,.55,W*.78,D*.80,4.45)
    h.box('single fascia','trim',0,0,4.85,W*.95,D*.95,.49)
    h.hip(5.30,W,D,2.25,W*.28,.34,True)
    for i in range(7):
        x=(i-3)*W*.135
        h.round('front light columns','stone_light',x,-D*.436,.51,[(0,.49),(.27,.41),(4.16,.34),(4.30,.48)])
    h.stairs(0,-D*.50,.02,W*.27,6,2.95)
    h.glazing(-D*.402,.92,W*.32,3.12,6)
    h.lettering(h.r['name'],-D*.418,4.12,.58)

def art(h):
    W,D=h.w,h.d
    h.box('stone footing','stone_dark',0,0,-.18,W,D,.45)
    h.box('masonry first level','stone',0,0,.24,W*.96,D*.98,4.41)
    h.box('stone upper volume','wall',-W*.085,D*.05,4.65,W*.761,D*.88,3.74)
    h.box('flat side wing','stone',W*.35,D*.10,4.65,W*.23,D*.72,2.23)
    h.hip(8.39,W*.80,D*.82,2.29,W*.41,.66,True)
    for i in range(13):
        x=(i-6)*W*.057
        h.box('stone punched windows','window_dark',x,-D*.393,5.34,W*.033,.11,1.78)
        h.box('stone punched windows','glass',x,-D*.395,5.44,W*.021,.08,1.56)
    for j in range(10):
        y=(j-4.5)*D*.075
        h.box('stone side punched windows','window_dark',-W*.462,y,5.31,.11,D*.034,1.58)
        h.box('stone rustication','stone_light',-W*.461,y,3.85,.13,D*.073,.24)
    for z in (1.15,2.02,2.92,3.76,5.05,6.12,7.81):
        h.box('granite horizontal joints','stone_dark',0,-D*.490,z,W*.95,.025,.022)
    h.glazing(-D*.495,.83,W*.38,3.07,6)
    h.stairs(0,-D*.53,.05,W*.61,4,2.3)
    h.lettering(h.r['name'],-D*.51,4.10,.73)

def wolji(h):
    W,D=h.w,h.d
    h.box('low granite base','stone_dark',0,0,-.38,W*.89,D*.90,.9)
    h.box('dark brick body','brick_dark',0,0,.52,W*.82,D*.82,4.37)
    for i in (-1,1):
        for j in range(15):
            zz=.60+j*.254
            for k in range(18):
                x=(k-8.5)*W*.042
                h.box('striped dark masonry','brick' if (j*13+k*5)%7 else 'brick_warm',x,i*D*.409,zz,W*.041,.17,.224)
    h.box('cream broad fascia','trim',0,0,4.84,W*.96,D*.98,.46)
    h.hip(5.27,W,D,2.46,W*.21,.21)
    h.glazing(-D*.417,.71,W*.29,2.91,3)
    h.stairs(0,-D*.47,.03,W*.35,4,2.1)
    h.lettering(h.r['name'],-D*.429,4.05,.71)

built=[]
for row in raw['halls']:
    h=Hall(row);built.append(h)
    {'Museum_Historic':history,'Museum_Special':special,'Museum_Art':art,'Museum_Wolji':wolji}[row['node']](h)
    h.flush()

# One terrain surface at the four OSM halls. Exact open DSM at the outside
# of the window, local court grades interpolated where the 250m DSM cannot
# represent individual pads. No extra flat plates, including in WebGL.
studio=bpy.data.collections.new('QA cameras');scene.collection.children.link(studio)
terrain_group=bpy.data.collections.new('Museum connected external ground');scene.collection.children.link(terrain_group)
window=(1393.,-417.,1651.,-218.)
def smooth(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def grade(x,y):
    X,Y,x1,y1=window
    edge=smooth(min(x-X,y-Y,x1-x,y1-y)/16)
    ground=height(x,y)
    src=ground;soft=0
    for h in built:
        ux,uy=h.u;cx,cy,_=h.world
        w=(x-cx)*ux+(y-cy)*uy;v=-(x-cx)*uy+(y-cy)*ux
        margin=min(h.w*.5+9-abs(w),h.d*.5+13-abs(v))
        pad=smooth((margin+2)/10)
        src=src*(1-pad)+pad*(h.world[2]-.05)
        soft=max(soft,pad)
    return ground*(1-edge)+edge*src,soft,edge
nx,ny=108,83
vs,faces,palette=[],[],[]
X,Y,x1,y1=window
for j in range(ny+1):
    y=Y+(y1-Y)*j/ny
    for i in range(nx+1):
        x=X+(x1-X)*i/nx
        z,s,e=grade(x,y)
        vs.append((x-base[0],y-base[1],z-base[2]))
        t=min(1,(max(0,z/2)/920)**.64)
        orig=(.25-.12*t,.37-.16*t,.20-.05*t)
        grain=rng.uniform(-.014,.014)
        soil=(.242+grain,.209+grain,.147+grain)
        liv=(.171+grain,.239+grain,.113+grain)
        palette.append(tuple((1-e)*a+e*((1-s)*b+s*c) for a,b,c in zip(orig,liv,soil))+(1.,))
        if i and j:
            k=j*(nx+1)+i;b=k-(nx+1)
            faces.extend(((b-1,b,k),(b-1,k,k-1)))
gp=bpy.data.meshes.new('single campus ground surface');gp.from_pydata(vs,[],faces);gp.update()
ground=bpy.data.objects.new('Terrain_Museum_Courtyard',gp);terrain_group.objects.link(ground);ground.parent=root_scene;stored.append(ground)
tint=gp.color_attributes.new(name='Terrain court color',type='FLOAT_COLOR',domain='POINT')
for v,r in zip(tint.data,palette):v.color=r
mat=bpy.data.materials.new('Museum site compacted earth and lawn');mat.use_nodes=True;nt=mat.node_tree
node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name=tint.name
nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
nt.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.98
gp.materials.append(mat)
for face in gp.polygons:face.use_smooth=True
world=bpy.data.worlds.new('Clear calibrated afternoon');scene.world=world;world.use_nodes=True
nt=world.node_tree;sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(41)
sky.sun_rotation=math.radians(218);sky.sun_size=math.radians(.9)
nt.links.new(sky.outputs['Color'],nt.nodes.get('Background').inputs['Color'])
nt.nodes.get('Background').inputs['Strength'].default_value=.38
camera=bpy.data.objects.new('Verification perspective',bpy.data.cameras.new('Museum QA'));studio.objects.link(camera);scene.camera=camera
def view(eye,target,lens,ortho=0):
    camera.location=eye;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type='ORTHO' if ortho else 'PERSP';camera.data.lens=lens;camera.data.clip_end=1600
    if ortho:camera.data.ortho_scale=ortho
scene.render.engine='CYCLES';scene.cycles.samples=26;scene.cycles.use_denoising=False
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-1.22
scene.render.resolution_x=1180;scene.render.resolution_y=800
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
view((128,-90,132),(6,-5,5),43,232)
scene['coordinate offset in metres']=base
scene['scope']='Four public exteriors, no interior spaces or source photography embedded.'
bpy.ops.wm.save_as_mainfile(filepath=str(a.out/'gyeongju-museum-exterior.blend'),compress=True)
if a.render:
    views=[('gyeongju-museum-campus',(128,-90,132),(6,-5,5),43,232)]
    h=built[0];x,y,z=h.root.location;u,v=h.r['axes']
    def rot(h1,h2,d):return (x+h1*u-h2*v,y+h1*v+h2*u,z+d)
    views.append(('gyeongju-museum-historic',rot(36,-66,10),rot(-1,-5,5.6),37,0))
    for name,eye,target,lens,o in views:
        view(eye,target,lens,o);scene.render.filepath=str(a.out/(name+'.jpg'));bpy.ops.render.render(write_still=True)
# Preserve the absolute geographic anchor as a node transform, not a per-vertex bake.
root_scene.location=Vector(base)*.001;root_scene.scale=(.001,.001,.001)
bpy.ops.object.select_all(action='DESELECT')
for obj in [root_scene,*[h.root for h in built],*stored]:obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(a.out/'gyeongju-museum.raw.glb'),export_format='GLB',use_selection=True,export_extras=True)
