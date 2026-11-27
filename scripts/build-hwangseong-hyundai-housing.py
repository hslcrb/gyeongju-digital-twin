"""Build only the two corroborated residential masses with grounded mapped footprints."""
import math,sys,argparse,runpy,json
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser(description=__doc__)
for k in ('plan','terrain','repo','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
D=json.loads(a.plan.read_text())
helper=runpy.run_path(str(a.repo/'scripts/road-ground.py'))
base=helper['from_asset'](a.terrain,lambda n:'DSM' in n)
def ground(x,y):
 q=base.ray_cast((x,y,1400),(0,0,-1),1800)[0]
 if q is None:raise ValueError((x,y,'regional terrain uncovered'))
 return q.z
def project(lon,lat):
 return ((lon-D['origin'][0])*111320*math.cos(math.radians(D['origin'][1])),(lat-D['origin'][1])*111132)
anchors=(124,3800,ground(124,3800))
def coll(n):
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
sites=[coll('01 · 101동 남쪽 ㄱ자형 · 위치 확인'),coll('02 · 102동 북쪽 직사각 · 위치 확인')]
focus=bpy.data.objects.new('hwangseong-hyundai-one-focus',None);bpy.context.scene.collection.objects.link(focus)
focus.location=tuple(x*.001 for x in anchors)
focus['Complex']='황성현대1차아파트';focus['public_compound']='A78095509'
focus['data_confidence']='municipal and OSM 15-storey + identified shell; no unit openings; building shell height assumed'
def mat(n,c,rough=.85):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 node=m.node_tree.nodes.get('Principled BSDF');node.inputs['Base Color'].default_value=m.diffuse_color;node.inputs['Roughness'].default_value=rough
 return m
concrete=mat('현장 비율용 회온색 콘크리트 · 창호 데이터 없음',(.53,.525,.479))
plinth=mat('기존 지면 접합 · 비교용 기초',(.284,.285,.268))
em=mat('녹색 평지붕 · 공개 항공 사진 계열',(.131,.289,.194),.73)
rim=mat('녹색 옥상 테두리 · 평면 배치 근사',(.100,.227,.167),.74)
stats=[]
for b,c in zip(D['buildings'],sites):
 q=[project(*pt) for pt in b['rings'][0][:-1]]
 if sum(x*Y-y*X for (x,y),(X,Y) in zip(q,q[1:]+q[:1]))<0:q.reverse()
 def mesh(name,V,F,mats,tag=None):
  n='HwangseongHyundai_'+b['building']+'_'+name
  me=bpy.data.meshes.new(n);me.from_pydata([[(v-anchors[k])*.001 for k,v in enumerate(t)] for t in V],[],F);me.update()
  ob=bpy.data.objects.new(n,me);c.objects.link(ob);ob.parent=focus
  for i in mats:me.materials.append(i)
  ob['osm_way']=b['osmWay'];ob['municipal_levels']=15
  if tag:ob['confidence']=tag
  return ob
 # Land under every wall side comes from unchanged existing regional ground.
 edge=[]
 for q0,q1 in zip(q,q[1:]+q[:1]):
  sub=math.ceil(math.dist(q0,q1)/1.25)
  edge.extend((q0[0]+i*(q1[0]-q0[0])/sub,q0[1]+i*(q1[1]-q0[1])/sub) for i in range(sub))
 surface=[ground(*pt) for pt in edge]
 baseZ=max(surface)+.035
 if max(surface)-min(surface)>3.5:raise ValueError('regional DSM too coarse for conservative massing')
 roofZ=baseZ+b['levels']*b['approxStoreyHeightM'];N=len(q);O=len(edge)
 # Closed wall surface and roof material: audited building shell, not a façade photo collage.
 V=[(x,y,z) for z in (baseZ,roofZ-.21,roofZ) for x,y in q]
 wall=[(j+i*N,(j+1)%N+i*N,(j+1)%N+(i+1)*N,j+(i+1)*N) for i in range(2) for j in range(N)]
 top2=[Vector((x,y,0)) for x,y in q]
 t2=[tuple(v if isinstance(v,int) else top2.index(v) for v in p) for p in tessellate_polygon([top2])]
 cap=[]
 for x in t2:
  i,j,k=x
  if (top2[j]-top2[i]).cross(top2[k]-top2[i]).z<0:x=tuple(reversed(x))
  cap.append(tuple(2*N+t for t in x))
 o=mesh('AuditedFoundationToFlatRoof',V,wall+cap,[concrete,rim,em],
        'Exact OSM footprint; 15 floors; approximate height; no individual window/detail conjecture')
 for f in o.data.polygons:
  if f.index>=len(wall):f.material_index=2
  elif f.index>=N:f.material_index=1
 V=[(x,y,z) for (x,y),z in zip(edge,[h-.14 for h in surface])]+[(x,y,baseZ) for x,y in edge]
 F=[(j,(j+1)%O,(j+1)%O+O,j+O) for j in range(O)]
 mesh('DrapedFoundation',V,F,[plinth],'Driven by existing Copernicus DSM ground; no ground edit')
 stats.append({'building':b['building'],'osmWay':b['osmWay'],'levels':15,'baseEnvelopeM':[min(surface),max(surface)],
  'shellBaseZMetres':baseZ,'roofZMetres':roofZ,'exteriorRiseM':roofZ-baseZ,'footingCount':O,'xy':q})
bpy.context.scene.name='경주 황성현대1차 101·102동 · 확인 외피만'
bpy.context.view_layer.update()
for sc in bpy.data.screens:
 for area in sc.areas:
  if area.type=='VIEW_3D':
   a0=area.spaces.active;a0.clip_start=.00001;a0.clip_end=100
   a0.region_3d.view_location=Vector((.124,3.8,(anchors[2]+20)*.001));a0.region_3d.view_distance=.16
   a0.region_3d.view_rotation=Vector((.64,.83,-.45)).to_track_quat('-Z','Y')
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/'hwangseong-hyundai1-pilot.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/'hwangseong-hyundai1-raw.glb').resolve()),export_format='GLB',export_extras=True)
(a.out/'hwangseong-hyundai1-metrics.json').write_text(json.dumps(dict(anchorMetres=anchors,buildings=stats,groundsModified=False,
 completeCityCoverage=False,paintMeasured=False,windowsModeled=False),ensure_ascii=False,indent=2)+'\n')
