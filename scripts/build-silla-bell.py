"""Reference-based Silla Great Bell pavilion. Build with Blender 4.3+."""
from pathlib import Path
import argparse, math, random, sys
import bpy

from mathutils import Vector

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
parser.add_argument("--render", action="store_true")
options = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
out = options.output.resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
asset = bpy.data.collections.new("신라대종 종각 | public pavilion")
scene.collection.children.link(asset)
studio = bpy.data.collections.new("Preview only | excluded from GLB")
scene.collection.children.link(studio)
scene["source"] = "https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4851"
scene["limits"] = "Public exterior reference-based approximation; artwork and pavilion details are not a survey."
scene["wgs84_approx_center"] = "35.840383, 129.211922"
scene["ground_aligned_origin"] = "XY pavilion center, Z=0; local south is Y negative."
r = random.Random(767)
palette = {
    "tile": ((.027,.036,.044),.83,0), "tile-light": ((.044,.056,.064),.79,0),
    "tile-ridge": ((.020,.030,.037),.82,0), "tile-end": ((.073,.086,.088),.82,0),
    "vermillion": ((.28,.037,.024),.67,0), "red-edge": ((.38,.056,.029),.72,0),
    "pine-green": ((.067,.184,.096),.70,0), "green-bright": ((.19,.34,.116),.74,0),
    "green-dark": ((.031,.096,.069),.76,0), "pine-beige": ((.61,.497,.235),.74,0),
    "blue-paint": ((.04,.117,.215),.70,0), "cinnabar": ((.43,.079,.032),.71,0),
    "granite": ((.51,.475,.410),.84,0), "granite-edge": ((.62,.574,.488),.88,0),
    "granite-dark": ((.34,.329,.296),.9,0), "plaza-warm": ((.48,.43,.37),.91,0),
    "plaza-red": ((.38,.252,.192),.92,0), "plaza-light": ((.58,.54,.46),.89,0),
    "plaza-joint": ((.29,.265,.223),.96,0), "stone-olive": ((.335,.279,.177),.97,0),
    "bronze": ((.092,.129,.112),.51,.63), "bronze-deep": ((.052,.081,.073),.55,.55),
    "bronze-relief": ((.22,.267,.201),.47,.63), "bronze-band": ((.138,.177,.136),.56,.56),
    "timber": ((.153,.077,.037),.8,0), "timber-end": ((.225,.113,.051),.8,0),
    "iron": ((.069,.083,.084),.55,.53), "rope": ((.63,.603,.51),.93,0),
    "rope-blue": ((.012,.035,.23),.84,0), "rope-red": ((.28,.025,.035),.84,0),
    "plaque": ((.014,.020,.014),.62,0), "ivory": ((.84,.809,.676),.8,0),
    "shadow": ((.092,.087,.071),.88,0),
}
materials = {}
for name, (color, roughness, metal) in palette.items():
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1)
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metal
    materials[name] = m

geometry = {}
def part(section, mat):
    return geometry.setdefault((section,mat),([],[],[]))

def geom(section, mat, points, faces, smooth=False):
    vs, fs, SS = part(section, mat)
    off = len(vs)
    vs.extend(points)
    fs.extend(tuple(off+i for i in face) for face in faces)
    SS.extend([smooth] * len(faces))

def box(section, mat, center, dim, turn=0):
    c = Vector(center)
    ca, sa = math.cos(turn), math.sin(turn)
    vs=[]
    for a,b,d in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
        x,y,z = (dim[0]*a/2,dim[1]*b/2,dim[2]*d/2)
        vs.append(c+Vector((x*ca-y*sa,x*sa+y*ca,z)))
    geom(section,mat,vs,((3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)))

