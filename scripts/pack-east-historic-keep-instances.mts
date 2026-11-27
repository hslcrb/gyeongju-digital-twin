// Lossless meshopt storage while preserving spatially bounded EXT_mesh_gpu_instancing groups.
import type {PackDocument,PackPrimitive} from './glb-pack-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
import {MeshoptEncoder} from 'meshoptimizer';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [source,out]=process.argv.slice(2);await Promise.all([MeshoptEncoder.ready,MeshoptDecoder.ready]);
const b=await readFile(source),h=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+h).toString()) as PackDocument,binary=b.subarray(28+h);
const far=new Map<string,number|undefined>(); const removed=new Set<number>();
for(const [i,n] of j.nodes.entries())if(n.name?.startsWith('GardenFarPrototype_')){
 far.set(n.name!.slice('GardenFarPrototype_'.length),n.mesh);removed.add(i);
}
if(far.size!==8)throw Error('expected eight genuine far prototypes');
const focus=j.nodes.find(n=>n.name==='east-historic-garden-focus');
if(!focus)throw Error('no shared world anchor');
focus.children=focus.children!.filter(i=>!removed.has(i));
for(const idx of [...focus.children]){
 const n=j.nodes[idx],m=n.name?.match(/^초화묶음_\d+_([a-z]+_\d)_/), ext=n.extensions?.EXT_mesh_gpu_instancing;
 if(!m||!ext)continue;
 const mesh=far.get(m[1]);if(mesh===undefined)throw Error(n.name+' no paired far prototype');
 const i=j.nodes.length;
 j.nodes.push({...n,name:'GardenFar_'+n.name!.slice('초화묶음_'.length),mesh});
 focus.children.push(i);
}
if(j.buffers.length!==1||j.images?.length)throw Error('expected a single self-contained geometry input');
const E='EXT_meshopt_compression';const parts:Uint8Array[]=[];let offset=0,original=j.buffers[0].byteLength;
for(let i=0;i<j.bufferViews.length;i++){
 const v=j.bufferViews[i],aa=j.accessors.filter(a=>a.bufferView===i);if(aa.length!==1)throw Error('expected one accessor/view');
 const a=aa[0],s=v.byteLength/a.count;
 const mode=v.target===34963?'INDICES':'ATTRIBUTES';
 if(!Number.isInteger(s)||a.byteOffset||s<1)throw Error('unsupported accessor packing');
 const src=binary.subarray(v.byteOffset??0,(v.byteOffset??0)+v.byteLength);
 const enc=MeshoptEncoder.encodeGltfBuffer(src,a.count,s,mode);
 const proof=Buffer.alloc(src.length);MeshoptDecoder.decodeGltfBuffer(proof,a.count,s,enc,mode,'NONE');
 if(!proof.equals(src))throw Error('lossless round-trip failed on '+i);
 v.buffer=1;
 v.extensions={[E]:{buffer:0,byteOffset:offset,byteLength:enc.byteLength,byteStride:s,count:a.count,mode}};
 parts.push(enc);const pad=Buffer.alloc((4-enc.byteLength%4)%4);parts.push(pad);offset+=enc.byteLength+pad.length;
}
j.buffers=[{byteLength:offset},{byteLength:original,extensions:{[E]:{fallback:true}}}];
j.extensionsUsed=[...new Set([...(j.extensionsUsed??[]),E])];j.extensionsRequired=[...new Set([...(j.extensionsRequired??[]),E])];
let json=Buffer.from(JSON.stringify(j));json=Buffer.concat([json,Buffer.alloc((4-json.length%4)%4,32)]);
const pre=Buffer.alloc(20);pre.write('glTF');pre.writeUInt32LE(2,4);pre.writeUInt32LE(28+json.length+offset,8);pre.writeUInt32LE(json.length,12);pre.write('JSON',16);
const bh=Buffer.alloc(8);bh.writeUInt32LE(offset);bh.write('BIN\0',4);
await writeFile(out,Buffer.concat([pre,json,bh,...parts]));
