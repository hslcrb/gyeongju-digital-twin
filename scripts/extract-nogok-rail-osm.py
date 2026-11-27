"""Isolate the two mapped Donghae bridge ways and four approach connections."""
import sys,json,math,hashlib
from pathlib import Path
from xml.etree import ElementTree as X
i,o=map(Path,sys.argv[1:])
tree=X.parse(i).getroot()
O=(129.211,35.832);K=(111320*math.cos(math.radians(O[1])),111132)
nodes={n.get('id'):tuple(map(float,(n.get('lon'),n.get('lat')))) for n in tree.findall('node')}
W={w.get('id'):w for w in tree.findall('way')}
def way(id):
 w=W[id];t={p.get('k'):p.get('v') for p in w.findall('tag')}; ids=[n.get('ref') for n in w.findall('nd')]
 xy=[[(ll-O[j])*K[j] for j,ll in enumerate(nodes[n])] for n in ids]
 return {'id':id,'version':w.get('version'),'tags':{k:t[k] for k in ('railway','bridge','gauge','name','ref','highway','embankment','lanes') if k in t},'nodes':ids,'xy':xy}
d={'source':'https://api.openstreetmap.org/api/0.6/map?bbox=129.1970,35.7380,129.2190,35.7530','sourceSHA256':hashlib.sha256(i.read_bytes()).hexdigest(),'license':'© OpenStreetMap contributors, ODbL-1.0','official':'https://www.kr.or.kr/boardCnts/view.do?boardID=52&boardSeq=1103440','officialPhoto':'https://www.kr.or.kr/boardCnts/fileDown.do?fileSeq=dcd2dbf842cd62f61c8c93f36a2ca27d','knownLength':178,'mainSpan':55,'bridge':[way(id) for id in ['654466308','692532464']],'approach':[way(id) for id in ['654466303','654466310','692532465','692532467']],'nationalRoad':[way(id) for id in ['1015251364','1015251365','1015251369']]}
assert all(w['tags'].get('bridge')=='yes' and w['tags']['gauge']=='1435' for w in d['bridge'])
for bridge in d['bridge']:
 assert all(any(node in a['nodes'] for a in d['approach']) for node in [bridge['nodes'][0],bridge['nodes'][-1]])
o.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
