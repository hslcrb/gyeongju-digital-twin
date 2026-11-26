"""Rebuild the public Gyeongju World exterior and fantasy Draken circuit in Blender."""
import argparse
from collections import defaultdict, Counter
import gzip
import json
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector, Quaternion
from mathutils.geometry import tessellate_polygon

root=Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("out",type=Path)
parser.add_argument("--source",type=Path,default=root/'data/gyeongju-world-park-source.json')
parser.add_argument("--layout",type=Path,default=root/'data/gyeongju-world-park-layout.json')
parser.add_argument("--render",action="store_true")
parser.add_argument("--details-only",action="store_true")
args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
out=args.out.resolve()
out.mkdir(parents=True,exist_ok=True)
data=json.loads(args.source.read_text())
layout=json.loads(args.layout.read_text())
region=json.loads(gzip.decompress((root/'data/gyeongju-scene.json.gz').read_bytes()))
grid=region['grid']

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
S=.001
rng=random.Random(539019)
pal={
    "ParkGrass":(.121,.195,.101), "ParkShadow":(.087,.117,.063), "ParkBorder":(.25,.24,.193),
    "ParkBrickPath":(.38,.253,.178), "ParkPaving":(.328,.316,.268),"ParkPath":(.46,.404,.327),
    "Water":(.053,.25,.338),"BrightWater":(.08,.409,.565),"WaterEdge":(.314,.49,.481),
    "WallTan":(.46,.329,.208),"WallIvory":(.57,.476,.33),"WallGrey":(.36,.359,.324),
    "WallWarm":(.39,.219,.139),"WallWood":(.246,.125,.072),
    "RoofGreen":(.109,.185,.178),"RoofRed":(.295,.109,.059),"RoofGrey":(.145,.172,.195),"RoofBrown":(.298,.179,.107),
    "Sandstone":(.50,.406,.285),"SandstoneDark":(.304,.213,.136),"Ivory":(.75,.65,.463),"Cream":(.639,.542,.383),
    "Gold":(.80,.50,.138),"GoldShadow":(.45,.243,.073),"NameRed":(.47,.026,.050),
    "Patina":(.27,.411,.395),"PatinaDark":(.164,.259,.264),"AquaPlaza":(.252,.546,.609),"UmbrellaOrange":(.76,.224,.064),"NightBlue":(.009,.035,.082),"Glass":(.056,.118,.153),"Black":(.013,.019,.025),
    "TrackAmber":(.745,.319,.030),"TrackSteel":(.64,.234,.014),"TrackHighlight":(.91,.442,.034),
    "DragonHide":(.235,.051,.032),"DragonShade":(.103,.023,.019),"DragonBelly":(.414,.143,.052),"DragonHorn":(.177,.157,.123),"DragonEye":(.61,.31,.022),
    "BrickRust":(.27,.073,.036),"BrickLight":(.39,.135,.066),"SteelGrate":(.143,.177,.195),"DarkBolt":(.08,.063,.052),
    "TrackSupport":(.327,.121,.037),"TrackIron":(.058,.076,.091),"Concrete":(.39,.405,.395),
    "RockUmber":(.247,.163,.112),"RockOchre":(.383,.263,.162),"RockAsh":(.303,.265,.214),
    "RailFence":(.115,.170,.172),"QueueRed":(.543,.052,.032),"Pine":(.043,.115,.061),"PineLight":(.071,.173,.084),
    "Leaf":(.171,.303,.109),"LeafLight":(.287,.387,.148),"Bark":(.147,.094,.06),"Flower":(.46,.056,.115),
}
mats={}
for key,col in pal.items():
    mat=bpy.data.materials.new(key)
    mat.diffuse_color=(*col,1)
    mat.use_nodes=True
    b=mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1)
    b.inputs['Metallic'].default_value=.58 if key in {'TrackAmber','TrackSteel','TrackHighlight','Gold','TrackIron'} else .0
    b.inputs['Roughness'].default_value=.22 if key in {'Glass','BrightWater','Water'} else .39 if key in {'TrackAmber','TrackSteel','Gold'} else .79
    mats[key]=mat

def terrain(x,y):
    h=grid['heights']
    u=max(0,min(len(h[0])-1.000001,(x-grid['x'])/grid['step']))
    v=max(0,min(len(h)-1.000001,(y-grid['y'])/grid['step']))
    i,j=int(u),int(v)
    u,v=u-i,v-j
    a,b,c,d=h[j][i],h[j][i+1],h[j+1][i],h[j+1][i+1]
    return 2*(a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v)

batches=defaultdict(lambda:[[],[]])
def face(name,mat,pts):
    verts,polys=batches[name,mat]
    polys.append(tuple(range(len(verts),len(verts)+len(pts))))
    verts.extend(tuple(p) for p in pts)

def cell(name,mat,v):
    for ix in ((3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
        face(name,mat,[v[i] for i in ix])

def box(name,mat,centre,dims,transform=None):
    x,y,z=centre
    w,d,h=dims
    verts=[(x+i*w/2,y+j*d/2,z+k*h/2) for i,j,k in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
    cell(name,mat,[transform(v) for v in verts] if transform else verts)

Z=Vector((0,0,1))
def tube(name,mat,begin,end,r0,r1=None,n=8):
    a,b=Vector(begin),Vector(end)
    v=b-a
    if v.length<.002:return
    t=v.normalized()
    u=t.cross(Z if abs(t.z)<.94 else Vector((1,0,0))).normalized()
    w=t.cross(u)
    r1=r0 if r1 is None else r1
    rings=[[p+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*w) for i in range(n)] for p,r in ((a,r0),(b,r1))]
    for i in range(n):
        j=(i+1)%n
        face(name,mat,[rings[0][i],rings[0][j],rings[1][j],rings[1][i]])
    face(name,mat,rings[1])

def ccw(coords):
    p=[tuple(v) for v in coords]
    if p[0]==p[-1]:p.pop()
    if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))<0:p.reverse()
    return p

def fill(group,mat,pts):
    for tri in tessellate_polygon([[Vector(v) for v in pts]]):
        face(group,mat,[pts[i] for i in tri] if isinstance(tri[0],int) else tri)

def shell(group,wall,roof,coords,height,levels=None):
    pts=ccw(coords)
    base=min(terrain(*p) for p in pts)-.18
    top=max(terrain(*p) for p in pts)+height
    cap=[(*p,top) for p in pts]
    for a,b in zip(pts,pts[1:]+pts[:1]):
        face(group,wall,[(*a,base),(*b,base),(*b,top),(*a,top)])
    fill(group,roof,cap)
    return top

def ribbon(group,mat,coords,width,lift=.53):
    if len(coords)<2:return
    pts=[Vector(p) for p in coords]
    sections=[]
    for i,p in enumerate(pts):
        tangent=pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]
        u=Vector((-tangent.y,tangent.x)).normalized()*(width/2)
        z=terrain(*p)+lift
        sections.append([(*(p+u),z),(*(p-u),z)])
    for a,b in zip(sections,sections[1:]):
        face(group,mat,[a[0],a[1],b[1],b[0]])
        for j in (0,1):
            q,r=a[j],b[j]
            qa=(*q[:2],terrain(*q[:2])-.10)
            ra=(*r[:2],terrain(*r[:2])-.10)
            face(group,mat,[q,r,ra,qa] if j==0 else [r,q,qa,ra])

