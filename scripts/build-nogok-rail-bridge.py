"""Visual reconstruction of the official 178m Donghae Nokgok rail bridge."""
import sys,json,math,os
from pathlib import Path
import bpy
from mathutils import Vector
if os.getenv('BLENDER_VENDOR'):sys.path.insert(0,os.getenv('BLENDER_VENDOR'))
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
D,R,O=map(Path,sys.argv[sys.argv.index('--')+1:]); d=json.loads(D.read_text());r=json.loads(R.read_text());O.mkdir(parents=True,exist_ok=True)
assert r['regional']['sha']=='b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880'
assert r['roadPath']['sha']=='47c35cc9b3b24dcf89bb84571958c2d53b73c96aa1bac095f204713a86b685c3'
assert d['knownLength']==178 and d['mainSpan']==55
tracks=[w['xy'] for w in d['bridge']]
tracks[1]=list(reversed(tracks[1]))
P=Vector(tracks[0][0]);L=(Vector(tracks[0][-1])-P).length;U=(Vector(tracks[0][-1])-P).normalized();V=Vector((-U.y,U.x))
def loc(p):j=Vector(p[:2])-P;return j.dot(U),j.dot(V)
def xy(s,t):j=P+U*s+V*t;return float(j.x),float(j.y)
linear=[[(loc(p)[0],loc(p)[1]) for p in path] for path in tracks]
def offset(tr,s):
 p=linear[tr]
 for a,b in zip(p,p[1:]):
  if s<=b[0]:break
 t=(s-a[0])/(b[0]-a[0]);return a[1]+t*(b[1]-a[1])
def center(s):return sum(offset(k,s) for k in range(2))/2
def value(tri,x,y):
 a,b,c=tri;u,v=b[0]-a[0],b[1]-a[1];p,q=c[0]-a[0],c[1]-a[1];det=u*q-v*p
 if abs(det)<1e-9:return
 dx,dy=x-a[0],y-a[1];j,k=(dx*q-dy*p)/det,(u*dy-v*dx)/det
 if min(j,k,1-j-k)<-1e-6:return
 return a[2]+j*(b[2]-a[2])+k*(c[2]-a[2])
def surf(faces,x,y):
 return max((z for tri in faces if (z:=value(tri,x,y)) is not None),default=None)
terrain=r['regional']['objects']['경주시_전역_·_Copernicus_DSM']['triangles']
rail=r['regional']['objects']['rail']
# Approach seams come from the two original track strips, not the DSM sample.
def old(s,t):return surf(rail['triangles'],*xy(s,t))
port=[0,189.25]
edges=[[old(s,offset(k,s)) for k in range(2)] for s in port]
assert all(v is not None for row in edges for v in row),edges
ends=[sum(row)/2 for row in edges]
# Restrict the edit to original bridge triangles between OSM shared endpoints.
face_ids=[]
for tri,i in zip(rail['triangles'],rail['faceIds']):
 locs=[loc(p) for p in tri];c=sum(p[0] for p in locs)/3;v=sum(p[1] for p in locs)/3
 if 1<c<188 and abs(v-center(c))<9:
  assert min(p[0] for p in locs)>-1.1 and max(p[0] for p in locs)<190.4
  face_ids.append(i)
assert len(face_ids)==38,face_ids
road=[t for m in r['roadPath']['objects'].values() for t in m['triangles']]
roads=unary_union([p for t in road if (p:=Polygon([a[:2] for a in t])).is_valid and p.area>.0001])
# Place the known 55m box above both exact mapped carriageway crossings.
baseLine=LineString([xy(*a) for a in [(0,center(0)),(L,center(L))]])
cross=[baseLine.intersection(LineString(w['xy'])) for w in d['nationalRoad']]
cross=[baseLine.project(p) for p in cross if not p.is_empty and p.geom_type=='Point'];assert len(cross)==2,cross
mid=sum(cross)/2;lower=mid-27.5;upper=mid+27.5
ab0,ab1=(L-d['knownLength'])/2,(L+d['knownLength'])/2
join=(ab0,(ab0+lower)/2,lower,upper,(upper+ab1)/2,ab1)
# World elevation is model-space, not surveyed deck clearance.
spanLength=port[1]-port[0]
def smooth(q):
 q=min(1,max(q,0));return q*q*(3-2*q)
def lift(s):
 return smooth(s/(lower-2))*smooth((spanLength-s)/(spanLength-upper-2))
