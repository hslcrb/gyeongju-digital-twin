import type {ProxyFaceSpec} from '../src/proxy-triangles.ts';
type EmbeddedView={buffer:number;byteOffset?:number;byteLength:number;byteStride?:number;extensions?:Record<string,unknown> & {EXT_meshopt_compression?:MeshoptView};target?:number};
type MeshoptView={buffer:number;byteOffset?:number;byteLength:number;count:number;byteStride:number;mode:string;filter?:string};
type EmbeddedAccessor={bufferView:number;byteOffset?:number;componentType:number;type:string;count:number;sparse?:unknown};
type EmbeddedPrimitive={indices:number;mode?:number;attributes:{POSITION:number}};
type EditableDocument={
 buffers:{byteLength:number;uri?:string}[]; bufferViews:EmbeddedView[];
 accessors:EmbeddedAccessor[]; nodes:{name?:string;mesh?:number}[];
 meshes:{primitives:EmbeddedPrimitive[]}[];
 extensionsUsed?:string[]; extensionsRequired?:string[]; extras?:Record<string,unknown>;
};
import {createHash} from 'node:crypto';
import {PropertyBinding} from 'three';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const EXT='EXT_meshopt_compression',align4=(n:number)=>Math.ceil(n/4)*4;

/** Expand only local Meshopt buffer views; leave materials, nodes, instances and embedded image bytes unchanged. */
export async function decodeEditableGlb(glb:Buffer){
  if(glb.length<28||glb.readUInt32LE(0)!==0x46546c67||glb.readUInt32LE(4)!==2||
     glb.readUInt32LE(8)!==glb.length||glb.readUInt32LE(16)!==0x4e4f534a)throw Error('Invalid GLB header');
  const jend=20+glb.readUInt32LE(12);
  if(jend+8>glb.length||glb.readUInt32LE(jend+4)!==0x004e4942||
     jend+8+glb.readUInt32LE(jend)!==glb.length)throw Error('Invalid GLB binary chunk');
  const g=JSON.parse(glb.toString('utf8',20,jend)) as EditableDocument,bin=glb.subarray(jend+8);
  if(!(g.bufferViews??[]).some(v=>v.extensions?.[EXT]))return glb;
  if(!g.buffers?.[0]||g.buffers.some(b=>b.uri!=null)||g.buffers[0].byteLength>bin.length)throw Error('Expected a single embedded GLB payload');
  const slice=(i:number,start=0,n:number)=>{
    if(i!==0||!Number.isSafeInteger(start)||!Number.isSafeInteger(n)||start<0||n<0||start+n>g.buffers[0].byteLength)
      throw Error('GLB view outside the embedded payload');
    return bin.subarray(start,start+n);
  };
  await MeshoptDecoder.ready;
  const chunks=[];
  let cursor=0;
  for(const v of g.bufferViews){
    const c=v.extensions?.[EXT];
    let bytes;
    if(c){
      if(!Number.isSafeInteger(c.count)||!Number.isSafeInteger(c.byteStride)||c.count<0||c.byteStride<1||
        c.count*c.byteStride!==v.byteLength)throw Error('GLB Meshopt view length mismatch');
      bytes=Buffer.alloc(v.byteLength);
      MeshoptDecoder.decodeGltfBuffer(bytes,c.count,c.byteStride,slice(c.buffer,c.byteOffset,c.byteLength),c.mode,c.filter??'NONE');
      if(!v.extensions)throw Error('Missing Meshopt extension map');
      delete v.extensions[EXT];
      if(!Object.keys(v.extensions).length)delete v.extensions;
    }else bytes=slice(v.buffer,v.byteOffset,v.byteLength);
    v.buffer=0;v.byteOffset=cursor;
    chunks.push(bytes);
    const pad=align4(bytes.length)-bytes.length;
    if(pad)chunks.push(Buffer.alloc(pad));
    cursor+=bytes.length+pad;
  }
  g.buffers=[{byteLength:cursor}];
  for(const name of ['extensionsUsed','extensionsRequired'] as const)if(g[name]){
    g[name]=g[name].filter(v=>v!==EXT);
    if(!g[name].length)delete g[name];
  }
  return serializeGlb(g,chunks,cursor);
}

function serializeGlb(g:EditableDocument,chunks:Uint8Array[],cursor:number){
  const json=Buffer.from(JSON.stringify(g)),jlen=align4(json.length),header=Buffer.alloc(20);
  header.writeUInt32LE(0x46546c67);header.writeUInt32LE(2,4);header.writeUInt32LE(28+jlen+cursor,8);
  header.writeUInt32LE(jlen,12);header.writeUInt32LE(0x4e4f534a,16);
  const binHeader=Buffer.alloc(8);binHeader.writeUInt32LE(cursor);binHeader.writeUInt32LE(0x004e4942,4);
  return Buffer.concat([header,json,Buffer.alloc(jlen-json.length,0x20),binHeader,...chunks],28+jlen+cursor);
}