def transform(centre,heading):
    x,y=centre
    z=terrain(x,y)
    a=math.radians(heading)
    f=Vector((math.sin(a),math.cos(a),0))
    r=Vector((f.y,-f.x,0))
    origin=Vector((x,y,z))
    return lambda p:origin+r*p[0]+f*p[1]+Z*p[2]

def label(group,mat,text,p,width,size,trans):
    curve=bpy.data.curves.new(group+'Text','FONT')
    curve.body=text;curve.align_x='CENTER';curve.align_y='CENTER'
    curve.size=size;curve.extrude=.028;curve.bevel_depth=.011;curve.bevel_resolution=1
    obj=bpy.data.objects.new(group+'Text',curve)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    evaluated=obj.evaluated_get(dg)
    mesh=evaluated.to_mesh()
    if not mesh.vertices:
        evaluated.to_mesh_clear(); bpy.data.objects.remove(obj,do_unlink=True);return
    bx=max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices)
    sx=min(1,width/max(.01,bx))
    pts=[trans((p[0]+v.co.x*sx,p[1]+v.co.z,p[2]+v.co.y)) for v in mesh.vertices]
    for poly in mesh.polygons:face(group,mat,[pts[i] for i in poly.vertices])
    evaluated.to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.curves.remove(curve)

def arche(group,mat,trans,cx,y0,y1,z,r,band,theta0=0,theta1=math.pi,parts=28):
    for i in range(parts):
        a=theta0+(theta1-theta0)*i/parts
        b=theta0+(theta1-theta0)*(i+1)/parts
        v=[trans((cx+s*math.cos(t),h,z+s*math.sin(t))) for h in (y0,y1) for s,t in ((r,a),(r,b),(r+band,b),(r+band,a))]
        cell(group,mat,v)

def polygon(group,mat,coords,lift):
    fill(group,mat,[(*p,terrain(*p)+lift) for p in ccw(coords)])

def tree(name,x,y,scale,kind='pine'):
    z=terrain(x,y)
    tube(name,'Bark',(x,y,z),(x,y,z+scale*.69),.20,.10,6)
    if kind=='pine':
        for i in range(3):tube(name,'Pine' if i==0 else 'PineLight',(x,y,z+scale*(.22+.19*i)),(x,y,z+scale*(.64+.19*i)),scale*(.25-.050*i),.03,7)
    else:
        tube(name,'Leaf',(x,y,z+.38*scale),(x,y,z+.66*scale),.15,.31*scale,7)
        tube(name,'LeafLight',(x,y,z+.66*scale),(x,y,z+scale),.31*scale,.04,7)

stats=Counter()
bounds=layout['parkBounds']
for rec in data['features']:
    i,t,pts=rec['id'],rec['tags'],rec['points']
    if i in layout.get('replacementWayIds',[]) or i in layout.get('drakenWayIds',[]):continue
    cx=sum(p[0] for p in pts)/len(pts); cy=sum(p[1] for p in pts)/len(pts)
    if not (bounds[0]<=cx<=bounds[2] and bounds[1]<=cy<=bounds[3]):continue
    closed=len(pts)>=4 and pts[0]==pts[-1]
    if i in (data['source']['parkBoundaryWay'],1001914965):
        ribbon('Park_Map_OSM_ParkOutline','ParkBorder',pts,.45,.51)
        stats['parkBoundaries']+=1
    elif i==693915532:
        # Large unresolved polygon crosses the photographed ticket plaza and open
        # portals. Keep its sourced outline, not a fabricated obstructive block.
        ribbon('Park_Map_GateContextOutline','ParkBorder',pts,.22,.40)
        stats['gateContextOutline']+=1
    elif 'building' in t and closed:
        variants=['WallTan','WallIvory','WallWarm','WallGrey','WallWood']
        roofs=['RoofRed','RoofGreen','RoofGrey','RoofBrown']
        try:
            h=float(t.get('height','').replace(' m','')); assert .4<h<28
        except (ValueError,AssertionError):
            try:h=2.9*min(5,max(1,float(t.get('building:levels',1))))+.7
            except ValueError:h=4.2
        name='Park_Map_OSM_Buildings'
        shell(name,variants[i%len(variants)],roofs[i%len(roofs)],pts,h)
        stats['buildingFootprints']+=1
    elif closed and ('water' in t or t.get('natural')=='water' or t.get('leisure')=='swimming_pool'):
        polygon('Park_Map_OSM_Water','BrightWater' if t.get('leisure')=='swimming_pool' else 'Water',pts,.61)
        stats['waterFootprints']+=1
    elif closed and (t.get('landuse') in {'grass','forest','flowerbed','recreation_ground'} or t.get('leisure')=='garden' or t.get('natural') in {'wood','scrub'}):
        polygon('Park_Map_OSM_Green','ParkGrass',pts,.49)
        stats['greenFootprints']+=1
    elif closed and (t.get('tourism')=='attraction' or 'attraction' in t or 'leisure' in t or t.get('amenity')=='parking' or t.get('landuse')=='winter_sports'):
        extent=max(max(p[j] for p in pts)-min(p[j] for p in pts) for j in range(2))
        if extent>100:
            ribbon('Park_Map_OSM_ActivityZone','ParkPaving',pts,.90,.51)
        else:
            polygon('Park_Map_OSM_AttractionFootprint','ParkPaving',pts,.43)
        stats['attractionFootprints']+=1
    elif t.get('route')=='ferry':
        ribbon('Park_Map_WaterRideRoute','Water',pts,3.25,.45)
        stats['waterRideRoutes']+=1
    elif t.get('railway') in {'rail','roller_coaster'} or t.get('attraction')=='roller_coaster':
        ribbon('Park_Map_OtherRail','TrackIron',pts,1.25,.65)
        stats['otherRailOutlines']+=1
    elif 'highway' in t and t.get('highway') not in {'primary','secondary','tertiary','trunk','motorway'}:
        ribbon('Park_Map_OSM_InteriorWalks','ParkPath' if t['highway'] in {'footway','path','steps','pedestrian'} else 'ParkPaving',pts,
               2.3 if t['highway'] in {'footway','path','steps'} else 4.3,.55)
        stats['mappedInteriorWays']+=1
    elif 'barrier' in t:
        for a,b in zip(pts,pts[1:]):
            if math.dist(a,b)<85:
                tube('Park_Map_OSM_Boundary','RailFence',(*a,terrain(*a)+.87),(*b,terrain(*b)+.87),.088,n=5)
        stats['barrierOutlines']+=1

