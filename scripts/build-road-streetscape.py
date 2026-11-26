"""Model a local OSM-based streetscape as editable Blender meshes (no textures)."""
import bpy
import argparse
from collections import Counter, defaultdict
import gzip
import json
import math
from pathlib import Path
import random
import runpy
import sys
from mathutils import Matrix, Vector

SIGN_WIDTH, SIGN_HEIGHT, SIGN_SHEET = .8, .20, .003
SIGN_RADIUS = .012
SIGNAL_WIDTH, SIGNAL_HEIGHT, LENS_DIAMETER = 1.065, .355, .30
MOTORS = {"primary","secondary","tertiary","unclassified","residential","living_street","service"}
MAIN_NAMES = {"태종로","첨성로","포석로","금성로","원효로","화랑로","원화로","계림로","봉황로","동문로"}
WIDTHS = {"primary":12.5,"secondary":10,"tertiary":7,"unclassified":4,"residential":4.5,
          "living_street":4,"service":3.3,"pedestrian":4,"cycleway":2.1,"footway":1.7,"path":1.4,"track":2.7}
SURFACES = {"asphalt":"Asphalt","paving_stones":"Paving","stone":"Stone","rock":"Stone",
            "compacted":"Gravel","fine_gravel":"Gravel","dirt":"Gravel",
            "concrete":"Concrete","concrete:plates":"Concrete"}
COLORS = {"Asphalt":(.077,.084,.079),"AsphaltAggregate":(.103,.107,.103),"Paving":(.38,.28,.22),
          "PavingLight":(.45,.35,.29),"PavingMid":(.32,.24,.20),"Gravel":(.21,.171,.133),
          "GravelChip":(.28,.234,.19),"Stone":(.36,.35,.33),"Concrete":(.30,.315,.294),
          "GraniteCurb":(.43,.426,.394),"PoleGalvanized":(.28,.345,.352),"PoleBase":(.25,.26,.23),
          "SignalCabinet":(.018,.024,.025),"LensRed":(.67,.014,.012),"LensYellow":(.225,.145,.033),
          "LensGreen":(.042,.18,.095),"PlaqueBlue":(.017,.083,.265),"PlaqueWhite":(.92,.95,.948)}

def width(tags):
    try:
        n=float(str(tags["width"]).removesuffix(" m"))
        if .6<=n<=30.: return n
    except (KeyError, ValueError, TypeError):
        pass
    limit=WIDTHS[tags["highway"]]
    try: limit=max(limit,min(22.,2.95*int(tags.get("lanes",0))+.4))
    except ValueError: pass
    return limit

def atgrade(tags):
    return all(tags.get(k) in {None,"no","false","0"} for k in ("bridge","tunnel","layer"))

def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))

def alpha(r):
    return math.atan2(r[1],r[0])

def normalized(dx,dy):
    d=math.hypot(dx,dy)
    return (dx/d,dy/d) if d>.008 else None

def rounded(w,h,r):
    return [(x+math.cos(math.radians(deg+i*15))*r,y+math.sin(math.radians(deg+i*15))*r)
            for x,y,deg in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270))
            for i in range(7)]

def bank():
    for name,color in COLORS.items():
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*color,1)
        m.use_nodes=True
        bs=m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value=(*color,1)
        bs.inputs["Roughness"].default_value=.38 if name.startswith("Lens") else .83
        if name=="LensRed":
            bs.inputs["Emission Color"].default_value=(.88,.038,.014,1)
            bs.inputs["Emission Strength"].default_value=.55
    return {k:bpy.data.materials[k] for k in COLORS}

def mesh(name, vertices, faces, colors, indices=None):
    m=bpy.data.meshes.new(name)
    m.from_pydata(vertices,[],faces)
    m.update()
    for color in colors: m.materials.append(MATERIAL[color])
    if indices is not None:
        for f,idx in zip(m.polygons,indices): f.material_index=idx
    return m

def box(x,y,z,sx,sy,sz):
    return [(x+dx*sx/2,y+dy*sy/2,z+dz*sz/2)
            for dz in (-1,1) for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))]
