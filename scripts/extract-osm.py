"""Extract stable civil way geometry and named candidates from the Geofabrik PBF."""
import sys,json,re
from pathlib import Path
import osmium

source,out=sys.argv[1:]
catalog=re.compile(r'경주요금소|경주 톨게이트|경주TG|경주톨게이트|서경주|동경주|남경주|황리단길|첨성대|대릉원|월정교|동궁과 월지|불국사|석굴암|보문호|경주월드|문무대왕릉|감포항|국립경주박물관|양동마을|경주역|경주시청|경주시외버스터미널|경주고속버스터미널|황성공원|황룡사지|감은사지|분황사|교촌마을')
major={'motorway','motorway_link','trunk','primary','secondary'}
def region(x,y):return 128.93<=x<=129.55 and 35.62<=y<=36.105
def detail(x,y):return 129.199<=x<=129.222 and 35.823<=y<=35.841
class Pick(osmium.SimpleHandler):
 def __init__(self):
  super().__init__();self.coords={};self.elements=[];self.places=[]
 def node(self,n):
  x,y=n.location.lon,n.location.lat
  if not region(x,y):return
  self.coords[n.id]=(x,y)
  t=dict(n.tags)
  label=' '.join(t.get(k,'') for k in ['name','name:ko','official_name','alt_name','name:en'])
  if catalog.search(label) or t.get('barrier')=='toll_booth':
   self.places.append({'type':'node','id':n.id,'lon':x,'lat':y,'tags':t})
 def way(self,w):
  t=dict(w.tags); label=' '.join(t.get(k,'') for k in ['name','name:ko','official_name','alt_name','name:en'])
  h=t.get('highway'); important=catalog.search(label)
  interested=h or 'building'in t or t.get('railway')=='rail' or important
  if not interested:return
  pts=[self.coords.get(n.ref) for n in w.nodes]
  if not any(pts):return
  good=[p for p in pts if p]
  xx=sum(p[0] for p in good)/len(good); yy=sum(p[1] for p in good)/len(good)
  if important:self.places.append({'type':'way','id':w.id,'lon':round(xx,7),'lat':round(yy,7),'tags':t})
  keep=(t.get('natural')=='water' and important) or h in major or (t.get('railway')=='rail' and t.get('service') not in {'spur','siding','yard'}) or (detail(xx,yy) and (h or 'building'in t))
  if not keep:return
  chunk=[]
  for p in pts+[None]:
   if p is not None: chunk.append({'lon':p[0],'lat':p[1]});continue
   if len(chunk)>=2:self.elements.append({'type':'way','id':w.id if not any(q is None for q in pts) else w.id*1000+len(self.elements),'tags':t,'geometry':chunk})
   chunk=[]
 def relation(self,r):
  pass

p=Pick();p.apply_file(source)
for n,d in [('transport.json',{'elements':p.elements}),('candidates.json',p.places)]:
 (Path(out)/n).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