def sweep(section, mat, points, radii, n=8, cap=True):
    points = list(map(Vector,points))
    vs=[]
    for i,p in enumerate(points):
        tangent=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        basis=Vector((0,0,1)) if abs(tangent.z)<.84 else Vector((1,0,0))
        u=tangent.cross(basis).normalized()
        v=tangent.cross(u).normalized()
        vs.extend(p+radii[i]*(math.cos(j*math.tau/n)*u+math.sin(j*math.tau/n)*v) for j in range(n))
    length=len(points)
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(length-1) for j in range(n)]
    geom(section,mat,vs,faces,True)
    if cap:
        geom(section,mat,vs[:n],[tuple(reversed(range(n)))])
        geom(section,mat,vs[-n:],[tuple(range(n))])

def beam(section, mat, a, b, width, depth):
    a,b=Vector(a),Vector(b)
    d=b-a
    T=d.normalized()
    v=T.cross(Vector((0,0,1)))
    if v.length<.01: v=T.cross(Vector((0,1,0)))
    U=v.normalized()*width/2
    V=T.cross(v).normalized()*depth/2
    vs=[p+s*U+t*V for p in (a,b) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    geom(section,mat,vs,((3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)))

def lathe(section, mat, center, profile, n=64, scallop=False):
    x,y,z=center
    vs=[]
    for Z,rr in profile:
        for i in range(n):
            t=i*math.tau/n
            vs.append((x+rr*math.cos(t),y+rr*math.sin(t),z+Z+(.024*math.cos(t*8)*max(0,1-Z/.27) if scallop else 0)))
    faces=[(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for k in range(len(profile)-1) for j in range(n)]
    geom(section,mat,vs,faces,True)

# Terraced stylobate and opposite public exterior steps. Stonework scale is interpreted.
box("platform","granite-dark",(0,0,.19),(13.30,14.58,.38))
for y in (-7.02,7.02):
    for i in range(28):
        x=(i-13.5)*.47
        if abs(x)<1.79: continue
        box("rough foundation",r.choice(("stone-olive","granite-dark","granite")),(x,y,.21),
            (.459,r.uniform(.24,.47),r.uniform(.20,.32)),r.uniform(-.085,.085))
for x in (-6.47,6.47):
    for i in range(30):
        y=(i-14.5)*.47
        box("rough foundation",r.choice(("stone-olive","granite-dark","granite")),(x,y,.21),
            (r.uniform(.24,.46),.46,r.uniform(.22,.33)),r.uniform(-.063,.063))
box("granite terrace","granite",(0,0,.70),(12.20,13.16,.83))
box("perimeter cap","granite-edge",(0,0,1.13),(12.35,13.36,.15))
for side in (-1,1):
    for i in range(7):
        y=side*(7.65-i*.22)
        h=(i+1)*.164
        box("stair flights","granite-edge" if i%2==0 else "granite",(0,y,h/2),(3.33,.24,h))
    for sx in (-1,1):
        beam("stair cheek","granite",(sx*1.73,side*7.78,.16),(sx*1.73,side*6.15,1.28),.25,.24)
    for i in range(-8,9):
        if abs(i)<3: continue
        box("platform ashlar joints","granite-dark",(i*.72,side*6.584,.72),(.012,.019,.56))
    for i in range(-9,10):
        box("platform ashlar joints","granite-dark",(side*6.102,i*.70,.71),(.017,.014,.56))

for ix in range(-10,11):
    for iy in range(-11,12):
        x,y=ix*.56,iy*.565
        mat="granite-dark" if (abs(x)<2.8 and abs(y)<3.0) else r.choice(("granite","granite","granite-edge"))
        box("stone floor tiles",mat,(x,y,1.214),(.548,.553,.026))
        if abs(x)<2.8 and abs(y)<3.0:
            vs=[(x+.018*math.sin(i)*.01+.237*math.cos(i*math.tau/12),y+.235*math.sin(i*math.tau/12),1.229) for i in range(12)]
            sweep("floor circular tooling","tile-end",vs+vs[:1],[.007]*13,4,False)

rail_posts=set()
def balustrade(a,b):
    A=Vector(a); B=Vector(b); count=max(1,round((B-A).length/1.26))
    for k in range(count+1):
        p=A.lerp(B,k/count)
        key=(round(p.x,4),round(p.y,4))
        if key not in rail_posts:
            rail_posts.add(key)
            box("granite guard posts","granite-edge",(p.x,p.y,1.64),(.22,.23,.91))
            box("granite guard post caps","granite",(p.x,p.y,2.115),(.27,.27,.097))
    for lev in (1.49,1.79,2.015):
        beam("granite guard rails","granite",(A.x,A.y,lev),(B.x,B.y,lev),.135,.113)
for side in (-1,1):
    balustrade((-5.72,side*6.17,0),(-1.85,side*6.17,0))
    balustrade((1.85,side*6.17,0),(5.72,side*6.17,0))
    balustrade((side*5.72,-6.17,0),(side*5.72,6.17,0))

# Red coastal daylight shifts the modern green/red palette; no photos or decals are used.
xs=(-4.53,-1.53,1.53,4.53)
ys=(-4.91,-1.62,1.62,4.91)
posts=[(x,y) for x in xs for y in ys if abs(x)==max(xs) or abs(y)==max(ys)]
def tag_band(x,y,z,rad,mat,h):
    lathe("post end paint bands",mat,(x,y,z),[(-h/2,rad),(h/2,rad)],20)
def post(x,y,h):
    z=1.24
    lathe("stone plinths","granite-edge",(x,y,z),[(0,.34),(.03,.34),(.065,.29),(.11,.27)],20)
    lathe("vermillion columns","vermillion",(x,y,z),[(.09,.251),(.43,.254),(1.6,.242),(2.9,.231),(h,.222)],24)
    for offset,mat,t in ((-.43,"red-edge",.08),(-.34,"pine-beige",.043),(-.27,"green-dark",.085),
                         (-.21,"green-bright",.09),(-.115,"blue-paint",.092),(-.06,"pine-beige",.038)):
        tag_band(x,y,z+h+offset,.231,mat,t)
    box("capital blocks","pine-green",(x,y,z+h+.105),(.68,.65,.235))
    box("capital border","green-bright",(x,y,z+h+.238),(.72,.70,.073))
for x,y in posts: post(x,y,3.09)

def cornermotif(a,b,z,axis,side):
    # Separate inlaid color strokes; combination is inspired by the visible painted trim, not a copied motif.
    for sign in (-1,1):
        point=(a+sign*.38,b,z) if axis==0 else (a,b+sign*.38,z)
        for axis2 in (-1,1):
            A=list(point); B=list(point); B[axis]+=sign*.26; B[2]+=axis2*.056
            A[2]-=axis2*.072
            beam("beam end chevrons","cinnabar",A,B,.047,.028)
            A[2]+=.038; B[2]+=.038
            beam("beam end chevrons","pine-beige",A,B,.028,.021)

for side in (-1,1):
    y=side*ys[-1]
    x=side*xs[-1]
    for z,w,h in [(4.375,.255,.225),(4.67,.34,.225),(5.025,.41,.255),(5.326,.47,.235)]:
        beam("perimeter painted timbers","pine-green",(-4.89,y,z),(4.89,y,z),w,h)
        beam("perimeter painted timbers","pine-green",(x,-5.2,z),(x,5.2,z),w,h)
        beam("painted beam edges","pine-beige",(-4.88,y+side*w/2,z-.07),(4.88,y+side*w/2,z-.07),.025,.032)
        beam("painted beam edges","pine-beige",(x+side*w/2,-5.18,z-.07),(x+side*w/2,5.18,z-.07),.025,.032)
    for i,xx in enumerate(xs):
        cornermotif(xx,y+side*.177,4.66,0,side)
        for k in range(4):
            h=4.55+k*.23
            off=.20+k*.145
            box("tiered outward brackets","pine-green",(xx,y+side*off,h),(.35,1.06+k*.12,.198))
            box("bracket tip scallops","green-bright",(xx,y+side*(off+.55+k*.05),h),(.32,.17,.156))
            box("bracket tip accent","pine-beige",(xx,y+side*(off+.60+k*.04),h-.047),(.284,.04,.035))
    for yy in ys:
        cornermotif(x+side*.177,yy,4.66,1,side)
        for k in range(4):
            h=4.55+k*.23
            off=.20+k*.145
            box("tiered outward brackets","pine-green",(x+side*off,yy,h),(1.06+k*.12,.35,.198))
            box("bracket tip scallops","green-bright",(x+side*(off+.55+k*.05),yy,h),(.17,.32,.156))
            box("bracket tip accent","pine-beige",(x+side*(off+.60+k*.04),yy,h-.047),(.04,.284,.035))
    for near,far in zip(xs,xs[1:]):
        for ratio in (.30,.70):
            q=near+(far-near)*ratio
            beam("interbay braces","pine-beige",(q-.31,y,4.47),(q,y,4.83),.16,.11)
            beam("interbay braces","green-bright",(q+.31,y,4.47),(q,y,4.83),.16,.11)
for x in xs:
    beam("exposed overhead joists","green-dark",(x,-5.1,5.31),(x,5.1,5.31),.27,.25)
for y in ys:
    beam("exposed overhead joists","pine-green",(-4.92,y,5.39),(4.92,y,5.39),.28,.26)

A,B = 7.03,7.74
def roofpoint(side,u,t):
    ring=1-t
    # Deep eaves droop around mid-bay and curl upward at the wings.
    X,Y = (A*u*ring,-B*ring) if side==0 else ((A*ring,B*u*ring) if side==1 else ((-A*u*ring,B*ring) if side==2 else (-A*ring,-B*u*ring)))
    z=5.68+3.45*t**1.40 + .70*abs(u)**5.2*ring**2.1
    return X,Y,z
for side in range(4):
    n=36 if side in (0,2) else 40
    us=[i*2/n-1 for i in range(n+1)]
    ts=[i*.978/16 for i in range(17)]
    grid=[roofpoint(side,u,t) for t in ts for u in us]
    faces=[(k*(n+1)+j,k*(n+1)+j+1,(k+1)*(n+1)+j+1,(k+1)*(n+1)+j) for k in range(len(ts)-1) for j in range(n)]
    geom("curved roof slope","tile",grid,faces)
    for u in us[1:-1]:
        pts=[(x,y,z+.031) for x,y,z in (roofpoint(side,u,t) for t in ts[:-1])]
        sweep("long tapered roof tiles",r.choice(("tile","tile","tile-light")),pts,[.084*(1-t*.79) for t in ts[:-1]],7)
        p=Vector(pts[0]); d=(p-Vector(pts[1])).normalized()
        sweep("round tile eave ends","tile-end",[p-.025*d,p+.056*d],[.081,.071],8)
    for drop,mat,w in ((.13,"green-dark",.13),(.30,"vermillion",.10),(.48,"pine-green",.09)):
        pts=[(x,y,z-drop) for x,y,z in (roofpoint(side,u,0) for u in us)]
        sweep("double-eave paint trim",mat,pts,[w]*len(pts),6)
    for u in us[::2]:
        x,y,z=roofpoint(side,u,0)
        X,Y,Z=roofpoint(side,u,.28)
        beam("exposed lower rafters","pine-green",(x,y,z-.39),(X,Y,Z-.54),.145,.132)
        beam("red rafter faces","red-edge",(x,y,z-.45),(x*.977,y*.977,z-.45),.121,.073)
        beam("exposed upper rafters","green-bright",(x*.998,y*.998,z-.20),(X,Y,Z-.27),.11,.103)
    pts=[(x,y,z+.10) for x,y,z in (roofpoint(side,1,t) for t in ts)]
    sweep("raised hip ridges","tile-ridge",pts,[.14*(1-t*.36) for t in ts],10)
    for t in (.0,.035,.07,.13):
        x,y,z=roofpoint(side,1,t)
        lathe("hip-ridge caps","tile-end",(x,y,z+.10),[(0,.104),(.16,.127),(.22,.08)],12)
lathe("central stone finial","tile-ridge",(0,0,9.05),[(0,.23),(.06,.38),(.18,.42),(.29,.35),(.40,.32),(.51,.22),(.62,.08),(.64,.003)],32)
for i in range(12):
    ang=i*math.tau/12
    sweep("finial lobes","granite-edge",[(.335*math.cos(ang),.335*math.sin(ang),9.28),(.386*math.cos(ang),.386*math.sin(ang),9.32)],[.068,.044],8)

# Measured overall bell height = 3.66 m, including stylized hanger crown.
bellZ=1.40
bellProfile=[(0,1.09),(.06,1.145),(.135,1.16),(.21,1.154),(.42,1.144),(.72,1.123),(1.15,1.090),
             (1.60,1.038),(2.05,.952),(2.47,.852),(2.73,.749),(2.87,.61),(2.94,.37),(2.96,.0)]
inner=[(2.82,.0),(2.78,.39),(2.59,.56),(2.36,.66),(2.0,.76),(1.55,.85),(1.05,.89),(.48,.932),(.10,.96),(0,.97),(0,1.09)]
lathe("신라대종 hollow bronze casting","bronze",(0,0,bellZ),bellProfile+inner,96,True)
def outer(z):
    return next((a[1]+(b[1]-a[1])*(z-a[0])/(b[0]-a[0]) for a,b in zip(bellProfile,bellProfile[1:]) if a[0]<=z<=b[0]),.72)
def bellpt(theta,z,relief=.014):
    rr=outer(z)+relief
    return rr*math.sin(theta),-rr*math.cos(theta),bellZ+z
for z in (.085,.128,.19,.27,2.53,2.71,2.82):
    rr=outer(z)
    lathe("cast border lines","bronze-band",(0,0,bellZ),[(z-.014,rr+.020),(z+.014,rr+.020)],96)
for a in (0,math.pi/2,math.pi,3*math.pi/2):
    for j in (-1,1):
        ax=a+j*.33
        for i in range(3):
            for row in range(3):
                q,z=ax+(i-1)*.112,2.20+row*.12
                xx,yy,zz=bellpt(q,z,.03)
                sweep("upper lotus bosses","bronze-relief",[(xx,yy,zz),(xx*1.043,yy*1.043,zz)],[.038,.022],10)
        border=[bellpt(ax+t,z,.030) for t,z in [(-.19,2.11),(.19,2.11),(.19,2.53),(-.19,2.53),(-.19,2.11)]]
        sweep("upper bell pattern squares","bronze-relief",border,[.016]*len(border),7,False)
    for offset in (0,.11):
        pts=[]
        for i in range(73):
            p=i*math.tau/72
            rr=.215+offset+.033*math.cos(p*8)
            pts.append(bellpt(a+rr*math.cos(p),.87+rr*math.sin(p)))
        sweep("stylized lotus strike medallions","bronze-relief",pts,[.016]*len(pts),7,False)
    for i in range(8):
        p=i*math.tau/8
        q,z=a+.103*math.cos(p),.87+.103*math.sin(p)
        p0=bellpt(q,z,.011); p1=bellpt(q,z,.037)
        sweep("lotus ring cast nodes","bronze-relief",[p0,p1],[.019,.013],7)
# Deliberately simplified flowing side relief, not copied sculptural artwork.
for k in range(4):
    a=(k+.5)*math.pi/2
    for outline in (-1,1):
        pts=[bellpt(a+outline*(.042+.075*t+.064*math.sin(t*math.tau)),.62+1.04*t,.014)
             for t in (i/30 for i in range(31))]
        sweep("abstract bell drapery relief","bronze-band",pts,[.012]*len(pts),6,False)
        for level in (.70,.89,1.08):
            pts=[bellpt(a+outline*(.092+.145*math.sin(u*math.pi)),level+u*.26,.011)
                 for u in (i/20 for i in range(21))]
            sweep("abstract bell scroll relief","bronze-band",pts,[.010]*len(pts),6,False)
for i in range(52):
    a=i*math.tau/52
    pts=[bellpt(a-.046,.28),bellpt(a-.021,.339),bellpt(a,.36),bellpt(a+.026,.337),bellpt(a+.049,.28)]
    sweep("abstract skirt relief","bronze-band",pts,[.012]*len(pts),6)
lathe("sound tube","bronze-deep",(.28,.03,bellZ+2.89),[(0,.124),(.16,.135),(.23,.094),(.51,.089),(.61,.106),(.65,.087),(.65,.053),(.31,.055)],28)
sweep("stylized suspension crown","bronze-band",[(-.34,0,bellZ+2.91),(-.29,0,bellZ+3.18),(-.24,0,bellZ+3.48),(-.03,0,bellZ+3.66),(.14,0,bellZ+3.48),(.17,0,bellZ+3.11)],[.13,.127,.117,.109,.105,.088],14)
bellSections={"신라대종 hollow bronze casting","cast border lines","upper lotus bosses","upper bell pattern squares",
              "stylized lotus strike medallions","lotus ring cast nodes","abstract skirt relief","sound tube","stylized suspension crown",
              "abstract bell drapery relief","abstract bell scroll relief"}
bellVerts=[v for (section,_),(vertices,_,_) in geometry.items() if section in bellSections for v in vertices]
bellBottom=min(v[2] for v in bellVerts)
bellTop=max(v[2] for v in bellVerts)
factor=3.66/(bellTop-bellBottom)
for (section,_),(vertices,_,_) in geometry.items():
    if section in bellSections:
        vertices[:]=[(x,y,bellBottom+(z-bellBottom)*factor) for x,y,z in vertices]
sweep("black suspension hardware","iron",[(-.04,0,bellZ+3.57),(-.04,0,5.49)],[.054,.056],12)
lathe("shadow acoustic well","shadow",(0,0,1.222),[(0,1.065),(.015,1.035),(.015,0)],64)

def striker():
    start,end=(0,-3.97,2.27),(0,-1.09,2.38)
    axis=(Vector(end)-Vector(start)).normalized()
    pts=[Vector(start).lerp(Vector(end),i/16) for i in range(17)]
    sweep("suspended timber striker","timber",pts,[.08,.188,.236]+[.255]*11+[.252,.225,.138],24)
    for f in (.12,.36,.72,.92):
        p=Vector(start).lerp(Vector(end),f)
        sweep("striker iron hoops","iron",[p-axis*.036,p+axis*.036],[.263,.263],22)
    for f in (.32,.70):
        p=Vector(start).lerp(Vector(end),f)
        P=[(p.x+.009*math.sin(i*.94),p.y+.009*math.cos(i*.94),p.z+.12+i*.10) for i in range(33)]
        sweep("striker white suspension rope","rope",P,[.036]*len(P),9)
    sweep("blue striker pull rope","rope-blue",[(-.19,-3.81,2.15),(-.21,-3.1,2.09),(-.21,-2.56,2.17),(-.198,-1.17,2.27)],[.047]*4,9)
striker()
for side in (-1,1):
    for x in (-1.35,1.35):
        lathe("public exhibit stanchions","iron",(x,side*3.73,1.226),[(0,.17),(.043,.17),(.06,.055),(.83,.055),(.874,.066),(.936,.039)],16)
    sweep("public exhibit rope barrier","rope-red",[(-1.35,side*3.73,.91+1.226),(-.49,side*3.73,1.962),(.49,side*3.73,1.962),(1.35,side*3.73,.91+1.226)],[.041]*4,8)
for side in (-1,1):
    y=side*5.047
    box("pavilion name plaques","timber",(0,y,4.96),(2.16,.17,.55))
    box("pavilion name plaques","plaque",(0,y+side*.093,4.96),(1.963,.023,.453))
font_path=Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")
if font_path.is_file():
    font=bpy.data.fonts.load(str(font_path))
    for side, sign in [(-1,"신라대종"),(1,"新羅大鐘")]:
        cv=bpy.data.curves.new(sign,'FONT'); cv.body=sign; cv.font=font
        cv.size=.397; cv.align_x='CENTER'; cv.align_y='CENTER'; cv.extrude=.004
        o=bpy.data.objects.new(sign,cv); asset.objects.link(o)
        o.location=(0,side*5.154,4.955)
        o.rotation_euler=(math.pi/2,0,math.pi if side==1 else 0)
        o.data.materials.append(materials["ivory"])
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        bpy.ops.object.convert(target='MESH'); o.select_set(False)
    if font.users == 0: bpy.data.fonts.remove(font)

# Compact editable section–material objects, with locally merged topology.
for (section,mat),(verts,faces,smooth) in geometry.items():
    mesh=bpy.data.meshes.new(section+" | "+mat)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    for poly,sm in zip(mesh.polygons,smooth): poly.use_smooth=sm
    mesh.materials.append(materials[mat])
    obj=bpy.data.objects.new(section+" | "+mat,mesh)
    asset.objects.link(obj)
    obj["reference_grade"]="photo-based stylized public exterior"
    obj["facility"]="신라대종 종각"

def preview_floor():
    geom_cache=set(geometry)
    for row in range(-17,19):
        for col in range(-14,15):
            x=(col+(.5 if row%2 else 0))*.91
            y=row*.82
            colmat=r.choice(("plaza-warm","plaza-warm","plaza-warm","plaza-light","plaza-red"))
            box("preview paving only",colmat,(x,y,-.055),(.895,.808,.106))
    for section,mat in set(geometry)-geom_cache:
        vs,fs,_=geometry[section,mat]
        m=bpy.data.meshes.new(section+" | "+mat);m.from_pydata(vs,[],fs);m.materials.append(materials[mat])
        o=bpy.data.objects.new(section+" | "+mat,m);studio.objects.link(o)

preview_floor()
def camera(name,xyz,target,lens):
    cb=bpy.data.cameras.new(name)
    cb.lens=lens
    c=bpy.data.objects.new(name,cb);studio.objects.link(c)
    c.location=xyz
    c.rotation_euler=(Vector(target)-c.location).to_track_quat("-Z","Y").to_euler()
    return c
front=camera("Pavilion southeast front",(10,-31,6.2),(0,0,4.58),48)
detail=camera("Bell and colored wood",(-5.3,-7.43,3.7),(0,0,3.20),37)
def light(name,kind,loc,focus,energy,color,size=8):
    ld=bpy.data.lights.new(name,kind);ld.energy=energy;ld.color=color
    if kind=="AREA":ld.shape="DISK";ld.size=size
    if kind=="SUN":ld.angle=.09
    o=bpy.data.objects.new(name,ld);studio.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(focus)-o.location).to_track_quat("-Z","Y").to_euler()
light("Warm late sun","SUN",(-16,-16,22),(0,0,2),2.0,(1,.843,.661))
light("Roof fill","AREA",(0,-12,11),(0,0,3),800,(.64,.75,1),9)
light("Copper glint","AREA",(6,-2,5),(0,0,2.5),365,(1,.761,.503),4)
light("Open eave bounce","AREA",(-3.5,-4.0,3.7),(0,-.3,2.7),235,(.84,.91,1),3)
world=bpy.data.worlds.new("Soft twilight sky");scene.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get("Background");bg.inputs[0].default_value=(.29,.40,.58,1);bg.inputs[1].default_value=.60
scene.render.engine='CYCLES'
scene.cycles.samples=44
scene.cycles.use_denoising=False
scene.render.resolution_x=1280
scene.render.resolution_y=1024
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=90
scene.camera=front
scene.view_settings.view_transform="AgX"

bpy.ops.wm.save_as_mainfile(filepath=str(out/"silla-great-bell.blend"),compress=True)
bpy.ops.object.select_all(action="DESELECT")
for obj in asset.objects: obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/"silla-great-bell.glb"),export_format="GLB",use_selection=True)
if options.render:
    scene.render.filepath=str(out/"silla-great-bell-exterior.jpg")
    bpy.ops.render.render(write_still=True)
    scene.camera=detail
    scene.render.resolution_percentage=75
    scene.render.filepath=str(out/"silla-great-bell-detail.jpg")
    bpy.ops.render.render(write_still=True)
