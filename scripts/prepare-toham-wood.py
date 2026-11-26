"""Place only the supported cap, with no view or global forest mutations if the GLB fails."""
from pathlib import Path
from difflib import unified_diff
import sys
R=Path(sys.argv[1])
def edit(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
for f in ('vite.config.ts','src/main.ts'):
 a=(R/f).read_text();s=a
 if f=='vite.config.ts':
  s=edit(s,'const danseokHillData=bytes',"""const tohamWoodyData=bytes('./src/toham-woody-places.json');
const tohamWoodyPlaces=tohamWoodyData&&bytes('./assets/toham-woody-slope.glb')
  ? JSON.parse(tohamWoodyData.toString('utf8')) as {id:string;detail:string;frameDirection:[number,number,number]}[]:[];
for(const place of tohamWoodyPlaces)detail([place.id],'toham-woody-slope.glb',5,place.detail,false,place.frameDirection);
const danseokHillData=bytes""")
  s=edit(s,'...danseokHillPlaces,','...danseokHillPlaces,...tohamWoodyPlaces,')
 else:
  s="import {createTohamWoodyLod} from './toham-woody-lod';\nimport tohamWoodyForestFootprints from './toham-woody-forest-footprints.json';\n"+s
  s=edit(s,'const danseokHill=createDanseokHillLod();','const danseokHill=createDanseokHillLod();\nconst tohamWoody=createTohamWoodyLod();')
  s=edit(s,'      const hill=danseokHill.update(camera);',"""      const woody=tohamWoody.update(camera);
      if(woody){
        const key=woody.join('/');
        if(map.dataset.tohamWoodyLayers!==key)map.dataset.tohamWoodyLayers=key;
      }
      const hill=danseokHill.update(camera);""")
  s=edit(s,"      if(spec.asset==='danseok-hill-wood-edge.glb'){\n        danseokHill.install(model);", """      if(spec.asset==='toham-woody-slope.glb')tohamWoody.install(model);
      if(spec.asset==='danseok-hill-wood-edge.glb'){
        danseokHill.install(model);""")
  s=edit(s,"      if(spec.asset==='danseok-hill-wood-edge.glb'&&forest){","""      if(spec.asset==='toham-woody-slope.glb'&&forest){
        forest.setLocalPlantingPolygons('toham-woody-slope',tohamWoodyForestFootprints);
        map.dataset.tohamWoodyForest='ready';
      }
      if(spec.asset==='danseok-hill-wood-edge.glb'&&forest){""")
  s=edit(s,"      if(spec.asset==='danseok-hill-wood-edge.glb')map.dataset.danseokHillForest='fallback';","""      if(spec.asset==='toham-woody-slope.glb')map.dataset.tohamWoodyForest='fallback';
      if(spec.asset==='danseok-hill-wood-edge.glb')map.dataset.danseokHillForest='fallback';""")
  s=edit(s,"        if(mounted.has('danseok-hill-wood-edge.glb')){","""        if(mounted.has('toham-woody-slope.glb')){
          forest.setLocalPlantingPolygons('toham-woody-slope',tohamWoodyForestFootprints);
          map.dataset.tohamWoodyForest='ready';
        }
        if(mounted.has('danseok-hill-wood-edge.glb')){""")
 print(''.join(unified_diff(a.splitlines(True),s.splitlines(True),'a/'+f,'b/'+f)),end='')
