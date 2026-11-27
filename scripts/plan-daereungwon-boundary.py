"""Select the western photographic stone wall corridor from the existing OSM snapshot."""
import hashlib,sys,xml.etree.ElementTree as X,json,math
from pathlib import Path
src,out=map(Path,sys.argv[1:])
r=X.parse(src).getroot(); nodes={x.attrib['id']:x.attrib for x in r.findall('node')}
way=next(w for w in r.findall('way') if w.attrib['id']=='42435919')
refs=[n.attrib['ref'] for n in way.findall('nd')][8:12]
def project(n):
    lat,lon=float(n['lat']),float(n['lon'])
    return [(lon-129.211)*111320*math.cos(math.radians(35.832)),(lat-35.832)*111132]
obj=dict(osmWay=42435919,sourceHash=hashlib.sha256(src.read_bytes()).hexdigest(),refIDs=refs,shapes=[project(nodes[i]) for i in refs],mapSource='https://www.openstreetmap.org/way/42435919',photoSource='https://xn--wk0bx2gp2g1p7a.kr/article/view.nm?article_id=385&bbsId=6',tourismSource='https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=349&mnu_uid=4715',scope='Roadside western section only. Approximate widths and heights; no survey.',wallHalfWidthMaxM=.41,geomSetbackM=1.35,uncertainTrimEndsM=12,baselineStationMetres=.90,baselineSafetyM=.31)
out.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
