"""Derive a read-only display corridor from the parent OSM geometry and route relation."""
import collections, gzip, hashlib, heapq, json, math, sys
from pathlib import Path
import xml.etree.ElementTree as ET

ALLOWED={'trunk','primary','secondary','tertiary','residential','unclassified','living_street','service'}
EXTENT=(-2500,-8600,27500,6900)

def read(p):
    return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())

def read_east(path):
    root=ET.parse(path).getroot()
    if root.tag!='osm':raise ValueError('Not a map API XML response')
    mx=111320*math.cos(math.radians(35.832))
    nodes={int(n.attrib['id']):[round((float(n.attrib['lon'])-129.211)*mx,1),
             round((float(n.attrib['lat'])-35.832)*111132,1)] for n in root.findall('node')}
    metadata={}
    paths={}
    for w in root.findall('way'):
        tags={t.attrib['k']:t.attrib['v'] for t in w.findall('tag')}
        kind=tags.get('highway')
        if kind not in ALLOWED or tags.get('area')=='yes':continue
        id=int(w.attrib['id'])
        nd=[int(n.attrib['ref']) for n in w.findall('nd')]
        metadata[id]={'type':'way','id':id,'nodes':nd,'tags':tags,'version':int(w.attrib['version'])}
        paths[id]=[kind,id,[nodes[n] for n in nd]]
    return paths,metadata

