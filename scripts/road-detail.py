"""Bake the pinned OSM road survey into Blender and static, georeferenced GLBs."""
import argparse
from collections import Counter, defaultdict
import gzip
from bisect import bisect_right
import json
import math
import runpy
from pathlib import Path
import sys

import bpy

SCALE=.001
TILE=4000
CLASSES={
    'motorway':(22,'Asphalt'), 'motorway_link':(7,'Asphalt'),
    'trunk':(15,'Asphalt'), 'trunk_link':(6,'Asphalt'), 'primary':(12.5,'Asphalt'),
    'primary_link':(6,'Asphalt'), 'secondary':(10,'Asphalt'), 'secondary_link':(5,'Asphalt'),
    'tertiary':(7,'Asphalt'), 'tertiary_link':(5,'Asphalt'), 'unclassified':(4,'Asphalt'),
    'residential':(4.5,'Asphalt'), 'living_street':(4,'Pavers'), 'pedestrian':(4,'Pavers'),
    'service':(3.3,'Asphalt'), 'road':(4,'Asphalt'), 'track':(2.7,'Gravel'), 'cycleway':(2.1,'Pavers'),
    'footway':(1.7,'Pavers'), 'steps':(1.8,'Pavers'), 'path':(1.4,'Gravel'),
}
MOTOR=set(CLASSES)-{'footway','path','cycleway','pedestrian','steps','track'}
LAMP_ROADS=MOTOR|{'footway','pedestrian','cycleway'}
SURFACES={'concrete':'Concrete','concrete:lanes':'Concrete','concrete:plates':'Concrete',
          'paving_stones':'Pavers','sett':'Pavers','cobblestone':'Pavers','metal':'Metal',
          'gravel':'Gravel','fine_gravel':'Gravel','compacted':'Gravel','unpaved':'Gravel','ground':'Gravel',
          'dirt':'Gravel','earth':'Gravel','asphalt':'Asphalt','paved':'Asphalt'}
PALETTE={
    'Asphalt':(.083,.091,.091), 'Concrete':(.27,.27,.247), 'Pavers':(.29,.251,.209),
    'Gravel':(.25,.227,.173), 'Metal':(.101,.152,.16),
    'White':(.89,.90,.84), 'Yellow':(.98,.69,.139), 'PaintUnknown':(.76,.76,.73),
    'MarkingUnknown':(.68,.71,.70),
    'MappedLampPole':(.188,.271,.275), 'EstimatedLampPole':(.195,.208,.216),
    'Lens':(.85,.76,.52),
}
stats=Counter()

def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))

def finite_num(s, default, lo, hi):
    try:
        value=float(str(s).strip().removesuffix(' m'))
        return value if math.isfinite(value) and lo<=value<=hi else default
    except (ValueError,TypeError):
        return default

def count(s):
    return int(s) if isinstance(s,str) and s.isascii() and s.isdecimal() and 0<=int(s)<=16 else None

def contains(box,x,y):
    a,b,c,d=box
    return a<=x<=c and b<=y<=d

def grade(tags):
    layer=finite_num(tags.get('layer'),0,-9,9)
    tunnel=tags.get('tunnel','no')
    if tunnel=='building_passage' and layer>=0:
        return 'passage'
    if tunnel not in {'no','false','0'} or layer<0:
        return 'below-grade'
    return 'surface'

def elevated(tags):
    return tags.get('bridge','no') not in {'no','false','0'} or finite_num(tags.get('layer'),0,-9,9)>0

def road_params(t):
    kind=t['highway']
    default,base=CLASSES[kind]
    # Tagged width wins. Otherwise this models a roadway, not a surveyed edge.
    default=max(default, (count(t.get('lanes')) or 0)*2.95+.40) if kind in MOTOR else default
    return finite_num(t.get('width'),default,.7,55.), SURFACES.get(t.get('surface'),base)

def terrain(grid,x,y):
    heights=grid['heights']
    col=max(0,min(len(heights[0])-1.000001,(x-grid['x'])/grid['step']))
    row=max(0,min(len(heights)-1.000001,(y-grid['y'])/grid['step']))
    i,j=int(col),int(row)
    u,v=col-i,row-j
    a,b,c,d=heights[j][i],heights[j][i+1],heights[j+1][i],heights[j+1][i+1]
    return 2*(a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v)

def members(pts):
    out=[0.]
    for a,b in zip(pts,pts[1:]):
        out.append(out[-1]+math.dist(a,b))
    return out

