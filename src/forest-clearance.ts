import {Box3,Matrix4,Vector3,type InstancedMesh,type Mesh,type Object3D,type Material,type BufferGeometry} from 'three';
import {isFlightSolid} from './flight-solids';
const tile=.064, eps=1e-12, index=(n:number)=>Math.floor(n/tile),key=(x:number,z:number)=>x+':'+z;
type Cut=readonly (readonly number[])[];
type Face=[ax:number,az:number,bx:number,bz:number,cx:number,cz:number,minY:number,maxY:number,materialIndex:number];
type Record={mesh:Mesh;bounds:Box3;buckets?:Map<string,Face[]>;wide?:Face[];geo:BufferGeometry;index:BufferGeometry['index'];transform:Matrix4};

const edgeD2=(x:number,z:number,a:number,b:number,c:number,d:number)=>{
  const dx=c-a,dz=d-b,dd=dx*dx+dz*dz;
  const t=dd>eps?Math.max(0,Math.min(1,((x-a)*dx+(z-b)*dz)/dd)):0;
  return (x-a-t*dx)**2+(z-b-t*dz)**2;
};
export function diskTouchesTriangle(x:number,z:number,r:number,ax:number,az:number,bx:number,bz:number,cx:number,cz:number){
  const ab=(bx-ax)*(z-az)-(bz-az)*(x-ax),bc=(cx-bx)*(z-bz)-(cz-bz)*(x-bx),
    ca=(ax-cx)*(z-cz)-(az-cz)*(x-cx);
  const area=(bx-ax)*(cz-az)-(bz-az)*(cx-ax);
  if(Math.abs(area)>eps&&((ab>=0&&bc>=0&&ca>=0)||(ab<=0&&bc<=0&&ca<=0)))return true;
  return Math.min(edgeD2(x,z,ax,az,bx,bz),edgeD2(x,z,bx,bz,cx,cz),edgeD2(x,z,cx,cz,ax,az))<=r*r;
}
const visible=(node:Object3D)=>{
  // A static-world GPU batch intentionally hides its exact source meshes.
  // Use the drawn batch instead of counting hidden retained sources twice.
  for(let n:Object3D|null=node;n;n=n.parent)if(!n.visible)return false;
  return true;
};
const relevant=(m:Mesh)=>{
  const id=m.name+' '+(m.parent?.name??'');
  return !/Terrain|DSM|mound|ground|sculpted|^Forest GPU|Tree_|shrub|cedar|pine|foliage|green-stamp/i.test(id)
    &&(isFlightSolid(m)||/mapped-or-inferred-pitch|flat-roofs|building-facades/.test(id));
};

