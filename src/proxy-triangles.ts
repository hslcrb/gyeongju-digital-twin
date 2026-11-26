import {BufferAttribute,Mesh,type BufferGeometry,type Object3D} from 'three';

export type ProxyFaceSpec={
  cityDetailSha256:string;
  meshCounts:Record<string,{triangleCount:number;vertexCount:number}>;
  trianglesByMesh:Record<string,number[]>;
};

type GeometryPlan={
  geometry:BufferGeometry;
  original:BufferAttribute;
  faces:Map<string,Set<number>>;
  variants:Map<string,BufferAttribute>;
};

/** Match all footprints against the original index buffer; never apply ordinals to a previously filtered one. */
export function prepareLayeredProxyExclusion(root:Object3D,specs:Record<string,ProxyFaceSpec>,sourceSha:string){
  const owners=Object.entries(specs);
  if(!owners.length||owners.some(([,s])=>s.cityDetailSha256!==sourceSha))return;
  const byName=new Map<string,Mesh[]>(),uses=new Map<BufferGeometry,number>();
  const names=new Set(owners.flatMap(([,s])=>Object.keys(s.trianglesByMesh)));
  root.traverse(node=>{
    if(!(node instanceof Mesh))return;
    uses.set(node.geometry,(uses.get(node.geometry)??0)+1);
    if(!names.has(node.name))return;
    const all=byName.get(node.name)??[];
    all.push(node);byName.set(node.name,all);
  });
  const counts:Record<string,number>={};
  const changes=new Map<string,GeometryPlan>();
  for(const [owner,spec] of owners){
    let faceCount=0;
    for(const [key,indices] of Object.entries(spec.trianglesByMesh)){
      const named=byName.get(key),expected=spec.meshCounts[key];
      if(named?.length!==1||!expected)return;
      const {geometry}=named[0],original=geometry.index;
      if(uses.get(geometry)!==1||!original||geometry.groups.length||
         geometry.drawRange.start!==0||geometry.drawRange.count!==Infinity||
         original.count!==3*expected.triangleCount||geometry.attributes.position?.count!==expected.vertexCount||
         indices.some(n=>!Number.isSafeInteger(n)||n<0||n>=expected.triangleCount))return;
      const ignore=new Set(indices),input=original.array;
      if(ignore.size!==indices.length||!(input instanceof Uint16Array||input instanceof Uint32Array))return;
      const plan=changes.get(key)??{geometry,original,faces:new Map(),variants:new Map()};
      for(const other of plan.faces.values()){
        if(indices.some(face=>other.has(face)))return;
      }
      plan.faces.set(owner,ignore);
      changes.set(key,plan);faceCount+=ignore.size;
    }
    if(!faceCount)return;
    counts[owner]=faceCount;
  }
  let active='[]';
  return {counts,showOwners(requested:readonly string[]){
    const selected=[...new Set(requested)].sort(),key=JSON.stringify(selected);
    if(key===active)return;
    if(selected.some(k=>!Object.hasOwn(counts,k)))throw Error('Unknown proxy geometry owner');
    for(const {geometry,original,faces,variants} of changes.values()){
      const matching=selected.filter(k=>faces.has(k));
      if(!matching.length){geometry.setIndex(original);continue;}
      const localKey=JSON.stringify(matching);
      let variant=variants.get(localKey);
      if(!variant){
        const union=new Set(matching.flatMap(k=>[...faces.get(k)!]));
        variant=new BufferAttribute(original.array.filter((_,i)=>!union.has(Math.floor(i/3))),1);
        variants.set(localKey,variant);
      }
      geometry.setIndex(variant);
    }
    active=key;
  }};
}

export function prepareProxyExclusion(root:Object3D,spec:ProxyFaceSpec,sourceSha:string){
  const group=prepareLayeredProxyExclusion(root,{single:spec},sourceSha);
  return group?{faceCount:group.counts.single,hide:(on:boolean)=>group.showOwners(on?['single']:[])}:undefined;
}
