"""Build four georeferenced toll gate exterior meshes from public mapped roofs."""
import argparse,json,math,runpy,sys
from functools import lru_cache
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--input',type=Path,required=True);p.add_argument('--terrain',type=Path,required=True)
p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1])
p.add_argument('--out',type=Path,required=True);p.add_argument('--font',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
a.out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
helper=runpy.run_path(str(a.repo/'scripts/road-ground.py'))
ground=helper['from_asset'](a.terrain,lambda n:'DSM' in n)
font=bpy.data.fonts.load(str(a.font))
palette={'asphalt':(.087,.091,.091),'joint':(.059,.062,.064),'white':(.79,.79,.73),
  'blue':(.11,.36,.51),'rose':(.48,.198,.235),'black':(.047,.049,.051),'yellow':(.83,.48,.076),
  'concrete':(.43,.455,.46),'roof':(.046,.058,.066),'roof-rib':(.076,.086,.094),
  'wood':(.228,.148,.088),'teal':(.118,.247,.215),'brown':(.352,.122,.063),
  'glass':(.075,.159,.179),'silver':(.43,.49,.52),'sign':(.027,.184,.099),'glyph':(.91,.948,.925),'verdigris':(.085,.31,.246),'mint':(.30,.54,.395),'clay':(.56,.24,.083),'roofEnd':(.049,.061,.065),'enamel':(.81,.806,.757)}
mats={}
for k,color in palette.items():
    m=bpy.data.materials.new(k);m.diffuse_color=(*color,1);m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color
    b.inputs['Roughness'].default_value=.24 if k=='glass' else .65
    mats[k]=m
M=111320*math.cos(math.radians(35.832))
def project(lon,lat):return ((lon-129.211)*M,(lat-35.832)*111132)
@lru_cache(maxsize=200000)
def grade(x,y):
    q=ground.ray_cast((x,y,1000),(0,0,-1),1600)[0]
    if q is None:raise ValueError(f'Outside terrain {x,y}')
    return q.z
F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]