export function createForestClearance(){
  const known=new WeakSet<Object3D>(),records=new Map<string,Record[]>(),wide:Record[]=[];
  const a=new Vector3(),b=new Vector3(),c=new Vector3(),pose=new Matrix4();
  function attach<T>(m:Map<string,T[]>,far:T[],item:T,minX:number,minZ:number,maxX:number,maxZ:number){
    const x0=index(minX),x1=index(maxX),z0=index(minZ),z1=index(maxZ);
    if((x1-x0+1)*(z1-z0+1)>100){far.push(item);return;}
    for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){
      const k=key(x,z),old=m.get(k);if(old)old.push(item);else m.set(k,[item]);
    }
  }
  function add(root:Object3D,dirty?:Box3){
    root.updateWorldMatrix(true,true);let changed=false;
    root.traverse(node=>{
      const mesh=node as Mesh;
      if(!mesh.isMesh||known.has(mesh)||!relevant(mesh)||!mesh.geometry.hasAttribute('position')||
        'isSkinnedMesh' in mesh)return;
      if(!mesh.geometry.boundingBox)mesh.geometry.computeBoundingBox();
      const append=(transform:Matrix4)=>{
        const box=mesh.geometry.boundingBox!.clone().applyMatrix4(transform);
        if(box.isEmpty()||!Number.isFinite(box.min.x+box.min.y+box.min.z+box.max.x+box.max.y+box.max.z))return;
        dirty?.union(box);
        attach(records,wide,{mesh,bounds:box,geo:mesh.geometry,index:mesh.geometry.index,transform},box.min.x,box.min.z,box.max.x,box.max.z);
        changed=true;
      };
      known.add(node);
      const instance=mesh as InstancedMesh;
      if(instance.isInstancedMesh){
        // Only exact static architecture batches, never authored forest or animations.
        if(!mesh.name.startsWith('WorldDrawBatch:'))return;
        for(let i=0;i<instance.count;i++){
          instance.getMatrixAt(i,pose);append(new Matrix4().multiplyMatrices(mesh.matrixWorld,pose));
        }
      }else append(mesh.matrixWorld.clone());

    });
    return changed;
  }
  function bake(r:Record){
    const table=new Map<string,Face[]>(),wide:Face[]=[];
    r.buckets=table;r.wide=wide;r.geo=r.mesh.geometry;r.index=r.geo.index;
    const geo=r.geo,p=geo.getAttribute('position'),index=geo.index;
    if(!p)return;
    const cap=Math.min(index?.count??p.count,geo.drawRange.start+geo.drawRange.count);
    for(let i=geo.drawRange.start;i+2<cap;i+=3){
      const mi=Array.isArray(r.mesh.material)?geo.groups.find(g=>i>=g.start&&i+2<g.start+g.count)?.materialIndex??0:0;
      a.fromBufferAttribute(p,index?.getX(i)??i).applyMatrix4(r.transform);
      b.fromBufferAttribute(p,index?.getX(i+1)??(i+1)).applyMatrix4(r.transform);
      c.fromBufferAttribute(p,index?.getX(i+2)??(i+2)).applyMatrix4(r.transform);
      const face:Face=[a.x,a.z,b.x,b.z,c.x,c.z,Math.min(a.y,b.y,c.y),Math.max(a.y,b.y,c.y),mi];
      attach(table,wide,face,Math.min(a.x,b.x,c.x),Math.min(a.z,b.z,c.z),Math.max(a.x,b.x,c.x),Math.max(a.z,b.z,c.z));
    }
  }
  function blocked(x:number,z:number,base:number,height:number,r:number){
    const c0=index(x-r),c1=index(x+r),r0=index(z-r),r1=index(z+r);
    const low=base-.00010,high=base+height;
    const checks=(f:Face,material:Material|Material[])=>{
      const [ax,az,bx,bz,cx,cz,y0,y1,mi]=f;
      const mat=Array.isArray(material)?material[mi]:material;
      if(!mat)return false;
      if(y1<low||y0>high||!mat.visible||mat.opacity<=.02)return false;
      const cuts=mat.userData.cityCutWindows as Cut|undefined;
      if(cuts?.some(([l,n,e,s])=>x-r>l&&x+r<e&&z-r>n&&z+r<s))return false;
      return diskTouchesTriangle(x,z,r,ax,az,bx,bz,cx,cz);
    };
    function record(t:Record){
      const {min,max}=t.bounds;
      if(x+r<min.x||x-r>max.x||z+r<min.z||z-r>max.z||high<min.y||low>max.y||!visible(t.mesh))return false;
      if(!t.buckets||t.geo!==t.mesh.geometry||t.index!==t.mesh.geometry.index)bake(t);
      for(let j=r0;j<=r1;j++)for(let i=c0;i<=c1;i++)if(t.buckets!.get(key(i,j))?.some(f=>checks(f,t.mesh.material)))return true;
      return t.wide!.some(f=>checks(f,t.mesh.material));
    }
    for(let j=r0;j<=r1;j++)for(let i=c0;i<=c1;i++)if(records.get(key(i,j))?.some(record))return true;
    return wide.some(record);
  }
  return {add,blocked};
}
