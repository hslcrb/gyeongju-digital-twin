"""Blender outdoor reconstruction of the two main Bulguksa precincts and uphill halls.
Run: blender -b -t 8 -P scripts/build-bulguksa.py -- output/ [--render]
Source footprints are ODbL; detailed architectural meshes are original approximations.
"""
import argparse, gzip, json, math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix

args=argparse.ArgumentParser()
args.add_argument('out',type=Path)
args.add_argument('--render',action='store_true')
args.add_argument('--stock',type=Path,help='Stock directory from prepare-forest-blender-stock.mts; packed in Blender only')
cfg=args.parse_args(sys.argv[sys.argv.index('--')+1:])
out=cfg.out.resolve();out.mkdir(parents=True,exist_ok=True)
repo=Path(__file__).resolve().parent.parent
site=json.loads((repo/'data/bulguksa-footprints.odbl.json').read_text())
grid=json.loads(gzip.decompress((repo/'data/gyeongju-scene.json.gz').read_bytes()))['grid']
zgrid=grid['heights']
rng=random.Random(737244)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
a=math.radians(site['rotationDeg']);c,s=math.cos(a),math.sin(a)
cx,cy=site['anchor']
def xy(x,y): return cx+c*x-s*y,cy+s*x+c*y
def local(x,y):return c*(x-cx)+s*(y-cy),-s*(x-cx)+c*(y-cy)
def dsm(x,y):
    col=(x-grid['x'])/grid['step'];row=(y-grid['y'])/grid['step']
    i,j=int(col),int(row);u,v=col-i,row-j
    A,B,C,D=zgrid[j][i],zgrid[j][i+1],zgrid[j+1][i],zgrid[j+1][i+1]
    return 2*(A+(B-A)*u+(D-B)*v if u>=v else A+(D-C)*u+(C-A)*v)
base=dsm(*xy(10,70))
# Separate architectural height (physical metres) from the web's shared 2x DSM datum.
levels={'forecourt':-6.32,'main':0,'west':-2.08,'rear':2.64,'upper':10.45}
rect=site['blendBounds']
mats={}; batch={}; roots={}; colls={}
pal={
 'granite':(.417,.395,.354),'stone-light':(.526,.499,.445),'stone-dark':(.318,.29,.249),
 'stone-shadow':(.213,.183,.151),'paving':(.462,.433,.362),'earth':(.310,.249,.158),
 'sand':(.464,.399,.286),'mortar':(.206,.177,.141),'grass':(.146,.228,.084),
 'soil':(.223,.269,.115),'slate':(.062,.072,.080),'tile':(.076,.083,.094),
 'tile-light':(.084,.091,.104),'tile-dark':(.062,.070,.081),'ridge':(.081,.079,.075),
 'pillar':(.304,.067,.036),'red-edge':(.419,.111,.049),'vermillion':(.335,.086,.046),
 'jade':(.073,.237,.157),'green':(.044,.160,.128),'blue':(.039,.166,.214),
 'ochre':(.542,.296,.075),'paper':(.597,.501,.322),'door':(.102,.111,.060),'shadow':(.061,.045,.028),
 'pine-bark':(.172,.108,.064),'pine-light':(.094,.195,.067),'pine-deep':(.045,.114,.037),
 'foliage':(.133,.237,.068),'foliage-deep':(.068,.127,.038),
}
for name,rgb in pal.items():
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*rgb,1);mat.use_nodes=True
    md=mat.node_tree;bs=md.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=.87
    if name in ('granite','stone-light','stone-dark','paving','sand','grass','soil','tile','slate','pine-bark'):
        # Blender microtexture; GLB retains material palettes and mesh relief.
        tc=md.nodes.new('ShaderNodeTexCoord')
        noise=md.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7 if name in ('sand','grass','soil') else 22
        md.links.new(tc.outputs['Object'],noise.inputs['Vector'])
        colors=md.nodes.new('ShaderNodeValToRGB')
        for i,t in enumerate((.58,1.28)):
            colors.color_ramp.elements[i].position=(.20,.80)[i]
            colors.color_ramp.elements[i].color=(*[v*t for v in rgb],1)
        md.links.new(noise.outputs['Fac'],colors.inputs['Fac']);md.links.new(colors.outputs[0],bs.inputs['Base Color'])
        bump=md.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.26
        bump.inputs['Distance'].default_value=.056 if name in ('granite','stone-light','stone-dark','paving') else .028
        md.links.new(noise.outputs['Fac'],bump.inputs['Height']);md.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    mats[name]=mat

def group(n,precinct):
    if precinct not in colls:
        cc=bpy.data.collections.new(precinct);scene.collection.children.link(cc);colls[precinct]=cc
    ob=bpy.data.objects.new(n,None);colls[precinct].objects.link(ob);roots[n]=ob

def polygon(g,k,m,ps):
    vertices,faces=batch.setdefault((g,k,m),([],[]))
    faces.append(tuple(range(len(vertices),len(vertices)+len(ps))));vertices.extend(ps)

