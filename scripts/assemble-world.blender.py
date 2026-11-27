"""Build the editable city in Blender metres, with all sources as named collections."""
import json
import re
import hashlib
import runpy
import sys
from pathlib import Path
from mathutils import Matrix, Vector
import bmesh
import bpy

source_dir,destination=map(Path,sys.argv[sys.argv.index('--')+1:])
destination=destination.resolve()
if destination.suffix.lower()!='.blend':raise ValueError('Output needs the .blend extension')
if destination.exists():raise FileExistsError(destination)
root=Path(__file__).resolve().parent.parent
paths=sorted(source_dir.glob('*.glb'))
assert any(p.stem=='gyeongju' for p in paths),'regional GLB missing'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene['source']='Existing Blender-derived GLBs georeferenced in km. Editable assembly scales them to metres.'
scene['limits']='Ground layers use the same local surface substitution as the viewer.'
names={p.stem for p in paths}
proxy_expected={'gyochon-choi-exterior':82,'gyeongju-bus-terminals-exterior':47,'gyeongju-eupseong-exterior':22,'sorabol-cultural-hall-exterior':22,'hyanggyo-daeseongjeon-exterior':16,'gyeongju-lifelong-family-exterior-city':22,'hwangnam-bread-main-exterior':20}
proxy_ready=set()
if names.intersection(proxy_expected) and 'city-detail' in names:
    with (source_dir/'city-detail.glb').open('rb') as raw:
        head=raw.read(20)
        assert head[:4]==b'glTF' and len(head)==20,'invalid city detail GLB'
        prepared=json.loads(raw.read(int.from_bytes(head[12:16],'little')))
    tags=prepared.get('extras',{})
    live_sha=hashlib.sha256((root/'assets/city-detail.glb').read_bytes()).hexdigest()
    if tags.get('cityOwnerOriginalSha256')==live_sha:
        proxy_ready={name for name,n in proxy_expected.items() if tags.get('cityOwnerExcludedFaceCount',{}).get(name)==n}
    for name in names.intersection(proxy_expected)-proxy_ready:
        print(name+' hidden: regenerate the matching city and precise facade exports together.')
coastal='gampo-nature-coast' in names
coastal_rects=((25200,-5650,25750,-4600),(26780,-1650,27380,-700),(25820,-4540,26150,-4330))
road_tiles={f'road-network-{name}' for name in ('central','northwest','northeast','southwest','southeast')}
have_roads=road_tiles <= names
# Keep the original city/ground visible, but retain hidden overlays as editable
# collections if a user assembles a focused subset without the host GLB.
host_dependency={
    'ryomi-hanok-front':'city-detail',
    'cafe-neung-frontage':'city-detail',
    'misil-cafe-frontage':'city-detail',
    'munhwa-stationery-frontage':'city-detail',
    'hwangnam-sand-storefront':'city-detail',
    'seongdong-market-entrance':'city-detail',
    'hwangnam-civic-exterior-city':'city-detail',
    'cheoksa-north-rock':'gampo',
    'gampo-yongoreum-plaza':'gampo',
    'gampo-barada-frontage':'gampo',
    'najeong-camp-info-exterior-city':'gampo-nature-coast',
    'najeong-campgrounds-city':'gampo-nature-coast',
    'gampo-south-breakwater-lighthouse-city':'gampo',
    'gampo-public-market-exterior-city':'gampo',
    'oryu-pine-strips-city':'gampo-nature-coast',
    'najeong-sand-fringe-city':'gampo-nature-coast',
    'jeonchon-pine-grove-city':'gampo-nature-coast',
    'gampo-yonggul-exterior-city':'gampo-nature-coast',
}
fallback_roads={
    'gyeongju':r'^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|footway|service|pedestrian|living_street)',
    'city-detail':r'^(streets|street-joints)',
    'gampo':r'^간선_중심선',
}
def clip_ground(obj,rect):
    # Match the viewer's X/Z cut in this world’s metre X/Y coordinates.
    x0,y0,x1,y1=rect
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    wm=obj.matrix_world
    inv=wm.inverted()
    for axis,point in ((0,x0),(0,x1),(1,y0),(1,y1)):
        origin=Vector((0,0,0)); origin[axis]=point
        normal=Vector((0,0,0)); normal[axis]=1
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
            dist=1e-7,plane_co=inv@origin,plane_no=(wm.to_3x3().transposed()@normal).normalized(),
            clear_outer=False,clear_inner=False)
    removed=[f for f in bm.faces if
             (co:=wm@f.calc_center_median()).x>x0 and co.x<x1 and y0<co.y<y1]
    if removed:bmesh.ops.delete(bm,geom=removed,context='FACES')
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

