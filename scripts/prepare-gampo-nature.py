"""Reduce an OSM map response and Copernicus DEM into a reproducible shore packet."""
import math,json,gzip,sys,hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,linemerge,polygonize
from shapely import constrained_delaunay_triangles
import numpy as np
osm,dem,parent,out=map(Path,sys.argv[1:5])
osmroot=ET.parse(osm).getroot()
origin=(129.211,35.832); mx=111320*math.cos(math.radians(origin[1])); my=111132
node={int(n.attrib['id']):((float(n.attrib['lon'])-origin[0])*mx,(float(n.attrib['lat'])-origin[1])*my) for n in osmroot.findall('node')}
sites={564995118:('Najeong','나정고운모래해변',.91),564995119:('Jeonchon','전촌솔밭해변',.79),569372453:('Oryu','오류고아라해변',.86)}
coastlines=[];beaches={};blocked=[]
for w in osmroot.findall('way'):
    t={i.attrib['k']:i.attrib['v'] for i in w.findall('tag')}
    id=int(w.attrib['id']); ps=[node[int(i.attrib['ref'])] for i in w.findall('nd')]
    if len(ps)<2:continue
    if t.get('natural')=='coastline':coastlines.append((id,ps))
    if id in sites:beaches[id]=ps
    if (('building' in t or t.get('amenity')=='parking') and len(ps)>3 and ps[0]==ps[-1]):
        blocked.append(Polygon(ps).buffer(0))
    elif t.get('highway'):blocked.append(LineString(ps).buffer(2.2))
assert set(beaches)==set(sites)
rects={'남부':(25200,-5650,25750,-4600),'북부':(26780,-1650,27380,-700),'암벽':(25820,-4540,26150,-4330)}
ds=gzip.open(parent,'rt'); g=json.load(ds)['grid']; ph=g['heights']; ps=g['step']
def regional(x,y):
    u=(x-g['x'])/ps;v=(y-g['y'])/ps
    i,j=int(u),int(v);a,b=u-i,v-j
    v00,v10,v01,v11=ph[j][i],ph[j][i+1],ph[j+1][i],ph[j+1][i+1]
    return 2*(v00+(v10-v00)*a+(v11-v10)*b if a>=b else v00+(v11-v01)*a+(v01-v00)*b)
with Image.open(dem) as im:
    raster=np.asarray(im);sx,sy,_=im.tag_v2[33550];_,_,_,lon,lat,_=im.tag_v2[33922]
    assert im.size==(3600,3600)
def raw(x,y):
    u=(origin[0]+x/mx-lon)/sx;v=(lat-origin[1]-y/my)/sy
    j,i=int(v),int(u);a,b=u-i,v-j
    return 2*(raster[j,i]*(1-a)*(1-b)+raster[j,i+1]*a*(1-b)+raster[j+1,i]*(1-a)*b+raster[j+1,i+1]*a*b)
coast=linemerge([LineString(p) for _,p in coastlines])
areas={i:Polygon(p).buffer(0) for i,p in beaches.items()}
def smooth(x):return max(0.,min(1.,x))**2*(3.-2.*max(0.,min(1.,x)))
def dist(x,y):return coast.distance(Point(x,y))
def noise(x,y):return .58*math.sin(x*.043+y*.016)+.29*math.sin(x*.073-y*.048)+.13*math.sin(x*.21+y*.19)
def subdiv(geom,bounds,step):
    x0,y0,x1,y1=bounds
    if geom.is_empty:return
    for y in range(y0,y1,step):
        for x in range(x0,x1,step):
            x2=min(x+step,x1);y2=min(y+step,y1)
            if not geom.intersects(box(x,y,x2,y2)):continue
            patch=geom.intersection(box(x,y,x2,y2))
            def polys(g):
                if g.geom_type=='Polygon' and not g.is_empty:yield g
                elif hasattr(g,'geoms'):
                    for p in g.geoms:yield from polys(p)
            for p in polys(patch):
                for t in constrained_delaunay_triangles(p).geoms:
                    if t.area<.001:continue
                    q=list(t.exterior.coords)[:-1]
                    yield q if t.exterior.is_ccw else q[::-1]
meshes={};env={}
def put(name,geom,rect,step,h,color):
    vv=[]; ff=[]; cc=[];mp={}
    for tri in subdiv(geom,rect,step):
        f=[]
        for x,y in tri:
            key=(round(x,3),round(y,3))
            if key not in mp:
                mp[key]=len(vv);vv.append((*key,round(float(h(x,y)),4)));cc.append(tuple(round(float(c),4) for c in color(x,y)))
            f.append(mp[key])
        if len(set(f))==3:ff.append(f)
    if not ff:raise ValueError(name)
    meshes[name]=[vv,ff,cc]
