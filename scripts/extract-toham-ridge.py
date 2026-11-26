"""Ortho-read separated crowns inside the documented woody/shrub section; no local road edits."""
import json,sys,math
from pathlib import Path
from xml.etree import ElementTree as ET
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
R,O=map(Path,sys.argv[1:3]);F=111320*math.cos(math.radians(35.832))
def xy(lon,lat):return [(lon-129.211)*F,(lat-35.832)*111132]
def ortho(px,py):
 n=2**26;u=(225271*256+px)/n;v=(103162*256+py)/n
 return xy(u*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*v)))))
T=ET.parse(R);N={n.get('id'):xy(float(n.get('lon')),float(n.get('lat'))) for n in T.findall('node')}
ids={'1381067534','1381067535','1381067547'};paths=[]
V=ortho(130,280)+ortho(385,75);window=box(*V)
for e in T.findall('way'):
 if e.get('id') not in ids:continue
 a=LineString([N[z.get('ref')] for z in e.findall('nd')]).intersection(window)
 for l in getattr(a,'geoms',[a]):
  if l.geom_type=='LineString' and l.length:paths.append({'id':int(e.get('id')),'coords':list(l.coords),'buffer':2.15})
A=Polygon([ortho(*q) for q in [(204,164),(217,151),(233,147),(245,144),(256,142),(268,144),(279,150),(289,158),(295,170),(296,189),(294,201),(281,200),(267,196),(254,189),(230,187),(215,180),(201,174)]])
G=unary_union([LineString(r['coords']).buffer(r['buffer']) for r in paths])
plant=A.difference(G).buffer(-.18)
assert plant.geom_type=='Polygon' and 580<plant.area<1900,(plant.geom_type,plant.area)
spots=[
 (226,147,0,.91),(236,148,0,.85),(246,144,2,1.10),(255,142,1,1.0),(265,142,1,.94),(273,148,0,.89),(282,151,1,.94),
 (222,154,1,1.19),(235,155,1,.89),(245,152,0,1.13),(252,153,2,1.02),(259,155,1,1.0),(270,154,1,1.0),(285,157,0,.93),(291,161,1,1.0),
 (211,161,1,1.23),(224,163,2,1.01),(235,163,2,1.08),(247,161,1,1.0),(253,164,1,.91),(263,164,1,1.08),(275,162,1,.98),(283,165,1,1.06),(293,168,0,.91),
 (206,168,0,.91),(214,171,1,.93),(227,171,1,1.05),(235,173,2,1.14),(247,170,0,.85),(257,171,1,.93),(263,173,0,.88),(273,171,1,1.02),(283,173,2,1.02),(291,175,0,.97),
 (205,177,0,.83),(223,179,0,.89),(234,180,1,.87),(243,183,0,.90),(256,180,1,1.00),(263,180,0,.88),(273,178,1,.99),(281,180,1,.97),(290,183,1,1.00),
 (274,186,1,1.10),(282,188,0,1.14),(294,190,0,.98),(289,197,1,1.19),(278,195,0,.98),(269,193,1,.89),
]
plants=[]
for x,y,k,s in spots:
 u,v=ortho(x,y);p=Point(u,v)
 if not plant.buffer(-.28).covers(p):continue
 plants.append(dict(xy=[u,v],pixel=[x,y],archetype=k,scale=s))
J=dict(patch={'outer':list(plant.exterior.coords)[:-1],'holes':[list(cap.coords)[:-1] for cap in plant.interiors]},area=plant.area,referenceCoordinate=ortho(253,167),
    detailCoordinate=ortho(248,158),orthoAnchor={'level':18,'x':225271,'y':103162},sourcePaths=paths,plants=plants)
O.write_text(json.dumps(J,ensure_ascii=False,indent=2)+'\n')
print('shape',plant.bounds,'area',plant.area,'spots',len(plants),'access lines',len(paths),'center',J['referenceCoordinate'])
