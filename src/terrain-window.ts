import {Plane, Vector3, type Material, type Mesh, type Object3D} from 'three';

export type TerrainWindow = readonly [minX: number, minZ:number,maxX:number,maxZ:number];

export function windowPlanes([minX,minZ,maxX,maxZ]:TerrainWindow): Plane[] {
  if (![minX,minZ,maxX,maxZ].every(Number.isFinite)||maxX<=minX||maxZ<=minZ) {
    throw new RangeError('Invalid detail window');
  }
  return [
    new Plane(new Vector3(-1,0,0), minX),
    new Plane(new Vector3( 1,0,0), -maxX),
    new Plane(new Vector3(0,0,-1), minZ),
    new Plane(new Vector3(0,0, 1), -maxZ),
  ];
}

/**
 * Preserve the regional coastline and terrain outside the detail tile without
 * rendering two surfaces inside it. Four negative planes intersect only inside.
 */
export function createTerrainWindow(regional:Object3D) {
  const materials=new Map<Material,{planes:Plane[]|null; intersection:boolean}>();
  regional.traverse(node=>{
    const obj=node as Mesh;
    if(!obj.isMesh)return;
    for(const m of Array.isArray(obj.material)?obj.material:[obj.material]) {
      if(!materials.has(m)) materials.set(m,{planes:m.clippingPlanes,intersection:m.clipIntersection});
    }
  });
  let current:TerrainWindow|undefined;
  return {
    select(b?:TerrainWindow) {
      if(current===b)return;
      const planes=b?windowPlanes(b):undefined;
      current=b;
      for(const [m,original] of materials){
        m.clippingPlanes=planes??original.planes;
        m.clipIntersection=planes?true:original.intersection;
        m.needsUpdate=true;
      }
    },
  };
}
