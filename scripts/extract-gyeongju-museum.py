"""Extract four named national museum polygons from a bounded public OSM Map API response."""
import json,math,sys,hashlib,xml.etree.ElementTree as ET
from pathlib import Path

p,dest=map(Path,sys.argv[1:3])
root=ET.parse(p).getroot()
mx=111320*math.cos(math.radians(35.832)); my=111132
pts={n.get('id'):((float(n.get('lon'))-129.211)*mx,(float(n.get('lat'))-35.832)*my) for n in root.findall('node')}
ways={int(w.get('id')):w for w in root.findall('way')}
source='https://gyeongju.museum.go.kr/kor/html/sub01/010401.html'
defaults=[
 (477216516,'Historic','신라역사관','02',(1,0)),
 (477216519,'Special','특별전시관','04',(-1,0)),
 (477216515,'Art','신라미술관','05',(0,1)),
 (477216518,'Wolji','월지관','07',(1,0)),
]
halls=[]
for id,node,name,img,(fx,fy) in defaults:
    w=ways[id]; tags={t.get('k'):t.get('v') for t in w.findall('tag')}
    assert tags['name']==name
    ns=[a.get('ref') for a in w.findall('nd')]
    ring=[pts[x] for x in ns]
    assert ring[0]==ring[-1]
    # Across follows a measured external edge most perpendicular to the indicated frontage.
    def edge(a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
        return (L*(1-abs((dx*fx+dy*fy)/L))**3,dx/L,dy/L)
    _,ax,ay=max(edge(a,b) for a,b in zip(ring,ring[1:]) if a!=b)
    if ay*fx-ax*fy<0:ax,ay=-ax,-ay
    nx,ny=-ay,ax
    xs=[x*ax+y*ay for x,y in ring];ys=[x*nx+y*ny for x,y in ring]
    a=(min(xs)+max(xs))/2;b=(min(ys)+max(ys))/2
    ctr=[a*ax+b*nx,a*ay+b*ny]
    halls.append(dict(osm=id,osmVersion=int(w.get('version')),node='Museum_'+node,name=name,
       photo='https://gyeongju.museum.go.kr/kor/img/sub01/sub_010401_img'+img+'.jpg',
       center=[round(x,4) for x in ctr],axes=[round(ax,8),round(ay,8)],width=round(max(xs)-min(xs),3),depth=round(max(ys)-min(ys),3),
       footprint=[[round(x,3),round(y,3)] for x,y in ring]))
result={'sources':{'museum':source,'photoAerial':'https://gyeongju.museum.go.kr/kor/img/sub01/sub_010401_img01_03.jpg',
 'osm':'https://www.openstreetmap.org/copyright','bounds':[129.2244,35.824,129.232,35.831],
 'osmResponseSha256':hashlib.sha256(p.read_bytes()).hexdigest()},'halls':halls,'scope':'Mapped exterior layout, representative facade and heights, no photo redistribution or interiors.'}
dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
