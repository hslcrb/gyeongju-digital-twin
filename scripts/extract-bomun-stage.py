"""Prepare Bomun stage orthophoto traces and OSM control/paths; no original imagery redistributed."""
import json,math,sys,xml.etree.ElementTree as E,hashlib
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point,box
S=256*2**18; ox=225206;oy=103073;F=111320*math.cos(math.radians(35.832))
def m(lo,la):return [round((lo-129.211)*F,6),round((la-35.832)*111132,6)]
def xy(x,y):
 a=(ox*256+x)/S;b=(oy*256+y)/S
 return m(a*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*b)))))
main,terrain,out=[Path(i) for i in sys.argv[1:]]
a=E.parse(main).getroot()
N={n.get('id'):m(float(n.get('lon')),float(n.get('lat'))) for n in a.findall('node')}
def way(i):
 z=a.find(f"./way[@id='{i}']"); return [N[h.get('ref')] for h in z.findall('nd') if h.get('ref') in N]
# XY shoreline structure is traced as separate decks, roof and ring plaza.
traces={
  'roofRear':[(83,334),(101,337),(117,345),(134,352),(150,362),(167,371),(183,382),(197,394),(214,415)],
  'roofFront':[(67,361),(82,371),(99,377),(115,386),(132,393),(148,404),(164,415),(181,425),(193,442)],
  'stageDeck':[(58,405),(107,377),(173,409),(208,446),(198,470),(181,473),(163,478),(64,421)],
  'fullPlatform':[(43,377),(61,355),(69,327),(89,327),(101,337),(123,341),(149,354),(175,365),(199,383),(219,407),(218,428),(216,454),(207,465),(195,468),(188,468),(170,479),(63,421)],
  'plaza':[(45,304),(71,306),(94,310),(121,313),(161,319),(196,323),(228,329),(245,341),(247,353),(252,380),(248,394),(234,414),(219,429),(217,405),(195,383),(176,366),(147,349),(108,337),(85,325),(67,329),(51,347),(42,337)],
  'promenade':[(37,358),(51,369),(59,386),(63,404),(63,421),(55,416),(54,402),(48,388),(35,372),(24,367)],
  'stairsSides':[(66,374),(67,364),(80,332),(104,335),(117,344),(134,352),(150,362),(167,371),(183,382),(197,394),(214,412),(219,426),(207,447),(196,450),(184,436),(164,427),(148,416),(132,405),(114,397),(96,388),(79,382)],
}
R={k:[xy(*p) for p in q] for k,q in traces.items()}
for k in ('stageDeck','fullPlatform','plaza','promenade','stairsSides'): assert Polygon(R[k]).is_valid,(k,Polygon(R[k]))
B={'PlazaRings':xy(214,366),'SouthRoundEnd':xy(201.4,455.6),'pylon':xy(57,368),'pin':N['4166641691'],'stageTarget':xy(143,407)}
C=box(5634,2014,5762,2128)
paths={}
for i in (441854114,1556789223):
 q=LineString(way(i)).intersection(C)
 paths[str(i)]=[list(seg.coords) for seg in getattr(q,'geoms',[q]) if seg.geom_type=='LineString' and seg.length>1]
assert all(paths.values())
raw=json.loads(terrain.read_text())
wa=next(v for k,v in raw.items() if k.startswith('수역'))
d=dict(asset='bomun-stage-exterior',officialAddress='경주시 신평동 485-1',siteNode=4166641691,lakeWay=28419792,
 routes=paths, rings=R, points=B, imagePixels=traces, imageryTileOrigin=[ox,oy], imageryZ=18, referencePointOSM=B['pin'],
 publishedProjectWaterPlaneM=wa['v'][0][-1], extentsM=[5636,2011,5756,2125],
 requiresTerrainOrWaterClip=False, osmSHA256=hashlib.sha256(main.read_bytes()).hexdigest(),
 attribution='© OpenStreetMap contributors (ODbL). Geo outlines interpreted against Esri World Imagery; no photos included.',
 notes='OSM pin is a wayfinding point east of canopy; center is imagery rooftop/stairs, not the OSM pin. Existing water not modified. Architectural elevations/fixture sizes inferred from exterior material only.')
out.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
print(B,[(k,round(Polygon(R[k]).area,1),Polygon(R[k]).bounds) for k in ('stageDeck','fullPlatform','plaza','promenade','stairsSides')])
