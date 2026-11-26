"""Emit narrow QA inputs from the actual original city proxy source.
Use only as an intermediate; the delivered manifest contains no surrounding
building shapes or cloned city GLB."""
import gzip,json,random,sys,math
from pathlib import Path
repo=Path(__file__).resolve().parents[1]
zone=json.loads((repo/'data/gyeongju-bus-terminal-context.json').read_text())['limits']
source=json.load(gzip.open(sys.argv[1],'rt'))
grid=json.load(gzip.open(sys.argv[2],'rt'))['grid']
H=grid['heights']
def elev(x,y):
 a,b=(x-grid['x'])/grid['step'],(y-grid['y'])/grid['step'];i,j=math.floor(a),math.floor(b);u,v=a-i,b-j
 A,B,C,D=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
 return 2*(A+(B-A)*u+(D-B)*v if u>=v else A+(D-C)*u+(C-A)*v)
rows=[]
for way,ring,tags in source['ways']:
 if not tags.get('building') or len(ring)<4:continue
 if any((all(p[a]<zone[a]-10 for p in ring) or all(p[a]>zone[a+2]+10 for p in ring)) for a in (0,1)):continue
 if ring[0]==ring[-1]:ring=ring[:-1]
 rng=random.Random(way)
 facade=rng.choice(('facade_cream','facade_ochre','facade_grey','facade_white'))
 roof=rng.choice(('roof_dark','roof_blue','roof_warm'))
 area2=x_sum=y_sum=0
 for (x,y),(X,Y) in zip(ring,ring[1:]+ring[:1]):
  v=x*Y-X*y;area2+=v;x_sum+=(x+X)*v;y_sum+=(y+Y)*v
 if abs(area2)<1.e-6:continue
 x,y=x_sum/(3*area2),y_sum/(3*area2)
 base=elev(x,y)
 try:levels=float(tags.get('building:levels'))
 except (ValueError,TypeError):levels=1 if abs(area2)/2<160 else 2
 levels=min(14,max(1,levels))
 points=[[*p,min(base,elev(*p))-.32] for p in ring]
 rows.append({'way':way,'ring':ring,'wallBase':points,'roofZ':base+levels*3.,'facade':facade,'roof':roof,'area':abs(area2)/2})
Path(sys.argv[3]).write_text(json.dumps(rows)+'\n')
