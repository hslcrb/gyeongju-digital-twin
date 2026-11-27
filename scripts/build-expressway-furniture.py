"""Keep authoritative expressways. Close surface paint meshes and fit a separate barrier layer."""
import bpy,math,gzip,json,sys,collections,hashlib
from pathlib import Path
P,R,O=map(Path,sys.argv[sys.argv.index('--')+1:]);O.mkdir(parents=True,exist_ok=True)
d=json.loads(P.read_text()); raw=R.read_bytes(); g=json.loads(gzip.decompress(raw))
assert d['host']['sha256']=='160af6b9eb1894a47432bfa744ffccc2e9d21786cde2cd4cb50a09acc26a643d'
assert d['precursor']['sha256']=='eac7985ed108ee5f49ed2f86eab6321a70629e1ffb0f492ec1291b1815715698'
assert d['ground']['sha256']=='b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880'
def polygon_z(t,x,y):
 a,b,c=t;u=b[0]-a[0];v=b[1]-a[1];p=c[0]-a[0];q=c[1]-a[1];det=u*q-v*p
 if abs(det)<1e-6:return None
 dx=x-a[0];dy=y-a[1];j=(dx*q-dy*p)/det;k=(u*dy-v*dx)/det
 if min(j,k,1-j-k)<-2e-6:return None
 return a[2]+j*(b[2]-a[2])+k*(c[2]-a[2])
class Grid:
 def __init__(self,step):self.step=step;self.c=collections.defaultdict(list)
 def add(self,t,key=None):
  a,b,c=t;n=self.step
  if max(p[0] for p in t)-min(p[0] for p in t)>300: return
  for x in range(math.floor(min(p[0] for p in t)/n),math.floor(max(p[0] for p in t)/n)+1):
   for y in range(math.floor(min(p[1] for p in t)/n),math.floor(max(p[1] for p in t)/n)+1):
    self.c[(x,y)].append((tuple(t),key))
 def z(self,x,y,key=None,h=None):
  return [p for t,k in self.c.get((math.floor(x/self.step),math.floor(y/self.step)),[]) if (key is None or key==k or isinstance(k,str) and k.endswith(key) and key.startswith('_')) and (p:=polygon_z(t,x,y)) is not None and (h is None or abs(h-p)<1.6)]
def faces(p):
 v=p['coords'];i=p['indices']
 return [(v[i[j]],v[i[j+1]],v[i[j+2]]) for j in range(0,len(i),3)]
G=Grid(250);S=Grid(28);D=Grid(28)
for p in d['ground']['part']:
 for t in faces(p):G.add(t)
for p in d['host']['part']:
 if p['family']=='shoulder':
  for t in faces(p):S.add(t,p['name'])
 if p['family']=='lane':
  for t in faces(p):D.add(t,p['name'])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
def col(name):
 o=bpy.data.collections.new(name);scene.collection.children.link(o);return o
paint=col('01 · 원본 노면 표식의 실제 두께')
rails=col('02 · 공개 기준 위의 가드레일 별도 모델')
def material(name,rgb,rou,met=0.):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1)
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=rou;b.inputs['Metallic'].default_value=met
 return m
mats={'edge':material('Expressway · matte white edge paint',(.69,.70,.67),.86),
 'lane':material('Expressway · aged lane white',(.66,.67,.64),.90),
 'side':material('Expressway · paint film edge',(.45,.46,.43),.82),
 'metal':material('Expressway · mottled galvanised guard beam',(.53,.56,.55),.51,.65),
 'base':material('Expressway · galvanized dark mount',(.29,.32,.32),.55,.63)}
def obj(name,v,f,mat,collection,variants=None):
 # Local meshes prevent precision across a 45 km bounding box from eating a
 # 15 cm marking. Preserve the route/feature root and use each 380m tile origin.
 buckets=collections.defaultdict(list);step=380
 for index,face in enumerate(f):
  x=sum(v[i][0] for i in face)/len(face); y=sum(v[i][1] for i in face)/len(face)
  buckets[(math.floor(x/step),math.floor(y/step))].append((index,face))
 parent=bpy.data.objects.new(name,None);collection.objects.link(parent)
 for (tx,ty), subset in buckets.items():
  ox=(tx+.5)*step; oy=(ty+.5)*step
  oz=round(v[subset[0][1][0]][2]/16)*16
  verts=[]; remap={}; faces=[]
  for _n,face in subset:
   indices=[]
   for i in face:
    if i not in remap:
     remap[i]=len(verts);x,y,z=v[i]
     verts.append(((x-ox)/1000,(y-oy)/1000,(z-oz)/1000))
    indices.append(remap[i])
   faces.append(tuple(indices))
  code=f'{tx+200:03d}{ty+200:03d}'
  me=bpy.data.meshes.new(name+'_tile_'+code);me.from_pydata(verts,[],faces);me.update()
  ob=bpy.data.objects.new(name+'_tile_'+code,me);collection.objects.link(ob);ob.parent=parent
  ob.location=(ox/1000,oy/1000,oz/1000)
  me.materials.append(mats[mat])
  if variants is not None:
   me.materials.append(mats['side'])
   for p,(i,_f) in zip(me.polygons,subset):p.material_index=variants[i]
 parent['authoringSource']='Exact published shoulder/marking geometry, see documentation.'
 return parent