def main_gate():
    t=transform(layout['gate'],layout['gateHeading'])
    group='Park_MainGate'
    B=lambda m,x,y,z,w,d,h:box(group,m,(x,y,z),(w,d,h),t)
    # Photographed asymmetry: square logo tower left; domed, tall-windowed rotunda right.
    B('Sandstone',-13.8,1.85,5.62,9.4,8.1,11.22)
    for z,h in ((.35,.54),(1.03,.19),(6.8,.29),(7.4,.46),(11.22,.57),(11.55,.20)):
        B('Cream',-13.8,1.85,z,9.68,8.41,h)
    cx,cy=14.8,1.70
    R=4.72
    tube(group,'Sandstone',t((cx,cy,.05)),t((cx,cy,8.15)),R,n=40)
    for z,r,d in ((.14,4.85,.26),(3.50,4.85,.22),(7.73,4.85,.23),(8.22,5.10,.37)):
        tube(group,'Ivory',t((cx,cy,z)),t((cx,cy,z+d)),r,n=40)
    # Segmented shallow verdigris dome and its raised ribs, not a cone.
    rings=[[t((cx+4.69*math.cos(a)*math.cos(i*math.tau/48),cy+4.69*math.cos(a)*math.sin(i*math.tau/48),8.61+3.30*math.sin(a))) for i in range(48)]
           for a in [math.pi*j/18 for j in range(10)]]
    for row,nxt in zip(rings,rings[1:]):
        for j in range(48):
            k=(j+1)%48
            face(group,'Patina' if j%3 else 'PatinaDark',[row[j],row[k],nxt[k],nxt[j]])
    for j in range(0,48,6):
        for row,nxt in zip(rings,rings[1:]):tube(group,'GoldShadow',row[j],nxt[j],.038,n=5)
    tube(group,'TrackIron',t((cx,cy,11.80)),t((cx,cy,12.59)),.19,.075,n=8)
    tube(group,'TrackIron',t((cx,cy,12.5)),t((cx,cy,13.62)),.081,.010,n=8)
    for a in [math.radians(i) for i in range(0,360,24)]:
        u,v=math.cos(a),math.sin(a)
        def spin(p):
            return t((cx+u*p[1]-v*p[0],cy+v*p[1]+u*p[0],p[2]))
        box(group,'SandstoneDark',(0,R+.025,5.48),(.95,.18,2.52),spin)
        box(group,'Glass',(0,R+.13,5.47),(.68,.041,2.22),spin)
        box(group,'TrackIron',(0,R+.16,5.53),(.035,.024,2.19),spin)
        box(group,'Ivory',(0,R+.13,6.85),(1.15,.23,.20),spin)
        box(group,'GoldShadow',(0,R+.06,7.34),(.64,.13,.38),spin)
    def roundel(x,y,z,rotate=False):
        def r(p):
            a,b,c=p
            return t((x+b,y+a,z+c) if rotate else (x+a,y+b,z+c))
        tube(group,'GoldShadow',r((0,.05,0)),r((0,-.15,0)),2.14,n=28)
        tube(group,'Ivory',r((0,-.15,0)),r((0,-.22,0)),2.05,n=28)
        for i in range(3):
            coords=[r((.99*math.cos(q),-.27,.54+.91*math.sin(q))) for q in [math.radians(j) for j in range(23+i*41,258+i*41,11)]]
            for a,b in zip(coords,coords[1:]):tube(group,'PatinaDark' if i%2 else 'NightBlue',a,b,.082,n=7)
        label(group,'NightBlue','GYEONGJUWORLD',(0,-.274,-.68),3.78,.50,r)
    roundel(-13.85,-2.24,10.47)
    roundel(-18.47,2.20,10.47,True)
    # Low threshold wings, relief panel band, open ticket choke points.
    B('Sandstone',-23.4,1.12,2.84,10.8,7.18,5.57)
    B('RoofGrey',-23.4,1.17,5.72,11.2,7.68,.42)
    for x in (-26.8,-22.7,-18.8,-11.25,-8.0,8.3,11.3):
        B('Glass',x,-2.49,2.36,2.84,.12,1.55)
        for dx in (-1.31,-.44,.44,1.31):B('GoldShadow',x+dx,-2.54,2.37,.074,.16,1.63)
        B('Ivory',x,-2.58,1.51,3.07,.44,.17)
    B('SandstoneDark',0,.2,5.49,25.8,3.9,.90)
    B('Sandstone',-7.3,-1.72,5.70,42.4,.55,1.52)
    for i in range(22):
        x=-27.52+i*1.95
        B('Ivory',x,-2.03,5.73,1.91,.14,1.33)
        B('SandstoneDark',x,-2.13,5.73,1.67,.095,1.10)
        tube(group,'GoldShadow',t((x,-2.18,5.73)),t((x,-2.24,5.73)),.18,n=12)
        for j in range(12):
            a=math.tau*j/12
            a0=t((x+.16*math.cos(a),-2.25,5.73+.16*math.sin(a)))
            a1=t((x+.49*math.cos(a+.22),-2.23,5.73+.36*math.sin(a+.22)))
            tube(group,'Gold',a0,a1,.049,.016,n=6)
        for xoff in (-.66,.66):
            for zoff in (-.35,.35):
                tube(group,'GoldShadow',t((x+xoff,-2.20,5.73+zoff)),t((x+xoff,-2.23,5.73+zoff)),.077,n=7)
    for y0,y1,r,w,m in [(-1.18,-.83,5.72,.40,'SandstoneDark'),(-1.27,-.72,6.08,.28,'Ivory'),
                         (-.80,1.34,5.82,.58,'Sandstone')]:
        arche(group,m,t,0,y0,y1,3.29,r,w,math.radians(25),math.radians(155),28)
    for i in range(7):
        a=math.radians(28+i*(124/6))
        px=5.84*math.cos(a); zz=3.29+5.84*math.sin(a)
        tube(group,'Ivory',t((px,-1.27,zz)),t((px,-1.42,zz)),.115,n=7)
    tube(group,'Gold',t((0,-.72,9.63)),t((0,-.72,10.52)),.23,.020,n=8)
    label(group,'NameRed','GYEONGJU',(-4.5,-2.28,6.83),6.10,1.06,t)
    label(group,'Ivory','WORLD',(1.25,-2.28,6.83),4.59,1.08,t)
    label(group,'NameRed','AMUSEMENTS',(7.31,-2.28,6.83),7.01,1.08,t)
    # Gold-edged red stars as actual shallow reliefs above the ticket corridor.
    def star(x,z,r,angle):
        pts=[]
        for i in range(10):
            a=angle+math.tau*i/10
            k=r if i%2==0 else r*.41
            pts.append((x+k*math.cos(a),z+k*math.sin(a)))
        for i,((x0,z0),(x1,z1)) in enumerate(zip(pts,pts[1:]+pts[:1])):
            face(group,'Gold',[t((x,-2.45,z)),t((x0,-2.45,z0)),t((x1,-2.45,z1))])
            face(group,'NameRed',[t((x,-2.52,z)),t((x+(x0-x)*.85,-2.52,z+(z0-z)*.85)),t((x+(x1-x)*.85,-2.52,z+(z1-z)*.85))])
    for x,z,r,angle in ((-24.3,6.14,1.50,1.46),(-20.3,7.37,1.27,1.66),(-13.9,6.39,2.08,1.56),(12.0,6.84,1.95,1.79)):
        star(x,z,r,angle)
    # Ashlar pilasters frame the real openings beneath the relief fascia.
    for x in (-9.88,10.18):
        B('SandstoneDark',x,-.47,2.67,1.46,2.7,5.25)
        for i in range(10):
            for j in range(3):
                z=.28+i*.51
                B(('Sandstone','RockAsh','Cream')[(i+j*2)%3],x+(j-1)*.46,-1.88,z,.449,.15,.484)
        B('Ivory',x,-1.08,4.99,1.70,1.60,.29)
    # Movable blocks stay below the carved fascia, so portal sightlines are open.
    for x in (-6,-3.8,-1.6,.6,2.8,5.0,7.2):
        B('RoofGreen',x,-1.20,1.41,1.46,1.56,2.82)
        B('Glass',x,-2.02,2.05,1.27,.095,1.15)
        B('Ivory',x,-2.04,1.49,1.48,.22,.13)
        B('Ivory',x,-1.28,2.85,1.66,1.85,.16)
        lo,hi=-2.30,-.28
        ridge=3.36
        for j in (-1,1):
            face(group,'Patina',[t((x+j*.85,lo,2.93)),t((x+j*.85,hi,2.93)),t((x,hi,ridge)),t((x,lo,ridge))])
        face(group,'Ivory',[t((x-.85,lo,2.93)),t((x,lo,ridge)),t((x+.85,lo,2.93))])
        tube(group,'GoldShadow',t((x,lo-.015,3.07)),t((x,lo-.07,3.07)),.060,n=8)
    # Paved forecourt / blue circular paint field shown in dated gate view.
    def drape(p):
        q=t(p)
        return (q.x,q.y,terrain(q.x,q.y)+p[2])
    # Forecourt stays on the exact same DSM as the city, including in web view.
    pts=[drape((-3.0+15.9*math.cos(a),-17.3+10.0*math.sin(a),.65)) for a in [math.tau*i/64 for i in range(64)]]
    fill(group,'AquaPlaza',pts)
    for i in range(64):
        a,b=math.tau*i/64,math.tau*(i+1)/64
        face(group,'ParkBorder',[drape((-3+r*math.cos(q),-17.3+(r/15.9)*10*math.sin(q),.66)) for r,q in ((15.9,a),(15.9,b),(16.5,b),(16.5,a))])
        face(group,'RockAsh',[drape((-3+16.5*math.cos(q),-17.3+(16.5/15.9)*10*math.sin(q),z)) for q,z in ((b,.66),(a,.66),(a,-.12),(b,-.12))])
    for x in (-25,-20.6,-15.3):
        tube(group,'TrackIron',t((x,-7.9,.2)),t((x,-7.9,3.35)),.055,n=6)
        tube(group,'UmbrellaOrange',t((x,-7.9,2.72)),t((x,-7.9,3.53)),2.12,.105,n=8)

