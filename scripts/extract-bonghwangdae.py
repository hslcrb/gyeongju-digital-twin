"""Extract only publicly mapped Bonghwangdae features, excluding all unrelated OSM objects."""
import hashlib,json,math,sys,xml.etree.ElementTree as et
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
src,old,out=map(Path,sys.argv[1:])
mult=111320*math.cos(math.radians(35.832))
def xy(lo,la):return [round((lo-129.211)*mult,6),round((la-35.832)*111132,6)]
def image_xy(px,py):
 s=256*2**18; x=(225159*256+px)/s; y=(103081*256+py)/s
 return xy(x*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y)))))
osm=et.parse(src).getroot()
ns={n.get('id'):xy(float(n.get('lon')),float(n.get('lat'))) for n in osm.findall('node')}
ways={}
for w in osm.findall('way'):
 i=int(w.get('id'))
 if i in (382249600,42435533,76822319,76822321,76822322,76824329):
  p=[ns[n.get('ref')] for n in w.findall('nd')]
  ways[i]={'xy':p,'version':int(w.get('version')),'timestamp':w.get('timestamp')}
M=Polygon(ways[382249600]['xy']); P=Polygon(ways[42435533]['xy']); Q=Polygon(ways[76822319]['xy'])
assert all(q.is_valid for q in (M,P,Q))
assert P.covers(M)
D=json.loads(old.read_text())
assert not M.intersects(Polygon(D['parkFootprintXYM']))
assert all(x['osmWay']!=382249600 for x in D['mounds'])
# Actual project 2x vertical exaggeration applies to ground datum only. Heritage scale is 1:1.
# Four visually distinct major canopy positions are approximate image reads, NOT surveyed stems.
# Clamp to mound footprint and confirm control pixel registration visually with the city photos.
trees=[{'xy': image_xy(*pix), 'orthoPixel':pix,'heightVisualM':h,'spreadVisualM':r,'yaw':yaw,'seed':seed} for pix,h,r,yaw,seed in [
 ([302,457],11.7,8.2,1.8,30),([350,437],13.4,10.4,.1,83),([388,498],11,9.2,2.3,92),([302,549],12.4,9.5,.72,47)]]
assert all(M.covers(Polygon([t['xy'],[t['xy'][0]+.05,t['xy'][1]], [t['xy'][0],t['xy'][1]+.05]])) for t in trees)
clip=box(-86,970,58,1080)
rays={}
for i in [76822321,76822322,76824329]:
 ls=LineString(ways[i]['xy']).intersection(clip)
 rays[i]=[list(q) for q in ls.coords]
# Aerial path running along the east and north side has no separately mapped way; it is a reference trace not an OSM geometry.
imageTrail=[image_xy(*p) for p in [(365,400),(384,406),(408,419),(424,435),(436,462),(443,490),(443,511),(437,536),(429,554),(416,568),(400,579),(380,589)]]
c=list(M.centroid.coords)[0]
assert abs(c[0]+32.6)<2 and abs(c[1]-1031)<2
d={'id':'bonghwangdae-exterior','officialH':22,'academicH':21.1,'officialDiameterM':82,'academicEastWestDiameterM':83.9,'moundWay':382249600,'parkWay':42435533,'plazaWay':76822319,'ways':ways,'routes':rays,'orthoNorthEastTrail':imageTrail,'trees':trees,'moundBoundsM':list(M.bounds),'center':c,'tombAreaM2':round(M.area,4),'distanceFromDaereungwonM':M.distance(Polygon(D['parkFootprintXYM'])),'rootsApproximation':'Canopy-centre interpretations from imagery, not verified trunk position, species or number. Current daytime illustrative tree foliage.','rawSourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'license':'ODbL 1.0 (OSM features); see docs for data sources.'}
out.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
print(M.bounds,M.area,d['distanceFromDaereungwonM'],c,trees)
