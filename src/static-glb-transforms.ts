import {Matrix4,type Object3D} from 'three';

const installed=new WeakSet<Object3D>();

/**
 * A non-animated GLB is rigid. Skip its recursive world-matrix traversal when
 * its complete parent transform and its own local matrix are unchanged.
 * Its model, materials, visibility, and ordinary explicit updateWorldMatrix
 * calls are deliberately untouched. Do not apply to mixed dynamic subtrees.
 */
export function retainStaticGLBTransforms<T extends Object3D>(root:T):T{
  if(installed.has(root))return root;
  let supported=true;
  root.traverse(o=>{if('isSkinnedMesh' in o||'isBone' in o)supported=false;});
  if(!supported)return root;
  installed.add(root);
  const original=root.updateMatrixWorld;
  const parentMatrix=new Matrix4(),localMatrix=new Matrix4();
  let previousParent:Object3D|null=null;
  let initialized=false;
  root.updateMatrixWorld=function(_force){
    if(this.matrixAutoUpdate)this.updateMatrix();
    const parent=this.parent;
    if(!initialized||previousParent!==parent||!localMatrix.equals(this.matrix)||
        (parent!==null&&!parentMatrix.equals(parent.matrixWorld))){
      original.call(this,true);
      previousParent=parent;
      if(parent)parentMatrix.copy(parent.matrixWorld);
      localMatrix.copy(this.matrix);
      initialized=true;
    }else{
      // updateMatrix() above sets this flag even when the matrix was unchanged.
      this.matrixWorldNeedsUpdate=false;
    }
  };
  return root;
}