def draken_station():
    t=transform(layout['stationBuilding'],layout['stationHeading'])
    group='Park_DrakenStation'
    B=lambda m,x,y,z,w,d,h:box(group,m,(x,y,z),(w,d,h),t)
    # Irregular valley brick, arched bars, dark timber eaves. Boarding space stays open.
    rail_height=layout.get('stationTrackHeight',6)
    for x in (-13.6,13.6):
        B('WallWarm',x,1,4.25,8.6,18,8.45)
        for dx in (-3.1,0,3.1):
            B('SandstoneDark',x+dx,-8.14,3.2,.54,.43,6.2)
        B('RoofBrown',x,1.4,8.62,9.32,19.20,.60)
        for y in (-5.3,.9,6.4):
            # Window opening accents on the outside walls and wrought grille.
            s=1 if x>0 else -1
            B('RockOchre',x+s*4.34,y,4.25,.18,2.12,3.0)
            B('Black',x+s*4.47,y,4.33,.12,1.62,2.32)
            for dy in (-.47,-.16,.16,.47):B('TrackIron',x+s*4.56,y+dy,4.3,.16,.06,2.41)
        for k in range(18):
            z=.22+k*.40
            for i in range(8):
                delta=(i-3.5)*1.06+(k%2)*.30
                col=rng.choice(['RockOchre','RockUmber','RockAsh','WallWarm'])
                B(col,x+delta,-8.02-rng.random()*.055,z,.93+rng.random()*.09,.12,.35)
    for x in (-10,-7.5,7.5,10):
        B('RailFence',x,0,rail_height-1, .29,15,.14)
    B('WallWood',0,.7,rail_height+3.4,28.4,18,.38)
    B('RoofBrown',0,.6,rail_height+3.75,29.2,19.1,.34)
    # Rhythmic cornice ends & orange-framed sign.
    for x in range(-13,14):
        B('SandstoneDark',x,-8.80,rail_height+3.48,.22,1.1,.38)
    B('Black',0,-9.05,rail_height+2.7,5.6,.20,.93)
    label(group,'TrackHighlight','DRAKEN',(0,-9.20,rail_height+2.70),4.5,.82,t)
    for x in (-15.1,15.1):
        B('WallWarm',x,-11,.35,4,3,.7)
        B('ParkGrass',x,-11,.74,3.78,2.78,.18)
        for a in range(11):
            px=x+rng.uniform(-1.7,1.7);py=-11+rng.uniform(-1.22,1.22)
            tube(group,'Flower',t((px,py,.83)),t((px,py,1.05)),.095,.14,5)
    for x in (-8,-5,-2,1,4,7):
        B('TrackIron',x,-12.3,.63,.075,.075,1.18)
        if x<7:tube(group,'QueueRed',t((x,-12.3,1.01)),t((x+3,-12.3,1.01)),.026,n=5)

