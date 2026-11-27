"""Preserve only explicit public crossing/bollard witnesses from an OSM 0.6 map snapshot."""
from argparse import ArgumentParser
from hashlib import sha256
from math import cos,radians
from pathlib import Path
from xml.etree import ElementTree as ET
import json

LON,LAT=129.211,35.832
MX,MY=111320*cos(radians(LAT)),111132
MOTOR=set('primary primary_link secondary secondary_link tertiary tertiary_link unclassified residential service living_street'.split())
OFF_STREET=set('footway cycleway path pedestrian'.split())
NO={'no','false','0',''}
def public(t):
  return (t.get('access','yes') not in ('private','no') and t.get('bridge','')in NO and t.get('tunnel','')in NO and t.get('layer','0')=='0')
def tags(n):return {t.attrib['k']:t.attrib['v'] for t in n.findall('tag')}
def xy(n):
  return [round((float(n.attrib['lon'])-LON)*MX,6),round((float(n.attrib['lat'])-LAT)*MY,6)]
def main(raw):
  doc=ET.fromstring(raw)
  bbox=doc.find('bounds').attrib
  nodes={int(n.attrib['id']):n for n in doc.findall('node')}
  ways=[(int(w.attrib['id']),tags(w),[int(n.attrib['ref']) for n in w.findall('nd')]) for w in doc.findall('way')]
  links={}
  for ident,t,ns in ways:
    for i,n in enumerate(ns):
      links.setdefault(n,[]).append((ident,t,ns,i))
  crossingN=[{'id':i,'xy':xy(n),'tags':{k:v for k,v in tags(n).items() if k in {'highway','crossing','crossing:markings'}}}
    for i,n in nodes.items() if tags(n).get('highway')=='crossing']
  crossingW=[]
  for ident,t,ns in ways:
    if t.get('highway')!='footway' or t.get('footway')!='crossing' or 'crossing:markings' not in t:continue
    if len(ns)<2 or any(n not in nodes for n in ns):continue
    f=[]
    for n in ns:
      for wid,u,wns,i in links[n]:
        if u.get('highway') not in MOTOR or not public(u):continue
        left=max(0,i-1);right=min(len(wns)-1,i+1)
        if left==right or any(w not in nodes for w in (wns[left],wns[right])):continue
        f.append({'id':wid,'node':n,'roadTags':{k:v for k,v in u.items() if k in {'name','highway','width','lanes','oneway','surface'}},'axisNeighbourXY':[xy(nodes[wns[left]]),xy(nodes[wns[right]])]})
    crossingW.append({'id':ident,'public':public(t),'tags':{k:v for k,v in t.items() if k in {'highway','footway','crossing','crossing:markings','width'}},
      'nodes':ns,'xy':[xy(nodes[n]) for n in ns],'hostOSMWays':f})
  bollards=[]
  for i,n in nodes.items():
    t=tags(n)
    if t.get('barrier')!='bollard':continue
    h=[];motor=[];unknown=[]
    for wid,u,wns,k in links.get(i,[]):
      if u.get('highway')in OFF_STREET and public(u) and u.get('footway')!='crossing':
        h.append({'id':wid,'highway':u['highway'],'public':True,'nodeXY':xy(n)})
      elif u.get('highway') in MOTOR:motor.append(wid)
      elif u.get('highway'):unknown.append(wid)
    bollards.append({'id':i,'xy':xy(n),'tags':{k:v for k,v in t.items() if k in {'barrier','bollard','bicycle','foot'}},'pedestrianHost':h,'motorOrUnclearHost':sorted(motor+unknown)})
  return {'attribution':'© OpenStreetMap contributors','license':'ODbL-1.0','licenseURL':'https://www.openstreetmap.org/copyright',
    'source':'https://api.openstreetmap.org/api/0.6/map?bbox='+','.join(bbox[k] for k in ('minlon','minlat','maxlon','maxlat')),
    'rawSha256':sha256(raw).hexdigest(),'projectionOrigin':[LON,LAT],'streetCrossingWays':crossingW,
    'crossingNodes':crossingN,'bollards':bollards}

if __name__=='__main__':
  p=ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
  a.out.write_text(json.dumps(main(a.source.read_bytes()),ensure_ascii=False,indent=2)+'\n')
