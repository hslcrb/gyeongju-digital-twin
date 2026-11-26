"""Extract public Songdaemal anchor and nearby land edge; hand trace airborne outlines."""
from argparse import ArgumentParser
from pathlib import Path
import math,json,hashlib,xml.etree.ElementTree as E
p=ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
raw=a.osm.read_bytes();r=E.fromstring(raw)
N={n.get('id'):[float(n.get(k)) for k in ('lon','lat')] for n in r.findall('node')}
C=N['13729267611'];B=next(w for w in r.findall('way') if w.get('id')=='576409430')
def ll(px,py):
 return [round((225378+3*px/640)*360/(2**18)-180,9),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*(103112+3*py/640)/(2**18))))),9)]
coast=[N[n.get('ref')] for n in B.findall('nd')]
patches=[
 ('dry-cliff-shelf',[(245,364),(270,371),(287,384),(305,391),(318,414),(306,424),(285,418),(270,411),(257,398),(242,378)],3.0),
 ('near-low-reactive-rock',[(280,427),(302,429),(317,441),(325,454),(307,454),(296,447),(282,438)],1.35),
 ('rocky-tip-lower-steps',[(318,443),(329,448),(341,461),(353,469),(363,480),(354,493),(333,495),(313,484),(310,470)],1.02),
 ('shoreward-jointed-rock',[(351,448),(363,446),(376,460),(373,472),(362,474),(351,469),(345,458)],.82)]
D={'name':'송대말등대','anchorLonLat':C,'newLighthouseNode':13729267611,'sourceSha256':hashlib.sha256(raw).hexdigest(),'sourceBBox':[129.5098,35.8054,129.5149,35.8096],
 'newTowerVisualTraceLonLat':ll(278,293),'oldCylinderApproxLonLat':ll(269.7,370.8),
 'heritageRoofApproxLonLat':[ll(*p) for p in [(261,272),(286,272),(288,323),(261,323),(261,272)]],
 'rockTraces':[{'id':id,'outlineLonLat':[ll(*p) for p in ps+[ps[0]]],'reliefModelM':h} for id,ps,h in patches],
 'nearOsmCoastWay':576409430,'nearOsmCoastLonLat':[p for p in coast if 129.5106<=p[0]<=129.5126 and 35.8062<=p[1]<=35.8081],
 'attribution':'© OpenStreetMap contributors (ODbL 1.0); local roof, old tower and rock footprints approx from public visual reference',
 'refs':{'city':'https://www.gyeongju.go.kr/tour/page.do?area_uid=165&cmd=2&code_uid=1016&mnu_uid=4718&pageNo=2',
   'cityTwoTowers':'https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4862',
   'marine':'https://www.ilovesea.or.kr/culture/culturemap/detail.do?ca01code=160417200049',
   'recentExterior':'https://www.gjnews.com/news/view.php?idx=83586','aerial':'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'}}
a.out.write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
