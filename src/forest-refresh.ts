import {crownKey,crownProfile,standAnchor,type Canopy,type TreeSample} from './gyeongju-forest-data.ts';

/** Partition a distance-sorted active set without changing the order within each tier. */
export function partitionForestDetail(active:readonly TreeSample[],primaryKeys:ReadonlySet<string>,
  field:Canopy,x:number,y:number,nearRadius:number){
  const shrub:TreeSample[]=[],under:TreeSample[]=[],near:TreeSample[]=[];
  // Adjacent crowns share the same deterministic 2×2 medium stand anchor.
  // Cache empty blocks as well; no camera- or world-dependent state escapes this refresh.
  const mediumKeys=new Map<string,string|null>();
  const nearD2=nearRadius**2;
  for(const tree of active){
    const key=crownKey(tree);
    let ground=false;
    if(!primaryKeys.has(key)){
      const i=2*Math.floor((tree.x-field.x0)/field.cell/2);
      const j=2*Math.floor((tree.y-field.y0)/field.cell/2);
      const cell=i+':'+j;
      let medium=mediumKeys.get(cell);
      if(medium===undefined){
        const anchor=standAnchor(field,i,j,2);
        medium=anchor?crownKey(anchor):null;
        mediumKeys.set(cell,medium);
      }
      ground=medium!==key;
    }
    const close=nearD2>0&&(tree.x-x)**2+(tree.y-y)**2<nearD2;
    if(!ground&&!close)continue;
    const {layer}=crownProfile(tree);
    if(ground)(layer==='shrub'?shrub:under).push(tree);
    if(close&&layer==='canopy')near.push(tree);
  }
  return {shrub,under,near};
}
