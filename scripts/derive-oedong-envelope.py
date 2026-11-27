"""Extract the exact footprint and public mapping tags; no imagery or inferred frontage."""
import osmium,sys,json,math,gzip
from pathlib import Path
pbf,city,out=map(Path,sys.argv[1:])
src=json.load(gzip.open(city,'rt'))
wid=845876438;row=src['data']['w'+str(wid)]
tags_keep=['building','building:levels','building:material','height','roof:colour','name','addr:street','addr:housenumber']
for w in osmium.FileProcessor(pbf,osmium.osm.NODE|osmium.osm.WAY).with_locations().with_filter(osmium.filter.IdFilter([wid])):
 if not w.is_way():continue
 tags={k:w.tags.get(k) for k in tags_keep if w.tags.get(k) is not None}
 lp=[(n.lon,n.lat) for n in w.nodes];seq=[n.ref for n in w.nodes];break
else:raise ValueError('missing way')
assert set(lp)=={tuple(q) for q in row[1][0][0]}, (lp,row[1])
fx=111320*math.cos(math.radians(35.832))
projected=[((x-129.211)*fx,(y-35.832)*111132) for x,y in lp[:-1]]
a=[sum(q[k] for q in projected)/len(projected) for k in (0,1)]
ring=[[round(x-a[0],6),round(y-a[1],6)] for x,y in projected]
obj=dict(id='oedong-seongu-envelope',osmWay=wid,snapshot=src['snapshotTimestamp'],license='ODbL 1.0; © OpenStreetMap contributors',tags=tags,
 address='경주시 외동읍 외남로 1894-3',scope='Approximate ground and tagged material/height/colour; no surveyed point, facade or interior',asset='oedong-seongu-envelope.glb',anchor=a,coordinate=[129.211+a[0]/fx,35.832+a[1]/111132],footprint=ring,footprintWGS84=lp,osmNodeSequence=seq,levels=row[2],taggedHeightMetres=row[3])
out.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
