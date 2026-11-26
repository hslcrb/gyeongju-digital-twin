"""Freeze spatial proof parameters from the city's same-source OSM and DSM grains."""
import gzip,json,random,sys,math
from pathlib import Path
from shapely.geometry import Polygon
d=json.loads((Path(__file__).resolve().parents[1]/'data/hwangnam-bread-main-exterior.json').read_text())
source=json.load(gzip.open(sys.argv[1],'rt'));grid=json.load(gzip.open(sys.argv[2],'rt'))['grid'];H=grid['heights']
cx,cy=d['facadeAnchorXYM'];rows=[]
def elev(x,y):
 a,b=(x-grid['x'])/grid['step'],(y-grid['y'])/grid['step'];i,j=math.floor(a),math.floor(b);u,v=a-i,b-j
 A,B,C,D=H[j][i],H[j][i+1],H[j+1][i+1],H[j+1][i]
 return 2*(A+(B-A)*u+(C-B)*v if u>=v else A+(C-D)*u+(D-A)*v)
for way,ring,t in source['ways']:
 if not t.get('building') or len(ring)<4 or any(all(p[i]<x-55 for p in ring) or all(p[i]>x+55 for p in ring) for i,x in enumerate([cx,cy])):continue
 q=Polygon(ring)
 if not q.is_valid:q=q.buffer(0)
 if q.geom_type!='Polygon' or q.area<1:continue
 p=list(q.exterior.coords)[:-1];x,y=q.centroid.coords[0];z=elev(x,y)
 rng=random.Random(way);facade=rng.choice(('facade_cream','facade_ochre','facade_grey','facade_white'));roof=rng.choice(('roof_dark','roof_blue','roof_warm'))
 try:levels=float(t.get('building:levels'))
 except (TypeError,ValueError):levels=1 if q.area<160 else 2
 top=z+min(14,max(1,levels))*3
 rows.append(dict(way=way,ring=p,wallBase=[[u,v,min(z,elev(u,v))-.32] for u,v in p],roofZ=top,facade=facade,roof=roof))
Path(sys.argv[3]).write_text(json.dumps(dict(owners=d['frontOwnerWays'],rearRetainedWay=d['rearRetainedWay'],focuses=[[cx,cy]],candidates=rows),separators=(',',':'))+'\n')
