"""Export Gyeongju's ODbL drivable roads and public lamps/crossings from a pinned Geofabrik PBF."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path

import osmium
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep

ORIGIN = [129.211, 35.832]
MX, MY = 111320 * math.cos(math.radians(ORIGIN[1])), 111132
ROAD_CLASSES = {
    'motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary',
    'secondary_link','tertiary','tertiary_link','unclassified','residential','living_street',
    'service','pedestrian','road','track','cycleway','footway','steps','path',
}
WAY_TAGS = {
    'highway', 'surface','lanes','lanes:forward','lanes:backward','lanes:both_ways','width',
    'lit','oneway','bridge','tunnel','layer','junction','crossing','crossing:markings','access',
    'sidewalk','ref',
}
NODE_TAGS = {'highway','crossing','crossing:markings','lit','height'}

def project(lon, lat):
    return round((lon-ORIGIN[0])*MX, 3), round((lat-ORIGIN[1])*MY, 3)

def selected(tags, allowed):
    return {k:tags[k] for k in sorted(set(tags) & allowed)}

def lines(g):
    if g.geom_type == 'LineString':
        if not g.is_empty and g.length > .06:
            yield [[round(x,3),round(y,3)] for x,y in g.coords]
    else:
        for child in getattr(g, 'geoms', ()):
            yield from lines(child)

class Extract(osmium.SimpleHandler):
    def __init__(self, boundary):
        super().__init__()
        self.region = boundary
        self.clip = prep(boundary)
        self.box = boundary.buffer(300).bounds
        self.coords = {}
        self.ways = []
        self.points = []

    def node(self, node):
        x, y = project(node.location.lon, node.location.lat)
        a,b,c,d = self.box
        if not (a<=x<=c and b<=y<=d):
            return
        self.coords[node.id] = x,y
        kind = node.tags.get('highway')
        if kind in {'crossing','street_lamp'} and self.clip.covers(Point(x,y)):
            tags = {t.k:t.v for t in node.tags}
            self.points.append([node.id,[x,y],selected(tags, NODE_TAGS)])

    def way(self, way):
        if way.tags.get('highway') not in ROAD_CLASSES:
            return
        props = selected({t.k:t.v for t in way.tags}, WAY_TAGS)
        if props.get('access') in {'private','no'}:
            return
        line=[]; parts=[]
        for nid in [n.ref for n in way.nodes]+[None]:
            xy=self.coords.get(nid)
            if xy is not None:
                if not line or line[-1]!=xy:
                    line.append(xy)
                continue
            if len(line)>1:
                geometry=LineString(line)
                if self.clip.intersects(geometry):
                    parts.extend(lines(geometry if self.clip.covers(geometry) else self.region.intersection(geometry)))
            line=[]
        if parts:
            self.ways.append([way.id,props,parts])

def read_json(path):
    return json.loads(gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_bytes())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pbf',type=Path)
    parser.add_argument('boundary_snapshot',type=Path)
    parser.add_argument('output',type=Path)
    opts=parser.parse_args()
    snapshot=read_json(opts.boundary_snapshot)
    if snapshot['boundaryCode']!='47130':
        raise ValueError('not the Gyeongju municipal boundary')
    boundary=unary_union([Polygon(rings[0],rings[1:]).buffer(0) for rings in snapshot['polygons']])
    hb=osmium.io.Reader(str(opts.pbf))
    try:
        header=hb.header()
        replication={k:header.get(k) for k in ('osmosis_replication_timestamp','osmosis_replication_sequence_number','osmosis_replication_base_url')}
    finally:
        hb.close()
    with opts.pbf.open('rb') as fp:
        sha=hashlib.file_digest(fp,'sha256').hexdigest()
    worker=Extract(boundary)
    worker.apply_file(str(opts.pbf))
    counts=Counter(t['highway'] for _,t,_ in worker.ways)
    points=Counter(t['highway'] for _,_,t in worker.points)
    base={'dataset':'Geofabrik South Korea OpenStreetMap','source':'https://download.geofabrik.de/asia/south-korea.html',
          'attribution':'© OpenStreetMap contributors','license':'ODbL-1.0','pbf_sha256':sha,'replication':replication,
          'boundary_code':'47130','boundary_snapshot_sha256':hashlib.sha256(opts.boundary_snapshot.read_bytes()).hexdigest(),
          'projection_origin':ORIGIN,'way_counts':dict(sorted(counts.items())),'point_counts':dict(sorted(points.items())),
          'ways':sorted(worker.ways),'points':sorted(worker.points)}
    opts.output.write_bytes(gzip.compress(json.dumps(base,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
    print(f'{len(worker.ways)} ways and {len(worker.points)} points; '+str(points))

if __name__=='__main__':
    main()