# Recover the exact unquantized previous author XY layout, keeping the
# existing packed host (including certified DongTG ownership) untouched.
# Sample each retained top vertex directly on its authoritative packed pavement.
paintStats={}
for p in d['precursor']['part']:
 old=next(k for k in d['host']['part'] if k['name']==p['name'] and k['material']==p['material'])
 assert len(old['indices'])==len(p['indices'])
 key='edge' if 'edge lines' in p['material'] else 'lane';name=p['name']+'_'+key
 route=name.split('_')[-2];routeKey='_'+route
 uniq={};v=[];f=[];edges=collections.defaultdict(list);located={}
 def get(v):
  x,y,z=v;k=tuple(v)
  if k not in located:
   qq=S.z(x,y,routeKey)+D.z(x,y,routeKey)
   q=min(qq,key=lambda val:abs(val-(z-.052)),default=None)
   located[k]=None if q is None or abs(q-(z-.052))>.8 else (x,y,q+.031)
  return located[k]
 def vert(q):
  k=tuple(q);val=uniq.get(k)
  if val is None:
   val=len(v);uniq[k]=val;v.append(k)
  return val
 def area(q):
  a,b,c=q;return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 oldProjected=sum(abs(area(t))>1e-9 for t in faces(old))
 for q in faces(p):
  dot=area(q)
  if abs(dot)<1e-9:continue
  values=[get(k) for k in (q if dot>0 else (q[0],q[2],q[1]))]
  if None in values:continue
  t=tuple(vert(k) for k in values);f.append(t)
  for i,j in zip(t,(t[1],t[2],t[0])):edges[tuple(sorted((i,j)))].append((i,j))
 base=len(v);surface=len(f);source=len(p['indices'])//3
 assert surface>source*.94,(name,surface,source)
 v.extend((x,y,z-.012) for x,y,z in v[:base])
 f.extend(tuple(j+base for j in reversed(t)) for t in f[:surface])
 border=[]
 for directed in edges.values():
  if len(directed)==1:
   i,j=directed[0];border.append((j,i,i+base,j+base))
 f.extend(border)
 variants=[0]*surface+[1]*(surface+len(border))
 ob=obj(name,v,f,key,paint,variants);ob['filmThicknessMM']=12
 paintStats[name]={'sourceFaces':source,'oldNondegenerate':oldProjected,'topFaces':surface,'sideFaces':len(border)}
# Anchor inferred protective furniture only to exact paved shoulder, without
# crossing another lane at the same elevation. Unverified segments are omitted.
buffer=collections.defaultdict(lambda:[[],[]]); stats=collections.defaultdict(lambda:collections.Counter())
support=[]
def vertexs(key,v,f):
 pts,fs=buffer[key];base=len(pts);pts.extend(v);fs.extend(tuple(i+base for i in face) for face in f)
def sweep(k,lines,profile):
 N=len(profile)
 v=[(x+nx*w,y+ny*w,z+h) for x,y,z,nx,ny in lines for w,h in profile]
 f=[tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))]
 f.extend((j+i,j+(i+1)%N,j+N+(i+1)%N,j+N+i) for j in range(0,len(v)-N,N) for i in range(N))
 vertexs(k,v,f)
def pull(poly,step=9):
 pts=[]
 for a,b in zip(poly,poly[1:]):
  n=max(1,math.ceil(math.dist(a,b)/step))
  for i in range(n):
   k=i/n;val=(a[0]*(1-k)+b[0]*k,a[1]*(1-k)+b[1]*k)
   if not pts or math.dist(pts[-1],val)>.015:pts.append(val)
 if poly and (not pts or math.dist(poly[-1],pts[-1])>.015):pts.append(tuple(poly[-1]))
 return pts
