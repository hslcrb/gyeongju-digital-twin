"""Read only public OSM shoreline and exposed-rock outlines."""
import xml.etree.ElementTree as ET,math,json,sys
from pathlib import Path
src,dest=map(Path,sys.argv[1:])
r=ET.parse(src);ps={n.get('id'):(float(n.get('lat')),float(n.get('lon'))) for n in r.findall('node')}
k=111320*math.cos(math.radians(35.832));lat0,lon0=35.6860244,129.4743453
def xy(p):return [(p[1]-lon0)*k,(p[0]-lat0)*111132]
def W(id):
 w=next(x for x in r.findall('way') if x.get('id')==str(id));return [xy(ps[x.get('ref')]) for x in w.findall('nd')]
coast=[p for p in W(1322778692) if -330<p[0]<240 and -300<p[1]<275]
manifest={
 'source':'© OpenStreetMap contributors (ODbL)',
 'viewpointAnchorWgs84':[lat0,lon0],
 'projectOriginEN':[(lon0-129.211)*k,(lat0-35.832)*111132],
 'scientificStationEC2Wgs84':[35+41/60+9.92/3600,129+28/60+31.09/3600],
 'mappedExposedCoreWay':1210815300,'coreXY':W(1210815300),
 'mappedNorthContextWay':1210831785,'northXY':W(1210831785),
 'mainCoastWay':1322778692,'coastXY':coast,
 'modeledFanPivot':[51,-7.7,1.0],
}
dest.write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print(manifest['projectOriginEN'],manifest['scientificStationEC2Wgs84'],len(coast))
