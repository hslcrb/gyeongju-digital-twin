"""Select two public arts-centre building polygons and the public fountain observation."""
from pathlib import Path
from argparse import ArgumentParser
import xml.etree.ElementTree as E,hashlib,json
p=ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
raw=a.osm.read_bytes();r=E.fromstring(raw)
n={x.get('id'):[float(x.get(k)) for k in ('lon','lat')] for x in r.findall('node')}
ways={int(w.get('id')):[n[x.get('ref')] for x in w.findall('nd')] for w in r.findall('way')}
d={'id':'gyeongju-arts-center','name':'경주예술의전당','address':'경주시 알천북로 1','centerLonLat':n['10852816435'],'node':10852816435,
   'osmSource':'https://api.openstreetmap.org/api/0.6/map?bbox=129.2037,35.8609,129.2080,35.8642',
   'osmSha256':hashlib.sha256(raw).hexdigest(),
   'attribution':'© OpenStreetMap contributors, ODbL-1.0',
   'buildings':[{'id':535888372,'outlineLonLat':ways[535888372],'label':'긴 주 건물'}, {'id':535888373,'outlineLonLat':ways[535888373],'label':'곡면 별동'}],
   'fountain':{'id':5192889488,'lonLat':n['5192889488']},
   'sources':{'operator':'https://www.garts.kr/index.do?menuId=00000580','architecture':'https://www.aurum.re.kr/Bits/BuildingDoc.aspx?mm=4&num=1898&ss=1',
   'city':'https://www.gyeongju.go.kr/news/page.do?mnu_uid=1334&pageNo=480&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=87842',
   'aerial':'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'}}
a.output.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
