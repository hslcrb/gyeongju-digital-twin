"""Pin the mapped scenic footbridge polyline and its authoring datum."""
import gzip,hashlib,json,math,sys,xml.etree.ElementTree as E
from pathlib import Path
xml,base,out=map(Path,sys.argv[1:4]);src=json.load(gzip.open(base,'rt')); G=src['grid'];H=G['heights']
world=E.parse(xml).getroot()
nodes={n.get('id'):n for n in world.findall('node')}
w=next(n for n in world.findall('way') if n.get('id')=='441854112')
assert any(p.get('k')=='bridge' and p.get('v')=='yes' for p in w.findall('tag'))
m=111320*math.cos(math.radians(35.832))
def xy(node):
 return ((float(node.get('lon'))-129.211)*m,(float(node.get('lat'))-35.832)*111132)
def h(x,y):
 u=(x-G['x'])/G['step'];v=(y-G['y'])/G['step'];i,j=int(u),int(v);a,b=u-i,v-j
 p,q,r,s=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
 return 2*(p+(q-p)*a+(s-q)*b if a>=b else p+(s-r)*a+(r-p)*b)
data=[nodes[p.get('ref')] for p in w.findall('nd')]
points=[xy(n) for n in data]
length=sum(math.dist(a,b) for a,b in zip(points,points[1:]))
deck=[*map(lambda p:[round(p[0],4),round(p[1],4),round(h(*p),4)],points)]
# Visual concrete crop traced against the publicly viewable orthophoto.
# Reference pixels are at 2x zoom, not imagery packaged in the repository.
trace=[(2,432),(88,389),(138,344),(181,311),(231,257),(274,204),(325,156),(401,102),(506,40),
       (510,407),(507,482),(503,560),(424,549),(375,547),(321,560),(257,590),(200,624),(123,660),(51,686),(0,639)]
def from_tile(p):
  px,py=p;x=(225200+px/512)/(2**18);y=(103074+py/512)/(2**18)
  lon=x*360-180;lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*y))))
  return [(lon-129.211)*m,(lat-35.832)*111132]
concrete=[from_tile(p) for p in trace]
loX=math.floor(min(x for x,_ in concrete)/8)*8-8;loY=math.floor(min(y for _,y in concrete)/8)*8-8
hiX=math.ceil(max(x for x,_ in concrete)/8)*8+8;hiY=math.ceil(max(y for _,y in concrete)/8)*8+8
grid=[[round(h(x,y),4) for x in range(loX,hiX+1,8)] for y in range(loY,hiY+1,8)]
ref={
 'bridgeWay':441854112,'parkNode':4166641890,'lakeWay':28419792,'surfaceCoordinateScaleKm':.001,
 'bridgePathENH':deck,'modelSpanLengthFromOSMM':round(length,6),'projectTerrainElevationsNotSurvey':True,
 'bridgeSignedShape':'Single white steel moon arch, gently curved foot deck, blue/white metal and tinted guard rail, oblique cable hangers; exterior only.',
 'approxDeckWidthM':4.1,'archRiseM':18.4,'approxArchSpanFraction':[.18,.83],
 'publicVisibleConcreteEN':[[round(x,4),round(y,4)] for x,y in concrete],
 'concreteReferenceTileZXY':[18,225200,103074], 'concreteRegionalHeightGrid':{'origin':[loX,loY],'step':8,'values':grid},
 'wgs84':[list(map(float,(n.get('lat'),n.get('lon')))) for n in data],
 'osmSourceSha256':hashlib.sha256(xml.read_bytes()).hexdigest(),
 'regionalSourceSha256':hashlib.sha256(base.read_bytes()).hexdigest(),
 'attribution':'© OpenStreetMap contributors, ODbL 1.0; exterior photo and interpretation: Gyeongju City tourism',
}
out.write_text(json.dumps(ref,ensure_ascii=False,indent=2)+'\n')
print('length',length,'way',w.get('id'))
