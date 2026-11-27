import {BufferAttribute,Mesh,type Group,type BufferGeometry} from 'three';
type Proof={route:string;owner:string;mesh:string;positionCount:number;indexCount:number;
  ownerSHA256:string;sourceSHA256:string;removeTriangles:number[]};
const applied=new WeakMap<Mesh,{base:BufferGeometry;filtered:BufferGeometry}>();

/** Switch only a verified subset of the exact older overlaid strip. Losing a
 * tile or digest restores its unchanged fallback, never clips the new owner. */
export function syncBirdparkRoadOwnership(proof:Proof|null, layers:ReadonlyMap<string,Group>, allRoadTilesReady:boolean){
 if(!proof)return false;
 const source=layers.get(proof.route),owner=layers.get(proof.owner);
 const mesh=source?.getObjectByName(proof.mesh);
 if(!(mesh instanceof Mesh))return false;
 const cached=applied.get(mesh);
 const ok=allRoadTilesReady&&owner?.visible===true&&source?.userData.birdparkRoadSHA256===proof.sourceSHA256&&
   owner.userData.birdparkRoadSHA256===proof.ownerSHA256;
 if(!ok){
   if(cached)mesh.geometry=cached.base;
   return false;
 }
 if(cached){mesh.geometry=cached.filtered;return true;}
 const geo=mesh.geometry,i=geo.index;
 if(!i||geo.groups.length>1||i.count!==proof.indexCount||geo.getAttribute('position').count!==proof.positionCount||
    i.count%3||proof.removeTriangles.length===0||proof.removeTriangles.length>i.count/3*.18)return false;
 const removed=new Set(proof.removeTriangles);
 if(removed.size!==proof.removeTriangles.length||[...removed].some(t=>!Number.isInteger(t)||t<0||t>=i.count/3))return false;
 const raw=i.array;
 const clipped=raw instanceof Uint32Array?new Uint32Array(i.count-3*removed.size):new Uint16Array(i.count-3*removed.size);
 for(let v=0,k=0;v<i.count;v+=3)if(!removed.has(v/3)){
   clipped[k++]=i.getX(v);clipped[k++]=i.getX(v+1);clipped[k++]=i.getX(v+2);
 }
 // Keep POSITION/normal/material/UVs unchanged; geometry is an index-only variant.
 const filtered=geo.clone();filtered.setIndex(new BufferAttribute(clipped,1));filtered.clearGroups();
 applied.set(mesh,{base:geo,filtered});mesh.geometry=filtered;return true;
}