def valley_portal():
    # The photographed Draken Valley portal is separate from the loading shed.
    t=transform((6489.1,667.8),142)
    name='Park_DrakenPortal'
    B=lambda m,x,y,z,w,d,h:box(name,m,(x,y,z),(w,d,h),t)
    for side in (-1,1):
        x=side*4.25
        B('BrickRust',x,0,3.25,2.9,2.65,6.5)
        for row in range(24):
            for col in range(7):
                dx=(col-3)*.399+(.16 if row%2 else 0)
                B(('BrickRust','BrickLight','RockUmber')[(row*5+col)%3],x+dx,-1.35,(row+.5)*.27,.376,.10,.244)
        for z in (.35,3.45,6.24):
            B('Sandstone',x,-1.46,z,3.16,.53,.31)
        for dz in range(8):
            z=1.22+dz*.60
            B('SandstoneDark',x-side*1.42,-1.41,z,.36,.20,.54)
        B('Sandstone',x,-1.52,2.29,1.25,.19,2.63)
        B('Black',x,-1.65,2.29,.92,.08,1.98)
        for offset in (-.30,0,.30):
            B('TrackIron',x+offset,-1.72,2.30,.067,.09,1.94)
        for z in (1.58,2.02,2.47,2.90):
            B('TrackIron',x,-1.73,z,.93,.12,.06)
    # Segmented ashlar voussoirs leave a real opening, not a texture-darkened box.
    arche(name,'RockOchre',t,0,-1.40,1.26,3.68,2.80,.70,parts=17)
    arche(name,'Sandstone',t,0,-1.58,-1.28,3.68,3.48,.20,parts=34)
    for i in range(17):
        a,b=(i+.07)*math.pi/17,(i+.93)*math.pi/17
        arche(name,('Sandstone','SandstoneDark','RockOchre')[i%3],t,0,-1.69,-1.45,3.68,2.80,.63,a,b,1)
    B('WallWood',0,-1.67,7.52,11.52,.36,.82)
    B('RockUmber',0,-1.45,7.91,11.96,.50,.21)
    label(name,'Gold','DRAKEN',(0,-1.93,7.48),5.42,.59,t)
    # The reference's asymmetric tower and slender pointed Gothic openings.
    for x,h in ((-4.65,11.55),(4.58,9.48)):
        B('BrickRust',x,.36,(h+6.5)/2,2.64,2.47,h-6.5)
        for z in (6.71,h-.28,h):
            B('Sandstone',x,.25,z,2.86,2.67,.22)
        B('Black',x,-.91,h-2.03,.59,.16,1.56)
        arche(name,'Sandstone',t,x,-1.10,-.82,h-1.29,.31,.17,parts=12)
        tube(name,'RoofGreen',t((x,.36,h+.07)),t((x,.36,h+1.64)),1.84,.20,n=8)
        tube(name,'DarkBolt',t((x,.36,h+1.60)),t((x,.36,h+2.26)),.104,.02,n=8)

    group='Park_DrakenDragon'
    # Sculpted open-jawed sculpture: continuous, tapering neck; no stacked primitives.
    def sweep(rings,material,n=26,detail=False):
        # The spine curve is in the façade's coordinate system.
        pts=[Vector(q[:3]) for q in rings]
        rows=[]
        for i,(x,y,z,a,b) in enumerate(rings):
            tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
            right=tangent.cross(Vector((0,1,0))).normalized()
            side=tangent.cross(right)
            rows.append([pts[i]+right*(math.cos(j*math.tau/n)*a)+side*(math.sin(j*math.tau/n)*b) for j in range(n)])
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            for j in range(n):
                k=(j+1)%n
                m='DragonBelly' if detail and n*.59<j<n*.87 else material
                face(group,m,[t(a[j]),t(a[k]),t(b[k]),t(b[j])])
                if detail and (j+i)%2==0 and m==material:
                    center=(a[j]+a[k]+b[j]+b[k])*.25
                    normal=center-(pts[i]+pts[i+1])*.5
                    tip=center+normal.normalized()*.049
                    for p,q in ((a[j],a[k]),(a[k],b[k]),(b[k],b[j]),(b[j],a[j])):
                        face(group,'DragonHide' if (i+j)%5 else 'DragonShade',
                             [t(p.lerp(center,.31)),t(q.lerp(center,.31)),t(tip)])
        face(group,material,[t(v) for v in rows[0][::-1]])
        face(group,material,[t(v) for v in rows[-1]])
    spine=[(-6.34,-3.15,.43,1.13,.82),(-6.51,-3.06,1.02,1.17,.85),(-6.83,-2.95,1.64,1.08,.79),
           (-7.11,-2.88,2.30,1.0,.71),(-7.31,-2.79,2.99,.87,.65),(-7.34,-2.75,3.64,.80,.59),
           (-7.18,-2.79,4.27,.70,.54),(-6.82,-2.94,4.83,.64,.48),(-6.31,-3.14,5.19,.55,.44),
           (-5.78,-3.37,5.31,.54,.46),(-5.22,-3.51,5.28,.56,.51),(-4.80,-3.63,5.20,.51,.49),
           (-4.43,-3.75,5.08,.32,.38),(-3.92,-3.88,5.15,.28,.28),(-3.56,-3.93,5.25,.13,.21)]
    # Subdivide the sculpted silhouette with a local cubic; retain its deliberate hook.
    dense=[]
    for i in range(len(spine)-1):
        a,b,c,d=spine[max(0,i-1)],spine[i],spine[i+1],spine[min(len(spine)-1,i+2)]
        for j in range(4):
            f=j/4
            dense.append(tuple(.5*((2*v)+(-u+w)*f+(2*u-5*v+4*w-x)*f*f+(-u+3*v-3*w+x)*f*f*f)
                               for u,v,w,x in zip(a,b,c,d)))
    sweep([*dense,spine[-1]],'DragonHide',56,True)
    sweep([(-5.22,-3.55,4.91,.41,.44),(-4.88,-3.71,4.59,.25,.34),(-4.40,-3.81,4.52,.17,.26),(-3.88,-3.89,4.63,.11,.16),(-3.66,-3.96,4.79,.06,.10)],'DragonShade',24)
    for i,(x,y,z,a,b) in enumerate(spine[3:12]):
        sign=-1 if i<4 else 1
        sweep([(x-a*.6,y+.28,z+a*.51,.17,.17),(x-.27,y+.41,z+a+.52,.10,.10),
               (x-.50*sign,y+.48,z+a+.70,.025,.025)],'DragonHorn',12)
    for side in (-1,1):
        x,z=-5.13,5.43
        y=-3.59+side*.40
        tube(group,'DragonShade',t((x,y,z)),t((x,y+side*.082,z)),.23,n=18)
        tube(group,'DragonEye',t((x,y+side*.080,z)),t((x,y+side*.110,z)),.138,n=18)
        tube(group,'Black',t((x+.056,y+side*.108,z-.038)),t((x+.056,y+side*.126,z+.038)),.025,n=10)
        for q in range(8):
            x=-4.84+.145*q;y=-3.63+side*.27-.032*q;z=4.95+.012*q
            tube(group,'Ivory',t((x,y,z)),t((x+.037,y-.019,z-.24+.012*q)),.055,.012,n=9)
    # Folded wing membrane uses curved spans between the prominent finger bones.
    base=Vector((-7.05,-2.64,2.76))
    tip=Vector((-11.4,-1.67,7.82))
    perimeter=[tip,Vector((-10.87,-1.31,6.63)),Vector((-10.2,-1.35,5.31)),
               Vector((-9.20,-1.24,4.17)),Vector((-8.33,-1.62,3.57)),base]
    for i,(p,q) in enumerate(zip(perimeter,perimeter[1:])):
        rows=[]
        for j in range(12):
            f=(j+1)/12
            rows.append([base+(p.lerp(q,k/10)-base)*f+Vector((0,-.32*math.sin(math.pi*k/10)*math.sin(math.pi*f),0)) for k in range(11)])
        for a,b in zip(rows,rows[1:]):
            for k in range(10): face(group,'DragonShade' if i%2 else 'DragonHide',[t(a[k]),t(b[k]),t(b[k+1]),t(a[k+1])])
        tube(group,'DragonBelly',t(base),t(p),.093,.028,n=11)
        tube(group,'DragonHorn',t(p),t(p+(p-base).normalized()*.22),.063,.008,n=10)

