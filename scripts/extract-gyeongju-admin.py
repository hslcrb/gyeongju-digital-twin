"""Extract 2026 Gyeongju SGIS-derived administrative-dong visual boundaries."""
import argparse
from collections import Counter
import hashlib,json
from pathlib import Path
from shapely import coverage_is_valid, line_merge
from shapely.geometry import shape, mapping, MultiPolygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("input", type=Path)
p.add_argument("output", type=Path)
a=p.parse_args()
raw=a.input.read_bytes()
sha=hashlib.sha256(raw).hexdigest()
if sha!='c01ef44a0eb00978662ba7a6240ccb1da287fb52abd85104a1758969d391132f':
    raise ValueError('Unexpected SHA-256, obtain the pinned upstream file')
src=json.loads(raw)
rows=sorted((f for f in src['features'] if f['properties']['sgg']=='47130'),
            key=lambda f:f['properties']['adm_cd2'])
assert Counter(f['properties']['adm_nm'][-1] for f in rows)=={'읍':4,'면':8,'동':10}
areas=[shape(f['geometry']) for f in rows]
assert all(g.is_valid for g in areas) and coverage_is_valid(areas)
city=unary_union(areas)
assert city.geom_type=='Polygon' and not city.interiors
assert abs(sum(g.area for g in areas)-city.area)<1e-14
assert sum(len(g.geoms) for g in areas)==23
shared=line_merge(unary_union([g.boundary for g in areas]).difference(city.boundary))

def feature(identity, geom, **props):
    kind=geom.geom_type
    if kind=='Polygon':geom=orient(geom,1.)
    if kind=='MultiPolygon':geom=MultiPolygon([orient(part,1.) for part in geom.geoms])
    return {'type':'Feature','id':identity,'geometry':mapping(geom),'properties':props}
admin=[]
for f,g in zip(rows,areas):
    t=f['properties']; name=t['adm_nm'].split()[-1]
    anchor=max(g.geoms,key=lambda part:part.area).representative_point()
    admin.append(feature(t['adm_cd2'],g,name=name,unit=name[-1],category='administrative-subdistrict',sgisCode=t['adm_cd'],partCount=len(g.geoms),labelLonLat=(anchor.x,anchor.y)))
out={
   'type':'FeatureCollection','name':'경주시 행정구역 2026-07-01',
   'bbox':city.bounds,
   'metadata':{
      'date':'2026-07-01','cityCode':'47130','source':'https://github.com/vuski/admdongkor/blob/7360288277dfd12d74e54b959c59bdd66f852e3a/ver20260701/HangJeongDong_ver20260701.geojson',
      'sourceSha256':sha,'upstreamOriginal':'https://sgis.mods.go.kr/view/pss/openDataIntrcn',
      'attribution':'국가데이터처 통계지리정보서비스(SGIS) · 가공 vuski/admdongkor · 경주시 추출 및 시계 병합',
      'originalLicense':'KOGL Type 1','derivativeLicense':'CC BY 4.0',
      'upstreamLicense':'https://github.com/vuski/admdongkor#license',
      'geometryScope':'Administrative (not legal/cadastral) 읍·면·동. City polygon is the union rather than a separately surveyed city limit. No maritime jurisdiction added.',
      'municipalParts':1,'subdistricts':len(admin),'subdistrictGeometryParts':sum(len(g.geoms) for g in areas),
   },
   'features':[
      feature('47130',city,name='경주시',category='municipal-outline'),
      feature('47130-internal',shared,name='읍·면·동 공통 경계',category='internal-boundaries'),
      *admin
   ]
}
a.output.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