ground_joins=json.loads((root/'src/world-ground.json').read_text())
join_rects={p['asset'][:-4]:(1000*p['rect'][0],-1000*p['rect'][3],
    1000*p['rect'][2],-1000*p['rect'][1]) for p in ground_joins}
if 'bulguksa' in names:
    bounds=json.loads((root/'data/bulguksa-footprints.odbl.json').read_text())['blendBounds']
    join_rects['bulguksa']=tuple(bounds)
if 'bulguk-kindergarten-exterior' in names:join_rects['bulguk-kindergarten-exterior']=(2516,2017,2575,2081)
if 'gyeongju-museum-exterior' in names:join_rects['gyeongju-museum-exterior']=(1393,-417,1651,-218)
if 'donggung-wolji' in names:join_rects['donggung-wolji']=(1225,162,1556,455)
if 'yangdong-gwangajeong' in names:join_rects['yangdong-gwangajeong']=(3657,18575,3740,18655)
if 'gameunsa-pagodas' in names:join_rects['gameunsa-pagodas']=(23940,-9390,24075,-9255)
if 'hwarang-village-hall' in names:join_rects['hwarang-village-hall']=(-2981,3143,-2863,3248)
if 'yangnam-columnar-fan-city' in names:join_rects['yangnam-columnar-fan-city']=(23681.2403429,-16358.5603792,24045.2403429,-16066.5603792)
if 'gyeongju-tower-city' in names:join_rects['gyeongju-tower-city']=(7032.1307242,-98.067598,7100.1307242,-30.067598)
if 'bomun-pavilion-exterior' in names:join_rects['bomun-pavilion-exterior']=(7011.309504,974.374932,7099.309504,1028.374932)
if 'tongiljeon-exterior' in names:
    x0,z0,x1,z1=json.loads((root/'data/tongiljeon-exterior-metrics.json').read_text())['terrainCutKm']
    join_rects['tongiljeon-exterior']=(x0*1000,-z1*1000,x1*1000,-z0*1000)
if 'seocheon-left-bank' in names:
    x0,z0,x1,z1=json.loads((root/'src/seocheon-left-bank-cut.json').read_text())
    join_rects['seocheon-left-bank']=(x0*1000,-z1*1000,x1*1000,-z0*1000)
if 'nawon-five-story-pagoda' in names:
    x0,z0,x1,z1=json.loads((root/'data/nawon-five-story-pagoda-metrics.json').read_text())['terrainCutKm']
    join_rects['nawon-five-story-pagoda']=(x0*1000,-z1*1000,x1*1000,-z0*1000)
if 'kim-yusin-tomb-exterior' in names:
    x0,z0,x1,z1=json.loads((root/'data/kim-yusin-tomb-exterior-metrics.json').read_text())['inlayRect']
    join_rects['kim-yusin-tomb-exterior']=(x0*1000,-z1*1000,x1*1000,-z0*1000)
if 'wise-centennial-exterior-city' in names:
    x0,z0,x1,z1=json.loads((root/'src/wise-centennial-inset.json').read_text())
    join_rects['wise-centennial-exterior-city']=(x0*1000,-z1*1000,x1*1000,-z0*1000)
if 'bomun-north-shore' in names:
    x0,z0,x1,z1=json.loads((root/'src/bomun-north-shore-cut.json').read_text())
    join_rects['bomun-north-shore']=(x0*1000,-z1*1000,x1*1000,-z0*1000)
