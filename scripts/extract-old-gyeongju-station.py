"""Select former Gyeongju Station's OSM building and visible lawn outline."""
from argparse import ArgumentParser
from pathlib import Path
import math,xml.etree.ElementTree as E,json,hashlib
p=ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
raw=a.osm.read_bytes();r=E.fromstring(raw)
N={n.get('id'):[float(n.get(k)) for k in ('lon','lat')] for n in r.findall('node')}
w=next(a for a in r if a.tag=='way' and a.get('id')=='560878472')
outline=[N[c.get('ref')] for c in w.findall('nd')]
# OSM entrance jog used as modelling origin; manually bounded visible lawn from public aerial preview.
center=[129.21793182,35.84440158]
def typed(px,py):
 x=450330+px/210;y=206159+py/210
 return [round(360*x/(2**19)-180,8),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*y/(2**19))))),8)]
grass=[typed(*v) for v in [(120,251),(204,245),(211,301),(217,375),(203,444),(124,443),(115,420),(116,306),(120,251)]]
d={'id':'old-gyeongju-station','name':'경주문화관1918 (옛 경주역)','address':'경주시 원화로 266',
 'originLonLat':center,'footprintWay':560878472,'footprintLonLat':outline,'attribution':'© OpenStreetMap contributors, ODbL-1.0',
 'plazaTraceLonLat':grass,'osmRawSha256':hashlib.sha256(raw).hexdigest(),'bbox':[129.2157,35.8421,129.2207,35.8462],
 'sources':{'operator':'https://garts.kr/index.do?menuId=00000670','preservation':'https://www.gyeongju.go.kr/webzine/GJstory/vol150/html/sub1-1.html',
 'repurpose':'https://www.gyeongju.go.kr/webzine/GJstory/vol158/html/post/2813.html','cityPhoto':'https://gyeongju.go.kr/tour/page.do?mnu_uid=4237',
 'cityPlaza':'https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=79&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=255856',
 'aerial':'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer',
 'tourismUpdate':'https://access.visitkorea.or.kr/ms/detail.do?cotId=3a76aca4-7645-4ed0-8977-9545c1cd01b7'}}
a.out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
