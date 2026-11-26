"""Take four selected toll-roof polygons from archived public OSM map extracts."""
import argparse,hashlib,math,json
from pathlib import Path
import xml.etree.ElementTree as ET

cases={
'toll':('경주',244635138,-61,[129.1904247,35.8101234], True),
'seo-toll':('서경주',915302454,4.4,[129.0833122,35.8406504], False),
'dong-toll':('동경주',862107433,50.4,[129.4353895,35.7782524], False),
'nam-toll':('남경주',1531903380,-2.6,[129.3141469,35.7389382], False),
}
OX,OY=129.211,35.832
S=111320*math.cos(math.radians(OY))
def tags(n):return {k.get('k'):k.get('v') for k in n.findall('tag')}
p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
rows=[]
for id,(label,way,angle,coord,photo) in cases.items():
    raw=(a.input/(id+'.osm')).read_bytes(); tree=ET.fromstring(raw)
    allowed={'building','barrier','layer','area','name'}
    nodes={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in tree.findall('node')}
    poly=next(w for w in tree.findall('way') if int(w.get('id'))==way)
    roof=[nodes[n.get('ref')] for n in poly.findall('nd')]
    assert roof[0]==roof[-1]
    near=[]
    for n in tree.findall('node'):
        if tags(n).get('barrier')!='toll_booth':continue
        xy=nodes[n.get('id')]
        if math.hypot((xy[0]-coord[0])*S,(xy[1]-coord[1])*111132)<90:near.append([int(n.get('id')),*xy])
    rows.append({'id':id,'label':label,
        'osmWay':way,'osmWayTags':{k:v for k,v in tags(poly).items() if k in allowed},
        'footprintLonLat':roof,'acrossAngleDeg':angle,'referenceLonLat':coord,
        'osmSnapshotSha256':hashlib.sha256(raw).hexdigest(),'nearbyBoothNodes':near,
        'osmBbox':[round(coord[0]-.003,7),round(coord[1]-.0025,7),round(coord[0]+.003,7),round(coord[1]+.0025,7)],
        'modelEvidence':'2025 KEC exterior photograph + OSM roof footprint' if photo else 'OSM roof footprint; vertical details approximate'})
a.output.write_text(json.dumps({'attribution':'© OpenStreetMap contributors','license':'ODbL-1.0','photo':'https://itskorea.kr/downloadFile.do?fileId=FILE_000000000106189&fileSn=1','gates':rows},ensure_ascii=False,indent=2)+'\n')