gampo_proxy_expected={'gampo-office':10}
gampo_proxy_ready=set()
if names.intersection(gampo_proxy_expected) and 'gampo' in names:
    with (source_dir/'gampo.glb').open('rb') as raw:
        head=raw.read(20)
        assert head[:4]==b'glTF' and len(head)==20,'invalid Gampo GLB'
        prepared_gampo=json.loads(raw.read(int.from_bytes(head[12:16],'little')))
    tags=prepared_gampo.get('extras',{})
    origin_gampo=root/'assets/gampo.glb'
    if origin_gampo.is_file() and tags.get('cityOwnerOriginalSha256')==hashlib.sha256(origin_gampo.read_bytes()).hexdigest():
        gampo_proxy_ready={name for name,n in gampo_proxy_expected.items() if tags.get('cityOwnerExcludedFaceCount',{}).get(name)==n}
ktx_parts={'ktx-sancheon-power','ktx-sancheon-coach'}
for path in paths:
    if path.stem in ktx_parts:
        continue
    if path.stem=='draken-mugunghwaho':
        helper=runpy.run_path(str(root/'scripts/assemble-draken-train.py'))
        helper['add_draken_train'](path,root)
        continue
    before=set(bpy.data.objects)
    authored=root/'models/gyeongju-world-park.blend'
    if path.stem=='gyeongju-world-park' and authored.is_file():
        with bpy.data.libraries.load(str(authored.resolve())) as (lib,loaded):
            loaded.objects=lib.objects
        added={obj for obj in loaded.objects if obj is not None}
    else:
        bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
        added=set(bpy.data.objects)-before
    collection=bpy.data.collections.new('City · '+path.stem)
    scene.collection.children.link(collection)
    missing_host=host_dependency.get(path.stem)
    if missing_host is not None and missing_host not in names:
        collection.hide_viewport=True
        collection.hide_render=True
        collection['Missing host layer']=missing_host
    if path.stem=='cafe-neung-frontage':
        reference={'city-detail':'73be9a6e635b','road-network-central':'7f6e98440fde'}
        def exact(name,prefix):
            f=root/'assets'/(name+'.glb')
            return name in names and f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest().startswith(prefix)
        if not all(exact(k,v) for k,v in reference.items()):
            collection.hide_viewport=True
            collection.hide_render=True
            collection['Note']='Missing or changed Cafe Neung frontage host'
    if path.stem=='toham-woody-slope':
        collection['Visible foliage tier']='Near, far remains editable but hidden'
    if path.stem=='cheonbuk-community-exterior-city':
        # The preview authoring scene is retained; the assembled city inputs
        # are only the selected subset, not the full deployment road proof.
        collection.hide_viewport=True
        collection.hide_render=True
        collection['Note']='Reference until the selected native road set certifies this envelope'
    if path.stem=='najeong-camp-info-exterior-city':
        marker=source_dir/'najeong-camp-road-proof.json'
        result=json.loads(marker.read_text()) if marker.exists() else {}
        if have_roads and coastal and result.get('certified') is True and result.get('overlap')==0:
            collection['Certified road triangles']=int(result['triangles'])
        else:
            collection.hide_viewport=True
            collection.hide_render=True
            collection['Note']='The authoring mesh remains editable without complete road certification'
    if path.stem in gampo_proxy_expected and path.stem not in gampo_proxy_ready:
        collection.hide_viewport=True
        collection.hide_render=True
        collection['Missing exact footprint']='gampo'
    if path.stem=='road-below-grade':
        # Preserve the ground and underground separately; artists may enable this
        # collection and isolate it for a sectional view.
        collection.hide_viewport=True
        collection.hide_render=True
        collection['note']='Approximate roadbed depths; no survey or tunnel interiors'
    for obj in added:
        for old in tuple(obj.users_collection):old.objects.unlink(obj)
        collection.objects.link(obj)
        if obj.parent not in added:
            obj.matrix_world=Matrix.Scale(1000,4) @ obj.matrix_world
        if path.stem=='gyeongju' and (('gyeongju-toll' in names and re.match(r'^(?:요금소|경주[ _]요금소)[ _]',obj.name)) or
                 ('gyeongju-expressways' in names and re.match(r'^motorway(?:_link)?$',obj.name)) or
                 ('gyeongju-station-exterior' in names and re.match(r'^경주역[ _](?:역동|지붕)[ _]개념',obj.name)) or
                 ('donggung-wolji' in names and re.match(r'^동궁과[ _]월지[ _]',obj.name)) or
                 ('daereungwon-exterior' in names and re.match(r'^대릉원[ _]고분[ _]개념',obj.name))):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='gyeongju' and re.match(r'^경주시[ _]외곽선$',obj.name):
            obj.hide_set(True)
            obj.hide_render=True
        pattern=fallback_roads.get(path.stem)
        if have_roads and pattern and re.match(pattern,obj.name):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='gyeongju'  and ((obj.name.startswith('첨성대_') and 'cheomseongdae' in names) or (obj.name.startswith('월정교_') and 'woljeonggyo' in names) or (re.match(r'^불국사[ _]',obj.name) and 'bulguksa' in names)):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='education-exteriors' and {
                'Education_geunhwa-girls-middle':'geunhwa-middle-exterior',
                'Education_hwangseong-elementary':'hwangseong-elementary-exterior',
                'Education_bulguk-kindergarten':'bulguk-kindergarten-exterior',
                }.get(obj.name) in names:
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='hwangridan-streetfronts' and obj.name=='shop_premium-dance-studio' and 'premium-dance-building' in names:
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='gampo-nature-coast' and 'gampo-yonggul-exterior-city' in names and re.match(r'^RockGrotto_(Saryong|Danyong)$',obj.name):
            obj.hide_set(True)
            obj.hide_render=True
        # Keep both web distance tiers editable but never draw them in the same
        # Blender view; the detailed plants occupy the same roots.
        if path.stem in proxy_expected and path.stem not in proxy_ready:
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='oreung-exterior' and obj.type=='MESH' and (
                obj.name.startswith('OreungPineFar_') or obj.data.name in {'OreungPine_0.001','OreungPine_1.001'}):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='hwangseong-park-woodland' and obj.type=='MESH' and (
                obj.name.startswith('HwangseongFar_') or re.fullmatch(r'Hwangseong_(?:pine|broad|tuft)_[01]\.001',obj.data.name)):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='seocheon-left-bank' and obj.type=='MESH' and (
                obj.name.startswith('SeocheonPlantFar_') or re.fullmatch(r'(?:Reed|Willow)_[01]\.001',obj.data.name)):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='samneung-exterior' and obj.type=='MESH' and (
                obj.name.startswith('SamneungPineFar_') or obj.data.name in {'SamneungPine_0.001','SamneungPine_1.001'}):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='bomun-woodland' and obj.type=='MESH' and (
                obj.name.startswith('BomunWoodlandPineFar_') or obj.data.name in {'BomunWoodlandPine_0.001','BomunWoodlandPine_1.001'}):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='bomun-north-verge' and obj.type=='MESH' and (
                obj.name.startswith('BomunNorthCanopyFar_') or obj.data.name in {'BomunNorthCanopy_0.001','BomunNorthCanopy_1.001'}):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='bukcheon-flower-verge' and obj.type=='MESH' and obj.name.startswith('BukFlowerFar_'):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='toham-woody-slope':
            node=obj
            while node:
                if node.name.startswith(('TohamCoverFar_','TohamFarPrototype_')):
                    obj.hide_set(True)
                    obj.hide_render=True
                    break
                node=node.parent
        if path.stem=='danseok-hill-wood-edge' and obj.type=='MESH' and obj.name.startswith('DanseokRidgeFar_'):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='gwanseong-pine-edge' and obj.type=='MESH' and (
                obj.name.startswith('GwanseongPineFar_') or obj.data.name in {'GwanseongPine_0.001','GwanseongPine_1.001'}):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='east-historic-garden' and obj.type=='MESH' and obj.data.name.startswith('GardenFarPrototype_'):
            obj.hide_set(True)
            obj.hide_render=True
        if 'songdaemal-lighthouse-exterior' in names and (('gampo' not in names and path.stem=='songdaemal-lighthouse-exterior') or
                ('gampo' in names and (path.stem=='gampo' and re.match(r'^송대말등대[ _]',obj.name) or path.stem=='gampo-nature-coast' and obj.name=='RockShelf_Songdaemal'))):
            obj.hide_set(True)
            obj.hide_render=True