def at(pts,ms,s):
    i=min(len(pts)-2,max(0,bisect_right(ms,s)-1))
    a,b=pts[i],pts[i+1]
    ds=ms[i+1]-ms[i]
    if ds<=1e-8:
        return *a,1.,0.
    u=max(0,min(1,(s-ms[i])/ds))
    dx,dy=b[0]-a[0],b[1]-a[1]
    return a[0]+u*dx,a[1]+u*dy,dx/ds,dy/ds

def resample(pts,ms,start,stop,step):
    xs={start,stop}
    # Subdivide each original segment independently. A global sampling lattice
    # nearly doubled the mesh by creating extra points next to source vertices.
    first=max(0,bisect_right(ms,start)-1)
    for i in range(first,len(ms)-1):
        a,b=max(start,ms[i]),min(stop,ms[i+1])
        if b>a:
            n=max(1,math.ceil((b-a)/step))
            xs.update(a+(b-a)*j/n for j in range(n+1))
        if ms[i+1]>=stop:break
    out=[]
    for s in sorted(xs):
        # Prefer a tangent averaged across the corner to share road/paint endpoints.
        x,y,tx,ty=at(pts,ms,s)
        before=at(pts,ms,max(start,s-.35))
        after=at(pts,ms,min(stop,s+.35))
        dx,dy=after[0]-before[0],after[1]-before[1]
        d=math.hypot(dx,dy)
        out.append((x,y,dx/d if d>.01 else tx,dy/d if d>.01 else ty,s))
    return out