class Gate:
    def __init__(self,row):
        self.r=row;self.id=row['id'];self.roof=[project(*p) for p in row['footprintLonLat'][:-1]]
        ang=math.radians(row['acrossAngleDeg']);self.c,self.s=math.cos(ang),math.sin(ang)
        q=[(x*self.c+y*self.s,-x*self.s+y*self.c) for x,y in self.roof]
        lo,hi=min(x for x,y in q),max(x for x,y in q); v,w=min(y for x,y in q),max(y for x,y in q)
        self.u0,self.v0=(lo+hi)*.5,(v+w)*.5;self.w=hi-lo;self.d=w-v
        self.poly=[(x-self.u0,y-self.v0) for x,y in q]
        self.x,self.y=self.pos(0,0);self.z=grade(self.x,self.y)+.34
        self.collection=bpy.data.collections.new(self.r['label']+' 요금소 · '+self.id)
        bpy.context.scene.collection.children.link(self.collection)
        self.parent=bpy.data.objects.new('toll-focus-'+self.id,None);self.collection.objects.link(self.parent)
        self.parent.location=(self.x*.001,self.y*.001,self.z*.001)
        self.parent['osm_way']=self.r['osmWay'];self.parent['evidence']=self.r['modelEvidence']
        self.batches={}
    def pos(self,u,v):
        u+=self.u0;v+=self.v0
        return self.c*u-self.s*v,self.s*u+self.c*v
    def tube(self,k,tag,A,B,r,n=6):
        P,Q=Vector(A),Vector(B);direction=(Q-P).normalized()
        U=direction.cross(Vector((0,0,1)) if abs(direction.z)<.92 else Vector((1,0,0))).normalized()
        V=direction.cross(U)
        self.add(k,tag,[P0+r*(math.cos(i*math.tau/n)*U+math.sin(i*math.tau/n)*V) for P0 in (P,Q) for i in range(n)],
                 [*((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)),tuple(reversed(range(n))),tuple(range(n,2*n))])
    def floor(self,u,v):
        x,y=self.pos(u,v)
        return grade(x,y)+.42-self.z
    def add(self,k,group,verts,faces):
        b,f=self.batches.setdefault((k,group),([],[]));offset=len(b)
        b.extend(((self.c*x-self.s*y)*.001,(self.s*x+self.c*y)*.001,z*.001) for x,y,z in verts)
        f.extend(tuple(offset+j for j in q) for q in faces)
    def box(self,k,g,x,y,z,w,l,h):
        self.add(k,g,[(x+u*w/2,y+v*l/2,z+t*h/2) for t in (-1,1) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],F)
    def slab(self,k,g,poly,z,thick):
        q=[Vector((x,y,0)) for x,y in poly]
        n=len(q)
        faces=[tuple(v if isinstance(v,int) else q.index(v) for v in tri) for tri in tessellate_polygon([q])]
        faces=[f if (q[f[1]]-q[f[0]]).cross(q[f[2]]-q[f[0]]).z>0 else tuple(reversed(f)) for f in faces]
        self.add(k,g,[(x,y,h) for h in (z-thick,z) for x,y in poly],
          [*[tuple(reversed(t)) for t in faces],*[tuple(n+i for i in t) for t in faces],*((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))])
    def strip(self,k,g,u,width,v0,v1,raise_m=.015,thick=.018):
        n=max(1,math.ceil((v1-v0)/1.5))
        pts=[(u+sign*width/2,v0+(v1-v0)*j/n) for j in range(n+1) for sign in (-1,1)]
        N=len(pts)
        self.add(k,g,[(x,y,self.floor(x,y)+raise_m+dz) for dz in (-thick,0) for x,y in pts],
           [f for j in range(n) for f in ((2*j,2*j+2,2*j+3,2*j+1),(N+2*j,N+2*j+1,N+2*j+3,N+2*j+2),(2*j,N+2*j,N+2*j+2,2*j+2),(2*j+1,2*j+3,N+2*j+3,N+2*j+1))]+[(0,1,N+1,N),(N-2,2*N-2,2*N-1,N-1)])
    def glyph(self,label,x,y,z,size):
        cr=bpy.data.curves.new(label,'FONT');cr.body=label;cr.font=font;cr.size=size;cr.align_x='CENTER';cr.align_y='CENTER';cr.extrude=.010
        o=bpy.data.objects.new(label,cr);self.collection.objects.link(o);bpy.context.view_layer.update()
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh()
        self.add('glyph','현판 글자',[(x+v.co.x,y-v.co.z,z+v.co.y) for v in me.vertices],[tuple(f.vertices) for f in me.polygons])
        e.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True)
    def mast(self,tag,u,v,top,mat='concrete'):
        z=self.floor(u,v)
        self.box(mat,tag,u,v,(z+top)/2,.42,.64,top-z)
    def flush(self):
        for (key,g),(v,f) in self.batches.items():
            name=f"{self.id} · {g} · {key}"
            m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();m.materials.append(mats[key])
            ob=bpy.data.objects.new(name,m);self.collection.objects.link(ob);ob.parent=self.parent
        return {'id':self.id,'osmWay':self.r['osmWay'],'viewNode':self.parent.name,
                'centerXYM':[round(self.x,3),round(self.y,3)],'visualGroundM':round(self.z,3),
                'widthM':round(self.w,2),'depthM':round(self.d,2),'evidence':self.r['modelEvidence'],
                'meshObjects':len(self.batches),'vertices':sum(len(v) for v,f in self.batches.values())}
    def booth(self,x,y=0):
        base=self.floor(x,y)
        self.box('concrete','섬과 방호턱',x,y,base+.25,1.3,9.5,.50)
        self.box('teal','수납 부스',x,y,base+1.41,1.12,2.55,2.3)
        self.box('glass','수납 부스 창',x,y-.30,base+1.78,1.145,1.07,.83)
        self.box('silver','수납 부스 처마',x,y,base+2.62,1.25,2.77,.12)
        self.box('yellow','섬 보호장치',x,y-4.1,base+.58,1.40,1.23,1.06)
        for i in range(3):
            self.box('black','차로 시선유도 표식',x-.45+i*.45,y-4.73,base+.63,.145,.025,.63)
    def road(self,lanes):
        self.strip('asphalt','지형 밀착 요금광장',0,self.w+5,-41,41,.012,.16)
        for _,x in lanes:
            self.strip('white','차로 구획선',x, .14,-39,-6,.034)
            self.strip('white','차로 구획선',x, .14,6,39,.034)
        for x in (-self.w/2-1,self.w/2+1):
            self.strip('white','광장 외곽선',x,.16,-40,40,.035)
            for y in [-34,-25,-16,16,25,34]:
                self.mast('도로 안전펜스 기둥',x,y,self.floor(x,y)+1.12,'silver')
            for sign in (-1,1):
                v=sign*25
                self.box('silver','도로 안전펜스 레일',x,v,self.floor(x,v)+.73,.09,19,.14)