if 'terminal-crossing-paint' in names:
    painted=bpy.data.collections['City · terminal-crossing-paint']
    focus=painted.objects.get('terminal-gangbyeon-crossing-focus')
    mode='Central' if have_roads else 'City'
    host_name='road-network-central' if mode=='Central' else 'city-detail'
    original=root/'assets'/f'{host_name}.glb'
    expected=focus.get('Verified'+mode+'Rev') if focus else None
    verified=(host_name in names and original.is_file() and isinstance(expected,str)
              and hashlib.sha256(original.read_bytes()).hexdigest()==expected)
    chosen=painted.objects.get('TerminalPaint_'+mode)
    other=painted.objects.get('TerminalPaint_'+('City' if mode=='Central' else 'Central'))
    if verified and chosen and other:
        for node in [other,*other.children_recursive]:
            node.hide_set(True)
            node.hide_render=True
        painted['Host match']=mode
    else:
        painted.hide_viewport=True
        painted.hide_render=True
        painted['Note']='Withheld without the exact road surface used to author this paint'

if 'gyeongju-sipwonppang-frontage' in names:
    layer=bpy.data.collections['City · gyeongju-sipwonppang-frontage']
    source=bpy.data.collections.get('City · hwangridan-streetfronts')
    old=[o for o in source.objects if o.name=='shop_gyeongju-sipwonppang'] if source else []
    replacement=[o for o in layer.objects if o.name=='gyeongju-sipwonppang-1083-frontage' and o.get('paired_legacy')=='shop_gyeongju-sipwonppang']
    if 'city-detail' in names and len(old)==len(replacement)==1 and len(old[0].children)==30:
        for item in [old[0],*old[0].children_recursive]:
            item.hide_set(True)
            item.hide_render=True
    else:
        layer.hide_viewport=True
        layer.hide_render=True
        layer['Note']='Kept separate when the exact legacy storefront is unavailable'