BOX=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]

def cylinder(a,b,r,n=12):
    start,end=Vector(a),Vector(b)
    v=(end-start).normalized()
    u=v.cross(Vector((0.,0.,1.)) if abs(v.z)<.94 else Vector((0.,1.,0.))).normalized()
    w=v.cross(u).normalized()
    verts=[tuple(p+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*w))
           for p in (start,end) for i in range(n)]
    faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return verts,faces

class Batch:
    def __init__(self):
        self.verts=[];self.faces=[];self.colors=[];self.indices=[]
    def add(self,coords,faces,color):
        j=len(self.verts)
        self.verts.extend(coords)
        self.faces.extend(tuple(j+i for i in face) for face in faces)
        if color not in self.colors: self.colors.append(color)
        self.indices.extend([self.colors.index(color)]*len(faces))
    def box(self,color,*args):
        self.add(box(*args),BOX,color)
    def tube(self,color,a,b,r,n=12):
        self.add(*cylinder(a,b,r,n),color)
    def data(self,name):
        return mesh(name,self.verts,self.faces,self.colors,self.indices)

def object_at(obj,collection,position,turn=0):
    o=bpy.data.objects.new(obj.name,obj)
    collection.objects.link(o)
    o.location=position
    o.rotation_euler[2]=turn
    return o

def plate_template():
    """Reusable blue plate with true-thickness plate and mesh-extruded white border."""
    batch=Batch()
    outer=rounded(SIGN_WIDTH,SIGN_HEIGHT,SIGN_RADIUS)
    outer2=rounded(SIGN_WIDTH-.016,SIGN_HEIGHT-.016,SIGN_RADIUS-.006)
    n=len(outer)
    def layer(points,depth): return [(x,depth,y) for x,y in points]
    face=tuple(reversed(range(n)))
    batch.add(layer(outer,-SIGN_SHEET/2)+layer(outer,SIGN_SHEET/2),
              [face,tuple(range(n,n*2)),*((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))],"PlaqueBlue")
    for offset in [-.0019,.0019]:
        batch.add(layer(outer,offset)+layer(outer2,offset),
                  [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],"PlaqueWhite")
    return batch.data("Kit · Korean road-name plate")

def plaque_text(label,roman,font,cache):
    key=(label,roman)
    if key in cache: return cache[key]
    batch=Batch()
    for desc,h,z in ((label,.092,.024),(roman,.050,-.049)):
        curve=bpy.data.curves.new(desc,"FONT")
        curve.body=desc
        curve.font=font
        curve.align_x="CENTER"
        curve.align_y="CENTER"
        curve.resolution_u=3
        curve.extrude=.008
        obj=bpy.data.objects.new(desc,curve)
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.update()
        evaluated=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        geometry=evaluated.to_mesh()
        points=[v.co.copy() for v in geometry.vertices]
        pfaces=[tuple(p.vertices) for p in geometry.polygons]
        if not points or not pfaces: raise ValueError(f"Font cannot render {desc}")
        xs=[v.x for v in points]; ys=[v.y for v in points]
        span=max(xs)-min(xs)
        scale=min(.70/span,h/max(.1,max(ys)-min(ys)))
        midy=(min(ys)+max(ys))*.5
        midx=(min(xs)+max(xs))*.5
        for side in [-1,1]:
            coords=[((v.x-midx)*scale*(-side),side*(.0025+v.z*.002),z+(v.y-midy)*scale) for v in points]
            batch.add(coords,pfaces if side<0 else [tuple(reversed(f)) for f in pfaces],"PlaqueWhite")
        evaluated.to_mesh_clear()
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(curve)
    cache[key]=batch.data("Glyph mesh · "+label)
    return cache[key]

