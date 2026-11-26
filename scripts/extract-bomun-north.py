"""Trace only camera-visible north shore mainland foliage and clear verge, source checked in ortho and OSM."""
import sys,json,math,hashlib,xml.etree.ElementTree as E
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
from pathlib import Path
A,B=map(Path,sys.argv[1:]); r=E.parse(A).getroot(); F=111320*math.cos(math.radians(35.832))
def project(lon,lat):return [(lon-129.211)*F,(lat-35.832)*111132]
def pix(x,y):
 a=(225209+x/256)/2**18; b=(103075+y/256)/2**18
 return project(a*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*b)))))
def poly(q):return Polygon([pix(*p) for p in q])
def out(p):return dict(outer=list(p.exterior.coords),holes=[list(z.coords) for z in p.interiors])
n={o.get('id'):project(float(o.get('lon')),float(o.get('lat'))) for o in r.findall('node')}
ways={w.get('id'):([n[x.get('ref')] for x in w.findall('nd')],{x.get('k'):x.get('v') for x in w.findall('tag')}) for w in r.findall('way')}
lake=Polygon(ways['28419792'][0]); woods=Polygon(ways['1501239476'][0]);path=LineString(ways['441854114'][0])
focus=poly([(199,295),(250,290),(275,307),(283,347),(293,402),(295,432),(269,424),(238,382),(210,342)])
corridor=unary_union([LineString(p).buffer(3.8 if k=='441854114' else (7 if t.get('highway') in ('primary','secondary','tertiary') else 2.2)) for k,(p,t) in ways.items() if (t.get('highway') or t.get('barrier')) and len(p)>1 and LineString(p).distance(focus)<60])
buildings=unary_union([Polygon(p).buffer(2) for p,t in ways.values() if t.get('building') and len(p)>3 and p[0]==p[-1] and Polygon(p).distance(focus)<60])
protect=unary_union([corridor,buildings,lake.buffer(4.5)])
def components(g,area):return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>area]
pockets=[[(196,291),(218,297),(231,315),(228,329),(208,325),(194,306)],[(231,310),(244,302),(256,304),(265,318),(259,342),(248,350),(235,341)],[(248,347),(258,349),(275,371),(275,390),(269,403),(258,390),(248,366)],[(264,387),(277,393),(285,410),(281,421),(271,417),(263,402)]]
trees=components(unary_union([poly(p) for p in pockets]).intersection(woods.buffer(.3)).intersection(focus).difference(protect),9)
grasses=[[(223,327),(229,331),(241,348),(242,359),(235,355),(227,341)],[(251,336),(263,324),(271,327),(267,344),(262,353),(255,346)],[(260,368),(268,369),(276,380),(276,394),(268,388),(262,379)],[(270,410),(280,410),(288,420),(288,429),(279,425),(273,420)],[(204,308),(207,313),(213,320),(216,334),(211,333),(205,322)]]
grass=components(unary_union([poly(p) for p in grasses]).intersection(focus).difference(protect.buffer(.12)).difference(unary_union(trees).buffer(.52)),4)
b=focus.buffer(40); W=lake.intersection(b); L=path.intersection(b); H=protect.intersection(b)
d=dict(tree=[out(p) for p in trees],grass=[out(p) for p in grass],lake=[out(p) for p in components(W,.1)],protect=[out(p) for p in components(H,.1)],path=list(L.coords),osmWays=[28419792,441854114,1501239476],ortho=[18,225209,103075],center=pix(249,352),view=pix(256,370),revision=hashlib.sha256(A.read_bytes()).hexdigest())
print('trees',[(p.area,p.bounds) for p in trees],'grass',[(p.area,p.bounds) for p in grass],'center',d['center'])
B.write_text(json.dumps(d,separators=(',',':'))+'\n')
