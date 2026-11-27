"""Public City Hall main frontage, based on archived exterior photos and map outline."""
import argparse,gzip,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser()
p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--scope',choices=('main','campus'),default='campus');p.add_argument('--proof',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
repo=Path(__file__).resolve().parents[1]
data=json.loads((repo/'data/gyeongju-cityhall-exterior.json').read_text());site=data['main']
out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
rng=random.Random(1138401440)
palette={
 'Limestone':((.65,.671,.655),.73),'WarmLimestone':((.587,.581,.528),.79),'DeepStone':((.422,.439,.405),.83),
 'Concrete':((.42,.443,.428),.84),'SandGranite':((.42,.395,.324),.91),'StepGranite':((.485,.474,.429),.89),
 'GlazingBlue':((.085,.173,.242),.29),'GlazingGrey':((.142,.206,.249),.31),'GlazingSun':((.174,.235,.273),.36),
 'GlazingDeep':((.052,.091,.109),.41),'GlazingBrown':((.107,.084,.074),.42),'Mullion':((.073,.098,.111),.64),
 'Shade':((.069,.077,.073),.86),'RoofSeam':((.187,.228,.236),.86),'Roof':((.102,.138,.155),.8),
 'PVBlue':((.052,.117,.204),.33),'PVMid':((.074,.154,.255),.33),'PVDark':((.036,.079,.137),.38),
 'PVGrid':((.27,.327,.359),.62),'PVEdge':((.50,.564,.579),.58),
 'Sign':((.111,.155,.199),.8),'SignGold':((.50,.357,.149),.64),
 'Paving':((.314,.322,.303),.96),'PavingLight':((.443,.436,.381),.91),
 'Grass':((.175,.225,.100),.93),'PineDeep':((.057,.129,.088),.96),'PineLight':((.104,.208,.111),.96),
 'PineBark':((.174,.111,.076),.94),
 'CampusLightStone':((.625,.646,.617),.74),'CampusSilverStone':((.541,.573,.582),.69),
 'CampusStoneShadow':((.292,.330,.330),.79),'CampusRoofTan':((.384,.389,.333),.77),
 'CampusSlateGlass':((.098,.173,.194),.41),'CampusTealGlass':((.047,.233,.232),.40),
 'CampusGreenBlueGlass':((.050,.178,.165),.42),'CampusBlueCrown':((.097,.360,.481),.62),
 'CampusArch':((.112,.143,.145),.76),'CampusArchSeam':((.173,.197,.186),.82),
 'CampusGroundCover':((.202,.225,.108),.98),
}
mats={}
for name,(rgb,rough) in palette.items():
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=rough
    if name.startswith('Glazing'):bs.inputs['Coat Weight'].default_value=.28
    if name in ('Limestone','Paving','PavingLight','StepGranite','SandGranite','Grass','PineBark'):
        nt=m.node_tree;noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=9
        coord=nt.nodes.new('ShaderNodeTexCoord');bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.29;bump.inputs['Distance'].default_value=.011
        nt.links.new(coord.outputs['Object'],noise.inputs['Vector']);nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    mats[name]=m
batches={}
def face(g,m,pts):
    v,f=batches.setdefault((g,m),([],[]));f.append(tuple(range(len(v),len(v)+len(pts))));v.extend(pts)
