import type {Group} from 'three';
const HOST='gyeongju-expressways.glb',FURNITURE='gyeongju-expressway-furniture.glb';
export const expresswayPaint=/^Expressway_Marking_(?:1|20|65)(?:_|$)/;
const hostPaint=/^Expressway_Marking_(?:1|20|65)$/;
export const route65Furniture=/^Expressway_(?:Marking_65_(?:edge|lane)|Guard_(?:Bridge|Ramp|Slope)_65_(?:metal|base))$/;

export function expresswayFurnitureReady(layers:ReadonlyMap<string,Group>,verified:boolean){
 const host=layers.get(HOST),overlay=layers.get(FURNITURE);
 if(!host||!overlay||!verified)return false;
 return ['1','20','65'].every(route=>host.getObjectByName('Expressway_Marking_'+route)
 &&['edge','lane'].every(kind=>overlay.getObjectByName('Expressway_Marking_'+route+'_'+kind)));
}
export function expresswayHostMark(node:string,parent:string|undefined){
 return hostPaint.test(node)||parent!==undefined&&hostPaint.test(parent);
}
export function expresswayFurnitureFeature(node:string,parent:string|undefined){
 return (parent?.startsWith('Expressway_')?parent:node).replace(/_tile_\d+$/,'');
}