for sector,rect in rects.items():
    x0,y0,x1,y1=rect; region=box(*rect); shore=coast.intersection(region)
    pieces=list(polygonize(unary_union([region.boundary,shore])))
    land=unary_union([p for p in pieces if p.intersection(LineString([(x0,y0),(x0,y1)])).length>.5])
    assert .05<land.area/region.area<.91,(sector,land.area)
    sea=region.difference(land)
    def edge(x,y):return smooth(min(x-x0,x1-x,y-y0,y1-y)/34.)
    def shore_h(x,y):
        distance=dist(x,y); a=edge(x,y)
        return regional(x,y)*(1-a)+a*(.04+max(.2,raw(x,y))*smooth(distance/48)+(noise(x,y)*.18*smooth(distance/45)))
    def beach_h(x,y):
        a=edge(x,y);distance=dist(x,y)
        # Sculpt a continuous, visibly graded beach profile, not survey or tide elevation.
        fine=.035+min(2.35,distance*(.035+.008*noise(x,y)))+max(0.,distance-24)*.012
        return (regional(x,y)*(1-a)+a*max(.035,fine))
    sectors={i:poly.intersection(land) for i,poly in areas.items() if poly.intersects(region)}
    sectors={i:poly for i,poly in sectors.items() if poly.area>1}
    sand=unary_union(list(sectors.values()))
    def terrain(x,y):
        if sand.is_empty:return shore_h(x,y)
        # Match beach elevation at its outer edge before moving into the higher natural ground.
        mix=smooth(sand.distance(Point(x,y))/20)
        return beach_h(x,y)*(1-mix)+shore_h(x,y)*mix
    def veget(x,y):
        n=noise(x,y); d=dist(x,y);s=smooth(d/80)
        orig=math.pow(max(0.,regional(x,y)/2)/920,.64)
        c=(.25-.12*orig,.37-.16*orig,.20-.05*orig)
        return tuple(o*(1-edge(x,y))+edge(x,y)*(p+s*k+n*j) for o,(p,k,j) in zip(c,((.25,-.094,.032),(.30,-.048,.036),(.151,-.033,.019))))
    put('Terrain_GampoNature_'+sector,land.difference(sand),rect,10,terrain,veget)
    for i,poly in sectors.items():
        en,ko,base=sites[i]
        foreshore=coast.buffer(7.3 if en=='Oryu' else 6.7,quad_segs=4)
        wet=poly.intersection(foreshore); dry=poly.difference(foreshore)
        def wetcol(x,y):
            v=dist(x,y)/7+nwidth(x,y)*.12
            return (.19+.11*v,.155+.105*v,.101+.074*v)
        def drycol(x,y):
            n=noise(x,y)*.045; d=smooth(dist(x,y)/90)
            return (base*.54+n+d*.04,base*.412+n*.88+d*.014,base*.266+n*.61)
        nwidth=noise
        put('BeachWet_'+en,wet,rect,4,beach_h,wetcol)
        put('BeachDry_'+en,dry,rect,6,beach_h,drycol)
        env[en]={'osm':i,'name':ko,'sandAreaM2':round(poly.area),'wetSandAreaM2':round(wet.area)}
    def shallows(x,y):
        t=smooth(dist(x,y)/44.)*edge(x,y)+(1.-edge(x,y))
        return (.028-.008*t,.197-.081*t,.193-.022*t)
    put('동해_수평면_자연해안_'+sector,sea,rect,10,lambda x,y:-.8*(1.-edge(x,y)),shallows)
    for x,y in [(x0,y0),(x0,y1),(x1,y0),(x1,y1)]:assert abs(terrain(x,y)-regional(x,y))<1e-6
def hpoint(x,y):
    for key,(vs,fs,_) in meshes.items():
        if not key.startswith('Terrain_'):continue
        for f in fs:
            (ax,ay,az),(bx,by,bz),(cx,cy,cz)=(vs[i] for i in f)
            if not min(ax,bx,cx)<=x<=max(ax,bx,cx) or not min(ay,by,cy)<=y<=max(ay,by,cy):continue
            det=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
            if abs(det)<1e-9:continue
            b=((x-ax)*(cy-ay)-(y-ay)*(cx-ax))/det
            c=((bx-ax)*(y-ay)-(by-ay)*(x-ax))/det
            if b>=-1e-7 and c>=-1e-7 and b+c<=1+1e-7:return az+b*(bz-az)+c*(cz-az)
    return None
import random
random.seed(477)
def planting(site,rect):
    garden=box(*rect)
    avoid=unary_union([p for p in blocked if p.intersects(garden)])
    out=[]
    for _ in range(950):
        x=random.uniform(rect[0],rect[2]);y=random.uniform(rect[1],rect[3])
        p=Point(x,y)
        if avoid.distance(p)<3.2 or dist(x,y)<35 or any(s.distance(p)<12 for s in areas.values()):continue
        if any(math.hypot(a-x,b-y)<4.2 for a,b,*_ in out):continue
        ground=hpoint(x,y)
        if ground is None:continue
        out.append([round(x,2),round(y,2),round(ground,2),round(random.uniform(4.3,8.2),2)])
        if len(out)>=(90 if site=='Oryu' else 56):break
    return out
pines={'Oryu':planting('Oryu',(26790,-1400,26938,-940)),'Jeonchon':planting('Jeonchon',(25202,-5135,25307,-4760))}
rocks={'Songdaemal':node[13729267611],'Yonggul':[node[13763695160],node[13763695163]]}
rocks['YonggulMouth']=[[(p:=coast.interpolate(coast.project(Point(a)))).x+2.2,p.y] for a in rocks['Yonggul']]
digs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (osm,dem,parent)}
meta={'license':'ODbL-1.0 (OSM shapes); Copernicus DEM GLO-30 source elevations','dataShas':digs,'beachSites':env,'rects':rects,'stockPineCounts':{k:len(v) for k,v in pines.items()},'approximation':'Illustrative coastal profile, surface colours and rock details; not survey, tide or depth data.'}
out.write_bytes(gzip.compress(json.dumps({**meta,'meshes':meshes,'pines':pines,'rocks':rocks,'coast':[[id,p] for id,p in coastlines]},ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
print(json.dumps(meta,ensure_ascii=False));print({k:len(v[1]) for k,v in meshes.items()})