if 'hwangnam-jjondeugi-sign' in names:
    patch=bpy.data.collections['City · hwangnam-jjondeugi-sign']
    detail_dir=root/'assets'
    spec=json.loads((root/'data/hwangnam-jjondeugi-sign.json').read_text())
    host_file=detail_dir/spec['baseLayer']
    patch_file=detail_dir/'hwangnam-jjondeugi-sign.glb'
    def matching_bytes(file,digest):
        return file.is_file() and hashlib.sha256(file.read_bytes()).hexdigest()==digest
    success=False
    if {'city-detail','hwangridan-streetfronts'} <= names and matching_bytes(host_file,'4b5856d7d8d491efa4d19da7d1cb08867726421c2cd8afec313b501ff69bc2b8') and matching_bytes(patch_file,'800c8aa0f1ee13714d890cf00e417cb227f33fe56212ea5abff66aeb26495f30'):
        old=[o for o in bpy.data.collections['City · hwangridan-streetfronts'].objects if o.name==spec['targetNode']]
        new=[o for o in patch.objects if o.name==spec['patchNode'] and o.get('paired_original')==spec['targetNode'] and str(o.get('osm_way'))==str(spec['osmWay'])]
        if len(old)==len(new)==1 and tuple(round(x,2) for x in old[0].location)==(-112.58,578.48,79.08):
            hits=[]
            for name,proof in spec['legacySignParts'].items():
                matches=[o for o in old[0].children if o.type=='MESH' and o.name.split('.',1)[0]==name
                         and len(o.data.vertices)==proof['positions'] and any(m.name.split('.',1)[0]==proof['material'] for m in o.data.materials)]
                if len(matches)==1:hits.append(matches[0])
            if len(hits)==3:
                for o in hits:
                    o.hide_set(True)
                    o.hide_render=True
                success=True
    if not success:
        patch.hide_viewport=True
        patch.hide_render=True
        patch['Note']='Original photographed storefront retained without verified replacement'

bpy.context.view_layer.update()
if {'gampo-yonggul-exterior-city','gampo-nature-coast'} <= names:
    for obj in bpy.data.collections['City · gampo-nature-coast'].objects:
        if obj.type=='MESH' and obj.name=='Terrain_GampoNature_암벽':
            clip_ground(obj,(25844.747663,-4482.5227984,25952.747663,-4403.5227984))
