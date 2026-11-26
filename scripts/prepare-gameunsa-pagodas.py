"""Extract public OpenStreetMap placement and a GLO-30 elevation sub-grid."""
import gzip,hashlib,json,math,sys,xml.etree.ElementTree as E
from pathlib import Path
from PIL import Image
xml,height,regional,out=map(Path,sys.argv[1:5])
t=E.parse(xml).getroot()
mapnodes={int(n.get('id')):n for n in t.findall('node')}
site=next(w for w in t.findall('way') if w.get('id')=='137066472')
r=gzip.open(regional,'rt')
d=json.load(r)['grid'];g=d['heights']
glo=Image.open(height)
lon0,lat0=129.211,35.832
px=111320*math.cos(math.radians(lat0));py=111132
ext=(23940,-9390,24075,-9255);step=3
def en(node):
    return [(float(node.get('lon'))-lon0)*px,(float(node.get('lat'))-lat0)*py]
def sample(x,y):
    # GLO-30 tiles expose a pixel-is-area origin; sample at pixel centers.
    lon=x/px+lon0;lat=y/py+lat0
    u=(lon-129)*3600-.5;v=(36-lat)*3600-.5
    x0=int(u);y0=int(v);a=u-x0;b=v-y0
    assert 0<=x0<3599 and 0<=y0<3599
    p,q,r,s=[glo.getpixel((i,j)) for i,j in ((x0,y0),(x0+1,y0),(x0,y0+1),(x0+1,y0+1))]
    return 2*((1-a)*(1-b)*p+a*(1-b)*q+(1-a)*b*r+a*b*s)
def old(x,y):
    u=(x-d['x'])/d['step'];v=(y-d['y'])/d['step'];i,j=int(u),int(v);a=u-i;b=v-j
    p,q,r,s=g[j][i],g[j][i+1],g[j+1][i],g[j+1][i+1]
    return 2*(p+(q-p)*a+(s-q)*b if a>=b else p+(s-r)*a+(r-p)*b)
def fade(x):
    z=max(0,min(1,x));return z*z*(3-2*z)
def surface(x,y):
    a,b,c,e=ext
    t=fade(min(x-a,c-x,y-b,e-y)/30)
    return old(x,y)+(sample(x,y)-old(x,y))*t
maps=[]
for n,key in [(6218931187,'east'),(7396521298,'west')]:
    x,y=en(mapnodes[n]);maps.append(dict(key=key,osmNode=n,center=[round(x,4),round(y,4)],base=round(surface(x,y),4)))
edges=[]
for way in t.findall('way'):
    if way.get('id') not in ('1002201982','1002201983','1002201984','1002201985'):continue
    ps=[en(mapnodes[int(n.get('ref'))]) for n in way.findall('nd')]
    edges.append({'id':int(way.get('id')),'centerline':[[round(z,3) for z in q] for q in ps]})
def joined_site(x,y):
    z=surface(x,y)
    for t in maps:
        radius=math.hypot(x-t['center'][0],y-t['center'][1])
        mix=1.-fade((radius-7.0)/5.)
        z+=(t['base']-z)*mix
    return z
records=[[round(joined_site(x,y),4) for x in range(ext[0],ext[2]+1,step)] for y in range(ext[1],ext[3]+1,step)]
result={'siteWay':137066472,'osmBoundsEN':[list(map(lambda w:round(w,3),en(mapnodes[int(n.get('ref'))]))) for n in site.findall('nd')],
        'plateauExtentEN':ext,'extentStepM':step,'terrainVisualM':records,'sourceTile':'Copernicus DEM GLO-30 N35E129', 
        'odbl':'© OpenStreetMap contributors, ODbL 1.0','surveyReferenceWestHeightM':13.4,
        'osmResponseSha256':hashlib.sha256(xml.read_bytes()).hexdigest(),
        'demTileSha256':hashlib.sha256(height.read_bytes()).hexdigest(),
        'pagodas':maps,'visibleFootways':edges,
        'limits':'30 m DSM surface with a 3 m render tessellation and 30 m feather. Local plinth seat has a 7–12 m visual bevel, not as-built topography. Public footprint centres, no archaeology, stone count or elevations are measured in this model.'}
out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
print(maps)
