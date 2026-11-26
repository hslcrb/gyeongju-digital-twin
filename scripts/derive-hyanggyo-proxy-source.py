"""Derive same-source wall and roof candidate planes for one pitched urban owner."""
import gzip,json,math,random,sys
from pathlib import Path
from shapely.geometry import Polygon
city=json.load(gzip.open(sys.argv[1],'rt'));grid=json.load(gzip.open(sys.argv[2],'rt'))['grid'];H=grid['heights']
def elev(x,y):
 a,b=(x-grid['x'])/grid['step'],(y-grid['y'])/grid['step'];i,j=math.floor(a),math.floor(b);u,v=a-i,b-j
 A,B,C,D=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
 return 2*(A+(B-A)*u+(D-B)*v if u>=v else A+(D-C)*u+(C-A)*v)
out=[]
for id,ring,t in city['ways']:
 if not t.get('building') or len(ring)<4 or any(all(q[a]<d0 for q in ring) or all(q[a]>d1 for q in ring) for a,d0,d1 in [(0,469,607),(1,-154,-21)]):continue
 q=Polygon(ring)
 if not q.is_valid:q=q.buffer(0)
 if q.geom_type!='Polygon' or q.area<1:continue
 c=q.centroid;z=elev(c.x,c.y)
 traditional=-275<c.x<100 and 70<c.y<980 and q.area<235 and t.get('building:levels') in (None,'1') and t['building'] in ('yes','house','retail')
 try:l=float(t.get('building:levels'))
 except (ValueError,TypeError):l=1 if traditional or q.area<160 else 2
 top=z+min(14,max(1,l))*3
 p=list(q.exterior.coords)[:-1]; rr=random.Random(id)
 facade=rr.choice(('facade_cream','facade_ochre','facade_grey','facade_white'));roof=rr.choice(('roof_dark','roof_blue','roof_warm'))
 walls=[[x,y,min(z,elev(x,y))-.32] for x,y in p]
 bounds=q.minimum_rotated_rectangle
 r=list(bounds.exterior.coords)[:-1]
 pitch=[]
 if (traditional or t.get('roof:shape') in ('gabled','hipped')) and q.area/bounds.area>.9 and len(p)<=9:
  if math.dist(r[0],r[1])<math.dist(r[1],r[2]):r=r[1:]+r[:1]
  a,b,c0,d=[(x+(x-c.x)*.045,y+(y-c.y)*.045) for x,y in r]
  t0=tuple((x+y)*.5 for x,y in zip(a,d));t1=tuple((x+y)*.5 for x,y in zip(b,c0))
  inset=.19 if traditional or t.get('roof:shape')=='hipped' else .02
  u=tuple(x+(y-x)*inset for x,y in zip(t0,t1));v=tuple(x+(y-x)*inset for x,y in zip(t1,t0))
  rise=min(3.1,math.dist(a,d)*.28)
  lv=lambda p:[*p,top];hi=lambda p:[*p,top+rise]
  pitch=[[lv(a),lv(b),hi(v),hi(u)],[lv(c0),lv(d),hi(u),hi(v)],[lv(d),lv(a),hi(u)],[lv(b),lv(c0),hi(v)]]
  if traditional:roof='tile'
 out.append({'way':id,'walls':walls,'facade':facade,'roof':roof,'roofZ':top,'pitch':pitch})
Path(sys.argv[3]).write_text(json.dumps({'owner':1157435580,'focus':[536.31,-82.66],'candidates':out},separators=(',',':'))+'\n')