outline=[(-1,-1),(1,-1),(1,1),(-1,1)]
def box(g,k,m,x,y,z,w,d,h):
    vs=[(x+u*w*.5,y+v*d*.5,z+h*j) for j in (0,1) for u,v in outline]
    for ix in ((3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
        polygon(g,k,m,[vs[i] for i in ix])

def loft(g,k,m,rings):
    for lo,hi in zip(rings,rings[1:]):
        for i in range(len(lo)):
            j=(i+1)%len(lo);polygon(g,k,m,(lo[i],lo[j],hi[j],hi[i]))
    polygon(g,k,m,tuple(reversed(rings[0])));polygon(g,k,m,rings[-1])

def tube(g,k,m,path,r,n=5):
    rings=[]
    for i,P in enumerate(path):
        direction=(Vector(path[min(i+1,len(path)-1)])-Vector(path[max(i-1,0)])).normalized()
        u=direction.cross(Vector((0,0,1))).normalized();v=direction.cross(u)
        rings.append([tuple(Vector(P)+r*(math.cos(j*math.tau/n)*u+math.sin(j*math.tau/n)*v)) for j in range(n)])
    loft(g,k,m,rings)

def profile(g,k,m,x,y,z,rows,n=8,angle=math.pi/8):
    loft(g,k,m,[[(x+rx*math.cos(angle+i*math.tau/n),y+ry*math.sin(angle+i*math.tau/n),z+dz)
      for i in range(n)] for dz,rx,ry in rows])

def beam(g,k,m,A,B,r,n=6,r2=None):
    v=(Vector(B)-Vector(A)).normalized();u=v.cross(Vector((0,0,1)))
    if u.length<.01:u=v.cross(Vector((1,0,0)))
    u.normalize();w=v.cross(u)
    loft(g,k,m,[[tuple(Vector(P)+r0*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*w))
      for i in range(n)] for P,r0 in ((A,r),(B,r if r2 is None else r2))])

def stone(g,k,x,y,z,w,d,h):
    mat=rng.choices(('granite','stone-light','stone-dark'),(9,3,2))[0]
    rings=[]
    for zz,f in [(0,.95),(.10,1),(.88,.99),(1,.91)]:
        rings.append([(x+u*w*.5*f,y+v*d*.5*f,z+zz*h) for u,v in outline])
    loft(g,k,mat,rings)

def paving(g,k,x0,x1,y0,y1,z,unit=1.03):
    nx=math.ceil((x1-x0)/unit);ny=math.ceil((y1-y0)/unit)
    dx=(x1-x0)/nx;dy=(y1-y0)/ny
    for j in range(ny):
        for i in range(nx):
            x=x0+(i+.5)*dx;y=y0+(j+.5)*dy
            mat=rng.choices(('paving','stone-light','granite','sand'),(14,2,2,1))[0]
            box(g,k,mat,x,y,z-.053+rng.uniform(-.008,.008),dx-.027,dy-.033,.053)

def tile_roof(g,k,x,y,z,W,D,R,style='hip',dense=True):
    U,V=W/2,D/2
    if style=='pyramid': shrink_u=.98
    elif style=='gable':shrink_u=0
    else:shrink_u=.30
    def p(side,t,j):
        f=1-j
        if side in (0,2):
            u=t*U*(1-shrink_u*(min(j/.62,1) if style=='hip' else j));v=(-1 if side==0 else 1)*V*f
        else:
            u=(1 if side==1 else -1)*U*(1-shrink_u*(min(j/.62,1) if style=='hip' else j));v=t*V*f
        end=max(abs(u/U),abs(v/V))
        corner=(abs(u/U)*abs(v/V))**2.3
        # Curved eave droop and kicked corners continue through the roof loft.
        return (x+u,y+v,z+R*j**1.56+.38*corner*(1-j)+.065*end*(1-j))
    nseg=9 if dense else 6
    seq=(0,2) if style=='gable' else (0,1,2,3)
    for q in seq:
        stop=.62 if style=='hip' and q in (1,3) else 1
        ucount=max(4,math.ceil((W if q in (0,2) else D)/(.39 if dense else .61)))
        for u in range(ucount):
            u0=2*u/ucount-1;u1=2*(u+1)/ucount-1
            for j in range(nseg):
                j0,j1=j/nseg*stop,(j+1)/nseg*stop
                poly=[p(q,u0,j0),p(q,u1,j0),p(q,u1,j1),p(q,u0,j1)]
                if q in (2,3):poly.reverse()
                if math.dist(poly[0],poly[1])<1e-6 and math.dist(poly[2],poly[3])<1e-6:continue
                polygon(g,k+' tiles','tile',poly)
            mid=(u0+u1)*.5
            path=[p(q,mid,j/nseg*stop) for j in range(nseg+1)]
            path=[(a,b,c+.052) for a,b,c in path]
            # Continuous tile rolls with real profiles and only two end caps.
            if math.dist(path[0],path[-1])>.20:tube(g,k+' tile rolls','slate',path,.056 if dense else .075,4)
        for i in range(14):
            A=p(q,i/7-1,0);B=p(q,(i+1)/7-1,0)
            beam(g,k+' eaves','ridge',A,B,.090,6)
            beam(g,k+' eave fascia','vermillion',(A[0],A[1],A[2]-.13),(B[0],B[1],B[2]-.13),.065,5)
    if style=='hip':
        for e in (-1,1):
            q=1 if e==1 else 3
            a,b,c1=p(q,-1,.62),p(q,1,.62),p(q,0,1)
            polygon(g,k+' raised gable','pillar',[a,b,c1] if e==1 else [b,a,c1])
            for t in (-.62,-.35,0,.35,.62):
                A=p(q,t,.621);B=p(q,t,.926-abs(t)*.28)
                beam(g,k+' gable lattice','green',(A[0]+e*.038,A[1],A[2]),(B[0]+e*.038,B[1],B[2]),.072,5)
    if style=='gable':
        for e in (-1,1):
            pts=[(x+e*U,y-V,z),(x+e*U,y+V,z),(x+e*U,y,z+R)]
            polygon(g,k+' gable','wood' if 'wood' in mats else 'pillar',pts if e==1 else list(reversed(pts)))
    ridge=U*(1-shrink_u)
    if ridge>.15:
        beam(g,k+' ridge','ridge',(x-ridge,y,z+R+.11),(x+ridge,y,z+R+.11),.18,8)
        for e in (-1,1):
            beam(g,k+' ridge terminals','slate',(x+e*(ridge-.45),y,z+R+.11),(x+e*(ridge+.09),y,z+R+.32),.11,6,.057)
    if style!='gable':
        for q in (0,2):
            for side in (-1,1):
                for j in range(7):
                    q0=p(q,side,j/7);q1=p(q,side,(j+1)/7)
                    beam(g,k+' hips','ridge',q0,q1,.12,6)

def rowstones(g,k,start,end,y,z,h,d,course=.49):
    total=end-start;n=max(1,math.ceil(h/course))
    for i in range(n):
        ch=h/n;pos=start;first=(.42 if i%2 else .74)
        while pos<end-.04:
            size=min(end-pos,first)
            if 'retaining' in k and i < n*.58 and size>.29:
                ox=pos+size*.5; oz=z+i*ch
                edge=[(-.49,0),(-.38,-.045),(.36,0),(.48,.11),(.43,.84),(.30,.97),(-.25,1.02),(-.47,.66)]
                rings=[]
                for Y,f in ((y-d*.45,.90),(y-d*.56,1),(y+d*.48,.96)):
                    rings.append([(ox+dx*(size-.026)*f,Y+rng.uniform(-.041,.037),oz+dz*(ch-.017))
                         for dx,dz in edge])
                loft(g,k,rng.choice(('granite','stone-dark','granite','stone-light')),rings)
            else:stone(g,k,pos+size*.5,y,z+i*ch,d=.97*d,w=max(.045,size-.022),h=ch-.023)
            pos+=size;first=rng.uniform(.58,1.38)

def hall(g,zone,z,bays,sidebays=3,h=4.2,rise=3.45,gate=False,style='hip',W=None,D=None):
    group(g,zone);coords=site['places'].get(g)
    if not coords:raise ValueError(g)
    x,y=coords['xy'];mw,md=coords['size'];W=W or mw*.96;D=D or md*.96
    w,d=W*.78,D*.74
    box(g,'stone foundation','mortar',x,y,z-.22,w+1.45,d+1.36,.88)
    paving(g,'plinth slabs',x-w/2-.51,x+w/2+.51,y-d/2-.49,y+d/2+.49,z+.70,1.06)
    rowstones(g,'foundation face',x-w/2-.67,x+w/2+.67,y-d/2-.48,z-.16,.81,.40)
    for k in range(4):
        box(g,'front plinth steps','granite',x,y-d/2-.74-(3-k)*.28,z-.01,w*.43,.58,.175*(k+1))
    z+=.70
    colpts=set()
    for j in range(bays+1):
        for e in (-1,1):colpts.add((x-w/2+w*j/bays,y+e*d/2))
    for j in range(sidebays+1):
        for e in (-1,1):colpts.add((x+e*w/2,y-d/2+d*j/sidebays))
    for X,Y in sorted(colpts):
        profile(g,'pillar footings','granite',X,Y,z,
            [(0,.32,.32),(.096,.38,.38),(.20,.26,.26)],8)
        profile(g,'painted timber columns','pillar',X,Y,z+.17,
            [(0,.24,.24),(h*.43,.258,.258),(h*.84,.222,.222),(h,.206,.206)],10)
        box(g,'bracket capitals','green',X,Y,z+h+.10,.62,.58,.24)
        for q in range(4):
            col=('green','jade','red-edge','jade')[q]
            f=.63+q*.43
            box(g,'painted bracket arms',col,X,Y,z+h+.23+q*.13,.36,f,.16)
            box(g,'painted bracket arms',col,X,Y,z+h+.23+q*.13,f,.36,.16)
        for e in (-1,1):
            beam(g,'bracket paint end','ochre',(X-.18,Y+e*.63,z+h+.61),(X+.18,Y+e*.63,z+h+.61),.045,5)
    for axis in ('north','south','east','west'):
        end=axis in ('east','west')
        perp=x+(-w/2 if axis=='west' else w/2) if end else y+(-d/2 if axis=='south' else d/2)
        span=d if end else w; center=y if end else x
        n=sidebays if end else bays
        for q in range(n):
            u=center-span*.5+span*(q+.5)/n;dx=span/n
            def pane(m,pp,qq,zz,ww,dd,hh, name='joinery'):
                if end:box(g,name,m,pp,qq,zz,dd,ww,hh)
                else:box(g,name,m,qq,pp,zz,ww,dd,hh)
            pane('pillar',perp,u,z+h-.01,dx,.34,.28,'frieze')
            pane('jade',perp,u,z+h+.40,dx,.42,.20,'frieze')
            pane('red-edge',perp,u,z+h+.58,dx,.44,.10,'frieze')
            for i in range(max(2,int(dx/.63))):
                U=u+(i+.5)*dx/max(2,int(dx/.63))-dx/2
                pane('ochre' if i%2 else 'blue',perp+(-.22 if axis in ('south','west') else .22),U,
                     z+h+.435,.15,.035,.11,'painted soffit motif')
            if gate and (end or abs(q-n//2)<=0): continue
            pane('door' if axis=='south' else 'pillar',perp,u,z+.21,dx-.38,.13,h-.49,'door and wall panels')
            if axis!='south':continue
            for b in range(1,7):
                pane('jade',perp-.09,u+(b-3.5)*(dx-.44)/6,z+.75,.055,.084,h-1.31,'lattice')
            for b in range(4):
                pane('green',perp-.103,u,z+.77+(h-1.35)*b/3,dx-.22,.077,.075,'lattice')
    tile_roof(g,'roof',x,y,z+h+.71,W,D,rise,style)
    return x,y

def corridors(g,zone,x,y,length,vertical,z):
    group(g,zone)
    W,D=(4.55,length) if vertical else (length,4.55)
    box(g,'stone base','granite',x,y,z-.08,W-.46,D-.46,.34)
    for i in range(math.ceil(length/3.1)+1):
        f=i/math.ceil(length/3.1)-.5
        for side in (-1,1):
            X=x+side*1.53 if vertical else x+f*(length-1)
            Y=y+f*(length-1) if vertical else y+side*1.53
            profile(g,'painted columns','pillar',X,Y,z+.21,[(0,.17,.17),(2.9,.135,.135)],8)
            box(g,'painted capitals','jade',X,Y,z+2.76,.43,.42,.25)
    for e in (-1,1):
        box(g,'continuous wooden beams','green',x+(e*1.60 if vertical else 0),y+(0 if vertical else e*1.6),
            z+2.87, .34 if vertical else W, D if vertical else .34,.24)
    if vertical:
        # Use the same tile loft, then turn its points rather than swapping roof axis.
        before=set(batch)
        tile_roof(g,'roof',x,y,z+3.25,D,W,1.41,'gable',False)
        for key in set(batch)-before:
            v,_=batch[key]
            for i,(u,w,h) in enumerate(v):v[i]=(x-(w-y),y+(u-x),h)
    else:tile_roof(g,'roof',x,y,z+3.25,W,D,1.41,'gable',False)

def stair(g,zone,low,high,z0,z1,nlo,nhi):
    group(g,zone)
    x0,y0=site['places'][low]['xy'];x1,y1=site['places'][high]['xy']
    x=(x0+x1)/2
    w0,d0=site['places'][low]['size'];w1,d1=site['places'][high]['size']
    S=y0-d0*.53;M=(y0+d0*.5+y1-d1*.5)*.5;N=y1+d1*.52
    mid=z0+(z1-z0)*.48
    for lo,hi,zL,zH,width,n,tag in ((S,M,z0,mid,w0,nlo,low),(M+.23,N,mid,z1,w1*.91,nhi,high)):
        dh=(zH-zL)/n;dd=(hi-lo)/n
        for i in range(n):
            sz=zL+dh*(i+1);Y=lo+(i+.5)*dd
            # Ascending closed treads; paired side framing keeps lower and upper flights distinct.
            box(g,tag+' solids','stone-shadow' if i%7==2 else 'granite',x,Y,zL-.16,width*.86,dd+.018,sz-zL+.16)
            box(g,tag+' nosings','stone-light',x,Y-dd*.40,sz-.065,width*.87,.105,.075)
        for e in (-1,1):
            A=(x+e*width*.475,lo,zL+.40);B=(x+e*width*.475,hi,zH+.39)
            beam(g,tag+' side coping','granite',A,B,.245,4)
            for i in range(7):
                t=(i+.45)/7
                xx=x+e*width*.49; yy=lo+(hi-lo)*t;zz=zL+(zH-zL)*t
                box(g,tag+' side risers','stone-dark',xx,yy,zL-.25,.34,(hi-lo)/7-.016,zz-zL+.43)
    stone(g,'central landing',x,M+.09,mid-.21,w0*.98,.71,.21)
    # Segment-built small arch motif beneath the inter-flight landing.
    r=.91 if nlo>12 else .59
    for j in range(11):
        a=j*math.pi/11+.016;b=(j+1)*math.pi/11-.016
        for e in (-1,1):
            xx=x+e*w0*.54;Y=M-.33;Z=mid-r-.11
            loft(g,'landing arch stones','stone-light',[
              [(xx+q,Y+rr*math.cos(t),Z+rr*math.sin(t)) for rr,t in ((r,a),(r+.24,a),(r+.24,b),(r,b))]
              for q in (-.09,.09)])
    if nlo==10:
        # Carved lotus-petal cues on the lower flight only; not an exact relief scan.
        for i in range(10):
            t=(i+.5)/10
            y=S+(M-S)*t;z=z0+(mid-z0)*t+.026
            for e in (-1,1):
                xx=x+e*.27*w0
                polygon(g,'Yeonhwagyo lotus stone relief','stone-light',[
                  (xx-.23,y-.026,z),(xx,y-.18,z-.043),
                  (xx+.23,y-.026,z),(xx+.15,y+.19,z+.073),(xx,y+.28,z+.09),(xx-.15,y+.19,z+.073)])
    return x,S,N

def square_profile(g,k,m,x,y,z,rows):
    loft(g,k,m,[[(x+u*w*.5,y+v*w*.5,z+h) for u,v in outline] for h,w in rows])

main,west,rear,upper,front=(levels[k] for k in ('main','west','rear','upper','forecourt'))
for n,z,b,sd,h,R,sty,gate in [
 ('Daeungjeon',main,5,5,4.66,4.35,'hip',False),('Geungnakjeon',west,3,3,3.84,3.50,'hip',False),
 ('Jahamun',main,3,2,2.93,3.22,'hip',True),('Anyangmun',west,3,2,2.9,2.62,'gable',True),
 ('Museoljeon',rear,8,3,4.0,3.6,'gable',False),('Birojeon',upper,3,3,3.5,3.45,'hip',False),
 ('Gwaneumjeon',upper+2.15,3,3,3.42,3.90,'pyramid',False),
 ('Nahanjeon',upper-.5,3,2,3.25,2.9,'gable',False),('BellPavilion',front+1.25,3,2,3.3,3.25,'hip',True)]:
    hall(n,'01 · 대웅전 영역' if n in ('Daeungjeon','Jahamun','Museoljeon') else
      '02 · 극락전 영역' if n in ('Anyangmun','Geungnakjeon') else '03 · 상단 전각',z,b,sd,h,R,gate,sty)
# Formal approaches: traditional lower and upper flight counts per official interpretive panels.
xs,S,N=stair('Cheongungyo_Baegungyo','04 · 석축과 두 석계','Baegungyo','Cheongungyo',front,main,18,16)
xw,Sw,Nw=stair('Yeonhwagyo_Chilbogyo','04 · 석축과 두 석계','Yeonhwagyo','Chilbogyo',front,west,10,8)

# A pair of contrasting 10m granite landmarks; east is Dabotap, west Seokgatap.
g='Seokgatap';group(g,'01 · 대웅전 영역');x,y=site['places'][g]['xy']
for m,rows in [('stone-dark',[(0,4.62),(.24,4.64),(.39,4.1)]),('granite',[(.39,3.82),(1.55,3.75),(1.66,4.13),(1.83,4.05),(2.03,3.18),(2.91,3.08),(3.07,3.48),(3.25,3.37)])]:
    square_profile(g,'two stylobates',m,x,y,0,rows)
for z,w,t in [(3.25,2.14,1.33),(5.41,1.67,1.12),(7.19,1.29,.95)]:
    square_profile(g,'three stone bodies','granite',x,y,z,[(0,w),(.10,w),(t,w*.96)])
    q=z+t; k=w*1.56
    square_profile(g,'three overhanging stone roofs','stone-light',x,y,q,[(0,w*1.04),(.14,w*1.14),(.33,w*1.39),(.43,k),(.56,k),(.82,w*.65)])
    for e in (-1,1):
        for f in (-1,1):
            beam(g,'upturned stone eaves','granite',(x+e*k*.35,y+f*k*.35,q+.51),(x+e*k*.503,y+f*k*.503,q+.65),.061,5)
profile(g,'restored finial silhouette','granite',x,y,9.0,[(0,.51,.51),(.23,.49,.49),(.34,.29,.29),(.50,.28,.28),(.65,.17,.17),(.78,.37,.37),(.94,.14,.14),(1.09,.19,.19),(1.24,.13,.13),(1.44,.12,.12),(1.6,.17,.17),(1.75,.04,.04)],12)

g='Dabotap';group(g,'01 · 대웅전 영역');x,y=site['places'][g]['xy']
square_profile(g,'cross base','granite',x,y,0,[(0,3.85),(.26,3.85),(.43,3.39),(1.38,3.34),(1.61,3.72),(1.77,3.72)])
for rot in range(4):
    for j in range(7):
        L=2.86-j*.18;Z=.136*(j+1)
        if rot%2: box(g,'four approach staircases','stone-light',x+L*(1 if rot==1 else -1),y,0,.22,1.23,Z)
        else: box(g,'four approach staircases','stone-light',x,y+L*(1 if rot==2 else -1),0,1.23,.22,Z)
    rotA=rot*math.pi/2
    xx,yy=x+math.cos(rotA)*1.38,y+math.sin(rotA)*1.38
    profile(g,'four lower granite posts','granite',xx,yy,1.71,[(0,.29,.29),(.18,.25,.25),(1.98,.23,.23),(2.10,.35,.35)],4)
square_profile(g,'squared lower canopy','stone-light',x,y,3.70,[(0,3.42),(.14,4.15),(.41,4.12),(.77,3.04),(.92,2.81)])
for j in range(8):
    A=j*math.tau/8+math.pi/8
    X,Y=x+math.cos(A)*1.45,y+math.sin(A)*1.45
    profile(g,'octagonal gallery posts','granite',X,Y,4.54,[(0,.135,.135),(.16,.17,.17),(1.72,.134,.134),(1.92,.265,.265)],8)
    B=A+math.tau/8
    Bx,By=x+math.cos(B)*1.45,y+math.sin(B)*1.45
    for z in (4.86,5.19):
        beam(g,'octagonal railings','stone-light',(X,Y,z),(Bx,By,z),.105,6)
    for q in (.27,.5,.73):
        xx,yy=X+(Bx-X)*q,Y+(By-Y)*q
        profile(g,'balusters','granite',xx,yy,4.62,[(0,.078,.078),(.64,.070,.070)],6)
for z,rows in [(6.29,[(0,1.47,1.47),(.16,1.71,1.71),(.39,1.71,1.71),(.60,1.24,1.24)]),
 (6.89,[(0,.79,.79),(.68,.81,.81),(.89,1.20,1.20),(1.10,1.35,1.35),(1.38,.55,.55)]),
 (8.27,[(0,.44,.44),(.20,.49,.49),(.34,.32,.32),(.58,.405,.405),(.84,.34,.34),(1.0,.18,.18),(1.21,.21,.21),(1.40,.15,.15),(1.73,.105,.105),(2.03,.03,.03)])]:
    profile(g,'lotus tiers and finial','stone-light',x,y,z,rows,8)
# The surviving leonine sculpture is a single silhouette, not four decorative copies.
profile(g,'single surviving lion silhouette','granite',x-1.61,y-.87,1.77,[(0,.26,.25),(.4,.30,.24),(.67,.17,.17),(.83,.16,.16)],9)
profile(g,'lion head silhouette','stone-light',x-1.66,y-.97,2.29,[(0,.21,.18),(.19,.24,.21),(.37,.115,.115)],9)

g='Beomyeongru';site['places'][g]={'xy':[-10.8,47.3],'size':[9.1,8.1]}
hall(g,'04 · 석축과 두 석계',main,2,2,2.87,2.65,True,'hip')
g='Jwagyeongru';site['places'][g]={'xy':[39.7,47.2],'size':[8.8,7.8]}
hall(g,'04 · 석축과 두 석계',main,2,2,2.88,2.52,True,'hip')
for n,x,y,L,v,z in [('MainWestCorridor',-11.3,70,37,True,main),('MainEastCorridor',39.8,70,38,True,main),
 ('MainFrontEast',30.7,47.3,16,False,main),('MainFrontWest',1.2,47.3,15.0,False,main),
 ('MainRearEast',33.5,91.1,15,False,main),('MainRearWest',-3,91.1,13.1,False,main),
 ('WestPrecinctCorridor',-50.1,66.4,41,True,west),('WestPrecinctFront',-44.8,46.5,11.3,False,west),
 ('WestPrecinctEast',-19.7,66.2,32,True,west)]:
    corridors(n,'05 · 회랑과 경내 배경',x,y,L,v,z)

def split_wall(g, x0, x1, group_y, z, top, cuts=()):
    left=x0
    for a,b in sorted((*cuts,(x1,x1))):
        if a>left:
            box(g,'retaining wall backing','stone-shadow',(left+a)/2,group_y+.19,z,a-left,1.02,top-z-.02)
            rowstones(g,'retaining wall courses',left,a,group_y,z,top-z,1.25,.59)
        left=b
    for x in (x0,x1):stone(g,'wall corner blocks',x,group_y,z,1.35,1.55,top-z)
group('StoneTerraces','04 · 석축과 두 석계')
split_wall('StoneTerraces',-53.5,-14.1,42.51,front,west,[(xw-2.28,xw+2.28)])
split_wall('StoneTerraces',-15.3,44.1,43.02,front,main,[(xs-2.77,xs+2.77)])
split_wall('StoneTerraces',-24.7,44.8,98.5,main,rear)
split_wall('StoneTerraces',-47.4,43.8,132.0,rear,upper)
for el,wlo,whi,y in [(main,-15,44,43.35),(west,-53.1,-13.7,42.87),(rear,-24.6,44.0,98.85),(upper,-47.4,43.8,132.35)]:
    for i in range(math.ceil(whi-wlo)):
        x=wlo+(whi-wlo)*(i+.5)/math.ceil(whi-wlo)
        # Leave openings at the two ceremonial approaches.
        if (y<43.2 and abs(x-xw)<2.35) or (43.2<=y<44 and abs(x-xs)<2.85):continue
        stone('StoneTerraces','top copings',x,y,el-.27,.94,1.17,.27)

group('TemplePaving','05 · 회랑과 경내 배경')
paving('TemplePaving','main central path',13.88,17.54,43.22,74.3,main+.086,1.07)
paving('TemplePaving','west central path',-32.62,-28.98,43.0,63.6,west+.085,.96)
paving('TemplePaving','rear stepped courtyard',-6.8,32.5,100.0,105.9,rear+.083,1.19)
for i in range(19):
    stone('TemplePaving','forecourt landing edges',-44.0+i*4.62,26.0,front-.14,1.55,.59,.28)

def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def band(x,y,x0,x1,y0,y1,f):
    return ease(min((x-x0)/f,(x1-x)/f,(y-y0)/f,(y1-y)/f))
def gh(x,y):
    X,Y=xy(x,y);h=dsm(X,Y)-base
    layers=[((-72,58,8,55),front,13),((-61,-12.9,41.9,103),west,4.5),
      ((-15,46,42.8,101.4),main,4),((-49,47,98.1,137),rear,5),
      ((-54,47,131.25,169),upper,5),((20,43,138.5,162),upper+2.15,4)]
    for (x0,x1,y0,y1),z,r in layers:
        w=band(x,y,x0,x1,y0,y1,r);h=h*(1-w)+z*w
    # Cover the plane beneath the actual stair meshes progressively (never a floating symbolic strip).
    for xx,ss,nn,zz,ww in ((xs,S,N,main,2.8),(xw,Sw,Nw,west,2.4)):
        if ss-.8<y<nn+1 and abs(x-xx)<ww:
            t=max(0,min(1,(y-ss)/(nn-ss)))
            target=front+(zz-front)*t-.23
            w=ease((ww-abs(x-xx))/.55)
            h=h*(1-w)+target*w
    return h

group('Ground','06 · 경내 지형 접합')
# A single contiguous shell: no visually coincident flat court plates.
x0,y0,x1,y1=rect; nx=196;ny=186
plates=[(-13.7,43,43.29,95,main),(-52.6,-15,43.12,94.5,west),
        (-43,43,100.35,131.8,rear),(-46,43,133.15,162.9,upper)]
def signed_rect(x,y,l,r,b,t):return min(x-l,r-x,y-b,t-y)
def grounds(x,y):
    X,Y=xy(x,y)
    wz=ease(min(X-x0,x1-X,Y-y0,y1-Y)/18)
    coarse=dsm(X,Y)-base
    z=gh(x,y)
    for l,r,b,t,e in plates:
        a=ease((signed_rect(x,y,l,r,b,t)+1.55)/1.55)
        z=(1-a)*z+a*e
    return coarse*(1-wz)+z*wz

def meshground():
    v=[];f=[];colors=[]
    for j in range(ny+1):
        Y=y0+(y1-y0)*j/ny
        for i in range(nx+1):
            X=x0+(x1-x0)*i/nx;x,y=local(X,Y)
            dsm_h=dsm(X,Y);z=grounds(x,y)
            v.append((x,y,z))
            t=max(0,min(1,(max(0,dsm_h/2)/920)**.64))
            # Same regional DSM vertex palette on the entire exact outside edge.
            regional=(.25-.12*t,.37-.16*t,.20-.05*t)
            estate=max(ease((signed_rect(x,y,l,r,b,t)+6)/7) for l,r,b,t,_ in plates)
            entry=band(x,y,-72,54,7,49,7)
            estate=max(estate,entry*.78)
            fade=ease(min(X-x0,x1-X,Y-y0,y1-Y)/24)
            nd=(rng.random()-.5)*.026
            clay=(.211+nd,.184+nd,.121+nd)
            garden=(.134+nd,.196+nd,.090+nd)
            local_col=[(1-estate)*a+estate*b for a,b in zip(garden,clay)]
            colors.append(tuple((1-fade)*a+fade*b for a,b in zip(regional,local_col))+(1.0,))
    for j in range(ny):
        for i in range(nx):
            a=j*(nx+1)+i;b=a+nx+1
            f.extend(((a,a+1,b+1),(a,b+1,b)))
    me=bpy.data.meshes.new('Bulguksa connected terrain surface');me.from_pydata(v,[],f);me.update()
    ob=bpy.data.objects.new('Terrain_Bulguksa_apron',me);colls['06 · 경내 지형 접합'].objects.link(ob);ob.parent=roots['Ground']
    layer=me.color_attributes.new(name='GroundedColor',type='FLOAT_COLOR',domain='POINT')
    for elt,color in zip(layer.data,colors):elt.color=color
    mat=bpy.data.materials.new('Bulguksa terrain · regional slope and compacted-earth court')
    mat.use_nodes=True;nt=mat.node_tree
    mat.diffuse_color=(.2,.2,.13,1)
    col=nt.nodes.new('ShaderNodeVertexColor');col.layer_name=layer.name
    bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.94
    nt.links.new(col.outputs['Color'],bs.inputs['Base Color']);me.materials.append(mat)
    for face in me.polygons:face.use_smooth=True
meshground()

# For standalone Blender inspections only, dress the perimeter with the same
# attributed leaf-bearing mesh stock as the city. Avoid duplicate web trees.
if cfg.stock:
    stock=cfg.stock.resolve()
    collection=bpy.data.collections.new('08 · 원본 CC0 잎 메시 경계 수목')
    scene.collection.children.link(collection)
    library={}
    for species in ('pine','oak'):
        before=set(scene.objects)
        bpy.ops.import_scene.gltf(filepath=str(stock/(species+'.gltf')))
        imported=set(scene.objects)-before
        pieces=[ob for ob in imported if ob.type=='MESH']
        if not pieces:raise ValueError('Empty stock: '+species)
        bounds=[ob.matrix_world@Vector(v) for ob in pieces for v in ob.bound_box]
        cx_tree=(min(v.x for v in bounds)+max(v.x for v in bounds))/2
        cy_tree=(min(v.y for v in bounds)+max(v.y for v in bounds))/2
        z_tree=min(v.z for v in bounds)
        h_tree=max(v.z for v in bounds)-z_tree
        normalization=Matrix.Scale(1/h_tree,4)@Matrix.Translation((-cx_tree,-cy_tree,-z_tree))
        library[species]=[(ob.data,normalization@ob.matrix_world) for ob in pieces]
        for ob in imported:bpy.data.objects.remove(ob,do_unlink=True)
    for i,(x,y) in enumerate([(-65,26),(-64,47),(-62,64),(-60,89),(-57,111),(-56,125),
           (-58,151),(-41,173),(-34,179),(-24,171),(-10,176),(12,172),(22,172),(37,168),
           (48,157),(52,140),(52,126),(54,108),(50,83),(52,65),(52,47),(52,21),(45,16),(-52,9),(-36,8)]):
        species='pine' if i%5 in (0,1,2) else 'oak'
        st=bpy.data.objects.new(f'경계 수목 {i+1:02d} · {species}',None);collection.objects.link(st)
        st.location=(x,y,grounds(x,y)-.07);st.rotation_euler.z=rng.uniform(0,math.tau)
        st.scale=(h:=rng.uniform(9.3,16.0),h,rng.uniform(.92,1.23)*h)
        for n,(mesh,relative) in enumerate(library[species]):
            ob=bpy.data.objects.new(f'{species} mesh {i+1:02d}/{n+1}',mesh);collection.objects.link(ob);ob.parent=st;ob.matrix_local=relative

for (g,k,m),(verts,facets) in batch.items():
    me=bpy.data.meshes.new(g+'_'+k)
    # Weld exactly matching corners inside each material/part. The arch cap and
    # roof lofts need durable topology both for editing and for a small export.
    unique=[];lookup={};remap=[]
    for v in verts:
        key=tuple(round(f,5) for f in v)
        if key not in lookup:lookup[key]=len(unique);unique.append(v)
        remap.append(lookup[key])
    stitched=[]
    for face in facets:
        q=tuple(dict.fromkeys(remap[i] for i in face))
        if len(q)>2:stitched.append(q)
    me.from_pydata(unique,[],stitched);me.update()
    if 'tiles' in k or 'tile rolls' in k:
        for face in me.polygons:face.use_smooth=True
    # Keep the first 57 characters free from Blender name truncation clashes.
    name=k if k.startswith('Terrain_Bulguksa_') else g+' '+k
    ob=bpy.data.objects.new(name,me)
    roots[g].users_collection[0].objects.link(ob);ob.parent=roots[g];me.materials.append(mats[m])
studio=bpy.data.collections.new('07 · 검수 카메라 / 조명')
scene.collection.children.link(studio)
world=bpy.data.worlds.new('토함산 늦은 오후의 하늘');scene.world=world;world.use_nodes=True
nt=world.node_tree; sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA'
sky.sun_elevation=math.radians(36);sky.sun_rotation=math.radians(236)
sky.sun_size=math.radians(1.18);sky.sun_intensity=.73;sky.altitude=.28;sky.air_density=1.0;sky.dust_density=1.3
nt.links.new(sky.outputs['Color'],nt.nodes['Background'].inputs['Color'])
nt.nodes['Background'].inputs['Strength'].default_value=.39
cam=bpy.data.objects.new('불국사 · 검수 카메라',bpy.data.cameras.new('불국사'))
studio.objects.link(cam);scene.camera=cam
cam.data.clip_start=.1;cam.data.clip_end=2200
scene.render.engine='CYCLES';scene.cycles.samples=30;scene.cycles.use_denoising=False
scene.view_settings.view_transform='AgX'
scene.view_settings.exposure=-1.18
try:scene.view_settings.look='AgX - Medium High Contrast'
except TypeError:pass
scene.render.resolution_x=1440;scene.render.resolution_y=960
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90

def frame(pos,target,lens,orthographic=0):
    cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO' if orthographic else 'PERSP';cam.data.lens=lens
    if orthographic:cam.data.ortho_scale=orthographic
frame((94,-27,81),(-8,91,3),50,192)
scene['scene_position']='OSM local tangent east/north, 9° inverse detail axes'
scene['scope']='Modern exterior approximation; not survey or interior.'
scene['display_z_anchor_m']=base
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
if cfg.stock:bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'bulguksa.blend'),compress=True)

# Authoring file remains local and in physical metres. Only the separate web export
# is translated into the established region-wide km / display elevation coordinates.
# glTF cannot evaluate Blender procedural Noise/Bump. Restore each material's
# authored fallback colour for export rather than emitting glTF's white default.
for name,mat in mats.items():
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    for i in ('Base Color','Normal'):
        for link in tuple(bs.inputs[i].links):nt.links.remove(link)
    bs.inputs['Base Color'].default_value=(*pal[name],1)
subj=[ob for ob in scene.objects if ob.type=='MESH' and ob.parent in roots.values()]
anchor=bpy.data.objects.new('Bulguksa web · keep projected origin',None)
scene.collection.objects.link(anchor)
anchor.location=(cx*.001,cy*.001,base*.001)
anchor.rotation_euler.z=a
for part in roots.values():part.parent=anchor
for obj in subj:
    for v in obj.data.vertices:v.co*=.001
# The georeference must live on the named root; packing world-scale floats in
# every small roof/glyph vertex collapses details onto a coarse precision grid.
bpy.ops.object.select_all(action='DESELECT')
for obj in [anchor,*roots.values(),*subj]:obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'bulguksa.raw.glb'),export_format='GLB',
    use_selection=True,export_apply=True,export_attributes=False)
(out/'bulguksa.integration.json').write_text(json.dumps({'bounds':[x0*.001,-y1*.001,x1*.001,-y0*.001],'displayBaseM':base,'meshes':len(subj),'groups':len(roots),'polygons':sum(len(ob.data.polygons) for ob in subj)},indent=2))
if cfg.render:
    bpy.ops.wm.open_mainfile(filepath=str(out/'bulguksa.blend'))
    scene=bpy.context.scene;cam=scene.camera
    for name,pos,target,lens,o in [
      ('bulguksa-overview',(108,-29,88),(-12,92,2),50,174),
      ('bulguksa-stone-gates',(5,-7,1.9),(-7,44,1.55),27,0),
      ('bulguksa-twin-pagodas',(14.9,48.4,12.5),(15.1,72,4.6),18,0)]:
        frame(pos,target,lens,o)
        scene.render.filepath=str(out/(name+'.jpg'))
        bpy.ops.render.render(write_still=True)