def roof_hanok(g,x,w,l,z,h):
    # Curved cross-section retained in the roof surface, with separate tile seams, eave/fascia, gable and ridge.
    def profile(u,v):
        t=abs(v)/(l*.5); a=abs((u-x)/(w*.5))
        return z+h*(1-t)**1.48+.67*a**7*t**4+.15*a**6
    row=12;n=math.ceil(w/.69)
    pts=[(x-w*.5+w*i/n,-l*.5+l*j/row) for j in range(row+1) for i in range(n+1)]
    g.add('roof','곡면 기와 지붕',[(u,v,profile(u,v)) for u,v in pts],
          [(i,i+1,i+n+2,i+n+1) for j in range(row) for i in range(j*(n+1),j*(n+1)+n)])
    for i in range(n+1):
        u=x-w*.5+w*i/n
        for j in range(row):
            a,b=-l*.5+l*j/row,-l*.5+l*(j+1)/row
            g.add('roof-rib','기와 마루 골',[(u+dx,v,profile(u,v)+.04) for v in (a,b) for dx in (-.025,.025)],[(0,1,3,2)])
    for sign in (-1,1):
        v=sign*l*.5
        for i in range(n):
            a,b=x-w*.5+w*i/n,x-w*.5+w*(i+1)/n
            g.add('white','흰색 처마 마감',[(u,v,profile(u,v)+dz) for dz in (-.125,.035) for u in (a,b)],[(0,1,3,2)])
        u=x+sign*w*.5
        g.add('wood','지붕 합각 벽체',[(u,-l*.5,z),(u,l*.5,z),(u,0,z+h+.32)],[(0,1,2)])
        for j in range(row):
            a,b=-l*.5+l*j/row,-l*.5+l*(j+1)/row
            g.add('white','흰색 합각 테두리',[(u,v,profile(u,v)+dz) for dz in (-.15,.045) for v in (a,b)],[(0,1,3,2)])
    # The 2025 road operator aerial shows white side lines, rising dark
    # eave corners and distinct end finials; use volume, not painted decals.
    for side in (-1,1):
        edge=x+side*w*.5
        for travel in (-1,1):
            qs=[(edge-side*(.08+.88*(1-i/14)**1.80),travel*l*.5*i/14,0) for i in range(15)]
            for (u,v,_),(uu,vv,_) in zip(qs,qs[1:]):
                g.tube('enamel','경주TG 입체 백색 내림마루',(u,v,profile(u,v)+.10),(uu,vv,profile(uu,vv)+.10),.097)
            for i in range(9):
                u0=edge-side*(1.64-i*1.64/9);u1=edge-side*(1.64-(i+1)*1.64/9); v=travel*l*.5
                g.tube('roofEnd','경주TG 상승 곡선 추녀 끝',(u0,v,profile(u0,v)+.015),(u1,v,profile(u1,v)+.015),.121)
        top=profile(edge-side*.34,0)
        g.tube('roofEnd','경주TG 검은 용마루 끝 장식',(edge-side*.35,0,top),(edge-side*.16,0,top+.33),.13)
        g.box('enamel','경주TG 용마루 끝 기단',edge-side*.37,0,top+.07,.61,.29,.15)
    for i in range(n):
        u=x-w*.5+w*i/n; uu=x-w*.5+w*(i+1)/n
        g.tube('enamel','입체 백색 용마루',(u,0,profile(u,0)+.12),(uu,0,profile(uu,0)+.12),.144)
    g.box('brown','한옥 처마 구조',x,0,z-.25,w-.15,l-.52,.46)
    for j in range(1,math.floor(w/.66)):
        u=x-w/2+j*.66
        for side in (-1,1):
            v=side*(l/2-.42)
            h2=profile(u,v)
            g.box('teal','처마 아래 서까래',u,v,h2-.295,.14,.63,.18)
            g.box('verdigris','경주TG 청록 처마 소판',u,v+side*.29,h2-.386,.49,.077,.18)
            if j%3==0:
                g.box('mint','경주TG 밝은 처마 소판 가장자리',u,v+side*.337,h2-.345,.24,.023,.044)