def signal_head():
    """Shared statutory horizontal three-light envelope and lens diameter."""
    basket=Batch()
    basket.box("SignalCabinet",0,0,0,SIGNAL_WIDTH,.164,SIGNAL_HEIGHT)
    for i,col in enumerate(("LensRed","LensYellow","LensGreen")):
        d=(i-1)*.355
        basket.tube("SignalCabinet",(d,-.081,0),(d,-.091,0),.168,20)
        basket.tube(col,(d,-.091,0),(d,-.106,0),LENS_DIAMETER/2,24)
        # Visor is an upper half-cylinder with front rim and wall thickness.
        rows=[(d+math.cos(i*math.pi/12)*r,y,math.sin(i*math.pi/12)*r)
              for y,r in ((-.089,.166),(-.25,.165),(-.25,.15),(-.089,.154)) for i in range(13)]
        faces=[(j*13+i,j*13+i+1,((j+1)%4)*13+i+1,((j+1)%4)*13+i)
               for j in range(4) for i in range(12)]
        basket.add(rows,faces,"SignalCabinet")
    return basket.data("Kit · Korean 1.065m horizontal three-light head")

def polyline_sampler(points):
    dist=[0]
    for a,b in zip(points,points[1:]): dist.append(dist[-1]+math.dist(a,b))
    def sample(s):
        from bisect import bisect_right
        n=max(0,min(len(points)-2,bisect_right(dist,s)-1))
        a,b=points[n:n+2]
        l=max(.001,dist[n+1]-dist[n])
        u=max(0,min(1.,(s-dist[n])/l))
        tx,ty=(b[0]-a[0])/l,(b[1]-a[1])/l
        return a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]),tx,ty
    return dist[-1],sample

def mesh_slabs(road,lo,hi,lateral,band,thickness,sample,level,batch,color,lift):
    """Closed cross sections retain a bottom and two shoulders at every sample."""
    n=max(1,math.ceil((hi-lo)/1.1))
    verts=[]
    for j in range(n+1):
        x,y,tx,ty=sample(lo+(hi-lo)*j/n)
        for shift,dz in ((-band/2,0),(band/2,0),(band/2,-thickness),(-band/2,-thickness)):
            px,py=x-ty*(lateral+shift),y+tx*(lateral+shift)
            verts.append((px,py,level(px,py)+lift+dz))
    faces=[(0,1,2,3),tuple(range(4*n+3,4*n-1,-1))]
    faces.extend((j*4+i,(j+1)*4+i,(j+1)*4+(i+1)%4,j*4+(i+1)%4)
                 for j in range(n) for i in range(4))
    batch.add(verts,faces,color)

