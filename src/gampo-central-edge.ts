import {BufferAttribute,Mesh,type BufferGeometry,type Group} from 'three';

export type GampoCentralEdgeProof={
 regional:string;owner:string;regionalSHA256:string;ownerSHA256:string;meshName:string;
 positionCount:number;indexCount:number;remove:number[];sourceIndices:number[];
};
const memo=new WeakMap<Mesh,{original:BufferGeometry;filtered:BufferGeometry;proof:GampoCentralEdgeProof}>();

/** Only the Songtaegyo window's parentless regional side faces can be hidden.
 * Regional fallback is restored when the locally authoritative pavement is absent. */
export function syncGampoCentralEdge(proof:GampoCentralEdgeProof|null,layers:ReadonlyMap<string,Group>,networkVisible:boolean):boolean{
 if(!proof)return false;
 const parent=layers.get(proof.regional),owner=layers.get(proof.owner);
 const edge=parent?.getObjectByName(proof.meshName);
 if(!(edge instanceof Mesh))return false;
 const cached=memo.get(edge);
 const eligible=networkVisible&&parent?.visible===true&&owner?.visible===true&&
  parent.userData.gampoCentralEdgeSHA===proof.regionalSHA256&&owner.userData.gampoCentralEdgeSHA===proof.ownerSHA256;
 if(!eligible||cached&&cached.proof!==proof){
  if(cached)edge.geometry=cached.original;
  return false;
 }
 if(cached){edge.geometry=cached.filtered;return true;}
 const original=edge.geometry,index=original.getIndex();
 if(!index||original.groups.length>1||index.count!==proof.indexCount||
  original.getAttribute('position')?.count!==proof.positionCount)return false;
 if(!(index.array instanceof Uint16Array||index.array instanceof Uint32Array))return false;
 const omit=new Set(proof.remove);
 if(omit.size!==12||proof.remove.length!==12||proof.sourceIndices.length!==36)return false;
 for(let k=0;k<proof.remove.length;k++){
  const i=proof.remove[k];
  if(!Number.isSafeInteger(i)||i<0||i>=index.count/3)return false;
  for(let j=0;j<3;j++)if(index.getX(3*i+j)!==proof.sourceIndices[3*k+j])return false;
 }
 const clipped=index.array instanceof Uint32Array?new Uint32Array(index.count-36):new Uint16Array(index.count-36);
 for(let i=0,j=0;i<index.count;i+=3)if(!omit.has(i/3)){
  clipped[j++]=index.getX(i);clipped[j++]=index.getX(i+1);clipped[j++]=index.getX(i+2);
 }
 const filtered=original.clone();
 filtered.clearGroups();
 filtered.setIndex(new BufferAttribute(clipped,1));
 memo.set(edge,{original,filtered,proof});
 edge.geometry=filtered;
 return true;
}