def route(base, rel, east_paths):
    r=next(e for e in rel['elements'] if e['type']=='relation' and e['id']==10727386)
    if r['tags']['ref']!='4' or r['tags']['network']!='KR:national':
        raise ValueError('Unexpected route relation')
    members={m['ref'] for m in r['members'] if m['type']=='way'}
    graph=collections.defaultdict(list)
    ways={}
    x0,y0,x1,y1=EXTENT
    for kind, id, raw in list(base['paths'])+list(east_paths.values()):
        if id in east_paths and raw is not east_paths[id][2]:continue
        if kind not in ALLOWED:continue
        pts=[tuple(p) for p in raw]
        ways[id]=(kind,pts)
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            if not all(x0<=x<=x1 and y0<=y<=y1 for x,y in (a,b)) or a==b:continue
            d=math.dist(a,b)
            weight=d*(.55 if id in members else 1.9 if kind in {'residential','living_street','service'} else 1.25)
            graph[a].append((b,weight,id,i,1))
            graph[b].append((a,weight,id,i,-1))
    places = {p['id']:p for p in base['places']}
    anchor=[tuple(places[x]['xy']) for x in ('hwangridan','gampo')]
    a,b=[min(graph,key=lambda p:math.dist(p,x)) for x in anchor]
    end_dist=[round(math.dist(p,q),1) for p,q in zip((a,b),anchor)]
    if max(end_dist)>250:raise ValueError(f'End points too remote: {end_dist}')
    queue=[(0,a)]
    cost={a:0}
    prev={}
    while queue:
        d,o=heapq.heappop(queue)
        if o==b:break
        if d!=cost[o]:continue
        for p,w,id,i,sgn in graph[o]:
            if d+w<cost.get(p,math.inf):
                cost[p]=d+w
                prev[p]=(o,id,i,sgn)
                heapq.heappush(queue,(d+w,p))
    if b not in prev:raise ValueError('No corridor through exact shared display nodes')
    links=[]
    q=b
    while q!=a:
        o,id,i,sgn=prev[q]
        links.append((o,q,id,i,sgn))
        q=o
    segments=[]
    for a,b,id,i,sgn in reversed(links):
        if not segments or segments[-1]['id']!=id:
            segments.append({'id':id,'kind':ways[id][0], 'national4':id in members,
                             'points':[a],'vertexIndices':[i if sgn==1 else i+1]})
        segments[-1]['points'].append(b)
        segments[-1]['vertexIndices'].append(i+1 if sgn==1 else i)
    national_len=sum(math.dist(a,b) for a,b,id,*_ in links if id in members)
    total=sum(math.dist(a,b) for a,b,*_ in links)
    if national_len<.73*total or total<25000 or total>48000:
        raise ValueError(f'Not a reasonable relation-bound corridor: {national_len}/{total}')
    return segments,ways,end_dist,round(total),round(national_len),r['version']

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    args=sys.argv[1:]
    basep,relp,eastp=map(Path,args[:3]);base,rel=map(read,(basep,relp))
    east,metadata=read_east(eastp)
    segments,ways,ends,total,national_len,version=route(base,rel,east)
    ids=[s['id'] for s in segments]
    if len(args)==3:
        print(','.join(map(str,sorted(set(ids)-metadata.keys()))))
        print(f'{len(segments)} ways; {total} m; {national_len} m relation-backed; endpoint distances {ends}',file=sys.stderr)
        return
    out=Path(args[3]); placesp=Path(args[4]);way_files=list(map(Path,args[5:]))
    for source in way_files:
        for e in read(source)['elements']:
            if e['type']=='way':metadata[e['id']]=e
    if not set(ids)<=metadata.keys():
        raise ValueError(f'Way metadata missing: {sorted(set(ids)-metadata.keys())}')
    for s in segments:
        e=metadata[s['id']]
        if len(e['nodes'])!=len(ways[s['id']][1]):
            raise ValueError(f'Way geometry version differs from base: {s["id"]}')
        t=e.get('tags',{})
        s['nodes']=[e['nodes'][i] for i in s.pop('vertexIndices')]
        s['classification']='tunnel' if t.get('tunnel') not in {None,'no'} else 'bridge' if t.get('bridge') not in {None,'no'} else 'surface'
        s['name']=t.get('name')
        s['ref']=t.get('ref')
        s['version']=e['version']
    for a,b in zip(segments,segments[1:]):
        if a['nodes'][-1]!=b['nodes'][0] or a['points'][-1]!=b['points'][0]:
            raise ValueError(f'No shared OSM node at {a["id"]}->{b["id"]}')
    g=base['grid']
    # Keep enough parent-grid context for independent build. Identical bounds, no new elevation source.
    x0,y0,x1,y1=EXTENT
    n=g['step']
    ia=max(0,math.floor((x0-g['x'])/n)-1);ib=min(len(g['heights'][0]),math.ceil((x1-g['x'])/n)+2)
    ja=max(0,math.floor((y0-g['y'])/n)-1);jb=min(len(g['heights']),math.ceil((y1-g['y'])/n)+2)
    grid={'x':g['x']+ia*n,'y':g['y']+ja*n,'step':n,'heights':[row[ia:ib] for row in g['heights'][ja:jb]]}
    places_data=read(placesp)
    if places_data.get('remark'):raise ValueError('Incomplete source')
    keep={'신계리','범곡리','장항리','어일리','문무대왕면','팔조리','전촌리','감포읍'}
    mx=111320*math.cos(math.radians(35.832))
    points=[]
    for p in places_data['elements']:
        t=p.get('tags',{})
        if p['type']!='node' or t.get('name') not in keep:continue
        points.append({'id':p['id'],'name':t['name'],'kind':t['place'],
          'xy':[round((p['lon']-129.211)*mx,1),round((p['lat']-35.832)*111132,1)]})
    if len(points)!=len(keep):raise ValueError('Context marker coverage differs')
    result={'attribution' :'© OpenStreetMap contributors','license':'ODbL-1.0',
      'relationship':{'id':10727386,'version':version,'source':'https://www.openstreetmap.org/relation/10727386'},
      'parentSnapshotSha256':sha(basep),'relationSha256':sha(relp),'eastSha256':sha(eastp),
      'placeSnapshotSha256':sha(placesp),'placeSnapshotDate':places_data['osm3s']['timestamp_osm_base'],
      'contextPlaces':points,'waySnapshotsSha256':[sha(p) for p in way_files],
      'lengthMeters':total,'national4Meters':national_len,'anchorGapMeters':ends,'links':segments}
    def write(name,o): (out/name).write_bytes(gzip.compress(json.dumps(o,separators=(',',':'),ensure_ascii=False).encode(),mtime=0))
    write('gampo-corridor-osm.odbl.json.gz',result)
    write('gampo-corridor-dsm.json.gz',grid)
    print(total,national_len,ends,len(segments),dict(collections.Counter(s['classification'] for s in segments)))

if __name__=='__main__':main()
