import type {Group,Mesh} from 'three';
type Polygons=readonly {outer:readonly (readonly number[])[];holes:readonly (readonly (readonly number[])[])[]}[];
type Forest={
  setLocalPlantingPolygons:(key:string,polygons:Polygons)=>void;
  clearLocalPlantingPolygons:(key:string)=>void;
};
export const JEONCHON_COAST='gampo-nature-coast.glb';
export const JEONCHON_GROVE='jeonchon-pine-grove-city.glb';
const applied=new WeakSet<Forest>();

/** Never suppress existing procedural trees without both the new grove and its exact coastal terrain. */
export function syncJeonchonPines(mounted:ReadonlyMap<string,Group>,forest:Forest|undefined,polygons:Polygons){
  const asset=mounted.get(JEONCHON_GROVE),terrain=mounted.get(JEONCHON_COAST);
  const ready=!!(asset?.getObjectByName('JeonchonPine_00_Canopy_Bark') as Mesh|undefined)?.isMesh
    &&!!(terrain?.getObjectByName('Terrain_GampoNature_남부') as Mesh|undefined)?.isMesh;
  if(asset)asset.visible=ready;
  if(ready&&forest&&!applied.has(forest)){
    forest.setLocalPlantingPolygons('jeonchon-pine',polygons);applied.add(forest);
  }else if(!ready&&forest&&applied.has(forest)){
    forest.clearLocalPlantingPolygons('jeonchon-pine');applied.delete(forest);
  }
  return ready;
}
