"""World coordinates for a bounded land-only visible surface of Yongoreum Plaza."""
import math,sys,json,hashlib,xml.etree.ElementTree as E
from pathlib import Path
from shapely.geometry import Polygon,LineString,box,Point
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
S,O=map(Path,sys.argv[1:3]);r=E.parse(S).getroot();F=111320*math.cos(math.radians(35.832))
def xy(lon,la):return [(lon-129.211)*F,(la-35.832)*111132]
def p(x,y):
 x=(225373*256+x)/(256*2**18);y=(103115*256+y)/(256*2**18)
 return xy(x*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y)))))
def poly(a):return Polygon([p(*q) for q in a])
N={k.get('id'):xy(float(k.get('lon')),float(k.get('lat')))for k in r.findall('node')}
def points(w):return [N[k.get('ref')] for k in w.findall('nd')]
def way(i):return points(r.find(f'way[@id="{i}"]'))
def parts(x):return [q for q in getattr(x,'geoms',[x]) if q.geom_type=='Polygon' and q.area>1]
def packed(q):
 q=orient(q,1);return dict(outer=list(q.exterior.coords),holes=[list(s.coords) for s in q.interiors])
coast=LineString(way(576373406));scope=poly([(420,548),(443,526),(503,525),(525,535),(519,570),(506,603),(482,644),(452,682),(421,716),(390,721),(379,714),(392,676),(400,637),(400,589)])
track=[];breakwaters=[];buildings=[];lineIds=[]
for w in r.findall('way'):
 t={n.get('k'):n.get('v') for n in w.findall('tag')};i=int(w.get('id'));q=points(w)
 if len(q)<2:continue
 L=LineString(q)
 if L.distance(scope)>65:continue
 if 'highway' in t:
   track.append(L.buffer(3.0 if t['highway'] in ('cycleway','footway','path') else 5.7));lineIds.append(i)
 if t.get('man_made') in ('breakwater','pier') and len(q)>3 and q[0]==q[-1]:breakwaters.append(Polygon(q).buffer(5.5))
 if 'building' in t and len(q)>3 and q[0]==q[-1]:buildings.append(Polygon(q).buffer(2.0))
guards=unary_union(track+breakwaters+buildings)
dry=scope.difference(coast.buffer(3.6)).difference(guards.buffer(.32))
# Conservatively land adjacent to a known canal: inner edge x~400–450 is kept outside actual water and retaining wall.
dry=unary_union(parts(dry))
colored=poly([(443,526),(500,518),(508,533),(508,561),(498,586),(483,612),(465,637),(445,661),(423,689),(394,714),(387,717),(394,666),(400,635),(402,586)])
tans=poly([(507,527),(532,528),(526,558),(517,581),(508,608),(487,642),(461,679),(437,710),(401,738),(382,737),(393,713),(422,688),(448,655),(472,625),(493,588),(504,553)])
color=colored.intersection(dry)
path=tans.intersection(dry).difference(color)
# Water-colored pavement is material only, with no water mesh.
# curves represent three continuous changes in paving colour, from the ortho, anchored in the same coordinates.
bands=[
 [(403,565),(422,535),(489,474),(512,480),(507,536),(497,553),(471,567),(451,583),(426,602),(405,617)],
 [(403,615),(428,594),(453,575),(477,561),(499,540),(512,504),(517,525),(510,555),(503,576),(487,599),(459,621),(433,639),(408,658),(395,663)],
 [(395,665),(416,644),(443,627),(469,610),(488,589),(505,565),(515,539),(518,557),(508,582),(490,612),(470,641),(447,671),(418,705),(394,722),(382,727)],
]
bandsets=[poly(q).intersection(color) for q in bands]
for i in range(len(bandsets)-1):bandsets[i]=bandsets[i].difference(unary_union(bandsets[i+1:]))
color_left=color.difference(unary_union(bandsets))
# The dark rail line on the land side of the documented canal; selected stretch only.
rail=LineString([p(*q) for q in [(433.5,548),(423.5,563),(412,581),(409,590),(407.0,617),(401,645),(397.5,666)]])
assert rail.distance(coast)>17 and rail.distance(guards)>12
data=dict(rail=list(rail.coords),railLengthM=rail.length,asset='gampo-yongoreum-plaza',osmCoast=576373406,pathsExcluded=lineIds,base=[packed(q)for q in parts(color.union(path))],zones={x:[packed(q)for q in parts(y)] for x,y in zip(('chalk','mist','aqua','deep','terracotta'),[bandsets[0],bandsets[1],bandsets[2],color_left,path])},guard=[packed(q)for q in parts(guards.intersection(scope.buffer(70)))],coast=[list(w.coords)for w in getattr(coast.intersection(scope.buffer(110)),'geoms',[coast.intersection(scope.buffer(110))]) if w.geom_type=='LineString'],target=p(456,601),close=p(475,572),sourceSHA256=hashlib.sha256(S.read_bytes()).hexdigest(),ortho=[18,225373,103115],refs=['https://gyeongju.go.kr/tour/page.do?mnu_uid=4701','https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=416&parm_bod_uid=292491&step=258'])
print('scope',scope.area,'dry',dry.area,'plaza',color.area,'tan',path.area,'guard minimum',color.union(path).distance(guards),'coast minimum',color.union(path).distance(coast),[(k,sum(Polygon(x['outer'],x['holes']).area for x in v))for k,v in data['zones'].items()])
O.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