def box(g,m,x,y,z,w,d,h):
    if min(w,d,h)<.002:return
    pts=[(x+a*w/2,y+b*d/2,z+c*h/2) for a,b,c in
        [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        face(g,m,[pts[i] for i in f])
def beam(g,m,A,B,w,d=None):
    A,B=Vector(A),Vector(B)
    if (A-B).length<.007:return
    along=(B-A).normalized();u=along.cross(Vector((0,0,1)))
    if u.length<.001:u=along.cross(Vector((1,0,0)))
    u.normalize();v=along.cross(u)
    pts=[tuple(p+w*a*u/2+(d or w)*b*v/2) for p in (A,B) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        face(g,m,[pts[i] for i in f])
def volume(g,mat,ring,l,h):
    if sum(x*Y-X*y for (x,y),(X,Y) in zip(ring,ring[1:]+ring[:1]))<0:ring=list(reversed(ring))
    face(g,mat,[(x,y,l) for x,y in reversed(ring)])
    face(g,mat,[(x,y,h) for x,y in ring])
    for (x,y),(X,Y) in zip(ring,ring[1:]+ring[:1]):face(g,mat,[(x,y,l),(X,Y,l),(X,Y,h),(x,y,h)])
W,D=site['frontWidth'],site['coreDepth'];y=-D/2
volume('01_MappedMainShell','GlazingDeep',site['outline'],-.8,13.64)
volume('02_WestLowWing','WarmLimestone',site['westWing'],-.82,8.37)
volume('02_WestLowWing','RoofSeam',site['westWing'],8.37,8.57)
box('03_StoneBaseAndBands','Concrete',0,y-.13,.46,W+.38,.68,.74)
box('03_StoneBaseAndBands','Limestone',0,y-.14,10.89,W+.57,.67,1.23)
box('03_StoneBaseAndBands','Limestone',0,y-.14,13.99,W+.94,.77,1.06)
box('03_StoneBaseAndBands','WarmLimestone',0,y-.13,14.63,W+1.06,.64,.28)
# Four visible facade rows: three grid bands behind tall pale piers,
# followed by the shallow fourth row between broad limestone bands.
rows=[1.87,4.87,7.86]
bays=13
g='04_DeepPublicCurtainWall'
border=.56;cell=(W-2*border)/bays
for j in range(bays):
    x=-W/2+border+(j+.5)*cell
    for row,z in enumerate(rows):
        h=2.71
        box(g,'GlazingDeep',x,y-.051,z,cell-.11,.184,h+.059)
        for k in range(4):
            xx=x+(k-1.5)*(cell-.17)/4
            for l in range(2):
                zc=z+(l-.5)*h*.483
                m=rng.choices(['GlazingDeep','GlazingBrown','GlazingBlue','GlazingGrey','GlazingSun'],
                              [18,14,40,24,4])[0]
                box(g,m,xx,y-.155,zc,(cell-.17)/4-.040,.034,h*.483-.045)
        for k in range(5):
            xx=x+(k-2)*(cell-.17)/4
            box('05_GridMullions','Mullion',xx,y-.180,z,.060,.072,h+.026)
        for zz in (z-h/2,z,z+h/2):
            box('05_GridMullions','Mullion',x,y-.184,zz,cell-.06,.087,.067)
    # tall, slender vertical stone piers in front of darkest frame
    box('06_PaleTallPiers','Limestone',x-cell/2,y-.28,5.44,.29,.52,9.64)
    box('06_PaleTallPiers','WarmLimestone',x-cell/2+.142,y-.36,5.43,.067,.21,9.57)
box('06_PaleTallPiers','Limestone',W/2-.20,y-.29,5.44,.36,.56,9.62)
for i in range(39):
    celltop=(W-.64)/39;x=-W/2+.32+(i+.5)*celltop
    box('07_FourthFloorRibbon','GlazingDeep',x,y-.061,12.43,celltop-.11,.152,1.35)
    box('07_FourthFloorRibbon','GlazingBlue' if i%5 else 'GlazingGrey',x,y-.149,12.48,celltop-.26,.035,1.04)
    box('07_FourthFloorRibbon','Limestone',x-celltop*.48,y-.19,12.43,.13,.29,1.64)
    box('07_FourthFloorRibbon','Mullion',x,y-.168,12.25,celltop-.23,.045,.059)
# The rooftop has a restrained hipped/eased silhouette plus the visible PV rows.
def roof(x,v,sgn):
    return (x,sgn*(D*.51+.43)*v,16.08-1.26*v+.19*(abs(x)/(W/2+.8))**7)
for side in (-1,1):
    for i in range(22):
        a=-W/2-.81+i*(W+1.62)/22;b=-W/2-.81+(i+1)*(W+1.62)/22
        u=(roof(a,0,side),roof(b,0,side),roof(b,1,side),roof(a,1,side))
        face('08_LowPitchedRoof','Roof',u if side>0 else u[::-1])
        a1=roof(a,1,side);b1=roof(b,1,side)
        beam('08_LowPitchedRoof','RoofSeam',a1,b1,.14,.141)
    if side>0:continue
    for col in range(42):
        L=-W/2+.64+col*(W-1.28)/42;R=L+(W-1.28)/42-.028
        for row in range(6):
            a=.10+.137*row;b=a+.132
            def top(x,t,d=.075):
                X,Y,Z=roof(x,t,side)
                return X,Y,Z+d
            fl=[top(L,a),top(L,b),top(R,b),top(R,a)]
            face('09_VisibleSolarRows',rng.choice(['PVMid','PVBlue','PVBlue','PVDark']),fl)
            for f in range(4):beam('09_VisibleSolarRows','PVEdge',fl[f],fl[(f+1)%4],.019,.016)
            for k in range(1,4):
                x=L+(R-L)*k/4
                beam('10_PVCellGrid','PVGrid',top(x,a,.083),top(x,b,.083),.009,.007)
            for k in range(1,3):
                v=a+(b-a)*k/3
                beam('10_PVCellGrid','PVGrid',top(L,v,.083),top(R,v,.083),.009,.007)
# Visible shallow stone canopy and plinth, with closed opaque reflective panels
# behind it. No entry operations, internal volumes, or parking circulation.
CW=W*.236;cy=y-2.68
box('11_PublicCanopy','DeepStone',0,cy,4.28,CW+1.0,5.3,.41)
box('11_PublicCanopy','Limestone',0,cy,4.56,CW+1.27,5.57,.19)
box('11_PublicCanopy','WarmLimestone',0,cy-2.63,4.11,CW+1.19,.24,.283)
box('11_PublicCanopy','Mullion',0,cy-2.763,4.16,CW*.82,.06,.163)
box('11_PublicCanopy','Concrete',0,cy,3.94,CW+.79,5.22,.275)
for s in (-1,1):
    x=s*(CW/2-.59)
    box('11_PublicCanopy','Limestone',x,cy-2.13,2.06,.67,.70,3.76)
    box('11_PublicCanopy','DeepStone',x,cy-2.13,.37,.83,.84,.26)
for i in range(14):
    x=(i-6.5)*CW/14
    box('12_ClosedLowerFrontage','GlazingDeep' if i%4 else 'GlazingGrey',x,y-.288,1.80,CW/14-.034,.064,2.48)
    box('12_ClosedLowerFrontage','Mullion',x-CW/28,y-.341,1.81,.043,.066,2.52)
box('12_ClosedLowerFrontage','WarmLimestone',0,cy-1.1,.19,CW+2.22,3.73,.335)
box('12_ClosedLowerFrontage','StepGranite',0,cy-2.81,.056,CW+2.8,1.29,.135)
# Public façade at the short low wing, existing outline; no annex details.
wx=-W/2-7.0;wy=min(y for x,y in site['westWing'])
for i in range(7):
    x=wx+(i-3)*1.45
    for yy,z in [(wy,1.86),(wy,4.93),(wy,7.15)]:
        box('13_WestWingFrontBays','GlazingGrey',x,yy-.08,z,1.16,.14,1.24)
        box('13_WestWingFrontBays','Mullion',x,yy-.17,z,.057,.062,1.26)

# A thin approximate visual strip below the public building as seen in aerial
# and street photos. Suppresses neither the regional ground nor the street.
grid=json.load(gzip.open(repo/'data/gyeongju-scene.json.gz','rt'))['grid']
ca,sa=math.cos(site['angle']),math.sin(site['angle'])
def grade(x,y):
    X=site['center'][0]+ca*x-sa*y;Y=site['center'][1]+sa*x+ca*y
    a,b=(X-grid['x'])/grid['step'],(Y-grid['y'])/grid['step']
    i,j=math.floor(a),math.floor(b);u,v=a-i,b-j
    H=grid['heights'];p,q,r,s=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
    return 2*(p+(q-p)*u+(s-q)*v if u>=v else p+(s-r)*u+(r-p)*v)-site['datum']
# Campus masses are exterior-only sections of the same projected public outline.
# The parts are split by the visible aerial roof seams, not by internal floor plans.
def half(ring, dim, val, above):
    if not ring:return []
    def in_(p):return (p[dim]-val)*(1 if above else -1)>=0
    out=[];p=ring[-1];pl=in_(p)
    for q in ring:
        ql=in_(q)
        if pl!=ql:
            t=(val-p[dim])/(q[dim]-p[dim]);out.append(tuple(p[k]+t*(q[k]-p[k]) for k in range(2)))
        if ql:out.append(tuple(q))
        p,pl=q,ql
    return out
def band(ring,dim,lo,hi):
    return half(half(ring,dim,lo,True),dim,hi,False)
def ccw(ring):
    area=sum(px*qy-qx*py for (px,py),(qx,qy) in zip(ring,ring[1:]+ring[:1]))
    return ring if area>0 else list(reversed(ring))
def roofpoly(g,m,ring,height):
    if len(ring)>=3:face(g,m,[(x,y,height(x,y)) for x,y in ccw(ring)])
def campus_shell(g,ring,material,top):
    if len(ring)<3:return
    # Extend below the highest visible cut line; do not alter the host DSM.
    floor=min(grade(x,y) for x,y in ring)-.24
    volume(g,material,ring,floor,top)
def glazed_elevation(g,ring,levels,window_width,glass,faces):
    # Only south and the west/courtyard side are supported by the aerial views.
    for (ax,ay),(bx,by) in zip(ccw(ring),ccw(ring)[1:]+ccw(ring)[:1]):
        dx,dy=bx-ax,by-ay; ln=math.hypot(dx,dy)
        if ln<3:continue
        tx,ty=dx/ln,dy/ln; nx,ny=ty,-tx
        if not faces(nx,ny,ax,ay,bx,by):continue
        def p(u,z,off):
            return (ax+tx*u+nx*off,ay+ty*u+ny*off,z)
        pieces=max(1,round((ln-.85)/window_width))
        for j in range(pieces):
            a=.43+(ln-.86)*j/pieces+.12;b=.43+(ln-.86)*(j+1)/pieces-.12
            for z,h in levels:
                if b-a<.35:continue
                mm=glass[(j+round(z))%len(glass)]
                face(g,mm,[p(a,z,.017),p(b,z,.017),p(b,z+h,.017),p(a,z+h,.017)])
                beam(g,'CampusStoneShadow',p(a,z,.021),p(b,z,.021),.057,.063)
                beam(g,'CampusStoneShadow',p(a,z+h,.021),p(b,z+h,.021),.062,.067)
                if b-a>1.4:
                    mid=(a+b)/2
                    beam(g,'Mullion',p(mid,z,.023),p(mid,z+h,.023),.056,.062)
def parapet(g,ring,z,mat):
    for (x,y),(X,Y) in zip(ring,ring[1:]+ring[:1]):
        beam(g,mat,(x,y,z),(X,Y,z),.27,.22)
def add_campus():
    cfg=data['campus'];east=cfg['eastWingAndExtension'];ann=cfg['detachedRearAnnex'];cut=cfg['visualSectionsLocalY']
    blueY=cut['blueCrownLimit'];archY=cut['arcRoofLimit'];extY=cut['rearExtensionBegin']
    blue=band(east,1,-100,blueY);arch=band(east,1,blueY,archY);terrace=band(east,1,archY,extY)
    high=half(east,1,extY,True)
    southwest=lambda dx,dy,*_:dx<-.40 or dy<-.70
    public_south=lambda dx,dy,*_:dy<-.52
    # The nearest photographed cream-faced block, pale blue rooftop crown and
    # repeated opaque dark pane recesses. Interior offices are deliberately absent.
    campus_shell('21_NewWingBlueCrown_PublicExterior',blue,'CampusLightStone',12.25)
    roofpoly('21_NewWingBlueCrown_PublicExterior','CampusBlueCrown',blue,lambda x,y:12.28)
    parapet('21_NewWingBlueCrown_PublicExterior',blue,12.46,'CampusLightStone')
    glazed_elevation('22_NewWingBlueCrown_ExteriorGlazing',blue,
        [(1.42,1.33),(4.41,1.32),(7.39,1.42),(10.1,1.22)],2.38,['CampusSlateGlass','GlazingGrey'],southwest)
    # Raised roof with a rounded silhouette over the next visible east wing,
    # bounded by the traced connected footprint (no guessed hidden room).
    campus_shell('23_NewWingArchedRoof_PublicExterior',arch,'CampusLightStone',12.68)
    xa=min(z[0] for z in arch);xb=max(z[0] for z in arch)
    arc=lambda x,y:12.68+1.89*math.sin(math.pi*max(0,min(1,(x-xa)/(xb-xa))))
    for i in range(12):
        a=xa+(xb-xa)*i/12;b=xa+(xb-xa)*(i+1)/12;part=band(arch,0,a,b)
        roofpoly('23_NewWingArchedRoof_PublicExterior','CampusArch',part,arc)
        if len(part)>2 and i not in (0,11):
            seam=band(arch,0,a+.04,a+.10)
            roofpoly('24_NewWingArcVisibleRoofSeams','CampusArchSeam',seam,lambda x,y:arc(x,y)+.028)
    for (x,y),(X,Y) in zip(ccw(arch),ccw(arch)[1:]+ccw(arch)[:1]):
        marks=[0.,1.]
        if abs(X-x)>1e-6:
            for i in range(1,12):
                u=(xa+(xb-xa)*i/12-x)/(X-x)
                if 0<u<1:marks.append(u)
        marks.sort()
        for a,b in zip(marks,marks[1:]):
            u,v,w,z=x+(X-x)*a,y+(Y-y)*a,x+(X-x)*b,y+(Y-y)*b
            if arc(u,v)+arc(w,z)>25.363:
                face('23_NewWingArchedRoof_PublicExterior','CampusArch',[(u,v,12.68),(w,z,12.68),
                   (w,z,arc(w,z)),(u,v,arc(u,v))])
    glazed_elevation('25_NewWingArc_ExteriorGlazing',arch,[(2,1.36),(5.42,1.40),(8.71,1.41)],2.52,
        ['GlazingDeep','CampusSlateGlass','CampusSlateGlass'],southwest)
    # Opaque courtyard front, visible pale ledge and greenish seating of the
    # exposed upper exterior terrace. Planting is simplified, not a route layout.
    campus_shell('26_NewWingTerrace_PublicExterior',terrace,'CampusLightStone',11.34)
    roofpoly('26_NewWingTerrace_PublicExterior','CampusRoofTan',terrace,lambda x,y:11.38)
    parapet('26_NewWingTerrace_PublicExterior',terrace,11.59,'CampusLightStone')
    glazed_elevation('27_NewWingTerrace_ExteriorGlazing',terrace,[(1.63,1.42),(4.45,1.46),(7.35,1.54)],
        2.59,['CampusSlateGlass','CampusTealGlass','GlazingDeep'],southwest)
    for i,(X,A,B,w) in enumerate([(49,-28,-21,6.9),(59,-18,-11,7.3),(54,-9,-1,10.0),(60,1,7,6.9),(52,9,13,7.2)]):
        ring=band(band(terrace,1,A,B),0,X-w/2,X+w/2)
        roofpoly('28_NewWingTerrace_VisiblePlanting','CampusGroundCover',ring,lambda x,y:11.409)
    # The taller rear extension is unmistakable in the official photograph.
    # Its shared solar/dark glazed exterior is represented as in-camera shape.
    campus_shell('31_RearExtension_PublicExterior',high,'CampusSilverStone',21.46)
    roofpoly('31_RearExtension_PublicExterior','CampusRoofTan',high,lambda x,y:21.49)
    parapet('31_RearExtension_PublicExterior',high,21.68,'CampusLightStone')
    glazed_elevation('32_RearExtension_ExteriorGlazing',high,
        [(5.47,2.05),(9.12,2.08),(12.82,2.09),(16.53,2.1)],3.05,
        ['CampusTealGlass','CampusSlateGlass','CampusTealGlass','GlazingDeep'],southwest)
    xx=min(x for x,y in high);XX=max(x for x,y in high); Y=max(y for x,y in high)
    panelField=band(band(high,0,xx+1.04,XX-1.04),1,Y-13.8,Y-2.48)
    zz=lambda x,y:21.55+(Y-y)*.069
    roofpoly('33_RearExtension_VisibleSolarRows','CampusArch',panelField,lambda x,y:zz(x,y)-.028)
    for (x,y),(u,v) in zip(ccw(panelField),ccw(panelField)[1:]+ccw(panelField)[:1]):
        face('33_RearExtension_VisibleSolarRows','CampusSilverStone',[(x,y,21.49),(u,v,21.49),
            (u,v,zz(u,v)-.028),(x,y,zz(x,y)-.028)])
    for j in range(4):
        for i in range(21):
            a=xx+1.12+i*(XX-xx-2.24)/21;b=a+(XX-xx-2.24)/21-.086
            row=band(band(high,0,a,b),1,Y-13.7+j*2.84,Y-11.06+j*2.84)
            if len(row)<3:continue
            zz=lambda x,y:21.55+(Y-y)*.069
            roofpoly('33_RearExtension_VisibleSolarRows', ['PVBlue','PVMid','PVDark'][(i*7+j*3)%3],row,zz)
            for (x,y),(u,v) in zip(row,row[1:]+row[:1]):
                beam('34_RearExtension_SolarEdges','PVEdge',(x,y,zz(x,y)+.011),(u,v,zz(u,v)+.011),.023,.022)
    # Public detached annex footprint is its separate OSM way. Show only the
    # long pale fascia and deep teal panel rhythm that the aerial resolves.
    campus_shell('41_DetachedAnnex_PublicExterior',ann,'CampusLightStone',7.28)
    roofpoly('41_DetachedAnnex_PublicExterior','CampusRoofTan',ann,lambda x,y:7.32)
    parapet('41_DetachedAnnex_PublicExterior',ann,7.48,'CampusLightStone')
    glazed_elevation('42_DetachedAnnex_ExteriorTealBand',ann,[(1.55,1.28),(4.79,1.53)],2.54,
        ['CampusTealGlass','CampusGreenBlueGlass','CampusTealGlass'],public_south)
    front=min(ann,key=lambda p:p[1]);far=min((p for p in ann if p!=front),key=lambda p:p[1])
    beam('43_DetachedAnnex_LongPaleFascia','CampusLightStone',(front[0],front[1]-.10,6.47),(far[0],far[1]-.10,6.47),.195,.19)

if args.scope=='campus':add_campus()

def strip(g,L,R,A,B,m,size=1.7,lift=.078):
    cx,cy=math.ceil((R-L)/size),math.ceil((B-A)/size)
    for i in range(cx):
        for j in range(cy):
            X,X2=L+i*(R-L)/cx,L+(i+1)*(R-L)/cx;Y,Y2=A+j*(B-A)/cy,A+(j+1)*(B-A)/cy
            face(g,m,[(x,y,grade(x,y)+lift) for x,y in [(X,Y),(X2,Y),(X2,Y2),(X,Y2)]])
strip('terrain/CityHall_PublicForecourt',-W*.46,W*.476,y-21,y-.36,'Paving')
for s in (-1,1):
    l,r=sorted((s*W*.454,s*W*.171))
    strip('14_LowPlantingEdges',l,r,y-6.6,y-.81,'Grass',1.23,.124)
    for k in range(17):
        a=l+(r-l)*k/17;b=l+(r-l)*(k+1)/17;z=grade((a+b)/2,y-6.59)
        box('14_LowPlantingEdges','StepGranite',(a+b)/2,y-6.59,z+.13,b-a-.026,.23,.25)
def pine(x,y,H,idx):
    z=grade(x,y)+.13
    beam('15_PinesExterior','PineBark',(x,y,z),(x+.29,y-.13,z+H*.68),H*.085)
    for k in range(6):
        ang=k*2.399963+idx*.71;r=H*(.32-(k*.027))
        X=x+math.cos(ang)*r;Y=y+math.sin(ang)*r;Z=z+H*(.45+.079*k)
        beam('15_PinesExterior','PineBark',(x+.18,y,z+H*(.4+.06*k)),(X,Y,Z),H*.040)
        for n in range(37):
            a=rng.random()*math.tau;d=H*.31*math.sqrt(rng.random())
            px=X+math.cos(a)*d;py=Y+math.sin(a)*d;pz=Z+rng.uniform(-.13,.24)
            w=rng.uniform(.09,.27)
            m='PineLight' if n%4 else 'PineDeep'
            face('15_PinesExterior',m,[(px-w,py,pz),(px,py+w*.81,pz+.06),
                                      (px+w,py,pz+.015),(px,py-w*.81,pz-.075)])
            face('15_PinesExterior',m,[(px,py-w,pz-.045),(px,py,pz+w*.45),
                                      (px,py+w,pz+.034),(px,py,pz-w*.41)])
for k,(x,yy,h) in enumerate([(-22,y-4.0,4.2),(-15.3,y-3.9,3.25),(16,y-4.16,3.97),(22.7,y-3.74,4.25)]):pine(x,yy,h,k)
# A render-only preview ground, excluded from the web asset.
strip('90_PreviewTerrain',-96,91,y-101,y+37,'Paving',5,.018)
groups={}
for (g,m),(v,f) in batches.items():
    if g not in groups:
        c=bpy.data.collections.new(g);scene.collection.children.link(c);groups[g]=c
    mesh=bpy.data.meshes.new(g+'_'+m);mesh.from_pydata(v,[],f);mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh);groups[g].objects.link(obj);obj.data.materials.append(mats[m])
# Static name only; reuse public place name without municipal messaging.
if args.font.is_file():
    font=bpy.data.fonts.load(str(args.font))
    curve=bpy.data.curves.new('PublicCityName','FONT');curve.body='경주시청';curve.font=font
    curve.align_x='CENTER';curve.size=.55;curve.extrude=.010
    o=bpy.data.objects.new('16_PublicNameMesh',curve);scene.collection.objects.link(o)
    o.location=(W*.416,y-.546,13.91);o.rotation_euler=(math.pi/2,0,0);o.data.materials.append(mats['Sign'])
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH')
scene['Scope']='Public first-sight exterior only. No floorplans, interior, adjacent departments, public operation or access details.'
scene['Sources']='Official exterior aerial main 1582, new wing 1583, annex 1584; public dated frontage photos; OSM 1138401440 and 1333352590.'
world=bpy.data.worlds.new('Gyeongju civic daylight');world.use_nodes=True;scene.world=world
nt=world.node_tree;bg=nt.nodes['Background'];sky=nt.nodes.new('ShaderNodeTexSky')
sky.sky_type='NISHITA';sky.sun_disc=False;sky.sun_elevation=.86;sky.sun_rotation=-.85
nt.links.new(sky.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.18
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object
sun.rotation_euler=(.62,-.42,-.39);sun.data.energy=2.0;sun.data.angle=.11
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
def camera(at,look,lens):
    cam.location=at;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
camera((7.8,-88.,18.0),(-6,-7.3,7.7),36)
scene.render.engine='CYCLES';scene.cycles.samples=29
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1360;scene.render.resolution_y=820;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
if args.proof:
    camera((95,-151,125),(13,-20,9),31)
    scene.cycles.samples=20
    scene.render.resolution_x=1180;scene.render.resolution_y=788
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-cityhall-exterior.blend'),compress=True)
if args.render:
    scene.render.filepath=str(out/'gyeongju-cityhall-exterior.jpg');bpy.ops.render.render(write_still=True)
    if args.proof:camera((39,-75,32),(30,-22,8),33)
    else:camera((-18,-45.4,10.6),(0,y-1.65,7.2),41)
    scene.render.filepath=str(out/'gyeongju-cityhall-exterior-detail.jpg');bpy.ops.render.render(write_still=True)
x,y=site['center'];z=site['datum']
mx=Matrix.Translation((x*.001,y*.001,z*.001)) @ Matrix.Rotation(site['angle'],4,'Z') @ Matrix.Scale(.001,4)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type=='MESH' and not o.name.startswith('90_PreviewTerrain'):
        o.matrix_world=mx @ o.matrix_world;o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-cityhall-exterior.glb'),export_format='GLB',use_selection=True)
