import {BufferAttribute,Mesh,type BufferGeometry,type Object3D} from 'three';

export type ProxyFaceSpec={
  cityDetailSha256:string;
  meshCounts:Record<string,{triangleCount:number;vertexCount:number}>;
  trianglesByMesh:Record<string,number[]>;
};

/** Inspect first, then swap index buffers atomically. Do not cancel a neighboring building's geometry. */
export function prepareProxyExclusion(root:Object3D,spec:ProxyFaceSpec,sourceSha:string){
  if(sourceSha!==spec.cityDetailSha256)return;
  const byName=new Map<string,Mesh[]>(),uses=new Map<BufferGeometry,number>();
  root.traverse(node=>{
    if(!(node instanceof Mesh))return;
    uses.set(node.geometry,(uses.get(node.geometry)??0)+1);
    if(!Object.hasOwn(spec.trianglesByMesh,node.name))return;
    const all=byName.get(node.name)??[];
    all.push(node);byName.set(node.name,all);
  });
  let faceCount=0;
  const changes:{geometry:BufferGeometry;original:BufferAttribute;clipped:BufferAttribute}[]=[];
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
    const output=input.filter((_,i)=>!ignore.has(Math.floor(i/3)));
    changes.push({geometry,original,clipped:new BufferAttribute(output,1)});
    faceCount+=ignore.size;
  }
  if(!faceCount)return;
  let hidden=false;
  return {faceCount,hide(on:boolean){
    if(on===hidden)return;
    for(const change of changes)change.geometry.setIndex(on?change.clipped:change.original);
    hidden=on;
  }};
}