def arc_profile(keys, s):
    # Monotone Hermite profile: smooth without inventing overshoot at elevation keys.
    for i in range(len(keys)-1):
        a,b=keys[i],keys[i+1]
        if s<=b[0]:break
    delta=b[0]-a[0]
    sec=(b[1]-a[1])/delta
    def slope(j):
        if j==0 or j==len(keys)-1:return 0
        a,b,c=keys[j-1:j+2]
        x,y=b[0]-a[0],c[0]-b[0]
        u,v=(b[1]-a[1])/x,(c[1]-b[1])/y
        if u*v<=0:return 0
        return (3*(x+y))/((2*y+x)/u+(y+2*x)/v)
    f=min(1,max(0,(s-a[0])/delta))
    f2,f3=f*f,f*f*f
    return (2*f3-3*f2+1)*a[1]+(f3-2*f2+f)*delta*slope(i)+(-2*f3+3*f2)*b[1]+(f3-f2)*delta*slope(i+1)

def rounded_plan(points):
    # Soften mapped vertices by less than 0.7m; the datum at the station is exact.
    points=list(map(Vector,points))
    result=[tuple(points[0])]
    for i in range(1,len(points)):
        p=points[i]
        a,c=points[i-1]-p,points[(i+1)%len(points)]-p
        rr=min(.68,a.length*.25,c.length*.25)
        q,t=p+a.normalized()*rr,p+c.normalized()*rr
        result.extend(tuple(q*(1-f)**2+p*(2*f*(1-f))+t*f*f) for f in (0,.25,.5,.75,1))
    return result

def ride():
    path=layout['drakenCenterline']
    knots=layout.get('drakenProfile',[[0,6],[.055,8],[.162,63],[.184,63],[.204,4],[.253,44],[.291,6],[.38,19],[.45,10],[.515,41],[.55,41],[.587,3],[.64,31],[.72,13],[.803,5],[.87,12],[.94,7],[1,6]])
    xy=rounded_plan(path)
    stations=[0]
    for a,b in zip(xy,xy[1:]+xy[:1]):stations.append(stations[-1]+math.dist(a,b))
    datum=terrain(*path[0])
    roll_profile=layout.get('drakenBank',[[0,0],[1,0]])
    centers=[]; fractions=[]
    def center(a,b,f,frac):
        x=a[0]+f*(b[0]-a[0]); y=a[1]+f*(b[1]-a[1])
        return Vector((x,y,max(terrain(x,y)+1.1,datum+arc_profile(knots,frac))))
    for i,(a,b) in enumerate(zip(xy,xy[1:]+xy[:1])):
        start,end=stations[i]/stations[-1],stations[i+1]/stations[-1]
        spacing=.18 if start<.120 and end>.105 else 1.75
        n=max(1,math.ceil(math.dist(a,b)/spacing))
        for j in range(n):
            f=j/n;frac=start+(end-start)*f
            centers.append(center(a,b,f,frac))
            fractions.append(frac)
    lengths=[f*stations[-1] for f in fractions]
    frames=[]
    N=len(centers)
    for i,p in enumerate(centers):
        d=(centers[(i+1)%N]-centers[(i-1)%N]).normalized()
        right=d.cross(Z).normalized()
        if right.length<.1:right=Vector((0,1,0))
        roll=math.radians(arc_profile(roll_profile,fractions[i]))
        bank=Quaternion(d,roll)
        frames.append((bank@right,bank@right.cross(d).normalized()))
    def continuous(group,mat,radii,dx,dz,Nv=8):
        rings=[]
        for p,(u,v) in zip(centers,frames):
            rings.append([p+u*(dx+radii[0]*math.cos(j*math.tau/Nv))+v*(dz+radii[1]*math.sin(j*math.tau/Nv)) for j in range(Nv)])
        for prev,nxt in zip(rings,rings[1:]+rings[:1]):
            for j in range(Nv):
                k=(j+1)%Nv
                face(group,mat,[prev[j],prev[k],nxt[k],nxt[j]])
    group='Park_DrakenRails'
    continuous(group,'TrackAmber',(.137,.137),-1.12,0,14)
    continuous(group,'TrackHighlight',(.137,.137),1.12,0,14)
    continuous(group,'TrackSteel',(.495,.242),0,-.73,10)
    def support(p0,p1,r0,r1):
        name='Park_DrakenColumns'
        collar='Park_DrakenCollars'
        a,b=Vector(p0),Vector(p1)
        d=(b-a).normalized()
        ell=(b-a).length
        tube(name,'TrackSupport',a,b,r0,r1,n=14)
        foot=a+d*.23
        tube(collar,'TrackIron',foot-d*.13,foot+d*.09,r0*1.48,n=14)
        ups=d.cross(Z if abs(d.z)<.94 else Vector((1,0,0))).normalized()
        right=d.cross(ups)
        for j in range(6):
            theta=j*math.tau/6
            k=foot+(ups*math.cos(theta)+right*math.sin(theta))*r0*1.19
            tube(collar,'DarkBolt',k+d*.08,k+d*.19,.054,n=6)
        if ell>5:
            joint=a+d*(ell*.69)
            r=r0*.31+r1*.69
            tube(collar,'TrackSupport',joint-d*.055,joint+d*.12,r*1.14,n=14)
        tube(collar,'TrackIron',b-d*.33,b-d*.13,r1*1.28,n=12)

    next_tie=0;next_foot=14.0
    for i,p in enumerate(centers):
        u,v=frames[i]
        if lengths[i]>=next_tie:
            next_tie=lengths[i]+2.8
            f=u.cross(v).normalized()
            ties='Park_DrakenTrackTies'
            def beam(q,w,d,h,m):
                corners=[q+u*w*a+f*d*b+v*h*c for a,b,c in ((-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5))]
                cell(ties,m,corners)
            beam(p-v*.17,2.38,.23,.19,'TrackSteel')
            for side in (-1,1):
                mount=p+u*(side*1.11)-v*.15
                beam(mount,.29,.38,.16,'TrackAmber')
                for j in (-1,1):
                    tube(ties,'DarkBolt',mount+f*(j*.13)+v*.05,mount+f*(j*.13)+v*.095,.041,n=6)
                tube(ties,'TrackSteel',p+u*(side*1.03)-v*.22,p-v*.66,.101,n=8)
        if lengths[i]<next_foot or 0<lengths[i]<14:continue
        next_foot=lengths[i]+13.5
        x,y,z=p
        ground=terrain(x,y)
        h=z-ground
        if h<2:continue
        side=1 if i%18==0 else -1
        if h>11:
            for side in (-1,1):
                foot=p+u*side*min(8.4,2+h*.12)
                zz=terrain(foot.x,foot.y)
                b=(foot.x,foot.y,zz+.32)
                support(b,p-v*.72,.43+h*.007,.32+h*.004)
                box('Park_DrakenColumns','Concrete',(foot.x,foot.y,zz+.18),(2.8,2.8,.40))
        else:
            support((x,y,ground),p-v*.64,.36,.28)
    round6=lambda p:[round(p.x*S,8),round(p.z*S,8),round(-p.y*S,8)]
    # Visible maintenance platform and guard rails emphasize the hold before the drop.
    previous=None
    for i,p in enumerate(centers):
        if not .090<=fractions[i]<=.107:continue
        u,v=frames[i]
        inner,outer=p+u*1.65-v*.29,p+u*3.13-v*.29
        if previous:
            a,b,c=previous
            face('Park_DrakenAccess','TrackIron',[a,b,outer,inner])
            tube('Park_DrakenAccess','TrackIron',c,outer+v*.96,.038,n=6)
        if i%3==0:tube('Park_DrakenAccess','TrackIron',outer,outer+v*.96,.041,n=6)
        previous=(inner,outer,outer+v*.96)
    # Photo-visible lift walkway, handrails and one galvanized zigzag access stair.
    # Scenic geometry is intentionally not a real maintenance design or a map of access.
    def access_run(start,end,side,step_mode=False):
        mesh='Park_DrakenLiftAccess'
        indices=[i for i,f in enumerate(fractions) if start<=f<=end]
        if len(indices)<2:return
        last=None
        next_bar=0
        for n,i in enumerate(indices):
            p=centers[i];u,v=frames[i]
            a=p+u*(side*1.64)-v*.36
            b=p+u*(side*2.69)-v*.36
            c=b+v*1.05
            if lengths[i]>=next_bar or last is None or i==indices[-1]:
                if last:
                    aa,bb,cc,last_v=last
                    face(mesh,'SteelGrate',[aa,a,b,bb])
                    for h in (.48,1.05):
                        tube(mesh,'TrackIron',bb+last_v*h,b+v*h,.036,n=7)
                    for j in range(1,6):
                        w=j/6
                        l=aa.lerp(a,w);r=bb.lerp(b,w)
                        if step_mode:
                            face(mesh,'SteelGrate',[l,r,r-v*.087,l-v*.087])
                        tube(mesh,'TrackIron',l,r,.025,n=6)
                tube(mesh,'TrackIron',b,c,.049,n=8)
                last=(a,b,c,v)
                next_bar=lengths[i]+1.55
    access_run(.026,.087,-1,True)
    access_run(.087,.109,-1)
    access_run(.393,.421,1)
    i=min(range(N),key=lambda i:abs(fractions[i]-.400))
    p=centers[i]+frames[i][0]*5.3
    x,y,z=p;ground=terrain(x,y)
    steps='Park_DrakenLiftAccess'
    floors=max(3,round((z-ground-1.0)/4))
    floor_height=(z-ground-1.)/floors
    for dx in (-1.55,1.55):
        for dy in (-1.23,1.23):
            tube(steps,'SteelGrate',(x+dx,y+dy,ground),(x+dx,y+dy,z-.75),.105,n=9)
    for k in range(floors):
        z0=ground+(k+1)*floor_height
        box(steps,'SteelGrate',(x,y,z0),(3.30,2.72,.11))
        sign=1 if k%2==0 else -1
        for j in range(15):
            t=j/15
            box(steps,'SteelGrate',(x+sign*(t-.5)*2.98,y-.57,t*floor_height+z0-floor_height),( .24,1.12,.082))
        for dy in (-1.18,.06):
            tube(steps,'SteelGrate',(x-sign*1.49,y+dy,z0-floor_height+1.04),(x+sign*1.49,y+dy,z0+1.04),.032,n=7)
        for dx in (-1.61,1.61):
            tube(steps,'TrackIron',(x+dx,y-1.23,z0),(x+dx,y+1.23,z0+floor_height),.056,n=7)
    return {'version':1,'closed':True,'stationIndex':0,'points':[round6(p) for p in centers],
            'ups':[[round(v.x,6),round(v.z,6),round(-v.y,6)] for _,v in frames]}

