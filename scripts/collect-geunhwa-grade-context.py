"""Public OSM approach and separately identified grade-separated way."""
from xml.etree import ElementTree as X
from math import cos,radians
from hashlib import sha256
from pathlib import Path
import sys,json
src,out=map(Path,sys.argv[1:])
r=X.parse(src).getroot()
N={n.get('id'):[round((float(n.get('lon'))-129.211)*111320*cos(radians(35.832)),4),round((float(n.get('lat'))-35.832)*111132,4)] for n in r.findall('node')}
W={w.get('id'):w for w in r.findall('way')}
def get(id):
 w=W[id]; return {'id':id,'tags':{n.get('k'):n.get('v') for n in w.findall('tag')},'centerline':[N[n.get('ref')] for n in w.findall('nd')]}
data={'license':'© OpenStreetMap contributors, ODbL-1.0','source':'https://api.openstreetmap.org/api/0.6/map?bbox=129.2245,35.8698,129.2300,35.8730','sourceSHA256':sha256(src.read_bytes()).hexdigest(),'approach':get('1238003411'),'arterial':get('1165014312'),'bridge':get('958368684'),'extent':[1310,4265,1530,4450]}
assert data['approach']['tags']['surface']=='asphalt'
assert data['bridge']['tags']['bridge']=='yes'
out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
