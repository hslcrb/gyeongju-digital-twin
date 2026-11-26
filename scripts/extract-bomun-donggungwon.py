"""Extract the two garden conservatory shells, not bird-park facilities."""
from argparse import ArgumentParser
from pathlib import Path
import xml.etree.ElementTree as E,json,hashlib
p=ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
raw=a.osm.read_bytes();r=E.fromstring(raw)
N={n.get('id'):[float(n.get(x)) for x in ('lon','lat')] for n in r.findall('node')}
W={int(w.get('id')):[N[n.get('ref')] for n in w.findall('nd')] for w in r.findall('way')}
d={'name':'경주 동궁원 식물원','address':'경주시 보문로 74-14','referenceLonLat':[129.26426612,35.85054925],
'osmRawSha256':hashlib.sha256(raw).hexdigest(),'bbox':[129.2604,35.8486,129.2669,35.8522],
'attribution':'© OpenStreetMap contributors, ODbL-1.0',
'conservatories':[
 {'id':'main','osmWay':1005942369,'outlineLonLat':W[1005942369],'centerLonLat':[129.26426612,35.85054925],'widthFacingDeg':-103.70},
 {'id':'second','osmWay':1005942367,'outlineLonLat':W[1005942367],'centerLonLat':[129.26363013,35.85002583],'widthFacingDeg':-149.78}],
 'refs':{'operation':'https://www.gyeongju.go.kr/epg/portal/page.do?menuId=520',
   'location':'https://gyeongju.go.kr/epg/portal/page.do?menuId=511',
   'mainPhoto':'https://www.gyeongju.go.kr/open_content/english/page.do?mnu_uid=1371&parm_bod_uid=310361&step=258',
   'secondPhoto':'https://commons.wikimedia.org/wiki/File:Gyeongju_Donggungwon_20191111_05.jpg',
   'secondCity':'https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=338&pageOrder=0&pagePrvNxt=1&parm_bod_uid=101257',
   'aerial':'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'}}
a.output.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
