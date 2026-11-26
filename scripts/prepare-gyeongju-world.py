"""Build a small ODbL park geometry extract from the already pinned Geofabrik PBF.
Run with Python plus osmium and shapely. World projection matches road-detail.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import osmium
from shapely.geometry import LineString, Point, Polygon

PARK = 132713406
BBOX = (129.2780,35.8328,129.2870,35.8405)
ORIGIN=(129.211,35.832)
MX=111320*math.cos(math.radians(ORIGIN[1]))
MY=111132
TAGS = frozenset((
    'name','name:en','attraction','tourism','building','building:levels','height','highway',
    'area','leisure','amenity','natural','water','waterway','landuse','railway','surface',
    'man_made','barrier','covered','indoor','roller_coaster','entrance','bridge','layer','tunnel','ref','public_transport','route'
))

def project(x,y):
    return [round((x-ORIGIN[0])*MX,3),round((y-ORIGIN[1])*MY,3)]

def tags(t):
    return {k:t[k] for k in sorted(TAGS) if k in t}

class Extract(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.coords={}
        self.ways=[]
        self.points=[]

    def node(self,n):
        lon,lat=n.location.lon,n.location.lat
        if not (BBOX[0]<=lon<=BBOX[2] and BBOX[1]<=lat<=BBOX[3]):
            return
        p=project(lon,lat)
        self.coords[n.id]=p
        if n.tags:
            t=tags(n.tags)
            if t and any(k in t for k in ('amenity','attraction','name','entrance','tourism','leisure')):
                self.points.append({'id':n.id,'tags':t,'point':p})

    def way(self,w):
        points=[]
        for n in w.nodes:
            if n.ref not in self.coords:
                # In this small extract, never claim a polygon is complete when
                # parts fell outside the capture bounds.
                return
            points.append(self.coords[n.ref])
        if len(points)<2:
            return
        t=tags(w.tags)
        if any(k in t for k in ('tourism','building','highway','attraction','leisure','water','waterway','landuse','railway','roller_coaster','man_made','amenity','natural','barrier','route')):
            self.ways.append({'id':w.id,'tags':t,'points':points})

def draken_trace(features):
    """Join the 20 mapped traces; only the departure datum is interpolated."""
    steps={w['id']:w['points'] for w in features if 1238736225<=w['id']<=1238736244}
    platform_way=1238736245
    station=next(w for w in features if w['id']==platform_way)['points']
    if len(steps)!=20:
        raise ValueError('Incomplete Draken trace in current PBF extract')
    first=1238736237
    approach=steps[first]
    # This original OSM vertex has one subsequent waypoint on the platform straight.
    start=project(129.2830887,35.8380664)
    departure_index=approach.index(start)
    tail=approach[:departure_index+1]
    cycle=approach[departure_index:]
    order=[first]
    while len(order)<len(steps):
        edge=cycle[-1]
        candidates=[i for i,p in steps.items() if i not in order and edge in (p[0],p[-1])]
        if len(candidates)!=1:
            raise ValueError(f'Ambiguous Draken waypoint {edge}: {candidates}')
        way,=candidates
        points=steps[way]
        cycle.extend(points[1:] if points[0]==edge else points[-2::-1])
        order.append(way)
    if tail[0]!=cycle[-1]:
        raise ValueError('Draken trace fails to close at the station split')
    cycle.extend(tail[1:])
    if cycle[0]!=cycle[-1] or len({tuple(p) for p in cycle[:-1]})!=len(cycle)-1:
        raise ValueError('Draken cycle must visit each waypoint once')
    a,b=cycle[:2]
    mid=[round((a[k]+b[k])/2,3) for k in range(2)]
    cycle=[mid]+cycle[1:-1]+[a,mid]
    metres=[0]
    for a,b in zip(cycle,cycle[1:]):
        metres.append(metres[-1]+math.dist(a,b))
    park_platform=Polygon(station)
    direction=math.degrees(math.atan2(cycle[1][0]-mid[0],cycle[1][1]-mid[1]))%360
    return {
        'geometry':'OSM horizontal centerline only; no civil engineering elevations, offsets, or vehicle limits',
        'sourceUrl':f'https://www.openstreetmap.org/way/{platform_way}',
        'wayIds':order,'platformWayId':platform_way,'platform':list(map(list,park_platform.exterior.coords)),
        'platformCenter':[round(park_platform.centroid.x,3),round(park_platform.centroid.y,3)],
        'startHeadingDegrees':round(direction,3),
        'points':cycle,'fraction':[round(d/metres[-1],7) for d in metres],
        'horizontalLengthMeters':round(metres[-1],3)
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pbf',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--trace',type=Path,help='Also write the ordered Draken plan trace JSON')
    a=p.parse_args()
    with a.pbf.open('rb') as source:
        sha=hashlib.file_digest(source,'sha256').hexdigest()
    h=Extract()
    h.apply_file(str(a.pbf),idx='none')
    boundary = next(w for w in h.ways if w['id']==PARK)
    park=Polygon(boundary['points']).buffer(0)
    extent=park.buffer(18)
    features=[]
    for w in h.ways:
        pts=w['points']; closed=len(pts)>3 and pts[0]==pts[-1]
        g=Polygon(pts).buffer(0) if closed and 'highway' not in w['tags'] and 'railway' not in w['tags'] else LineString(pts)
        if (not g.is_empty and (park.covers(g.representative_point()) or
            (extent.intersects(g) and w['tags'].get('amenity')=='parking'))) or w['id']==PARK:
            features.append(w)
    points=[n for n in h.points if extent.covers(Point(n['point']))]
    output={
        'source':{'attribution':'© OpenStreetMap contributors','license':'ODbL-1.0',
                  'url':'https://download.geofabrik.de/asia/south-korea.html','replicationSequence':4503,
                  'pbfSha256':sha,'parkBoundaryWay':PARK},
        'origin':ORIGIN,'features':sorted(features,key=lambda w:w['id']),'points':sorted(points,key=lambda n:n['id']),
        'anchors':{
            'entrance':{'point':project(129.28368035,35.8359617),'groundTagSources':[9295696748,9295696749],
                        'evidence':'midpoint of mapped ticket/checkpoint nodes, not surveyed facade midpoint'},
            'draken':{'point':project(129.283092,35.838056),'evidence':'public coaster approximate pin; not surveyed platform endpoint',
                      'url':'https://coasterpedia.net/wiki/Draken_(Gyeongju_World)'}
        },
        'references':[
            {'url':'https://www.gjw.co.kr/images/contents/guidemap.pdf','scope':'2026 edition GJW 2611, public attractions and parking orientation'},
            {'url':'https://www.gjw.co.kr/Contents/eng_contents.php?cmsNo=ENGN100%2Fview%2F14','scope':'park operator on Draken appearance, color imagery and two drops'},
            {'url':'https://commons.wikimedia.org/wiki/File:Entrance_of_Gyeongju_World_and_Draken.jpg','scope':'firsthand 2018 entrance-and-coaster view, by Christophe95'},
            {'url':'https://commons.wikimedia.org/wiki/File:Gyeongju_World_entrance.jpg','scope':'firsthand 2018 entrance reverse view, by Christophe95'},
            {'url':'https://commons.wikimedia.org/wiki/File:Draken_(Gyeongju_World).jpg','scope':'firsthand 2018 elevated photo from wheel, by Christophe95'},
            {'url':'https://www.gjw.co.kr/Board/boardFile.php?key=5101&mode=download','scope':'operator group-visit manual; public facade imagery of park facilities'}
        ]
    }
    a.output.write_text(json.dumps(output,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
    if a.trace:
        a.trace.write_text(json.dumps(draken_trace(features),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(f'{len(features)} mapped ways, {len(points)} public point anchors')

if __name__=='__main__':
    main()
