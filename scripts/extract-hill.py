"""Convert hand-checked ortho vegetated spots; OSM is a protection boundary only."""
import json,math,sys
from pathlib import Path
from xml.etree import ElementTree as ET
R=Path(sys.argv[1]); O=Path(sys.argv[2])
F=111320*math.cos(math.radians(35.832))
def xy(lon,lat):return [(lon-129.211)*F,(lat-35.832)*111132]
def ortho(px,py):
 n=2**26
 u=(225071*256+px)/n;v=(103145*256+py)/n
 return xy(u*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*v)))))
osm=ET.parse(R)
nodes={n.get('id'): xy(float(n.get('lon')),float(n.get('lat'))) for n in osm.findall('node')}
ids={'1010961374','1010961375','1010961376','1010963678','1010963679','1010963683','1148133805','1148133806','1148133807','1154156440'}
guard=[]
b=ortho(0,768)+ortho(768,0)
for w in osm.findall('way'):
 if w.get('id') not in ids:continue
 p=[nodes.get(n.get('ref')) for n in w.findall('nd')]
 t={z.get('k'):z.get('v') for z in w.findall('tag')}
 # Clip by nearby actual segments, retaining crossing edges even with endpoints outside the crop.
 runs=[];run=[]
 for a,c in zip(p,p[1:]):
  overlaps=a and c and all(min(a[i],c[i])<=b[i+2]+25 and max(a[i],c[i])>=b[i]-25 for i in range(2))
  if overlaps:
   if not run:run=[a]
   run.append(c)
  elif run:
   runs.append(run);run=[]
 if run:runs.append(run)
 if runs: guard.append({'id':int(w.get('id')),'class':t['highway'],'lines':runs})
# Centres represent clearly isolated canopy pixels, not trunk positions or identified species.
# Archetype 0 = spreading mature pine, 1 = young/mixed compact crown, 2 = low scrub, 3 = broad mature tree.
picked=[
 (268,101,3,1.09),(369,109,2,.94),(452,100,1,.97),
 (329,272,0,1.01),(414,258,3,1.00),(444,328,0,.99),
 (380,372,0,.94),(451,385,0,1.11),(293,347,1,.85),
 (355,420,3,.92),(534,433,1,.83),(512,496,0,.87),
 (391,295,2,.84),(479,282,2,.74),(535,342,2,.76),(389,231,2,.89),
 (568,515,1,.91),(546,569,2,.75),(495,600,0,1.00),
 (422,573,2,.82),(329,397,1,.80),(477,687,1,.89)]
D={'center':ortho(434,382),'view':ortho(451,385),'orthoAnchor':{'z':18,'x':225071,'y':103145},'guard':guard,
'trees':[{'xy':ortho(x,y),'pixel':[x,y],'archetype':a,'scale':s} for x,y,a,s in picked]}
O.write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
