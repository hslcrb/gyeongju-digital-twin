"""Build terrain-draped public Daereungwon trails and external tumulus profiles."""
import argparse,json,math,random,runpy,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser(description=__doc__)
for k in ('source','terrain','out','repo'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
helper=runpy.run_path(str(a.repo/'scripts/road-ground.py'))
tree=helper['from_asset'](a.terrain,lambda n:n.startswith('terrain'))
data=json.loads(a.source.read_text())
cx,cy=108,685
def gr(x,y):
 w=tree.ray_cast((x,y,1400),(0,0,-1),1800)[0]
 if w is None:raise ValueError(f'Outside city terrain: {(x,y)}')
 return w.z
cz=gr(cx,cy)
root=bpy.data.objects.new('daereungwon-focus',None);root.location=(cx*.001,cy*.001,cz*.001)
bpy.context.scene.collection.objects.link(root)
root['park_osm_way']=data['parkWay'];root['scope']='public paths and solid exterior tumuli only; survey dimensions cited where used'
materials={}
colors={'grass':(.225,.312,.133),'grassL':(.255,.334,.156),'grassD':(.199,.278,.112),'stone':(.42,.398,.318),'edge':(.31,.279,.218),'unknown':(.335,.316,.255),'water':(.052,.155,.144)}
for k,c in colors.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=.22 if k=='water' else .83;materials[k]=m
counter={}
def make(name,verts,faces,mat,oid=None,smooth=False,vari=None):
 md=bpy.data.meshes.new(name);md.from_pydata([((x-cx)*.001,(y-cy)*.001,(z-cz)*.001) for x,y,z in verts],[],faces);md.update()
 for k in mat:md.materials.append(materials[k])
 if vari:
  for poly in md.polygons:
   poly.material_index=vari[poly.index]
 if smooth:
  for poly in md.polygons:poly.use_smooth=True
 ob=bpy.data.objects.new(name,md);ob.parent=root;bpy.context.scene.collection.objects.link(ob)
 if oid:ob['osm_way']=oid
 counter[name]={'vertices':len(verts),'faces':len(faces)}
 return ob
def ring_profile(row):
 x,y=row['centerXYM'];p=row['footprint'][:-1];n=len(p)
 if row['id']=='cheonmachong':
  n=88;p=[(x+23.5*math.cos(math.tau*i/n),y+23.5*math.sin(math.tau*i/n)) for i in range(n)]
 else:
  # Preserve every mapped perimeter vertex, then smooth the shoulder through radial layers.
  if sum(ax*by-ay*bx for (ax,ay),(bx,by) in zip(p,p[1:]+p[:1]))<0:p.reverse()
 h=row.get('heightM') or row['heightModelM'];R=22
 terrain_base=sorted(gr(*q) for q in p)[len(p)//2]
 verts=[]
 for r in range(R):
  t=1-r/R
  rise=h*(1-t*t)**1.50
  for px,py in p:
   px,py=x+(px-x)*t,y+(py-y)*t
   base=gr(px,py)*t**2+terrain_base*(1-t**2)
   verts.append((px,py,base+rise+.015))
 verts.append((x,y,terrain_base+h+.015))
 fs=[(r*n+i,r*n+(i+1)%n,(r+1)*n+(i+1)%n,(r+1)*n+i) for r in range(R-1) for i in range(n)]
 fs += [((R-1)*n+i,(R-1)*n+(i+1)%n,R*n) for i in range(n)]
 fs.append(tuple(reversed(range(n))))
 rng=random.Random(row['osmWay'])
 make(row['id']+' · solid mound',verts,fs,('grass','grassL','grassD'),row['osmWay'],True,[rng.choices([0,1,2],[.94,.03,.03])[0] for f in fs])
def paired(row):
 slices=row['twinSlices'];N=32
 lo,hi=row['boundsM'][1],row['boundsM'][3]
 f=lambda y:(y-lo)/(hi-lo)
 # Site photo supports two broad crowns and a visible, shallow saddle. Published heights set crest amplitudes.
 south=.286;north=.713
 def dome(t,peak,left,right,H):
  r=abs((t-peak)/(left if t<peak else right))
  return H*max(0,1-r*r)**1.20
 def h(t):
  s=dome(t,south,.286,.376,row['southHeightM'])
  n=dome(t,north,.384,.287,row['northHeightM'])
  return (s**7+n**7)**(1/7)
 terrain_base=sorted(gr(*q) for q in row['footprint'][:-1])[len(row['footprint'][:-1])//2]
 verts=[]
 for y,l,r in slices:
  for i in range(N+1):
   t=i/N;u=abs(2*t-1);x=l+(r-l)*t
   z=gr(x,y)*u**2+terrain_base*(1-u**2)+h(f(y))*max(0,1-u*u)**1.35
   verts.append((x,y,z+.016))
 fs=[]
 K=N+1
 for j in range(len(slices)-1):
  for i in range(N):
   z=j*K+i;fs.append((z,z+1,z+K+1,z+K))
 start,end=row['endpointsXYM']
 verts.extend((x,y,gr(x,y)+.014) for x,y in (start,end))
 fs.extend((len(verts)-2,i+1,i) for i in range(N))
 off=(len(slices)-1)*K
 fs.extend((off+i,off+i+1,len(verts)-1) for i in range(N))
 border=[len(verts)-2]+[j*K for j in range(len(slices))]+[len(verts)-1]+[j*K+N for j in reversed(range(len(slices)))]
 fs.append(tuple(border))
 make('hwangnamdaechong · coupled north and south mound',verts,fs,('grass',),row['osmWay'],True)
for row in data['mounds']:
 (paired if row['id']=='hwangnamdaechong' else ring_profile)(row)
def subdiv(q,maxstep):
 p=[]
 for u,v in zip(q,q[1:]):
  n=max(1,math.ceil(math.dist(u,v)/maxstep))
  p += [tuple(a+(b-a)*k/n for a,b in zip(u,v)) for k in range(n)]
 return p+[q[-1]]
for i,row in enumerate(data['paths']):
 p=subdiv(row['xy'],2.05);n=len(p);slabs=[];f=[]
 width=2.14 if row['surface']=='paving_stones' else 1.78
 for j,(x,y) in enumerate(p):
  u,v=p[max(j-1,0)],p[min(j+1,n-1)];d=math.dist(u,v)
  if d<.001:dx,dy=0.,1.
  else:dx,dy=-(v[1]-u[1])/d,(v[0]-u[0])/d
  for sign in (-1,1):
   q=(x+dx*width*.5*sign,y+dy*width*.5*sign)
   height=gr(*q)+.526
   slabs.append((*q,height))
 # Drape in thin raised stone volume, not a painted line.
 verts=slabs+[(x,y,z-.13) for x,y,z in slabs]
 for k in range(0,2*n-2,2):
  f.extend(((k,k+2,k+3,k+1),(k,k+2*n,k+2*n+2,k+2),(k+1,k+3,k+2*n+3,k+2*n+1),(k+2*n+1,k+2*n+3,k+2*n+2,k+2*n)))
 f.extend(((0,1,2*n+1,2*n),(2*n-1,2*n-2,4*n-2,4*n-1)))
 make(f"open-trail-{i+1:02d} · {'mapped pavers' if row['surface']=='paving_stones' else 'surface unspecified'}",verts,f,('stone' if row['surface']=='paving_stones' else 'unknown',),row['osmWay'])
for item in data.get('water',[]):
 q=item['ring'][:-1];p=[Vector((x,y,0)) for x,y in q]
 f=[tuple(j if isinstance(j,int) else p.index(j) for j in tri) for tri in tessellate_polygon([p])]
 make('Mapped pond · draped visual water',[(x,y,gr(x,y)+.04) for x,y in q],f,('water',),item['osmWay'])
a.out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/'daereungwon-exterior.blend').resolve()))
bpy.ops.export_scene.gltf(filepath=str((a.out/'daereungwon-exterior.glb').resolve()),export_format='GLB',export_extras=True)
(a.out/'daereungwon-exterior-metrics.json').write_text(json.dumps({'centerXYM':[cx,cy],'modelBaseM':round(cz,3),'viewNode':root.name,'openTrailParts':len(data['paths']),'openTrailLengthM':round(sum(r['lengthM'] for r in data['paths']),2),'moundFootprints':len(data['mounds']),'waterPolygons':len(data.get('water',[])),'meshes':counter},indent=2)+'\n')