def traditional(g):
    # Readable from operator image, not a lane-level as-built survey. Each wide direction has two unpartitioned Hi-Pass lanes.
    hip=[-10.1,-6.33,5.65,9.42]
    ordinary=[-26.5,-21.4,-16.4,15.2,20.5,25.7]
    lines=[('each',v) for v in (-28.7,-23.9,-18.9,-13.8,-8.21,-4.45,0,3.76,7.54,11.3,17.8,23.1,28.8)]
    g.road(lines)
    for x in hip:
        for y0,y1 in ((-36,-9),(9,36)):
            g.strip('blue','공식 다차로 하이패스 2+2 · 표현',x,.28,y0,y1,.045)
    for x in ordinary:
        g.booth(x)
        if x<0:
            z=g.floor(x,0)
            g.box('clay','경주TG 사진에서 보이는 주황 수납부스 창틀',x,-1.31,z+1.75,1.16,.104,.64)
            g.box('glass','경주TG 주황 창틀 안쪽 유리',x,-1.367,z+1.77,.87,.026,.39)
        for y0,y1 in ((-31,-11),(11,31)):g.strip('rose','현장 사진의 일반차로 유도색',x,.23,y0,y1,.046)
    for x in [-29.7,-13.7,0,12.6,29.7]:
        g.mast('석재·목구조 기둥',x,0,6.04)
        g.box('wood','한옥 기둥 상부',x,0,4.34,.57,.76,3.28)
    roof_hanok(g,0,34.2,g.d,7.45,2.76)
    for side in (-1,1):roof_hanok(g,side*23.1,17.1,g.d*.80,6.45,1.58)
    g.box('wood','경주 현판',0,-g.d*.48-.06,6.90,6.0,.22,1.17)
    g.box('black','현판 안쪽',0,-g.d*.48-.18,6.90,5.69,.048,.93)
    g.glyph('경주',0,-g.d*.48-.212,6.91,1.12)
    for x in hip:
        g.box('sign','하이패스 녹색 표지',x,-g.d*.48,5.98,3.12,.22,.53)
        g.glyph('하이패스',x,-g.d*.48-.13,5.98,.37)
    for v in (-15,15):
        for u in (-12.3,12.25):g.mast('다차로 하이패스 갠트리',u,v,5.9,'silver')
        g.box('silver','고정식 횡단 프레임',0,v,5.92,24.7,.21,.30)

def modern(g):
    # Only the footprint geometry is source verified; unverified lanes/sign physical colors are visual abstractions.
    roof_top={'seo-toll':5.93,'dong-toll':5.83,'nam-toll':5.78}[g.id]
    g.slab('concrete','OSM 캐노피 원형 윤곽',g.poly,roof_top,.58)
    g.slab('teal','측면 파시아 추정',g.poly,roof_top-.45,.26)
    for x in (-g.w*.43,-g.w*.21,g.w*.17,g.w*.43):
        g.mast('캐노피 받침',x,0,roof_top-.43)
    for side in (-1,1):g.booth(side*g.w*.22)
    g.road([('edge',g.w*d) for d in [-.34,-.17,0,.17,.34]])
    g.box('black','형태 추정 명칭판',0,-g.d*.22,roof_top-.91,7,.13,.87)
    g.glyph(g.r['label'],0,-g.d*.22-.075,roof_top-.90,.83)

rows=json.loads(a.input.read_text())['gates']
models=[]
for row in rows:
    g=Gate(row)
    (traditional if g.id=='toll' else modern)(g)
    models.append(g)
metrics=[g.flush() for g in models]
metrics[0]['publicExterior2025']={'source':'Korea Expressway Corporation opening PDF page 3','ordinarySideOrangeFrames':3,'independentRoofTiers':3,'roadBaselineUnchanged':True,'drivewayGuidance':False,'temporaryEventFurnitureAdded':False}
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene['Coordinate note']='Scene position in kilometres as required by Gyeongju WebGL; geographic source in input JSON.'
bpy.data.fonts.remove(font,do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/'gyeongju-toll-gates.blend').resolve()),compress=True)
for g in models:
    for o in bpy.context.scene.objects:o.select_set(o.name in g.collection.objects)
    bpy.ops.export_scene.gltf(filepath=str((a.out/('gyeongju-'+g.id+'.glb')).resolve()),use_selection=True,export_format='GLB',export_extras=True)
# Also provide the uncombined main toll collection as a portable editable file.
for g in models[1:]:
    for ob in list(g.collection.objects):bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.collections.remove(g.collection)
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/'gyeongju-toll-exterior.blend').resolve()),compress=True)
(a.out/'gyeongju-toll-metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