if 'gampo' in names:
    for tile in road_tiles & names:
        for obj in bpy.data.collections['City · '+tile].objects:
            if obj.type=='MESH' and obj.name.startswith('Surface_'):
                bb=[obj.matrix_world@Vector(p) for p in obj.bound_box]
                if max(p.x for p in bb)>25000 and min(p.x for p in bb)<27375 and max(p.y for p in bb)>-4000 and min(p.y for p in bb)<-1750:
                    clip_ground(obj,(25000,-4000,27375,-1750))
for label in ('gyeongju','city-detail'):
    city_layer=bpy.data.collections.get('City · '+label)
    if not city_layer:continue
    for obj in city_layer.objects:
        if obj.type!='MESH':continue
        if label=='gyeongju' and coastal and ('DSM' in obj.name or re.match(r'^동해[ _]수평면',obj.name)):
            for mask in coastal_rects:clip_ground(obj,mask)
        if label=='gyeongju' and 'DSM' in obj.name:
            for key,rect in [('city-detail',(-850,-330,1120,2390)),('gampo',(25000,-4000,27375,-1750)),*join_rects.items()]:
                if key in names:clip_ground(obj,rect)
        if label=='city-detail' and 'silla-great-bell-city' in names and re.match(r'^(?:terrain|building-facades|flat-roofs|mapped-or-inferred-pitch)',obj.name):
            clip_ground(obj,(71.2116449,918.6195560,95.2116449,944.6195560))
        if label=='city-detail' and 'gyeongju-central-market-city' in names and re.match(r'^(?:building-facades|flat-roofs|mapped-or-inferred-pitch)',obj.name):
            clip_ground(obj,(-461.13,1395.60,-398.11,1403.88))
        if label=='city-detail' and 'old-gyeongju-station-exterior' in names and re.match(r'^(?:building-facades|flat-roofs|mapped-or-inferred-pitch)',obj.name):
            clip_ground(obj,(613.60,1315.68,638.2,1412.90))
        if label=='city-detail' and 'bonghwangdae-exterior' in names and re.match(r'^mapped-tomb-relief[/_]?earth$',obj.name):
            clip_ground(obj,(-72.15,991.49,7.08,1070.58))
        if label=='city-detail' and obj.name.startswith('terrain') and 'woljeonggyo' in names:
            clip_ground(obj,join_rects['woljeonggyo'])
collection=bpy.data.collections.new('City · local terrain joins')
scene.collection.children.link(collection)
for p in ground_joins:
    if p['asset'][:-4] not in names:continue
    x0,z0,x1,z1=p['rect']; nx,nz=p['nx'],p['nz']; hs=p['heights']
    verts=[(1000*(x0+(x1-x0)*i/nx),-1000*(z0+(z1-z0)*j/nz),1000*hs[j*(nx+1)+i])
           for j in range(nz+1) for i in range(nx+1)]
    faces=[]
    for j in range(nz):
        for i in range(nx):
            a=j*(nx+1)+i; b=a+nx+1
            faces.extend(((a,b,b+1),(a,b+1,a+1)))
    mesh=bpy.data.meshes.new(p['asset']+' join')
    mesh.from_pydata(verts,[],faces)
    obj=bpy.data.objects.new(p['asset']+' join',mesh); collection.objects.link(obj)
    rgb=tuple(int(p['color'][i:i+2],16)/255 for i in (1,3,5))
    mat=bpy.data.materials.new(p['asset']+' land')
    mat.diffuse_color=(*(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in rgb),1)
    mesh.materials.append(mat)

boundary=root/'models/gyeongju-admin-boundary-guides.blend'
if boundary.is_file():
    with bpy.data.libraries.load(str(boundary)) as (library,loaded):
        loaded.collections=library.collections
    for region in loaded.collections:
        if region is not None and region.name.startswith('Administrative reference'):
            scene.collection.children.link(region)
            region.hide_viewport=True
            region.hide_render=True

if ktx_parts <= names and 'gyeongju-world-park' in names:
    runpy.run_path(str(root/'scripts/assemble-draken-ktx.py'))['add_draken_ktx'](root,source_dir)

for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            for space in area.spaces:
                if space.type=='VIEW_3D':
                    space.clip_end=450000
                    space.region_3d.view_distance=80000
bpy.context.view_layer.update()
destination.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(destination),compress=True)
print('Editable world:',len(paths),'source layers,',len(bpy.data.objects),'objects')