def nearest(point,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    s=dx*dx+dy*dy
    if s<.001:return
    u=max(0,min(1,((point[0]-a[0])*dx+(point[1]-a[1])*dy)/s))
    return (math.dist(point,(a[0]+u*dx,a[1]+u*dy)),dx/math.sqrt(s),dy/math.sqrt(s))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,required=True)
    parser.add_argument('--region',type=Path,required=True)
    parser.add_argument('--gampo',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--terrain-assets',type=Path,required=True,help='Unpacked city GLBs')
    a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    a.out.mkdir(parents=True,exist_ok=True)
    stats.clear()
    data,region,gampo=map(read,(a.input,a.region,a.gampo))
    if data['boundary_code']!='47130' or data['projection_origin']!=gampo['origin']:
        raise ValueError('road source does not use project coordinates')
    grid=region['grid']
    marine={**gampo,'x':gampo['extent'][0],'y':gampo['extent'][1]}
    def fallback_level(x,y):
        return terrain(marine if contains(gampo['extent'],x,y) else grid,x,y)
    def deck(t,x,y):
        # Bridge decks use a stable clearance proxy; never claim surveyed deck heights.
        return level(x,y)+(2.30 if elevated(t) else .39)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    helper=runpy.run_path(str(Path(__file__).with_name('road-ground.py')))
    level=helper['make_level'](a.terrain_assets,Path(__file__).resolve().parent.parent/'src/world-ground.json',fallback_level)
    scene=bpy.context.scene
    collections={}
    for key,label in (('Surface','01 · OSM draped road surfaces'),
                      ('Marking','02 · Lane and crossing visualization'),
                      ('Lamp','03 · Mapped and estimated poles'),
                      ('Underground','04 · Roadbeds below grade (estimated heights)'),
                      ('DeckEdge','05 · Raised deck edges')):
        c=bpy.data.collections.new(label); scene.collection.children.link(c); collections[key]=c
    materials={}
    for key,c in PALETTE.items():
        m=bpy.data.materials.new(key); m.diffuse_color=(*c,1); m.use_nodes=True
        bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(*c,1)
        bs.inputs['Roughness'].default_value=.60 if key=='Lens' else .86
        if key=='Lens':
            bs.inputs['Emission Color'].default_value=(*c,1)
            bs.inputs['Emission Strength'].default_value=.19
        materials[key]=m
    batches=defaultdict(lambda:([],[],{}))
    def face(category,what,color,coords):
        xs,ys=coords[0][:2]
        tx,ty=math.floor(xs/TILE),math.floor(ys/TILE)
        verts,faces,index=batches[(category,what,color,tx,ty)]
        indices=[]
        for raw in coords:
            q=tuple(round(SCALE*t,8) for t in raw)
            i=index.get(q)
            if i is None:
                i=len(verts)
                index[q]=i
                verts.append(q)
            indices.append(i)
        if len(set(indices))>=3:
            faces.append(tuple(indices))
            return 1
        return 0
    def profile(pts,ms,w,t):
        offsets=[-w/2,0.,w/2] if w>=6 else [-w/2,w/2]
        def section(x,y,tx,ty,s):
            return (s,[(x-ty*d,y+tx*d,deck(t,x-ty*d,y+tx*d)) for d in offsets])
        def middle(a,b):
            s=(a[0]+b[0])*.5
            return section(*at(pts,ms,s),s)
        def follow(a,b,depth=0):
            m=middle(a,b)
            probes=[(p,q) for p,q in zip(a[1],b[1])]
            # Check the middle in both axes, not just the road centre line.
            probes += [(a[1][i],b[1][i+1]) for i in range(len(offsets)-1)]
            def covered(p,q):
                x,y,z=((p[i]+q[i])*.5 for i in range(3))
                return z<deck(t,x,y)-.13
            if depth<5 and b[0]-a[0]>.65 and any(covered(p,q) for p,q in probes):
                yield from follow(a,m,depth+1)
                yield from follow(m,b,depth+1)
            else:
                yield b
        coarse=[section(*p) for p in resample(pts,ms,0,ms[-1],32)]
        rows=[coarse[0]]
        for a,b in zip(coarse,coarse[1:]):rows.extend(follow(a,b))
        # Remove the remaining interpolation dips in triangle interiors. Apply
        # the correction to shared stations, so neither paint nor seams detach.
        lifts=[[0.]*len(offsets) for _ in rows]
        for i in range(len(rows)-1):
            for j in range(len(offsets)-1):
                for keys in (((i,j),(i+1,j),(i+1,j+1)),((i,j),(i+1,j+1),(i,j+1))):
                    points=[rows[r][1][k] for r,k in keys]
                    boost=0.
                    for wts in ((1/3,1/3,1/3),(.5,.5,0),(.5,0,.5),(0,.5,.5)):
                        x,y,z=(sum(v[i]*w for v,w in zip(points,wts)) for i in range(3))
                        boost=max(boost,deck(t,x,y)-.20-z)
                    if boost>0:
                        for r,k in keys:lifts[r][k]=max(lifts[r][k],boost)
        return offsets,[(s,[(x,y,z+h) for (x,y,z),h in zip(pts,up)]) for (s,pts),up in zip(rows,lifts)]
    def surface(label,color,rows,t):
        total=0
        raised=elevated(t)
        for (_,a),(_,b) in zip(rows,rows[1:]):
            for p,q,r,u in zip(a,a[1:],b,b[1:]):
                # Keep the same diagonal used by paint_height and the audit.
                total+=face('Surface',label,color,[p,r,u])+face('Surface',label,color,[p,u,q])
            if raised:
                # Give raised decks a thin edge instead of an infinitely thin sheet.
                for x,y in ((a[0],b[0]),(b[-1],a[-1])):
                    face('DeckEdge','Bridge',color,[y,x,(x[0],x[1],x[2]-.24),(y[0],y[1],y[2]-.24)])
        return total
    def paint_height(s,d,offsets,rows,stations):
        i=min(len(rows)-2,max(0,bisect_right(stations,s)-1))
        k=min(len(offsets)-2,max(0,bisect_right(offsets,d)-1))
        a,b=rows[i][1],rows[i+1][1]
        u=(s-stations[i])/(stations[i+1]-stations[i])
        v=(d-offsets[k])/(offsets[k+1]-offsets[k])
        # The road face is triangulated between the first and third corners.
        p,q,r,t=a[k][2],b[k][2],b[k+1][2],a[k+1][2]
        return p+(q-p)*u+(r-q)*v if u>=v else p+(r-t)*u+(t-p)*v
    def strip(category,what,color,pts,ms,start,stop,delta,width,t,lift,road=None):
        if stop-start<.04:return 0
        sampled=resample(pts,ms,start,stop,36 if category=='Underground' else 5)
        depth=3.2*max(1,-finite_num(t.get('layer'),0,-9,9))
        def edges(row):
            x,y,tx,ty,s=row
            offsets=(delta-width*.5,delta+width*.5)
            return [(x-ty*d,y+tx*d,(level(x,y)-depth if road is None else paint_height(s,d,*road))+lift) for d in offsets]
        old=edges(sampled[0])
        faces=0
        for point in sampled[1:]:
            pair=edges(point)
            faces+=face(category,what,color,[old[0],pair[0],pair[1],old[1]])
            old=pair
        return faces
    def block(what,color,xy,z,h,lo,hi,angle=0):
        ux,uy=math.cos(angle),math.sin(angle)
        x,y=xy
        base=[(x+ux*dx-uy*dy,y+uy*dx+ux*dy,z)
              for dx,dy in ((-lo/2,-hi/2),(lo/2,-hi/2),(lo/2,hi/2),(-lo/2,hi/2))]
        top=[(x,y,z+h) for x,y,z in base]
        face('Lamp',what,color,top)
        for i in range(4):
            j=(i+1)%4
            face('Lamp',what,color,[base[i],base[j],top[j],top[i]])
    def pole(what,xy,angle,height):
        x,y=xy
        z=level(x,y)+.22
        finish='MappedLampPole' if what=='OSM_Node' else 'EstimatedLampPole'
        block(what,finish,xy,z,.33,.35,.35,angle)
        block(what,finish,xy,z,height,.14,.14,angle)
        head=(x+.41*math.cos(angle),y+.41*math.sin(angle))
        block(what,finish,head,z+height-.01,.12,1.01,.24,angle)
        tip=(x+.83*math.cos(angle),y+.83*math.sin(angle))
        block(what,'Lens',tip,z+height-.04,.045,.40,.22,angle)
    road_cells=defaultdict(list)
    lit=[]
    coverage=[]
    for oid,t,routes in data['ways']:
        kind=t['highway']
        placement=grade(t)
        buried=placement=='below-grade'
        w,mat=road_params(t)
        stats['meshed_ways']+=1
        if buried: stats['below_grade_ways']+=1
        if placement=='passage': stats['building_passage_ways']+=1
        if not buried and elevated(t):stats['elevated_approximation']+=1
        n=count(t.get('lanes'))
        part_coverage=[]
        coverage.append([oid,part_coverage])
        for part,points in enumerate(routes):
            pts=[p for i,p in enumerate(points) if not i or math.dist(points[i-1],p)>.005]
            if len(pts)<2:
                raise ValueError(f'road {oid} part {part} has no usable segment')
            ms=members(pts)
            end=ms[-1]
            if buried:
                faces=strip('Underground','Roadbed',mat,pts,ms,0,end,0,w,t,0)
                stats['below_grade_parts']+=1
            else:
                label='BuildingPassage' if placement=='passage' else 'Public'
                offsets,rows=profile(pts,ms,w,t)
                faces=surface(label,mat,rows,t)
                road=(offsets,rows,[r[0] for r in rows])
                stats['rendered_surface_parts']+=1
                if placement=='passage': stats['building_passage_parts']+=1
            if faces==0:
                raise ValueError(f'road {oid} part {part} did not produce a roadbed face')
            part_coverage.append([placement,faces])
            stats['meshed_parts']+=1
            if buried or placement=='passage':
                # Do not infer open-air crossings or lamps in covered space.
                continue
            if kind in MOTOR and not elevated(t):
                for p,q in zip(pts,pts[1:]):
                    for i in range(math.floor(min(p[0],q[0])/35),math.floor(max(p[0],q[0])/35)+1):
                        for j in range(math.floor(min(p[1],q[1])/35),math.floor(max(p[1],q[1])/35)+1):
                            road_cells[i,j].append((p,q,w,t))
            if n is not None and 2<=n<=12 and kind in MOTOR and end>=8:
                stats['lane_tagged_rendered_parts']+=1
                one=t.get('oneway','yes' if kind=='motorway' or t.get('junction')=='roundabout' else 'no')
                forward=count(t.get('lanes:forward')); back=count(t.get('lanes:backward'))
                shared=count(t.get('lanes:both_ways')) or 0
                cut=back if back and forward and back+forward==n and not shared else (n//2 if n%2==0 and not shared else None)
                margin=min(4,end*.12)
                for i in range(1,n):
                    delta=w*(i/n-.5)
                    divider=(i==cut and one in {'no','false','0'})
                    if divider:
                        strip('Marking','LaneTagged','Yellow',pts,ms,margin,end-margin,delta,.14,t,.065,road)
                        continue
                    color='White' if one in {'yes','true','-1','1'} or cut else 'PaintUnknown'
                    # Regular white dashes are illustrative, never imported paint positions.
                    for station in range(math.ceil(margin/12)*12,int(end-margin),12):
                        strip('Marking','LaneTagged',color,pts,ms,station,min(station+4.3,end-margin),delta,.105,t,.065,road)
            if t.get('lit')=='yes' and kind in LAMP_ROADS and not elevated(t):
                lit.append((oid,pts,ms,w))
                stats['lit_yes_rendered_parts']+=1

    def local_road(x,y):
        ix,iy=math.floor(x/35),math.floor(y/35)
        best=None
        for a in range(ix-1,ix+2):
            for b in range(iy-1,iy+2):
                for p,q,w,t in road_cells[a,b]:
                    info=nearest((x,y),p,q)
                    if not info: continue
                    d,tx,ty=info
                    if d<=12 and (best is None or d<best[0]):
                        best=(d,tx,ty,w,t)
        return best

    if not road_cells:
        raise ValueError('no public road cells to attach crossing markings')
    mapped=[]
    for ident,xy,t in data['points']:
        x,y=xy;road=local_road(x,y)
        if t['highway']=='street_lamp':
            angle=math.atan2(road[2],road[1])+math.pi/2 if road else 0
            pole('OSM_Node',xy,angle,finite_num(t.get('height'),6.5,2,20))
            mapped.append(xy);stats['mapped_poles']+=1
            continue
        # A crossing position does not alone verify zebra paint.
        markings=t.get('crossing:markings','')
        zebra=markings in {'zebra','zebra:paired'} or t.get('crossing')=='zebra'
        if (not zebra and markings not in {'yes','lines'}) or not road:
            continue
        d,tx,ty,w,roadtag=road
        nx,ny=-ty,tx
        if d>max(3.0,w*.48): continue
        span=min(15.,w*.90)
        n=min(14,max(3,math.floor(span/.68)))
        # Generic marked crossings are paired boundary strokes, not asserted zebra stripes.
        for i in range(n if zebra else 2):
            delta=(i+.5-n*.5)*span/n
            coord=((-1.20,-.18),(1.20,-.18),(1.20,.18),(-1.20,.18)) if zebra else tuple(
                ((2*i-1)*1.20+s,j) for s,j in ((-.11,-span*.5),(.11,-span*.5),(.11,span*.5),(-.11,span*.5)))
            offset=delta if zebra else 0
            cross=[(x+tx*s+nx*(offset+j),y+ty*s+ny*(offset+j)) for s,j in coord]
            coords=[(px,py,deck(roadtag,px,py)+.075) for px,py in cross]
            face('Marking','MappedZebra' if zebra else 'MarkedCrossing_PatternUnknown','White' if zebra else 'MarkingUnknown',coords)
        stats['crossings_with_marking_evidence']+=1
    lamp_bins=defaultdict(list)
    for x,y in mapped:
        lamp_bins[math.floor(x/19),math.floor(y/19)].append((x,y))
    for _,pts,ms,w in lit:
        end=ms[-1]
        for k,s in enumerate(range(19,int(end)-9,35)):
            x,y,tx,ty=at(pts,ms,s)
            sign=1 if k%2==0 else -1
            d=w*.50+1.1
            p=(x-sign*ty*d,y+sign*tx*d)
            ix,iy=math.floor(p[0]/19),math.floor(p[1]/19)
            if any(math.dist(other,p)<18 for i in range(ix-1,ix+2) for j in range(iy-1,iy+2)
                   for other in lamp_bins[i,j]):
                continue
            lamp_bins[ix,iy].append(p)
            pole('LitWay_Estimate',p,math.atan2(-sign*tx,sign*ty),6.5)
            stats['estimated_poles']+=1

    targets=defaultdict(list)
    for (cat,what,palette,tx,ty),(v,f,_) in sorted(batches.items()):
        n=f'{cat}_{what}_{palette}_{tx}_{ty}'
        mesh=bpy.data.meshes.new(n)
        mesh.from_pydata(v,[],f)
        if cat in {'Surface','Marking','Underground'}:
            for polygon in mesh.polygons:polygon.use_smooth=True
        mesh.update()
        obj=bpy.data.objects.new(n,mesh)
        collections[cat].objects.link(obj)
        obj.data.materials.append(materials[palette])
        if cat in {'Surface','DeckEdge'}:
            if -1 <= tx <= 0 and -1 <= ty <= 0:
                sector='central'
            else:
                sector=('north' if ty>=0 else 'south')+('west' if tx<0 else 'east')
            targets['road-network-'+sector].append(obj)
        elif cat == 'Underground':
            targets['road-below-grade'].append(obj)
        else:
            targets['road-detail'].append(obj)
    scene['source']='Geofabrik South Korea · © OpenStreetMap contributors · ODbL'
    scene['pbf_sha256']=data['pbf_sha256']
    scene['note']='Markings and lit-way pole distributions are illustrative. OSM poles remain a separate evidence group.'
    scene['stats']=json.dumps(dict(stats),ensure_ascii=False)
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out/'road-detail.blend'),compress=True)
    for name,objs in targets.items():
        bpy.ops.object.select_all(action='DESELECT')
        for obj in objs: obj.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(a.out/(name+'-raw.glb')),export_format='GLB',use_selection=True)
    (a.out/'road-detail-metrics.json').write_text(json.dumps(dict(stats),indent=2)+'\n')
    (a.out/'road-mesh-coverage.json').write_text(json.dumps({'pbf_sha256':data['pbf_sha256'],'ways':coverage},separators=(',',':'))+'\n')
    print(dict(stats))

if __name__=='__main__':
    main()