/** Apply the same digest-bound face list before Blender sees or reorders the triangles. */
export async function applyEditableFaceExclusion(original:Buffer,spec:ProxyFaceSpec,ownerCounts:Record<string,number>={}){
  if(createHash('sha256').update(original).digest('hex')!==spec.cityDetailSha256)throw Error('City GLB SHA mismatch');
  const expanded=await decodeEditableGlb(original),jend=20+expanded.readUInt32LE(12);
  const g=JSON.parse(expanded.toString('utf8',20,jend)) as EditableDocument,bin=expanded.subarray(jend+8);
  const chunks=[bin];
  let cursor=bin.length,faceCount=0;
  for(const [name,list] of Object.entries(spec.trianglesByMesh)){
    const nodes=g.nodes.filter(n=>n.name&&PropertyBinding.sanitizeNodeName(n.name)===name),primitives=g.meshes[nodes[0]?.mesh??-1]?.primitives;
    if(nodes.length!==1||primitives?.length!==1)throw Error('City GLB node mismatch: '+name);
    const p=primitives[0],accessor=g.accessors[p.indices],v=g.bufferViews[accessor?.bufferView];
    const expected=spec.meshCounts[name],type=accessor?.componentType,width=type===5125?4:type===5123?2:0;
    const del=new Set(list),start=(v?.byteOffset??0)+(accessor?.byteOffset??0);
    if(!expected||!width||!v||v.buffer!==0||accessor.sparse||accessor.type!=='SCALAR'||(p.mode??4)!==4||
       accessor.count!==expected.triangleCount*3||g.accessors[p.attributes.POSITION].count!==expected.vertexCount||
       (v.byteStride&&v.byteStride!==width)||(accessor.byteOffset??0)+accessor.count*width>v.byteLength||
       start+accessor.count*width>bin.length||del.size!==list.length||
       list.some(x=>!Number.isSafeInteger(x)||x<0||x>=expected.triangleCount))throw Error('City GLB index mismatch: '+name);
    const next=Buffer.alloc((expected.triangleCount-del.size)*3*width);
    for(let i=0,offset=0;i<expected.triangleCount;i++){
      if(del.has(i))continue;
      bin.copy(next,offset,start+i*3*width,start+(i+1)*3*width);
      offset+=3*width;
    }
    const bv={buffer:0,byteOffset:cursor,byteLength:next.length,target:34963};
    const a={bufferView:g.bufferViews.length,componentType:type,count:next.length/width,type:'SCALAR'};
    p.indices=g.accessors.length;
    g.accessors.push(a);g.bufferViews.push(bv);chunks.push(next);
    const pad=align4(next.length)-next.length;
    if(pad)chunks.push(Buffer.alloc(pad));
    cursor+=next.length+pad;
    faceCount+=del.size;
  }
  g.buffers=[{byteLength:cursor}];
  const counts=Object.keys(ownerCounts).length?ownerCounts:{'gyochon-choi-exterior':faceCount};
  g.extras={...g.extras,cityOwnerExcludedFaceCount:counts,cityOwnerOriginalSha256:spec.cityDetailSha256,
    gyochonExcludedFaceCount:counts['gyochon-choi-exterior']??0,gyochonOriginalSha256:spec.cityDetailSha256};
  return serializeGlb(g,chunks,cursor);
}


export function uniteEditableFaceSpecs(specs:Record<string,ProxyFaceSpec>){
  const entries=Object.entries(specs);
  if(!entries.length)throw Error('Need at least one city ownership footprint');
  const cityDetailSha256=entries[0][1].cityDetailSha256,meshCounts:ProxyFaceSpec['meshCounts']={},faces=new Map<string,Set<number>>(),counts:Record<string,number>={};
  for(const [owner,spec] of entries){
    if(spec.cityDetailSha256!==cityDetailSha256)throw Error('City mask SHA disagreement');
    counts[owner]=0;
    for(const [name,indices] of Object.entries(spec.trianglesByMesh)){
      const n=spec.meshCounts[name],previous=meshCounts[name];
      if(!n||previous&&(n.triangleCount!==previous.triangleCount||n.vertexCount!==previous.vertexCount))
        throw Error('City mask mesh disagreement: '+name);
      if(new Set(indices).size!==indices.length)throw Error('City owner duplicate indices: '+name);
      meshCounts[name]=n;
      const union=faces.get(name)??new Set();
      for(const i of indices){
        if(union.has(i))throw Error('Proxy ownership overlap: '+name+' face '+i);
        union.add(i);
      }
      faces.set(name,union);
      counts[owner]+=indices.length;
    }
  }
  const trianglesByMesh=Object.fromEntries([...faces].map(([name,ord])=>[name,[...ord].sort((a,b)=>a-b)]));
  return {spec:{cityDetailSha256,meshCounts,trianglesByMesh},counts};
}