main_gate()
draken_station()
valley_portal()
track=ride()

# Small outdoor furniture and key attraction silhouettes complement map footprints.
def wheel(x,y,sz):
    centre=Vector((x,y,terrain(x,y)+sz*.55))
    for s in (-1,1):
        tube('Park_Map_Wheel','TrackIron',(x+s*sz*.35,y+sz*.17,terrain(x+s*sz*.35,y+sz*.17)),centre,.66,.49,n=8)
    for i in range(32):
        a=math.tau*i/32;b=math.tau*(i+1)/32
        p=centre+Vector((sz*.42*math.cos(a),0,sz*.42*math.sin(a)))
        q=centre+Vector((sz*.42*math.cos(b),0,sz*.42*math.sin(b)))
        tube('Park_Map_Wheel','Ivory',p,q,.23,n=6)
        if i%2==0:
            tube('Park_Map_Wheel','Ivory',centre,p,.101,n=5)
            box('Park_Map_Wheel','RoofGreen' if i%4 else 'TrackHighlight',tuple(p-Z*1.28),(1.95,1.78,1.54))
def carousel(x,y,scale):
    z=terrain(x,y)
    tube('Park_Map_Carousel','ParkPaving',(x,y,z),(x,y,z+.65),scale,n=20)
    tube('Park_Map_Carousel','RoofRed',(x,y,z+4.7),(x,y,z+8.3),scale,.12,n=18)
    for i in range(16):
        a=math.tau*i/16
        p=(x+scale*.90*math.cos(a),y+scale*.90*math.sin(a))
        tube('Park_Map_Carousel','Gold',(*p,z+.37),(*p,z+4.75),.09,n=6)
for a in layout.get('silhouettes',[]):
    x,y=a['xy'];sc=a['scale']
    if a['kind']=='wheel':wheel(x,y,sc)
    elif a['kind']=='carousel':carousel(x,y,sc)
    elif a['kind']=='coaster':
        p=Vector((x,y,0))
        g='Park_Map_' + a['name']
        def at(u):
            q=p+Vector((sc*math.cos(math.tau*u),sc*.62*math.sin(math.tau*u),0))
            q.z=terrain(q.x,q.y)+3.5+sc*.21*(1+math.sin(math.tau*(2*u+.23)))**2
            return q
        for i in range(72):
            cur,nxt=at(i/72),at((i+1)/72)
            tube(g,'NameRed' if a.get('red') else 'RoofGrey',cur,nxt,.27,n=6)
            if i%6==0:tube(g,'Ivory' if a.get('red') else 'TrackIron',(cur.x,cur.y,terrain(cur.x,cur.y)),cur,.30,n=6)
    else:
        z=terrain(x,y)
        tube('Park_Map_Tower','TrackIron',(x,y,z),(x,y,z+sc),1.48,.72,n=10)
        tube('Park_Map_Tower','TrackHighlight',(x,y,z+sc*.36),(x,y,z+sc*.36+2.6),2.16,n=12)
    stats['namedRideSilhouettes']+=1
# Approximate footprints from a fitted official illustration, not OSM survey polygons.
for name,cx,cy,r1,r2,mat in (
        ('SubmarineSplashSchematic',6400,432,8.75,5.3,'BrightWater'),
        ('MagicBikeSchematic',6306,450,5.2,4.4,'ParkPaving'),
        ('LogFlumeSchematic',6338,401,15,8.1,'Water')):
    coords=[(cx+r1*math.cos(a),cy+r2*math.sin(a)) for a in [math.tau*i/30 for i in range(31)]]
    polygon('Park_Map_'+name,mat,coords,.47)
    ribbon('Park_Map_'+name,'ParkBorder',coords,.38,.51)
    stats['guideSketchFootprints']+=1
