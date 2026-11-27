"""Reproduce the baseline city's exact wall, flat roof, and pitched roof control vertices for ownership."""
import gzip,sys,json,math,random
from pathlib import Path
from shapely.geometry import Polygon
r=Path(sys.argv[1]);out=Path(sys.argv[2]);source=json.load(gzip.open(r/'data/city-detail.json.gz'));grid=json.load(gzip.open(r/'data/gyeongju-scene.json.gz'))['grid'];H=grid['heights']
owners=[1481128744,1481128745,1481128746];K=[]
def elev(x,y):
 a,b=(x-grid['x'])/grid['step'],(y-grid['y'])/grid['step'];i,j=math.floor(a),math.floor(b);u,v=a-i,b-j
 A,B,C,D=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
 return 2*(A+(B-A)*u+(D-B)*v if u>=v else A+(D-C)*u+(C-A)*v)
for ident,ring,tags in source['ways']:
 if tags.get('building') in (None,'no') or len(ring)<4 or any(all(p[i]<x-37 for p in ring) or all(p[i]>x+37 for p in ring) for i,x in enumerate((-98,402))):continue
 poly=Polygon(ring)
 if not poly.is_valid:poly=poly.buffer(0)
 if poly.geom_type!='Polygon' or poly.area<=8:continue
 perimeter=list(poly.exterior.coords)[:-1];center=poly.centroid;x,y=center.x,center.y;z=elev(x,y);rng=random.Random(ident)
 trad=(-275<x<100 and 70<y<980 and poly.area<235 and tags.get('building:levels') in (None,'1') and tags['building'] in ('yes','house','retail'));pres=tags.get('roof:shape') in ('gabled','hipped')
 try:lv=float(tags['building:levels'])
 except (TypeError,ValueError,KeyError):lv=1 if trad or poly.area<160 else 2
 top=z+3*min(14,max(1,lv));facade=rng.choice(('facade_cream','facade_ochre','facade_grey','facade_white'));roof=rng.choice(('roof_dark','roof_blue','roof_warm'));bnd=poly.minimum_rotated_rectangle;fil=[]
 if (trad or pres) and poly.area/bnd.area>.9 and len(perimeter)<=9:
  rm=list(bnd.exterior.coords)[:-1];rm=rm[1:]+rm[:1] if math.dist(rm[0],rm[1])<math.dist(rm[1],rm[2]) else rm
  a,b,c,d=[(q+(q-x)*.045,w+(w-y)*.045) for q,w in rm]
  t0=[(v+w)*.5 for v,w in zip(a,d)];t1=[(v+w)*.5 for v,w in zip(b,c)]
  gap=.19 if trad or tags.get('roof:shape')=='hipped' else .02
  u=tuple(v+(w-v)*gap for v,w in zip(t0,t1));v=tuple(v+(w-v)*gap for v,w in zip(t1,t0));rise=min(3.1,math.dist(a,d)*.28)
  roof='tile' if trad else roof
  fil=[[j[0],j[1],top] for j in [a,b,c,d]]+[[j[0],j[1],top+rise] for j in [u,v]]
 K.append(dict(way=ident,ring=perimeter,wallBase=[[u,v,min(z,elev(u,v))-.32] for u,v in perimeter],roofZ=top,facade=facade,roof=roof,pitch=fil))
out.write_text(json.dumps(dict(owners=owners,candidates=K,boundsMetres=[-124,373,-68,432],focus=[-96,403],tradeAddress='포석로 1058-3',tradeNode=11539409273,doNotMask=[1481128754]),separators=(',',':'))+'\n')
for q in K:
 if q['way'] in owners:print(q['way'],q['roofZ'],len(q['ring']),('hip' if q['pitch'] else 'flat'),q['facade'],q['roof'])