def refTop(s):return ends[0]+(ends[1]-ends[0])*s/spanLength
surface=[]
for j in range(111):
 s=lower+.5*j
 for q in range(45):
  t=center(s)-5.5+q*.25
  x,y=xy(s,t);z=surf(road,x,y)
  if z is not None:surface.append((s,t,z))
assert len(surface)>700,len(surface)
gain=max((z+5.55+1.68-refTop(s))/max(.25,lift(s)) for s,t,z in surface)
assert 2<gain<18,gain
def top(s):return refTop(s)+gain*lift(s)
def grd(s,t):z=surf(terrain,*xy(s,t));assert z is not None;return z
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
scene['scope']='Public visual reconstruction. No surveyed deck, structural safety or operational dimensions.'
collections={}
def collection(name):
 if name not in collections:
  c=bpy.data.collections.new(name);collections[name]=c;scene.collection.children.link(c)
 return collections[name]
mats={}
for name,rgb,rough,metal in (
 ('Concrete','a7a49a',.72,0),('Box-girder green 2015 construction reference','4e8b54',.36,.36),('Steel flange shadow','315e47',.42,.42),
 ('Dark weathered sleepers','514b45',.83,0),('Rail head','a5a8a5',.26,.82),('Rail web','716b64',.38,.72),('Ballast','716e65',.94,0),
 ('Pier footing','817e73',.86,0),('Bearing dark','494c49',.68,.08),('Handrail galvanized','9e9d95',.42,.42)):
 c=tuple((int(rgb[k:k+2],16)/255)**2.2 for k in (0,2,4));m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;mats[name]=m
groups={}
def add(group,name,mat,pts,faces):
 v,f=groups.setdefault((group,name,mat),([],[]));start=len(v)
 v.extend([(*xy(s,t),z) for s,t,z in pts]);f.extend(tuple(start+x for x in val) for val in faces)
def section(a,b,step=4):
 n=math.ceil((b-a)/step);return [a+(b-a)*i/n for i in range(n+1)]
def sweep(g,n,mat,stations,cross):
 N=len(cross(stations[0]));sections=[cross(s) for s in stations]
 verts=[(s,t,z) for s,path in zip(stations,sections) for t,z in path]
 faces=[tuple(reversed(range(N))),tuple(range(len(verts)-N,len(verts)))]
 for k in range(0,len(verts)-N,N):faces.extend((k+i,k+(i+1)%N,k+N+(i+1)%N,k+N+i) for i in range(N))
 add(g,n,mat,verts,faces)
def block(g,n,mat,s,t,h,ds,dt,dz):
 a,b=s-ds/2,s+ds/2;c,d=t-dt/2,t+dt/2;e,f=h-dz/2,h+dz/2
 sweep(g,n,mat,[a,b],lambda k:[(c,e),(d,e),(d,f),(c,f)])
def strip(g,n,mat,a,b,off,zoff,w,h,ctr=center):
 sweep(g,n,mat,section(a,b),lambda s:[(ctr(s)+off-w/2,top(s)+zoff-h/2),(ctr(s)+off+w/2,top(s)+zoff-h/2),(ctr(s)+off+w/2,top(s)+zoff+h/2),(ctr(s)+off-w/2,top(s)+zoff+h/2)])
for a,b,k in zip(join,join[1:],range(5)):
 green=k==2;mat='Box-girder green 2015 construction reference' if green else 'Concrete'
 sweep('01 structure','Nokgok_%s_%d'%('steel_main_55m' if green else 'PSC_outer',k),mat,section(a,b),
       lambda s:[(center(s)-4.45,top(s)-1.68),(center(s)+4.45,top(s)-1.68),(center(s)+5.40,top(s)-.23),(center(s)-5.40,top(s)-.23)])
 for edge in [-4.45,4.45]:
  strip('01 structure','Nokgok_flange', 'Steel flange shadow' if green else 'Concrete',a,b,edge,-1.61,.31,.14)
 strip('01 structure','Nokgok_concrete_deck','Concrete',a,b,0,-.31,11.3,.3)
# Only the 6m seam leads are embankment; no false hanging terminal strips.
for a,b in [(port[0],ab0),(ab1,port[1])]:
 sweep('01 structure','Nokgok_join_embankment','Pier footing',section(a,b,1),
       lambda s:[(center(s)-5.25,grd(s,center(s)-5.25)-.10),(center(s)+5.25,grd(s,center(s)+5.25)-.10),
                 (center(s)+4.22,top(s)-.14),(center(s)-4.22,top(s)-.14)])