def add_scene(a):
    root=a.repo
    data=read(a.snapshot)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global MATERIAL
    MATERIAL=bank()
    ground_api=runpy.run_path(str(root/"scripts/road-ground.py"))
    grid=read(root/"data/gyeongju-scene.json.gz")["grid"]
    def fallback(x,y):
        hs=grid["heights"]
        c=max(0.,min(len(hs[0])-1.000001,(x-grid["x"])/grid["step"]))
        r=max(0.,min(len(hs)-1.000001,(y-grid["y"])/grid["step"]))
        i,j=int(c),int(r)
        u,v=c-i,r-j
        a,b,d,e=hs[j][i],hs[j][i+1],hs[j+1][i],hs[j+1][i+1]
        return 2*(a+(b-a)*u+(e-b)*v if u>=v else a+(e-d)*u+(d-a)*v)
    ground=ground_api["make_level"](a.terrain,root/"src/world-ground.json",fallback)
    roadtrees={}
    for p in sorted(a.terrain.glob("road-network-*.glb")):
        roadtrees[p.stem]=ground_api["from_asset"](p,lambda n:True)
    city_roads=ground_api["from_asset"](a.terrain/"city-detail.glb",lambda n:n.startswith("streets"))
    regional=ground_api["from_asset"](a.terrain/"gyeongju.glb",lambda n:n.startswith(("primary","secondary","tertiary","residential","unclassified","service","footway","pedestrian","living_street")))
    down=Vector((0,0,-1))
    def top(x,y):
        z=ground(x,y)
        expected=z+.39
        def near(tree):
            hit=tree.ray_cast((x,y,expected+1),down,1.45)[0]
            if hit and hit.z>z+.08:return hit.z
        candidates=[v for tr in roadtrees.values() if (v:=near(tr)) is not None]
        # Clear high crossings: never put asphalt over a bridge deck.
        if candidates:return max(candidates)
        for tr in [city_roads,regional]:
            if (h:=near(tr)) is not None:return h
        return expected
    scene=bpy.context.scene
    scene.unit_settings.system="METRIC"
    scene["note"]="Experimental public-map streetscape: signposts/poles and finished surfacing locations approximate."
    coll={}
    for key,label in (("signs","01 · Shared mesh road-name signs"),("lights","02 · Mapped signal intersections"),
                      ("ground","03 · Asphalt, paver, concrete and curb solids")):
        coll[key]=bpy.data.collections.new(label)
        scene.collection.children.link(coll[key])

    roads=[(i,t,n,p) for i,t,n,p in data["ways"] if atgrade(t) and len(p)>1]
    onnode=defaultdict(list)
    sectors=defaultdict(list)
    for way in roads:
        _,t,ns,pts=way
        if t["highway"] not in MOTORS:continue
        for k in range(len(ns)-1):
            n1,n2=ns[k:k+2]
            p1,p2=pts[k:k+2]
            if not normalized(p2[0]-p1[0],p2[1]-p1[1]):continue
            item=(way,p1,p2)
            if n1!=n2:
                onnode[n1].append(item);onnode[n2].append(item)
            x,y=(p1[0]+p2[0])/2,(p1[1]+p2[1])/2
            sectors[(math.floor(x/32),math.floor(y/32))].append(item)

    def segdist(p,q,r):
        dx,dy=r[0]-q[0],r[1]-q[1]
        u=max(0,min(1,((p[0]-q[0])*dx+(p[1]-q[1])*dy)/(dx*dx+dy*dy)))
        return math.dist(p,(q[0]+u*dx,q[1]+u*dy))
    def clear(p):
        k,l=math.floor(p[0]/32),math.floor(p[1]/32)
        return min([segdist(p,q,r)-width(w[1])*.5 for x in range(k-1,k+2) for y in range(l-1,l+2)
                    for w,q,r in sectors[x,y]] or [0.])

    # Merge sets of approach tags whose nodes lie within the same intersection.
    groups=[]
    for n,xy,t in data["signalNodes"]:
        matches=[g for g in groups if any(math.dist(xy,v[1])<16 for v in g)]
        points=[(n,xy,t)]
        for old in matches: points.extend(old); groups.remove(old)
        groups.append(points)
    lights_meta=[]
    plate=plate_template()
    head=signal_head()
    font=bpy.data.fonts.load(str(a.font.resolve()),check_existing=True)
    wording={}
    sign_meta=[]
    site_used={}
    def candidate(center,dx,dy,w):
        opts=[]
        for approach in (-1,1):
            for side in (-1,1):
                for run in (5.,9.,13.,17.):
                    for offset in (.9,1.7,2.8):
                        lat=w/2+offset
                        p=(center[0]+approach*run*dx-side*lat*dy,center[1]+approach*run*dy+side*lat*dx)
                        dist=clear(p)
                        if dist>.15:opts.append((math.dist(center,p)-dist*.18,p,side,approach))
        if not opts:return
        return min(opts)[1:]

    for group in groups:
        nodes=[g[0] for g in group]
        center=tuple(sum(g[1][i] for g in group)/len(group) for i in (0,1))
        available=[item for id in nodes for item in onnode[id]]
        if not available:continue
        order=sorted(available,key=lambda item:(-width(item[0][1]),item[0][0],item[1]))
        road,p,q=order[0]
        unit=normalized(q[0]-p[0],q[1]-p[1])
        hit=candidate(center,*unit,width(road[1]))
        if not hit:continue
        (x,y),side,approach=hit
        dx,dy=unit
        height=ground(x,y)
        z=h=height+5.30
        reach=min(7.5,max(1.9,width(road[1])*.62))
        end=(x+dy*side*reach,y-dx*side*reach)
        batch=Batch()
        batch.tube("PoleBase",(x,y,height-.03),(x,y,height+.15),.24,12)
        batch.tube("PoleGalvanized",(x,y,height),(x,y,z+.16),.125,14)
        batch.tube("PoleGalvanized",(x,y,z),(end[0],end[1],z),.073,12)
        batch.tube("PoleGalvanized",(x,y,z-.93),(x+(end[0]-x)*.37,y+(end[1]-y)*.37,z),.040,10)
        support=object_at(batch.data("Signal support · OSM "+str(min(nodes))),coll["lights"],(0,0,0))
        support["osm_nodes"]=",".join(str(i) for i in nodes)
        # Orient lens face along the approach axis; a single example rig, not a real orientation.
        facing=alpha((dx*approach,dy*approach))+math.pi*.5
        object_at(head,coll["lights"],(end[0],end[1],z-.25),facing)
        lights_meta.append(dict(nodes=sorted(nodes),anchor=[round(c,3) for c in center],
                                pole=[round(x,3),round(y,3),round(height,3)]))
        names={}
        for w,p,q in order:
            t=w[1]
            name=t.get("name");en=t.get("name:en")
            if name in MAIN_NAMES and en:names.setdefault(name,(w,p,q))
        for name,(w,p,q) in names.items():
            if any(math.dist(center,c)<180 for c in site_used.get(name,[])):continue
            dx,dy=normalized(q[0]-p[0],q[1]-p[1])
            spot=candidate(center,dx,dy,width(w[1]))
            if not spot:continue
            (px,py),side,approach=spot
            if math.dist((px,py),(x,y))<1.2:
                qx,qy=px+dx*approach*1.6,py+dy*approach*1.6
                if clear((qx,qy))<.15:continue
                px,py=qx,qy
            level=ground(px,py)
            position=(px,py,level+2.39)
            turn=alpha((dx,dy))
            pbox=Batch()
            pbox.tube("PoleBase",(px,py,level-.035),(px,py,level+.09),.127,10)
            pbox.tube("PoleGalvanized",(px,py,level),(px,py,level+2.292),.043,12)
            object_at(pbox.data("Road plaque support · "+name),coll["signs"],(0,0,0))
            body=object_at(plate,coll["signs"],position,turn)
            body["osm_way"]=w[0];body["name_ko"]=name;body["name_roman"]=w[1]["name:en"]
            object_at(plaque_text(name,w[1]["name:en"],font,wording),coll["signs"],position,turn)
            sign_meta.append(dict(way=w[0],name=name,roman=w[1]["name:en"],
                              junction_nodes=sorted(nodes),pole=[round(px,3),round(py,3),round(level,3)]))
            site_used.setdefault(name,[]).append(center)

    # Curated and bounded tagged lengths: reserve clearance around junctions and only work with source surfaces.
    totals=Counter()
    materials=defaultdict(list)
    cases=[]
    for ident,t,ns,pts in roads:
        material=SURFACES.get(t.get("surface"))
        if not material:continue
        length,sampler=polyline_sampler(pts)
        name=t.get("name")
        if length<13 or not (-850<(pts[0][0]+pts[-1][0])/2<1120 and -330<(pts[0][1]+pts[-1][1])/2<2390):
            continue
        if material=="Asphalt" and name not in MAIN_NAMES:continue
        score=(min(110.,length),ident)
        materials[material].append((score,ident,t,pts,length,sampler))
    chips={"Asphalt":"AsphaltAggregate","Gravel":"GravelChip","Stone":"PavingLight"}
    cap={"Asphalt":22,"Concrete":6,"Paving":9,"Stone":3,"Gravel":7}
    road_batch=Batch()
    for material,items in materials.items():
        for _,ident,t,pts,length,sampler in sorted(items,reverse=True)[:cap[material]]:
            rw=width(t)
            nmax={"Asphalt":65,"Paving":35,"Concrete":35,"Gravel":34,"Stone":30}[material]
            mid=length*.5
            half=min(nmax/2,max(1.,length*.5-5.4))
            start,end=mid-half,mid+half
            if end-start<3: continue
            rng=random.Random(ident)
            cases.append(dict(way=ident,surface=t["surface"],material=material,
                              name=t.get("name"),span=round(end-start,2)))
            totals["surfaces"]+=1
            totals[material]+=1
            for side in (-1,1):
                offset=side*(rw/2-(.28 if material=="Asphalt" else min(.4,rw*.23)))
                # Asphalt details follow the outer shoulder so new meshes do not mask existing avenue lane paint.
                if material=="Asphalt":
                    mesh_slabs(ident,start,end,offset,.52,.10,sampler,top,road_batch,material,.019)
                    if t["highway"] in {"primary","secondary","tertiary"}:
                        for i in range(max(1,int((end-start)/1.8))):
                            l=start+i*1.8; h=min(l+1.76,end)
                            xx,yy,tx,ty=sampler((l+h)*.5)
                            px,py=xx-side*ty*(rw/2+.30),yy+side*tx*(rw/2+.30)
                            if clear((px,py))<.13:continue
                            mesh_slabs(ident,l,h,side*(rw/2+.30),.22,.20,sampler,top,road_batch,"GraniteCurb",.16)
                            totals["curbBlocks"]+=1
                elif side==1:
                    mesh_slabs(ident,start,end,0,rw*.89,.11,sampler,top,road_batch,material,.025)
                    if material=="Paving":
                        for row in range(max(1,int((end-start)/.47))):
                            s=start+(.235+row*.47)
                            count=max(2,int(rw*.87/.33))
                            for col in range(count):
                                lateral=(col+.5+(row%2)*.23)*.33-(count*.33)/2
                                if abs(lateral)+.16>rw*.45:continue
                                color=["Paving","PavingMid","PavingLight"][rng.randrange(3)]
                                mesh_slabs(ident,s-.20,s+.20,lateral,.31,.051,sampler,top,road_batch,color,.069)
                                totals["pavingBlocks"]+=1
                if material in chips:
                    for j in range(max(8,int((end-start)*4))):
                        s=rng.uniform(start,end)
                        x,y,tx,ty=sampler(s)
                        d=offset+rng.uniform(-.21,.21) if material=="Asphalt" else rng.uniform(-rw*.42,rw*.42)
                        xx,yy=x-ty*d,y+tx*d
                        r=rng.uniform(.025,.07)
                        zz=top(xx,yy)+(.022 if material=="Asphalt" else .027)
                        road_batch.add([(xx-r,yy-r,zz),(xx+r,yy-r,zz),(xx,yy+r,zz),(xx,yy,zz+r*.31)],
                          [(0,2,1),(0,1,3),(1,2,3),(2,0,3)],chips[material])
                        totals["aggregate"]+=1
    object_at(road_batch.data("Road section solids and granular mesh"),coll["ground"],(0,0,0))

    # Asset Browser recognises the shared mesh data; no duplicate editable instances across intersections.
    for proto in [plate,head,*wording.values()]:
        proto.use_fake_user=True
        proto.asset_mark()

    audit={"sourceSignals":len(data["signalNodes"]),"signalClusters":len(groups),
           "signalAssemblies":lights_meta,"roadPlaques":sign_meta,"surfaceSamples":cases,
           "meshCounts":dict(totals),"groups":{k:len(g.objects) for k,g in coll.items()},
           "plate":[SIGN_WIDTH,SIGN_HEIGHT,SIGN_SHEET],"lights":[SIGNAL_WIDTH,SIGNAL_HEIGHT,LENS_DIAMETER]}
    a.stats.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n")
    scene["render_anchors"]=json.dumps(lights_meta)
    bpy.ops.wm.save_as_mainfile(filepath=str(a.blend.resolve()),compress=True)
    bpy.ops.object.select_all(action="SELECT")
    for o in scene.objects:
        o.matrix_world=Matrix.Scale(.001,4)@o.matrix_world
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(a.glb.resolve()),export_format="GLB",use_selection=True,
                             export_apply=False,export_extras=True)
    print({k:len(v) if isinstance(v,list) else v for k,v in audit.items()})

if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ("repo","terrain","snapshot","font","blend","glb","stats"):
        cli.add_argument("--"+name, type=Path, required=True)
    add_scene(cli.parse_args(sys.argv[sys.argv.index("--")+1:]))