def angular_rock(x,y,z,w,d,h,mat):
    sides=8
    rings=[[Vector((x+w*r*math.cos(a)*rng.uniform(.83,1.20),y+d*r*math.sin(a)*rng.uniform(.83,1.20),z+h*l+h*rng.uniform(-.04,.04)))
            for a in [math.tau*i/sides+off for i in range(sides)]]
            for r,l,off in ((.83,0,0),(1,.38,.12),(.72,.75,.05),(.24,1,.18))]
    for a,b in zip(rings,rings[1:]):
        for i in range(sides):
            j=(i+1)%sides
            face('Park_DrakenValleyRocks',mat,[a[i],a[j],b[j],b[i]])
    face('Park_DrakenValleyRocks',mat,rings[-1])
for i in range(17):
    x=6489+rng.uniform(-9,9);y=566+rng.uniform(-9,9)
    h=rng.uniform(2.0,5.5)+5.0*max(0,1-math.dist((x,y),(6489,566))/8)
    angular_rock(x,y,terrain(x,y)-.16,rng.uniform(1.8,3.5),rng.uniform(1.9,3.4),h,rng.choice(['RockAsh','RockOchre','RockUmber']))
for a in layout.get('landscape',[]):
    for i in range(a['count']):
        x=a['xy'][0]+rng.uniform(-a['spread'][0],a['spread'][0])
        y=a['xy'][1]+rng.uniform(-a['spread'][1],a['spread'][1])
        tree('Park_Landscape',x,y,rng.uniform(3,7),a.get('kind','pine'))
for p in data.get('points',[]):
    x,y=p['point']; t=p['tags']
    if not (bounds[0]<=x<=bounds[2] and bounds[1]<=y<=bounds[3]):continue
    if t.get('natural')=='tree':
        tree('Park_Map_OSM_Trees',x,y,rng.uniform(4,8),'deciduous')
    elif t.get('name')=='매직트리':
        tree('Park_Map_MagicTree',x,y,11.7,'deciduous')
        for i in range(7):
            a=math.tau*i/7
            tree('Park_Map_MagicTree',x+2.35*math.cos(a),y+2.35*math.sin(a),5.8,'deciduous')
        stats['publicFacilityPointMeshes']+=1
    elif t.get('leisure')=='bandstand':
        z=terrain(x,y)
        tube('Park_Map_FamilyStage','WallGrey',(x,y,z),(x,y,z+1.03),4.1,n=12)
        tube('Park_Map_FamilyStage','RoofBrown',(x,y,z+3.49),(x,y,z+4.50),4.3,.5,n=12)
        for i in range(6):
            a=math.tau*i/6
            p=(x+3.75*math.cos(a),y+3.75*math.sin(a))
            tube('Park_Map_FamilyStage','WallWood',(*p,z+.8),(*p,z+3.4),.17,n=6)
        stats['publicFacilityPointMeshes']+=1

for (group,mat),(verts,faces) in sorted(batches.items()):
    name=group+'_'+mat
    mesh=bpy.data.meshes.new(name)
    smooth=(group=='Park_DrakenRails' or group=='Park_DrakenDragon')
    if smooth:
        unique={}
        index=[unique.setdefault(tuple(round(x,6) for x in v),len(unique)) for v in verts]
        faces=[tuple(index[i] for i in f) for f in faces]
        verts=list(unique)
    mesh.from_pydata([tuple(S*x for x in v) for v in verts],[],faces)
    if smooth:
        for p in mesh.polygons:p.use_smooth=True
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(obj)
    mesh.materials.append(mats[mat])
scene['Park visual evidence']='Official guide map and photographs plus pinned OSM footprints. Measured interior and structural specs not asserted.'
scene['Draken crossover']='Fantasy visual only. Shared 3D centerline, no simulation of actual coaster controllers or rolling-stock compatibility.'
scene['Coverage']=json.dumps(stats,sort_keys=True)
(out/'draken-track.json').write_text(json.dumps(track,separators=(',',':'))+'\n')
(out/'gyeongju-world-park-metrics.json').write_text(json.dumps(stats,indent=2,sort_keys=True)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-world-park.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-world-park-raw.glb'),export_format='GLB')
if args.render:
    world=bpy.data.worlds.new('Bomun afternoon')
    world.use_nodes=True;scene.world=world
    env=world.node_tree.nodes.new('ShaderNodeTexSky');env.sky_type='NISHITA';env.sun_elevation=math.radians(26);env.sun_rotation=math.radians(229)
    bg=world.node_tree.nodes['Background'];world.node_tree.links.new(env.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=.25
    sun=bpy.data.lights.new('Late sunlight','SUN');sun.energy=2.12;sun.angle=.085
    sunobj=bpy.data.objects.new('Late sunlight',sun);scene.collection.objects.link(sunobj);sunobj.rotation_euler=(.59,-.23,-.55)
    scene.render.resolution_x=1440;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
    scene.render.engine='CYCLES';scene.cycles.samples=40
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.45;scene.cycles.use_denoising=False
    cam=bpy.data.cameras.new('Exterior view');cam.clip_start=.00001;cam.clip_end=3
    obj=bpy.data.objects.new('Exterior view',cam);scene.collection.objects.link(obj);scene.camera=obj
    # A temporary visual ground is needed only for the isolated preview, never in exchange GLB.
    bx0,by0,bx1,by1=bounds;vs=[];fs=[]
    nx=64;ny=60
    for j in range(ny+1):
        for i in range(nx+1):
            x=bx0-140+(bx1-bx0+280)*i/nx;y=by0-140+(by1-by0+280)*j/ny
            vs.append((x*S,y*S,terrain(x,y)*S))
    for j in range(ny):
        for i in range(nx):
            k=j*(nx+1)+i;fs.append((k,k+1,k+nx+2,k+nx+1))
    g=bpy.data.meshes.new('Render-only ground');g.from_pydata(vs,[],fs);ground=bpy.data.objects.new(g.name,g);scene.collection.objects.link(ground);g.materials.append(mats['ParkGrass'])
    origin=layout['gate'];target=layout['overviewTarget']
    g=transform(origin,layout['gateHeading'])
    lx,ly,zz=g((-10,-65,8.5));tx,ty,tz=g((-2,1,6.2))
    for name,pos,focus,lens in (
      ('gyeongju-world-gate',(lx,ly,zz),(tx,ty,tz),48),
      ('gyeongju-world-draken',(target[0]+186,target[1]-186,terrain(*target)+58),(target[0],target[1],terrain(*target)+24),38),
      ('draken-portal-detail',(6464.8,698.1,terrain(6464.8,698.1)+3.7),(6487,667.8,terrain(6487,667.8)+6.8),51),
      ('draken-structure-detail',(6624,636,terrain(6624,636)+43),(6529,610,terrain(6529,610)+34),56),
    ):
        if args.details_only and not name.startswith('draken-'):continue
        obj.location=Vector(pos)*S
        obj.rotation_euler=(Vector(focus)*S-obj.location).to_track_quat('-Z','Y').to_euler()
        cam.lens=lens;scene.render.filepath=str(out/(name+'.jpg'));bpy.ops.render.render(write_still=True)