# The secondary supports are visual reconstruction; never put a pier into known pavement.
piers=[]
for s in join:
 opts=sorted([s+i*.5 for i in range(-11,12)],key=lambda q:abs(q-s))
 ss=next((q for q in opts if not roads.intersects(Polygon([xy(q+j,center(q)+v) for j,v in [(-1.4,-2.15),(1.4,-2.15),(1.4,2.15),(-1.4,2.15)]]))),None)
 if ss is None: raise ValueError('No unoccupied support witness near '+str(s))
 t=center(ss);bottom=grd(ss,t)-.22;head=top(ss)-1.67;H=head-bottom
 if H<.8:raise ValueError('Support geometry buried '+str((ss,H)))
 piers.append({'s':ss,'distanceFromJoint':abs(ss-s),'visibleHeight':H,'ground':bottom+.22,
    'shoeLocation':[ss,t]})
 block('02 substructure','Nokgok_pier_stem','Concrete',ss,t,bottom+H*.45,2.1,3.35,H*.9)
 block('02 substructure','Nokgok_pier_cap','Concrete',ss,t,head-.23,2.5,7.8,.45)
 for z in [-3.2,3.2]:block('02 substructure','Nokgok_bearing','Bearing dark',ss,t+z,head+.03,1.02,.75,.15)
for k in range(2):
 def ctr(s):return offset(k,s)
 sweep('03 tracks','Nokgok_ballast_bed_'+str(k),'Ballast',section(*port,2),
       lambda s:[(ctr(s)-1.99,top(s)-.15),(ctr(s)+1.99,top(s)-.15),(ctr(s)+1.39,top(s)+.03),(ctr(s)-1.39,top(s)+.03)])
 for edge in [-.7475,.7475]:
  strip('03 tracks','Nokgok_rail_web_'+str(k),'Rail web',*port,edge,.096,.037,.13,ctr)
  strip('03 tracks','Nokgok_rail_head_'+str(k),'Rail head',*port,edge,.169,.060,.045,ctr)
 for i in range(1,290):
  s=i*.65
  if s<port[1]:block('03 tracks','Nokgok_sleepers_'+str(k),'Dark weathered sleepers',s,ctr(s),top(s)+.035,.23,2.45,.115)
# Low edge guards on the bridge deck, separate from the four steel rails.
for sign in [-1,1]:
 for h in [.33,.79]:strip('04 guards','Nokgok_edge_rail','Handrail galvanized',ab0,ab1,sign*5.39,h,.09,.1)
 for s in section(ab0+.5,ab1-.5,3.9):
  block('04 guards','Nokgok_edge_stanchions','Handrail galvanized',s,center(s)+sign*5.39,top(s)+.36,.10,.08,.90)

for (g,n,m),(v,f) in groups.items():
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],f);mesh.update();ob=bpy.data.objects.new(n,mesh)
 collection(g).objects.link(ob);ob.scale=(.001,)*3;mesh.materials.append(mats[m]);ob['mappedWays']='654466308|692532464'
scene['originalRailSHA256']=r['regional']['sha'];scene['roadSHA256']=r['roadPath']['sha'];scene['source']=d['official']
metrics={
 'site':'노곡교 · 동해선 / 국도 35호선','regionalSHA256':r['regional']['sha'],'roadSHA256':r['roadPath']['sha'],
 'regionalRailName':'rail','regionalRailVertexCount':rail['vertexCount'],'regionalRailFaceCount':rail['faceCount'],'replacedFaceIds':sorted(face_ids),
 'officialTotalMetres':178,'officialMainSteelMetres':55,'osmTrackProjectionMetres':L,'crossingsStation':cross,'mainSpan':[lower,upper],
 'railGaugeInnerM':1.435,'minMainSpanRoadClearanceModelM':min(top(s)-1.68-z for s,t,z in surface),
 'roadWitnessCount':len(surface),'axis':list(U),'start':list(P),'port':port,'endpointOldM':edges,'endpointDeckM':ends,
 'endpointMaxDifferenceM':max(abs(ends[i]-j) for i,row in enumerate(edges) for j in row),'piers':piers,'gainModelMetres':gain,
 'meshCount':len(groups),'sourceNote':'visual only; absolute deck heights, secondary spans and pillar dimensions are inferred, not surveyed'}
(O/'nogok-rail-bridge-metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str((O/'nogok-rail-bridge.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((O/'nogok-rail-bridge.glb').resolve()),export_format='GLB',export_extras=True)
print(metrics)
