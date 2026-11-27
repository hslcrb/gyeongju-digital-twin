import {DynamicDrawUsage,Group,InstancedMesh,type BufferGeometry,type Material} from 'three';

/** Persist the GPU upload objects across camera moves. Only allocate on first
 * use or growth. Each distinct geometry/material state still needs a draw. */
export function createForestInstanceBatches(){
  type Slot={mesh:InstancedMesh;capacity:number;group:Group};
  const slots=new Map<string,Slot>();
  const stats={allocated:0,resized:0};
  function get(key:string,group:Group,geo:BufferGeometry,mat:Material|Material[],count:number){
    let slot=slots.get(key);
    if(slot&&slot.group!==group)throw Error('Forest batch key reused across groups');
    if(!slot||slot.capacity<count||slot.mesh.geometry!==geo||slot.mesh.material!==mat){
      const capacity=Math.max(16,2**Math.ceil(Math.log2(Math.max(1,count))));
      if(slot){slot.mesh.dispose();group.remove(slot.mesh);stats.resized++;}
      const mesh=new InstancedMesh(geo,mat,capacity);mesh.name='Forest GPU · '+key;
      mesh.instanceMatrix.setUsage(DynamicDrawUsage);
      group.add(mesh);slot={mesh,capacity,group};slots.set(key,slot);stats.allocated++;
    }
    slot.mesh.visible=count>0;slot.mesh.count=count;
    return slot.mesh;
  }
  function commit(mesh:InstancedMesh){
    if(!mesh.count)return;
    mesh.instanceMatrix.clearUpdateRanges();mesh.instanceMatrix.addUpdateRange(0,mesh.count*16);
    mesh.instanceMatrix.needsUpdate=true;
    if(mesh.instanceColor){
      mesh.instanceColor.setUsage(DynamicDrawUsage);mesh.instanceColor.clearUpdateRanges();
      mesh.instanceColor.addUpdateRange(0,mesh.count*3);mesh.instanceColor.needsUpdate=true;
    }
    mesh.computeBoundingSphere();
  }
  function hide(group:Group){
    for(const {mesh,group:owned} of slots.values())if(owned===group){mesh.visible=false;mesh.count=0;}
  }
  return {get,commit,hide,stats};
}
