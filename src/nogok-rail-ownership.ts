import { Group, Mesh, BufferAttribute, BufferGeometry } from 'three';

export type NogokProof = {
 regionalRailName: string;
 regionalRailVertexCount: number;
 regionalIndexCount: number;
 replacedFaceIds: number[];
 replacedIndices: number[];
};

const cuts=new WeakMap<Mesh,{original:BufferGeometry;clipped:BufferGeometry}>();
/** Restore the original if its exact near-site replacement is unmounted. */
export function setNogokRailReplacement(regional:Group, proof:NogokProof, active:boolean):boolean {
 const mesh=regional.getObjectByName(proof.regionalRailName);
 if(!(mesh instanceof Mesh))return false;
 const memo=cuts.get(mesh);
 if(memo){
  mesh.geometry=active?memo.clipped:memo.original;
  return true;
 }
 if(!active)return true;
 const original=mesh.geometry,idx=original.getIndex();
 const positions=original.getAttribute('position');
 if(!idx||idx.count!==proof.regionalIndexCount||positions?.count!==proof.regionalRailVertexCount)return false;
 const faces=proof.replacedFaceIds, given=proof.replacedIndices;
 if(new Set(faces).size!==38||faces.length!==38||given.length!==faces.length*3)return false;
 for(let k=0;k<faces.length;k++){
  const face=faces[k];
  if(!Number.isInteger(face)||face<0||face>=idx.count/3)return false;
  for(let j=0;j<3;j++)if(idx.getX(face*3+j)!==given[k*3+j])return false;
 }
 const remove=new Set(faces), filtered=[];
 for(let i=0;i<idx.count/3;i++)if(!remove.has(i))filtered.push(idx.getX(i*3),idx.getX(i*3+1),idx.getX(i*3+2));
 const clipped=original.clone();
 clipped.clearGroups();
 clipped.setIndex(new BufferAttribute(idx.array instanceof Uint32Array?new Uint32Array(filtered):new Uint16Array(filtered),1));
 cuts.set(mesh,{original,clipped});
 mesh.geometry=clipped;
 return true;
}