def normal(a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy);return -dy/l,dx/l
dong=[20135,-6105,20495,-5700]  # Additional conservative keep-out; actual signed cut still inherited by runtime.
def make(w):
 kind={'main':'Main','bridge':'Bridge','ramp':'Ramp'}[w['shape']]; route=w['route'];lanes=w['lanes'];link=w['highway']=='motorway_link'; bridge=kind=='Bridge'
 name=f'Expressway_{kind}_{route}';m=3.3 if link else 3.5
 width=w['width'] or ((m*lanes)+(1.65 if link or bridge else 2.55) if lanes else 4.8 if link else 9.1)
 p=pull(w['p']);dist=[0.]
 for a,b in zip(p,p[1:]):dist.append(dist[-1]+math.dist(a,b))
 if len(p)<2 or dist[-1]<16:return
 if kind=='Main':guard='Slope'
 elif kind=='Bridge':guard='Bridge'
 else:guard='Ramp'
 for sign in [-1,1]:
  runs=[];lines=[]
  for i,(x,y) in enumerate(p):
   nx,ny=normal(p[max(0,i-1)],p[min(len(p)-1,i+1)])
   nx*=sign;ny*=sign
   if (not bridge and min(dist[i],dist[-1]-dist[i])<(32 if link else 14)) or (bridge and min(dist[i],dist[-1]-dist[i])<1.4):
    if len(lines)>1:runs.append(lines)
    lines=[];continue
   val=None
   for inset in (.34,.45,.57,.69):
    t=width*.5-inset;X,Y=x+nx*t,y+ny*t
    q=S.z(X,Y,name)
    if not q:continue
    z=max(q)
    if D.z(X,Y,h=z) or D.z(X+nx*.25,Y+ny*.25,h=z) or D.z(X-nx*.24,Y-ny*.24,h=z):continue
    if route=='65' and dong[0]<X<dong[2] and dong[1]<Y<dong[3]:continue
    if not bridge:
     q=G.z(X+nx*4,Y+ny*4)
     # Uphill and uncertain grade never trigger a new inferred roadside rail.
     if not q or not (2.2<z-max(q)<18):continue
    val=(X,Y,z,nx,ny)
    break
   if val is None:
    if len(lines)>1:runs.append(lines)
    lines=[];continue
   if lines:
    bx,by,bz,_,_=lines[-1];L=math.hypot(X-bx,Y-by)
    if L>18 or abs(z-bz)>.16*L+.5:
     if len(lines)>1:runs.append(lines)
     lines=[]
   lines.append(val)
  if len(lines)>1:runs.append(lines)
  for lines in runs:
   leng=sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(lines,lines[1:]))
   if leng<(8 if bridge else 17):continue
   stats[route]['runs_'+guard]+=1;stats[route]['meters_'+guard]+=leng
   stats[route]['anchorPoints']+=len(lines)
   prof=[(-.05,.51),(.03,.53),(.07,.60),(.01,.67),(.07,.74),(.035,.80),(-.05,.82),(-.075,.80),(-.017,.74),(-.070,.67),(-.018,.60),(-.071,.56)]
   sweep((route,guard,'metal'),lines,prof)
   for q in [*range(0,len(lines)-1),len(lines)-1]:
    v=lines[q];X,Y,z,nx,ny=v;tx,ty=-ny,nx
    sweep((route,guard,'base'),[(X-tx*.065,Y-ty*.065,z,nx,ny),(X+tx*.065,Y+ty*.065,z,nx,ny)],
          [(-.058,-.035),(.058,-.035),(.058,.69),(-.058,.69)])
   support.extend([[route,w['osm'],guard,*p[:3]] for p in lines])
for w in g['ways']:
 route=w['route'];stats[route]['ways_'+w['shape']]+=1
 if w['shape']!='tunnel':make(w)
for (route,guard,metal),(v,f) in buffer.items():
 o=obj(f'Expressway_Guard_{guard}_{route}_{metal}',v,f,metal,rails)
 o['classification']='inferred conservative placement; not independently surveyed installed barriers'
o={'hostSHA256':d['host']['sha256'],'terrainSHA256':d['ground']['sha256'],'osmGzipSHA256':hashlib.sha256(raw).hexdigest(),'authorSHA256':d['precursor']['sha256'],
 'routes':stats,'paint':paintStats,'guardMounts':len(support),'dataRights':'OpenStreetMap contributors ODbL 1.0',
 'coverageNote':'Surface/paint inventory all 3 routes; estimated guardrails only on some confirmed shoulders. Tunnels intentionally no aftermarket surface geometry.'}
(O/'gyeongju-expressway-furniture-proof.json').write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
(O/'expressway-guard-support.json').write_text(json.dumps(support,separators=(',',':'))+'\n')
scene['hostSHA256']=d['host']['sha256'];scene['scope']=o['coverageNote']
bpy.ops.wm.save_as_mainfile(filepath=str((O/'gyeongju-expressway-furniture.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((O/'gyeongju-expressway-furniture-raw.glb').resolve()),export_format='GLB',export_extras=True)
print(o)
